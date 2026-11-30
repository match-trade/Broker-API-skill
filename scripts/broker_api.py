#!/usr/bin/env python3
"""
Match-Trader Broker API v2 — minimal, stdlib-only REST client + CLI.

Auth: Bearer token on every request. Defaults to the DEMO/UAT environment and
refuses to call a production host unless you explicitly opt in (so a stray run
can't touch live broker data).

Credentials are resolved in this order:
  1. env vars  MTR_BASE / MTR_TOKEN
  2. a `.local.md` file (next to this script, or in the skill root, or CWD)
     containing simple `key: value` lines:
         base_url: https://broker-api-v2-mtruat.match-trade.com
         token: <your-token>
  (copy `.local.md.example` to `.local.md` — it is git-ignored)

CLI examples:
    python broker_api.py smoke                       # safe read-only checks
    python broker_api.py get /v1/group-names
    python broker_api.py post /v1/trading-accounts/trading-data/open-positions {}
    python broker_api.py create-user a@b.com 'Abcd123$xyz'
    python broker_api.py patch-trading-account 149937 '{"leverageRatioPercent":200}'
    python broker_api.py get /v1/trading-accounts --prod   # opt in to production
"""
from __future__ import annotations
import json, os, re, sys, time, urllib.request, urllib.error, urllib.parse

DEMO_BASE = "https://broker-api-v2-mtruat.match-trade.com"
SANDBOX_HOST_MARKERS = ("mtruat", "demo")
RATE_LIMIT_PER_MIN = 120          # per endpoint; bulk endpoints: 60/min


class BrokerApiError(Exception):
    """A 4xx/5xx response. `.status` is the HTTP code; `.body` the parsed error."""
    def __init__(self, status, body, raw=""):
        self.status = status
        self.body = body if isinstance(body, dict) else {}
        detail = self.body.get("detail") or self.body.get("title") or raw[:200] or "request failed"
        super().__init__(f"HTTP {status}: {detail}")

    @property
    def type_uri(self):
        return self.body.get("type")

    @property
    def is_version_conflict(self):
        d = (self.body.get("detail") or "").lower()
        return self.status == 409 or (self.status == 400 and "version" in d)

    @property
    def is_duplicate(self):
        t = (self.body.get("type") or "")
        d = (self.body.get("detail") or "").lower()
        return self.status == 409 and ("exist" in d or "duplicate" in d or "already" in t)


def _find_local_md():
    here = os.path.dirname(os.path.abspath(__file__))
    for p in (os.path.join(here, ".local.md"),
              os.path.join(here, "..", ".local.md"),
              os.path.join(os.getcwd(), ".local.md")):
        if os.path.isfile(p):
            return p
    return None


def _load_creds():
    base = os.environ.get("MTR_BASE")
    token = os.environ.get("MTR_TOKEN")
    if not (base and token):
        path = _find_local_md()
        if path:
            for line in open(path, encoding="utf-8"):
                m = re.match(r"\s*([A-Za-z_]+)\s*[:=]\s*(.+?)\s*$", line)
                if not m:
                    continue
                k, v = m.group(1).lower(), m.group(2).strip().strip("`")
                if k in ("base_url", "baseurl", "base") and not base:
                    base = v
                elif k in ("token", "api_key", "apikey") and not token:
                    token = v
    return base or DEMO_BASE, token


