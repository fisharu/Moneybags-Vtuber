# Moneybags mouth: findings so far (2026-12-20)

Status: investigation in progress. Nothing here is built yet. Each claim carries a confidence tag.
Owner overrides in force: rebuilding from the game ISO is allowed; the blendshapes-only rule is removed; rule 4 (mouth approach) is open. Goal: the most authentic look to the PS2 original.

## 1. Texture art (extracted from the ISO)
- All 322 EDBs extracted (0 problems); 6,649 textures, 2,888 unique.
- Moneybags has 3 textures: 128x128 atlas (md5 prefix c6501844, unique to him), 64x64 (f16165d6), 16x16 (d047f444). None animated. [high]
- His mouth art is a curved red half-mouth wedge with a dark throat inside his own atlas, around x86-110, y18-66. There is no standalone mouth texture (772 red candidates swept). [high]
- Spyro uses the same construction in 060000a0_frame0.png, about x28-54, y0-40. Comparison: 01_capture/output/mouth_compare.png. [medium: two characters compared]
- How the game places the half-mouth (mirror, shift, or geometry) is NOT determined.

## 2. Gameplay capture (PCSX2, save state slot 1)
- 447 frames stepped with F8+N at 4x internal resolution: 01_capture/output/frames/f000-f446 (git-ignored game captures). The camera cut and the end of the scene come at step 446. [high]
- Dialog: "I am sorry, Spyro. I only associate with people who have at least 500 Gems to spend." Text types in from about frame 22 to 290; speech and text are only mostly in sync (user). [high]
- Observed mouth: one continuous open/close motion. Closed thin line, half open with tongue, wide open (dark interior, pink tongue, small lower teeth). It opens and closes smoothly, and the lips shear when the head turns. No distinct O or E phoneme shapes seen. [medium: only part of the footage was viewed closely; frames 257-445 were not reviewed]
- His hand covers the mouth around frames 167, 182 and 219.

## 3. Baked-animation evidence
- EDB: mnybags.edb has 25 anim records (32-byte headers at 0x6f4), 23 animscripts, 28 animmodes, 23 animsets and 1 animskin. The old parser never read the anim payloads, which explains the old "no morphs, no jaw" notes. [high]
- Each blob is a u16 frame count followed by channel records [u16 nkeys, u16 words, payload]. 24 of 25 clips have 93 channels. anim01 is a static pose. [high]
- anim04 has 447 frames, which matches the 446 stepped frames plus the cut. Candidate cutscene clip. [medium, unconfirmed]
- Key packing is NOT decoded. Hex-dump attempts did not reveal a simple scheme.
- RAM: 46 save states (slot 9 working copy of slot 1; dumps in scratch/ss9, not in repo) diffed offline. About 7,000 of 8.4M words change per step. [high]
  - Float channels near EE 0x646750 and 0x646758 rise and fall around the mouth-open peak (step ~33). Their near-linear fall-off resembles sampled keys. It is NOT shown that they drive the mouth. [low]
  - Rotation-matrix arrays exist in RAM (47 at 0x614400; 24 at 0x8c5840, duplicated at 0x8da480). Many move slowly with the body. No single matrix stands out as a jaw. Which character they belong to is unknown (Moneybags has 29 bones; no array has 29). [low]
- Correlating RAM floats with the mouth measurement is not discriminating (924 floats with |r|>0.6), so it is not used as proof.


## 3b. Mesh structure and RAM vertices (added after the vertex search)
- mnybags.edb has 10 rigid MESH parts. All 10 vertex blocks are found byte-for-byte in EE RAM (e.g. head at 0xf44ed0, 217 verts; others 0xf41160-0xf502d0). [high]
- None of those vertex blocks change over the 46 captured steps. The CPU-side vertices are the static bind pose. [high]
- The 5 small face parts are eyes and brows (wireframe check): 0x19440 brows, 0x23690 / 0x25ee0 eyes, 0x23480 / 0x258c0 eye rims. [medium: from a wireframe plot only]
- The mouth, lips and jaw are all inside the one head mesh 0x19e20 (217 verts, 9 strips). There is no separate mouth part. [high]
- The 4th dword of each vertex is a 24-bit colour, not a bone weight. The head vertices carry no skin weights. Searching RAM for the head's colour sequence finds only the original copy, so there is no deformed CPU-side copy. [high]
- So the mouth opening happens after the CPU, most likely on VU1 using a matrix palette, or the engine uses some other mechanism not yet identified. The skin object (type 0x200 at 0x10df0, 29 bones) has a packed block at +0x60 that the old parser never read; it is the next thing to decode. [medium]
- Not yet checked: VU1 memory in the save states; whether the head mesh is drawn more than once; the head-mesh strip words' 4-bit corner field.


## 3c. VU1 and GS VRAM checks (46 states)
- VU1 memory (16 KB) holds only the last batch drawn. It contains identity and rotation 4x4 matrices (e.g. 0x140, 0x180) but no copy of the head's bind vertices (fingerprint search found none). It is not a view of the whole rig. [high]
- The head mesh data region in RAM (strips, UVs, vertices, about 24 KB around 0xf43020-0xf4ae00) has zero changing words over 46 steps. [high]
- GS VRAM (4 MB) is unchanged between consecutive steps except once, at step 22 (62 KB, pages 344-361), when the dialog text starts. No per-frame texture or CLUT upload happens during the mouth motion. [high for steps 0-45 only]
- So for steps 0-45: no vertex morph, no texture/palette swap. The mouth motion must come from matrices applied to the head's strips. The head has 9 strips; whether a strip carries a different bone matrix (a jaw strip) is UNTESTED and is the leading hypothesis.
- Next check: capture one GS packet dump (or read PCSX2 VU1 transforms per draw) and see whether the 9 head strips are drawn with different matrices.


