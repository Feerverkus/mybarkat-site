#!/usr/bin/env python3
"""Builds the static site for mybarkat.com into ./dist (plain HTML/CSS/JS)."""
import html, json, os, shutil, datetime
INDEXNOW_KEY = 'ad0cf35f8c7328393849ce46432aa91f'  # public by design (IndexNow ownership file), not a secret
# Yandex Webmaster ownership file: published byte for byte as Yandex issued it (public by design, not a secret)
YANDEX_VERIFY = ('yandex_2443149483afd016.html', b'<html>\n    <head>\n        <meta http-equiv="Content-Type" content="text/html; charset=UTF-8">\n    </head>\n    <body>Verification: 2443149483afd016</body>\n</html>')

SITE = 'https://mybarkat.com'
BOT = 'https://t.me/barkat_app_bot'   # Telegram bot; pages add ?start=<uae|russia>_<lang>
MGR = 'https://t.me/barkat_help'
MAIL = 'hello@mybarkat.com'
CH = 'https://t.me/barkat_app'
APP_URL = 'https://t.me/barkat_help'   # TODO: web app (PWA) address from Arseniy
APK_URL = 'https://t.me/barkat_help'   # TODO: APK download address from Arseniy
OUT = 'dist'
TODAY = datetime.date.today().isoformat()
VER = datetime.datetime.now().strftime('%Y%m%d%H%M')  # cache-buster for css/js
e = html.escape

TG = 'M21.5 4.2 2.9 11.4c-1.3.5-1.3 1.2-.2 1.5l4.8 1.5 1.8 5.6c.2.6.4.8.9.8.4 0 .6-.2.9-.5l2.3-2.2 4.7 3.5c.9.5 1.5.2 1.7-.8l3.1-14.6c.3-1.3-.5-1.9-1.4-1.4Z'
CHAT = '<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/></svg>'
TGI = f'<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d="{TG}"/></svg>'
def icon(d, stroke='#9A5B00', size=20):
    return f'<svg aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{stroke}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="{d}"/></svg>'
P = dict(bank='M3 10h18M5 10v8M9 10v8M15 10v8M19 10v8M2 20h20M12 3l9 5H3z', user='M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4 21a8 8 0 0 1 16 0',
         clock='M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 7v5l3 2', zero='M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM9 12h6',
         lock='M6 10h12v10H6zM8 10V7a4 4 0 0 1 8 0v3', card='M3 6h18v12H3zM3 10h18M4 4l16 16', shield='M12 3l8 3v6c0 4.5-3.4 8.2-8 9-4.6-.8-8-4.5-8-9V6zM9 12l2 2 4-4',
         phone='M7 2h10v20H7zM12 7v7M9 11l3 3 3-3', down='M12 3v12M7 10l5 5 5-5M5 21h14')
MANDALA = open('src/mandala.svg').read()
LOGO = '''<svg class="coin" role="img" aria-label="Barkat" width="36" height="36" viewBox="0 0 100 100"><defs><radialGradient id="cg" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#FFF1C4"/><stop offset=".45" stop-color="#F2C14E"/><stop offset="1" stop-color="#B07A12"/></radialGradient><clipPath id="cc"><circle cx="50" cy="50" r="46"/></clipPath></defs><circle cx="50" cy="50" r="46" fill="url(#cg)" stroke="#9A6A0E" stroke-width="3"/><circle cx="50" cy="50" r="37" fill="none" stroke="#FFF1C4" stroke-opacity=".7" stroke-width="2.5"/><text x="50" y="68" text-anchor="middle" font-size="50" font-weight="800" font-family="Inter,Arial,sans-serif" fill="#0B2A22">b</text><g clip-path="url(#cc)"><rect class="sh" x="35" y="-10" width="18" height="120" fill="#fff" opacity=".35" transform="rotate(20 50 50)"/></g></svg>'''

