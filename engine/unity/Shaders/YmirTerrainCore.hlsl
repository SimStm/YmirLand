#ifndef YMIR_TERRAIN_CORE
#define YMIR_TERRAIN_CORE
// What Ymir/Terrain looks like, the same for all pipelines. Each one declares YMIR_NORMAL(texel, scale) first.
// share: how much of the ground the layers of this pass cover. Below 1 only on terrains with more than eight.
struct YmirLook { float3 albedo, normal; float metallic, smoothness, occlusion, share; };
// The picture of the map takes over with the distance: a forest seen from afar is the colour of its trees, not of its soil.
// _YmirMoved: how far a TerrainStreamer moved the world. The grid keeps the axes of the world, so eye is good for the position too.
Texture2D _Picture; float4 _YmirMoved;
void YmirPicture(inout YmirLook o, float3 up, float3 eye, SamplerState s)
{
    float2 at = (_WorldSpaceCameraPos.xz - eye.xz - _YmirMoved.xz - _PictureArea.xy) * _PictureArea.zw, dx = ddx(at), dy = ddy(at);
    float far = smoothstep(_PictureFrom, max(_PictureTo, _PictureFrom + 1), length(eye)), much = lerp(_PictureNear, _PictureFar, far);
    // The colours that Unity bakes for the distance have no shade nor bumps of the stones: without this, the patches where they start would show.
    far *= _PictureFar; o.occlusion = lerp(o.occlusion, 1, far); o.normal = normalize(lerp(o.normal, up, far));
    [branch] if (much > 0) { o.albedo = lerp(o.albedo, _Picture.SampleGrad(s, saturate(at), dx, dy).rgb, much); o.smoothness *= 1 - .7 * much; o.metallic *= 1 - much; }
}
#ifdef YMIR_BASE
// Far away: the colors Unity baked for the whole terrain.
Texture2D _MainTex, _MetallicTex; SamplerState sampler_MainTex;
YmirLook YmirSample(float2 place, float3 ground, float3 up, float3 eye)
{
    float4 c = _MainTex.Sample(sampler_MainTex, place); YmirLook o; o.albedo = c.rgb; o.smoothness = c.a; o.metallic = _MetallicTex.Sample(sampler_MainTex, place).r; o.occlusion = o.share = 1; o.normal = up; YmirPicture(o, up, eye, sampler_MainTex); return o;
}
#else
// Up to eight layers in one pass, so that heights decide between all of them. A layer is read only where it shows, from above or from the side, and its repeat is hidden.
#include "YmirTileBreak.hlsl"
#ifdef _RELIEF
#include "YmirRelief.hlsl"
#endif
Texture2D _Control0, _Control1; SamplerState sampler_Control0, sampler_Splat0;
#define YMIR_TEXTURES(n) Texture2D _Splat##n, _Normal##n, _Mask##n;
YMIR_TEXTURES(0) YMIR_TEXTURES(1) YMIR_TEXTURES(2) YMIR_TEXTURES(3) YMIR_TEXTURES(4) YMIR_TEXTURES(5) YMIR_TEXTURES(6) YMIR_TEXTURES(7)
#define YMIR_LAYER(n) float4 _Splat##n##_ST, _DiffuseRemapScale##n, _MaskMapRemapOffset##n, _MaskMapRemapScale##n; float _Metallic##n, _Smoothness##n, _NormalScale##n, _LayerHasMask##n;
CBUFFER_START(_Terrain)
    YMIR_LAYER(0) YMIR_LAYER(1) YMIR_LAYER(2) YMIR_LAYER(3) YMIR_LAYER(4) YMIR_LAYER(5) YMIR_LAYER(6) YMIR_LAYER(7)
    float4 _Control0_TexelSize;
CBUFFER_END

// The point on the terrain: place 0..1, height in meters, both with their screen derivatives; how much each axis is seen (x, y = from above, z).
// slide: how far the view moves along the ground while it goes one meter deeper; it fades out with the distance.
struct YmirPoint { float2 at, atX, atY; float3 height; float2 size; float3 up, axes, slide; };

