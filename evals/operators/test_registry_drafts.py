import copy
import unittest

from scripts.registry_drafts import ENTRIES, load, validate


class RegistryDraftTests(unittest.TestCase):
    def test_identity_and_url_match_the_shipped_plugins(self):
        for role in ENTRIES:
            validate(role, load(role))

    def test_no_guest_overwrite_or_cross_surface(self):
        for role in ENTRIES:
            entry = load(role)
            for edits in ({"name": "travel.kismet/mcp-server"},
                          {"remotes": load("operators" if role == "developer" else "developer")["remotes"]},
                          {"packages": []}, {"_meta": {}}, {"description": "a"*101}):
                with self.subTest(role=role, edits=edits), self.assertRaises(ValueError):
                    validate(role, {**entry, **edits})

    def test_do_not_ask_for_headers_or_alternate_transports(self):
        for role in ENTRIES:
            for edits in ({"headers": [{"name": "Authorization"}]}, {"type": "sse"},
                          {"url": "https://kismet.travel/user-mcp?client=extra"}):
                altered = copy.deepcopy(load(role))
                altered["remotes"][0].update(edits)
                with self.subTest(role=role, edits=edits), self.assertRaises(ValueError):
                    validate(role, altered)
