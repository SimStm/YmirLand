import base64
import io
import zipfile

import numpy as np
from PIL import Image

from ymirland.build import files
from ymirland.terrain import evaluate
from ymirland.simulation import hydro


def test_exchange_history():
    bed = np.random.default_rng(8).random((33,33)).astype(np.float32)
    maps = {k:np.zeros_like(bed) for k in ("wear","deposits")}
    ground,_,sediment,_,_ = hydro(bed,.012,30,.8,.1,activity=maps)
    assert all(field.max()>0 for field in maps.values())
    np.testing.assert_allclose(ground,bed-maps["wear"]+maps["deposits"],atol=1e-6)
    assert abs(float((bed-ground-sediment).sum()))<.001


def test_alluvial_tiles(monkeypatch):
    from ymirland import simulation
    calls = []
    def counted(*args):
        calls.append(1)
        return hydro(*args)
    monkeypatch.setattr(simulation,"hydro",counted)
    settings = dict(a=0,amount=65,iterations=24)
    nodes = [dict(op="mountain",amount=42),dict(op="hydroYL",**settings),
             dict(op="sedimentYL",channel="flow",**settings),
             dict(op="sedimentYL",channel="deposits",**settings),
             dict(op="mineralYL",a=1,b=2,mask=3,amount=85),
             dict(op="surfaceYL",a=1,b=4,amount=100)]
    graph = dict(nodes=nodes,output=5)
    preview = evaluate(graph,size=257,render=True)
    assert len(calls)==1
    nodes[2]["rain"] = 13
    evaluate(graph,size=257,render=True)
    assert len(calls)>=3
    del nodes[2]["rain"]
    def decode(blob):
        return np.asarray(Image.open(io.BytesIO(blob)))
    color = decode(base64.b64decode(preview["texture"]))
    with zipfile.ZipFile(io.BytesIO(files(dict(graph=graph,terrain=dict(size=257)),tiles=2))) as archive:
        np.testing.assert_array_equal(color,decode(archive.read("base-color.png")))
        for row in range(2):
            for col in range(2):
                tile = decode(archive.read(f"unity/tiles/{col}_{row}.png"))
                window = color[row*128:row*128+129,col*128:col*128+129]
                assert tile.shape==(128,128,3)
                np.testing.assert_array_equal(tile[[0,0,-1,-1],[0,-1,0,-1]],window[[0,0,-1,-1],[0,-1,0,-1]])
                assert np.abs(tile.mean((0,1))-window.mean((0,1))).max()<2
    del nodes[4]["mask"]
    assert evaluate(graph,size=257,render=True)["texture"]!=preview["texture"]


def test_two_scales_and_resume(tmp_path):
    from ymirland.checkpoints import solve
    bed = np.random.default_rng(13).random((129,129)).astype(np.float32)
    node = dict(op="hydroYL",iterations=10,amount=78)
    def run(**options):
        activity = {k:np.zeros_like(bed) for k in ("wear","deposits")}
        state = solve(dict(node,**options),bed,None,None,1,None,None,activity)
        np.testing.assert_allclose(state[0],bed-activity["wear"]+activity["deposits"],atol=1e-6)
        return state
    plain = run()
    np.testing.assert_array_equal(plain[0],run(broad=0)[0])
    wide = run(broad=90)
    assert np.max(abs(wide[0]-plain[0]))>.001
    np.testing.assert_array_equal(bed,run(broad=90,rain=0)[0])
    receipt = {}
    node["broad"]=90
    solve(node,bed,None,None,1,tmp_path,receipt)
    node.update(phases=receipt["phases"],hold=True)
    restored = solve(node,bed,None,None,1,tmp_path,receipt)
    assert receipt["restored"]
    for i in range(4):
        np.testing.assert_array_equal(restored[i],wide[i])
