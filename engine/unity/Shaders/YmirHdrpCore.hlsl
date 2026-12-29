#ifndef YMIR_HDRP_CORE
#define YMIR_HDRP_CORE
// What an HDRP sub shader needs before it declares its properties. YmirHdrp.hlsl follows inside each pass.
#include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Common.hlsl"
#include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Texture.hlsl"
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/ShaderLibrary/ShaderVariables.hlsl"
#include "Packages/com.unity.render-pipelines.high-definition/Runtime/RenderPipeline/ShaderPass/ShaderPass.cs.hlsl"
#include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Packing.hlsl"
struct YmirSurface { float3 albedo, normal, emission; float metallic, smoothness, alpha; };
#ifdef SCENEPICKINGPASS
float4 _SelectionID;
#endif
#ifdef SCENESELECTIONPASS
int _ObjectId, _PassValue;
#endif
#endif
