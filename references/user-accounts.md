# User Accounts

A **user account** is the top-level identity (UUID + email). It owns one or more
**trading accounts** but holds no trading state itself. All operations are scoped
to your broker via the token.

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| POST | `/v1/user-accounts` | Create a user account (`email`, `password`). Returns `uuid`, `created`, `brokerId`, `email`. |
| GET | `/v1/user-accounts` | List/search (query: `pageable`, `createdFrom`, `createdTo`, `updatedFrom`, `updatedTo`). Spring page shape `{content,totalElements,totalPages,number,size}`. |
| GET | `/v1/user-accounts/{userAccountUuid}` | Get by UUID. |
| GET | `/v1/user-accounts/email/{email}` | Get by email. |
| PUT | `/v1/user-accounts/{userAccountUuid}` | Update (e.g. `email`). Returns `204`. |
| POST | `/v1/user-accounts/{userAccountUuid}/change-password` | Set a new `password`. Returns `204`. |
| DELETE | `/v1/user-accounts/{userAccountUuid}` | Delete. Query `deleteFromTradingSystem` controls whether trading-system records are also removed. |
| POST | `/v1/user-accounts/bulk-delete` | Delete many by `uuids[]`. |
| POST | `/v1/one-time-token` | Issue a one-time login token (SSO) for a user — see below. |

`404` (`error://broker-api/user-account/not-found`) is returned by the by-UUID,
by-email, update, change-password and delete endpoints when the user doesn't exist.

## One-time token (SSO login)

`POST /v1/one-time-token` lets your backend (e.g. a Client Office) hand an
already-authenticated user over to the platform without them re-entering trading
credentials. One-way only: external system → platform.

- **Body**: `email`* · `validityTime` (ISO 8601 duration, `PT30S`–`PT1H`; default
  15 minutes) · `selectedTradingAccountLogin` (account pre-selected after login).
- **Response `200`**: `{ "token": "<uuid>", "expiration": "<RFC 3339>" }`.
- **Redeem**: open `{platformURL}/?auth={token}`
  (e.g. `https://demo.match-trade.com/?auth=0930fa2c-…`).
- **Single-use, one at a time**: only one token per user account is valid; issuing
  a new one invalidates the previous one even if it hasn't expired.
- **Two access gates** — both must pass or the call is rejected even with a valid
  token: (1) the API key needs the *Create One Time Token for Login* permission
  (disabled by default); (2) the calling IP must be whitelisted by Match-Trade
  Support.
- **`404` types**: `error://broker-api/user-account/not-found` (unknown email) and
  `error://broker-api/one-time-token/trading-account/not-found` (bad
  `selectedTradingAccountLogin`).

## Password rules

At least one uppercase, one lowercase, one digit, **8+ characters** total. A weak
password → `400`.

## Gotchas

- **Duplicate email → `409`**: body
  `{status:409, title/detail:"User account already exists.", type:"error://broker-api/user-account/already-exists"}`.
  Older builds historically returned **`200` and silently created a new UUID**,
  shadowing the previous account. **Always treat email as unique on your side**:
  look it up via `GET /v1/user-accounts/email/{email}` before creating, match on
  the `type` URI, and don't assume `200` means "newly created and unique".
- **The create response omits `updated`.** `updated` only appears on later `GET`
  responses, after the account has been modified. Don't rely on it being present
  right after creation.
- **Delete scope.** `deleteFromTradingSystem=false` removes the platform user but
  may leave trading-system artifacts; set it deliberately. Deleting a user account
  cascades to its trading accounts — the delete response lists each
  (`{userAccountUuid, deleted, errorMessage, tradingAccounts:[{login, deleted, errorMessage}]}`).
  Reconcile balances first.
- **Bulk delete is all-or-some.** Inspect the response for per-item outcomes rather
  than assuming every UUID was removed.

See `scripts/endpoints.json` (`operationId`: `create-user-account`,
`get-user-accounts`, …) for full field schemas, and
`assets/examples/create_user_account.json` for a ready body.
