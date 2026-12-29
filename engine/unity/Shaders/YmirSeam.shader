// Hides the line where two meshes touch. Everything is decided in the world, not on the screen, so the blend stays still while the camera moves:
// the seam pixels are found, each pixel learns which one is the nearest in the world, and the picture is mirrored across the seam along the surfaces.
// One shader for Built-in, URP and HDRP: it uses nothing of a pipeline, YmirSeamDraw gives it the matrices. Positions are relative to the camera.
Shader "Hidden/YmirLand/Seam"
{
    SubShader
    {
        ZTest Always ZWrite Off Cull Off
        HLSLINCLUDE
        #pragma target 4.5
        #if defined(SHADER_API_GLCORE) || defined(SHADER_API_GLES3)
        #define SEAM_GL
        #endif
        #ifdef SEAM_ARRAY
        Texture2DArray<float> _CameraDepthTexture; float Deep(int2 p) { return _CameraDepthTexture.Load(int4(p, 0, 0)); }
        #else
        Texture2D<float> _CameraDepthTexture; float Deep(int2 p) { return _CameraDepthTexture.Load(int3(p, 0)); }
        #endif
        SamplerState seam_linear_clamp_sampler;
        float4x4 unity_ObjectToWorld, _SeamVP; float3 _SeamEye; float4 _SeamSize; float2 _SeamZ; // Size in pixels and pixels of one metre at one metre; from the stored depth to 1 / metres.
        #define TILE 16
        #define MOST 1.35 // The uneven edge reaches this many widths.
        #ifdef SEAM_MS
        Texture2DMS<float2> _SeamIds;
        float2 Id(float2 p) { return _SeamIds.Load(int2(clamp(p, 0, _SeamSize.xy - 1)), 0); }
        #else
        Texture2D<float2> _SeamIds;
        float2 Id(float2 p) { return _SeamIds.Load(int3(clamp(p, 0, _SeamSize.xy - 1), 0)); }
        #endif
        Texture2D<float> _SeamTiles; Texture2D<uint4> _SeamNear; Texture2D _SeamCopy; float4 _SeamSet; // Unevenness, the height below which no contact counts (from the camera), longest reach in pixels, step.
        uint Number(float2 id) { return (uint)(id.x * 255 + .5); }
        // Depth is kept as 1 / metres: straight on the screen, as exact far away as near, and the same in every graphics API.
        float Inverse(float2 p) { return Deep(clamp(p, 0, _SeamSize.xy - 1)) * _SeamZ.x + _SeamZ.y; }
        float Eye(float inverse) { return 1 / max(inverse, 1e-6); }
        float Scale(float eye) { return _SeamSize.z / eye; } // Pixels per metre.
        float2 Turn(float2 v) {
            #ifndef SEAM_GL
            v.y = -v.y;
            #endif
            return v; }
        float3 _SeamRay, _SeamRayX, _SeamRayY; // From the camera through the first corner of the picture, and one pixel further each way, all one metre deep.
        float3 World(float2 p, float inverse) { return (_SeamRay + p.x * _SeamRayX + p.y * _SeamRayY) / inverse; }
        float3 Seen(float2 p) { p = floor(clamp(p, 0, _SeamSize.xy - 1)) + .5; return World(p, Inverse(p)); }
        float2 Screen(float3 w) { float4 c = mul(_SeamVP, float4(w, 1)); return (Turn(c.xy / c.w) * .5 + .5) * _SeamSize.xy; }

        // A seam: the pixel before it, the way to the pixel after it (right or up the rows), the depth (1 / metres), how much the surfaces touch (64 levels: with few of them the blend jumps while the camera moves), and the numbers of both meshes. Zero is no seam.
        struct Seam { float2 at, way; float inverse, touch; uint before, after; };
        uint4 Pack(Seam s) { uint t = min(63, (uint)(s.touch * 64)); return uint4((uint)s.at.x | (t & 3) << 13 | (s.way.y > .5 ? 0x8000u : 0u), (uint)s.at.y | (t >> 2 & 7) << 13, f32tof16(s.inverse) | (t >> 5) << 15, s.before | s.after << 8); }
        Seam Read(uint4 v) { Seam s; s.at = float2(v.xy & 0x1fffu) + .5; s.way = v.x & 0x8000u ? float2(0, 1) : float2(1, 0); s.inverse = f16tof32(v.z & 0x7fffu); s.touch = ((v.x >> 13 & 3) | (v.y >> 13) << 2 | (v.z >> 15) << 5) / 63.; s.before = v.w & 255; s.after = v.w >> 8; return s; }
        bool Has(uint4 v, uint id) { return v.w != 0 && ((v.w & 255) == id || (v.w >> 8) == id); }
        float3 Place(uint4 v) { Seam s = Read(v); return World(s.at + .5 * s.way, s.inverse); }
        // The narrower of the two; ground that is not marked follows the mesh.
        float Width(float2 a, float2 b) { return a.x > 0 && b.x > 0 ? min(a.y, b.y) : max(a.y, b.y); }
        // One when the two surfaces meet there, zero when one only passes in front of the other. Each side is carried on to the seam in a straight line; what it bends counts as a gap, or the outline of a round rock would seem to touch the ground far behind it.
        // With MSAA the depth of an edge pixel is the nearest of its samples, which may be of the other mesh: there each side is read one pixel further from the seam, and only where all the samples are of one mesh.
        #ifdef SEAM_MS
        #define BACK 1
        bool Whole(float2 p, float id) { uint w, h, n; _SeamIds.GetDimensions(w, h, n); int2 c = clamp(p, 0, _SeamSize.xy - 1); [loop] for (uint i = 0; i < n; i++) if (_SeamIds.Load(c, i).x != id) return false; return true; }
        #else
        #define BACK 0
        bool Whole(float2 p, float id) { return Id(p).x == id; }
        #endif
        float Touch(float2 at, float2 way, float2 a, float2 b, float width)
        {
            float2 p0 = at - BACK * way, p1 = at + (1 + BACK) * way; if (BACK && !(Whole(p0, a.x) && Whole(p1, b.x))) return 0;
            float z0 = Inverse(p0), z1 = Inverse(p1), y0 = Whole(p0 - way, a.x) ? Inverse(p0 - way) : z0, y1 = Whole(p1 + way, b.x) ? Inverse(p1 + way) : z1, eye = Eye(z0);
            float x0 = Whole(p0 - 2 * way, a.x) ? Inverse(p0 - 2 * way) : 2 * y0 - z0, x1 = Whole(p1 + 2 * way, b.x) ? Inverse(p1 + 2 * way) : 2 * y1 - z1, bend = 2 * (abs(z0 - 2 * y0 + x0) + abs(z1 - 2 * y1 + x1)) * eye * eye;
            float gap = min(abs(Eye(z0) - Eye(z1)), abs(Eye(z0 + (.5 + BACK) * (z0 - y0)) - Eye(z1 + (.5 + BACK) * (z1 - y1))) + bend); return saturate(2 - gap / (.06 * width + 2 / Scale(eye)));
        }
        struct Square { float4 at : SV_POSITION; nointerpolation float reach : TEXCOORD0; };
        float4 Full(uint i : SV_VertexID) : SV_POSITION { return float4(i == 1 ? 3 : -1, i == 2 ? 3 : -1, .5, 1); }
        // One square per tile near a seam. The others shrink to a point, so the rest of the screen costs nothing.
        Square Tiles(uint i : SV_VertexID)
        {
            uint2 count = uint2(_SeamSize.xy + TILE - 1) / TILE; uint tile = i / 6, k = i % 6; float2 c = float2(tile % count.x, tile / count.x), corner = float2(k == 1 || k == 2 || k == 4, k == 2 || k == 4 || k == 5); Square o; o.reach = _SeamTiles.Load(int3(c, 0));
            float2 p = min((c + corner) * TILE, _SeamSize.xy) / _SeamSize.xy * 2 - 1;
            o.at = o.reach > 0 ? float4(Turn(p), .5, 1) : float4(0, 0, 0, 1); return o;
        }
        // The pipeline rounds its positions in another way. Without this step towards the camera, one part in twenty thousand, single pixels lose the depth test and look like a seam.
        float _SeamId, _SeamWidth;
        float4 Mesh(float4 p : POSITION) : SV_POSITION { return mul(_SeamVP, float4((mul(unity_ObjectToWorld, float4(p.xyz, 1)).xyz - _SeamEye) * .99995, 1)); }
        ENDHLSL
        Pass
        {
            Name "Ids"
            ZTest LEqual Cull Back Offset 0, -20
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #pragma vertex Mesh
            #pragma fragment F
            float2 F() : SV_Target { return float2(_SeamId, _SeamWidth); }
            ENDHLSL
        }
        // Half size: the first true contact in each square of two by two pixels.
        Pass
        {
            Name "Find"
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #pragma vertex Full
            #pragma fragment F
            #pragma multi_compile_fragment _ SEAM_MS
            #pragma multi_compile_fragment _ SEAM_ARRAY
            uint4 F(float4 at : SV_POSITION) : SV_Target
            {
                float2 p = floor(at.xy) * 2 + .5, a = Id(p), b = Id(p + float2(1, 0)), c = Id(p + float2(0, 1)), d = Id(p + 1), e = Id(p + float2(2, 0)), f = Id(p + float2(0, 2)), g = Id(p + float2(2, 1)), h = Id(p + float2(1, 2));
                if (a.x == b.x && a.x == c.x && a.x == d.x && a.x == e.x && a.x == f.x && a.x == g.x && a.x == h.x) return 0;
                float4 from[8] = { float4(0, 0, 1, 0), float4(0, 0, 0, 1), float4(1, 0, 0, 1), float4(0, 1, 1, 0), float4(1, 0, 1, 0), float4(0, 1, 0, 1), float4(1, 1, 1, 0), float4(1, 1, 0, 1) }; float4 ids[8] = { float4(a, b), float4(a, c), float4(b, d), float4(c, d), float4(b, e), float4(c, f), float4(d, g), float4(d, h) };
                [loop] for (int i = 0; i < 8; i++) if (ids[i].x != ids[i].z)
                {
                    Seam s; s.at = p + from[i].xy; s.way = from[i].zw; if (any(s.at + s.way >= _SeamSize.xy)) continue; s.touch = Touch(s.at, s.way, ids[i].xy, ids[i].zw, Width(ids[i].xy, ids[i].zw)); if (s.touch <= 0) continue;
                    s.inverse = Inverse(s.at); s.touch *= saturate((World(s.at + .5 * s.way, s.inverse).y - _SeamSet.y) / (.12 * Width(ids[i].xy, ids[i].zw))); if (s.touch <= 0) continue; s.before = Number(ids[i].xy); s.after = Number(ids[i].zw); return Pack(s);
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
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #pragma vertex Full
            #pragma fragment F
            #pragma multi_compile_fragment _ SEAM_MS
            #pragma multi_compile_fragment _ SEAM_ARRAY
            float F(float4 at : SV_POSITION) : SV_Target
            {
                int2 from = int2(at.xy) * (TILE / 2); float most = 0;
                [loop] for (int y = 0; y < TILE / 2; y++) [loop] for (int x = 0; x < TILE / 2; x++)
                {
                    uint4 v = _SeamNear.Load(int3(from + int2(x, y), 0)); if (v.w == 0) continue;
                    Seam s = Read(v); float wide = MOST * Width(Id(s.at), Id(s.at + s.way)), eye = Eye(s.inverse); most = max(most, wide * Scale(max(eye - wide, .5 * eye)));
                }
                return most > 0 ? min(most, _SeamSet.z) + 2 : 0;
            }
            ENDHLSL
        }
        Pass
        {
            Name "Grow"
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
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
        // Quarter size: one of the four contacts, the nearest that belongs to the mesh of this place.
        Pass
        {
            Name "Gather"
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #pragma vertex Tiles
            #pragma fragment F
            #pragma multi_compile_fragment _ SEAM_MS
            #pragma multi_compile_fragment _ SEAM_ARRAY
            uint4 F(Square i) : SV_Target
            {
                int2 q = i.at.xy; float2 p = q * 4 + 1.5; uint me = Number(Id(p)); float3 here = World(p, Inverse(p)); float least = 1e9; uint4 best = 0;
                [unroll] for (uint k = 0; k < 4; k++) { uint4 o = _SeamNear.Load(int3(q * 2 + int2(k & 1, k >> 1), 0)); if (!Has(o, me)) continue; float3 v = Place(o) - here; float d = dot(v, v); if (d < least) { least = d; best = o; } }
                return best;
            }
            ENDHLSL
        }
        // Quarter size: each pixel asks its neighbours, first far and then near, which seam they know, and keeps the nearest in the world that belongs to its own mesh.
        Pass
        {
            Name "Spread"
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #pragma vertex Tiles
            #pragma fragment F
            #pragma multi_compile_fragment _ SEAM_MS
            #pragma multi_compile_fragment _ SEAM_ARRAY
            uint4 F(Square i) : SV_Target
            {
                int2 h = i.at.xy; int step = _SeamSet.w; uint4 best = _SeamNear.Load(int3(h, 0)); if (step > i.reach * .25) return best;
                float2 p = h * 4 + 1.5; uint me = Number(Id(p)); float3 here = World(p, Inverse(p)); float least = 1e9; if (Has(best, me)) { float3 v = Place(best) - here; least = dot(v, v); } else best = 0;
                [loop] for (uint k = 0; k < 9; k++) if (k != 4)
                {
                    uint4 o = _SeamNear.Load(int3(h + step * (int2(k % 3, k / 3) - 1), 0)); if (!Has(o, me)) continue; float3 v = Place(o) - here; float d = dot(v, v); if (d < least) { least = d; best = o; }
                }
                return best;
            }
            ENDHLSL
        }
        // Back to half size: the best that the four places around know. The quarter size kept one contact of four, so the nearest is then looked for among those beside it: without this step the ends of a contact blink.
        Pass
        {
            Name "Settle"
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #pragma vertex Tiles
            #pragma fragment F
            #pragma multi_compile_fragment _ SEAM_MS
            #pragma multi_compile_fragment _ SEAM_ARRAY
            Texture2D<uint4> _SeamFar;
            uint4 F(Square i) : SV_Target
            {
                int2 h = i.at.xy; float2 p = h * 2 + .5; uint me = Number(Id(p)); float3 here = World(p, Inverse(p)); float least = 1e9; uint4 best = 0; uint k;
                [loop] for (k = 0; k < 4; k++) { uint4 o = _SeamFar.Load(int3((h >> 1) + (h & 1) - 1 + int2(k & 1, k >> 1), 0)); if (!Has(o, me)) continue; float3 v = Place(o) - here; float d = dot(v, v); if (d < least) { least = d; best = o; } }
                uint4 own = _SeamNear.Load(int3(h, 0)); if (Has(own, me)) { float3 v = Place(own) - here; float d = dot(v, v); if (d < least) best = own; }
                if (best.w == 0) return 0;
                int2 at = int2(best.xy & 0x1fffu) >> 1; least = 1e9;
                [loop] for (k = 0; k < 9; k++) { uint4 o = _SeamNear.Load(int3(at + int2(k % 3, k / 3) - 1, 0)); if (!Has(o, me)) continue; float3 v = Place(o) - here; float d = dot(v, v); if (d < least) { least = d; best = o; } }
                return best;
            }
            ENDHLSL
        }
        Pass
        {
            Name "Copy"
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #pragma vertex Tiles
            #pragma fragment F
            #pragma multi_compile_fragment _ SEAM_ARRAY
            #pragma multi_compile_fragment _ SEAM_SOURCE_MS
            #if defined(SEAM_ARRAY) && defined(SEAM_SOURCE_MS)
            Texture2DMSArray<float4> _SeamSource;
            float4 F(Square i) : SV_Target { uint w, h, d, n; _SeamSource.GetDimensions(w, h, d, n); float4 sum = 0; [loop] for (uint k = 0; k < n; k++) sum += _SeamSource.Load(int3(i.at.xy, 0), k); return sum / n; }
            #elif defined(SEAM_SOURCE_MS)
            Texture2DMS<float4> _SeamSource;
            float4 F(Square i) : SV_Target { uint w, h, n; _SeamSource.GetDimensions(w, h, n); float4 sum = 0; [loop] for (uint k = 0; k < n; k++) sum += _SeamSource.Load(int2(i.at.xy), k); return sum / n; }
            #elif defined(SEAM_ARRAY)
            Texture2DArray _SeamSource;
            float4 F(Square i) : SV_Target { return _SeamSource.Load(int4(i.at.xy, 0, 0)); }
            #else
            Texture2D _SeamSource;
            float4 F(Square i) : SV_Target { return _SeamSource.Load(int3(i.at.xy, 0)); }
            #endif
            ENDHLSL
        }
        Pass
        {
            Name "Blend"
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #pragma vertex Tiles
            #pragma fragment F
            #pragma multi_compile_fragment _ SEAM_MS
            #pragma multi_compile_fragment _ SEAM_ARRAY
            // Waves bent by waves: uneven enough for an edge, and a third of the work of a true noise.
            float Noise(float3 p) { float3 q = sin(p * 2.3 + 1.7 * sin(p.zxy * 1.9 + float3(0, 1.3, 2.1))); return saturate(.5 + .45 * (q.x * q.y + q.z * .6)); }
            // Colours are mixed in this scale, near to what the eye sees. In plain light the brighter mesh would win.
            #ifdef UNITY_COLORSPACE_GAMMA
            float3 Soft(float3 c) { return c; } float3 Hard(float3 c) { return c; }
            #else
            float3 Soft(float3 c) { return sqrt(max(c, 0)); } float3 Hard(float3 c) { return c * c; }
            #endif
            // The picture of the other mesh across one seam (rgb, soft), and how much of it this pixel takes (a, one half at the seam).
            float4 Across(uint4 v, float2 p, float3 here, uint me)
            {
                Seam s = Read(v); float width = Width(Id(s.at), Id(s.at + s.way)), pixel = 1 / Scale(Eye(s.inverse));
                // The seam as a straight line: the seams that two pixels further along know give its way, and take out the steps of the pixels. Too near to each other they would turn the line with every step of the camera; a small mesh has only a short line. A true curve is followed, a step of one pixel is not.
                float3 seam = Place(v), foot = seam; float2 to = s.at + .5 * s.way - p; float least = distance(seam, here), away = length(to); if (least > MOST * width) return 0; to = away > 3 ? to / away : (s.before == me ? s.way : -s.way);
                float apart = max(clamp(width / pixel, 6, _SeamSize.y / 30), .5 * away); float3 sl = seam, sr = seam, line3 = 0; float size = 0, touch = s.touch * 2;
                // Right beside the seam the way to it is only known as across or up, so the line may lie the other way: then that one is asked too.
                [loop] for (int turn = 0; turn < 2 && size < .5 * apart * pixel; turn++)
                {
                    float2 along = (turn ? to : float2(-to.y, to.x)) * apart; uint4 l = _SeamNear.Load(int3((p + along) * .5, 0)), r = _SeamNear.Load(int3((p - along) * .5, 0)); if (!(Has(l, s.before) && Has(l, s.after))) l = v; if (!(Has(r, s.before) && Has(r, s.after))) r = v;
                    float3 pl = Place(l), pr = Place(r); float wide = distance(pl, pr); if (wide > size) { size = wide; sl = pl; sr = pr; line3 = pl - pr; touch = Read(l).touch + Read(r).touch; }
                }
                if (size > pixel) { line3 /= size; float3 middle = sl + line3 * dot(seam - sl, line3), bow = seam - middle; middle += bow * lerp(.33, 1, smoothstep(1, 3, length(bow) / pixel)); float3 on = middle + line3 * dot(here - middle, line3); foot = lerp(on, seam, smoothstep(.5, 1, distance(on, seam) / (least + 3 * pixel))); }
                else line3 = normalize(cross(here - seam + 1e-5, -seam));
                float d = distance(here, foot), reach = min(width, _SeamSet.z * pixel / MOST) * lerp(1, .25 + .66 * Noise((here + _SeamEye) * 2.2 / width) + .44 * Noise((here + _SeamEye) * 7.7 / width), _SeamSet.x); if (d >= reach) return 0;
                // The mirror: as far from the seam as this pixel, at a right angle to it, on the surface of the other mesh. What hides that place, or lies far behind it, is not the mirror: then the search comes back to the seam.
                uint other = s.before == me ? s.after : s.before; float2 f = Screen(foot), t = (Screen(foot + line3 * 8 * pixel) - f) / 8, n = normalize(float2(-t.y, t.x) + 1e-5); if (dot(n, to) < 0) n = -n;
                float2 q = f + n * max(1.5, distance(f, p)); float most = d + .5 * width + 4 * pixel; float3 u;
                [unroll] for (int m = 0; m < 2; m++) { u = Seen(q) - foot; if (Number(Id(q)) == other && dot(u, u) < most * most) { u -= line3 * dot(u, line3); q = Screen(foot + normalize(u + 1e-6) * d); } else q = f + n * max(1.5, .5 * distance(f, q)); }
                u = Seen(q) - foot; if (Number(Id(q)) != other || dot(u, u) >= most * most) { q = f + n * 1.5; u = Seen(q) - foot; if (Number(Id(q)) != other || dot(u, u) >= most * most) return 0; }
                // Two surfaces that go on into each other take the whole width, a corner of ninety degrees takes two thirds: there the eye expects an edge.
                float3 own = here - foot; own -= line3 * dot(own, line3); u -= line3 * dot(u, line3); reach *= lerp(1, .67, saturate(1 + dot(normalize(own + 1e-6), normalize(u + 1e-6)))); float w = saturate(1 - d / max(reach, 1e-4)); if (w <= 0) return 0;
                w *= (s.touch + touch) / 3;
                // A contact counts by how much of its line is there: a lone pixel at the outline of a mesh comes and goes. And it counts less towards the edge of the screen, so nothing is left to lose when it, or its mirror, goes out.
                float2 rim = min(min(f, _SeamSize.xy - f), min(q, _SeamSize.xy - q)); w *= smoothstep(0, 1, size / (apart * pixel)) * smoothstep(0, 1, min(rim.x, rim.y) / (.07 * _SeamSize.y));
                // Further from the seam the mirror gets softer: the mean of five places. One place alone would shimmer when it moves by part of a pixel.
                // A smooth read mixes four pixels: beside something nearer to the camera only the pixel itself is read.
                float2 g = floor(q - .5) + .5; float4 z = float4(Inverse(g), Inverse(g + float2(1, 0)), Inverse(g + float2(0, 1)), Inverse(g + 1)); float close = Eye(max(max(z.x, z.y), max(z.z, z.w))), far = Eye(min(min(z.x, z.y), min(z.z, z.w))), deep = .5 * width + 4 * pixel, spread = .12 * d / pixel;
                bool edge = far - close > deep; float4 sum = float4(Soft(edge ? _SeamCopy.Load(int3(q, 0)).rgb : _SeamCopy.SampleLevel(seam_linear_clamp_sampler, q / _SeamSize.xy, 0).rgb), 1);
                [branch] if (spread > .7)
                {
                    float at = Eye(Inverse(q)); float2 step1 = t * spread, step2 = (q - f) * .12;
                    [loop] for (int k = 0; k < 4; k++) { float2 o = q + (k & 1 ? -1 : 1) * (k < 2 ? step1 : step2); if (Number(Id(o)) == other && (!edge || abs(Eye(Inverse(o)) - at) < deep)) sum += float4(Soft(_SeamCopy.Load(int3(o, 0)).rgb), 1); }
                }
                return float4(sum.rgb / sum.a, .5 * w * w * (2 - w));
            }
            float4 F(Square i) : SV_Target
            {
                float2 p = i.at.xy; uint me = Number(Id(p)); float3 here = World(p, Inverse(p));
                // The nearest seam that the four half size pixels around know.
                int2 h = int2(p) >> 1, side = (int2(p) & 1) * 2 - 1; uint4 best = 0, next = 0; float least = 1e9, second = 1e9; uint k;
                [unroll] for (k = 0; k < 4; k++) { uint4 o = _SeamNear.Load(int3(h + side * int2(k & 1, k >> 1), 0)); if (Has(o, me)) { float3 v = Place(o) - here; float d = dot(v, v); if (d < least) { least = d; best = o; } } }
                if (best.w == 0) discard; Seam s = Read(best); float width = Width(Id(s.at), Id(s.at + s.way)), scale = Scale(Eye(s.inverse)); if (least > MOST * MOST * width * width) discard; least = sqrt(least);
                float4 color = _SeamCopy.Load(int3(p, 0)), one = Across(best, p, here, me); float3 soft = Soft(color.rgb), mixed = lerp(soft, one.rgb, one.a);
                // Halfway between two seams the nearest one changes. What the pixels a little further know is the other one, and both are mixed there, so no line shows; so do three meshes in one corner.
                float r = clamp(.15 * width * scale, 3, 32), near = r / scale; float3 aim = normalize(Place(best) - here + 1e-6);
                [unroll] for (k = 0; k < 4; k++) { uint4 o = _SeamNear.Load(int3((p + r * (float2(k & 1, k >> 1) * 2 - 1)) * .5, 0)); if (!Has(o, me)) continue; float3 v = Place(o) - here; float d = length(v); if (d < second && (o.w != best.w || dot(v, aim) < .8 * d)) { second = d; next = o; } }
                float both = .5 * saturate(1 - (second - least) / near);
                [branch] if (both > .01) { float4 two = Across(next, p, here, me); mixed = lerp(mixed, lerp(soft, two.rgb, two.a), both); one.a = lerp(one.a, two.a, both); }
                return float4(Hard(mixed), color.a);
            }
            ENDHLSL
        }
        // The same as Ids without a depth buffer: what lies behind the depth texture is hidden. The sign of _SeamZ.x tells which way depth grows. A pass and not a keyword: DrawRenderer does not see a keyword that the CommandBuffer sets.
        Pass
        {
            Name "Ids by texture"
            Cull Back
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #pragma vertex Mesh
            #pragma fragment F
            float2 F(float4 at : SV_POSITION) : SV_Target { if ((at.z - Deep(int2(at.xy))) * _SeamZ.x < 0) discard; return float2(_SeamId, _SeamWidth); }
            ENDHLSL
        }
    }
}
