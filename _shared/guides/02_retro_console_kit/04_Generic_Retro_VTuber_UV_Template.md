# 04. Generic Retro VTuber UV Template (Reusable for Any Project)

## Universal `C x R` Grid Formula
For any texture atlas with `C` columns and `R` rows, cell `(col, row)` (`col` left-to-right `0..C-1`, `row` bottom-to-top `0..R-1`):
* `_MainTex_ST = Vector4(1.0 / C, 1.0 / R, col * (1.0 / C), row * (1.0 / R))`

## Multi-Channel Extension
* **UV Eyes (`Mat_Face_Eyes`):** Duplicate the 4-stage Blueprint using `eyeBlinkLeft` / `eyeBlinkRight` (`0` = Open `< 0.30`, `1` = Half-Lid `0.30-0.70`, `2` = Closed `>= 0.70`, `3+` = Expression overrides).
* **Mic-Only Fallback:** Replace ARKit inputs with **Get Microphone Volume** mapped to discrete states (`0.0-0.1`, `0.1-0.35`, `0.35-0.65`, `0.65+`) feeding the exact same Hysteresis Gate and UV Switch.
