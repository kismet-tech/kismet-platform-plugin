import test from 'node:test'
import assert from 'node:assert/strict'
import { createRouteCheck } from './route-check.mjs'

const clients = [
  { host: 'chat', clientId: 'sample-chat', redirectUri: 'https://chat.invalid/approved' },
  {
    host: 'coding',
    clientId: 'sample-coding',
    redirectUri: 'http://127.0.0.1:4211/oauth/callback',
  },
]
const issuer = 'https://identity.invalid',
  resource = 'https://isolated.invalid/user-mcp',
  scope = 'smart-cards:test'
const one = Object.freeze({ mock: true })
const proof = (n = 0) => ({
  issuer,
  resource,
  scope,
  clientId: clients[n].clientId,
  redirectUri: clients[n].redirectUri,
  subject: 'synthetic',
  grantId: 'sample-' + n,
  environment: 'TEST',
  approved: true,
  expiresAt: Math.floor(Date.now() / 1000) + 30,
  context: one,
})
const make = (overrides = {}) =>
  createRouteCheck({
    issuer,
    resource,
    scope,
    clients,
    verify: () => proof(),
    accept: () => true,
    ...overrides,
  })

test('both independent clients can be verified without exposing a proof to the service', async () => {
  for (let n = 0; n < 2; n++) assert.equal(await make({ verify: async () => proof(n) })({}), one)
})
test('grant revoked independently on an existing session', async () => {
  const allowed = new Map(clients.map(({ clientId }, n) => [clientId, 'sample-' + n]))
  const routes = clients.map((_, n) =>
    make({
      verify: () => proof(n),
      accept: (p) => p.subject === 'synthetic' && allowed.get(p.clientId) === p.grantId,
    }),
  )
  assert.equal(await routes[0](), one)
  allowed.delete(clients[0].clientId)
  assert.equal(await routes[0](), null)
  assert.equal(await routes[1](), one)
})
test('active proof must be bound to requester, client and grant', async () => {
  for (const wrong of [{ subject: 'second' }, { grantId: 'sample-1' }]) {
    const gate = make({
      verify: () => ({ ...proof(), ...wrong }),
      accept: (p) => p.subject === 'synthetic' && p.grantId === 'sample-0',
    })
    assert.equal(await gate(), null)
  }
})
for (const [field, value] of Object.entries({
  issuer: 'https://kismet.travel',
  resource: 'https://kismet.travel/user-mcp',
  scope: 'user:mcp',
  environment: 'LIVE',
  clientId: 'unknown',
  redirectUri: clients[1].redirectUri,
  approved: 1,
  expiresAt: 0,
  subject: '',
  grantId: '',
  context: null,
})) {
  test('deny wrong or missing ' + field, async () => {
    let calls = 0
    const gate = make({
      verify: () => ({ ...proof(), [field]: value }),
      accept: () => {
        calls++
        return true
      },
    })
    assert.equal(await gate(), null)
    assert.equal(calls, 0)
  })
}
test('request parameters, cookies and cached context cannot replace a fresh verified proof', async () => {
  for (const bad of [
    () => null,
    () => {
      throw Error('simulated error')
    },
  ]) {
    assert.equal(await make({ verify: bad })({ ...proof(), params: proof(), cookies: {} }), null)
    assert.equal(await make({ accept: bad })({}), null)
  }
  assert.equal(await make({ accept: () => 1 })(), null)
})
test('reject shared, ambiguous or incomplete configuration before serving', () => {
  for (const override of [
    { issuer: 'https://kismet.travel' },
    { resource: 'https://mcp.kismet.travel/user-mcp' },
    { resource: resource + '?test=true' },
    { scope: 'team-apps:test' },
    { scope: 'user:mcp' },
    { accept: undefined },
    { verify: null },
    { clients: [] },
    { clients: [clients[0], clients[0]] },
    { clients: [clients[0], { ...clients[1], clientId: clients[0].clientId }] },
    { clients: [clients[0], { ...clients[1], redirectUri: clients[0].redirectUri }] },
    {
      clients: [clients[0], { ...clients[1], redirectUri: 'http://localhost:4211/oauth/callback' }],
    },
  ])
    assert.throws(() => make(override), /Invalid isolated TEST/)
})
test('configuration pinned independently of later edits', async () => {
  const mutable = structuredClone(clients)
  const gate = make({ clients: mutable })
  mutable[0].redirectUri = 'https://other.invalid/changed'
  assert.equal(await gate(), one)
})

test('reject browser milliseconds and long grant lifetimes before checking access', async () => {
  for (const expiresAt of [Date.now() + 30_000, Math.floor(Date.now() / 1000) + 300]) {
    let called = false
    const check = make({
      verify: () => ({ ...proof(), expiresAt }),
      accept: () => {
        called = true
        return true
      },
    })
    assert.equal(await check(), null)
    assert.equal(called, false)
  }
})

test('preserve the authorized actor resolved by the verified context hook', async () => {
  const actor = Object.freeze({ synthetic: true })
  const check = make({
    verify: () => ({ ...proof(), context: {} }),
    accept: async (p) => {
      p.context.actor = actor
      return true
    },
  })
  assert.equal((await check()).actor, actor)
})
