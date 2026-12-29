#ifndef YMIR_SURFACE_PROPERTIES
#define YMIR_SURFACE_PROPERTIES
// One layout for all passes of a pipeline: the SRP Batcher needs it.
CBUFFER_START(UnityPerMaterial)
    float4 _BaseMap_ST, _HeightMap_TexelSize, _Pieces;
    half4 _BaseColor;
    float _BumpScale, _Metallic, _Occlusion, _Smoothness, _Cells, _Seam, _Ragged, _FollowHeight, _Turn, _Mirror, _Resize, _Relief, _ReliefStep, _ReliefMost, _ReliefPixels, _ContactWidth, _ContactRagged;
CBUFFER_END
#endif
