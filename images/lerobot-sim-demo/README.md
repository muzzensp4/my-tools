# lerobot-sim-demo

用 [LeRobot](https://github.com/huggingface/lerobot)（Apache-2.0）0.7.0，讓兩個預訓練的機器人策略在模擬環境中實際執行，輸出影片和一個可以直接用瀏覽器打開的 `index.html`。

| 任務 | 策略 | 內容 |
|---|---|---|
| `aloha` | [ACT](https://huggingface.co/lerobot/act_aloha_sim_transfer_cube_human) | ALOHA 雙臂：右手夾起方塊交給左手 |
| `pusht` | [Diffusion Policy](https://huggingface.co/lerobot/diffusion_pusht) | 把 T 形積木推到目標位置 |

模型權重已經包在 image 裡，執行時不需要連網。

## 需求

- Docker（Windows 用 Docker Desktop + WSL 2）
- 用 GPU 的話：NVIDIA 顯示卡、新版驅動程式。Linux 另外需要 NVIDIA Container Toolkit
- 沒有可用的 GPU 時會自動改用 CPU（比較慢）

## 執行

Windows PowerShell：

```powershell
docker run --rm --gpus all -v "${PWD}\robot-demo:/out" muzzen/lerobot-sim-demo
```

Linux / macOS：

```bash
docker run --rm --gpus all -v "$PWD/robot-demo:/out" muzzen/lerobot-sim-demo
```

跑完打開 `robot-demo/index.html` 看影片。

## 選項

- 只跑一個任務：在最後加上 `aloha` 或 `pusht`
- 回合數（預設每個任務 5 回合）：加上 `-e EPISODES=10`
- 同時模擬幾個回合（預設 2）：加上 `-e BATCH_SIZE=1`。ALOHA 每多一個同時跑的回合約多用 0.7 GB 記憶體；出現「ran out of memory」時調低，記憶體很多的電腦可以調高讓它跑快一點
- 沒有 GPU：拿掉 `--gpus all`
