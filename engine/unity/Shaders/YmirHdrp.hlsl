#ifndef YMIR_HDRP
#define YMIR_HDRP
// Everything the HDRP passes of a surface share. A file for one shader (YmirSurfaceHdrp.hlsl) includes YmirHdrpCore.hlsl, says in YmirShade what
// the surface looks like, and ends with this file. Structure and names follow what Shader Graph writes for a
// Lit material, so that decals, probe volumes, layers and debug views work.

#define ATTRIBUTES_NEED_NORMAL
#define ATTRIBUTES_NEED_TANGENT
#define ATTRIBUTES_NEED_TEXCOORD0
#define ATTRIBUTES_NEED_TEXCOORD2
#define ATTRIBUTES_NEED_TEXCOORD3
#define ATTRIBUTES_NEED_COLOR
#ifdef YMIR_FULL_SURFACE
#define ATTRIBUTES_NEED_TEXCOORD1
#endif
#if SHADERPASS != SHADERPASS_SHADOWS
#define VARYINGS_NEED_POSITION_WS
#define VARYINGS_NEED_TANGENT_TO_WORLD
#define VARYINGS_NEED_TEXCOORD0
#define VARYINGS_NEED_TEXCOORD2
#define VARYINGS_NEED_TEXCOORD3
#define VARYINGS_NEED_COLOR
#ifdef YMIR_FULL_SURFACE
#define VARYINGS_NEED_TEXCOORD1   // Lightmaps.
#endif
#endif

#if SHADERPASS == SHADERPASS_MOTION_VECTORS && defined(WRITE_DECAL_BUFFER_AND_RENDERING_LAYER)
#define WRITE_DECAL_BUFFER
#endif
#ifndef _SURFACE_TYPE_TRANSPARENT
#define _DEFERRED_CAPABLE_MATERIAL
#endif
#if SHADERPASS == SHADERPASS_FORWARD && !defined(SHADER_STAGE_FRAGMENT)
#define SHADOW_LOW
#ifdef _SURFACE_TYPE_TRANSPARENT
#define USE_CLUSTERED_LIGHTLIST
#elif !defined(USE_FPTL_LIGHTLIST)
#define USE_FPTL_LIGHTLIST
#endif
#elif SHADERPASS == SHADERPASS_FORWARD && defined(_SURFACE_TYPE_TRANSPARENT)
#define USE_CLUSTERED_LIGHTLIST
#endif

#include "Packages/com.unity.render-pipelines.high-definition/Runtime/RenderPipeline/ShaderPass/FragInputs.hlsl"
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/Debug/DebugDisplay.hlsl"
#if defined(SCENEPICKINGPASS) || defined(SCENESELECTIONPASS)
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/ShaderLibrary/PickingSpaceTransforms.hlsl"
#elif SHADERPASS == SHADERPASS_LIGHT_TRANSPORT
// Baking has no camera of HDRP: the matrices come from Unity, or the surface lands nowhere in the lightmap.
#define SCENEPICKINGPASS
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/ShaderLibrary/PickingSpaceTransforms.hlsl"
#undef SCENEPICKINGPASS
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

#ifdef YMIR_FILLED_CHANNEL
#define HAVE_MESH_MODIFICATION
AttributesMesh ApplyMeshModification(AttributesMesh v, float3 time) { if (all(v.uv2 == v.uv0)) v.uv2 = 0; return v; }
#endif

