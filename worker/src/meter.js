// One Durable Object holds the daily request cap and the anonymous counters.
// It stores numbers only: never shopper text, IP addresses or identifiers.
const KEEP_DAYS = 90;

export class Meter {
  constructor(state) {
    this.storage = state.storage;
  }

  async fetch(request) {
    const url = new URL(request.url);
    if (url.pathname === "/stats") {
      const days = await this.storage.list({ prefix: "day:", reverse: true, limit: 30 });
      return Response.json({ days: Object.fromEntries([...days].map(([k, v]) => [k.slice(4), v])) });
    }
    const { day, keys = [], limit } = await request.json();
    // A Durable Object handles one event at a time between these awaits, so the cap cannot be raced past.
    const counters = (await this.storage.get(`day:${day}`)) ?? {};
    if (url.pathname === "/take") {
      if ((counters.requests ?? 0) >= limit) {
        counters.refused = (counters.refused ?? 0) + 1;
        await this.storage.put(`day:${day}`, counters);
        return Response.json({ ok: false });
      }
      if (!counters.requests) await this.prune(day);
      counters.requests = (counters.requests ?? 0) + 1;
    }
    for (const key of keys) counters[key] = (counters[key] ?? 0) + 1;
    await this.storage.put(`day:${day}`, counters);
    return Response.json({ ok: true });
  }

  async prune(day) {
    const cutoff = new Date(Date.parse(day) - KEEP_DAYS * 86_400_000).toISOString().slice(0, 10);
    const old = await this.storage.list({ prefix: "day:", end: `day:${cutoff}` });
    for (const key of old.keys()) await this.storage.delete(key);
  }
}

export function meterFor(env) {
  if (!env.METER) return null;
  const stub = env.METER.get(env.METER.idFromName("global"));
  const day = new Date().toISOString().slice(0, 10);
  const call = async (path, body) => (await stub.fetch(`https://meter${path}`, { method: "POST", body: JSON.stringify({ day, ...body }) })).json();
  return {
    take: async (limit) => (await call("/take", { limit })).ok,
    add: (keys) => call("/add", { keys }),
    stats: async () => (await stub.fetch("https://meter/stats")).json(),
  };
}
