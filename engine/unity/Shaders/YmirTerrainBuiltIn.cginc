#ifndef YMIR_TERRAIN_BUILTIN
#define YMIR_TERRAIN_BUILTIN
// Ymir/Terrain as a surface shader. The surface compiler reads old HLSL only, so it sees a stand-in instead of the layers.
struct Input { float2 place; float3 ground; float3 worldNormal; INTERNAL_DATA UNITY_FOG_COORDS(4) };
#ifdef INSTANCING_ON
sampler2D _TerrainHeightmapTexture, _TerrainNormalmapTexture; float4 _TerrainHeightmapRecipSize, _TerrainHeightmapScale;
#endif
UNITY_INSTANCING_BUFFER_START(Terrain)
UNITY_DEFINE_INSTANCED_PROP(float4, _TerrainPatchInstanceData)
UNITY_INSTANCING_BUFFER_END(Terrain)
#ifdef _ALPHATEST_ON
sampler2D _TerrainHolesTexture;
#endif
#ifndef SHADER_TARGET_SURFACE_ANALYSIS
float4 _TurnA, _TurnB, _SideA, _SideB, _ReliefA, _ReliefB, _PictureArea; float _PictureFar, _PictureNear, _PictureFrom, _PictureTo, _HeightBlend, _HeightBand, _SideFrom, _SideBand, _SideTurn, _Cells, _Seam, _Ragged, _Resize, _ReliefFar, _ReliefStep, _ReliefMost;
#define YMIR_NORMAL(texel, scale) UnpackNormalWithScale(texel, scale)
#include "YmirTerrainCore.hlsl"
#endif
void Vert(inout appdata_full v, out Input o)
{
    UNITY_INITIALIZE_OUTPUT(Input, o);
#ifdef INSTANCING_ON
    float4 d = UNITY_ACCESS_INSTANCED_PROP(Terrain, _TerrainPatchInstanceData); float2 c = (v.vertex.xy + d.xy) * d.z, at = c * _TerrainHeightmapRecipSize.zw;
    v.vertex.xz = c * _TerrainHeightmapScale.xz; v.vertex.y = UnpackHeightmap(tex2Dlod(_TerrainHeightmapTexture, float4((c + .5) * _TerrainHeightmapRecipSize.xy, 0, 0))) * _TerrainHeightmapScale.y;
    v.normal = float3(0, 1, 0); v.texcoord = v.texcoord1 = v.texcoord2 = v.texcoord3 = float4(at, 0, 0);
#endif
    v.tangent = float4(cross(v.normal, float3(0, 0, 1)), -1); o.place = v.texcoord.xy; o.ground = v.vertex.xyz;
    float4 pos = UnityObjectToClipPos(v.vertex); UNITY_TRANSFER_FOG(o, pos);
}
void Surf(Input i, inout SurfaceOutputStandard o)
{
#ifdef _ALPHATEST_ON
    clip(tex2D(_TerrainHolesTexture, i.place).r < .0005 ? -1 : 1);
#endif
#ifdef SHADER_TARGET_SURFACE_ANALYSIS
    o.Albedo = i.ground + i.place.xyx; o.Normal = float3(i.place, 1); o.Metallic = o.Smoothness = o.Occlusion = o.Alpha = i.place.x + WorldNormalVector(i, float3(0, 0, 1)).x;
#elif defined(UNITY_PASS_SHADOWCASTER)
    o.Albedo = 0; o.Alpha = 1;   // Shadows: only holes count. DXC keeps a rest of the layers that nothing reads, and that does not compile.
#else
    float3 t = WorldNormalVector(i, float3(1, 0, 0)), b = WorldNormalVector(i, float3(0, 1, 0)), n = WorldNormalVector(i, float3(0, 0, 1));
    #ifdef INSTANCING_ON
    float3 up = normalize(tex2D(_TerrainNormalmapTexture, (i.place / _TerrainHeightmapRecipSize.zw + .5) * _TerrainHeightmapRecipSize.xy).rgb * 2 - 1);
    #else
    float3 up = normalize(n);
    #endif
    YmirLook look = YmirSample(i.place, i.ground, up, mul(unity_WorldToObject, float4(_WorldSpaceCameraPos, 1)).xyz - i.ground); o.Albedo = look.albedo; o.Metallic = look.metallic; o.Smoothness = look.smoothness; o.Occlusion = look.occlusion; o.Alpha = look.share;
    o.Normal = normalize(float3(dot(t, look.normal), dot(b, look.normal), dot(n, look.normal)));
#endif
}
void Final(Input i, SurfaceOutputStandard o, inout fixed4 color)
{
    color.rgb *= o.Alpha; color.a = 1;
#ifdef YMIR_ADD
    UNITY_APPLY_FOG_COLOR(i.fogCoord, color, fixed4(0, 0, 0, 0));
#else
    UNITY_APPLY_FOG(i.fogCoord, color);
#endif
}
void FinalG(Input i, SurfaceOutputStandard o, inout half4 a, inout half4 b, inout half4 c, inout half4 e) { a *= o.Alpha; b *= o.Alpha; c *= o.Alpha; e *= o.Alpha; }
#endif
