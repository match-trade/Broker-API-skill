# Trading Accounts

A **trading account** holds financial state (balance, equity, margin) and belongs
to exactly one user account. It is identified by both a numeric **login** and a
**UUID**, and is assigned to a **group** that defines its trading conditions.

> All trading accounts created via Broker API v2 are **retail**. You cannot create
> a non-retail account through this API.

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| POST | `/v1/user-accounts/{userAccountUuid}/trading-accounts` | Create under a user. Returns the new account (incl. `login`, `uuid`, `version`, `financeInfo`). |
| GET | `/v1/trading-accounts` | List (query: `group`, `accessRightsFilter`, `page`, `size`). Spring page `{content, totalPages, totalElements, number, size}` — see `assets/examples/trading_accounts_page_response.json`. |
| GET | `/v1/trading-accounts/{tradingAccountLogin}` | Get by login. |
| GET | `/v1/trading-accounts/uuid/{tradingAccountUuid}` | Get by UUID. |
| GET | `/v1/user-accounts/{userAccountUuid}/trading-accounts` | List a user's accounts (query: `accessRightsFilter`). |
| PATCH | `/v1/trading-accounts/{tradingAccountLogin}` | Update. **Requires `version`.** Returns `204`. |
| DELETE | `/v1/trading-accounts/{tradingAccountLogin}` | Delete. Returns `{deleted, errorMessage}`. |
| POST | `/v1/trading-accounts/bulk-delete` | Delete many by `logins[]`. |

## Creating an account

Required: `group`, `leverageRatioPercent` (int), `accountType` (`DEMO`|`REAL`),
`accountDetails` (`firstName`, `lastName` required; optional `phoneNumber`,
`dateOfBirth`, `bankAccount`, `addressDetails{address,country,state,city,zipCode}`).
Optional top-level: `login` (custom; auto-assigned if omitted), `accessRight`,
`isProView`, `initialDeposit`.

The `200` response echoes the full account incl. `login`, `uuid`, `version`,
`accessRight`, `accountType`, and a `financeInfo` block (`balance`, `equity`,
`margin`, `currency`, `currencyPrecision`, `netBalance`, …).

- `group` **must already exist** for your broker — an unknown group → `400`/`404`.
  Validate against `GET /v1/group-names` first.
- `country` must be ISO 3166-1 alpha-2 (`PL`, `GB`, `US`).
- Creating under an unknown / not-your `userAccountUuid` → **`404`** (an admin that
  lacks access to that user is the common cause).
- A custom `login` that already exists → **`409`**
  (`error://broker-api/trading-account/already-exists`).

## Optimistic locking (the #1 trading-account gotcha)

Every trading account has a numeric **`version`** that changes on each successful
update. To update safely:

1. `GET` the account → read its current `version`.
2. `PATCH /v1/trading-accounts/{login}` including that `version` in the body plus
   the fields you change.
3. If rejected for a version mismatch (`409`/`400` with a version `detail`),
   **re-`GET`** to get the latest `version` and retry.

- **Omitting `version` → validation error (`400`).** It is effectively required.
- **`version` is an opaque signed integer — treat it as a token, not a counter.**
  It can be a large negative number (e.g. `-634912661`); don't assume it's
  positive, starts at 0/1, or increments by 1. Echo back exactly what the GET returned.
- Concurrency: if two systems update the same account, the stale one loses. Build
  a small read-modify-write retry loop (see `scripts/broker_api.py`
  `patch_trading_account`, which retries automatically on a version conflict).

## Access rights

`accessRight` on create / the `accessRightsFilter` query accept the client
access-rights states (see `enums.md` → `PBClientAccessRightsTypeExternal`):
`FULL`, `CLOSE_ONLY`, `TRADING_DISABLED`, `TRADING_AND_LOGIN_DISABLED`,
`LOCKED_CLOSE_ONLY`. Use **`accessRightsFilter`** as the parameter name (the older
`accessRights` / `accessTypeFilter` names are deprecated).

## Groups

- `GET /v1/group-names` → just the names (cheap; use to validate before create).
- `POST /v1/groups` with `names[]` → full group configuration (margin, swap,
  commission, symbols…). Enum-heavy; see `enums.md`.