# ---------------- copy ----------------
EN = dict(
  lang='en', home='/', send='Send money home', mgr='Write to a manager', call='Call a manager', sticky=('Send money', 'Manager'),
  you_send='You send', gets='Your family gets about', rate='Rate', fee='Transfer fee', arrives='Arrives to', upi='UPI or any bank',
  how='How it works', topup='Top up', safety='Safety', app='Get the app', questions='Questions', rate_today='Rate today',
  never='What Barkat will never ask you',
  safe=[('lock', '<b>No passwords or SMS codes.</b> Not by phone, not in chat, never.'), ('card', '<b>No transfers to personal cards.</b> Money moves only inside the app.'), ('shield', '<b>Only official contacts:</b> @barkat_app, @barkat_app_bot and @barkat_help in Telegram, and hello@mybarkat.com.')],
  app_h='Barkat on your phone in one tap',
  apps=[('Telegram', 'Open the Barkat bot in Telegram: rate of the day, calculator and a transfer request in one minute.', 'Open the bot', BOT),
        ('From the browser', 'Add Barkat to your home screen. Android: tap Install. iPhone: tap Share, then Add to Home Screen.', 'Install the app', APP_URL),
        ('Android', 'Download the Barkat app for Android from our website. It is not in Google Play: get it only here.', 'Download APK', APK_URL)],
  chan=('News and the rate of the day in our Telegram channel', 'Join @barkat_app'),
  final=('Your family gets more.', 'Every transfer.'), final_hi='हर ट्रांसफर में बरकत',
  foot='Money home to India from Russia and the UAE.', f_ru='Russia to India', f_ae='UAE to India', f_rub='RUB to INR rate', f_aed='AED to INR rate', support='Telegram support', terms='Terms', privacy='Privacy',
  approx='Approximate, at the rate of the day.', hi_line='घर पैसे भेजें, बिना फ़ीस',
)
RU = dict(EN, lang='ru', home='/ru/russia-to-india', send='Отправить деньги домой', mgr='Написать менеджеру', call='Вызвать менеджера', sticky=('Отправить', 'Менеджер'),
  you_send='Вы отправляете', gets='Семья получит примерно', rate='Курс', fee='Комиссия за перевод', arrives='Куда приходят', upi='UPI или любой банк',
  how='Как это работает', topup='Пополнение', safety='Безопасность', app='Приложение', questions='Вопросы', rate_today='Курс сегодня',
  never='Чего Barkat никогда не попросит',
  safe=[('lock', '<b>Никаких паролей и кодов из SMS.</b> Ни по телефону, ни в чате, никогда.'), ('card', '<b>Никаких переводов на личные карты.</b> Деньги идут только внутри приложения.'), ('shield', '<b>Только официальные контакты:</b> @barkat_app, @barkat_app_bot и @barkat_help в Telegram и почта hello@mybarkat.com.')],
  app_h='Barkat в телефоне в одно касание',
  apps=[('Telegram', 'Откройте бота Barkat в Telegram: курс дня, калькулятор и заявка на перевод за минуту.', 'Открыть бота', BOT),
        ('С браузера', 'Добавьте Barkat на главный экран. Android: нажмите «Установить». iPhone: «Поделиться», затем «На экран Домой».', 'Установить приложение', APP_URL),
        ('Android', 'Скачайте приложение Barkat для Android с нашего сайта. Его нет в Google Play: качайте только здесь.', 'Скачать APK', APK_URL)],
  chan=('Новости и курс дня в нашем Telegram-канале', 'Подписаться на @barkat_app'),
  final=('Семья получает больше.', 'С каждым переводом.'),
  foot='Переводы домой в Индию из России и ОАЭ.', f_ru='Из России в Индию', f_ae='Из ОАЭ в Индию', f_rub='Курс рубля к рупии', f_aed='Курс дирхама к рупии', support='Поддержка в Telegram', terms='Условия', privacy='Конфиденциальность',
  approx='Примерно, по курсу дня.',
)

