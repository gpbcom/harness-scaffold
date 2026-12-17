from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from tests.module.lifecycle.command.helpers import HARNESS_YAML


@pytest.fixture
def home(tmp_path: Path) -> Path:
    folder = tmp_path / "home"
    folder.mkdir()
    return folder


@pytest.fixture
def project(tmp_path: Path) -> Path:
    folder = tmp_path / "project"
    folder.mkdir()
    (folder / "harness.yaml").write_text(HARNESS_YAML, encoding="utf-8")
    return folder


@pytest.fixture
def templates(tmp_path: Path) -> Path:
    folder = tmp_path / "templates" / "rule"
    folder.mkdir(parents=True)
    (folder / "one.md").write_text("Rule one.\n", encoding="utf-8")
    (folder / "two.md").write_text("Rule two.\n", encoding="utf-8")
    return tmp_path / "templates"


@pytest.fixture
def specs() -> List[FileSpec]:
    return [
        FileSpec(kind=FileKind.RULE, path=".claude/rules/one.md", template="rule/one.md", template_version="1"),
        FileSpec(kind=FileKind.RULE, path=".claude/rules/two.md", template="rule/two.md", template_version="1"),
    ]
