"""Page templates. `register(g)` receives build.py globals and renders everything."""
import json, os, shutil, urllib.parse


def register(g):
    globals().update(g)
    build_all()


# =================================================================== HOME ===
def page_home():
    pg = Page('index.html')
    sale = [pu for pu in SPECIALS['akcii']['products'] if products[pu].get('old_price') and products[pu]['thumb']]
    deal = max(sale, key=lambda pu: 1 - products[pu]['price'] / products[pu]['old_price']) if sale else None
    d = products[deal] if deal else None
    deal_html = ''
    if d:
        pct = round((1 - d['price'] / d['old_price']) * 100)
        deal_html = f'''<a class="hero__deal reveal" style="--d:.5s" href="{pg.u(p_url(d))}">
          <img src="{img_src(pg, thumb(d))}" alt="{E(d['name'])}" width="96" height="80">
          <span><span class="hero__deal-tag">Акція −{pct}%</span>
          <span class="hero__deal-name">{E(d['name'])}</span>
          <span class="pcard__foot" style="padding:0">{price_html(d)}</span></span>
        </a>'''

    hero = f'''<section class="hero">
  <div class="hero__glow"></div>
  {wreath_svg('hero__wreath')}
  <div class="container hero__grid">
    <div class="hero__content">
      <span class="eyebrow reveal">Меблевий салон в Одесі · понад 20 років</span>
      <h1 class="display reveal" style="--d:.08s">Якісні меблі <em>для всього будинку</em></h1>
      <p class="hero__lead reveal" style="--d:.16s">Вітальні, спальні, дивани, шафи, меблі з натурального дерева та ортопедичні матраци від перевірених українських виробників. Доступні ціни, широкий асортимент, доставка та збирання.</p>
      <div class="hero__ctas reveal" style="--d:.24s">
        <a class="btn btn--gold btn--lg" href="{pg.u('catalog/')}">Дивитися каталог{icon('arrow-right')}</a>
        <button class="btn btn--ghost btn--lg" type="button" data-lead="consult">Підібрати з менеджером</button>
      </div>
      <div class="hero__facts reveal" style="--d:.32s">
        <div class="hero__fact"><b>{TOTAL}</b><span>моделей у каталозі</span></div>
        <div class="hero__fact"><b>{N_BRANDS}</b><span>перевірених виробників</span></div>
        <div class="hero__fact"><b>2</b><span>салони в Одесі</span></div>
      </div>
    </div>
    <div class="hero__visual reveal" style="--d:.15s">
      <div class="arch-frame"></div>
      <div class="arch"><img src="{pg.a('img/site/hero.webp')}" alt="Класична їдальня з меблевого салону «Гостиний двір»" width="1920" height="620" fetchpriority="high"></div>
      <div class="hero__badge"><svg viewBox="0 0 100 100" aria-hidden="true">{_wreath_inner()}</svg><span><b>20+</b><span>років<br>з вами</span></span></div>
      {deal_html}
    </div>
  </div>
</section>
<section class="strip" aria-label="Наші переваги">
  <div class="container"><ul class="strip__list">
    <li class="strip__item">{icon('award')}<span><b>Нам довіряють</b><span>Понад 20 років успішної роботи</span></span></li>
    <li class="strip__item">{icon('layers')}<span><b>Великий асортимент</b><span>Меблі для будь-якої кімнати й стилю</span></span></li>
    <li class="strip__item">{icon('truck')}<span><b>Доставка і збирання</b><span>По Одесі, області та Україні</span></span></li>
    <li class="strip__item">{icon('wallet')}<span><b>Оплата частинами</b><span>Або безготівково на р/р ФОП</span></span></li>
  </ul></div>
</section>'''

    # categories editorial grid
    layout_map = [('mebli-dlja-vitalni', 'xl'), ('mebli-dlja-spalni', 'l'), ('divani', 's'), ('lizhka-ta-matraci', 's'),
                  ('shafi-ta-trjumo', 'm'), ('mebli-derevjani', 'm'), ('komodi', 'm'),
                  ('zhurnalni-skljani-stoli', 's'), ('stoli', 's'), ('prilizhkovi-tumbochki', 's'), ('krisla-stilci-pufy-banketky', 's')]
    used = set()
    tiles = []
    for i, (s, size) in enumerate(layout_map):
        if s not in cats:
            continue
        used.add(s)
        c = cats[s]
        lazy = '' if i < 2 else ' loading="lazy"'
        tiles.append(f'''<a class="cat cat--{size} reveal" style="--d:{(i % 4) * .06:.2f}s" href="{pg.u('catalog/' + s + '/')}">
  <img src="{img_src(pg, c['img'])}" alt="" width="900" height="600"{lazy} decoding="async">
  <div class="cat__body"><div><span class="cat__title">{E(c['name'])}</span><span class="cat__count">{models(len(c['products']))}</span></div><span class="cat__go">{icon('arrow-right')}</span></div>
</a>''')
    more = [s for s in TOP if s not in used]
    more_chips = ''.join(f'<a class="chip" href="{pg.u("catalog/" + s + "/")}">{E(cats[s]["name"])} <span class="chip__count">{len(cats[s]["products"])}</span></a>' for s in more)
    more_chips += ''.join(f'<a class="chip chip--gold" href="{pg.u(k + "/")}">{E(v["name"])} <span class="chip__count">{len(v["products"])}</span></a>' for k, v in SPECIALS.items())
    cats_sec = f'''<section class="section">
  <div class="container">
    {section_head('Каталог', 'Меблі для <em>кожної кімнати</em>', 'Від затишних маленьких спалень у багатоповерхівках до просторих віталень приватних будинків — оберіть розділ, щоб побачити всі моделі з цінами.', f'<a class="link-arrow" href="{pg.u("catalog/")}">Весь каталог{icon("arrow-right")}</a>')}
    <div class="cats">{''.join(tiles)}</div>
    <div class="cats-more"><span class="cats-more__label">Також у каталозі:</span>{more_chips}</div>
  </div>
</section>'''

    # offers with tabs
    def take(lst, n=12):
        return [pu for pu in lst if products[pu]['thumb']][:n]
    tabs_def = [('akcii', 'Акції', take(SPECIALS['akcii']['products'])), ('hity-prodazhu', 'Хіти продажу', take(SPECIALS['hity-prodazhu']['products'])),
                ('novynky', 'Новинки', take(SPECIALS['novynky']['products']))]
    tab_btns = ''.join(f'<button class="tab" role="tab" type="button" id="tab-{k}" aria-controls="panel-{k}" aria-selected="{"true" if i == 0 else "false"}" data-tab="{k}">{l}</button>' for i, (k, l, _) in enumerate(tabs_def))
    panels = ''.join(f'''<div role="tabpanel" id="panel-{k}" aria-labelledby="tab-{k}" data-panel="{k}"{'' if i == 0 else ' hidden'}>
  {rail(pg, lst, 'rail-' + k)}
  <div class="flex-gap mt-l" style="justify-content:space-between">
    {rail_nav('rail-' + k)}
    <a class="link-arrow" href="{pg.u(k + '/')}">Усі {l.lower()} · {len(SPECIALS[k]['products'])}{icon('arrow-right')}</a>
  </div>
</div>''' for i, (k, l, lst) in enumerate(tabs_def))
    offers = f'''<section class="section section--dark" id="offers">
  <div class="container">
    {section_head('Спецпропозиції', 'Вигідні ціни <em>цього сезону</em>', 'Акційні моделі, хіти продажу та новинки. Кількість акційних товарів обмежена — бронюйте у менеджера.', f'<div class="tabs" role="tablist" aria-label="Спецпропозиції">{tab_btns}</div>')}
    {panels}
  </div>
</section>'''

    about = f'''<section class="section on-light">
  <div class="container split">
    <div class="framed reveal">
      <img src="{pg.a('img/site/about.webp')}" alt="Спальня з меблями салону «Гостиний двір»" width="621" height="471" loading="lazy">
      <div class="framed__note"><b>20+ років</b><span>облаштовуємо оселі одеситів стильними та якісними меблями</span></div>
    </div>
    <div class="reveal" style="--d:.1s">
      <span class="eyebrow">Про нас</span>
      <h2 class="h2 mt-s">«Гостиний двір» — меблі для <em>всієї родини</em></h2>
      <div class="prose mt-m">
        <p>Ми — мережа спеціалізованих магазинів меблів. Пропонуємо м'які та корпусні меблі, спальні гарнітури, дитячі кімнати, меблі з натурального дерева й ортопедичні матраци.</p>
        <p>За роки роботи ми обрали для вас товари <strong>тільки кращих вітчизняних виробників</strong> з оптимальним поєднанням «ціна — якість». Також у нас є вишукані дизайнерські меблі ручної роботи.</p>
      </div>
      <p class="mt-m" style="font-weight:700">На ваш вибір стилі:</p>
      <ul class="styles-list mt-s"><li>Класика</li><li>Модерн</li><li>Етно</li><li>Кантрі</li><li>Прованс</li></ul>
      <div class="flex-gap mt-l"><a class="btn btn--dark" href="{pg.u('about/')}">Більше про нас{icon('arrow-right')}</a><a class="link-arrow" href="{pg.u('video/')}">Відео з салону{icon('play')}</a></div>
    </div>
  </div>
  <div class="container mt-l">
    <div class="features" style="margin-top:56px">
      <div class="feature reveal"><span class="feature__num">01</span><h3 class="feature__title">Нам довіряють</h3><p>Більше 20 років успішного розвитку на меблевому ринку України.</p></div>
      <div class="feature reveal" style="--d:.08s"><span class="feature__num">02</span><h3 class="feature__title">Великий асортимент</h3><p>Величезний вибір комфортних і стильних меблів — {TOTAL} моделей від {N_BRANDS} виробників у каталозі.</p></div>
      <div class="feature reveal" style="--d:.16s"><span class="feature__num">03</span><h3 class="feature__title">Ідеальні ціни і якість</h3><p>Меблі виготовлені на сучасному обладнанні з якісних сертифікованих матеріалів, безпечних для здоров'я.</p></div>
    </div>
  </div>
</section>'''

    steps = f'''<section class="section section--deep">
  <div class="container">
    {section_head('Як ми працюємо', 'Від вибору <em>до збирання</em>', 'Беремо на себе всі турботи: допоможемо обрати, доставимо та якісно зберемо меблі.', f'<button class="btn btn--gold" type="button" data-lead="consult">Отримати консультацію</button>')}
    <ol class="steps">
      <li class="step reveal"><b>Обираєте меблі</b><p>У каталозі на сайті або в одному з двох наших салонів в Одесі.</p></li>
      <li class="step reveal" style="--d:.08s"><b>Консультація менеджера</b><p>Кваліфіковані менеджери допоможуть зробити правильний вибір і поєднати меблі з інтер'єром.</p></li>
      <li class="step reveal" style="--d:.16s"><b>Доставка</b><p>Адресна доставка по Одесі та області, попутним транспортом по Україні або самовивіз.</p></li>
      <li class="step reveal" style="--d:.24s"><b>Збирання</b><p>Надаємо послуги якісного збирання меблів. Оплата — безготівково або частинами.</p></li>
    </ol>
  </div>
</section>'''

    lead = f'''<section class="section" id="consult">
  <div class="container">
    <div class="lead-block reveal">
      {wreath_svg('lead-block__wreath')}
      <div class="lead-block__text">
        <span class="eyebrow">Безкоштовна консультація</span>
        <h2 class="h2">Не знаєте, що обрати? <em>Підберемо разом</em></h2>
        <p class="lead">Розкажіть, яку кімнату облаштовуєте — менеджер передзвонить, запропонує варіанти з каталогу та розрахує вартість з доставкою.</p>
        <ul class="lead-block__perks">
          <li>{icon('check')}Підбір за розмірами, стилем і бюджетом</li>
          <li>{icon('check')}Актуальна наявність і ціни на акційні моделі</li>
          <li>{icon('check')}Умови доставки, збирання та оплати частинами</li>
        </ul>
        <div class="lead-block__phones">{''.join(f'<a href="tel:{x["tel"]}">{x["label"]}</a>' for x in SITE['phones'])}</div>
      </div>
      {lead_form(pg, 'home-lead', 'Заявка на консультацію', 'Передзвонимо найближчим часом', kind='consult', btn='Отримати консультацію', rooms=True)}
    </div>
  </div>
</section>'''

    brand_tiles = ''.join(f'''<a class="brand" href="{pg.u('brands/' + b['slug'] + '/')}">{f'<img src="{img_src(pg, b["logo"])}" alt="{E(b["name"])}" width="120" height="56" loading="lazy">' if b['logo'] else ''}<b>{E(b['name'])}</b><small>{models(len(b['products']))}</small></a>'''
                          for b in sorted(brands.values(), key=lambda b: -len(b['products']))[:12])
    brands_sec = f'''<section class="section section--white">
  <div class="container">
    {section_head('Виробники', 'Тільки перевірені <em>українські фабрики</em>', 'Ми працюємо з виробниками, які використовують сучасне обладнання та сертифіковані матеріали.', f'<a class="link-arrow" href="{pg.u("brands/")}">Усі бренди · {N_BRANDS}{icon("arrow-right")}</a>')}
    <div class="brands reveal">{brand_tiles}</div>
  </div>
</section>'''

    showrooms = f'''<section class="section section--cream">
  <div class="container">
    {section_head('Салони', 'Приходьте <em>подивитися наживо</em>', 'Посидьте на дивані, оцініть матеріали та фурнітуру — менеджери салонів із задоволенням проконсультують вас.', f'<a class="link-arrow" href="{pg.u("contacts/")}">Усі контакти{icon("arrow-right")}</a>')}
    <div class="showrooms">{showroom_cards(pg)}</div>
    <div class="split mt-l" style="margin-top:72px">
      {video_block(pg)}
      <div>
        <span class="eyebrow">Відео</span>
        <h3 class="h2 mt-s">Меблевий салон <em>у ТЦ «Шостий елемент»</em></h3>
        <p class="lead mt-m">Подивіться, як виглядає наш салон, перш ніж завітати особисто. Чекаємо вас у наших салонах!</p>
        <div class="flex-gap mt-m"><a class="btn btn--dark" href="{SITE['salons'][0]['route']}" target="_blank" rel="noopener">{icon('route')}Прокласти маршрут</a></div>
      </div>
    </div>
  </div>
</section>'''

    review = f'''<section class="section">
  <div class="container">
    <figure class="review reveal">
      <span class="review__mark" aria-hidden="true">“</span>
      <div>
        <span class="eyebrow">Відгуки клієнтів</span>
        <blockquote class="mt-m">Замовляли меблі в магазині декілька разів. Дуже задоволені якістю і асортиментом! Дякую команді за допомогу у виборі!</blockquote>
        <figcaption>Андрій <span>· м. Одеса</span><button class="link-arrow" type="button" data-lead="review" style="margin-left:auto">Залишити відгук{icon('arrow-right')}</button></figcaption>
      </div>
    </figure>
  </div>
</section>'''

    body = hero + cats_sec + offers + about + steps + lead + brands_sec + showrooms + review
    ld = [LOCAL_BUSINESS, {'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'Гостиний двір', 'url': BASE_URL,
                           'potentialAction': {'@type': 'SearchAction', 'target': BASE_URL + 'search/?q={q}', 'query-input': 'required name=q'}}]
    write('index.html', layout(pg, 'Гостиний двір — меблевий салон в Одесі: вітальні, спальні, дивани, матраци',
                               'Меблі для всього будинку в Одесі: вітальні, спальні, дивани, шафи, меблі з дерева та ортопедичні матраци. Понад 20 років на ринку, 2 салони, доставка та збирання, оплата частинами. ☎ (067) 781-18-81',
                               body, active='home', ld=ld,
                               extra_head=f'<link rel="preload" as="image" href="{pg.a("img/site/hero.webp")}" fetchpriority="high">'))


