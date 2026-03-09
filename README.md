# Before Everything

* The undistort(First half part is the same with Binocular) is same as Binocular.
* Depending on your GPU, for instance, I used an RTX 4070 (8GB) and it is not enough for the full size image.
  The solution I use is convert it to 720P.

```
ffmpeg -i input.mp4 -vf scale=1280:720 output.mp4
```

Where

* -i input.mp4 is original video
* scale=1280:720 resize to 720p
* output.mp4 is the output

# Image Undistortion Tool

This tool undistorts images using camera calibration parameters stored in a JSON file.

It supports **fisheye camera models** and multiple JSON schema formats.

The script reads camera intrinsics (`K`) and distortion coefficients (`D`), applies fisheye undistortion, and saves the corrected images.

**For binocular input, run it twice: once for the left images and once for the right images.**

---

# Overview

The tool performs the following steps:

1. Load camera calibration **parameters** from a JSON file
2. Parse different JSON schema formats
3. Automatically scale the intrinsic matrix if the input image size differs from the calibration size
4. Compute a new intrinsic matrix for the undistorted image
5. Apply fisheye undistortion
6. Save the undistorted image

---

# Requirements

Python packages required:

<pre class="overflow-visible! px-0!" data-start="826" data-end="869"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute inset-x-4 top-12 bottom-4"><div class="pointer-events-none sticky z-40 shrink-0 z-1!"><div class="sticky bg-token-border-light"></div></div></div><div class=""><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span>pip install opencv-python numpy</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

---

# File Structure

Example directory structure:

<pre class="overflow-visible! px-0!" data-start="924" data-end="1106"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute end-1.5 top-1 z-2 md:end-2 md:top-1"></div><div class="pt-3"><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span>project/</span><br/><span>│</span><br/><span>├─ undistort.py</span><br/><span>├─ calib_results/</span><br/><span>│</span><br/><span>├─ multi_camera_calibration.json</span><br/><span>│</span><br/><span>├─ frames_FR/</span><br/><span>│   ├─ frame_0001.png</span><br/><span>│   ├─ frame_0002.png</span><br/><span>│</span><br/><span>└─ frames_FR_undistorted/</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

---

# Calibration JSON Format

The script supports multiple JSON schemas.

## 1. Multi-camera schema

<pre class="overflow-visible! px-0!" data-start="1211" data-end="1418"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute end-1.5 top-1 z-2 md:end-2 md:top-1"></div><div class="pt-3"><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span>{</span><br/><span>  "num_cameras": 2,</span><br/><span>  "K": [</span><br/><span>    [[fx,0,cx],[0,fy,cy],[0,0,1]],</span><br/><span>    [[fx,0,cx],[0,fy,cy],[0,0,1]]</span><br/><span>  ],</span><br/><span>  "D": [</span><br/><span>    [k1,k2,k3,k4],</span><br/><span>    [k1,k2,k3,k4]</span><br/><span>  ],</span><br/><span>  "img_sizes": [</span><br/><span>    [w,h],</span><br/><span>    [w,h]</span><br/><span>  ]</span><br/><span>}</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

---

## 2. Per-camera schema

<pre class="overflow-visible! px-0!" data-start="1450" data-end="1553"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute end-1.5 top-1 z-2 md:end-2 md:top-1"></div><div class="pt-3"><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span>{</span><br/><span>  "cam0": {</span><br/><span>    "K": [[...],[...],[...]],</span><br/><span>    "D": [k1,k2,k3,k4],</span><br/><span>    "img_size": [w,h]</span><br/><span>  }</span><br/><span>}</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

---

## 3. Intrinsics schema

<pre class="overflow-visible! px-0!" data-start="1585" data-end="1709"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute end-1.5 top-1 z-2 md:end-2 md:top-1"></div><div class="pt-3"><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span>{</span><br/><span>  "cam0": {</span><br/><span>    "intrinsics": [fx,fy,cx,cy],</span><br/><span>    "distortion_coeffs": [k1,k2,k3,k4],</span><br/><span>    "resolution": [w,h]</span><br/><span>  }</span><br/><span>}</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

---

## 4. Camera list schema

<pre class="overflow-visible! px-0!" data-start="1742" data-end="1890"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute end-1.5 top-1 z-2 md:end-2 md:top-1"></div><div class="pt-3"><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span>{</span><br/><span>  "cameras": [</span><br/><span>    {</span><br/><span>      "name": "cam0",</span><br/><span>      "K": [[...],[...],[...]],</span><br/><span>      "D": [k1,k2,k3,k4],</span><br/><span>      "resolution": [w,h]</span><br/><span>    }</span><br/><span>  ]</span><br/><span>}</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

---

# Parameters to Modify(YOUR PATH!!)

Inside the script, modify the following variables:

