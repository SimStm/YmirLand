#ifndef YMIR_CONTACT
#define YMIR_CONTACT
// Where a mesh stands on a terrain, it takes on the look of the ground. A YmirGround in the scene keeps a small map of the ground around the camera; without one nothing changes.
// No pipeline includes: works in any shader and in Shader Graph.
Texture2DArray _YmirGroundColor, _YmirGroundBump; Texture2DArray<float> _YmirGroundHeight; // Colour and smoothness; normal (x, z), metallic and occlusion; height in the world. Slice 0 is fine and near, slice 1 is coarse and wide.
SamplerState ymir_trilinear_clamp_aniso8_sampler, ymir_linear_clamp_sampler;
float4 _YmirGroundNear, _YmirGroundFar; // West and south corner, 1 / side in metres, and 1 if there is a map.
struct YmirContactLook { float3 albedo, normal; float metallic, smoothness, occlusion; };

float YmirContactHash(float3 p) { p = frac(p * .1031); p += dot(p, p.zyx + 31.32); return frac((p.x + p.y) * p.z); }
float YmirContactNoise(float3 p)
{
    float3 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); float4 a = float4(YmirContactHash(i), YmirContactHash(i + float3(1, 0, 0)), YmirContactHash(i + float3(0, 1, 0)), YmirContactHash(i + float3(1, 1, 0)));
    float4 b = float4(YmirContactHash(i + float3(0, 0, 1)), YmirContactHash(i + float3(1, 0, 1)), YmirContactHash(i + float3(0, 1, 1)), YmirContactHash(i + 1)); a = lerp(a, b, f.z); a.xy = lerp(a.xy, a.zw, f.y); return lerp(a.x, a.y, f.x);
}
// How much of the wide map a place needs: none in the middle of the fine one, all of it outside. Beyond the wide map there is no ground.
float YmirContactWide(float2 at) { float2 e = abs((at - _YmirGroundNear.xy) * _YmirGroundNear.z - .5); return smoothstep(.4, .48, max(e.x, e.y)); }
float YmirContactHeight(float2 at)
{
    float wide = YmirContactWide(at), h = 0; [branch] if (wide < 1) h = _YmirGroundHeight.SampleLevel(ymir_linear_clamp_sampler, float3((at - _YmirGroundNear.xy) * _YmirGroundNear.z, 0), 0);
    [branch] if (wide > 0) h = lerp(h, _YmirGroundHeight.SampleLevel(ymir_linear_clamp_sampler, float3((at - _YmirGroundFar.xy) * _YmirGroundFar.z, 1), 0), wide); return h;
}

// world: position in the world. dx, dy: its screen derivatives. up: normal of the mesh. width: how far the ground climbs, in metres. ragged: how uneven its edge is, 0..1.
void YmirContact(float3 world, float3 dx, float3 dy, float3 up, float width, float ragged, inout YmirContactLook o)
{
    float2 edge = abs((world.xz - _YmirGroundFar.xy) * _YmirGroundFar.z - .5); float there = _YmirGroundFar.w * smoothstep(.5, .45, max(edge.x, edge.y)) * (width > 0);
    [branch] if (there > 0)
    {
        float above = world.y - YmirContactHeight(world.xz);
        [branch] if (above < 1.5 * width)
        {
            // The side of the mesh is folded down onto the ground around it: the picture goes on from the contact upwards without a seam, and a wall gets no streaks.
            float2 at = world.xz + up.xz * max(above, 0), ax = dx.xz + up.xz * dx.y, ay = dy.xz + up.xz * dy.y; float wide = YmirContactWide(at); float4 color = 0, bump = 0;
            [branch] if (wide < 1) { float3 p = float3((at - _YmirGroundNear.xy) * _YmirGroundNear.z, 0); color = _YmirGroundColor.SampleGrad(ymir_trilinear_clamp_aniso8_sampler, p, ax * _YmirGroundNear.z, ay * _YmirGroundNear.z); bump = _YmirGroundBump.SampleGrad(ymir_trilinear_clamp_aniso8_sampler, p, ax * _YmirGroundNear.z, ay * _YmirGroundNear.z); }
            [branch] if (wide > 0) { float3 p = float3((at - _YmirGroundFar.xy) * _YmirGroundFar.z, 1); color = lerp(color, _YmirGroundColor.SampleGrad(ymir_trilinear_clamp_aniso8_sampler, p, ax * _YmirGroundFar.z, ay * _YmirGroundFar.z), wide); bump = lerp(bump, _YmirGroundBump.SampleGrad(ymir_trilinear_clamp_aniso8_sampler, p, ax * _YmirGroundFar.z, ay * _YmirGroundFar.z), wide); }
            float3 n; n.xz = bump.xy * 2 - 1; n.y = sqrt(saturate(1 - dot(n.xz, n.xz)));
            float reach = width * lerp(1, .3 + .8 * YmirContactNoise(world * 2.2 / width) + .5 * YmirContactNoise(world * 7.7 / width), ragged), w = saturate(1 - max(above, 0) * n.y / reach); w = w * w * (3 - 2 * w) * there;
            o.albedo = lerp(o.albedo, color.rgb, w); o.smoothness = lerp(o.smoothness, color.a, w); o.metallic = lerp(o.metallic, bump.z, w); o.occlusion = lerp(o.occlusion, bump.w, w); o.normal = normalize(lerp(o.normal, n, w) + up * 1e-4);
        }
    }
}
#endif