// axis 0: seen along x, the texture lies in z and height. 1: from above. 2: seen along z.
void YmirPlane(YmirPoint p, int axis, float4 st, out float2 uv, out float2 dx, out float2 dy)
{
    if (axis == 1) { uv = p.at * st.xy + st.zw; dx = p.atX * st.xy; dy = p.atY * st.xy; return; }
    float2 s = axis == 0 ? float2(st.y, st.x / p.size.x) : float2(st.x, st.y / p.size.y);
    uv = float2(axis == 0 ? p.at.y : p.at.x, p.height.x) * s; dx = float2(axis == 0 ? p.atX.y : p.atX.x, p.height.y) * s; dy = float2(axis == 0 ? p.atY.y : p.atY.x, p.height.z) * s;
}
float3 YmirAxes(YmirPoint p, float side) { return side > .5 ? p.axes : float3(0, 1, 0); }
// turn: how far the pieces of a layer turn. Below 0 the layer repeats as it is, in one piece.
float3 YmirAmount(int axis, float turn) { return turn < 0 ? 0 : float3(axis == 1 ? turn : turn * _SideTurn, turn > 0 ? 1 : 0, _Resize); }
void YmirWhole(float turn, inout float2 cell, inout float3 part) { if (turn < 0) { cell = 0; part = float3(1, 0, 0); } }

// Two reads of one layer meet: the higher stone wins, instead of both showing through each other. best: the strongest read so far. Returns how much the new one replaces.
float YmirWins(float weight, float height, inout float best)
{
    float s = weight * lerp(1, height + .05, _HeightBlend), t = best > 0 ? saturate((s / max(best, 1e-5) - 1) / lerp(2, .36, _HeightBlend) + .5) : 1; best = max(best, s); return t;
}

// One body for all layers, which only picks the texture: written out once per layer, a single variant took two minutes to compile.
struct YmirLayer { float4 st, tint, remap, offset; float metallic, smoothness, bump, hasMask; };
#define YMIR_PICK(DO) switch (n) { case 0: DO(0) break; case 1: DO(1) break; case 2: DO(2) break; case 3: DO(3) break; case 4: DO(4) break; case 5: DO(5) break; case 6: DO(6) break; default: DO(7) break; }
YmirLayer YmirOf(uint n)
{
    YmirLayer l;
    #define YMIR_OF(i) l.st = _Splat##i##_ST; l.tint = _DiffuseRemapScale##i; l.remap = _MaskMapRemapScale##i; l.offset = _MaskMapRemapOffset##i; l.metallic = _Metallic##i; l.smoothness = _Smoothness##i; l.bump = _NormalScale##i; l.hasMask = _LayerHasMask##i;
    [flatten] YMIR_PICK(YMIR_OF) return l;
}
float4 YmirMask(uint n, YmirTileRead r)
{
    float4 t;
    #define YMIR_MASK(i) t = _Mask##i.SampleGrad(sampler_Splat0, r.uv, r.dx, r.dy);
    [branch] YMIR_PICK(YMIR_MASK) return t;
}
#ifdef _RELIEF
float YmirDepthRead(uint n, float2 uv, float lod)
{
    float t;
    #define YMIR_DEPTH(i) t = _Mask##i.SampleLevel(sampler_Splat0, uv, lod).b;
    [branch] YMIR_PICK(YMIR_DEPTH) return t;
}
float2 YmirMaskSize(uint n)
{
    float2 t;
    #define YMIR_SIZE(i) _Mask##i.GetDimensions(t.x, t.y);
    [branch] YMIR_PICK(YMIR_SIZE) return t;
}
float3 YmirReliefOf(uint n, float2 size, float2 uv, float2 dx, float2 dy, float2 ray, float reach, int most)
{
    #define YMIR_BLUE(at, lod) YmirDepthRead(n, at, lod)
    YMIR_RELIEF_SEARCH(YMIR_BLUE)
}
// Where the view meets the relief of one read of a layer. depth: in meters.
float2 YmirSink(uint n, YmirPoint p, int axis, float4 st, YmirTileRead r, float depth)
{
    YmirPoint q = p; q.atX = p.slide.xz / p.size; q.height.y = p.slide.y; float2 uv, ray, none; YmirPlane(q, axis, st, uv, ray, none);
    float2 scale = abs(axis == 1 ? st.xy / p.size : axis == 0 ? float2(st.y / p.size.y, st.x / p.size.x) : float2(st.x / p.size.x, st.y / p.size.y));
    float fade = YmirReliefFade(depth * max(scale.x, scale.y), r.dx, r.dy, 1); ray *= depth * fade;
    [branch] if (dot(ray, ray) > 0) r.uv = YmirReliefOf(n, YmirMaskSize(n), r.uv, r.dx, r.dy, mul(r.turn, ray), _ReliefStep, (int)_ReliefMost).xy;
    return r.uv;
}
#endif
float YmirMean(uint n)
{
    float t;
    #define YMIR_MEAN(i) t = _Mask##i.SampleLevel(sampler_Splat0, .5, 16).b;
    [branch] YMIR_PICK(YMIR_MEAN) return t;
}
void YmirColor(uint n, YmirTileRead r, out float4 color, out float4 normal)
{
    #define YMIR_COLOR(i) color = _Splat##i.SampleGrad(sampler_Splat0, r.uv, r.dx, r.dy); normal = _Normal##i.SampleGrad(sampler_Splat0, r.uv, r.dx, r.dy);
    [branch] YMIR_PICK(YMIR_COLOR)
}

