// Product finder: validate the request, filter the catalog in code, let Claude pick and explain,
// then keep only products that really exist. The client never chooses the model or sends the catalog.
export const MAX_MESSAGES = 12;
export const MAX_CHARS = 500;
export const LANGUAGES = { en: "English", ru: "Russian", uz: "Uzbek in Latin script" };
const TYPES = ["question", "recommendation", "no_match", "answer"];
const REFUSED = {
  en: ["I can only help with Voltzeno accessories and this store.", "Start over"],
  ru: ["Я помогаю только с аксессуарами Voltzeno и вопросами об этом магазине.", "Начать заново"],
  uz: ["Men faqat Voltzeno aksessuarlari va shu do'kon bo'yicha yordam beraman.", "Boshidan boshlash"],
};

export const SCHEMA = {
  type: "object",
  additionalProperties: false,
  required: ["type", "message", "chips", "products", "together"],
  properties: {
    type: { type: "string", enum: TYPES },
    message: { type: "string", description: "What the shopper reads. Plain text, at most 60 words." },
    chips: { type: "array", items: { type: "string" }, description: "Up to 4 short quick replies." },
    products: { type: "array", items: { type: "string" }, description: "Up to 3 product handles from the catalog." },
    together: { type: "boolean", description: "true if the listed products are meant to be bought together, false if they are alternatives to choose from." },
  },
};

// "under $60", "до 60$", "$60 gacha": the last budget the shopper mentioned wins.
export function budgetFrom(messages) {
  const patterns = [/(?:under|below|up to|max(?:imum)?|budget(?: of| is)?|до|не дороже|бюджет)\s*:?\s*\$\s?(\d+)/i,
    /(?:до|не дороже|бюджет)\s*:?\s*(\d+)\s?(?:\$|долл)/i, /\$\s?(\d+)\s*(?:gacha|dan oshmasin|budget)/i, /(\d+)\s?\$\s*(?:gacha|dan oshmasin)/i];
  let budget = null;
  for (const m of messages) {
    if (m.role !== "user") continue;
    for (const pattern of patterns) {
      const found = m.content.match(pattern);
      if (found && Number(found[1]) > 0) budget = Number(found[1]);
    }
  }
  return budget;
}

export function parseRequest(body) {
  const messages = body?.messages;
  if (!Array.isArray(messages) || messages.length < 1 || messages.length > MAX_MESSAGES) return null;
  const clean = [];
  for (const [i, m] of messages.entries()) {
    const expected = i % 2 === 0 ? "user" : "assistant";
    if (m?.role !== expected || typeof m.content !== "string") return null;
    const content = m.content.trim();
    if (!content || content.length > MAX_CHARS) return null;
    clean.push({ role: m.role, content });
  }
  if (clean.at(-1).role !== "user") return null;
  const lang = body.lang ?? "en";
  if (!Object.hasOwn(LANGUAGES, lang)) return null;
  return { messages: clean, lang, maxPrice: budgetFrom(clean) };
}

export function filterCatalog(catalog, maxPrice) {
  return catalog.filter((p) => p.available && (maxPrice === null || p.price <= maxPrice));
}

const line = (p) => [
  `- ${p.handle} | ${p.title} | ${p.type} | $${p.price.toFixed(2)} | ${p.description}`,
  Object.entries(p.specs ?? {}).map(([k, v]) => `${k}: ${v}`).join("; "),
  p.worksWith?.length ? `Works with: ${p.worksWith.join(", ")}` : "",
  p.inBox?.length ? `In the box: ${p.inBox.join(", ")}` : "",
].filter(Boolean).join(" | ");

