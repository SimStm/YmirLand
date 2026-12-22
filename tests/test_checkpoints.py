"""Numerical and portable-project tests for hydraulic checkpoints."""
import json
import numpy as np
import pytest

from ymirland import api
from ymirland.checkpoints import OPS
from ymirland.features import Context, FeatureError, run
from ymirland.graph import validate_graph
from ymirland.home import Home
from ymirland.terrain import evaluate


def recipe(op="hydroYL"):
    node = {"op":op,"amount":75,"iterations":5,"a":0,"resolution":65}
    if op=="pigmentYL":
        node["b"]=1
    return {"nodes":[{"op":"mountain","amount":58},{"op":"colorYL","a":0,"amount":44},node],"output":2}


def save(folder,g):
    return run(Context(Home(folder)),"checkpoint_erosion",{"graph":g,"size":257})


@pytest.mark.parametrize("op",sorted(OPS))
def test_equal_to_continuous(tmp_path,op):
    graph = recipe(op)
    first = evaluate(graph,size=257)
    result = save(tmp_path,graph)
    assert result["steps"]==5 and result["resolution"]==65 and not result["restored"]
    assert result["bytes"]==32+65**2*4*(7 if op=="pigmentYL" else 4)
    graph = json.loads(json.dumps(graph))
    node = graph["nodes"][-1]
    node.update(hold=True,phases=result["phases"],amount=20)
    directory = tmp_path/"cache"/"erosion"
    np.testing.assert_array_equal(evaluate(graph,size=257,checkpoint_dir=directory),first)
    node.update(hold=False,amount=75)
    second = save(tmp_path,graph)
    assert second["restored"] and second["steps"]==10
    node.update(hold=True,phases=second["phases"])
    continuous = recipe(op)
    continuous["nodes"][-1]["iterations"]=10
    expected = evaluate(continuous,size=257)
    np.testing.assert_array_equal(evaluate(graph,size=257,checkpoint_dir=directory),expected)
    np.testing.assert_array_equal(evaluate(graph,size=257),expected)


def test_corruption_and_changed_inputs(tmp_path):
    graph = recipe()
    node = graph["nodes"][-1]
    node["expression"]="22+11"
    node["phases"]=save(tmp_path,graph)["phases"]
    assert node["phases"][0]["amount"]==33
    node.update(rain=0,evaporation=65)
    path = next(tmp_path.rglob("*.fluid"))
    path.write_bytes(bytes(path.stat().st_size))
    assert not save(tmp_path,graph)["restored"]
    np.testing.assert_array_equal(evaluate(graph,size=257),evaluate(graph,size=257,checkpoint_dir=path.parent))
    node["phases"]=save(tmp_path,graph)["phases"]
    assert save(tmp_path,graph)["restored"]
    graph["nodes"][0]["amount"]=19
    assert not save(tmp_path,graph)["restored"]
    node["resolution"]=129
    assert not save(tmp_path,graph)["restored"]


def test_reject_invalid_and_over_budget(tmp_path):
    graph = recipe()
    node = graph["nodes"][-1]
    phase = save(tmp_path,graph)["phases"][0]
    for phases in [[{}],[dict(phase,rain=False)],[dict(phase,iterations=49)],[phase]*13]:
        node["phases"]=phases
        assert not validate_graph(graph)
    node.update(phases=[dict(phase,iterations=48)]*5)
    assert validate_graph(graph)
    with pytest.raises(FeatureError):
        save(tmp_path,graph)
    node.update(phases=[phase],hold=True)
    with pytest.raises(FeatureError):
        save(tmp_path,graph)
    node["op"]="thermal"
    assert not validate_graph(graph)
