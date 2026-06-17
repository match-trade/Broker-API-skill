# Changelog

All notable changes to this skill are documented here. This project adheres to
[Semantic Versioning](https://semver.org/).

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
