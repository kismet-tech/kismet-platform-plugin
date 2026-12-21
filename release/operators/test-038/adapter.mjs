// Isolated TEST profile. The service owns fresh authorization, review binding and receipt storage.
import { createHash } from 'node:crypto'
import Ajv from 'ajv'
const literal = (value) => ({ type: typeof value, const: value })
const str = (maxLength = 180) => ({ type: 'string', minLength: 1, maxLength, pattern: '\\S' })
const uuid = { ...str(36), pattern: '^[a-fA-F0-9]{8}-(?:[a-fA-F0-9]{4}-){3}[a-fA-F0-9]{12}$' }
const obj = (properties, optional = []) => ({
  type: 'object',
  properties,
  required: Object.keys(properties).filter((k) => !optional.includes(k)),
  additionalProperties: false,
})
const array = (items, maxItems = 100) => ({ type: 'array', items, maxItems })
const base = {
  collection_slug: { ...str(100), pattern: '^[a-z0-9][a-z0-9-]*$' },
  environment: literal('TEST'),
}
const app = literal('smart-cards'),
  release = literal('0.6.0')
const target = { ...base, app },
  pin = { installation_id: uuid, release }
const bound = { ...target, ...pin }
const placement = {
  placement_id: literal('homepage'),
  revision: { type: 'integer', minimum: 0, maximum: 2147483647 },
}
const identity = { app, name: str(), release, installed: { type: 'boolean' } }
const skill = obj({
  id: literal('smart-cards'),
  sha256: { type: 'string', pattern: '^[a-f0-9]{64}$' },
  markdown: str(32768),
})
const order = { ...array(uuid), uniqueItems: true }
const definitions = [
  [
    'find_apps',
    'findApps',
    'Find apps',
    'Find an eligible TEST app by goal, such as reordering featured homes. Never sends a request.',
    obj({ ...base, query: str(300) }),
    obj({ apps: array(obj(identity), 1) }),
  ],
  [
    'get_app',
    'getApp',
    'Check Smart Cards',
    'Check installation status and your own pending request ID before requesting access. Supply both installation_id and release to read the authorized installed skill. Refresh after approval or removal.',
    obj({ ...bound }, Object.keys(pin)),
    obj(
      {
        ...identity,
        installation_id: uuid,
        pending_request_id: uuid,
        skill,
        tools: array(str(90), 30),
      },
      ['installation_id', 'pending_request_id', 'skill', 'tools'],
    ),
  ],
  [
    'review_app_installation',
    'reviewAppInstallation',
    'Review Smart Cards access',
    'Show the TEST release and permissions for owner review. No install or request.',
    obj(target),
    obj({
      app,
      release,
      review_id: uuid,
      permissions: array(str(), 50),
      installed: literal(false),
    }),
  ],
  [
    'request_app_installation',
    'requestAppInstallation',
    'Request Smart Cards installation',
    'Only after explicit confirmation, request owner approval for the exact review. Reuse request_id for retries. Pending does not grant access.',
    obj({ ...target, review_id: uuid, confirm: literal(true), request_id: uuid }),
    obj({ request_id: uuid, installed: literal(false), status: literal('pending_owner_approval') }),
  ],
  [
    'list_smart_cards_placements',
    'listSmartCardsPlacements',
    'List featured homes',
    'See the current homepage carousel, available home IDs and revision for an authorized TEST installation.',
    obj(bound),
    obj({
      placements: array(
        obj({ ...placement, homes: array(obj({ home_id: uuid, name: str(300) })) }),
        1,
      ),
    }),
  ],
  [
    'preview_smart_cards_move',
    'previewSmartCardsMove',
    'Preview a featured home move',
    'Show before and after moving a home in the current carousel. Position 1 is first. No save or publication.',
    obj({
      ...bound,
      ...placement,
      home_id: uuid,
      position: { type: 'integer', minimum: 1, maximum: 100 },
    }),
    obj({ ...placement, before: order, after: order, changed: literal(false) }),
  ],
  [
    'compare_smart_cards_order',
    'compareSmartCardsOrder',
    'Compare draft and published order',
    'Compare existing draft and published carousel orders at this revision. A hypothetical preview does not change either order.',
    obj({ ...bound, ...placement }),
    obj({ ...placement, draft: order, published: order }),
  ],
]

