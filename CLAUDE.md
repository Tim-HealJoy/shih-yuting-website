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
