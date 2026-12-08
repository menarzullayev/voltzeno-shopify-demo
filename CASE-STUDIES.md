# Voltzeno: five case studies

Voltzeno is a self-initiated demo store, not client work. Products, prices and reviews are invented; no orders are fulfilled.

Store: https://voltzeno-demo.myshopify.com (password: voltzeno)

---

## 1. Store design on Shopify's Horizon theme

**Goal.** Make a free Shopify theme look like its own brand without paid themes or page-builder apps.

**What I built**
- Design tokens (colour, spacing, radius) generated into one CSS layer, with a full dark mode.
- A Liquid Glass style across navigation, cards, buttons, cart drawer and chat, with fallbacks for reduced transparency and reduced motion.
- Own Online Store 2.0 sections for the home page, so the merchant edits them in the theme editor.
- A 43-product catalog loaded by a re-runnable script: products, images, metafields, collections.

**How it was checked.** Home, collection, product, cart, search, 404, contact, policy and password pages by eye at phone, tablet and desktop widths, mostly in dark mode. Checkout and a real phone were not checked.

---

## 2. AI product finder

**Goal.** Help a shopper who does not know which charger or cable they need, without letting the model make things up or run up a bill.

**What I built**
- A chat widget plus a Cloudflare Worker. The API key stays on the server; the shopper cannot choose the model or send their own catalog.
- Code filters the catalog by budget and stock first. Claude only picks and explains. Any product that is not in the filtered list is dropped before it reaches the page.
- Add to cart from the answer, one item or the whole set. English, Russian and Uzbek.
- Answers on shipping, returns, discounts and compatibility from stated store facts.
- Cost controls: per-IP rate limit, a shared limit of 1000 requests a day, size and length limits.
- Anonymous daily counters (answers, cards shown, add-to-cart). No shopper text, IP or ID is stored.

**How it was checked.** 15 automated tests, including refusals: wrong origin, oversized request, invented product, over-budget set, daily limit reached, counter unavailable. Live questions in all three languages. Live testing found two real faults (alternatives wrongly cut by the budget, sold-out item not announced); both were fixed and tested again.

---

## 3. Custom Liquid features, no paid apps

**What I built**
- **Kit builder.** Pick a charger, a cable and a power bank; Shopify's own automatic discount applies 10% in the cart.
- **Compatibility check.** "Will it work with my device?" answered from product metafields.
- **Cart boosters.** Free-shipping progress bar, add-ons chosen per product, sticky Add to cart.
- **Comparison table.** Up to three products side by side.
- **Product page.** Benefits, specifications, box contents, compatibility, shipping and returns, FAQ, and reviews clearly marked as samples (no rating in structured data).

**How it was checked.** The kit total shown on the page matched the Shopify cart to the cent ($101.00 to $90.90).

---

## 4. Mobile speed and accessibility

**Method.** Chrome lab run, 390x844 screen, slow 4G, 4x CPU slowdown, cold cache. Lab numbers, not real-visitor data. Measured on 2026-12-09 on the live theme (390x844 at 3x). Runs vary: the home page gave 2.35 s the day before.

| Page | LCP | CLS | Lighthouse accessibility | SEO | Best practices |
|---|---|---|---|---|---|
| Home | 2.81 s | 0 | 100 | 100 | 77 |
| Collection | 2.75 s | 0 | 100 | 100 | 77 |
| Product | 3.21 s | 0 | 100 | 100 | 77 |

**What I changed**
- Smaller images on phones, and 3D and the shader load only after the page content.
- The first collection images are preloaded (3.44 s to 2.75 s) and secondary product photos load lazily (3.39 s to 3.21 s).
- Phones and weak devices keep the hero photo until the shopper asks for 3D; reduced motion and reduced transparency are respected.
- Fixed unlabelled sticky button, slideshow dot roles and touch size, hidden gallery slides that kept focus, invisible text in dark mode.

**Honest limits.** All three pages are above the 2.5 s "good" line in this run. On the product page Shopify's "Buy it now" script (89 KB) competes with the stylesheet. The extra cost of 3D and the shader on real phones was not measured. Best practices is 77 because of a third-party cookie from Shopify's "Sign in with Shop", which was kept on purpose.

---

## 5. Brand, Liquid Glass and 3D

**Goal.** Give the invented store one visual identity, and let shoppers turn products around.

**What I built**
- A brand system: logo, colour, type, glass rules, icons, photo and voice notes, packaging render.
- A glass interface with a hand-written WebGL shader behind the hero, with plain fallbacks.
- Six 3D models written as Blender Python scripts (190-810 KB each), used on product pages and in the hero.
- Product photo backgrounds removed on my own computer with an open model; the originals are kept.

**How it was checked.** Each model was rendered next to its product image and corrected by eye. The models are close to the images but not identical. Product images are AI-generated, because the products are invented.
