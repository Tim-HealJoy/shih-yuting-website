# -*- coding: utf-8 -*-
"""/lessons/ 教案包版：總覽頁（6 個主題包＋留 Email＋18 套教案目錄）與主題包內頁。

由 build_lessons.py 呼叫（lessons_data.LESSONS_LAYOUT == "packs"），不要單獨執行。
資料在 packs_data.py；導覽列、頁尾、留 Email 表單與教案目錄卡片沿用 build_lessons.py。
"""
import os

import build_lessons as B
import packs_data as P
from lessons_data import LESSONS, CATALOG, GIFT_TITLE, GIFT_INTRO

e = B.e
SITE = B.SITE
BASE = "/lessons/"
L = dict((x["slug"], x) for x in LESSONS)
CSS = ["/assets/packs.css"]

AUTHOR_LD = {
    "@type": "Person", "name": "施昱廷", "alternateName": "Shih, Yu-Ting",
    "jobTitle": "職能治療師", "url": SITE + "/about/",
    "alumniOf": {"@type": "CollegeOrUniversity", "name": "國立陽明交通大學"},
    "knowsAbout": ["職能治療", "長期照顧", "長輩認知活動", "懷舊活動", "活動教案設計"],
    "sameAs": ["https://www.facebook.com/shihyuting.OT"],
}


def mat(s):
    """教案名稱：lessons_data 有的用正式名稱（冒號前），還沒做好的直接用文字。"""
    return L[s]["name"].split("：")[0] if s in L else s


def prepare():
    for i, p in enumerate(P.PACKS):
        p["full"] = "【%s】%s｜2 堂樂齡認知活動課，%s" % (p["word"], p["theme"], p["promise"])
        p["weeks"] = "第 %d–%d 週" % (i * 2 + 1, i * 2 + 2)
        p["has_page"] = p["key"] in P.PUBLISH_PACK_PAGES
        p["url"] = BASE + p["key"] + "/" if p["has_page"] else BASE + "#pack-" + p["key"]


def cover(p, big=False):
    cls = "".join("<li><b>第 %d 堂</b>%s</li>" % (i + 1, e(c[0])) for i, c in enumerate(p["classes"]))
    return ('<div class="pk-cover%s" style="--c:%s;--ink:%s">'
            '<span class="pk-cover-label">樂齡認知活動教案包</span>'
            '<span class="pk-cover-count">2 堂課</span>'
            '<ul class="pk-cover-classes">%s</ul>'
            '<div class="pk-ring solo"><span class="pk-word%s">%s</span></div>'
            '<span class="pk-cover-brand">施昱廷 職能治療師</span></div>') % (
        " big" if big else "", p["color"], p["ink"], cls,
        " len4" if len(p["word"]) >= 4 else "", e(p["word"]))


def faq_block(faqs):
    items = "".join('<details class="pk-faq-item"%s><summary>%s</summary><p>%s</p></details>' % (
        " open" if i == 0 else "", e(q), e(a)) for i, (q, a) in enumerate(faqs))
    ld = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
    return items, ld


def refs_html(refs):
    return "".join('<li>%s <a href="%s" rel="noopener" target="_blank">%s</a></li>' % (t, u, u) for t, u in refs)


def about_html():
    return ('<div class="pk-author">\n'
            '  <img src="/assets/about.jpg" alt="施昱廷 職能治療師" width="88" height="88" loading="lazy">\n'
            '  <div>\n    <p class="pk-author-name">施昱廷｜職能治療師</p>\n    <ul>\n'
            + "".join("      <li>" + e(x) + "</li>\n" for x in P.AUTHOR_POINTS)
            + '    </ul>\n    <a href="/about/">看完整經歷 →</a>\n  </div>\n</div>')


def crumb_ld(extra=None):
    items = [{"@type": "ListItem", "position": 1, "name": "首頁", "item": SITE + "/"},
             {"@type": "ListItem", "position": 2, "name": "活動教案", "item": SITE + "/lessons/"}]
    if extra:
        items.append({"@type": "ListItem", "position": 3, "name": extra[0], "item": extra[1]})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}


