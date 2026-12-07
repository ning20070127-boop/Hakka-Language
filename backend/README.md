# HakkaDesk 客語五分鐘

面向桌面瀏覽器的客語微學習工作台：固定側邊欄、多腔調教材、認證題型練習、親子白板與情境對話。介面以 1280px 以上寬螢幕為主，API 未設定 OpenAI 金鑰時仍可使用內建情境模板。

## 專案結構

```text
frontend/   React 18、TypeScript、Vite、Tailwind CSS、Lucide
backend/    Python 3.11、FastAPI、SQLAlchemy、SQLite/PostgreSQL
render.yaml Render Blueprint（API、靜態網站、PostgreSQL）
```

## 本機啟動

需要 Node.js 20+ 與 Python 3.11+。在專案根目錄開兩個終端機。

### API

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

API 首次請求會建立 SQLite `hakka_desk.db` 並載入 48 筆四腔調生活教材、24 題練習題。健康檢查網址為 `http://localhost:8000/api/health`。若有 OpenAI API Key，可在啟動前設定 `$env:OPENAI_API_KEY="..."`；未設定時使用內建模板。

### 桌面網站

```powershell
cd frontend
npm install
npm run dev
```

Vite 預設使用 `http://localhost:5173`，本機 API 位址預設為空字串並走同源 `/api`。若前後端分開部署，於 `frontend/.env` 設定 `VITE_API_URL=https://你的-api.onrender.com` 後重新建置。

鍵盤操作：`Space` 播放/暫停句子，`B` 切換盲聽字幕，模擬測驗用 `1–4` 作答；`Ctrl/⌘ + K` 開啟教材工作區。語音輸入使用瀏覽器 SpeechRecognition，在支援該 API 的 Chrome 或 Edge 以麥克風權限運作。

## GitHub → Render 一鍵部署

1. 將整個專案推送到 GitHub repository。
2. 在 Render Dashboard 選擇 **New → Blueprint**，連結 repository 並選取根目錄 `render.yaml`。
3. 建立 Blueprint 時填入 `OPENAI_API_KEY`（可留空；留空會使用內建模板），確認 PostgreSQL 與兩個服務後部署。
4. Render 會建立 `hakka-desk-api`、`hakka-desk-web` 和 `hakka-desk-db`。靜態網站的 `VITE_API_URL` 參照 API service host；API CORS 允許 Render 前端網域。

部署完成後可檢查 `https://<API host>/api/health`，網站會由靜態服務提供並將前端路由 rewrite 到 `index.html`。SQLite 僅適合本機開發，Render 會使用 Blueprint 建立的 PostgreSQL。

## API 路由

- `GET /api/health`
- `GET /api/lessons?dialect=sixian&category=家庭親子`
- `GET /api/quiz?dialect=sixian&limit=5`
- `POST /api/quiz/submit`
- `POST /api/roleplay`
- `GET /api/progress`、`POST /api/progress/track`
- `POST /api/cards`、`DELETE /api/cards/{id}`

## 資料與語音說明

教材、拼音與對話回覆為示範學習內容，腔調差異及字詞拼音請以客委會教材、認證公告或合格師資校訂後再用於正式教學。瀏覽器語音合成採裝置提供的語音，不代表客語母語發音；語音辨識的辨識品質則會依瀏覽器、作業系統和麥克風而異。

