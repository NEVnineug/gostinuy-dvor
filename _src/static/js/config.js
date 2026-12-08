/*
 * Налаштування сайту «Гостиний двір».
 *
 * leadEndpoint — адреса, на яку надсилаються ВСІ заявки з сайту (дзвінок, консультація,
 * замовлення товару, підбірка з обраного, відгук, повідомлення).
 * Підійде будь-який сервіс, що приймає POST-запит: Google Apps Script (запис у Google Таблицю
 * + сповіщення в Telegram), Formspree, Make/Zapier/n8n webhook, ваша CRM (KeyCRM, Bitrix24 тощо).
 * Інструкція — у файлі README.md.
 *
 * Поки адресу не вказано, заявки зберігаються лише в браузері відвідувача
 * і в консолі з'являється попередження. ОБОВ'ЯЗКОВО заповніть перед запуском сайту.
 */
window.GD_CONFIG = {
  leadEndpoint: '',
  // 'json' — тіло запиту application/json; 'form' — application/x-www-form-urlencoded
  // (для Google Apps Script зручніше 'form').
  leadFormat: 'form'
};
