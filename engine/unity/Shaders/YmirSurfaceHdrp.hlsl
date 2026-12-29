#ifndef YMIR_SURFACE_HDRP
#define YMIR_SURFACE_HDRP
// The look of Ymir/Surface in HDRP.
#include "YmirHdrpCore.hlsl"
#include "YmirSurfaceProperties.hlsl"
Texture2D _BaseMap, _BumpMap, _MaskMap, _HeightMap; SamplerState sampler_BaseMap, sampler_BumpMap, sampler_MaskMap, sampler_HeightMap;
#define YMIR_NORMAL(texel, scale) UnpackNormalScale(texel, scale)
#include "YmirSurfaceCore.hlsl"

// Filled in by YmirHdrp.hlsl before YmirShade, read after it.
#define YMIR_FULL_SURFACE
static float3 YmirFrom, YmirEye; static float2 YmirPixel; static float YmirOcclusion;
void YmirShade(float3 world, float3 up, float3 along, float3 across, float2 uv, float2 uv2, float2 uv3, half4 color, out YmirSurface s)
{
#if SHADERPASS == SHADERPASS_LIGHT_TRANSPORT
    // Drawn into the lightmap, where there is no eye and no distance: the plain texture is enough for the light that bounces off.
    s.albedo = _BaseMap.Sample(sampler_BaseMap, uv * _BaseMap_ST.xy + _BaseMap_ST.zw).rgb * _BaseColor.rgb; s.normal = up; s.metallic = 0; s.smoothness = .5; s.emission = 0; s.alpha = 1; YmirOcclusion = 1;
#else
    YmirSurfaceLook o = YmirSurfaceSample(YmirFrom, up, YmirEye, uv, YmirPixel); YmirOcclusion = o.occlusion;
    s.albedo = o.albedo; s.normal = o.normal; s.metallic = o.metallic; s.smoothness = o.smoothness; s.emission = 0; s.alpha = 1;
#endif
}
#include "YmirHdrp.hlsl"
#endif
