#ifndef YMIR_TERRAIN_HDRP
#define YMIR_TERRAIN_HDRP
#include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Common.hlsl"
#include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Texture.hlsl"
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/ShaderLibrary/ShaderVariables.hlsl"
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/RenderPipeline/ShaderPass/ShaderPass.cs.hlsl"
#include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Packing.hlsl"
CBUFFER_START(UnityPerMaterial)
    float4 _TurnA, _TurnB, _SideA, _SideB, _ReliefA, _ReliefB, _PictureArea; float _PictureFar, _PictureNear, _PictureFrom, _PictureTo, _HeightBlend, _HeightBand, _SideFrom, _SideBand, _SideTurn, _Cells, _Seam, _Ragged, _Resize, _ReliefFar, _ReliefStep, _ReliefMost;
CBUFFER_END
CBUFFER_START(_TerrainPatch)
    float4 _TerrainHeightmapRecipSize, _TerrainHeightmapScale;
CBUFFER_END
#ifdef SCENESELECTIONPASS
int _ObjectId, _PassValue;
#endif
#ifdef UNITY_INSTANCING_ENABLED
Texture2D<float4> _TerrainHeightmapTexture; Texture2D _TerrainNormalmapTexture; SamplerState sampler_TerrainNormalmapTexture;
#endif
UNITY_INSTANCING_BUFFER_START(Terrain)
UNITY_DEFINE_INSTANCED_PROP(float4, _TerrainPatchInstanceData)
UNITY_INSTANCING_BUFFER_END(Terrain)
#ifdef _ALPHATEST_ON
Texture2D _TerrainHolesTexture; SamplerState sampler_TerrainHolesTexture;
#endif

#define HAVE_MESH_MODIFICATION
#define ATTRIBUTES_NEED_NORMAL
#define ATTRIBUTES_NEED_TANGENT
#define ATTRIBUTES_NEED_TEXCOORD0
#define VARYINGS_NEED_TEXCOORD0
#if SHADERPASS != SHADERPASS_SHADOWS
#define VARYINGS_NEED_POSITION_WS
#define VARYINGS_NEED_TANGENT_TO_WORLD
#endif
#define _DEFERRED_CAPABLE_MATERIAL
#if SHADERPASS == SHADERPASS_FORWARD && !defined(SHADER_STAGE_FRAGMENT)
#define SHADOW_LOW
#ifndef USE_FPTL_LIGHTLIST
#define USE_FPTL_LIGHTLIST
#endif
#endif
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/RenderPipeline/ShaderPass/FragInputs.hlsl"
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/Debug/DebugDisplay.hlsl"
#ifdef SCENESELECTIONPASS
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/ShaderLibrary/PickingSpaceTransforms.hlsl"
#endif
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/Material/Material.hlsl"
#include "Packages/com.unity.render-pipelines.core/ShaderLibrary/NormalSurfaceGradient.hlsl"
#if SHADERPASS == SHADERPASS_FORWARD
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/Lighting/Lighting.hlsl"
#define HAS_LIGHTLOOP
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/Lighting/LightLoop/LightLoopDef.hlsl"
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/Material/Lit/Lit.hlsl"
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/Lighting/LightLoop/LightLoop.hlsl"
#else
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/Material/Lit/Lit.hlsl"
#endif
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/Material/BuiltinUtilities.hlsl"
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/Material/MaterialUtilities.hlsl"
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/Material/Decal/DecalUtilities.hlsl"
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/Material/Lit/LitDecalData.hlsl"
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/RenderPipeline/ShaderPass/VaryingMesh.hlsl"
#if SHADERPASS == SHADERPASS_GBUFFER || SHADERPASS == SHADERPASS_FORWARD
#define YMIR_NORMAL(texel, scale) UnpackNormalScale(texel, scale)
#include "YmirTerrainCore.hlsl"
#endif

// With instancing Unity draws one flat patch many times and the heights come from a texture.
AttributesMesh ApplyMeshModification(AttributesMesh v, float3 time)
{
#ifdef UNITY_INSTANCING_ENABLED
    float4 d = UNITY_ACCESS_INSTANCED_PROP(Terrain, _TerrainPatchInstanceData); float2 c = (v.positionOS.xy + d.xy) * d.z;
    v.positionOS.xz = c * _TerrainHeightmapScale.xz; v.positionOS.y = UnpackHeightmap(_TerrainHeightmapTexture.Load(int3(c, 0))) * _TerrainHeightmapScale.y; v.normalOS = float3(0, 1, 0); v.uv0.xy = c * _TerrainHeightmapRecipSize.zw;
#endif
    v.tangentOS = float4(cross(v.normalOS, float3(0, 0, 1)), -1); return v;
}

