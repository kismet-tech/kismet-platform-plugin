import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "plugins/kismet-operators/skills/kismet-manage-catalog"
SCRIPT = ROOT / "scripts/product_review.py"

def run(fields, kind="bookableProduct", extra=None):
    data = {"kind": kind, "productType": "trial", "productId": "sample", "label": "Workshop",
            "revision": "2", "packs": [{"namespace": "workshop", "version": "1.0.0",
            "slug": "workshop", "skills": [{"task": "enrich", "fields": fields}]}]}
    if extra:
        data["packs"][0]["skills"].append({"task": "enrich", "fields": extra})
    return subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps(data),
                          text=True, capture_output=True)

def spec(name, value):
    return dict(identifier="workshop."+name, value=value, label=name, unit=None,
                type="boolean" if isinstance(value, bool) else "number_integer", question="Confirm "+name+"?")


class ProductGuidanceTests(unittest.TestCase):
    def test_novel_product(self):
        fields = [spec("deposit", 0), spec("materials", False), spec("places", None)]
        out = json.loads(run(fields+fields).stdout)
        self.assertEqual([x["value"] for x in out["facts"]], [0, False])
        self.assertEqual([x["identifier"] for x in out["questions"]], ["workshop.places"])
        self.assertEqual(out["mode"], "private_draft")
        self.assertEqual(out["packs"][0]["version"], "1.0.0")

    def test_multiple_skills_share_one_fact_and_optional_prompt(self):
        for value in (None, False, 0):
            item = spec("deposit", value)
            plain = dict(item, question=None)
            for first, second in ((item, plain), (plain, item), (item, item)):
                out = json.loads(run([first], extra=[second]).stdout)
                self.assertEqual(out, json.loads(run([item]).stdout))

    def test_multiple_skills_disagree(self):
        item = spec("deposit", False)
        for change in (dict(question="Other?"), dict(value=0), dict(unit="m"),
                       dict(label="Other"), dict(type="number_integer")):
            self.assertNotEqual(run([item], extra=[dict(item, **change)]).returncode, 0)

    def test_wrong_kind_namespace_and_conflicts(self):
        self.assertNotEqual(run([], "product").returncode, 0)
        self.assertNotEqual(run([dict(spec("size", 1), identifier="other.size")]).returncode, 0)
        self.assertNotEqual(run([spec("size", 1), spec("size", 2)]).returncode, 0)

    def test_no_built_in_vertical(self):
        for path in [SCRIPT, ROOT/"references/partner-enrichment.md"]:
            text=path.read_text().lower()
            for token in ("vacation_rental", "golf_round", "bedrooms", "metadescriptions"):
                self.assertNotIn(token, text)
        self.assertIn("references/universal-catalog.md", (ROOT/"SKILL.md").read_text())
