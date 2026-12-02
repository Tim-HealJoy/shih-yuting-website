/* OTshih.com — 手機版導覽選單（寬 880px 以下才出現）
   各頁只要載入這支檔案，就會在導覽列右側加上選單按鈕；樣式也由這裡帶入。 */
(function () {
  var nav = document.querySelector('nav.topbar');
  if (!nav) return;
  var links = nav.querySelector('.nav-links');
  var box = nav.querySelector('.container');
  if (!links || !box) return;

  var css = [
    '.nav-toggle{display:none}',
    '@media (max-width:880px){',
    'nav.topbar .nav-cta{margin-left:auto}',
    '.nav-toggle{display:inline-flex;flex-direction:column;justify-content:center;gap:5px;flex:none;',
    'width:44px;height:44px;margin-left:10px;padding:0 12px;border:1px solid var(--line);border-radius:100px;',
    'background:var(--card);cursor:pointer;-webkit-tap-highlight-color:transparent}',
    '.nav-toggle span{display:block;height:2px;background:var(--jet-black);border-radius:2px;transition:transform .2s,opacity .2s}',
    'nav.topbar.menu-open .nav-toggle span:nth-child(1){transform:translateY(7px) rotate(45deg)}',
    'nav.topbar.menu-open .nav-toggle span:nth-child(2){opacity:0}',
    'nav.topbar.menu-open .nav-toggle span:nth-child(3){transform:translateY(-7px) rotate(-45deg)}',
    'nav.topbar.menu-open{background:var(--paper)}',
    'nav.topbar.menu-open .nav-links{display:flex;flex-direction:column;gap:0;position:absolute;top:100%;left:0;right:0;',
    'background:var(--paper);border-top:1px solid var(--line-soft);border-bottom:1px solid var(--line);',
    'box-shadow:0 18px 28px rgba(19,38,47,.10);padding:4px 20px 12px;max-height:calc(100vh - 72px);overflow-y:auto}',
    'nav.topbar.menu-open .nav-links a{display:block;padding:15px 4px;font-size:16.5px;border-bottom:1px solid var(--line-soft)}',
    'nav.topbar.menu-open .nav-links li:last-child a{border-bottom:none}',
    'nav.topbar.menu-open .nav-links a::after{display:none}',
    '}',
    '@media (max-width:380px){nav.topbar .nav-cta{padding:9px 16px;font-size:13px}.nav-toggle{margin-left:8px}}',
    '@media (prefers-reduced-motion:reduce){.nav-toggle span{transition:none}}'
  ].join('');
  var style = document.createElement('style');
  style.textContent = css;
  document.head.appendChild(style);

  if (!links.id) links.id = 'nav-links';
  var btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'nav-toggle';
  btn.setAttribute('aria-controls', links.id);
  btn.innerHTML = '<span></span><span></span><span></span>';
  box.appendChild(btn);

  function setOpen(open) {
    nav.classList.toggle('menu-open', open);
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    btn.setAttribute('aria-label', open ? '關閉選單' : '開啟選單');
  }
  setOpen(false);

  btn.addEventListener('click', function (e) {
    e.stopPropagation();
    setOpen(!nav.classList.contains('menu-open'));
  });
  links.addEventListener('click', function (e) {
    if (e.target.closest('a')) setOpen(false);
  });
  document.addEventListener('click', function (e) {
    if (!nav.contains(e.target)) setOpen(false);
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && nav.classList.contains('menu-open')) { setOpen(false); btn.focus(); }
  });
  window.addEventListener('resize', function () {
    if (window.innerWidth > 880) setOpen(false);
  });
})();