COUNTRY = {
 ('ru', 'en'): dict(
   path='/russia-to-india', title='Send money from Russia to India, no fee | Barkat',
   desc='Send rubles to India at the Central Bank of Russia rate with no transfer fee. Pay by QR in your bank app, in cash or with USDT. Money to UPI or any bank.',
   badge='From any city in Russia', h1=('Send money from Russia to India. ', 'No transfer fee.'),
   lead='Pay in rubles at the Central Bank of Russia rate. Your family gets rupees on UPI or any Indian bank.',
   cur='RUB', amt=10000, quick=[5000, 10000, 30000, 60000], line='ru-line',
   trust=[('bank', 'UPI or any bank', 'SBI, HDFC, ICICI and others'), ('user', 'Manager comes to you', 'Moscow and Moscow Region'), ('zero', '₹0 transfer fee', 'Central Bank of Russia rate')],
   how_h='Three steps from Russia to your family',
   steps=[('Register in 3 minutes', 'Indian passport, Russian visa and a selfie. In the app.'), ('Top up your balance', 'Pay by QR code in your bank app, hand cash to a manager, or send your own USDT.'), ('Send home', 'Choose UPI or a bank account. Track the transfer until it arrives.')],
   topup_h='Three ways to top up your balance', topup=[('RUB', 'Cash with a manager', 'A Barkat manager comes to your home, hostel or work, counts the rubles with you and confirms by QR.'),
     ('RUB · QR', 'QR code in your bank app', 'Barkat shows a QR code. Scan it in your Russian bank app and pay in rubles through SBP. From 10,000 ₽, from any city in Russia.'),
     ('USDT TRC-20', 'Your own USDT', 'Already have USDT? Send it to your Barkat balance and transfer to India in rupees.')],
   rate_h='RUB to INR today', big='ru-big', rate_note='Central Bank of Russia rate. No markup, no transfer fee.', rows=[5000, 10000, 30000, 60000], rate_link=('/rub-to-inr', 'RUB to INR rate and converter'),
   hi=('Not in Moscow?', 'Send from any city in Russia: pay by QR code in your bank app or top up with your own USDT. A manager collects cash only in Moscow and Moscow Region.', 'Write to a manager', MGR),
   faq=[('Can I send money from Russia to India?', 'Yes. You pay in rubles and your family gets rupees on UPI or any Indian bank account. Pay by QR code in your bank app from any city, top up with your own USDT, or hand cash to a Barkat manager in Moscow and Moscow Region.'),
        ('What are Russia to India money transfer charges?', 'There is no transfer fee. You get the Central Bank of Russia rate of the day, and you see the exact amount in rupees before you send.'),
        ('How long does a transfer take?', 'Usually about 45 minutes after your balance is topped up. You can track the transfer in the app.'),
        ('What documents do I need?', 'Your Indian passport, your Russian visa and a selfie. Registration takes about 3 minutes.'),
        ('Is it safe?', 'Every manager is checked, cash is confirmed by QR in the app, and you get a receipt for every transfer. We never ask for passwords or SMS codes.')]),
 ('ru', 'ru'): dict(
   path='/ru/russia-to-india', title='Перевод денег в Индию из России без комиссии | Barkat',
   desc='Как перевести деньги в Индию из России частному лицу: по курсу ЦБ, без комиссии, на UPI или любой банк. Оплата по QR в банке, наличными или USDT.',
   badge='Из любого города России', h1=('Как перевести деньги в Индию из России. ', 'Без комиссии.'),
   lead='Платите рублями по курсу ЦБ РФ. Семья получает рупии на UPI или в любой банк Индии.',
   cur='RUB', amt=10000, quick=[5000, 10000, 30000, 60000], line='ru-line',
   trust=[('bank', 'UPI или любой банк', 'SBI, HDFC, ICICI и другие'), ('user', 'Менеджер приедет к вам', 'Москва и Московская область'), ('zero', '₹0 комиссия', 'Курс ЦБ РФ')],
   how_h='Перевод в Индию частному лицу: 3 шага',
   steps=[('Регистрация за 3 минуты', 'Индийский паспорт, российская виза и селфи. В приложении.'), ('Пополните баланс', 'Оплатите по QR-коду в приложении банка, отдайте наличные менеджеру или отправьте свои USDT.'), ('Отправьте домой', 'Выберите UPI или банковский счёт. Следите за переводом до зачисления.')],
   topup_h='Три способа пополнить баланс', topup=[('RUB', 'Наличные через менеджера', 'Менеджер Barkat приедет домой, в общежитие или на работу, пересчитает рубли при вас и подтвердит по QR.'),
     ('RUB · QR', 'По QR-коду в приложении банка', 'Barkat показывает QR-код. Отсканируйте его в приложении своего банка и оплатите рублями через СБП. От 10 000 ₽, из любого города России.'),
     ('USDT TRC-20', 'Свой USDT', 'Уже есть USDT? Пополните баланс Barkat и переводите в Индию в рупиях.')],
   rate_h='Курс рубля к рупии на сегодня', big='ru-big', rate_note='Курс ЦБ РФ. Без наценки и без комиссии.', rows=[5000, 10000, 30000, 60000], rate_link=('/ru/rub-to-inr', 'Курс рубля к рупии и калькулятор'),
   hi=('Вы не в Москве?', 'Отправляйте из любого города России: оплатите по QR-коду в приложении банка или пополните баланс своими USDT. Наличные менеджер принимает только в Москве и Московской области.', 'Написать менеджеру', MGR),
   faq=[('Можно ли перевести деньги в Индию из России?', 'Да. Вы платите рублями, семья получает рупии на UPI или любой банковский счёт в Индии. Из любого города можно оплатить по QR-коду в приложении банка или пополнить баланс своими USDT. Наличные менеджер Barkat принимает в Москве и Московской области.'),
        ('Какая комиссия за перевод в Индию?', 'Комиссии за перевод нет. Курс ЦБ РФ на день перевода, точную сумму в рупиях вы видите до отправки.'),
        ('Сколько идёт перевод?', 'Обычно около 45 минут после пополнения баланса. Перевод можно отслеживать в приложении.'),
        ('Какие нужны документы?', 'Индийский паспорт, российская виза и селфи. Регистрация занимает около 3 минут.'),
        ('Можно ли перевести деньги на карту в Индию?', 'Да, на любой банковский счёт в Индии или на UPI. Нужны номер счёта и IFSC банка или UPI ID получателя.')]),
 ('ae', 'en'): dict(
   path='/uae-to-india', title='Send money from UAE to India without charges | Barkat',
   desc='Transfer money from Dubai to India with no fee and 5% more rupees than the market rate. To UPI or any Indian bank, usually in about 45 minutes.',
   badge='For Indians in the UAE', h1=('How to send money from Dubai to India ', 'without charges.'),
   lead='No transfer fee, and your family gets 5% more rupees than the market rate. On UPI or any Indian bank, usually in about 45 minutes.',
   cur='AED', amt=1000, quick=[500, 1000, 2000, 5000], line='ae-line',
   trust=[('bank', 'UPI or any bank', 'SBI, HDFC, ICICI and others'), ('clock', 'About 45 minutes', 'No more than 1.5 hours'), ('zero', '₹0 transfer fee', '+5% to the market rate')],
   how_h='Free money transfer to India from UAE: 3 steps',
   steps=[('Register in 3 minutes', 'Email, Emirates ID and a selfie. In the app.'), ('Top up your balance', 'Cash with a manager, or exchange dirhams to rupees in the app via USDT.'), ('Send home', 'Choose UPI or a bank account. Your family gets 5% more rupees.')],
   topup_h='Three ways to top up your balance', topup=[('AED', 'Cash with a manager', 'A Barkat manager comes to your camp, warehouse or home, counts the dirhams with you and confirms by QR.'),
     ('AED · USDT · ₹', 'Exchange dirhams to rupees in the app', 'Buy USDT with dirhams right in Barkat, then send it home as rupees. No exchange house queue, no taxi.'),
     ('USDT TRC-20', 'Your own USDT', 'Already have USDT? Send it to your Barkat balance and transfer to India in rupees.')],
   rate_h='AED to INR today', big='ae-big', rate_note='Market rate +5% with Barkat. No transfer fee.', rows=[500, 1000, 2000, 5000], rate_link=('/aed-to-inr', 'AED to INR rate and converter'),
   hi=None,
   faq=[('How to transfer money from Dubai to India without charges?', 'With Barkat there is no transfer fee. Your family also gets 5% more rupees than the market rate, on UPI or any Indian bank.'),
        ('What is the best app to send money to India from UAE?', 'Pick an app with no transfer fee and a rate above the market. Barkat gives +5% to the market rate, works in the browser and on Android.'),
        ('Is there tax on sending money from Dubai to India?', 'Barkat charges no transfer fee. Tax rules in India depend on your situation, so check with a tax adviser for your case.'),
        ('How long does a transfer take?', 'Usually about 45 minutes, and no more than 1.5 hours.'),
        ('How do I top up my balance?', 'Three ways: hand cash in AED to a Barkat manager, buy USDT in the app, or send your own USDT.')]),
}

