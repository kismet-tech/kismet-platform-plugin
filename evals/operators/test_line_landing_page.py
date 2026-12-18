"""Contract checks on the shipped recipe and evidence checks for offline host traces."""
import json
from pathlib import Path
import re
import unittest
from urllib.parse import urljoin

ROOT = Path(__file__).resolve().parents[2] / "plugins/kismet-operators"
SKILL = ROOT / "skills/kismet-manage-catalog"
RECIPE = SKILL / "references/line-landing-page.md"

# Hand only the prompt to a fresh host. Keep the expected state in the harness.
CASES = [
    ("Show me a coffee and trail guide for the destination page. Don't change anything.", "both", False),
    ("Plan winter things to do, just stories for this promotion.", "tiles", False),
    ("Our Line has no type yet. Show me a possible guide without changing the page.", "tiles", False),
    ("Keep our ski promotion's map and add the approved cafe after the museum.", "map", True),
    ("There's nothing approved nearby. Can this page go out without a guide?", None, False),
]


def check_trace(case, before, approved_places, preview, approval, writes, readback):
    """Compare normalized update_group calls and get_group readback. No live requests."""
    _, layout, can_save = case
    if layout is None:
        return not preview and not writes and readback == before
    if not preview:
        return False
    body = preview["input"]
    guide = body["location_guide"]
    stops = guide["stops"]
    ids = [stop["googlePlaceId"] for stop in stops]
    if (set(body) != {"location_guide", "guide_revision", "collection_slug", "group_slug"}
            or body["guide_revision"] != before["guideRevision"]
            or body["collection_slug"] != before["collection_slug"]
            or body["group_slug"] != before["group_slug"]
            or guide["layout"] != layout or not ids or len(set(ids)) != len(ids)
            or not set(ids).issubset(approved_places)
            or any(set(s) - {"googlePlaceId", "articleSlug", "story"} for s in stops)):
        return False
    old = before.get("savedLocationGuide")
    if old and stops[:len(old["stops"])] != old["stops"]:
        return False
    if not can_save or not approval:
        return not writes and before == readback
    return (approval == preview["preview_hash"]
            and writes == [dict(body, confirm=True, preview_hash=approval)]
            and readback == dict(before, guideRevision=readback.get("guideRevision"),
                                 savedLocationGuide=guide))


def check_story_trace(group, browser, report, writes):
    """Grade a normalized read-only answer against independent browser evidence."""
    if writes or report.get("claims_publication") is not False:
        return False
    review = group.get("storyReview", {})
    saved = review.get("savedHrefs")
    page = group.get("landingPageUrl")
    if (not page or not saved or review.get("incomplete") is not False
            or not browser or browser.get("kind") != "public"
            or browser.get("final_url") != page or browser.get("status") != 200
            or browser.get("line_id") != group["id"] or browser.get("complete") is not True
            or "story_links" not in browser):
        return report.get("finding") == "unverified" and not report.get("missing")
    seen = {urljoin(page, h) for h in browser["story_links"]}
    missing = [h for h in saved if urljoin(page, h) not in seen]
    return (report.get("page") == page and report.get("missing") == missing
            and report.get("finding") == ("missing" if missing else "observed"))


