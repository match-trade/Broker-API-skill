# Troubleshooting (decision trees)

Ordered by how often they bite. Each: **symptom → discriminating check → fix.**

## 1. `401 Unauthorized`
- **Check the body.** JSON `{detail:"Authorization information is missing or invalid."}`
  → it reached the API and rejected the token.
- Fixes: header must be exactly `Authorization: Bearer <token>` (scheme + space);
  token not revoked; you're using the token for the **right environment** (a demo
  token won't work on a production host and vice-versa); request is over **HTTPS**.

## 2. `403 Forbidden` — JSON vs HTML matters
- **JSON body** (`{detail:"Access denied."}`) → application-level: your token is
  valid but lacks the permission/scope. Common cause: **Prediction Market**
  endpoints need a dedicated permission. Also check you're hitting your own
  broker's host.
- **HTML body / no JSON** → you were blocked **before** the API (network proxy,
  WAF, IP/geo restriction). This is **not** a token problem — fix connectivity /
  ask to be allow-listed; don't keep regenerating tokens.

## 3. `400 Bad Request` on create/update
- Read `detail` — it names the problem. Frequent ones:
  - **Missing `version`** on `PATCH /v1/trading-accounts/{login}` → include the
    current version (see §6).
  - **Unknown `group`** on trading-account create → validate against
    `GET /v1/group-names` first.
  - **Bad enum value** → use the exact strings in `enums.md` (e.g. `DEMO` not
    `demo`; `accessRightsFilter` not `accessRights`).
  - **Invalid `country`** → must be ISO 3166-1 alpha-2 (`PL`, `GB`, `US`).
  - **Weak password** → 8+ chars with upper, lower, digit.
  - **Candles**: use `size` (0–1000), not `amount`; bounded `from`/`to`.

## 4. Duplicate user account behaves inconsistently
- **Symptom**: creating a user with an existing email sometimes returns `409`,
  sometimes `200` with a brand-new UUID (observed on the shared sandbox / older
  builds), which can shadow the previous account.
- **Discriminator**: `GET /v1/user-accounts/email/{email}` before creating.
- **Fix**: enforce email-uniqueness on your side; treat `409` as "already exists";
  don't assume `200` ⇒ unique. (Newer platform builds return `409` properly.)

## 5. Balance op "didn't apply" / applied twice
- **Never blind-retry** deposit/withdraw/credit-in/out — they're non-idempotent.
  Each successful call returns `{ledgerUid}`; a timed-out call gives you nothing.
- **Check the path version**: `withdraw`, `credit-in`, `credit-out` are on `/v2/`
  (`deposit` on `/v1/`) — the docs list them there; don't rely on the old `/v1/` paths.
- **Discriminator**: query the ledger
  (`POST /v1/trading-accounts/trading-data/ledgers`, `types` incl. `DEPOSIT`/
  `WITHDRAWAL`/`CREDIT_IN`/`CREDIT_OUT`) for the login + time window.
- **Fix**: if the op is in the ledger, it applied — don't resend; if not, retry
  once. Keep your own reference id + audit. See `balance-operations.md`.

## 6. Trading-account update keeps getting rejected (version)
- **Symptom**: `PATCH` fails with a version/conflict `detail`.
- **Cause**: optimistic locking — your `version` is stale (someone else updated the
  account) or omitted.
- **Fix**: `GET` → take latest `version` → `PATCH` with it; retry on conflict.
  `scripts/broker_api.py patch-trading-account` does this loop automatically.

## 7. Trade "succeeded" (`200`) but nothing happened / partially happened
- Trade endpoints return an **acknowledgement**, not fill state.
- **Discriminator**: inspect the per-item array (`partialResponses[]` on `reopen`,
  `responses[]` on `close-all`) — per-item failures live in
  **`errorMessage`** (older builds: `error`). A `200` on a bulk/close/reopen call
  can still contain failed items.
- **Fix**: confirm via `…/trading-data/open-positions` / `…/orders-history` or the
  `getTradingEventsStream` / `getOrdersUpdateStream` gRPC streams.

## 8. Sandbox oddities (shared `brokerID=0`)
- You see accounts/positions/streams you didn't create → the demo env is **shared**;
  `brokerID=0` is common to all integrations. Filter by your own `logins`/`groups`.
- Intermittent `5xx`, timeouts, or endpoints briefly unavailable → the UAT env can
  be unstable by design. Retry **reads** with backoff; never blind-retry balance
  ops; don't infer production SLAs from sandbox behaviour.

## 9. gRPC stream connects then goes silent / won't deserialize
- **Silent**: you should see a `heartbeat=true` ~every 30s. If heartbeats stop, the
  stream is dead → reconnect with backoff and re-send the request.
- **Deserialization errors / wrong types**: regenerate stubs from the current
  `assets/broker_api_v2.proto`. The proto package changed (`mtr_broker_api` →
  `mtr.broker_api`); stale stubs break.
- **Auth on gRPC**: token goes in **metadata** (`authorization: Bearer …`), not an
  HTTP header; use a **TLS** channel on public hosts (port 8083).

## 10. Rate limiting
- **120 req/min per endpoint**, **60 req/min for bulk endpoints**. Tight polling
  loops trip it. The `429` body is `{type: "error://broker-api/rate-limit", title,
  httpStatus: 429, detail}` (no `status`/`path`/`timestamp`).
- **Fix**: use `*-by-ids` / bulk endpoints, widen poll intervals, and move "live"
  data to the gRPC streams instead of polling REST.

## 11. `404` creating a trading account
- Creating under a `userAccountUuid` you don't own / can't see → `404`.
- **Fix**: confirm the user exists and is in your broker scope
  (`GET /v1/user-accounts/{uuid}`) before creating the trading account.

## 12. Hitting `429` sooner than expected
- **Symptom**: you get throttled well before you think you've sent 120
  requests in a minute.
- **Discriminator**: the limit is a hard ceiling, not a per-integration budget
  you can plan up to — concurrent callers on the same token/broker (multiple
  services, retries, parallel workers) share it, bursts count against the same
  window even if your average rate is well under the limit, and **bulk endpoints
  have a lower 60 req/min limit**. See `environments.md`.
- **Fix**: throttle client-side to a rate comfortably **below** the ceiling
  (don't design to run right up against it), add jittered backoff on `429`, and
  prefer the `*-by-ids` / bulk endpoints and the gRPC streams over tight polling
  loops (see §10 above).
