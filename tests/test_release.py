"""scripts/release.py: versions, the CHANGELOG rewrite and the release notes (no git, no files of the repository)."""
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("release", ROOT / "scripts" / "release.py")
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)

LOG = """# Changelog

## 0.1.0 — Unreleased

- First line.
- Second line.

## 0.0.9 — 2026-01-01

- Older.
"""


def test_next_version_is_the_code_until_the_first_tag_then_a_bump():
    assert release.next_version("patch", existing=[], current="0.1.0") == "0.1.0"
    assert release.next_version("patch", existing=["v0.1.0", "v0.2.9"], current="9.9.9") == "0.2.10"
    assert release.next_version("minor", existing=["v0.1.0", "v0.2.9"]) == "0.3.0"
    assert release.next_version("major", existing=["v1.4.2"]) == "2.0.0"
    with pytest.raises(SystemExit):
        release.parse("1.2")


def test_changelog_gets_a_dated_section_and_a_fresh_unreleased_one():
    out = release.changelog_with(LOG, "0.1.0", "2026-12-21")
    assert out.startswith("# Changelog\n\n## Unreleased\n\nNothing yet.\n\n## 0.1.0 — 2026-12-21\n\n- First line.")
    assert "## 0.0.9 — 2026-01-01" in out
    assert release.notes("0.1.0", out) == "- First line.\n- Second line."
    assert release.changelog_with(out, "0.1.0", "2027-01-01") == out  # already released: untouched
    again = release.changelog_with(out, "0.1.1", "2027-01-01")  # nothing new: a maintenance note
    assert "## 0.1.1 — 2027-01-01\n\nMaintenance release: no change of behaviour." in again


def test_notes_without_a_section_fall_back_to_the_name():
    assert release.notes("9.9.9", LOG) == "YmirLand 9.9.9"


def test_notes_have_no_bundle_links_and_no_broken_paragraphs():
    text = LOG.replace("- Older.", """OKF: [`a`](knowledge/changes/2026-12-25/a/README.md) — why
it was done

- First line
  goes on. ([a](knowledge/changes/2026-12-25/a/README.md), [b](knowledge/changes/2026-12-25/b/README.md))
- See [the site](https://example.com).""")
    assert release.notes("0.0.9", text) == "- First line goes on.\n- See [the site](https://example.com)."


def test_changelog_has_one_line_per_paragraph_and_bundles_after_the_items():
    with open(release.CHANGELOG, encoding="utf-8") as fh:
        text = fh.read()
    assert release.unwrap(text) == text.rstrip(" ")
    assert not [line for line in text.split("\n") if line.startswith(("OKF:", "Details:"))]


def test_apply_writes_the_version_everywhere(tmp_path, monkeypatch):
    init = tmp_path / "__init__.py"
    init.write_text('"""x"""\n\n__version__ = "0.1.0"\nAPP_NAME = "YmirLand"\n', encoding="utf-8")
    unity = tmp_path / "package.json"
    unity.write_text('{\n  "name": "br.dev.sims.ymirland.importer",\n  "version": "0.1.0"\n}\n', encoding="utf-8")
    log = tmp_path / "CHANGELOG.md"
    log.write_text(LOG, encoding="utf-8")
    monkeypatch.setattr(release, "INIT", str(init))
    monkeypatch.setattr(release, "CHANGELOG", str(log))
    monkeypatch.setattr(release, "ENGINE_VERSIONS", ((str(unity), *release.ENGINE_VERSIONS[0][1:]),))
    release.apply("0.2.0", "2026-12-21")
    assert '__version__ = "0.2.0"' in init.read_text(encoding="utf-8")
    assert json.loads(unity.read_text(encoding="utf-8"))["version"] == "0.2.0"
    assert "## 0.2.0 — 2026-12-21" in log.read_text(encoding="utf-8")
    assert release.current_version() == "0.2.0"


def test_packaging_files_agree_on_names():
    read = lambda *p: (ROOT.joinpath(*p)).read_text(encoding="utf-8")  # noqa: E731
    spec, iss, flow = read("packaging", "ymirland.spec"), read("packaging", "ymirland.iss"), read(".github", "workflows", "release.yml")
    for name in ("ymirland", "ymirland-cli"):
        assert f'name="{name}"' in spec
    assert "askrgarden" not in (spec + iss + flow + read("packaging", "add-to-path.sh") + read("packaging", "add-to-path.cmd")).lower()
    assert "AppName=YmirLand" in iss and "OutputBaseFilename=ymirland-{#AppVersion}-windows-x64-setup" in iss
    assert "{{12C37207-0115-42E6-8D4A-6F76CC5A1A6A}" in iss  # never change it: upgrades and uninstall find the app by it
    assert "packaging/ymirland.spec" in flow and "packaging\\ymirland.iss" in flow
    assert "workflow_dispatch" in flow and "\n  push:" not in flow and "pull_request" not in flow
    for entry in ("ymirland_gui.py", "ymirland_cli.py", "ymirland.ico", "ymirland.icns"):
        assert (ROOT / "packaging" / entry).is_file()


def test_the_frozen_command_line_builds_packages_through_itself(monkeypatch, tmp_path):
    from ymirland import build_worker

    assert build_worker.worker_command(tmp_path / "a.zip")[1:3] == ["-m", "ymirland.build_worker"]
    folder = tmp_path / "bundle"
    folder.mkdir()
    (folder / "ymirland-cli.exe").write_bytes(b"")
    monkeypatch.setattr("sys.frozen", True, raising=False)
    monkeypatch.setattr("sys.executable", str(folder / "ymirland.exe"))
    command = build_worker.worker_command(tmp_path / "a.zip")
    assert command[0] == str(folder / "ymirland-cli.exe") and command[1] == "--build-worker"


def test_third_party_notices_list_what_a_build_ships():
    import importlib.util
    spec = importlib.util.spec_from_file_location("notices", ROOT / "scripts" / "notices.py")
    notices = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(notices)
    text = notices.render()
    for name in ("numpy", "Pillow", "shapely", "GPL-3.0-only"):
        assert name in text
    if (ROOT / "web" / "node_modules").is_dir():
        assert "react " in text and "three " in text and "@xyflow/react" in text
        assert not any(line.startswith("typescript ") for line in text.splitlines())  # dev packages are not shipped
        for group in notices.web_packages():  # a package without a licence file still carries the licence text
            assert "declares MIT" not in group or "Permission is hereby granted" in group
            assert "unknown licence" not in group
