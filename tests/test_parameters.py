import numpy as np
import pytest

from ymirland.features import FeatureError
from ymirland.terrain import evaluate, resample


def test_mixed_resolutions():
    graph = {"variables":"factor = base / 2\nbase = roughness",
             "nodes":[{"op":"mountain","amount":10,"expression":"factor + 5","resolution":129},
                      {"op":"colorYL","amount":60,"a":0,"resolution":65}],"output":1}
    result = evaluate(graph, size=257, roughness=60, render=True)
    profile = {row["node"]:row for row in result["report"]["profile"]}
    assert profile[1]["amount"]==35
    assert profile[2]["resolution"]==65
    full = evaluate(graph, size=257)
    assert full.shape==(257,257,3)
    assert graph["nodes"][0]["amount"]==10
    assert not np.array_equal(full,evaluate(graph,size=257,roughness=10))
    ramp=np.tile(np.linspace(0,1,257,dtype=np.float32),(257,1))
    np.testing.assert_allclose(resample(resample(ramp,65),257),ramp,atol=.009)


@pytest.mark.parametrize("expr",["missing","a","1/0","1e999","round(5)","seed.__class__","2**20","-1","101"])
def test_reject_expression(expr):
    g={"nodes":[{"op":"mountain","amount":1,"expression":expr}],"output":0}
    if expr=="a":
        g["variables"]="a=b+1\nb=a"
    with pytest.raises(FeatureError):
        evaluate(g,size=257)
