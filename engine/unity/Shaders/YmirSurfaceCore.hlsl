#ifndef YMIR_SURFACE_CORE
#define YMIR_SURFACE_CORE
// What Ymir/Surface looks like, the same for all pipelines. Each one declares the textures and YMIR_NORMAL(texel, scale) first.
#include "YmirTileBreak.hlsl"
#include "YmirRelief.hlsl"
#ifdef _GROUND_CONTACT
#include "YmirContact.hlsl"
#endif
struct YmirSurfaceLook { float3 albedo, normal; float metallic, smoothness, occlusion; };

// from: position relative to the camera, so that its derivatives stay exact far from the origin. up: normal of the mesh. eye: towards the camera. The axes of the texture
// come from the derivatives, not from the tangents of the mesh: the relief has its depth in meters on any mesh and with any tiling.
YmirSurfaceLook YmirSurfaceSample(float3 from, float3 up, float3 eye, float2 uv, float2 pixel)
{
    uv = uv * _BaseMap_ST.xy + _BaseMap_ST.zw; float2 dx = ddx(uv), dy = ddy(uv); float3 px = ddx(from), py = ddy(from), a = cross(py, up), b = cross(up, px);
    float area = dot(px, a); area = abs(area) < 1e-20 ? 1e-20 : area; float3 u = (a * dx.x + b * dy.x) / area, v = (a * dx.y + b * dy.y) / area;

#ifdef _RELIEF
    float fade = YmirReliefFade(_Relief * sqrt(max(dot(u, u), dot(v, v))), dx, dy, _ReliefPixels); float2 ray = -float2(dot(u, eye), dot(v, eye)) * (_Relief * fade / max(dot(up, eye), .1));
#else
    const float2 ray = 0;
#endif

    YmirTileRead r[3]; r[0] = (YmirTileRead)0; r[0].uv = uv; r[0].dx = dx; r[0].dy = dy; r[0].turn = float2x2(1, 0, 0, 1); r[0].weight = 1; r[1] = r[2] = r[0]; r[1].weight = r[2].weight = 0;
#if defined(_TILE_PIECES)
    r[0] = YmirTilePieces(uv, dx, dy, max(1, round(_Pieces.xy)), _Pieces.z, _Pieces.w);
#elif defined(_TILE_CELLS)
    // One read and one search everywhere: a fine pattern picks the side inside a seam, which is narrower for that.
    r[0] = YmirTileCellsDither(uv, dx, dy, _Cells, _Seam * .3, _Ragged, float3(_Turn, _Mirror, _Resize), YmirTileDither(floor(pixel)));
#elif defined(_TILE_BLEND)
    YmirTileCells(uv, dx, dy, _Cells, _Seam, _Ragged, float3(_Turn, _Mirror, _Resize), r[0], r[1], r[2]); float3 w = float3(r[0].weight, r[1].weight, r[2].weight);
#endif

#ifdef _RELIEF
    #ifdef _TILE_BLEND
    [unroll] for (int n = 0; n < 3; n++) { [branch] if (r[n].weight > 0 && fade > 0) r[n].uv = YmirRelief(_HeightMap, sampler_HeightMap, _HeightMap_TexelSize.zw, r[n].uv, r[n].dx, r[n].dy, mul(r[n].turn, ray), _ReliefStep, (int)_ReliefMost).xy; }
    #else
    [branch] if (fade > 0) r[0].uv = YmirRelief(_HeightMap, sampler_HeightMap, _HeightMap_TexelSize.zw, r[0].uv, r[0].dx, r[0].dy, mul(r[0].turn, ray), _ReliefStep, (int)_ReliefMost).xy;
    #endif
#endif
#ifdef _TILE_BLEND
    // After the search, so that the higher stone of what one really sees wins.
    [branch] if (_FollowHeight > 0 && max(w.x, max(w.y, w.z)) < 1)
    {
        float3 h = 0; [unroll] for (int k = 0; k < 3; k++) h[k] = _HeightMap.SampleGrad(sampler_HeightMap, r[k].uv, r[k].dx, r[k].dy).r;
        w = YmirTileByHeight(w, h, _FollowHeight);
    }
    r[0].weight = w.x; r[1].weight = w.y; r[2].weight = w.z;
#endif
    float4 color = 0, mask = 0; float3 bump = 0;
#ifdef _TILE_BLEND
    [unroll] for (int i = 0; i < 3; i++) { [branch] if (r[i].weight > 0) {
#else
    { const int i = 0; {
#endif
        color += r[i].weight * _BaseMap.SampleGrad(sampler_BaseMap, r[i].uv, r[i].dx, r[i].dy);
        bump += r[i].weight * YmirTileNormal(r[i], YMIR_NORMAL(_BumpMap.SampleGrad(sampler_BumpMap, r[i].uv, r[i].dx, r[i].dy), _BumpScale));
    #ifdef _MASKMAP
        mask += r[i].weight * _MaskMap.SampleGrad(sampler_MaskMap, r[i].uv, r[i].dx, r[i].dy);
    #endif
    } }
#ifndef _MASKMAP
    mask = 1;
#endif
    YmirSurfaceLook o; o.albedo = color.rgb * _BaseColor.rgb; o.metallic = mask.r * _Metallic; o.occlusion = lerp(1, mask.g, _Occlusion); o.smoothness = mask.a * _Smoothness;
    u /= max(length(u), 1e-20); v /= max(length(v), 1e-20); float3 facing = u * bump.x + v * bump.y + up * max(bump.z, .01); o.normal = facing / max(length(facing), 1e-5);
    // The look is complete here and not lit yet: what blends the surface into its surroundings changes o in this place. Everything is in the axes of the world: o.normal, up (the
    // normal of the mesh) and from, which is relative to the camera; from + _WorldSpaceCameraPos is the position itself, in HDRP too.
#ifdef _GROUND_CONTACT
    YmirContactLook c; c.albedo = o.albedo; c.normal = o.normal; c.metallic = o.metallic; c.smoothness = o.smoothness; c.occlusion = o.occlusion; YmirContact(from + _WorldSpaceCameraPos, px, py, up, _ContactWidth, _ContactRagged, c);
    o.albedo = c.albedo; o.normal = c.normal; o.metallic = c.metallic; o.smoothness = c.smoothness; o.occlusion = c.occlusion;
#endif
    return o;
}
#endif