<pre class="overflow-visible! px-0!" data-start="1973" data-end="2130"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute inset-x-4 top-12 bottom-4"><div class="pointer-events-none sticky z-40 shrink-0 z-1!"><div class="sticky bg-token-border-light"></div></div></div><div class=""><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span class="ͼe">input_dir</span><span></span><span class="ͼ8">=</span><span></span><span class="ͼc">"/path/to/input_images"</span><br/><br/><span class="ͼe">output_dir</span><span></span><span class="ͼ8">=</span><span></span><span class="ͼc">"/path/to/output_images"</span><br/><br/><span class="ͼe">param_json_path</span><span></span><span class="ͼ8">=</span><span></span><span class="ͼc">"/path/to/calibration.json"</span><br/><br/><span class="ͼe">camera_name</span><span></span><span class="ͼ8">=</span><span></span><span class="ͼc">"cam1"</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

---

# Supported Image Formats

The script processes the following image types:

<pre class="overflow-visible! px-0!" data-start="2213" data-end="2239"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute end-1.5 top-1 z-2 md:end-2 md:top-1"></div><div class="pt-3"><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span>*.png</span><br/><span>*.jpg</span><br/><span>*.jpeg</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

---

# How It Works

For each image:

1. Load the image
2. Read calibration parameters
3. Adjust intrinsic matrix if image resolution differs
4. Compute optimal new intrinsic matrixcccccccfsu
5. Generate undistortion map
6. Apply undistortion
7. Save result

---

# Important Note

If the  **input image resolution differs from the calibration resolution** , the intrinsic matrix will be automatically rescaled:

<pre class="overflow-visible! px-0!" data-start="2642" data-end="2705"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute end-1.5 top-1 z-2 md:end-2 md:top-1"></div><div class="pt-3"><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span>fx *= scale_x</span><br/><span>fy *= scale_y</span><br/><span>cx *= scale_x</span><br/><span>cy *= scale_y</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

This ensures the calibration remains valid for resized images.

---

# Output

The script saves undistorted images to the specified output directory:

<pre class="overflow-visible! px-0!" data-start="2858" data-end="2917"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute end-1.5 top-1 z-2 md:end-2 md:top-1"></div><div class="pt-3"><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span>output_dir/</span><br/><span> ├── frame_0001.png</span><br/><span> ├── frame_0002.png</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

---

# Example Console Output

<pre class="overflow-visible! px-0!" data-start="2950" data-end="3149"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute end-1.5 top-1 z-2 md:end-2 md:top-1"></div><div class="pt-3"><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span>Found 120 images.</span><br/><br/><span>image_size = (1920,1080)</span><br/><span>calib_img_size = (1920,1080)</span><br/><span>camera_name = cam1</span><br/><br/><span>✓ Saved: frames_FR_undistorted/frame_0001.png</span><br/><span>✓ Saved: frames_FR_undistorted/frame_0002.png</span><br/><br/><span>Done.</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

---

# Notes

* This tool is designed for **fisheye cameras** using `cv2.fisheye`.
* The distortion model expects  **4 coefficients** .
* The new intrinsic matrix returned after undistortion may differ from the original.

# =====NEXT=====

# Depth Pipeline After Undistortion

This project generates **metric monocular depth maps** from **undistorted images** using  **Depth Anything v3 (DA3METRIC-LARGE)** .

The pipeline assumes that image  **undistortion has already been completed** .

After that, the system runs depth inference frame-by-frame, converts the model output into **metric depth (meters)** using camera intrinsics, and exports visualization results.

The final outputs include:

* Metric depth arrays (`.npy`)
* Colorized depth maps (`.png`)
* A rendered **depth video**

---

# Pipeline Overview

The full processing pipeline is:

1. **Image Undistortion**

   Images must first be corrected using camera calibration parameters.
2. **Depth Inference (DA3)**

   Each undistorted frame is processed using  **Depth Anything v3** .
3. **Metric Depth Conversion**

   Model outputs are scaled using the camera focal length.
4. **Depth Visualization**

   Depth maps are converted into Turbo colormap images.
5. **Video Rendering**

   All depth images are merged into a depth video.

---

# System Architecture

<pre class="overflow-visible! px-0!" data-start="1177" data-end="1454"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute end-1.5 top-1 z-2 md:end-2 md:top-1"></div><div class="pt-3"><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span>Raw Images</span><br/><span>     │</span><br/><span>     ▼</span><br/><span>Image Undistortion</span><br/><span>     │</span><br/><span>     ▼</span><br/><span>Undistorted Frames</span><br/><span>     │</span><br/><span>     ▼</span><br/><span>DA3 Depth Inference</span><br/><span>     │</span><br/><span>     ▼</span><br/><span>Raw Depth Prediction</span><br/><span>     │</span><br/><span>     ▼</span><br/><span>Metric Depth Conversion</span><br/><span>     │</span><br/><span>     ▼</span><br/><span>Depth Maps (.npy)</span><br/><span>Color Depth (.png)</span><br/><span>     │</span><br/><span>     ▼</span><br/><span>Depth Video (ffmpeg)</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

