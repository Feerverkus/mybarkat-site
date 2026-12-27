// Barkat site: live rates + calculator. No libraries.
(function () {
  var FALLBACK = { ru: { date: '2026-12-24', rub_per_inr: 0.8862 }, ae: { date: '2026-12-24', inr_per_aed_market: 25.3, barkat_markup: 0.07, barkat_markup_cash: 0.05 }, fallback: true };
  var R = FALLBACK;
  var lang = document.documentElement.lang || 'en';
  var inr = function (n) { return '₹' + Math.round(n).toLocaleString('en-IN'); };
  var num = function (n) { return Math.round(n).toLocaleString('en-US'); };
  var dmy = function (iso) { var p = String(iso || '').split('-'); return p.length === 3 ? p[2] + '.' + p[1] + '.' + p[0] : ''; };
  var rubPerInr = function () { return R.ru.rub_per_inr; };
  var mkt = function () { return R.ae.inr_per_aed_market; };
  // UAE bonus by top-up method: bank transfer or own USDT (barkat_markup), cash (barkat_markup_cash). The switch in the calculator sets data-m on the form.
  var mk = function (cash) { var a = R.ae; return cash ? (a.barkat_markup_cash != null ? a.barkat_markup_cash : Math.min(a.barkat_markup, 0.05)) : a.barkat_markup; };
  var pctS = function (x) { return '+' + String(Math.round(x * 1000) / 10) + '%'; };
  var aedB = function (cash) { return mkt() * (1 + mk(cash)); };
  var aeLine = function (cash) { return '1 AED = ₹' + aedB(cash).toFixed(2) + ' (' + pctS(mk(cash)) + ')'; };
  var conv = function (c, v, cash) { v = Math.max(0, +v || 0); return c === 'ae' ? v * aedB(cash) : v / rubPerInr(); };
  // "Typical exchange house" on the page: market rate minus 0.5% and a fee of 20 AED per transfer (the page says so under the comparison).
  var house = function (v) { return Math.max(0, v - 20) * mkt() * 0.995; };
  // "A large bank's app" on the Russia pages is an estimate from one dated check, the page says so under the comparison:
  // a rate worse than the Central Bank rate by data-mk, a fee of data-fee with a minimum of data-min rubles.
  var bank = function (w, v, g, cur) {
    if (!w || !(v > 0)) return;
    var bb = w.querySelector('[data-bk="bank"]'), bo = w.querySelector('[data-bk="our"]'); if (!bb || !bo) return;   // a page cached from before this block became live
    var mk = +w.dataset.mk, fee = +w.dataset.fee, min = +w.dataset.min, net = v / (1 + fee);
    if (net * fee < min) net = Math.max(0, v - min);
    var b = net / (rubPerInr() * (1 + mk)), p = (Math.min(b, g) / (g || 1) * 100).toFixed(2) + '%';
    fill(w.querySelector('[data-bk-h]'), { a: num(v) + cur });
    q('[data-bk-bar]', w).forEach(function (e) { if (e.classList.contains('b1o')) e.style.flex = '0 0 ' + p; else e.style.width = p; });
    bb.textContent = inr(b); bo.textContent = inr(g);
    fill(w.querySelector('[data-bk-d]'), { v: inr(Math.max(0, g - b)) });
  };
  var fill = function (el, map) { if (!el) return; var t = el.getAttribute('data-t') || ''; for (var k in map) t = t.replace('{' + k + '}', map[k]); el.textContent = t; };
  var TT = {
    hi: { send: function (x) { return x + ' घर भेजें'; }, note: function (d, f) { return (f ? 'उदाहरण, रेट ' : 'रेट ') + d + '। भेजने से पहले ऐप में सही रकम दिखती है।'; }, cb: 'सेंट्रल बैंक' },
    ml: { send: function (x) { return x + ' നാട്ടിലേക്ക് അയയ്ക്കുക'; }, note: function (d, f) { return (f ? 'ഉദാഹരണം, നിരക്ക് ' : 'നിരക്ക് ') + d + '. അയയ്ക്കുന്നതിന് മുമ്പ് കൃത്യമായ തുക ആപ്പിൽ കാണാം.'; }, cb: 'സെൻട്രൽ ബാങ്ക്' },
    ur: { send: function (x) { return x + ' گھر بھیجیں'; }, note: function (d, f) { return (f ? 'مثال، ریٹ ' : 'ریٹ ') + d + '۔ بھیجنے سے پہلے ایپ میں صحیح رقم نظر آتی ہے۔'; }, cb: 'سینٹرل بینک' },
    ru: { send: function (x) { return 'Отправить ' + x + ' домой'; }, note: function (d, f) { return (f ? 'Пример по курсу на ' : 'Курс на ') + d + '. Точная сумма показывается в приложении до отправки.'; }, cb: 'ЦБ РФ' },
    en: { send: function (x) { return 'Send ' + x + ' home'; }, note: function (d, f) { return (f ? 'Example at the rate on ' : 'Rate on ') + d + '. The exact amount is shown in the app before you send.'; }, cb: 'Central Bank' }
  };
  var T = TT[lang] || TT.en;
  var q = function (s, root) { return (root || document).querySelectorAll(s); };

  function paint() {
    q('[data-r="ru-line"]').forEach(function (e) { e.textContent = '1 ₽ = ₹' + (1 / rubPerInr()).toFixed(4) + ' (' + T.cb + ')'; });
    q('[data-r="ru-big"]').forEach(function (e) { e.textContent = '1 ₽ = ₹' + (1 / rubPerInr()).toFixed(4); });
    q('[data-r="ae-line"]').forEach(function (e) { var f = e.closest('form.calc'); e.textContent = aeLine(!!f && f.dataset.m === 'cash'); });
    q('[data-mp]').forEach(function (e) { e.textContent = pctS(mk(e.dataset.mp === 'cash')); });
    q('[data-r="ae-big"]').forEach(function (e) { e.textContent = '1 AED = ₹' + aedB().toFixed(2); });
    q('[data-r="date"]').forEach(function (e) { e.textContent = dmy(e.dataset.c === 'ae' ? R.ae.date : R.ru.date); });
    q('[data-row]').forEach(function (e) { e.textContent = inr(conv(e.dataset.c, e.dataset.row)); });
    q('[data-r="note"]').forEach(function (e) { e.textContent = T.note(dmy(e.dataset.c === 'ae' ? R.ae.date : R.ru.date), R.fallback); });
    q('form.calc').forEach(calc);
  }

  function calc(f) {
    var c = f.dataset.c, input = f.querySelector('input'), out = f.querySelector('[data-out]'), extra = f.querySelector('[data-extra]'), btn = f.querySelector('[data-send]');
    var v = Math.min(c === 'ae' ? 50000 : 1000000, parseInt(String(input.value).replace(/[^0-9]/g, ''), 10) || 0);
    var cash = c === 'ae' && f.dataset.m === 'cash';
    var g = conv(c, v, cash), s = inr(g), root = f.closest('[data-cv]') || document, cur = c === 'ae' ? ' AED' : ' ₽';
    out.textContent = s;
    out.style.setProperty('--k', s.length <= 7 ? 1 : s.length === 8 ? 0.88 : s.length === 9 ? 0.76 : 0.66);
    if (extra) fill(extra, { v: inr(Math.max(0, g - v * mkt())) });
    if (btn) btn.textContent = T.send(s);
    q('[data-q]', f).forEach(function (b) { b.classList.toggle('on', +b.dataset.q === v); });
    if (c === 'ae') {
      q('[data-m]', f).forEach(function (b) { var on = (b.dataset.m === 'cash') === cash; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on ? 'true' : 'false'); });
      var st = f.querySelector('[data-stk]'); if (st) st.textContent = pctS(mk(cash));
      var ln = f.querySelector('[data-r="ae-line"]'); if (ln) ln.textContent = aeLine(cash);
    }
    fill(f.parentNode.querySelector('[data-recv]'), { v: s });
    if (c === 'ru') bank(root.querySelector('[data-bank]'), v, g, cur);
    var w = root.querySelector('[data-why="' + c + '"]');
    if (!w) return;
    if (c === 'ae') {
      var top = g || 1, vals = { house: house(v), mkt: v * mkt(), our: g };
      fill(w.querySelector('[data-cmp-h]'), { a: num(v) + cur });
      q('[data-bar]', w).forEach(function (b) { b.style.width = (Math.min(vals[b.dataset.bar === 'our' ? 'mkt' : b.dataset.bar], top) / top * 100).toFixed(2) + '%'; });
      q('[data-v]', w).forEach(function (e) { e.textContent = inr(vals[e.dataset.v]); var d = e.parentNode.querySelector('[data-d]'); if (d) fill(d, { v: inr(Math.max(0, g - vals[e.dataset.v])) }); });
      fill(w.querySelector('[data-cmp-note]'), { d: dmy(R.ae.date), m: mkt().toFixed(2) });
    } else {
      var fam = w.querySelector('[data-fam]'); if (fam) fam.textContent = s;
      fill(w.querySelector('[data-from]'), { a: num(v) + cur });
    }
  }

  document.addEventListener('input', function (e) {
    var f = e.target.closest && e.target.closest('form.calc'); if (!f) return;
    var d = String(e.target.value).replace(/[^0-9]/g, '').slice(0, 7); e.target.value = d ? (+d).toLocaleString('en-US') : '';
    calc(f);
  });
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-q]');
    if (b) { var f = b.closest('form.calc'); f.querySelector('input').value = (+b.dataset.q).toLocaleString('en-US'); calc(f); }
    var m = e.target.closest && e.target.closest('[data-m]');
    if (m) { var fm = m.closest('form.calc'); fm.dataset.m = m.dataset.m; calc(fm); }
  });
  document.addEventListener('submit', function (e) { if (e.target.matches('form.calc')) e.preventDefault(); });

  // the date on the ticket, in the language of the page
  var today = ''; try { today = new Date().toLocaleDateString(lang === 'en' ? 'en-GB' : lang, { day: 'numeric', month: 'short' }); } catch (x) {}
  q('[data-today]').forEach(function (e) { e.textContent = today; });

  // Home page: both countries are in the page, the UAE / Russia switch swaps them in place.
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