def _wreath_inner():
    from content import _WREATH
    return _WREATH


def showroom_cards(pg):
    out = []
    for i, s in enumerate(SITE['salons']):
        out.append(f'''<article class="showroom reveal" style="--d:{i * .1:.1f}s">
  <div class="showroom__map" data-map="{E(s['map'])}">
    <div class="map-ph">{icon('pin', 'pin')}<button class="btn btn--dark btn--sm" type="button" data-map-load>Показати на карті</button></div>
  </div>
  <div class="showroom__body">
    <h3 class="showroom__title">{E(s['name'])}</h3>
    <p class="showroom__addr">{icon('pin')}<span>{E(s['addr'])}<br>{E(s['place'])}</span></p>
    <p class="showroom__addr">{icon('phone')}<span>{' · '.join(f'<a href="tel:{x["tel"]}">{x["label"]}</a>' for x in SITE['phones'])}</span></p>
    <div class="showroom__actions">
      <a class="btn btn--gold btn--sm" href="{E(s['route'])}" target="_blank" rel="noopener">{icon('route')}Прокласти маршрут</a>
      <button class="btn btn--outline btn--sm" type="button" data-lead="visit" data-salon="{E(s['name'])}">Записатися на візит</button>
    </div>
  </div>
</article>''')
    return ''.join(out)


