#ifndef YMIR_TILE_BREAK
#define YMIR_TILE_BREAK
// Hides the repeat of a tiled texture. No pipeline includes: works in any shader and in Shader Graph.
// A read is a turned, mirrored and shifted copy of the texture: uv, its screen derivatives and the matrix that made it. The derivatives travel along, so mips, anisotropy and later steps (parallax) stay right.
struct YmirTileRead { float2 uv, dx, dy; float2x2 turn; float weight; };

float2 YmirTileHash2(float2 p) { float3 q = frac(p.xyx * float3(.1031, .1030, .0973)); q += dot(q, q.yzx + 33.33); return frac((q.xx + q.yz) * q.zy); }

// amount: x = turn (1 = any angle), y = mirror (0 or 1), z = scale (.2 = up to 20 % larger or smaller)
YmirTileRead YmirTileCell(float2 cell, float2 uv, float2 dx, float2 dy, float3 amount, float weight)
{
    YmirTileRead r = (YmirTileRead)0; r.turn = float2x2(1, 0, 0, 1);
    [branch] if (weight > 0)
    {
        float2 a = YmirTileHash2(cell + .5); float s, c; sincos((a.x - .5) * 6.2831853 * amount.x, s, c);
        float2 far = frac(a * 41.3); float flip = amount.y > .5 && far.x > .5 ? -1 : 1, size = 1 + (a.y * 2 - 1) * amount.z;
        r.turn = float2x2(c * flip, -s, s * flip, c); r.uv = mul(r.turn, uv) * size + far.yx * 7 + a * 3; r.dx = mul(r.turn, dx) * size; r.dy = mul(r.turn, dy) * size; r.weight = weight;
    }
    return r;
}

// Which cells a point belongs to: three ids and their weights (sum 1). One weight is 1 except in the narrow band where cells meet.
// cells: cells per tile. band: width of the seam (0..1). rough: how ragged the seam is.
void YmirTileWeights(float2 uv, float2 dx, float2 dy, float cells, float band, float rough, out float2 c0, out float2 c1, out float2 c2, out float3 w)
{
    float2 p = uv * cells; p += rough * (.16 * sin(p.yx * 5.3 + float2(0, 2)) + .07 * sin(p.yx * 13.7 + p * 4.1) + .035 * sin(p.yx * 31 - p * 11));
    float2 g = float2(p.x - p.y * .57735027, p.y * 1.15470054), i = floor(g), f = g - i; float z = 1 - f.x - f.y; bool up = z < 0;
    w = up ? float3(-z, 1 - f.x, 1 - f.y) : float3(z, f.x, f.y);
    // Never narrower than about two pixels, or seams flicker far away.
    band = max(band, min(.35, 2 * cells * max(length(dx), length(dy))));
    w = max(0, w - max(w.x, max(w.y, w.z)) + band); w /= w.x + w.y + w.z;
    c0 = up ? i + 1 : i; c1 = up ? i + float2(0, 1) : i + float2(1, 0); c2 = up ? i + float2(1, 0) : i + float2(0, 1);
}

// Irregular cells: one read inside a cell, two or three only where cells meet. Skip reads whose weight is 0.
void YmirTileCells(float2 uv, float2 dx, float2 dy, float cells, float band, float rough, float3 amount, out YmirTileRead r0, out YmirTileRead r1, out YmirTileRead r2)
{
    float2 a, b, c; float3 w; YmirTileWeights(uv, dx, dy, cells, band, rough, a, b, c, w);
    r0 = YmirTileCell(a, uv, dx, dy, amount, w.x); r1 = YmirTileCell(b, uv, dx, dy, amount, w.y); r2 = YmirTileCell(c, uv, dx, dy, amount, w.z);
}

// The same cells with always one read: a screen pattern (0..1) picks the read inside a seam.
YmirTileRead YmirTileCellsDither(float2 uv, float2 dx, float2 dy, float cells, float band, float rough, float3 amount, float pattern)
{
    float2 a, b, c; float3 w; YmirTileWeights(uv, dx, dy, cells, band, rough, a, b, c, w);
    return YmirTileCell(pattern < w.x ? a : pattern < w.x + w.y ? b : c, uv, dx, dy, amount, 1);
}

// Bricks, blocks and slabs: every piece comes from another place of the texture, moved by whole pieces, so joints stay in line. One read, no seam.
// pieces: pieces per tile. bond: how far a row is shifted against the last one, in pieces. start: shift of the lowest row.
YmirTileRead YmirTilePieces(float2 uv, float2 dx, float2 dy, float2 pieces, float bond, float start)
{
    float2 p = uv * pieces; float row = floor(p.y), piece = floor(p.x - bond * row - start); float2 move = floor(YmirTileHash2(float2(piece, row) + .5) * pieces);
    YmirTileRead r; r.uv = uv + float2(move.x + bond * move.y, move.y) / pieces; r.dx = dx; r.dy = dy; r.turn = float2x2(1, 0, 0, 1); r.weight = 1; return r;
}

// Lets the higher side win inside a seam, so that it runs around stones instead of through them. heights: of the three reads. follow: 0 = plain blend, 1 = only the height counts.
float3 YmirTileByHeight(float3 w, float3 heights, float follow)
{
    float3 s = w * lerp(1, heights + .05, follow); float most = max(s.x, max(s.y, s.z)); s = max(0, s - most * .92 * follow); return s / max(s.x + s.y + s.z, 1e-6);
}

// A normal read with a turned uv, back in the axes of the surface.
float3 YmirTileNormal(YmirTileRead r, float3 n) { return float3(mul(n.xy, r.turn), n.z); }
float YmirTileDither(float2 pixel) { return frac(52.9829189 * frac(dot(pixel, float2(.06711056, .00583715)))); }
#endif
