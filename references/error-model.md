# Error model & status codes

## Standard error body

Across the API, error responses (`4xx` / `5xx`) share one JSON shape:

```json
{
  "status": 409,
  "title": "User account already exists.",
  "detail": "User account already exists.",
  "path": "/v1/user-accounts",
  "type": "error://broker-api/user-account/already-exists",
  "timestamp": "2026-06-17T17:15:36.053728121Z"
}
```

- `status` — HTTP status code (number or string depending on endpoint).
- `title` — short reason phrase.
- `detail` — human-readable explanation (the useful part — log it).
- `path` — the request path that failed.
- `type` — a stable machine-readable error URI (e.g.
  `error://broker-api/user-account/already-exists`) — **prefer matching on this**
  over the human-readable `detail`/`title`, which can change. (Present on richer
  errors; not every error includes it.)
- `timestamp` — RFC 3339, GMT.

> The duplicate-user case returns this exact body, with `status: 409` and the
> `already-exists` `type` URI. Other documented `type` URIs include
> `error://broker-api/user-account/not-found` (`404`),
> `error://broker-api/trading-account/already-exists` (`409` on create trading
> account) and `error://broker-api/one-time-token/trading-account/not-found` (`404`).

**Rate-limit errors use a different shape** — no `status`, `path` or `timestamp`;
the status is in `httpStatus`:

```json
{
  "type": "error://broker-api/rate-limit",
  "title": "Rate limit exceeded.",
  "httpStatus": 429,
  "detail": "Rate limit exceeded."
}
```

Parse `detail` for humans, match `type` in code; both carry the actual reason
(which field was wrong, "version mismatch", "group not found").

## Status codes

| Code | Name | When it happens | What to do |
|---|---|---|---|
| `200` | OK | Read/create succeeded; body returned. | Parse body. |
| `204` | No Content | Some updates succeeded (`PUT` user account, change password, `PATCH` trading account); **no body**. | Treat as success; don't parse a body. |
| `400` | Bad Request | Validation error: bad/missing field, bad enum value, malformed UUID, bad date range, missing `version`. | Fix the request from `detail`. Don't blind-retry. |
| `401` | Unauthorized | Missing/invalid/revoked token, wrong scheme. | Fix the `Authorization` header / token. |
| `403` | Forbidden | Valid token, no permission/scope (e.g. Prediction Market permission), or wrong env. | Check permissions/env. JSON body = app-level; HTML body = blocked upstream. |
| `404` | Not Found | Referenced entity doesn't exist or isn't visible to you (e.g. create trading account under an unknown/own-less `userAccountUuid`, unknown email/UUID/login, unknown bet). | Verify the id and your access to it. |
| `409` | Conflict | Duplicate (existing user email, or a trading account `login` that already exists) or **optimistic-lock version mismatch** on trading-account update. | Re-fetch & retry (version) or treat as already-exists (duplicate). |
| `429` | Too Many Requests | Rate limit exceeded: 120 req/min per endpoint, 60 req/min for bulk endpoints. Body shape differs (see above). | Back off with jitter, then retry. Throttle client-side below the limit. |
| `500` | Internal Server Error | Unexpected server error (sometimes an unmapped enum or an unstable demo env). | Retry idempotent reads with backoff; report persistent 5xx. **Do not blind-retry non-idempotent balance ops.** |

## Multi-item / bulk responses

Bulk and multi operations return `200` with per-item results, where individual
entries can carry a failure in an **`errorMessage`** field while others succeed. The
array name differs per endpoint: `reopen` → `partialResponses`; `close-all` and
trading-account `bulk-delete` → `responses`; user-account `bulk-delete` → a bare
array of `{userAccountUuid, deleted, errorMessage, tradingAccounts}`. A `200` on a
bulk call does **not** mean every item worked — inspect each entry. See `trading.md`.

## Retry guidance

- **Reads (GET / read-only POST queries)**: safe to retry with backoff on `5xx`
  / timeouts.
- **`PATCH` trading-account**: retry only after re-fetching `version` (see
  `trading-accounts.md`).
- **Balance operations**: **non-idempotent** — never blind-retry. Use a client-side
  dedup key and reconcile via `ledgers` (see `balance-operations.md`).
