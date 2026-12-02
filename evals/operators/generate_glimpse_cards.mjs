// Build the offline evidence from the same functions Sonny uses. Only synthetic inputs.
import assert from 'node:assert/strict'
import { readFileSync, writeFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

const root = resolve(process.argv[2])
const requirePlatform = createRequire(resolve(root, 'package.json'))
const { createServer } = await import(
  pathToFileURL(requirePlatform.resolve('vite'))
)
const server = await createServer({
  root,
  configFile: false,
  resolve: { alias: { '@': root } },
  server: { middlewareMode: true, hmr: false, ws: false, watch: null },
  appType: 'custom',
})
try {
  const load = (name) =>
    server.ssrLoadModule('/lib/account/agent-chat/glances/' + name + '.ts')
  const { campaignJourneyCard } = await load('campaign-journeys')
  const { computeMetaResults } = await load('meta-results')
  const { computeWebTraffic } = await load('web-traffic')
  const { priceCard, AI_PRICE_SQL } = await load('ai-price-coverage')
  const { liveGlanceSchema } = await load('payloads')
  const guide = readFileSync(
    new URL(
      '../../plugins/kismet-operators/skills/kismet-analyze-journeys/references/ai-price-coverage.md',
      import.meta.url
    ),
    'utf8'
  )
  assert.equal(guide.split('```sql\n')[1].split('\n```')[0], AI_PRICE_SQL)
  const now = new Date('2026-11-30T23:59:59Z')
  function journey(name, status, counts, id) {
    const fields = [
      'clickers',
      'linkedClickers',
      'unlinkedClickers',
      'sessions',
      'productDetailViews',
      'datedBrowsing',
      'datedSearches',
      'checkoutPageVisits',
      'bookingIntentSignals',
      'bookingEngineQuotes',
    ]
    return campaignJourneyCard({
      campaign: { id, name, status },
      truncated: false,
      journeys: {
        ...Object.fromEntries(fields.map((k, i) => [k, counts[i]])),
        windowDaysAfterClick: 7,
        topViewedProducts: [],
        asOf: now.toISOString(),
        basis:
          'Distinct clicked recipient links with observed activity. A forwarded link can represent another browser. Metrics overlap. Dated browsing includes prefilled dates. Dated searches count recorded asks with an explicit date range. Intent includes a booking CTA. Neither intent nor visiting checkout proves a reservation. Unlinked activity is unknown.',
      },
    })
  }
  function web(current, delta, revenue, revenueDelta) {
    return computeWebTraffic(
      {
        period: { days: 30 },
        stages: [
          { name: 'Visited', value: current, delta, status: 'confirmed' },
          {
            name: 'Revenue',
            value: revenue,
            isCurrency: true,
            delta: revenueDelta ?? 0,
            deltaAvailable: revenueDelta !== null,
            status: 'confirmed',
          },
        ],
      },
      { days: 30 },
      now
    )
  }
  const meta = (byCampaign, spendUsd, receipts = {}) =>
    computeMetaResults(
      { metrics: { spendUsd } },
      { byCampaign, ...receipts },
      { days: 30 },
      now
    )
  const campaign = (
    i,
    clickPurchases,
    viewPurchases,
    clickValueUsd,
    viewValueUsd
  ) => ({
    campaignId: String(i),
    campaignName: 'Campaign ' + i,
    metaReported: {
      clickPurchases,
      viewPurchases,
      clickValueUsd,
      viewValueUsd,
    },
  })
  const price = (all, priced, pct) =>
    priceCard(
      {
        property_exposures: all,
        dated_price_exposures: priced,
        dated_price_pct: pct,
      },
      new Date('2026-12-01T00:00:00Z'),
      { months: 1 }
    )
  const cards = {
    campaign_journeys: {
      'harbor walk': journey(
        'Harbor Walk',
        'SENT',
        [40, 30, 10, 52, 19, 8, 3, 2, 1, 1],
        '00000000-0000-4000-8000-000000000001'
      ),
      'ridge walk': journey(
        'Ridge Walk',
        'EXPIRED',
        Array(10).fill(0),
        '00000000-0000-4000-8000-000000000002'
      ),
    },
    meta_results: {
      normal: meta([campaign(1, 5, 3, 1800, 700)], 400),
      many: meta(
        Array.from({ length: 14 }, (_, i) => campaign(i, 1, 2, 100, 50)),
        200,
        { receiptMatchedBookings: 4, clickBookings: 3, viewBookings: 1 }
      ),
    },
    web_traffic: {
      normal: web(150, 30, 80000, null),
      decline: web(60, -20, 50000, 0),
    },
    ai_price_coverage: {
      normal: price(80, 20, 25),
      empty: price(0, 0, null),
      unpriced: price(35, 0, 0),
    },
  }
  for (const scenarios of Object.values(cards))
    for (const card of Object.values(scenarios)) liveGlanceSchema.parse(card)
  const snapshot = new URL('./glimpse_cards.json', import.meta.url)
  const body = JSON.stringify(cards, null, 2) + '\n'
  if (process.argv.includes('--write')) writeFileSync(snapshot, body)
  else assert.equal(readFileSync(snapshot, 'utf8'), body)
} finally {
  await server.close()
}
