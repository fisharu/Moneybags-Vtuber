# Strip decode audit (mnybags.edb), 2026-12-20

Entry layout (16 B): f32 u, f32 v, u16 w (idx = w&0x3ff, bit15 = ADC, bits12-15 flag nibble), 6 B other.

Findings (measured, scripts run in the session kernel, not kept):
- Old `ps2_edb.extract_mesh` default == "restart at flag&5==5, skip ADC verts". Reproduced exactly (all 10 parts, face counts equal).
- Pure ADC decode (skip ADC kick only): +24 tris on head etc, but tris ending on a flag-5 vertex give long bridge edges
  (3D edge >1.0 for 51 of 177 such tris) -> bridge garbage on head/body. Rejected.
- Eye parts (0x23690, 0x25ee0): restart+ADC covers 0.75 of hull area (pinwheel gaps seen in render); pure ADC covers 1.35-1.4
  (overlap). Neither is right. Correct rule for flag-5 vertices is UNSOLVED.
- Old extractor drops 1 vertex on 0x25ee0 and 0x258c0 (raw 17/28 vs 16/27): vertex-block dedupe. Raw block is authoritative.
- Eye UVs verified: they sit on the green eyeball in the 128px atlas. The "orange shards" were the lid ring part 0x258c0.
Next test: compare against GS dump per-triangle (open34.gs.zst) for the eye parts, whose strips are tiny.

## Option 1 result (GS dump comparison) - inconclusive; frame evidence used instead
- GS dump groups are NOT a 1:1 image of the file strips. Head: group 133 has 217 kicks (165 unique xy), file strips have
  482 entries (424 non-ADC). Prim types seen: 60 (tri strip) and 61 (tri fan), alternating. VU1 re-emits geometry, so kick
  order cannot validate the strip rule. Do not repeat this test.
- Ground truth from capture frames (f060..f400): eyes are white eyeball + green iris; orange lids close over them; monocle is a
  gold octagon ring (part 0x23480, 64px texture). Lid = part 0x258c0 (animated, blink).
- Eyeball parts alone (0x23690, 0x25ee0): grey holes (pinwheel) with BOTH rules; ADC rule fills some but is not clean.
  The eyeball is a flat 17-vertex disc; planar Delaunay of the raw verts would fill it (geometry-derived, not the game's rule).
- ADC rule + edge filter (parts_v3) damages the head (stray wedges at the eyes) and puts a long red streak through the hat.
  For head/body/limbs the old rule matches the game frames; keep it there.

## parts_v4 (current best mesh) - 03_model/output/parts_v4.json, stage1_v4.blend
- All parts: old decode (restart on flag&5==5, skip ADC), old welded verts/faces. Eyeballs 0x23690/0x25ee0 only: raw 17-vertex
  block, planar Bowyer-Watson Delaunay (24 tris each), per-vertex UV from strip entries (consistent, no vertex has >1 uv).
- Render check r1/v4_sheet.png: solid white eyeballs with green iris, no stray streaks on head/body/hat.
- PITFALL: raw vertex block order != welded part vert order. Never mix raw verts with old face indices (scrambles the mesh).
- SCRIPTED: v4 is now reproducible as _tools/build/export_parts_v4.py (eyeball winding handled); output parts_v5.json. Not diffed against the kernel-built parts_v4.json.
- Delaunay winding is arbitrary: fix normals (face toward viewer) before export; backface culling is on in VRM/Warudo.

## Rig v1 (build_rig.py, export_parts_v4.py)
- export_parts_v4.py is the scripted v4 export (eyeball Delaunay, winding fixed). build_rig.py joins parts, hand-places VRM humanoid + jaw + eye bones, exports moneybags_v1.vrm (VRM 1.0). Game's 29-bone rig NOT used.
- Jaw hinge (0,0,1.09): head verts z<1.075,y<0.02 rigid to jaw. Jaw drop reads as a lower-face shift with a seam, NOT an open mouth: the muzzle has no cavity. Mouth interior wedge verts (z1.04-1.09) are set back inside the head.
- Untested: Warudo load, tracking, expressions, weights beyond jaw render, vrm validator.

## Rig v2
- build_rig.py now splits the head by lip topology (JAW_IDX/HEAD_IDX = head-part vertex indices) and snaps upper-rim verts 126-138 onto 108-114. Jaw +35deg (X) opens a mouth with dark cavity, tongue; teeth visible when faces on verts 126-138 are deleted (DEL_VERTS env hook).
- Open: orange fur-textured wedges still fan across the top of the cavity (faces not yet identified); not matched to frames 34/69/134/288; Warudo load untested.

- Warudo load test (v3): loads; skinned mesh "Moneybags" present; aa shape key opens the mouth in Warudo (bridge blendshape override). Log: "IKSolverLookAt eyes setup is invalid" (eye bones not accepted as LookAt). Expressions list empty via bridge (preset expressions not exposed). Body shows holes/stray wedges from strip decode; torso/legs rough.

## Rig v5
- Removed faces on head vertex 208 (default DEL_VERTS) to kill the orange wedge fan. Added blink/blinkLeft/blinkRight shape keys (eyeball squash) bound to VRM blink expressions.
- Warudo: blink + aa applied via bridge override; eyes squash to slits, mouth opens. Head front shows large black holes (above the mouth and inside the cavity, i.e. missing or back-facing faces) and stray wedges; eye LookAt validity still unresolved (v3 log: IKSolverLookAt eyes setup invalid).

## Rig v6 (back-faces + eye look)
- Back-faces: both materials are already doubleSided in the VRM. tex2 (128px atlas, alpha 254 everywhere) is now forced OPAQUE, tex1 CLIP; the holes in Warudo did NOT change, so they are missing geometry (strip decode), not culling or alpha sorting.
- Eye look: v6 loads with no "IKSolverLookAt eyes setup is invalid" line (v3 had it). VRM clips list lookUp/Down/Left/Right. Warudo LookAt toward a side camera moved the pupils; tracking via a real tracker still untested.
- Open: head holes (above mouth, cheeks, ears), body holes, wedge faces, game-frame comparison.

## Rig v7 - winding fix (supersedes the "missing geometry" conclusion in the v6 section)
- Strip-parity winding from the PS2 decode is not reliable: 335 of 615 head faces pointed inward. Warudo's VRM shader culls back faces, so they looked like holes even though materials were doubleSided.
- build_rig.py now flips each face outward relative to its connected island centroid (801 flips). Warudo bench: back of head and torso solid, front face reads as Moneybags.
- Remaining: a few missing/inverted triangles (left cheek/brow, chin front, torso bottom, hands), mouth wedge strips, island-centroid heuristic is imperfect on concave parts.
