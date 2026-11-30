# Trading

Administrative dealing on behalf of a client account: open/close/edit/reopen
positions, pending orders, and correction orders.

> **Execution model:** these endpoints return an **acknowledgement**, not a full
> post-trade snapshot. A `200` means *accepted for processing*, not *filled*.
> Confirm outcomes via `trading-data.md` or the gRPC streams
> (`getOpenPositionsStream`, `getOrdersUpdateStream`, `getTradingEventsStream`).

## Endpoints

| Method | Path | Required body | Returns |
|---|---|---|---|
| POST | `/v1/trading-accounts/positions/open` | `login`, `symbol`, `orderSide`, `volume` | ack (`status`, `orderId`) |
| POST | `/v1/trading-accounts/positions/close` | `login`, `closePositions[]` | `status`, `orderId` |
| POST | `/v1/trading-accounts/positions/close-partially` | `login`, `positionId`, `volume` | ack |
| POST | `/v1/trading-accounts/positions/close-all` | `logins[]` | `responses[]` (`status`, `orderId`, `errorMessage`) |
| POST | `/v1/trading-accounts/positions/edit` | `login`, `id` | ack |
| POST | `/v1/trading-accounts/positions/reopen` | `login`, `positionId` | `positionId`, `partialResponses`, `status` |
| POST | `/v1/trading-accounts/pending-order/create` | `login`, `symbol`, `orderSide`, `volume`, `activationPrice`, `type` | ack |
| DELETE | `/v1/trading-accounts/pending-order/cancel` | — (query `login`, `orderId`) | ack |
| POST | `/v1/trading-accounts/correction-order/create` | `login`, `symbol`, `volume`, `side`, `price` | ack |

## Key fields

- **`orderSide` / `side`**: `BUY` or `SELL`. Correction orders may also accept
  combined forms (e.g. `SELL LIMIT`) — see `enums.md`.
- **`volume`**: in lots, per the instrument's contract size (validate against
  `GET /v1/symbols` for the group's min/max/step).
- **Pending `type`**: `LIMIT` or `STOP`, with `activationPrice` the trigger.
- **`closePositions[]`**: array of `{ positionId, comment? }`. `comment` is an
  optional audit note propagated to the trading engine; available on `close`,
  `close-partially`, `close-all`.
- **`reopen`**: optional `closedDateTime` and `uid` (a closed-position *partial*
  identifier) let you target a specific partial close.

## Partial responses — a `200` can still contain failures

Bulk/multi operations return per-item results where each item can independently
fail. The array name differs per endpoint: **`reopen` → `partialResponses`**,
**`close-all` → `responses`** (trading-account `bulk-delete` also uses
`responses`). The per-item failure field is **`errorMessage`** (renamed from `error`
in a recent release — handle both if you target older builds). **Always iterate the
per-item array** and treat any item with a non-empty `errorMessage` as failed, even
though the HTTP status was `200`.

## Symbols / instruments

`GET /v1/symbols` (query `group`, `symbols`) returns instrument configuration for a
group — use it to validate `symbol`, volume bounds, and trading hours before
sending an order. Trading hours and instrument types are enum-driven (`enums.md`).

## Confirming results

Because responses are acknowledgements:
- Poll `POST /v1/trading-accounts/trading-data/open-positions` /
  `…/orders-history`, **or**
- Subscribe to `getTradingEventsStream` (activations, margin calls, stop-outs, TP/SL)
  and `getOrdersUpdateStream` for authoritative state. Streams are lower-latency and
  avoid rate-limit pressure.
