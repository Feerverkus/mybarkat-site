// Barkat site: live rates + calculator. No libraries.
(function () {
  var FALLBACK = { ru: { date: '2026-12-20', rub_per_inr: 0.9102 }, ae: { date: '2026-12-20', inr_per_aed_market: 25.24, barkat_markup: 0.05 }, fallback: true };
  var R = FALLBACK;
  var lang = document.documentElement.lang || 'en';
  var inr = function (n) { return Math.round(n).toLocaleString('en-IN'); };
  var dmy = function (iso) { var p = String(iso || '').split('-'); return p.length === 3 ? p[2] + '.' + p[1] + '.' + p[0] : ''; };
  var rubPerInr = function () { return R.ru.rub_per_inr; };
  var aedB = function () { return R.ae.inr_per_aed_market * (1 + R.ae.barkat_markup); };
  var conv = function (c, v) { v = Math.max(0, +v || 0); return c === 'ae' ? v * aedB() : v / rubPerInr(); };
  var house = function (v) { var m = R.ae.inr_per_aed_market; return Math.max(0, v * m * 0.985 - 35 * m); };
  var TT = {
    hi: { send: function (x) { return '₹' + x + ' घर भेजें'; }, more: ' औसत एक्सचेंज से ज़्यादा', note: function (d, f) { return (f ? 'उदाहरण, रेट ' : 'रेट ') + d + '। भेजने से पहले ऐप में सही रकम दिखती है।'; } },
    ml: { send: function (x) { return '₹' + x + ' നാട്ടിലേക്ക് അയയ്ക്കുക'; }, more: ' ശരാശരി എക്സ്ചേഞ്ചിനേക്കാൾ കൂടുതൽ', note: function (d, f) { return (f ? 'ഉദാഹരണം, നിരക്ക് ' : 'നിരക്ക് ') + d + '. അയയ്ക്കുന്നതിന് മുമ്പ് കൃത്യമായ തുക ആപ്പിൽ കാണാം.'; } },
    ur: { send: function (x) { return '₹' + x + ' گھر بھیجیں'; }, more: ' اوسط ایکسچینج سے زیادہ', note: function (d, f) { return (f ? 'مثال، ریٹ ' : 'ریٹ ') + d + '۔ بھیجنے سے پہلے ایپ میں صحیح رقم نظر آتی ہے۔'; } }
  };
  var T = TT[lang] ? TT[lang] : lang === 'ru'
    ? { send: function (x) { return 'Отправить ₹' + x + ' домой'; }, more: ' больше, чем в среднем обменнике', note: function (d, f) { return (f ? 'Пример по курсу на ' : 'Курс на ') + d + '. Точная сумма показывается в приложении до отправки.'; } }
    : { send: function (x) { return 'Send ₹' + x + ' home'; }, more: ' more than an average exchange house', note: function (d, f) { return (f ? 'Example at the rate on ' : 'Rate on ') + d + '. The exact amount is shown in the app before you send.'; } };

  function paint() {
    var q = function (s) { return document.querySelectorAll(s); };
    q('[data-r="ru-line"]').forEach(function (e) { e.textContent = '1 ₹ = ' + rubPerInr().toFixed(4).replace('.', lang === 'ru' ? ',' : '.') + ' ₽ (' + (lang === 'ru' ? 'ЦБ РФ' : 'CBR') + ')'; });
    q('[data-r="ru-big"]').forEach(function (e) { e.textContent = '1 ₽ = ₹' + (1 / rubPerInr()).toFixed(4); });
    q('[data-r="ae-line"]').forEach(function (e) { e.textContent = '1 AED = ₹' + aedB().toFixed(2) + ' (+' + Math.round(R.ae.barkat_markup * 100) + '%)'; });
    q('[data-r="ae-big"]').forEach(function (e) { e.textContent = '1 AED = ₹' + aedB().toFixed(2); });
    q('[data-r="date"]').forEach(function (e) { e.textContent = dmy(e.dataset.c === 'ae' ? R.ae.date : R.ru.date); });
    q('[data-row]').forEach(function (e) { e.textContent = '₹' + inr(conv(e.dataset.c, e.dataset.row)); });
    q('[data-r="note"]').forEach(function (e) { e.textContent = T.note(dmy(e.dataset.c === 'ae' ? R.ae.date : R.ru.date), R.fallback); });
    q('form.calc').forEach(calc);
  }

  function calc(f) {
    var c = f.dataset.c, input = f.querySelector('input'), out = f.querySelector('[data-out]'), extra = f.querySelector('[data-extra]'), btn = f.querySelector('[data-send]');
    var v = parseFloat(String(input.value).replace(/[^0-9.]/g, '')) || 0;
    var g = conv(c, v);
    out.textContent = '₹' + inr(g);
    if (extra) extra.textContent = '₹' + inr(Math.max(0, g - house(v))) + T.more;
    if (btn) btn.textContent = T.send(inr(g));
  }

  document.addEventListener('input', function (e) { var f = e.target.closest && e.target.closest('form.calc'); if (f) calc(f); });
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-q]');
    if (b) { var f = b.closest('form.calc'); f.querySelector('input').value = b.dataset.q; calc(f); }
  });
  document.addEventListener('submit', function (e) { if (e.target.matches('form.calc')) e.preventDefault(); });


  // Home page: both countries are in the page, the Russia / UAE switch swaps them in place.
  var views = document.querySelectorAll('[data-cv]');
  if (views.length) {
    var show = function (c) { views.forEach(function (v) { v.hidden = v.dataset.cv !== c; }); document.querySelectorAll('[data-shared-bot]').forEach(function (a) { a.href = a.href.replace(/start=(uae|russia)_/, 'start=' + (c === 'ru' ? 'russia' : 'uae') + '_'); }); };
    var tz = ''; try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch (x) {}
    var ruTz = /^(Europe\/(Moscow|Kaliningrad|Samara|Volgograd|Kirov|Astrakhan|Saratov|Ulyanovsk|Simferopol)|Asia\/(Yekaterinburg|Omsk|Novosibirsk|Barnaul|Tomsk|Novokuznetsk|Krasnoyarsk|Irkutsk|Chita|Yakutsk|Khandyga|Vladivostok|Ust-Nera|Magadan|Sakhalin|Srednekolymsk|Kamchatka|Anadyr))$/;
    var start = location.hash === '#ru' ? 'ru' : location.hash === '#uae' ? 'ae' : ruTz.test(tz) ? 'ru' : 'ae';
    show(start);
    document.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('[data-cv] .seg a');
      if (!a) return;
      e.preventDefault();
      var c = /russia/.test(a.getAttribute('href')) ? 'ru' : 'ae';
      show(c);
      history.replaceState(null, '', c === 'ru' ? '#ru' : '#uae');
    });
  }

  paint();
  fetch('/rates.json', { cache: 'no-cache' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
    if (j && j.ru && j.ru.rub_per_inr > 0.4 && j.ru.rub_per_inr < 2 && j.ae && j.ae.inr_per_aed_market > 10) { R = { ru: j.ru, ae: j.ae, fallback: false }; paint(); }
  }).catch(function () {});
})();
