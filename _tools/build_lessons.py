#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""產生 /lessons/ 活動教案頁，並更新 sitemap.xml。

版面由 lessons_data.py 的 LESSONS_LAYOUT 決定：
  "packs"   教案包版（2026-12-04 起）：6 個主題包＋留 Email＋18 套教案目錄；頁面在 build_packs.py、資料在 packs_data.py
  "catalog" 目錄版：只有四類教案目錄＋留 Email（本檔的 build_catalog）
兩種版面都不放任何開始玩／下載的連結（PUBLISH_DETAIL = False）。
PUBLISH_DETAIL 改成 True 會回到「總覽頁＋每款介紹頁」的舊版本，沒有老闆同意不要改。

用法（在官網資料夾根目錄）：python3 _tools/build_lessons.py
資料來源：_tools/lessons_data.py、_tools/packs_data.py（改文字、加教案都改這兩個檔）
注意：lessons/ 底下的 HTML 都是產生出來的，不要直接手改。
"""
import sys
sys.dont_write_bytecode = True
import html
import json
import os
import re
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from lessons_data import (LESSONS, GROUPS, FMT_LABEL, CATALOG_GROUPS, CATALOG,  # noqa: E402
                          PUBLISH_DETAIL, GIFT_API, GIFT_TITLE, GIFT_INTRO, LESSONS_LAYOUT)

SITE = "https://otshih.com"
TODAY = "2026-12-04"
CSS_V = "20261204b"
AUTHOR = {"@type": "Person", "name": "施昱廷", "url": SITE + "/about/"}
GROUP_NAME = dict((g[0], g[1]) for g in GROUPS)


def e(s):
    return html.escape(s, quote=True)


def ld(obj):
    return ('  <script type="application/ld+json">\n'
            + json.dumps(obj, ensure_ascii=False, indent=2)
            + '\n  </script>\n')


def head(title, desc, path, image, extra_ld, extra_css=()):
    url = SITE + path
    out = '''<!DOCTYPE html>
<html lang="zh-TW">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>%%TITLE%%</title>
  <meta name="description" content="%%DESC%%">
  <meta name="author" content="施昱廷 Shih, Yu-Ting">
  <link rel="canonical" href="%%URL%%">

  <!-- Favicon / App icons -->
  <link rel="icon" href="/favicon.ico" sizes="32x32">
  <link rel="icon" href="/icon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <link rel="manifest" href="/site.webmanifest">

  <meta property="og:type" content="website">
  <meta property="og:locale" content="zh_TW">
  <meta property="og:site_name" content="施昱廷個人品牌官網">
  <meta property="og:url" content="%%URL%%">
  <meta property="og:title" content="%%TITLE%%">
  <meta property="og:description" content="%%DESC%%">
  <meta property="og:image" content="%%IMAGE%%">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#13262F">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500&family=Noto+Serif+TC:wght@600;900&family=Noto+Sans+TC:wght@300;400;500;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/assets/article.css?v=20261111">
  <link rel="stylesheet" href="/assets/lessons.css?v=%%CSSV%%">

'''
    out = (out.replace("%%TITLE%%", e(title)).replace("%%DESC%%", e(desc))
           .replace("%%URL%%", url).replace("%%IMAGE%%", image).replace("%%CSSV%%", CSS_V))
    out = out.rstrip("\n") + "\n"
    for css in extra_css:
        out += '  <link rel="stylesheet" href="' + css + "?v=" + CSS_V + '">\n'
    out += "\n"
    for obj in extra_ld:
        out += ld(obj)
    out += "</head>\n<body>\n"
    return out


NAV = '''
  <nav class="topbar" id="topnav">
    <div class="container">
      <a href="/" class="brand">
        <span class="brand-name">施昱廷</span>
        <span class="brand-sub">SHIH · YU-TING · OT</span>
      </a>
      <ul class="nav-links">
        <li><a href="/">首頁</a></li>
        <li><a href="/lessons/" class="active">活動教案</a></li>
        <li><a href="/articles/">專欄文章</a></li>
        <li><a href="/courses/">課程邀約</a></li>
        <li><a href="/about/">關於我</a></li>
      </ul>
      <a href="/#contact" class="nav-cta">邀約合作</a>
    </div>
  </nav>
'''

CTA = '''
  <section class="article-cta">
    <div class="container">
      <div class="cta-card">
        <h3>想讓團隊學會自己設計、自己帶？</h3>
        <p>活動設計與帶領技巧可以安排成課程或工作坊，到你的單位帶著同仁實作。我在企業、學界、醫療與社區累積授課逾 800 場。</p>
        <a href="/courses/" class="btn-primary" data-cta="lesson-to-courses">看課程與邀約方式</a>
        <p class="cta-note">用了教案有心得，或想要新的題型，歡迎到 <a href="https://www.facebook.com/shihyuting.OT/" target="_blank" rel="noopener">Facebook 粉專「施昱廷 職能治療師」</a>留言告訴我。</p>
      </div>
    </div>
  </section>
'''

FOOTER = '''
  <footer>
    <div class="container">
      <div class="footer-grid">
        <div>Copyright © 2026 施昱廷. All Rights Reserved.</div>
        <div class="footer-right">OTshih.com · Personal Brand CIS v1.3</div>
      </div>
        <div class="footer-note" style="margin-top:10px;font-size:12px;opacity:.7;line-height:1.6">本站使用 Google Analytics 與 Microsoft Clarity 了解網頁的瀏覽情形，用來改善內容；不會記錄您輸入的文字或個人資料。</div>
    </div>
  </footer>

  <script>
    const nav = document.getElementById('topnav');
    window.addEventListener('scroll', () => {
      if (window.scrollY > 12) nav.classList.add('scrolled');
      else nav.classList.remove('scrolled');
    });
%%EXTRA_JS%%  </script>
  <script src="/assets/nav.js?v=20261202" defer></script>
  <script src="/assets/analytics.js?v=20261203a" defer></script>
</body>
</html>
'''


def footer(extra_js=""):
    return FOOTER.replace("%%EXTRA_JS%%", extra_js)


def img(lesson):
    return "/assets/lessons/" + lesson["slug"] + ".jpg"


def path(lesson):
    return "/lessons/" + lesson["slug"] + "/"


def fmt_tags(lesson):
    return "".join('<span class="card-tag fmt">' + e(FMT_LABEL[f]) + "</span>" for f in lesson["fmt"])


def actions_html(lesson, where):
    out = ['<div class="lesson-actions">']
    for i, (label, url) in enumerate(lesson["actions"]):
        cls = "btn-primary" if i == 0 else "btn-ghost"
        out.append('<a href="' + e(url) + '" class="' + cls + '" target="_blank" rel="noopener" data-cta="lesson-play" data-lesson="'
                   + lesson["slug"] + '" data-where="' + where + '">' + e(label) + "</a>")
    out.append("</div>")
    return "".join(out)


# ------------------------------------------------------------------ 介紹頁
def build_detail(lesson):
    url = SITE + path(lesson)
    image = SITE + img(lesson)
    is_download = "screen" not in lesson["fmt"]
    ld_resource = {
        "@context": "https://schema.org",
        "@type": "LearningResource",
        "name": lesson["name"],
        "headline": lesson["h1"],
        "description": lesson["desc"],
        "url": url,
        "image": image,
        "inLanguage": "zh-TW",
        "isAccessibleForFree": True,
        "learningResourceType": "長輩活動教案",
        "educationalUse": "團體活動、居家陪伴活動",
        "teaches": lesson["skills"],
        "audience": {"@type": "Audience", "audienceType": "活動帶領者、照顧服務員、職能治療師、家屬"},
        "author": AUTHOR,
        "publisher": AUTHOR,
        "dateModified": TODAY,
        "isPartOf": {"@type": "CollectionPage", "name": "活動教案", "url": SITE + "/lessons/"},
    }
    ld_crumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "首頁", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "活動教案", "item": SITE + "/lessons/"},
            {"@type": "ListItem", "position": 3, "name": lesson["name"], "item": url},
        ],
    }
    ld_faq = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in lesson["faq"]
        ],
    }
    out = head(lesson["seo_title"] + "｜施昱廷 職能治療師", lesson["desc"], path(lesson), image,
               [ld_resource, ld_crumb, ld_faq])
    out += NAV

    out += '''
  <div class="container">
    <nav class="breadcrumb" aria-label="麵包屑">
      <a href="/">首頁</a><span>›</span><a href="/lessons/">活動教案</a><span>›</span>%%NAME%%
    </nav>
  </div>

  <header class="article-head">
    <div class="container">
      <div class="wrap">
        <div class="tag-row">%%TAGS%%</div>
        <h1 class="article-h1">%%H1%%</h1>
        <p class="article-lede">%%LEDE%%</p>
        %%ACTIONS%%
        <p class="lesson-hint">%%HINT%%</p>
        <div class="byline" style="margin-top:22px">
          <span>教案設計：<strong>施昱廷 職能治療師</strong></span><span class="dot"></span><span>%%FREE%%</span>
        </div>
      </div>
    </div>
  </header>

  <div class="container">
    <figure class="cover-figure">
      <img src="%%IMG%%" alt="%%ALT%%" width="1200" height="630">
    </figure>

    <article class="prose">
'''
    tags = "".join('<span class="tag audience-c">' + e(FMT_LABEL[f]) + "</span>" for f in lesson["fmt"])
    tags += '<span class="tag">' + e(GROUP_NAME[lesson["group"]]) + "</span>"
    tags += "".join('<span class="tag">' + e(t) + "</span>" for t in lesson["tags"])
    hint = ("按鈕會在新分頁打開 games.otshih.com，那是我放教案與小遊戲的網站。")
    out = (out.replace("%%NAME%%", e(lesson["name"])).replace("%%TAGS%%", tags)
           .replace("%%H1%%", e(lesson["h1"])).replace("%%LEDE%%", e(lesson["lede"]))
           .replace("%%ACTIONS%%", actions_html(lesson, "top")).replace("%%HINT%%", hint)
           .replace("%%FREE%%", "免費下載" if is_download else "免費開放")
           .replace("%%IMG%%", img(lesson)).replace("%%ALT%%", e(lesson["name"] + "｜教案畫面")))

    out += "      <h2>這套教案在做什麼</h2>\n"
    for p in lesson["intro"]:
        out += "      <p>" + e(p) + "</p>\n"

    out += '      <h2>基本資料</h2>\n      <div class="table-wrap">\n        <table class="facts">\n          <tbody>\n'
    for k, v in lesson["facts"]:
        out += '            <tr><th scope="row">' + e(k) + "</th><td>" + e(v) + "</td></tr>\n"
    out += "          </tbody>\n        </table>\n      </div>\n"

    out += "      <h2>怎麼帶</h2>\n      <ol class=\"steps\">\n"
    for s in lesson["steps"]:
        out += "        <li>" + e(s) + "</li>\n"
    out += "      </ol>\n"

    out += "      <h2>活動裡會用到的能力</h2>\n      <p>帶這套教案的時候，長輩主要會用到這幾種能力：</p>\n      <ul class=\"bullet\">\n"
    for s in lesson["skills"]:
        out += "        <li>" + e(s) + "</li>\n"
    out += "      </ul>\n"
    out += ('      <p class="read-next"><span>延伸閱讀</span><a href="/articles/ai-lesson-plan-design/">'
            'AI 教案怎麼做？帶活動之前，我會先想好這三件事</a></p>\n')

    out += "      <h2>常見問題</h2>\n      <div class=\"faq-list\">\n"
    for q, a in lesson["faq"]:
        out += ('        <details class="faq-item"><summary><span class="q">Q</span><span>' + e(q)
                + '</span></summary><div class="faq-a"><p>' + e(a) + "</p></div></details>\n")
    out += "      </div>\n"

    out += ('      <div class="lesson-play">\n        <h3>' + ("準備好就下載來用" if is_download else "準備好就開始")
            + "</h3>\n        <p>" + ("免費下載，不用註冊。" if is_download else "免費開放，不用註冊，瀏覽器打開就能用。")
            + "</p>\n        " + actions_html(lesson, "bottom") + "\n      </div>\n")
    out += ('      <p class="lesson-disclaimer">這份教案是帶活動用的素材，不是醫療處置，也不能取代評估與治療。'
            '長輩的認知或身體狀況如果有疑慮，請找醫師或治療師討論。</p>\n')
    out += "    </article>\n"

    out += '''
    <div class="author-card">
      <img src="/assets/about/portrait-window.jpg" alt="施昱廷 職能治療師" width="92" height="92" loading="lazy">
      <div>
        <h4>施昱廷 職能治療師</h4>
        <p>台灣第一位取得國際巴金森氏症（LSVT BIG）介入認證之職能治療師，台北市職能治療師公會理事。在企業、學界、醫療與社區累積授課逾 800 場，專長是把臨床做得到的事，翻譯成家裡也做得到的方法。</p>
        <a href="/about/">完整認識昱廷 →</a>
      </div>
    </div>
  </div>
'''
    out += CTA

    same = [x for x in LESSONS if x["group"] == lesson["group"]]
    i = same.index(lesson)
    rel = [same[(i + k) % len(same)] for k in (1, 2, 3)]
    out += '''
  <section class="related">
    <div class="container">
      <h3>同一類的其他教案</h3>
      <div class="related-grid">
'''
    for r in rel:
        out += ('        <a href="' + path(r) + '" class="related-card">'
                '<img src="' + img(r) + '" alt="' + e(r["name"]) + '" width="1200" height="630" loading="lazy">'
                '<span class="rc-tag">' + e("・".join(FMT_LABEL[f] for f in r["fmt"])) + "</span>"
                "<h4>" + e(r["name"]) + "</h4><p>" + e(r["card"]) + "</p></a>\n")
    out += '''      </div>
      <p style="text-align:center;margin-top:30px;font-size:15px"><a href="/lessons/" style="color:var(--olive-bark);text-decoration:underline">看全部活動教案 →</a></p>
    </div>
  </section>
'''
    out += footer()
    d = os.path.join(ROOT, "lessons", lesson["slug"])
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
        f.write(out)


# ------------------------------------------------------------------ 總覽頁
def build_index_full():
    title = "活動教案｜長輩認知與懷舊活動教案，免費線上玩與下載｜施昱廷 職能治療師"
    desc = ("職能治療師施昱廷設計的長輩活動教案，共 " + str(len(LESSONS)) + " 套，免費開放：懷舊話題、數字與邏輯、看聽找三大類。"
            "投影帶團體、手機平板一對一，或印成紙本都可以，每套都附玩法與帶領方式。適合據點、日照中心、機構與家屬。")
    ld_coll = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "活動教案｜施昱廷 職能治療師",
        "description": desc,
        "url": SITE + "/lessons/",
        "inLanguage": "zh-TW",
        "author": AUTHOR,
        "mainEntity": {
            "@type": "ItemList",
            "numberOfItems": len(LESSONS),
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "url": SITE + path(x), "name": x["name"]}
                for i, x in enumerate(LESSONS)
            ],
        },
    }
    ld_crumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "首頁", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "活動教案", "item": SITE + "/lessons/"},
        ],
    }
    out = head(title, desc, "/lessons/", SITE + "/assets/lessons/guess-the-fruit.jpg", [ld_coll, ld_crumb])
    out += NAV
    out += '''
  <header class="page-head">
    <div class="container">
      <span class="eyebrow">Lessons · Activities</span>
      <h1>活動教案</h1>
      <p>帶樂齡認知活動用的懷舊與動腦教案。投影到大螢幕帶團體、用手機平板一對一陪玩，或印出來用紙筆寫，都可以。</p>
      <div class="head-facts"><span>共 %%N%% 套</span><span>免費開放</span><span>不用註冊</span></div>
      <div class="filter-row" role="group" aria-label="依使用方式篩選">
        <button class="filter-btn active" data-filter="all" aria-pressed="true">全部</button>
        <button class="filter-btn" data-filter="screen" aria-pressed="false">螢幕上玩</button>
        <button class="filter-btn" data-filter="download" aria-pressed="false">列印或下載</button>
      </div>
    </div>
  </header>

  <main class="lessons-main">
    <div class="container">
'''.replace("%%N%%", str(len(LESSONS)))
    for gid, gname, gdesc in GROUPS:
        out += ('      <section class="lesson-group" id="' + gid + '">\n        <div class="group-head"><h2>' + e(gname)
                + "</h2><p>" + e(gdesc) + '</p></div>\n        <div class="lessons-grid">\n')
        for x in LESSONS:
            if x["group"] != gid:
                continue
            kinds = []
            if "screen" in x["fmt"]:
                kinds.append("screen")
            if "paper" in x["fmt"] or "slides" in x["fmt"]:
                kinds.append("download")
            out += ('          <a href="' + path(x) + '" class="lesson-card" data-kind="' + " ".join(kinds) + '">\n'
                    '            <img src="' + img(x) + '" alt="' + e(x["name"]) + '" class="lesson-cover" width="1200" height="630" loading="lazy">\n'
                    '            <div class="lesson-body">\n'
                    '              <div class="card-tags">' + fmt_tags(x)
                    + "".join('<span class="card-tag">' + e(t) + "</span>" for t in x["tags"]) + "</div>\n"
                    '              <h3 class="lesson-title">' + e(x["name"]) + "</h3>\n"
                    '              <p class="lesson-excerpt">' + e(x["card"]) + "</p>\n"
                    '              <span class="lesson-foot">看介紹與帶法</span>\n'
                    "            </div>\n          </a>\n")
        out += "        </div>\n      </section>\n"
    out += '''
      <p class="lessons-note">這些教案免費開放給家屬、據點、日照中心與治療師使用。每一套的介紹頁都寫了內容、玩法和帶領方式，看完再決定要不要用。想知道我怎麼設計教案，可以讀<a href="/articles/ai-lesson-plan-design/">〈AI 教案怎麼做？帶活動之前，我會先想好這三件事〉</a>。</p>
    </div>
  </main>
'''
    out += CTA
    js = '''
    const cards = document.querySelectorAll('.lesson-card');
    const groups = document.querySelectorAll('.lesson-group');
    document.querySelectorAll('.filter-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('.filter-btn').forEach(b => { b.classList.remove('active'); b.setAttribute('aria-pressed', 'false'); });
        btn.classList.add('active'); btn.setAttribute('aria-pressed', 'true');
        const f = btn.dataset.filter;
        cards.forEach(card => {
          card.classList.toggle('is-hidden', f !== 'all' && !card.dataset.kind.split(' ').includes(f));
        });
        groups.forEach(g => {
          g.classList.toggle('is-hidden', !g.querySelector('.lesson-card:not(.is-hidden)'));
        });
      });
    });
'''
    out += footer(js)
    os.makedirs(os.path.join(ROOT, "lessons"), exist_ok=True)
    with open(os.path.join(ROOT, "lessons", "index.html"), "w", encoding="utf-8") as f:
        f.write(out)


# ------------------------------------------------------------------ 目錄版總覽頁
GIFT_JS = """
    const giftForm = document.getElementById('gift-form');
    const giftStatus = document.getElementById('gift-status');
    const giftBtn = giftForm.querySelector('button');
    let giftApi = giftForm.dataset.api || '';
    if (['localhost', '127.0.0.1'].includes(location.hostname)) {
      const o = new URLSearchParams(location.search).get('giftapi');
      if (o && /^http:\\/\\/(localhost|127\\.0\\.0\\.1):\\d+$/.test(o)) giftApi = o;
    }
    function giftSay(msg, isError) {
      giftStatus.textContent = msg;
      giftStatus.className = 'gift-status' + (isError ? ' is-error' : '');
    }
    giftForm.addEventListener('submit', async (ev) => {
      ev.preventDefault();
      const v = document.getElementById('gift-email').value.trim();
      if (!/^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/.test(v)) { giftSay('請輸入正確的 Email。', true); return; }
      if (!giftApi) { giftSay('預覽版：寄信功能還沒接上，現在不會寄出，也不會存下這個 Email。'); return; }
      giftBtn.disabled = true; giftBtn.textContent = '寄送中…'; giftSay('');
      try {
        const r = await fetch(giftApi + '/api/subscribe', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ email: v, website: document.getElementById('gift-website').value, source: 'lessons' }),
        });
        const d = await r.json().catch(() => ({}));
        if (r.ok && d.ok) {
          giftSay(d.state === 'queued' ? '收到了。今天領取的人比較多，信會在明天之內寄到。'
                                       : '寄出了，請到信箱收信。沒看到的話，看一下「促銷內容」分頁或垃圾信匣。');
          giftForm.reset();
          window.otTrack && window.otTrack('generate_lead', { method: 'lesson_gift' });
        } else if (d.error === 'invalid_email') {
          giftSay('請輸入正確的 Email。', true);
        } else if (r.status === 429) {
          giftSay('操作太頻繁了，請晚一點再試。', true);
        } else {
          throw new Error('server');
        }
      } catch (err) {
        giftSay('現在寄不出去，請晚一點再試，或到粉專留言給我。', true);
      } finally {
        giftBtn.disabled = false; giftBtn.textContent = '寄給我';
      }
    });
