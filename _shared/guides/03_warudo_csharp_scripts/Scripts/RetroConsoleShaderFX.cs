using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace RetroVTuber.Runtime
{
    /// <summary>
    /// Runtime controller for RetroConsoleMaster.shader properties.
    /// Provides public methods you can trigger via Warudo Blueprints ("Invoke Unity Event" / C# reflection)
    /// for PS1 damage flashes, live console mode switching, and outline toggles.
    /// </summary>
    [DisallowMultipleComponent]
    public class RetroConsoleShaderFX : MonoBehaviour
    {
        [Header("Target Renderers")]
        [Tooltip("Leave empty to automatically gather all Renderers on this character.")]
        public List<Renderer> targetRenderers = new List<Renderer>();

        [Header("Damage Flash Settings (PS1 / PS2 Arcade Hit Effect)")]
        public Color flashColor = new Color(1f, 0.25f, 0.25f, 1f);
        [Range(0.05f, 1.0f)] public float flashDuration = 0.22f;
        [Min(1)] public int flashPulses = 2;

        private readonly List<Material> _materials = new List<Material>();
        private readonly List<Color> _originalColors = new List<Color>();
        private Coroutine _flashRoutine;

        private static readonly int ColorId          = Shader.PropertyToID("_Color");
        private static readonly int EnableJitterId   = Shader.PropertyToID("_EnableJitter");
        private static readonly int EnableAffineId   = Shader.PropertyToID("_EnableAffine");
        private static readonly int EnableDitherId   = Shader.PropertyToID("_EnableDither");
        private static readonly int SnapResolutionId = Shader.PropertyToID("_SnapResolution");
        private static readonly int EnableCelId      = Shader.PropertyToID("_EnableCel");
        private static readonly int EnableOutlineId  = Shader.PropertyToID("_EnableOutline");

        private void Awake()
        {
            if (targetRenderers == null || targetRenderers.Count == 0)
                GetComponentsInChildren(true, targetRenderers);

            foreach (Renderer r in targetRenderers)
            {
                if (r == null) continue;
                foreach (Material m in r.materials)
                {
                    if (m == null) continue;
                    _materials.Add(m);
                    _originalColors.Add(m.HasProperty(ColorId) ? m.GetColor(ColorId) : Color.white);
                }
            }
        }

        /// <summary>
        /// Triggers a classic PS1/PS2 red hit flash (great for chat-thrown bonk props).
        /// </summary>
        public void TriggerDamageFlash()
        {
            if (_flashRoutine != null)
                StopCoroutine(_flashRoutine);
            _flashRoutine = StartCoroutine(DamageFlashCoroutine());
        }

        private IEnumerator DamageFlashCoroutine()
        {
            float stepTime = flashDuration / (flashPulses * 2f);

            for (int p = 0; p < flashPulses; p++)
            {
                SetAllColors(flashColor);
                yield return new WaitForSeconds(stepTime);

                RestoreOriginalColors();
                yield return new WaitForSeconds(stepTime);
            }

            RestoreOriginalColors();
            _flashRoutine = null;
        }

        /// <summary>
        /// Switches all materials into authentic 1998 PlayStation 1 mode (jitter + affine + RGB555 dither).
        /// </summary>
        public void EnablePS1Preset(bool enabled)
        {
            float val = enabled ? 1f : 0f;
            foreach (Material m in _materials)
            {
                SetKeywordAndFloat(m, "_PS1_JITTER", EnableJitterId, val);
                SetKeywordAndFloat(m, "_PS1_AFFINE", EnableAffineId, val);
                SetKeywordAndFloat(m, "_RETRO_DITHER", EnableDitherId, val);
                if (enabled && m.HasProperty(SnapResolutionId))
                    m.SetVector(SnapResolutionId, new Vector4(240f, 180f, 0f, 0f));
            }
        }

        /// <summary>
        /// Switches all materials into Dreamcast Jet Set Radio cel-shaded + ink outline mode.
        /// </summary>
        public void EnableJetSetRadioPreset(bool enabled)
        {
            float val = enabled ? 1f : 0f;
            foreach (Material m in _materials)
            {
                SetKeywordAndFloat(m, "_CEL_SHADING", EnableCelId, val);
                SetKeywordAndFloat(m, "_USE_OUTLINE", EnableOutlineId, val);
            }
        }

        private void SetAllColors(Color c)
        {
            for (int i = 0; i < _materials.Count; i++)
            {
                if (_materials[i].HasProperty(ColorId))
                    _materials[i].SetColor(ColorId, c);
            }
        }

        private void RestoreOriginalColors()
        {
            for (int i = 0; i < _materials.Count; i++)
            {
                if (_materials[i].HasProperty(ColorId))
                    _materials[i].SetColor(ColorId, _originalColors[i]);
            }
        }

        private static void SetKeywordAndFloat(Material mat, string keyword, int propId, float val)
        {
            if (mat.HasProperty(propId))
                mat.SetFloat(propId, val);

            if (val > 0.5f)
                mat.EnableKeyword(keyword);
            else
                mat.DisableKeyword(keyword);
        }
    }
}
