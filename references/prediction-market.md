# Prediction Market

Lets clients speculate on binary outcomes of real-world events (politics, sport,
economics) by trading **YES**/**NO** instruments instead of traditional symbols.

- An event = a **Bet**. A Bet has one or more **Outcomes**.
- Each Outcome is backed by a pair of native **`PRED`-type** instruments in the
  engine: one YES side, one NO side. Prices move in `0..1` (implied probability).
- **A dedicated API permission is required** for these endpoints — without it you
  get `403`.

## Endpoints (data retrieval only)

| Method | Path | Returns |
|---|---|---|
| GET | `/v1/bets` | Paged list: `items`, `total`, `page`, `size`. Query: `page`, `size`, `status`. |
| GET | `/v1/bets/{uuid}` | A single Bet. |
| GET | `/v1/bets/{uuid}/outcomes` | The Bet's outcomes (array). |

## Bet fields (list items)

`GET /v1/bets` items: `uuid`, `title`, `imageUrl`, `category`, `type`, `status`,
`created` (live-verified + docs). There is **no `description` field** on list items.
`GET /v1/bets/{uuid}` additionally returns `subtitle`, `closeDate`, `resolvedDate`.

## Outcome fields (contract note)

Recent releases renamed outcome fields — use the **current** names:

- `title` — the outcome's display name (e.g. `"Spain advances"`); this is the field
  event/outcome UIs are built on (live-verified + docs).
- `externalId` (was `ticker`)
- `expectedCloseTime` (was `closeTime`)
- `instrumentYesName` — symbol of the YES-side `PRED` instrument.
- `instrumentNoName` — symbol of the NO-side `PRED` instrument.
- `status` — current lifecycle status of the outcome.
- `result` (boolean) and `resolvedDate` — populated once the outcome resolves;
  null/empty while `ACTIVE`.

## How to actually trade an outcome

These endpoints are **read-only**. To take a position you use the **standard
Trading endpoints** (`references/trading.md`):

- Client thinks the outcome **will** happen → open a `BUY` position on
  `instrumentYesName`.
- Client thinks it **won't** → open a `BUY` position on `instrumentNoName`.

Pass the chosen instrument name as the `symbol` to
`POST /v1/trading-accounts/positions/open`. Bet/outcome `type` and `status` enums
(`BINARY`, `MULTI_CHOICE`, etc.) are in `enums.md`.

## Worked example: cost basis & profit on a closed PRED position

`PRED` instruments price in `0..1` (implied probability), and a winning side
settles to `1.0` (a losing side settles to `0.0`). Cost and profit follow the
same `volume × price` math as any other instrument — there's no separate
"probability" formula:

- Client believes the outcome **will** happen → opens `BUY`, `volume = 100`, on
  `instrumentYesName`, filled at `openPrice = 0.35` (35% implied probability).
- The outcome resolves **YES** → the position closes at `closePrice = 1.00`
  (the settlement price for the winning side).

```
costBasis   = volume × openPrice   = 100 × 0.35 = 35.00
closeValue  = volume × closePrice  = 100 × 1.00 = 100.00
profit      = closeValue − costBasis            = 65.00
netProfit   = profit − commission − swap
            = 65.00 − 0.70 − 0.00               = 64.30
```

The `0.70` commission above is the **sum of two ledger `COMMISSIONS` entries**
(one on open, one on close) — see the "Position ↔ ledger correlation" section in
`trading-data.md`. If the outcome had resolved **NO** instead, this YES position
would close at `closePrice = 0.00` and `profit` would be `-35.00` (a full loss of
the cost basis).

## How a settled outcome closes a position

When a Bet settles, the platform closes the client's PRED position(s) for you —
you don't need to (and can't) call `positions/close` yourself for a settlement.
That close then appears in `trading-data` like any other closed position, with
two tells that it was settlement-driven rather than a manual close:

- **`comment`** references the settlement, e.g. `"Prediction Market settled"`
  (exact wording is free text — see the comment-field caveat in
  `trading-data.md` — don't parse it as a stable code).
- **`reason`** (where present) reuses the **generic correction-order** reason
  code, not a dedicated "settlement" code — settlement is implemented as a
  correction order under the hood (the same mechanism documented under
  `create-correction-order` in `trading.md`), so don't build logic that expects
  a distinct settlement-specific reason value.

If you need to reliably detect "this closed position was a PM settlement" rather
than a manual close, match on the instrument symbol being a `PRED`
`instrumentYesName`/`instrumentNoName` for a Bet you know settled, not on
`comment`/`reason` alone.
