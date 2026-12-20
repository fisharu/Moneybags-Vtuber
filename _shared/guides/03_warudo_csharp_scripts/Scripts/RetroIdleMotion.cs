using UnityEngine;

namespace RetroVTuber.Runtime
{
    /// <summary>
    /// Adds a subtle N64/PS1/GameCube rhythmic idle bounce and optional stepped framerate quantization
    /// to secondary props or character root transforms.
    /// </summary>
    public class RetroIdleMotion : MonoBehaviour
    {
        [Header("Rhythmic Console Idle Bounce")]
        public bool enableIdleBounce = true;
        [Tooltip("Bounce cycles per second (Spyro/Banjo idle loops are ~1.8 - 2.4 Hz).")]
        public float bounceFrequency = 2.1f;
        [Tooltip("Vertical bounce height in meters.")]
        public float bounceAmplitude = 0.015f;

        [Header("Stepped Animation Framerate (15 / 20 / 30 FPS)")]
        [Tooltip("Quantizes updates to emulate 20fps N64 or 30fps PS2 animation ticks (0 = uncapped).")]
        [Range(0, 60)] public int targetTickRate = 30;

        private Vector3 _initialLocalPos;
        private float _accumulator;
        private float _simulatedTime;

        private void Start()
        {
            _initialLocalPos = transform.localPosition;
        }

        private void LateUpdate()
        {
            if (!enableIdleBounce)
                return;

            if (targetTickRate > 0)
            {
                float step = 1f / targetTickRate;
                _accumulator += Time.deltaTime;
                if (_accumulator < step)
                    return;

                _simulatedTime += Mathf.Floor(_accumulator / step) * step;
                _accumulator %= step;
            }
            else
            {
                _simulatedTime += Time.deltaTime;
            }

            float wave = Mathf.Abs(Mathf.Sin(_simulatedTime * bounceFrequency * Mathf.PI));
            transform.localPosition = _initialLocalPos + Vector3.up * (wave * bounceAmplitude);
        }
    }
}
