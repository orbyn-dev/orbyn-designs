# Engine diagnostics and security mail v1

[Private diagnostics](../artifacts/account-designs.html#engine-operator) is a design simulation with fictional, in-memory fixtures. The scenario selector is for review only. It never authenticates an operator or reads real data. The design creates no listener, route or grant. Reviewing these fixtures does not approve a live console.

## Private implementation boundary

Start with an authenticated operator CLI or a private local console after authorization review. Keep it off public tunnels and product dashboards. Derive identity, environment and permissions from the authenticated session. Recheck each request. A local connection, product login or support reference alone never authorizes access.

| Permission | Preview states | Allowed output |
| --- | --- | --- |
| health.read | operator-health, operator-release, operator-mail | Aggregate service status, sample age, migration readiness, worker heartbeat, compatibility with active and previous key versions, queue counts and delay. No individual requests. |
| support.read | operator-lookup, operator-result | One short-lived opaque reference bound to the current environment and purpose. Return only coarse delivery and confirmation events and a safe next step. No service health, listing or search by address. |
| Neither | operator-denied | No diagnostic data. |

Authorize and audit every health.read request as well as every support.read lookup. Fail closed on audit failure for either scope.

For support, accept a reference through private input. Keep it out of command history, URLs, analytics and logs. Audit authenticated identity, purpose, environment, time, a safe correlation identifier and outcome in the restricted audit store. Record the attempt before reading details. If auditing fails, withhold the result. Return the same generic response for unknown, expired and wrong-environment references. Close the result on session expiry, environment change or dismissal. Never render secrets, addresses, message bodies, device names, raw logs or key material. No operator mutation controls.

Keep queue status, relay response, proof validity, enrollment and encrypted key readiness separate. Relay acceptance cannot prove inbox delivery. Missing evidence stays unknown. An expired proof can follow a successful relay handoff. Show relative request, relay and proof times from recorded events. Mark unavailable times unknown. A status-only response cannot identify the Engine or client version. Show an older client only with explicit version evidence and a missing key only with an explicit key check. A healthy heartbeat alone cannot establish release readiness.

## Email handoff

Apply these proposed frames to the matching branches of Engine’s `crates/orbyn-core/src/mail/render.rs`. The existing generic email frames document older copy. Match HTML and plain text, with one purpose, one column up to 560 px, system fonts, no images or tracking, and no secret in the subject. Use the configured environment and sender. Replace staging wording consistently in production. Never use the SMTP login as display identity.

- [Sign-up](../artifacts/account-designs.html#security-signup) uses the registration code in the body only. The current lifetime is 30 minutes.
- [Device link](../artifacts/account-designs.html#security-device-link) uses the verified Account origin for that environment and the existing fragment link. Opening it only navigates to review. A signed comparison remains necessary for peer pairing.
- [Device code](../artifacts/account-designs.html#security-device-code) uses eight digits in the body and expires after ten minutes. Re-read enrollment after verification. Never represent it as MFA, key transfer or worker authorization.

The previews intentionally omit recipients, real destinations and every code. Use synthetic captures to check both formats, wrong-environment links, delayed delivery and expired proofs.
