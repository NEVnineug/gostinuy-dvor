# «Гостиний двір» — новий сайт меблевого салону

Статичний сайт (HTML + CSS + JS без залежностей), згенерований з повного знімка каталогу
оригінального сайту gostinuy-dvor.com: **611 товарів, 71 категорія, 18 брендів, ~3 000 фото (WebP)**.

## Структура

```
index.html, catalog/, product/, brands/, akcii/, hity-prodazhu/, novynky/,
about/, delivery/, video/, contacts/, favorites/, search/, 404.html   ← згенеровані сторінки
assets/                       ← CSS, JS, шрифти, зображення, search.json
sitemap.xml, robots.txt
*.html у корені, catalog/*.html, product/*.html, brand/, special/
                              ← переадресації зі старих адрес CMS (збереження SEO та посилань)
_src/                         ← вихідний код генератора
  build.py      дані, компоненти, шаблон сторінки
  pages.py      шаблони сторінок
  content.py    контакти, адреси салонів, іконки, логотип-вінок
  data/source.json  знімок каталогу з оригінального сайту
  static/       css/site.css, js/site.js, js/config.js, fonts/
assets/img/                   ← усі зображення (джерело, не перегенеровується)
```

## Збірка

```bash
python3 _src/build.py
```

Скрипт перегенеровує всі сторінки в корені репозиторію. Потрібен лише Python 3.8+.
Локальний перегляд: `python3 -m http.server` у корені → http://localhost:8000

## ⚠️ Перед запуском: підключіть прийом заявок

Усі форми (дзвінок, консультація, замовлення товару, швидке замовлення, підбірка з «Обраного»,
відгук, повідомлення, запис на візит) надсилають заявку на одну адресу з
`_src/static/js/config.js` → `leadEndpoint`. Поки її не вказано, заявки **не доходять до менеджерів**
(зберігаються лише в браузері відвідувача).

Кожна заявка містить: тип, ім'я, телефон у форматі +380…, коментар, товар (назва, код, ціна, посилання),
список товарів з «Обраного», сторінку, UTM-мітки (Instagram тощо) та час.

### Варіант: Google Таблиця + Telegram (безкоштовно)

1. Створіть Google Таблицю → Розширення → Apps Script, вставте:

```js
const TG_TOKEN = 'ТОКЕН_БОТА';      // від @BotFather
const TG_CHAT  = 'ID_ЧАТУ';          // чат менеджерів
function doPost(e) {
  const p = e.parameter;
  SpreadsheetApp.getActiveSheet().appendRow([new Date(), p.type_label, p.name, p.phone, p.product || p.products || '', p.comment || '', p.interest || '', p.utm || '', p.page]);
  const text = `🛋 ${p.type_label}\n👤 ${p.name || '—'}\n📞 ${p.phone}\n${p.product ? '📦 ' + p.product + '\n' : ''}${p.products ? '❤️ ' + p.products + '\n' : ''}${p.comment ? '💬 ' + p.comment + '\n' : ''}${p.interest ? '🔎 ' + p.interest + '\n' : ''}🔗 ${p.page}`;
  UrlFetchApp.fetch(`https://api.telegram.org/bot${TG_TOKEN}/sendMessage`, { method: 'post', payload: { chat_id: TG_CHAT, text } });
  return ContentService.createTextOutput('ok');
}
```

2. Розгорнути → Нове розгортання → «Веб-застосунок», доступ: «Усі». Скопіюйте URL.
3. У `_src/static/js/config.js` вкажіть `leadEndpoint: 'URL'`, `leadFormat: 'form'` і запустіть збірку.

Підійде також Formspree, Make/Zapier/n8n webhook або CRM (`leadFormat: 'json'` для JSON).
Аналітика: якщо на сайт додано GA4 / Meta Pixel / GTM, кожна заявка автоматично
відправляє подію `generate_lead` / `Lead` / `lead`.

## Що змінювати

- Телефони, адреси салонів, соцмережі, відео — `_src/content.py`
- Тексти сторінок — `_src/pages.py`
- Кольори, шрифти, компоненти — `_src/static/css/site.css` (токени на початку файлу)
- Домен для canonical/sitemap — `BASE_URL` у `_src/build.py`
