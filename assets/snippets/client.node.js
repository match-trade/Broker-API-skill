/**
 * Broker API v2 — minimal Node.js/TypeScript client (Node 18+, native fetch).
 * Creds from env: MTR_BASE, MTR_TOKEN. Never hard-code real tokens.
 *
 *   const api = new BrokerApi(process.env.MTR_BASE, process.env.MTR_TOKEN);
 *   await api.get("/v1/group-names");
 */
class BrokerApiError extends Error {
  constructor(status, body) {
    super(`HTTP ${status}: ${body?.detail ?? body?.title ?? "request failed"}`);
    this.status = status;
    this.body = body; // {status,title,detail,path,timestamp} on 4xx/5xx
  }
}

class BrokerApi {
  constructor(baseUrl, token) {
    if (!baseUrl || !token) throw new Error("baseUrl and token are required");
    this.base = baseUrl.replace(/\/+$/, "");
    this.token = token;
  }

  async request(method, path, body) {
    const res = await fetch(this.base + path, {
      method,
      headers: {
        Authorization: `Bearer ${this.token}`,
        "Content-Type": "application/json",
      },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
    if (res.status === 204) return null;                 // balance ops / some updates
    const text = await res.text();
    const data = text ? JSON.parse(text) : null;
    if (!res.ok) throw new BrokerApiError(res.status, data); // includes 409 (dup/version)
    return data;
  }

  get(path)        { return this.request("GET", path); }
  post(path, body) { return this.request("POST", path, body); }
  put(path, body)  { return this.request("PUT", path, body); }
  del(path)        { return this.request("DELETE", path); }

  /** Optimistic-locking update: GET version -> PATCH -> retry on conflict. */
  async patchTradingAccount(login, changes, retries = 3) {
    for (let attempt = 0; ; attempt++) {
      const acct = await this.get(`/v1/trading-accounts/${login}`);
      try {
        return await this.request("PATCH", `/v1/trading-accounts/${login}`, {
          ...changes,
          version: acct.version,
        });
      } catch (e) {
        const conflict = e.status === 409 ||
          (e.status === 400 && /version/i.test(e.body?.detail ?? ""));
        if (conflict && attempt < retries) continue;     // re-fetch & retry
        throw e;
      }
    }
  }
}

// Example
(async () => {
  if (!process.env.MTR_TOKEN) return;
  const api = new BrokerApi(
    process.env.MTR_BASE ?? "https://broker-api-v2-demo.match-trader.com",
    process.env.MTR_TOKEN,
  );
  console.log("groups:", await api.get("/v1/group-names"));
})();

module.exports = { BrokerApi, BrokerApiError };
