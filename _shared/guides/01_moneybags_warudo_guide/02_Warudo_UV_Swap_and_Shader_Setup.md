# Part 2: Warudo Setup Guide — Snappy UV Mouth Swapping & Vertex Color Shaders

Warudo runs on **Unity (Built-in Render Pipeline / URP depending on SDK setup)** and exposes **ARKit (Perfect Sync)** blendshape values directly inside its **Blueprints** node system, making it ideal for driving a stepped 2004-style UV mouth atlas.

## 1. Preparing the Mouth Atlas & Material in Blender / Unity
1. **Create a Separate Mouth Material:** In Blender, assign a dedicated material slot (`Mat_Moneybags_Mouth`) exclusively to the polygon patch covering Moneybags' mouth area.
2. **Build a Grid Texture Atlas:** Arrange 6 to 8 distinct mouth sprites on a single square texture (e.g., a 4x2 or 3x3 grid at 256x256 or 512x512 resolution). Set the texture's **Filter Mode** to `Point (no filter)` in Unity to preserve crisp PS2/GameCube pixel edges.
3. **Configure UV Tiling:** If using a 4x2 grid (4 columns, 2 rows), set the material's **Tiling** in Unity to `X = 0.25, Y = 0.5`. Shifting the material's `_MainTex_ST` offset (`Offset X` in increments of `0.25`, `Offset Y` in increments of `0.5`) will cleanly snap from one mouth frame to the next.

## 2. Vertex Color Shader Setup for Warudo
* **Why Standard Shaders Fail:** Unity's default Standard and MToon shaders often ignore mesh vertex colors by default.
* **Custom Unlit / Toon Vertex Color Shader:** In the Warudo Mod SDK (Unity), use a custom shader (or Shader Graph) that samples `_MainTex`, multiplies it by `v.color` (`COLOR0` vertex color stream), and outputs to an Unlit or flat-lit pass.
* **Baking Vertex Colors in Blender:** Before exporting to FBX/VRM, switch to **Vertex Paint** mode in Blender, bake ambient occlusion into the Color Attribute (`Dirty Vertex Colors` or Cycles AO bake to Vertex Color), and ensure **Vertex Colors** is enabled in the FBX/VRM exporter.

## 3. Driving Stepped UV Swaps with Warudo Blueprints
Instead of smooth blendshape morphs, use Warudo's visual scripting (**Blueprints**) to read ARKit face tracking data and snap the material's UV offset:
1. **Create Dummy Blendshapes (Optional Trigger Method):** Add empty/dummy ARKit blendshapes (`jawOpen`, `mouthFunnel`, `mouthSmileLeft`, `mouthSmileRight`, `mouthPucker`) to your mesh in Blender so Warudo's face tracker outputs live float values (`0.0` to `1.0`) for them.
2. **Blueprint Node Flow:**
   * **On Update** -> **Get Character BlendShape** (read `jawOpen`, `mouthFunnel`, `mouthSmileLeft`).
   * Use **Float Compare / Branch** nodes to map tracking thresholds to discrete integer states (e.g., State 0 = Closed, State 1 = Half-Open, State 2 = Wide Open Laugh, State 3 = "O" Funnel, State 4 = Smirk).
   * Map each discrete state to exact `(X, Y)` UV offset coordinates (e.g., `(0.0, 0.5)`, `(0.25, 0.5)`, `(0.5, 0.5)`).
   * Feed those coordinates into **Set Character Material Property** (targeting `_MainTex_ST` or a custom `_UVOffset` vector property on `Mat_Moneybags_Mouth`).
3. **Hybrid Jaw Bone:** Keep a real skinned `Jaw` bone driven by `jawOpen` (clamped to subtle rotation angles) alongside the UV swap so his lower muzzle physically moves when he laughs or shouts.

## 4. Secondary Motion & Props in Warudo
* **Spring Bones (PhysBones / Magica Cloth):** Configure Warudo/Unity spring bones on the fez tassel, ears, and mustache tips so head turns produce authentic PS2-era secondary bounce.
* **Toggleable Props:** Add a **Gem Bag** or **Stacks of Gems** as sub-assets in Warudo bound to his hand bone, toggled via hotkeys or Twitch/YouTube chat redeems in Blueprints.
