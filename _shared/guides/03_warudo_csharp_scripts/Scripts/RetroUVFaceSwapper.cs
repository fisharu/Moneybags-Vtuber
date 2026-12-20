using System;
using System.Collections.Generic;
using UnityEngine;

namespace RetroVTuber.Runtime
{
    /// <summary>
    /// Drives stepped 2D UV atlas swapping (_MainTex_ST) and optional stepped jaw bone rotation
    /// directly from ARKit / VRM blendshapes on a SkinnedMeshRenderer.
    /// Ideal for PS1/PS2/GameCube/N64 characters inside the Warudo Mod SDK.
    /// </summary>
    [DisallowMultipleComponent]
    public class RetroUVFaceSwapper : MonoBehaviour
    {
        [Serializable]
        public struct ExpressionState
        {
            public string stateName;
            [Tooltip("Column index (0 = left-most)")]
            public int column;
            [Tooltip("Row index (0 = bottom-most in Unity UV space)")]
            public int row;
            [Tooltip("Optional pitch rotation (X degrees) applied to the physical jaw bone")]
            public float jawPitchDegrees;
        }

        [Header("Target Renderer & Material")]
        [Tooltip("SkinnedMeshRenderer that holds the ARKit blendshapes.")]
        public SkinnedMeshRenderer faceMesh;
        [Tooltip("Material slot index for the mouth/face UV atlas.")]
        public int targetMaterialIndex = 0;
        [Tooltip("Shader texture property name (usually _MainTex).")]
        public string texturePropertyName = "_MainTex";

        [Header("Atlas Grid Dimensions")]
        [Min(1)] public int columns = 4;
        [Min(1)] public int rows = 2;

        [Header("Blendshape Thresholds (Android MediaPipe & ARKit Tuned)")]
        [Range(0f, 1f)] public float wideOpenThreshold = 0.55f;
        [Range(0f, 1f)] public float halfOpenThreshold = 0.20f;
        [Range(0f, 1f)] public float funnelThreshold = 0.30f;
        [Range(0f, 1f)] public float puckerThreshold = 0.35f;
        [Range(0f, 1f)] public float smileThreshold = 0.45f;
        [Range(0f, 1f)] public float frownThreshold = 0.40f;

        [Header("Anti-Jitter Hysteresis")]
        [Tooltip("Minimum seconds a new mouth shape must be held before snapping (prevents flicker).")]
        [Range(0f, 0.25f)] public float stateHoldDelay = 0.045f;

        [Header("State Table (0=Closed, 1=Smirk, 2=Frown, 3=O/Pucker, 4=HalfOpen, 5=WideOpen)")]
        public List<ExpressionState> states = new List<ExpressionState>
        {
            new ExpressionState { stateName = "Closed",   column = 0, row = 1, jawPitchDegrees = 0f },
            new ExpressionState { stateName = "Smirk",    column = 1, row = 1, jawPitchDegrees = 0f },
            new ExpressionState { stateName = "Frown",    column = 2, row = 1, jawPitchDegrees = 0f },
            new ExpressionState { stateName = "Funnel_O", column = 3, row = 1, jawPitchDegrees = 6f },
            new ExpressionState { stateName = "HalfOpen", column = 0, row = 0, jawPitchDegrees = 10f },
            new ExpressionState { stateName = "WideOpen", column = 1, row = 0, jawPitchDegrees = 18f }
        };

        [Header("Optional Physical Jaw Bone (Hybrid EngineX Rig)")]
        public Transform jawBone;
        [Tooltip("Axis to rotate the jaw bone around (usually local X).")]
        public Vector3 jawRotationAxis = Vector3.right;

        // Cached blendshape indices
        private int _idxJawOpen = -1;
        private int _idxFunnel = -1;
        private int _idxPucker = -1;
        private int _idxSmileL = -1;
        private int _idxSmileR = -1;
        private int _idxFrownL = -1;
        private int _idxFrownR = -1;

