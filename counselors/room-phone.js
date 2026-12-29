/* Counselors' Room on phones (Dec 29, 2026).
   1. Phone menu: on screens 750px wide or less, the row of small menu links becomes one large
      "Menu" button that opens a list of the pages. Computers keep the menu as it is.
   2. Box height: inside the Wix page, this sends the page's height to the Wix page, so the Wix
      custom code "Counselors' Room box fits its page on phones" can make the box as tall as the
      page on phones (no inner scroll bar). While the box is grown, pop-ups and page jumps are
      placed using the part of the page that is on screen, which the Wix page sends back.
   Added to every Counselors' Room page by tools/add_room_phone.py. */
(function () {
  if (window.__bcRoomPhone) return; window.__bcRoomPhone = true;
  var PHONE = 750;
  var doc = document, root = doc.documentElement;

  var css =
    '.nav .bcm-btn{display:none}' +
    '@media (max-width:' + PHONE + 'px){' +
    'html body .nav.bcm{display:flex!important;flex-wrap:wrap!important;justify-content:center!important;align-items:center!important;gap:0!important;padding:16px 12px 12px!important}' +
    'html body .nav.bcm .brand{flex:1 0 100%!important;text-align:center!important;margin:0 0 12px!important}' +
    'html body .nav.bcm>a,html body .nav.bcm>i.sep{display:none!important}' +
    'html body .nav.bcm .bcm-btn{display:flex;align-items:center;justify-content:space-between;gap:12px;width:100%;box-sizing:border-box;min-height:54px;margin:0;padding:10px 18px;border:2px solid #c9a227;border-radius:12px;background:rgba(255,255,255,.06);color:#fff;font:bold 21px/1.2 Georgia,"Times New Roman",serif;letter-spacing:0;text-align:left;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
    'html body .nav.bcm .bcm-btn .bcm-ic{display:inline-block;width:22px;margin-right:10px;font-size:22px;line-height:1}' +
    'html body .nav.bcm .bcm-btn .bcm-cur{display:inline-flex;align-items:center;gap:8px;color:#c9a227;font-weight:normal;font-size:17px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:55%}' +
    'html body .nav.bcm .bcm-btn .bcm-ar{display:inline-block;transition:transform .15s}' +
    'html body .nav.bcm.bcm-open .bcm-btn .bcm-ar{transform:rotate(180deg)}' +
    'html body .nav.bcm.bcm-open .bcm-btn{margin-bottom:8px}' +
    'html body .nav.bcm.bcm-open>a{display:flex!important;align-items:center!important;flex:1 0 100%!important;box-sizing:border-box!important;min-height:52px;margin:0!important;padding:12px 18px!important;gap:10px!important;border:0!important;border-top:1px solid rgba(255,255,255,.18)!important;border-radius:0!important;background:transparent!important;color:#e9edf5!important;font:20px/1.3 Georgia,"Times New Roman",serif!important;font-weight:normal!important;letter-spacing:0!important;white-space:normal!important;text-align:left!important;text-decoration:none!important}' +
    'html body .nav.bcm.bcm-open>a:active{background:rgba(255,255,255,.08)!important}' +
    'html body .nav.bcm.bcm-open>a.on,html body .nav.bcm.bcm-open>a[aria-current]{color:#c9a227!important;font-weight:bold!important}' +
    'html body .nav.bcm.bcm-open>a svg{width:17px!important;height:17px!important;flex:0 0 17px}' +
    '}' +
    /* While the Wix box is grown, the page cannot scroll by itself, so fixed pop-ups are placed
       in the part of the page that is on screen (sent by the Wix page). */
    'html.bc-grown .pv,html.bc-grown .ov{position:absolute!important;top:var(--bc-vtop,0px)!important;bottom:auto!important;height:var(--bc-vh,100vh)!important}' +
    '@media (max-width:560px){html.bc-grown #pop{position:absolute!important;top:calc(var(--bc-vtop,0px) + var(--bc-vh,100vh))!important;bottom:auto!important;transform:translateY(-100%);max-height:calc(var(--bc-vh,100vh) * .7)!important}}' +
    'html.bc-grown #pkbox{position:absolute!important;top:calc(var(--bc-vtop,0px) + var(--bc-vh,100vh) - 12px)!important;bottom:auto!important;transform:translateY(-100%)}';

  function addStyle() {
    if (doc.getElementById('bc-room-phone-css')) return;
    var s = doc.createElement('style'); s.id = 'bc-room-phone-css'; s.textContent = css;
    (doc.head || root).appendChild(s);
  }

  function menu() {
    var navs = doc.querySelectorAll('.nav');
    for (var i = 0; i < navs.length; i++) {
      var nav = navs[i];
      if (nav.classList.contains('bcm') || !nav.querySelector(':scope > .brand') || nav.querySelectorAll(':scope > a').length < 4) continue;
      nav.classList.add('bcm');
      var cur = nav.querySelector(':scope > a.on, :scope > a[aria-current]');
      var label = cur ? (cur.textContent || '').replace(/\s+/g, ' ').trim() : '';
      var btn = doc.createElement('button');
      btn.type = 'button'; btn.className = 'bcm-btn';
      btn.setAttribute('aria-expanded', 'false');
      btn.innerHTML = '<span><span class="bcm-ic" aria-hidden="true">&#9776;</span>Menu</span>' +
        '<span class="bcm-cur">' + (label ? '<span class="bcm-lab"></span>' : '') + '<span class="bcm-ar" aria-hidden="true">&#9662;</span></span>';
      if (label) btn.querySelector('.bcm-lab').textContent = label;
      var brand = nav.querySelector(':scope > .brand');
      nav.insertBefore(btn, brand.nextSibling);
      btn.addEventListener('click', (function (n, b) {
        return function () {
          var open = !n.classList.contains('bcm-open');
          n.classList.toggle('bcm-open', open);
          b.setAttribute('aria-expanded', open ? 'true' : 'false');
        };
      })(nav, btn));
    }
  }

  function start() { addStyle(); menu(); }
  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', start); else start();

  /* ---- Height of the page, for the Wix box (only inside another page) ---- */
  if (window.parent === window) return;
  var grown = false, vtop = 0, vh = window.innerHeight, sent = 0, last = 0;

  function measure() {
    var b = doc.body; if (!b) return 0;
    var cs = getComputedStyle(b), r = b.getBoundingClientRect();
    return Math.ceil(r.top + (window.pageYOffset || 0) + b.scrollHeight + (parseFloat(cs.marginBottom) || 0));
  }
  function send(force) {
    var h = measure(); if (!h) return;
    if (!force && Math.abs(h - last) < 2) return;
    if (++sent > 400) return; // safety stop
    last = h;
    try { window.parent.postMessage({ type: 'bc-room-height', h: h }, '*'); } catch (e) {}
  }
  function beat() { send(true); sent = Math.max(0, sent - 1); }
  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', function () { send(true); }); else send(true);
  window.addEventListener('load', function () { send(true); });
  try { new ResizeObserver(function () { send(false); }).observe(doc.body || root); } catch (e) {}
  setInterval(beat, 2000);

  window.addEventListener('message', function (e) {
    if (e.source !== window.parent) return;
    var d = e.data; if (!d || d.type !== 'bc-room-view') return;
    grown = !!d.grown;
    root.classList.toggle('bc-grown', grown);
    vtop = Math.max(0, +d.top || 0); vh = Math.max(100, +d.vh || window.innerHeight);
    root.style.setProperty('--bc-vtop', vtop + 'px');
    root.style.setProperty('--bc-vh', vh + 'px');
  });

  /* While grown, scrolling inside this page does nothing, so ask the Wix page to scroll instead. */
  function askScroll(y) { try { window.parent.postMessage({ type: 'bc-room-scroll', y: Math.max(0, Math.round(y)) }, '*'); } catch (e) {} }
  var origInto = Element.prototype.scrollIntoView;
  Element.prototype.scrollIntoView = function (o) {
    if (!grown) return origInto.apply(this, arguments);
    var r = this.getBoundingClientRect(), y = r.top + (window.pageYOffset || 0);
    var block = (o && typeof o === 'object') ? o.block : (o === false ? 'end' : 'start');
    if (block === 'nearest' && y >= vtop && y + r.height <= vtop + vh) return;
    if (block === 'center') y -= Math.max(0, (vh - r.height) / 2);
    else if (block === 'end') y -= Math.max(0, vh - r.height);
    else y -= 8;
    askScroll(y);
  };
  function wrapScroll(name) {
    var orig = window[name]; if (typeof orig !== 'function') return;
    window[name] = function (a, b) {
      if (!grown) return orig.apply(window, arguments);
      askScroll(a && typeof a === 'object' ? (+a.top || 0) : (+b || 0));
    };
  }
  wrapScroll('scrollTo'); wrapScroll('scroll');
  doc.addEventListener('click', function (e) {
    if (!grown || e.defaultPrevented || !e.target || !e.target.closest) return;
    var a = e.target.closest('a[href^="#"]'); if (!a) return;
    var id = (a.getAttribute('href') || '').slice(1); if (!id) return;
    try { id = decodeURIComponent(id); } catch (x) {}
    var t = id === 'top' ? doc.body : (doc.getElementById(id) || doc.getElementsByName(id)[0]);
    if (!t) return;
    e.preventDefault();
    t.scrollIntoView();
  });
})();
