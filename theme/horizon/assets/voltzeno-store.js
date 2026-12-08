// Voltzeno store features: add to cart, compatibility check, kit builder, comparison table.
// All page data is inserted with textContent or DOM properties, never as HTML.
import { CartLinesUpdateEvent } from '@shopify/events';

const root = window.Shopify?.routes?.root ?? '/';

/** Adds lines to the cart and tells Horizon, so the drawer and the count update themselves. */
export async function addToCart(items) {
  const deferred = CartLinesUpdateEvent.createPromise();
  // The theme's own listeners handle a failure; this keeps an unheard rejection out of the console.
  deferred.promise.catch(() => {});
  document.dispatchEvent(
    new CartLinesUpdateEvent({
      action: 'add',
      context: 'product',
      lines: items.map((i) => ({ merchandiseId: String(i.id), quantity: i.quantity })),
      promise: deferred.promise,
    })
  );
  try {
    const response = await fetch(`${root}cart/add.js`, {
      method: 'POST',
      headers: { 'content-type': 'application/json', accept: 'application/json' },
      body: JSON.stringify({ items }),
    });
    if (!response.ok) throw new Error(`add to cart failed: ${response.status}`);
    const cart = await (await fetch(`${root}cart.js`, { headers: { accept: 'application/json' } })).json();
    deferred.resolve({
      cart: CartLinesUpdateEvent.createCartFromAjaxResponse(cart),
      detail: { didError: false, items: cart.items, source: 'voltzeno', itemCount: items.reduce((n, i) => n + i.quantity, 0) },
    });
  } catch (error) {
    deferred.reject(error);
    throw error;
  }
}
// The chat widget is a classic script and reaches the cart through this.
window.voltAddToCart = addToCart;

document.addEventListener('click', async (event) => {
  const button = event.target.closest?.('[data-vz-add]');
  if (!button) return;
  button.disabled = true;
  try {
    await addToCart([{ id: Number(button.dataset.vzAdd), quantity: 1 }]);
  } catch {
    button.textContent = 'Try again';
  }
  button.disabled = false;
});

// ---- Compatibility checker ----
const DEVICE_KEY = 'vz-device';
document.querySelectorAll('[data-vz-check]').forEach((box) => {
  const works = JSON.parse(box.dataset.works);
  const select = box.querySelector('select');
  const result = box.querySelector('.vz-check__result');
  const show = () => {
    const device = select.value;
    result.className = 'vz-check__result';
    if (!device) {
      result.textContent = '';
      return;
    }
    const ok = works.includes(device);
    result.classList.add(ok ? 'vz-check__result--yes' : 'vz-check__result--no');
    result.textContent = ok ? `Yes, it works with ${device}.` : `No, it is not made for ${device}.`;
    localStorage.setItem(DEVICE_KEY, device);
  };
  select.addEventListener('change', show);
  const saved = localStorage.getItem(DEVICE_KEY);
  if (saved && [...select.options].some((o) => o.value === saved)) {
    select.value = saved;
    show();
  }
});

const money = (cents) =>
  new Intl.NumberFormat(document.documentElement.lang || 'en', {
    style: 'currency',
    currency: window.Shopify?.currency?.active ?? 'USD',
  }).format(cents / 100);

// ---- Kit builder ----
document.querySelectorAll('[data-vz-bundle]').forEach((bundle) => {
  const percent = Number(bundle.dataset.percent);
  const steps = bundle.querySelectorAll('.vz-step').length;
  const list = bundle.querySelector('.vz-summary__items');
  const total = bundle.querySelector('.vz-summary__total');
  const button = bundle.querySelector('[data-vz-bundle-add]');
  const chosen = () => [...bundle.querySelectorAll('input[type=radio]:checked')];
  const update = () => {
    const picks = chosen();
    list.replaceChildren(
      ...picks.map((input) => {
        const li = document.createElement('li');
        li.textContent = `${input.dataset.title} — ${money(Number(input.dataset.price))}`;
        return li;
      })
    );
    const sum = picks.reduce((n, input) => n + Number(input.dataset.price), 0);
    const complete = picks.length === steps;
    button.disabled = !complete;
    total.textContent = complete
      ? `Kit total ${money(Math.round(sum * (1 - percent / 100)))} instead of ${money(sum)} (${percent}% off in the cart)`
      : `${picks.length} of ${steps} chosen, ${money(sum)} so far`;
  };
  bundle.addEventListener('change', update);
  button.addEventListener('click', async () => {
    button.disabled = true;
    try {
      await addToCart(chosen().map((input) => ({ id: Number(input.value), quantity: 1 })));
      update();
    } catch {
      total.textContent = 'The kit could not be added. Please try again.';
      button.disabled = false;
    }
  });
});

// ---- Comparison table ----
document.querySelectorAll('[data-vz-compare]').forEach((section) => {
  const products = JSON.parse(section.querySelector('[data-vz-products]').textContent);
  const byHandle = new Map(products.map((p) => [p.handle, p]));
  const picks = [...section.querySelectorAll('[data-vz-pick]')];
  const table = section.querySelector('.vz-compare__table');
  const wanted = (new URLSearchParams(location.search).get('p') ?? 'volt-cube-65w,volt-duo-45w,volt-tower-100w').split(',');
  const sorted = [...products].sort((a, b) => a.type.localeCompare(b.type) || a.title.localeCompare(b.title));
  picks.forEach((select, i) => {
    select.append(...sorted.map((p) => new Option(`${p.type}: ${p.title}`, p.handle)));
    select.value = byHandle.has(wanted[i]) ? wanted[i] : '';
  });

  const cell = (tag, content, scope) => {
    const node = document.createElement(tag);
    if (scope) node.scope = scope;
    node.append(content);
    return node;
  };
  const row = (label, items, render) => {
    const tr = document.createElement('tr');
    tr.append(cell('th', label, 'row'), ...items.map((p) => cell('td', render(p))));
    return tr;
  };
  const render = () => {
    const items = picks.map((s) => byHandle.get(s.value)).filter(Boolean);
    if (!items.length) {
      table.replaceChildren();
      return;
    }
    const head = document.createElement('tr');
    head.append(
      document.createElement('td'),
      ...items.map((p) => {
        const link = document.createElement('a');
        link.href = p.url;
        if (p.image) {
          const img = new Image(120, 120);
          img.src = p.image;
          img.alt = '';
          link.append(img);
        }
        link.append(p.title);
        return cell('th', link, 'col');
      })
    );
    const labels = [...new Set(items.flatMap((p) => Object.keys(p.specs ?? {})))];
    table.replaceChildren(
      head,
      row('Price', items, (p) => p.price),
      ...labels.map((label) => row(label, items, (p) => p.specs?.[label] ?? '—')),
      row('Works with', items, (p) => p.works?.join(', ') || '—'),
      row('In the box', items, (p) => p.box?.join(', ') || '—'),
      row('Buy', items, (p) => {
        if (!p.available) return 'Sold out';
        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'button';
        button.dataset.vzAdd = p.variant;
        button.textContent = 'Add to cart';
        button.setAttribute('aria-label', `Add ${p.title} to cart`);
        return button;
      })
    );
  };
  picks.forEach((s) => s.addEventListener('change', render));
  render();
});
