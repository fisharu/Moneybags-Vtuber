# Part 3: Next Steps — Copy/Paste Prompt for a Fresh Google AI Chat

Copy and paste the prompt below into a fresh Google AI chat to continue building your Moneybags Warudo VTuber:

---

I am reconstructing Moneybags from *Spyro: A Hero's Tail* (2004, Eurocom EngineX) as a 3D VTuber for **Warudo**. I already have a plan for recreating the 2004 EngineX aesthetic using a stepped UV-swapping mouth texture atlas (driven by ARKit tracking via Warudo Blueprints), a secondary physical jaw bone, and a vertex-color-multiplied unlit shader.

Please help me execute the next technical phases of this build:
1. **Custom Unity Shader Code:** Write a complete, copy-pasteable Unity `.shader` file (compatible with Warudo's Unity SDK) that multiplies `_MainTex` by mesh vertex colors (`COLOR0`), supports crisp Point-filtered UV offset swapping (`_MainTex_ST`), and includes a simple toon/rim light toggle without modern PBR specular reflections.
2. **Warudo Blueprint Logic:** Give me a step-by-step node-by-node wiring diagram (written out clearly) for a Warudo Blueprint that reads ARKit blendshapes (`jawOpen`, `mouthFunnel`, `mouthSmileLeft`, `mouthPucker`) and outputs discrete, stepped UV offsets to `Set Character Material Property` without jittering between frames (including hysteresis/threshold tips).
3. **Blender Cleanup & Rigging Checklist:** Outline the exact steps to clean up a ripped low-poly GameCube `.obj` mesh (fixing normals, baking ambient occlusion into vertex colors, setting up a VRM/Warudo-compatible humanoid armature, and weighting the jaw, mustache, ears, and fez tassel).
4. **Interactive Stream Gimmicks:** Suggest 3-4 Warudo Blueprint + soundboard gimmicks themed around Moneybags (using his *A Hero's Tail* audio/character quirks, like demanding gems, counting coins, or getting flamed by Spyro) and how to wire them up.
