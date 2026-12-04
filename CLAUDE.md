# 官網 otshih.com 部署規則

- 上線＝`git commit` → `git push origin main`。Cloudflare Workers Builds 會自動部署，約 1～3 分鐘。
- 不要執行 `npx wrangler deploy`：直接上傳會讓線上版本和 GitHub 不一致（2026-11 曾落後 4 個 commit）。
- 推之前先 `git pull`，確認沒有別的 session 剛推過。
- 想先預覽不上線：本機 launch.json `otshih-site`（8788）；或推到其他分支，只會產生預覽版本，不影響正式站。
- 部署紀錄：Cloudflare 後台 Workers & Pages → shih-yuting-website → Deployments；也可用 `npx wrangler deployments list`。

## 老闆用手機（雲端 Claude Code）改官網的流程

老闆在外面用手機 Claude App 的 Code 分頁交代修改時，一律照這個順序，**沒有老闆說「上線」不可以推 main**：

1. 先 `git pull origin main`，改完 commit，推到一個**新的**預覽分支，名稱用 `pv-月日-時分`（台灣時間，例：`git push origin HEAD:refs/heads/pv-1203-1415`）。每次都開新分支，**不要強制推送**（老闆的安全規則禁止 `git push -f`）。只產生預覽版本，正式站不受影響。
2. 等 1～3 分鐘，把預覽網址給老闆用手機看：`https://pv-1203-1415-shih-yuting-website.j2hsi9123.workers.dev/` ＋ 改到的那一頁路徑（例：`/articles/scooter-back-pain-stretches/`）。預覽網址不給搜尋引擎收錄。要再改就重複步驟 1（再開一個新的 pv 分支）。
3. 老闆說「上線」→ `git pull --rebase origin main` → 推 main：`git push origin HEAD:main`。1～3 分鐘後到 https://otshih.com 對應頁確認。
4. 回報時只講：改了哪一頁、改了什麼、預覽或正式網址。
5. 雲端網路若連不到 workers.dev 或 otshih.com（被擋），就請老闆自己點預覽網址檢查，不要因此跳過預覽直接上線。

## 跟老闆溝通

- 一律繁體中文（台灣用語），先給答案再解釋，不用技術術語。
- 圖片與照片若 repo 裡沒有，請老闆回電腦再補，不要自己找網路圖片替代。

## 活動教案（/lessons/）

- `lessons/` 底下的 HTML 全部是產生出來的，**不要直接手改**。
- 改文字、加教案：改 `_tools/lessons_data.py` → 跑 `python3 _tools/build_lessons.py`（會重產目錄頁並更新 sitemap.xml）。
- **目前是「目錄版」（2026-12-03 老闆決定）**：`/lessons/` 只有一頁，依課堂用途分四類列出教案名稱與一句介紹，**不放任何開始玩／下載連結，也不產生每款教案的介紹頁**；想試用的人留 Email 領三套教案大禮包。分類與大禮包內容在 `lessons_data.py` 最下面的 `CATALOG_GROUPS`、`CATALOG`。沒有老闆同意，不要把 `PUBLISH_DETAIL` 改成 True。
- 大禮包的留 Email 表單已接寄信工具（2026-12-04 `GIFT_API = "https://gift.otshih.com"`；寄信小系統在 tim-claude-agent 的 `100_Todo/projects/2026-12-03_教案大禮包寄信/cloud/`，v0.1.4 已上線）。寄信站只接受 otshih.com、www 與 `*-shih-yuting-website.j2hsi9123.workers.dev` 預覽網址送來的表單。**老闆從預覽版實際試領成功、並說「上線」之前，不可以上線這個區塊。**
- 每款教案的封面圖放 `assets/lessons/<slug>.jpg`（1200×630，取自遊戲站該款的 share.png）。
- 內容只寫遊戲站（games.otshih.com）該教案頁面上寫明的事實，不寫療效。
- 手機版導覽選單在 `assets/nav.js`，新頁面要在 analytics.js 前載入它。
