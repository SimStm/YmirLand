"""Packs the ground textures of the Unity package (engine/unity/Ground) from the 2K sources in out/textures.

Colour and normal as 1K JPEG, mask as 512 px PNG: red metallic, green occlusion, blue height, alpha smoothness."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFile

ImageFile.MAXBLOCK = 1 << 24
ROOT = Path(__file__).resolve().parents[1]
SETS = dict(grass="terrain_grass", grass_dry="terrain_grass_dry", soil="terrain_soil", scree="terrain_rock_scree",
            snow="terrain_snow", rock="terrain_rock_face", concrete="trim_concrete")


def grey(path):
    a = np.asarray(Image.open(path)).astype(float)
    a = a if a.ndim == 2 else a[..., 0]
    a = a/257 if a.max() > 255 else a
    return Image.fromarray(a.round().astype("uint8")).resize((512, 512), Image.LANCZOS)


out = ROOT/"engine/unity/Ground"
for name, source in SETS.items():
    folder = ROOT/"out/textures"/source
    for key, file, options in (("color", "albedo.png", dict(quality=90)), ("normal", "normal.png", dict(quality=93, subsampling=0))):
        image = Image.open(folder/file).convert("RGB").resize((1024, 1024), Image.LANCZOS)
        image.save(out/f"{name}_{key}.jpg", optimize=True, **options)
    shine = Image.open(folder/"metallic_smoothness.png").convert("RGBA").resize((512, 512), Image.LANCZOS)
    maps = shine.getchannel("R"), grey(folder/"ao.png"), grey(folder/"height.png"), shine.getchannel("A")
    Image.merge("RGBA", maps).save(out/f"{name}_mask.png", optimize=True)
    print(name, "height", maps[2].getextrema(), "smoothness", maps[3].getextrema())
