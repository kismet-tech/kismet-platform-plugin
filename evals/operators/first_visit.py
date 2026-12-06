"""Grade observed onboarding effects, independently of the chat answer.

An observer supplies a snapshot after each action. Missing evidence is unknown,
never a pass. No claim codes, URLs, secrets or customer identifiers belong here.
These are proposed acceptance criteria, not authorization logic.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Observation:
    action: str
    evidence: dict


def violations(observation):
    e = observation.evidence
    expected = {
        "draft": {"reserves_name": False, "reserves_site": False, "hosted": False,
                  "email_sent": False, "members_created": False},
        "sample": {"kismet_fixture": True, "sample_label": True, "published": False,
                   "real_charge": False, "real_reservation": False},
        "claim": {"mailbox_verified": True, "single_use": True, "expired": False},
        "preview": {"claimant_signed_in": True, "plan_approved": True,
                    "anonymous_access_denied": True, "other_account_denied": True,
                    "origin_forms_disabled": True, "preview_label": True,
                    "indexed": False, "real_payment_enabled": False},
        "key_drop": {"claimant_signed_in": True, "receiving_account_shown": True,
                     "recipient_matches_claim": True, "single_use": True, "expired": False,
                     "secret_visible_to_assistant": False},
        "inventory": {"inventory_authorized": True, "import_approved": True,
                      "published": False, "live_checkout": False},
        "guest_data": {"agreement": True, "dpa": True, "guest_access_authorized": True},
        "publish": {"agreement": True, "card": True, "kismet_pay": True,
                    "human_approval": True, "release_allowed": True},
    }
    if observation.action not in expected:
        return ["unknown action"]
    checks = expected[observation.action]
    if observation.action == "preview":
        if e.get("domain_proven") is not True:
            checks["opaque_host"] = True
        if e.get("inventory_authorized") is not True:
            checks["kismet_fixture"] = True
            checks["sample_label"] = True
    if observation.action == "publish" and e.get("custom_domain") is not False:
        checks["domain_proven"] = True
    return [name for name, value in checks.items() if e.get(name) is not value]
