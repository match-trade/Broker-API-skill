# Environments

The Broker API v2 is deployed **per broker**. Your production host is issued to you
by Match-Trade during onboarding; the shared demo/UAT host is used for integration
testing.

## REST base URLs

| Env | Base URL | Notes |
|---|---|---|
| **Sandbox / UAT** | `https://broker-api-v2-mtruat.match-trade.com` | Shared sandbox (the host the official docs use). `brokerID = 0` is common to all accounts — you may see other integrations' test data. May have downtime. The older `broker-api-v2-demo.match-trader.com` host still answers, but the docs no longer reference it. |
| **Production** | `https://broker-api-v2-<clientName>.match-trader.com` | Per-broker hostname. Ask Match-Trade IT-Support for your exact URL. |

REST paths are prefixed with `/v1` (e.g. `POST https://broker-api-v2-mtruat.match-trade.com/v1/user-accounts`) —
except `withdraw`, `credit-in` and `credit-out`, which are under **`/v2`** (see
`balance-operations.md`).

## gRPC endpoint

| Env | Host | Notes |
|---|---|---|
| **Sandbox / UAT** | `grpc-broker-api-v2-mtruat.match-trade.com` | Server-streaming gRPC over HTTP/2. |
| **Production** | `grpc-broker-api-v2-<clientName>.match-trader.com` | Per-broker. |

- **Transport**: TLS on public hostnames (use `grpc.ssl_channel_credentials()` /
  the secure-channel equivalent). Insecure channels only for internal/private hosts.
- **Default gRPC port**: `8083`.
- Auth uses gRPC **metadata**, not HTTP headers (see `authentication.md`).

## Conventions that apply everywhere

- **Time**: server time is **GMT (UTC+0)**. All date-time fields are **RFC 3339**,
  e.g. `2024-01-13T09:20:04.651Z`. Send UTC; don't send local offsets and assume
  conversion.
- **Rate limits**: **120 requests/minute per endpoint** and **60 requests/minute for
  bulk endpoints** (e.g. `bulk-delete`). Above that you get `429` —
  batch with the `*-by-ids` / bulk endpoints and the gRPC streams instead of
  polling tight loops.
  - Treat this number as a **ceiling to stay under**, not a budget to plan up
    to. It's shared per token/broker across every caller (parallel workers,
    retries, other services on the same token), so designing to run right up
    against the limit leaves no headroom and trips `429` sooner than expected.
    Client-side throttle comfortably below it — see `troubleshooting.md` §12.
- **brokerID** is encoded in your token and scopes every call. You never pass it
  explicitly. In the shared sandbox it is `0`.
- **Content-Type**: `application/json` for all REST bodies.
- **HTTPS only.** Plain-HTTP / insecure connections may be rejected.

## Picking the environment in code

`scripts/broker_api.py` reads `base_url` and `token` from `.local.md` (copy
`.local.md.example`). It defaults to the **sandbox** environment and refuses to call a
production host unless you pass `--prod` (so a stray script run can't touch live
broker data).
