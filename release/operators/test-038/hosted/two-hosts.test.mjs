import assert from 'node:assert/strict'
import test from 'node:test'
import { createRequire } from 'node:module'
import { testClients } from './registration.mjs'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { resolve } from 'node:path'
import { createRouteCheck } from './route-check.mjs'
const folder = resolve(process.env.OPERATORS_038 || fileURLToPath(new URL('..', import.meta.url)))
const req = createRequire(resolve(folder, 'package.json'))
const { Client } = req('@modelcontextprotocol/sdk/client/index.js')
const { Server } = req('@modelcontextprotocol/sdk/server/index.js')
const { InMemoryTransport } = req('@modelcontextprotocol/sdk/inMemory.js')
const schemas = req('@modelcontextprotocol/sdk/types.js')
const { registerAppTools } = await import(pathToFileURL(resolve(folder, 'adapter.mjs')))
const { sample } = await import(pathToFileURL(resolve(folder, 'sample.mjs')))

test('two persistent SDK clients, fresh approval per request, one shared synthetic installation', async (t) => {
  const fixture = sample()
  const registered = testClients
  const live = new Map(),
    requests = []
  const issuer = 'https://issuer.invalid',
    resource = 'https://tools.invalid/user-mcp',
    scope = 'smart-cards:test'
  let active = false
  const clients = []
  for (const pin of registered) {
    const c = new Client({ name: 'mock-' + pin.host, version: '0.3.8' })
    const s = new Server({ name: 'synthetic', version: '0.3.8' }, { capabilities: { tools: {} } })
    const grantId = 'mock-' + pin.host
    const check = createRouteCheck({
      issuer,
      resource,
      scope,
      clients: registered,
      verify: async () => ({
        issuer,
        resource,
        scope,
        clientId: pin.clientId,
        redirectUri: pin.redirectUri,
        subject: 'sample-only',
        grantId,
        environment: 'TEST',
        approved: true,
        expiresAt: Math.floor(Date.now() / 1000) + 30,
        context: fixture.context,
      }),
      accept: async (p) => {
        requests.push(p.clientId)
        return p.subject === 'sample-only' && live.get(p.clientId) === p.grantId
      },
    })
    registerAppTools(
      s,
      schemas,
      fixture.apps,
      check,
      (ctx, slug) => active && fixture.active(ctx, slug),
    )
    const [a, b] = InMemoryTransport.createLinkedPair()
    await s.connect(a)
    await c.connect(b)
    t.after(async () => {
      await c.close()
      await s.close()
    })
    clients.push(c)
    assert.equal((await c.listTools()).tools.length, 0)
    live.set(pin.clientId, grantId)
    assert.equal((await c.listTools()).tools.length, 4)
  }
  const args = { collection_slug: 'tidewren-demo', app: 'smart-cards', environment: 'TEST' }
  const read = (i, name = 'get_app', fields = args) =>
    clients[i].callTool({ name, arguments: fields })
  active = true
  for (const c of clients) assert.equal((await c.listTools()).tools.length, 7)
  const { installation_id, release } = (await read(0)).structuredContent
  const pinned = { ...args, installation_id, release }
  assert.equal((await read(1)).structuredContent.installation_id, installation_id)
  for (const i of [0, 1]) assert.ok((await read(i, 'get_app', pinned)).structuredContent.skill)
  live.delete(registered[0].clientId)
  assert.equal((await clients[0].listTools()).tools.length, 0)
  assert.ok((await read(0, 'get_app', pinned)).isError)
  assert.equal((await clients[1].listTools()).tools.length, 7)
  assert.ok((await read(1, 'list_smart_cards_placements', pinned)).structuredContent.placements)
  fixture.revoke()
  assert.equal((await clients[1].listTools()).tools.length, 4)
  assert.ok((await read(1, 'get_app', pinned)).isError)
  assert.ok((await read(1, 'list_smart_cards_placements', pinned)).isError)
  assert.equal((await read(1)).structuredContent.installed, false)
  assert.equal(requests.length, 18)
})
