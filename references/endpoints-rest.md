# Broker API v2 — REST endpoint catalogue

All paths are relative to the base URL (see `environments.md`). Auth: `Authorization: Bearer <token>` on every call. Content-Type `application/json`. Server time is **GMT (UTC+0)**; timestamps are RFC 3339. Rate limits: **120 req/min per endpoint**, **60 req/min for bulk endpoints** (`429` above that).

`*` marks required fields. Full field-level schemas (types, examples, nested objects) are in `scripts/endpoints.json` (machine-readable, keyed by `operationId`).

> Naming note (from release notes): the access-rights filter is `accessRightsFilter` on `GET /v1/trading-accounts`, `…/open-positions`, `…/closed-positions`, `…/ledgers` (older names `accessRights`/`accessTypeFilter` are deprecated). `GET /v1/candles`: release notes say it takes `size` (0–1000), not `amount` — the current docs list only `symbol`, `interval`, `from`, `to`.

> Versioning note: `withdraw`, `credit-in` and `credit-out` are served under **`/v2/`**; every other endpoint (including `deposit`) is under `/v1/`.

> Every endpoint can also return `429 Too Many Requests` (rate limit) — see `error-model.md`.

## User Accounts  (9)

| Method | Path | Required body | Query | Success | Errors |
|---|---|---|---|---|---|
| POST | `/v1/user-accounts/bulk-delete` | uuids | — | 200 | 400,401,403,429,500 |
| POST | `/v1/user-accounts/{userAccountUuid}/change-password` | password | — | 204 | 400,401,403,404,429,500 |
| POST | `/v1/user-accounts` | email, password | — | 200 | 400,401,403,409,429,500 |
| DELETE | `/v1/user-accounts/{userAccountUuid}` | — | deleteFromTradingSystem | 200 | 400,401,403,404,429,500 |
| GET | `/v1/user-accounts/email/{email}` | — | — | 200 | 400,401,403,404,429,500 |
| GET | `/v1/user-accounts/{userAccountUuid}` | — | — | 200 | 400,401,403,404,429,500 |
| GET | `/v1/user-accounts` | — | pageable, createdFrom, createdTo, updatedFrom, updatedTo | 200 | 400,401,403,429,500 |
| POST | `/v1/one-time-token` | email | — | 200 | 400,401,403,404,429,500 |
| PUT | `/v1/user-accounts/{userAccountUuid}` | email | — | 204 | 400,401,403,404,429,500 |

## Trading Accounts  (8)

| Method | Path | Required body | Query | Success | Errors |
|---|---|---|---|---|---|
| POST | `/v1/trading-accounts/bulk-delete` | logins | — | 200 | 400,401,403,429,500 |
| POST | `/v1/user-accounts/{userAccountUuid}/trading-accounts` | group, leverageRatioPercent, accountType, accountDetails | — | 200 | 400,401,403,404,409,429,500 |
| DELETE | `/v1/trading-accounts/{tradingAccountLogin}` | — | — | 200 | 400,401,403,404,429,500 |
| GET | `/v1/trading-accounts/{tradingAccountLogin}` | — | — | 200 | 400,401,403,404,429,500 |
| GET | `/v1/trading-accounts/uuid/{tradingAccountUuid}` | — | — | 200 | 400,401,403,404,429,500 |
| GET | `/v1/trading-accounts` | — | group, page, size, accessRightsFilter | 200 | 400,401,403,429,500 |
| GET | `/v1/user-accounts/{userAccountUuid}/trading-accounts` | — | accessRightsFilter | 200 | 400,401,403,404,429,500 |
| PATCH | `/v1/trading-accounts/{tradingAccountLogin}` | version | — | 204 | 400,401,403,404,429,500 |

## Balance Operations  (4)

