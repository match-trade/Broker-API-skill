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
| GET | `/v1/candles` | `symbol`, `interval`, `from`, `to` (+ `size` 0–1000 per release notes). Candles include `tickCount`. |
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
- **Candles**: per release notes the count parameter is **`size`** (max **1000**) —
  *not* `amount` (renamed for parity with Trading API). The current docs list only
  `symbol`, `interval`, `from`, `to`, so bound the range with `from`/`to` too. `interval` ∈ `M1, M5, M15, M30, H1, H4, D1`.
- **Pagination**: two different envelopes are in use — see the table below. Page
  through rather than requesting huge sizes.

### Pagination envelopes

| Envelope | Applies to | Request pagination | Response shape |
|---|---|---|---|
| Spring page | `GET /v1/trading-accounts`, `GET /v1/user-accounts`, `POST /v1/platform-logs` | `page`, `size` query params | **Wrapped**: `{ content: [...], totalPages, totalElements, number, size }` — live-verified + docs-confirmed for trading-accounts (an earlier version of this file wrongly claimed a flat array there; see `assets/examples/trading_accounts_page_response.json`). |
| `/v1/bets` envelope | `GET /v1/bets` | `page`, `size` query params | **Wrapped**: `{ items: [...], total, page, size }` — see `prediction-market.md`. |
| Named-key / flat | trading-data POSTs, `GET /v1/symbols` | not paginated | Varies per endpoint: `{closedPositions: [...]}` for closed-positions; a flat per-account array `[{login, group, positions: [...]}]` for open-positions; `{orders: [...]}` for pending-orders; `{snapshots, status}` for balance-snapshots; flat arrays for symbols/ledgers/orders-history. See `scripts/endpoints.json` response schemas. |

Don't assume these are interchangeable: code written against the bets shape
(reading `.items`) will silently get `undefined`/`None` against a Spring page
(`.content`), and vice versa. Check the response schema in `scripts/endpoints.json`
(docs-confirmed) before parsing.

## Closed positions carry no `login`

`POST .../closed-positions` responds with `{closedPositions: [...]}` whose items have
**no `login` and no `group` field** (live-verified + docs-confirmed). When you query
multiple logins in one call you cannot attribute a row to an account from the response
alone — query per login, or correlate through the `CLOSED_POSITION` ledger entry via
`uid` (below). Open-positions does NOT have this problem (its response is grouped
per account: `[{login, group, positions: [...]}]`).

## Position ↔ ledger correlation (closed positions & commissions)

Two facts that matter for any P&L/reconciliation logic built on top of closed
positions and the ledger:

- **`uid` encodes the ledger entry.** A closed position's `uid` has the form
  `{positionId}_{ledgerEntryId}`. The `{ledgerEntryId}` half is not arbitrary —
  it is exactly the `id` of that position's `CLOSED_POSITION` ledger entry
  (`POST /v1/trading-accounts/trading-data/ledgers`, `types: ["CLOSED_POSITION"]`).
  You can use this to join a closed position back to its ledger row (and vice
  versa) without an extra lookup, by splitting on the last `_` and matching the
  suffix against the ledger entry's `id`.
- **`commission` on a position is two ledger entries, not one.** The `commission`
  field you see on a position (open or closed) is the *sum* of two separate
  `COMMISSIONS`-type ledger entries: one booked when the position is **opened**
  and a second one booked when it is **closed**. If you're reconciling
  commission totals against the ledger, expect two `COMMISSIONS` rows per
  round-trip trade, not one — summing only one leg will under-count by roughly
  half.
- **`comment` on ledger entries is free text, not a parseable field.** Its
  format differs by account type and execution path (manual op vs. engine-
  generated vs. correction), and wording has changed across releases. Use `type`
  / `additionalType` (the enums) to drive logic; treat `comment` as
  display-only. See `assets/examples/ledgers_response.json`.

See `assets/examples/closed_positions_response.json` and
`assets/examples/ledgers_response.json` for a worked shape of both sides of this
correlation.

## Prefer streams for "live"

For continuously-updating data (open positions, equity, orders, quotations) the
gRPC streams are cheaper and lower-latency than polling these endpoints in a loop —
and they don't burn your 120 req/min per-endpoint budget. Use these REST queries for
point-in-time snapshots, history, and reconciliation. See `grpc-streaming.md`.