void GetSurfaceAndBuiltinData(inout FragInputs i, float3 V, inout PositionInputs posInput, out SurfaceData surfaceData, out BuiltinData builtinData)
{
    ZERO_INITIALIZE(SurfaceData, surfaceData); float2 place = i.texCoord0.xy;
#ifdef _ALPHATEST_ON
    clip(_TerrainHolesTexture.Sample(sampler_TerrainHolesTexture, place).r < .0005 ? -1 : 1);
#endif
#ifndef VARYINGS_NEED_POSITION_WS
    ZERO_BUILTIN_INITIALIZE(builtinData); builtinData.opacity = 1;   // Shadows: only the depth counts.
#else
#ifdef UNITY_INSTANCING_ENABLED
    float3 up = normalize(_TerrainNormalmapTexture.Sample(sampler_TerrainNormalmapTexture, (place / _TerrainHeightmapRecipSize.zw + .5) * _TerrainHeightmapRecipSize.xy).rgb * 2 - 1);
#else
    float3 up = normalize(i.tangentToWorld[2]);
#endif
    float3 tangent = normalize(cross(up, float3(0, 0, 1)));
    i.tangentToWorld = float3x3(tangent, -cross(up, tangent), up); i.texCoord1 = i.texCoord2 = i.texCoord0;
    surfaceData.materialFeatures = MATERIALFEATUREFLAGS_LIT_STANDARD; surfaceData.ior = 1; surfaceData.transmittanceColor = 1; surfaceData.atDistance = 1000000; surfaceData.thickness = 1; surfaceData.geomNormalWS = up;
#ifdef YMIR_TERRAIN_CORE
    YmirLook look = YmirSample(place, TransformWorldToObject(i.positionRWS), up, -i.positionRWS);
    surfaceData.baseColor = look.albedo; surfaceData.metallic = look.metallic; surfaceData.perceptualSmoothness = look.smoothness; surfaceData.ambientOcclusion = look.occlusion; surfaceData.normalWS = look.normal;
#else
    // Depth and normals before the lighting: the relief of the terrain alone.
    surfaceData.baseColor = .2; surfaceData.perceptualSmoothness = .2; surfaceData.ambientOcclusion = 1; surfaceData.normalWS = up;
#endif
#if HAVE_DECALS
    if (_EnableDecals)
    {
        float alpha = 1; DecalSurfaceData decal = GetDecalSurfaceData(posInput, i, alpha);
    #ifdef DECAL_SURFACE_GRADIENT
        float3 gradient = SurfaceGradientFromPerturbedNormal(up, surfaceData.normalWS); ApplyDecalToSurfaceData(decal, up, surfaceData, gradient); surfaceData.normalWS = SurfaceGradientResolveNormal(up, gradient);
    #else
        ApplyDecalToSurfaceData(decal, up, surfaceData);
    #endif
    }
#endif
    surfaceData.tangentWS = Orthonormalize(tangent, surfaceData.normalWS);
#ifdef DEBUG_DISPLAY
    ApplyDebugToSurfaceData(i.tangentToWorld, surfaceData);
#endif
    surfaceData.specularOcclusion = GetSpecularOcclusionFromAmbientOcclusion(ClampNdotV(dot(surfaceData.normalWS, V)), surfaceData.ambientOcclusion, PerceptualSmoothnessToRoughness(surfaceData.perceptualSmoothness));
    InitBuiltinData(posInput, 1, surfaceData.normalWS, -up, i.texCoord1, i.texCoord2, builtinData);
    PostInitBuiltinData(V, posInput, surfaceData, builtinData);
#endif
}

#if SHADERPASS == SHADERPASS_GBUFFER
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/RenderPipeline/ShaderPass/ShaderPassGBuffer.hlsl"
#elif SHADERPASS == SHADERPASS_FORWARD
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/RenderPipeline/ShaderPass/ShaderPassForward.hlsl"
#else
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/RenderPipeline/ShaderPass/ShaderPassDepthOnly.hlsl"
#endif
#endif