"""


def gift_form_html(form_cls="gift-form", btn_cls="btn-primary"):
    """留 Email 領大禮包的表單（接 GIFT_API 寄信系統）。GIFT_JS 靠這裡的 id 運作。"""
    return ('''        <form class="%%FCLS%%" id="gift-form" novalidate data-api="%%API%%">
          <label for="gift-email" class="visually-hidden">Email</label>
          <input type="email" id="gift-email" name="email" placeholder="name@example.com" autocomplete="email" required>
          <input type="text" id="gift-website" name="website" class="visually-hidden" tabindex="-1" autocomplete="off" aria-hidden="true">
          <button type="submit" class="%%BCLS%%" data-cta="lesson-gift-submit">寄給我</button>
        </form>
        <p class="gift-status" id="gift-status" role="status" aria-live="polite"></p>
        <p class="gift-note">Email 只用來寄這三套教案，以及之後新教案上架、開課的通知。每封信最下面都有取消連結，隨時可以取消。</p>
'''.replace("%%FCLS%%", form_cls).replace("%%BCLS%%", btn_cls).replace("%%API%%", e(GIFT_API)))


def catalog_groups_html(by_slug):
    """四個分類的教案目錄卡片（目錄版與教案包版共用）。"""
    out = ""
    for gid, gname, gdesc in CATALOG_GROUPS:
        out += ('      <section class="lesson-group" id="' + gid + '">\n        <div class="group-head"><h2>' + e(gname)
                + "</h2><p>" + e(gdesc) + '</p></div>\n        <div class="lessons-grid">\n')
        for slug, (cg, abilities, role) in CATALOG.items():
            if cg != gid:
                continue
            x = by_slug[slug]
            badge = '<span class="gift-badge">大禮包收錄</span>' if role else ""
            out += ('          <article class="lesson-card is-static">\n'
                    '            <div class="cover-wrap"><img src="' + img(x) + '" alt="' + e(x["name"])
                    + '" class="lesson-cover" width="1200" height="630" loading="lazy">' + badge + "</div>\n"
                    '            <div class="lesson-body">\n'
                    '              <div class="card-tags">' + fmt_tags(x)
                    + "".join('<span class="card-tag">' + e(t) + "</span>" for t in abilities) + "</div>\n"
                    '              <h3 class="lesson-title">' + e(x["name"]) + "</h3>\n"
                    '              <p class="lesson-excerpt">' + e(x["card"]) + "</p>\n"
                    "            </div>\n          </article>\n")
        out += "        </div>\n      </section>\n"
    return out


def build_catalog():
    by_slug = dict((x["slug"], x) for x in LESSONS)
    n = len(CATALOG)
    gift = [(by_slug[s], c[2]) for s, c in CATALOG.items() if c[2]]
    order = ["暖身", "主活動", "紙筆收尾"]
    gift.sort(key=lambda g: order.index(g[1]) if g[1] in order else 9)
    title = "活動教案目錄｜長輩認知與懷舊活動教案，留 Email 領三套｜施昱廷 職能治療師"
    desc = ("職能治療師施昱廷設計的長輩活動教案目錄，共 " + str(n) + " 套，依課堂用途分成暖身猜一猜、懷舊聊往事、生活數字、紙筆動腦四類。"
            "留 Email 可以領三套教案大禮包，剛好湊成一堂課。適合據點、日照中心與機構的活動帶領者。")
    ld_coll = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "活動教案｜施昱廷 職能治療師",
        "description": desc,
        "url": SITE + "/lessons/",
        "inLanguage": "zh-TW",
        "author": AUTHOR,
        "mainEntity": {
            "@type": "ItemList",
            "numberOfItems": n,
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": by_slug[s]["name"]}
                for i, s in enumerate(CATALOG)
            ],
        },
    }
    ld_crumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "首頁", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "活動教案", "item": SITE + "/lessons/"},
        ],
    }
    out = head(title, desc, "/lessons/", SITE + "/assets/lessons/guess-the-fruit.jpg", [ld_coll, ld_crumb])
    out += NAV
    out += """
  <header class="page-head">
    <div class="container">
      <span class="eyebrow">Lessons · Activities</span>
      <h1>活動教案</h1>
      <p>帶樂齡認知活動用的懷舊與動腦教案，照「這堂課想做什麼」分成四類。想先試帶，可以留 Email 領三套教案大禮包。</p>
      <div class="head-facts"><span>共 %%N%% 套</span><span>四個分類</span><span>大禮包 %%G%% 套</span></div>
      <div class="filter-row"><a href="#gift" class="btn-primary" data-cta="lesson-gift-jump">領三套教案大禮包</a></div>
    </div>
  </header>

  <main class="lessons-main">
    <div class="container">
