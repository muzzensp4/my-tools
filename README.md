# my-tools

把工具打包成 Docker image，自動推到 Docker Hub 和 ghcr.io，在別台機器上 `docker pull` 就能用。

## 怎麼運作

```
images/<名稱>/Dockerfile  --push 到 main-->  GitHub Actions 自動 build
                                              ├─> muzzen/<名稱>:latest
                                              └─> ghcr.io/muzzensp4/<名稱>:latest
```

- 每個 `images/` 底下有 `Dockerfile` 的資料夾，就是一個 image
- push 到 `main` 時，只會重新 build 有改動的資料夾
- 每個 image 會有兩個 tag：`latest` 和 build 當天的日期（例如 `20261205`）
- 也可以在 GitHub 的 Actions 頁面手動執行 **Build and push images**

## 一次性設定（Docker Hub）

在 repo 的 Settings → Secrets and variables → Actions 新增兩個 secret：

| 名稱 | 內容 |
|---|---|
| `DOCKERHUB_USERNAME` | Docker Hub 帳號名稱 |
| `DOCKERHUB_TOKEN` | Docker Hub 的 Access Token（Read & Write） |

沒設定的話，只會推到 ghcr.io，不會失敗。

## 使用

```bash
docker pull muzzen/hello:latest
docker run --rm muzzen/hello:latest
```

或從 ghcr.io：

```bash
docker pull ghcr.io/muzzensp4/hello:latest
```

## 互動式 MuJoCo demo

`live/` 底下是可以直接打開 MuJoCo 視窗、即時看機器人動作的腳本，在 Linux 或 Windows 的 WSL Ubuntu 用 `uv run <網址>` 一行執行。設定和清單見 [live/README.md](live/README.md)。

## 目前的 image

| 名稱 | 用途 |
|---|---|
| `hello` | 測試整條流程有沒有通 |
| `lerobot-sim-demo` | LeRobot 預訓練機器人策略在模擬環境的 demo（ALOHA 雙臂 ACT、Push-T Diffusion Policy），輸出影片與 `index.html`；有 NVIDIA GPU 會自動使用。見 [images/lerobot-sim-demo/README.md](images/lerobot-sim-demo/README.md) |
