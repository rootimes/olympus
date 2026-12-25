---
name: publish-post
description: Format and preview approved posts for Instagram, Discord and Threads. Send only to explicitly authorized destinations and report each result.
metadata:
  olympus-type: action
---

# 社群貼文發布

1. 依使用者指示或 Hermes 交接資料核對平台、帳號或頻道、核准文案和圖片。單獨使用時無須另請 Hermes 核准。保留原文、標點、換行與連結。需要改稿時交回委託者。只有平台與稿件時可做本機預覽，目的地未確認前不得發送。
2. 依[設定與用法](references/setup.md)準備貼文檔。沿用委託者的檔案或另存[貼文範本](templates/post.json)，只保留指定平台與確認過的內容。憑證只從程序環境讀取，對話與檔案只引用環境變數名稱。
3. 先用[發文工具](scripts/publish.py)執行 `python <script-path> <post.json>` 做本機預覽，核對內容與設定狀態。只受託預覽時即停。定稿、交接或預覽本身均不構成發送授權。
4. 分工時，同一貼文在每個目的地只由指定的發送者執行。已交由他人發送的項目不得重送。只有在使用者明確授權發送這份文案與素材到指定帳號或頻道，且確認設定對應該目的地後，才加上 `--publish`。用 `--platform` 限定本人負責且已授權的平台。

## 交付與驗收

只做預覽時，逐平台核對原文與素材，附上設定缺漏並註明未發送。實際發送後，逐平台回報成功貼文 ID、失敗原因或結果不明的階段。若結果不明，先從目標帳號或頻道查驗，未釐清前不得重送。部分成功時，使用 `--platform` 只重試已確認未送達且仍獲授權的平台。Iris 不自行決定發布規則、派工或處理工單。
