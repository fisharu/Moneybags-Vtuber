# 03. Moneybags UV Mouth-Swapping & Warudo Blueprint Logic

## 1. Mouth Atlas Coordinate Reference (4x2 Grid Example)
Assume a 4-column x 2-row texture atlas (`Tiling X = 0.25`, `Tiling Y = 0.5`). `_MainTex_ST` is a `Vector4` formatted as `(TilingX, TilingY, OffsetX, OffsetY)`:

| State ID | Mouth Shape | Trigger Condition (Priority Order) | `_MainTex_ST` Vector4 Value |
| :--- | :--- | :--- | :--- |
| **0** | Closed / Neutral | Default fallback | `(0.25, 0.5, 0.00, 0.50)` |
| **1** | Smirk / Grin | `SmileAvg > 0.45` AND `jawOpen < 0.25` | `(0.25, 0.5, 0.25, 0.50)` |
| **2** | Frown / Annoyed | `FrownAvg > 0.40` AND `jawOpen < 0.25` | `(0.25, 0.5, 0.50, 0.50)` |
| **3** | "O" / Pucker | `mouthFunnel > 0.30` OR `mouthPucker > 0.35` *(Android MediaPipe tuned)* | `(0.25, 0.5, 0.75, 0.50)` |
| **4** | Half-Open ("E" / "Ah") | `jawOpen >= 0.20` AND `jawOpen < 0.55` | `(0.25, 0.5, 0.00, 0.00)` |
| **5** | Wide Open Laugh | `jawOpen >= 0.55` | `(0.25, 0.5, 0.25, 0.00)` |

## 2. Step-by-Step Blueprint Wiring (4 Stages)
1. **Stage A (Inputs):** **On Update** -> **Get Character BlendShape** (`jawOpen`, `mouthFunnel`, `mouthPucker`, `mouthSmileLeft/Right`, `mouthFrownLeft/Right`). Average Left/Right Smile and Frown.
2. **Stage B (Priority Waterfall):** Chain **Float Compare -> Branch** nodes in priority order (`State 5 Wide -> State 3 "O" -> State 4 Half-Open -> State 1 Smirk -> State 2 Frown -> State 0 Closed`) to set integer `TargetState`.
3. **Stage C (Anti-Jitter Hysteresis Gate):** If `TargetState == CurrentState`, reset `StateHoldTimer = 0.0`. Otherwise, add **Get Delta Time** to `StateHoldTimer`. Only when `StateHoldTimer >= 0.05` (50ms), set `CurrentState = TargetState` and proceed.
4. **Stage D (UV & Jaw Output):** Route `CurrentState` into an **Integer Switch** outputting the `_MainTex_ST` `Vector4` to **Set Character Material Property** (`Mat_Moneybags_Mouth`), and optionally a second **Integer Switch** driving **Set Character Bone Rotation** on the `Jaw` bone (`0`, `6`, `10`, `18` degrees).
