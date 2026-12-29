#ifndef YMIR_SURFACE_URP
#define YMIR_SURFACE_URP
// Ymir/Surface in the Universal pipeline: the lit pass, and with YMIR_GBUFFER the same surface for the deferred rendering paths.
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DBuffer.hlsl"
#if YMIR_GBUFFER
// Renamed after Unity 6.0.
#if UNITY_VERSION >= 60000100
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/GBufferOutput.hlsl"
#define YMIR_OUT GBufferFragOutput
#define YMIR_PACK PackGBuffersBRDFData
#else
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/UnityGBuffer.hlsl"
#define YMIR_OUT FragmentOutput
#define YMIR_PACK BRDFDataToGbuffer
#endif
#define YMIR_TARGET
#else
#define YMIR_OUT half4
#define YMIR_TARGET : SV_Target
#endif
Texture2D _BaseMap, _BumpMap, _MaskMap, _HeightMap; SamplerState sampler_BaseMap, sampler_BumpMap, sampler_MaskMap, sampler_HeightMap;
#define YMIR_NORMAL(texel, scale) UnpackNormalScale(texel, scale)
#include "YmirSurfaceCore.hlsl"

struct Attributes { float4 position : POSITION; float3 normal : NORMAL; float2 uv : TEXCOORD0; float2 baked : TEXCOORD1; UNITY_VERTEX_INPUT_INSTANCE_ID };
struct Varyings
{
    float4 position : SV_POSITION; float2 uv : TEXCOORD0; float3 from : TEXCOORD1; half3 normal : TEXCOORD2; half4 fogAndLight : TEXCOORD3; float2 baked : TEXCOORD4; UNITY_VERTEX_INPUT_INSTANCE_ID UNITY_VERTEX_OUTPUT_STEREO
};

Varyings Vert(Attributes v)
{
    Varyings o = (Varyings)0;
    UNITY_SETUP_INSTANCE_ID(v); UNITY_TRANSFER_INSTANCE_ID(v, o); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
    float3 world = TransformObjectToWorld(v.position.xyz); o.position = TransformWorldToHClip(world); o.from = world - GetCameraPositionWS(); o.normal = TransformObjectToWorldNormal(v.normal); o.uv = v.uv; o.baked = v.baked * unity_LightmapST.xy + unity_LightmapST.zw;
    o.fogAndLight = half4(ComputeFogFactor(o.position.z), VertexLighting(world, o.normal)); return o;
}

YMIR_OUT Frag(Varyings i) YMIR_TARGET
{
    UNITY_SETUP_INSTANCE_ID(i); UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); float3 world = i.from + GetCameraPositionWS();
    InputData light = (InputData)0;
    light.positionWS = world; light.positionCS = i.position; light.viewDirectionWS = GetWorldSpaceNormalizeViewDir(world);
    YmirSurfaceLook look = YmirSurfaceSample(i.from, normalize(i.normal), light.viewDirectionWS, i.uv, i.position.xy);
    light.normalWS = look.normal; light.shadowCoord = TransformWorldToShadowCoord(world);
    light.fogCoord = i.fogAndLight.x; light.vertexLighting = i.fogAndLight.yzw;
#if defined(LIGHTMAP_ON)
    light.bakedGI = SAMPLE_GI(i.baked, 0, light.normalWS); light.shadowMask = SAMPLE_SHADOWMASK(i.baked);
#else
    light.bakedGI = SampleSH(light.normalWS); light.shadowMask = unity_ProbesOcclusion;
#endif
    light.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.position);
    SurfaceData s = (SurfaceData)0;
    s.albedo = look.albedo; s.metallic = look.metallic; s.smoothness = look.smoothness; s.occlusion = look.occlusion; s.alpha = 1;
    #if defined(_DBUFFER)
    ApplyDecalToSurfaceData(i.position, s, light);
    #endif
#if YMIR_GBUFFER
    BRDFData brdf; InitializeBRDFData(s.albedo, s.metallic, s.specular, s.smoothness, s.alpha, brdf);
    Light sun = GetMainLight(light.shadowCoord, light.positionWS, light.shadowMask); MixRealtimeAndBakedGI(sun, light.normalWS, light.bakedGI, light.shadowMask);
    half3 ambient = GlobalIllumination(brdf, (BRDFData)0, 0, light.bakedGI, s.occlusion, light.positionWS, light.normalWS, light.viewDirectionWS, light.normalizedScreenSpaceUV);
    return YMIR_PACK(brdf, light, s.smoothness, s.emission + ambient, s.occlusion);
#else
    half4 color = UniversalFragmentPBR(light, s);
    color.rgb = MixFog(color.rgb, i.fogAndLight.x);
    return half4(color.rgb, 1);
#endif
}
#endif
