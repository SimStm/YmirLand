Shader "Hidden/SeamBlend"
{
    SubShader
    {
        PackageRequirements { "com.unity.render-pipelines.universal": "17.0" }
        Tags { "RenderPipeline" = "UniversalPipeline" }
        Pass
        {
            Name "Ids"
            ZTest LEqual ZWrite Off Offset 0, -20
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex V
            #pragma fragment F
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            float _SeamId, _SeamWidth;
            float4 V(float3 p : POSITION) : SV_POSITION { return TransformObjectToHClip(p); }
float2 F() : SV_Target { return float2(_SeamId, _SeamWidth); }
            ENDHLSL
        }
        Pass
        {
            Name "Blend"
            ZTest Always ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex V
            #pragma fragment F
            #pragma multi_compile_fragment _ SEAM_MS
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"
            #ifdef SEAM_MS
            Texture2DMS<float2> _SeamIds;
            float2 Id(float2 p) { return _SeamIds.Load(int2(clamp(p, 0, _ScreenParams.xy - 1)), 0); }
            #else
            Texture2D<float2> _SeamIds;
            float2 Id(float2 p) { return _SeamIds.Load(int3(clamp(p, 0, _ScreenParams.xy - 1), 0)); }
            #endif
            Texture2D<float> _SeamTiles; float4 _SeamSet;
            // One square per tile that holds a seam. The others shrink to a point, so the rest of the screen costs nothing.
            struct Square { float4 at : SV_POSITION; nointerpolation float reach : TEXCOORD0; };
            Square V(uint i : SV_VertexID)
            {
                uint2 count = uint2(_ScreenParams.xy + 15) / 16; uint tile = i / 6, k = i % 6; float2 c = float2(tile % count.x, tile / count.x), corner = float2(k == 1 || k == 2 || k == 4, k == 2 || k == 4 || k == 5); Square o; o.reach = _SeamTiles.Load(int3(c, 0));
                float2 p = min((c + corner) * 16, _ScreenParams.xy) / _ScreenParams.xy * 2 - 1;
                #if UNITY_UV_STARTS_AT_TOP
                p.y = -p.y;
                #endif
                o.at = o.reach > 0 ? float4(p, .5, 1) : float4(0, 0, 0, 1); return o;
            }
            float3 World(float2 p) { p = floor(clamp(p, 0, _ScreenParams.xy - 1)) + .5; return ComputeWorldSpacePosition(p * (_ScreenParams.zw - 1), LoadSceneDepth(p), UNITY_MATRIX_I_VP); }
            float Hash(float3 p) { p = frac(p * .1031); p += dot(p, p.zyx + 31.32); return frac((p.x + p.y) * p.z); }
            float Noise(float3 p) { float3 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); float4 a = float4(Hash(i), Hash(i + float3(1, 0, 0)), Hash(i + float3(0, 1, 0)), Hash(i + float3(1, 1, 0))), b = float4(Hash(i + float3(0, 0, 1)), Hash(i + float3(1, 0, 1)), Hash(i + float3(0, 1, 1)), Hash(i + 1)); a = lerp(a, b, f.z); a.xy = lerp(a.xy, a.zw, f.y); return lerp(a.x, a.y, f.x); }
            #define DIRS 8
            #define RINGS 5
            // Pixels from p to the first pixel of another mesh in a direction: from one that is known to be the same to one that should not be, or 1e5.
            float Edge(float2 p, float me, float2 dir, float same, float at)
            {
                if (Id(p + dir * at).x == me) return 1e5;
                [loop] for (int k = 0; k < 6 && at - same > .5; k++) { float m = .5 * (same + at); if (Id(p + dir * m).x == me) same = m; else at = m; } return at;
            }
            float4 F(Square i) : SV_Target
            {
                float2 p = i.at.xy; float4 color = LOAD_TEXTURE2D_X(_BlitTexture, p); float raw = LoadSceneDepth(p);
                #if UNITY_REVERSED_Z
                if (raw <= 0) discard;
                #else
                if (raw >= 1) discard;
                #endif
                float2 me = Id(p); float eye = LinearEyeDepth(raw, _ZBufferParams), scale = abs(UNITY_MATRIX_P._m11) * _ScreenParams.y * .5 / eye;
                // The other side may be the one that is marked: look as far as the widest seam allows.
                float most = me.x > 0 ? me.y : .5, reach = min(most * scale, i.reach); if (reach < 1.5) discard;
                // Rings from the inside out: the first one that meets another mesh ends the search, and the middle of what it met is the way to the seam.
                float turn = InterleavedGradientNoise(p, 0), best = 1e5, same = 0, at = 0; float2 dir = 0, first = 0;
                [loop] for (int n = 0; n < RINGS; n++)
                {
                    at = max(1, reach * pow((n + .75 + .25 * turn) / RINGS, 1.5)); float2 sum = 0;
                    [loop] for (int k = 0; k < DIRS; k++) { float a = (k + turn) * 6.2831853 / DIRS; float2 v = float2(cos(a), sin(a)); if (Id(p + v * at).x != me.x) { sum += v; first = v; } }
                    if (any(first)) { dir = dot(sum, sum) > .01 ? normalize(sum) : first; break; } same = at;
                }
                if (!any(first)) discard;
                best = Edge(p, me.x, dir, same, at); if (best > 9e4) { dir = first; best = Edge(p, me.x, dir, same, at); } if (best > 9e4) discard;
                float angle = atan2(dir.y, dir.x), part = 6.2831853 / DIRS;
                [loop] for (int g = 0; g < 3; g++) { part *= .45; float from = angle; [loop] for (int side = -1; side < 2; side += 2) { float a = from + side * part; float2 v = float2(cos(a), sin(a)); float s = Edge(p, me.x, v, same, best); if (s < best) { best = s; dir = v; angle = a; } } }
                float2 other = Id(p + dir * best); float width = me.x > 0 && other.x > 0 ? min(me.y, other.y) : max(me.y, other.y);
                float3 here = World(p), a0 = World(p + dir * max(best - 1.5, 0)), b0 = World(p + dir * (best + .5)); float pixel = 1 / scale;
                // Do they touch, or is one only in front of the other?
                float gap = distance(a0, b0), touch = saturate(2 - gap / (.06 * width + 3 * pixel));
                width *= lerp(1, .25 + 1.1 * Noise(here * 9) * .6 + 1.1 * Noise(here * 31) * .4, _SeamSet.x);
                float w = saturate(1 - distance(here, b0) / max(width, 1e-4)) * touch; if (_SeamSet.y == 1) return float4(w, me.x * 40 % 1, other.x * 40 % 1, 1);
                if (w <= 0) discard;
                float2 q = p + dir * (2 * best); if (Id(q).x != other.x || distance(World(q), b0) > 2.5 * width) q = p + dir * (best + 1);
                q = clamp(q, 0, _ScreenParams.xy - 1); if (_SeamSet.y == 2) return LOAD_TEXTURE2D_X(_BlitTexture, q); if (_SeamSet.y == 3) return color; return lerp(color, LOAD_TEXTURE2D_X(_BlitTexture, q), .5 * w * w * (3 - 2 * w));
            }
            ENDHLSL
        }
        // Only the tiles that the blend reads.
        Pass
        {
            Name "Copy"
            ZTest Always ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex V
            #pragma fragment F
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"
            Texture2D<float> _SeamTiles;
            // One square per tile that holds a seam. The others shrink to a point, so the rest of the screen costs nothing.
            struct Square { float4 at : SV_POSITION; nointerpolation float reach : TEXCOORD0; };
            Square V(uint i : SV_VertexID)
            {
                uint2 count = uint2(_ScreenParams.xy + 15) / 16; uint tile = i / 6, k = i % 6; float2 c = float2(tile % count.x, tile / count.x), corner = float2(k == 1 || k == 2 || k == 4, k == 2 || k == 4 || k == 5); Square o; o.reach = _SeamTiles.Load(int3(c, 0));
                float2 p = min((c + corner) * 16, _ScreenParams.xy) / _ScreenParams.xy * 2 - 1;
                #if UNITY_UV_STARTS_AT_TOP
                p.y = -p.y;
                #endif
                o.at = o.reach > 0 ? float4(p, .5, 1) : float4(0, 0, 0, 1); return o;
            }
            float4 F(Square i) : SV_Target { return LOAD_TEXTURE2D_X(_BlitTexture, i.at.xy); }
            ENDHLSL
        }
        Pass
        {
            Name "Tiles"
            ZTest Always ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex V
            #pragma fragment F
            #pragma multi_compile_fragment _ SEAM_MS
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #ifdef SEAM_MS
            Texture2DMS<float2> _SeamIds;
            float2 Id(float2 p) { return _SeamIds.Load(int2(clamp(p, 0, _ScreenParams.xy - 1)), 0); }
            #else
            Texture2D<float2> _SeamIds;
            float2 Id(float2 p) { return _SeamIds.Load(int3(clamp(p, 0, _ScreenParams.xy - 1), 0)); }
            #endif
            float4 V(uint i : SV_VertexID) : SV_POSITION { return float4(i == 1 ? 3 : -1, i == 2 ? 3 : -1, .5, 1); }
            // The reach in pixels when the tile holds more than one mesh, or 0.
            float F(float4 at : SV_POSITION) : SV_Target
            {
                float2 from = floor(at.xy) * 16, r = Id(from); float low = r.x, high = r.x, wide = 0, near = 1e9;
                [loop] for (int y = 0; y <= 16; y += 2) [loop] for (int x = 0; x <= 16; x += 2)
                {
                    float2 p = from + float2(x, y), i = Id(p); low = min(low, i.x); high = max(high, i.x);
                    if (i.x > 0) { wide = max(wide, i.y); near = min(near, LinearEyeDepth(LoadSceneDepth(min(p, _ScreenParams.xy - 1)), _ZBufferParams)); }
                }
                return low == high ? 0 : min(180, wide * abs(UNITY_MATRIX_P._m11) * _ScreenParams.y * .5 / near) + 1;
            }
            ENDHLSL
        }
        Pass
        {
            Name "Grow"
            ZTest Always ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex V
            #pragma fragment F
            Texture2D<float> _SeamTiles; float4 _SeamSet;
            float4 V(uint i : SV_VertexID) : SV_POSITION { return float4(i == 1 ? 3 : -1, i == 2 ? 3 : -1, .5, 1); }
            float F(float4 at : SV_POSITION) : SV_Target
            {
                int2 p = at.xy, way = _SeamSet.x < 1.5 ? int2(1, 0) : int2(0, 1); float most = 0;
                [loop] for (int i = -12; i <= 12; i++) { float r = _SeamTiles.Load(int3(p + way * i, 0)); if (r > (abs(i) - 1) * 16) most = max(most, r); }
                return most;
            }
            ENDHLSL
        }
    }
}
