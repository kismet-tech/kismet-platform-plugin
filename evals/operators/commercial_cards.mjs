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
  const { pickupCard, feeCard, pickupSchema, feeSchema } =
    await load('commercial')
  const { PICKUP_SQL, FEE_SQL } = await load('commercial-sql')
  const ref = readFileSync(
    new URL(
      '../../plugins/kismet-operators/skills/kismet-generate-demand/references/commercial-glimpses.md',
      import.meta.url
    ),
    'utf8'
  )
  assert.deepEqual(
    [...ref.matchAll(/```sql\n([\s\S]*?)\n```/g)].map((m) => m[1]),
    [PICKUP_SQL, FEE_SQL]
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
  const fee = (currency, ota, matched, delta, groups) => ({
    currency,
    ota_stays: ota,
    ota_known: ota,
    recorded_ota_fee_cents: ota * 13500,
    matched_ota_stays: matched,
    matched_strata: groups,
    fee_difference_per_matched_ota_stay_cents: delta,
  })
  const makeFee = (...rows) =>
    feeSchema.parse(feeCard({ from: '2026-09-01', to: '2026-11-30' }, rows))
  const usd = fee('USD', 120, 90, 6000, 15)
  const scenario = (row, cost) =>
    feeSchema.parse(
      feeCard({ from: '2026-09-01', to: '2026-11-30' }, [row], {
        offer_cost: cost,
        currency: 'USD',
      })
    )
  const cards = {
    late_pickup: {
      normal: makePickup(60, 48, [12, 23, 30]),
      thin: makePickup(60, 0, [0, 0, 0]),
      full: makePickup(0, 0, []),
    },
    direct_fee_room: {
      normal: makeFee(usd),
      normal_30: scenario(usd, 30),
      normal_75: scenario(usd, 75),
      negative_10: scenario(fee('USD', 100, 82, -1500, 9), 10),
      thin: makeFee(fee('USD', 240, 4, 12000, 1)),
      none: makeFee(fee('USD', 60, 0, null, 0)),
      negative: makeFee(fee('USD', 100, 82, -1500, 9)),
      mixed: makeFee(usd, fee('EUR', 56, 39, 4000, 6)),
    },
  }
  const target = new URL('./commercial_cards.json', import.meta.url)
  const content = JSON.stringify(cards, null, 2) + '\n'
  if (process.argv.includes('--write')) writeFileSync(target, content)
  else assert.equal(readFileSync(target, 'utf8'), content)
} finally {
  await server.close()
}
