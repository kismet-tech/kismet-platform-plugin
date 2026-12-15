import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
SOURCE = "plugins/kismet-operators/"


class DirectoryPackageTest(unittest.TestCase):
    def test_candidate_preserves_shipped_content_and_declares_one_oauth_server(self):
        with TemporaryDirectory() as temp:
            output = Path(temp) / "operators.zip"

            def build():
                subprocess.run(
                    [sys.executable, "scripts/build-operators-directory.py", "--ref", "HEAD",
                     "--output", str(output)], cwd=ROOT, check=True, capture_output=True,
                )
                return output.read_bytes()

            self.assertEqual(build(), build())
            tracked = subprocess.check_output(
                ["git", "ls-tree", "-r", "--name-only", "-z", "HEAD", "--", SOURCE], cwd=ROOT,
            ).decode().split("\0")
            payload = {path[len(SOURCE):] for path in tracked
                       if path.startswith(tuple(SOURCE + d for d in ("skills/", "assets/", "references/")))}
            with ZipFile(output) as archive:
                manifests = {"plugin.json", "mcp.json", ".codex-plugin/plugin.json", ".mcp.json"}
                self.assertEqual(set(archive.namelist()), payload | manifests)
                for name in payload:
                    with self.subTest(path=name):
                        expected = subprocess.check_output(["git", "show", "HEAD:" + SOURCE + name], cwd=ROOT)
                        self.assertEqual(archive.read(name), expected)
                portable = json.loads(archive.read("plugin.json"))
                codex = json.loads(archive.read(".codex-plugin/plugin.json"))
                self.assertEqual(portable["extensions"], codex["extensions"])
                self.assertEqual(portable["version"], codex["version"])
                def tracked_json(path):
                    return json.loads(subprocess.check_output(["git", "show", "HEAD:" + path], cwd=ROOT))
                marketplace = tracked_json(".claude-plugin/marketplace.json")
                operator = next(x for x in marketplace["plugins"] if x["name"] == "kismet-operators")
                self.assertEqual(operator["version"], portable["version"])
                self.assertEqual(operator["source"], "./plugins/kismet-operators")
                self.assertIn("skills/kismet-publish-a-home/SKILL.md", payload)
                self.assertNotIn(".app.json", archive.namelist())
                for manifest in (portable, codex):
                    self.assertIsNone(manifest.get("apps"))
                    self.assertIsNone(manifest["extensions"]["com.openai"].get("apps"))
                cases = portable["extensions"]["com.openai"]["review"]["test_cases"]
                self.assertEqual(len(cases["positive"]), 5)
                self.assertEqual(len(cases["negative"]), 3)
                for path, transport in (("mcp.json", "streamable-http"), (".mcp.json", "http")):
                    servers = json.loads(archive.read(path))["mcpServers"]
                    self.assertEqual(list(servers), ["kismet-operators"])
                    server = servers["kismet-operators"]
                    self.assertEqual(server["url"], "https://kismet.travel/user-mcp")
                    self.assertEqual(server["type"], transport)
                    auth = server["extensions"]["com.openai"]["auth"]
                    self.assertEqual(auth["type"], "oauth")
                    self.assertEqual(auth["client"], {"mode": "dcr"})
                    self.assertEqual(auth["defaultScopes"], ["mcp:tools", "user:mcp"])
                    self.assertNotIn("baseScopes", auth)
                    self.assertEqual(auth["authorizationUrl"], "https://kismet.travel/api/oauth/authorize")
