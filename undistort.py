"""
Image Undistortion Tool (Jupyter / script mode)

Use camera intrinsic parameters from param.json to undistort images.
Supports fisheye camera model.

This version is adapted for running directly (no CLI).
"""
#%%
import glob
from typing import Tuple, Optional
import os
import re
import json
import cv2
import numpy as np
from typing import Tuple, Dict, Any


class Undistorter:
    """Image undistorter based on camera calibration parameters."""

    def __init__(self, calib_dir: str = "calib_results"):
        self.calib_dir = calib_dir
        self.camera_params = {}

    def load_camera_params(self, camera_idx: int) -> Tuple[np.ndarray, np.ndarray, Tuple[int, int]]:
        intrinsics_path = os.path.join(self.calib_dir, f"cam{camera_idx}_intrinsics.json")
        if not os.path.exists(intrinsics_path):
            raise FileNotFoundError(f"No calibration file found: {intrinsics_path}")

        with open(intrinsics_path, "r") as f:
            intrinsics_data = json.load(f)

        K = np.array(intrinsics_data["K"], dtype=np.float64)
        D = np.array(intrinsics_data["D"], dtype=np.float64)
        img_size = tuple(intrinsics_data["img_size"])

        if K.shape != (3, 3):
            raise ValueError(f"Invalid K matrix shape: {K.shape}")

        if D.shape != (4, 1):
            if D.size == 4:
                D = D.reshape(4, 1)
            else:
                raise ValueError(f"Invalid D matrix shape: {D.shape}")

        self.camera_params[camera_idx] = (K, D, img_size)
        return K, D, img_size

    def _camera_name_to_index(self, camera_name: str) -> int:
        """
        Support:
        - 'cam0' -> 0
        - 'cam1' -> 1
        - '0'    -> 0
        - '1'    -> 1
        """
        if isinstance(camera_name, int):
            return int(camera_name)

        s = str(camera_name).strip().lower()

        if s.isdigit():
            return int(s)

        m = re.match(r"cam(\d+)$", s)
        if m:
            return int(m.group(1))

        raise ValueError(f"Cannot parse camera index from camera_name='{camera_name}'")

    def _normalize_camera_params(
        self,
        param_data: Dict[str, Any],
        camera_name: str,
        image_size_from_image: Tuple[int, int] = None
    ) -> Tuple[np.ndarray, np.ndarray, Tuple[int, int]]:
        """
        Normalize different JSON schemas into:
        K: (3,3)
        D: (4,1)
        img_size: (w,h)
        """
        cam_idx = self._camera_name_to_index(camera_name)

        K = None
        D = None
        img_size = None

        # ============================================================
        # Case A: New multi-camera schema
        # {
        #   "num_cameras": 2,
        #   "K": [K0, K1],
        #   "D": [D0, D1],
        #   "img_sizes": [[w,h], [w,h]]
        # }
        # ============================================================
        if "K" in param_data and isinstance(param_data["K"], list):
            print("Yes")
            if len(param_data["K"]) > 0 and isinstance(param_data["K"][0], list):
                if cam_idx >= len(param_data["K"]):
                    raise ValueError(f"Camera index {cam_idx} out of range for K")

                K = np.array(param_data["K"][cam_idx], dtype=np.float64)

                if "D" not in param_data:
                    raise ValueError("Cannot find D in multi-camera schema")
                if cam_idx >= len(param_data["D"]):
                    raise ValueError(f"Camera index {cam_idx} out of range for D")

                D = np.array(param_data["D"][cam_idx], dtype=np.float64)

                if "img_sizes" in param_data:
                    if cam_idx >= len(param_data["img_sizes"]):
                        raise ValueError(f"Camera index {cam_idx} out of range for img_sizes")
                    img_size = tuple(param_data["img_sizes"][cam_idx])

        # ============================================================
        # Case B: Direct per-camera schema
        # {
        #   "cam0": { "K": ..., "D": ... }
        # }
        # or
        # {
        #   "cam0": { "intrinsics": [...], "distortion_coeffs": [...] }
        # }
        # ============================================================
        if K is None and camera_name in param_data:
            cam_params = param_data[camera_name]

            if "K" in cam_params:
                K = np.array(cam_params["K"], dtype=np.float64)
            elif "intrinsics" in cam_params:
                fx, fy, cx, cy = cam_params["intrinsics"]
                K = np.array([
                    [fx, 0, cx],
                    [0, fy, cy],
                    [0, 0, 1]
                ], dtype=np.float64)

            if "D" in cam_params:
                D = np.array(cam_params["D"], dtype=np.float64)
            elif "distortion_coeffs" in cam_params:
                D = np.array(cam_params["distortion_coeffs"], dtype=np.float64)

            if "img_size" in cam_params:
                img_size = tuple(cam_params["img_size"])
            elif "resolution" in cam_params:
                img_size = tuple(cam_params["resolution"])

        # ============================================================
        # Case C: intrinsics wrapper
        # {
        #   "intrinsics": {
        #       "cam0": {...}
        #   }
        # }
        # ============================================================
        if K is None and "intrinsics" in param_data and camera_name in param_data["intrinsics"]:
            cam_params = param_data["intrinsics"][camera_name]

            if "K" in cam_params:
                K = np.array(cam_params["K"], dtype=np.float64)
            elif "intrinsics" in cam_params:
                fx, fy, cx, cy = cam_params["intrinsics"]
                K = np.array([
                    [fx, 0, cx],
                    [0, fy, cy],
                    [0, 0, 1]
                ], dtype=np.float64)

            if "D" in cam_params:
                D = np.array(cam_params["D"], dtype=np.float64)
            elif "distortion_coeffs" in cam_params:
                D = np.array(cam_params["distortion_coeffs"], dtype=np.float64)

            if "img_size" in cam_params:
                img_size = tuple(cam_params["img_size"])
            elif "resolution" in cam_params:
                img_size = tuple(cam_params["resolution"])

        # ============================================================
        # Case D: cameras list
        # {
        #   "cameras": [
        #       {"name": "cam0", ...},
        #       {"name": "cam1", ...}
        #   ]
        # }
        # ============================================================
        if K is None and "cameras" in param_data:
            cam_params = None
            for cam in param_data["cameras"]:
                if cam.get("name") == camera_name or cam.get("serial") == camera_name:
                    cam_params = cam
                    break

            if cam_params is None:
                raise ValueError(f"Camera '{camera_name}' not found in 'cameras'")

            if "K" in cam_params:
                K = np.array(cam_params["K"], dtype=np.float64)
            elif "intrinsics" in cam_params:
                fx, fy, cx, cy = cam_params["intrinsics"]
                K = np.array([
                    [fx, 0, cx],
                    [0, fy, cy],
                    [0, 0, 1]
                ], dtype=np.float64)

            if "D" in cam_params:
                D = np.array(cam_params["D"], dtype=np.float64)
            elif "distortion_coeffs" in cam_params:
                D = np.array(cam_params["distortion_coeffs"], dtype=np.float64)

            if "img_size" in cam_params:
                img_size = tuple(cam_params["img_size"])
            elif "resolution" in cam_params:
                img_size = tuple(cam_params["resolution"])

        # ============================================================
        # Final checks
        # ============================================================
        if K is None:
            raise ValueError(f"Cannot find K for camera '{camera_name}'")
        if D is None:
            raise ValueError(f"Cannot find D for camera '{camera_name}'")

        K = np.array(K, dtype=np.float64)
        D = np.array(D, dtype=np.float64)

        if K.shape != (3, 3):
            raise ValueError(f"Invalid K shape: {K.shape}")

        if D.shape != (4, 1):
            if D.size == 4:
                D = D.reshape(4, 1)
            else:
                raise ValueError(f"Invalid D shape: {D.shape}")

        if img_size is None:
            if image_size_from_image is None:
                raise ValueError("Cannot find image size in JSON and no fallback image size provided")
            img_size = tuple(image_size_from_image)

        return K, D, img_size

    def undistort_with_param_json(
        self,
        image_path: str,
        param_json_path: str,
        output_path: str,
        camera_name: str = "cam0",
        balance: float = 0.0
    ) -> Tuple[bool, np.ndarray]:
        """
        Returns:
            bool: success
            new_K: the new intrinsic matrix for undistorted image
        """
        try:
            image = cv2.imread(image_path)
            if image is None:
                print(f"Error: Cannot read image {image_path}")
                return False, None

            with open(param_json_path, "r") as f:
                param_data = json.load(f)

            image_size = (image.shape[1], image.shape[0])  # (w, h)

            K, D, calib_img_size = self._normalize_camera_params(
                param_data,
                camera_name=camera_name,
                image_size_from_image=image_size
            )
            print("image_size =", image_size)
            print("calib_img_size =", calib_img_size)
            print("camera_name =", camera_name)
            print("K=\n", K)
            print("D=\n", D)
            # 這裡很重要：如果 calibration size 跟當前 image size 不同，要縮放 K
            if tuple(calib_img_size) != tuple(image_size):
                sx = image_size[0] / calib_img_size[0]
                sy = image_size[1] / calib_img_size[1]

                K = K.copy()
                K[0, 0] *= sx
                K[1, 1] *= sy
                K[0, 2] *= sx
                K[1, 2] *= sy

            new_K = cv2.fisheye.estimateNewCameraMatrixForUndistortRectify(
                K, D, image_size, np.eye(3), balance=balance
            )
            ## new_K -> k
            map1, map2 = cv2.fisheye.initUndistortRectifyMap(
                K, D, np.eye(3), new_K, image_size, cv2.CV_16SC2
            )
            undistorted = cv2.remap(image, map1, map2, cv2.INTER_LINEAR)

            out_dir = os.path.dirname(output_path)
            if out_dir:
                os.makedirs(out_dir, exist_ok=True)

            cv2.imwrite(output_path, undistorted)

            return True, new_K

        except Exception as e:
            print("Error:", e)
            return False, None
