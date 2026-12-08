#!/usr/bin/env python3
"""Static site generator for «Гостиний двір».

Reads the catalogue snapshot (data/source.json, scraped from the original site)
and renders the complete static site into the repository root.

    python3 _src/build.py
"""
import html, json, math, os, re, shutil, urllib.parse
from datetime import date

SRC = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SRC)
OUT = ROOT
STATIC = os.path.join(SRC, 'static')
BASE_URL = 'https://gostinuy-dvor.com/'   # used for canonical / sitemap / OG
ASSET_V = date.today().strftime('%Y%m%d')

from content import SITE, ICONS, wreath_svg, logo_svg  # noqa: E402

E = lambda s: html.escape(str(s if s is not None else ''), quote=True)

# ---------------------------------------------------------------- helpers ---
CYR = 'А-Яа-яЄєІіЇїҐґЁёЭэЫыЪъ'
def fix_text(s):
    """Normalise the latin 'i'/'I' that the old CMS mixed into Cyrillic words."""
    if not s:
        return s
    s = html.unescape(s).replace('\xa0', ' ')
    s = re.sub(rf'(?<=[{CYR}])i|i(?=[{CYR}])', 'і', s)
    s = re.sub(rf'(?<=[{CYR}])I|I(?=[{CYR}])', 'І', s)
    s = re.sub(r'\s+', ' ', s).strip()
    # typographic quotes: "Версаль" -> «Версаль»
    s = re.sub(r'"([^"]+)"', r'«\1»', s)
    s = s.replace('( ', '(').replace(' )', ')')
    s = re.sub(rf"(?<=[{CYR}])'(?=[{CYR}])", '’', s)
    return s

def slugify(s):
    s = urllib.parse.unquote(urllib.parse.unquote(s)).lower()
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    return s or 'item'

def price_fmt(v):
    return f'{v:,}'.replace(',', ' ')

def plural(n, one, few, many):
    n = abs(n) % 100
    if 10 < n < 20:
        return many
    n %= 10
    if n == 1:
        return one
    if 2 <= n <= 4:
        return few
    return many

def models(n):
    return f'{n} {plural(n, "модель", "моделі", "моделей")}'

def icon(name, cls=''):
    return f'<svg class="i-{name} {cls}" aria-hidden="true" focusable="false"><use href="#i-{name}"/></svg>'

# ------------------------------------------------------------ data model ---
src = json.load(open(os.path.join(SRC, 'data', 'source.json'), encoding='utf-8'))
IMG_DIR = os.path.join(ROOT, 'assets', 'img')  # single source of truth for images

def raw_pslug(url):
    s = url.split('/product/')[1].rsplit('.html', 1)[0]
    return s

products = {}
porder = []
for p in src['products']:
    raw = raw_pslug(p['url']) or ('p-' + (p['code'] or 'x'))
    slug = slugify(raw) if raw_pslug(p['url']) else raw
    crumbs = [(u, fix_text(t)) for u, t in p.get('crumbs', [])]
    cat_urls = [u for u, _ in crumbs if '/catalog/' in u and u != '/catalog.html']
    maker = fix_text(p.get('maker')) if p.get('maker') else None
    products[p['url']] = {
        'url_old': p['url'], 'raw': raw, 'slug': slug,
        'name': fix_text(p['name']), 'code': p.get('code'),
        'maker': maker, 'price': p.get('price'), 'old_price': p.get('old_price'),
        'in_stock': (p.get('stock') or '').startswith('є'),
        'cat_old': urllib.parse.unquote(cat_urls[-1]).replace('%2B', '+') if cat_urls else None,
        'flags': set(),
    }
    porder.append(p['url'])

# avoid slug clashes
seen = {}
for p in products.values():
    if p['slug'] in seen:
        p['slug'] = f"{p['slug']}-{p['code'] or len(seen)}"
    seen[p['slug']] = 1

# image folders are named after the clean slug (renamed once from the scraped name)
for p in products.values():
    src_dir = os.path.join(IMG_DIR, 'p', p['raw'])
    dst_dir = os.path.join(IMG_DIR, 'p', p['slug'])
    if p['raw'] != p['slug'] and os.path.isdir(src_dir) and not os.path.exists(dst_dir):
        os.rename(src_dir, dst_dir)
    p['raw'] = p['slug']
    n_img = 0
    while os.path.exists(os.path.join(dst_dir, f'{n_img}.webp')):
        n_img += 1
    p['n_img'] = n_img
    p['thumb'] = os.path.exists(os.path.join(dst_dir, 't.webp'))

