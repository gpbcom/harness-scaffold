from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import tempfile
from pathlib import Path
from types import ModuleType
from typing import Dict, Iterator

import pytest

from tests.packaging.marketplace.wheel.installer.stand_in_installer import StandInInstaller
from tests.packaging.marketplace.wheel.stand_in_server import StandInServer


@pytest.fixture
def server() -> Iterator[StandInServer]:
    stand_in = StandInServer("harness_scaffold-1.2.3-py3-none-any.whl", b"the wheel of the engine\n" * 8192)
    yield stand_in
    stand_in.close()


@pytest.fixture
def installers(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> StandInInstaller:
    """Make the stand-in folder the whole ``PATH``, so that the developer's ``uv`` and ``pipx`` are never found."""
    stand_in = StandInInstaller(tmp_path / "bin")
    monkeypatch.setenv("PATH", str(stand_in.folder))
    monkeypatch.setenv("no_proxy", "127.0.0.1")
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    return stand_in


@pytest.fixture
def temporary(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Make an empty folder the place of every temporary folder of this process."""
    folder = tmp_path / "temporary"
    folder.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(folder))
    return folder


@pytest.fixture
def values(server: StandInServer) -> Dict[str, str]:
    return {
        "distribution": "harness-scaffold",
        "sha256": hashlib.sha256(server.content).hexdigest(),
        "url": server.url,
        "version": "1.2.3",
        "wheel": server.name,
    }


@pytest.fixture
def script(tmp_path: Path) -> Path:
    """Copy the script and the engine files it carries into a folder, as the bundle builder does."""
    folder = tmp_path / "scripts"
    folder.mkdir()
    root = Path(__file__).resolve().parents[4]
    spec = importlib.util.spec_from_file_location(
        "marketplace_plugin", root / "packaging" / "marketplaces" / "plugin.py"
    )
    assert spec is not None
    assert spec.loader is not None
    plugin = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(plugin)
    for file in plugin.MarketplacePlugin.ENGINE_FILES:
        target = folder / "hscaffold" / file
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(root / "src" / "hscaffold" / file, target)
    return Path(shutil.copy(root / "packaging" / "marketplaces" / "wheel.py", folder / "wheel.py"))


@pytest.fixture
def settings(script: Path, values: Dict[str, str]) -> Path:
    path = script.parent / "wheel.json"
    path.write_text(json.dumps(values), encoding="utf-8")
    return path


@pytest.fixture
def module(script: Path) -> ModuleType:
    """Load the script by path, as it is never a package."""
    spec = importlib.util.spec_from_file_location("wheel_install_script", script)
    assert spec is not None
    assert spec.loader is not None
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded
