/* TEDBIKE 計算器共用介面：網址參數（#hash）、複製、分享、GA4 事件。
 * GA4 只送事件名稱與計算器名稱，不送任何身高、體重、跨下長度、胎壓等數值。
 * 分享網址把輸入放在 # 之後；頁面的 gtag config 已固定 page_location 不含 #，數值不會進入 GA。
 */
(function () {
  'use strict';
  var U = window.TBUI = {};
  U.track = function (name, calc) {
    try { if (window.gtag) gtag('event', name, { calculator: calc, page_path: location.pathname }); } catch (e) {}
  };
  U.readHash = function () {
    var o = {};
    (location.hash || '').replace(/^#/, '').split('&').forEach(function (kv) {
      var p = kv.split('='); if (p[0]) o[decodeURIComponent(p[0])] = decodeURIComponent(p[1] || '');
    });
    return o;
  };
  U.shareUrl = function (params) {
    var q = Object.keys(params).filter(function (k) { return params[k] !== '' && params[k] != null; })
      .map(function (k) { return encodeURIComponent(k) + '=' + encodeURIComponent(params[k]); }).join('&');
    return location.origin + location.pathname + (q ? '#' + q : '');
  };
  U.copy = function (text, btn) {
    var done = function (ok) {
      if (!btn) return; var t = btn.getAttribute('data-label') || btn.textContent;
      btn.setAttribute('data-label', t); btn.textContent = ok ? '已複製' : '請手動複製';
      setTimeout(function () { btn.textContent = t; }, 1800);
    };
    if (navigator.clipboard && window.isSecureContext) { navigator.clipboard.writeText(text).then(function () { done(true); }, function () { fallback(); }); }
    else fallback();
    function fallback() {
      var ta = document.createElement('textarea'); ta.value = text; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select(); var ok = false; try { ok = document.execCommand('copy'); } catch (e) {} document.body.removeChild(ta); done(ok);
    }
  };
  U.share = function (title, url, btn) {
    if (navigator.share) { navigator.share({ title: title, url: url }).catch(function () {}); return; }
    U.copy(url, btn);
  };
  /* calculator_start：第一次修改輸入；calculator_complete：使用者操作後得到有效結果（每次載入最多一次） */
  U.lifecycle = function (calc) {
    var started = false, completed = false, t = null;
    return {
      input: function () { if (!started) { started = true; U.track('calculator_start', calc); } },
      result: function (ok) {
        if (!started || completed || !ok) return;
        clearTimeout(t); t = setTimeout(function () { completed = true; U.track('calculator_complete', calc); }, 1200);
      }
    };
  };
  U.fieldError = function (el, msg) {
    if (!el) return;
    var id = el.id + '-err', box = document.getElementById(id);
    if (msg) {
      el.setAttribute('aria-invalid', 'true'); el.setAttribute('aria-describedby', id);
      if (!box) { box = document.createElement('div'); box.id = id; box.className = 'ferr'; el.parentNode.appendChild(box); }
      box.textContent = msg;
    } else {
      el.removeAttribute('aria-invalid'); if (box) box.parentNode.removeChild(box);
    }
  };
})();