        private Material _runtimeMaterial;
        private int _stPropertyId;
        private Quaternion _jawRestLocalRotation;

        private int _currentState = -1;
        private int _pendingState = -1;
        private float _holdTimer = 0f;

        private void Awake()
        {
            if (faceMesh == null)
                faceMesh = GetComponentInChildren<SkinnedMeshRenderer>();

            if (faceMesh != null && faceMesh.sharedMesh != null)
            {
                Mesh m = faceMesh.sharedMesh;
                _idxJawOpen = m.GetBlendShapeIndex("jawOpen");
                _idxFunnel  = m.GetBlendShapeIndex("mouthFunnel");
                _idxPucker  = m.GetBlendShapeIndex("mouthPucker");
                _idxSmileL  = m.GetBlendShapeIndex("mouthSmileLeft");
                _idxSmileR  = m.GetBlendShapeIndex("mouthSmileRight");
                _idxFrownL  = m.GetBlendShapeIndex("mouthFrownLeft");
                _idxFrownR  = m.GetBlendShapeIndex("mouthFrownRight");

                Material[] mats = faceMesh.materials;
                if (targetMaterialIndex >= 0 && targetMaterialIndex < mats.Length)
                    _runtimeMaterial = mats[targetMaterialIndex];
            }

            _stPropertyId = Shader.PropertyToID(texturePropertyName + "_ST");

            if (jawBone != null)
                _jawRestLocalRotation = jawBone.localRotation;

            ApplyState(0);
        }

        private void LateUpdate()
        {
            if (faceMesh == null || _runtimeMaterial == null || states.Count == 0)
                return;

            // Warudo & Unity blendshape weights are 0..100; normalize to 0..1
            float jawOpen = GetWeight01(_idxJawOpen);
            float funnel  = GetWeight01(_idxFunnel);
            float pucker  = GetWeight01(_idxPucker);
            float smile   = 0.5f * (GetWeight01(_idxSmileL) + GetWeight01(_idxSmileR));
            float frown   = 0.5f * (GetWeight01(_idxFrownL) + GetWeight01(_idxFrownR));

            int targetState = EvaluatePriorityState(jawOpen, funnel, pucker, smile, frown);

            if (targetState == _currentState)
            {
                _pendingState = _currentState;
                _holdTimer = 0f;
                return;
            }

            if (targetState != _pendingState)
            {
                _pendingState = targetState;
                _holdTimer = 0f;
            }

            _holdTimer += Time.deltaTime;
            if (_holdTimer >= stateHoldDelay)
            {
                ApplyState(_pendingState);
                _holdTimer = 0f;
            }
        }

        private int EvaluatePriorityState(float jawOpen, float funnel, float pucker, float smile, float frown)
        {
            if (jawOpen >= wideOpenThreshold)
                return 5;
            if (funnel >= funnelThreshold || pucker >= puckerThreshold)
                return 3;
            if (jawOpen >= halfOpenThreshold)
                return 4;
            if (smile >= smileThreshold)
                return 1;
            if (frown >= frownThreshold)
                return 2;
            return 0;
        }

        public void ApplyState(int stateIndex)
        {
            if (stateIndex < 0 || stateIndex >= states.Count)
                return;

            _currentState = stateIndex;
            ExpressionState st = states[stateIndex];

            float tilingX = 1f / Mathf.Max(1, columns);
            float tilingY = 1f / Mathf.Max(1, rows);
            float offsetX = st.column * tilingX;
            float offsetY = st.row * tilingY;

            if (_runtimeMaterial != null)
                _runtimeMaterial.SetVector(_stPropertyId, new Vector4(tilingX, tilingY, offsetX, offsetY));

            if (jawBone != null)
                jawBone.localRotation = _jawRestLocalRotation * Quaternion.AngleAxis(st.jawPitchDegrees, jawRotationAxis);
        }

        private float GetWeight01(int index)
        {
            return index >= 0 ? faceMesh.GetBlendShapeWeight(index) * 0.01f : 0f;
        }
    }
}