def video_block(pg):
    return f'''<div class="video reveal" data-video="{SITE['youtube_id']}" role="button" tabindex="0" aria-label="Відтворити відео: меблевий салон у ТЦ «Шостий елемент»">
  <img src="{pg.a('img/c/top-mebli-derevjani.webp')}" alt="" width="900" height="600" loading="lazy">
  <span class="video__play">{icon('play')}</span>
  <span class="video__cap">Меблевий салон у ТЦ «Шостий елемент»</span>
</div>'''


# ================================================================ CATALOG ===
def page_catalog():
    pg = Page('catalog/index.html')
    groups = []
    for s in TOP:
        c = cats[s]
        subs = ''.join(f'<a href="{pg.u("catalog/" + ch + "/")}">{E(cats[ch]["name"])}</a>' for ch in c['children'])
        groups.append(f'''<article class="cgroup reveal">
  <a class="cgroup__img" href="{pg.u('catalog/' + s + '/')}" tabindex="-1" aria-hidden="true"><img src="{img_src(pg, c['img'])}" alt="" width="900" height="560" loading="lazy"></a>
  <div class="cgroup__body">
    <h2 class="cgroup__title"><a href="{pg.u('catalog/' + s + '/')}">{E(c['name'])}</a><small>{models(len(c['products']))}</small></h2>
    {f'<div class="cgroup__subs">{subs}</div>' if subs else ''}
  </div>
</article>''')
    specials = ''.join(f'<a class="chip{" chip--gold" if k == "akcii" else ""}" href="{pg.u(k + "/")}">{E(v["name"])} <span class="chip__count">{len(v["products"])}</span></a>' for k, v in SPECIALS.items())
    body = f'''<section class="page-head">
  <div class="container">
    {crumbs_html(pg, [('Головна', ''), ('Каталог товарів', 'catalog/')])}
    <div class="page-head__row">
      <div><h1 class="h1">Каталог <em>меблів</em></h1>
      <p class="lead">{TOTAL} моделей від {N_BRANDS} виробників: меблі для вітальні та спальні, дивани, ліжка й матраци, шафи, столи, комоди та освітлення.</p></div>
      <div class="flex-gap">{specials}</div>
    </div>
  </div>
</section>
<section class="section section--tight">
  <div class="container"><div class="catalog-groups">{''.join(groups)}</div>
  {cta_band(pg)}</div>
</section>'''
    write(pg.path, layout(pg, 'Каталог меблів — Гостиний двір, Одеса', f'Каталог меблів «Гостиний двір»: {TOTAL} моделей — вітальні, спальні, дивани, ліжка та матраци, шафи, столи, комоди. Ціни, фото, доставка по Одесі та Україні.', body, active='catalog'))


def cta_band(pg, title='Не знайшли потрібну модель?', text='У салонах та під замовлення доступно більше варіантів. Менеджер підбере меблі за вашими розмірами та бюджетом.'):
    return f'''<div class="lead-block cat-cta reveal">
  {wreath_svg('lead-block__wreath')}
  <div class="lead-block__text">
    <span class="eyebrow">Допомога у виборі</span>
    <h2 class="h2">{title}</h2>
    <p class="lead">{text}</p>
    <div class="lead-block__phones">{''.join(f'<a href="tel:{x["tel"]}">{x["label"]}</a>' for x in SITE['phones'])}</div>
  </div>
  {lead_form(pg, 'cta-' + str(abs(hash(pg.path)) % 10000), 'Підібрати меблі', 'Залиште номер — передзвонимо та запропонуємо варіанти', kind='consult', btn='Отримати підбірку', comment=True)}
</div>'''


def listing_page(pg, title, h1, lead, plist, crumbs, desc, active='catalog', sub_slugs=None, head_extra='', seo_text=''):
    # filters
    brand_counts = {}
    for pu in plist:
        b = products[pu].get('brand')
        if b:
            brand_counts[b] = brand_counts.get(b, 0) + 1
    subs_html = ''
    sub_map = {}
    if sub_slugs:
        chips = []
        for ch in sub_slugs:
            c = cats[ch]
            members = set(c['products'])
            for pu in members:
                sub_map.setdefault(pu, []).append(ch)
            chips.append(f'<a class="subcat" href="{pg.u("catalog/" + ch + "/")}"><img src="{img_src(pg, c["img"])}" alt="" width="40" height="40" loading="lazy">{E(c["name"])} <small>{len(c["products"])}</small></a>')
        subs_html = f'<div class="subcats" aria-label="Підкатегорії">{"".join(chips)}</div>'
    brand_opts = ''.join(f'<label class="check"><input type="checkbox" value="{E(b)}" data-filter-brand> {E(brands[b]["name"])}<small>{n}</small></label>'
                         for b, n in sorted(brand_counts.items(), key=lambda x: -x[1]))
    has_sale = any(products[pu].get('old_price') for pu in plist)
    toolbar = f'''<div class="toolbar" data-toolbar>
  <div class="toolbar__filters">
    {f'<div class="filter-drop" data-filter-drop><button class="chip" type="button" aria-expanded="false" data-filter-toggle>{icon("sliders")}Виробник <span class="chip__count" data-brand-count></span></button><div class="filter-drop__panel" hidden>{brand_opts}</div></div>' if len(brand_counts) > 1 else ''}
    {'<button class="chip" type="button" aria-pressed="false" data-filter-sale>Тільки акції</button>' if has_sale else ''}
    <button class="chip" type="button" aria-pressed="false" data-filter-price>З ціною</button>
    <button class="chip" type="button" data-filter-reset hidden>Скинути ×</button>
  </div>
  <div class="toolbar__right">
    <span class="toolbar__count" data-count>{models(len(plist))}</span>
    <label class="select"><span class="sr-only">Сортування</span>
      <select data-sort>
        <option value="default">За популярністю</option>
        <option value="asc">Спочатку дешевші</option>
        <option value="desc">Спочатку дорожчі</option>
        <option value="sale">Найбільші знижки</option>
      </select>{icon('chev-down')}</label>
  </div>
</div>'''
    PER = 24
    cards = ''.join(pcard(pg, pu, extra_attrs=f' data-order="{i}"', lazy=i >= 4, hidden=i >= PER) for i, pu in enumerate(plist))
    body = f'''<section class="page-head">
  <div class="container">
    {crumbs_html(pg, crumbs)}
    <div class="page-head__row"><div><h1 class="h1">{h1}</h1>{f'<p class="lead">{lead}</p>' if lead else ''}</div>{head_extra}</div>
    {subs_html}
  </div>
</section>
<section class="section section--tight" style="padding-top:0">
  <div class="container" data-listing data-per="{PER}">
    {toolbar}
    <div class="pgrid" data-grid>{cards}</div>
    <div class="empty" data-empty hidden><p class="h3">Нічого не знайдено</p><p>Спробуйте змінити фільтри або зверніться до менеджера — підберемо схожі моделі.</p><button class="btn btn--dark" type="button" data-filter-reset>Скинути фільтри</button></div>
    <div class="more-wrap" data-more-wrap{'' if len(plist) > PER else ' hidden'}>
      <button class="btn btn--outline btn--lg" type="button" data-more>Показати ще</button>
      <small data-more-info></small>
    </div>
    {seo_text}
    {cta_band(pg)}
  </div>
</section>'''
    ld = [{'@context': 'https://schema.org', '@type': 'ItemList', 'name': h1.replace('<em>', '').replace('</em>', ''),
           'numberOfItems': len(plist),
           'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': BASE_URL + p_url(products[pu])} for i, pu in enumerate(plist[:30])]}]
    write(pg.path, layout(pg, title, desc, body, active=active, ld=ld))


def page_categories():
    for s, c in cats.items():
        pg = Page(f'catalog/{s}/index.html')
        crumbs = [('Головна', ''), ('Каталог', 'catalog/')] + [(cats[x]['name'], f'catalog/{x}/') for x in cat_path(s)]
        n = len(c['products'])
        prices = [products[pu]['price'] for pu in c['products'] if products[pu].get('price')]
        price_from = f' від {price_fmt(min(prices))} грн' if prices else ''
        name = c['h1'] or c['name']
        lead = f'{models(n)}{price_from}. Доставка по Одесі, області та Україні, збирання, оплата частинами.'
        listing_page(pg, f'{name} — купити в Одесі{price_from} | Гостиний двір',
                     name, lead, c['products'], crumbs,
                     f'{name} в салоні «Гостиний двір», Одеса: {models(n)}{price_from}. Фото, ціни, наявність. Доставка, збирання, оплата частинами. ☎ (067) 781-18-81',
                     sub_slugs=c['children'] or None)


