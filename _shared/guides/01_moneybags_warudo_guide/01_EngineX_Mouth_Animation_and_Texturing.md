# Part 1: Spyro: A Hero's Tail (EngineX) Mouth Animation & Texturing Breakdown

In *Spyro: A Hero's Tail* (2004), developed by Eurocom on their proprietary **EngineX**, character mouth animation uses **UV texture swapping** (animated sprite sheets mapped onto a low-poly mouth area) combined with **simple jaw-bone rotations**, rather than modern high-poly blendshapes.

## How Eurocom's EngineX Handled Mouths (2004)
* **2D Texture Atlases (UV Swapping):** Rather than modeling individual teeth, tongues, and lips, characters have a flat or slightly curved polygon patch for the mouth interior/surface. The engine cycles through pre-drawn mouth shapes (phonemes and expressions) stored on a single texture sheet by shifting the UV coordinates frame-by-frame.
* **Paired Jaw-Bone Deformations:** To give the 2D texture swap physical weight, the lower jaw and muzzle vertices are weighted to a basic **jaw bone** that rotates open and closed in sync with the audio volume or phoneme triggers.
* **Vertex-Lit Shading & Low-Res Textures:** Models from *A Hero's Tail* rely heavily on **vertex colors** baked directly into the mesh to fake shadows and ambient occlusion, paired with crisp, low-resolution textures (typically 64x64 to 256x256 pixels) using nearest-neighbor or simple bilinear filtering.

## Reference Assets & Base Topology
* **The Models Resource (GameCube Rip):** Contains `Moneybags.obj`, `moneybags.png`, and `moneybags2.png` (https://models.spriters-resource.com/gamecube/spyroaherostail/asset/295356/).
* **DeviantArt (MMD/XPS Port by SAB64):** Useful as a pre-rigged visual reference for bone placement (https://www.deviantart.com/sab64/art/%28MMD-XPS-Model%29-Moneybags-Download-763016639).

## General 2004 Aesthetic Guidelines
* **Stepped Mouth Animation:** Create a texture atlas of 6-8 distinct Moneybags mouth shapes (closed smirk, "O", "E", wide open laugh, teeth grit, frown) and snap between them with stepped/constant interpolation.
* **Secondary Physics:** Rig a physical jaw bone to `jawOpen` for big movements, and add spring-bone/jiggle physics to his ears, fez tassel, and mustache.
* **PS2/GameCube Shader:** Disable modern PBR specular/normal maps. Multiply the base texture with baked vertex colors (darkening under the chin, hat brim, and vest folds) using an unlit or simple toon shader.
* **Edge Flow:** Keep polygon count low with visible silhouette angles and hard/creased normals around his vest, monocle, and snout; avoid Subdivision Surface modifiers.