class BrokerApi:
    def __init__(self, base_url=None, token=None, allow_prod=False, timeout=30):
        b, t = _load_creds()
        self.base = (base_url or b).rstrip("/")
        self.token = token or t
        self.timeout = timeout
        if not self.token:
            raise SystemExit("No token. Set MTR_TOKEN or create .local.md (see .local.md.example).")
        host_labels = re.split(r"[-.]", urllib.parse.urlparse(self.base).hostname or "")
        if not any(m in host_labels for m in SANDBOX_HOST_MARKERS) and not allow_prod:
            raise SystemExit(
                f"Refusing to call non-sandbox host {self.base!r} without --prod / allow_prod=True.\n"
                f"Use the sandbox env ({DEMO_BASE}) for testing.")

    # ---- core ----
    def request(self, method, path, body=None, query=None):
        url = self.base + path
        if query:
            url += "?" + urllib.parse.urlencode({k: v for k, v in query.items() if v is not None})
        data = None if body is None else json.dumps(body).encode("utf-8")
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header("Authorization", f"Bearer {self.token}")
        req.add_header("Content-Type", "application/json")
        req.add_header("Accept", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                raw = r.read().decode("utf-8", "replace")
                if r.status == 204 or not raw:
                    return None
                return json.loads(raw)
        except urllib.error.HTTPError as e:
            raw = e.read().decode("utf-8", "replace")
            ctype = e.headers.get("Content-Type", "")
            body_parsed = None
            if "json" in ctype or raw.strip().startswith("{"):
                try:
                    body_parsed = json.loads(raw)
                except Exception:
                    body_parsed = None
            if body_parsed is None and "html" in ctype.lower():
                # blocked upstream (proxy/WAF/IP) — not an app/auth error
                raise BrokerApiError(e.code, {"detail": "Blocked before the API (HTML response) — "
                                              "check network/IP allow-listing, not your token."}, raw)
            raise BrokerApiError(e.code, body_parsed, raw)

    def get(self, path, **query):  return self.request("GET", path, query=query or None)
    def post(self, path, body=None): return self.request("POST", path, body=body if body is not None else {})
    def put(self, path, body=None):  return self.request("PUT", path, body=body)
    def delete(self, path, **query): return self.request("DELETE", path, query=query or None)

    # ---- helpers for the gotchas ----
    def patch_trading_account(self, login, changes, retries=3):
        """GET version -> PATCH with it -> re-fetch & retry on version conflict."""
        for attempt in range(retries + 1):
            acct = self.get(f"/v1/trading-accounts/{login}")
            payload = dict(changes)
            payload["version"] = acct.get("version")
            try:
                return self.request("PATCH", f"/v1/trading-accounts/{login}", body=payload)
            except BrokerApiError as e:
                if e.is_version_conflict and attempt < retries:
                    time.sleep(0.3 * (attempt + 1))
                    continue
                raise

    def paginate(self, path, page_param="page", size=100, max_pages=1000, **query):
        """Yield items across pages. Handles both response shapes the API uses:
        Spring `{content,totalElements,totalPages,number,size}` (user/trading accounts)
        and `{items,total,page,size}` (bets), or a bare list."""
        page = 0
        for _ in range(max_pages):
            q = dict(query); q[page_param] = page; q["size"] = size
            res = self.get(path, **q)
            if isinstance(res, dict):
                items = res.get("content") if "content" in res else res.get("items", [])
                total = res.get("totalElements", res.get("total"))
                total_pages = res.get("totalPages")
            else:
                items, total, total_pages = res, None, None
            if not items:
                break
            yield from items
            page += 1
            if total_pages is not None and page >= total_pages:
                break
            if total is not None and page * size >= total:
                break

    # ---- safe smoke test (read-only) ----
    def smoke(self):
        checks = [("GET /v1/group-names", lambda: self.get("/v1/group-names")),
                  ("GET /v1/user-accounts (page 0)", lambda: self.get("/v1/user-accounts", page=0, size=1))]
        out = {}
        for name, fn in checks:
            try:
                r = fn()
                out[name] = {"ok": True, "sample": (r if not isinstance(r, (list,)) else r[:1])}
            except BrokerApiError as e:
                out[name] = {"ok": False, "status": e.status, "detail": str(e)}
        return out


# ----------------------------- CLI -----------------------------
def _main(argv):
    if not argv:
        print(__doc__); return 0
    allow_prod = "--prod" in argv
    argv = [a for a in argv if a != "--prod"]
    cmd, rest = argv[0], argv[1:]

    def _api():
        return BrokerApi(allow_prod=allow_prod)

    try:
        if cmd == "smoke":
            print(json.dumps(_api().smoke(), indent=2, default=str)); return 0
        if cmd == "get":
            print(json.dumps(_api().get(rest[0]), indent=2, default=str)); return 0
        if cmd == "post":
            body = json.loads(rest[1]) if len(rest) > 1 else {}
            print(json.dumps(_api().post(rest[0], body), indent=2, default=str)); return 0
        if cmd == "create-user":
            email, password = rest[0], rest[1]
            print(json.dumps(_api().post("/v1/user-accounts",
                  {"email": email, "password": password}), indent=2, default=str)); return 0
        if cmd == "patch-trading-account":
            login, changes = rest[0], json.loads(rest[1])
            res = _api().patch_trading_account(login, changes)
            print(json.dumps(res, indent=2, default=str) if res else "204 No Content"); return 0
        print(f"unknown command: {cmd}\n{__doc__}"); return 1
    except BrokerApiError as e:
        print(f"API error: {e}", file=sys.stderr)
        if e.body:
            print(json.dumps(e.body, indent=2), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(_main(sys.argv[1:]))