---

# Requirements

### Hardware

Recommended:

* NVIDIA GPU (CUDA enabled)
* ≥ 12GB VRAM recommended

### Software

Required components:

* Python 3.9+
* CUDA
* OpenCV
* NumPy
* ffmpeg
* Depth Anything v3

Install the main dependency:

<pre class="overflow-visible! px-0!" data-start="1694" data-end="1716"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute end-1.5 top-1 z-2 md:end-2 md:top-1"></div><div class="pt-3"><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span>depth-anything</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

and ensure the DA3 CLI tool is available:

<pre class="overflow-visible! px-0!" data-start="1761" data-end="1772"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute end-1.5 top-1 z-2 md:end-2 md:top-1"></div><div class="pt-3"><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span>da3</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

---

# Model

This project uses:

**Depth Anything v3 – DA3METRIC-LARGE**

Repository:

[https://github.com/DepthAnything/Depth-Anything-V3]()

The model predicts  **relative depth** , which must be converted to **metric depth** using the camera focal length.

# Installation

## 1 Clone Depth Anything v3

First clone the Depth Anything v3 repository.

<pre class="overflow-visible! px-0!" data-start="265" data-end="362"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute inset-x-4 top-12 bottom-4"><div class="pointer-events-none sticky z-40 shrink-0 z-1!"><div class="sticky bg-token-border-light"></div></div></div><div class=""><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span class="ͼd">git</span><span> clone https://github.com/DepthAnything/Depth-Anything-V3.git</span><br/><span class="ͼd">cd</span><span> Depth-Anything-V3</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

---

## 2 Create Python Environment

Recommended to use a clean environment.

<pre class="overflow-visible! px-0!" data-start="442" data-end="504"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute inset-x-4 top-12 bottom-4"><div class="pointer-events-none sticky z-40 shrink-0 z-1!"><div class="sticky bg-token-border-light"></div></div></div><div class=""><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span>conda create </span><span class="ͼf">-n</span><span> da3 </span><span class="ͼe">python</span><span class="ͼ8">=</span><span class="ͼb">3</span><span>.10</span><br/><span>conda activate da3</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

---

## 3 Install Dependencies

<pre class="overflow-visible! px-0!" data-start="538" data-end="581"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute inset-x-4 top-12 bottom-4"><div class="pointer-events-none sticky z-40 shrink-0 z-1!"><div class="sticky bg-token-border-light"></div></div></div><div class=""><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span>pip install </span><span class="ͼf">-r</span><span> requirements.txt</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

---

# Running the Depth Pipeline

## 1 Start the DA3 Backend

Start the backend service before running the inference pipeline.(In a independent terminal and do not close it)

<pre class="overflow-visible! px-0!" data-start="2158" data-end="2271"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute end-1.5 top-1 z-2 md:end-2 md:top-1"></div><div class="pt-3"><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span>da3 backend \</span><br/><span>--model-dir depth-anything/DA3METRIC-LARGE \</span><br/><span>--device cuda \</span><br/><span>--host 127.0.0.1 \</span><br/><span>--port 8008</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

This allows the pipeline to reuse the loaded model and significantly reduces runtime. Check failure on local web.

If OOM and you try to rerun the main code, remeber to restart the backend again to release the GPU.

## 2 Run.py

Main code!!!

```
python run.py
```

If you see it stuck there, check whether DA3 has completed in the local web UI

---

# Input Data

The input folder must contain  **undistorted images** .

Example:

<pre class="overflow-visible! px-0!" data-start="2444" data-end="2526"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute end-1.5 top-1 z-2 md:end-2 md:top-1"></div><div class="pt-3"><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span>frames_FL_720/</span><br/><span>    frame_00001.jpg</span><br/><span>    frame_00002.jpg</span><br/><span>    frame_00003.jpg</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

Important:

* Images must already be **undistorted**
* Intrinsics must correspond to the **undistorted camera**

---

# Depth Processing

Each frame is processed individually.

The pipeline performs:

1. Copy the frame to a temporary processing folder
2. Run DA3 inference
3. Load the exported depth map
4. Convert to metric depth
5. Save results

Outputs are generated for every frame.

---

# Metric Depth Conversion

Depth Anything produces normalized depth values.

To convert them to  **metric units (meters)** , a scale factor is applied using the camera focal length.

<pre class="overflow-visible! px-0!" data-start="3102" data-end="3186"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute end-1.5 top-1 z-2 md:end-2 md:top-1"></div><div class="pt-3"><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span>FOCAL = (fx + fy) / 2</span><br/><span>SCALE = FOCAL / 300</span><br/><span>metric_depth = model_depth * SCALE</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

Example camera parameters:

<pre class="overflow-visible! px-0!" data-start="3216" data-end="3247"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute end-1.5 top-1 z-2 md:end-2 md:top-1"></div><div class="pt-3"><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span>fx = 889.33</span><br/><span>fy = 886.03</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

Correct focal length is essential for accurate metric depth estimation. (You have to change K(fx,fy) here with your camera paramaters.)

---

# Output Files

For each processed frame, the pipeline generates:

### Metric Depth

<pre class="overflow-visible! px-0!" data-start="3412" data-end="3443"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute end-1.5 top-1 z-2 md:end-2 md:top-1"></div><div class="pt-3"><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span>frame_00001_depth_m.npy</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

A NumPy array containing depth values in  **meters** .

---

### Depth Visualization

<pre class="overflow-visible! px-0!" data-start="3529" data-end="3566"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute end-1.5 top-1 z-2 md:end-2 md:top-1"></div><div class="pt-3"><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span>frame_00001_depth_m_turbo.png</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

A colorized depth map using the  **Turbo colormap** .

This visualization helps quickly inspect depth quality.

---

# Generating a Depth Video

After all frames are processed, depth visualizations can be combined into a video.

Navigate to the depth output directory:

<pre class="overflow-visible! px-0!" data-start="3836" data-end="3856"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute end-1.5 top-1 z-2 md:end-2 md:top-1"></div><div class="pt-3"><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span>cd depth_out</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

Run:

<pre class="overflow-visible! px-0!" data-start="3864" data-end="4013"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute end-1.5 top-1 z-2 md:end-2 md:top-1"></div><div class="pt-3"><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span>ffmpeg -hide_banner -y \</span><br/><span>-framerate 29.97 \</span><br/><span>-pattern_type glob \</span><br/><span>-i "*_depth_m_turbo.png" \</span><br/><span>-c:v libx264 \</span><br/><span>-pix_fmt yuv420p \</span><br/><span>depth_video.mp4</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

The resulting file:

<pre class="overflow-visible! px-0!" data-start="4036" data-end="4059"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute end-1.5 top-1 z-2 md:end-2 md:top-1"></div><div class="pt-3"><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span>depth_video.mp4</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

shows the depth evolution across frames.

---

# Folder Structure Example

<pre class="overflow-visible! px-0!" data-start="4136" data-end="4350"><div class="relative w-full my-4"><div class=""><div class="relative"><div class="h-full min-h-0 min-w-0"><div class="h-full min-h-0 min-w-0"><div class="border border-token-border-light border-radius-3xl corner-superellipse/1.1 rounded-3xl"><div class="h-full w-full border-radius-3xl bg-token-bg-elevated-secondary corner-superellipse/1.1 overflow-clip rounded-3xl lxnfua_clipPathFallback"><div class="pointer-events-none absolute end-1.5 top-1 z-2 md:end-2 md:top-1"></div><div class="pt-3"><div class="relative z-0 flex max-w-full"><div id="code-block-viewer" dir="ltr" class="q9tKkq_viewer cm-editor z-10 light:cm-light dark:cm-light flex h-full w-full flex-col items-stretch ͼ5 ͼj"><div class="cm-scroller"><div class="cm-content q9tKkq_readonly"><span>project_root</span><br/><span>│</span><br/><span>├─ frames_FL_720</span><br/><span>│    frame_00001.jpg</span><br/><span>│    frame_00002.jpg</span><br/><span>│</span><br/><span>├─ depth_out</span><br/><span>│    frame_00001_depth_m.npy</span><br/><span>│    frame_00001_depth_m_turbo.png</span><br/><span>│</span><br/><span>├─ tmp_one</span><br/><span>│</span><br/><span>├─ da3_single_run</span><br/><span>│</span><br/><span>└─ depth_video.mp4</span></div></div></div></div></div></div></div></div></div><div class=""><div class=""></div></div></div></div></div></pre>

---

# Performance Notes

Using the backend server significantly improves performance because:

* The model is loaded **only once**
* GPU memory initialization happens once
* Frame processing becomes much faster

Without backend mode, the model would reload for every frame.

---

# Important Notes

1. Images must be **undistorted before running this pipeline**
2. Camera intrinsics must match the undistorted images
3. Metric depth accuracy depends heavily on:

* focal length accuracy
* correct undistortion
* input resolution

4. The script processes **one frame at a time** to avoid GPU memory overflow.

---

# Possible Improvements

Future improvements may include:

* batch inference support
* stereo depth fusion
* depth filtering
* temporal smoothing
* real-time streaming support