for key, flag in (('top', 'hit'), ('actsiya', 'sale'), ('new', 'new')):
    for c in src['specials'][key]:
        if c['url'] in products:
            products[c['url']]['flags'].add(flag)
            if c.get('old_price') and not products[c['url']].get('old_price'):
                products[c['url']]['old_price'] = c['old_price']
for p in products.values():
    # the old CMS used 1 грн etc. as a "price on request" placeholder
    if p.get('price') is not None and p['price'] < 100:
        p['price'] = None
    if p.get('old_price') and p.get('price') and p['old_price'] > p['price']:
        p['flags'].add('sale')
    else:
        p['old_price'] = None

# categories ---------------------------------------------------------------
def norm_cat_url(u):
    return urllib.parse.unquote(u).replace('%2B', '+')

raw_cats = {norm_cat_url(u): c for u, c in src['cats'].items()}
cats = {}
CAT_NAMES = {}
for u, c in raw_cats.items():
    for cu, t in c['tiles'].items():
        CAT_NAMES[norm_cat_url(cu)] = fix_text(t['title'])
for t, u, img in src['tops']:
    CAT_NAMES[norm_cat_url(u)] = fix_text(t)

SLUG_OVERRIDE = {
    '/catalog/Krisla+stilʹtsi+pufy+banketky.html': 'krisla-stilci-pufy-banketky',
    '/catalog/lizhka+ta+matrazi.html': 'lizhka-ta-matraci',
}

NAME_OVERRIDE = {
    'lizhka-ta-matraci': 'Ліжка та матраци',
    'krisla-stilci-pufy-banketky': 'Крісла, стільці, банкетки',
    'zhurnalni-skljani-stoli': 'Журнальні столи',
}

def build_cat(u, parent):
    c = raw_cats[u]
    slug = SLUG_OVERRIDE.get(u) or slugify(u.split('/catalog/')[1].rsplit('.html', 1)[0])
    if slug in cats:
        slug = f'{parent}-{slug}'
    node = {
        'old': u, 'slug': slug, 'parent': parent,
        'name': NAME_OVERRIDE.get(slug) or CAT_NAMES.get(u) or fix_text(c['h1']),
        'h1': fix_text(c['h1']) or CAT_NAMES.get(u),
        'children': [], 'own': [p['url'] for p in c['products'] if p['url'] in products],
        'img_key': None,
    }
    cats[slug] = node
    for ch in c['children']:
        chu = norm_cat_url(ch)
        if chu in raw_cats:
            cs = build_cat(chu, slug)
            node['children'].append(cs)
    return slug

TOP = []
for t, u, img in src['tops']:
    u = norm_cat_url(u)
    if u.startswith('/catalog/') and u in raw_cats:
        TOP.append(build_cat(u, None))

def all_products(slug):
    c = cats[slug]
    out = list(c['own'])
    for ch in c['children']:
        for p in all_products(ch):
            if p not in out:
                out.append(p)
    return out

for s, c in cats.items():
    c['products'] = all_products(s)
# prune empty
for s in list(cats):
    if not cats[s]['products']:
        par = cats[s]['parent']
        if par and s in cats[par]['children']:
            cats[par]['children'].remove(s)
        if s in TOP:
            TOP.remove(s)
        del cats[s]

# category images
def cat_img(slug):
    c = cats[slug]
    old = c['old']
    keys = []
    for form in (old, urllib.parse.quote(old, safe='/+')):
        keys.append(re.sub(r'[^a-z0-9-]', '', form.split('/catalog/')[1].rsplit('.html', 1)[0].lower().replace('+', '-'))[:60])
    for cand in [f'c/top-{k}.webp' for k in keys] + [f'c/{k}.webp' for k in keys]:
        if os.path.exists(os.path.join(IMG_DIR, cand)):
            return cand
    # fall back to first product photo
    for pu in c['products']:
        p = products[pu]
        if p['thumb']:
            return f"p/{p['raw']}/t.webp"
    return None
for s in cats:
    cats[s]['img'] = cat_img(s)

def cat_path(slug):
    path = []
    while slug:
        path.insert(0, slug)
        slug = cats[slug]['parent']
    return path

# primary category for each product
for s in cats:
    for pu in cats[s]['own']:
        p = products[pu]
        if not p.get('cat'):
            p['cat'] = s