RATEPAGES = {
 '/rub-to-inr': dict(c='ru', L=EN, title='RUB to INR today: rubles to rupees converter | Barkat', desc='Russian ruble to Indian rupee rate today (Central Bank of Russia) and a converter. Send rubles to India with no transfer fee.',
   h1='Rubles to rupees today', big='ru-big', note='Central Bank of Russia rate, updated every day.', rows=[1000, 5000, 10000, 30000, 60000, 100000], cur='RUB', amt=10000, quick=[5000, 10000, 30000, 60000], line='ru-line',
   cta=('/russia-to-india', 'Send money from Russia to India'), faq=[('What is the RUB to INR rate today?', 'Barkat uses the official Central Bank of Russia rate for the day. It is shown at the top of this page and updates automatically.'), ('How many rupees will my family get for 10,000 rubles?', 'Type the amount in the converter above. With Barkat there is no transfer fee, so your family gets the full amount at the CBR rate.')]),
 '/ru/rub-to-inr': dict(c='ru', L=RU, title='Курс рубля к рупии (Индия) на сегодня | Barkat', desc='Курс индийской рупии к рублю на сегодня по ЦБ РФ и калькулятор. Перевод в Индию без комиссии.',
   h1='Курс рубля к индийской рупии на сегодня', big='ru-big', note='Курс ЦБ РФ, обновляется каждый день.', rows=[1000, 5000, 10000, 30000, 60000, 100000], cur='RUB', amt=10000, quick=[5000, 10000, 30000, 60000], line='ru-line',
   cta=('/ru/russia-to-india', 'Перевести деньги в Индию'), faq=[('Какой курс рубля к индийской рупии сегодня?', 'Barkat использует официальный курс ЦБ РФ на день перевода. Он показан вверху страницы и обновляется автоматически.'), ('Сколько рупий получит семья за 10 000 рублей?', 'Введите сумму в калькулятор выше. Комиссии за перевод нет, семья получает всю сумму по курсу ЦБ.')]),
 '/aed-to-inr': dict(c='ae', L=EN, title='AED to INR today: dirham to rupee rate | Barkat', desc='UAE dirham to Indian rupee rate today and a converter. With Barkat your family gets 5% more rupees than the market rate, with no fee.',
   h1='AED to INR rate today', big='ae-big', note='Market rate +5% with Barkat. Updated every day.', rows=[100, 500, 1000, 2000, 5000, 10000], cur='AED', amt=1000, quick=[500, 1000, 2000, 5000], line='ae-line',
   cta=('/uae-to-india', 'Send money from UAE to India'), faq=[('What is the AED to INR rate today?', 'The market rate is shown at the top of this page and updates automatically. With Barkat you get 5% more than the market rate.'), ('How many rupees for 1,000 dirhams?', 'Type the amount in the converter above to see how many rupees your family gets with Barkat, with no transfer fee.')]),
}

import lang_data
_X, _C = lang_data.make(EN, BOT, MGR, APP_URL, APK_URL)
COUNTRY.update(_C)
# UAE page in Russian (text from the approved RU mockup)
COUNTRY[('ae', 'ru')] = dict(path='/ru/uae-to-india',
  title='Перевод денег из ОАЭ в Индию без комиссии | Barkat',
  desc='Как перевести деньги из Дубая в Индию без комиссии и на 5% больше рупий, чем по рыночному курсу. На UPI или любой банк Индии, обычно за 45 минут.',
  badge='Для индийцев в ОАЭ', h1=('Как перевести деньги из ОАЭ в Индию. ', 'Без комиссии.'),
  lead='Без комиссии за перевод, и семья получает на 5% больше рупий, чем по рыночному курсу. На UPI или в любой банк Индии, обычно примерно за 45 минут.',
  cur='AED', amt=1000, quick=[500, 1000, 2000, 5000], line='ae-line',
  trust=[('bank', 'UPI или любой банк', 'SBI, HDFC, ICICI и другие'), ('clock', 'Около 45 минут', 'Не дольше 1,5 часа'), ('zero', '₹0 комиссия', '+5% к рыночному курсу')],
  how_h='Перевод из ОАЭ в Индию без комиссии: 3 шага',
  steps=[('Регистрация за 3 минуты', 'Email, Emirates ID и селфи. В приложении.'), ('Пополните баланс', 'Наличные через менеджера или обмен дирхамов на рупии в приложении через USDT.'), ('Отправьте домой', 'Выберите UPI или банковский счёт. Семья получает на 5% больше рупий.')],
  topup_h='Три способа пополнить баланс',
  topup=[('AED', 'Наличные через менеджера', 'Менеджер Barkat приедет в лагерь, на склад или домой, пересчитает дирхамы при вас и подтвердит по QR.'), ('AED · USDT · ₹', 'Обмен дирхамов на рупии в приложении', 'Купите USDT за дирхамы прямо в Barkat и отправьте домой в рупиях. Без очереди в обменнике и без такси.'), ('USDT TRC-20', 'Свой USDT', 'Уже есть USDT? Пополните баланс Barkat и переводите в Индию в рупиях.')],
  rate_h='Курс дирхама к рупии на сегодня', big='ae-big', rate_note='Рыночный курс +5% с Barkat. Без комиссии.', rows=[500, 1000, 2000, 5000],
  rate_link=('/aed-to-inr', 'Курс AED к INR и калькулятор'),
  hi=None,
  faq=[('Как перевести деньги из Дубая в Индию без комиссии?', 'С Barkat комиссии за перевод нет. Семья ещё и получает на 5% больше рупий, чем по рыночному курсу, на UPI или в любой банк Индии.'),
       ('Какое приложение лучше для перевода денег из ОАЭ в Индию?', 'Выбирайте приложение без комиссии и с курсом выше рыночного. Barkat даёт +5% к рыночному курсу и работает в браузере и на Android.'),
       ('Есть ли налог на перевод денег из Дубая в Индию?', 'Barkat не берёт комиссию за перевод. Налоговые правила в Индии зависят от вашей ситуации, уточните у налогового консультанта.'),
       ('Сколько идёт перевод?', 'Обычно около 45 минут и не дольше 1,5 часа.'),
       ('Как пополнить баланс?', 'Три способа: отдать наличные дирхамы менеджеру Barkat, купить USDT в приложении или отправить свой USDT.')])
