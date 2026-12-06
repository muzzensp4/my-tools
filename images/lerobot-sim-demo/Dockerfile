# LeRobot simulation demo: pretrained robot policies running in simulation.
#   - ALOHA bimanual arms, ACT policy: hand a cube from one arm to the other
#   - Push-T, Diffusion Policy: push a T-shaped block onto a target
# Writes rollout videos plus an index.html summary to /out.
# Uses an NVIDIA GPU when available (docker run --gpus all), otherwise falls back to CPU.
FROM python:3.12-slim-bookworm

ENV DEBIAN_FRONTEND=noninteractive \
    PIP_NO_CACHE_DIR=1 \
    PYTHONUNBUFFERED=1 \
    HF_HOME=/opt/hf \
    TORCH_HOME=/opt/torch \
    HF_HUB_DISABLE_XET=1 \
    MUJOCO_GL=osmesa \
    PYOPENGL_PLATFORM=osmesa \
    SDL_VIDEODRIVER=dummy

# Offscreen OpenGL (OSMesa/EGL) for MuJoCo rendering, ffmpeg for video encoding.
RUN apt-get update \
 && apt-get install -y --no-install-recommends libosmesa6 libegl1 libgl1 libglib2.0-0 ffmpeg \
 && rm -rf /var/lib/apt/lists/*

RUN pip install "lerobot[aloha,pusht,diffusion]==0.7.0"

# Bake the pretrained weights into the image so the demo also runs offline.
RUN python -c "\
from huggingface_hub import snapshot_download; \
[snapshot_download(r) for r in ('lerobot/act_aloha_sim_transfer_cube_human', 'lerobot/diffusion_pusht')]; \
import torchvision; torchvision.models.resnet18(weights='IMAGENET1K_V1')" \
 && chmod -R a+rX /opt/hf /opt/torch

ENV HF_HUB_OFFLINE=1

COPY run_demo.sh make_index.py /opt/demo/
RUN chmod +x /opt/demo/run_demo.sh

WORKDIR /out
ENTRYPOINT ["/opt/demo/run_demo.sh"]
CMD ["all"]
