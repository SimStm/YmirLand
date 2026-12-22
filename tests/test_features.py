"""Features: one declaration reaches the CLI, the MCP server and the page; projects, items and the app folder."""
import json

import pytest

from ymirland import PROJECT_EXT, cli, mcp_server, project
from ymirland.features import FEATURES, GROUPS, Context, FeatureError, run, schema_problems
from ymirland.home import Home


@pytest.fixture
def ctx(tmp_path):
    h = Home(tmp_path / "home")
    h.ensure()
    return Context(h)


def test_every_feature_is_declared_in_both_languages_with_documented_params():
    assert len(FEATURES) >= 10
    for f in FEATURES.values():
        assert f.group in GROUPS
        assert f.title["en"] and f.title["pt"] and f.summary["en"] and f.summary["pt"], f.name
        assert f.example, f"{f.name}: add a CLI example (docs)"
        for key, sch in f.params.items():
            assert sch.get("description") and sch.get("x-pt"), f"{f.name}.{key}: describe it in en and pt"
        assert set(f.required) <= set(f.params) and set(f.positional) <= set(f.params)


def test_every_feature_is_a_cli_command_and_an_mcp_tool():
    parser = cli.build_parser()
    commands = parser._subparsers._group_actions[0].choices  # noqa: SLF001 - argparse has no public listing
    tools = {t["name"]: t for t in mcp_server.Server(None)._tools_list({})["tools"]}
    for f in FEATURES.values():
        assert f.command in commands, f"{f.name} has no CLI command"
        assert f.name in tools, f"{f.name} has no MCP tool"
        assert "x-pt" not in json.dumps(tools[f.name]["inputSchema"])


def test_project_lifecycle(ctx, tmp_path):
    r = run(ctx, "new_project", {"name": "Garden", "sample": "welcome"})
    folder = tmp_path / "home" / "projects" / "Garden"
    assert (folder / f"Garden{PROJECT_EXT}").is_file() and (folder / "assets" / "logo.svg").is_file()
    assert (folder / "exports").is_dir() and r["document"]["name"] == "Garden"
    it = run(ctx, "add_item", {"project": "Garden", "name": "Welcome"})["item"]
    assert it["name"] == "Welcome 2"  # a free name
    run(ctx, "update_item", {"project": "Garden", "item": it["id"], "size": 90, "enabled": False})
    doc = run(ctx, "read_project", {"project": "Garden"})["document"]
    assert [x for x in doc["items"] if x["id"] == it["id"]][0]["size"] == 90
    run(ctx, "remove_items", {"project": "Garden", "items": [it["id"]]})
    assert run(ctx, "validate_project", {"project": "Garden"})["ok"] is True
    out = run(ctx, "export_project", {"project": "Garden", "format": "csv"})
    assert out["file"].endswith("exports/Garden.csv") and out["items"] == 4
    names = [p["name"] for p in run(ctx, "list_projects", {"samples": True})["samples"]]
    assert names == ["Welcome"]


def test_bad_input_is_refused_and_nothing_is_written(ctx):
    run(ctx, "new_project", {"name": "Garden"})
    with pytest.raises(FeatureError) as e:
        run(ctx, "update_item", {"project": "Garden", "item": "zz", "size": 5})
    assert e.value.status == 404
    it = run(ctx, "add_item", {"project": "Garden", "name": "A"})["item"]
    with pytest.raises(FeatureError):
        run(ctx, "update_item", {"project": "Garden", "item": it["id"], "size": 500})
    with pytest.raises(FeatureError):
        run(ctx, "update_item", {"project": "Garden", "item": it["id"], "name": "   "})
    assert run(ctx, "read_project", {"project": "Garden"})["document"]["items"][0]["name"] == "A"
    doc = run(ctx, "read_project", {"project": "Garden"})["document"]
    doc["items"][0]["kind"] = "planet"
    with pytest.raises(FeatureError):
        run(ctx, "save_project", {"project": "Garden", "document": doc})
    with pytest.raises(FeatureError) as e:
        run(ctx, "new_project", {"name": "Garden"})
    assert e.value.status == 409


def test_import_asset_copies_the_file_into_the_project(ctx, tmp_path):
    run(ctx, "new_project", {"name": "Garden"})
    pic = tmp_path / "rose.png"
    pic.write_bytes(b"png")
    a = run(ctx, "import_asset", {"project": "Garden", "file": str(pic)})
    b = run(ctx, "import_asset", {"project": "Garden", "file": str(pic)})
    assert a["item"]["file"] == "assets/rose.png" and b["item"]["file"] == "assets/rose-2.png"
    assert (tmp_path / "home" / "projects" / "Garden" / "assets" / "rose-2.png").read_bytes() == b"png"


def test_agents_are_kept_inside_the_allowed_folders(tmp_path):
    h = Home(tmp_path / "home")
    h.ensure()
    agent = Context(h, caller="mcp", unrestricted=False)
    run(Context(h), "new_project", {"name": "Garden"})
    outside = tmp_path / "secret.txt"
    outside.write_text("x", encoding="utf-8")
    with pytest.raises(FeatureError) as e:
        run(agent, "import_asset", {"project": "Garden", "file": str(outside)})
    assert e.value.status == 403
    allowed = Context(h, caller="mcp", allow=[tmp_path], unrestricted=False)
    assert run(allowed, "import_asset", {"project": "Garden", "file": str(outside)})["item"]["kind"] == "asset"
    for name, args in (("set_home", {"path": str(tmp_path / "x")}), ("link_app", {"path": str(tmp_path)})):
        with pytest.raises(FeatureError) as e:
            run(agent, name, args)
        assert e.value.status == 403


