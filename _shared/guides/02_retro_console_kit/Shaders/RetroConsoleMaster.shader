Shader "Custom/RetroConsoleMaster"
{
    Properties
    {
        [Header(Base Texture and UV Atlas Swapping)]
        _MainTex ("Base Texture / Sprite Atlas", 2D) = "white" {}
        _Color ("Base Tint Color", Color) = (1, 1, 1, 1)
        _VertexColorStrength ("Vertex Color (Baked AO) Strength", Range(0.0, 2.0)) = 1.0

        [Header(1. PS1 Hardware Quirks)]
        [Toggle(_PS1_JITTER)] _EnableJitter ("Enable PS1 Vertex Jitter / Snapping", Float) = 0
        _SnapResolution ("Virtual Screen Resolution (X, Y)", Vector) = (240, 180, 0, 0)
        _JitterStrength ("Vertex Snap Strength", Range(0.0, 1.0)) = 1.0
        [Toggle(_PS1_AFFINE)] _EnableAffine ("Enable PS1 Affine Texture Warping", Float) = 0
        _AffineStrength ("Affine Warping Intensity", Range(0.0, 1.0)) = 1.0

        [Header(2. PS1 and DS Color Quantization and Dithering)]
        [Toggle(_RETRO_DITHER)] _EnableDither ("Enable 15-Bit Color Reduction & Dither", Float) = 0
        _ColorDepth ("Color Levels Per Channel (32 = RGB555)", Range(4, 256)) = 32
        _DitherStrength ("Bayer Dither Strength", Range(0.0, 1.0)) = 0.5

        [Header(3. N64 3-Point Soft Texture Filter)]
        [Toggle(_N64_BLUR)] _EnableN64Filter ("Enable N64 Texel Softening", Float) = 0
        _N64TexelSize ("Texture Pixel Dimensions (W, H)", Vector) = (64, 64, 0, 0)

        [Header(4. Dreamcast and GameCube Cel Shading)]
        [Toggle(_CEL_SHADING)] _EnableCel ("Enable Cel / Toon Lighting", Float) = 0
        _CelSteps ("Shading Bands (2 = Jet Set Radio)", Range(2, 5)) = 2
        _CelThreshold ("Light / Shadow Split Threshold", Range(-1.0, 1.0)) = 0.0
        _CelSharpness ("Band Edge Sharpness (1 = Razor Hard)", Range(0.01, 1.0)) = 0.95
        _ShadowTint ("Shadow Tint Color", Color) = (0.45, 0.45, 0.55, 1)

        [Header(5. Dreamcast and Anime Rim Highlight)]
        [Toggle(_CEL_RIM)] _EnableRim ("Enable Hard/Soft Rim Highlight", Float) = 0
        _RimColor ("Rim Color", Color) = (1, 1, 1, 0.5)
        _RimPower ("Rim Width / Power", Range(1.0, 8.0)) = 3.0
        _RimSharpness ("Rim Hard Cutout (0 = Soft, 1 = Cel)", Range(0.0, 1.0)) = 0.8

        [Header(6. PS2 and GameCube Shiny MatCap)]
        [Toggle(_USE_MATCAP)] _EnableMatCap ("Enable Retro MatCap Reflection", Float) = 0
        _MatCapTex ("MatCap Sphere Texture", 2D) = "black" {}
        _MatCapStrength ("MatCap Additive Strength", Range(0.0, 2.0)) = 0.6

        [Header(7. Alpha Cutout for 1-Bit Transparency)]
        [Toggle(_ALPHATEST_ON)] _AlphaCutout ("Enable Alpha Cutout (Clip)", Float) = 0
        _Cutoff ("Alpha Cutoff Threshold", Range(0.0, 1.0)) = 0.5

        [Header(8. Jet Set Radio Inverted-Hull Outline)]
        [Toggle(_USE_OUTLINE)] _EnableOutline ("Enable Ink Outline Pass", Float) = 0
        _OutlineColor ("Outline Color", Color) = (0.05, 0.05, 0.05, 1)
        _OutlineWidth ("Outline Thickness", Range(0.0, 0.05)) = 0.004
    }

    SubShader
    {
        Tags 
        { 
            "RenderType" = "Opaque" 
            "Queue" = "Geometry" 
        }
        LOD 200

        // =====================================================================
        // PASS 1: MAIN RETRO CONSOLE RENDER PASS
        // =====================================================================
        Pass
        {
            Name "RETRO_MAIN"
            Tags { "LightMode" = "ForwardBase" }
            Cull Back

            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fwdbase
            #pragma multi_compile_fog

            #pragma shader_feature_local _PS1_JITTER
            #pragma shader_feature_local _PS1_AFFINE
            #pragma shader_feature_local _RETRO_DITHER
            #pragma shader_feature_local _N64_BLUR
            #pragma shader_feature_local _CEL_SHADING
            #pragma shader_feature_local _CEL_RIM
            #pragma shader_feature_local _USE_MATCAP
            #pragma shader_feature_local _ALPHATEST_ON

            #include "UnityCG.cginc"
            #include "Lighting.cginc"

            struct appdata
            {
                float4 vertex : POSITION;
                float3 normal : NORMAL;
                float2 uv : TEXCOORD0;
                float4 color : COLOR;
            };

            struct v2f
            {
                float4 pos : SV_POSITION;
                float3 uvAffine : TEXCOORD0; // xy = uv (or uv*w), z = w
                float4 color : COLOR;
                float3 worldNormal : TEXCOORD1;
                float3 viewDir : TEXCOORD2;
                float2 matcapUV : TEXCOORD3;
                UNITY_FOG_COORDS(4)
            };

            sampler2D _MainTex;
            float4 _MainTex_ST; // Driven by Warudo Blueprints for UV Atlas Swapping
            fixed4 _Color;
            float _VertexColorStrength;

            float4 _SnapResolution;
            float _JitterStrength;
            float _AffineStrength;

            float _ColorDepth;
            float _DitherStrength;

            float4 _N64TexelSize;

            float _CelSteps;
            float _CelThreshold;
            float _CelSharpness;
            fixed4 _ShadowTint;

            fixed4 _RimColor;
            float _RimPower;
            float _RimSharpness;

            sampler2D _MatCapTex;
            float _MatCapStrength;

            float _Cutoff;

            // 4x4 Bayer Matrix for PS1 Ordered Dithering
            float Bayer4x4(float2 screenPos)
            {
                int x = int(fmod(screenPos.x, 4.0));
                int y = int(fmod(screenPos.y, 4.0));
                int index = y * 4 + x;
                const float bayer[16] = {
                     0.0/16.0,  8.0/16.0,  2.0/16.0, 10.0/16.0,
                    12.0/16.0,  4.0/16.0, 14.0/16.0,  6.0/16.0,
                     3.0/16.0, 11.0/16.0,  1.0/16.0,  9.0/16.0,
                    15.0/16.0,  7.0/16.0, 13.0/16.0,  5.0/16.0
                };
                return bayer[index] - 0.5;
            }

            v2f vert (appdata v)
            {
                v2f o;
                float4 clipPos = UnityObjectToClipPos(v.vertex);

                // 1. PS1 Integer Screen-Space Vertex Snapping
                #ifdef _PS1_JITTER
                    float4 snapped = clipPos;
                    snapped.xyz = clipPos.xyz / clipPos.w;
                    float2 res = max(_SnapResolution.xy, float2(32.0, 32.0));
                    snapped.xy = floor(res * snapped.xy) / res;
                    snapped.xyz *= clipPos.w;
                    clipPos = lerp(clipPos, snapped, _JitterStrength);
                #endif

                o.pos = clipPos;

                // Base transformed UV (supports _MainTex_ST atlas swapping)
                float2 baseUV = TRANSFORM_TEX(v.uv, _MainTex);

                // 2. PS1 Affine Texture Mapping Prep (undo perspective divide)
                #ifdef _PS1_AFFINE
                    float wFactor = lerp(1.0, clipPos.w, _AffineStrength);
                    o.uvAffine = float3(baseUV * wFactor, wFactor);
                #else
                    o.uvAffine = float3(baseUV, 1.0);
                #endif

                o.color = lerp(float4(1, 1, 1, 1), v.color, _VertexColorStrength);
                o.worldNormal = UnityObjectToWorldNormal(v.normal);
                o.viewDir = normalize(WorldSpaceViewDir(v.vertex));

                // View-space normal for MatCap spherical reflection
                float3 viewNorm = mul((float3x3)UNITY_MATRIX_IT_MV, v.normal);
                o.matcapUV = normalize(viewNorm).xy * 0.5 + 0.5;

                UNITY_TRANSFER_FOG(o, o.pos);
                return o;
            }

            fixed4 frag (v2f i) : SV_Target
            {
                // Reconstruct UV (warped if _PS1_AFFINE is active)
                #ifdef _PS1_AFFINE
                    float2 uv = i.uvAffine.xy / max(i.uvAffine.z, 0.0001);
                #else
                    float2 uv = i.uvAffine.xy;
                #endif

                // 3. Sample Texture (with optional N64 3-point texel softening)
                fixed4 texCol;
                #ifdef _N64_BLUR
                    float2 texel = 1.0 / max(_N64TexelSize.xy, float2(8.0, 8.0));
                    fixed4 c0 = tex2D(_MainTex, uv);
                    fixed4 c1 = tex2D(_MainTex, uv + float2(texel.x * 0.35, 0.0));
                    fixed4 c2 = tex2D(_MainTex, uv + float2(0.0, texel.y * 0.35));
                    texCol = (c0 + c1 + c2) / 3.0;
                #else
                    texCol = tex2D(_MainTex, uv);
                #endif

                texCol *= _Color;

                #ifdef _ALPHATEST_ON
                    clip(texCol.a - _Cutoff);
                #endif

                // Multiply by baked vertex colors (EngineX / N64 / PS2 AO)
                fixed3 finalRGB = texCol.rgb * i.color.rgb;

                // 4. Dreamcast / GameCube Cel Shading
                #ifdef _CEL_SHADING
                    float3 norm = normalize(i.worldNormal);
                    float3 lightDir = normalize(_WorldSpaceLightPos0.xyz);
                    float ndotl = dot(norm, lightDir) - _CelThreshold;
                    float remapped = saturate(ndotl * 0.5 + 0.5);
                    
                    // Quantize into discrete bands with adjustable sharpness
                    float stepped = floor(remapped * _CelSteps) / (_CelSteps - 1.0);
                    float smoothBand = smoothstep(0.5 - (1.0 - _CelSharpness) * 0.5, 0.5 + (1.0 - _CelSharpness) * 0.5, remapped);
                    float lightBand = lerp(smoothBand, stepped, _CelSharpness);

                    fixed3 litColor = _LightColor0.rgb;
                    fixed3 shadeColor = _ShadowTint.rgb;
                    finalRGB *= lerp(shadeColor, max(litColor, float3(0.85, 0.85, 0.85)), lightBand);
                #endif

                // 5. Retro MatCap Reflection (Monocle / Gold / Gems)
                #ifdef _USE_MATCAP
                    fixed3 mc = tex2D(_MatCapTex, i.matcapUV).rgb;
                    finalRGB += mc * _MatCapStrength;
                #endif

                // 6. Dreamcast / Anime Rim Light
                #ifdef _CEL_RIM
                    float3 normRim = normalize(i.worldNormal);
                    float3 viewDir = normalize(i.viewDir);
                    float rimRaw = pow(1.0 - saturate(dot(viewDir, normRim)), _RimPower);
                    float rimCut = smoothstep(0.5 - (1.0 - _RimSharpness) * 0.45, 0.5 + (1.0 - _RimSharpness) * 0.45, rimRaw);
                    float rimFinal = lerp(rimRaw, rimCut, _RimSharpness);
                    finalRGB += _RimColor.rgb * _RimColor.a * rimFinal;
                #endif

                // 7. PS1 / DS 15-Bit Color Quantization & Ordered Dithering
                #ifdef _RETRO_DITHER
                    float dither = (Bayer4x4(i.pos.xy) * _DitherStrength) / _ColorDepth;
                    finalRGB = floor((finalRGB + dither) * _ColorDepth + 0.5) / _ColorDepth;
                #endif

                fixed4 col = fixed4(saturate(finalRGB), texCol.a);
                UNITY_APPLY_FOG(i.fogCoord, col);
                return col;
            }
            ENDCG
        }

        // =====================================================================
        // PASS 2: JET SET RADIO INVERTED-HULL OUTLINE PASS
        // =====================================================================
        Pass
        {
            Name "RETRO_OUTLINE"
            Cull Front
            ZWrite On

            CGPROGRAM
            #pragma vertex vertOutline
            #pragma fragment fragOutline
            #pragma shader_feature_local _USE_OUTLINE
            #pragma shader_feature_local _PS1_JITTER

            #include "UnityCG.cginc"

            struct appdata
            {
                float4 vertex : POSITION;
                float3 normal : NORMAL;
            };

            struct v2f
            {
                float4 pos : SV_POSITION;
            };

            fixed4 _OutlineColor;
            float _OutlineWidth;
            float4 _SnapResolution;
            float _JitterStrength;

            v2f vertOutline (appdata v)
            {
                v2f o;
                #ifdef _USE_OUTLINE
                    float4 extruded = v.vertex + float4(normalize(v.normal) * _OutlineWidth, 0.0);
                    float4 clipPos = UnityObjectToClipPos(extruded);
                    #ifdef _PS1_JITTER
                        float4 snapped = clipPos;
                        snapped.xyz = clipPos.xyz / clipPos.w;
                        float2 res = max(_SnapResolution.xy, float2(32.0, 32.0));
                        snapped.xy = floor(res * snapped.xy) / res;
                        snapped.xyz *= clipPos.w;
                        clipPos = lerp(clipPos, snapped, _JitterStrength);
                    #endif
                    o.pos = clipPos;
                #else
                    // Collapse outline geometry when disabled
                    o.pos = float4(0, 0, 0, 0);
                #endif
                return o;
            }

            fixed4 fragOutline (v2f i) : SV_Target
            {
                #ifndef _USE_OUTLINE
                    discard;
                #endif
                return _OutlineColor;
            }
            ENDCG
        }
    }
    FallBack "Unlit/Texture"
}
