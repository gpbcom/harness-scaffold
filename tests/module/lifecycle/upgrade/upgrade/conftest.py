from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from tests.module.lifecycle.upgrade.upgrade.helpers import CONFIG_TEXT, agent_spec, instructions_spec, write_templates


@pytest.fixture
def project(tmp_path: Path) -> Path:
    folder = tmp_path / "project"
    folder.mkdir()
    (folder / "harness.yaml").write_text(CONFIG_TEXT, encoding="utf-8")
    return folder


@pytest.fixture
def home(tmp_path: Path) -> Path:
    folder = tmp_path / "home"
    folder.mkdir()
    return folder


@pytest.fixture
def roots(project: Path, home: Path) -> ScopeRoots:
    return ScopeRoots(project=project, home=home)


@pytest.fixture
def templates(tmp_path: Path) -> Path:
    folder = tmp_path / "templates"
    write_templates(folder)
    return folder


@pytest.fixture
def specs() -> List[FileSpec]:
    return [instructions_spec(), agent_spec()]
