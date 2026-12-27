---
name: publish-post
description: Preview a confirmed post on Instagram, Discord or Threads, or send it to an explicitly authorized destination and verify delivery. Apply separately to each assigned post and destination.
metadata:
  olympus-type: action
---

# 社群貼文發布

1. 依使用者指示或 Hermes 交接資料，逐一核對指定的貼文、平台、帳號或頻道、文案版本和素材。單一目的地的定稿可直接處理，無須另請 Hermes 核准。需要規劃發布或協調多個版本時，將待決事項交回 Hermes 或委託者。保留原文、標點、換行與連結。需要改稿時交回委託者。只有平台與稿件時可做本機預覽，目的地未確認前不得發送。
2. 依[設定與用法](references/setup.md)準備貼文檔。沿用委託者的檔案或另存[貼文範本](templates/post.json)，只保留指定平台與確認過的內容。憑證只從程序環境讀取，對話與檔案只引用環境變數名稱。
3. 核對已有預覽的原文、素材、平台、目的地和設定。缺少預覽或任一項變更時，先用[發文工具](scripts/publish.py)執行 `python <script-path> <post.json> --platform <平台>` 做本機預覽。只受託預覽時即停。定稿、交接或預覽本身均不構成發送授權。
4. 發送前再次核對使用者是否明確授權這份文案與素材送到指定帳號或頻道，以及目前設定是否對應該目的地。每篇貼文在同一目的地只由指定的發送者執行一次。已交由他人、執行中、已送達或狀態不明的項目均不得重送。符合全部條件才加上 `--publish`，用 `--platform` 限定本人負責且已授權的平台。

## 交付與驗收

只做預覽時，核對原文、換行、連結與素材，附上設定缺漏並註明未發送。實際發送後，依目的地與版本回報成功貼文 ID、失敗原因或結果不明的階段。若結果不明，先從目標帳號或頻道查驗，未釐清前不得重送。只重試已確認未送達且仍獲授權的項目，必要時拆分檔案，用 `--platform` 限定平台，避免影響其他目的地。
