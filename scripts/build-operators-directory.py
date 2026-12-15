"""Build a public scan candidate from a tracked Operators release and listing overlay."""
import argparse
import io
import json
from pathlib import Path
import subprocess
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    sha = subprocess.check_output(
        ["git", "rev-parse", "--verify", "--end-of-options", args.ref + "^{commit}"], cwd=ROOT, text=True
    ).strip()
    data = subprocess.check_output(
        ["git", "archive", "--format=zip", sha + ":plugins/kismet-operators"], cwd=ROOT
    )
    with ZipFile(io.BytesIO(data)) as source:
        ignored = {".mcp.json", ".codex-plugin/plugin.json", ".claude-plugin/plugin.json", ".sync"}
        payload_prefixes = ("skills/", "references/", "assets/")
        unexpected = [name for name in source.namelist() if not name.endswith("/")
                      and name not in ignored and not name.startswith(payload_prefixes)]
        if unexpected:
            raise ValueError(f"Review new Operators package files before export: {unexpected}")
        files = {name: source.read(name) for name in source.namelist()
                 if not name.endswith("/") and name.startswith(payload_prefixes)}
        codex = json.loads(source.read(".codex-plugin/plugin.json"))
        claude = json.loads(source.read(".claude-plugin/plugin.json"))
        mcp = json.loads(source.read(".mcp.json"))
    if (codex["name"], codex["version"]) != (claude["name"], claude["version"]):
        raise ValueError("Source manifests disagree on identity or version")
    endpoint = {"type": "http", "url": "https://kismet.travel/user-mcp"}
    if mcp != {"mcpServers": {"kismet-operators": endpoint}}:
        raise ValueError("Review OAuth and endpoint changes before building")
    overlay = json.loads((ROOT / "release/operators/openai.json").read_text())
    interface = {**codex["interface"], **overlay["interface"]}
    if len(interface["shortDescription"]) > 30:
        raise ValueError("The directory subtitle exceeds 30 characters")
    for icon in ("composerIcon", "logo"):
        if interface[icon].removeprefix("./") not in files:
            raise ValueError("Missing packaged " + icon)
    manifest = {key: codex[key] for key in ("name", "version", "description", "author")}
    manifest["extensions"] = {"com.openai": {**overlay, "interface": interface}}
    # The directory may omit the resource indicator. Request the manager scope
    # explicitly and avoid inheriting unrelated scopes from the shared issuer.
    server = {"type": "streamable-http", "url": endpoint["url"], "extensions": {"com.openai": {
        "auth": {"type": "oauth", "client": {"mode": "dcr"},
                 "baseScopes": ["mcp:tools", "user:mcp"], "defaultScopes": [],
                 "authorizationUrl": "https://kismet.travel/api/oauth/authorize",
                 "tokenUrl": "https://kismet.travel/api/oauth/token",
                 "registrationUrl": "https://kismet.travel/api/oauth/register"}
    }}}
    # The portal also reads the Codex manifest and transport declaration.
    codex["interface"] = interface
    codex["extensions"] = manifest["extensions"]
    connections = {"mcpServers": {"kismet-operators": server}}
    legacy_connections = {"mcpServers": {"kismet-operators": {**server, "type": "http"}}}
    for path, obj in (("plugin.json", manifest), ("mcp.json", connections),
                      (".codex-plugin/plugin.json", codex), (".mcp.json", legacy_connections)):
        files[path] = (json.dumps(obj, indent=2) + "\n").encode()
    with ZipFile(args.output, "w") as out:
        for name, content in sorted(files.items()):
            out.writestr(ZipInfo(name), content, compress_type=ZIP_DEFLATED)
    print(f"{manifest['name']} {manifest['version']} from {sha}: {args.output}")


if __name__ == "__main__":
    main()
