---
name: analyze-source-code
description: Explain existing application code and data flow, diagnose defects, assess algorithm or numerical correctness, or analyze performance bottlenecks and capacity. Works without a pending change or Git history.
metadata:
  olympus-type: action
---

# 分析程式行為

依指定路徑或目前工作目錄找出目標。多個獨立專案無法辨識時先釐清。可直接分析現有檔案或指定演算法，無須工單、Git 紀錄或待審查的變更。只要求分析、診斷或評估時不改檔。

依問題選用下列方法，單一問題可直接處理。

- **導讀專案或功能**　從 README、目錄、相依套件與建置設定找出用途和入口。選代表性流程或指定功能，沿呼叫端、實作與測試追蹤輸入、模組分工、狀態、輸出和錯誤處理。註明動態載入與環境條件。文件和程式有落差時列出雙方證據，只有文件時標明無法驗證的行為。
- **定位缺陷**　實際行為偏離預期或錯誤間歇出現時，讀取[故障重現與假設查證](references/defect-isolation.md)，找出首次偏離的位置、觸發條件與影響。
- **判斷正確性**　檢查演算法、狀態轉移、不變量、終止或數值誤差時，讀取[正確性推理](../../../references/correctness.md)，列出命題、假設、推導或反例。
- **分析效能**　比較資料結構、估算應用程式容量或追查瓶頸時，讀取[演算法成本與效能證據](../../../references/performance.md)，區分估算與實測。

## 交付與驗收

依問題交付呼叫路徑、故障定位、正確性結論或成本分析。讓讀者能沿指定版本的檔案行號、輸入或可重跑的命令核對結論。分開呈現觀察、推論與未解問題。需要外部範例時說明希望 Artemis 查找的做法。

另有修復或最佳化要求時，用 `talos:implement-change` 實作，複驗原案例與對照案例。向 Hera 提供回歸情境，由 Hera 負責負載測試與驗收判讀。環境、正式服務或 pipeline 問題提供證據給 Poseidon。
