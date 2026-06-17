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
> `already-exists` `type` URI.

Parse `detail` for humans, match `type` in code; both carry the actual reason
(which field was wrong, "version mismatch", "group not found").

## Status codes

| Code | Name | When it happens | What to do |
|---|---|---|---|
| `200` | OK | Read/create succeeded; body returned. | Parse body. |
| `204` | No Content | Balance ops & some updates succeeded; **no body**. | Treat as success; don't parse a body. |
| `400` | Bad Request | Validation error: bad/missing field, bad enum value, malformed UUID, bad date range, missing `version`. | Fix the request from `detail`. Don't blind-retry. |
| `401` | Unauthorized | Missing/invalid/revoked token, wrong scheme. | Fix the `Authorization` header / token. |
| `403` | Forbidden | Valid token, no permission/scope (e.g. Prediction Market permission), or wrong env. | Check permissions/env. JSON body = app-level; HTML body = blocked upstream. |
| `404` | Not Found | Referenced entity doesn't exist or isn't visible to you (e.g. create trading account under an unknown/own-less `userAccountUuid`). | Verify the id and your access to it. |
| `409` | Conflict | Duplicate (e.g. existing user email) or **optimistic-lock version mismatch** on trading-account update. | Re-fetch & retry (version) or treat as already-exists (duplicate). |
| `500` | Internal Server Error | Unexpected server error (sometimes an unmapped enum or an unstable demo env). | Retry idempotent reads with backoff; report persistent 5xx. **Do not blind-retry non-idempotent balance ops.** |

## Multi-item / bulk responses

Bulk and multi operations (e.g. `close`, `reopen`, `bulk-delete`, `close-all`) may
return `200` with a per-item `partialResponses` array, where individual entries can
carry a failure in an **`errorMessage`** field while others succeed. A `200` on a
bulk call does **not** mean every item worked — inspect each entry. See `trading.md`.

## Retry guidance

- **Reads (GET / read-only POST queries)**: safe to retry with backoff on `5xx`
  / timeouts.
- **`PATCH` trading-account**: retry only after re-fetching `version` (see
  `trading-accounts.md`).
- **Balance operations**: **non-idempotent** — never blind-retry. Use a client-side
  dedup key and reconcile via `ledgers` (see `balance-operations.md`).
