# 互動式 MuJoCo demo

會直接打開 MuJoCo 視窗，即時看機器人動作，可以用滑鼠旋轉、平移、縮放。
要在 Linux 執行；Windows 用內建的 WSL Ubuntu（Windows 會自動把 Ubuntu 的視窗顯示在桌面上）。

## 一次性設定（Windows）

1. 從開始選單打開 **Ubuntu**（第一次會要你設定使用者名稱和密碼）
2. 在 Ubuntu 裡安裝需要的系統套件和 uv：

```bash
sudo apt-get update && sudo apt-get install -y libegl1 libgl1 libglfw3
```

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

3. 關掉 Ubuntu 視窗再重新打開，讓 `uv` 指令生效

GPU：WSL 會直接使用 Windows 的 NVIDIA 驅動，不用在 Ubuntu 裡另外安裝驅動。

## 執行

| Demo | 指令 |
|---|---|
| ALOHA 雙臂交接方塊（ACT） | `uv run https://raw.githubusercontent.com/muzzensp4/my-tools/main/live/aloha_live.py` |

第一次執行會自動下載套件和模型（幾 GB，要等幾分鐘），之後就很快。

## 畫面上有什麼

- **左下角**：AI 自己的攝影機畫面，也就是模型實際看到的影像，每一步同步更新
- **左上角**：目前第幾回合、第幾步、任務分數和意思，以及 AI 什麼時候在規劃下一段動作

## 操作

- 左鍵拖曳：旋轉視角
- 右鍵拖曳：平移
- 滾輪：縮放
- 雙擊：選取物體
- Tab / Shift+Tab：打開左 / 右控制面板
- 關掉視窗：結束

## 常用參數

加在指令最後面，例如 `... aloha_live.py --episodes 5 --speed 0.5`

- `--episodes N`：連續跑幾回合（預設 3）
- `--speed X`：播放速度，1.0 是真實速度，0.5 是慢動作
- `--no-camera`：不顯示左下角的 AI 攝影機畫面