void GetSurfaceAndBuiltinData(FragInputs i, float3 V, inout PositionInputs posInput, out SurfaceData surfaceData, out BuiltinData builtinData)
{
    ZERO_INITIALIZE(SurfaceData, surfaceData);
#ifdef YMIR_BEFORE_SHADING
    YMIR_BEFORE_SHADING(i.positionSS.xy)
#endif
#ifndef VARYINGS_NEED_POSITION_WS
    ZERO_BUILTIN_INITIALIZE(builtinData); builtinData.opacity = 1;   // Shadows: only the depth counts.
#else
    float3 up = i.tangentToWorld[2];
    YmirSurface s;
#ifdef YMIR_FULL_SURFACE
    YmirFrom = i.positionRWS; YmirEye = V; YmirPixel = i.positionSS.xy;
#endif
    YmirShade(GetAbsolutePositionWS(i.positionRWS), up, i.tangentToWorld[0], i.tangentToWorld[1], i.texCoord0.xy, i.texCoord2.xy, i.texCoord3.xy, i.color, s);
    surfaceData.materialFeatures = MATERIALFEATUREFLAGS_LIT_STANDARD;
    surfaceData.baseColor = s.albedo; surfaceData.metallic = s.metallic; surfaceData.perceptualSmoothness = s.smoothness;
    surfaceData.ambientOcclusion = 1; surfaceData.specularOcclusion = 1;
#ifdef YMIR_FULL_SURFACE
    surfaceData.ambientOcclusion = YmirOcclusion;
#endif
    surfaceData.ior = 1; surfaceData.transmittanceColor = 1; surfaceData.atDistance = 1;
    surfaceData.normalWS = s.normal; surfaceData.geomNormalWS = up;
#if HAVE_DECALS
    if (_EnableDecals)
    {
        float alpha = s.alpha;
        DecalSurfaceData decal = GetDecalSurfaceData(posInput, i, alpha);
    #ifdef DECAL_SURFACE_GRADIENT
        float3 gradient = SurfaceGradientFromPerturbedNormal(up, s.normal);
        ApplyDecalToSurfaceData(decal, up, surfaceData, gradient);
        surfaceData.normalWS = SurfaceGradientResolveNormal(up, gradient);
    #else
        ApplyDecalToSurfaceData(decal, up, surfaceData);
    #endif
    }
#endif
    surfaceData.tangentWS = Orthonormalize(abs(up.z) > .98 ? float3(1, 0, 0) : cross(up, float3(0, 0, 1)), surfaceData.normalWS);
#ifdef DEBUG_DISPLAY
    ApplyDebugToSurfaceData(i.tangentToWorld, surfaceData);
#endif
#ifdef YMIR_FULL_SURFACE
    InitBuiltinData(posInput, s.alpha, surfaceData.normalWS, -up, i.texCoord1, i.texCoord2, builtinData);
#else
    InitBuiltinData(posInput, s.alpha, surfaceData.normalWS, -up, 0, 0, builtinData);
#endif
    // Lamps look equally bright at every exposure, as in the other pipelines.
#if SHADERPASS == SHADERPASS_LIGHT_TRANSPORT
    builtinData.emissiveColor = s.emission;   // No exposure while light is baked: its inverse is not a number.
#else
    builtinData.emissiveColor = s.emission * GetInverseCurrentExposureMultiplier();
#endif
    PostInitBuiltinData(V, posInput, surfaceData, builtinData);
#endif
}

#if SHADERPASS == SHADERPASS_GBUFFER
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/RenderPipeline/ShaderPass/ShaderPassGBuffer.hlsl"
#elif SHADERPASS == SHADERPASS_FORWARD
#ifdef YMIR_EDGE
// An opaque surface that blends: HDRP would set its alpha to 1.
#define ApplyBlendMode(diffuse, specular, opacity) float4(((diffuse) + (specular)) * (opacity), opacity)
#endif
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/RenderPipeline/ShaderPass/ShaderPassForward.hlsl"
#elif SHADERPASS == SHADERPASS_LIGHT_TRANSPORT
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/RenderPipeline/ShaderPass/ShaderPassLightTransport.hlsl"
#elif SHADERPASS == SHADERPASS_MOTION_VECTORS
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/RenderPipeline/ShaderPass/ShaderPassMotionVectors.hlsl"
#else
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/RenderPipeline/ShaderPass/ShaderPassDepthOnly.hlsl"
#endif
#endif