| Method | Path | Required body | Query | Success | Errors |
|---|---|---|---|---|---|
| POST | `/v2/trading-accounts/{tradingAccountLogin}/credit-in` | amount | — | 200 | 400,401,403,429,500 |
| POST | `/v2/trading-accounts/{tradingAccountLogin}/credit-out` | amount | — | 200,204 | 400,401,403,429,500 |
| POST | `/v1/trading-accounts/{tradingAccountLogin}/deposit` | amount | — | 200 | 400,401,403,429,500 |
| POST | `/v2/trading-accounts/{tradingAccountLogin}/withdraw` | amount | — | 200 | 400,401,403,429,500 |

## Trading  (10)

| Method | Path | Required body | Query | Success | Errors |
|---|---|---|---|---|---|
| DELETE | `/v1/trading-accounts/pending-order/cancel` | — | login*, orderId* | 200 | 400,401,403,429,500 |
| POST | `/v1/trading-accounts/positions/close-all` | logins | — | 200 | 400,401,403,429,500 |
| POST | `/v1/trading-accounts/positions/close-partially` | login, positionId, volume | — | 200 | 400,401,403,429,500 |
| POST | `/v1/trading-accounts/positions/close` | login, closePositions | — | 200 | 400,401,403,429,500 |
| POST | `/v1/trading-accounts/correction-order/create` | login, symbol, volume, side, price | — | 200 | 400,401,403,429,500 |
| POST | `/v1/trading-accounts/pending-order/create` | login, symbol, orderSide, volume, activationPrice, type | — | 200 | 400,401,403,429,500 |
| POST | `/v1/trading-accounts/positions/edit` | login, id | — | 200 | 400,401,403,429,500 |
| GET | `/v1/symbols` | — | group*, symbols | 200 | 400,401,403,429,500 |
| POST | `/v1/trading-accounts/positions/open` | login, symbol, orderSide, volume | — | 200 | 400,401,403,429,500 |
| POST | `/v1/trading-accounts/positions/reopen` | login, positionId | — | 200 | 400,401,403,429,500 |

## Trading Data (read-only)  (13)

| Method | Path | Required body | Query | Success | Errors |
|---|---|---|---|---|---|
| POST | `/v1/trading-accounts/trading-data/balance-snapshots` | logins, from, to | — | 200 | 400,401,403,429,500 |
| GET | `/v1/candles` | — | symbol*, interval*, from, to | 200 | 400,401,403,429,500 |
| POST | `/v1/trading-accounts/trading-data/closed-positions-by-ids` | login, ids, from, to | — | 200 | 400,401,403,429,500 |
| POST | `/v1/trading-accounts/trading-data/closed-positions` | from, to | — | 200 | 400,401,403,429,500 |
| GET | `/v1/group-names` | — | — | 200 | 400,401,403,429,500 |
| POST | `/v1/groups` | names | — | 200 | 400,401,403,404,429,500 |
| POST | `/v1/trading-accounts/trading-data/ledgers` | types | — | 200 | 400,401,403,429,500 |
| POST | `/v1/trading-accounts/trading-data/open-positions-by-ids` | login, ids | — | 200 | 400,401,403,429,500 |
| POST | `/v1/trading-accounts/trading-data/open-positions` | — | — | 200 | 400,401,403,429,500 |
| POST | `/v1/trading-accounts/trading-data/orders-history-by-ids` | login, ids, from, to | — | 200 | 400,401,403,429,500 |
| POST | `/v1/trading-accounts/trading-data/orders-history` | statuses | — | 200 | 400,401,403,429,500 |
| POST | `/v1/trading-accounts/trading-data/pending-orders` | login | — | 200 | 400,401,403,429,500 |
| POST | `/v1/platform-logs` | — | from, to, size | 200 | 400,401,403,429,500 |

## Prediction Market  (3)

| Method | Path | Required body | Query | Success | Errors |
|---|---|---|---|---|---|
| GET | `/v1/bets/{uuid}` | — | — | 200 | 400,401,403,404,429,500 |
| GET | `/v1/bets/{uuid}/outcomes` | — | — | 200 | 400,401,403,404,429,500 |
| GET | `/v1/bets` | — | page, size, status | 200 | 400,401,403,429,500 |
