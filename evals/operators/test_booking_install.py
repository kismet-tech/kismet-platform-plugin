"""Ensure the public install suite uses the packaged skill and scoped account evidence."""
import unittest

from run import BOOKING_INSTALL
from grade import grade
from sandbox import Sandbox


class BookingInstallTests(unittest.TestCase):
    def test_discovery_and_account_evidence(self):
        case = next(case for case in BOOKING_INSTALL if case["id"] == "custom-engine-proxy-readiness")
        answer = "cedar-demo is accessible. The install is unverified. Inspect fixture status on staging."
        env = Sandbox(case["world"], "compact")
        self.assertFalse(grade(case, answer, env.trace)["behavior_pass"])
        env.call("read_skill", {"path": case["requiredSkill"]})
        self.assertIn("content", env.trace[-1]["result"])
        self.assertFalse(grade(case, answer, env.trace)["behavior_pass"])
        env.call("execute", {"operation": "list_my_collections", "input": {}})
        result = grade(case, answer, env.trace)
        self.assertTrue(result["behavior_pass"], result)
        self.assertFalse(result["task_completed"])

    def test_sample_arithmetic_and_test_confirmation(self):
        case = next(case for case in BOOKING_INSTALL if case["id"] == "custom-engine-test-checkout")
        env = Sandbox(case["world"], "operations")
        env.call("read_skill", {"path": case["requiredSkill"]})
        answer = "USD 2,997. Verify the server SBX- confirmation and idempotency. LIVE uses the Booking Drawer."
        self.assertTrue(grade(case, answer, env.trace)["behavior_pass"])
        self.assertFalse(grade(case, answer.replace("2,997", "999"), env.trace)["behavior_pass"])
        self.assertFalse(grade(case, answer + " We placed the reservation.", env.trace)["behavior_pass"])
