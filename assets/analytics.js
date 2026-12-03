// 官網流量分析：Google Analytics 4（GA4）＋ Microsoft Clarity
// - 兩個 ID 填好才會啟動；空白＝什麼都不載入
// - 等頁面載完、瀏覽器空閒時才載入，不擋住文字與圖片顯示
// - 本機測試（localhost）不載入，避免自己的測試混進數據
(function () {
  var GA_ID = 'G-82F3JY6RQ2';       // 例：G-XXXXXXXXXX（GA4 → 管理 → 資料串流 → 評估 ID）
  var CLARITY_ID = 'zlrshii95t';  // 例：abcd1234ef（Clarity → Settings → Overview → Project ID）

  var host = location.hostname;
  var isLocal = host === 'localhost' || host === '127.0.0.1';
  var off = isLocal || (!GA_ID && !CLARITY_ID);
  // 預覽網址的流量標成測試，正式報表可以濾掉
  var isPreview = host !== 'otshih.com';

  function loadGA() {
    if (!GA_ID) return;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('js', new Date());
    window.gtag('config', GA_ID, isPreview ? { debug_mode: true, traffic_type: 'internal' } : {});
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID;
    document.head.appendChild(s);
  }

  function loadClarity() {
    if (!CLARITY_ID) return;
    (function (c, l, a, r, i, t, y) {
      c[a] = c[a] || function () { (c[a].q = c[a].q || []).push(arguments); };
      t = l.createElement(r); t.async = 1; t.src = 'https://www.clarity.ms/tag/' + i;
      y = l.getElementsByTagName(r)[0]; y.parentNode.insertBefore(t, y);
    })(window, document, 'clarity', 'script', CLARITY_ID);
    if (isPreview) window.clarity('set', 'env', 'preview');
  }

  function start() {
    loadGA();
    loadClarity();
    flush();
  }

  // ── 按鈕追蹤（2026-12-03）──────────────────────────────
  // 送到 GA4 的事件：
  //   invite_click   點「邀約合作」（跳到聯絡區）
  //   email_click    點「寄信給昱廷」或信箱（真正開始聯絡）
  //   courses_click  點到「課程邀約」頁
  //   cta_click      任何掛 data-cta="名稱" 的按鈕（cta 參數＝名稱）
  //   generate_lead  留 Email 成功（由表單程式呼叫 window.otTrack('generate_lead', {...})）
  // GA 還沒載入前點的，先排隊，載入後補送。
  var queue = [];
  var ready = false;
  function send(name, params) {
    params = params || {};
    params.page_path = location.pathname;
    if (window.gtag) window.gtag('event', name, params);
    if (window.clarity) window.clarity('event', name);
  }
  function flush() {
    ready = true;
    while (queue.length) { var q = queue.shift(); send(q[0], q[1]); }
  }
  window.otTrack = function (name, params) {
    if (ready) send(name, params);
    else queue.push([name, params]);
  };

  function where(el) {
    var sec = el.closest('nav, header, section, footer, aside');
    if (!sec) return 'page';
    if (sec.tagName === 'NAV') return 'nav';
    return sec.id || sec.tagName.toLowerCase();
  }

  document.addEventListener('click', function (e) {
    var el = e.target.closest && e.target.closest('a, button');
    if (!el) return;
    var href = el.getAttribute('href') || '';
    var label = (el.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 40);
    var base = { cta_position: where(el), cta_text: label };
    if (el.dataset && el.dataset.cta) {
      base.cta = el.dataset.cta;
      window.otTrack('cta_click', base);
      return;
    }
    if (el.classList.contains('contact-cta') || href.indexOf('mailto:') === 0) {
      window.otTrack('email_click', base);
    } else if (/(^|\/)#contact$/.test(href)) {
      window.otTrack('invite_click', base);
    } else if (/^(https:\/\/otshih\.com)?\/courses\/?(#.*)?$/.test(href)) {
      window.otTrack('courses_click', base);
    }
  }, true);

  function whenIdle() {
    if ('requestIdleCallback' in window) requestIdleCallback(start, { timeout: 2000 });
    else setTimeout(start, 1);
  }

  if (off) {
    // 本機測試：不載入 GA／Clarity，事件只印在主控台，方便檢查
    send = function (name, params) { console.info('[otTrack]', name, params); };
    flush();
  } else if (document.readyState === 'complete') whenIdle();
  else window.addEventListener('load', whenIdle);
})();
