# Trading Data (read-only)

Query endpoints for reporting, risk monitoring, and reconciliation. Most are
**POST** (the filter goes in the body), a few are **GET**. None mutate state.

| Method | Path | Notes |
|---|---|---|
| POST | `/v1/trading-accounts/trading-data/open-positions` | All open positions (filterable; `accessRightsFilter`). |
| POST | `/v1/trading-accounts/trading-data/open-positions-by-ids` | `login` + `ids[]`. |
| POST | `/v1/trading-accounts/trading-data/closed-positions` | `from`, `to` (+ filters). |
| POST | `/v1/trading-accounts/trading-data/closed-positions-by-ids` | `login`, `ids[]`, `from`, `to`. |
| POST | `/v1/trading-accounts/trading-data/orders-history` | `statuses[]` (+ range). |
| POST | `/v1/trading-accounts/trading-data/orders-history-by-ids` | `login`, `ids[]`, `from`, `to`. |
| POST | `/v1/trading-accounts/trading-data/pending-orders` | `login`. |
| POST | `/v1/trading-accounts/trading-data/ledgers` | `types[]` — financial history (deposits, swaps, commissions…). |
| POST | `/v1/trading-accounts/trading-data/balance-snapshots` | `logins[]`, `from`, `to`. |
| GET | `/v1/candles` | `symbol`, `interval`, `from`, `to`, **`size`** (0–1000). |
| GET | `/v1/group-names` | Group names only. |
| POST | `/v1/groups` | Full group configs by `names[]`. |
| GET | `/v1/symbols` | Instrument config (`group`, `symbols`). |
| POST | `/v1/platform-logs` | Audit/platform logs (query `from`, `to`, `size`). |

## Filters, ranges, pagination

- **Date ranges** (`from`/`to`) are RFC 3339 in **GMT**. Keep ranges bounded;
  open-ended history queries are slow and may hit limits.
- **`statuses[]`** for orders-history: `ADDED`, `CANCELLED`, `PARTIALLY_FILLED`,
  `FILLED`, `REJECTED`, `ACTIVATED`, `PROCESSED`, `ACTIVE_ORDER_PRICE_EDITED`.
- **`types[]`** for ledgers: see `enums.md` (`PBHistoryOperationTypeExternal`
  primary types + `PBAdditionalTypeExternal` sub-types).
- **`accessRightsFilter`** is the access-rights filter name here too (not
  `accessRights` / `accessTypeFilter`).
- **Candles**: the count parameter is **`size`** (max **1000**) — *not* `amount`
  (renamed for parity with Trading API). `interval` ∈ `M1, M5, M15, M30, H1, H4, D1`.
- **Pagination**: list endpoints use `page`/`size` (and bets use `page`/`size`
  with `items`/`total`). Page through rather than requesting huge sizes.

## Prefer streams for "live"

For continuously-updating data (open positions, equity, orders, quotations) the
gRPC streams are cheaper and lower-latency than polling these endpoints in a loop —
and they don't burn your 500 req/min budget. Use these REST queries for
point-in-time snapshots, history, and reconciliation. See `grpc-streaming.md`.
