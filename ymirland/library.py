"""Portable terrain collections. No external file references or executable plugins."""
import json
from uuid import uuid4

from .features import FeatureError
from .home import write_json
from .project import new_document,validate

FORMAT = "ymirland.library/1"
LIMIT = 24*1024**2


def check(collection):
    if not isinstance(collection,dict) or collection.get("format")!=FORMAT:
        raise FeatureError("Expected ymirland.library/1")
    entries = collection.get("presets")
    if not isinstance(entries,list) or len(entries)>32:
        raise FeatureError("Expected at most 32 presets")
    names=set()
    for item in entries:
        if not isinstance(item,dict) or not {"graph","terrain","name"}<=item.keys():
            raise FeatureError("Expected a named terrain and graph")
        name=item["name"]
        if not isinstance(name,str) or not name.strip() or name!=name.strip() or len(name)>64:
            raise FeatureError("Invalid preset name")
        if name.casefold() in names:
            raise FeatureError("Duplicate preset: "+name)
        names.add(name.casefold())
        errors=validate({**new_document(name),"graph":item["graph"],"terrain":item["terrain"]})
        if errors:
            raise FeatureError(name+" · "+errors[0])
    try:
        size=len(json.dumps(collection,ensure_ascii=False,indent=2,allow_nan=False).encode())
    except (TypeError,ValueError,RecursionError) as exc:
        raise FeatureError("Invalid collection JSON") from exc
    if size>LIMIT:
        raise FeatureError("Collection exceeds 24 MiB")
    return entries


def access(home,incoming=None,remove=None,revision=None):
    with home.lock:
        path=home.path/"terrain-library.json"
        current={"format":FORMAT,"revision":"0","presets":[]}
        if path.exists():
            try:
                current=json.loads(path.read_text(encoding="utf8"))
            except (ValueError,OSError) as exc:
                raise FeatureError("Cannot read terrain-library.json") from exc
        entries=check(current)
        if incoming is None and remove is None:
            return current
        if current.get("revision")!=revision:
            raise FeatureError("Library changed. Reload before editing.",409)
        if incoming is not None:
            entries=entries+check(incoming)
        else:
            kept=[v for v in entries if v["name"]!=remove]
            if len(kept)==len(entries):
                raise FeatureError("Unknown preset")
            entries=kept
        updated={**current,"presets":entries,"revision":uuid4().hex}
        check(updated)
        write_json(path,updated)
        return updated


def cook(collection,name):
    from .terrain import evaluate
    from .build_cost import inputs
    for preset in check(collection):
        if preset["name"]==name:
            graph,settings=inputs(preset,"full")
            result=evaluate(graph,render=True,samples=65,**settings)
            return {**result,"name":name,"size":settings["size"],
                    "credits":[node["credits"] for node in graph["nodes"] if node.get("credits")]}
    raise FeatureError("Unknown preset")
