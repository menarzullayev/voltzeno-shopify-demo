// Volt AI chat widget. Model text is only ever inserted with textContent, never as HTML.
(() => {
  const root = document.querySelector('[data-volt-ai]');
  if (!root) return;
  const base = root.dataset.voltAi.replace(/\/$/, '');
  const el = (tag, cls, text) => {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined) node.textContent = text;
    return node;
  };
  const TEXT = {
    en: {
      launcher: 'Ask Volt AI', title: 'Volt AI · product finder', close: 'Close', language: 'Language',
      greeting: 'Hi! I can find the right accessory, or answer questions about shipping, returns and compatibility. What do you need?',
      chips: ['Phone charger', 'Laptop charger', 'For the car', 'Shipping and returns'], placeholder: 'Type your question', input: 'Your question', send: 'Send',
      typing: 'Volt AI is checking the catalog…', view: 'View', add: 'Add to cart', addAll: 'Add all to cart', added: 'Added', addFailed: 'Could not add. Try again',
      reset: 'Start over', retry: 'Try again', error: 'Volt AI could not answer. Your messages are kept.',
      wait: 'Too many questions at once. Wait a minute and try again.', busyToday: 'Volt AI is busy today. Please come back tomorrow, or browse the collections.',
    },
    ru: {
      launcher: 'Спросить Volt AI', title: 'Volt AI · подбор товаров', close: 'Закрыть', language: 'Язык',
      greeting: 'Здравствуйте! Подберу аксессуар или отвечу о доставке, возврате и совместимости. Что вам нужно?',
      chips: ['Зарядка для телефона', 'Зарядка для ноутбука', 'Для машины', 'Доставка и возврат'], placeholder: 'Напишите вопрос', input: 'Ваш вопрос', send: 'Отправить',
      typing: 'Volt AI смотрит каталог…', view: 'Открыть', add: 'В корзину', addAll: 'Всё в корзину', added: 'Добавлено', addFailed: 'Не добавилось. Ещё раз',
      reset: 'Начать заново', retry: 'Повторить', error: 'Volt AI не смог ответить. Ваши сообщения сохранены.',
      wait: 'Слишком много вопросов подряд. Подождите минуту.', busyToday: 'Сегодня Volt AI занят. Загляните завтра или посмотрите коллекции.',
    },
    uz: {
      launcher: "Volt AI'dan so'rang", title: 'Volt AI · mahsulot tanlash', close: 'Yopish', language: 'Til',
      greeting: "Salom! Mos aksessuarni topaman yoki yetkazish, qaytarish va moslik haqida javob beraman. Nima kerak?",
      chips: ['Telefon zaryadlagichi', 'Noutbuk zaryadlagichi', 'Mashina uchun', 'Yetkazish va qaytarish'], placeholder: 'Savolingizni yozing', input: 'Savolingiz', send: 'Yuborish',
      typing: "Volt AI katalogni ko'ryapti…", view: "Ko'rish", add: "Savatga qo'shish", addAll: "Hammasini savatga", added: "Qo'shildi", addFailed: "Qo'shilmadi. Yana urining",
      reset: 'Boshidan boshlash', retry: 'Qayta urinish', error: "Volt AI javob bera olmadi. Xabarlaringiz saqlandi.",
      wait: 'Savollar juda tez ketdi. Bir daqiqa kuting.', busyToday: "Volt AI bugun band. Ertaga qayting yoki kolleksiyalarni ko'ring.",
    },
  };
  const stored = localStorage.getItem('vz-lang');
  const detected = (document.documentElement.lang || navigator.language || 'en').slice(0, 2);
  let lang = TEXT[stored] ? stored : TEXT[detected] ? detected : 'en';
  let t = TEXT[lang];
  let messages = [];
  let busy = false;

  const launcher = el('button', 'volt-ai__launcher');
  launcher.type = 'button';
  launcher.setAttribute('aria-expanded', 'false');
  const panel = el('section', 'volt-ai__panel vz-glass');
  panel.setAttribute('role', 'dialog');
  panel.hidden = true;
  const head = el('div', 'volt-ai__head');
  const title = el('strong');
  const language = el('select', 'volt-ai__lang');
  [['en', 'EN'], ['ru', 'RU'], ['uz', 'UZ']].forEach(([value, label]) => language.add(new Option(label, value)));
  language.value = lang;
  const close = el('button', 'volt-ai__link');
  close.type = 'button';
  head.append(title, language, close);
  const log = el('div', 'volt-ai__log');
  log.setAttribute('aria-live', 'polite');
  const chips = el('div', 'volt-ai__chips');
  const form = el('form', 'volt-ai__form');
  const input = el('input', 'volt-ai__input');
  input.type = 'text';
  input.maxLength = 500;
  const send = el('button', 'volt-ai__send');
  send.type = 'submit';
  form.append(input, send);
  panel.append(head, log, chips, form);
  root.append(launcher, panel);

  const track = (name, handle) =>
    fetch(base + '/event', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ name, handle }), keepalive: true }).catch(() => {});

  const say = (text, who) => {
    log.append(el('p', 'volt-ai__bubble volt-ai__bubble--' + who, text));
    log.scrollTop = log.scrollHeight;
  };
  const setChips = (list) => {
    chips.replaceChildren(...list.map((label) => {
      const b = el('button', 'volt-ai__chip', label);
      b.type = 'button';
      b.addEventListener('click', () => (Object.values(TEXT).some((x) => x.reset === label) ? reset() : ask(label)));
      return b;
    }));
  };
  const reset = () => {
    messages = [];
    log.replaceChildren();
    say(t.greeting, 'bot');
    setChips(t.chips);
  };
  const applyLanguage = () => {
    t = TEXT[lang];
    launcher.textContent = t.launcher;
    panel.setAttribute('aria-label', t.title);
    panel.lang = lang;
    title.textContent = t.title;
    language.setAttribute('aria-label', t.language);
    close.textContent = t.close;
    input.placeholder = t.placeholder;
    input.setAttribute('aria-label', t.input);
    send.textContent = t.send;
    reset();
  };

  // Variant ids come from the store itself; the first one that can be bought is added.
  const variantOf = async (handle) => {
    const response = await fetch(`${window.Shopify?.routes?.root ?? '/'}products/${handle}.js`);
    if (!response.ok) throw new Error('product');
    const variant = (await response.json()).variants.find((v) => v.available);
    if (!variant) throw new Error('sold out');
    return variant.id;
  };
  const addButton = (label, handles) => {
    const button = el('button', 'volt-ai__chip volt-ai__add', label);
    button.type = 'button';
    button.addEventListener('click', async () => {
      button.disabled = true;
      try {
        const items = await Promise.all(handles.map(async (h) => ({ id: await variantOf(h), quantity: 1 })));
        await window.voltAddToCart(items);
        button.textContent = t.added;
        handles.forEach((h) => track('add_to_cart', h));
      } catch {
        button.textContent = t.addFailed;
        button.disabled = false;
      }
    });
    return button;
  };
  const card = (p) => {
    const box = el('div', 'volt-ai__card');
    const link = el('a', '', `${t.view} →`);
    // Only same-site product paths are followed.
    link.href = /^\/products\/[a-z0-9-]+$/.test(p.url) ? p.url : '#';
    link.setAttribute('aria-label', `${t.view}: ${p.title}`);
    link.addEventListener('click', () => track('card_click', p.handle));
    const row = el('div', 'volt-ai__actions');
    const add = addButton(t.add, [p.handle]);
    add.setAttribute('aria-label', `${t.add}: ${p.title}`);
    row.append(add, link);
    box.append(el('strong', '', p.title), el('span', '', '$' + Number(p.price).toFixed(2)), row);
    return box;
  };

  async function request() {
    busy = true;
    send.disabled = true;
    setChips([]);
    const typing = el('p', 'volt-ai__bubble volt-ai__bubble--bot', t.typing);
    log.append(typing);
    try {
      const response = await fetch(base + '/chat', {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ messages: messages.slice(-11), lang }),
        signal: AbortSignal.timeout(35000),
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(data.error === 'daily_limit' ? 'daily' : String(response.status));
      typing.remove();
      say(data.message, 'bot');
      const products = data.products || [];
      products.forEach((p) => log.append(card(p)));
      if (data.together && products.length > 1) log.append(addButton(t.addAll, products.map((p) => p.handle)));
      log.scrollTop = log.scrollHeight;
      messages.push({ role: 'assistant', content: String(data.message).slice(0, 500) });
      setChips(data.type === 'question' ? data.chips || [] : [...(data.chips || []).slice(0, 3), t.reset]);
    } catch (error) {
      typing.remove();
      if (error.message === 'daily') {
        say(t.busyToday, 'error');
        setChips([]);
        return;
      }
      say(error.message === '429' ? t.wait : t.error, 'error');
      const retry = el('button', 'volt-ai__chip', t.retry);
      retry.type = 'button';
      retry.addEventListener('click', () => !busy && request());
      chips.replaceChildren(retry);
    } finally {
      busy = false;
      send.disabled = false;
    }
  }

  function ask(text) {
    const content = text.trim().slice(0, 500);
    if (!content || busy) return;
    // A failed turn leaves a user message last; replace it so roles keep alternating.
    if (messages.length && messages[messages.length - 1].role === 'user') messages.pop();
    // The server wants the history to start with the shopper and stay short.
    while (messages.length > 10) messages.splice(0, 2);
    messages.push({ role: 'user', content });
    say(content, 'user');
    request();
  }

  const toggle = (open) => {
    panel.hidden = !open;
    launcher.hidden = open;
    launcher.setAttribute('aria-expanded', String(open));
    (open ? input : launcher).focus();
  };
  launcher.addEventListener('click', () => toggle(true));
  close.addEventListener('click', () => toggle(false));
  panel.addEventListener('keydown', (e) => e.key === 'Escape' && toggle(false));
  language.addEventListener('change', () => {
    if (busy) {
      language.value = lang;
      return;
    }
    lang = language.value;
    localStorage.setItem('vz-lang', lang);
    applyLanguage();
  });
  form.addEventListener('submit', (e) => {
    e.preventDefault();
    const text = input.value;
    if (busy) return;
    input.value = '';
    ask(text);
  });
  document.querySelectorAll('[data-volt-ai-open]').forEach((b) => b.addEventListener('click', () => toggle(true)));
  applyLanguage();
})();
