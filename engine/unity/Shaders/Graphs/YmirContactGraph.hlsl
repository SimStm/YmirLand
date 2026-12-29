#ifndef YMIR_CONTACT_GRAPH
#define YMIR_CONTACT_GRAPH
// What the sub graph Ymir Ground Contact calls. Position and normals are those of the world. The normal comes back in the world too: set Fragment Normal Space to World in the graph.
#include "../YmirContact.hlsl"
void YmirGroundContact_float(float3 Position, float3 Up, float3 Color, float3 Normal, float Smoothness, float Metallic, float Occlusion, float Width, float Ragged, out float3 ColorOut, out float3 NormalOut, out float SmoothnessOut, out float MetallicOut, out float OcclusionOut)
{
    YmirContactLook o; o.albedo = Color; o.normal = Normal; o.metallic = Metallic; o.smoothness = Smoothness; o.occlusion = Occlusion;
#if defined(SHADERGRAPH_PREVIEW) || defined(SHADER_STAGE_RAY_TRACING)
    // No ground here.
#else
    YmirContact(Position, ddx(Position), ddy(Position), normalize(Up), Width, Ragged, o);
#endif
    ColorOut = o.albedo; NormalOut = o.normal; SmoothnessOut = o.smoothness; MetallicOut = o.metallic; OcclusionOut = o.occlusion;
}
void YmirGroundContact_half(float3 Position, float3 Up, float3 Color, float3 Normal, float Smoothness, float Metallic, float Occlusion, float Width, float Ragged, out float3 ColorOut, out float3 NormalOut, out float SmoothnessOut, out float MetallicOut, out float OcclusionOut)
{ YmirGroundContact_float(Position, Up, Color, Normal, Smoothness, Metallic, Occlusion, Width, Ragged, ColorOut, NormalOut, SmoothnessOut, MetallicOut, OcclusionOut); }
#endif
