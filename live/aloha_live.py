# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["lerobot[aloha]==0.7.0"]
# ///
"""Watch the pretrained ALOHA ACT policy hand a cube between two arms, live in the MuJoCo viewer.

Run (Linux / WSL Ubuntu):
    uv run https://raw.githubusercontent.com/muzzensp4/my-tools/main/live/aloha_live.py

Options:
    --episodes N    how many episodes to play back to back (default 3)
    --speed X       playback speed, 1.0 = real time (default 1.0)
    --no-camera     hide the inset that shows the AI's top camera
    --headless      no window; only check that everything loads and runs (for testing)

The viewer shows the AI's own camera (bottom left) and the step, score and planning status (top left).

Mouse in the viewer: left-drag rotates, right-drag pans, scroll zooms, double-click selects a body.
Tab / Shift+Tab show the left / right control panels.
"""

import argparse
import os
import sys
import time

# Offscreen rendering for the policy's camera images. EGL works under WSLg and Linux desktops;
# set MUJOCO_GL=osmesa yourself if EGL is unavailable.
os.environ.setdefault("MUJOCO_GL", "egl")
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--episodes", type=int, default=3)
ap.add_argument("--speed", type=float, default=1.0)
ap.add_argument("--headless", action="store_true")
ap.add_argument("--no-camera", dest="camera", action="store_false", help="hide the AI camera inset")
args = ap.parse_args()

import torch  # noqa: E402
import lerobot.scripts.lerobot_eval as lr_eval  # noqa: E402

DT = 0.02  # ALOHA control period (50 Hz)
state = {"viewer": None, "last": 0.0, "steps": 0}


REWARD_TEXT = {
    0: "0  not touching the cube yet",
    1: "1  right gripper touches the cube",
    2: "2  right gripper lifted the cube",
    3: "3  left gripper touches it (handoff)",
    4: "4  left gripper holds it in the air: SUCCESS",
}
CHUNK = 100  # ACT predicts 100 actions (2 s) at a time, then looks again


def dm_env_of(vec_env):
    """dm_control environment of the first sub-env inside LeRobot's vector env."""
    subs = getattr(vec_env, "envs", None) or getattr(vec_env, "_envs")  # gymnasium vs. LeRobot 0.7 LocalVectorEnv
    return subs[0].unwrapped._env


def physics_of(vec_env):
    return dm_env_of(vec_env).physics


def overlay(viewer, dm_env):
    """Bottom-left: the policy's top camera. Top-left: step, score and planning status."""
    import mujoco

    physics = dm_env.physics
    step = int(round(physics.data.time / DT))
    reward = int(dm_env.task.get_reward(physics))
    if step == 0:
        state["best"] = 0
    state["best"] = max(state.get("best", 0), reward)

    texts = [
        (
            mujoco.mjtFontScale.mjFONTSCALE_150,
            mujoco.mjtGridPos.mjGRID_TOPLEFT,
            "Episode\nStep\nScore now\nBest so far\nACT",
            f"{state['episode']} / {args.episodes}\n{step} / 400  ({step * DT:.1f} s)\n"
            f"{REWARD_TEXT[reward]}\n{state['best']}\n"
            + ("planning the next 2 s of motion..." if step % CHUNK < 10 else
               f"executing plan, next look in {CHUNK - step % CHUNK} steps"),
        )
    ]
    images = []
    if args.camera:
        vp = viewer.viewport
        if vp is not None and vp.width > 200:
            # Bottom-left corner: mostly empty floor there, away from the right arm and the handoff.
            w = max(160, min(360, vp.width // 4)) // 4 * 4
            h = w * 3 // 4
            frame = physics.render(height=h, width=w, camera_id="top")
            rect = mujoco.MjrRect(10, 45, w, h)  # (left, bottom, width, height) in pixels
            images.append((rect, frame))
            texts.append(
                (mujoco.mjtFontScale.mjFONTSCALE_150, mujoco.mjtGridPos.mjGRID_BOTTOMLEFT, "AI camera (top)", "")
            )
    viewer.set_texts(texts)
    if images:
        viewer.set_images(images)


def live_callback(vec_env):
    dm_env = dm_env_of(vec_env)
    physics = dm_env.physics
    state["steps"] += 1
    if physics.data.time == 0:
        state["episode"] = state.get("episode", 0) + 1
    if args.headless:
        if state["steps"] == 1:
            print(f"[headless] model: {physics.model.ptr.nbody} bodies, {physics.model.ptr.nu} actuators")
        return
    if state["viewer"] is None:
        import mujoco.viewer

        model = physics.model.ptr
        state["viewer"] = mujoco.viewer.launch_passive(
            model, physics.data.ptr, show_left_ui=False, show_right_ui=False
        )
        with state["viewer"].lock():
            cam = state["viewer"].cam
            cam.lookat[:] = model.stat.center
            cam.distance = 0.8 * model.stat.extent
            cam.azimuth, cam.elevation = 90, -25
    viewer = state["viewer"]
    if not viewer.is_running():
        print("Viewer closed, stopping.")
        sys.exit(0)
    overlay(viewer, dm_env)
    viewer.sync()
    wait = DT / max(args.speed, 1e-3) - (time.perf_counter() - state["last"])
    if wait > 0:
        time.sleep(wait)
    state["last"] = time.perf_counter()


_original_rollout = lr_eval.rollout


def rollout_with_viewer(*a, render_callback=None, **kw):
    def both(env):
        if render_callback is not None:
            render_callback(env)
        live_callback(env)

    return _original_rollout(*a, render_callback=both, **kw)


lr_eval.rollout = rollout_with_viewer

device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"==> Policy device: {device}. First run downloads the model (~200 MB) and may take a minute.")
out_dir = os.path.join(os.path.expanduser("~"), "aloha-live-out")
sys.argv = [
    "lerobot-eval",
    "--policy.path=lerobot/act_aloha_sim_transfer_cube_human",
    "--env.type=aloha",
    "--env.task=AlohaTransferCube-v0",
    f"--eval.n_episodes={args.episodes}",
    "--eval.batch_size=1",
    # Keep the simulator in this process so the viewer shows the live physics state.
    "--eval.use_async_envs=false",
    f"--policy.device={device}",
    f"--output_dir={out_dir}",
]
lr_eval.main()
print(f"==> Done. Recorded videos are also in {out_dir}/videos")
if state["viewer"] is not None and state["viewer"].is_running():
    print("Close the viewer window to exit.")
    while state["viewer"].is_running():
        time.sleep(0.1)