def test_newer_documents_are_refused_and_migration_keeps_the_envelope():
    doc = project.new_document("A")
    assert project.migrate(doc) == doc and project.validate(doc) == []
    with pytest.raises(project.ProjectError):
        project.migrate({**doc, "version": project.VERSION + 1})
    with pytest.raises(project.ProjectError):
        project.migrate({**doc, "format": "something-else"})


def test_schema_problems_name_the_field():
    sch = FEATURES["add_item"].input_schema()
    assert schema_problems({"project": "a", "name": "b", "size": 101}, sch) == ["size: 101 is above the maximum 100"]
    assert "nam: unknown property" in schema_problems({"project": "a", "nam": "b"}, sch)[1]


def test_app_folder_move_copies_and_never_deletes(tmp_path):
    h = Home(tmp_path / "a")
    h.ensure()
    (h.projects / "P").mkdir()
    new = h.move_to(str(tmp_path / "b"), copy=True)
    assert (new / "projects" / "P").is_dir() and (tmp_path / "a" / "projects" / "P").is_dir()
    assert Home().path == new  # remembered by the pointer
    h.move_to(str(tmp_path / "_documents" / "YmirLand"))
    assert Home().source == "default"


def test_samples_are_copied_once_and_never_overwritten(tmp_path):
    h = Home(tmp_path / "home")
    h.ensure()
    f = h.samples / "welcome" / f"welcome{PROJECT_EXT}"
    f.write_text("mine", encoding="utf-8")
    h.ensure()
    assert f.read_text(encoding="utf-8") == "mine"


def test_cli_runs_features_and_reports_errors(capsys, tmp_path):
    home = str(tmp_path / "home")
    assert cli.main(["--home", home, "new-project", "Garden", "--sample", "welcome"]) == 0
    capsys.readouterr()
    assert cli.main(["--home", home, "update-item", "Garden", "i2", "--size", "80", "--no-enabled"]) == 0
    item = json.loads(capsys.readouterr().out)["item"]
    assert item["size"] == 80 and isinstance(item["size"], int) and item["enabled"] is False
    assert cli.main(["--home", home, "remove-items", "Garden", "i3", "i4"]) == 0
    assert json.loads(capsys.readouterr().out)["items"] == 2
    assert cli.main(["--home", home, "call", "list_projects", "--args", '{"samples": true}']) == 0
    assert len(json.loads(capsys.readouterr().out)["samples"]) == 1
    assert cli.main(["--home", home, "read-project", "Nope"]) == 1
    assert json.loads(capsys.readouterr().out)["status"] == 404
    assert cli.main(["--home", home, "manifest"]) == 0
    m = json.loads(capsys.readouterr().out)
    assert m["format"] == "forge-app-manifest" and {f["name"] for f in m["features"]} == set(FEATURES)


def test_cli_output_is_utf8_even_through_a_pipe(tmp_path):
    """Other programs read the JSON as UTF-8, whatever the system code page (Windows pipes default to cp1252)."""
    import os
    import subprocess
    import sys
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONIOENCODING", "PYTHONUTF8")}
    env["PYTHONPATH"] = str(root)
    r = subprocess.run([sys.executable, "-m", "ymirland", "--home", str(tmp_path / "home"), "manifest"],
                       capture_output=True, env=env, cwd=root, timeout=60)
    assert r.returncode == 0, r.stderr
    manifest = json.loads(r.stdout.decode("utf-8"))
    assert manifest["features"][0]["title"]["pt"] == "Informações do app"


def test_extract_area_city_bundle(ctx,monkeypatch):
    import base64
    import io
    import zipfile
    from PIL import Image
    from ymirland import geography

    tile=io.BytesIO()
    Image.new("RGB",(256,256),(128,1,0)).save(tile,format="PNG")
    def fetch(ctx,url,**kwargs):
        if "overpass" in url:
            return json.dumps({"elements":[dict(type="node",id=4,lat=0,lon=0,tags=dict(natural="tree"))]}).encode()
        return tile.getvalue()
    monkeypatch.setattr(geography,"fetch",fetch)
    result=run(ctx,"extract_area",dict(south=-.01,west=-.01,north=.01,east=.01,vectors=True))
    with zipfile.ZipFile(io.BytesIO(base64.b64decode(result["bundle"]))) as bundle:
        city=json.loads(bundle.read("city.json"))
        assert city==result["city"]
        assert len(city["vegetation"]["instances"])==1
        assert "osm.json" in bundle.namelist()
    from ymirland.build import files
    height=dict(op="heightfile",amount=100,image=result["png"],low=0,high=1,width_m=500,
                credits=json.dumps(result["metadata"]))
    graph=dict(nodes=[height,dict(op="mountain",amount=42)],output=0)
    def frame(extent=None):
        doc=dict(terrain=dict(size=257),graph=graph)
        with zipfile.ZipFile(io.BytesIO(files(doc,tiles=2,extent=extent))) as z:
            return json.loads(z.read("unity/terrain.json"))["frameId"]
    assert frame()==city["frame"]["frame_id"]
    assert not frame([0,0,.5])
    graph["output"]=1
    assert not frame()


def test_colour_ramps_are_complete_and_named_in_both_languages(ctx):
    import base64
    found = run(ctx, "color_ramps", {})
    assert len(found["ramps"]) == 40 and "EOX" in found["credit"]
    for ramp in found["ramps"]:
        assert len(base64.b64decode(ramp["rgb"])) == 256*3 and ramp["group"]
        assert ramp["name"]["en"] and ramp["name"]["pt"]
