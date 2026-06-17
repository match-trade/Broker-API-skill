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

## Outcome fields (contract note)

Recent releases renamed outcome fields — use the **current** names:

- `externalId` (was `ticker`)
- `expectedCloseTime` (was `closeTime`)
- `instrumentYesName` — symbol of the YES-side `PRED` instrument.
- `instrumentNoName` — symbol of the NO-side `PRED` instrument.
- `status` — current lifecycle status of the outcome.

## How to actually trade an outcome

These endpoints are **read-only**. To take a position you use the **standard
Trading endpoints** (`references/trading.md`):

- Client thinks the outcome **will** happen → open a `BUY` position on
  `instrumentYesName`.
- Client thinks it **won't** → open a `BUY` position on `instrumentNoName`.

Pass the chosen instrument name as the `symbol` to
`POST /v1/trading-accounts/positions/open`. Bet/outcome `type` and `status` enums
(`BINARY`, `MULTI_CHOICE`, etc.) are in `enums.md`.
