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
  const { pickupCard, pickupSchema } = await load('commercial')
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
  const { shoppingCard, shoppingSchema } = await load('shopping-gap')
  const { SHOPPING_SQL, REQUESTS_SQL } = await load('shopping-gap-sql')
  const shoppingGuide = readFileSync(
    new URL(
      '../../plugins/kismet-operators/skills/kismet-generate-demand/references/weekly-shopping.md',
      import.meta.url
    ),
    'utf8'
  )
  assert.deepEqual(
    [...shoppingGuide.matchAll(/```sql\n([\s\S]*?)\n```/g)].map((m) => m[1]),
    [SHOPPING_SQL, REQUESTS_SQL]
  )
  const row = (sessions, priced, same, other, extra = {}) => ({
    period: 'current',
    section: 'all',
    label: 'All eligible',
    sessions,
    priced,
    same_home: same,
    other_home: other,
    unlinked: sessions - same - other,
    cheaper_other: 0,
    checkouts: 0,
    checkout_unlinked: 0,
    priced_booked: Math.min(priced, same + other),
    dated_views: null,
    eligible_views: null,
    ...extra,
  })
  const shot = (rows, requests = []) =>
    shoppingSchema.parse(
      shoppingCard(
        { from: '2027-01-11', to: '2027-01-17' },
        new Date('2026-12-02T00:00:00Z'),
        cards.late_pickup.normal,
        rows,
        requests
      )
    )
  cards.shopping_gap = {
    normal: shot([row(12, 0, 0, 0, { dated_views: 37, eligible_views: 15 })]),
    price: shot([
      row(20, 17, 3, 7, { cheaper_other: 6 }),
      row(6, 6, 0, 6, {
        section: 'alternative',
        label: 'Cedar to Fir | Jan 11 to 13 | party 2',
        cheaper_other: 6,
      }),
    ]),
    supply: shot(
      [],
      [
        {
          arrival: '2027-01-11',
          departure: '2027-01-13',
          party: 6,
          destination: 'Coast',
          requirements: 'pet friendly',
          requests: 11,
          zero_matches: 8,
          unknown_matches: 1,
        },
      ]
    ),
    checkout: shot([row(18, 14, 2, 1, { checkouts: 9, checkout_unlinked: 7 })]),
    reach: shot([row(20, 20, 4, 0), row(40, 40, 8, 0, { period: 'prior' })]),
    channel: shot([
      row(30, 30, 6, 0),
      row(15, 15, 5, 0, { section: 'channel', label: 'Tagged newsletter' }),
      row(15, 15, 1, 0, { section: 'channel', label: 'Tagged paid' }),
    ]),
  }
  const holdouts = JSON.parse(
    readFileSync(new URL('./booking-outcome-holdout.json', import.meta.url), 'utf8')
  )
  for (const { id, first, another, unknown } of holdouts) {
    const total = first + another + unknown
    cards.shopping_gap[id] = shot([row(total, total, first, another)])
  }
  const target = new URL('./commercial_cards.json', import.meta.url)
  const snapshot = JSON.parse(readFileSync(target, 'utf8'))
  if (process.argv.includes('--write')) {
    Object.assign(snapshot, cards)
    writeFileSync(target, JSON.stringify(snapshot, null, 2) + '\n')
  } else {
    for (const [kind, value] of Object.entries(cards))
      assert.deepEqual(snapshot[kind], value)
  }
} finally {
  await server.close()
}