for pu, p in products.items():
    if p['cat_old']:
        for s, c in cats.items():
            if c['old'] == p['cat_old']:
                p['cat'] = s
                break
    if not p.get('cat'):
        # deepest category that lists the product
        best = None
        for s_, c_ in cats.items():
            if pu in c_['products'] and (best is None or len(cat_path(s_)) > len(cat_path(best))):
                best = s_
        p['cat'] = best


def top_of(slug):
    return cat_path(slug)[0] if slug else None

# brands -------------------------------------------------------------------
brands = {}
for b in src['brands']:
    slug = slugify(b['url'].split('/brand/')[1].rsplit('.html', 1)[0])
    logo_key = b['url'].split('/brand/')[1].rsplit('.html', 1)[0].replace('+', '-')
    name = fix_text(b['name'])
    if name.startswith('«') and name.endswith('»') and name.count('«') == 1:
        name = name[1:-1]
    plist = [u for u in b['products'] if u in products]
    if not plist:
        continue
    brands[slug] = {'slug': slug, 'name': name, 'old': b['url'], 'products': plist,
                    'logo': f'brands/{logo_key}.webp' if os.path.exists(os.path.join(IMG_DIR, 'brands', f'{logo_key}.webp')) else None}
maker_to_brand = {}
for s, b in brands.items():
    for pu in b['products']:
        maker_to_brand[pu] = s
for pu, p in products.items():
    p['brand'] = maker_to_brand.get(pu)
    if p['maker']:
        if p['maker'].startswith('«') and p['maker'].endswith('»') and p['maker'].count('«') == 1:
            p['maker'] = p['maker'][1:-1]

SPECIALS = {
    'akcii': {'key': 'actsiya', 'flag': 'sale', 'name': 'Акції', 'h1': 'Акційні пропозиції',
              'lead': 'Меблі зі зниженими цінами. Кількість акційних моделей обмежена — уточнюйте наявність у менеджера.',
              'old': '/special/actsiya.html'},
    'hity-prodazhu': {'key': 'top', 'flag': 'hit', 'name': 'Хіти продажу', 'h1': 'Хіти продажу',
                      'lead': 'Моделі, які найчастіше обирають наші покупці.', 'old': '/special/top.html'},
    'novynky': {'key': 'new', 'flag': 'new', 'name': 'Новинки', 'h1': 'Новинки',
                'lead': 'Нові надходження в каталозі «Гостиного двору».', 'old': '/special/new.html'},
}
for s, sp in SPECIALS.items():
    sp['products'] = [c['url'] for c in src['specials'][sp['key']] if c['url'] in products]

TOTAL = len(products)
N_BRANDS = len(brands)

# ------------------------------------------------------------- rendering ---
class Page:
    def __init__(self, path):
        self.path = path  # e.g. 'catalog/divani/index.html'
        depth = path.count('/')
        self.pre = '../' * depth
    def u(self, target):
        """Relative URL to a site path ('' = home, 'catalog/' ...)."""
        if target.startswith(('http', 'tel:', 'mailto:', '#')):
            return target
        return (self.pre + target) or './'
    def a(self, rel):
        return self.pre + 'assets/' + rel

def p_url(p):
    return f"product/{p['slug']}/"

def img_src(pg, rel):
    return pg.a('img/' + rel)

def thumb(p):
    return f"p/{p['raw']}/t.webp" if p['thumb'] else None

# --- components ---
def badges(p):
    out = []
    if 'sale' in p['flags'] and p.get('old_price'):
        pct = round((1 - p['price'] / p['old_price']) * 100)
        out.append(f'<span class="badge badge--sale">−{pct}%</span>')
    if 'hit' in p['flags']:
        out.append('<span class="badge badge--hit">Хіт</span>')
    if 'new' in p['flags']:
        out.append('<span class="badge badge--new">Новинка</span>')
    return ''.join(out)

def price_html(p, big=False):
    if p.get('price'):
        if p.get('old_price'):
            return (f'<span class="price price--sale">{price_fmt(p["price"])}<small> грн</small></span>'
                    f'<span class="price-old">{price_fmt(p["old_price"])} грн</span>')
        return f'<span class="price">{price_fmt(p["price"])}<small> грн</small></span>'
    return '<span class="price-ask">Ціну уточнюйте</span>'

