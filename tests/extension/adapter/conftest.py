from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path
from typing import Callable, Dict, Iterator

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from tests.extension.registry.throw_away_package import ThrowAwayPackage


@pytest.fixture
def harness_config_for() -> Callable[[str], HarnessConfig]:
    def build(tool: str) -> HarnessConfig:
        management: Dict[str, JsonValue] = {"tool": tool}
        if tool in ("jira", "gitlab"):
            management["site"] = "https://example.atlassian.net"
        if tool != "none":
            management["project"] = "DEMO"
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["fake"],
            "git": {"host": "github"},
            "project-management": management,
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
        return HarnessConfig.model_validate(data)

    return build


@pytest.fixture
def site(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    monkeypatch.syspath_prepend(str(tmp_path))
    yield tmp_path
    root = str(tmp_path.resolve())
    for name, module in list(sys.modules.items()):
        file = getattr(module, "__file__", None)
        if file and str(Path(file).resolve()).startswith(root):
            del sys.modules[name]


@pytest.fixture
def install_package(site: Path) -> Callable[[str], ThrowAwayPackage]:
    def build(package: str) -> ThrowAwayPackage:
        return ThrowAwayPackage(site, package)

    return build
