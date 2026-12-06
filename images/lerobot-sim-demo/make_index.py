"""Build /out/index.html: one section per task with success rate and rollout videos."""
import html
import json
import os
import sys

out, device = sys.argv[1], sys.argv[2]

TASKS = [
    ("aloha", "ALOHA 雙臂交接方塊（ACT）",
     "兩隻機械手臂：右手夾起紅色方塊，交給左手。策略是用人類遙控示範資料訓練的 ACT（Action Chunking Transformer）。"),
    ("pusht", "Push-T 推積木（Diffusion Policy）",
     "用一個圓形推桿把 T 形積木推到綠色目標位置。策略是 Diffusion Policy，用擴散模型產生動作序列。"),
]

sections = []
for key, title, desc in TASKS:
    info_path = os.path.join(out, key, "eval_info.json")
    if not os.path.exists(info_path):
        continue
    with open(info_path) as f:
        info = json.load(f)
    overall = info.get("overall", info.get("aggregated", {}))
    rate = overall.get("pc_success")
    n = overall.get("n_episodes")
    videos = []
    for root, _, files in os.walk(os.path.join(out, key, "videos")):
        videos += [os.path.relpath(os.path.join(root, f), out) for f in files if f.endswith(".mp4")]
    # The last batch can render more episodes than were counted; show only counted ones.
    videos.sort(key=lambda p: int("".join(c for c in os.path.basename(p) if c.isdigit()) or 0))
    if isinstance(n, int):
        videos = videos[:n]
    rate_txt = f"成功率 {rate:.0f}%（{n} 回合）" if isinstance(rate, (int, float)) else ""
    cards = "\n".join(
        f'<figure><video src="{html.escape(v)}" controls loop muted playsinline></video>'
        f"<figcaption>{html.escape(os.path.basename(v))}</figcaption></figure>"
        for v in videos
    )
    sections.append(
        f'<section id="{key}"><h2>{html.escape(title)}</h2><p>{html.escape(desc)}</p>'
        f'<p class="rate">{html.escape(rate_txt)}</p><div class="grid">{cards}</div></section>'
    )

page = f"""<!doctype html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>LeRobot 模擬 Demo</title>
<style>
 body {{ font-family: system-ui, sans-serif; margin: 24px; background: #111; color: #eee; }}
 h1 {{ margin-bottom: 4px; }} .sub {{ color: #aaa; margin-top: 0; }}
 section {{ margin: 32px 0; }} .rate {{ font-weight: 600; color: #7fd18b; }}
 .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 16px; }}
 figure {{ margin: 0; }} video {{ width: 100%; border-radius: 8px; background: #000; }}
 /* Push-T renders at 96x96: scale it up with crisp pixels instead of blurring. */
 #pusht video {{ image-rendering: pixelated; }}
 figcaption {{ font-size: 12px; color: #999; }}
</style></head><body>
<h1>LeRobot 模擬 Demo</h1>
<p class="sub">預訓練的機器人策略在模擬環境中的實際執行結果 · 推論裝置：{html.escape(device)}</p>
{''.join(sections) or '<p>沒有產生任何結果，請看終端機的錯誤訊息。</p>'}
</body></html>"""

with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
    f.write(page)
print(f"Wrote {os.path.join(out, 'index.html')}")
