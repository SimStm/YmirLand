#ifndef YMIR_CONTACT
#define YMIR_CONTACT
// Where a mesh stands on a terrain, it takes on the look of the ground. A YmirGround in the scene keeps a small map of the ground around the camera; without one nothing changes.
// The map only says which layers lie where, and how high. Their textures are read as they are, so the ground on the mesh is as sharp as the terrain.
// No pipeline includes: works in any shader and in Shader Graph.
Texture2D _YmirGroundColor, _YmirGroundLow, _YmirGroundHigh; Texture2D<float> _YmirGroundHeight; // Colour and smoothness; how much each of eight layers covers; height in the world.
SamplerState ymir_trilinear_repeat_aniso4_sampler, ymir_trilinear_clamp_sampler, ymir_linear_clamp_sampler;
float4 _YmirGroundArea; // West and south corner, 1 / side in metres, and 1 / texels, 0 without a map.
// OpenGL and WebGPU have too few places for textures: there the ground on the mesh is only its colour.
#if !defined(SHADER_API_GLCORE) && !defined(SHADER_API_GLES3) && !defined(SHADER_API_WEBGPU)
#define YMIR_CONTACT_LAYERS
#define YMIR_CONTACT_TEXTURES(n) Texture2D _YmirGroundSplat##n, _YmirGroundNormal##n, _YmirGroundMask##n;
YMIR_CONTACT_TEXTURES(0) YMIR_CONTACT_TEXTURES(1) YMIR_CONTACT_TEXTURES(2) YMIR_CONTACT_TEXTURES(3) YMIR_CONTACT_TEXTURES(4) YMIR_CONTACT_TEXTURES(5) YMIR_CONTACT_TEXTURES(6) YMIR_CONTACT_TEXTURES(7)
float4 _YmirGroundTile[8], _YmirGroundTint[8], _YmirGroundRemap[8], _YmirGroundOffset[8], _YmirGroundLook[8]; // Look: metallic, smoothness, bumps, and 1 with a mask.
#endif
struct YmirContactLook { float3 albedo, normal; float metallic, smoothness, occlusion; };

// Waves bent by waves: uneven enough for an edge, and far cheaper than a true noise.
float YmirContactNoise(float3 p) { float3 q = sin(p * 2.3 + 1.7 * sin(p.zxy * 1.9 + float3(0, 1.3, 2.1))); return saturate(.5 + .45 * (q.x * q.y + q.z * .6)); }
float YmirContactHeight(float2 at) { return _YmirGroundHeight.SampleLevel(ymir_linear_clamp_sampler, at, 0); }

#ifdef YMIR_CONTACT_LAYERS
void YmirContactRead(uint n, float2 uv, float2 dx, float2 dy, out float4 color, out float4 bump, out float4 mask)
{
    #define YMIR_CONTACT_READ(i) case i: color = _YmirGroundSplat##i.SampleGrad(ymir_trilinear_repeat_aniso4_sampler, uv, dx, dy); bump = _YmirGroundNormal##i.SampleGrad(ymir_trilinear_repeat_aniso4_sampler, uv, dx, dy); mask = _YmirGroundMask##i.SampleGrad(ymir_trilinear_repeat_aniso4_sampler, uv, dx, dy); break;
    color = bump = mask = 0; [branch] switch (n) { YMIR_CONTACT_READ(0) YMIR_CONTACT_READ(1) YMIR_CONTACT_READ(2) YMIR_CONTACT_READ(3) YMIR_CONTACT_READ(4) YMIR_CONTACT_READ(5) YMIR_CONTACT_READ(6) YMIR_CONTACT_READ(7) }
}
// The last mip: the mean colour of a layer, and the mean of its heights.
void YmirContactMean(uint n, out float3 color, out float height)
{
    #define YMIR_CONTACT_MEAN(i) case i: color = _YmirGroundSplat##i.SampleLevel(ymir_trilinear_repeat_aniso4_sampler, .5, 16).rgb; height = _YmirGroundMask##i.SampleLevel(ymir_trilinear_repeat_aniso4_sampler, .5, 16).b; break;
    color = 0; height = 0; [branch] switch (n) { YMIR_CONTACT_MEAN(0) YMIR_CONTACT_MEAN(1) YMIR_CONTACT_MEAN(2) YMIR_CONTACT_MEAN(3) YMIR_CONTACT_MEAN(4) YMIR_CONTACT_MEAN(5) YMIR_CONTACT_MEAN(6) YMIR_CONTACT_MEAN(7) }
}
#endif

