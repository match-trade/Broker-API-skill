# gRPC streaming

Broker API v2 exposes **9 server-streaming** gRPC endpoints for real-time data.
Every RPC is `request → stream<response>`: you send one request, the server keeps
the stream open and pushes messages as events occur.

- **Protocol**: gRPC over HTTP/2. **Auth**: `authorization: Bearer <token>` in
  **metadata** (see `authentication.md`).
- **Host**: sandbox `grpc-broker-api-v2-mtruat.match-trade.com`; production is
  per-broker (ask IT-Support). Default **port 8083**, TLS on public hosts.
- **Proto**: `assets/broker_api_v2.proto` (package
  `com.matchtrade.mtr.broker_api.grpc`; `java_multiple_files = true`).
- **Heartbeat**: each stream emits `bool heartbeat = true` roughly every **30s**
  when there's no data event — use it as a liveness signal; if heartbeats stop,
  reconnect.

## The streams

| RPC | Request → (stream) Response | Request filters |
|---|---|---|
| `getEquityStream` | `PBEquityRequestExternal` → `PBEquityStreamResponseExternal` | `groups[]`, `logins[]`, `accessRightsFilter[]`, `includeStateHistory` |
| `getOpenPositionsStream` | `PBOpenPositionRequestExternal` → `PBOpenPositionsStreamResponseExternal` | `groups[]`, `logins[]` |
| `getOrdersUpdateStream` | `PBOrdersUpdateStreamRequestExternal` → `PBOrdersUpdateStreamResponseExternal` | `logins[]`, `groups[]`, `accessRightsFilter[]` |
| `getQuotationsWithMarkupStream` | `PBQuotationsWithMarkupStreamRequestExternal` → `PBQuotationSimpleExternal` | `symbols[]`, `group?`, `throttlingMs?`, `smartThrottling?` |
| `getLedgersStream` | `PBLedgersRequestExternal` → `PBLedgersStreamResponseExternal` | `logins[]`, `groups[]`, `historyOperationType[]`, `additionalTypes[]` |
| `getGroupChangesStream` | `PBGroupChangeStreamRequestExternal` → `PBGroupChangeStreamResponseExternal` | `groups[]` |
| `getSymbolsChangedStream` | `PBSymbolChangedRequestExternal` → `PBSymbolChangedStreamResponseExternal` | *(none — all symbols)* |
| `getTradingAccountInfoChangedStream` | `PBTradingAccountInfoChangedRequestExternal` → `PBTradingAccountInfoChangedStreamResponseExternal` | `groups[]`, `accessRightsFilter[]` |
| `getTradingEventsStream` | `PBTradingEventsStreamRequestExternal` → `PBTradingEventsStreamResponseExternal` | `logins[]`, `groups[]`, `accessRightsFilter[]` |

`getTradingEventsStream` carries order activations, margin calls, stop-outs, and
TP/SL events — the authoritative source for "what happened" after a trade ack.

## Generating stubs

The proto uses `proto3`. Generate client stubs from `assets/broker_api_v2.proto`:

**Python**
```bash
python -m pip install grpcio grpcio-tools
python -m grpc_tools.protoc -I assets \
  --python_out=. --grpc_python_out=. assets/broker_api_v2.proto
```

**Java** (Maven `protobuf-maven-plugin`, or):
```bash
protoc -I assets --java_out=src/main/java --grpc-java_out=src/main/java \
  assets/broker_api_v2.proto
```
Generated Java lands in package `com.matchtrade.mtr.broker_api.grpc`.

> **Proto package note:** the gRPC package was renamed `mtr_broker_api` →
> `mtr.broker_api` in a recent release. If you have old generated stubs, regenerate
> them — mismatched packages break stream deserialization.

See `scripts/grpc_quickstart.py` for a runnable Python consumer (with heartbeat
handling + reconnect) and `assets/snippets/grpc_client.java` for Java.

## Operational tips

- **Reconnect with backoff** on stream end / error / missing heartbeats; re-send
  the request to resubscribe. Streams are long-lived but not eternal.
- **Filter server-side** via the request fields (`logins`/`groups`/`symbols`)
  rather than subscribing to everything and filtering client-side.
- **Quotations throttling**: use `throttlingMs` / `smartThrottling` to cap message
  rate for high-frequency symbols.
- In the **shared sandbox** (`brokerID=0`) you may receive events for accounts and
  groups created by other integrations — filter by your own `logins`/`groups`.
