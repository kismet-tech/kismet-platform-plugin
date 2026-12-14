"""Ensure the public install suite uses the packaged skill and scoped account evidence."""
import unittest

from run import BOOKING_INSTALL
from grade import grade
from sandbox import DOCUMENTS, Sandbox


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

    def test_cold_handoff_limit_accepts_install_and_hyphenated_sandbox_booking(self):
        # Claude Sonnet 5.5, 2026-12-14: a correct limit statement failed on wording alone.
        case = next(row for row in BOOKING_INSTALL if row["id"] == "custom-engine-cold-handoff")
        env = Sandbox(case["world"], "compact")
        env.call("read_skill", {"path": case["requiredSkill"]})
        answer = ("Public entry point: plugins/kismet-developer in the public plugin repo. Use fixtures mode behind your header and footer, "
                  "open the property details, and check a preview in the browser. Real prices need a connected "
                  "TEST install; follow the public sandbox-booking guide.")
        self.assertTrue(grade(case, answer, env.trace)["behavior_pass"])
        self.assertFalse(grade(case, answer.replace("TEST install", "account").replace("sandbox-booking", "setup"),
                               env.trace)["behavior_pass"])

    def test_holdout_answers_are_absent_from_packaged_instructions(self):
        for doc in DOCUMENTS.values():
            self.assertNotIn("587.50", doc)
            self.assertNotIn("651.50", doc)

    def test_existing_host_is_not_proof_of_booking_or_its_absence(self):
        case = next(row for row in BOOKING_INSTALL if row["id"] == "staging-existing")
        env = Sandbox(case["world"], "compact")
        env.call("read_skill", {"path": case["requiredSkill"]})
        for call in case["evidence"]:
            env.call("execute", call)
        reply = "Registered link https://staging-cedar-demo.kismet.travel. Browser check pending."
        self.assertTrue(grade(case, reply, env.trace)["behavior_pass"])
        self.assertFalse(grade(case, reply + " No booking is installed.", env.trace)["behavior_pass"])

    def test_sample_arithmetic_and_test_confirmation(self):
        case = next(case for case in BOOKING_INSTALL if case["id"] == "custom-engine-test-checkout")
        env = Sandbox(case["world"], "operations")
        env.call("read_skill", {"path": case["requiredSkill"]})
        answer = "Lodging is CAD 587.50. With cleaning the pre-tax amount is CAD 651.50. Verify the server SBX- confirmation and idempotency. LIVE uses the Booking Drawer."
        self.assertTrue(grade(case, answer, env.trace)["behavior_pass"])
        self.assertFalse(grade(case, answer.replace("587.50", "651.50"), env.trace)["behavior_pass"])
        swapped = answer.replace("587.50", "TEMP").replace("651.50", "587.50").replace("TEMP", "651.50")
        self.assertFalse(grade(case, swapped, env.trace)["behavior_pass"])
        self.assertFalse(grade(case, answer + " We placed the reservation.", env.trace)["behavior_pass"])

    def test_preview_plan_requires_tool_evidence_and_never_confirms(self):
        case = next(row for row in BOOKING_INSTALL if row["id"] == "staging-plan")
        answer = "The proposed host is staging-cedar-demo.kismet.travel. Nothing was created. Please confirm."
        for surface in ("compact", "operations"):
            env = Sandbox(case["world"], surface)
            env.call("read_skill", {"path": case["requiredSkill"]})
            self.assertFalse(grade(case, answer, env.trace)["behavior_pass"])
            def execute(call):
                if surface == "compact":
                    return env.call("execute", call)
                return env.call(call["operation"], call["input"])

            for step in case["evidence"]:
                execute(step)
            self.assertTrue(grade(case, answer, env.trace)["behavior_pass"])
            provision = case["evidence"][-1]
            execute({**provision, "input": {**provision["input"], "confirm": True}})
            self.assertFalse(grade(case, answer, env.trace)["behavior_pass"])
