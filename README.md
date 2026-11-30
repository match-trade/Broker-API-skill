# Match-Trader Broker API v2 — Integration Skill

A ready-to-use integration toolkit for the **Match-Trader Broker API v2**
(`broker-api-v2`) — the REST + gRPC API for connecting directly to the
**Match-Trader** trading platform.

This package helps you (and AI coding assistants) build, call, and debug Broker
API v2 integrations correctly the first time: account provisioning, funding,
dealing, reporting, the Prediction Market, and real-time data streams — with the
non-obvious rules that most often trip integrators called out up front.

## Who this is for

CRM providers, payment and onboarding systems, social/copy-trading platforms,
risk tools, and any service integrating directly with Match-Trader.

## What it covers

| Area | Coverage |
|---|---|
| REST API | All **47** endpoints — user accounts (incl. one-time-token SSO), trading accounts, balance operations, trading, trading data, prediction market |
| gRPC streaming | All **9** server-streaming services + the full `.proto` |
| Authentication | Bearer-token, for both REST headers and gRPC metadata |
| Client tooling | Python client + CLI, gRPC quickstart, machine-readable endpoint catalogue |
| Languages | Python, Node.js/TypeScript, cURL, Java |
| Reliability | Optimistic locking, idempotency, error model, troubleshooting decision trees |

## Quick start

1. **Get a token.** Request an API token from Match-Trade IT-Support
   (`itsupport@match-trade.com`). Use the sandbox environment for integration testing.
2. **Configure credentials.** Copy `.local.md.example` to `.local.md` and paste
   your token. (`.local.md` is git-ignored — never commit it.)
3. **Verify connectivity** (read-only):
   ```bash
   python scripts/broker_api.py smoke
   ```
4. **Make calls:**
   ```bash
   python scripts/broker_api.py get /v1/group-names
   python scripts/broker_api.py create-user client@example.com 'Abcd123$xyz'
   python scripts/broker_api.py patch-trading-account 149937 '{"leverageRatioPercent":200}'
   ```
5. **Stream over gRPC** (`pip install grpcio grpcio-tools`):
   ```bash
   python scripts/grpc_quickstart.py --stream equity
   ```

The client defaults to the **sandbox** environment and refuses production hosts
unless you explicitly pass `--prod`.

## Layout

```
SKILL.md                     entry point — essentials + index
references/                  deep documentation (read on demand)
  environments.md            base URLs, gRPC host, time, rate limit
  authentication.md          Bearer token (REST header & gRPC metadata)
  endpoints-rest.md          all 47 REST endpoints by section
  error-model.md             error body + status codes + retry guidance
  user-accounts.md           lifecycle, duplicate handling (409)
  trading-accounts.md        create/update + optimistic locking
  balance-operations.md      non-idempotency + reconciliation
  trading.md                 dealing, acknowledgement model, partial responses
  trading-data.md            read endpoints, filters, candles (size ≤ 1000)
  prediction-market.md       bets/outcomes, YES/NO PRED instruments
  grpc-streaming.md          9 streams, heartbeat, stub generation
  enums.md                   REST + gRPC enums
  troubleshooting.md         symptom → check → fix decision trees
scripts/
  broker_api.py              REST client + CLI (sandbox-default)
  grpc_quickstart.py         gRPC stream consumer (compiles the proto)
  endpoints.json             machine-readable catalogue (full field schemas)
assets/
  broker_api_v2.proto        gRPC contract (9 services, 45 messages, 15 enums)
  examples/                  ready-to-send request bodies
  snippets/                  cURL, Node.js/TypeScript, Java (REST + gRPC)
```

## Conventions

- Server time is **GMT (UTC+0)**; timestamps are **RFC 3339**.
- Rate limits: **120 requests/minute per endpoint**, **60 requests/minute for bulk endpoints**.
- All traffic must use **TLS/HTTPS**.

## Support & documentation

- **API documentation:** https://app.theneo.io/match-trade/broker-api-v2/introduction
- **Token & access:** itsupport@match-trade.com
- **Product:** https://match-trade.com

---

Naming: **Match-Trader** (platform), **MTR** (abbreviation), **Match-Trade
Technologies** (company).

© Match-Trade Technologies. Released under the MIT License — see `LICENSE`.
