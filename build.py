#!/usr/bin/env python3
"""Builds the static site for mybarkat.com into ./dist (plain HTML/CSS/JS)."""
import html, json, os, shutil, datetime, sys, tempfile
import help_page   # the step-by-step help pages and the words for the links to them
INDEXNOW_KEY = 'ad0cf35f8c7328393849ce46432aa91f'  # public by design (IndexNow ownership file), not a secret
# Yandex Webmaster ownership file: published byte for byte as Yandex issued it (public by design, not a secret)
YANDEX_VERIFY = ('yandex_2443149483afd016.html', b'<html>\n    <head>\n        <meta http-equiv="Content-Type" content="text/html; charset=UTF-8">\n    </head>\n    <body>Verification: 2443149483afd016</body>\n</html>')
# Google Search Console ownership file: published byte for byte as Google issued it (public by design, not a secret)
GOOGLE_VERIFY = ('googleee15541e82e8e1b4.html', b'google-site-verification: googleee15541e82e8e1b4.html')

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
   steps=[('Register in 3 minutes', 'Indian passport and a selfie. In the app.'), ('Top up your balance', 'Pay by QR code in your bank app, hand cash to a manager, or send your own USDT.'), ('Send home', 'Choose UPI or a bank account. Track the transfer until it arrives.')],
   topup_h='Three ways to top up your balance', topup=[('RUB', 'Cash with a manager', 'A Barkat manager comes to your home, hostel or work, counts the rubles with you and confirms by QR.'),
     ('RUB · QR', 'QR code in your bank app', 'Barkat shows a QR code. Scan it in your Russian bank app and pay in rubles through SBP. From 10,000 ₽, from any city in Russia.'),
     ('USDT TRC-20', 'Your own USDT', 'Already have USDT? Send it to your Barkat balance and transfer to India in rupees.')],
   rate_h='RUB to INR today', big='ru-big', rate_note='Central Bank of Russia rate. No markup, no transfer fee.', rows=[5000, 10000, 30000, 60000], rate_link=('/rub-to-inr', 'RUB to INR rate and converter'),
   hi=('Not in Moscow?', 'Send from any city in Russia: pay by QR code in your bank app or top up with your own USDT. A manager collects cash only in Moscow and Moscow Region.', 'Write to a manager', MGR),
   faq=[('Can I send money from Russia to India?', 'Yes. You pay in rubles and your family gets rupees on UPI or any Indian bank account. Pay by QR code in your bank app from any city, top up with your own USDT, or hand cash to a Barkat manager in Moscow and Moscow Region.'),
        ('What are Russia to India money transfer charges?', 'There is no transfer fee. You get the Central Bank of Russia rate of the day, and you see the exact amount in rupees before you send.'),
        ('How long does a transfer take?', 'Usually about 45 minutes after your balance is topped up. You can track the transfer in the app.'),
        ('What documents do I need?', 'Your Indian passport and a selfie. Registration takes about 3 minutes.'),
        ('Is it safe?', 'Every manager is checked, cash is confirmed by QR in the app, and you get a receipt for every transfer. We never ask for passwords or SMS codes.')]),
 ('ru', 'ru'): dict(
   path='/ru/russia-to-india', title='Перевод денег в Индию из России без комиссии | Barkat',
   desc='Как перевести деньги в Индию из России частному лицу: по курсу ЦБ, без комиссии, на UPI или любой банк. Оплата по QR в банке, наличными или USDT.',
   badge='Из любого города России', h1=('Как перевести деньги в Индию из России. ', 'Без комиссии.'),
   lead='Платите рублями по курсу ЦБ РФ. Семья получает рупии на UPI или в любой банк Индии.',
   cur='RUB', amt=10000, quick=[5000, 10000, 30000, 60000], line='ru-line',
   trust=[('bank', 'UPI или любой банк', 'SBI, HDFC, ICICI и другие'), ('user', 'Менеджер приедет к вам', 'Москва и Московская область'), ('zero', '₹0 комиссия', 'Курс ЦБ РФ')],
   how_h='Перевод в Индию частному лицу: 3 шага',
   steps=[('Регистрация за 3 минуты', 'Индийский паспорт и селфи. В приложении.'), ('Пополните баланс', 'Оплатите по QR-коду в приложении банка, отдайте наличные менеджеру или отправьте свои USDT.'), ('Отправьте домой', 'Выберите UPI или банковский счёт. Следите за переводом до зачисления.')],
   topup_h='Три способа пополнить баланс', topup=[('RUB', 'Наличные через менеджера', 'Менеджер Barkat приедет домой, в общежитие или на работу, пересчитает рубли при вас и подтвердит по QR.'),
     ('RUB · QR', 'По QR-коду в приложении банка', 'Barkat показывает QR-код. Отсканируйте его в приложении своего банка и оплатите рублями через СБП. От 10 000 ₽, из любого города России.'),
     ('USDT TRC-20', 'Свой USDT', 'Уже есть USDT? Пополните баланс Barkat и переводите в Индию в рупиях.')],
   rate_h='Курс рубля к рупии на сегодня', big='ru-big', rate_note='Курс ЦБ РФ. Без наценки и без комиссии.', rows=[5000, 10000, 30000, 60000], rate_link=('/ru/rub-to-inr', 'Курс рубля к рупии и калькулятор'),
   hi=('Вы не в Москве?', 'Отправляйте из любого города России: оплатите по QR-коду в приложении банка или пополните баланс своими USDT. Наличные менеджер принимает только в Москве и Московской области.', 'Написать менеджеру', MGR),
   faq=[('Можно ли перевести деньги в Индию из России?', 'Да. Вы платите рублями, семья получает рупии на UPI или любой банковский счёт в Индии. Из любого города можно оплатить по QR-коду в приложении банка или пополнить баланс своими USDT. Наличные менеджер Barkat принимает в Москве и Московской области.'),
        ('Какая комиссия за перевод в Индию?', 'Комиссии за перевод нет. Курс ЦБ РФ на день перевода, точную сумму в рупиях вы видите до отправки.'),
        ('Сколько идёт перевод?', 'Обычно около 45 минут после пополнения баланса. Перевод можно отслеживать в приложении.'),
        ('Какие нужны документы?', 'Индийский паспорт и селфи. Регистрация занимает около 3 минут.'),
        ('Можно ли перевести деньги на карту в Индию?', 'Да, на любой банковский счёт в Индии или на UPI. Нужны номер счёта и IFSC банка или UPI ID получателя.')]),
 ('ae', 'en'): dict(
   path='/uae-to-india', title='Send money from UAE to India without charges | Barkat',
   desc='Transfer money from Dubai to India with no fee and up to 7% more rupees than the market rate. To UPI or any Indian bank, usually in about 45 minutes.',
   badge='For Indians in the UAE', h1=('How to send money from Dubai to India ', 'without charges.'),
   lead='No transfer fee, and your family gets up to 7% more rupees than the market rate. On UPI or any Indian bank, usually in about 45 minutes.',
   cur='AED', amt=1000, quick=[500, 1000, 2000, 5000], line='ae-line',
   trust=[('bank', 'UPI or any bank', 'SBI, HDFC, ICICI and others'), ('clock', 'About 45 minutes', 'No more than 1.5 hours'), ('zero', '₹0 transfer fee', 'Up to +7% to the market rate')],
   how_h='Free money transfer to India from UAE: 3 steps',
   steps=[('Register in 3 minutes', 'Email, Emirates ID and a selfie. In the app.'), ('Top up your balance', 'Cash with a manager, or exchange dirhams to rupees in the app via USDT.'), ('Send home', 'Choose UPI or a bank account. Your family gets up to 7% more rupees.')],
   topup_h='Three ways to top up your balance', topup=[('AED', 'Cash with a manager', 'A Barkat manager comes to your camp, warehouse or home, counts the dirhams with you and confirms by QR.'),
     ('AED · USDT · ₹', 'Exchange dirhams to rupees in the app', 'Buy USDT with dirhams right in Barkat, then send it home as rupees. No exchange house queue, no taxi.'),
     ('USDT TRC-20', 'Your own USDT', 'Already have USDT? Send it to your Barkat balance and transfer to India in rupees.')],
   rate_h='AED to INR today', big='ae-big', rate_note='Market rate +7% when you top up from your bank account or with your own USDT, +5% with cash. No transfer fee.', rows=[500, 1000, 2000, 5000], rate_link=('/aed-to-inr', 'AED to INR rate and converter'),
   hi=None,
   faq=[('How to transfer money from Dubai to India without charges?', 'With Barkat there is no transfer fee. Your family also gets up to 7% more rupees than the market rate: +7% when you top up from your bank account or with your own USDT, +5% with cash. On UPI or any Indian bank.'),
        ('What is the best app to send money to India from UAE?', 'Pick an app with no transfer fee and a rate above the market. Barkat gives up to +7% to the market rate, works in the browser and on Android.'),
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
 '/aed-to-inr': dict(c='ae', L=EN, title='AED to INR today: dirham to rupee rate | Barkat', desc='UAE dirham to Indian rupee rate today and a converter. With Barkat your family gets up to 7% more rupees than the market rate, with no fee.',
   h1='AED to INR rate today', big='ae-big', note='Market rate +7% with Barkat when you top up from your bank account or with your own USDT, +5% with cash. Updated every day.', rows=[100, 500, 1000, 2000, 5000, 10000], cur='AED', amt=1000, quick=[500, 1000, 2000, 5000], line='ae-line',
   cta=('/uae-to-india', 'Send money from UAE to India'), faq=[('What is the AED to INR rate today?', 'The market rate is shown at the top of this page and updates automatically. With Barkat you get up to 7% more than the market rate: +7% when you top up from your bank account or with your own USDT, +5% with cash.'), ('How many rupees for 1,000 dirhams?', 'Type the amount in the converter above to see how many rupees your family gets with Barkat, with no transfer fee.')]),
}

import lang_data
_X, _C = lang_data.make(EN, BOT, MGR, APP_URL, APK_URL)
COUNTRY.update(_C)
# UAE page in Russian (text from the approved RU mockup)
COUNTRY[('ae', 'ru')] = dict(path='/ru/uae-to-india',
  title='Перевод денег из ОАЭ в Индию без комиссии | Barkat',
  desc='Как перевести деньги из Дубая в Индию без комиссии и до 7% больше рупий, чем по рыночному курсу. На UPI или любой банк Индии, обычно за 45 минут.',
  badge='Для индийцев в ОАЭ', h1=('Как перевести деньги из ОАЭ в Индию. ', 'Без комиссии.'),
  lead='Без комиссии за перевод, и семья получает до 7% больше рупий, чем по рыночному курсу. На UPI или в любой банк Индии, обычно примерно за 45 минут.',
  cur='AED', amt=1000, quick=[500, 1000, 2000, 5000], line='ae-line',
  trust=[('bank', 'UPI или любой банк', 'SBI, HDFC, ICICI и другие'), ('clock', 'Около 45 минут', 'Не дольше 1,5 часа'), ('zero', '₹0 комиссия', 'До +7% к рыночному курсу')],
  how_h='Перевод из ОАЭ в Индию без комиссии: 3 шага',
  steps=[('Регистрация за 3 минуты', 'Email, Emirates ID и селфи. В приложении.'), ('Пополните баланс', 'Наличные через менеджера или обмен дирхамов на рупии в приложении через USDT.'), ('Отправьте домой', 'Выберите UPI или банковский счёт. Семья получает до 7% больше рупий.')],
  topup_h='Три способа пополнить баланс',
  topup=[('AED', 'Наличные через менеджера', 'Менеджер Barkat приедет в лагерь, на склад или домой, пересчитает дирхамы при вас и подтвердит по QR.'), ('AED · USDT · ₹', 'Обмен дирхамов на рупии в приложении', 'Купите USDT за дирхамы прямо в Barkat и отправьте домой в рупиях. Без очереди в обменнике и без такси.'), ('USDT TRC-20', 'Свой USDT', 'Уже есть USDT? Пополните баланс Barkat и переводите в Индию в рупиях.')],
  rate_h='Курс дирхама к рупии на сегодня', big='ae-big', rate_note='Курс на 7% выше рынка при пополнении со счёта или своим USDT, на 5% выше наличными. Без комиссии.', rows=[500, 1000, 2000, 5000],
  rate_link=('/aed-to-inr', 'Курс AED к INR и калькулятор'),
  hi=None,
  faq=[('Как перевести деньги из Дубая в Индию без комиссии?', 'С Barkat комиссии за перевод нет. Семья ещё и получает до 7% больше рупий, чем по рыночному курсу: на 7% больше при пополнении со счёта или своим USDT, на 5% больше наличными. На UPI или в любой банк Индии.'),
       ('Какое приложение лучше для перевода денег из ОАЭ в Индию?', 'Выбирайте приложение без комиссии и с курсом выше рыночного. Barkat даёт до +7% к рыночному курсу и работает в браузере и на Android.'),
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
for _p in help_page.HELP.values(): SWITCH[_p] = help_page.HELP

# ---------------- design v2 (24.12.2026): new strings and data changes ----------------
# New strings for the v2 design. {v} is a rupee amount, {a} the amount the client sends, {d} a date, {m} the market rate: the page script fills them in.
N = {
 'en': dict(m_h='How you top up', m_bank='Bank or USDT', m_cash='Cash', home='Home', work='I work in', stk_ae='to market', stk_ru='fee', recv='{v} received', toast2='Amma · UPI · just now',
   more='{v} more than the market rate', why='Why Barkat', cmp_h='From {a} your family gets',
   cmp=[('Typical exchange house', 'rate below market, plus a fee'), ('Market rate', 'what the rate boards show'), ('Barkat', 'up to +7% to the market rate, no fee')],
   less='{v} less', most='the most rupees', cmp_note='Typical exchange house: market rate minus 0.5% and a fee of 20 AED per transfer. Market rate on {d}: 1 AED = ₹{m}.',
   ru_h='What a transfer from Russia costs', ru1='Transfer fee. Nothing is taken from the amount you send.', ru2='The Central Bank of Russia rate of the day, with no markup.', ru3='From {a}. You see the exact rupees before you send.',
   p_dxb='Dubai and Sharjah', p_uae='Anywhere in the UAE', p_soon='Coming soon', p_ru='Any city in Russia', p_msk='Moscow and Moscow Region',
   card=('Bank transfer', 'Send dirhams from your own UAE bank account, straight from your bank app. No exchange house queue, no taxi.'),
   ae_s2='Hand dirhams to a Barkat manager, or send your own USDT.', ae_top='Send dirhams from your own UAE bank account, hand cash in dirhams to a Barkat manager, or send your own USDT.',
   safe_lead='If someone asks for any of this in the name of Barkat, it is not us. Stop and write to support.', faq_h='Before you send'),
 'ru': dict(m_h='Как пополняете', m_bank='Со счёта или USDT', m_cash='Наличные', home='Дом', work='Страна работы', stk_ae='к рынку', stk_ru='комиссия', recv='{v} получено', toast2='Мама · UPI · только что',
   more='на {v} больше, чем по рыночному курсу', why='Почему Barkat', cmp_h='С {a} семья получит',
   cmp=[('Обычный обменник', 'курс ниже рынка и комиссия'), ('Рыночный курс', 'как на табло курсов'), ('Barkat', 'до +7% к рыночному курсу, без комиссии')],
   less='на {v} меньше', most='больше всего рупий', cmp_note='Обычный обменник: рыночный курс минус 0,5% и комиссия 20 AED за перевод. Рыночный курс на {d}: 1 AED = ₹{m}.',
   ru_h='Сколько стоит перевод из России', ru1='Комиссия за перевод. С суммы ничего не удерживается.', ru2='Курс Банка России на день перевода, без наценки.', ru3='С {a}. Точную сумму в рупиях видно до отправки.',
   p_dxb='Дубай и Шарджа', p_uae='Вся территория ОАЭ', p_soon='Скоро', p_ru='Любой город России', p_msk='Москва и Московская область',
   card=('Переводом со счёта', 'Переводите дирхамы со своего счёта в банке ОАЭ, прямо из приложения банка. Без очереди в обменнике и без такси.'),
   ae_s2='Отдайте дирхамы менеджеру Barkat или отправьте свой USDT.', ae_top='Переведите дирхамы со своего счёта в банке ОАЭ, отдайте наличные дирхамы менеджеру Barkat или отправьте свой USDT.',
   safe_lead='Если кто-то просит это от имени Barkat, это не мы. Остановитесь и напишите в поддержку.', faq_h='Перед переводом'),
 'hi': dict(m_h='टॉप-अप का तरीका', m_bank='बैंक या USDT', m_cash='कैश', home='घर', work='', stk_ae='मार्केट से ज़्यादा', stk_ru='फीस', recv='{v} मिल गए', toast2='माँ · UPI · अभी-अभी',
   more='मार्केट रेट से {v} ज़्यादा', why='Barkat क्यों', cmp_h='{a} भेजने पर परिवार को मिलते हैं',
   cmp=[('आम एक्सचेंज हाउस', 'मार्केट से कम रेट और ऊपर से फीस'), ('मार्केट रेट', 'जो रेट बोर्ड पर दिखता है'), ('Barkat', 'मार्केट रेट से +7% तक, कोई फीस नहीं')],
   less='{v} कम', most='सबसे ज़्यादा रुपये', cmp_note='आम एक्सचेंज हाउस: मार्केट रेट से 0.5% कम और हर ट्रांसफर पर 20 AED फीस। {d} का मार्केट रेट: 1 AED = ₹{m}।',
   ru_h='रूस से ट्रांसफर का खर्च', ru1='ट्रांसफर फीस। भेजी गई रकम से कुछ नहीं कटता।', ru2='उस दिन का रूस के सेंट्रल बैंक का रेट, बिना किसी मार्कअप के।', ru3='{a} भेजने पर। भेजने से पहले रुपये की सही रकम दिखती है।',
   p_dxb='दुबई और शारजाह', p_uae='UAE में कहीं भी', p_soon='जल्द आ रहा है', p_ru='रूस का कोई भी शहर', p_msk='मॉस्को और मॉस्को क्षेत्र',
   card=('बैंक खाते से ट्रांसफर', 'अपने UAE बैंक खाते से, सीधे अपने बैंक ऐप से दिरहम भेजें। न एक्सचेंज की लाइन, न टैक्सी।'),
   ae_s2='Barkat मैनेजर को दिरहम दें, या अपना USDT भेजें।', ae_top='अपने UAE बैंक खाते से दिरहम भेजें, Barkat मैनेजर को AED कैश दें, या अपना USDT भेजें।',
   safe_lead='अगर कोई Barkat के नाम पर इनमें से कुछ माँगे, तो वह हम नहीं हैं। रुकें और सपोर्ट को लिखें।', faq_h='भेजने से पहले'),
 'ml': dict(m_h='ടോപ്പ്-അപ്പ് രീതി', m_bank='ബാങ്ക് അല്ലെങ്കിൽ USDT', m_cash='ക്യാഷ്', home='വീട്', work='', stk_ae='കൂടുതൽ', stk_ru='ഫീസ്', recv='{v} ലഭിച്ചു', toast2='അമ്മ · UPI · ഇപ്പോൾ',
   more='മാർക്കറ്റ് നിരക്കിനേക്കാൾ {v} കൂടുതൽ', why='എന്തുകൊണ്ട് Barkat', cmp_h='{a} അയച്ചാൽ കുടുംബത്തിന് ലഭിക്കുന്നത്',
   cmp=[('സാധാരണ എക്സ്ചേഞ്ച് ഹൗസ്', 'മാർക്കറ്റിനേക്കാൾ കുറഞ്ഞ നിരക്കും ഫീസും'), ('മാർക്കറ്റ് നിരക്ക്', 'നിരക്ക് ബോർഡുകളിൽ കാണുന്നത്'), ('Barkat', 'മാർക്കറ്റ് നിരക്കിനേക്കാൾ +7% വരെ, ഫീസ് ഇല്ല')],
   less='{v} കുറവ്', most='ഏറ്റവും കൂടുതൽ രൂപ', cmp_note='സാധാരണ എക്സ്ചേഞ്ച് ഹൗസ്: മാർക്കറ്റ് നിരക്കിൽ നിന്ന് 0.5% കുറവും ഓരോ ട്രാൻസ്ഫറിനും 20 AED ഫീസും. {d}-ലെ മാർക്കറ്റ് നിരക്ക്: 1 AED = ₹{m}.',
   ru_h='റഷ്യയിൽ നിന്നുള്ള ട്രാൻസ്ഫറിന്റെ ചെലവ്', ru1='ട്രാൻസ്ഫർ ഫീസ്. അയയ്ക്കുന്ന തുകയിൽ നിന്ന് ഒന്നും കുറയ്ക്കില്ല.', ru2='അന്നത്തെ റഷ്യൻ സെൻട്രൽ ബാങ്ക് നിരക്ക്, മാർക്കപ്പ് ഇല്ലാതെ.', ru3='{a} അയച്ചാൽ. അയയ്ക്കുന്നതിന് മുമ്പ് കൃത്യമായ രൂപ കാണാം.',
   p_dxb='ദുബായ്, ഷാർജ', p_uae='UAE-യിൽ എവിടെയും', p_soon='ഉടൻ വരുന്നു', p_ru='റഷ്യയിലെ ഏത് നഗരവും', p_msk='മോസ്കോയും മോസ്കോ മേഖലയും',
   card=('ബാങ്ക് അക്കൗണ്ടിൽ നിന്ന്', 'നിങ്ങളുടെ സ്വന്തം UAE ബാങ്ക് അക്കൗണ്ടിൽ നിന്ന്, ബാങ്ക് ആപ്പ് വഴി തന്നെ ദിർഹം അയയ്ക്കുക. എക്സ്ചേഞ്ചിൽ ക്യൂ ഇല്ല, ടാക്സി വേണ്ട.'),
   ae_s2='Barkat മാനേജർക്ക് ദിർഹം നൽകുക, അല്ലെങ്കിൽ സ്വന്തം USDT അയയ്ക്കുക.', ae_top='സ്വന്തം UAE ബാങ്ക് അക്കൗണ്ടിൽ നിന്ന് ദിർഹം അയയ്ക്കുക, Barkat മാനേജർക്ക് AED ക്യാഷ് നൽകുക, അല്ലെങ്കിൽ സ്വന്തം USDT അയയ്ക്കുക.',
   safe_lead='Barkat-ന്റെ പേരിൽ ആരെങ്കിലും ഇവയിലേതെങ്കിലും ചോദിച്ചാൽ അത് ഞങ്ങളല്ല. നിർത്തി സപ്പോർട്ടിന് എഴുതുക.', faq_h='അയയ്ക്കുന്നതിന് മുമ്പ്'),
 'ur': dict(m_h='ٹاپ اپ کا طریقہ', m_bank='بینک یا USDT', m_cash='کیش', home='گھر', work='', stk_ae='مارکیٹ سے زیادہ', stk_ru='فیس', recv='{v} مل گئے', toast2='امی · UPI · ابھی',
   more='مارکیٹ ریٹ سے {v} زیادہ', why='Barkat کیوں', cmp_h='{a} بھیجنے پر گھر والوں کو ملتے ہیں',
   cmp=[('عام ایکسچینج ہاؤس', 'مارکیٹ سے کم ریٹ اور اوپر سے فیس'), ('مارکیٹ ریٹ', 'جو ریٹ بورڈ پر نظر آتا ہے'), ('Barkat', 'مارکیٹ ریٹ سے +7٪ تک، کوئی فیس نہیں')],
   less='{v} کم', most='سب سے زیادہ روپے', cmp_note='عام ایکسچینج ہاؤس: مارکیٹ ریٹ سے 0.5٪ کم اور ہر ٹرانسفر پر 20 AED فیس۔ {d} کا مارکیٹ ریٹ: 1 AED = ₹{m}۔',
   ru_h='روس سے ٹرانسفر کا خرچ', ru1='ٹرانسفر فیس۔ بھیجی گئی رقم سے کچھ نہیں کٹتا۔', ru2='اس دن کا روس کے سینٹرل بینک کا ریٹ، بغیر کسی مارک اپ کے۔', ru3='{a} بھیجنے پر۔ بھیجنے سے پہلے روپے کی صحیح رقم نظر آتی ہے۔',
   p_dxb='دبئی اور شارجہ', p_uae='UAE میں کہیں بھی', p_soon='جلد آ رہا ہے', p_ru='روس کا کوئی بھی شہر', p_msk='ماسکو اور ماسکو ریجن',
   card=('بینک اکاؤنٹ سے ٹرانسفر', 'اپنے UAE بینک اکاؤنٹ سے، سیدھا اپنی بینک ایپ سے درہم بھیجیں۔ نہ ایکسچینج کی لائن، نہ ٹیکسی۔'),
   ae_s2='Barkat مینیجر کو درہم دیں، یا اپنا USDT بھیجیں۔', ae_top='اپنے UAE بینک اکاؤنٹ سے درہم بھیجیں، Barkat مینیجر کو AED کیش دیں، یا اپنا USDT بھیجیں۔',
   safe_lead='اگر کوئی Barkat کے نام پر ان میں سے کچھ مانگے تو وہ ہم نہیں ہیں۔ رک جائیں اور سپورٹ کو لکھیں۔', faq_h='بھیجنے سے پہلے'),
}
# Product facts of 27.12.2026: in the UAE the client tops up with cash, own USDT or a bank transfer from the client's own UAE account (key "card"). The "coming soon" mark of the bank transfer was removed on 27.12.2026; p_soon is no longer used.
# Top-up items become (tag, title, text, where, state) in the order of the v2 design.
for _lg in LANGS:
    _n = N[_lg]; _D = COUNTRY[('ae', _lg)]; _t = _D['topup']
    _s = list(_D['steps']); _s[1] = (_s[1][0], _n['ae_s2']); _D['steps'] = _s
    _D['topup'] = [('AED', _t[0][1], _t[0][2], _n['p_dxb'], 'ok'), ('USDT · TRC-20', _t[2][1], _t[2][2], _n['p_uae'], 'ok'), ('AED', _n['card'][0], _n['card'][1], _n['p_uae'], 'ok')]
    # the top-up answer is the one that names USDT and has no percent in it (the bonus answers name USDT too since 27.12)
    _f = [(q, _n['ae_top'] if 'USDT' in a and '%' not in a and '٪' not in a else a) for q, a in _D['faq']]
    assert sum(1 for (q, a), (q2, a2) in zip(_D['faq'], _f) if a != a2) == 1, _lg
    _D['faq'] = _f
    _D = COUNTRY[('ru', _lg)]; _t = _D['topup']
    _D['topup'] = [('RUB · QR', _t[1][1], _t[1][2], _n['p_ru'], 'ok'), ('RUB', _t[0][1], _t[0][2], _n['p_msk'], 'ok'), ('USDT · TRC-20', _t[2][1], _t[2][2], _n['p_ru'], 'ok')]

# ---------------- html parts ----------------
def head(L, title, desc, path, alts=None, noindex=False, og='og-default.png', ld=None):
    alt = ''.join(f'<link rel="alternate" hreflang="{h}" href="{SITE}{p}">' for h, p in (alts or []))
    ldj = ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    pre = 'inter-cyrillic-800' if L['lang'] == 'ru' else 'anek-latin'
    return f'''<!doctype html><html lang="{L["lang"]}" dir="{L.get('dir','ltr')}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{SITE}{path}">{alt}
{'<meta name="robots" content="noindex">' if noindex else ''}<meta name="theme-color" content="#0B2A22"><link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/assets/icon-180.png"><link rel="manifest" href="/manifest.webmanifest">
<meta property="og:type" content="website"><meta property="og:site_name" content="Barkat"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{SITE}{path}"><meta property="og:image" content="{SITE}/assets/{og}"><meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="/assets/fonts/{pre}.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/assets/style2.css?v={VER}">{ldj}</head><body>'''

COIN = '<span class="coin" aria-hidden="true">b</span>'
GLOBE = '<svg class="ico" role="img" aria-label="Languages" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/></svg>'
CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'

def nav(L, country=None, path='/'):
    lg = L['lang']; n = N[lg]; seg = ''
    if country:
        lab = f'<span>{n["work"]}</span>' if n['work'] else ''
        seg = f'<div class="sw seg" role="navigation" aria-label="Country">{lab}<a href="{GROUP_AE.get(lg, GROUP_AE["en"])}"{' aria-current="page"' if country=='ae' else ''}>{L['c_ae']}</a><a href="{GROUP_RU.get(lg, GROUP_RU["en"])}"{' aria-current="page"' if country=='ru' else ''}>{L['c_ru']}</a></div>'
    sw = SWITCH.get(path, {'en': '/'})
    items = ''.join(f'<a href="{sw[k]}" hreflang="{k}" lang="{k}"{' aria-current="true"' if k==lg else ''}>{nm}</a>' for k, nm in LNAME if k in sw)
    hn = e(help_page.HS[lg]['nav'])
    hl = f'<a class="hlp" href="{help_page.HELP[lg]}" aria-label="{hn}"{' aria-current="page"' if path in help_page.HELP.values() else ''}><i aria-hidden="true">?</i><span>{hn}</span></a>'
    return f'<nav class="bar"><a class="logo" href="/">{COIN}Barkat</a>{seg}{hl}<div class="langs" role="navigation" aria-label="Language">{items}</div></nav>'

def calc(L, c, cur, amt, quick, line):
    n = N[L['lang']]
    q = ''.join(f'<button type="button" data-q="{v}">{v:,}</button>' for v in quick)
    extra = f'<div class="more" data-extra data-t="{e(n["more"])}"></div>' if c == 'ae' else ''
    stk = ('+7%', n['stk_ae']) if c == 'ae' else ('0 ₽', n['stk_ru'])
    mode = (f'<div class="mode" role="group" aria-label="{e(n["m_h"])}"><button type="button" data-m="bank" class="on" aria-pressed="true">{n["m_bank"]}<b dir="ltr" data-mp="bank">+7%</b></button>'
            f'<button type="button" data-m="cash" aria-pressed="false">{n["m_cash"]}<b dir="ltr" data-mp="cash">+5%</b></button></div>') if c == 'ae' else ''
    return f'''<div class="hr"><form class="calc ticket{' hm' if c == 'ae' else ''}" data-c="{c}" aria-label="{e(L['you_send'])}"><div class="tk"><label for="amt-{c}">{L['you_send']}</label><span data-today></span></div>
<div class="amt"><input id="amt-{c}" inputmode="numeric" value="{amt:,}" autocomplete="off" dir="ltr"><b>{'₽' if c == 'ru' else 'AED'}</b></div><div class="chips">{q}</div>{mode}<div class="perf"></div>
<div class="gets">{L['gets']}</div><div class="big" data-out>₹</div>{extra}
<div class="rows"><div><span>{L['rate']}</span><span data-r="{line}"></span></div><div><span>{L['fee']}</span><span>₹0</span></div><div><span>{L['arrives']}</span><span>{L['upi']}</span></div></div>
<a class="b1 send" href="{BOT}" data-send>{L['send']}</a><p class="fine" data-r="note" data-c="{c}"></p>
<div class="stk" aria-hidden="true"><div><b dir="ltr"{' data-stk' if c == 'ae' else ''}>{stk[0]}</b><small>{stk[1]}</small></div></div></form>
<div class="toast" aria-hidden="true"><i>{CHECK}</i><div><b data-recv data-t="{e(n['recv'])}"></b><span class="s">{n['toast2']}</span></div></div></div>'''

def route(L, c):
    return f'''<div class="route" aria-hidden="true"><svg viewBox="0 0 560 150"><path d="M34 118 C 170 -18, 390 -18, 526 118" fill="none" stroke="#F4EFE2" stroke-opacity=".55" stroke-width="3" stroke-dasharray="2 11" stroke-linecap="round"/>
<circle cx="34" cy="118" r="11" fill="#F2C14E"/><circle cx="34" cy="118" r="4" fill="#0B2A22"/><path d="M526 96 l22 20 h-7 v18 h-30 v-18 h-7 z" fill="#F2C14E"/><rect x="521" y="118" width="10" height="16" fill="#0B2A22"/>
<g class="mover"><circle r="15" fill="#F2C14E"/><text y="6" text-anchor="middle" font-size="17" font-weight="800" fill="#0B2A22">₹</text><animateMotion dur="4.6s" repeatCount="indefinite" keyPoints="0;1;1" keyTimes="0;0.78;1" calcMode="linear" path="M34 118 C 170 -18, 390 -18, 526 118"/></g>
<text x="34" y="146" text-anchor="middle" font-size="15" font-weight="700" fill="#F4EFE2">{L['c_ae'] if c == 'ae' else L['c_ru']}</text><text x="526" y="150" text-anchor="middle" font-size="15" font-weight="700" fill="#F4EFE2">{N[L['lang']]['home']}</text></svg></div>'''

def btns(L):
    return f'<div class="cta"><a class="b1" href="{BOT}">{TGI}{L["send"]}</a><a class="b2" href="{MGR}">{CHAT}{L["mgr"]}</a></div>'

def faq_html(items):
    return ''.join(f'<details{" open" if i==0 else ""}><summary class="q"><span>{e(q)}</span><i aria-hidden="true"></i></summary><div class="a">{e(a)}</div></details>' for i, (q, a) in enumerate(items))

def faq_sec(L, items, c=None):
    more = f'<p class="faqm"><a href="{help_page.link(L["lang"], {"ru": "ru", "ae": "uae"}.get(c, ""))}">{e(help_page.HS[L["lang"]]["faq"])}</a></p>'
    return f'<section class="sec"><div class="w n"><div class="sh"><div class="kick">{L["questions"]}</div><h2>{N[L["lang"]]["faq_h"]}</h2></div><div class="faq">{faq_html(items)}</div>{more}</div></section>'

def faq_ld(items):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}

ORG = {"@context": "https://schema.org", "@type": "Organization", "name": "Barkat", "url": SITE, "logo": f"{SITE}/assets/icon-512.png", "sameAs": [CH], "contactPoint": [{"@type": "ContactPoint", "contactType": "customer support", "url": MGR, "email": MAIL}]}

SAFE_ICO = dict(
    lock='<svg viewBox="0 0 56 56" aria-hidden="true"><rect width="56" height="56" rx="16" fill="#F2C14E"/><rect x="16" y="25" width="24" height="18" rx="4" fill="#0B2A22"/><path d="M21 25v-5a7 7 0 0114 0v5" fill="none" stroke="#0B2A22" stroke-width="4"/></svg>',
    card='<svg viewBox="0 0 56 56" aria-hidden="true"><rect width="56" height="56" rx="16" fill="#F2C14E"/><rect x="11" y="18" width="34" height="22" rx="4" fill="#0B2A22"/><rect x="11" y="23" width="34" height="5" fill="#F2C14E"/><path d="M12 44L44 12" stroke="#E3412B" stroke-width="5" stroke-linecap="round"/></svg>',
    shield='<svg viewBox="0 0 56 56" aria-hidden="true"><rect width="56" height="56" rx="16" fill="#F2C14E"/><path d="M28 11l15 6v10c0 9-6 15-15 19-9-4-15-10-15-19V17z" fill="#0B2A22"/><path d="M21 28l5 5 10-11" fill="none" stroke="#F2C14E" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    pin='<svg viewBox="0 0 56 56" aria-hidden="true"><rect width="56" height="56" rx="16" fill="#0B2A22"/><path d="M28 12c-7 0-12 5-12 12 0 9 12 20 12 20s12-11 12-20c0-7-5-12-12-12z" fill="#F2C14E"/><circle cx="28" cy="24" r="5" fill="#0B2A22"/></svg>')

def common_tail(L, hi=None):
    n = N[L['lang']]
    def si(k, t):
        b, rest = (t.split('</b>', 1) + [''])[:2]
        return f'<div class="si">{SAFE_ICO[k]}<div>{b}</b><span>{rest.strip()}</span></div></div>'
    items = ''.join(si(k, t) for k, t in L['safe'])
    if hi:
        items += f'<div class="si">{SAFE_ICO["pin"]}<div><b>{hi[0]}</b><span>{hi[1]}</span><br><a href="{hi[3]}">{hi[2]}</a></div></div>'
    safe = f'<section class="sec"><div class="w n"><div class="safe"><div class="sh"><div class="kick">{L["safety"]}</div><h2>{L["never"]}</h2><p class="lead">{n["safe_lead"]}</p></div><div class="sl">{items}</div></div></div></section>'
    apps = ''.join(f'<div class="app{" t" if i == 0 else ""}"><h3>{t}</h3><p>{p}</p><a class="ab" href="{href}">{b}</a></div>' for i, (t, p, b, href) in enumerate(L['apps']))
    return safe + f'''
<section class="sec" id="install"><div class="w"><div class="sh"><div class="kick">{L['app']}</div><h2>{L['app_h']}</h2></div><div class="apps">{apps}</div>
<a class="chan" href="{CH}"><span>{L['chan'][0]}</span><b>{L['chan'][1]}</b></a></div></section>'''

def final_and_foot(L):
    lg = L['lang']
    return f'''<section class="fin"><div class="mandala" aria-hidden="true">{MANDALA}</div><div class="w"><h2>{L['final'][0]}<br>{L['final'][1]}</h2><p class="hi" lang="hi">{L['final_hi']}</p>
<div class="cta"><a class="b1" href="{BOT}">{L['send']}</a><a class="b2" href="{MGR}">{CHAT}{L['mgr']}</a></div></div></section>
<footer class="ft"><div class="w"><div class="ftg"><div><div class="logo">{COIN}Barkat</div><p>{L['foot']}</p><small>© 2026 Barkat</small></div>
<div><b>{L['send']}</b><a href="{GROUP_AE[lg]}">{L['f_ae']}</a><a href="{GROUP_RU[lg]}">{L['f_ru']}</a><a href="/aed-to-inr">{L['f_aed']}</a><a href="{'/ru/rub-to-inr' if lg == 'ru' else '/rub-to-inr'}">{L['f_rub']}</a></div>
<div>{GLOBE}<a href="/" lang="en">English</a><a href="/hi/russia-to-india" lang="hi">हिन्दी</a><a href="/ml/uae-to-india" lang="ml">മലയാളം</a><a href="/ur/uae-to-india" lang="ur">اردو</a><a href="/ru/russia-to-india" lang="ru">Русский</a></div>
<div><b>{L['support']}</b><a href="{help_page.HELP[lg]}">{e(help_page.HS[lg]['foot'])}</a><a href="{MGR}" dir="ltr">@barkat_help</a><a href="mailto:{MAIL}" dir="ltr">{MAIL}</a><a href="/terms">{L['terms']}</a><a href="/privacy">{L['privacy']}</a></div></div></div></footer>
<script src="/assets/app2.js?v={VER}" defer></script></body></html>'''

def hero(L, D, c, crumbs='', navpath=None):
    return f'''<header class="hero"><div class="mandala" aria-hidden="true">{MANDALA}</div><div class="w">{nav(L, c, navpath or D['path'])}{crumbs}
<div class="hgrid"><div class="hl"><div class="eyebrow"><i></i>{D['badge']}</div><h1>{e(D['h1'][0])}<em>{e(D['h1'][1])}</em></h1><p class="sub">{D['lead']}</p>
<p class="hi tagl" lang="hi">{L['hi_line']}</p>{btns(L)}{route(L, c)}</div>{calc(L, c, D['cur'], D['amt'], D['quick'], D['line'])}</div></div></header>'''

def country_main(c, lg, navpath=None):
    return deep(_country_main(c, lg, navpath), c, lg)

def deep(h, c, lg):
    return h.replace(BOT + '"', BOT + '?start=' + ('uae' if c == 'ae' else 'russia') + '_' + lg + '"')

# Bank comparison: one dated measurement, made by Roman in a large Russian bank's app. Re-measure monthly and change only BANK.
BANK = dict(inr=74200, bank_rub=70070.77, cbr=0.883818, fee=0.01, fee_min=150)   # 25.12.2026: INR sent, RUB charged with the fee, CBR RUB per INR that day; the fee is 1%, 150 RUB minimum (seen on a small transfer)
BK = {
 'en': dict(k='Compared with a bank', h='From {R} ₽ your family gets', bank=("A large bank's app", 'a rate {P}% worse than the Central Bank rate, plus a 1% fee'), our=('Barkat', 'the Central Bank rate, no fee'), less='{v} less',
   est='An estimate. The bank is calculated from our check on 25 December 2026 in the app of a large Russian bank: a rate {P}% worse than the Central Bank rate and a 1% fee, 150 ₽ minimum. That day sending ₹{B} cost {RX} ₽ there and {OR} ₽ in Barkat. The bank\'s terms may change.'),
 'ru': dict(k='Сравнили с банком', h='С {R} ₽ семья получит', bank=('Приложение крупного банка', 'курс на {P}% хуже курса Банка России и комиссия 1%'), our=('Barkat', 'курс Банка России, без комиссии'), less='на {v} меньше',
   est='Оценка. Банк считаем по замеру 25.12.2026 в приложении крупного российского банка: курс на {P}% хуже курса Банка России и комиссия 1%, но не меньше 150 ₽. В тот день перевод ₹{B} стоил там {RX} ₽, в Barkat {OR} ₽. Условия банка могут измениться.'),
 'hi': dict(k='बैंक से तुलना', h='{R} ₽ में परिवार को मिलता है', bank=('एक बड़े बैंक का ऐप', 'रूस के सेंट्रल बैंक के रेट से {P}% खराब रेट और 1% फ़ीस'), our=('Barkat', 'रूस के सेंट्रल बैंक का रेट, कोई फ़ीस नहीं'), less='{v} कम',
   est='यह अनुमान है। बैंक का हिसाब 25 दिसंबर 2026 को रूस के एक बड़े बैंक के ऐप में हुई जाँच से लिया गया है: रूस के सेंट्रल बैंक के रेट से {P}% खराब रेट और 1% फ़ीस, कम से कम 150 ₽। उस दिन ₹{B} भेजने पर वहाँ {RX} ₽ लगे, Barkat में {OR} ₽। बैंक की शर्तें बदल सकती हैं।'),
 'ml': dict(k='ബാങ്കുമായി താരതമ്യം', h='{R} ₽ കൊണ്ട് കുടുംബത്തിന് ലഭിക്കുന്നത്', bank=('ഒരു വലിയ ബാങ്കിന്റെ ആപ്പ്', 'റഷ്യൻ സെൻട്രൽ ബാങ്ക് നിരക്കിനേക്കാൾ {P}% മോശം നിരക്കും 1% ഫീസും'), our=('Barkat', 'റഷ്യൻ സെൻട്രൽ ബാങ്ക് നിരക്ക്, ഫീസ് ഇല്ല'), less='{v} കുറവ്',
   est='ഇത് ഒരു ഏകദേശ കണക്കാണ്. 2026 ഡിസംബർ 25-ന് റഷ്യയിലെ ഒരു വലിയ ബാങ്കിന്റെ ആപ്പിൽ നടത്തിയ പരിശോധന അനുസരിച്ചാണ് ബാങ്കിന്റെ കണക്ക്: റഷ്യൻ സെൻട്രൽ ബാങ്ക് നിരക്കിനേക്കാൾ {P}% മോശം നിരക്കും 1% ഫീസും, കുറഞ്ഞത് 150 ₽. അന്ന് ₹{B} അയയ്ക്കാൻ അവിടെ {RX} ₽ വേണ്ടിവന്നു, Barkat-ൽ {OR} ₽. ബാങ്കിന്റെ വ്യവസ്ഥകൾ മാറാം.'),
 'ur': dict(k='بینک سے موازنہ', h='{R} ₽ میں خاندان کو ملتا ہے', bank=('ایک بڑے بینک کی ایپ', 'روس کے سینٹرل بینک کے ریٹ سے {P}% خراب ریٹ اور 1% فیس'), our=('Barkat', 'روس کے سینٹرل بینک کا ریٹ، کوئی فیس نہیں'), less='{v} کم',
   est='یہ اندازہ ہے۔ بینک کا حساب 25 دسمبر 2026 کو روس کے ایک بڑے بینک کی ایپ میں کی گئی جانچ سے لیا گیا ہے: روس کے سینٹرل بینک کے ریٹ سے {P}% خراب ریٹ اور 1% فیس، کم از کم 150 ₽۔ اس دن ₹{B} بھیجنے پر وہاں {RX} ₽ لگے، Barkat میں {OR} ₽۔ بینک کی شرائط بدل سکتی ہیں۔'),
}
def bankcmp(L, amt):
    # Live estimate: the numbers follow the amount in the calculator (app.js: bank()). Before the script runs the page shows the same estimate for the default amount.
    lg = L['lang']; t = BK[lg]; n = N[lg]; b = BANK
    net0 = b['bank_rub'] / (1 + b['fee']); mk = net0 / b['inr'] / b['cbr'] - 1; our_rub = b['inr'] * b['cbr']
    def num(v, d=0):
        x = f'{v:,.{d}f}'
        return x.replace(',', '\u00a0').replace('.', ',') if lg == 'ru' else x
    v = dict(RX=num(b['bank_rub'], 2), B=num(b['inr']), OR=num(our_rub), P=num(mk * 100, 1))
    net = amt / (1 + b['fee']) if amt / (1 + b['fee']) * b['fee'] >= b['fee_min'] else amt - b['fee_min']
    bank_inr = max(0, net) / (b['cbr'] * (1 + mk)); our_inr = amt / b['cbr']; w = f"{bank_inr / our_inr * 100:.1f}%"
    f = lambda x: e(x.format(**v)); hT = t['h'].replace('{R} ₽', '{a}'); inr = lambda x: '₹' + f'{round(x):,}'
    return f'''<section class="sec" data-bank data-mk="{mk:.5f}" data-fee="{b['fee']}" data-min="{b['fee_min']}"><div class="w n"><div class="sh"><div class="kick">{e(t['k'])}</div><h2 data-bk-h data-t="{e(hT)}">{e(hT.replace('{a}', f'{amt:,} ₽'))}</h2></div>
<div class="cmp card"><div class="br"><div class="bl">{f(t['bank'][0])}<small>{f(t['bank'][1])}</small></div><div class="bt"><div class="b1h" data-bk-bar style="width:{w}"></div></div><div class="bv"><span data-bk="bank">{inr(bank_inr)}</span><small class="bad" data-bk-d data-t="{e(t['less'])}">{e(t['less'].replace('{v}', inr(our_inr - bank_inr)))}</small></div></div>
<div class="br"><div class="bl">{f(t['our'][0])}<small>{f(t['our'][1])}</small></div><div class="bt"><div class="b1o" data-bk-bar style="flex:0 0 {w}"></div><div class="b1x"></div></div><div class="bv"><span data-bk="our">{inr(our_inr)}</span><small class="good">{n["most"]}</small></div></div></div>
<p class="fine cmpn">{f(t['est'])}</p></div></section>'''

def why(L, D, c):
    n = N[L['lang']]
    if c == 'ae':
        a0 = f"{D['amt']:,} AED"; X = '<div class="b1x"></div>'
        def row(k, cls, lab, tail):
            return f'<div class="br"><div class="bl">{lab[0]}<small>{lab[1]}</small></div><div class="bt"><div class="{cls}" data-bar="{k}"></div>{X if k == 'our' else ''}</div><div class="bv"><span data-v="{k}"></span>{tail}</div></div>'
        less = f'<small class="bad" data-d data-t="{e(n["less"])}"></small>'
        return f'''<section class="sec" data-why="ae"><div class="w n"><div class="sh"><div class="kick">{n['why']}</div><h2 data-cmp-h data-t="{e(n['cmp_h'])}">{e(n['cmp_h'].replace('{a}', a0))}</h2></div>
<div class="cmp card">{row('house', 'b1h', n['cmp'][0], less)}{row('mkt', 'b1m', n['cmp'][1], less)}{row('our', 'b1o', n['cmp'][2], f'<small class="good">{n["most"]}</small>')}</div>
<p class="fine cmpn" data-cmp-note data-t="{e(n['cmp_note'])}"></p></div></section>'''
    a0 = f"{D['amt']:,} ₽"
    return f'''<section class="sec" data-why="ru"><div class="w n"><div class="sh"><div class="kick">{n['why']}</div><h2>{n['ru_h']}</h2></div>
<div class="prom"><div><b>0 ₽</b><span class="s">{n['ru1']}</span></div><div><b data-r="ru-big"></b><span class="s">{n['ru2']}</span></div><div><b data-fam></b><span class="s" data-from data-t="{e(n['ru3'])}">{e(n['ru3'].replace('{a}', a0))}</span></div></div></div></section>''' + bankcmp(L, D['amt'])

def _country_main(c, lg, navpath=None):
    D = COUNTRY[(c, lg)]; L = LANGS[lg]
    mq = ''.join(f'<span>{t}</span><i></i>' for _, a, b in D['trust'] for t in (a, b)) * 4
    steps = ''.join(f'<div class="hw"><span class="c">{i+1}</span><div><h3>{a}</h3><p>{b}</p></div></div>' for i, (a, b) in enumerate(D['steps']))
    hs = help_page.HS[lg]; hw = help_page.WAYS[c]
    how = lambda i: f'<a class="howto" href="{help_page.link(lg, hw[i])}">{e(hs["howto"])}</a>' if i < len(hw) and hw[i] else ''
    ways = ''.join(f'<div class="way"><div class="cur">{e(t)}</div><div><h3>{a}</h3><p>{b}</p>{how(i)}</div><span class="pill {st}">{p}</span></div>' for i, (t, a, b, p, st) in enumerate(D['topup']))
    rows = ''.join(f'<div><span>{v:,} {"₽" if c=="ru" else "AED"}</span><b data-row="{v}" data-c="{c}"></b></div>' for v in D['rows'])
    return hero(L, D, c, navpath=navpath) + f'''
<div class="mq" aria-hidden="true"><div>{mq}</div></div>
{why(L, D, c)}
<section class="stp" id="how"><div class="w"><div class="sh"><div class="kick">{L['how']}</div><h2>{D['how_h']}</h2></div><div class="track"><i aria-hidden="true">₹</i>{steps}</div><a class="hmore" href="{help_page.link(lg, 'ru' if c == 'ru' else 'uae')}"><i aria-hidden="true">?</i>{e(hs['steps'])}</a></div></section>
<section class="sec"><div class="w n"><div class="sh"><div class="kick">{L['topup']}</div><h2>{D['topup_h']}</h2></div><div class="ways">{ways}</div></div></section>
<section class="rate"><div class="w"><div class="rgrid"><div><h2 class="kick"><i></i>{D['rate_h']} · <span data-r="date" data-c="{c}"></span></h2><div class="rbig" data-r="{D['big']}"></div><p>{D['rate_note']}</p><p class="rl"><a href="{D['rate_link'][0]}">{D['rate_link'][1]}</a></p></div>
<div><div class="rt">{rows}</div><p class="fine">{L['approx']}</p></div></div></div></section>
{common_tail(L, D['hi'])}
{faq_sec(L, D['faq'], c)}'''

def country_page(c, lg):
    D = COUNTRY[(c, lg)]; L = LANGS[lg]
    g = GROUP_RU if c == 'ru' else GROUP_AE
    alts = [(k, p) for k, p in g.items()] + [('x-default', g['en'])]
    page = head(L, D['title'], D['desc'], D['path'], alts, ld=[ORG, faq_ld(D['faq'])], og=(f'og-{c}-{lg}.png' if os.path.exists(f'src/img/og-{c}-{lg}.png') else f'og-{c}-en.png')) + country_main(c, lg) + deep(final_and_foot(L), c, lg)
    return D['path'], page

def rate_page(path, D):
    L = D['L']; c = D['c']
    alts = [('en', '/rub-to-inr'), ('ru', '/ru/rub-to-inr'), ('x-default', '/rub-to-inr')] if c == 'ru' else None
    rows = ''.join(f'<div><span>{v:,} {"₽" if c=="ru" else "AED"}</span><b data-row="{v}" data-c="{c}"></b></div>' for v in D['rows'])
    page = head(L, D['title'], D['desc'], path, alts, ld=[ORG, faq_ld(D['faq'])], og=f'og-{c}-{L["lang"]}.png') + f'''<header class="hero"><div class="mandala" aria-hidden="true">{MANDALA}</div><div class="w">{nav(L, None, path)}
<div class="hgrid"><div class="hl"><h1>{e(D['h1'])}</h1><div class="rbig" data-r="{D['big']}"></div><p class="sub">{D['note']} <span data-r="date" data-c="{c}"></span></p>
<div class="rt">{rows}</div><div class="cta"><a class="b1" href="{D['cta'][0]}">{D['cta'][1]}</a></div></div>{calc(L, c, D['cur'], D['amt'], D['quick'], D['line'])}</div></div></header>
{bankcmp(L, D['amt']) if c == 'ru' else ''}{faq_sec(L, D['faq'], c)}{common_tail(L)}{final_and_foot(L)}'''
    return path, deep(page, c, L['lang'])

def uniq_ids(h, sfx):
    # the home page holds two copies of the page; anchors need their own ids in the second copy
    for i in ('how', 'install'):
        h = h.replace(f'id="{i}"', f'id="{i}-{sfx}"')
    return h

def one_h1(h):
    # the hidden Russia view on the home page: its headline is styled like H1 but is not a second H1 for search engines
    return h.replace('<h1', '<p role="heading" aria-level="2" class="h1"', 1).replace('</h1>', '</p>', 1)

def home_page():
    # Same full landing as the country pages. Both countries are in the page; the UAE / Russia switch swaps them in place.
    L = EN
    faq = COUNTRY[('ae', 'en')]['faq'] + [q for q in COUNTRY[('ru', 'en')]['faq'] if q not in COUNTRY[('ae', 'en')]['faq']]
    page = head(L, 'Send money to India from Russia or UAE, no fee | Barkat', 'Send rupees to UPI or any Indian bank. Russia: Central Bank rate, cash pickup in Moscow. UAE: up to +7% to your transfer, no fee.', '/', ld=[ORG, {"@context": "https://schema.org", "@type": "WebSite", "name": "Barkat", "url": SITE}, faq_ld(faq)])
    page += f'<div data-cv="ae">{country_main("ae", "en", "/")}</div><div data-cv="ru" hidden>{one_h1(uniq_ids(country_main("ru", "en", "/#ru"), "ru"))}</div>' + deep(final_and_foot(L), "ae", "en").replace('href="' + BOT, 'data-shared-bot href="' + BOT)
    return '/', page

def legal_page(path, title):
    L = EN
    page = head(L, f'{title} | Barkat', title, path, noindex=True) + f'''<header class="hero slim"><div class="w">{nav(L, None, '/')}</div></header><main class="legal"><h1>{title}</h1><p>This document will be published here soon. Questions: <a href="{MGR}">@barkat_help</a> or <a href="mailto:{MAIL}">{MAIL}</a>.</p></main>{final_and_foot(L)}'''
    return path, page

def write(path, page):
    fp = os.path.join(OUT, path.strip('/') + '.html') if path != '/' else os.path.join(OUT, 'index.html')
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, 'w').write(page)

if __name__ == '__main__':
    # The help screens (110 pictures) are kept once: in src/help here, or only in dist/assets/help in the repository.
    # A build without src/help keeps the pictures that are already in dist.
    kept = None
    if not os.path.isdir('src/help') and os.path.isdir(OUT + '/assets/help'):
        kept = tempfile.mkdtemp(dir='.'); shutil.move(OUT + '/assets/help', kept + '/help')
    shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT + '/assets/fonts')
    if kept: shutil.move(kept + '/help', OUT + '/assets/help'); os.rmdir(kept)   # back at once, so a failed build cannot lose them
    pages = [home_page()] + [country_page(c, l) for (c, l) in COUNTRY] + [rate_page(p, d) for p, d in RATEPAGES.items()]
    pages += [legal_page('/terms', 'Terms of use'), legal_page('/privacy', 'Privacy policy')]
    pages += help_page.pages(sys.modules[__name__])
    for p, h in pages: write(p, h)
    # 404
    open(OUT + '/404.html', 'w').write(legal_page('/404', 'Page not found')[1].replace('This document will be published here soon.', 'This page does not exist. Go to <a href="/">the home page</a>.'))
    # assets
    # design v2 lives in style2.css / app2.js: the v1 files stay in the repository, so a page cached from before the redesign still finds its own styles
    shutil.copy('src/style.css', OUT + '/assets/style2.css'); shutil.copy('src/app.js', OUT + '/assets/app2.js')
    for f in os.listdir('src/fonts'): shutil.copy('src/fonts/' + f, OUT + '/assets/fonts/' + f)   # Anek and the small tag fonts, made by make_fonts.py
    F = 'node_modules/@fontsource/'
    for sub in ('latin', 'cyrillic'):
        for w in (400, 600, 800): shutil.copy(f'{F}inter/files/inter-{sub}-{w}-normal.woff2', f'{OUT}/assets/fonts/inter-{sub}-{w}.woff2')
    for w in (400, 700):
        shutil.copy(f'{F}noto-naskh-arabic/files/noto-naskh-arabic-arabic-{w}-normal.woff2', f'{OUT}/assets/fonts/noto-naskh-{w}.woff2')
    for f in os.listdir('src/img'): shutil.copy('src/img/' + f, OUT + '/assets/' + f)
    # help: styles, script, the shared text file and the screens (src/help, made from the prototype and the live bot)
    help_page.assets(sys.modules[__name__])
    if os.path.isdir('src/help'):
        os.makedirs(OUT + '/assets/help', exist_ok=True)
        for f in sorted(os.listdir('src/help')): shutil.copy('src/help/' + f, OUT + '/assets/help/' + f)
    assert not help_page.missing_pictures(sys.modules[__name__]), help_page.missing_pictures(sys.modules[__name__])[:5]
    open(f'{OUT}/{YANDEX_VERIFY[0]}', 'wb').write(YANDEX_VERIFY[1])
    open(f'{OUT}/{GOOGLE_VERIFY[0]}', 'wb').write(GOOGLE_VERIFY[1])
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
