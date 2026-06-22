# 🦁 Safari Guide AI

## 智慧生態園區導覽與資料飛輪平台

Safari Guide AI 是一套結合 **AI 物種辨識、多語系語音導覽、後台審核管理與 Data Flywheel（資料飛輪）** 概念的智慧生態園區導覽系統。

本專案目前定位為 **MVP / PoC（概念驗證）**：核心目的不是宣稱模型已達商用完美辨識，而是驗證「遊客拍照 → AI 辨識 → 使用者回報 → 管理員審核 → 資料集累積 → 未來重訓」這條可持續優化的資料閉環。

---

## 🎯 專案目標

本系統希望應用於動物園、生態園區、自然教育中心或觀光場域，讓遊客可以用手機拍照取得物種介紹，管理端則能持續收集真實環境中的辨識案例，作為後續模型改善的資料來源。

目前已完成：

- YOLOv8 物種辨識服務
- 已提供訓練完成的模型權重 `models/best.pt`
- FastAPI 遊客端 API
- Streamlit 管理後台
- 繁中 / 英文 / 日文多語系導覽
- Web Speech API 語音導覽
- MySQL 3NF 多語系資料表
- RBAC 角色分流後台
- 遊客回報與人工審核流程
- Data Flywheel MVP 資料閉環
- Caddy + ngrok 單一網域反向代理架構

---

## 🧠 核心概念：Data Flywheel

```text
遊客拍照
    ↓
AI 模型辨識
    ↓
遊客確認 / 修正
    ↓
管理員審核
    ↓
verified_dataset
    ↓
未來重新訓練模型
    ↓
模型逐步改善
```

本專案最重要的價值並非單純使用 YOLOv8，而是建立一套能持續累積資料、修正模型盲點、並為後續 MLOps 鋪路的資料飛輪架構。

---

## 🧠 模型權重

本專案已提供訓練完成的 YOLOv8 模型權重：

```text
models/best.pt
```

系統預設會從 `.env` 中的 `MODEL_PATH` 讀取模型路徑：

```env
MODEL_PATH=models/best.pt
```

若需要替換成自行訓練的模型，請將新的 `.pt` 權重檔放入 `models/` 資料夾，並於 `.env` 中修改 `MODEL_PATH`。

> 補充：本專案的 `best.pt` 檔案較小，因此為了讓使用者 clone 後能更容易執行 demo，此 GitHub 版本選擇直接保留 `models/best.pt`。若未來模型檔案變大，建議改用 GitHub Releases、Google Drive、Hugging Face Hub 或 Git LFS 管理模型權重。

---

## ⚠️ 已知限制與誠實揭露

本專案目前主要聚焦於 **正樣本（Positive Samples）** 蒐集，尚未建立完整的大規模 **背景負樣本（Negative Samples）** 與 **Open World Recognition** 資料集。

因此在開放世界場景中，模型可能會將以下內容誤判為已知物種：

- 色彩鮮豔的塑膠製品
- 圖案複雜的海報或廣告看板
- 動漫插圖或印刷圖片
- 顏色接近昆蟲翅膀紋理的背景物件

例如：

```text
五彩斑斕的照片 / 圖案
    ↓
可能被模型誤判為蝴蝶
```

這是目前專案需要補強的地方。現階段因時間限制，尚未完成大規模垃圾資料、背景資料與負樣本訓練，因此 README 以 MVP 方式誠實揭露此限制。

後續改善方向：

1. 蒐集遊客回報的錯誤案例
2. 將非目標圖片歸類為 `other` 或背景負樣本
3. 建立背景雜訊資料集
4. 將誤判案例納入重新訓練
5. 逐步降低開放世界誤判率

---

## 🛠 技術架構

### 後端服務

- **FastAPI**：提供首頁、圖片上傳、AI 推論、圖片下載與回報 API
- **YOLOv8 / Ultralytics**：進行影像分類推論
- **MySQL / PyMySQL**：儲存物種主資料、翻譯資料與遊客回饋紀錄
- **python-dotenv**：管理環境變數

### 前端服務

- **HTML / CSS / JavaScript**
- 行動裝置相機上傳
- Canvas 圖片壓縮
- Web Speech API 多語系語音導覽
- 前端回報選單依語系動態切換

### 管理後台

- **Streamlit**：視覺化管理中台
- **RBAC 角色分流**：
  - 超級管理員：完整功能
  - AI 數據標籤員：只看資料飛輪審核
  - 外語翻譯官：只看多語系內容維護

### 網路架構

- **Caddy**：本地 Reverse Proxy
- **ngrok**：開發展示用公網 HTTPS 隧道
- 單一網域分流：

```text
/       → FastAPI 遊客端
/admin  → Streamlit 管理後台
```

---

## 📊 系統架構圖

```mermaid
flowchart LR
    Visitor[遊客手機 / Camera Upload] --> Ngrok[ngrok HTTPS Tunnel]
    Admin[管理員瀏覽器 /admin] --> Ngrok
    Ngrok --> Caddy[Caddy Reverse Proxy :7999]
    Caddy --> FastAPI[FastAPI :8000]
    Caddy --> Streamlit[Streamlit :8501]
    FastAPI --> YOLO[YOLOv8 Model]
    FastAPI --> MySQL[(MySQL 3NF Database)]
    FastAPI --> Uploads[visitor_uploads]
    Streamlit --> MySQL
    Streamlit --> Verified[verified_dataset]
    Uploads --> Verified
    Verified -. future retraining .-> YOLO
```

