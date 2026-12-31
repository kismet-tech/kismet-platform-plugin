// Isolated TEST policy only. No HTTP listener, grants, credentials or default pins.
// verify and accept must be independent trusted server ports, never caller JSON.
const clean = (x) => typeof x === 'string' && x.length > 0 && x.length <= 2048 && !/\s/.test(x)
const shared = new Set(['kismet.travel', 'mcp.kismet.travel', 'www.kismet.travel'])
function address(raw, loopback = false) {
  if (!clean(raw)) return false
  try {
    const u = new URL(raw)
    if (
      u.username ||
      u.password ||
      u.search ||
      u.hash ||
      raw.includes('?') ||
      raw.includes('#') ||
      (u.href !== raw && u.origin !== raw) ||
      u.hostname.endsWith('.') ||
      u.hostname.includes('*')
    )
      return false
    if (u.protocol === 'http:')
      return loopback && u.hostname === '127.0.0.1' && !!u.port && u.pathname !== '/'
    return u.protocol === 'https:' && !u.port && !shared.has(u.hostname)
  } catch {
    return false
  }
}
function requirePolicy(ok) {
  if (!ok) throw new Error('Invalid isolated TEST authorization configuration')
}
export function createRouteCheck({ issuer, resource, scope, clients, verify, accept }) {
  requirePolicy(address(issuer) && address(resource) && new URL(resource).pathname === '/user-mcp')
  requirePolicy(scope === 'smart-cards:test')
  requirePolicy(
    typeof verify === 'function' &&
      typeof accept === 'function' &&
      Array.isArray(clients) &&
      clients.length === 2,
  )
  const pins = new Map()
  const hosts = new Set(),
    redirects = new Set()
  for (const client of clients) {
    const { host, clientId, redirectUri } = client || {}
    requirePolicy(
      ['chat', 'coding'].includes(host) &&
        clean(clientId) &&
        !clientId.includes('*') &&
        address(redirectUri, host === 'coding') &&
        !pins.has(clientId) &&
        !hosts.has(host) &&
        !redirects.has(redirectUri),
    )
    hosts.add(host)
    redirects.add(redirectUri)
    pins.set(clientId, redirectUri)
  }
  // The verified assertion uses epoch seconds. Never accept a browser transaction's
  // millisecond deadline or a full OAuth grant lifetime as assertion freshness.
  const fresh = (p) => {
    const now = Math.floor(Date.now() / 1000)
    return Number.isSafeInteger(p.expiresAt) && p.expiresAt > now && p.expiresAt <= now + 60
  }
  return async function getVerifiedContext(extra) {
    try {
      const verified = await verify(extra)
      if (!verified || typeof verified !== 'object') return null
      const proof = Object.freeze({ ...verified })
      if (
        proof.issuer !== issuer ||
        proof.resource !== resource ||
        proof.scope !== scope ||
        !pins.has(proof.clientId) ||
        pins.get(proof.clientId) !== proof.redirectUri ||
        proof.environment !== 'TEST' ||
        proof.approved !== true ||
        !fresh(proof) ||
        !clean(proof.subject) ||
        !clean(proof.grantId) ||
        !proof.context ||
        typeof proof.context !== 'object' ||
        Array.isArray(proof.context)
      )
        return null
      if ((await accept(proof)) !== true || !fresh(proof)) return null
      return proof.context
    } catch {
      return null
    }
  }
}
