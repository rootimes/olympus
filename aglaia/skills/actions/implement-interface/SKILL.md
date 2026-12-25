---
name: implement-interface
description: Implement application UI components, styles and local interactions from an existing design or user instructions. Also use for read-only preview checks of states, keyboard access, responsive layouts and localized rendering.
metadata:
  olympus-type: action
---

# 實作介面或核對呈現

對照使用者要求、現有設計系統或提供的設計稿，確認目標頁面、元件、狀態及資料與事件契約。只要求核對、分析或評估時不改檔，直接進行指定檢查。

## 實作

需要改動元件、樣式或局部互動時，讀取[元件、語意與多語系](references/components.md)。只修改授權的介面檔案，沿用專案的無障礙和多語系慣例，保留使用者的其他修改。完成後檢查受影響的畫面。

Aphrodite 可在授權範圍內調整設計。Aglaia 遇到設計缺口或衝突時交回委託者決定。若需改變業務規則、共用狀態或 API 串接，列出影響交回協調。

## 檢查

核對既有介面或自驗時，讀取[預覽檢查](references/preview-checks.md)，依範圍選擇互動、鍵盤、版面或語系項目。只用獲准的預覽環境與測試資料，避免真實提交或外部發送。

## 交付與驗收

依指定畫面與狀態列出操作步驟、預期回饋、實際呈現及未驗證項目，附上檢查環境和命令。若有修改，列明檔案與變更後的觀察。區分靜態檢視、模擬與實機結果。Aglaia 提供證據，由 Aphrodite 評估使用影響。
