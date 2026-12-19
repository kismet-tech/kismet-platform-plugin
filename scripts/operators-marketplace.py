"""Report what was built. Never sign in, register a client, invoke tools or publish."""
import argparse
from hashlib import sha256
from http.client import HTTPSConnection
import json
from pathlib import Path
import re
import subprocess
from zipfile import ZipFile

ORIGIN = "https://kismet.travel"
RESOURCE = ORIGIN + "/user-mcp"
METADATA = "/.well-known/oauth-protected-resource/user-mcp"


def require(condition, problem):
    if not condition:
        raise ValueError(problem)


def check_discovery(challenge, resource, issuer):
    require(challenge.startswith("Bearer ") and
            f'resource_metadata="{ORIGIN}{METADATA}"' in challenge,
            "Missing canonical Operators challenge")
    require(resource.get("resource") == RESOURCE and resource.get("authorization_servers") == [ORIGIN],
            "Wrong resource or authorization server")
    require(set(resource.get("scopes_supported", [])) == {"mcp:tools", "user:mcp"},
            "Review operator resource scopes")
    require(issuer.get("issuer") == ORIGIN, "Wrong issuer")
    for kind, path in (("authorization", "authorize"), ("token", "token"), ("registration", "register")):
        require(issuer.get(kind + "_endpoint") == ORIGIN + "/api/oauth/" + path, "Changed " + kind + " endpoint")
    require("S256" in issuer.get("code_challenge_methods_supported", []), "Missing PKCE S256")
    require(re.search(r'(?:^|,\s*)scope="user:mcp"(?:,|$)', challenge), "Missing operator scope hint")


def request(path, body=None):
    # Fixed origin, no cookies, redirects or tokens. Read only anonymous discovery responses.
    conn = HTTPSConnection("kismet.travel", timeout=12)
    try:
        conn.request("POST" if body else "GET", path, body,
                     {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"})
        response = conn.getresponse()
        if body:
            require(response.status == 401, "Review signed-out behavior before enabling a public catalog")
            return response.getheader("WWW-Authenticate", "")
        require(response.status == 200, "Could not read " + path)
        return json.loads(response.read(128 * 1024))
    finally:
        conn.close()


def report():
    print("## Operators package checks")
    print("Commit", subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip())
    with ZipFile("candidates/openai-review.zip") as review, ZipFile("candidates/operators-install.zip") as install:
        manifest = json.loads(review.read("plugin.json"))
        claude = json.loads(install.read(".claude-plugin/plugin.json"))
        require(claude["version"] == manifest["version"], "Version mismatch")
        skills = sorted(p for p in review.namelist() if p.endswith("/SKILL.md"))
        require(skills and skills == sorted(p for p in install.namelist() if p.endswith("/SKILL.md")),
                "Skill inventory differs")
        for name in skills:
            require(install.read(name) == review.read(name), "Skill content differs")
        print(f"\nVersion {manifest['version']} with {len(skills)} shared skills.\n")
    for path in sorted(Path("candidates").glob("*.zip")):
        print(f"- {path.name} SHA-256 `{sha256(path.read_bytes()).hexdigest()}`")
    print("\nThese builds have no marketplace approval. Host scans and sandbox tasks require separate evidence.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--discovery", action="store_true")
    if parser.parse_args().discovery:
        challenge = request("/user-mcp", json.dumps({
            "jsonrpc": "2.0", "method": "initialize", "id": 1,
            "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                       "clientInfo": {"name": "operators-release-check", "version": "1.0.0"}},
        }))
        check_discovery(challenge, request(METADATA), request("/.well-known/oauth-authorization-server"))
        print("Signed-out discovery passed. Authenticated tool discovery remains a separate check.")
    else:
        report()
