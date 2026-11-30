#!/usr/bin/env python3
"""
Match-Trader Broker API v2 — gRPC streaming quickstart (Python).

Compiles assets/broker_api_v2.proto on the fly, opens a TLS channel with the
Bearer token in metadata, subscribes to a server-streaming RPC, prints messages,
treats `heartbeat` as liveness, and reconnects with backoff.

Requirements:
    pip install grpcio grpcio-tools

Creds from env (or .local.md via broker_api.py): MTR_TOKEN, optional MTR_GRPC_HOST.

Usage:
    python grpc_quickstart.py                 # equity stream on the sandbox host
    python grpc_quickstart.py --stream positions --logins 149937
    python grpc_quickstart.py --stream quotations --symbols EURUSD,GBPUSD

Streams: equity | positions | orders | quotations | ledgers | groups | symbols |
         account-info | trading-events
"""
from __future__ import annotations
import argparse, importlib, os, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
PROTO = os.path.normpath(os.path.join(HERE, "..", "assets", "broker_api_v2.proto"))
PROTO_DIR = os.path.dirname(PROTO)
DEFAULT_HOST = os.environ.get("MTR_GRPC_HOST", "grpc-broker-api-v2-mtruat.match-trade.com")
PORT = int(os.environ.get("MTR_GRPC_PORT", "8083"))

# rpc -> (Service stub class, method name, Request class, request-builder)
STREAMS = {
    "equity":         ("EquityServiceExternalStub", "getEquityStream", "PBEquityRequestExternal"),
    "positions":      ("PositionsServiceExternalStub", "getOpenPositionsStream", "PBOpenPositionRequestExternal"),
    "orders":         ("OrderServiceExternalStub", "getOrdersUpdateStream", "PBOrdersUpdateStreamRequestExternal"),
    "quotations":     ("QuotationsServiceExternalStub", "getQuotationsWithMarkupStream", "PBQuotationsWithMarkupStreamRequestExternal"),
    "ledgers":        ("LedgerServiceExternalStub", "getLedgersStream", "PBLedgersRequestExternal"),
    "groups":         ("GroupServiceExternalStub", "getGroupChangesStream", "PBGroupChangeStreamRequestExternal"),
    "symbols":        ("SymbolsServiceExternalStub", "getSymbolsChangedStream", "PBSymbolChangedRequestExternal"),
    "account-info":   ("AccountInfoServiceExternalStub", "getTradingAccountInfoChangedStream", "PBTradingAccountInfoChangedRequestExternal"),
    "trading-events": ("TradingEventsServiceExternalStub", "getTradingEventsStream", "PBTradingEventsStreamRequestExternal"),
}


def compile_stubs():
    """Generate *_pb2.py / *_pb2_grpc.py from the proto into a temp dir and import them."""
    try:
        from grpc_tools import protoc  # noqa
    except ImportError:
        sys.exit("Missing deps. Run: pip install grpcio grpcio-tools")
    outdir = os.path.join(tempfile.gettempdir(), "mtr_broker_grpc_stubs")
    os.makedirs(outdir, exist_ok=True)
    from grpc_tools import protoc
    rc = protoc.main([
        "protoc", f"-I{PROTO_DIR}",
        f"--python_out={outdir}", f"--grpc_python_out={outdir}", PROTO,
    ])
    if rc != 0:
        sys.exit(f"protoc failed (rc={rc})")
    sys.path.insert(0, outdir)
    base = os.path.basename(PROTO)[:-6]  # strip .proto
    pb2 = importlib.import_module(f"{base}_pb2")
    pb2_grpc = importlib.import_module(f"{base}_pb2_grpc")
    return pb2, pb2_grpc


def build_request(pb2, req_cls_name, args):
    cls = getattr(pb2, req_cls_name)
    kwargs = {}
    fields = {f.name for f in cls.DESCRIPTOR.fields}
    if args.logins and "logins" in fields:
        kwargs["logins"] = args.logins.split(",")
    if args.groups and "groups" in fields:
        kwargs["groups"] = args.groups.split(",")
    if args.symbols and "symbols" in fields:
        kwargs["symbols"] = args.symbols.split(",")
    return cls(**kwargs)


def run(args):
    import grpc
    token = os.environ.get("MTR_TOKEN")
    if not token:
        sys.exit("Set MTR_TOKEN (the same Bearer token used for REST).")
    pb2, pb2_grpc = compile_stubs()
    stub_name, method, req_cls = STREAMS[args.stream]
    metadata = [("authorization", f"Bearer {token}")]

    backoff = 1.0
    while True:
        try:
            creds = grpc.ssl_channel_credentials()
            channel = grpc.secure_channel(f"{args.host}:{args.port}", creds)
            stub = getattr(pb2_grpc, stub_name)(channel)
            request = build_request(pb2, req_cls, args)
            print(f"[connect] {args.stream} -> {method} @ {args.host}:{args.port}")
            for msg in getattr(stub, method)(request, metadata=metadata):
                backoff = 1.0  # healthy traffic resets backoff
                if getattr(msg, "heartbeat", False):
                    print("[heartbeat]")
                    continue
                print(msg)
        except grpc.RpcError as e:
            print(f"[stream error] {e.code()}: {e.details()} — reconnecting in {backoff:.0f}s")
        except KeyboardInterrupt:
            print("\n[bye]"); return
        time.sleep(backoff)
        backoff = min(backoff * 2, 30)


def main():
    ap = argparse.ArgumentParser(description="Broker API v2 gRPC stream consumer")
    ap.add_argument("--stream", choices=list(STREAMS), default="equity")
    ap.add_argument("--host", default=DEFAULT_HOST)
    ap.add_argument("--port", type=int, default=PORT)
    ap.add_argument("--logins", help="comma-separated logins filter")
    ap.add_argument("--groups", help="comma-separated groups filter")
    ap.add_argument("--symbols", help="comma-separated symbols filter (quotations)")
    run(ap.parse_args())


if __name__ == "__main__":
    main()
