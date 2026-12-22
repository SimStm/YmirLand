"""Public extension contract and portability of expanded projects."""
import copy
import json
from pathlib import Path

import numpy as np
import pytest

from ymirland import api
from ymirland.extensions import capture,expand
from ymirland.features import Context,FeatureError,run
from ymirland.home import Home
from ymirland.terrain import evaluate

EXAMPLE=json.loads((Path(__file__).parents[1]/"web/src/fjord.extension.json").read_text(encoding="utf8"))
BASE={"nodes":[{"op":"mountain","amount":35}],"output":0,"metadata":"keep"}


def test_instantiation_and_capture(tmp_path):
    home=Home(tmp_path/"home")
    home.ensure()
    ctx=Context(home)
    assert run(ctx,"expand_extension",{"manifest":EXAMPLE})["count"]==4
    original=copy.deepcopy(BASE)
    args=dict(manifest=EXAMPLE,graph=BASE,bindings={"terrain":0},values={"terraces":18})
    graph=run(ctx,"expand_extension",args)["graph"]
    assert BASE==original and graph["metadata"]=="keep"
    assert graph["output"]==4 and graph["nodes"][2]["mask"]==1 and graph["nodes"][2]["amount"]==18
    assert graph["nodes"][4]["b"]==3
    again=expand(EXAMPLE,graph,{"terrain":4})["graph"]
    assert again["nodes"][-1]["group"]=="Fjord Strata 2"
    assert again["nodes"][-1]["b"]==7
    result=run(ctx,"create_extension",{"graph":graph,"name":"Água azul"})["manifest"]
    assert result["inputs"]=={"input1":"h"} and result["id"]=="custom-agua-azul"
    restored=expand(result,BASE,{"input1":0})["graph"]
    left=evaluate(graph,render=True,size=257)
    right=evaluate(restored,render=True,size=257)
    assert left["png"]==right["png"] and left["texture"]==right["texture"]
    run(ctx,"new_project",{"name":"Test"})
    doc=run(ctx,"read_project",{"project":"Test"})["document"]
    run(ctx,"save_project",{"project":"Test","document":{**doc,"graph":graph}})
    saved=run(ctx,"read_project",{"project":"Test"})["document"]["graph"]
    assert "manifest" not in saved
    np.testing.assert_array_equal(evaluate(graph,size=257),evaluate(saved,size=257))


def test_external_mask_and_color():
    nodes=BASE["nodes"]+[{"op":"slopeYL","amount":50,"a":0},{"op":"colorYL","amount":50,"a":0},
                         {"op":"surfaceYL","amount":60,"a":0,"mask":1,"b":2,"group":"cap"}]
    spec=capture(dict(nodes=nodes,output=3),"Surface")["manifest"]
    assert spec["inputs"]=={"input1":"h","input2":"m","input3":"t"}
    result=expand(spec,dict(nodes=nodes[:3],output=0),{"input1":0,"input2":1,"input3":2})
    assert result["graph"]["nodes"][3]["mask"]==1
    with pytest.raises(FeatureError):
        expand(spec,dict(nodes=nodes[:3],output=0),{"input1":0,"input2":2,"input3":1})


@pytest.mark.parametrize("patch",[{"api":2},{"api":True},{"id":"constructor"},{"name":"Bad/name"},
    {"nodes":[]},{"output":-1},{"script":"unused"},{"inputs":{"terrain":"t"}},
    {"nodes":[{"op":"thermal","a":0,"amount":5}]},{"nodes":[{"op":"mountain","amount":False}]},
    {"nodes":[{"op":"modelYL","amount":10}]},{"nodes":[{"op":"thermal","a":"$terrain","amount":"$color"}]},
    {"nodes":[{"op":"mountain","amount":10,"script":"unused"}]}])
def test_invalid_manifests(patch):
    with pytest.raises(FeatureError):
        expand({**EXAMPLE,**patch})


def test_boundaries():
    for values in ({"terraces":29},{"unknown":40},{"altitude":False}):
        with pytest.raises(FeatureError):
            expand(EXAMPLE,BASE,{"terrain":0},values)
    with pytest.raises(FeatureError,match="64 nodes"):
        expand(EXAMPLE,{"nodes":BASE["nodes"]*61,"output":0},{"terrain":0})
    with pytest.raises(FeatureError,match="64 KiB"):
        expand({**EXAMPLE,"name":"x"*65537})
    with pytest.raises(FeatureError,match="expressions"):
        capture({"nodes":[dict(BASE["nodes"][0],expression="40")],"output":0},"Custom")


def test_every_advertised_operator_accepts_typed_manifest():
    catalog=run(None,"extension_catalog")
    assert catalog["api"]==1 and len(catalog["nodes"])>70
    for op,entry in catalog["nodes"].items():
        node={"op":op,"amount":entry["amount_max"]}
        for port in entry["ports"]:
            node[port]="$"+port
        manifest={"api":1,"name":"Demo","id":"demo","inputs":entry["ports"],"nodes":[node],"output":0}
        assert run(None,"expand_extension",{"manifest":manifest})["kind"]==entry["out"]
