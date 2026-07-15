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
| `orderSide` | open position / pending order **requests** | `BUY`, `SELL` |
| `side` | correction order request; **all position objects in responses** (open/closed positions use `side`, never `orderSide` — live-verified + docs) | `BUY`, `SELL` (combined forms like `SELL LIMIT` appear in examples) |
| pending `type` | create pending order | `LIMIT`, `STOP` |
| candle `interval` | `/v1/candles` | `M1`, `M5`, `M15`, `M30`, `H1`, `H4`, `D1` |
| order `statuses` | orders-history filter | `ADDED`, `CANCELLED`, `PARTIALLY_FILLED`, `FILLED`, `REJECTED`, `ACTIVATED`, `PROCESSED`, `ACTIVE_ORDER_PRICE_EDITED` |
| Bet `type` | prediction market | `BINARY`, `MULTI_CHOICE` (engine instrument type `PRED`) |
| Bet `status` | prediction market | lifecycle values incl. `ACTIVE`, `RESOLVED` (see `GET /v1/bets` for the full list) |

> `accessRightsFilter` is the **current** parameter name. Older `accessRights` /
> `accessTypeFilter` are deprecated and may be rejected.

## gRPC enums (from the proto)

Each table below maps the **fully-qualified gRPC constant** to the **REST
bare-string** you'd send/receive for the same value (the `*_UNSPECIFIED = 0`
member has no REST equivalent — it's the unset proto default).

**Order side** — `PBOrderSideExternal`

| gRPC constant | REST bare-string |
|---|---|
| `ORDER_SIDE_UNSPECIFIED` | *n/a — not sent over REST* |
| `ORDER_SIDE_BUY` | `BUY` |
| `ORDER_SIDE_SELL` | `SELL` |

**Client access rights** — `PBClientAccessRightsTypeExternal`

| gRPC constant | REST bare-string |
|---|---|
| `CLIENT_ACCESS_RIGHTS_TYPE_UNSPECIFIED` | *n/a* |
| `CLIENT_ACCESS_RIGHTS_TYPE_FULL` | `FULL` |
| `CLIENT_ACCESS_RIGHTS_TYPE_CLOSE_ONLY` | `CLOSE_ONLY` |
| `CLIENT_ACCESS_RIGHTS_TYPE_TRADING_DISABLED` | `TRADING_DISABLED` |
| `CLIENT_ACCESS_RIGHTS_TYPE_TRADING_AND_LOGIN_DISABLED` | `TRADING_AND_LOGIN_DISABLED` |
| `CLIENT_ACCESS_RIGHTS_TYPE_LOCKED_CLOSE_ONLY` | `LOCKED_CLOSE_ONLY` |

**Pending type** — `PBPendingTypeExternal`

| gRPC constant | REST bare-string |
|---|---|
| `PENDING_TYPE_UNSPECIFIED` | *n/a* |
| `PENDING_TYPE_LIMIT` | `LIMIT` |
| `PENDING_TYPE_STOP` | `STOP` |

**Instrument type** — `PBInstrumentTypeExternal`

| gRPC constant | REST bare-string |
|---|---|
| `INSTRUMENT_TYPE_UNSPECIFIED` | *n/a* |
| `INSTRUMENT_TYPE_FOREX` | `FOREX` |
| `INSTRUMENT_TYPE_CFD` | `CFD` |
| `INSTRUMENT_TYPE_FOREXCFD` | `FOREXCFD` |
| `INSTRUMENT_TYPE_PRED` | `PRED` |

**Order update type** — `PBRequestUpdateTypeExternal`

| gRPC constant | REST bare-string |
|---|---|
| `REQUEST_UPDATE_TYPE_UNSPECIFIED` | *n/a* |
| `REQUEST_UPDATE_TYPE_NEW` | `NEW` |
| `REQUEST_UPDATE_TYPE_UPDATE` | `UPDATE` |
| `REQUEST_UPDATE_TYPE_CLOSED` | `CLOSED` |
| `REQUEST_UPDATE_TYPE_PROFIT_CHANGE` | `PROFIT_CHANGE` |
| `REQUEST_UPDATE_TYPE_PARTIALLY_CLOSED` | `PARTIALLY_CLOSED` |

