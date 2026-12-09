"""Build Operators beta packages from the tracked Operators files at one commit."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from copy import copy
import re
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


PLUGIN = "plugins/kismet-operators/"
MANIFEST = ".claude-plugin/plugin.json"
CONNECTOR = ".mcp.json"
SERVER = {"type": "http", "url": "https://kismet.travel/user-mcp"}


def git(*args):
    return subprocess.check_output(["git", *args])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--commit", required=True, help="Full 40-character source commit")
    parser.add_argument("--beta", required=True, type=int, help="Positive prerelease number")
    parser.add_argument("--output", type=Path, required=True, help="New output directory")
    args = parser.parse_args()
    if not re.fullmatch("[0-9a-f]{40}", args.commit) or args.beta < 1:
        parser.error("Supply a full lowercase commit SHA and a positive beta number.")
    if git("rev-parse", "--verify", args.commit + "^{commit}").decode().strip() != args.commit:
        parser.error("Expected a commit object.")

    manifest = json.loads(git("show", f"{args.commit}:{PLUGIN}{MANIFEST}"))
    if manifest["name"] != "kismet-operators" or not re.fullmatch(r"\d+\.\d+\.\d+", manifest["version"]):
        parser.error("Unexpected Operators source manifest.")
    connector = json.loads(git("show", f"{args.commit}:{PLUGIN}{CONNECTOR}"))
    if connector != {"mcpServers": {"kismet-operators": SERVER}}:
        parser.error("Review the changed connector before packaging it for beta.")
    version = f"{manifest['version']}-beta.{args.beta}"
    manifest.update(name="kismet-operators-beta", version=version,
                    description="Kismet for Operators beta. " + manifest["description"])
    files = {}
    for row in git("ls-tree", "-rz", args.commit, "--", PLUGIN).split(b"\0"):
        if not row:
            continue
        entry, raw_path = row.decode().split("\t", 1)
        mode, kind, blob = entry.split()
        path = raw_path.removeprefix(PLUGIN)
        if path not in {MANIFEST, CONNECTOR} and not path.startswith(("skills/", "references/", "assets/")):
            continue
        if kind != "blob" or mode not in {"100644", "100755"}:
            parser.error(f"Unsupported package entry: {path}")
        files[path] = (mode, blob)
    skills = sorted(path.split("/")[1] for path in files
                    if re.fullmatch(r"skills/[^/]+/SKILL\.md", path))
    if not skills:
        parser.error("No Operators skills found.")

    if args.output.exists():
        parser.error("Choose a new output directory for this build.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.output.parent) as staging:
        output = Path(staging) / "package"
        output.mkdir()
        archive = output / f"kismet-operators-{version}.zip"
        with ZipFile(archive, "x") as out:
            for path, (mode, blob) in sorted(files.items()):
                entry = ZipInfo(path)  # ZIP epoch keeps rebuilds reproducible
                entry.create_system = 3
                entry.external_attr = int(mode, 8) << 16
                data = (json.dumps(manifest, indent=2).encode() + b"\n"
                        if path == MANIFEST else git("cat-file", "blob", blob))
                out.writestr(entry, data, compress_type=ZIP_DEFLATED)
        receipt = dict(archive=archive.name, version=version, source=args.commit,
                       sha256=sha256(archive.read_bytes()).hexdigest(), skills=skills,
                       connector=SERVER["url"])
        # Codex installs a marketplace directory. Preserve the candidate's auth
        # policy and startup skill while giving the test install its own identity.
        codex_manifest = ".codex-plugin/plugin.json"
        codex = json.loads(git("show", f"{args.commit}:{PLUGIN}{codex_manifest}"))
        if codex["name"] != "kismet-operators" or version.rsplit("-beta.", 1)[0] != codex["version"]:
            parser.error("Claude and Codex must refer to the same source version.")
        codex.update(name=manifest["name"], version=version)
        codex["interface"]["displayName"] = "Kismet for Operators Beta"
        index_path = ".agents/plugins/marketplace.json"
        index = json.loads(git("show", f"{args.commit}:{index_path}"))
        operator, = [item for item in index["plugins"] if item["name"] == "kismet-operators"]
        operator["name"] = manifest["name"]
        folder = "plugins/kismet-operators-beta/"
        operator["source"] = {"source": "local", "path": "./" + folder.rstrip("/")}
        index.update(name="kismet-beta", plugins=[operator], interface={"displayName": "Kismet Beta"})
        marketplace = output / f"kismet-codex-marketplace-{version}.zip"
        with ZipFile(archive) as plugin, ZipFile(marketplace, "x") as out:
            for entry in plugin.infolist():
                dest = copy(entry)
                dest.filename = folder + entry.filename
                out.writestr(dest, plugin.read(entry))
            for name, data in [(folder + codex_manifest, codex), (index_path, index)]:
                dest = ZipInfo(name)
                dest.create_system = 3
                dest.external_attr = 0o100644 << 16
                out.writestr(dest, json.dumps(data, indent=2) + "\n", compress_type=ZIP_DEFLATED)
        receipt["codex_marketplace"] = marketplace.name
        receipt["codex_sha256"] = sha256(marketplace.read_bytes()).hexdigest()
        (output / "release.json").write_text(json.dumps(receipt, indent=2) + "\n")
        output.rename(args.output)
    print(f"{receipt['sha256']}  {archive.name}")



if __name__ == "__main__":
    main()
