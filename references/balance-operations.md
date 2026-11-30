# Balance Operations

Administrative financial adjustments on an existing trading account. All four take
`{ "amount": <number>, "comment"?: <string> }` in the body (`deposit` and `withdraw`
also accept `additionalType`, default `NONE`), the account **login** in the path, and
return **`200` with `{ "ledgerUid": "<id>" }`** — the id of the ledger entry the
operation created.

| Method | Path | Effect |
|---|---|---|
| POST | `/v1/trading-accounts/{tradingAccountLogin}/deposit` | Increase real balance. |
| POST | `/v2/trading-accounts/{tradingAccountLogin}/withdraw` | Decrease real balance. |
| POST | `/v2/trading-accounts/{tradingAccountLogin}/credit-in` | Add credit (bonus-type funds). |
| POST | `/v2/trading-accounts/{tradingAccountLogin}/credit-out` | Remove credit. |

> **Note the `/v2/` prefix** on `withdraw`, `credit-in` and `credit-out` — the docs
> moved these three to v2; `deposit` stays on `/v1/`. Response example:
> `{"ledgerUid": "1794835830595650999"}`.
>
> Docs inconsistency: `credit-out` is listed with status `204` while also documenting
> the `ledgerUid` body. Accept both `200`-with-body and an empty `204`.

## ⚠️ These endpoints are NOT idempotent

Sending the same request twice applies the adjustment **twice**. There is no
server-side dedup key. A naive retry after a timeout — where the first call
actually succeeded — will double-book the money.

**Safe pattern:**

1. Generate your own idempotency/reference id per logical operation and persist it
   *before* calling.
2. Call the endpoint **once**. On a clear `200`, store the returned `ledgerUid`
   against your reference id and mark done.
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

Because these are non-idempotent, the **ledger is your source of truth**. The
`ledgerUid` returned by each call lets you match an API call 1:1 to its ledger entry;
when a call timed out and you never got the `ledgerUid`, fall back to matching on
amount + timestamp window + operation type. For any deposit/withdraw reporting (e.g. FTD tracking), read
ledgers rather than trusting that each API call mapped 1:1 to an intended
operation. See `trading-data.md`.
