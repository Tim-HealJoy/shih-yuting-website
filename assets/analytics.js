// 官網流量分析：Google Analytics 4（GA4）＋ Microsoft Clarity
// - 兩個 ID 填好才會啟動；空白＝什麼都不載入
// - 等頁面載完、瀏覽器空閒時才載入，不擋住文字與圖片顯示
// - 本機測試（localhost）不載入，避免自己的測試混進數據
(function () {
  var GA_ID = 'G-82F3JY6RQ2';       // 例：G-XXXXXXXXXX（GA4 → 管理 → 資料串流 → 評估 ID）
  var CLARITY_ID = 'zlrshii95t';  // 例：abcd1234ef（Clarity → Settings → Overview → Project ID）

  var host = location.hostname;
  if (host === 'localhost' || host === '127.0.0.1') return;
  if (!GA_ID && !CLARITY_ID) return;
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
  }

  function whenIdle() {
    if ('requestIdleCallback' in window) requestIdleCallback(start, { timeout: 2000 });
    else setTimeout(start, 1);
  }

  if (document.readyState === 'complete') whenIdle();
  else window.addEventListener('load', whenIdle);
})();