**Ledger primary operation** — `PBHistoryOperationTypeExternal`

| gRPC constant | REST bare-string |
|---|---|
| `HISTORY_OPERATION_TYPE_UNSPECIFIED` | *n/a* |
| `HISTORY_OPERATION_TYPE_DEPOSIT` | `DEPOSIT` |
| `HISTORY_OPERATION_TYPE_WITHDRAWAL` | `WITHDRAWAL` |
| `HISTORY_OPERATION_TYPE_CREDIT_IN` | `CREDIT_IN` |
| `HISTORY_OPERATION_TYPE_CREDIT_OUT` | `CREDIT_OUT` |
| `HISTORY_OPERATION_TYPE_AGENT_COMMISSION` | `AGENT_COMMISSION` |
| `HISTORY_OPERATION_TYPE_COMMISSIONS` | `COMMISSIONS` |
| `HISTORY_OPERATION_TYPE_SWAPS` | `SWAPS` |
| `HISTORY_OPERATION_TYPE_OTHER` | `OTHER` |
| `HISTORY_OPERATION_TYPE_CLOSED_POSITION` | `CLOSED_POSITION` |

> (The plural `COMMISSIONS` next to the singular `CLOSED_POSITION` is intentional
> naming from the source enum, not a typo — a single closed position can generate
> **multiple** commission ledger entries (one per open/close leg; see
> `trading-data.md`), while a `CLOSED_POSITION` entry is always singular per close.)

**Ledger sub-type** — `PBAdditionalTypeExternal` (34 values total; most commonly seen ones below)

| gRPC constant | REST bare-string |
|---|---|
| `ADDITIONAL_TYPE_LEDGER_NONE` | *n/a — no sub-type* |
| `ADDITIONAL_TYPE_CORRECTION` | `CORRECTION` |
| `ADDITIONAL_TYPE_REVENUE_SHARE` | `REVENUE_SHARE` |
| `ADDITIONAL_TYPE_INVOICE_PAYMENT` | `INVOICE_PAYMENT` |
| `ADDITIONAL_TYPE_SETTLEMENT` | `SETTLEMENT` |
| `ADDITIONAL_TYPE_INACTIVITY_FEE` | `INACTIVITY_FEE` |
| `ADDITIONAL_TYPE_BONUS_IN_OUT` | `BONUS_IN_OUT` |
| `ADDITIONAL_TYPE_STORAGE_FEE` | `STORAGE_FEE` |
| `ADDITIONAL_TYPE_M2P` | `M2P` |
| `ADDITIONAL_TYPE_BANK` | `BANK` |
| `ADDITIONAL_TYPE_CRYPTO` | `CRYPTO` |
| `ADDITIONAL_TYPE_CPA` | `CPA` |
| `ADDITIONAL_TYPE_DEPOSIT_BONUS` | `DEPOSIT_BONUS` |
| `ADDITIONAL_TYPE_CASHBACK` | `CASHBACK` |
| `ADDITIONAL_TYPE_IB_COMMISSION` | `IB_COMMISSION` |
| `ADDITIONAL_TYPE_INTERNAL_TRANSFER` | `INTERNAL_TRANSFER` |
| `ADDITIONAL_TYPE_PERFORMANCE_FEE` | `PERFORMANCE_FEE` |
| `ADDITIONAL_TYPE_MONTHLY_FEE` | `MONTHLY_FEE` |
| `ADDITIONAL_TYPE_MARGIN_LIMIT` | `MARGIN_LIMIT` |
| *(21 more)* | same `ADDITIONAL_TYPE_<X>` → `<X>` pattern — full list in `broker_api_v2.proto` |

**Group config enums** (from group streams / `POST /v1/groups`):

*Margin calculation type* — `PBMarginCalculationTypeExternal`

