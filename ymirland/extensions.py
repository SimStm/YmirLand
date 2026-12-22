"""Declarative graph extension API v1. No imports, file access or evaluation of plugin code."""
import json
import re

from .features import FeatureError
from .graph import OPTIONAL,PORTS,validate_graph
from .node_settings import SETTINGS

LINKS=("a","b","mask","c")
PARAMS={"amount","iterations","rain","evaporation","sea","snowline","threshold","drift","fragment",
        "freeze","overhang","transition","ledge","bearing","sourceX","sourceY","destX","destY","radius","feather","brushWidth"}
EXCLUDED={"receiveYL","modelYL","heightfile","maskFile","textureFile","stackYL"}


def require(ok,reason):
    if not ok:
        raise FeatureError("Extension: "+reason)


def title(value):
    return isinstance(value,str) and 0<len(value.strip())<=48 and "/" not in value and value.isprintable()


def identifier(key):
    return isinstance(key,str) and re.fullmatch("[a-z][a-z0-9_-]{0,39}",key) and key not in (
        "constructor","prototype","__proto__")


def contract():
    """Expose a machine-readable operator catalog for external extension authors."""
    nodes={}
    for op,(kind,ports) in PORTS.items():
        if op in EXCLUDED:
            continue
        nodes[op]={"out":kind,"ports":{k:v for k,v in zip(LINKS,ports) if v!="-"},
                   "amount_max":30 if op=="thermal" else 100}
        if op in SETTINGS:
            nodes[op]["set"]=SETTINGS[op]
        if op in OPTIONAL:
            nodes[op]["optional_ports"]=["mask",*OPTIONAL[op]]
    return {"api":1,"nodes":nodes,"parameters":sorted(PARAMS),"optional_ports":["mask"],
            "limits":{"bytes":65536,"nodes":32,"inputs":4,"controls":12,"graph_nodes":64}}


def expand(spec,graph=None,bindings=None,values=None):
    require(isinstance(spec,dict) and type(spec.get("api")) is int and spec["api"]==1,"expected API version 1")
    require(len(json.dumps(spec,ensure_ascii=False,separators=(",",":")).encode())<=65536,"manifest exceeds 64 KiB")
    require(not set(spec)-{"api","id","name","inputs","controls","nodes","output"},"unknown manifest field")
    require(identifier(spec.get("id")) and title(spec.get("name")),"invalid id or name")
    inputs=spec.get("inputs",{})
    controls=spec.get("controls",{})
    nodes=spec.get("nodes")
    output=spec.get("output")
    require(isinstance(inputs,dict) and len(inputs)<=4,"expected up to four inputs")
    require(isinstance(controls,dict) and len(controls)<=12,"expected up to twelve controls")
    require(isinstance(nodes,list) and 1<=len(nodes)<=32,"expected 1 to 32 nodes")
    require(type(output) is int and 0<=output<len(nodes),"invalid output")
    values={} if values is None else values
    bindings={} if bindings is None else bindings
    require(isinstance(values,dict) and not set(values)-set(controls),"unknown control")
    require(isinstance(bindings,dict) and not set(bindings)-set(inputs),"unknown input")
    resolved={}
    for key,c in controls.items():
        require(identifier(key) and isinstance(c,dict) and set(c)=={"label","min","max","default"}
                and title(c["label"]),"invalid control")
        value=values.get(key,c["default"])
        require(all(type(v) is int for v in (c["min"],c["max"],c["default"],value))
                and 0<=c["min"]<=c["default"]<=c["max"]<=360 and c["min"]<=value<=c["max"],
                "invalid bounds for "+key)
        resolved[key]=value

    inspect=graph is None
    if not inspect:
        require(validate_graph(graph),"invalid destination graph")
    base=[] if inspect else graph["nodes"].copy()
    sources={}
    for key,kind in inputs.items():
        require(identifier(key) and kind in ("h","m","t"),"invalid input")
        if inspect:
            sources[key]=len(base)
            base.append({"op":{"h":"mountain","m":"maskPaint","t":"textureFile"}[kind],"amount":50})
        else:
            index=bindings.get(key)
            require(type(index) is int and 0<=index<len(base) and PORTS[base[index]["op"]][0]==kind,
                    "connect "+key+" to "+kind)
            sources[key]=index

    start=len(base)
    require(start+len(nodes)<=64,"graph limit is 64 nodes")
    used_inputs=set()
    used_controls=set()
    group=spec["name"]
    suffix=1
    groups={n.get("group") for n in base}
    while group in groups:
        suffix+=1
        group=f"{spec['name']} {suffix}"
    for i,template in enumerate(nodes):
        require(isinstance(template,dict),"expected a node object")
        op=template.get("op")
        require(isinstance(op,str) and op in PORTS and op not in EXCLUDED,"unsupported operator")
        require(not set(template)-PARAMS-set(LINKS)-{"op","label","colors","points","resolution","set"},"unknown node field")
        node={"op":op,"group":group}
        if "label" in template:
            require(title(template["label"]),"invalid label")
            node["label"]=template["label"]
        for field in ("colors","points","resolution","set"):
            if field in template:
                node[field]=template[field]
        for field in PARAMS.intersection(template):
            value=template[field]
            if isinstance(value,str) and value.startswith("$"):
                key=value[1:]
                require(key in resolved,"unknown control "+key)
                used_controls.add(key)
                lo=1 if field in ("iterations","brushWidth","transition") else 0
                hi=30 if field=="amount" and op=="thermal" else {"iterations":48,"bearing":360,"overhang":25}.get(field,100)
                require(lo<=controls[key]["min"]<=controls[key]["max"]<=hi,"range incompatible with "+field)
                value=resolved[key]
            require(type(value) is int,"invalid "+field)
            node[field]=value
        ports=PORTS[op][1]
        for j,port in enumerate(LINKS):
            kind=ports[j] if j<len(ports) else "-"
            if kind=="-":
                require(port not in template,"unexpected port "+port)
                continue
            if (port=="mask" or port in OPTIONAL.get(op,())) and port not in template:
                continue
            ref=template.get(port)
            if isinstance(ref,str) and ref.startswith("$"):
                require(ref[1:] in sources,"unknown input "+ref)
                used_inputs.add(ref[1:])
                node[port]=sources[ref[1:]]
            else:
                require(type(ref) is int and 0<=ref<i,"expected earlier node or named input at "+port)
                node[port]=start+ref
            require(PORTS[base[node[port]]["op"]][0]==kind,"incompatible port "+port)
        base.append(node)
    require(used_inputs==set(inputs) and used_controls==set(controls),"unused input or control")
    result={**(graph or {}),"nodes":base,"output":start+output}
    require(validate_graph(result),"invalid node parameters")
    summary={"id":spec["id"],"name":spec["name"],"inputs":inputs,"controls":controls,
             "count":len(nodes),"kind":PORTS[base[start+output]["op"]][0]}
    if not inspect:
        summary["graph"]=result
    return summary