def page_specials():
    for k, sp in SPECIALS.items():
        pg = Page(f'{k}/index.html')
        others = ''.join(f'<a class="chip{" is-active" if kk == k else ""}" href="{pg.u(kk + "/")}">{E(v["name"])} <span class="chip__count">{len(v["products"])}</span></a>' for kk, v in SPECIALS.items())
        listing_page(pg, f'{sp["h1"]} — меблі в Одесі | Гостиний двір', sp['h1'], sp['lead'], sp['products'],
                     [('Головна', ''), ('Каталог', 'catalog/'), (sp['name'], k + '/')],
                     f'{sp["h1"]} у меблевому салоні «Гостиний двір»: {models(len(sp["products"]))}. Ціни, фото, доставка по Одесі та Україні.',
                     active='akcii' if k == 'akcii' else 'catalog', head_extra=f'<div class="flex-gap">{others}</div>')


# ================================================================ PRODUCT ===
def page_products():
    for pu in porder:
        p = products[pu]
        pg = Page(f'product/{p["slug"]}/index.html')
        crumbs = [('Головна', ''), ('Каталог', 'catalog/')]
        if p['cat']:
            crumbs += [(cats[x]['name'], f'catalog/{x}/') for x in cat_path(p['cat'])]
        crumbs.append((p['name'], p_url(p)))
        imgs = [f"p/{p['raw']}/{i}.webp" for i in range(p['n_img'])]
        if imgs:
            thumbs = ''.join(f'<button class="gallery__thumb" type="button" data-gallery-thumb="{i}" aria-label="Фото {i + 1}"{" aria-current=\"true\"" if i == 0 else ""}><img src="{img_src(pg, im)}" alt="" width="84" height="84" loading="lazy"></button>' for i, im in enumerate(imgs)) if len(imgs) > 1 else ''
            nav = (f'<button class="gallery__nav gallery__nav--prev" type="button" data-gallery-nav="-1" aria-label="Попереднє фото">{icon("arrow-left")}</button>'
                   f'<button class="gallery__nav gallery__nav--next" type="button" data-gallery-nav="1" aria-label="Наступне фото">{icon("arrow-right")}</button>') if len(imgs) > 1 else ''
            gallery = f'''<div class="gallery{' gallery--single' if len(imgs) == 1 else ''}" data-gallery='{json.dumps([img_src(pg, im) for im in imgs])}'>
  <div class="gallery__main" data-gallery-open role="button" tabindex="0" aria-label="Збільшити фото">
    <img src="{img_src(pg, imgs[0])}" alt="{E(p['name'])}" width="1000" height="1000" fetchpriority="high" data-gallery-main>
    <span class="gallery__zoom">{icon('zoom')}</span>
    {nav}
  </div>
  {f'<div class="gallery__thumbs">{thumbs}</div>' if thumbs else ''}
</div>'''
        else:
            gallery = '<div class="gallery gallery--single"><div class="gallery__main"></div></div>'
        cat = cats.get(p['cat'])
        meta = [f'<span>Код товару: <b>{E(p["code"])}</b></span>'] if p['code'] else []
        if p['maker']:
            if p.get('brand'):
                meta.append(f'<span>Виробник: <a href="{pg.u("brands/" + p["brand"] + "/")}"><b>{E(p["maker"])}</b></a></span>')
            else:
                meta.append(f'<span>Виробник: <b>{E(p["maker"])}</b></span>')
        stock = '<span class="stock">Є в наявності</span>' if p['in_stock'] else '<span class="stock stock--order">Наявність уточнюйте</span>'
        save = ''
        if p.get('old_price'):
            save = f'<span class="buybox__save">Економія {price_fmt(p["old_price"] - p["price"])} грн</span>'
        main_cta = 'Замовити' if p.get('price') else 'Дізнатися ціну'
        buybox = f'''<div class="buybox">
  <div class="buybox__price">{price_html(p)}{save}</div>
  <div class="buybox__ctas">
    <button class="btn btn--gold btn--lg" type="button" data-lead="order" data-product="{E(p['slug'])}">{main_cta}{icon('arrow-right')}</button>
    <button class="btn btn--outline btn--lg" type="button" data-fav="{E(p['slug'])}" aria-pressed="false" aria-label="Додати в обране">{icon('heart')}<span class="sr-only">В обране</span></button>
  </div>
  <form class="buybox__quick" data-form="quick" data-product="{E(p['slug'])}" novalidate>
    <p class="buybox__quick-title">Швидке замовлення<span>Залиште номер — менеджер передзвонить, уточнить колір, розміри та вартість доставки</span></p>
    <div class="inline-form"><label class="sr-only" for="q-phone">Телефон</label><input id="q-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" placeholder="067 123 45 67" required><button class="btn btn--dark" type="submit">Чекаю дзвінка</button></div>
    <span class="field__error" aria-live="polite"></span>
  </form>
</div>'''
        perks = f'''<div class="perks">
  <div class="perk">{icon('truck')}<div><b>Доставка</b><span>Адресна по Одесі та області, попутним транспортом по Україні, самовивіз із магазину/складу</span></div></div>
  <div class="perk">{icon('tools')}<div><b>Збирання</b><span>Надаємо послуги якісного збирання меблів</span></div></div>
  <div class="perk">{icon('wallet')}<div><b>Оплата</b><span>Безготівковий розрахунок на р/р ФОП або оплата частинами</span></div></div>
  <div class="perk">{icon('store')}<div><b>Подивитися наживо</b><span>У салонах на Овідіопольській дорозі, 7 та пл. Толбухіна, 135 · <a href="{pg.u('contacts/')}" style="text-decoration:underline">адреси</a></span></div></div>
</div>'''
        consult = f'''<div class="consult">
  <span class="consult__avatar">{icon('user')}</span>
  <div class="consult__text"><b>Консультація менеджера</b><small>Тетяна допоможе з вибором</small></div>
  <a class="tel" href="tel:{SITE['phones'][0]['tel']}">{SITE['phones'][0]['label']}</a>
</div>'''
        info = f'''<div class="pinfo">
  <div class="pinfo__head">
    <div class="pcard__badges" style="position:static;flex-direction:row">{badges(p)}</div>
    <h1>{E(p['name'])}</h1>
    <div class="pinfo__meta">{''.join(meta)}</div>
    {stock}
  </div>
  {buybox}
  {consult}
  {perks}
</div>'''
        # related
        rel = []
        if p['cat']:
            rel = [x for x in cats[p['cat']]['products'] if x != pu and products[x]['thumb']]
            if len(rel) < 8 and cats[p['cat']]['parent']:
                rel += [x for x in cats[top_of(p['cat'])]['products'] if x != pu and x not in rel and products[x]['thumb']]
        if not rel and p.get('brand'):
            rel = [x for x in brands[p['brand']]['products'] if x != pu and products[x]['thumb']]
        # rotate to show neighbours rather than always the first ones
        if rel and p['cat']:
            idx = cats[p['cat']]['products'].index(pu) if pu in cats[p['cat']]['products'] else 0
            k = idx % len(rel)
            rel = (rel[k:] + rel[:k])
        rel = rel[:12]
        related = ''
        if rel:
            related = f'''<section class="section section--cream section--tight">
  <div class="container">
    {section_head('', 'Схожі <em>моделі</em>', '', rail_nav('rail-rel') + (f'<a class="link-arrow" href="{pg.u("catalog/" + p["cat"] + "/")}">Усі: {E(cat["name"])}{icon("arrow-right")}</a>' if cat else (f'<a class="link-arrow" href="{pg.u("brands/" + p["brand"] + "/")}">Усі моделі {E(brands[p["brand"]]["name"])}{icon("arrow-right")}</a>' if p.get('brand') else '')))}
    {rail(pg, rel, 'rail-rel')}
  </div>
</section>'''
        recent = f'''<section class="section section--tight" data-recent hidden>
  <div class="container">{section_head('', 'Ви <em>переглядали</em>', '', rail_nav('rail-recent'))}<div class="rail" data-rail id="rail-recent"><div class="rail__track" data-recent-track></div></div></div>
</section>'''
        body = f'''<div class="container" style="padding-top:22px">{crumbs_html(pg, crumbs)}</div>
<div class="container"><div class="product" data-product-page="{E(p['slug'])}">{gallery}{info}</div></div>
{related}{recent}'''
        price_part = f'{price_fmt(p["price"])} грн' if p.get('price') else 'ціна за запитом'
        desc = f'{p["name"]} — {price_part}. {("Виробник: " + p["maker"] + ". ") if p["maker"] else ""}Купити в меблевому салоні «Гостиний двір», Одеса. Доставка, збирання, оплата частинами. ☎ (067) 781-18-81'
        ld_p = {'@context': 'https://schema.org', '@type': 'Product', 'name': p['name'],
                'image': [BASE_URL + 'assets/img/' + im for im in imgs[:4]], 'sku': p['code'],
                'category': cat['name'] if cat else None}
        if p['maker']:
            ld_p['brand'] = {'@type': 'Brand', 'name': p['maker']}
        if p.get('price'):
            ld_p['offers'] = {'@type': 'Offer', 'priceCurrency': 'UAH', 'price': p['price'], 'url': BASE_URL + p_url(p),
                              'availability': 'https://schema.org/InStock' if p['in_stock'] else 'https://schema.org/PreOrder',
                              'seller': {'@type': 'Organization', 'name': 'Гостиний двір'}}
        ld_p = {k: v for k, v in ld_p.items() if v}
        title = f'{p["name"]} — {"купити за " + price_fmt(p["price"]) + " грн" if p.get("price") else "купити"} в Одесі | Гостиний двір'
        write(pg.path, layout(pg, title, desc, body, active='catalog', ld=[ld_p], product=p['slug'],
                              og_image=('img/' + imgs[0]) if imgs else 'img/site/hero.webp'))