| gRPC constant | REST bare-string |
|---|---|
| `MARGIN_CALCULATION_TYPE_UNSPECIFIED` | *n/a* |
| `MARGIN_CALCULATION_TYPE_UNREALIZED_LOSS_ONLY` | `UNREALIZED_LOSS_ONLY` |
| `MARGIN_CALCULATION_TYPE_UNREALIZED_PROFIT_LOSS` | `UNREALIZED_PROFIT_LOSS` |

*Stopout / margin-call type* — `PBStopoutAndMarginCallTypeExternal`

| gRPC constant | REST bare-string |
|---|---|
| `STOPOUT_AND_MARGIN_CALL_TYPE_UNSPECIFIED` | *n/a* |
| `STOPOUT_AND_MARGIN_CALL_TYPE_MARGIN_LEVEL_PERCENTAGE` | `MARGIN_LEVEL_PERCENTAGE` |
| `STOPOUT_AND_MARGIN_CALL_TYPE_ABSOLUTE_EQUITY_USD` | `ABSOLUTE_EQUITY_USD` |
| `STOPOUT_AND_MARGIN_CALL_TYPE_OFF` | `OFF` |

*Hedge margin calculation type* — `PBHedgeMarginCalculationTypeExternal`

| gRPC constant | REST bare-string |
|---|---|
| `HEDGE_MARGIN_CALCULATION_TYPE_UNSPECIFIED` | *n/a* |
| `HEDGE_MARGIN_CALCULATION_TYPE_NETTING` | `NETTING` |
| `HEDGE_MARGIN_CALCULATION_TYPE_LARGER_LEG` | `LARGER_LEG` |

*Swap type* — `PBSwapTypeExternal`

| gRPC constant | REST bare-string |
|---|---|
| `SWAP_TYPE_UNSPECIFIED` | *n/a* |
| `SWAP_TYPE_POINTS` | `POINTS` |
| `SWAP_TYPE_PERCENTS` | `PERCENTS` |
| `SWAP_TYPE_NOT_DEFINED` | `NOT_DEFINED` |

*Commission type* — `PBCommissionTypeExternal`

| gRPC constant | REST bare-string |
|---|---|
| `COMMISSION_TYPE_UNSPECIFIED` | *n/a* |
| `COMMISSION_TYPE_USD_PER_MILLION` | `USD_PER_MILLION` |
| `COMMISSION_TYPE_USD_PER_CONTRACT` | `USD_PER_CONTRACT` |
| `COMMISSION_TYPE_USD_PER_LOT` | `USD_PER_LOT` |
| `COMMISSION_TYPE_PERMILLS` | `PERMILLS` |
| `COMMISSION_TYPE_POINTS` | `POINTS` |

**Symbol/termination** — `PBTerminationTypeExternal`

| gRPC constant | REST bare-string |
|---|---|
| `TERMINATION_TYPE_UNSPECIFIED` | *n/a* |
| `TERMINATION_TYPE_EXPIRATION` | `EXPIRATION` |
| `TERMINATION_TYPE_ROLLOVER` | `ROLLOVER` |

**Deletion reasons** (in delete events)

*`PBTradingAccountDeletedReasonExternal`*

| gRPC constant | REST bare-string |
|---|---|
| `TRADING_ACCOUNT_DELETED_REASON_UNSPECIFIED` | *n/a* |
| `TRADING_ACCOUNT_DELETED_REASON_ACCOUNT_DELETED` | `ACCOUNT_DELETED` |
| `TRADING_ACCOUNT_DELETED_REASON_RIGHTS_REVOKED` | `RIGHTS_REVOKED` |
| `TRADING_ACCOUNT_DELETED_REASON_ACCOUNT_INTERNAL_ERROR` | `ACCOUNT_INTERNAL_ERROR` |

*`PBGroupDeletedReasonExternal`*

| gRPC constant | REST bare-string |
|---|---|
| `GROUP_DELETED_REASON_UNSPECIFIED` | *n/a* |
| `GROUP_DELETED_REASON_DELETED` | `DELETED` |

> **Forward-compat:** the API adds enum members over time. Treat an unknown value
> as "other" rather than crashing — historically a missing enum mapping on the
> server side has caused `500`s, so don't make the same mistake on the client.
