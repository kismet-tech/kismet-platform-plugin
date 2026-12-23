"""Offline tests for the two customer-facing Operators packages."""
import json
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
from zipfile import ZipFile

import yaml

ROOT = Path(__file__).resolve().parents[2]
PLUGIN = ROOT / 'plugins/kismet-operators'
NAME = 'kismet-operators'
SITE = 'https://kismet.travel'
URLS = {
    'websiteURL': SITE + '/docs/install-chatgpt-plugin',
    'supportURL': SITE + '/support',
    'privacyPolicyURL': SITE + '/privacy',
    'termsOfServiceURL': SITE + '/terms',
}


def check_claude(manifest, readme):
    if manifest.get('license') != 'Proprietary':
        raise ValueError('Review the Operators license before changing distribution rights')
    prose = re.sub(r'```.*?```|~~~.*?~~~', '', readme, flags=re.S)
    if len(re.findall(r"\b[\w’'-]+\b", prose)) < 40:
        raise ValueError('Add a plugin README with at least 40 words outside code blocks')
    if manifest.get('name') != NAME or not re.fullmatch(r'\d+\.\d+\.\d+', manifest.get('version', '')):
        raise ValueError('Expected a versioned Operators manifest')


def check_listing(info):
    for key, limit in [('displayName', 30), ('shortDescription', 30),
                       ('longDescription', 4000), ('developerName', 80)]:
        if not info[key].strip() or len(info[key]) > limit:
            raise ValueError('Check listing field ' + key)
    if any(info.get(k) != v for k, v in URLS.items()):
        raise ValueError('Review the public listing destinations')
    prompts = info['defaultPrompt']
    normalized = {' '.join(p.split()).casefold() for p in prompts}
    if (not 1 <= len(prompts) <= 3 or len(normalized) != len(prompts) or '' in normalized
            or any(len(p) > 128 or len(p.splitlines()) != 1 or '@' in p for p in prompts)):
        raise ValueError('Check listing prompts')