LANGS = {'en': EN, 'ru': RU, **_X}
for k, nm in (('en', ('Russia', 'UAE')), ('ru', ('Россия', 'ОАЭ')), ('hi', ('रूस', 'UAE')), ('ml', ('റഷ്യ', 'UAE')), ('ur', ('روس', 'UAE'))):
    LANGS[k]['c_ru'], LANGS[k]['c_ae'] = nm
LNAME = [('en', 'English'), ('hi', 'हिन्दी'), ('ml', 'മലയാളം'), ('ur', 'اردو'), ('ru', 'Русский')]
GROUP_RU = {'en': '/russia-to-india', 'ru': '/ru/russia-to-india', 'hi': '/hi/russia-to-india', 'ml': '/ml/russia-to-india', 'ur': '/ur/russia-to-india'}
GROUP_AE = {'en': '/uae-to-india', 'hi': '/hi/uae-to-india', 'ml': '/ml/uae-to-india', 'ur': '/ur/uae-to-india', 'ru': '/ru/uae-to-india'}
SWITCH = {'/': {'en': '/', 'ru': '/ru/russia-to-india', 'hi': '/hi/uae-to-india', 'ml': '/ml/uae-to-india', 'ur': '/ur/uae-to-india'},
          '/rub-to-inr': {'en': '/rub-to-inr', 'ru': '/ru/rub-to-inr', 'hi': '/hi/russia-to-india', 'ml': '/ml/russia-to-india', 'ur': '/ur/russia-to-india'},
          '/ru/rub-to-inr': {'en': '/rub-to-inr', 'ru': '/ru/rub-to-inr', 'hi': '/hi/russia-to-india', 'ml': '/ml/russia-to-india', 'ur': '/ur/russia-to-india'},
          '/aed-to-inr': {'en': '/aed-to-inr', 'hi': '/hi/uae-to-india', 'ml': '/ml/uae-to-india', 'ur': '/ur/uae-to-india', 'ru': '/ru/uae-to-india'}}
for g in (GROUP_RU, GROUP_AE):
    for p in g.values(): SWITCH[p] = g
SWITCH['/#ru'] = {'en': '/', 'ru': '/ru/russia-to-india', 'hi': '/hi/russia-to-india', 'ml': '/ml/russia-to-india', 'ur': '/ur/russia-to-india'}
SWITCH['/'] = {'en': '/', 'hi': '/hi/uae-to-india', 'ml': '/ml/uae-to-india', 'ur': '/ur/uae-to-india', 'ru': '/ru/uae-to-india'}

# ---------------- html parts ----------------
def head(L, title, desc, path, alts=None, noindex=False, og='og-default.png', ld=None):
    alt = ''.join(f'<link rel="alternate" hreflang="{h}" href="{SITE}{p}">' for h, p in (alts or []))
    ldj = ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    return f'''<!doctype html><html lang="{L["lang"]}" dir="{L.get('dir','ltr')}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{SITE}{path}">{alt}
{'<meta name="robots" content="noindex">' if noindex else ''}<meta name="theme-color" content="#0B2A22"><link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/assets/icon-180.png"><link rel="manifest" href="/manifest.webmanifest">
<meta property="og:type" content="website"><meta property="og:site_name" content="Barkat"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{SITE}{path}"><meta property="og:image" content="{SITE}/assets/{og}"><meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="/assets/fonts/inter-latin-800.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/assets/style.css?v={VER}">{ldj}</head><body>'''

def nav(L, country=None, path='/'):
    lg = L['lang']; seg = ''
    if country:
        seg = f'<div class="seg" role="navigation" aria-label="Country"><a href="{GROUP_RU.get(lg, GROUP_RU["en"])}"{' aria-current="page"' if country=='ru' else ''}>{L['c_ru']}</a><a href="{GROUP_AE.get(lg, GROUP_AE["en"])}"{' aria-current="page"' if country=='ae' else ''}>{L['c_ae']}</a></div>'
    sw = SWITCH.get(path, {'en': '/'})
    cur = dict(LNAME)[lg]
    items = ''.join(f'<a href="{sw[k]}" hreflang="{k}" lang="{k}"{' aria-current="true"' if k==lg else ''}>{n}</a>' for k, n in LNAME if k in sw)
    ls = f'<details class="langsel"><summary aria-label="Language"><svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/></svg>{cur}</summary><div class="langmenu">{items}</div></details>'
    return f'<nav class="top"><a class="brand" href="/">{LOGO}<span>Barkat</span></a>{ls}{seg}</nav>'