def write(rel, s):
    path = os.path.join(B.ROOT, "lessons", rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(s)


# ───────────────────────── 總覽頁 ─────────────────────────
def build_index():
    n = len(CATALOG)
    faq_html, faq_ld = faq_block(P.INDEX_FAQS)
    ld_page = {
        "@context": "https://schema.org", "@type": "CollectionPage", "name": "樂齡認知活動教案包",
        "description": P.INDEX_DESC, "url": SITE + "/lessons/", "inLanguage": "zh-TW", "author": AUTHOR_LD,
        "about": ["樂齡認知活動", "長輩懷舊活動", "活動教案"],
        "mainEntity": {"@type": "ItemList", "numberOfItems": len(P.PACKS), "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "url": SITE + p["url"],
             "item": {"@type": "LearningResource", "name": p["full"], "learningResourceType": "活動教案包",
                      "educationalLevel": "長輩團體活動", "about": p["theme"],
                      "audience": {"@type": "Audience", "audienceType": "活動帶領者、照顧服務員、職能治療師"},
                      "hasPart": [{"@type": "LearningResource", "name": "第 %d 堂：%s" % (j + 1, c[0])}
                                  for j, c in enumerate(p["classes"])]}}
            for i, p in enumerate(P.PACKS)]},
    }
    out = B.head(P.INDEX_TITLE, P.INDEX_DESC, "/lessons/", SITE + "/assets/lessons/guess-the-fruit.jpg",
                 [ld_page, crumb_ld(), faq_ld], extra_css=CSS)
    out += B.NAV
    out += f'''
  <header class="pk-hero">
    <div class="container">
      <nav class="pk-crumb" aria-label="麵包屑"><a href="/">首頁</a><span>›</span>活動教案</nav>
      <h1>樂齡認知活動教案包</h1>
      <p class="pk-lede">{e(P.INDEX_LEDE)}</p>
      <div class="pk-hero-meta"><span>教案設計：<strong>施昱廷 職能治療師</strong></span><span>{len(P.PACKS)} 個主題包・{len(P.PACKS) * 2} 堂課</span><span>談話・互動遊戲・紙本</span></div>
    </div>
  </header>
'''
    steps = "".join(
        f'<li style="--c:{c}"><span class="pk-step-no">{i + 1}</span><div><p class="pk-step-when">{e(w)}</p>'
        f'<p class="pk-step-what">{e(t)}{(" <span class=pk-or>" + e(o) + "</span>") if o else ""}</p><p class="pk-step-why">{e(y)}</p></div></li>'
        for i, (c, w, t, o, y) in enumerate(P.STEPS))
    out += f'''
  <section class="pk-section" id="how">
    <div class="container">
      <div class="pk-answer">
        <h2>一堂樂齡認知活動課，怎麼排？</h2>
        <p class="pk-answer-short">一堂約 60 分鐘的課，建議排成三段：<strong>暖身猜一猜</strong>開場、<strong>懷舊聊往事</strong>或<strong>生活數字</strong>當主活動、<strong>紙筆動腦</strong>收尾。先讓每個人都答對一題，再讓長輩開口說，最後安靜做完一張作品帶回家。下面 {len(P.PACKS)} 個主題包，每一堂都照這三段排好。</p>
        <ol class="pk-steps">{steps}</ol>
      </div>
    </div>
  </section>
'''
    cards = ""
    for p in P.PACKS:
        cls = "".join(
            f'<li><b>第 {j + 1} 堂</b>{e(c[0])}<span>{e("・".join(mat(m) for m in c[1]))}</span></li>'
            for j, c in enumerate(p["classes"]))
        btn = (f'<a class="pk-btn-sm" href="{p["url"]}" data-cta="pack-view-{p["key"]}">看內容</a>' if p["has_page"]
               else f'<a class="pk-btn-sm ghost" href="#gift" data-cta="pack-notify-{p["key"]}">上架通知我</a>')
        cover_html = (f'<a href="{p["url"]}" class="pk-card-link" aria-label="{e(p["full"])}">{cover(p)}</a>'
                      if p["has_page"] else cover(p))
        h3 = f'<a href="{p["url"]}">{e(p["full"])}</a>' if p["has_page"] else e(p["full"])
        cards += f'''
        <article class="pk-card" id="pack-{p["key"]}" style="--c:{p["color"]}">
          {cover_html}
          <div class="pk-card-body">
            <p class="pk-card-use" style="color:{p["color"]}">{p["weeks"]}・{e(p["cst"])}主題</p>
            <h3>{h3}</h3>
            <p class="pk-card-lead">{e(p["lead"])}</p>
            <ul class="pk-card-classes">{cls}</ul>
            <p class="pk-card-meta">{e(P.PACK_INCLUDES)}</p>
            <div class="pk-card-foot"><span class="pk-price">即將上架</span>{btn}</div>
          </div>
        </article>'''
    term = "".join(f'<li style="--c:{p["color"]}"><em>{p["weeks"]}</em><strong>{e(p["word"])}</strong><span>{e(p["theme"])}</span></li>'
                   for p in P.PACKS)
    out += f'''
  <section class="pk-section pk-tint" id="packs">
    <div class="container">
      <div class="pk-head"><h2>六個主題包</h2><p>一包＝一個生活主題、兩堂課。每週帶一堂，6 包剛好排滿一期 12 週。</p></div>
      <div class="pk-grid">{cards}
      </div>
      <div class="pk-all">
        <div class="pk-all-top">
          <div>
            <span class="pk-kicker">全套・一期 12 週</span>
            <h3>六包全收｜12 堂樂齡認知活動課，一期不重複主題</h3>
            <p>每週一堂，從菜市場、老家用品、數字、味道與聲音、廟口，一路聊到台灣各地。</p>
          </div>
          <div class="pk-all-cta"><span class="pk-price">即將上架</span><a class="pk-btn-sm ghost" href="#gift" data-cta="pack-notify-all">上架通知我</a></div>
        </div>
        <ol class="pk-term">{term}</ol>
      </div>
    </div>
  </section>
'''
    order = ["暖身", "主活動", "紙筆收尾"]
    gift = sorted(((s, c[2]) for s, c in CATALOG.items() if c[2]),
                  key=lambda g: order.index(g[1]) if g[1] in order else 9)
    gift_items = "".join('<li><img src="/assets/lessons/%s.jpg" alt="" width="1200" height="630" loading="lazy"><span><em>%s</em>%s</span></li>' % (
        s, e(role), e(L[s]["name"])) for s, role in gift)
    out += f'''
  <section class="pk-section" id="gift">
    <div class="container">
      <div class="pk-gift">
        <div>
          <span class="pk-kicker">先試帶一堂</span>
          <h2>{e(GIFT_TITLE)}</h2>
          <p>{e(GIFT_INTRO)}</p>
{B.gift_form_html(form_cls="pk-gift-form", btn_cls="pk-gift-btn")}        </div>
        <ul class="pk-gift-list">{gift_items}</ul>
      </div>
    </div>
  </section>

  <section class="pk-section pk-tint" id="catalog">
    <div class="container">
      <div class="pk-head"><h2>教案目錄</h2><p>目前共 {n} 套，照一堂課的用途分成四類：暖身猜一猜、懷舊聊往事、生活數字、紙筆動腦。</p></div>
{B.catalog_groups_html(L)}    </div>
  </section>

  <section class="pk-section" id="why">
    <div class="container">
      <div class="pk-head"><h2>為什麼這樣設計</h2><p>教案的帶法參考兩類有研究支持的團體活動。</p></div>
      <div class="pk-why">
        {"".join("<div><h3>" + e(h) + "</h3><p>" + e(t) + "</p></div>" for h, t in P.WHY)}
      </div>
      <p class="pk-disclaimer">{e(P.DISCLAIMER)}</p>
    </div>
  </section>

  <section class="pk-section pk-tint" id="author">
    <div class="container">
      <div class="pk-head"><h2>教案設計者</h2></div>
      {about_html()}
    </div>
  </section>

  <section class="pk-section" id="faq">
    <div class="container">
      <div class="pk-head"><h2>常見問題</h2></div>
      <div class="pk-faq">{faq_html}</div>
      <div class="pk-refs"><h3>參考文獻</h3><ol>{refs_html(P.REFS)}</ol></div>
    </div>
  </section>
'''
    out += B.CTA
    out += B.footer(B.GIFT_JS)
    write("index.html", out)