# ==========================
# 你要改的參數區
# ==========================
# input_dir = "/home/max/Desktop/0edcc440_b2f3_414e_9fec_f4fcbba5ab42"
# input_dir = "/home/max/andrew/forKd"
# input_dir = "/home/max/andrew/head_to_hand"
# input_dir = "/home/max/andrew/test_image"
input_dir ="/home/max/Desktop/ego08_desk/frames_FR"

# output_dir = "/home/max/andrew/forkd_undistorted"
# output_dir = "/home/max/andrew/head_to_hand_undistorted"
# output_dir = "/home/max/andrew/test_image_undistorted_check"
output_dir = "/home/max/Desktop/ego08_desk/frames_FR_undistorted"

#param_json_path = "/home/max/Desktop/0edcc440_b2f3_414e_9fec_f4fcbba5ab42/param.json"
param_json_path = "/home/max/Desktop/ego08_desk/multi_camera_calibration.json"


camera_name='cam1' ## Depends on your param.json structure. Could be 'r', 'l', 'cam0', 'cam1', '0', '1', etc.
# 只處理 png/jpg
file_patterns = ["*.png", "*.jpg", "*.jpeg"]
# ==========================


# undistorter = Undistorter()
und = Undistorter()
# 建立輸出資料夾
os.makedirs(output_dir, exist_ok=True)

# 批次處理
all_files = []
for pat in file_patterns:
    print(os.path.join(input_dir, pat))
    all_files.extend(glob.glob(os.path.join(input_dir, pat)))

print(f"Found {len(all_files)} images.")

for f in sorted(all_files):
    fname = os.path.basename(f)
    out_path = os.path.join(output_dir, fname)

    ok, K_left = und.undistort_with_param_json(
        image_path=f,
        param_json_path=param_json_path,
        output_path=out_path,
        camera_name=camera_name
    )   
    # print(K_left)
    if ok:
        print(f"✓ Saved: {out_path}")
    else:
        print(f"✗ Failed: {f}")

print("Done.")