# AI 智慧應用人才培訓班（280 小時）— 招生網站

國立臺南大學推廣教育／產學合作 AI 人才培訓招生網站。Flask 分層架構（Controller →
Service → Repository），內容集中管理，前後端零外部 CDN 相依，可離線內網部署。

- 總時數：**280 小時**＝ 35 個上課日 × 每日 8 小時（上午 09:00–12:00、下午 13:00–17:00）
- 六大模組：48 + 40 + 56 + 56 + 48 + 32 ＝ 280（頁面與測試都會驗算）
- 地點：國立臺南大學（府城校區），台南市中西區樹林街二段 33 號

---

## 1. 專案架構

```text
myai/
├── app/
│   ├── __init__.py                  # app factory：設定、擴充、藍圖、錯誤處理、安全標頭
│   ├── content.py                  # ★ 全部課程文案／時數／課表／FAQ（單一內容來源）
│   ├── extensions.py               # db = SQLAlchemy()
│   ├── exceptions.py               # AppException / ValidationError / ForbiddenError ...
│   ├── security.py                 # 後台 token 驗證（secrets.compare_digest）
│   ├── models/
│   │   └── enrollment.py           # Enrollment 模型（enrollments 表）
│   ├── repositories/
│   │   └── enrollment_repository.py# 純資料存取，參數化查詢，不處理例外
│   ├── services/
│   │   └── enrollment_service.py   # 驗證與商業規則（電話正規化、重複報名、錯誤彙整）
│   ├── blueprints/
│   │   ├── pages.py                # / /curriculum /schedule /faculty /admission /faq /enroll /healthz
│   │   ├── enroll_api.py           # POST /api/enroll、GET /api/enroll/count
│   │   └── admin.py                # GET /admin/enrollments、GET /admin/enrollments.csv
│   ├── templates/
│   │   ├── base.html               # 版面骨架、導覽、頁尾
│   │   ├── pages/                  # home / curriculum / schedule / faculty / admission / faq / enroll
│   │   ├── admin/enrollments.html  # 後台列表
│   │   └── errors/error.html       # 404 / 403 / 500
│   └── static/
│       ├── css/main.css            # 唯一樣式檔（深藍 × 青綠，手機優先）
│       └── js/main.js              # 選單、進度條動畫、表單 AJAX
├── tests/
│   ├── conftest.py                 # 每個測試一個乾淨的記憶體 DB
│   ├── test_pages.py               # 7 個頁面 200、280 小時、無 CDN、404、安全標頭
│   ├── test_content.py             # 時數加總＝280、35 天 × 8 小時、內容自檢
│   ├── test_enroll_api.py          # 成功／格式錯誤／注入／重複報名／截斷
│   └── test_admin.py               # 未授權 403、CSV、XSS 轉義
├── config.py                       # Config / DevelopmentConfig / TestingConfig（全部吃環境變數）
├── run.py                          # 開發啟動入口
├── requirements.txt
├── .env.example
└── .gitignore
```

分層原則：**Controller 只收發 HTTP**、**Service 管商業規則與驗證**、**Repository 只管資料存取**。
新增功能時的順序是 model → repository → service → blueprint → template。

---

## 2. 安裝與啟動

需要 Python 3.11 以上（開發時用 3.13 驗證）。

```bash
cd myai
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env      # 填入 SECRET_KEY（ADMIN_TOKEN 需要後台時再填）
export $(grep -v '^#' .env | xargs)   # 或使用 python-dotenv / direnv

python run.py             # http://127.0.0.1:5000
```

`run.py` 會讀 `APP_ENV`（預設 `development`）、`PORT`、`HOST`。
第一次啟動時會自動建立 `instance/enrollments.db` 與資料表。

### 環境變數

| 變數 | 說明 |
| --- | --- |
| `APP_ENV` | `development` / `testing` / `production` |
| `SECRET_KEY` | 必填（正式環境）。產生方式：`python -c "import secrets;print(secrets.token_hex(32))"` |
| `DATABASE_URL` | 選填，預設 `sqlite:///<專案>/instance/enrollments.db` |
| `ADMIN_TOKEN` | 後台存取權杖。**留空＝後台完全關閉（一律 403）**，沒有預設密碼 |
| `SESSION_COOKIE_SECURE` | 上 HTTPS 後設 `1` |
| `SITE_URL` | 對外網址，用於信件或分享連結 |

`.env` 不進版控（見 `.gitignore`），只提交 `.env.example`。

---

## 3. 測試

```bash
cd myai
.venv/bin/python -m pytest tests -q
```

目前 47 個測試全綠，涵蓋：

- 7 個頁面都回 200、首頁與課程頁真的出現 **280** 與六大模組時數
- 時數加總＝280、35 天 × 8 小時、每個模組天數 × 8 ＝模組時數
- 頁面不得引用外部 CDN／外部字型（離線可用）
- `POST /api/enroll` 成功 201、缺欄位／格式錯誤 400 並回逐欄錯誤、重複報名 409
- SQL injection 字串只會被當一般文字存下，資料表完好
- 後台沒帶 token、token 錯誤、未設定 `ADMIN_TOKEN` 都是 403；CSV 匯出與 XSS 轉義
- 404 頁、安全標頭（`X-Content-Type-Options`、`X-Frame-Options`）

---

## 4. API

### POST /api/enroll

接受 JSON 或 `application/x-www-form-urlencoded`。

```bash
curl -X POST http://127.0.0.1:5000/api/enroll \
  -H 'Content-Type: application/json' \
  -d '{"name":"王小明","phone":"0912345678","email":"ming@example.com","background":"career-switch","note":"想了解夜間補課"}'
```

