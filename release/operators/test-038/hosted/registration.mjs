// Offline contract check only. No discovery fetch, login, registration or issuer defaults.
// Pass approved pins independently of the observed host configuration.
import { createRouteCheck } from './route-check.mjs'

const scope = 'smart-cards:test'
const claude = 'https://claude.ai/api/mcp/auth_callback'
const companion = 'http://127.0.0.1:4211/oauth/callback'
const single = (a, v) => Array.isArray(a) && a.length === 1 && a[0] === v
const includes = (a, v) => Array.isArray(a) && a.includes(v)
function check(ok, message) {
  if (!ok) throw Error('Smart Cards TEST: ' + message)
}
export const testClients = Object.freeze([
  Object.freeze({
    host: 'chat',
    platform: 'claude',
    clientId: 'kismet-smart-cards-claude-test',
    redirectUri: claude,
  }),
  Object.freeze({
    host: 'coding',
    platform: 'companion',
    clientId: 'kismet-smart-cards-coding-test',
    redirectUri: companion,
  }),
])
export function verifyRegistration(pins, observed) {
  const { resource, issuer } = pins
  const { protectedResource: pr, serverMetadata: as, registrations } = observed
  check(
    pins.clients === undefined && pins.scope === undefined,
    'client and scope overrides forbidden',
  )
  check(
    observed.status === 401 &&
      observed.challengeScope === scope &&
      observed.resourceMetadataUrl ===
        new URL(resource).origin + '/.well-known/oauth-protected-resource/user-mcp',
    'missing resource challenge',
  )
  check(
    new URL(issuer).origin === issuer && new URL(resource).origin !== issuer,
    'require distinct approved origins',
  )
  check(
    pr.resource === resource &&
      single(pr.authorization_servers, issuer) &&
      single(pr.scopes_supported, scope),
    'protected resource mismatch',
  )
  check(
    as.issuer === issuer &&
      single(as.code_challenge_methods_supported, 'S256') &&
      includes(as.response_types_supported, 'code') &&
      includes(as.token_endpoint_auth_methods_supported, 'none'),
    'issuer or public client mismatch',
  )
  for (const key of ['authorization_endpoint', 'token_endpoint']) {
    const url = new URL(as[key])
    check(
      url.origin === issuer &&
        url.href === as[key] &&
        url.pathname !== '/' &&
        !url.search &&
        !url.hash &&
        !url.username &&
        !url.password &&
        as[key] === pins[key],
      'endpoint not pinned',
    )
  }
  check(as.authorization_endpoint !== as.token_endpoint, 'endpoint collision')
  check(Array.isArray(registrations) && registrations.length === 2, 'expected paired clients')
  const bound = testClients.map((pin) => {
    const reg = registrations.find((r) => r.client_id === pin.clientId)
    check(
      reg &&
        reg.platform === pin.platform &&
        reg.token_endpoint_auth_method === 'none' &&
        single(reg.redirect_uris, pin.redirectUri) &&
        single(reg.grant_types, 'authorization_code') &&
        reg.scope === scope &&
        reg.resource === resource,
      'client record differs from the approved pair',
    )
    const redirectUri = pin.redirectUri
    check(
      reg.runtimeRedirectUri === undefined || reg.runtimeRedirectUri === redirectUri,
      'runtime redirect mismatch',
    )
    return Object.freeze({ host: pin.host, clientId: pin.clientId, redirectUri })
  })
  const result = Object.freeze({ resource, issuer, scope, clients: Object.freeze(bound) })
  // Reuse the same URL, host and client constraints as the request gate.
  createRouteCheck({ ...result, verify: () => null, accept: () => false })
  return result
}
