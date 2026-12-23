# Photos up to 8K and walking

Take pictures of the terrain in up to 8192 × 8192 pixels, or walk on it at eye height.

## TL;DR

1. Frame the terrain in the 3D view.
2. Click **Snapshot** for a picture of the view, or **2K – 8K** for a large square one.
3. Choose the size, wait for the tiles and click **Save PNG**.
4. To walk, click the footprints button and use `W` `A` `S` `D`.

## Inspect the terrain in 8K {#photo}

1. Frame the terrain in 3D and adjust lighting. **Snapshot** saves the viewport. For a square image, click **2K – 8K**. Opening the preview stops the turntable.
2. Choose **8K** and watch the 64 tiles fill in. If memory is tight, click **Cancel** or choose **2K**. An 8192 × 8192 RGBA image takes 256 MiB before compression. The browser needs extra memory for the scene, display and PNG encoding.

![8K preview](/images/ui/photo8k.webp)

3. Click **1:1** and scroll to inspect a slope. **Fit** restores the complete picture. **Save PNG** preserves transparency around the terrain and includes a credit strip for attributed geographic data.

![Actual size inspection](/images/ui/photoDetail.webp)

Photo resolution controls image pixels. To add geometric detail, also increase terrain resolution and preview mesh density before opening the photo. In a local mountains test, summed browser working sets rose from 909 MiB before the test to a sampled peak of 2024 MiB during the 8K stage. This sum can count shared pages more than once and excludes dedicated GPU memory.

## Walk on the terrain {#walk}

1. Click the footprints button at the bottom of the 3D view.
2. Move with `W` `A` `S` `D` or the arrows, drag to look around and hold `Shift` to run.
3. Set **Eye height**, in metres, in **Display**.
4. Press `Esc` to go back to the earlier camera.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The 8K picture stops | the browser ran out of memory | choose **2K**, or close other programs |
| The picture is soft up close | the terrain has fewer samples than the picture has pixels | raise **Resolution** and **On-screen quality** first |

## Related

- [Display and light](display.md)
- [Large terrains and the graphics card](../terrain/large-terrains.md)
