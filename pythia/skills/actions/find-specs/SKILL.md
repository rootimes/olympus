---
name: find-specs
description: Trace requirement evidence across versions, decisions, interfaces and acceptance tests. Report observations, inferences and gaps without deciding intended behavior.
metadata:
  olympus-type: action
---

# 尋找規格證據

依委託的故事、功能詞彙、正式名稱及版本，在授權範圍搜尋規格、架構決策紀錄（ADR）、API 契約、程式與驗收測試。可引用使用者或 Athena 提供的工單摘錄，標明來源與決策狀態。需要看板資訊時指出需由 Athena 取得的資料，不自行查票或撰寫工單。

比對版本、決議、介面或驗收證據時讀[需求追溯與證據判讀](references/traceability.md)。保留來源位置和版本，分列使用者原話、觀察、已核准決議與推論，並列衝突與缺口。

## 交付與驗收

核對每項發現是否能回查原文。回報已查範圍、證據與尚未建立的對應關係，不修改檔案、不派工。Apollo 判斷應有行為與驗收情境，Hera 判讀測試結果，Zeus 維護正式文件。
