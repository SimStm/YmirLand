# Photos up to 8K and walking

Take pictures of the terrain in up to 8192 × 8192 pixels, or walk on it at eye height.

## TL;DR

1. Frame the terrain in the 3D view.
2. Click **Snapshot** for a picture of the view, or **2K – 8K** for a large square one.
3. Choose the size, wait for the tiles and click **Save PNG**.
4. To walk, click the footprints button and use `W` `A` `S` `D`.

## Take a large picture {#photo}

1. Frame the terrain in the 3D view and set the light.
2. Click **2K – 8K**. For a picture of the view as it is, click **Snapshot** instead.
3. Choose **8K** and wait for the 64 tiles.
4. Click **1:1** and scroll to look at a slope in its real size.
5. Click **Fit** to see the whole picture again.
6. Click **Save PNG**. The area around the terrain is transparent.

![8K preview](/images/ui/photo8k.webp)

![Actual size inspection](/images/ui/photoDetail.webp)

- An 8K picture takes about 1 GB more memory in the browser. Choose **2K** when memory is short.
- The size of the photo changes only its pixels. For more detail in the ground, raise **Resolution** and **On-screen quality** first.
- A terrain from a real map has its credits at the bottom of the picture.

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