export function systemPrompt(candidates, soldOut = [], lang = "en") {
  return [
    "You are Volt AI, the shopping assistant of Voltzeno, a demo store for phone and laptop accessories.",
    "Help the shopper choose. If you do not yet know what they want to power or use, ask one short question (type \"question\") with quick replies.",
    "Once you know enough, recommend 1 to 3 products (type \"recommendation\") and say why each fits. The shopper can add them to the cart with a button under your answer.",
    "For a question about shipping, returns, discounts or compatibility, answer from the facts below (type \"answer\").",
    "Set together=true when the shopper should buy all listed products as a set, and false when they are alternatives to pick one from.",
    "A budget limits what the shopper pays: for a set the prices added up must not exceed it, for alternatives each price must not exceed it. Leave out add-ons that would break it.",
    "If nothing listed fits, say so honestly (type \"no_match\") and offer the closest option.",
    "If the shopper asks for something that is in the sold-out list below, say first that it is sold out (type \"no_match\"), without asking questions about it.",
    "Use only the products, prices and facts listed below. Never invent specifications, discounts, stock or delivery promises. A product works with a device only if its \"Works with\" list says so.",
    "Store facts:",
    "- Ships only to the United States and Uzbekistan. This is a demo store: nothing is actually shipped or charged.",
    "- United States: standard $8, free on orders of $50 or more, 3 to 5 business days; express $15, 1 to 2 business days.",
    "- Uzbekistan: standard $25, 7 to 14 business days.",
    "- Returns within 30 days of delivery, unused and in original packaging; approved refunds within 10 business days.",
    "- Any 3 items from chargers, cables and power banks get 10% off automatically in the cart.",
    ...(soldOut.length ? [`Sold out right now (we sell them, never recommend them): ${soldOut.map((p) => p.title).join(", ")}.`] : []),
    "Only discuss this store and its products; politely decline anything else.",
    `Write the message and the quick replies in ${LANGUAGES[lang]}, unless the shopper writes in another language. Keep product names unchanged.`,
    "Products available for this request:",
    ...(candidates.length ? candidates.map(line) : ["(none: no product matches the price limit)"]),
  ].join("\n");
}

export function checkAnswer(raw, candidates, maxPrice = null) {
  const byHandle = new Map(candidates.map((p) => [p.handle, p]));
  const together = raw?.together === true;
  let total = 0;
  const products = [...new Set(Array.isArray(raw?.products) ? raw.products : [])]
    .filter((h) => byHandle.has(h))
    .slice(0, 3)
    // A set must fit the budget as a whole; alternatives were already filtered one by one.
    .filter((h) => {
      if (together && maxPrice !== null && total + byHandle.get(h).price > maxPrice) return false;
      total += byHandle.get(h).price;
      return true;
    })
    .map((h) => {
      const p = byHandle.get(h);
      return { handle: h, title: p.title, price: p.price, url: `/products/${h}` };
    });
  let type = TYPES.includes(raw?.type) ? raw.type : "question";
  if (type === "recommendation" && products.length === 0) type = "no_match";
  const message = typeof raw?.message === "string" ? raw.message.slice(0, 600) : "";
  const chips = (Array.isArray(raw?.chips) ? raw.chips : []).filter((c) => typeof c === "string" && c).slice(0, 4).map((c) => c.slice(0, 40));
  if (!message) throw new Error("empty answer from model");
  return { type, message, chips, products: type === "question" ? [] : products, together };
}

export function buildParams(model, messages, candidates, effort = "low", soldOut = [], lang = "en") {
  return {
    model,
    max_tokens: 4000,
    system: systemPrompt(candidates, soldOut, lang),
    messages,
    output_config: { effort, format: { type: "json_schema", schema: SCHEMA } },
  };
}

export async function askClaude(client, model, messages, candidates, { effort, maxPrice, soldOut, lang = "en" } = {}) {
  const params = buildParams(model, messages, candidates, effort, soldOut, lang);
  // Sonnet 5.5 can decline a request; the server-side fallback retries it on another model. Haiku has none.
  const response = model === "claude-sonnet-5-5"
    ? await client.beta.messages.create({ ...params, betas: ["server-side-fallback-2026-07-01"], fallbacks: "default" })
    : await client.messages.create(params);
  if (response.stop_reason === "refusal") {
    const [message, chip] = REFUSED[lang];
    return { answer: { type: "no_match", message, chips: [chip], products: [], together: false }, usage: response.usage };
  }
  if (response.stop_reason === "max_tokens") throw new Error("model answer was cut off");
  const text = response.content.find((b) => b.type === "text")?.text ?? "";
  return { answer: checkAnswer(JSON.parse(text), candidates, maxPrice), usage: response.usage };
}