# ================================================================= BRANDS ===
def page_brands():
    pg = Page('brands/index.html')
    tiles = ''.join(f'''<a class="brand" href="{pg.u('brands/' + b['slug'] + '/')}">{f'<img src="{img_src(pg, b["logo"])}" alt="{E(b["name"])}" width="120" height="56" loading="lazy">' if b['logo'] else ''}<b>{E(b['name'])}</b><small>{models(len(b['products']))}</small></a>'''
                    for b in sorted(brands.values(), key=lambda b: -len(b['products'])))
    body = f'''<section class="page-head">
  <div class="container">
    {crumbs_html(pg, [('Головна', ''), ('Бренди', 'brands/')])}
    <h1 class="h1">Бренди та <em>виробники</em></h1>
    <p class="lead">За роки роботи ми обрали для вас товари тільки кращих вітчизняних виробників з оптимальним поєднанням «ціна — якість». Оберіть фабрику, щоб побачити всі її моделі.</p>
  </div>
</section>
<section class="section section--tight"><div class="container"><div class="brands">{tiles}</div>{cta_band(pg)}</div></section>'''
    write(pg.path, layout(pg, 'Бренди меблів — виробники | Гостиний двір, Одеса', f'Меблі {N_BRANDS} українських виробників у салоні «Гостиний двір»: Явір, ЕММ, HomeFort, Родзін, Мікс Меблі, Barva Mebel та інші.', body, active='brands'))
    for s, b in brands.items():
        pg = Page(f'brands/{s}/index.html')
        logo = f'<div class="brand" style="min-width:200px;border:1px solid var(--line);border-radius:8px"><img src="{img_src(pg, b["logo"])}" alt="{E(b["name"])}" width="160" height="70" style="filter:none;opacity:1;max-height:70px;max-width:160px"></div>' if b['logo'] else ''
        listing_page(pg, f'Меблі {b["name"]} — купити в Одесі | Гостиний двір', f'Меблі <em>{E(b["name"])}</em>',
                     f'{models(len(b["products"]))} виробника {E(b["name"])} у каталозі «Гостиного двору».', b['products'],
                     [('Головна', ''), ('Бренди', 'brands/'), (b['name'], f'brands/{s}/')],
                     f'Меблі {b["name"]} у салоні «Гостиний двір», Одеса: {models(len(b["products"]))}. Ціни, фото, доставка по Україні.',
                     active='brands', head_extra=logo)


# ============================================================ INFO PAGES ===
def simple_head(pg, crumbs, h1, lead, dark=False):
    return f'''<section class="page-head{' page-head--dark' if dark else ''}">
  <div class="container">
    {crumbs_html(pg, crumbs)}
    <h1 class="h1">{h1}</h1>
    {f'<p class="lead">{lead}</p>' if lead else ''}
  </div>
</section>'''


def page_about():
    pg = Page('about/index.html')
    body = simple_head(pg, [('Головна', ''), ('Про нас', 'about/')], 'Ми раді вітати вас у <em>«Гостиному дворі»</em>',
                       'Мережа спеціалізованих магазинів з продажу меблів для всієї родини. Уже понад 20 років ми облаштовуємо будинки й квартири наших покупців стильними та якісними меблями.') + f'''
<section class="section on-light">
  <div class="container split">
    <div class="framed reveal"><img src="{pg.a('img/site/about.webp')}" alt="Спальня з меблями салону «Гостиний двір»" width="621" height="471"><div class="framed__note"><b>20+ років</b><span>на меблевому ринку України</span></div></div>
    <div class="prose reveal">
      <p class="quote-box" style="margin-bottom:28px">Ми працюємо, щоб забезпечити вам комфортне задоволення!</p>
      <p>Ми пропонуємо нашим покупцям тільки найкраще: <strong>м'які корпусні меблі, спальні гарнітури, дитячі кімнати, кухні, меблі з натурального дерева й ортопедичні матраци.</strong></p>
      <p>За роки успішної роботи ми обрали для вас товари тільки кращих вітчизняних виробників з оптимальним поєднанням «ціна = якість».</p>
      <p>Усі меблі, які ми продаємо, виготовлені на сучасному імпортному обладнанні із застосуванням передових технологій. Ми використовуємо тільки якісні, сертифіковані матеріали, безпечні для здоров'я людини.</p>
    </div>
  </div>
</section>
<section class="section section--dark">
  <div class="container">
    {section_head('Чому обирають нас', 'Меблі, які <em>не розчарують</em>', 'Навіть найвибагливішого покупця.')}
    <div class="features">
      <div class="feature reveal"><span class="feature__num">01</span><h3 class="feature__title">Величезний асортимент</h3><p>Ви можете підібрати меблі, які підійдуть для будь-якої кімнати, та ідеально поєднати їх за стилем з інтер'єром — як для затишних маленьких спалень багатоповерхівок, так і для величезних віталень приватних будинків.</p></div>
      <div class="feature reveal" style="--d:.08s"><span class="feature__num">02</span><h3 class="feature__title">Стежимо за тенденціями</h3><p>Ми уважно стежимо за модою на меблевому ринку і враховуємо побажання покупців. У нас ви знайдете й вишукані дизайнерські меблі ручної роботи.</p></div>
      <div class="feature reveal" style="--d:.16s"><span class="feature__num">03</span><h3 class="feature__title">Допомога та сервіс</h3><p>Висококваліфіковані менеджери салонів проконсультують і допоможуть зробити правильний вибір. Також ми доставляємо та якісно збираємо меблі.</p></div>
    </div>
    <div class="mt-l"><p class="eyebrow">Стилі на ваш вибір</p><ul class="styles-list mt-m" style="--x:0">{''.join(f'<li style="background:transparent;border-color:var(--line-dark);color:var(--cream)">{s}</li>' for s in ['Класика', 'Модерн', 'Етно', 'Кантрі', 'Прованс', 'та інші'])}</ul></div>
  </div>
</section>
<section class="section section--tight"><div class="container">
  {section_head('Каталог', 'Що ми <em>пропонуємо</em>', '', f'<a class="link-arrow" href="{pg.u("catalog/")}">Весь каталог{icon("arrow-right")}</a>')}
  <div class="flex-gap">{''.join(f'<a class="chip" href="{pg.u("catalog/" + s + "/")}">{E(cats[s]["name"])} <span class="chip__count">{len(cats[s]["products"])}</span></a>' for s in TOP)}</div>
  {cta_band(pg, 'Чекаємо вас у наших салонах!', 'Або залиште заявку — менеджер передзвонить, проконсультує та допоможе з вибором.')}
</div></section>'''
    write(pg.path, layout(pg, 'Про нас — меблевий салон «Гостиний двір», Одеса', 'Гостиний двір — мережа спеціалізованих магазинів меблів для всієї родини в Одесі. Понад 20 років на ринку, меблі кращих вітчизняних виробників, доставка та збирання.', body, active='about', ld=[LOCAL_BUSINESS]))


