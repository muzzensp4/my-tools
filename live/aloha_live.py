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
    --headless      no window; only check that everything loads and runs (for testing)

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
args = ap.parse_args()

import torch  # noqa: E402
import lerobot.scripts.lerobot_eval as lr_eval  # noqa: E402

DT = 0.02  # ALOHA control period (50 Hz)
state = {"viewer": None, "last": 0.0, "steps": 0}


def physics_of(vec_env):
    """dm_control Physics of the first sub-env inside LeRobot's vector env."""
    subs = getattr(vec_env, "envs", None) or getattr(vec_env, "_envs")  # gymnasium vs. LeRobot 0.7 LocalVectorEnv
    return subs[0].unwrapped._env.physics


def live_callback(vec_env):
    physics = physics_of(vec_env)
    state["steps"] += 1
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