def capture(graph,name):
    """Keep ancestors within the selected group. Cross-group links become typed inputs."""
    import unicodedata
    require(validate_graph(graph),"invalid source graph")
    require(title(name),"invalid extension name")
    slug=unicodedata.normalize("NFKD",name).encode("ascii","ignore").decode().lower()
    slug=re.sub("[^a-z0-9]+","-",slug).strip("-")
    require(slug,"use a name containing letters or digits")
    nodes=graph["nodes"]
    out=graph["output"]
    group=nodes[out].get("group","")
    inputs={}
    controls={}
    indices={}
    templates=[]

    def visit(index):
        if index in indices:
            return indices[index]
        source=nodes[index]
        op=source["op"]
        if index!=out and (source.get("group","")!=group or op in EXCLUDED):
            key=f"input{index+1}"
            inputs[key]=PORTS[op][0]
            return "$"+key
        require(not source.get("phases"),"reset hydraulic checkpoints before capture")
        require(op not in EXCLUDED,"unsupported node "+str(index+1))
        require(not source.get("expression","").strip() and not source.get("bypass"),
                "remove bypass and expressions from captured nodes")
        node={k:v for k,v in source.items() if k in PARAMS or k in ("op","colors","points","resolution")}
        if source.get("label"):
            node["label"]=source["label"]
        for key in LINKS:
            if key in source:
                node[key]=visit(source[key])
        if len(controls)<12 and op not in ("portalYL","cacheYL","invert","mirrorYL","reverseYL"):
            key=f"amount{index+1}"
            controls[key]={"label":source.get("label") or f"{index+1} {op}","min":0,
                           "max":30 if op=="thermal" else 100,"default":source["amount"]}
            node["amount"]="$"+key
        indices[index]=len(templates)
        templates.append(node)
        return indices[index]

    output=visit(out)
    spec={"api":1,"id":"custom-"+slug[:33],"name":name,"inputs":inputs,"controls":controls,
          "nodes":templates,"output":output}
    expand(spec)
    return {"manifest":spec}