def pcard(pg, pu, extra_attrs='', lazy=True, hidden=False):
    p = products[pu]
    t = thumb(p)
    cat = cats.get(p['cat'])
    meta = []
    if cat:
        meta.append(E(cat['name']))
    elif p.get('maker'):
        meta.append(E(p['maker']))
    lz = 'loading="lazy" ' if lazy else ''
    img = (f'<img src="{img_src(pg, t)}" alt="{E(p["name"])}" width="480" height="384" '
           f'{lz}decoding="async">') if t else ''
    data = (f' data-id="{E(p["slug"])}" data-price="{p.get("price") or 0}" '
            f'data-brand="{E(p.get("brand") or "")}" data-sale="{1 if p.get("old_price") else 0}"')
    ask_label = 'Замовити' if p.get('price') else 'Дізнатися ціну'
    return f'''<article class="pcard"{data}{extra_attrs}{' hidden' if hidden else ''}>
  <div class="pcard__media">
    <div class="pcard__badges">{badges(p)}</div>
    {img}
    <button class="pcard__fav" type="button" aria-pressed="false" aria-label="Додати в обране: {E(p['name'])}" data-fav="{E(p['slug'])}">{icon('heart')}</button>
    <div class="pcard__quick"><button class="btn btn--dark btn--sm btn--block" type="button" data-lead="order" data-product="{E(p['slug'])}">{ask_label}</button></div>
  </div>
  <div class="pcard__body">
    <div class="pcard__meta">{''.join(f'<span>{m}</span>' for m in meta)}</div>
    <h3 class="pcard__name"><a href="{pg.u(p_url(p))}">{E(p['name'])}</a></h3>
    <div class="pcard__foot">{price_html(p)}</div>
  </div>
</article>'''