成功（201）：

```json
{"success": true, "message": "報名資料已收到，主辦單位將與你聯繫確認後續流程。",
 "data": {"id": 1, "name": "王小明", "phone": "0912345678", "email": "ming@example.com",
          "background": "career-switch", "masked_email": "mi***@example.com", "created_at": "..."}}
```

驗證失敗（400，一次列出所有欄位錯誤）：

```json
{"success": false, "message": "填寫資料有誤，請檢查標示的欄位。",
 "errors": {"phone": "手機格式不正確，請填 09 開頭的 10 碼號碼"}}
```

規則：姓名 2–40 字（中英文／數字／常見符號）、手機須為 `09` 開頭 10 碼
（`+886` 會自動轉換）、Email 須符合格式、備註上限 500 字（超過截斷）、
同一組 Email 或手機重複報名回 409。

### GET /api/enroll/count

```json
{"success": true, "data": {"count": 12}}
```

### 後台

```bash
curl 'http://127.0.0.1:5000/admin/enrollments?limit=50&token=<ADMIN_TOKEN>'
curl -H 'X-Admin-Token: <ADMIN_TOKEN>' http://127.0.0.1:5000/admin/enrollments
curl -o enrollments.csv 'http://127.0.0.1:5000/admin/enrollments.csv?token=<ADMIN_TOKEN>'
```

`limit` 會被夾在 1–1000。未設定 `ADMIN_TOKEN` 時整個後台關閉。

---

## 5. 部署（gunicorn）

```bash
cd myai
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export APP_ENV=production
export SECRET_KEY="$(python -c 'import secrets;print(secrets.token_hex(32))')"
export ADMIN_TOKEN="$(python -c 'import secrets;print(secrets.token_urlsafe(24))')"
mkdir -p instance

gunicorn -w 3 -b 127.0.0.1:8000 --access-logfile - 'run:app'
```

- 前面接 nginx／Caddy 反向代理並上 TLS，再設 `SESSION_COOKIE_SECURE=1`。
- SQLite 只適合單機低併發；多人同時報名請改 `DATABASE_URL` 指向 PostgreSQL，
  requirements 再加 `psycopg[binary]`（程式碼不用改，SQLAlchemy 會處理）。
- 定期備份 `instance/enrollments.db`（或用 `sqlite3 .backup`）。
- 健康檢查端點：`GET /healthz` → `{"status": "ok", ...}`。

---

## 6. 內容要怎麼改

**所有文案、時數、課表都只在 `app/content.py`**，模板不含寫死的課程數字。

| 想改什麼 | 改哪裡 |
| --- | --- |
| 機構名、課程名、標語、地點、洽詢窗口 | `SITE` |
| 六大模組名稱／時數／主題／產出 | `MODULES`（`hours` 改了，天數與進度條會自動重算） |
| 35 天課表（每天上什麼、里程碑） | `SCHEDULE_DAYS` |
| 模組時間軸區塊 | `SCHEDULE_BLOCKS`（由 `MODULES` 推導，通常不用動） |
| 四大賣點、招生對象、報名條件 | `HIGHLIGHTS` / `AUDIENCE` / `REQUIREMENTS` |
| 報名流程、注意事項 | `ADMISSION_PROCESS` / `ADMISSION_NOTES` |
| 師資（只寫職稱與專長，不寫真名） | `FACULTY` |
| FAQ | `FAQ` |
| 各頁 `<title>`／description | `PAGE_META` |

### 尚未確認的資料（上線前必須補）

`content.py` 以 `TODO_CONFIRM` 標記、頁面顯示「洽詢」或「依招生簡章公告」的欄位：

- `SITE["start_date"]` 開課梯次日期
- `SITE["tuition"]` 學費
- `SITE["capacity"]` 名額
- `SITE["subsidy"]` 政府補助
- `FACULTY` 師資名單與學經歷

**這些一律不要填推測數字。** 補上真實資料後，記得執行 `pytest`：
`test_unconfirmed_fields_are_not_fabricated` 會檢查這四個欄位是否仍是「洽詢」，
正式上線前請把該測試改成驗證你填入的實際值（或直接移除該測試）。

### 驗算機制

`app/content.py` 的 `validate_content()` 會檢查模組時數總和＝`TOTAL_HOURS`、
每天 8 小時、每個模組的課表天數 × 8 ＝模組時數，並在 `create_app()` 啟動時
寫入 log；`test_content.py` 也在測試中驗證同一件事，時數改壞會立刻紅燈。

---

## 7. 安全性設計

- 密鑰全部走環境變數，程式與 `.env.example` 只有佔位說明。
- 後台 fail-closed：`ADMIN_TOKEN` 未設定即 403，不存在預設密碼。
- Token 比對使用 `secrets.compare_digest`，避免時序攻擊。
- 所有表單輸入經 Service 層正規化與白名單驗證，寫入走 SQLAlchemy 參數化查詢。
- 模板輸出由 Jinja2 自動轉義；後台另加 `X-Frame-Options`、`X-Content-Type-Options`、
  `Referrer-Policy` 與 CSP。
- 不收集身分證號、地址、生日等敏感資料；後台列表的 Email 仍為完整值，僅在 API
  回應中遮罩（`masked_email`）。

---

## 8. 推送到 GitHub

此環境沒有 GitHub 憑證，repo 已 commit 完成、只缺 remote。建立好空 repo 後執行：

```bash
git remote add origin https://github.com/<你的帳號>/myai.git && git branch -M main && git push -u origin main
```
