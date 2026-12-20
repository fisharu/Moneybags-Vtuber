# 02. Multi-Console Retro 3D Shader Guide (`RetroConsoleMaster.shader`)

The included **`Shaders/RetroConsoleMaster.shader`** is an all-in-one "uber-shader" built for Unity / Warudo SDK. Every console quirk below can be toggled independently or mixed-and-matched per material so you can recreate any 5th- or 6th-generation 3D console aesthetic.

---

## Console Visual Idiosyncrasies & How to Configure Them

### 1. PlayStation 1 (PS1 / PSX) — *Spyro the Dragon (1998), Crash Bandicoot, Metal Gear Solid*
* **Hardware Quirk:** The PS1 GPU (GTE) lacked floating-point vertex coordinates and a Z-buffer for perspective-correct texture division.
* **Shader Toggles to Enable:**
  * **`[x] PS1 Vertex Snapping (Jitter)` (`_PS1_JITTER`):** Quantizes vertex clip-space positions to a low-res integer grid (`_SnapResolution`, e.g., `160x120` or `240x180`), causing polygons to visibly "wobble" and snap as the character moves.
  * **`[x] PS1 Affine Texture Warping` (`_PS1_AFFINE`):** Cancels Unity's perspective divide (`uv * w` in vertex shader, `/ w` in fragment shader), causing textures on angled quads to swim and warp diagonally.
  * **`[x] Color Bit-Depth Reduction & Ordered Dithering` (`_RETRO_DITHER`):** Reduces 24-bit true color down to **15-bit RGB555 (32 levels per channel)** with a 4x4 Bayer dithering matrix, recreating the signature PS1 screen-door color banding.
  * **Texture Import:** `Filter Mode = Point (no filter)`, `64x64` or `128x128`.

### 2. Nintendo 64 (N64) — *Super Mario 64, Banjo-Kazooie, Ocarina of Time*
* **Hardware Quirk:** Tiny 4KB texture cache forced microscopic textures (`32x32` or `64x64`), masked by heavy **3-point bilinear filtering**, **Gouraud vertex shading**, and **combiner tinting**.
* **Shader Toggles to Enable:**
  * **Leave `_PS1_JITTER` and `_PS1_AFFINE` OFF** (N64 had perspective-correct texturing and sub-pixel precision).
  * **`Vertex Color Strength = 1.0 - 1.3`:** Rely heavily on baked vertex colors for soft body gradients (like Mario's overalls or Banjo's fur).
  * **`[x] N64 Soft Combiner / Edge AA` (`_N64_BLUR`):** Performs a subtle 3-tap texel-offset blend in the fragment shader to emulate the N64 RDP's 3-point texture filter even when your texture is imported cleanly.
  * **Texture Import:** `Filter Mode = Bilinear`, low-res `32x32` or `64x64` textures.

### 3. Sega Dreamcast — *Jet Set Radio (2000), Sonic Adventure, Crazy Taxi*
* **Hardware Quirk:** The PowerVR2 chip excelled at crisp high-resolution textures, hard-edged **cel-shading** (two-tone or three-tone stepped lighting), inverted-hull **ink outlines**, and punchy **additive/rim specular highlights**.
* **Shader Toggles to Enable:**
  * **`[x] Cel / Toon Ramp Lighting` (`_CEL_SHADING`):** Snaps directional lighting into crisp, hard bands (`_CelSteps = 2` or `3`, `_CelSharpness = 0.98`) with a customizable shadow tint color (`_ShadowTint`) so shadows stay vibrant (e.g., deep purple/blue shadows instead of muddy gray).
  * **`[x] Inverted-Hull Ink Outline` (`_USE_OUTLINE`):** Renders a second back-face pass extruded along vertex normals (`_OutlineWidth`, `_OutlineColor`) for thick *Jet Set Radio* graffiti-style outlines.
  * **`[x] Hard Cel Specular / Rim` (`_CEL_RIM`):** Adds a razor-sharp anime/comic rim highlight along silhouette edges.

### 4. PlayStation 2 & Nintendo GameCube — *Spyro: A Hero's Tail (2004), Kingdom Hearts, Wind Waker*
* **Hardware Quirk:** High polygon throughput paired with **baked vertex-color ambient occlusion**, **UV texture-swapping facial atlases**, **environment matcap reflections** (for shiny metal/eyes/gems), and subtle **soft-stepped or Gouraud lighting**.
* **Shader Toggles to Enable (Recommended for Moneybags):**
  * **`Vertex Color Strength = 1.0`** (multiplies your `_MainTex` with baked Blender vertex AO).
  * **`[x] Cel / Toon Ramp Lighting` (`_CEL_SHADING`):** Set `_CelSteps = 3` and `_CelSharpness = 0.5` for smooth-yet-stylized 2004 console shading (or leave OFF for pure EngineX unlit + vertex-lit look).
  * **`[x] Retro MatCap / Shiny Reflection` (`_USE_MATCAP`):** Assign a low-res spherical reflection texture to `_MatCapTex` (great for Moneybags' monocle glass, gold buttons, or gem props!).

### 5. Nintendo DS / PSP — *Kingdom Hearts 358/2 Days, Mega Man Legends / PS1 Ports*
* **Hardware Quirk:** Crisp **nearest-neighbor (Point) textures**, **no mipmaps**, **1-bit binary alpha cutout** (no semi-transparency), and strong **vertex lighting**.
* **Shader Toggles to Enable:**
  * **`[x] Alpha Cutout (1-Bit Transparency)` (`_ALPHATEST_ON`):** Hard `clip()` at `_Cutoff = 0.5` for eyelashes, fur tufts, or mustache edges.
  * **`[x] Color Bit-Depth Reduction` (`_RETRO_DITHER`):** Set `_ColorDepth = 32` (RGB555) with `_DitherStrength = 0.3` for authentic DS/PSP handheld color quantization.

---

## Quick Preset Matrix

| Target Console / Game Style | Jitter | Affine UV | Dither (RGB555) | Cel Shading | Outline | MatCap | Texture Filter |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **GameCube / PS2 (*Spyro: A Hero's Tail*)** | OFF | OFF | OFF | Optional (Soft) | OFF | Monocle/Gems | Bilinear / Point |
| **PS1 (*Spyro 1-3*, *Crash*, *MGS*)** | ON | ON | ON | OFF | OFF | OFF | Point |
| **Nintendo 64 (*Mario 64*, *Banjo*)** | OFF | OFF | Optional | OFF | OFF | OFF | Bilinear |
| **Dreamcast (*Jet Set Radio*)** | OFF | OFF | OFF | ON (Hard 2-Step) | ON | OFF | Bilinear |
| **GameCube (*Zelda: Wind Waker*)** | OFF | OFF | OFF | ON (Hard 2-Step) | OFF | Optional | Bilinear |
| **Nintendo DS (*KH 358/2 Days*)** | Subtle | OFF | ON (No Dither) | OFF | OFF | OFF | Point |
