/* «Гостиний двір» — site interactions. Vanilla JS, no dependencies. */
(function () {
  'use strict';
  var d = document, w = window;
  var ROOT = d.body.getAttribute('data-root') || './';
  var A = ROOT + 'assets/';
  var CFG = w.GD_CONFIG || {};
  var $ = function (s, c) { return (c || d).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || d).querySelectorAll(s)); };
  var on = function (el, ev, fn, o) { el && el.addEventListener(ev, fn, o); };
  var store = {
    get: function (k, def) { try { var v = localStorage.getItem(k); return v ? JSON.parse(v) : def; } catch (e) { return def; } },
    set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  };
  var fmt = function (n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ' '); };
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
  var icon = function (n) { return '<svg class="i-' + n + '" aria-hidden="true"><use href="#i-' + n + '"/></svg>'; };

  /* ---------- UTM capture (Instagram, ads) ---------- */
  (function () {
    var q = new URLSearchParams(location.search), utm = {};
    ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term', 'fbclid', 'gclid'].forEach(function (k) { if (q.get(k)) utm[k] = q.get(k); });
    if (Object.keys(utm).length) { utm.landing = location.pathname; try { sessionStorage.setItem('gd_utm', JSON.stringify(utm)); } catch (e) {} }
  })();

  /* ---------- search index (lazy) ---------- */
  var indexPromise = null, INDEX = null, BY = {};
  function loadIndex() {
    if (!indexPromise) {
      indexPromise = fetch(A + 'search.json').then(function (r) { return r.json(); }).then(function (data) {
        INDEX = data; data.forEach(function (x) { BY[x.s] = x; }); return data;
      }).catch(function () { INDEX = []; return []; });
    }
    return indexPromise;
  }
  function productUrl(slug) { return ROOT + 'product/' + slug + '/'; }
  function priceHtml(x) {
    if (!x.p) return '<span class="price-ask">Ціну уточнюйте</span>';
    if (x.o) return '<span class="price price--sale">' + fmt(x.p) + '<small> грн</small></span><span class="price-old">' + fmt(x.o) + ' грн</span>';
    return '<span class="price">' + fmt(x.p) + '<small> грн</small></span>';
  }
  function cardHtml(x) {
    var b = '';
    if (x.o && x.p) b += '<span class="badge badge--sale">−' + Math.round((1 - x.p / x.o) * 100) + '%</span>';
    if (x.f.indexOf('h') > -1) b += '<span class="badge badge--hit">Хіт</span>';
    if (x.f.indexOf('n') > -1) b += '<span class="badge badge--new">Новинка</span>';
    return '<article class="pcard" data-id="' + esc(x.s) + '"><div class="pcard__media"><div class="pcard__badges">' + b + '</div>' +
      (x.t ? '<img src="' + A + 'img/' + esc(x.t) + '" alt="' + esc(x.n) + '" width="480" height="384" loading="lazy" decoding="async">' : '') +
      '<button class="pcard__fav" type="button" aria-pressed="false" aria-label="Додати в обране: ' + esc(x.n) + '" data-fav="' + esc(x.s) + '">' + icon('heart') + '</button>' +
      '<div class="pcard__quick"><button class="btn btn--dark btn--sm btn--block" type="button" data-lead="order" data-product="' + esc(x.s) + '">' + (x.p ? 'Замовити' : 'Дізнатися ціну') + '</button></div></div>' +
      '<div class="pcard__body"><div class="pcard__meta"><span>' + esc(x.k) + '</span></div><h3 class="pcard__name"><a href="' + productUrl(x.s) + '">' + esc(x.n) + '</a></h3>' +
      '<div class="pcard__foot">' + priceHtml(x) + '</div></div></article>';
  }
  var norm = function (s) { return String(s).toLowerCase().replace(/[iі]/g, 'і').replace(/[ʼ'’`]/g, '').replace(/ё/g, 'е').replace(/[«»"]/g, ''); };
  function search(q, limit) {
    q = norm(q.trim());
    if (!q || !INDEX) return [];
    // light stemming for Ukrainian inflections: «кутовий» ~ «кутові», «шафи» ~ «шафа»
    var words = q.split(/\s+/).filter(Boolean).map(function (w) { return w.length > 5 ? w.slice(0, -2) : (w.length > 3 ? w.slice(0, -1) : w); });
    var res = [];
    INDEX.forEach(function (x) {
      var hay = norm(x.n + ' ' + x.k + ' ' + x.m + ' ' + x.c);
      var score = 0;
      for (var i = 0; i < words.length; i++) {
        var pos = hay.indexOf(words[i]);
        if (pos < 0) return;
        score += pos === 0 ? 3 : (norm(x.n).indexOf(words[i]) > -1 ? 2 : 1);
      }
      if (x.c === q) score += 10;
      res.push([score, x]);
    });
    res.sort(function (a, b) { return b[0] - a[0]; });
    return res.slice(0, limit || 1000).map(function (r) { return r[1]; });
  }

  /* ---------- header ---------- */
  var header = $('[data-header]');
  var toTop = $('[data-to-top]');
  var lastY = 0;
  function onScroll() {
    var y = w.scrollY;
    if (header) header.classList.toggle('is-stuck', y > 10);
    if (toTop) toTop.classList.toggle('is-visible', y > 900);
    lastY = y;
  }
  on(w, 'scroll', onScroll, { passive: true }); onScroll();
  on(toTop, 'click', function () { w.scrollTo({ top: 0, behavior: 'smooth' }); });

  // mega menu
  $$('[data-mega]').forEach(function (item) {
    var link = $('.nav__link', item), t;
    var open = function () { clearTimeout(t); item.classList.add('is-open'); link.setAttribute('aria-expanded', 'true'); };
    var close = function (now) { clearTimeout(t); t = setTimeout(function () { item.classList.remove('is-open'); link.setAttribute('aria-expanded', 'false'); }, now ? 0 : 160); };
    on(item, 'mouseenter', function () { t = setTimeout(open, 90); });
    on(item, 'mouseleave', function () { close(); });
    on(item, 'focusin', open);
    on(item, 'focusout', function (e) { if (!item.contains(e.relatedTarget)) close(true); });
    on(item, 'keydown', function (e) { if (e.key === 'Escape') { close(true); link.focus(); } });
  });

  // phones dropdown
  $$('[data-phones]').forEach(function (box) {
    var btn = $('.phones__main', box);
    on(btn, 'click', function (e) { e.stopPropagation(); var o = box.classList.toggle('is-open'); btn.setAttribute('aria-expanded', o); });
    on(d, 'click', function (e) { if (!box.contains(e.target)) { box.classList.remove('is-open'); btn.setAttribute('aria-expanded', 'false'); } });
    on(box, 'keydown', function (e) { if (e.key === 'Escape') { box.classList.remove('is-open'); btn.focus(); } });
  });

  // search panel
  var sp = $('[data-search-panel]'), sInput = $('[data-search-input]'), sRes = $('[data-search-results]'), sActive = -1;
  function renderHits(q) {
    if (!sRes) return;
    if (q.trim().length < 2) { sRes.innerHTML = ''; return; }
    var hits = search(q, 9);
    sActive = -1;
    if (!hits.length) { sRes.innerHTML = '<p class="search-empty">Нічого не знайдено. Спробуйте інше слово або <button type="button" class="link-arrow" data-lead="consult">запитайте менеджера</button></p>'; return; }
    sRes.innerHTML = hits.map(function (x) {
      return '<a class="search-hit" href="' + productUrl(x.s) + '">' + (x.t ? '<img src="' + A + 'img/' + esc(x.t) + '" alt="" width="64" height="52" loading="lazy">' : '') +
        '<span><b>' + esc(x.n) + '</b><span>' + (x.p ? fmt(x.p) + ' грн' : 'Ціну уточнюйте') + ' · ' + esc(x.k) + '</span></span></a>';
    }).join('') + '<a class="search-hit" href="' + ROOT + 'search/?q=' + encodeURIComponent(q) + '"><span><b>Усі результати →</b></span></a>';
  }
  function toggleSearch(force) {
    if (!sp) return;
    var open = force !== undefined ? force : !sp.classList.contains('is-open');
    sp.classList.toggle('is-open', open);
    if (open) { loadIndex(); setTimeout(function () { sInput && sInput.focus(); }, 60); }
  }
  $$('[data-search-open]').forEach(function (b) { on(b, 'click', function (e) { e.stopPropagation(); toggleSearch(); }); });
  on(sInput, 'input', function () { loadIndex().then(function () { renderHits(sInput.value); }); });
  on(sInput, 'keydown', function (e) {
    var hits = $$('.search-hit', sRes);
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      sActive = Math.max(-1, Math.min(hits.length - 1, sActive + (e.key === 'ArrowDown' ? 1 : -1)));
      hits.forEach(function (h, i) { h.classList.toggle('is-active', i === sActive); });
    } else if (e.key === 'Enter' && sActive > -1 && hits[sActive]) { e.preventDefault(); location.href = hits[sActive].href; }
    else if (e.key === 'Escape') toggleSearch(false);
  });
  on(d, 'click', function (e) { if (sp && sp.classList.contains('is-open') && !sp.contains(e.target)) toggleSearch(false); });

  // drawer
  var drawer = $('[data-drawer]'), burger = $('[data-drawer-open]');
  function setDrawer(open) {
    if (!drawer) return;
    drawer.classList.toggle('is-open', open);
    drawer.setAttribute('aria-hidden', !open);
    burger && burger.setAttribute('aria-expanded', open);
    d.documentElement.style.overflow = open ? 'hidden' : '';
    if (open) setTimeout(function () { var c = $('[data-drawer-close].icon-btn', drawer); c && c.focus(); }, 50);
    else burger && burger.focus();
  }
  on(burger, 'click', function () { setDrawer(true); });
  $$('[data-drawer-close]').forEach(function (b) { on(b, 'click', function () { setDrawer(false); }); });
  on(d, 'keydown', function (e) { if (e.key === 'Escape' && drawer && drawer.classList.contains('is-open')) setDrawer(false); });

  /* ---------- toast ---------- */
  var toastEl = $('[data-toast]'), toastT;
  function toast(html) {
    if (!toastEl) return;
    toastEl.innerHTML = html; toastEl.classList.add('is-visible');
    clearTimeout(toastT); toastT = setTimeout(function () { toastEl.classList.remove('is-visible'); }, 3200);
  }

  /* ---------- favorites ---------- */
  var FAV_KEY = 'gd_fav';
  var favs = store.get(FAV_KEY, []);
  function syncFav() {
    $$('[data-fav]').forEach(function (b) { b.setAttribute('aria-pressed', favs.indexOf(b.getAttribute('data-fav')) > -1 ? 'true' : 'false'); });
    $$('[data-fav-count]').forEach(function (c) { c.textContent = favs.length; c.hidden = !favs.length; });
  }
  on(d, 'click', function (e) {
    var b = e.target.closest('[data-fav]');
    if (!b) return;
    e.preventDefault();
    var id = b.getAttribute('data-fav'), i = favs.indexOf(id);
    if (i > -1) { favs.splice(i, 1); toast('Видалено з обраного'); }
    else { favs.push(id); toast('Додано в обране · <a href="' + ROOT + 'favorites/">Переглянути</a>'); }
    store.set(FAV_KEY, favs); syncFav();
    if ($('[data-fav-list]')) renderFavs();
  });
  syncFav();

  function renderFavs() {
    var list = $('[data-fav-list]'), empty = $('[data-fav-empty]');
    if (!list) return;
    loadIndex().then(function () {
      var items = favs.map(function (s) { return BY[s]; }).filter(Boolean);
      empty.hidden = !!items.length;
      list.innerHTML = items.map(function (x) {
        return '<div class="fav-item"><a href="' + productUrl(x.s) + '">' + (x.t ? '<img src="' + A + 'img/' + esc(x.t) + '" alt="" width="96" height="76" loading="lazy">' : '') + '</a>' +
          '<a href="' + productUrl(x.s) + '"><b>' + esc(x.n) + '</b><span class="pcard__foot">' + priceHtml(x) + '</span></a>' +
          '<button class="chip fav-item__rm" type="button" data-fav="' + esc(x.s) + '" aria-pressed="true">' + icon('trash') + 'Прибрати</button></div>';
      }).join('');
      var total = items.reduce(function (s, x) { return s + (x.p || 0); }, 0);
      if (items.length) list.insertAdjacentHTML('beforeend', '<p class="muted">Моделей: ' + items.length + (total ? ' · орієнтовна сума ' + fmt(total) + ' грн' : '') + '</p>');
    });
  }
  renderFavs();

  /* ---------- phone input & validation ---------- */
  // Accepts any common way of typing a UA number: 0XX..., +380XX..., 380..., 80..., XX... (9 digits).
  function digitsOf(v) {
    var x = String(v).replace(/\D/g, '');
    if (x.length === 12 && x.indexOf('380') === 0) x = x.slice(2);
    else if (x.length === 11 && x.indexOf('80') === 0) x = x.slice(1);
    else if (x.length === 9 && x[0] !== '0') x = '0' + x;
    return x;
  }
  function maskPhone(x) {
    return '+38 (' + x.slice(0, 3) + ') ' + x.slice(3, 6) + '-' + x.slice(6, 8) + '-' + x.slice(8, 10);
  }
  function validPhone(v) { var x = digitsOf(v); return x.length === 10 && x[0] === '0'; }
  on(d, 'input', function (e) {
    var el = e.target;
    if (el.type !== 'tel') return;
    var clean = el.value.replace(/[^\d+()\-\s]/g, '').slice(0, 20);
    if (clean !== el.value) el.value = clean;
    if (validPhone(el.value)) setError(el, '');
  });
  on(d, 'focusout', function (e) {
    var el = e.target;
    if (el.type === 'tel' && validPhone(el.value)) el.value = maskPhone(digitsOf(el.value));
  });
  function setError(input, msg) {
    var box = input.closest('.field') || input.closest('form');
    var err = box ? (box.querySelector('.field__error') || input.form.querySelector('.field__error')) : null;
    if (input.closest('.field')) input.closest('.field').classList.toggle('is-invalid', !!msg);
    input.setAttribute('aria-invalid', msg ? 'true' : 'false');
    if (err) err.textContent = msg;
  }

  /* ---------- lead sending ---------- */
  function sendLead(data) {
    try { var utm = JSON.parse(sessionStorage.getItem('gd_utm') || 'null'); if (utm) data.utm = utm; } catch (e) {}
    data.page = location.href; data.title = d.title; data.time = new Date().toISOString();
    var backup = store.get('gd_leads', []); backup.push(data); store.set('gd_leads', backup.slice(-20));
    if (typeof w.gtag === 'function') { try { w.gtag('event', 'generate_lead', { lead_type: data.type }); } catch (e) {} }
    if (typeof w.fbq === 'function') { try { w.fbq('track', 'Lead', { content_name: data.type }); } catch (e) {} }
    if (w.dataLayer && w.dataLayer.push) w.dataLayer.push({ event: 'lead', lead_type: data.type });
    if (!CFG.leadEndpoint) {
      console.warn('[Гостиний двір] leadEndpoint не налаштовано (assets/js/config.js). Заявка збережена лише локально:', data);
      return new Promise(function (r) { setTimeout(r, 500); });
    }
    var body, headers = {};
    if (CFG.leadFormat === 'json') { body = JSON.stringify(data); headers['Content-Type'] = 'application/json'; }
    else {
      var p = new URLSearchParams();
      Object.keys(data).forEach(function (k) { p.append(k, typeof data[k] === 'object' ? JSON.stringify(data[k]) : data[k]); });
      body = p;
    }
    return fetch(CFG.leadEndpoint, { method: 'POST', body: body, headers: headers, mode: CFG.leadFormat === 'json' ? 'cors' : 'no-cors' })
      .then(function (r) { if (r.type !== 'opaque' && !r.ok) throw new Error('HTTP ' + r.status); return r; });
  }
  var LEAD_LABELS = { callback: 'Замовлення дзвінка', consult: 'Консультація / підбір меблів', order: 'Замовлення товару', price: 'Запит ціни', visit: 'Запис на візит у салон', review: 'Відгук', delivery: 'Розрахунок доставки', message: 'Повідомлення з сайту', favorites: 'Підбірка з обраного', quick: 'Швидке замовлення' };

  function successHtml(type) {
    var t = type === 'review' ? 'Дякуємо за відгук!' : 'Дякуємо! Заявку прийнято';
    var p = type === 'review' ? 'Ваша думка дуже важлива для нас.' : 'Менеджер зателефонує вам найближчим часом. Якщо питання термінове — телефонуйте: <a href="tel:+380677811881"><b>(067) 781-18-81</b></a>';
    return '<div class="form-success"><span class="form-success__icon">' + icon('check') + '</span><b>' + t + '</b><p>' + p + '</p></div>';
  }

  function handleSubmit(form, e) {
    e.preventDefault();
    var type = form.getAttribute('data-form');
    var fd = new FormData(form);
    var phoneEl = form.querySelector('input[type=tel]');
    if (phoneEl && !validPhone(phoneEl.value)) { setError(phoneEl, phoneEl.value.trim() ? 'Перевірте номер: потрібно 10 цифр, наприклад 067 123 45 67' : 'Вкажіть номер телефону, щоб ми могли передзвонити'); phoneEl.focus(); return; }
    var data = { type: type === 'modal' ? (fd.get('type') || 'callback') : type };
    data.type_label = LEAD_LABELS[data.type] || data.type;
    data.name = (fd.get('name') || '').toString().trim();
    data.phone = phoneEl ? '+38' + digitsOf(phoneEl.value) : '';
    data.comment = (fd.get('comment') || '').toString().trim();
    var interest = fd.getAll('interest'); if (interest.length) data.interest = interest.join(', ');
    var slug = fd.get('product') || form.getAttribute('data-product');
    var go = function () {
      if (slug && BY[slug]) { var x = BY[slug]; data.product = x.n + ' (код ' + x.c + ')' + (x.p ? ', ' + fmt(x.p) + ' грн' : ''); data.product_url = new URL(productUrl(x.s), location.href).href; }
      if (type === 'favorites') data.products = favs.map(function (s) { var x = BY[s]; return x ? x.n + ' (код ' + x.c + ')' + (x.p ? ' — ' + fmt(x.p) + ' грн' : '') : s; }).join('; ');
      if (form._salon) data.salon = form._salon;
      var btn = form.querySelector('[type=submit]');
      btn.classList.add('is-loading'); btn.disabled = true;
      sendLead(data).then(function () {
        var holder = form.closest('.modal__box') ? form : form;
        if (form.classList.contains('buybox__quick')) form.innerHTML = '<div class="form-success" style="padding:6px 0">' + '<b style="font-size:24px">Дякуємо! Чекайте на дзвінок</b><p>Менеджер передзвонить найближчим часом.</p></div>';
        else holder.innerHTML = successHtml(data.type);
      }).catch(function () {
        btn.classList.remove('is-loading'); btn.disabled = false;
        toast('Не вдалося надіслати. Зателефонуйте: <a href="tel:+380677811881">(067) 781-18-81</a>');
      });
    };
    (slug || type === 'favorites') ? loadIndex().then(go) : go();
  }
  on(d, 'submit', function (e) {
    var f = e.target.closest('[data-form]');
    if (f) handleSubmit(f, e);
  });

  /* ---------- lead modal ---------- */
  var modal = $('#lead-modal');
  var modalTpl = modal ? $('.modal__box', modal).innerHTML : '';
  var VARIANTS = {
    callback: { t: 'Замовити дзвінок', s: 'Залиште номер — менеджер передзвонить і відповість на всі питання.', b: 'Чекаю дзвінка' },
    consult: { t: 'Підібрати меблі з менеджером', s: 'Розкажіть, що шукаєте — запропонуємо варіанти з каталогу під ваші розміри та бюджет.', b: 'Отримати консультацію', c: 'Що шукаєте? (необов\'язково)', ph: 'Наприклад: кутовий диван до 20 000 грн' },
    order: { t: 'Замовити товар', s: 'Менеджер передзвонить, підтвердить наявність, колір і розміри та розрахує доставку.', b: 'Оформити замовлення', c: 'Коментар (необов\'язково)', ph: 'Колір, розмір, адреса доставки…' },
    price: { t: 'Дізнатися ціну', s: 'Ціна цієї моделі залежить від комплектації. Менеджер передзвонить і назве точну вартість.', b: 'Дізнатися ціну' },
    visit: { t: 'Записатися на візит', s: 'Підготуємо цікаві для вас моделі до вашого приходу в салон.', b: 'Записатися', c: 'Зручний день і час (необов\'язково)', ph: 'Наприклад: субота після 12:00' },
    review: { t: 'Залишити відгук', s: 'Розкажіть про ваш досвід покупки в «Гостиному дворі».', b: 'Надіслати відгук', c: 'Ваш відгук', ph: 'Що сподобалось, що можна покращити…', req: true },
    delivery: { t: 'Розрахувати доставку', s: 'Вкажіть модель та адресу — менеджер порахує вартість доставки і збирання.', b: 'Розрахувати', c: 'Модель та адреса доставки', ph: 'Наприклад: диван «Торонто», м. Миколаїв' }
  };
  function openLead(kind, opts) {
    if (!modal) return;
    opts = opts || {};
    $('.modal__box', modal).innerHTML = modalTpl;
    var v = VARIANTS[kind] || VARIANTS.callback;
    if (kind === 'order' && opts.product && BY[opts.product] && !BY[opts.product].p) v = VARIANTS.price;
    var f = $('form', modal);
    $('#lead-title', modal).textContent = v.t;
    $('[data-lead-sub]', modal).textContent = v.s;
    $('[data-lead-btn]', modal).textContent = v.b;
    f.elements.type.value = kind === 'order' && v === VARIANTS.price ? 'price' : kind;
    if (opts.salon) { f._salon = opts.salon; $('[data-lead-sub]', modal).textContent = v.s + ' ' + opts.salon + '.'; }
    var cm = $('[data-lead-comment]', modal);
    if (v.c) { cm.hidden = false; $('[data-lead-comment-label]', modal).textContent = v.c; $('textarea', cm).placeholder = v.ph || ''; $('textarea', cm).required = !!v.req; }
    if (opts.product) {
      f.elements.product.value = opts.product;
      var box = $('[data-lead-product]', modal);
      loadIndex().then(function () {
        var x = BY[opts.product]; if (!x) return;
        box.hidden = false;
        box.innerHTML = (x.t ? '<img src="' + A + 'img/' + esc(x.t) + '" alt="">' : '') + '<div><b>' + esc(x.n) + '</b><span>' + (x.p ? fmt(x.p) + ' грн' : 'Ціна за запитом') + (x.c ? ' · код ' + esc(x.c) : '') + '</span></div>';
      });
    }
    if (typeof modal.showModal === 'function') modal.showModal(); else modal.setAttribute('open', '');
    setTimeout(function () { var i = $('input[name=phone]', modal); i && i.focus(); }, 80);
  }
  function closeModal() { if (modal) { modal.close ? modal.close() : modal.removeAttribute('open'); } }
  on(d, 'click', function (e) {
    var t = e.target.closest('[data-lead]');
    if (t) { e.preventDefault(); openLead(t.getAttribute('data-lead'), { product: t.getAttribute('data-product'), salon: t.getAttribute('data-salon') }); return; }
    if (e.target.closest('[data-modal-close]')) closeModal();
  });
  on(modal, 'click', function (e) { if (e.target === modal) closeModal(); });

  /* ---------- rails ---------- */
  function railUpdate(track, nav) {
    if (!nav) return;
    var b = $$('.rail__btn', nav), max = track.scrollWidth - track.clientWidth - 4;
    b[0].disabled = track.scrollLeft <= 4; b[1].disabled = track.scrollLeft >= max;
  }
  function initRail(r) {
    var track = $('.rail__track', r);
    var nav = $('[data-rail-nav="' + r.id + '"]');
    if (!track || r._init) return; r._init = true;
    on(track, 'scroll', function () { railUpdate(track, nav); }, { passive: true });
    if (nav) $$('.rail__btn', nav).forEach(function (b) {
      on(b, 'click', function () { track.scrollBy({ left: (+b.getAttribute('data-dir')) * track.clientWidth * .9, behavior: 'smooth' }); });
    });
    railUpdate(track, nav);
    on(w, 'resize', function () { railUpdate(track, nav); });
  }
  $$('[data-rail]').forEach(initRail);

  /* ---------- tabs ---------- */
  $$('[role=tablist]').forEach(function (list) {
    var tabs = $$('[role=tab]', list);
    tabs.forEach(function (tab, i) {
      on(tab, 'click', function () {
        tabs.forEach(function (t) { t.setAttribute('aria-selected', t === tab); var p = d.getElementById(t.getAttribute('aria-controls')); if (p) p.hidden = t !== tab; });
        var p = d.getElementById(tab.getAttribute('aria-controls'));
        $$('[data-rail]', p).forEach(function (r) { var tr = $('.rail__track', r); tr.scrollLeft = 0; railUpdate(tr, $('[data-rail-nav="' + r.id + '"]')); });
        $$('.reveal', p).forEach(function (el) { el.classList.add('is-in'); });
      });
      on(tab, 'keydown', function (e) {
        if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { var n = tabs[(i + (e.key === 'ArrowRight' ? 1 : -1) + tabs.length) % tabs.length]; n.focus(); n.click(); }
      });
    });
  });

  /* ---------- listing: filters / sort / load more ---------- */
  $$('[data-listing]').forEach(function (root) {
    var grid = $('[data-grid]', root), PER = +root.getAttribute('data-per') || 24;
    var cards = $$('.pcard', grid), shown = PER;
    var state = { brands: [], sale: false, price: false, sort: 'default' };
    var countEl = $('[data-count]', root), moreWrap = $('[data-more-wrap]', root), moreInfo = $('[data-more-info]', root), empty = $('[data-empty]', root);
    var plural = function (n) { var m = n % 100, k = n % 10; return n + ' ' + (m > 10 && m < 20 ? 'моделей' : k === 1 ? 'модель' : (k > 1 && k < 5) ? 'моделі' : 'моделей'); };
    function apply(scrollUp) {
      var list = cards.filter(function (c) {
        if (state.brands.length && state.brands.indexOf(c.getAttribute('data-brand')) < 0) return false;
        if (state.sale && c.getAttribute('data-sale') !== '1') return false;
        if (state.price && +c.getAttribute('data-price') === 0) return false;
        return true;
      });
      var key = function (c) { return +c.getAttribute('data-price'); };
      if (state.sort === 'asc') list.sort(function (a, b) { return (key(a) || 1e12) - (key(b) || 1e12); });
      else if (state.sort === 'desc') list.sort(function (a, b) { return key(b) - key(a); });
      else if (state.sort === 'sale') list.sort(function (a, b) { return (+b.getAttribute('data-sale')) - (+a.getAttribute('data-sale')) || (+a.getAttribute('data-order')) - (+b.getAttribute('data-order')); });
      else list.sort(function (a, b) { return (+a.getAttribute('data-order')) - (+b.getAttribute('data-order')); });
      cards.forEach(function (c) { c.hidden = true; });
      list.forEach(function (c, i) { grid.appendChild(c); c.hidden = i >= shown; if (i < shown) { var img = c.querySelector('img'); img && img.removeAttribute('loading'); } });
      if (countEl) countEl.textContent = plural(list.length);
      if (empty) empty.hidden = !!list.length;
      if (moreWrap) { moreWrap.hidden = list.length <= shown; if (moreInfo) moreInfo.textContent = 'Показано ' + Math.min(shown, list.length) + ' з ' + list.length; }
      var active = state.brands.length || state.sale || state.price;
      $$('[data-filter-reset]', root).forEach(function (b) { if (b.closest('.toolbar')) b.hidden = !active; });
      var bc = $('[data-brand-count]', root); if (bc) bc.textContent = state.brands.length || '';
      if (scrollUp) { var tb = $('[data-toolbar]', root); var y = root.getBoundingClientRect().top + w.scrollY - 90; if (w.scrollY > y) w.scrollTo({ top: y, behavior: 'smooth' }); }
    }
    var drop = $('[data-filter-drop]', root);
    if (drop) {
      var tg = $('[data-filter-toggle]', drop), panel = $('.filter-drop__panel', drop);
      on(tg, 'click', function (e) { e.stopPropagation(); panel.hidden = !panel.hidden; tg.setAttribute('aria-expanded', !panel.hidden); });
      on(d, 'click', function (e) { if (!drop.contains(e.target)) { panel.hidden = true; tg.setAttribute('aria-expanded', 'false'); } });
      $$('[data-filter-brand]', drop).forEach(function (cb) {
        on(cb, 'change', function () { state.brands = $$('[data-filter-brand]:checked', drop).map(function (x) { return x.value; }); shown = PER; apply(true); });
      });
    }
    var saleBtn = $('[data-filter-sale]', root), priceBtn = $('[data-filter-price]', root);
    on(saleBtn, 'click', function () { state.sale = !state.sale; saleBtn.classList.toggle('is-active', state.sale); saleBtn.setAttribute('aria-pressed', state.sale); shown = PER; apply(true); });
    on(priceBtn, 'click', function () { state.price = !state.price; priceBtn.classList.toggle('is-active', state.price); priceBtn.setAttribute('aria-pressed', state.price); shown = PER; apply(true); });
    $$('[data-filter-reset]', root).forEach(function (b) {
      on(b, 'click', function () {
        state.brands = []; state.sale = false; state.price = false; shown = PER;
        $$('[data-filter-brand]', root).forEach(function (x) { x.checked = false; });
        [saleBtn, priceBtn].forEach(function (x) { if (x) { x.classList.remove('is-active'); x.setAttribute('aria-pressed', 'false'); } });
        apply(true);
      });
    });
    on($('[data-sort]', root), 'change', function (e) { state.sort = e.target.value; apply(false); });
    on($('[data-more]', root), 'click', function () { shown += PER; apply(false); });
    apply(false);
  });

  /* ---------- gallery + lightbox ---------- */
  var lb = $('[data-lightbox]'), lbImg = $('[data-lightbox-img]'), lbCount = $('[data-lightbox-count]'), lbList = [], lbI = 0;
  function lbShow(i) {
    lbI = (i + lbList.length) % lbList.length; lbImg.src = lbList[lbI];
    lbCount.textContent = lbList.length > 1 ? (lbI + 1) + ' / ' + lbList.length : '';
    $$('[data-lightbox-nav]', lb).forEach(function (b) { b.hidden = lbList.length < 2; });
  }
  function lbOpen(list, i) { lbList = list; lbShow(i); lb.classList.add('is-open'); d.documentElement.style.overflow = 'hidden'; $('[data-lightbox-close]', lb).focus(); }
  function lbClose() { lb.classList.remove('is-open'); d.documentElement.style.overflow = ''; }
  if (lb) {
    on($('[data-lightbox-close]', lb), 'click', lbClose);
    on(lb, 'click', function (e) { if (e.target === lb) lbClose(); });
    $$('[data-lightbox-nav]', lb).forEach(function (b) { on(b, 'click', function () { lbShow(lbI + (+b.getAttribute('data-lightbox-nav'))); }); });
    on(d, 'keydown', function (e) {
      if (!lb.classList.contains('is-open')) return;
      if (e.key === 'Escape') lbClose(); else if (e.key === 'ArrowRight') lbShow(lbI + 1); else if (e.key === 'ArrowLeft') lbShow(lbI - 1);
    });
    var sx = null;
    on(lb, 'touchstart', function (e) { sx = e.touches[0].clientX; }, { passive: true });
    on(lb, 'touchend', function (e) { if (sx === null) return; var dx = e.changedTouches[0].clientX - sx; if (Math.abs(dx) > 50) lbShow(lbI + (dx < 0 ? 1 : -1)); sx = null; });
  }
  $$('[data-gallery]').forEach(function (g) {
    var list = JSON.parse(g.getAttribute('data-gallery') || '[]'), i = 0;
    var main = $('[data-gallery-main]', g), thumbs = $$('[data-gallery-thumb]', g);
    function show(n) {
      i = (n + list.length) % list.length;
      main.style.opacity = .3;
      var im = new Image(); im.onload = im.onerror = function () { main.src = list[i]; main.style.opacity = 1; }; im.src = list[i];
      thumbs.forEach(function (t, k) { t.setAttribute('aria-current', k === i ? 'true' : 'false'); });
      if (thumbs[i]) thumbs[i].scrollIntoView({ block: 'nearest', inline: 'nearest' });
    }
    thumbs.forEach(function (t, k) { on(t, 'click', function () { show(k); }); });
    $$('[data-gallery-nav]', g).forEach(function (b) { on(b, 'click', function (e) { e.stopPropagation(); show(i + (+b.getAttribute('data-gallery-nav'))); }); });
    var opener = $('[data-gallery-open]', g);
    on(opener, 'click', function () { lbOpen(list, i); });
    on(opener, 'keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); lbOpen(list, i); } });
    var sx = null;
    on(opener, 'touchstart', function (e) { sx = e.touches[0].clientX; }, { passive: true });
    on(opener, 'touchend', function (e) { if (sx === null) return; var dx = e.changedTouches[0].clientX - sx; if (Math.abs(dx) > 40 && list.length > 1) { e.preventDefault(); show(i + (dx < 0 ? 1 : -1)); } sx = null; });
  });

  /* ---------- maps & video (click to load — no third-party requests until asked) ---------- */
  on(d, 'click', function (e) {
    var b = e.target.closest('[data-map-load]');
    if (b) { var box = b.closest('[data-map]'); box.innerHTML = '<iframe src="' + box.getAttribute('data-map') + '" title="Карта проїзду" loading="lazy" allowfullscreen referrerpolicy="no-referrer-when-downgrade"></iframe>'; }
  });
  function playVideo(v) {
    if (v._played) return; v._played = true;
    v.innerHTML = '<iframe src="https://www.youtube-nocookie.com/embed/' + v.getAttribute('data-video') + '?autoplay=1&rel=0" title="Відео салону" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen></iframe>';
  }
  $$('[data-video]').forEach(function (v) {
    on(v, 'click', function () { playVideo(v); });
    on(v, 'keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); playVideo(v); } });
  });

  /* ---------- recently viewed ---------- */
  var pp = $('[data-product-page]');
  if (pp) {
    var slug = pp.getAttribute('data-product-page');
    var recent = store.get('gd_recent', []).filter(function (s) { return s !== slug; });
    var sec = $('[data-recent]');
    if (recent.length && sec) {
      loadIndex().then(function () {
        var items = recent.map(function (s) { return BY[s]; }).filter(Boolean).slice(0, 12);
        if (!items.length) return;
        $('[data-recent-track]', sec).innerHTML = items.map(cardHtml).join('');
        sec.hidden = false; syncFav(); initRail($('[data-rail]', sec));
      });
    }
    recent.unshift(slug); store.set('gd_recent', recent.slice(0, 16));
  }

  /* ---------- search page ---------- */
  var spForm = $('[data-search-page]');
  if (spForm) {
    var q = new URLSearchParams(location.search).get('q') || '';
    var inp = $('input', spForm); inp.value = q;
    var grid = $('[data-search-grid]'), sum = $('[data-search-summary]');
    var run = function (qq) {
      loadIndex().then(function () {
        if (qq.trim().length < 2) { sum.textContent = 'Введіть щонайменше 2 символи.'; grid.innerHTML = ''; return; }
        var r = search(qq, 120);
        sum.textContent = r.length ? 'Знайдено: ' + r.length + ' за запитом «' + qq + '»' : 'За запитом «' + qq + '» нічого не знайдено. Спробуйте інше формулювання або залиште заявку — підберемо модель.';
        grid.innerHTML = r.map(cardHtml).join(''); syncFav();
      });
    };
    on(spForm, 'submit', function (e) { e.preventDefault(); var v = inp.value; history.replaceState(null, '', '?q=' + encodeURIComponent(v)); run(v); });
    if (q) run(q); else inp.focus();
  }

  /* ---------- reveal on scroll ---------- */
  var reveals = $$('.reveal');
  if ('IntersectionObserver' in w && reveals.length) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: .08 });
    reveals.forEach(function (r) { io.observe(r); });
  } else reveals.forEach(function (r) { r.classList.add('is-in'); });
})();
