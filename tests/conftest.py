"""Every test runs with its own pointer folder and Forge app registry: the real ones are never touched."""
import os

os.environ.setdefault("YMIRLAND_GPU", "0")  # the same numbers on every machine; tests/test_gpu.py turns the card on

import pytest

from ymirland import home, interop


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    monkeypatch.setenv(home.CONFIG_ENV, str(tmp_path / "_pointer"))
    monkeypatch.setenv(interop.REGISTRY_ENV, str(tmp_path / "_registry"))
    monkeypatch.delenv(home.HOME_ENV, raising=False)
    monkeypatch.setenv("YMIRLAND_NO_NATIVE_PICK", "1")  # never a real dialog in a test
    monkeypatch.setattr(home, "default_home", lambda: tmp_path / "_documents" / "YmirLand")
    yield
