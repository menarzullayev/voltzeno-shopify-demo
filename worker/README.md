# Volt AI product finder (Cloudflare Worker)

- `src/finder.js` validates the request, filters the catalog in code (price limit, sold out), asks Claude for structured JSON and drops any product that is not in the filtered catalog. EN, RU, UZ.
- `src/catalog.js` reads the live catalog from the Storefront API when `STOREFRONT_TOKEN` (a public token) is set; otherwise `catalog.json`.
- `src/meter.js` is a Durable Object: shared daily cap (`DAILY_LIMIT`) and per-day counters. Numbers only, no shopper text or IP.
- `src/index.js` is the HTTP layer: `POST /chat`, `POST /event` (card click, add to cart), `GET /stats`; origin check, size limit, 10/min per IP.
- Widget: `../theme/horizon/assets/volt-ai.*` (add to cart, language switch).

## Tests (no key, no cost)
    npm test
    node test/preview-server.js      # widget at http://localhost:8788 with scripted answers

## Go live (owner does the account steps)
1. Anthropic Console: create an API key and set a monthly spend limit (agreed ceiling: $200).
2. Create a free Cloudflare account.
3. In this folder:

       npx wrangler login
       npx wrangler secret put ANTHROPIC_API_KEY
       npx wrangler deploy

   Type the key only at the `secret put` prompt, never in chat or a file.
4. Shopify admin > Online Store > Themes > Voltzeno > Customize > Theme settings > Volt AI: paste the Worker URL.

## A/B test (spends money, ask first)
    node ab-test.js      # 12 scenarios x 2 models; needs ANTHROPIC_API_KEY in the shell
Pick the winner, set `MODEL` in `wrangler.jsonc`, deploy again.

Without a storefront token, run `python ../import_products.py` after catalog changes (it rewrites `catalog.json`) and deploy.
