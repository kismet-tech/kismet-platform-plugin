// Regenerate synthetic evidence using the companion platform checkout. No production data.
import { createRequire } from 'node:module'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'
import { readFileSync, writeFileSync } from 'node:fs'
import assert from 'node:assert/strict'
const root = resolve(process.argv[2]),
  requirePlatform = createRequire(resolve(root, 'package.json'))
const { createServer } = await import(
  pathToFileURL(requirePlatform.resolve('vite'))
)
const server = await createServer({
  root,
  configFile: false,
  resolve: { alias: { '@': root } },
  server: { middlewareMode: true, ws: false, hmr: false, watch: null },
})
try {
  const load = (name) =>
    server.ssrLoadModule('/lib/account/agent-chat/glances/' + name + '.ts')
  const { pickupCard, pickupSchema } =
    await load('commercial')
  const { PICKUP_SQL } = await load('commercial-sql')
  const ref = readFileSync(
    new URL(
      '../../plugins/kismet-operators/skills/kismet-generate-demand/references/commercial-glimpses.md',
      import.meta.url
    ),
    'utf8'
  )
  assert.deepEqual(
    [...ref.matchAll(/```sql\n([\s\S]*?)\n```/g)].map((m) => m[1]),
    [PICKUP_SQL]
  )
  const makePickup = (open, matched, late) =>
    pickupSchema.parse(
      pickupCard(
        { from: '2027-01-11', to: '2027-01-17' },
        '2026-12-01T20:00:00Z',
        open,
        open
          ? [357, 364, 371].map((n, i) => ({
              section: 'scenario',
              label: String(n),
              all_open: open,
              comparable_open: matched,
              absorbable: late[i],
              residual: matched - late[i],
              comparable_homes: matched ? 8 : 0,
            }))
          : []
      )
    )
  const cards = {
    late_pickup: {
      normal: makePickup(60, 48, [12, 23, 30]),
      thin: makePickup(60, 0, [0, 0, 0]),
      full: makePickup(0, 0, []),
    },
  }
  const target = new URL('./commercial_cards.json', import.meta.url)
  const snapshot = JSON.parse(readFileSync(target, 'utf8'))
  if (process.argv.includes('--write')) {
    snapshot.late_pickup = cards.late_pickup
    writeFileSync(target, JSON.stringify(snapshot, null, 2) + '\n')
  } else {
    assert.deepEqual(snapshot.late_pickup, cards.late_pickup)
  }
} finally {
  await server.close()
}