def page_delivery():
    pg = Page('delivery/index.html')
    body = simple_head(pg, [('Головна', ''), ('Оплата і доставка', 'delivery/')], 'Оплата <em>і доставка</em>',
                       'Співпрацюємо з провідними логістичними компаніями та перевіреними приватними перевізниками, щоб забезпечити цілісність ваших меблів і мінімальну вартість транспортування.') + f'''
<section class="section section--tight">
  <div class="container">
    {section_head('Доставка', 'Способи <em>доставки</em>', 'За домовленістю продавця та покупця.')}
    <div class="info-grid">
      <div class="info-card reveal"><span class="info-card__icon">{icon('truck')}</span><h3>Адресна доставка</h3><p>По Одесі та Одеській області — до дверей вашої оселі.</p></div>
      <div class="info-card reveal" style="--d:.08s"><span class="info-card__icon">{icon('route')}</span><h3>По Україні</h3><p>Доставка попутним транспортом у будь-яке місто України.</p></div>
      <div class="info-card reveal" style="--d:.16s"><span class="info-card__icon">{icon('box')}</span><h3>Самовивіз</h3><p>Із магазину або складу — у зручний для вас час.</p></div>
    </div>
  </div>
</section>
<section class="section section--dark">
  <div class="container split">
    <div>
      <span class="eyebrow">Оплата</span>
      <h2 class="h2 mt-s">Способи <em>оплати</em></h2>
      <p class="lead mt-m">Ви обираєте самі, виходячи із запропонованих варіантів:</p>
      <ul class="ticks mt-m" style="font-size:18px">
        <li>{icon('check')}<span><b>Безготівковий розрахунок</b> на р/р ФОП</span></li>
        <li>{icon('check')}<span><b>Оплата частинами</b> — умови уточнюйте в менеджера</span></li>
      </ul>
    </div>
    <div>
      <span class="eyebrow">Збирання</span>
      <h2 class="h2 mt-s">Якісне <em>збирання меблів</em></h2>
      <p class="lead mt-m">Крім доставки, ми надаємо послуги якісного збирання меблів — вам не доведеться шукати майстрів окремо.</p>
      <div class="flex-gap mt-l"><button class="btn btn--gold btn--lg" type="button" data-lead="delivery">Розрахувати доставку{icon('arrow-right')}</button></div>
    </div>
  </div>
</section>
<section class="section section--tight"><div class="container">
  {section_head('Відгуки', 'Залиште <em>відгук</em> про нашу роботу', 'Ваша думка допомагає нам ставати кращими.', f'<button class="btn btn--dark btn--lg" type="button" data-lead="review">Написати відгук{icon("arrow-right")}</button>')}
  {cta_band(pg, 'Порахуємо вартість доставки', 'Назвіть модель та адресу — менеджер розрахує доставку і збирання та розповість про оплату частинами.')}
</div></section>'''
    write(pg.path, layout(pg, 'Оплата і доставка меблів — Одеса та Україна | Гостиний двір', 'Доставка меблів по Одесі та області, попутним транспортом по Україні, самовивіз. Оплата безготівкова або частинами. Збирання меблів.', body, active='delivery'))


def page_video():
    pg = Page('video/index.html')
    body = simple_head(pg, [('Головна', ''), ('Відео', 'video/')], 'Відео з <em>салону</em>', 'Меблевий салон у ТЦ «Шостий елемент» — подивіться, що вас чекає, перш ніж завітати особисто.') + f'''
<section class="section section--tight"><div class="container">
  <h2 class="h3" style="margin-bottom:24px">Меблевий салон у ТЦ «Шостий елемент»</h2>
  {video_block(pg)}
  <div class="showrooms mt-l" style="margin-top:56px">{showroom_cards(pg)}</div>
  {cta_band(pg, 'Сподобалось у салоні?', 'Запишіться на візит або попросіть менеджера надіслати підбірку моделей.')}
</div></section>'''
    write(pg.path, layout(pg, 'Відео — меблевий салон у ТЦ «Шостий елемент» | Гостиний двір', 'Відео меблевого салону «Гостиний двір» у ТЦ «Шостий елемент», Одеса, Овідіопольська дорога, 7.', body, active='video'))


def page_contacts():
    pg = Page('contacts/index.html')
    phones = ''.join(f'<a href="tel:{x["tel"]}">{x["label"]}<span>{x["who"]}</span></a>' for x in SITE['phones'])
    body = simple_head(pg, [('Головна', ''), ('Контакти', 'contacts/')], 'Контакти', 'Телефонуйте, пишіть або приходьте в наші салони в Одесі.') + f'''
<section class="section section--tight">
  <div class="container">
    <div class="split" style="align-items:start">
      <div>
        <span class="eyebrow">Телефони</span>
        <div class="contact-phones mt-m">{phones}</div>
        <div class="flex-gap mt-l">
          <button class="btn btn--gold btn--lg" type="button" data-lead="callback">Замовити дзвінок</button>
          <a class="btn btn--outline btn--lg" href="{SITE['instagram']}" target="_blank" rel="noopener">{icon('instagram')}Instagram</a>
          <a class="btn btn--outline btn--lg" href="{SITE['facebook']}" target="_blank" rel="noopener">{icon('facebook')}Facebook</a>
        </div>
      </div>
      {lead_form(pg, 'contact-form', 'Написати повідомлення', 'Відповімо телефоном найближчим часом', kind='message', btn='Надіслати', comment=True)}
    </div>
    <div class="showrooms" style="margin-top:72px">{showroom_cards(pg)}</div>
  </div>
</section>'''
    write(pg.path, layout(pg, 'Контакти — меблевий салон «Гостиний двір», Одеса', 'Меблеві салони «Гостиний двір» в Одесі: Овідіопольська дорога, 7 (ТЦ «Шостий елемент») та пл. Толбухіна, 135 (ТЦ «Мегадім»). ☎ (067) 781-18-81, (093) 531-92-37, (095) 763-06-66', body, active='contacts', ld=[LOCAL_BUSINESS]))


def page_favorites():
    pg = Page('favorites/index.html')
    body = simple_head(pg, [('Головна', ''), ('Обране', 'favorites/')], 'Обране', 'Збережені моделі. Надішліть підбірку менеджеру — він уточнить наявність, ціни та умови доставки.') + f'''
<section class="section section--tight"><div class="container">
  <div class="fav-layout">
    <div>
      <div class="fav-list" data-fav-list></div>
      <div class="empty" data-fav-empty hidden><p class="h3">Тут поки порожньо</p><p>Натискайте {icon('heart')} на картках товарів, щоб зберегти моделі, які сподобались.</p><a class="btn btn--dark" href="{pg.u('catalog/')}">Перейти до каталогу</a></div>
    </div>
    {lead_form(pg, 'fav-form', 'Надіслати підбірку менеджеру', 'Отримайте консультацію щодо обраних моделей', kind='favorites', btn='Надіслати підбірку', comment=True)}
  </div>
</div></section>'''
    write(pg.path, layout(pg, 'Обране | Гостиний двір', 'Збережені моделі меблів.', body, noindex=True))


def page_search():
    pg = Page('search/index.html')
    body = simple_head(pg, [('Головна', ''), ('Пошук', 'search/')], 'Пошук', '') + f'''
<section class="section section--tight" style="padding-top:28px"><div class="container">
  <form class="search-form" action="" method="get" role="search" data-search-page>
    <label class="search-form__field"><span class="sr-only">Пошук по каталогу</span>{icon('search')}<input type="search" name="q" placeholder="Назва, тип меблів або код товару" autocomplete="off"></label>
    <button class="btn btn--dark" type="submit">Знайти</button>
  </form>
  <p class="muted mt-m" data-search-summary></p>
  <div class="pgrid mt-m" data-search-grid></div>
  {cta_band(pg)}
</div></section>'''
    write(pg.path, layout(pg, 'Пошук по каталогу | Гостиний двір', 'Пошук меблів у каталозі «Гостиний двір».', body, noindex=True))