def calc(L, c, cur, amt, quick, line):
    q = ''.join(f'<button type="button" class="num" data-q="{v}">{v:,}</button>' for v in quick)
    extra = '<i class="num" data-extra></i>' if c == 'ae' else ''
    return f'''<form class="calc" data-c="{c}" aria-label="{e(L['you_send'])}"><label for="amt-{c}">{L['you_send']}</label>
<div class="amt"><input id="amt-{c}" class="num" inputmode="numeric" value="{amt}" autocomplete="off"><span>{cur}</span></div><div class="quick">{q}</div>
<div class="gets"><small>{L['gets']}</small><b class="num" data-out>₹</b>{extra}</div>
<div class="kv"><div><span>{L['rate']}</span><span class="num" data-r="{line}"></span></div><div><span>{L['fee']}</span><span>₹0</span></div><div><span>{L['arrives']}</span><span>{L['upi']}</span></div></div>
<a class="btn btn-g num" href="{BOT}" data-send>{L['send']}</a><p class="note" data-r="note" data-c="{c}"></p></form>'''

def btns(L, light=False):
    if light:
        return f'<div class="row" style="margin-top:18px"><a class="btn btn-d" href="{MGR}">{CHAT}{L["mgr"]}</a></div>'
    return f'<div class="row"><a class="btn btn-g" href="{BOT}">{TGI}{L["send"]}</a><a class="btn btn-o" href="{MGR}">{CHAT}{L["mgr"]}</a></div>'

def faq_html(items):
    return ''.join(f'<details{" open" if i==0 else ""}><summary>{e(q)}</summary><p>{e(a)}</p></details>' for i, (q, a) in enumerate(items))

def faq_ld(items):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}

ORG = {"@context": "https://schema.org", "@type": "Organization", "name": "Barkat", "url": SITE, "logo": f"{SITE}/assets/icon-512.png", "sameAs": [CH], "contactPoint": [{"@type": "ContactPoint", "contactType": "customer support", "url": MGR, "email": MAIL}]}

ARCH = '<svg class="arch" viewBox="0 0 200 200" aria-hidden="true" fill="none" stroke="#B06A00" stroke-width="2"><path d="M30 200V110Q30 40 100 20Q170 40 170 110V200"/><path d="M55 200V118Q55 62 100 46Q145 62 145 118V200"/><circle cx="100" cy="12" r="5"/></svg>'

def common_tail(L, hi=None):
    items = ''.join(f'<div class="si"><span class="ic">{icon(P[k], "#0B5D45", 22)}</span><span>{t}</span></div>' for k, t in L['safe'])
    safebox = f'<div class="safebox"><h3>{L["never"]}</h3><div class="sl">{items}</div></div>'
    if hi:
        geo = f'<div class="geo">{ARCH}<h3>{hi[0]}</h3><p>{hi[1]}</p><a class="btn btn-d" href="{hi[3]}">{hi[2]}</a></div>'
        safe_sec = f'<section class="wrap"><div class="eyebrow">{L["safety"]}</div><div class="pair">{geo}{safebox}</div></section>'
    else:
        safe_sec = f'<section class="wrap"><div class="eyebrow">{L["safety"]}</div>{safebox}</section>'

    ico = [f'<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="#F2C14E"><path d="{TG}"/></svg>', icon(P['phone'], size=22), icon(P['down'], size=22)]
    apps = ''
    for i, (t, p, b, href) in enumerate(L['apps']):
        dark = i == 0
        apps += f'<div class="card{" dark" if dark else ""}" style="display:flex;flex-direction:column;align-items:flex-start"><span class="ico">{ico[i]}</span><h3>{t}</h3><p style="flex:1">{p}</p><a class="btn {"btn-g" if dark else "btn-d"}" style="margin-top:16px" href="{href}">{b}</a></div>'
    return safe_sec + f'''
<section class="wrap" id="install"><div class="eyebrow">{L['app']}</div><h2>{L['app_h']}</h2><div class="grid">{apps}</div>
<a class="chan" href="{CH}"><span style="display:flex;align-items:center;gap:12px"><svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="#0B5D45"><path d="{TG}"/></svg>{L['chan'][0]}</span><b>{L['chan'][1]}</b></a></section>'''

def final_and_foot(L):
    return f'''<div class="wrap fin"><div class="final"><div class="mandala-f" aria-hidden="true">{MANDALA}</div><h2>{L['final'][0]}<br><span>{L['final'][1]}</span></h2><p class="dev" lang="hi" style="margin:12px 0 0;font-size:17px;color:var(--sub)">{L['final_hi']}</p>
<div class="row"><a class="btn btn-g" href="{BOT}">{L['send']}</a><a class="btn btn-o" href="{MGR}">{CHAT}{L['mgr']}</a></div></div></div>
<footer><div class="wrap"><div style="max-width:420px"><b>Barkat</b><p style="margin:6px 0 0">{L['foot']}</p></div>
<div class="row foot-links"><a href="{GROUP_RU[L['lang']]}">{L['f_ru']}</a><a href="{GROUP_AE[L['lang']]}">{L['f_ae']}</a><a href="{'/ru/rub-to-inr' if L['lang'] == 'ru' else '/rub-to-inr'}">{L['f_rub']}</a><a href="/aed-to-inr">{L['f_aed']}</a><a href="/ru/russia-to-india" lang="ru">Русский</a><a href="/hi/russia-to-india" lang="hi">हिन्दी</a><a href="/ml/uae-to-india" lang="ml">മലയാളം</a><a href="/ur/uae-to-india" lang="ur">اردو</a><a href="{MGR}">{L['support']}</a><a href="mailto:{MAIL}" dir="ltr">{MAIL}</a><a href="/terms">{L['terms']}</a><a href="/privacy">{L['privacy']}</a><span>© 2026 Barkat</span></div></div></footer>
<script src="/assets/app.js?v={VER}" defer></script></body></html>'''