// world: position in the world. dx, dy: its screen derivatives. up: normal of the mesh. width: how far the ground climbs, in metres. ragged: how uneven its edge is, 0..1.
void YmirContact(float3 world, float3 dx, float3 dy, float3 up, float width, float ragged, inout YmirContactLook o)
{
    float2 at = (world.xz - _YmirGroundArea.xy) * _YmirGroundArea.z, edge = abs(at - .5); float there = (_YmirGroundArea.w > 0) * smoothstep(.5, .45, max(edge.x, edge.y)) * (width > 0);
    [branch] if (there > 0)
    {
        float height = YmirContactHeight(at), above = world.y - height;
        [branch] if (above < 2.4 * width)
        {
            float t = _YmirGroundArea.w; float2 slope = (float2(YmirContactHeight(at + float2(t, 0)), YmirContactHeight(at + float2(0, t))) - height) * _YmirGroundArea.z / t; float3 n = normalize(float3(-slope.x, 1, -slope.y));
            // How far this place is from the ground, straight to it and not upwards: 1 at the contact, 0 at the end of the reach.
            float reach = 1.5 * width * lerp(1, .3 + .8 * YmirContactNoise(world * 2.2 / width) + .5 * YmirContactNoise(world * 7.7 / width), ragged), w = saturate(1 - max(above, 0) * n.y / reach);
            [branch] if (w > 0)
            {
                float4 wide = _YmirGroundColor.SampleLevel(ymir_trilinear_clamp_sampler, at, 2); YmirContactLook g; g.albedo = wide.rgb; g.smoothness = wide.a; g.metallic = 0; g.occlusion = 1; g.normal = n; float rise = 0;
                float3 u = normalize(lerp(up, n, .6 * w)); // At its foot the mesh catches the light as the ground does.
            #ifdef YMIR_CONTACT_LAYERS
                float4 low = _YmirGroundLow.SampleLevel(ymir_trilinear_clamp_sampler, at, 0), high = _YmirGroundHigh.SampleLevel(ymir_trilinear_clamp_sampler, at, 0), lowWide = _YmirGroundLow.SampleLevel(ymir_trilinear_clamp_sampler, at, 2), highWide = _YmirGroundHigh.SampleLevel(ymir_trilinear_clamp_sampler, at, 2);
                // Seen from above on what is flat and from the side on what is steep: no streaks on any shape.
                float3 a = abs(up); a = max(0, a - max(a.x, max(a.y, a.z)) + .1); a /= a.x + a.y + a.z;
                float3 color = 0, bent = 0, mean = 0; float4 rest = 0; float total = 0, meanTotal = 0;
                [loop] for (uint i = 0; i < 8; i++)
                {
                    float part = i < 4 ? low[i & 3] : high[i & 3], partWide = i < 4 ? lowWide[i & 3] : highWide[i & 3];
                    [branch] if (max(part, partWide) > .02)
                    {
                        float3 usual; float level; YmirContactMean(i, usual, level); float3 tint = _YmirGroundTint[i].rgb; mean += partWide * usual * tint; meanTotal += partWide;
                        [branch] if (part > .02)
                        {
                            float4 tile = _YmirGroundTile[i], look = _YmirGroundLook[i], c = 0, m = 0; float3 b = 0; float sides = 0;
                            [loop] for (uint k = 0; k < 3; k++) [branch] if (a[k] > 0)
                            {
                                float2 uv = k == 0 ? world.zy : k == 1 ? world.xz : world.xy, ux = k == 0 ? dx.zy : k == 1 ? dx.xz : dx.xy, uy = k == 0 ? dy.zy : k == 1 ? dy.xz : dy.xy, size = k == 0 ? tile.yy : k == 1 ? tile.xy : tile.xx;
                                float4 tc, tb, tm; YmirContactRead(i, uv * size + (k == 1 ? tile.zw : 0), ux * size, uy * size, tc, tb, tm); float side = a[k] * exp(14 * look.w * (tm.b - level)); sides += side; c += side * tc; m += side * tm;
                                float3 q; tb.a *= tb.r; q.xy = tb.ag * 2 - 1; q.z = sqrt(saturate(1 - dot(q.xy, q.xy))); q.xy *= look.z; // Good for every way Unity packs a normal map.
                                b += side * normalize(k == 0 ? float3(q.z * u.x, q.y + u.y, q.x + u.z) : k == 1 ? float3(q.x + u.x, q.z * u.y, q.y + u.z) : float3(q.x + u.x, q.y + u.y, q.z * u.z));
                            }
                            c /= sides; m /= sides; b /= sides; float high_ = look.w * (m.b - level), v = part * exp(16 * high_); m = m * _YmirGroundRemap[i] + _YmirGroundOffset[i]; // The higher stone wins, of two sides and of two layers: they do not show through each other.
                            total += v; rise += v * high_; color += v * c.rgb * tint; bent += v * b; rest += v * float4(lerp(look.x, m.r, look.w), lerp(1, m.g, look.w), 0, lerp(c.a * look.y, m.a, look.w));
                        }
                    }
                }
                [branch] if (total > 0)
                {
                    // The mean colour is that of the terrain as it is drawn, with its picture and everything else that its material does.
                    float3 as_ = clamp(wide.rgb / max(mean / max(meanTotal, 1e-4), .004), .4, 2.5); float known = saturate((low.x + low.y + low.z + low.w + high.x + high.y + high.z + high.w) * 1.02);
                    rise /= total; g.albedo = lerp(g.albedo, saturate(color / total * as_), known); g.normal = normalize(lerp(u, bent / total, known) + u * 1e-4); rest /= total; g.metallic = rest.x; g.occlusion = lerp(1, rest.y, known); g.smoothness = lerp(g.smoothness, rest.w, known);
                }
            #else
                g.normal = u;
            #endif
                // Stones of the ground break the edge: it is not one soft veil over the mesh.
                float band = lerp(.5, .07, ragged); w = smoothstep(.5 - band, .5 + band, w + rise * ragged * 8 * w * (1 - w)) * there;
                o.albedo = lerp(o.albedo, g.albedo, w); o.smoothness = lerp(o.smoothness, g.smoothness, w); o.metallic = lerp(o.metallic, g.metallic, w); o.occlusion = lerp(o.occlusion, g.occlusion, w); o.normal = normalize(lerp(o.normal, g.normal, w) + up * 1e-4);
            }
        }
    }
}
#endif