// Height of a layer: blue of its mask, compared with its own average (the last mip). Otherwise a layer with a bright map would cover the others everywhere and change the colour of a meadow.
float YmirHeight(uint n, YmirLayer l, YmirPoint p, float turn, float side)
{
    float3 axes = YmirAxes(p, side); float sum = 0, best = 0;
    [loop] for (int a = 0; a < 3; a++) [branch] if (axes[a] > 0)
    {
        float2 uv, dx, dy; YmirPlane(p, a, l.st, uv, dx, dy); float2 c0, c1, c2; float3 part; YmirTileWeights(uv, dx, dy, _Cells, _Seam, _Ragged, c0, c1, c2, part); YmirWhole(turn, c0, part);
        [loop] for (int k = 0; k < 3; k++) [branch] if (part[k] > 0) { YmirTileRead r = YmirTileCell(k == 0 ? c0 : k == 1 ? c1 : c2, uv, dx, dy, YmirAmount(a, turn), 1); if (turn < 0) r.uv = uv; float h = YmirMask(n, r).b; sum = lerp(sum, h, YmirWins(axes[a] * part[k], h, best)); }
    }
    return (sum - YmirMean(n)) * l.remap.b;
}

void YmirAdd(inout YmirLook look, float share, uint n, YmirLayer l, YmirPoint p, float turn, float side, float depth)
{
    float3 axes = YmirAxes(p, side), bent = 0, u = p.up; float4 color = 0, m = 0; float best = 0;
    [loop] for (int a = 0; a < 3; a++) [branch] if (axes[a] > 0)
    {
        float2 uv, dx, dy; YmirPlane(p, a, l.st, uv, dx, dy); float2 c0, c1, c2; float3 part; YmirTileWeights(uv, dx, dy, _Cells, _Seam, _Ragged, c0, c1, c2, part); YmirWhole(turn, c0, part);
        [loop] for (int k = 0; k < 3; k++) [branch] if (part[k] > 0)
        {
            YmirTileRead r = YmirTileCell(k == 0 ? c0 : k == 1 ? c1 : c2, uv, dx, dy, YmirAmount(a, turn), 1); if (turn < 0) r.uv = uv; // As it is: not shifted either.
        #ifdef _RELIEF
            [branch] if (l.hasMask > .5 && depth > 0) r.uv = YmirSink(n, p, a, l.st, r, depth);
        #endif
            float4 t = .5; [branch] if (l.hasMask > .5) t = YmirMask(n, r);
            float w = YmirWins(axes[a] * part[k], t.b, best);
            [branch] if (w > 0)
            {
                float4 c, texel; YmirColor(n, r, c, texel); m = lerp(m, t, w); color = lerp(color, c, w); float3 b = YmirTileNormal(r, YMIR_NORMAL(texel, l.bump));
                bent = lerp(bent, normalize(a == 0 ? float3(b.z * u.x, b.y + u.y, b.x + u.z) : a == 1 ? float3(b.x + u.x, b.z * u.y, b.y + u.z) : float3(b.x + u.x, b.y + u.y, b.z * u.z)), w);
            }
        }
    }
    m = m * l.remap + l.offset;
    look.albedo += share * color.rgb * l.tint.rgb; look.normal += share * bent; look.metallic += share * lerp(l.metallic, m.r, l.hasMask); look.occlusion += share * (l.hasMask > .5 ? m.g : 1); look.smoothness += share * lerp(color.a * l.smoothness, m.a, l.hasMask);
}

#define YMIR_ONE(n) ((n & 3) == uint4(0, 1, 2, 3) ? 1.0 : 0.0)