def page_404():
    pg = Page('404.html')
    # 404 can be served from any depth: use absolute-from-root links via <base> is unsafe; keep root-relative
    total = models(len(products))
    links = [(f'catalog/{s}/', cats[s]['name']) for s in TOP[:5]]
    links += [('akcii/', 'Акції'), ('hity-prodazhu/', 'Хіти продажу'), ('contacts/', 'Контакти салонів')]
    chips = '\n      '.join(f'<a class="chip{" chip--gold" if h == "akcii/" else ""}" href="{pg.u(h)}">{E(t)}</a>' for h, t in links)
    ph = SITE['phones'][0]
    body = f'''<style>
.gd404{{position:relative;overflow:hidden;background:radial-gradient(55% 60% at 80% 35%,var(--gold-100) 0%,transparent 70%),var(--paper)}}
.gd404__grid{{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);gap:clamp(32px,5vw,80px);align-items:center;padding-block:clamp(48px,7vw,104px)}}
.gd404 .h1{{margin:18px 0 22px}}
.gd404 .h1 em{{color:var(--gold-ink)}}
.gd404__cta{{display:flex;flex-wrap:wrap;gap:12px;margin-top:30px}}
.gd404__search{{margin-top:30px;max-width:560px}}
.gd404__search input{{height:52px;font-size:16px}}
.gd404__label{{font-size:12px;font-weight:700;letter-spacing:.18em;text-transform:uppercase;color:var(--muted);margin:30px 0 12px}}
.gd404__chips{{display:flex;flex-wrap:wrap;gap:8px}}
.gd404__phone{{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;margin-top:26px;color:var(--ink-2);font-size:15px}}
.gd404__phone svg{{width:18px;height:18px;color:var(--gold-ink)}}
.gd404__phone a{{font-weight:800;font-size:17px;color:var(--ink);white-space:nowrap}}
.gd404__phone a:hover{{color:var(--gold-ink)}}
.gd404__art{{position:relative;width:100%;max-width:500px;justify-self:center}}
.gd404__art svg{{display:block;width:100%;height:auto}}
.gd404-frame{{transform-origin:260px 96px;animation:gd404Swing 5s ease-in-out infinite}}
.gd404-glow{{transform-box:fill-box;transform-origin:center;animation:gd404Glow 4s ease-in-out infinite}}
.gd404-drawer{{animation:gd404Drawer 6s var(--ease) infinite}}
.gd404-dust circle{{animation:gd404Dust 6s ease-out infinite;opacity:0}}
.gd404-dust circle:nth-child(2){{animation-delay:.5s}}
.gd404-dust circle:nth-child(3){{animation-delay:1s}}
@keyframes gd404Swing{{0%,100%{{transform:rotate(-2.5deg)}}50%{{transform:rotate(2deg)}}}}
@keyframes gd404Glow{{0%,100%{{opacity:.75;transform:scale(1)}}50%{{opacity:1;transform:scale(1.06)}}}}
@keyframes gd404Drawer{{0%,8%{{transform:translateY(-12px)}}22%,78%{{transform:translateY(0)}}92%,100%{{transform:translateY(-12px)}}}}
@keyframes gd404Dust{{0%,20%{{opacity:0;transform:translateY(0)}}35%{{opacity:.9}}70%,100%{{opacity:0;transform:translateY(-46px)}}}}
@media (max-width:960px){{
  .gd404__grid{{grid-template-columns:1fr;padding-top:32px}}
  .gd404__art{{order:-1;max-width:360px}}
}}
@media (max-width:560px){{
  .gd404__art{{max-width:280px}}
  .gd404__cta .btn{{flex:1 1 100%}}
  .gd404__search{{flex-wrap:wrap}}
  .gd404__search .btn{{flex:1 1 100%}}
}}
@media (prefers-reduced-motion:reduce){{
  .gd404 *{{animation:none!important}}
}}
</style>
<section class="gd404" aria-labelledby="gd404-title"><div class="container gd404__grid">
  <div class="gd404__text">
    <span class="eyebrow">Помилка 404</span>
    <h1 class="h1" id="gd404-title">Цю сторінку <em>ще не обставили</em></h1>
    <p class="lead">Ми зазирнули в кожну шухляду, але за цією адресою порожньо: можливо, модель уже продана або посилання застаріло. Зате в каталозі {total} для кожної кімнати — підберемо не гірше.</p>
    <div class="gd404__cta"><a class="btn btn--gold btn--lg" href="{pg.u('catalog/')}">До каталогу{icon('arrow-right', 'i-arrow')}</a><a class="btn btn--outline btn--lg" href="{pg.u('')}">На головну</a></div>
    <form class="search-form gd404__search" action="{pg.u('search/')}" method="get" role="search">
      <label class="search-form__field"><span class="sr-only">Пошук по каталогу</span>{icon('search')}<input type="search" name="q" placeholder="Назва, тип меблів або код товару" autocomplete="off"></label>
      <button class="btn btn--dark" type="submit">Знайти</button>
    </form>
    <p class="gd404__label">Популярні розділи</p>
    <nav class="gd404__chips" aria-label="Популярні розділи">
      {chips}
    </nav>
    <p class="gd404__phone">{icon('phone')}Підберемо меблі телефоном: <a href="tel:{ph['tel']}">{ph['label']}</a></p>
  </div>
  <div class="gd404__art" aria-hidden="true">
    <svg viewBox="0 0 520 580" focusable="false">
      <defs>
        <clipPath id="gd404Arch"><path d="M40 560V240A220 220 0 0 1 480 240V560Z"/></clipPath>
        <linearGradient id="gd404Gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e8d6b3"/><stop offset=".45" stop-color="#cca05b"/><stop offset="1" stop-color="#8a6327"/></linearGradient>
        <linearGradient id="gd404Wood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a4334"/><stop offset="1" stop-color="#3b2a20"/></linearGradient>
        <radialGradient id="gd404Light"><stop offset="0" stop-color="#f4d9a0" stop-opacity=".9"/><stop offset=".5" stop-color="#e8c27f" stop-opacity=".35"/><stop offset="1" stop-color="#e8c27f" stop-opacity="0"/></radialGradient>
      </defs>
      <path d="M28 572V240A232 232 0 0 1 492 240V572" fill="none" stroke="#cca05b" stroke-opacity=".55" stroke-width="1.2"/>
      <g clip-path="url(#gd404Arch)">
        <rect width="520" height="580" fill="#efe5d6"/>
        <!-- wainscoting -->
        <path d="M40 388H480" stroke="#e2d6c5" stroke-width="3"/>
        <g fill="none" stroke="#e2d6c5" stroke-width="1.5"><rect x="58" y="402" width="120" height="66" rx="2"/><rect x="200" y="402" width="120" height="66" rx="2"/><rect x="342" y="402" width="120" height="66" rx="2"/></g>
        <!-- floor -->
        <rect y="484" width="520" height="96" fill="#dcc7aa"/>
        <path d="M40 484H480" stroke="#c9b08e" stroke-width="2"/>
        <g stroke="#cdb594" stroke-width="1.2"><path d="M20 520H500M0 552H520"/><path d="M90 484l-14 36M190 484l-10 36M290 484l-6 36M390 484l-2 36M140 520l-16 32M250 520l-10 32M360 520l-4 32M460 520l2 32"/></g>
        <!-- lamp glow -->
        <circle class="gd404-glow" cx="438" cy="282" r="92" fill="url(#gd404Light)"/>
        <!-- rug -->
        <ellipse cx="260" cy="528" rx="190" ry="26" fill="#cca05b" fill-opacity=".28"/>
        <ellipse cx="260" cy="528" rx="172" ry="19" fill="none" stroke="#cca05b" stroke-opacity=".6" stroke-dasharray="3 5"/>
      </g>
      <!-- floor lamp -->
      <g>
        <path d="M438 300V494" stroke="#3b2a20" stroke-width="4"/>
        <ellipse cx="438" cy="496" rx="26" ry="6" fill="#3b2a20"/>
        <path d="M410 300h56l-12-44h-32Z" fill="#f4eadb" stroke="#cca05b" stroke-width="2" stroke-linejoin="round"/>
        <path d="M414 292h48" stroke="#cca05b" stroke-width="1.5" opacity=".6"/>
      </g>
      <!-- picture frame (swings) -->
      <g class="gd404-frame">
        <circle cx="260" cy="96" r="4" fill="#8a6327"/>
        <path d="M260 96L200 122M260 96L320 122" stroke="#8a6327" stroke-width="1.5" fill="none"/>
        <rect x="176" y="120" width="168" height="124" rx="6" fill="url(#gd404Gold)"/>
        <rect x="184" y="128" width="152" height="108" rx="3" fill="none" stroke="#f4eadb" stroke-opacity=".7"/>
        <rect x="192" y="136" width="136" height="92" fill="#2c1d15"/>
        <g fill="#cca05b"><circle cx="176" cy="120" r="7"/><circle cx="344" cy="120" r="7"/><circle cx="176" cy="244" r="7"/><circle cx="344" cy="244" r="7"/></g>
        <text x="260" y="202" text-anchor="middle" font-family="Cormorant,'Cormorant Garamond',Georgia,serif" font-style="italic" font-weight="500" font-size="64" fill="#cca05b">404</text>
      </g>
      <!-- commode -->
      <g>
        <path d="M134 446c-2 16-8 28-14 38h10c6-8 12-20 16-38ZM386 446c2 16 8 28 14 38h-10c-6-8-12-20-16-38Z" fill="#3b2a20"/>
        <rect x="124" y="334" width="272" height="114" rx="4" fill="url(#gd404Wood)"/>
        <path d="M136 446c40 10 208 10 248 0" fill="none" stroke="#2c1d15" stroke-width="3"/>
        <rect x="112" y="322" width="296" height="14" rx="4" fill="#5a4334"/>
        <path d="M116 336h288" stroke="#2c1d15" stroke-width="2"/>
        <!-- top drawer -->
        <rect x="136" y="344" width="248" height="28" rx="2" fill="#4d3a2e" stroke="#2c1d15"/>
        <g fill="#cca05b"><circle cx="210" cy="358" r="4"/><circle cx="310" cy="358" r="4"/></g>
        <!-- empty middle drawer: opening + pulled-out front -->
        <rect x="136" y="378" width="248" height="28" rx="2" fill="#160e0a"/>
        <g class="gd404-drawer">
          <path d="M140 380h240l10 14H130Z" fill="#2c1d15"/>
          <path d="M136 394h248v2H136Z" fill="#1f140e"/>
          <g class="gd404-dust" fill="#e8d6b3"><circle cx="220" cy="388" r="2"/><circle cx="262" cy="386" r="1.6"/><circle cx="300" cy="389" r="2.2"/></g>
          <rect x="126" y="394" width="268" height="30" rx="2" fill="#5a4334" stroke="#2c1d15"/>
          <g fill="#cca05b"><circle cx="206" cy="409" r="4.5"/><circle cx="314" cy="409" r="4.5"/></g>
        </g>
        <!-- bottom drawer -->
        <rect x="136" y="426" width="248" height="16" rx="2" fill="#4d3a2e" stroke="#2c1d15"/>
      </g>
      <!-- vase with laurel branch (logo motif) -->
      <g transform="translate(-12 0)">
        <path d="M156 322c-8-10-8-26 2-34h20c10 8 10 24 2 34Z" fill="#f4eadb" stroke="#cca05b" stroke-width="1.5"/>
        <path d="M166 290c-4-22 2-44 18-60M170 290c10-18 24-28 40-32" fill="none" stroke="#7a6a3b" stroke-width="1.6"/>
        <g fill="#9a8a55"><ellipse cx="172" cy="262" rx="4" ry="9" transform="rotate(-25 172 262)"/><ellipse cx="180" cy="246" rx="4" ry="9" transform="rotate(30 180 246)"/><ellipse cx="170" cy="276" rx="4" ry="8" transform="rotate(35 170 276)"/><ellipse cx="188" cy="236" rx="3.5" ry="8" transform="rotate(-20 188 236)"/><ellipse cx="192" cy="268" rx="4" ry="8" transform="rotate(70 192 268)"/><ellipse cx="204" cy="260" rx="3.5" ry="7.5" transform="rotate(40 204 260)"/></g>
      </g>
      <!-- books -->
      <g><rect x="318" y="306" width="62" height="8" rx="1" fill="#9d6a58"/><rect x="322" y="298" width="54" height="8" rx="1" fill="#cca05b"/><rect x="326" y="314" width="58" height="8" rx="1" fill="#4d3a2e"/></g>
    </svg>
  </div>
</div></section>'''
    write('404.html', layout(pg, 'Сторінку не знайдено | Гостиний двір', 'Сторінку не знайдено.', body, noindex=True))


