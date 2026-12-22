# Tiled high-resolution stills

YL-056 adds square 2K, 4K and 8K PNGs from the current mesh and camera. Each draw covers a 1024 square subfrustum. A CPU canvas assembles the photo. The existing quick snapshot retains the viewport aspect. No change to graph or export sample counts.

Build web, run `node scripts/docs_screenshots.mjs --photo` then `python scripts/check_photo.py`. The browser test saves all three sizes, opens 1:1, repeats 2K and cancels a second 8K render. The checker compares all repeated RGBA pixels, checks dimensions, center crossings and reduced framing. Local output lives under out/photo in timestamped directories.

Local Windows headless browser run 1797858750272. Working sets summed over the browser processes listed by CDP before rendering, sampled through PNG download. Baseline 908.9 MiB, 2K 991.6, 4K 1338.9, 8K 2024.3 across 18 samples. Observed 8K readiness in 1780 ms including UI automation. These sequential observations can include shared pages and previous allocations. Sampling can miss short peaks and does not measure dedicated GPU memory. Repeated 2K matched exactly in this session. Cross-device reproducibility remains unverified.
