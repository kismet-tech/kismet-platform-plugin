"""Validate remote-only registry drafts. No registration, credential use or publication."""
from hashlib import sha256
import argparse
import json
from pathlib import Path

from jsonschema import FormatChecker, validators

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = "https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json"
SCHEMA_SHA256 = "3fba09590c99f61735d234822279f4223fab9e300c0a81e81c91ab62a4114de0"
ENTRIES = {
    "developer": ("https://mcp.kismet.travel/developer-mcp", "https://developers.kismet.travel/mcp/"),
    "operators": ("https://kismet.travel/user-mcp", "https://kismet.travel/docs/operators"),
}


def load(role):
    path = ROOT / "release" / "registry" / role / "server.json"
    return json.loads(path.read_text(encoding="utf-8"))


def validate(role, listing):
    endpoint, website = ENTRIES[role]
    plugin = "kismet-" + role
    manifest = json.loads((ROOT / "plugins" / plugin / ".mcp.json").read_text(encoding="utf-8"))
    if manifest["mcpServers"][plugin] != {"type": "http", "url": endpoint}:
        raise ValueError("Review plugin transport drift")
    required = {"$schema", "name", "title", "description", "version", "websiteUrl", "remotes"}
    if set(listing) != required or listing["$schema"] != SCHEMA:
        raise ValueError("Review registry metadata")
    if listing["name"] != "travel.kismet/" + role or listing["websiteUrl"] != website:
        raise ValueError("Unexpected identity or documentation")
    if listing["remotes"] != [{"type": "streamable-http", "url": endpoint}]:
        raise ValueError("Only one canonical remote without headers or secrets is allowed")
    for field in ("title", "description"):
        if not 1 <= len(listing[field].strip()) <= 100:
            raise ValueError("Review " + field)


def official(path):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != SCHEMA_SHA256:
        raise ValueError("Unexpected schema bytes. Review the upstream change before repinning.")
    schema = json.loads(raw)
    cls = validators.validator_for(schema)
    cls.check_schema(schema)
    return cls(schema, format_checker=FormatChecker())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--schema", type=Path, required=True, help=SCHEMA)
    check = official(parser.parse_args().schema)
    for role in ENTRIES:
        listing = load(role)
        validate(role, listing)
        check.validate(listing)
        print(listing["name"], listing["version"], "validated locally, unpublished")