function failure() {
  return {
    isError: true,
    content: [
      {
        type: 'text',
        text: 'Could not verify this TEST result. Check access, installation and revision. For a pending request, check status before retrying with the same request ID.',
      },
    ],
  }
}
function consistent(name, a, r) {
  if (name === 'get_app') {
    if (r.installed && r.pending_request_id) return false
    if (r.installed !== Boolean(r.installation_id) || (!r.installed && r.tools?.length))
      return false
    if (!a.installation_id) return !r.skill
    return (
      r.installed &&
      r.installation_id === a.installation_id &&
      r.skill &&
      createHash('sha256').update(r.skill.markdown).digest('hex') === r.skill.sha256
    )
  }
  if (name === 'request_app_installation') return r.request_id === a.request_id
  if (a.placement_id && (r.placement_id !== a.placement_id || r.revision !== a.revision))
    return false
  if (name === 'preview_smart_cards_move') {
    if (!r.before.includes(a.home_id) || a.position > r.before.length) return false
    const expected = r.before.filter((id) => id !== a.home_id)
    expected.splice(a.position - 1, 0, a.home_id)
    return JSON.stringify(expected) === JSON.stringify(r.after)
  }
  return true
}
function describe(name, r) {
  switch (name) {
    case 'find_apps':
      return (
        r.apps
          .map(
            (a) =>
              a.name + ' (' + a.app + ') ' + (a.installed ? 'installed' : 'available for review'),
          )
          .join(', ') || 'No eligible TEST apps found.'
      )
    case 'get_app':
      return (
        r.name +
        ' ' +
        r.release +
        (r.installed
          ? ' installed in TEST. Installation ' + r.installation_id + '.'
          : r.pending_request_id
            ? ' is not installed. Request ' +
              r.pending_request_id +
              ' is pending owner approval. Do not request again.'
            : ' is not installed. Owner approval required.') +
        (r.skill ? '\n' + r.skill.markdown : '')
      )
    case 'review_app_installation':
      return (
        'Review ' +
        r.review_id +
        '. Smart Cards ' +
        r.release +
        ' requests ' +
        (r.permissions.join(', ') || 'no additional permissions') +
        '. Confirm before requesting owner approval.'
      )
    case 'request_app_installation':
      return 'Request ' + r.request_id + ' is pending owner approval. No access granted.'
    case 'list_smart_cards_placements':
      return (
        r.placements
          .map(
            (p) =>
              p.placement_id +
              ' revision ' +
              p.revision +
              ': ' +
              p.homes.map((h) => h.name + ' (' + h.home_id + ')').join(', '),
          )
          .join('\n') || 'No eligible placements.'
      )
    case 'preview_smart_cards_move':
      return (
        'Preview only. No changes saved or published. Before: ' +
        r.before.join(', ') +
        '. After: ' +
        r.after.join(', ')
      )
    case 'compare_smart_cards_order':
      return 'Existing draft: ' + r.draft.join(', ') + '. Published: ' + r.published.join(', ')
  }
}
export function createAppTools(service) {
  const ajv = new Ajv({ ownProperties: true, coerceTypes: false, removeAdditional: false })
  const routes = new Map()
  const tools = definitions.map(([name, method, title, description, inputSchema, outputSchema]) => {
    if (typeof service[method] !== 'function') throw new Error('Missing TEST method ' + method)
    routes.set(name, {
      run: service[method].bind(service),
      input: ajv.compile(inputSchema),
      output: ajv.compile(outputSchema),
    })
    const readOnlyHint = name !== 'request_app_installation'
    return {
      name,
      title,
      description,
      inputSchema,
      outputSchema,
      annotations: {
        readOnlyHint,
        destructiveHint: false,
        idempotentHint: true,
        openWorldHint: false,
      },
    }
  })
  async function call(context, name, args) {
    try {
      const route = routes.get(name)
      if (!context || typeof context !== 'object' || !route || !route.input(args)) return failure()
      if (name === 'get_app' && 'release' in args !== 'installation_id' in args) return failure()
      const result = structuredClone(await route.run(context, structuredClone(args)))
      if (!route.output(result) || !consistent(name, args, result)) return failure()
      return {
        content: [{ type: 'text', text: describe(name, result) }],
        structuredContent: result,
      }
    } catch {
      return failure()
    }
  }
  return { tools: structuredClone(tools), call }
}
export function installedTask(name) {
  return [
    'list_smart_cards_placements',
    'preview_smart_cards_move',
    'compare_smart_cards_order',
  ].includes(name)
}
export async function eligible(check, ctx, scope) {
  try {
    return typeof check === 'function' && (await check(ctx, scope)) === true
  } catch {
    return false
  }
}
export function registerAppTools(
  server,
  { ListToolsRequestSchema, CallToolRequestSchema },
  service,
  getVerifiedContext,
  hasInstalledAccess,
) {
  const profile = createAppTools(service)
  server.setRequestHandler(ListToolsRequestSchema, async (_req, extra) => {
    try {
      const ctx = await getVerifiedContext(extra)
      if (!ctx || typeof ctx !== 'object') return { tools: [] }
      const active = await eligible(hasInstalledAccess, ctx, undefined)
      return {
        tools: structuredClone(profile.tools.filter((t) => active || !installedTask(t.name))),
      }
    } catch {
      return { tools: [] }
    }
  })
  server.setRequestHandler(CallToolRequestSchema, async ({ params }, extra) => {
    try {
      const ctx = await getVerifiedContext(extra)
      if (!ctx || typeof ctx !== 'object') return failure()
      if (
        (installedTask(params.name) ||
          (params.name === 'get_app' && params.arguments?.installation_id)) &&
        (!params.arguments?.collection_slug ||
          !(await eligible(hasInstalledAccess, ctx, params.arguments.collection_slug)))
      )
        return failure()
      return await profile.call(ctx, params.name, params.arguments)
    } catch {
      return failure()
    }
  })
  return profile
}