def crumbs_html(pg, items):
    lis = []
    for i, (label, href) in enumerate(items):
        if href and i < len(items) - 1:
            lis.append(f'<li><a href="{pg.u(href)}">{E(label)}</a></li>')
        else:
            lis.append(f'<li><span aria-current="page">{E(label)}</span></li>')
    ld = {
        '@context': 'https://schema.org', '@type': 'BreadcrumbList',
        'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': l,
                             'item': BASE_URL + (h or '')} for i, (l, h) in enumerate(items)]
    }
    return (f'<nav aria-label="Навігаційний ланцюжок"><ol class="crumbs">{"".join(lis)}</ol></nav>'
            f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>')

def section_head(eyebrow, title, lead='', right='', center=False, h='h2', cls='h2'):
    return f'''<div class="section-head{' section-head--center' if center else ''}">
  <div class="section-head__text">
    {f'<span class="eyebrow">{eyebrow}</span>' if eyebrow else ''}
    <{h} class="{cls}">{title}</{h}>
    {f'<p class="lead">{lead}</p>' if lead else ''}
  </div>
  {right}
</div>'''

def rail(pg, plist, rid, dark=False):
    cards = ''.join(pcard(pg, pu) for pu in plist)
    return f'''<div class="rail" data-rail id="{rid}">
  <div class="rail__track" tabindex="0" aria-label="Список товарів, гортайте горизонтально">{cards}</div>
</div>'''

def rail_nav(rid):
    return f'''<div class="rail__nav" data-rail-nav="{rid}">
  <button class="rail__btn" type="button" data-dir="-1" aria-label="Попередні товари">{icon('arrow-left')}</button>
  <button class="rail__btn" type="button" data-dir="1" aria-label="Наступні товари">{icon('arrow-right')}</button>
</div>'''

def lead_form(pg, form_id, title, sub, kind='consult', btn='Отримати консультацію', rooms=False, comment=False, card=True):
    rooms_html = ''
    if rooms:
        opts = ['Вітальня', 'Спальня', 'Диван', 'Ліжко / матрац', 'Шафа', 'Дитяча', 'Інше']
        rooms_html = '<div class="field"><span class="field__label">Що шукаєте?</span><div class="pick">' + ''.join(
            f'<input type="checkbox" id="{form_id}-r{i}" name="interest" value="{E(o)}"><label for="{form_id}-r{i}">{E(o)}</label>'
            for i, o in enumerate(opts)) + '</div></div>'
    comment_html = (f'<div class="field"><label for="{form_id}-c">Коментар <span class="muted">(необов\'язково)</span></label>'
                    f'<textarea id="{form_id}-c" name="comment" rows="3" placeholder="Розміри, колір, бюджет…"></textarea></div>') if comment else ''
    return f'''<form class="form{' form--card' if card else ''}" data-form="{kind}" novalidate>
  <div>
    <p class="form__title">{title}</p>
    {f'<p class="form__sub mt-s">{sub}</p>' if sub else ''}
  </div>
  {rooms_html}
  <div class="form__row">
    <div class="field"><label for="{form_id}-n">Ваше ім'я</label><input id="{form_id}-n" name="name" type="text" autocomplete="name" placeholder="Як до вас звертатися"></div>
    <div class="field"><label for="{form_id}-p">Телефон *</label><input id="{form_id}-p" name="phone" type="tel" inputmode="tel" autocomplete="tel" placeholder="067 123 45 67" required><span class="field__error" aria-live="polite"></span></div>
  </div>
  {comment_html}
  <button class="btn btn--gold btn--lg btn--block" type="submit">{btn}{icon('arrow-right')}</button>
  <p class="form__note">Натискаючи кнопку, ви погоджуєтесь на обробку персональних даних. Ми не передаємо ваш номер третім особам.</p>
</form>'''

# --------------------------------------------------------------- layout ---
def nav_items(pg, active):
    items = [('catalog/', 'Каталог', 'catalog'), ('akcii/', 'Акції', 'akcii'), ('brands/', 'Бренди', 'brands'),
             ('delivery/', 'Оплата і доставка', 'delivery'), ('about/', 'Про нас', 'about'),
             ('contacts/', 'Контакти', 'contacts')]
    out = []
    for href, label, key in items:
        cur = ' aria-current="page"' if key == active else ''
        if key == 'catalog':
            out.append(f'''<div class="nav__item" data-mega>
  <a class="nav__link" href="{pg.u(href)}"{cur} aria-haspopup="true" aria-expanded="false">{label}{icon('chev-down')}</a>
  {mega(pg)}
</div>''')
        else:
            cls = ' nav__link--sale' if key == 'akcii' else ''
            out.append(f'<a class="nav__link{cls}" href="{pg.u(href)}"{cur}>{label}</a>')
    return ''.join(out)

def mega(pg):
    links = []
    for s in TOP:
        c = cats[s]
        img = f'<img src="{img_src(pg, c["img"])}" alt="" width="56" height="56" loading="lazy">' if c['img'] else ''
        links.append(f'<a class="mega__link" href="{pg.u("catalog/" + s + "/")}">{img}<span><b>{E(c["name"])}</b><small>{models(len(c["products"]))}</small></span></a>')
    specials = ''.join(
        f'<a class="chip{" chip--gold" if k == "akcii" else ""}" href="{pg.u(k + "/")}">{E(v["name"])} <span class="chip__count">{len(v["products"])}</span></a>'
        for k, v in SPECIALS.items())
    return f'''<div class="mega" role="region" aria-label="Каталог товарів">
  <div class="container mega__inner">
    <div>
      <div class="mega__grid">{''.join(links)}</div>
      <div class="mega__specials">{specials}<a class="chip" href="{pg.u('catalog/')}">Весь каталог →</a></div>
    </div>
    <div class="mega__aside">
      {wreath_svg('wreath-bg')}
      <p class="h3">Не знайшли потрібне?</p>
      <p>Менеджер салону підбере меблі під ваш інтер'єр, розміри та бюджет.</p>
      <button class="btn btn--gold" type="button" data-lead="consult">Підібрати з менеджером</button>
    </div>
  </div>
</div>'''

def header(pg, active):
    ph = SITE['phones']
    phones_drop = ''.join(f'<a href="tel:{x["tel"]}">{x["label"]}<span>{x["who"]}</span></a>' for x in ph)
    return f'''<a class="skip-link" href="#main">Перейти до змісту</a>
<div class="topbar">
  <div class="container topbar__inner">
    <ul class="topbar__list">
      <li>{icon('pin')}<a href="{pg.u('contacts/')}">2 салони в Одесі: Овідіопольська дорога, 7 · пл. Толбухіна, 135</a></li>
      <li class="topbar__hide-md">{icon('truck')}Доставка по Одесі, області та Україні</li>
    </ul>
    <div class="topbar__social">
      <a href="{SITE['instagram']}" target="_blank" rel="noopener" aria-label="Instagram">{icon('instagram')}</a>
      <a href="{SITE['facebook']}" target="_blank" rel="noopener" aria-label="Facebook">{icon('facebook')}</a>
    </div>
  </div>
</div>
<header class="header" data-header>
  <div class="container header__inner">
    <a class="logo" href="{pg.u('')}" aria-label="Гостиний двір — на головну">
      {logo_svg('logo__mark')}
      <span class="logo__word"><span class="logo__name">Гостиний двір</span><span class="logo__tag">меблі для всієї родини</span></span>
    </a>
    <nav class="nav" aria-label="Головне меню">{nav_items(pg, active)}</nav>
    <div class="header__actions">
      <button class="icon-btn" type="button" data-search-open aria-label="Пошук по каталогу">{icon('search')}</button>
      <a class="icon-btn" href="{pg.u('favorites/')}" aria-label="Обране">{icon('heart')}<span class="icon-btn__badge" data-fav-count hidden>0</span></a>
      <div class="phones" data-phones>
        <button class="phones__main" type="button" aria-expanded="false" aria-haspopup="true">
          <span class="phones__num">{ph[0]['label']}{icon('chev-down')}</span>
          <span class="phones__hint">ще 2 номери</span>
        </button>
        <div class="phones__drop">{phones_drop}<button class="btn btn--gold btn--block btn--sm" type="button" data-lead="callback">Замовити дзвінок</button></div>
      </div>
      <button class="btn btn--gold btn--sm header__cta" type="button" data-lead="callback">Замовити дзвінок</button>
      <button class="icon-btn burger" type="button" data-drawer-open aria-label="Відкрити меню" aria-controls="drawer" aria-expanded="false">{icon('menu')}</button>
    </div>
  </div>
  <div class="search-panel" data-search-panel>
    <div class="container">
      <form class="search-form" action="{pg.u('search/')}" method="get" role="search">
        <label class="search-form__field"><span class="sr-only">Пошук по каталогу</span>{icon('search')}
          <input type="search" name="q" placeholder="Назва, тип меблів або код товару" autocomplete="off" data-search-input></label>
        <button class="btn btn--dark" type="submit">Знайти</button>
      </form>
      <div class="search-results" data-search-results></div>
    </div>
  </div>
</header>'''

def drawer(pg):
    cat_links = ''.join(
        f'<a href="{pg.u("catalog/" + s + "/")}"><img src="{img_src(pg, cats[s]["img"])}" alt="" width="40" height="40" loading="lazy">{E(cats[s]["name"])}</a>'
        for s in TOP if cats[s]['img'])
    ph = ''.join(f'<a class="tel" href="tel:{x["tel"]}">{x["label"]}</a>' for x in SITE['phones'])
    links = [('akcii/', 'Акції'), ('hity-prodazhu/', 'Хіти продажу'), ('novynky/', 'Новинки'), ('brands/', 'Бренди'),
             ('delivery/', 'Оплата і доставка'), ('about/', 'Про нас'), ('video/', 'Відео'), ('contacts/', 'Контакти'), ('favorites/', 'Обране')]
    return f'''<div class="drawer" id="drawer" data-drawer aria-hidden="true">
  <div class="drawer__overlay" data-drawer-close></div>
  <div class="drawer__panel" role="dialog" aria-modal="true" aria-label="Меню">
    <div class="drawer__head">
      <a class="logo" href="{pg.u('')}">{logo_svg('logo__mark')}<span class="logo__word"><span class="logo__name">Гостиний двір</span></span></a>
      <button class="icon-btn" type="button" data-drawer-close aria-label="Закрити меню">{icon('close')}</button>
    </div>
    <div class="drawer__body">
      <form class="search-form" action="{pg.u('search/')}" method="get" role="search" style="margin:6px 0 8px">
        <label class="search-form__field"><span class="sr-only">Пошук</span>{icon('search')}<input type="search" name="q" placeholder="Пошук по каталогу"></label>
      </form>
      <details open>
        <summary class="drawer__link">Каталог товарів {icon('chev-down')}</summary>
        <div class="drawer__sub">{cat_links}<a href="{pg.u('catalog/')}"><b>Весь каталог →</b></a></div>
      </details>
      {''.join(f'<a class="drawer__link" href="{pg.u(h)}">{l}{icon("arrow-right")}</a>' for h, l in links)}
      <div class="drawer__contacts">
        <small>Телефонуйте — проконсультуємо</small>
        {ph}
        <button class="btn btn--gold btn--block" type="button" data-lead="callback">Замовити дзвінок</button>
      </div>
    </div>
  </div>
</div>'''

def footer(pg):
    ph = ''.join(f'<li><a href="tel:{x["tel"]}">{x["label"]}</a></li>' for x in SITE['phones'])
    cat_links = ''.join(f'<li><a href="{pg.u("catalog/" + s + "/")}">{E(cats[s]["name"])}</a></li>' for s in TOP[:8])
    return f'''<footer class="footer">
  {wreath_svg('footer__wreath')}
  <div class="container">
    <div class="footer__cta">
      <p class="h2">Бажаєте зробити замовлення чи потрібна <em>консультація?</em></p>
      <div class="footer__cta-actions">
        <button class="btn btn--gold btn--lg" type="button" data-lead="callback">Замовити дзвінок{icon('phone')}</button>
        <a class="btn btn--ghost btn--lg" href="tel:{SITE['phones'][0]['tel']}">{SITE['phones'][0]['label']}</a>
      </div>
    </div>
    <div class="footer__grid">
      <div class="footer__about">
        <a class="logo" href="{pg.u('')}">{logo_svg('logo__mark')}<span class="logo__word"><span class="logo__name">Гостиний двір</span><span class="logo__tag">меблі для всієї родини</span></span></a>
        <p>Мережа спеціалізованих магазинів меблів для всієї родини. Понад 20 років на меблевому ринку України.</p>
        <div class="footer__social">
          <a href="{SITE['instagram']}" target="_blank" rel="noopener" aria-label="Instagram">{icon('instagram')}</a>
          <a href="{SITE['facebook']}" target="_blank" rel="noopener" aria-label="Facebook">{icon('facebook')}</a>
        </div>
      </div>
      <div>
        <h3>Каталог</h3>
        <ul>{cat_links}<li><a href="{pg.u('catalog/')}">Усі категорії →</a></li></ul>
      </div>
      <div>
        <h3>Покупцям</h3>
        <ul>
          <li><a href="{pg.u('akcii/')}">Акції</a></li>
          <li><a href="{pg.u('hity-prodazhu/')}">Хіти продажу</a></li>
          <li><a href="{pg.u('novynky/')}">Новинки</a></li>
          <li><a href="{pg.u('brands/')}">Бренди</a></li>
          <li><a href="{pg.u('delivery/')}">Оплата і доставка</a></li>
          <li><a href="{pg.u('about/')}">Про нас</a></li>
          <li><a href="{pg.u('video/')}">Відео</a></li>
          <li><button type="button" data-lead="review">Залишити відгук</button></li>
        </ul>
      </div>
      <div>
        <h3>Контакти</h3>
        <ul class="footer__phones">{ph}</ul>
        <ul class="mt-m">
          <li>м. Одеса, Овідіопольська дорога, 7<br>ТЦ «Шостий елемент»</li>
          <li>м. Одеса, пл. Толбухіна, 135<br>ТЦ «Мегадім» (старий корпус), магазин М6</li>
          <li><a href="{pg.u('contacts/')}">Карта проїзду →</a></li>
        </ul>
      </div>
    </div>
    <div class="footer__bottom">
      <span>© {date.today().year} «Гостиний двір». Меблевий салон в Одесі.</span>
      <span>Ціни на сайті вказані в гривнях. Актуальну наявність уточнюйте в менеджера.</span>
    </div>
  </div>
</footer>'''

def chrome_end(pg, product=None):
    return f'''
<div class="fab"><span class="fab__label">Передзвонимо за кілька хвилин</span>
  <button class="fab__btn" type="button" data-lead="callback" aria-label="Замовити дзвінок">{icon('phone')}</button></div>
<button class="to-top" type="button" data-to-top aria-label="Нагору">{icon('arrow-up')}</button>
<nav class="mbar" aria-label="Швидкі дії">
  <a href="tel:{SITE['phones'][0]['tel']}">{icon('phone')}Дзвінок</a>
  <a href="{pg.u('catalog/')}">{icon('grid')}Каталог</a>
  <a href="{pg.u('favorites/')}">{icon('heart')}<span class="icon-btn__badge" data-fav-count hidden>0</span>Обране</a>
  {f'<button class="mbar__main" type="button" data-lead="order" data-product="{E(product)}">{icon("chat")}Замовити</button>' if product else f'<button class="mbar__main" type="button" data-lead="callback">{icon("chat")}Заявка</button>'}
</nav>
<dialog class="modal" id="lead-modal" aria-labelledby="lead-title">
  <div class="modal__box">
    <button class="modal__close" type="button" data-modal-close aria-label="Закрити">{icon('close')}</button>
    <form class="form" data-form="modal" novalidate>
      <div>
        <p class="form__title" id="lead-title">Замовити дзвінок</p>
        <p class="form__sub mt-s" data-lead-sub>Залиште номер — менеджер передзвонить і відповість на всі питання.</p>
      </div>
      <div class="modal__product" data-lead-product hidden></div>
      <input type="hidden" name="type" value="callback">
      <input type="hidden" name="product" value="">
      <div class="field"><label for="m-n">Ваше ім'я</label><input id="m-n" name="name" type="text" autocomplete="name" placeholder="Як до вас звертатися"></div>
      <div class="field"><label for="m-p">Телефон *</label><input id="m-p" name="phone" type="tel" inputmode="tel" autocomplete="tel" placeholder="067 123 45 67" required><span class="field__error" aria-live="polite"></span></div>
      <div class="field" data-lead-comment hidden><label for="m-c" data-lead-comment-label>Коментар</label><textarea id="m-c" name="comment" rows="4"></textarea></div>
      <button class="btn btn--gold btn--lg btn--block" type="submit" data-lead-btn>Чекаю дзвінка</button>
      <p class="form__alt">або телефонуйте: <a href="tel:{SITE['phones'][0]['tel']}">{SITE['phones'][0]['label']}</a></p>
    </form>
  </div>
</dialog>
<div class="lightbox" data-lightbox role="dialog" aria-modal="true" aria-label="Перегляд фото">
  <img alt="" data-lightbox-img>
  <button class="lightbox__close" type="button" data-lightbox-close aria-label="Закрити">{icon('close')}</button>
  <button class="lightbox__nav lightbox__nav--prev" type="button" data-lightbox-nav="-1" aria-label="Попереднє фото">{icon('arrow-left')}</button>
  <button class="lightbox__nav lightbox__nav--next" type="button" data-lightbox-nav="1" aria-label="Наступне фото">{icon('arrow-right')}</button>
  <span class="lightbox__count" data-lightbox-count></span>
</div>
<div class="toast" data-toast role="status" aria-live="polite"></div>'''

LOCAL_BUSINESS = {
    '@context': 'https://schema.org', '@type': 'FurnitureStore', 'name': 'Гостиний двір',
    'alternateName': 'Гостинний двір', 'url': BASE_URL, 'logo': BASE_URL + 'assets/img/site/logo.png',
    'image': BASE_URL + 'assets/img/site/hero.webp',
    'telephone': [x['tel'] for x in SITE['phones']], 'priceRange': '₴₴',
    'sameAs': [SITE['instagram'], SITE['facebook']],
    'address': {'@type': 'PostalAddress', 'streetAddress': 'Овідіопольська дорога, 7, ТЦ «Шостий елемент»',
                'addressLocality': 'Одеса', 'addressCountry': 'UA'},
    'department': [{'@type': 'FurnitureStore', 'name': 'Гостиний двір — ТЦ «Мегадім»',
                    'address': {'@type': 'PostalAddress', 'streetAddress': 'пл. Толбухіна, 135, ТЦ «Мегадім», магазин М6',
                                'addressLocality': 'Одеса', 'addressCountry': 'UA'}}],
}

def layout(pg, title, desc, body, active='', og_image='img/site/hero.webp', ld=None, extra_head='', noindex=False, product=None):
    canon = BASE_URL + pg.path.replace('index.html', '')
    lds = ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    return f'''<!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
{'<meta name="robots" content="noindex, follow">' if noindex else ''}
<link rel="canonical" href="{E(canon)}">
<meta name="theme-color" content="#2c1d15">
<meta property="og:type" content="website">
<meta property="og:locale" content="uk_UA">
<meta property="og:site_name" content="Гостиний двір">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{E(canon)}">
<meta property="og:image" content="{E(BASE_URL + 'assets/' + og_image)}">
<link rel="icon" href="{pg.a('img/site/favicon.svg')}" type="image/svg+xml">
<link rel="icon" href="{pg.a('img/site/favicon-32.png')}" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{pg.a('img/site/apple-touch-icon.png')}">
<link rel="preload" href="{pg.a('fonts/manrope-cyrillic-wght-normal.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{pg.a('fonts/cormorant-garamond-cyrillic-600-normal.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{pg.a('css/site.css')}?v={ASSET_V}">
<script>document.documentElement.classList.add('js')</script>
{extra_head}{lds}
</head>
<body data-root="{pg.pre or './'}">
{ICONS}
{header(pg, active)}
{drawer(pg)}
<main id="main">
{body}
</main>
{footer(pg)}
{chrome_end(pg, product)}
<script src="{pg.a('js/config.js')}?v={ASSET_V}"></script>
<script src="{pg.a('js/site.js')}?v={ASSET_V}" defer></script>
</body>
</html>'''

# ------------------------------------------------------------------ pages ---
written = []
def write(path, content):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf-8') as f:
        f.write(content)
    written.append(path)

from pages import register  # noqa: E402
register(globals())
