#ifndef YMIR_TERRAIN_URP
#define YMIR_TERRAIN_URP
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#include "Packages/com.unity.render-pipelines.core/ShaderLibrary/CommonMaterial.hlsl"
CBUFFER_START(UnityPerMaterial)
    float4 _TurnA, _TurnB, _SideA, _SideB, _ReliefA, _ReliefB, _PictureArea; float _PictureFar, _PictureNear, _PictureFrom, _PictureTo, _HeightBlend, _HeightBand, _SideFrom, _SideBand, _SideTurn, _Cells, _Seam, _Ragged, _Resize, _ReliefFar, _ReliefStep, _ReliefMost;
CBUFFER_END
CBUFFER_START(_TerrainPatch)
    float4 _TerrainHeightmapRecipSize, _TerrainHeightmapScale;
CBUFFER_END
#ifdef UNITY_INSTANCING_ENABLED
TEXTURE2D_FLOAT(_TerrainHeightmapTexture); Texture2D _TerrainNormalmapTexture; SamplerState sampler_TerrainNormalmapTexture;
#endif
UNITY_INSTANCING_BUFFER_START(Terrain)
UNITY_DEFINE_INSTANCED_PROP(float4, _TerrainPatchInstanceData)
UNITY_INSTANCING_BUFFER_END(Terrain)
#ifdef _ALPHATEST_ON
Texture2D _TerrainHolesTexture; SamplerState sampler_TerrainHolesTexture;
void YmirHole(float2 place) { clip(_TerrainHolesTexture.Sample(sampler_TerrainHolesTexture, place).r < .0005 ? -1 : 1); }
#else
void YmirHole(float2 place) { }
#endif

struct Attributes { float4 position : POSITION; float3 normal : NORMAL; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
// With instancing Unity draws one flat patch many times and the heights come from a texture.
void YmirPatch(inout Attributes v)
{
#ifdef UNITY_INSTANCING_ENABLED
    float4 d = UNITY_ACCESS_INSTANCED_PROP(Terrain, _TerrainPatchInstanceData); float2 c = (v.position.xy + d.xy) * d.z;
    v.position.xz = c * _TerrainHeightmapScale.xz; v.position.y = UnpackHeightmap(_TerrainHeightmapTexture.Load(int3(c, 0))) * _TerrainHeightmapScale.y; v.normal = float3(0, 1, 0); v.uv = c * _TerrainHeightmapRecipSize.zw;
#endif
}
float3 YmirUp(float2 place, float3 normal)
{
#ifdef UNITY_INSTANCING_ENABLED
    return normalize(_TerrainNormalmapTexture.Sample(sampler_TerrainNormalmapTexture, (place / _TerrainHeightmapRecipSize.zw + .5) * _TerrainHeightmapRecipSize.xy).rgb * 2 - 1);
#else
    return normalize(normal);
#endif
}

#ifdef YMIR_LIT
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DBuffer.hlsl"
#if YMIR_GBUFFER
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
#define YMIR_NORMAL(texel, scale) UnpackNormalScale(texel, scale)
#include "YmirTerrainCore.hlsl"

struct Varyings
{
    float4 position : SV_POSITION; float4 placeAndLightmap : TEXCOORD0; float3 ground : TEXCOORD1; float3 normal : TEXCOORD2; half4 fogAndLight : TEXCOORD3; float3 world : TEXCOORD4; half3 vertexSH : TEXCOORD5;
#ifdef USE_APV_PROBE_OCCLUSION
    float4 probeOcclusion : TEXCOORD6;
#endif
    UNITY_VERTEX_OUTPUT_STEREO
};
Varyings Vert(Attributes v)
{
    Varyings o = (Varyings)0; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); YmirPatch(v);
    o.world = TransformObjectToWorld(v.position.xyz); o.position = TransformWorldToHClip(o.world); o.ground = v.position.xyz; o.normal = v.normal; o.placeAndLightmap = float4(v.uv, v.uv * unity_LightmapST.xy + unity_LightmapST.zw);
    float3 up = TransformObjectToWorldNormal(v.normal); OUTPUT_SH4(o.world, up, GetWorldSpaceNormalizeViewDir(o.world), o.vertexSH, o.probeOcclusion);
    o.fogAndLight = half4(ComputeFogFactor(o.position.z), VertexLighting(o.world, up)); return o;
}
YMIR_OUT Frag(Varyings i) YMIR_TARGET
{
    UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); YmirHole(i.placeAndLightmap.xy);
    YmirLook look = YmirSample(i.placeAndLightmap.xy, i.ground, YmirUp(i.placeAndLightmap.xy, i.normal), GetCameraPositionWS() - i.world);
    InputData light = (InputData)0; light.positionWS = i.world; light.positionCS = i.position; light.viewDirectionWS = GetWorldSpaceNormalizeViewDir(i.world);
    light.normalWS = look.normal; light.shadowCoord = TransformWorldToShadowCoord(i.world); light.fogCoord = InitializeInputDataFog(float4(i.world, 1), i.fogAndLight.x); light.vertexLighting = i.fogAndLight.yzw; light.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.position);
#if !defined(LIGHTMAP_ON) && (defined(PROBE_VOLUMES_L1) || defined(PROBE_VOLUMES_L2))
    #ifdef USE_APV_PROBE_OCCLUSION
    float4 probe = i.probeOcclusion;
    #else
    float4 probe = 1;
    #endif
    light.bakedGI = SAMPLE_GI(i.vertexSH, GetAbsolutePositionWS(i.world), light.normalWS, light.viewDirectionWS, i.position.xy, probe, light.shadowMask);
#else
    light.bakedGI = SAMPLE_GI(i.placeAndLightmap.zw, i.vertexSH, light.normalWS); light.shadowMask = SAMPLE_SHADOWMASK(i.placeAndLightmap.zw);
#endif
    SurfaceData s = (SurfaceData)0; s.albedo = look.albedo; s.metallic = look.metallic; s.smoothness = look.smoothness; s.occlusion = look.occlusion; s.alpha = 1; s.normalTS = half3(0, 0, 1);
#if defined(_DBUFFER)
    ApplyDecalToSurfaceData(i.position, s, light);
#endif
#if YMIR_GBUFFER
    BRDFData brdf; InitializeBRDFData(s.albedo, s.metallic, s.specular, s.smoothness, s.alpha, brdf);
    Light sun = GetMainLight(light.shadowCoord, light.positionWS, light.shadowMask); MixRealtimeAndBakedGI(sun, light.normalWS, light.bakedGI, light.shadowMask);
    half3 ambient = GlobalIllumination(brdf, (BRDFData)0, 0, light.bakedGI, s.occlusion, light.positionWS, light.normalWS, light.viewDirectionWS, light.normalizedScreenSpaceUV);
    brdf.albedo *= look.share; brdf.diffuse *= look.share; brdf.specular *= look.share; brdf.reflectivity *= look.share; light.normalWS *= look.share; s.smoothness *= look.share; ambient *= look.share;
    return YMIR_PACK(brdf, light, s.smoothness, ambient, s.occlusion);
#else
    half3 color = UniversalFragmentPBR(light, s).rgb * look.share;
    #ifdef YMIR_ADD
    return half4(MixFogColor(color, 0, light.fogCoord), 1);
    #else
    return half4(MixFog(color, light.fogCoord), 1);
    #endif
#endif
}
#endif
#endif
