# Warudo Mod SDK — C# Runtime Scripts Guide

These 4 Unity C# scripts are designed to drop straight into your **Warudo Mod SDK** Unity project (`Assets/Scripts/RetroVTuber/`) before exporting your `.warudo` character mod.

> **Important Warudo SDK Security Note:** Warudo only compiles custom C# scripts inside a `.warudo` mod if they are placed inside your mod folder and exported via **Warudo -> Build Mod** (and if users enable *Allow Custom Scripts* when loading third-party mods). For your own personal character mod, all 4 scripts below run natively out of the box!

---

## Included Scripts Overview

1. **`RetroUVFaceSwapper.cs`**
   * **What it does:** Replaces a large Blueprint node graph by reading ARKit/MediaPipe blendshapes (`jawOpen`, `mouthFunnel`, `mouthPucker`, `mouthSmileLeft/Right`, `mouthFrownLeft/Right`) directly on your character's `SkinnedMeshRenderer`, running a 45ms anti-jitter hysteresis timer, snapping `_MainTex_ST` UV coordinates on your mouth material, and rotating your physical `Jaw` bone in lockstep.
   * **Setup:** Attach to your character root GameObject in Unity, assign `Face Mesh`, set `Target Material Index` to your mouth material slot, and (optionally) drag your `Jaw` bone into `Jaw Bone`.

2. **`RetroConsoleShaderFX.cs`**
   * **What it does:** Runtime controller for `RetroConsoleMaster.shader`. Exposes clean public methods (`TriggerDamageFlash()`, `EnablePS1Preset(bool)`, `EnableJetSetRadioPreset(bool)`) that you can call from Warudo Blueprints using the **Invoke Component Method** (or Unity Event) node.
   * **Setup:** Attach to your character root GameObject. It automatically finds all renderers and materials on your character at startup.

3. **`RetroIdleMotion.cs`**
   * **What it does:** Adds an authentic 1998–2004 console idle bounce (like *Spyro* or *Banjo-Kazooie*) with optional **stepped tick-rate quantization** (e.g., 20 FPS or 30 FPS) to floating props (like a hovering gem bag) or character sub-objects.
   * **Setup:** Attach to any prop or child object (do not attach directly to the root `Animator` transform if Warudo's IK controls root position).

4. **`RetroAudioMouthFallback.cs`**
   * **What it does:** Optional microphone RMS volume listener that drives `RetroUVFaceSwapper` automatically if you want to stream with mic-only lip sync.
   * **Setup:** Attach to the same GameObject as `RetroUVFaceSwapper` and toggle `Use Audio Fallback` on or off at runtime.