---

## 📁 專案結構

```text
safari-guide-ai/
├── components/
│   ├── flywheel.py              # 資料飛輪審核元件
│   └── languages.py             # 多語系資料維護元件
├── models/
│   └── best.pt                  # YOLOv8 模型權重
├── static/
│   ├── index.html               # 遊客行動端頁面
│   └── style.css                # 前端樣式
├── verified_dataset/
│   └── .gitkeep                 # 審核後資料集，不上傳真實圖片
├── visitor_uploads/
│   └── .gitkeep                 # 遊客暫存圖片，不上傳真實圖片
├── .env.example                 # 環境變數範例
├── .gitignore                   # GitHub 排除規則
├── admin_dashboard.py           # Streamlit 管理後台
├── Caddyfile                    # Caddy 反向代理設定
├── database.py                  # MySQL 連線與資料操作
├── init_mysql.py                # 建立資料庫 / 資料表 / 初始資料
├── main.py                      # FastAPI 主服務
├── messages.py                  # 多語系系統訊息
├── requirements.txt             # 精簡依賴套件
├── schema.sql                   # MySQL 資料表結構
└── utils.py                     # 共用工具函式
```

---

## 🚀 快速啟動

### 1. 建立虛擬環境

```bash
python -m venv .venv
```

Windows：

```bash
.venv\Scripts\activate
```

macOS / Linux：

```bash
source .venv/bin/activate
```

### 2. 安裝依賴

```bash
pip install -r requirements.txt
```

### 3. 建立 `.env`

請複製 `.env.example` 並改名為 `.env`：

```bash
cp .env.example .env
```

Windows PowerShell：

```powershell
Copy-Item .env.example .env
```

請依照你的 MySQL 設定修改 `.env`。

`.env` 中的模型路徑預設為：

```env
MODEL_PATH=models/best.pt
```

### 4. 確認模型權重

此 GitHub 版本已提供模型權重：

```text
models/best.pt
```

若此檔案存在，通常不需要額外放入模型即可執行推論。

若你要改用自行訓練的模型，請將新的權重檔放入 `models/`，並修改 `.env` 的 `MODEL_PATH`。

### 5. 初始化 MySQL

```bash
python init_mysql.py
```

這會自動：

- 建立資料庫
- 建立資料表
- 寫入 12 種初始物種資料
- 寫入中英文導覽內容

### 6. 啟動 FastAPI

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 7. 啟動 Streamlit 管理後台

```bash
streamlit run admin_dashboard.py --server.port=8501 --server.baseUrlPath=/admin
```

### 8. 啟動 Caddy

請先自行安裝 Caddy，然後執行：

```bash
caddy run --config ./Caddyfile
```

### 9. 啟動 ngrok

```bash
ngrok http 7999 --domain=你的專屬網域.ngrok-free.dev
```

---

## 🔐 Demo 測試帳號

> 以下帳號僅用於 PoC 展示，不代表正式產品化資安設計。

| 角色 | 帳號 | 密碼 | 權限 |
|---|---|---|---|
| 超級管理員 | `admin` | `password123` | 全部功能 |
| AI 數據標籤員 | `kevin_ai` | `kevin_test_pass` | 資料飛輪審核 |
| 外語翻譯官 | `yuki_tour` | `yuki_test_pass` | 多語系內容維護 |

正式產品化時應改為：

- MySQL 帳號資料表
- Bcrypt 密碼雜湊
- JWT / OAuth2 驗證
- Refresh Token
- Audit Log 操作紀錄

---

## 🧪 GitHub 公開版整理內容

此版本已移除不適合公開上傳的內容：

- `.env` 私密環境變數
- `caddy.exe`
- `ngrok.exe`
- `state.db`
- `visitor_uploads` 內的真實圖片
- `verified_dataset` 內的真實圖片與標籤
- `__pycache__`
- `.pyc`
- YOLO 訓練輸出 `runs/`
- 測試暫存資料夾

此版本保留：

- `models/best.pt` 模型權重
- `.env.example`
- `.gitignore`
- `schema.sql`
- `utils.py`
- 精簡版 `requirements.txt`
- GitHub-ready README

`.gitignore` 中建議保留以下規則，避免未來不小心上傳其他大型模型或訓練輸出：

```gitignore
*.pt
!models/best.pt
*.onnx
*.engine
runs/
weights/
yolo_dataset_staging/
split_dataset/
```

---

## 🔮 Roadmap

短期可改善：

- 補充背景負樣本資料集
- 加入 `other / unknown / background` 分類策略
- 建立模型評估指標：Accuracy、Precision、Recall、Confusion Matrix
- 補上 Demo 截圖與操作影片

中期可改善：

- 將帳密移至資料庫並加密
- Docker Compose 一鍵啟動
- MLflow 模型版本管理
- 自動重訓流程

長期可改善：

- Kafka 非同步資料管線
- Airflow 批次排程
- Kubernetes 部署
- Grafana 監控 API 與模型服務

---

## 專案定位

本專案不是最終商用成品，而是一個具備完整資料閉環概念的 **MLOps-Ready MVP**。

目前已可展示 AI 導覽、資料回饋、後台審核與多語系管理流程；後續若補齊背景負樣本與自動重訓流程，即可進一步提升模型穩定度與實際場域應用價值。
