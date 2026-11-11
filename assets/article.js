/* ===========================================================
   OTshih.com — 文章頁共用互動 v2（2026-11-11，參考 accuhit 部落格）
   自動產生：本文目錄、桌機側邊跟隨目錄、FAQ 折疊卡、分享列、
   閱讀進度條、回到頂端；導覽列陰影也在這裡處理。
   各篇只要在 </body> 前加：<script src="/assets/article.js?v=…" defer></script>
   =========================================================== */
(function () {
  const nav = document.getElementById('topnav');
  const prose = document.querySelector('article.prose');
  if (!prose) {
    if (nav) window.addEventListener('scroll', () => nav.classList.toggle('scrolled', window.scrollY > 20), { passive: true });
    return;
  }

  /* ---- 1. H2 加錨點 ---- */
  const h2s = [...prose.querySelectorAll('h2')];
  h2s.forEach((h, i) => { if (!h.id) h.id = 'sec-' + (i + 1); });
  const label = h => h.textContent.replace(/^[一二三四五六七八九十]+、/, '').trim();
  const items = () => h2s.map(h => '<li><a href="#' + h.id + '">' + label(h) + '</a></li>').join('');

  /* ---- 2. 內文目錄（放在第一個 H2 前） ---- */
  let tocInline = null;
  if (h2s.length >= 3) {
    tocInline = document.createElement('details');
    tocInline.className = 'toc';
    tocInline.open = true;
    tocInline.innerHTML = '<summary>本文目錄<span class="toc-count">' + h2s.length + ' SECTIONS</span></summary><ol>' + items() + '</ol>';
    h2s[0].before(tocInline);
  }

  /* ---- 3. FAQ 改折疊卡（H2 含 FAQ／常見問題／最常問，底下是 H3 問題＋段落答案） ---- */
  const faqH2 = h2s.find(h => /FAQ|常見問題|最常問/.test(h.textContent));
  if (faqH2 && faqH2.nextElementSibling && faqH2.nextElementSibling.tagName === 'H3') {
    const list = document.createElement('div');
    list.className = 'faq-list';
    const answers = [];
    let el = faqH2.nextElementSibling, n = 0, cur = null;
    while (el && el.tagName !== 'H2' && !el.classList.contains('callout')) {
      const next = el.nextElementSibling;
      if (el.tagName === 'H3') {
        n++;
        cur = document.createElement('details');
        cur.className = 'faq-item';
        if (n === 1) cur.open = true;
        const q = el.textContent.replace(/^Q\d*\s*[:：]\s*/, '');
        cur.innerHTML = '<summary><span class="q">Q' + n + '</span><span></span></summary><div class="faq-a"></div>';
        cur.querySelector('summary span:last-child').textContent = q;
        list.append(cur);
        answers.push(cur.querySelector('.faq-a'));
        el.remove();
      } else if (cur) {
        cur.querySelector('.faq-a').append(el);
      }
      el = next;
    }
    if (n) {
      faqH2.after(list);
      /* 最後一題只收第一段（＋緊接的清單／表格），後面的結語留在 FAQ 外面 */
      const last = answers[answers.length - 1];
      const kids = [...last.children];
      let keep = 1;
      while (keep < kids.length && /^(UL|OL)$|table-wrap/.test(kids[keep].tagName + ' ' + kids[keep].className)) keep++;
      kids.slice(keep).reverse().forEach(k => list.after(k));
      /* 答案開頭的「A：」拿掉，卡片已經有 Q 標記 */
      answers.forEach(a => {
        const p = a.querySelector('p');
        const t = p && p.firstChild;
        if (t && t.nodeType === 3) t.textContent = t.textContent.replace(/^\s*A\s*[:：]\s*/, '');
      });
    }
  }

  /* ---- 4. 桌機側邊目錄＋目前段落 ---- */
  let side = null, links = [];
  if (h2s.length >= 3) {
    side = document.createElement('aside');
    side.className = 'toc-side';
    side.setAttribute('aria-label', '本文目錄');
    side.innerHTML = '<div class="ts-title">本文目錄</div><ol>' + items() + '</ol>' +
      '<a class="ts-cta" href="/courses/"><strong>邀請昱廷演講／帶工作坊</strong>看課程與邀約方式 →</a>';
    document.body.append(side);
    links = [...side.querySelectorAll('ol a')];
  }

  /* ---- 5. 分享列（放在參考資料前） ---- */
  /* 分享讀者正在看的這一頁（不用 canonical：轉載文的 canonical 會指回首刊網站） */
  const url = location.origin + location.pathname;
  const enc = encodeURIComponent(url);
  const share = document.createElement('div');
  share.className = 'share-row';
  share.innerHTML =
    '<span class="sr-label">覺得有幫助？分享給需要的人</span>' +
    '<a class="share-btn line" target="_blank" rel="noopener" href="https://social-plugins.line.me/lineit/share?url=' + enc + '">' +
    '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 3C6.5 3 2 6.6 2 11c0 3.9 3.5 7.2 8.3 7.9.3.1.8.2.9.5.1.3.1.7 0 1l-.1.9c0 .3-.2 1 .9.5 1.1-.5 5.9-3.5 8-5.9C21.4 14.3 22 12.7 22 11c0-4.4-4.5-8-10-8z"/></svg>LINE</a>' +
    '<a class="share-btn fb" target="_blank" rel="noopener" href="https://www.facebook.com/sharer/sharer.php?u=' + enc + '">' +
    '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M22 12a10 10 0 1 0-11.6 9.9v-7H7.9V12h2.5V9.8c0-2.5 1.5-3.9 3.8-3.9 1.1 0 2.2.2 2.2.2v2.5h-1.3c-1.2 0-1.6.8-1.6 1.6V12h2.8l-.4 2.9h-2.4v7A10 10 0 0 0 22 12z"/></svg>Facebook</a>' +
    '<button class="share-btn copy" type="button"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/></svg><span>複製連結</span></button>';
  const anchor = document.querySelector('.refs') || document.querySelector('.author-card');
  if (anchor) anchor.before(share); else prose.after(share);
  share.querySelector('.copy').addEventListener('click', e => {
    const t = e.currentTarget.querySelector('span');
    const done = msg => { t.textContent = msg; setTimeout(() => (t.textContent = '複製連結'), 1800); };
    if (navigator.clipboard) navigator.clipboard.writeText(url).then(() => done('已複製'), () => done('請長按網址複製'));
    else done('請長按網址複製');
  });

  /* ---- 6. 進度條＋回到頂端 ---- */
  const bar = document.createElement('div');
  bar.className = 'read-progress';
  document.body.append(bar);
  const top = document.createElement('button');
  top.className = 'to-top';
  top.type = 'button';
  top.setAttribute('aria-label', '回到頂端');
  top.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7"/></svg>';
  top.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
  document.body.append(top);

  let ticking = false;
  const update = () => {
    ticking = false;
    const sy = window.scrollY, vh = window.innerHeight;
    const pr = prose.getBoundingClientRect();
    const start = pr.top + sy, end = start + pr.height - vh;
    bar.style.transform = 'scaleX(' + Math.min(1, Math.max(0, (sy - start) / Math.max(1, end - start))) + ')';
    top.classList.toggle('show', sy > 900);
    if (nav) nav.classList.toggle('scrolled', sy > 20);
    if (side) {
      const pastToc = tocInline ? tocInline.getBoundingClientRect().bottom < 0 : sy > start;
      side.classList.toggle('show', pastToc && pr.bottom > vh * 0.5);
      let idx = 0;
      h2s.forEach((h, i) => { if (h.getBoundingClientRect().top <= vh * 0.3) idx = i; });
      links.forEach((a, i) => a.classList.toggle('active', i === idx));
    }
  };
  const onScroll = () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } };
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  update();
})();
