// Barkat help page. The whole text is in the page; this script shows one part at a time and follows the address:
// /help            the country choice
// /help#ru         the list of guides for Russia (#uae for the UAE)
// /help#ru-qr      one guide
// /help#ru-qr-3    one guide, scrolled to step 3
// /help?c=uae#send-upi   a guide that both countries share, opened for a client in the UAE
(function () {
  var doc = document, root = doc.documentElement;
  var views = [].slice.call(doc.querySelectorAll('.help [data-v]'));
  if (!views.length) return;
  window.__hp = 1;
  var country = null;
  try { var c = localStorage.getItem('bk-help-country'); if (c === 'ru' || c === 'uae') country = c; } catch (e) {}
  var qs = /[?&]c=(ru|uae)(?:&|$)/.exec(location.search); if (qs) country = qs[1];
  function save(c) { country = c; try { localStorage.setItem('bk-help-country', c); } catch (e) {} }
  var last = '';
  function route() {
    var h = '';
    try { h = decodeURIComponent((location.hash || '').slice(1)); } catch (e) {}
    var el = h ? doc.getElementById(h) : null, view = null, step = null;
    if (el && el.hasAttribute('data-v') && el.closest('.help')) view = el;
    else if (el && el.closest('.help [data-v]')) { view = el.closest('[data-v]'); step = el; }
    if (!view) view = doc.getElementById('home');
    var kind = view.getAttribute('data-v'), gc = view.getAttribute('data-c');
    if (kind === 'ru' || kind === 'uae') save(kind);
    if (gc === 'ru' || gc === 'uae') save(gc);
    views.forEach(function (v) { v.classList.toggle('on', v === view); });
    root.classList.toggle('hin', kind !== 'home');
    // a guide that both countries share: the way back and the next guide depend on the client's country
    [].forEach.call(view.querySelectorAll('[data-back]'), function (a) { if (gc === 'all') a.setAttribute('href', '#' + (country || 'home')); });
    [].forEach.call(view.querySelectorAll('[data-nc]'), function (a) { a.hidden = a.getAttribute('data-nc') !== country; });
    // the language links keep the place
    [].forEach.call(doc.querySelectorAll('.bar .langs a'), function (a) { a.setAttribute('href', a.getAttribute('href').split('#')[0] + (location.hash || '')); });
    if (step) step.scrollIntoView();
    else if (view.id !== last) window.scrollTo(0, 0);
    last = view.id;
  }
  window.addEventListener('hashchange', route);
  route();
})();
