# 01. Blender 4.5 LTS & 5.3 Pipeline + Android Full-Body Tracking in Warudo

## 1. Blender Versions & Export Rules (Latest v4 & v5)
As of late 2026, the active Blender releases are **Blender 4.5 LTS** (supported until July 2027) and **Blender 5.3** (with **Blender 5.2 LTS** as the v5 Long-Term Support baseline).

### Key Differences & Gotchas Between Blender 4.5 LTS and 5.3
* **Color Attributes (Vertex Colors):** In both Blender 4.5 and 5.3, vertex colors live under **Data Properties (green triangle) -> Color Attributes**.
  * *Important:* Unity and Warudo's VRM/FBX importers expect a **Face Corner -> Byte Color** (or **Float Color**) attribute named `Col` or `Color`. If you bake Ambient Occlusion in Cycles or use **Paint -> Dirty Vertex Colors**, verify that the active Color Attribute is set to **Face Corner** domain before exporting, or Unity may discard it.
* **FBX / VRM Export Settings:**
  * **Blender 4.5 LTS:** If using the VRM Add-on for Blender, use a 4.x-compatible release (e.g., VRM Add-on 2.20+). In FBX export, set **Geometry -> Smoothing** to `Face` or `Normals Only` so your sharp PS1/PS2/GameCube creased edges stay crisp.
  * **Blender 5.3:** Blender 5.x removed legacy Collada (`.dae`) and Big Endian support and defaults to compressed `.blend` files. Use **FBX** or an updated **VRM 0.x / 1.0** exporter built for Blender 5.x, and keep **Apply Modifiers** checked (except the Armature modifier).
* **Custom Split Normals (Console Edge Flow):**
  * Select your mesh in **Object Mode -> Shade Smooth**, then go to **Edit Mode**, select hard edges (vest hems, snout ridges, hat brims, boot cuffs), and press **Ctrl + E -> Mark Sharp**.
  * Add a **Weighted Normal** or **Edge Split** modifier (or enable **Auto Smooth** via Modifier in 4.5/5.3) so hardware Gouraud/vertex shading breaks cleanly along hard silhouettes.

---

## 2. Android Phone as Webcam + Full-Body Tracking in Warudo
You can use your Android phone both as a high-clarity PC webcam and as a full-body / hand / face tracking camera in **Warudo** without buying VR trackers:

### Step 1: Connect Android as a Virtual PC Webcam
1. Install **Camo Studio**, **DroidCam**, or **Iriun Webcam** on both your Android phone and Windows PC (USB cable connection is strongly recommended over Wi-Fi for low-latency lip sync and zero frame drops).
2. Set the camera resolution to **720p or 1080p at 30/60 FPS**—higher resolutions (4K) add tracking latency without improving MediaPipe accuracy.

### Step 2: Choose Your Full-Body Tracking Mode in Warudo
* **Option A: Native Warudo MediaPipe (Easiest, All-in-One):**
  1. In Warudo, open **Motion Capture -> Setup Motion Capture**.
  2. Select **MediaPipe** for **Face Tracking** and **MediaPipe Webcam** for **Pose (Full-Body) Tracking**, then enable **Webcam Hands** if you want finger/hand tracking.
  3. Step back so your Android camera sees your upper body (or full body from head to toe, ideally mounted slightly above eye level tilted slightly downward) and click **Calibrate** in the MediaPipe Tracker settings.
* **Option B: XR Animator -> Warudo via VMC Protocol (Best Full-Body + Foot/Hip Stability):**
  1. Run **XR Animator** (free webcam full-body mocap tool) and select your Android virtual webcam.
  2. Enable **VMC Protocol** sender in XR Animator (default port `39539`) and set App Mode to **Warudo**.
  3. In Warudo, set tracking to **VMC (External Application)** on `localhost` port `39539` with **Track Full Body** enabled. XR Animator sends full skeletal upper/lower body, hand, and facial blendshape data simultaneously.

### Step 3: Feeding Android MediaPipe into Your Stepped UV Mouth Blueprint
Because Android MediaPipe outputs standard ARKit-compatible blendshapes (`jawOpen`, `mouthFunnel`, `mouthPucker`, `mouthSmileLeft/Right`, `mouthFrownLeft/Right`) inside Warudo, your **UV Mouth-Swapping Blueprint works identically** whether you use an Android webcam or an iPhone!
* *Tuning Tip for Android MediaPipe:* Webcam tracking usually outputs slightly lower peak values for `mouthFunnel` and `mouthPucker` than iPhone FaceID. Lower the Blueprint trigger thresholds for State 3 ("O" / Pucker) from `0.40` down to **`0.28 - 0.32`** for snappier response on Android.
