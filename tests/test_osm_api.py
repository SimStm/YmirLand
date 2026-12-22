import json

import pytest

from ymirland import geography
from ymirland.features import FeatureError


def test_osm_api_fallback_reshapes_like_overpass(monkeypatch):
    nodes=[{"type":"node","id":i,"lat":52+i*1e-4,"lon":13+i*1e-4} for i in range(1,6)]
    nodes.append({"type":"node","id":9,"lat":52.0003,"lon":13.0001,"tags":{"natural":"tree"}})
    elements=nodes+[
        {"type":"way","id":10,"nodes":[1,2,3],"tags":{"highway":"track"}},
        {"type":"way","id":11,"nodes":[1,2],"tags":{"name":"ignored"}},
        {"type":"way","id":12,"nodes":[3,4,5,3]},
        {"type":"relation","id":20,"tags":{"landuse":"forest"},
         "members":[{"type":"way","ref":12,"role":"outer"},{"type":"way","ref":99,"role":"outer"}]}]
    full={"elements":[{"type":"node","id":7,"lat":52.1,"lon":13.1},{"type":"node","id":8,"lat":52.2,"lon":13.2},
                      {"type":"way","id":99,"nodes":[7,8]}]}
    calls=[]

    def fake(ctx,url,body=None,ttl=0):
        calls.append(url)
        return json.dumps(full if "/relation/" in url else {"elements":elements}).encode()

    monkeypatch.setattr(geography,"fetch",fake)
    data=geography.osm_api_elements(None,52,13,52.01,13.01)
    kinds={(e["type"],e["id"]) for e in data["elements"]}
    assert kinds=={("node",9),("way",10),("relation",20)}
    road=next(e for e in data["elements"] if e["id"]==10)
    assert road["geometry"][0]=={"lat":52.0001,"lon":13.0001} and len(road["geometry"])==3
    forest=next(e for e in data["elements"] if e["id"]==20)
    assert [m["ref"] for m in forest["members"]]==[12,99]
    assert any("/relation/20/full.json" in u for u in calls)
    with pytest.raises(FeatureError):
        geography.osm_api_elements(None,52,13,52.1,13.1)
