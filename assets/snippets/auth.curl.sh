#!/usr/bin/env bash
# Broker API v2 — cURL quick reference.
# Token + base URL are read from the environment; never hard-code real creds.
#   export MTR_BASE="https://broker-api-v2-mtruat.match-trade.com"
#   export MTR_TOKEN="<your-token>"
set -euo pipefail
: "${MTR_BASE:?set MTR_BASE}"; : "${MTR_TOKEN:?set MTR_TOKEN}"
AUTH=(-H "Authorization: Bearer ${MTR_TOKEN}" -H "Content-Type: application/json")

# --- Read: list groups (safe smoke test) ---
curl -sS "${AUTH[@]}" "$MTR_BASE/v1/group-names"

# --- Create a user account (201/200 -> uuid; 409 if it already exists on newer builds) ---
curl -sS -X POST "${AUTH[@]}" "$MTR_BASE/v1/user-accounts" \
  -d '{"email":"test@match-trade.com","password":"Abcd123$xyz"}'

# --- Create a trading account under a user ---
USER_UUID="f7290e29-0d78-4c2a-9d6a-33df21d386c0"
curl -sS -X POST "${AUTH[@]}" "$MTR_BASE/v1/user-accounts/${USER_UUID}/trading-accounts" \
  -d '{"group":"testUSD","leverageRatioPercent":100,"accountType":"DEMO",
       "accountDetails":{"firstName":"Name","lastName":"Surname",
       "addressDetails":{"country":"PL"}}}'

# --- Balance: deposit (NON-idempotent -> call once, reconcile via ledgers) ---
LOGIN="149937"
curl -sS -X POST "${AUTH[@]}" "$MTR_BASE/v1/trading-accounts/${LOGIN}/deposit" \
  -d '{"amount":500}'   # returns 200 {"ledgerUid": "..."}; store it for reconciliation

# --- Update trading account with optimistic locking ---
VER=$(curl -sS "${AUTH[@]}" "$MTR_BASE/v1/trading-accounts/${LOGIN}" | python3 -c 'import sys,json;print(json.load(sys.stdin)["version"])')
curl -sS -X PATCH "${AUTH[@]}" "$MTR_BASE/v1/trading-accounts/${LOGIN}" \
  -d "{\"version\":${VER},\"leverageRatioPercent\":200}"   # 204; re-GET & retry on conflict

# --- Trading data: open positions (POST query) ---
curl -sS -X POST "${AUTH[@]}" "$MTR_BASE/v1/trading-accounts/trading-data/open-positions" -d '{}'

# --- Candles: note the param is `size` (<=1000), not `amount` ---
curl -sS "${AUTH[@]}" "$MTR_BASE/v1/candles?symbol=EURUSD&interval=M1&size=500"
