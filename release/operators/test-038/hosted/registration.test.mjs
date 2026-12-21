import test from 'node:test'
import assert from 'node:assert/strict'
import { verifyRegistration } from './registration.mjs'
import { createRouteCheck } from './route-check.mjs'

function example() {
  const resource = 'https://operators.invalid/user-mcp',
    issuer = 'https://identity.invalid',
    scope = 'smart-cards:test'
  const pins = {
    resource,
    issuer,
    authorization_endpoint: issuer + '/authorize',
    token_endpoint: issuer + '/token',
  }
  const observed = {
    status: 401,
    challengeScope: scope,
    resourceMetadataUrl: 'https://operators.invalid/.well-known/oauth-protected-resource/user-mcp',
    protectedResource: { resource, authorization_servers: [issuer], scopes_supported: [scope] },
    serverMetadata: {
      issuer,
      authorization_endpoint: pins.authorization_endpoint,
      token_endpoint: pins.token_endpoint,
      code_challenge_methods_supported: ['S256'],
      response_types_supported: ['code'],
      token_endpoint_auth_methods_supported: ['none'],
    },
    registrations: [
      ['claude', 'kismet-smart-cards-claude-test', 'https://claude.ai/api/mcp/auth_callback'],
      ['companion', 'kismet-smart-cards-coding-test', 'http://127.0.0.1:4211/oauth/callback'],
    ].map(([platform, client_id, redirect]) => ({
      platform,
      client_id,
      redirect_uris: [redirect],
      token_endpoint_auth_method: 'none',
      grant_types: ['authorization_code'],
      scope,
      resource,
    })),
  }
  return { pins, observed }
}
test('verified pair links to the request gate and does not trust swapped redirects', async () => {
  const { pins, observed } = example()
  const policy = verifyRegistration(pins, observed)
  const context = Object.freeze({ sample: true })
  const proof = {
    ...policy.clients[0],
    resource: policy.resource,
    scope: policy.scope,
    issuer: policy.issuer,
    subject: 'fixture',
    grantId: 'one',
    approved: true,
    environment: 'TEST',
    expiresAt: Math.floor(Date.now() / 1000) + 30,
    context,
  }
  const run = createRouteCheck({ ...policy, verify: () => proof, accept: () => true })
  assert.equal(await run(), context)
  proof.redirectUri = policy.clients[1].redirectUri
  assert.equal(await run(), null)
})
for (const [scenario, edit] of [
  ['anonymous success', (d) => (d.status = 200)],
  ['wrong challenge', (d) => (d.challengeScope = 'user:mcp')],
  [
    'shared discovery',
    (d) =>
      (d.resourceMetadataUrl =
        'https://kismet.travel/.well-known/oauth-protected-resource/user-mcp'),
  ],
  ['shared audience', (d) => (d.protectedResource.resource = 'https://kismet.travel/user-mcp')],
  ['issuer mix', (d) => d.protectedResource.authorization_servers.push('https://other.invalid')],
  [
    'unapproved authorization endpoint',
    (d) => (d.serverMetadata.authorization_endpoint += '/other'),
  ],
  [
    'unapproved token endpoint',
    (d) => (d.serverMetadata.token_endpoint = 'https://other.invalid/token'),
  ],
  ['scope expansion', (d) => d.protectedResource.scopes_supported.push('user:mcp')],
  ['no PKCE', (d) => delete d.serverMetadata.code_challenge_methods_supported],
  [
    'weak challenge enabled',
    (d) => d.serverMetadata.code_challenge_methods_supported.push('plain'),
  ],
  ['unexpected third client', (d) => d.registrations.push({ ...d.registrations[1] })],
  [
    'ChatGPT substituted for Claude',
    (d) =>
      (d.registrations[0].redirect_uris = [
        'https://chatgpt.com/connector_platform_oauth_redirect',
      ]),
  ],
  ['old mock client ID', (d) => (d.registrations[1].client_id = 'coding-test')],
  ['shared client', (d) => (d.registrations[0].client_id = d.registrations[1].client_id)],
  [
    'different loopback port',
    (d) => (d.registrations[1].runtimeRedirectUri = 'http://127.0.0.1:4111/oauth/callback'),
  ],
  ['wildcard', (d) => (d.registrations[0].redirect_uris = ['https://claude.ai/*'])],
  [
    'extra redirect',
    (d) => d.registrations[1].redirect_uris.push('http://127.0.0.1:4211/callback'),
  ],
  ['extra grant', (d) => d.registrations[0].grant_types.push('client_credentials')],
  [
    'client secret auth',
    (d) => (d.registrations[1].token_endpoint_auth_method = 'client_secret_basic'),
  ],
  ['wrong registration scope', (d) => (d.registrations[0].scope = 'user:mcp')],
  ['shared deployment override', (_, p) => (p.scope = 'smart-cards:test')],
])
  test('reject ' + scenario, () => {
    const { observed, pins } = example()
    edit(observed, pins)
    assert.throws(() => verifyRegistration(pins, observed))
  })
