# 部落格內容與收錄規則

## 專案與語言

新站以 `.demeter-blog.json` 指定設定。只有缺少這個檔案時，才讀取 `.demeter-hugo.json` 且確認 `generator` 為 `demeter-hugo-v1`。新格式設定無效時應回報錯誤，不能改讀匯入設定掩蓋問題。匯入站沿用原有語言、預設語言與首頁標題。

- 一般文章放在 `resource/<語言>/posts/<slug>.md`。打字紀錄放在 `resource/<語言>/type/`，使用 `type` 版型。
- 首頁文案在 `pages/home.<語言>.md`。每個已設定的語言都要有首頁，即使該語言沒有已發表文章。
- 文章在開頭填寫 `title`、`date`、`lang`、`layout`。語言要符合目錄。同一篇文章的不同譯本共用 `translation_key`，每種語言只能有一份。缺少譯本時保留其他語言既有內容。
- `SITE_URL` 由建置程序的環境變數優先提供，未設定時使用專案的 `.env`。網址需包含部署子路徑。避免在報告中輸出設定檔或環境變數的完整內容。

## 如何判讀產物

| 內容 | 可直接造訪 | 進入首頁列表、搜尋與 RSS |
| --- | --- | --- |
| `draft: true` | 否 | 否 |
| `listed: false` 或 `hugo_section: true`，且非草稿 | 是 | 否 |
| 一般站的 `article` 或 `type`，符合收錄條件 | 是 | 是 |
| Hugo 匯入站的非草稿、非章節頁 | 是 | 只收錄 `posts/` 或 `type/` 下符合條件的內容 |

`listed: false` 仍會產生可造訪的頁面。需要保密的資料應留在作業範圍外。不要複製整個 `resource/original/` 到部署目錄。匯入站沿用原本的 favicon 與建置標記。