## 3d. GS packet dumps (steps 34 open, 8 closed) and skin object
- Skin object at 0x10df0: bone count 29; the +0x68 / +0x70 sub-tables hold 5 and 4 entries tagged 0x8200000x (probably the 9 head strips, one record each); +0x60 holds 3 unparsed entries. Not decoded. [low]
- PCSX2 dumps captured with Shift+F8 (hotkey from the ini), saved as .gs.zst in Documents/PCSX2/snaps (copies in scratch/ss9). Dump is zstd of: header, 4,194,813 byte state, 8192 byte regs, then packets. The packet stream walks cleanly to EOF (4,868 packets in the open dump). [high]
- Parsed GIF PACKED data (my parser handles ST, XYZ2/XYZF2 and PRIM/TEX0 via A+D only). The 128x128 atlas draws appear as strips; draw group 133 has exactly 217 vertices, the head's vertex count, and is the head candidate. [medium]
- Comparing open vs closed: 180 of 217 vertices in that group differ, up to 52 px. That alone is not evidence of a jaw, because the head also turns between the two steps. [high that they differ; no mouth conclusion]
- Attempts to map dump vertices to mesh vertices failed (identity and src_index order both leave a 150-290 px perspective-fit residual). So the per-vertex comparison against the bind pose is NOT done and the claim 'a jaw strip moves independently' is untested.
- Next: get the strip order right (read the mesh's strip words and unpack them as the VIF stream does), then fit a single projection to the closed dump and look at which vertices fail in the open dump.

## 4. Open questions
1. Is there a jaw bone among the 29, or is the mouth driven by vertex weights, texture UVs or something else?
2. Is anim04 the cutscene clip?
3. How does the engine place the half-mouth art?

## 5. Next steps
1. Find the 896 vertices of mnybags in the RAM dumps and see which vertices move; this gives the bone or vertex group directly.
2. If that fails, put a PCSX2 write breakpoint on EE 0x646750.
3. Decode the key packing against the static anim01 pose.
4. Review frames 257-445 of the mouth capture.

## 6. Tooling notes
- Windows' foreground lock stops background processes from focusing PCSX2. The workaround is to tap a key, then Alt, then AttachThreadInput, then verify with GetForegroundWindow before sending keys. Raise an error rather than send to the wrong window. computer_use keys are unreliable for PCSX2.
- F8 only writes a screenshot after a rendered frame, so the pair F8 then N is used.
- Slot 1 is untouched and a full copy of the save states is in scratch/sstates_backup. Slot 9 was used for the RAM scan. PCSX2.ini was backed up but not changed.
- The EDB subagent hit its iteration limit; its counts were re-checked by hand and match.

## 7. Related files
- 01_capture/output/ram_scan.md (git-ignored; raw notes)
- 01_capture/output/mouth_compare.png
- 01_capture/output/frames/ (mouth_peaks.png, mtrack_*.png)

## 8. Update (rig v1)
- Anim stride is 32 bytes, not 20 (parser in ps2_edb.py still wrong; not edited).
- Rig v1 (_tools/build/build_rig.py -> 03_model/output/moneybags_v1.vrm) has a hand-placed jaw bone. Jaw drop slides the chin but exposes no mouth cavity; an open mouth needs cut lip geometry or a texture-region swap. Compare against frames 34, 69, 134, 288. Mechanism in the game is still unresolved.

## 10. Update (rig v23-v31, reference review)
- The game mouth is always a wide crescent at about muzzle width and only changes opening level (closed line, thin slit with tongue edge, medium opening with tongue, wide open with teeth). No round or pursed mouth appears in 140 reviewed frames (every 4th, f016-f444). f080 ("rounded O") is a thin slit and f110 ("narrow E") a nearly closed line.
- Full scan of all 447 frames (owner asked): no round/pursed mouth anywhere. Closest to "O": f131, f133 (opening narrower than the muzzle, head turned), f164, f165 (short oval), f376. Closest to "E": f124, f127, f286, f288, f380 (wide thin opening, upper teeth row). Sheets: `03_model/output/evidence_v31/frames_oh_scan_picks.png`, `frames_ee_scan_picks.png`. The earlier every-4th picks (f088-f116 / f276 / f080) are superseded.
- Rig v29 built round/pursed oh/ou; v30 and v31 replaced that with opening-level shapes (aa scaled to 0.70 of the full jaw drop by eye). Details and numbers: `_tools/build/NEXT_SESSION.md`. Evidence images (git-ignored): `03_model/output/evidence_v30/`, `evidence_v31/`.

## 9. Update (rig v3-v7)
- Mouth: jaw bone plus baked VRM shape keys aa/oh/ou/ih/ee (jaw rotation 32/22/14/10/7 deg). Works in Warudo via blendshape override. Preset expression list is not exposed through the bridge (not tested).
- Orange wedge fan inside the cavity = faces touching head vertex 208; removed by default (DEL_VERTS).
- Blink: blink/blinkLeft/blinkRight eyeball-squash keys, bound to VRM blink expressions. Seen working in Warudo (v5).
- Eye look: v6+ loads without "IKSolverLookAt eyes setup is invalid" (v3 had it); look-at toward a side camera moved the eyes. Real tracker not tested.
- Holes were face winding, not missing geometry (v7 flips faces outward per island). Game mouth mechanism still unresolved; no frame comparison done on v7.