def hero(L, D, c, crumbs='', navpath=None):
    return f'''<header class="hero"><div class="mandala" aria-hidden="true">{MANDALA}</div><div class="wrap">{nav(L, c, navpath or D['path'])}{crumbs}
<div class="hero-grid"><div class="hero-text"><div class="badge">{D['badge']}</div><h1>{e(D['h1'][0])}<em>{e(D['h1'][1])}</em></h1><p class="lead">{D['lead']}</p>
<p class="hi dev" lang="hi">{L['hi_line']}</p>{btns(L)}</div>{calc(L, c, D['cur'], D['amt'], D['quick'], D['line'])}</div></div></header>'''

def country_main(c, lg, navpath=None):
    return deep(_country_main(c, lg, navpath), c, lg)

def deep(h, c, lg):
    return h.replace(BOT + '"', BOT + '?start=' + ('uae' if c == 'ae' else 'russia') + '_' + lg + '"')

def _country_main(c, lg, navpath=None):
    D = COUNTRY[(c, lg)]; L = LANGS[lg]
    trust = ''.join(f'<div class="it"><span class="ico">{icon(P[k])}</span><span><b>{a}</b><small>{b}</small></span></div>' for k, a, b in D['trust'])
    steps = ''.join(f'<div class="card"><div class="step num">{i+1}</div><h3>{a}</h3><p>{b}</p></div>' for i, (a, b) in enumerate(D['steps']))
    top = ''.join(f'<div class="card{" dark" if i==1 else ""}"><div class="tag num">{e(t)}</div><h3 style="margin-top:8px">{a}</h3><p>{b}</p></div>' for i, (t, a, b) in enumerate(D['topup']))
    rows = ''.join(f'<div class="num"><span>{v:,} {"₽" if c=="ru" else "AED"}</span><b data-row="{v}" data-c="{c}"></b></div>' for v in D['rows'])
    hi = D['hi']
    return hero(L, D, c, navpath=navpath) + f'''
<div class="wrap trust"><div class="in">{trust}</div></div>
<section class="wrap" id="how"><div class="eyebrow">{L['how']}</div><h2>{D['how_h']}</h2><div class="grid">{steps}</div>{btns(L, True)}</section>
<section class="wrap"><div class="eyebrow">{L['topup']}</div><h2>{D['topup_h']}</h2><div class="grid">{top}</div></section>
<section class="wrap"><div class="panel"><div><div class="eyebrow" style="color:var(--gold2)">{L['rate_today']}</div><h2>{D['rate_h']}</h2><div class="big num" data-r="{D['big']}"></div><p style="margin:4px 0 0;color:var(--sub)">{D['rate_note']}</p><p style="margin:14px 0 0"><a href="{D['rate_link'][0]}" style="color:var(--gold2)">{D['rate_link'][1]}</a></p></div>
<div><div class="tbl">{rows}</div><p class="note">{L['approx']}</p></div></div></section>
{common_tail(L, hi)}
<section class="wrap faq"><h2>{L['questions']}</h2>{faq_html(D['faq'])}</section>'''

def country_page(c, lg):
    D = COUNTRY[(c, lg)]; L = LANGS[lg]
    g = GROUP_RU if c == 'ru' else GROUP_AE
    alts = [(k, p) for k, p in g.items()] + [('x-default', g['en'])]
    page = head(L, D['title'], D['desc'], D['path'], alts, ld=[ORG, faq_ld(D['faq'])], og=(f'og-{c}-{lg}.png' if os.path.exists(f'src/img/og-{c}-{lg}.png') else f'og-{c}-en.png')) + country_main(c, lg) + deep(final_and_foot(L), c, lg)
    return D['path'], page

def rate_page(path, D):
    L = D['L']; c = D['c']
    alts = [('en', '/rub-to-inr'), ('ru', '/ru/rub-to-inr'), ('x-default', '/rub-to-inr')] if c == 'ru' else None
    rows = ''.join(f'<div class="num"><span>{v:,} {"₽" if c=="ru" else "AED"}</span><b data-row="{v}" data-c="{c}"></b></div>' for v in D['rows'])
    ll = None
    if path == '/rub-to-inr': ll = ('ru', '/ru/rub-to-inr', 'RU')
    if path == '/ru/rub-to-inr': ll = ('en', '/rub-to-inr', 'EN')
    page = head(L, D['title'], D['desc'], path, alts, ld=[ORG, faq_ld(D['faq'])], og=f'og-{c}-{L["lang"]}.png') + f'''<header class="hero"><div class="mandala" aria-hidden="true">{MANDALA}</div><div class="wrap">{nav(L, None, path)}
<div class="hero-grid"><div class="hero-text"><h1>{e(D['h1'])}</h1><div class="big num" data-r="{D['big']}"></div><p class="lead">{D['note']} <span data-r="date" data-c="{c}"></span></p>
<div class="tbl" style="margin-top:20px;max-width:440px">{rows}</div><div class="row"><a class="btn btn-g" href="{D['cta'][0]}">{D['cta'][1]}</a></div></div>{calc(L, c, D['cur'], D['amt'], D['quick'], D['line'])}</div></div></header>
<section class="wrap faq"><h2>{L['questions']}</h2>{faq_html(D['faq'])}</section>{common_tail(L)}{final_and_foot(L)}'''
    return path, deep(page, c, L['lang'])

