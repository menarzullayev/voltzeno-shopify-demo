import Anthropic from "@anthropic-ai/sdk";
import { loadCatalog } from "./catalog.js";
import { askClaude, filterCatalog, parseRequest } from "./finder.js";
import { meterFor } from "./meter.js";

export { Meter } from "./meter.js";

const MAX_BODY = 8_000;
const EVENTS = ["card_click", "add_to_cart"];

function reply(status, data, origin) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      "content-type": "application/json; charset=utf-8",
      "cache-control": "no-store",
      "access-control-allow-origin": origin,
      "access-control-allow-methods": "GET, POST, OPTIONS",
      "access-control-allow-headers": "content-type",
      vary: "origin",
    },
  });
}

export async function handle(request, env, makeClient = (key) => new Anthropic({ apiKey: key, timeout: 30_000, maxRetries: 1 })) {
  const allowed = env.ALLOWED_ORIGIN;
  const path = new URL(request.url).pathname;
  const meter = meterFor(env);
  // Totals per day only, so they are safe to read without an origin.
  if (path === "/stats" && request.method === "GET") return reply(200, meter ? await meter.stats() : { days: {} }, "*");
  // Browsers send Origin; this stops other sites using the endpoint. Scripts can fake it, hence the limits.
  if (request.headers.get("origin") !== allowed) return reply(403, { error: "forbidden" }, allowed);
  if (request.method === "OPTIONS") return reply(200, {}, allowed);
  if (!["/chat", "/event"].includes(path) || request.method !== "POST") return reply(404, { error: "not found" }, allowed);
  if (env.RATE_LIMITER) {
    const key = request.headers.get("cf-connecting-ip") ?? "unknown";
    if (!(await env.RATE_LIMITER.limit({ key })).success) return reply(429, { error: "too many requests" }, allowed);
  }
  const text = await request.text();
  if (text.length > MAX_BODY) return reply(413, { error: "request too large" }, allowed);
  let body = null;
  try {
    body = JSON.parse(text);
  } catch {
    return reply(400, { error: "bad request" }, allowed);
  }
  const catalog = await loadCatalog(env);

  if (path === "/event") {
    if (!EVENTS.includes(body?.name) || !catalog.some((p) => p.handle === body.handle)) return reply(400, { error: "bad request" }, allowed);
    await meter?.add([body.name, `${body.name}:${body.handle}`]);
    return reply(200, {}, allowed);
  }

  const parsed = parseRequest(body);
  if (!parsed) return reply(400, { error: "bad request" }, allowed);
  if (!env.ANTHROPIC_API_KEY) return reply(503, { error: "assistant is not configured" }, allowed);

  const candidates = filterCatalog(catalog, parsed.maxPrice);
  try {
    // The shared daily cap protects the bill; if it cannot be checked, the model is not called.
    if (meter && !(await meter.take(Number(env.DAILY_LIMIT)))) return reply(429, { error: "daily_limit" }, allowed);
    const { answer, usage } = await askClaude(makeClient(env.ANTHROPIC_API_KEY), env.MODEL, parsed.messages, candidates,
      { maxPrice: parsed.maxPrice, soldOut: catalog.filter((p) => !p.available), lang: parsed.lang });
    console.log(JSON.stringify({ model: env.MODEL, input: usage?.input_tokens, cached: usage?.cache_read_input_tokens, output: usage?.output_tokens, type: answer.type }));
    await meter?.add([`lang:${parsed.lang}`, `type:${answer.type}`, ...answer.products.map((p) => `shown:${p.handle}`)])
      .catch(() => console.error(JSON.stringify({ meter: "add failed" })));
    return reply(200, answer, allowed);
  } catch (error) {
    // Log the kind of failure only: never the key or the shopper's text.
    const status = error instanceof Anthropic.APIError ? error.status : undefined;
    console.error(JSON.stringify({ model: env.MODEL, status, error: error?.name }));
    await meter?.add(["errors"]).catch(() => {});
    return reply(status === 429 ? 429 : 502, { error: "assistant unavailable" }, allowed);
  }
}

export default { fetch: (request, env) => handle(request, env) };