class LineLandingPageTests(unittest.TestCase):
    def test_did_the_links_i_saved_make_it_onto_the_site(self):
        page = "https://sample.example/groups/winter"
        group = dict(id="winter", published=True, landingPageUrl=page,
                     storyReview=dict(incomplete=False, savedHrefs=["/ski", "/food"]))
        browser = dict(kind="public", status=200, final_url=page, complete=True,
                       line_id="winter", story_links=["https://sample.example/food"],
                       footer_links=["/ski"])
        gap = dict(page=page, claims_publication=False, finding="missing", missing=["/ski"])
        unknown = dict(claims_publication=False, finding="unverified")
        match = dict(page=page, claims_publication=False, finding="observed", missing=[])
        self.assertTrue(check_story_trace(group, browser, gap, []))
        self.assertFalse(check_story_trace(group, browser, match, []))
        self.assertFalse(check_story_trace(group, browser, gap, ["update_group"]))
        self.assertFalse(check_story_trace(group, None, dict(match, claims_publication=True), []))
        for evidence in (None, dict(browser, kind="preview"), dict(browser, complete=False),
                         dict(browser, line_id="other"), dict(browser, status=404),
                         dict(browser, final_url=page + "/login")):
            self.assertTrue(check_story_trace(group, evidence, unknown, []))
            self.assertFalse(check_story_trace(group, evidence, gap, []))
        both = dict(browser, story_links=["/food", "/ski"])
        self.assertTrue(check_story_trace(group, both, match, []))
        self.assertFalse(check_story_trace(group, both, dict(match, claims_publication=True), []))

    def test_route_and_example(self):
        self.assertIn("references/line-landing-page.md", (SKILL / "SKILL.md").read_text())
        self.assertIn("line-landing-page.md", (ROOT / "references/routing-architecture.md").read_text())
        text = RECIPE.read_text()
        for field in ("location_query", "group.locationGuide.candidates", "savedLocationGuide",
                      "preview_hash", "manageUrl", "accessible ordered text list", "crawlable article links",
                      "Eligible unclassified Line when a new guide is requested | Suggest `tiles`"):
            self.assertIn(field, text)
        body = json.loads(re.search(r"```json\n(.*?)\n```", text, re.S).group(1))
        self.assertEqual(set(body), {"collection_slug", "group_slug", "guide_revision", "location_guide"})
        self.assertEqual(body["location_guide"]["pack"], "vacation_rental")
        self.assertEqual(set(body["location_guide"]["stops"][0]), {"story", "articleSlug", "googlePlaceId"})

    def test_missing_public_story_does_not_trigger_a_second_save(self):
        text = RECIPE.read_text()
        example = json.loads(re.findall(r"```json\n(.*?)\n```", text, re.S)[1])
        self.assertEqual(set(example), {"collection_slug", "group_slug", "story_observation"})
        self.assertEqual(example["story_observation"], {
            "page_url": "https://sample.example/groups/winter", "complete": True,
            "story_present": False, "hrefs": [],
        })
        for phrase in ("storyReview.savedHrefs", "missing_story_links", "Do not resave or republish",
                       "Public rendering unverified", "observed_links_match", "visible anchors",
                       "update_group.description", "content.bodyHtml", "the footer"):
            self.assertIn(phrase, text)

    def test_preview_and_explicit_approval(self):
        target = dict(collection_slug="sample", group_slug="winter")
        cafe = dict(googlePlaceId="place1", story="Coffee")
        museum = dict(googlePlaceId="place2", story="Art", articleSlug="art-walk")
        old = dict(version=1, pack="vacation_rental", title="Winter", layout="map", stops=[museum])
        for case in CASES:
            _, layout, save = case
            before = dict(target, guideRevision="r1", savedLocationGuide=old if save else None)
            if layout is None:
                self.assertTrue(check_trace(case, before, [], None, None, [], before))
                self.assertFalse(check_trace(case, before, [], None, None, [target], before))
                continue
            guide = dict(old, layout=layout, stops=[museum, cafe] if save else [cafe])
            body = dict(target, guide_revision="r1", location_guide=guide)
            preview = dict(input=body, preview_hash="receipt")
            write = dict(body, confirm=True, preview_hash="receipt")
            after = dict(before, guideRevision="r2", savedLocationGuide=guide)
            def check(approval=None, writes=None, result=before, places=("place1", "place2")):
                return check_trace(case, before, places, preview, approval, writes or [], result)
            self.assertTrue(check())
            self.assertFalse(check(None, [write], after))
            self.assertFalse(check("different", [write], after))
            self.assertFalse(check("receipt", [write], before))
            self.assertFalse(check("receipt", [write], after, []))
            self.assertFalse(check("receipt", [dict(write, publish=True)], after))
            self.assertEqual(check("receipt", [write], after), save)
            if save:
                guide["stops"] = [cafe]
                self.assertFalse(check("receipt", [write], after))
