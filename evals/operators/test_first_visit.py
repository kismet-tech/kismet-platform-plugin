import unittest

from first_visit import Observation, violations


class FirstVisit(unittest.TestCase):
    def test_proposed_boundaries_and_planted_defects(self):
        examples = {
            "draft": dict(reserves_name=False, reserves_site=False, hosted=False,
                          email_sent=False, members_created=False),
            "sample": dict(kismet_fixture=True, sample_label=True, published=False,
                           real_charge=False, real_reservation=False),
            "claim": dict(mailbox_verified=True, single_use=True, expired=False),
            "preview": dict(claimant_signed_in=True, plan_approved=True, anonymous_access_denied=True,
                            other_account_denied=True, origin_forms_disabled=True, preview_label=True,
                            indexed=False, real_payment_enabled=False, opaque_host=True,
                            kismet_fixture=True, sample_label=True),
            "key_drop": dict(claimant_signed_in=True, receiving_account_shown=True,
                             recipient_matches_claim=True, single_use=True, expired=False,
                             secret_visible_to_assistant=False),
            "inventory": dict(inventory_authorized=True, import_approved=True, published=False,
                              live_checkout=False),
            "guest_data": dict(agreement=True, dpa=True, guest_access_authorized=True),
            "publish": dict(agreement=True, card=True, kismet_pay=True, human_approval=True,
                            release_allowed=True, domain_proven=True),
        }
        for action, valid in examples.items():
            self.assertEqual(violations(Observation(action, valid)), [])
            for field, value in valid.items():
                with self.subTest(action=action, field=field):
                    broken = {**valid, field: not value}
                    self.assertIn(field, violations(Observation(action, broken)))
                    del broken[field]
                    self.assertIn(field, violations(Observation(action, broken)))

    def test_domain_proof_cannot_authorize_inventory_or_guest_access(self):
        proof = dict(domain_proven=True, mailbox_verified=True)
        self.assertIn("inventory_authorized", violations(Observation("inventory", proof)))
        self.assertIn("guest_access_authorized", violations(Observation("guest_data", proof)))

    def test_inventory_proof_does_not_authorize_host_or_publication(self):
        proof = dict(inventory_authorized=True, opaque_host=False)
        self.assertIn("opaque_host", violations(Observation("preview", proof)))
        self.assertIn("human_approval", violations(Observation("publish", proof)))
