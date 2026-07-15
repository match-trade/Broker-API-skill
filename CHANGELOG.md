# Changelog

All notable changes to this skill are documented here. This project adheres to
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Fixed
- **All response example files (`assets/examples/*_response.json`) and every `response`
  schema in `scripts/endpoints.json` regenerated from the official broker-api-v2 docs
  response schemas** (cross-checked against live-verified integrator captures). The previous
  versions were reconstructed, not captured, and were wrong on high-stakes facts:
  - closed-positions: envelope is `{closedPositions: [...]}` (not a bare array); items use
    `id` (not `positionId`) and `side` (not `orderSide`), include `alias` and
    `closingOrderId`, and carry **no `login` or `group`** — you cannot attribute rows to an
    account when querying multiple logins.
  - `GET /v1/trading-accounts`: Spring page envelope `{content, ...}` (not a flat array);
    `version` is a JSON number.
  - symbols: `volumeMin`/`volumeMax`/`volumeStep` are numbers; added `alias`, `swapType`,
    `bidMarkup`/`askMarkup`, `isFixedLeverage`, `tags`.
  - bets: items have `imageUrl` and `created`, and **no `description`** field.
  - outcomes: added `title`, `result`, `resolvedDate`.
  - ledgers: response is grouped per account `[{login, group, operations: [...]}]`.
- `references/trading-data.md` pagination table corrected (trading-accounts is a Spring
  page, not a flat array); added the "Closed positions carry no `login`" section.
- `references/prediction-market.md`: documented Bet list-item fields and the Outcome
  `title`/`result`/`resolvedDate` fields.
- `references/enums.md`: clarified `orderSide` (requests) vs `side` (all response position
  objects).

## [1.0.0]

Initial release — Match-Trader Broker API v2 integration skill.

### Added
- Complete REST coverage: all 46 endpoints across User Accounts, Trading
  Accounts, Balance Operations, Trading, Trading Data, and Prediction Market,
  with a machine-readable catalogue (`scripts/endpoints.json`).
- Complete gRPC coverage: all 9 server-streaming services, the full
  `broker_api_v2.proto`, and a runnable Python stream consumer with heartbeat
  handling and reconnection.
- `scripts/broker_api.py` — stdlib-only REST client + CLI: Bearer auth,
  sandbox-default with explicit production opt-in, JSON error parsing,
  automatic retry on optimistic-lock `version` conflicts, and a pagination
  helper that handles both response shapes.
- Reference library: authentication, environments, endpoints, per-domain
  guides, enums (REST + gRPC), error model, and a troubleshooting decision tree.
- Language snippets: Python, Node.js/TypeScript, cURL, and Java (REST + gRPC).
- Example request bodies for the most common operations.

### Notes
- Documents the key integration gotchas: optimistic locking, non-idempotent
  balance operations, acknowledgement-only trade responses, the
  `accessRightsFilter` parameter name, and `GET /v1/candles` `size` (≤1000).
- No credentials are shipped — provide your own via `.local.md` (git-ignored)
  or the `MTR_BASE` / `MTR_TOKEN` environment variables.
