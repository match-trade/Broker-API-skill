# Enums & lookup values

REST enums are sent as the **bare string** (e.g. `"DEMO"`, `"BUY"`, `"LIMIT"`).
gRPC enums use the **fully-qualified constant** (e.g. `ORDER_SIDE_BUY`); the `*_UNSPECIFIED = 0`
member is the proto default and should be treated as "not set". The gRPC source of
truth is `assets/broker_api_v2.proto`.

## REST string enums

| Field | Where | Allowed values |
|---|---|---|
| `accountType` | create trading account | `DEMO`, `REAL` |
| `accessRight` / `accessRightsFilter` | create / list filters | `FULL`, `CLOSE_ONLY`, `TRADING_DISABLED`, `TRADING_AND_LOGIN_DISABLED`, `LOCKED_CLOSE_ONLY` |
| `orderSide` | open position / pending order | `BUY`, `SELL` |
| `side` | correction order | `BUY`, `SELL` (combined forms like `SELL LIMIT` appear in examples) |
| pending `type` | create pending order | `LIMIT`, `STOP` |
| candle `interval` | `/v1/candles` | `M1`, `M5`, `M15`, `M30`, `H1`, `H4`, `D1` |
| order `statuses` | orders-history filter | `ADDED`, `CANCELLED`, `PARTIALLY_FILLED`, `FILLED`, `REJECTED`, `ACTIVATED`, `PROCESSED`, `ACTIVE_ORDER_PRICE_EDITED` |
| Bet `type` | prediction market | `BINARY`, `MULTI_CHOICE` (engine instrument type `PRED`) |
| Bet `status` | prediction market | lifecycle values incl. `ACTIVE`, `RESOLVED` (see `GET /v1/bets` for the full list) |

> `accessRightsFilter` is the **current** parameter name. Older `accessRights` /
> `accessTypeFilter` are deprecated and may be rejected.

## gRPC enums (from the proto)

**Order side** — `PBOrderSideExternal`: `ORDER_SIDE_UNSPECIFIED`, `ORDER_SIDE_BUY`, `ORDER_SIDE_SELL`

**Client access rights** — `PBClientAccessRightsTypeExternal`: `…_UNSPECIFIED`, `…_FULL`, `…_CLOSE_ONLY`, `…_TRADING_DISABLED`, `…_TRADING_AND_LOGIN_DISABLED`, `…_LOCKED_CLOSE_ONLY`

**Pending type** — `PBPendingTypeExternal`: `…_UNSPECIFIED`, `…_LIMIT`, `…_STOP`

**Instrument type** — `PBInstrumentTypeExternal`: `…_UNSPECIFIED`, `…_FOREX`, `…_CFD`, `…_FOREXCFD`, `…_PRED`

**Order update type** — `PBRequestUpdateTypeExternal`: `…_UNSPECIFIED`, `…_NEW`, `…_UPDATE`, `…_CLOSED`, `…_PROFIT_CHANGE`, `…_PARTIALLY_CLOSED`

**Ledger primary operation** — `PBHistoryOperationTypeExternal`: `…_DEPOSIT`, `…_WITHDRAWAL`, `…_CREDIT_IN`, `…_CREDIT_OUT`, `…_AGENT_COMMISSION`, `…_COMMISSIONS`, `…_SWAPS`, `…_OTHER`, `…_CLOSED_POSITION` (+ `…_UNSPECIFIED`)

**Ledger sub-type** — `PBAdditionalTypeExternal` (34 values): incl. `…_CORRECTION`, `…_REVENUE_SHARE`, `…_INVOICE_PAYMENT`, `…_SETTLEMENT`, `…_INACTIVITY_FEE`, `…_BONUS_IN_OUT`, `…_STORAGE_FEE`, `…_M2P`, `…_BANK`, `…_CRYPTO`, `…_CPA`, `…_DEPOSIT_BONUS`, `…_CASHBACK`, `…_IB_COMMISSION`, `…_INTERNAL_TRANSFER`, `…_PERFORMANCE_FEE`, `…_MONTHLY_FEE`, `…_MARGIN_LIMIT`, … (full list in proto)

**Group config enums** (from group streams / `POST /v1/groups`):
- `PBMarginCalculationTypeExternal`: `UNREALIZED_LOSS_ONLY`, `UNREALIZED_PROFIT_LOSS`
- `PBStopoutAndMarginCallTypeExternal`: `MARGIN_LEVEL_PERCENTAGE`, `ABSOLUTE_EQUITY_USD`, `OFF`
- `PBHedgeMarginCalculationTypeExternal`: `NETTING`, `LARGER_LEG`
- `PBSwapTypeExternal`: `POINTS`, `PERCENTS`, `NOT_DEFINED`
- `PBCommissionTypeExternal`: `USD_PER_MILLION`, `USD_PER_CONTRACT`, `USD_PER_LOT`, `PERMILLS`, `POINTS`

**Symbol/termination** — `PBTerminationTypeExternal`: `EXPIRATION`, `ROLLOVER`

**Deletion reasons** (in delete events):
- `PBTradingAccountDeletedReasonExternal`: `ACCOUNT_DELETED`, `RIGHTS_REVOKED`, `ACCOUNT_INTERNAL_ERROR`
- `PBGroupDeletedReasonExternal`: `DELETED`

> **Forward-compat:** the API adds enum members over time. Treat an unknown value
> as "other" rather than crashing — historically a missing enum mapping on the
> server side has caused `500`s, so don't make the same mistake on the client.
