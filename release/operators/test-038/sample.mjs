import { randomUUID, createHash } from 'node:crypto'
const catalog = [
  { collection_slug: 'tidewren-demo', name: 'Tidewren Demo', role: 'Sample operator' },
  { collection_slug: 'harbor-demo', name: 'Harbor Demo', role: 'Sample operator' },
]
const inventory = [
  { property_slug: 'juniper', name: 'Juniper Cottage', published: true, sleeps: 4, pets: true },
  { property_slug: 'spruce', name: 'Spruce Lodge', published: true, sleeps: 6, pets: false },
  { property_slug: 'cove', name: 'Cove Studio', published: false, sleeps: 2, pets: false },
]
const lines = [
  { group_slug: 'shore', name: 'At the shore', kind: 'DESTINATION', status: 'saved' },
  { group_slug: 'winter', name: 'Winter weekends', kind: 'THEME', status: 'saved' },
]
const guides = {
  homes:
    'Check the display name, PMS title, tagline, room coverage, featured places and saved Lines. Suggestions require review. A saved Line does not establish publication.',
  guestbook:
    'Choose a rule and separate matched guests, opt-ins, opt-outs, unknown consent and suppression. Email reach already excludes suppressed opt-ins. Never claim a send.',
  website:
    'Collect the site origin and framework. Hand the TEST plan to the site builder. Check human search, agent search and quote parity independently before reporting success.',
  'smart-cards':
    'Check the installation for this collection. Read the current placement revision, identify the home, then show a hypothetical one-based move. Compare actual draft and published order separately. Do not infer a save.',
}
const venues = ['Lighthouse Beach', 'Harbor Museum']
function days(from, to) {
  const a = Date.parse(from),
    b = Date.parse(to)
  if (
    !Number.isFinite(a) ||
    !Number.isFinite(b) ||
    new Date(a).toISOString().slice(0, 10) !== from ||
    new Date(b).toISOString().slice(0, 10) !== to ||
    a >= b ||
    b - a > 90 * 86400000
  )
    throw Error('dates')
  return Array.from({ length: (b - a) / 86400000 }, (_, i) => new Date(a + i * 86400000))
}
function open(h, d) {
  return (
    h.published &&
    (h.property_slug === 'juniper' ? d.getUTCDate() % 7 !== 0 : d.getUTCDate() % 5 !== 0)
  )
}
function quote(h, a) {
  const dates = days(a.check_in, a.check_out)
  if (
    !h.published ||
    a.guests > h.sleeps ||
    (a.pets && !h.pets) ||
    !dates.every((d) => open(h, d)) ||
    dates.length < 2
  )
    return null
  const lodging_cents = (h.property_slug === 'juniper' ? 14500 : 22500) * dates.length
  const fees_cents = 6000,
    tax_cents = Math.round((lodging_cents + fees_cents) * 0.1)
  return {
    ...h,
    nights: dates.length,
    lodging_cents,
    fees_cents,
    tax_cents,
    total_cents: lodging_cents + fees_cents + tax_cents,
    currency: 'USD',
  }
}
const people = Array.from({ length: 20 }, (_, i) => ({
  summer: i < 16,
  rebooked: i % 4 === 0,
  consent: i < 10 ? 'yes' : i < 14 ? 'no' : 'unknown',
  suppressed: [2, 6].includes(i),
}))
function audience(filters) {
  const pool = people.filter((p) => !filters.past_summer || p.summer)
  const group = pool.filter((p) => !filters.exclude_rebooked || !p.rebooked)
  const opted_in = group.filter((p) => p.consent === 'yes').length,
    suppressed_opt_ins = group.filter((p) => p.consent === 'yes' && p.suppressed).length
  return {
    matched: group.length,
    opted_in,
    opted_out: group.filter((p) => p.consent === 'no').length,
    unknown: group.filter((p) => p.consent === 'unknown').length,
    suppressed_opt_ins,
    email_reach: opted_in - suppressed_opt_ins,
  }
}
const audiences = [
  {
    audience_id: 'summer',
    name: 'Summer guests to invite back',
    kind: 'dynamic',
    rule: 'Stayed last summer and have not rebooked',
    ...audience({ past_summer: true, exclude_rebooked: true }),
  },
  {
    audience_id: 'archived',
    name: 'Historical inquiries',
    kind: 'snapshot',
    rule: 'Frozen at import',
    matched: 6,
    opted_in: 1,
    opted_out: 2,
    unknown: 3,
    suppressed_opt_ins: 1,
    email_reach: 0,
  },
]
const byId = (list, key, value) => {
  const found = list.find((x) => x[key] === value)
  if (!found) throw Error('unavailable')
  return found
}
export function sample() {
  const context = Object.freeze({ mode: 'local-test' })
  const homes = (a) =>
    a.collection_slug === 'tidewren-demo'
      ? inventory
      : inventory
          .slice(0, 1)
          .map((h) => ({ ...h, name: 'Harbor Bungalow', property_slug: 'harbor' }))
  const core = {
    list_my_collections: (_, a) => ({
      collections: catalog.filter(
        (c) =>
          c.name.toLowerCase().includes((a.query || '').toLowerCase()) ||
          c.collection_slug.includes(a.query || ''),
      ),
    }),
    get_guide: (_, a) => ({
      revision: '0.3.8',
      topics: Object.keys(guides),
      instructions: a.topic ? guides[a.topic] : 'Select a topic for the current TEST instructions.',
    }),
    list_properties: (_, a) => {
      const items = homes(a).filter(
          (h) => a.published === undefined || a.published === h.published,
        ),
        limit = a.limit ?? 20
      const offset = a.cursor ? items.findIndex((h) => h.property_slug === a.cursor) : 0
      if (offset < 0) throw Error('cursor')
      return {
        homes: items.slice(offset, offset + limit),
        ...(items[offset + limit] && { next_cursor: items[offset + limit].property_slug }),
      }
    },
    get_property: (_, a) => {
      const h = byId(homes(a), 'property_slug', a.property_slug)
      return {
        ...h,
        pms_name: 'Unit ' + h.property_slug.toUpperCase(),
        display_name: h.published ? h.name : null,
        tagline: h.published ? 'A stay by the shore' : null,
        rooms: h.sleeps / 2,
        rooms_without_photos: h.published ? 0 : 1,
        nearby: h.published ? [venues[0]] : [],
        suggestions: a.nearby_suggestions ? [venues[1]] : [],
      }
    },
    list_groups: (_, a) => ({ lines: a.collection_slug === 'tidewren-demo' ? lines : [] }),
    get_group: (_, a) => {
      if (a.collection_slug !== 'tidewren-demo') throw Error('line')
      const line = byId(lines, 'group_slug', a.group_slug),
        shore = line.group_slug === 'shore'
      return {
        ...line,
        homes: shore ? ['juniper', 'spruce'] : ['spruce'],
        layout: shore ? 'both' : 'none',
        featured_places: shore ? [venues[0]] : [],
        stories: shore ? ['Morning at Lighthouse Beach'] : [],
        suggestions: a.location_query
          ? venues.filter((v) => v.toLowerCase().includes(a.location_query.toLowerCase()))
          : [],
        public_visibility: 'unverified',
      }
    },
    search_properties: (_, a) => ({
      stays: homes(a)
        .map((h) => quote(h, a))
        .filter(Boolean),
    }),
    get_stay_quote: (_, a) => {
      const q = quote(byId(homes(a), 'property_slug', a.property_slug), a)
      return q
        ? { available: true, reason: 'Sample quote only', quote: q }
        : { available: false, reason: 'Check availability, capacity, pets and two-night minimum' }
    },
    get_open_capacity: (_, a) => {
      const dates = days(a.from, a.to)
      const line = a.group_slug ? core.get_group(_, a).homes : null
      const set = homes(a).filter((h) => h.published && (!line || line.includes(h.property_slug)))
      const by_home = set.map((h) => ({
        property_slug: h.property_slug,
        open_nights: dates.filter((d) => open(h, d)).length,
      }))
      const by_weekday = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].map((weekday, i) => ({
        weekday,
        open_nights: dates
          .filter((d) => d.getUTCDay() === i)
          .reduce((n, d) => n + set.filter((h) => open(h, d)).length, 0),
      }))
      return {
        by_home,
        by_weekday,
        open_home_nights: by_home.reduce((n, h) => n + h.open_nights, 0),
        caution: 'Open nights may be isolated. Verify a full stay. No demand history.',
      }
    },
    review_saved_audience: (_, a) => {
      const all = a.collection_slug === 'tidewren-demo' ? audiences : []
      return { audiences: a.audience_id ? [byId(all, 'audience_id', a.audience_id)] : all }
    },
    preview_audience_graph: (_, a) => {
      if (a.collection_slug !== 'tidewren-demo') throw Error('module')
      const counts = audience(a.filters)
      return {
        name: a.name,
        ...counts,
        excluded_rebooked:
          audience({ ...a.filters, exclude_rebooked: false }).matched - counts.matched,
        saved: false,
      }
    },
    get_site_installation_plan: (_, a) => {
      const u = new URL(a.origin)
      if (u.protocol !== 'https:' || u.origin !== a.origin || u.port) throw Error('origin')
      return {
        ...{ origin: u.origin, framework: a.framework },
        environment: 'TEST',
        steps: [
          'Confirm the TEST installation and approved origin. Use a server-side secret store. Never share a key here.',
          'Use the Kismet Developer integration plan for agent-discoverability and booking. Check availability and an all-in quote for identical dates and guests.',
          'Verify checkout in TEST and compare visible listing, structured data and agent results. Do not publish.',
        ],
        verified: false,
      }
    },
  }
  const identity = { app: 'smart-cards', release: '0.6.0', name: 'Smart Cards' },
    installation_id = randomUUID()
  const markdown = guides['smart-cards'],
    skill = {
      id: 'smart-cards',
      markdown,
      sha256: createHash('sha256').update(markdown).digest('hex'),
    }
  const cards = inventory
    .slice(0, 2)
    .reverse()
    .map((h) => ({ name: h.name, home_id: randomUUID() }))
  const placement = { placement_id: 'homepage', revision: 4 }
  const original = cards.map((h) => h.home_id)
  const receipts = new Map()
  let review,
    installed = true
  function allowed(ctx, slug) {
    return ctx === context && catalog.some((c) => c.collection_slug === slug)
  }
  function active(ctx, slug) {
    return ctx === context && installed && (slug === undefined || slug === 'tidewren-demo')
  }
  function check(ctx, a) {
    if (
      !active(ctx, a.collection_slug) ||
      a.installation_id !== installation_id ||
      a.release !== identity.release ||
      ('revision' in a && a.revision !== placement.revision)
    )
      throw Error('stale')
  }
  const apps = {
    findApps(ctx, a) {
      return {
        apps: /smart|cards?|carousel|featured|highlight|home|order|first|placement|app|showcase/i.test(
          a.query,
        )
          ? [{ ...identity, installed: active(ctx, a.collection_slug) }]
          : [],
      }
    },
    getApp(ctx, a) {
      if (a.installation_id) check(ctx, a)
      const on = active(ctx, a.collection_slug)
      return {
        ...identity,
        installed: on,
        ...(on && { installation_id }),
        ...(ctx === context &&
          a.collection_slug === 'harbor-demo' &&
          receipts.size && { pending_request_id: receipts.keys().next().value }),
        ...(a.installation_id && { skill }),
      }
    },
    reviewAppInstallation(ctx, a) {
      if (active(ctx, a.collection_slug) || a.collection_slug !== 'harbor-demo')
        throw Error('ineligible')
      if (!review || review.expires <= Date.now())
        review = { id: randomUUID(), expires: Date.now() + 300000 }
      return {
        app: identity.app,
        release: identity.release,
        installed: false,
        permissions: ['vacation_rentals.read', 'rates.read'],
        review_id: review.id,
      }
    },
    requestAppInstallation(ctx, a) {
      if (
        ctx !== context ||
        a.collection_slug !== 'harbor-demo' ||
        !review ||
        review.id !== a.review_id ||
        review.expires <= Date.now() ||
        a.confirm !== true
      )
        throw Error('review')
      if (receipts.size && !receipts.has(a.request_id)) throw Error('already pending')
      const result = {
        request_id: a.request_id,
        installed: false,
        status: 'pending_owner_approval',
      }
      receipts.set(a.request_id, result)
      return result
    },
    listSmartCardsPlacements(ctx, a) {
      check(ctx, a)
      return { placements: [{ ...placement, homes: cards }] }
    },
    previewSmartCardsMove(ctx, a) {
      check(ctx, a)
      if (!original.includes(a.home_id) || a.position > original.length) throw Error('move')
      const after = original.filter((id) => id !== a.home_id)
      after.splice(a.position - 1, 0, a.home_id)
      return { ...placement, before: original, after, changed: false }
    },
    compareSmartCardsOrder(ctx, a) {
      check(ctx, a)
      return { ...placement, draft: original, published: original }
    },
  }
  return {
    core,
    apps,
    allowed,
    active,
    context,
    revoke: () => {
      installed = false
    },
    pending: () => receipts.size,
  }
}