class MarketplaceTest(unittest.TestCase):
    def test_claude_directory_folder(self):
        manifest = json.loads((PLUGIN / '.claude-plugin/plugin.json').read_text())
        readme = (PLUGIN / 'README.md').read_text()
        check_claude(manifest, readme)
        index = json.loads((ROOT / '.claude-plugin/marketplace.json').read_text())
        self.assertIn('/plugin marketplace add kismet-tech/kismet-platform-plugin\n'
                      f'/plugin install {NAME}@{index["name"]}', readme)
        entry, = [p for p in index['plugins'] if p['name'] == NAME]
        self.assertEqual(entry['version'], manifest['version'])
        self.assertEqual(entry['source'], './plugins/kismet-operators')
        self.assertEqual(json.loads((PLUGIN / '.mcp.json').read_text()), {
            'mcpServers': {NAME: {'type': 'http', 'url': SITE + '/user-mcp'}}})
        paths = subprocess.check_output(['git', 'ls-files', '-s', '--', 'plugins/kismet-operators'],
                                        cwd=ROOT, text=True).splitlines()
        for line in paths:
            mode, path = line.split('\t', 1)
            self.assertIn(mode.split()[0], ('100644', '100755'), path)
            self.assertNotRegex(path, r'(?i)(?:^|/)(?:\.env.*|\.DS_Store|__MACOSX|Thumbs.db|desktop.ini)(?:/|$)')
        skills = sorted((PLUGIN / 'skills').glob('*/SKILL.md'))
        self.assertTrue(skills)
        for f in skills:
            with self.subTest(skill=f.parent.name):
                _, front, _ = f.read_text().split('---', 2)
                data = yaml.safe_load(front)
                self.assertEqual(data['name'], f.parent.name)
                self.assertIsInstance(data['description'], str)
                self.assertTrue(data['description'].strip())

    def test_skill_mcp_dependencies_use_operator_connection(self):
        servers = json.loads((PLUGIN / '.mcp.json').read_text())['mcpServers']
        for path in (PLUGIN / 'skills').glob('*/agents/openai.yaml'):
            config = yaml.safe_load(path.read_text())
            for tool in config.get('dependencies', {}).get('tools', []):
                if tool['type'] == 'mcp':
                    with self.subTest(skill=path.parents[1].name):
                        self.assertEqual(tool['value'], NAME)
                        self.assertEqual(tool['url'], servers[NAME]['url'])

    def test_exported_listing(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / 'candidate.zip'
            subprocess.run(['python3', 'scripts/build-operators-directory.py', '--ref', 'HEAD',
                            '--output', str(archive)], cwd=ROOT, check=True)
            with ZipFile(archive) as z:
                data = json.loads(z.read('plugin.json'))['extensions']['com.openai']
                info = data['interface']
                check_listing(info)
                self.assertEqual(info['category'], 'Business & Operations')
                for key in ('logo', 'composerIcon'):
                    icon = info[key].removeprefix('./')
                    self.assertTrue(icon.startswith('assets/'))
                    self.assertTrue(z.read(icon).startswith(b'\x89PNG\r\n\x1a\n'))
                self.assertTrue(data['publication']['release_notes'].strip())
                cases = data['review']['test_cases']
                questions = set()
                for group, fields in [('positive', ('tools_triggered', 'expected_behavior')), ('negative', ())]:
                    for case in cases[group]:
                        for key in ('prompt', 'description', *fields):
                            self.assertTrue(case[key].strip())
                        questions.add(case['prompt'].casefold().strip())
                self.assertEqual(len(questions), 8)
                for name in ('mcp.json', '.mcp.json'):
                    server = json.loads(z.read(name))['mcpServers'][NAME]
                    auth = server['extensions']['com.openai']['auth']
                    self.assertEqual(auth["resource"], SITE + "/user-mcp")
                    self.assertEqual(auth["baseScopes"], ["user:mcp"])
                    self.assertEqual(auth["defaultScopes"], [])
                    for field, suffix in [('authorizationUrl', 'authorize'), ('tokenUrl', 'token'),
                                          ('registrationUrl', 'register')]:
                        self.assertEqual(auth[field], SITE + '/api/oauth/' + suffix)
                for key, value in [('shortDescription', 'a' * 31), ('supportURL', 'http://localhost'),
                                   ('defaultPrompt', ['Sample', ' sample '])]:
                    with self.assertRaises(ValueError):
                        check_listing(dict(info, **{key: value}))

    def test_claude_rejects_missing_license_or_code_only_readme(self):
        valid = dict(name=NAME, version='0.3.7', license='Proprietary')
        with self.assertRaisesRegex(ValueError, 'license'):
            check_claude(dict(valid, license=''), 'Listing ' * 60)
        with self.assertRaisesRegex(ValueError, 'README'):
            check_claude(valid, '```\n' + 'code ' * 60 + '\n```')


class DiscoveryTest(unittest.TestCase):
    def test_rejects_missing_scope_wrong_resource_and_issuer_without_network(self):
        import runpy
        check = runpy.run_path(str(ROOT / 'scripts/operators-marketplace.py'))['check_discovery']
        metadata = f'Bearer resource_metadata="{SITE}/.well-known/oauth-protected-resource/user-mcp"'
        challenge = metadata + ', scope="user:mcp"'
        resource = dict(resource=SITE + '/user-mcp', authorization_servers=[SITE],
                        scopes_supported=['mcp:tools', 'user:mcp'])
        issuer = dict(issuer=SITE, authorization_endpoint=SITE + '/api/oauth/authorize',
                      registration_endpoint=SITE + '/api/oauth/register',
                      token_endpoint=SITE + '/api/oauth/token', code_challenge_methods_supported=['S256'])
        check(challenge, resource, issuer)
        for header, doc, server in (
            (metadata, resource, issuer),
            (challenge.replace('user:mcp', 'guest:mcp'), resource, issuer),
            (challenge, dict(resource, resource=SITE + '/api/mcp'), issuer),
            (challenge, resource, dict(issuer, issuer='https://other.example')),
            (challenge, resource, dict(issuer, code_challenge_methods_supported=['plain'])),
        ):
            with self.assertRaises(ValueError):
                check(header, doc, server)
