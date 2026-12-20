using UnityEngine;

namespace RetroVTuber.Runtime
{
    /// <summary>
    /// Optional microphone audio-volume driver for RetroUVFaceSwapper.
    /// Automatically takes over mouth states if face tracking is paused or unavailable.
    /// </summary>
    [RequireComponent(typeof(RetroUVFaceSwapper))]
    public class RetroAudioMouthFallback : MonoBehaviour
    {
        [Header("Microphone Settings")]
        [Tooltip("Leave blank to use the default Windows recording device.")]
        public string microphoneDevice = "";
        public int sampleRate = 16000;
        [Range(1f, 50f)] public float inputGain = 12f;

        [Header("Volume Thresholds (0.0 to 1.0)")]
        [Range(0f, 1f)] public float halfOpenVolume = 0.12f;
        [Range(0f, 1f)] public float wideOpenVolume = 0.42f;

        [Header("Mode Toggle")]
        public bool useAudioFallback = false;

        private RetroUVFaceSwapper _swapper;
        private AudioClip _micClip;
        private readonly float[] _sampleBuffer = new float[256];

        private void Awake()
        {
            _swapper = GetComponent<RetroUVFaceSwapper>();
        }

        private void OnEnable()
        {
            if (useAudioFallback)
                StartMic();
        }

        private void OnDisable()
        {
            StopMic();
        }

        public void SetAudioFallbackEnabled(bool enabled)
        {
            useAudioFallback = enabled;
            if (enabled) StartMic();
            else StopMic();
        }

        private void StartMic()
        {
            if (Microphone.devices.Length == 0) return;
            string dev = string.IsNullOrEmpty(microphoneDevice) ? Microphone.devices[0] : microphoneDevice;
            _micClip = Microphone.Start(dev, true, 1, sampleRate);
        }

        private void StopMic()
        {
            if (Microphone.IsRecording(microphoneDevice))
                Microphone.End(microphoneDevice);
        }

        private void Update()
        {
            if (!useAudioFallback || _micClip == null || _swapper == null)
                return;

            int micPos = Microphone.GetPosition(microphoneDevice) - _sampleBuffer.Length;
            if (micPos < 0) return;

            _micClip.GetData(_sampleBuffer, micPos);

            float sumSq = 0f;
            for (int i = 0; i < _sampleBuffer.Length; i++)
                sumSq += _sampleBuffer[i] * _sampleBuffer[i];

            float rms = Mathf.Sqrt(sumSq / _sampleBuffer.Length) * inputGain;

            if (rms >= wideOpenVolume)
                _swapper.ApplyState(5); // WideOpen
            else if (rms >= halfOpenVolume)
                _swapper.ApplyState(4); // HalfOpen
            else
                _swapper.ApplyState(0); // Closed
        }
    }
}
