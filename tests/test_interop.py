"""Other Forge apps: recognised from a program folder or a source folder, discovered, and called."""
import json
import sys
from pathlib import Path

import pytest

from ymirland import APP_SLUG, interop
from ymirland.features import Context, FeatureError, run
from ymirland.home import Home

EXE = ".exe" if sys.platform == "win32" else ""
REPO = Path(__file__).resolve().parent.parent


def fake_program(folder: Path, slug: str) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    for name in (f"{slug}{EXE}", f"{slug}-cli{EXE}"):
        p = folder / name
        p.write_text("#!/bin/sh\necho program\n", encoding="utf-8")
        p.chmod(0o755)
    return folder


def fake_source(folder: Path, package: str, launcher: str | None = None) -> Path:
    (folder / package).mkdir(parents=True)
    for f in ("__init__.py", "__main__.py"):
        (folder / package / f).write_text("", encoding="utf-8")
    py = folder / (".venv/Scripts/python.exe" if sys.platform == "win32" else ".venv/bin/python")
    py.parent.mkdir(parents=True)
    py.write_text("", encoding="utf-8")
    if launcher:
        (folder / f"{launcher}-cli.cmd").write_text("", encoding="utf-8")
    return folder


def test_a_program_folder_and_its_cli_are_recognised(tmp_path):
    folder = fake_program(tmp_path / "PBrokkR", "pbrokkr")
    for path in (folder, folder / f"pbrokkr-cli{EXE}", folder / f"pbrokkr{EXE}"):
        app = interop.recognise(path)
        assert (app.slug, app.name, app.kind) == ("pbrokkr", "PBrokkR", "installed")
        assert app.cli == [str(folder / f"pbrokkr-cli{EXE}")] and app.gui == [str(folder / f"pbrokkr{EXE}")]


def test_a_source_folder_is_recognised_by_package_or_launcher(tmp_path):
    app = interop.recognise(fake_source(tmp_path / "PBRGenerator", "pbrgen"))
    assert (app.slug, app.kind, app.cli[1:]) == ("pbrokkr", "source", ["-m", "pbrgen"])
    app = interop.recognise(fake_source(tmp_path / "Other", "otherpkg", launcher="meshforge"))
    assert app.slug == "meshforge" and app.cli[1:] == ["-m", "otherpkg"]
    with pytest.raises(interop.InteropError):
        interop.recognise(tmp_path / "missing")
    (tmp_path / "empty").mkdir()
    with pytest.raises(interop.InteropError):
        interop.recognise(tmp_path / "empty")


def test_discovery_order_linked_first_then_registry(tmp_path, monkeypatch):
    monkeypatch.setattr(interop, "KNOWN_APPS", {})  # no PATH, install or sibling lookups for real apps
    h = Home(tmp_path / "home")
    linked = fake_program(tmp_path / "linked" / "PBrokkR", "pbrokkr")
    other = fake_program(tmp_path / "other" / "PBrokkR", "pbrokkr")
    reg = interop.registry_dir()
    reg.mkdir(parents=True)
    for slug, folder in (("pbrokkr", other), ("askrgarden", fake_program(tmp_path / "A", "askrgarden"))):
        (reg / f"{slug}.json").write_text(json.dumps({
            "format": interop.REGISTRATION_FORMAT, "slug": slug, "name": slug, "kind": "installed",
            "root": folder.as_posix(), "cli": [str(folder / f"{slug}-cli{EXE}")]}), encoding="utf-8")
    (reg / "gone.json").write_text(json.dumps({"format": interop.REGISTRATION_FORMAT, "slug": "gone",
                                               "cli": [str(tmp_path / "nowhere.exe")]}), encoding="utf-8")
    h.settings["apps"] = {"pbrokkr": str(linked)}
    apps = {a.slug: a for a in interop.discover(h)}
    assert set(apps) == {"pbrokkr", "askrgarden"}
    assert apps["pbrokkr"].found_by == "linked" and apps["pbrokkr"].root == linked.as_posix()
    assert apps["askrgarden"].found_by == "registry"
    h.settings["apps"] = {"pbrokkr": str(tmp_path / "wrong")}
    bad = {a.slug: a for a in interop.discover(h)}["pbrokkr"]
    assert bad.found_by == "linked" and "linked path" in bad.problem  # reported, not replaced


def test_this_app_registers_itself(tmp_path):
    p = interop.register_self(Home(tmp_path / "home"))
    data = json.loads(p.read_text(encoding="utf-8"))
    assert data["slug"] == APP_SLUG and data["contract"] is True and data["kind"] == "source"


def test_calling_another_app_through_the_contract(tmp_path, monkeypatch):
    """This very boilerplate plays the other app: a source checkout reached through its CLI."""
    monkeypatch.setattr(interop, "KNOWN_APPS", {})
    other_home = tmp_path / "other-home"
    monkeypatch.setenv("YMIRLAND_HOME", str(other_home))  # the child's app folder (inherited environment)
    app = interop.App("otherapp", "Other", "source", REPO.as_posix(), [sys.executable, "-m", "ymirland"])
    interop.probe(app)
    assert app.contract is True and app.slug == APP_SLUG and "list_projects" in [f["name"] for f in app.features]
    r = interop.call(app, "new_project", {"name": "FromOutside"})
    assert r["project"]["name"] == "FromOutside" and (other_home / "projects" / "FromOutside").is_dir()
    with pytest.raises(interop.InteropError) as e:
        interop.call(app, "read_project", {"project": "Nope"})
    assert e.value.status == 404
    raw = interop.call(app, argv=["--version"])
    assert raw["exit_code"] == 0 and "YmirLand" in raw["stdout"]


def test_call_app_feature_finds_the_app_and_reports_missing_ones(tmp_path, monkeypatch):
    monkeypatch.setattr(interop, "KNOWN_APPS", {})
    monkeypatch.delenv("YMIRLAND_HOME", raising=False)
    h = Home(tmp_path / "home")
    ctx = Context(h)
    with pytest.raises(FeatureError) as e:
        run(ctx, "call_app", {"app": "pbrokkr", "feature": "x"})
    assert e.value.status == 404
    with pytest.raises(FeatureError):
        run(ctx, "call_app", {"app": "pbrokkr"})  # neither feature nor argv
