# Balance Operations

Administrative financial adjustments on an existing trading account. All four take
`{ "amount": <number> }` in the body, the account **login** in the path, and return
**`204 No Content`** on success (no body).

| Method | Path | Effect |
|---|---|---|
| POST | `/v1/trading-accounts/{tradingAccountLogin}/deposit` | Increase real balance. |
| POST | `/v1/trading-accounts/{tradingAccountLogin}/withdraw` | Decrease real balance. |
| POST | `/v1/trading-accounts/{tradingAccountLogin}/credit-in` | Add credit (bonus-type funds). |
| POST | `/v1/trading-accounts/{tradingAccountLogin}/credit-out` | Remove credit. |

## ⚠️ These endpoints are NOT idempotent

Sending the same request twice applies the adjustment **twice**. There is no
server-side dedup key. A naive retry after a timeout — where the first call
actually succeeded — will double-book the money.

**Safe pattern:**

1. Generate your own idempotency/reference id per logical operation and persist it
   *before* calling.
2. Call the endpoint **once**. On a clear `204`, mark done.
3. On a timeout / `5xx` / ambiguous failure, **do not blind-retry.** First
   reconcile: query the ledger
   (`POST /v1/trading-accounts/trading-data/ledgers`) for that login and check
   whether the operation already landed (match on amount + timestamp window +
   operation type). Only retry if it definitively did **not** apply.
4. Keep your own audit log; the API won't dedupe for you.

## Amount & semantics

- `amount` is a positive number; the endpoint name carries the direction (don't
  send negatives to "reverse" — use the opposite endpoint).
- Withdrawals/credit-out can drive balance toward/over zero depending on platform
  config; check the resulting state via `GET /v1/trading-accounts/{login}` or the
  equity gRPC stream if you need confirmation.
- Operations surface in the ledger with operation types `DEPOSIT`, `WITHDRAWAL`,
  `CREDIT_IN`, `CREDIT_OUT` (see `enums.md` → `PBHistoryOperationTypeExternal`).

## Reconciliation

Because these are non-idempotent and `204` returns no id, the **ledger is your
source of truth**. For any deposit/withdraw reporting (e.g. FTD tracking), read
ledgers rather than trusting that each API call mapped 1:1 to an intended
operation. See `trading-data.md`.
