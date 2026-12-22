"""Portable library, CLI raster cooking and cancellation with a real child process."""
import base64
import json
from pathlib import Path
import sys
import pytest

from engine.houdini.preset_cook import PresetCook
from ymirland import api
from ymirland.home import Home
from ymirland.library import FORMAT
from ymirland.features import FeatureError,Context,run


def sample(name="Jotunheim"):
    return dict(name=name,terrain=dict(size=257,seed=72,relief=1800,roughness=74,erosion=1),
                graph=dict(nodes=[dict(op="mesa",amount=42,credits="source"),
                                  dict(op="lutYL",a=0,amount=80),
                                  dict(op="surfaceYL",amount=100,a=0,b=1,overhang=16)],output=2))


def collection(*presets):
    return dict(format=FORMAT,presets=list(presets))


def install(ctx,data,revision="0"):
    return run(ctx,"import_presets",dict(collection=data,revision=revision))


def test_portable_round_trip(tmp_path):
    a=Context(Home(tmp_path/"one"))
    b=Context(Home(tmp_path/"two"))
    entry=sample()
    entry["graph"]["nodes"][1]["metadata"]={"note":"keep"}
    first=install(a,collection(entry,sample("Glacier")))
    second=install(b,json.loads(json.dumps(first)))
    assert first["presets"]==second["presets"]==[entry,sample("Glacier")]
    for ctx,lib in [(a,first),(b,second)]:
        assert run(ctx,"terrain_library")==lib
        cooked=run(ctx,"cook_preset",dict(collection=lib,name=entry["name"]))
        reference=run(a,"generate_terrain",dict(graph=entry["graph"],**entry["terrain"]))
        assert cooked["credits"]==["source"]
        assert cooked["png"]==reference["png"] and cooked["texture"]==reference["texture"]
    run(b,"remove_preset",dict(name="Glacier",revision=second["revision"]))
    assert run(b,"terrain_library")["presets"]==[entry]
    assert run(a,"terrain_library")==first


def test_conflict_and_batch_validation(tmp_path):
    ctx=Context(Home(tmp_path))
    lib=install(ctx,collection(sample()))
    bad=sample("Wrong")
    bad["graph"]["nodes"][2]["a"]=2
    for data in [collection(sample("OK"),bad),collection(sample("jotunheim")),
                 collection(sample(" Test")),collection(sample("A"),sample("a")),{"format":"future"}]:
        with pytest.raises(FeatureError):
            install(ctx,data,lib["revision"])
        assert run(ctx,"terrain_library")==lib
    with pytest.raises(FeatureError):
        install(ctx,collection(sample("Other")))
    with pytest.raises(FeatureError):
        run(ctx,"remove_preset",dict(name="Jotunheim",revision="0"))
    assert run(ctx,"terrain_library")==lib


def test_background_cook(tmp_path):
    home=tmp_path/"isolated"
    command=[sys.executable,"-m","ymirland","--home",str(home)]
    queue=PresetCook(command,tmp_path/"results",Path(__file__).resolve().parents[1])
    source=tmp_path/"shared library.json"
    mask=sample("Máscara")
    mask["graph"]["nodes"][-1]=dict(op="altitudeYL",a=0,amount=50)
    data=collection(sample(),mask)
    source.write_text(json.dumps(data),encoding="utf8")
    first=queue.start(source,"Jotunheim")
    queue.active[1].wait(timeout=30)
    folder=queue.poll(first)
    assert json.loads((folder/"layers.json").read_text())["credits"]==["source"]
    cooked=run(Context(Home(home)),"cook_preset",dict(collection=data,name="Jotunheim"))
    assert (folder/"height.png").read_bytes()==base64.b64decode(cooked["png"])
    assert (folder/"color.png").is_file()
    cancelled=queue.start(source,"Jotunheim")
    assert queue.cancel(cancelled)
    assert queue.latest==folder and list(queue.root.iterdir())==[folder]
    stale=queue.start(source,"Jotunheim")
    queue.active[1].wait(timeout=30)
    final=queue.start(source,"Máscara")
    assert not queue.cancel(stale)
    with pytest.raises(ValueError):
        queue.poll(stale)
    queue.active[1].wait(timeout=30)
    new=queue.poll(final)
    assert (new/"mask.png").is_file() and not (new/"height.png").exists()
    assert set(queue.root.iterdir())=={folder,new}
    missing=queue.start(source,"absent")
    queue.active[1].wait(timeout=30)
    with pytest.raises(RuntimeError):
        queue.poll(missing)
    assert queue.latest==new and set(queue.root.iterdir())=={folder,new}


def test_houdini_bundle_carries_reusable_uncropped_graph(tmp_path):
    import io
    import zipfile
    from ymirland.build import files
    doc=sample()
    payload=files(doc,target="houdini",extent=[.25,.25,.5])
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        assert "houdini/preset_cook.py" in archive.namelist()
        data=json.loads(archive.read("houdini/terrain.library.json"))
        assert data["presets"]==[doc]
        manifest=json.loads(archive.read("manifest.json"))
        assert manifest["houdini"]["preset"]=={"name":"Jotunheim","domain":"uncropped"}
        assert manifest["side_pixels"]==129
        assert install(Context(Home(tmp_path)),data)["presets"]==[doc]