// place: 0..1 over the terrain. ground: position in the axes of the terrain, in meters. up: its normal. eye: from there to the camera, in meters.
YmirLook YmirSample(float2 place, float3 ground, float3 up, float3 eye)
{
    YmirPoint p; p.at = place; p.atX = ddx(place); p.atY = ddy(place); p.height = float3(ground.y, ddx(ground.y), ddy(ground.y)); p.up = up;
    p.size = ground.xz / max(place, 1e-6); p.size = place.x < 1e-3 ? p.size.yy : place.y < 1e-3 ? p.size.xx : p.size;
    float3 a = abs(up); a.y *= _SideFrom; a = max(0, a - max(a.x, max(a.y, a.z)) + _SideBand); p.axes = a / (a.x + a.y + a.z);

    p.slide = 0;
    float3 toEye = eye;
#ifdef _RELIEF
    float far = length(eye), toUp; eye /= max(far, 1e-5); toUp = dot(eye, up); p.slide = (up * toUp - eye) * (saturate(3 - 3 * far / _ReliefFar) / max(toUp, .1)); bool close = far < _ReliefFar;
#endif

    float2 control = (place * (_Control0_TexelSize.zw - 1) + .5) * _Control0_TexelSize.xy; float4 wa = _Control0.SampleLevel(sampler_Control0, control, 0), wb = _Control1.SampleLevel(sampler_Control0, control, 0);
    float total = dot(wa, 1) + dot(wb, 1), share = saturate(total);
#ifdef YMIR_ADD
    clip(share - .005);
#endif
#ifdef YMIR_TERRAIN_HDRP
    // HDRP has no second round for a ninth layer: what only that one covers takes the first layer instead of black.
    if (total < .004) { wa = float4(1, 0, 0, 0); total = share = 1; }
#endif
    wa /= max(total, 1e-4); wb /= max(total, 1e-4); wa = wa < .004 ? 0 : wa; wb = wb < .004 ? 0 : wb;
    float2 most2 = max(max(wa.xy, wa.zw), max(wb.xy, wb.zw)); float most = max(most2.x, most2.y);
    // Where a pixel covers more than the stones, they mix inside it: back to the painted shares, or whole meadows would change colour with the distance.
    float follow = _HeightBlend * smoothstep(.35, .04, max(length(ddx(ground)), length(ddy(ground))));
    [branch] if (most < .99 && follow > 0)
    {
        float4 plainA = wa, plainB = wb;
        // Only here all layers are read, one texture each. Most of them lose and are not read again.
        // With 6.5 a layer wins about as often as it is painted, so the mean colour stays that of the paint.
        [loop] for (uint n = 0; n < 8; n++)
        {
            float4 one = YMIR_ONE(n); bool low = n < 4; float w = dot(low ? wa : wb, one);
            [branch] if (w > 0) { YmirLayer l = YmirOf(n); [branch] if (l.hasMask > .5) { w *= exp(6.5 * _HeightBlend * YmirHeight(n, l, p, dot(low ? _TurnA : _TurnB, one), dot(low ? _SideA : _SideB, one))); if (low) wa = lerp(wa, w, one); else wb = lerp(wb, w, one); } }
        }
        most2 = max(max(wa.xy, wa.zw), max(wb.xy, wb.zw)); float floor_ = max(most2.x, most2.y) * (1 - _HeightBand); wa = max(0, wa - floor_); wb = max(0, wb - floor_);
        total = max(dot(wa, 1) + dot(wb, 1), 1e-6); wa = lerp(plainA, wa / total, follow); wb = lerp(plainB, wb / total, follow);
    }
    total = max(dot(wa, 1) + dot(wb, 1), 1e-6); wa /= total; wb /= total;
    YmirLook o = (YmirLook)0; o.share = share;
    [loop] for (uint i = 0; i < 8; i++)
    {
        float4 one = YMIR_ONE(i); bool low = i < 4; float w = dot(low ? wa : wb, one);
    #ifdef _RELIEF
        float depth = close ? dot(low ? _ReliefA : _ReliefB, one) : 0;
    #else
        const float depth = 0;
    #endif
        [branch] if (w > .003) YmirAdd(o, w, i, YmirOf(i), p, dot(low ? _TurnA : _TurnB, one), dot(low ? _SideA : _SideB, one), depth);
    }
    o.normal = normalize(o.normal + up * 1e-4); YmirPicture(o, up, toEye, sampler_Splat0); return o;
}
#endif
#endif
