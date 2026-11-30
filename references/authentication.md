# Authentication

Broker API v2 uses **token-based Bearer authentication**. One token represents one
broker admin account; the `brokerID` is encoded inside it, so every call is
automatically scoped to your broker.

## Obtaining a token

Tokens are issued by Match-Trade **IT-Support** (`itsupport@match-trade.com`). A
token is valid **until revoked** (the demo admin token is permanent and does not
expire). There is no login/refresh handshake — you are given the token directly.

> Keep the token secret. Never commit it. This skill reads it from a local,
> git-ignored `.local.md` file (copy `.local.md.example`). Never paste a real token
> into shared references or code.

## Using the token

### REST
Send it on **every** request as an HTTP header:

```
Authorization: Bearer <YOUR_TOKEN>
```

### gRPC
gRPC has no HTTP headers — pass the same value as **metadata** under the
`authorization` key:

```
authorization: Bearer <YOUR_TOKEN>
```

Python example (generic — adapt the stub/method to the service you call):

```python
import grpc

# Secure channel (public hostnames — recommended)
channel = grpc.secure_channel(
    "grpc-broker-api-v2-mtruat.match-trade.com:8083",
    grpc.ssl_channel_credentials(),
)
metadata = [("authorization", "Bearer <YOUR_TOKEN>")]
stub = EquityServiceExternalStub(channel)
for resp in stub.getEquityStream(PBEquityRequestExternal(), metadata=metadata):
    handle(resp)
```

## Always use TLS

All communication must go over encrypted channels (TLS/SSL, port 443 for REST).
Unencrypted or insecure connections may be rejected by the server and will cause
auth/connection failures.

## What auth failures look like

| Code | Body `detail` (typical) | Meaning |
|---|---|---|
| `401 Unauthorized` | `Authorization information is missing or invalid.` | No token, malformed header, wrong scheme, or revoked/expired token. |
| `403 Forbidden` | `Access denied.` | Token is valid but lacks permission for this resource (e.g. Prediction Market needs a dedicated permission; wrong environment/scope). |

A `403` with a JSON body is an **application-level** decision (your token can't do
this). A `403`/blocked response with an **HTML** body usually means you were
stopped *before* the API (network/proxy/geo) — not a token problem. See
`troubleshooting.md`.