# ───────────────────────── 主題包內頁（灶腳味）─────────────────────────
def build_kitchen(p):
    K = P.KITCHEN
    url = SITE + BASE + p["key"] + "/"
    refs = (P.REFS[0], P.REFS[2])
    faq_html, faq_ld = faq_block(K["faqs"])
    ld_res = {"@context": "https://schema.org", "@type": "LearningResource", "name": p["full"],
              "description": K["desc"], "url": url, "inLanguage": "zh-TW",
              "learningResourceType": "活動教案包", "about": p["theme"],
              "educationalUse": "團體活動、居家陪伴活動", "timeRequired": "PT60M",
              "audience": {"@type": "Audience", "audienceType": "活動帶領者、照顧服務員、職能治療師、家屬"},
              "author": AUTHOR_LD, "publisher": AUTHOR_LD, "dateModified": B.TODAY,
              "hasPart": [{"@type": "LearningResource", "name": "第 %d 堂：%s" % (j + 1, c[0]), "timeRequired": "PT60M"}
                          for j, c in enumerate(p["classes"])],
              "citation": [t.replace("<em>", "").replace("</em>", "") for t, u in refs]}
    out = B.head(K["title"], K["desc"], BASE + p["key"] + "/", SITE + "/assets/lessons/guess-the-vegetable.jpg",
                 [ld_res, crumb_ld((p["word"] + "教案包", url)), faq_ld], extra_css=CSS)
    out += B.NAV

    classes_html = ""
    for j, c in enumerate(K["classes"]):
        rows = "".join(f"<dt>{e(a)}<small>{e(b)}</small></dt><dd>{e(x)}</dd>" for a, b, x in c["rows"])
        classes_html += (f'<article class="pk-class"><p class="pk-class-no">第 {j + 1} 堂・約 60 分鐘</p>'
                         f'<h3>〈{e(c["name"])}〉</h3><dl>{rows}</dl></article>')
    include_html = "".join(f"<li><strong>{e(a)}</strong><span>{e(b)}</span></li>" for a, b in K["include"])
    gift_slugs = set(s for s, c in CATALOG.items() if c[2])
    rows = ""
    for s, n in K["games"]:
        x = L[s]
        tag = '<span class="pk-tag gift">免費試用</span>' if s in gift_slugs else ""
        rows += f'''
          <li class="pk-lesson">
            <img src="/assets/lessons/{s}.jpg" alt="{e(x["name"])} 教案畫面" width="1200" height="630" loading="lazy">
            <div><p class="pk-lesson-no">第 {n} 堂用</p><h3>{e(x["name"])}</h3><p>{e(x["card"])}</p><div class="pk-tags">{tag}<span class="pk-tag">螢幕上玩</span></div></div>
          </li>'''
    scene_html = "".join(f"<li>{e(x)}</li>" for x in K["scene"])
    facts_html = "".join(f"<tr><th>{e(a)}</th><td>{e(b)}</td></tr>" for a, b in K["facts"])
    side_html = "".join(f"<li>{e(x)}</li>" for x in K["side"])
    others = [q for q in P.PACKS if q is not p]
    nxt = others[:2]

    out += f'''
  <div class="container pk-detail">
    <nav class="pk-crumb" aria-label="麵包屑"><a href="/">首頁</a><span>›</span><a href="{BASE}">活動教案</a><span>›</span>{e(p["word"])}教案包</nav>
    <div class="pk-detail-grid">
      <main class="pk-main" style="--c:{p["color"]}">
        <p class="pk-card-use" style="color:{p["color"]}">主題教案包・2 堂課・{e(p["cst"])}主題</p>
        <h1>{e(p["full"])}</h1>
        <p class="pk-lede">{e(K["lede"])}</p>
        <p class="pk-by">教案設計：<strong>施昱廷 職能治療師</strong></p>
        <div class="pk-mobile-cover">{cover(p, big=True)}</div>
        <nav class="pk-tabs" aria-label="本頁目錄"><a href="#intro">簡介</a><a href="#contents">兩堂課</a><a href="#include">包裡有什麼</a><a href="#demo">怎麼用</a><a href="#use">適合誰</a><a href="#faq">常見問題</a></nav>

        <section id="intro" class="pk-block">
          <h2>想帶一堂完整的課，常常要自己湊三樣東西？</h2>
          <p>很多帶領者備課時都是這樣：</p>
          <ul class="pk-pain"><li>先想一個長輩有興趣的話題</li><li>再找一個投影帶得起來的遊戲</li><li>最後印一張每個人都做得完的學習單</li></ul>
          <p>三樣東西各找各的，彼此接不起來，下課就散了；下週又要從頭找。</p>
          <div class="pk-solution">
            <h3>這包的做法：一個主題，兩堂課接起來</h3>
            <p>兩堂課都圍繞「菜市場與家常菜」。第 1 堂每個人寫下自己的<strong>買菜清單</strong>，第 2 堂拿回來把買到的菜<strong>配成一桌</strong>。兩週後，每位長輩手上有一份自己的菜單，可以帶回家跟家人聊。</p>
          </div>
        </section>

        <section id="contents" class="pk-block">
          <h2>兩堂課怎麼上</h2>
          <p>每堂都照「談話 → 互動遊戲 → 紙本」排好，時間抓好，帶領者照順序帶就可以。</p>
          <div class="pk-classes">{classes_html}</div>
        </section>

        <section id="include" class="pk-block">
          <h2>包裡有什麼</h2>
          <ul class="pk-include">{include_html}</ul>
          <h3 class="pk-sub">用到的互動遊戲</h3>
          <ol class="pk-lessons">{rows}
          </ol>
        </section>

        <section id="demo" class="pk-block">
          <h2>怎麼用：兩週帶完這一包</h2>
          <div class="pk-demo"><ol>{scene_html}</ol></div>
          <div class="pk-solution">
            <h3>長輩答不出來？用三層問法</h3>
            <ol class="pk-3q"><li><b>1 開放題</b>「以前都去哪個市場買菜？」</li><li><b>2 二選一</b>「是去早市，還是黃昏市場？」</li><li><b>3 指著圖問</b>「這個是不是高麗菜？」</li></ol>
          </div>
        </section>

        <section id="use" class="pk-block">
          <h2>適合誰</h2>
          <table class="pk-facts">{facts_html}</table>
          <p class="pk-tip">6 個主題包都是同樣的格式。帶完{e(p["word"])}，接著帶 {"、".join('<a href="%s">%s</a>' % (q["url"], e(q["word"])) for q in nxt)}……每週一堂，一期 12 週不重複主題。</p>
          <div class="pk-evidence">
            <h3>研究怎麼說</h3>
            <p>認知刺激治療（CST）的原始研究用生活主題安排每次團體活動，食物就是其中一個主題（Spector et al., 2003）；系統性回顧發現，這類團體活動對輕度到中度失智者的認知功能有小幅幫助（Woods et al., 2023）。這個教案包是團體活動設計，不是醫療處置。</p>
          </div>
        </section>

        <section id="author" class="pk-block">
          <h2>教案設計者</h2>
          {about_html()}
        </section>

        <section id="faq" class="pk-block">
          <h2>常見問題</h2>
          <div class="pk-faq">{faq_html}</div>
          <div class="pk-refs"><h3>參考文獻</h3><ol>{refs_html(refs)}</ol></div>
        </section>
      </main>

      <aside class="pk-side">
        <div class="pk-side-card">
          {cover(p)}
          <div class="pk-side-body">
            <p class="pk-side-title">本教案包包含</p>
            <ul>{side_html}</ul>
            <p class="pk-price big">即將上架</p>
            <a class="pk-btn" href="{BASE}#gift" data-cta="pack-side-gift">留 Email，先領三套試用</a>
            <a class="pk-btn ghost" href="{BASE}#gift" data-cta="pack-side-notify">上架時通知我</a>
            <p class="pk-side-note">試用三套含本包的〈蔬菜猜猜看〉</p>
          </div>
        </div>
      </aside>
    </div>
  </div>

  <section class="pk-section pk-tint">
    <div class="container">
      <div class="pk-head"><h2>其他主題包</h2></div>
      <div class="pk-grid three">{"".join(f'<a class="pk-card mini" href="{q["url"]}">{cover(q)}<div class="pk-card-body"><h3>{e(q["full"])}</h3><p class="pk-card-meta">{q["weeks"]}・即將上架</p></div></a>' for q in others)}</div>
    </div>
  </section>
  <div class="pk-mobile-cta"><span>{e(p["word"])}｜2 堂課・即將上架</span><a href="{BASE}#gift" data-cta="pack-mobile-gift">先領三套試用</a></div>
'''
    out += B.footer()
    write(p["key"] + "/index.html", out)


def build_all():
    prepare()
    keys = [p["key"] for p in P.PACKS]
    assert len(keys) == len(set(keys)), "主題包 key 重複"
    assert not set(keys) & set(L), "主題包 key 不可以跟教案 slug 相同"
    build_index()
    for p in P.PACKS:
        if p["key"] == "kitchen" and p["has_page"]:
            build_kitchen(p)
        else:
            assert not p["has_page"], "還沒有這一包的內頁產生程式：" + p["key"]
