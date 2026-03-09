
'''

da3 backend --model-dir depth-anything/DA3METRIC-LARGE --device cuda --host 127.0.0.1 --port 8008
cd /home/max/MaxDepth/da3_out/ca6660852d524c190f97a78e8dc62e93/depth_out

ffmpeg -hide_banner -y \
  -framerate 29.97 \
  -pattern_type glob \
  -i "*_depth_m_turbo.png" \
  -c:v libx264 \
  -pix_fmt yuv420p \
  depth_video.mp4
'''



import os
import shutil
import subprocess
from pathlib import Path
import numpy as np
import cv2
import glob
import time
# -------- Config --------
# FRAMES_DIR = Path("/home/max/MaxDepth/da3_out/ca6660852d524c190f97a78e8dc62e93/frames_53331_54412")
# WORK_DIR   = Path("/home/max/MaxDepth/da3_out/ca6660852d524c190f97a78e8dc62e93/tmp_one")
# EXPORT_DIR = Path("/home/max/MaxDepth/da3_out/ca6660852d524c190f97a78e8dc62e93/da3_single_run")
# OUT_DEPTH_DIR = Path("/home/max/MaxDepth/da3_out/ca6660852d524c190f97a78e8dc62e93/depth_out")

FRAMES_DIR = Path("/home/max/Desktop/ego08_desk/frames_FL_720/")
WORK_DIR   = Path("/home/max/MaxDepth/da3_out/ca6660852d524c190f97a78e8dc62e93/tmp_one")
EXPORT_DIR = Path("/home/max/MaxDepth/da3_out/ca6660852d524c190f97a78e8dc62e93/da3_single_run")
OUT_DEPTH_DIR = Path("/home/max/Desktop/ego08_desk/depth_out_L")

# DA3METRIC-LARGE conversion
# FX, FY = 637.64, 637.82
FX, FY = 889.33,886.03
FOCAL = (FX + FY) / 2.0
SCALE = FOCAL / 300.0   # metric_depth = net_output * SCALE

PROCESS_RES = str(int(840))
PROCESS_RES_METHOD = "lower_bound_resize"   # more memory-friendly
USE_BACKEND = 1

# Save options
SAVE_NPY = True
SAVE_PNG = True
COLORMAP = cv2.COLORMAP_TURBO  # good detail

# ------------------------

def run_cmd(cmd: list[str]) -> None:
    print(">>", " ".join(cmd))
    subprocess.run(cmd, check=True)

def find_latest_npz(npz_root: Path) -> Path:
    npz_files = sorted(npz_root.rglob("*.npz"))
    if not npz_files:
        raise FileNotFoundError(f"No npz found under {npz_root}")
    return npz_files[-1]

def depth_to_colormap(depth_m: np.ndarray) -> np.ndarray:
    # robust normalization (5~95 percentile)
    valid = np.isfinite(depth_m) & (depth_m > 0)
    if valid.sum() < 10:
        d = np.nan_to_num(depth_m, nan=0.0)
        vmin, vmax = float(d.min()), float(d.max())
    else:
        vmin, vmax = np.percentile(depth_m[valid], [5, 95])
    if vmax <= vmin:
        vmax = vmin + 1e-6
    d_norm = np.clip((depth_m - vmin) / (vmax - vmin), 0, 1)
    d_u8 = (d_norm * 255).astype(np.uint8)
    return cv2.applyColorMap(d_u8, COLORMAP)

def wait_for_npz(npz_root: Path, timeout=300, poll=1.0) -> Path:
    start = time.time()
    while time.time() - start < timeout:
        npz_files = sorted(npz_root.rglob("*.npz"))
        if npz_files:
            return npz_files[-1]
        time.sleep(poll)
    raise FileNotFoundError(f"No npz found under {npz_root} within {timeout}s")

def main():
    OUT_DEPTH_DIR.mkdir(parents=True, exist_ok=True)
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)

    frames = sorted(glob.glob(str(FRAMES_DIR / "*.jpg")))
    print("Total frames:", len(frames))

    for idx, img_path in enumerate(frames):
        if idx<242:
            pass
        img_path = Path(img_path)
        stem = img_path.stem  # e.g. 000001

        # prepare single-image folder
        if WORK_DIR.exists():
            shutil.rmtree(WORK_DIR)
        WORK_DIR.mkdir(parents=True, exist_ok=True)
        shutil.copy2(img_path, WORK_DIR / img_path.name)

        # run da3 auto
        cmd = [
            "da3", "auto", str(WORK_DIR),
            "--export-dir", str(EXPORT_DIR / stem),
            "--export-format", "npz",
            "--process-res-method", PROCESS_RES_METHOD,
            "--process-res", str(PROCESS_RES),
            
        ]
        if USE_BACKEND:
            cmd.append("--use-backend")

        try:
            run_cmd(cmd)
        except subprocess.CalledProcessError as e:
            print(f"[{idx}] FAIL {img_path.name}: {e}")
            continue
        # time.sleep(1)
        # load npz (expect single image -> depth shape [1,H,W] or [H,W])
        npz_path = wait_for_npz(EXPORT_DIR / stem/'exports'/'npz' , timeout=300, poll=1.0)
        
        data = np.load(npz_path)
        depth = data["depth"]
        if depth.ndim == 3:
            depth = depth[0]

        # convert to meters (DA3METRIC-LARGE)
        depth_m = depth * SCALE

        # save
        if SAVE_NPY:
            np.save(OUT_DEPTH_DIR / f"{stem}_depth_m.npy", depth_m)

        if SAVE_PNG:
            color = depth_to_colormap(depth_m)
            cv2.imwrite(str(OUT_DEPTH_DIR / f"{stem}_depth_m_turbo.png"), color)

        if idx % 20 == 0:
            mn, mx = float(np.nanmin(depth_m)), float(np.nanmax(depth_m))
            print(f"[{idx}/{len(frames)}] OK {img_path.name} depth_m min/max = {mn:.3f}/{mx:.3f}")

    print("Done.")

if __name__ == "__main__":
    main()