# ============================================================ LEGACY URLS ===
def legacy_redirects():
    """Static stubs at the old CMS addresses so existing links / search results keep working."""
    m = {'about.html': 'about/', 'catalog.html': 'catalog/', 'brand.html': 'brands/', 'pay.html': 'delivery/',
         'people.html': 'video/', 'contact.html': 'contacts/', 'search.html': 'search/'}
    for k, v in SPECIALS.items():
        m[v['old'].lstrip('/')] = k + '/'
    for s, c in cats.items():
        m[c['old'].lstrip('/')] = f'catalog/{s}/'
    for s, b in brands.items():
        m[urllib.parse.unquote(b['old']).lstrip('/')] = f'brands/{s}/'
    for p in products.values():
        if p['url_old'] != '/product/.html':
            m[urllib.parse.unquote(p['url_old']).lstrip('/')] = p_url(p)
    n = 0
    for old, new in m.items():
        if not old.endswith('.html') or old.count('/') > 1:
            continue
        depth = old.count('/')
        rel = '../' * depth + new
        write(old, f'<!DOCTYPE html><html lang="uk"><head><meta charset="utf-8"><title>Переадресація…</title>'
                   f'<link rel="canonical" href="{BASE_URL}{new}"><meta name="robots" content="noindex">'
                   f'<meta http-equiv="refresh" content="0; url={rel}"><script>location.replace("{rel}"+location.search+location.hash)</script>'
                   f'</head><body><a href="{rel}">Перейти</a></body></html>')
        n += 1
    return n


# ================================================================ ASSETS ===
def assets_and_seo(pages):
    out_assets = os.path.join(OUT, 'assets')
    for sub in os.listdir(STATIC):  # css, js, fonts (images live directly in assets/img)
        dst = os.path.join(out_assets, sub)
        if os.path.exists(dst):
            shutil.rmtree(dst)
        shutil.copytree(os.path.join(STATIC, sub), dst)
    # rename product image dirs whose slug differs from raw scraped slug
    pdir = os.path.join(out_assets, 'img', 'p')
    # favicon
    from content import favicon_svg
    with open(os.path.join(out_assets, 'img', 'site', 'favicon.svg'), 'w') as f:
        f.write(favicon_svg())
    # search index
    idx = []
    for pu in porder:
        p = products[pu]
        idx.append({'s': p['slug'], 'n': p['name'], 'c': p['code'] or '', 'm': p['maker'] or '',
                    'k': cats[p['cat']]['name'] if p['cat'] else '', 'p': p.get('price') or 0, 'o': p.get('old_price') or 0,
                    't': ('p/' + p['raw'] + '/t.webp') if p['thumb'] else '', 'f': ''.join(sorted(x[0] for x in p['flags']))})
    with open(os.path.join(out_assets, 'search.json'), 'w', encoding='utf-8') as f:
        json.dump(idx, f, ensure_ascii=False, separators=(',', ':'))
    # sitemap + robots
    urls = [x.replace('index.html', '') for x in pages if x.endswith('index.html') and not x.startswith(('favorites', 'search'))]
    today = date.today().isoformat()
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        pr = '1.0' if u == '' else ('0.8' if u.startswith(('catalog', 'akcii')) else '0.6')
        sm.append(f'<url><loc>{BASE_URL}{u}</loc><lastmod>{today}</lastmod><priority>{pr}</priority></url>')
    sm.append('</urlset>')
    with open(os.path.join(OUT, 'sitemap.xml'), 'w') as f:
        f.write('\n'.join(sm))
    with open(os.path.join(OUT, 'robots.txt'), 'w') as f:
        f.write(f'User-agent: *\nAllow: /\nDisallow: /search/\nDisallow: /favorites/\nDisallow: /_src/\n\nSitemap: {BASE_URL}sitemap.xml\n')
    with open(os.path.join(OUT, '.nojekyll'), 'w') as f:
        f.write('')


GENERATED = ['index.html', '404.html', 'catalog', 'product', 'brands', 'brand', 'special', 'akcii', 'hity-prodazhu',
             'novynky', 'about', 'delivery', 'video', 'contacts', 'favorites', 'search', 'sitemap.xml', 'robots.txt',
             'about.html', 'catalog.html', 'brand.html', 'pay.html', 'people.html', 'contact.html', 'search.html']


def build_all():
    for x in GENERATED:
        full = os.path.join(OUT, x)
        if os.path.isdir(full):
            shutil.rmtree(full)
        elif os.path.exists(full):
            os.remove(full)
    page_home(); page_catalog(); page_categories(); page_specials(); page_products(); page_brands()
    page_about(); page_delivery(); page_video(); page_contacts(); page_favorites(); page_search(); page_404()
    pages = list(written)
    n = legacy_redirects()
    assets_and_seo(pages)
    print(f'pages: {len(pages)}, legacy redirects: {n}, products: {len(products)}, categories: {len(cats)}, brands: {len(brands)}')
