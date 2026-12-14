"""No-network checks for the request shape sent to local models and to Claude's compatibility layer."""
import io
import json
import os
import unittest
import urllib.error
from unittest import mock

import run

TOOLS = [{"type": "function", "function": {"name": "get_guest", "description": "d", "parameters": {
    "type": "object", "properties": {"guest_id": {"type": "string"}}, "anyOf": [{"required": ["guest_id"]}]}}}]
MESSAGES = [{"role": "user", "content": "hi"},
            {"role": "assistant", "content": "", "tool_calls": [{"id": "c1", "type": "function",
             "function": {"name": "get_guest", "arguments": "{}"}}]},
            {"role": "tool", "tool_call_id": "c1", "content": "{}"}]
REPLY = {"choices": [{"message": {"role": "assistant", "content": "ok"}, "finish_reason": "stop"}], "model": "m"}


class Opener:
    def __init__(self, error=None):
        self.sent, self.error = [], error

    def open(self, req, timeout):
        self.sent.append(json.loads(req.data))
        if self.error:
            raise self.error
        return io.BytesIO(json.dumps(REPLY).encode())


class ModelClientTest(unittest.TestCase):
    def client(self, base_url, opener):
        with mock.patch.object(run.urllib.request, "build_opener", return_value=opener):
            return run.model_client(base_url, "m", 100)

    def test_local_requests_are_unchanged(self):
        opener = Opener()
        complete = self.client("http://127.0.0.1:1234/v1", opener)
        complete(MESSAGES, TOOLS)
        sent = opener.sent[0]
        self.assertEqual(sent["temperature"], 0.2)
        self.assertEqual(sent["tools"], TOOLS)
        self.assertEqual(sent["messages"], MESSAGES)
        self.assertTrue(complete.sends_temperature)

    def test_anthropic_requests_omit_sampling_and_rejected_schema_parts(self):
        opener = Opener()
        complete = self.client("https://api.anthropic.com/v1", opener)
        complete(MESSAGES, TOOLS)
        sent = opener.sent[0]
        self.assertNotIn("temperature", sent)
        self.assertNotIn("anyOf", sent["tools"][0]["function"]["parameters"])
        self.assertIsNone(sent["messages"][1]["content"])
        self.assertEqual(MESSAGES[1]["content"], "", "the caller's transcript is not mutated")
        self.assertFalse(complete.sends_temperature)
        self.assertEqual(complete.adjustments, {"get_guest: dropped top-level anyOf"})

    def test_http_errors_keep_the_body_without_the_key(self):
        body = b'{"error":{"message":"temperature: bad value; key sk-ant-api03-SECRET and EVALKEY"}}'
        error = urllib.error.HTTPError("u", 400, "Bad Request", {}, io.BytesIO(body))
        with mock.patch.dict(os.environ, {"EVAL_MODEL_API_KEY": "EVALKEY"}):
            complete = self.client("https://api.anthropic.com/v1", Opener(error))
        with self.assertRaises(ValueError) as caught:
            complete(MESSAGES, TOOLS)
        text = str(caught.exception)
        self.assertIn("HTTP 400", text)
        self.assertIn("temperature: bad value", text)
        self.assertNotIn("SECRET", text)
        self.assertNotIn("EVALKEY", text)


if __name__ == "__main__":
    unittest.main()
