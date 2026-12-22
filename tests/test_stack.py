import json

import numpy as np
import pytest

from ymirland.graph import validate_graph
from ymirland.terrain import evaluate


def graph():
    return {"nodes":[{"op":"mountain","amount":45,"group":"Fjord/Rock"},
                     {"op":"portalYL","amount":0,"a":0,"label":"Source"},
                     {"op":"receiveYL","amount":0,"a":1,"group":"Fjord/Snow"},
                     {"op":"stackYL","amount":100,"a":2,"loops":2,
                      "layers":[{"op":"terraces","amount":5},{"op":"smoothYL","amount":12}]}],
            "output":3}


def test_reorder_repeat_and_rename():
    g=graph()
    stack=g["nodes"][3]
    first=evaluate(g,size=257)
    g["nodes"][1]["label"]="New source"
    restored=json.loads(json.dumps(g))
    assert restored["nodes"][2]["group"]=="Fjord/Snow"
    np.testing.assert_array_equal(first,evaluate(restored,size=257))
    stack["layers"].reverse()
    assert np.max(np.abs(evaluate(g,size=257)-first))>10
    stack["loops"]=0
    np.testing.assert_array_equal(evaluate(g,size=257),evaluate({**g,"output":0},size=257))
    stack["loops"]=12
    stack["layers"][0]["disabled"]=True
    assert validate_graph(g)
    assert len(np.unique(evaluate(g,size=257)))==8


def test_cycles_and_wrong_senders():
    g=graph()
    g["nodes"][1]["a"]=3
    assert not validate_graph(g)
    g=graph()
    g["nodes"][2]["a"]=0
    assert not validate_graph(g)


@pytest.mark.parametrize("patch",[{"loops":13},{"loops":-1},{"loops":True},{"layers":[{}]},
                                  {"layers":[{"op":"stackYL","amount":5}]},
                                  {"layers":[{"op":"thermal","amount":31}]}])
def test_invalid_stack(patch):
    g=graph()
    g["nodes"][-1].update(patch)
    assert not validate_graph(g)
