import pytest

from ymirland import api  # register features

from ymirland.features import Context, FeatureError, run
from ymirland.home import Home


@pytest.fixture
def ctx(tmp_path):
    home=Home(tmp_path/"home")
    home.ensure()
    context=Context(home)
    run(context,"new_project",{"name":"Fjord"})
    return context


def call(ctx, command, **kwargs):
    return run(ctx,command,{"project":"Fjord",**kwargs})


def test_revisions(ctx):
    original=call(ctx,"read_project")["document"]
    call(ctx,"save_project",document=original)
    assert not call(ctx,"project_history")["versions"]
    doc={**original,"extra":{"test":True},"graph":{"nodes":[{"op":"mountain","amount":35}],"output":0}}
    call(ctx,"save_project",document=doc)
    call(ctx,"save_project",document={**doc,"graph":{"nodes":[{"op":"crater","amount":15}],"output":0}})
    records=call(ctx,"project_history")["versions"]
    assert len(records)==2
    restored=call(ctx,"read_revision",revision=records[0]["id"])["document"]
    assert restored["graph"]==doc["graph"] and restored["extra"]==doc["extra"]
    assert call(ctx,"read_project")["document"]["graph"]!=doc["graph"]
    call(ctx,"save_project",document=restored)
    assert len(call(ctx,"project_history")["versions"])==3
    with pytest.raises(FeatureError):
        call(ctx,"read_revision",revision="../outside")


def test_diagnostics(ctx):
    result=call(ctx,"build_terrain",profile="draft")
    assert result["file"].endswith(".zip")
    doc=call(ctx,"read_project")["document"]
    doc["graph"]={"nodes":[{"op":"thermal","amount":4}],"output":0}
    call(ctx,"save_project",document=doc)
    with pytest.raises(FeatureError,match="Connect"):
        call(ctx,"build_terrain")
    failed,ok=call(ctx,"project_history")["builds"]
    assert failed["status"]=="failed" and failed["stage"]=="evaluate" and "Connect" in failed["error"]
    assert failed["seconds"]>=0 and ok["status"]=="ok" and ok["profile"]["evaluated"]==2
    assert ok["bytes"]==result["bytes"]
    assert len(list(ctx.project("Fjord").exports.glob("*.zip")))==1


def test_queue_cancels_middle_and_uses_frozen_project(ctx):
    import json
    import zipfile
    doc=call(ctx,"read_project")["document"]
    jobs=[]
    for amount in [15,25,35]:
        doc["graph"]={"nodes":[{"op":"mountain","amount":amount}],"output":0}
        call(ctx,"save_project",document=doc)
        jobs.append(call(ctx,"enqueue_build",profile="draft")["id"])
    call(ctx,"process_build",job=jobs[1],action="cancel")
    assert [row["id"] for row in call(ctx,"project_history")["queue"]]==[jobs[0],jobs[2]]
    for index in (0,2):
        result=call(ctx,"process_build",job=jobs[index])
        with zipfile.ZipFile(result["file"]) as archive:
            restored=json.loads(archive.read("project.ymirland"))
            assert restored["graph"]["nodes"][0]["amount"]==[15,25,35][index]
    assert not call(ctx,"project_history")["queue"]
    for job in jobs:
        with pytest.raises(FeatureError):
            call(ctx,"process_build",job=job)


def test_failed_job_can_be_cancelled(ctx):
    job=call(ctx,"enqueue_build",extent=[.8,.8,.7])["id"]
    with pytest.raises(FeatureError):
        call(ctx,"process_build",job=job)
    assert call(ctx,"project_history")["queue"][0]["id"]==job
    call(ctx,"process_build",job=job,action="cancel")


def test_archive_metadata(ctx):
    import json
    import zipfile
    doc=call(ctx,"read_project")["document"]
    doc.update(studio={"code":47},terrain={"size":257,"roughness":55,"seed":8,"relief":800,
                                         "erosion":2,"samples":"external"},
               graph={"output":0,"origin":[10,20],"nodes":[{"op":"ridges","amount":5,"tag":"test"}]})
    saved=call(ctx,"save_project",document=doc)["document"]
    result=call(ctx,"build_terrain")
    with zipfile.ZipFile(result["file"]) as archive:
        restored=json.loads(archive.read("project.ymirland"))
    assert restored.pop("preview").keys()=={"view","map"}
    assert saved==restored
    assert call(ctx,"save_project",document=restored)["document"]["graph"]==doc["graph"]


def test_peak_for_snapshot_and_direct_export(ctx):
    import sys
    graph={"nodes":[{"op":"mountain","amount":38}],"output":0}
    doc=call(ctx,"read_project")["document"]
    call(ctx,"save_project",document={**doc,"graph":graph})
    options={"profile":"draft","extent":[.5,.5,.25],"target":"both"}
    preview=run(ctx,"estimate_build",dict(graph=graph,**options))
    assert preview["size"]==257 and preview["side"]==65
    assert not call(ctx,"project_history")["builds"]
    job=call(ctx,"enqueue_build",**options)
    assert job["memory"]==preview
    direct=call(ctx,"build_terrain",**options)
    call(ctx,"save_project",document=doc)
    queued=call(ctx,"process_build",job=job["id"])
    for result in (direct,queued):
        memory=result["memory"]
        assert all(memory[k]==v for k,v in preview.items())
        if sys.platform in ("win32","darwin","linux"):
            actual=memory["measured_peak_bytes"]
            assert actual>1024**2
            assert memory["error_percent"]==round(100*(preview["estimated_peak_bytes"]/actual-1),1)
    reports=call(ctx,"project_history")["builds"]
    assert {r["file"]:r["memory"] for r in reports}=={
        r["file"].split("/")[-1]:r["memory"] for r in (direct,queued)}


def test_estimator_follows_active_branches(ctx):
    nodes=[{"op":"mountain","amount":20},{"op":"hydroYL","amount":50,"a":0},
           {"op":"switchYL","amount":0,"expression":"roughness","a":0,"b":1},
           {"op":"lutYL","a":0,"amount":80}]
    def predict(roughness):
        return run(ctx,"estimate_build",{"graph":{"nodes":nodes,"output":2},"size":1025,"roughness":roughness})
    a=predict(0)
    b=predict(70)
    assert a["active_nodes"]==2 and b["active_nodes"]==3
    assert b["retained_bytes"]==2*1025**2*4
    assert b["graph_bytes"]>a["graph_bytes"]
    nodes[1]["resolution"]=257
    assert predict(70)["graph_bytes"]<b["graph_bytes"]
    nodes[1]["bypass"]=True
    assert predict(70)["retained_bytes"]==a["retained_bytes"]


def test_estimator_validates_before_traversal(ctx):
    with pytest.raises(FeatureError):
        run(ctx,"estimate_build",{"graph":{"nodes":[{"op":"thermal","a":0,"amount":1}],"output":0}})
