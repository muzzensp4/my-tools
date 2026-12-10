# 搬到另一個 Claude 帳號：設定步驟

日報、週報和 Docker demo 都在雲端跑，**跟哪一台電腦無關，只跟 Claude 帳號有關**。
搬家要重做的是「帳號上的設定」；GitHub repo、Docker Hub 和 GitHub Actions 都不用動。

## 哪些東西要搬、哪些不用

| 項目 | 在哪裡 | 要不要重設 |
|---|---|---|
| `my-tools` repo（Dockerfile、live 腳本、build 流程） | GitHub | 不用動，新帳號接上同一個 repo 就好 |
| Docker image 自動 build + 推到 Docker Hub / ghcr.io | GitHub Actions + repo 的 Secrets | 不用動（跟 Claude 帳號無關） |
| Docker Hub 帳號 `muzzen`、token | Docker Hub + GitHub Secrets | 不用動 |
| 排程任務（日報、週報） | 舊的 Claude 帳號 | **要在新帳號重建**（prompt 在 `daily_report.md`、`weekly_report.md`） |
| Gmail 連線（寄信用） | 舊的 Claude 帳號 | **要在新帳號重新連** |
| GitHub 連線 | 舊的 Claude 帳號 | **要在新帳號重新連** |
| 雲端環境的網路允許清單 | 舊的 Claude 帳號 | **要在新帳號重設**（清單在下面） |

## 步驟

### 1. 新帳號連上 GitHub

- 到 https://claude.ai/connect-github 連接 GitHub
- 最簡單：**用同一個 GitHub 帳號（muzzensp4）**連，什麼權限都不用改
- 如果新帳號要用另一個 GitHub 帳號：先在 repo 的 Settings → Collaborators 把它加成有寫入權限的協作者，再在那個帳號安裝 Claude GitHub App 並勾選 `my-tools`

### 2. 新帳號連上 Gmail

- 到 https://claude.ai/customize/connectors 連接 Gmail
- 注意：**信會從這裡連的 Gmail 寄出**。想讓收件人看到同一個寄件人，就連同一個 Gmail

### 3. 設定雲端環境的網路

在新帳號的雲端環境設定（session 標題列的環境選單 → Edit → Network access），選 Limited，保留「Allow package managers」，再加入這些網域：

```
arxiv.org
export.arxiv.org
spectrum.ieee.org
img.youtube.com
i.ytimg.com
huggingface.co
us.aws.cdn.hf.co
download.pytorch.org
research.nvidia.com
developer.nvidia.com
blogs.nvidia.com
deepmind.google
pi.website
www.pi.website
```

用途：論文和新聞來源、圖片、Demo 用的 Hugging Face 模型和 PyTorch 權重、NVIDIA / DeepMind / Physical Intelligence 的動態。
（舊帳號另外開過 Stereolabs、RealSense、Bota、ISO 試閱等網站，是單次下載用的，排程任務不需要。）

### 4. 重建兩個排程任務

到 https://claude.ai/code/routines 建立兩個任務：

| 任務 | 時間（台北） | Prompt |
|---|---|---|
| 機器人每日簡報 | 週一到週五 07:43（cron：`CRON_TZ=Asia/Taipei 43 7 * * 1-5`） | `daily_report.md` |
| 機器人每週深度報告 + Demo | 每週五 16:47（cron：`CRON_TZ=Asia/Taipei 47 16 * * 5`） | `weekly_report.md` |

- 每個任務都要：每次執行開新的 session、Connectors 只加 **Gmail**
- 週報的任務還要選 `my-tools` repo（demo 要 push 到這裡）
- 把 prompt 裡的 `{{收件人}}` 換成實際的信箱

也可以直接在新帳號的 Claude 對話裡說「照 my-tools/agent/MIGRATION.md 幫我建好排程任務」，讓它幫你建。

### 5. 測試

- 手動觸發一次日報，確認信有寄到、圖片有顯示
- 週報可以等週五，或手動觸發一次（大約 20 到 40 分鐘，會真的 build 一個 Docker image）

### 6. 舊帳號收尾

新帳號確認沒問題後，到舊帳號的 https://claude.ai/code/routines **把兩個任務停用或刪除**，不然會重複寄信。

## Docker image 那一段完全不受影響的原因

```
Claude（任何帳號）── push ──▶ GitHub repo muzzensp4/my-tools
                                   │  GitHub Actions（用 repo 的 Secrets）
                                   ▼
                     Docker Hub muzzen/<名稱>、ghcr.io/muzzensp4/<名稱>
```

Claude 只負責寫 Dockerfile 和 push。Build 和上傳是 GitHub Actions 用 repo 裡的 `DOCKERHUB_USERNAME`、`DOCKERHUB_TOKEN` 做的，所以只要 repo 和 Secrets 還在，換哪個 Claude 帳號都一樣。
（如果哪天要把 repo 搬到別的 GitHub 帳號，才需要在新 repo 重新設定這兩個 Secrets。）