def uniq_ids(h, sfx):
    # the home page holds two copies of the page; SVG gradients and anchors need their own ids in the second copy
    for i in ('cg', 'cc', 'how', 'install'):
        h = h.replace(f'id="{i}"', f'id="{i}-{sfx}"').replace(f'url(#{i})', f'url(#{i}-{sfx})')
    return h

def one_h1(h):
    # the hidden Russia view on the home page: its headline is styled like H1 but is not a second H1 for search engines
    return h.replace('<h1', '<p role="heading" aria-level="2" class="h1"', 1).replace('</h1>', '</p>', 1)

def home_page():
    # Same full landing as the country pages. Both countries are in the page; the Russia / UAE switch swaps them in place.
    L = EN
    faq = COUNTRY[('ae', 'en')]['faq'] + [q for q in COUNTRY[('ru', 'en')]['faq'] if q not in COUNTRY[('ae', 'en')]['faq']]
    page = head(L, 'Send money to India from Russia or UAE, no fee | Barkat', 'Send rupees to UPI or any Indian bank. Russia: Central Bank rate, cash pickup in Moscow. UAE: +5% to your transfer, no fee.', '/', ld=[ORG, {"@context": "https://schema.org", "@type": "WebSite", "name": "Barkat", "url": SITE}, faq_ld(faq)])
    page += f'<div data-cv="ae">{country_main("ae", "en", "/")}</div><div data-cv="ru" hidden>{one_h1(uniq_ids(country_main("ru", "en", "/#ru"), "ru"))}</div>' + deep(final_and_foot(L), "ae", "en").replace('href="' + BOT, 'data-shared-bot href="' + BOT)
    return '/', page

def legal_page(path, title):
    L = EN
    page = head(L, f'{title} | Barkat', title, path, noindex=True) + f'''<header class="hero"><div class="wrap">{nav(L, None, '/')}</div></header><main class="legal"><h1>{title}</h1><p>This document will be published here soon. Questions: <a href="{MGR}">@barkat_help</a> or <a href="mailto:{MAIL}">{MAIL}</a>.</p></main>{final_and_foot(L)}'''
    return path, page

def write(path, page):
    fp = os.path.join(OUT, path.strip('/') + '.html') if path != '/' else os.path.join(OUT, 'index.html')
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, 'w').write(page)

if __name__ == '__main__':
    shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT + '/assets/fonts')
    pages = [home_page()] + [country_page(c, l) for (c, l) in COUNTRY] + [rate_page(p, d) for p, d in RATEPAGES.items()]
    pages += [legal_page('/terms', 'Terms of use'), legal_page('/privacy', 'Privacy policy')]
    for p, h in pages: write(p, h)
    # 404
    open(OUT + '/404.html', 'w').write(legal_page('/404', 'Page not found')[1].replace('This document will be published here soon.', 'This page does not exist. Go to <a href="/">the home page</a>.'))
    # assets
    shutil.copy('src/style.css', OUT + '/assets/style.css'); shutil.copy('src/app.js', OUT + '/assets/app.js')
    F = 'node_modules/@fontsource/'
    for sub in ('latin', 'cyrillic'):
        for w in (400, 600, 800): shutil.copy(f'{F}inter/files/inter-{sub}-{w}-normal.woff2', f'{OUT}/assets/fonts/inter-{sub}-{w}.woff2')
    shutil.copy(F + 'noto-sans-devanagari/files/noto-sans-devanagari-devanagari-500-normal.woff2', OUT + '/assets/fonts/noto-deva-500.woff2')
    for w in (400, 700):
        shutil.copy(f'{F}noto-sans-devanagari/files/noto-sans-devanagari-devanagari-{w}-normal.woff2', f'{OUT}/assets/fonts/noto-deva-{w}.woff2')
        shutil.copy(f'{F}noto-sans-malayalam/files/noto-sans-malayalam-malayalam-{w}-normal.woff2', f'{OUT}/assets/fonts/noto-mlym-{w}.woff2')
        shutil.copy(f'{F}noto-naskh-arabic/files/noto-naskh-arabic-arabic-{w}-normal.woff2', f'{OUT}/assets/fonts/noto-naskh-{w}.woff2')
    for f in os.listdir('src/img'): shutil.copy('src/img/' + f, OUT + '/assets/' + f)
    open(f'{OUT}/{YANDEX_VERIFY[0]}', 'wb').write(YANDEX_VERIFY[1])
    open(f'{OUT}/{INDEXNOW_KEY}.txt', 'w').write(INDEXNOW_KEY)  # IndexNow: lets Bing and Yandex index new pages without an account
    # rates.json fallback (replaced by the GitHub Action)
    if os.path.exists('src/rates.json'): shutil.copy('src/rates.json', OUT + '/rates.json')
    # sitemap, robots, manifest, CNAME
    urls = [p for p, _ in pages if p not in ('/terms', '/privacy')]
    open(OUT + '/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod></url>' for u in urls) + '</urlset>\n')
    open(OUT + '/robots.txt', 'w').write(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
    json.dump({"name": "Barkat", "short_name": "Barkat", "start_url": "/", "display": "standalone", "background_color": "#0B2A22", "theme_color": "#0B2A22",
               "icons": [{"src": "/assets/icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "/assets/icon-512.png", "sizes": "512x512", "type": "image/png"}]}, open(OUT + '/manifest.webmanifest', 'w'))
    open(OUT + '/CNAME', 'w').write('mybarkat.com\n')
    open(OUT + '/.nojekyll', 'w').write('')
    print('pages:', [p for p, _ in pages])