""".replace("%%N%%", str(n)).replace("%%G%%", str(len(gift)))
    out += catalog_groups_html(by_slug)

    out += ('\n      <section class="gift" id="gift" aria-labelledby="gift-title">\n'
            '        <span class="eyebrow">Gift · 3 Lessons</span>\n'
            '        <h2 id="gift-title">' + e(GIFT_TITLE) + "</h2>\n"
            '        <p class="gift-lede">' + e(GIFT_INTRO) + "</p>\n"
            '        <ol class="gift-list">\n')
    for x, role in gift:
        out += ('          <li><img src="' + img(x) + '" alt="' + e(x["name"]) + '" width="1200" height="630" loading="lazy">'
                '<div class="gift-item"><span class="gift-role">' + e(role) + "</span><strong>" + e(x["name"])
                + "</strong><p>" + e(x["card"]) + "</p></div></li>\n")
    out += """        </ol>
%%FORM%%      </section>

      <p class="lessons-note">這些教案是帶活動用的素材，不是醫療處置，也不能取代評估與治療。想知道我怎麼設計教案，可以讀<a href="/articles/ai-lesson-plan-design/">〈AI 教案怎麼做？帶活動之前，我會先想好這三件事〉</a>。</p>
    </div>
  </main>
""".replace("%%FORM%%", gift_form_html())
    out += CTA
    out += footer(GIFT_JS)
    os.makedirs(os.path.join(ROOT, "lessons"), exist_ok=True)
    with open(os.path.join(ROOT, "lessons", "index.html"), "w", encoding="utf-8") as f:
        f.write(out)


# ------------------------------------------------------------------ sitemap
def update_sitemap():
    p = os.path.join(ROOT, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"\s*<url>\s*<loc>https://otshih\.com/lessons/[^<]*</loc>.*?</url>", "", s, flags=re.S)

    def entry(loc, prio, freq):
        return ("  <url>\n    <loc>" + loc + "</loc>\n    <lastmod>" + TODAY + "</lastmod>\n    <changefreq>" + freq
                + "</changefreq>\n    <priority>" + prio + "</priority>\n  </url>\n")
    block = entry(SITE + "/lessons/", "0.9", "weekly")
    if PUBLISH_DETAIL:
        for x in LESSONS:
            block += entry(SITE + path(x), "0.7", "monthly")
    if LESSONS_LAYOUT == "packs":
        import packs_data
        for key in packs_data.PUBLISH_PACK_PAGES:
            block += entry(SITE + "/lessons/" + key + "/", "0.8", "monthly")
    s = s.replace("</urlset>", block + "</urlset>")
    s = re.sub(r"\n{3,}", "\n\n", s)
    open(p, "w", encoding="utf-8").write(s)


def main():
    slugs = [x["slug"] for x in LESSONS]
    assert len(slugs) == len(set(slugs)), "slug 重複"
    assert set(CATALOG) == set(slugs), "CATALOG 與 LESSONS 的教案不一致"
    cat_ids = [g[0] for g in CATALOG_GROUPS]
    for x in LESSONS:
        assert os.path.exists(os.path.join(ROOT, "assets", "lessons", x["slug"] + ".jpg")), "缺圖：" + x["slug"]
        assert x["group"] in GROUP_NAME, x["slug"]
        assert CATALOG[x["slug"]][0] in cat_ids, x["slug"]
        assert len(x["desc"]) <= 160, "描述太長：" + x["slug"] + " " + str(len(x["desc"]))
    if PUBLISH_DETAIL:
        for x in LESSONS:
            build_detail(x)
        build_index_full()
    else:
        for slug in slugs:  # 目錄版：把之前產生的介紹頁清掉
            d = os.path.join(ROOT, "lessons", slug)
            if os.path.isdir(d):
                shutil.rmtree(d)
        if LESSONS_LAYOUT == "packs":
            import build_packs
            build_packs.build_all()
        else:
            build_catalog()
    update_sitemap()
    if LESSONS_LAYOUT == "packs" and not PUBLISH_DETAIL:
        print("已產生 /lessons/ 教案包版（6 個主題包＋" + str(len(CATALOG)) + " 套教案目錄），並更新 sitemap.xml")
        return
    print("已產生 /lessons/ " + ("總覽頁＋" + str(len(LESSONS)) + " 個介紹頁" if PUBLISH_DETAIL else "目錄頁（" + str(len(CATALOG)) + " 套、不含介紹頁）")
          + "，並更新 sitemap.xml")


if __name__ == "__main__":
    main()
