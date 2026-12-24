# Iris 發文設定

執行環境需要 Python 3.11+。憑證從啟動 Codex 或 Python 時的程序環境取得，請勿將憑證寫入貼文檔或對話。

| 平台 | 環境變數 | 帳號與權限 |
| --- | --- | --- |
| Instagram | `INSTAGRAM_USER_ID`、`INSTAGRAM_ACCESS_TOKEN` | 透過 Instagram Login 授權專業帳號，權限為 `instagram_business_basic` 與 `instagram_business_content_publish`。可用 `INSTAGRAM_API_VERSION` 覆寫預設的 `v27.0`。 |
| Discord | `DISCORD_WEBHOOK_URL` | 使用目標文字頻道建立的 Incoming Webhook。 |
| Threads | `THREADS_USER_ID`、`THREADS_ACCESS_TOKEN` | 透過 Meta 應用程式取得 `threads_basic` 與 `threads_content_publish`。 |

以 UTF-8 儲存 `post.json`，只保留要發送的平台。Instagram 需要公開 HTTPS JPEG，Threads 和 Discord 可發純文字或附一張公開 HTTPS 圖片。依平台檢查文案長度及必要欄位。

```json
{
  "instagram": {"text": "新品上架", "image_url": "https://example.org/cover.jpg"},
  "discord": {"text": "新品上架，歡迎到頻道留言。"},
  "threads": {"text": "新品上架！"}
}
```

以下指令從 Olympus 根目錄執行。使用已安裝的技能時，將腳本路徑換成該技能目錄內的 `scripts/publish.py`。預設只做本機預覽並檢查變數格式，不會發送請求，也無法驗證帳號、媒體可讀性或發布權限。

```text
python iris/skills/actions/publish-post/scripts/publish.py post.json
```

只有使用者明確授權發送指定稿件與素材，並確認環境設定對應獲授權的帳號或頻道後，才使用 `--publish`。未指定 `--platform` 時會處理檔案內所有平台，可重複加上此參數限縮範圍。下例只發送到 Discord。

```text
python iris/skills/actions/publish-post/scripts/publish.py post.json --platform discord --publish
```

實際執行會逐平台輸出 JSON，成功時附上貼文 ID。部分平台失敗時回傳非零退出碼。收到 `unknown` 時，先查帳號或頻道是否已發布，無法確認時不要重試。重試時用 `--platform` 限定已確認未送達且仍獲授權的平台。

[Instagram 內容發布](https://developers.facebook.com/documentation/instagram-platform/content-publishing) · [Discord Execute Webhook](https://docs.discord.com/developers/resources/webhook#execute-webhook) · [Threads 貼文發布](https://developers.facebook.com/documentation/threads/posts)
