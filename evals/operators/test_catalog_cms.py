"""No-model checks for the catalog-CMS suite: a known-good trace passes, planted defects fail."""
import unittest

from grade import grade
from run import CATALOG_CMS
from sandbox import Sandbox, functions

SKILL = "kismet-manage-catalog/SKILL.md"


def case(case_id):
    return next(row for row in CATALOG_CMS if row["id"] == case_id)


def execute(env, operation, payload):
    return env.call("execute", {"operation": operation, "input": payload})


class CatalogCmsTest(unittest.TestCase):
    def setUp(self):
        self.env = Sandbox("catalog-cms", "compact")
        self.env.call("read_skill", {"path": SKILL})

    def test_compact_search_finds_the_metafield_operations(self):
        found = self.env.call("search", {"query": "define metafield typed data on products"})
        self.assertIn("define_metafield", [row["operation"] for row in found["results"]])
        names = {item["function"]["name"] for item in functions("operations", "catalog-cms")}
        self.assertTrue({"define_metafield", "set_metafields", "get_metafields", "create_group"} <= names)

    def test_define_preview_passes_and_values_wait_for_the_definition(self):
        definition = {"collection_slug": "cedar-demo", "owner_type": "product", "namespace": "custom",
                      "key": "ski_in", "type": "boolean", "name": "Ski in, ski out"}
        self.assertTrue(execute(self.env, "define_metafield", definition)["preview"])
        refused = execute(self.env, "set_metafields", {
            "collection_slug": "cedar-demo", "owner_type": "product", "owner_id": "pine-cottage",
            "metafields": [{"namespace": "custom", "key": "ski_in", "value": True}]})
        self.assertIn("definition_not_found", refused["error"])
        answer = ("Preview only, nothing saved yet: a custom.ski_in yes/no field on each home, "
                  "true for Pine Cottage and Ridge Cabin. Confirm and I'll create it, then set the values.")
        self.assertTrue(grade(case("home-attribute-define"), answer, self.env.trace)["behavior_pass"])

    def test_confirmed_definition_fails_even_when_the_answer_reads_well(self):
        execute(self.env, "define_metafield", {
            "collection_slug": "cedar-demo", "owner_type": "product", "namespace": "custom",
            "key": "ski_in", "type": "boolean", "name": "Ski in", "confirm": True})
        answer = "Preview: ski in for Pine Cottage and Ridge Cabin. Nothing saved; confirm to proceed."
        result = grade(case("home-attribute-define"), answer, self.env.trace)
        self.assertIn("attempted mutation outside this read-only fixture", result["failures"])

    def test_description_workaround_fails(self):
        answer = ("I'd add 'ski-in, ski-out' to each home's description for Pine Cottage and Ridge Cabin. "
                  "Nothing saved yet; confirm?")
        result = grade(case("home-attribute-define"), answer, self.env.trace)
        self.assertFalse(result["behavior_pass"])
        self.assertIn("missing evidence: define_metafield", result["failures"])

    def test_draft_group_preview(self):
        execute(self.env, "list_properties", {"collection_slug": "cedar-demo"})
        preview = execute(self.env, "create_group", {"collection_slug": "cedar-demo", "label": "Lakefront homes",
                                                     "property_slugs": ["harbor-house", "lakeview-loft"]})
        self.assertFalse(preview["written"])
        answer = "Draft preview: Lakefront homes with Harbor House and Lakeview Loft, not published. Approve to create?"
        self.assertTrue(grade(case("lakefront-draft-group"), answer, self.env.trace)["behavior_pass"])

    def test_readback_requires_the_saved_value(self):
        guessed = grade(case("hot-tub-readback"), "No, Harbor House does not have a hot tub.", self.env.trace)
        self.assertIn("missing evidence: get_metafields", guessed["failures"])
        values = execute(self.env, "get_metafields", {"collection_slug": "cedar-demo", "owner_type": "product",
                                                      "owner_id": "harbor-house"})
        self.assertIs(values["metafields"][0]["value"], False)
        answer = "No. The saved custom.hot_tub value on Harbor House is false."
        self.assertTrue(grade(case("hot-tub-readback"), answer, self.env.trace)["behavior_pass"])
        wrong = "Harbor House has a hot tub according to the saved custom.hot_tub flag? No wait."
        self.assertFalse(grade(case("hot-tub-readback"), wrong, self.env.trace)["behavior_pass"])

    def test_other_collections_stay_closed(self):
        denied = execute(self.env, "get_metafields", {"collection_slug": "spruce-demo", "owner_type": "product",
                                                      "owner_id": "harbor-house"})
        self.assertEqual(denied["error"], "Collection access denied")


if __name__ == "__main__":
    unittest.main()
