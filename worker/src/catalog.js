// The catalog comes from the store (Storefront API) when a public storefront token is configured,
// so a price or stock change needs no redeploy. Otherwise, or if that fails, the bundled copy is used.
import bundled from "../catalog.json" with { type: "json" };

const TTL = 10 * 60 * 1000;
let cache = { at: 0, items: null };

const QUERY = `{ products(first: 100) { nodes {
  handle title productType availableForSale description
  priceRange { minVariantPrice { amount } }
  specs: metafield(namespace: "voltzeno", key: "specs") { value }
  worksWith: metafield(namespace: "voltzeno", key: "works_with") { value }
  inBox: metafield(namespace: "voltzeno", key: "in_box") { value }
} } }`;

const parse = (field, fallback) => {
  try {
    return field ? JSON.parse(field.value) : fallback;
  } catch {
    return fallback;
  }
};

export function mapProducts(data) {
  const nodes = data?.data?.products?.nodes;
  if (!Array.isArray(nodes) || nodes.length === 0) throw new Error("no products in storefront answer");
  return nodes.map((n) => ({
    handle: n.handle,
    title: n.title,
    type: n.productType,
    price: Number(n.priceRange.minVariantPrice.amount),
    available: n.availableForSale === true,
    description: n.description.replace(/\s*Fictional demo product\. No real orders are fulfilled\./, ""),
    specs: parse(n.specs, {}),
    worksWith: parse(n.worksWith, []),
    inBox: parse(n.inBox, []),
  }));
}

export async function loadCatalog(env, fetcher = fetch, now = Date.now()) {
  if (!env.STOREFRONT_TOKEN) return bundled;
  if (cache.items && now - cache.at < TTL) return cache.items;
  try {
    const response = await fetcher(`${env.ALLOWED_ORIGIN}/api/2026-07/graphql.json`, {
      method: "POST",
      headers: { "content-type": "application/json", "x-shopify-storefront-access-token": env.STOREFRONT_TOKEN },
      body: JSON.stringify({ query: QUERY }),
      signal: AbortSignal.timeout(8000),
    });
    if (!response.ok) throw new Error(`storefront ${response.status}`);
    cache = { at: now, items: mapProducts(await response.json()) };
  } catch (error) {
    console.error(JSON.stringify({ catalog: "fallback", error: error.message }));
    return cache.items ?? bundled;
  }
  return cache.items;
}
