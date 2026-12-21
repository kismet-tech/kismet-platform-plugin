import Ajv from 'ajv'
import { createAppTools } from './adapter.mjs'
export const text = { type: 'string', minLength: 1, maxLength: 180, pattern: '\\S' },
  integer = { type: 'integer', minimum: 0 },
  flag = { type: 'boolean' }
const day = { type: 'string', pattern: '^20[0-9]{2}-[0-9]{2}-[0-9]{2}$' }
const list = (items, maxItems = 100) => ({ type: 'array', items, maxItems })
const choice = (...values) => ({ type: 'string', enum: values })
const obj = (properties, optional = []) => ({
  type: 'object',
  properties,
  required: Object.keys(properties).filter((k) => !optional.includes(k)),
  additionalProperties: false,
})
const scope = { collection_slug: text },
  home = { property_slug: text, name: text, published: flag, sleeps: integer, pets: flag }
const group = { group_slug: text, name: text, kind: text, status: text }
const stay = {
  check_in: day,
  check_out: day,
  guests: { ...integer, minimum: 1, maximum: 20 },
  pets: flag,
}
const quote = {
  ...home,
  nights: integer,
  lodging_cents: integer,
  fees_cents: integer,
  tax_cents: integer,
  total_cents: integer,
  currency: choice('USD'),
}
const counts = {
  matched: integer,
  opted_in: integer,
  opted_out: integer,
  unknown: integer,
  suppressed_opt_ins: integer,
  email_reach: integer,
}
const criteria = { past_summer: flag, exclude_rebooked: flag }
const guide = choice('homes', 'guestbook', 'smart-cards', 'website')
const contract = [
  [
    'list_my_collections',
    'My collections',
    'Find the sample businesses available to this operator. Use the exact collection slug on later calls.',
    obj({ query: text }, ['query']),
    obj({ collections: list(obj({ ...scope, name: text, role: text })) }),
  ],
  [
    'get_guide',
    'Read an operator guide',
    'List supported workflows or read the current guide for homes, guestbook, Smart Cards or website setup.',
    obj({ topic: guide }, ['topic']),
    obj({ revision: text, topics: list(guide), instructions: {...text,maxLength:2048} }),
  ],
  [
    'list_properties',
    'List homes',
    'Browse homes including unpublished listings. Use published to filter and cursor for the next page.',
    obj(
      { ...scope, published: flag, cursor: text, limit: { ...integer, minimum: 1, maximum: 20 } },
      ['published', 'cursor', 'limit'],
    ),
    obj({ homes: list(obj(home)), next_cursor: text }, ['next_cursor']),
  ],
  [
    'get_property',
    'Inspect a home',
    'Check guest display name, PMS title, tagline, rooms, photos and assigned nearby places. Suggestions are separate.',
    obj({ ...scope, property_slug: text, nearby_suggestions: flag }, ['nearby_suggestions']),
    obj({
      ...home,
      pms_name: text,
      display_name: { type: ['string', 'null'] },
      tagline: { type: ['string', 'null'] },
      rooms: integer,
      rooms_without_photos: integer,
      nearby: list(text),
      suggestions: list(text),
    }),
  ],
  [
    'list_groups',
    'List saved Lines',
    'Find curated landing pages and collections of homes. Saved status alone does not prove public visibility.',
    obj(scope),
    obj({ lines: list(obj(group)) }),
  ],
  [
    'get_group',
    'Inspect a Line',
    'Read saved homes, layout, linked stories and featured places. Optionally look up nearby suggestions without assigning them.',
    obj({ ...scope, group_slug: text, location_query: text }, ['location_query']),
    obj({
      ...group,
      homes: list(text),
      layout: choice('both', 'tiles', 'map', 'none'),
      stories: list(text),
      featured_places: list(text),
      suggestions: list(text),
      public_visibility: choice('unverified'),
    }),
  ],
  [
    'search_properties',
    'Search bookable stays',
    'Find published homes bookable for the entire stay, party and pet requirements. Totals include fees and tax in USD cents.',
    obj({ ...scope, ...stay }, ['pets']),
    obj({ stays: list(obj(quote)) }),
  ],
  [
    'get_stay_quote',
    'Quote one stay',
    'Check total lodging, fees and tax in USD cents for a specific home. A quote is not a reservation.',
    obj({ ...scope, property_slug: text, ...stay }, ['pets']),
    obj({ available: flag, reason: text, quote: obj(quote) }, ['quote']),
  ],
  [
    'get_open_capacity',
    'Find open nights',
    'Count unsold home nights by weekday and home in a date range, optionally for a Line. End date is exclusive. Open nights can have stay restrictions.',
    obj({ ...scope, from: day, to: day, group_slug: text }, ['group_slug']),
    obj({
      open_home_nights: integer,
      by_home: list(obj({ property_slug: text, open_nights: integer })),
      by_weekday: list(obj({ weekday: text, open_nights: integer })),
      caution: text,
    }),
  ],
  [
    'review_saved_audience',
    'Review a saved audience',
    'Read dynamic or snapshot rules and aggregate email reach. Zero is a valid result. Leave out audience_id to list.',
    obj({ ...scope, audience_id: text }, ['audience_id']),
    obj({
      audiences: list(
        obj({
          audience_id: text,
          name: text,
          kind: choice('dynamic', 'snapshot'),
          rule: text,
          ...counts,
        }),
      ),
    }),
  ],
  [
    'preview_audience_graph',
    'Preview guestbook reach',
    'Count past summer guests with optional rebooking exclusion. Show consent and suppression separately. No contacts, save or send.',
    obj({ ...scope, name: text, filters: obj(criteria) }),
    obj({ name: text, ...counts, excluded_rebooked: integer, saved: flag }),
  ],
  [
    'get_site_installation_plan',
    'Plan a website integration',
    'Give a coding agent a TEST handoff for a site origin and framework. No site fetch, hosting, installation or key issuance.',
    obj({ ...scope, origin: text, framework: text }),
    obj({
      origin: text,
      framework: text,
      environment: choice('TEST'),
      steps: list(text),
      verified: flag,
    }),
  ],
]
export function failure(
  message = 'Check the selected collection, current IDs and required fields. No change was made.',
) {
  return { isError: true, content: [{ type: 'text', text: 'Kismet TEST · ' + message }] }
}
export function profile(services) {
  const app = createAppTools(services.apps)
  const ajv = new Ajv({ ownProperties: true, allowUnionTypes: true })
  const routes = new Map()
  const tools = contract.map(([name, title, description, inputSchema, outputSchema]) => {
    if (typeof services.core[name] !== 'function') throw Error('Missing named method ' + name)
    routes.set(name, {
      run: services.core[name],
      input: ajv.compile(inputSchema),
      output: ajv.compile(outputSchema),
    })
    return {
      name,
      title,
      description,
      inputSchema,
      outputSchema,
      annotations: {
        readOnlyHint: true,
        openWorldHint: false,
        destructiveHint: false,
        idempotentHint: true,
      },
    }
  })
  const appNames = new Set(app.tools.map((t) => t.name))
  const all = [...tools, ...app.tools]
  if (new Set(all.map((t) => t.name)).size !== all.length) throw Error('Duplicate tool')
  async function call(ctx, name, args) {
    try {
      if (!ctx || typeof ctx !== 'object' || !args || typeof args !== 'object') return failure()
      const route = routes.get(name)
      if (!route && !appNames.has(name))
        return failure('That operation is unavailable in this test.')
      if (route && !route.input(args)) return failure('Check the tool arguments and date format.')
      if (
        name !== 'list_my_collections' &&
        name !== 'get_guide' &&
        !(await services.allowed(ctx, args.collection_slug))
      )
        return failure('Collection unavailable. Check My collections.')
      if (!route) return await app.call(ctx, name, args)
      const result = await route.run(ctx, structuredClone(args))
      if (!route.output(result)) return failure('Could not verify the returned data.')
      return {
        content: [{ type: 'text', text: JSON.stringify(result) }],
        structuredContent: result,
      }
    } catch {
      return failure()
    }
  }
  return { tools: all, call }
}
