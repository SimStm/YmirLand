#ifndef YMIR_RELIEF
#define YMIR_RELIEF
// Parallax occlusion mapping at the price of a few reads. No pipeline includes: works in any shader and in Shader Graph.
// Two savings: the height is read from the one mip that matches the pixel, without the anisotropic filter (most of the cost of a usual search), and the number of steps
// follows how many texels of that mip the ray really crosses: flat views near the eye get many, everything else a few. Two crossings of lines then find the surface.
// ray: how far uv moves from the top of the relief to its bottom. size: texels of the map. reach: texels per step (2 = fine, 4 = fast). most: limit of steps.
// Returns the moved uv in xy and the depth reached in z, 0 (top) to 1 (bottom). The height is in the red channel.
// The search itself, for a map that is read by YMIR_READ(uv, lod): the layers of a terrain pick theirs by number.
#define YMIR_RELIEF_SEARCH(YMIR_READ) \
    float2 a = dx * size, b = dy * size; float small = min(dot(a, a), dot(b, b)), large = max(dot(a, a), dot(b, b)), lod = max(0, .5 * log2(max(small, large / 64))); \
    int steps = (int)clamp(ceil(length(ray * size) * exp2(-lod) / reach), 1, most); float3 step = float3(ray, 1) / steps, p = float3(uv, 0); float over = 0, last = 0; \
    [loop] for (int i = 0; i <= steps; i++) { over = 1 - YMIR_READ(p.xy, lod) - p.z; if (over <= 0) break; last = over; p += step; } \
    if (last <= 0) return float3(uv, 0); \
    /* The surface lies between here and one step back. */ \
    float3 low = p - step, high = p; float f = last, g = min(over, -1e-5); float3 m = lerp(low, high, f / (f - g)); \
    float h = 1 - YMIR_READ(m.xy, lod) - m.z; if (h > 0) { low = m; f = h; } else { high = m; g = min(h, -1e-5); } \
    m = lerp(low, high, f / (f - g)); return float3(m.xy, saturate(m.z));
float3 YmirRelief(Texture2D map, SamplerState smp, float2 size, float2 uv, float2 dx, float2 dy, float2 ray, float reach, int most)
{
    #define YMIR_RED(at, lod) map.SampleLevel(smp, at, lod).r
    YMIR_RELIEF_SEARCH(YMIR_RED)
}
// How much of the relief is worth drawing: 0 where it is smaller than a pixel, 1 where it is clearly larger. height: depth of the relief in uv. The normal map does the rest.
float YmirReliefFade(float height, float2 dx, float2 dy, float pixels) { return saturate(height / (pixels * sqrt(max(min(dot(dx, dx), dot(dy, dy)), 1e-14))) - 1); }
#endif
