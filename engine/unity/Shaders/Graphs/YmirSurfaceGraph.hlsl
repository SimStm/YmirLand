#ifndef YMIR_SURFACE_GRAPH
#define YMIR_SURFACE_GRAPH
// What the sub graphs call. Axes: how a texture was turned and mirrored (1,0,0,1 = not at all); it travels from the tiling to the parallax and to the normal.
#include "../YmirTileBreak.hlsl"
#include "../YmirRelief.hlsl"
#define YMIR_AXES(r) float4(r.turn[0], r.turn[1])

void YmirSurfaceCells_float(float2 UV, float Cells, float Seam, float Ragged, float Turn, float Mirror, float Scale, float2 Pixel, out float2 Out, out float2 DDX, out float2 DDY, out float4 Axes)
{ YmirTileRead r = YmirTileCellsDither(UV, ddx(UV), ddy(UV), Cells, Seam, Ragged, float3(Turn, Mirror, Scale), YmirTileDither(floor(Pixel))); Out = r.uv; DDX = r.dx; DDY = r.dy; Axes = YMIR_AXES(r); }

void YmirSurfacePieces_float(float2 UV, float2 Pieces, float Bond, float Start, out float2 Out, out float2 DDX, out float2 DDY)
{ YmirTileRead r = YmirTilePieces(UV, ddx(UV), ddy(UV), Pieces, Bond, Start); Out = r.uv; DDX = r.dx; DDY = r.dy; }

void YmirSurfaceParallax_float(UnityTexture2D HeightMap, float2 UV, float2 DDX, float2 DDY, float4 Axes, float3 View, float Height, float Fine, float MaxSteps, out float2 Out, out float Depth)
{
    // Fades out where the relief is smaller than a pixel.
    float3 view = normalize(View); float2 ray = -mul(float2x2(Axes.xy, Axes.zw), view.xy) * (Height * YmirReliefFade(Height, DDX, DDY, 1) / max(view.z, .1));
    float3 p = float3(UV, 0); [branch] if (dot(ray, ray) > 0) p = YmirRelief(HeightMap.tex, HeightMap.samplerstate, HeightMap.texelSize.zw, UV, DDX, DDY, ray, Fine, (int)MaxSteps); Out = p.xy; Depth = p.z;
}

void YmirSurfaceNormal_float(float3 Normal, float4 Axes, out float3 Out) { Out = float3(mul(Normal.xy, float2x2(Axes.xy, Axes.zw)), Normal.z); }

// The whole surface in one node: smooth seams that run around stones, and relief if Height is above 0. One to three reads of each map.
void YmirSurfaceBlend_float(UnityTexture2D Color, UnityTexture2D NormalMap, UnityTexture2D Mask, UnityTexture2D HeightMap, float2 UV, float3 View, float Height, float Follow, float Cells, float Seam, float Ragged, float Turn, float Mirror, float Scale, out float4 ColorOut, out float3 NormalOut, out float4 MaskOut)
{
    float2 dx = ddx(UV), dy = ddy(UV); YmirTileRead r[3]; YmirTileCells(UV, dx, dy, Cells, Seam, Ragged, float3(Turn, Mirror, Scale), r[0], r[1], r[2]); float3 w = float3(r[0].weight, r[1].weight, r[2].weight), view = normalize(View);
    float fade = YmirReliefFade(Height, dx, dy, 1); float2 ray = -view.xy * (Height * fade / max(view.z, .1));
    [unroll] for (int n = 0; n < 3; n++) { [branch] if (r[n].weight > 0 && fade > 0) r[n].uv = YmirRelief(HeightMap.tex, HeightMap.samplerstate, HeightMap.texelSize.zw, r[n].uv, r[n].dx, r[n].dy, mul(r[n].turn, ray), 3, 24).xy; }
    [branch] if (Follow > 0 && max(w.x, max(w.y, w.z)) < 1)
    {
        float3 h = 0; [unroll] for (int k = 0; k < 3; k++) h[k] = SAMPLE_TEXTURE2D_GRAD(HeightMap.tex, HeightMap.samplerstate, r[k].uv, r[k].dx, r[k].dy).r;
        w = YmirTileByHeight(w, h, Follow); r[0].weight = w.x; r[1].weight = w.y; r[2].weight = w.z;
    }
    ColorOut = 0; NormalOut = 0; MaskOut = 0;
    [unroll] for (int i = 0; i < 3; i++) { [branch] if (r[i].weight > 0) {
        ColorOut += r[i].weight * SAMPLE_TEXTURE2D_GRAD(Color.tex, Color.samplerstate, r[i].uv, r[i].dx, r[i].dy); MaskOut += r[i].weight * SAMPLE_TEXTURE2D_GRAD(Mask.tex, Mask.samplerstate, r[i].uv, r[i].dx, r[i].dy);
        NormalOut += r[i].weight * YmirTileNormal(r[i], UnpackNormal(SAMPLE_TEXTURE2D_GRAD(NormalMap.tex, NormalMap.samplerstate, r[i].uv, r[i].dx, r[i].dy))); } }
    NormalOut = normalize(NormalOut);
}

// Half precision graphs ask for these names. Texture coordinates need full precision, so the work stays in float.
void YmirSurfaceCells_half(float2 UV, float Cells, float Seam, float Ragged, float Turn, float Mirror, float Scale, float2 Pixel, out float2 Out, out float2 DDX, out float2 DDY, out float4 Axes) { YmirSurfaceCells_float(UV, Cells, Seam, Ragged, Turn, Mirror, Scale, Pixel, Out, DDX, DDY, Axes); }
void YmirSurfacePieces_half(float2 UV, float2 Pieces, float Bond, float Start, out float2 Out, out float2 DDX, out float2 DDY) { YmirSurfacePieces_float(UV, Pieces, Bond, Start, Out, DDX, DDY); }
void YmirSurfaceParallax_half(UnityTexture2D HeightMap, float2 UV, float2 DDX, float2 DDY, float4 Axes, float3 View, float Height, float Fine, float MaxSteps, out float2 Out, out float Depth) { YmirSurfaceParallax_float(HeightMap, UV, DDX, DDY, Axes, View, Height, Fine, MaxSteps, Out, Depth); }
void YmirSurfaceNormal_half(float3 Normal, float4 Axes, out float3 Out) { YmirSurfaceNormal_float(Normal, Axes, Out); }
void YmirSurfaceBlend_half(UnityTexture2D Color, UnityTexture2D NormalMap, UnityTexture2D Mask, UnityTexture2D HeightMap, float2 UV, float3 View, float Height, float Follow, float Cells, float Seam, float Ragged, float Turn, float Mirror, float Scale, out float4 ColorOut, out float3 NormalOut, out float4 MaskOut) { YmirSurfaceBlend_float(Color, NormalMap, Mask, HeightMap, UV, View, Height, Follow, Cells, Seam, Ragged, Turn, Mirror, Scale, ColorOut, NormalOut, MaskOut); }
#endif
