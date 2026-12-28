// Hides the line where two meshes touch. Everything is decided in the world, not on the screen, so the blend stays still while the camera moves:
// the seam pixels are found, each pixel learns which one is the nearest in the world, and the picture is mirrored across the seam along the surfaces.
Shader "Hidden/SeamBlend"
{
    SubShader
    {
        PackageRequirements { "com.unity.render-pipelines.universal": "17.0" }
        Tags { "RenderPipeline" = "UniversalPipeline" }
        ZTest Always ZWrite Off Cull Off
        HLSLINCLUDE
        #pragma target 4.5
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
        #define TILE 16
        #define MOST 1.35 // The uneven edge reaches this many widths.
        #ifdef SEAM_MS
        Texture2DMS<float2> _SeamIds;
        float2 Id(float2 p) { return _SeamIds.Load(int2(clamp(p, 0, _ScreenParams.xy - 1)), 0); }
        #else
        Texture2D<float2> _SeamIds;
        float2 Id(float2 p) { return _SeamIds.Load(int3(clamp(p, 0, _ScreenParams.xy - 1), 0)); }
        #endif
        Texture2D<float> _SeamTiles; Texture2D<uint4> _SeamNear; Texture2D _SeamSource; float4 _SeamSet; // Unevenness, view of the parts, longest reach in pixels, step.
        uint Number(float2 id) { return (uint)(id.x * 255 + .5); }
        float Raw(float2 p) { return LoadSceneDepth(clamp(p, 0, _ScreenParams.xy - 1)); }
        float Eye(float raw) { return LinearEyeDepth(raw, _ZBufferParams); }
        float Scale(float eye) { return abs(UNITY_MATRIX_P._m11) * _ScreenParams.y * .5 / eye; } // Pixels per metre.
        float3 World(float2 p, float raw) { return ComputeWorldSpacePosition(p / _ScreenParams.xy, raw, UNITY_MATRIX_I_VP); }
        float3 Seen(float2 p) { p = floor(clamp(p, 0, _ScreenParams.xy - 1)) + .5; return World(p, Raw(p)); }
        float2 Screen(float3 w) { return ComputeNormalizedDeviceCoordinates(w, UNITY_MATRIX_VP) * _ScreenParams.xy; }

        // A seam: the pixel before it, the way to the pixel after it (right or up the rows), the depth, how much the surfaces touch (four levels), and the numbers of both meshes. Zero is no seam.
        struct Seam { float2 at, way; float raw, touch; uint before, after; };
        uint4 Pack(Seam s) { uint t = min(3, (uint)(s.touch * 4)); return uint4((uint)s.at.x | (s.way.y > .5 ? 0x8000u : 0u), (uint)s.at.y | (t & 1) << 15, f32tof16(s.raw) | (t >> 1) << 15, s.before | s.after << 8); }
        Seam Read(uint4 v) { Seam s; s.at = float2(v.xy & 0x7fffu) + .5; s.way = v.x & 0x8000u ? float2(0, 1) : float2(1, 0); s.raw = f16tof32(v.z & 0x7fffu); s.touch = ((v.y >> 15 | (v.z >> 15) << 1) + .5) / 3.5; s.before = v.w & 255; s.after = v.w >> 8; return s; }
        bool Has(uint4 v, uint id) { return v.w != 0 && ((v.w & 255) == id || (v.w >> 8) == id); }
        float3 Place(uint4 v) { Seam s = Read(v); return World(s.at + .5 * s.way, s.raw); }
        // The narrower of the two; ground that is not marked follows the mesh.
        float Width(float2 a, float2 b) { return a.x > 0 && b.x > 0 ? min(a.y, b.y) : max(a.y, b.y); }
        // One when the two surfaces meet there, zero when one only passes in front of the other. Each side is carried on to the seam in a straight line.
        // With MSAA the depth of an edge pixel is the nearest of its samples, which may be of the other mesh: there each side is read one pixel further from the seam, and only where all the samples are of one mesh.
        #ifdef SEAM_MS
        #define BACK 1
        bool Whole(float2 p, float id) { uint w, h, n; _SeamIds.GetDimensions(w, h, n); int2 c = clamp(p, 0, _ScreenParams.xy - 1); [loop] for (uint i = 0; i < n; i++) if (_SeamIds.Load(c, i).x != id) return false; return true; }
        #else
        #define BACK 0
        bool Whole(float2 p, float id) { return Id(p).x == id; }
        #endif
        float Touch(float2 at, float2 way, float2 a, float2 b, float width)
        {
            float2 p0 = at - BACK * way, p1 = at + (1 + BACK) * way; if (BACK && !(Whole(p0, a.x) && Whole(p1, b.x))) return 0;
            float z0 = Raw(p0), z1 = Raw(p1), y0 = Whole(p0 - way, a.x) ? Raw(p0 - way) : z0, y1 = Whole(p1 + way, b.x) ? Raw(p1 + way) : z1, eye = Eye(z0);
            float gap = min(abs(Eye(z0) - Eye(z1)), abs(Eye(max(z0 + (.5 + BACK) * (z0 - y0), 1e-6)) - Eye(max(z1 + (.5 + BACK) * (z1 - y1), 1e-6)))); return saturate(2 - gap / (.06 * width + 2 / Scale(eye)));
        }
        struct Square { float4 at : SV_POSITION; nointerpolation float reach : TEXCOORD0; };
        float4 Full(uint i : SV_VertexID) : SV_POSITION { return float4(i == 1 ? 3 : -1, i == 2 ? 3 : -1, .5, 1); }
        // One square per tile near a seam. The others shrink to a point, so the rest of the screen costs nothing.
        Square Tiles(uint i : SV_VertexID)
        {
            uint2 count = uint2(_ScreenParams.xy + TILE - 1) / TILE; uint tile = i / 6, k = i % 6; float2 c = float2(tile % count.x, tile / count.x), corner = float2(k == 1 || k == 2 || k == 4, k == 2 || k == 4 || k == 5); Square o; o.reach = _SeamTiles.Load(int3(c, 0));
            float2 p = min((c + corner) * TILE, _ScreenParams.xy) / _ScreenParams.xy * 2 - 1;
            #if UNITY_UV_STARTS_AT_TOP
            p.y = -p.y;
            #endif
            o.at = o.reach > 0 ? float4(p, .5, 1) : float4(0, 0, 0, 1); return o;
        }
        ENDHLSL
        Pass
        {
            Name "Ids"
            ZTest LEqual Cull Back Offset 0, -20
            HLSLPROGRAM
            #pragma vertex V
            #pragma fragment F
            float _SeamId, _SeamWidth;
            float4 V(float3 p : POSITION) : SV_POSITION { return TransformObjectToHClip(p); }
            float2 F() : SV_Target { return float2(_SeamId, _SeamWidth); }
            ENDHLSL
        }
        // Half size: the first true contact in each square of two by two pixels.
        Pass
        {
            Name "Find"
            HLSLPROGRAM
            #pragma vertex Full
            #pragma fragment F
            #pragma multi_compile_fragment _ SEAM_MS
            uint4 F(float4 at : SV_POSITION) : SV_Target
            {
                float2 p = floor(at.xy) * 2 + .5, a = Id(p), b = Id(p + float2(1, 0)), c = Id(p + float2(0, 1)), d = Id(p + 1), e = Id(p + float2(2, 0)), f = Id(p + float2(0, 2)), g = Id(p + float2(2, 1)), h = Id(p + float2(1, 2));
                if (a.x == b.x && a.x == c.x && a.x == d.x && a.x == e.x && a.x == f.x && a.x == g.x && a.x == h.x) return 0;
                float4 from[8] = { float4(0, 0, 1, 0), float4(0, 0, 0, 1), float4(1, 0, 0, 1), float4(0, 1, 1, 0), float4(1, 0, 1, 0), float4(0, 1, 0, 1), float4(1, 1, 1, 0), float4(1, 1, 0, 1) }; float4 ids[8] = { float4(a, b), float4(a, c), float4(b, d), float4(c, d), float4(b, e), float4(c, f), float4(d, g), float4(d, h) };
                [loop] for (int i = 0; i < 8; i++) if (ids[i].x != ids[i].z)
                {
                    Seam s; s.at = p + from[i].xy; s.way = from[i].zw; if (any(s.at + s.way >= _ScreenParams.xy)) continue; s.touch = Touch(s.at, s.way, ids[i].xy, ids[i].zw, Width(ids[i].xy, ids[i].zw)); if (s.touch <= 0) continue;
                    s.raw = Raw(s.at); s.before = Number(ids[i].xy); s.after = Number(ids[i].zw); return Pack(s);
                }
                return 0;
            }
            ENDHLSL
        }
        // How far the seams of each tile reach, in pixels.
        Pass
        {
            Name "Tiles"
            HLSLPROGRAM
            #pragma vertex Full
            #pragma fragment F
            #pragma multi_compile_fragment _ SEAM_MS
            float F(float4 at : SV_POSITION) : SV_Target
            {
                int2 from = int2(at.xy) * (TILE / 2); float most = 0;
                [loop] for (int y = 0; y < TILE / 2; y++) [loop] for (int x = 0; x < TILE / 2; x++)
                {
                    uint4 v = _SeamNear.Load(int3(from + int2(x, y), 0)); if (v.w == 0) continue;
                    Seam s = Read(v); float wide = MOST * Width(Id(s.at), Id(s.at + s.way)), eye = Eye(s.raw); most = max(most, wide * Scale(max(eye - wide, .5 * eye)));
                }
                return most > 0 ? min(most, _SeamSet.z) + 2 : 0;
            }
            ENDHLSL
        }
        Pass
        {
            Name "Grow"
            HLSLPROGRAM
            #pragma vertex Full
            #pragma fragment F
            float F(float4 at : SV_POSITION) : SV_Target
            {
                int2 p = at.xy, way = _SeamSet.w < 1.5 ? int2(1, 0) : int2(0, 1); float most = 0; int n = ceil(_SeamSet.z / TILE) + 1;
                [loop] for (int i = -n; i <= n; i++) { float r = _SeamTiles.Load(int3(p + way * i, 0)); if (r > (abs(i) - 1) * TILE) most = max(most, r); }
                return most;
            }
            ENDHLSL
        }
        // Half size: each pixel asks its neighbours, first far and then near, which seam they know, and keeps the nearest in the world that belongs to its own mesh.
        Pass
        {
            Name "Spread"
            HLSLPROGRAM
            #pragma vertex Tiles
            #pragma fragment F
            #pragma multi_compile_fragment _ SEAM_MS
            uint4 F(Square i) : SV_Target
            {
                int2 h = i.at.xy; int step = _SeamSet.w; uint4 best = _SeamNear.Load(int3(h, 0)); if (step > i.reach * .5) return best;
                float2 p = h * 2 + .5; uint me = Number(Id(p)); float3 here = World(p, Raw(p)); float least = 1e9; if (Has(best, me)) { float3 v = Place(best) - here; least = dot(v, v); } else best = 0;
                [loop] for (uint k = 0; k < 9; k++) if (k != 4)
                {
                    uint4 o = _SeamNear.Load(int3(h + step * (int2(k % 3, k / 3) - 1), 0)); if (!Has(o, me)) continue; float3 v = Place(o) - here; float d = dot(v, v); if (d < least) { least = d; best = o; }
                }
                return best;
            }
            ENDHLSL
        }
        Pass
        {
            Name "Copy"
            HLSLPROGRAM
            #pragma vertex Tiles
            #pragma fragment F
            float4 F(Square i) : SV_Target { return _SeamSource.Load(int3(i.at.xy, 0)); }
            ENDHLSL
        }
        Pass
        {
            Name "Blend"
            HLSLPROGRAM
            #pragma vertex Tiles
            #pragma fragment F
            #pragma multi_compile_fragment _ SEAM_MS
            float Hash(float3 p) { p = frac(p * .1031); p += dot(p, p.zyx + 31.32); return frac((p.x + p.y) * p.z); }
            float Noise(float3 p) { float3 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); float4 a = float4(Hash(i), Hash(i + float3(1, 0, 0)), Hash(i + float3(0, 1, 0)), Hash(i + float3(1, 1, 0))), b = float4(Hash(i + float3(0, 0, 1)), Hash(i + float3(1, 0, 1)), Hash(i + float3(0, 1, 1)), Hash(i + 1)); a = lerp(a, b, f.z); a.xy = lerp(a.xy, a.zw, f.y); return lerp(a.x, a.y, f.x); }
            // Colours are mixed in this scale, near to what the eye sees. In plain light the brighter mesh would win.
            float3 Soft(float3 c) { return sqrt(max(c, 0)); }
            // The picture of the other mesh across one seam (rgb, soft), and how much of it this pixel takes (a, one half at the seam).
            float4 Across(uint4 v, float2 p, float3 here, uint me)
            {
                Seam s = Read(v); float width = Width(Id(s.at), Id(s.at + s.way)), pixel = 1 / Scale(Eye(s.raw));
                // The seam as a straight line: the seams that two pixels further along know give its way, and take out the steps of the pixels.
                float3 seam = Place(v), foot = seam; float2 to = s.at + .5 * s.way - p; float least = distance(seam, here), away = length(to); if (least > MOST * width) return 0; to = away > 3 ? to / away : (s.before == me ? s.way : -s.way);
                float2 along = float2(-to.y, to.x) * max(6, .5 * away); uint4 l = _SeamNear.Load(int3((p + along) * .5, 0)), r = _SeamNear.Load(int3((p - along) * .5, 0));
                bool okL = Has(l, s.before) && Has(l, s.after), okR = Has(r, s.before) && Has(r, s.after); float3 sl = okL ? Place(l) : seam, sr = okR ? Place(r) : seam, line3 = sl - sr; float size = length(line3);
                if (size > pixel) { line3 /= size; float3 middle = (sl + sr + seam) / 3, on = middle + line3 * dot(here - middle, line3); foot = lerp(on, seam, smoothstep(.5, 1, distance(on, seam) / (least + 3 * pixel))); }
                else line3 = normalize(cross(here - seam + 1e-5, GetWorldSpaceViewDir(seam)));
                float d = distance(here, foot), reach = min(width, _SeamSet.z * pixel / MOST) * lerp(1, .25 + .66 * Noise(here * 2.2 / width) + .44 * Noise(here * 7.7 / width), _SeamSet.x); if (d >= reach) return 0;
                // The mirror: as far from the seam as this pixel, at a right angle to it, on the surface of the other mesh. What hides that place, or lies far behind it, is not the mirror: then the search comes back to the seam.
                uint other = s.before == me ? s.after : s.before; float2 f = Screen(foot), t = (Screen(foot + line3 * 8 * pixel) - f) / 8, n = normalize(float2(-t.y, t.x) + 1e-5); if (dot(n, to) < 0) n = -n;
                float2 q = f + n * max(1.5, distance(f, p)); float most = d + .5 * width + 4 * pixel; float3 u;
                [unroll] for (int m = 0; m < 2; m++) { u = Seen(q) - foot; if (Number(Id(q)) == other && dot(u, u) < most * most) { u -= line3 * dot(u, line3); q = Screen(foot + normalize(u + 1e-6) * d); } else q = f + n * max(1.5, .5 * distance(f, q)); }
                u = Seen(q) - foot; if (Number(Id(q)) != other || dot(u, u) >= most * most) { q = f + n * 1.5; u = Seen(q) - foot; if (Number(Id(q)) != other || dot(u, u) >= most * most) return 0; }
                // Two surfaces that go on into each other take the whole width, a corner of ninety degrees takes two thirds: there the eye expects an edge.
                float3 own = here - foot; own -= line3 * dot(own, line3); u -= line3 * dot(u, line3); reach *= lerp(1, .67, saturate(1 + dot(normalize(own + 1e-6), normalize(u + 1e-6)))); float w = saturate(1 - d / max(reach, 1e-4)); if (w <= 0) return 0;
                w *= (s.touch + (okL ? Read(l).touch : s.touch) + (okR ? Read(r).touch : s.touch)) / 3;
                // Further from the seam the mirror gets softer: the mean of five places. One place alone would shimmer when it moves by part of a pixel.
                // A smooth read mixes four pixels: beside something nearer to the camera only the pixel itself is read.
                float4 z = GATHER_RED_TEXTURE2D_X(_CameraDepthTexture, sampler_PointClamp, q / _ScreenParams.xy); float close = Eye(max(max(z.x, z.y), max(z.z, z.w))), far = Eye(min(min(z.x, z.y), min(z.z, z.w))), deep = .5 * width + 4 * pixel, spread = .12 * d / pixel;
                bool edge = far - close > deep; float4 sum = float4(Soft(edge ? _SeamSource.Load(int3(q, 0)).rgb : _SeamSource.SampleLevel(sampler_LinearClamp, q / _ScreenParams.xy, 0).rgb), 1);
                [branch] if (spread > .7)
                {
                    float at = Eye(Raw(q)); float2 step1 = t * spread, step2 = (q - f) * .12;
                    [loop] for (int k = 0; k < 4; k++) { float2 o = q + (k & 1 ? -1 : 1) * (k < 2 ? step1 : step2); if (Number(Id(o)) == other && (!edge || abs(Eye(Raw(o)) - at) < deep)) sum += float4(Soft(_SeamSource.Load(int3(o, 0)).rgb), 1); }
                }
                return float4(sum.rgb / sum.a, .5 * w * w * (2 - w));
            }
            float4 F(Square i) : SV_Target
            {
                float2 p = i.at.xy; uint me = Number(Id(p)); float3 here = World(p, Raw(p));
                // The nearest seam that the four half size pixels around know.
                int2 h = int2(p) / 2, side = (int2(p) & 1) * 2 - 1; uint4 best = 0, next = 0; float least = 1e9, second = 1e9; uint k;
                [unroll] for (k = 0; k < 4; k++) { uint4 o = _SeamNear.Load(int3(h + side * int2(k & 1, k >> 1), 0)); if (Has(o, me)) { float3 v = Place(o) - here; float d = dot(v, v); if (d < least) { least = d; best = o; } } }
                if (best.w == 0) discard; Seam s = Read(best); float width = Width(Id(s.at), Id(s.at + s.way)), scale = Scale(Eye(s.raw)); if (least > MOST * MOST * width * width) discard; least = sqrt(least);
                float4 color = _SeamSource.Load(int3(p, 0)), one = Across(best, p, here, me); float3 soft = Soft(color.rgb), mixed = lerp(soft, one.rgb, one.a);
                // Halfway between two seams the nearest one changes. What the pixels a little further know is the other one, and both are mixed there, so no line shows; so do three meshes in one corner.
                float r = clamp(.15 * width * scale, 3, 32), near = r / scale; float3 aim = normalize(Place(best) - here + 1e-6);
                [unroll] for (k = 0; k < 4; k++) { uint4 o = _SeamNear.Load(int3((p + r * (float2(k & 1, k >> 1) * 2 - 1)) * .5, 0)); if (!Has(o, me)) continue; float3 v = Place(o) - here; float d = length(v); if (d < second && (o.w != best.w || dot(v, aim) < .8 * d)) { second = d; next = o; } }
                float both = .5 * saturate(1 - (second - least) / near);
                [branch] if (both > .01) { float4 two = Across(next, p, here, me); mixed = lerp(mixed, lerp(soft, two.rgb, two.a), both); one.a = lerp(one.a, two.a, both); }
                if (_SeamSet.y == 1) return float4(one.a * 2, both * 2, frac(me * .37), 1); if (_SeamSet.y == 2) return float4(one.rgb * one.rgb, 1);
                return float4(mixed * mixed, color.a);
            }
            ENDHLSL
        }
    }
}
