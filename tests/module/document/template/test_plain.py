from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

import hscaffold
from hscaffold.module.document.icon.icon import DocumentIcons

TEMPLATES = Path(hscaffold.__file__).parent / "conf" / "templates"


def plain_files() -> List[Path]:
    files = [path for path in sorted((TEMPLATES / "adapter" / "ai").rglob("*")) if path.is_file()]
    for name in ("ticket/planner.md", "ticket/ticket-writer.md", "ticket/run/worker.md", "ticket/run/integrator.md"):
        files.append(TEMPLATES / name)
    return files


class TestPlainTemplates:
    def test_the_plain_files_are_found(self) -> None:
        names = {path.name for path in plain_files()}
        assert {"AGENTS.md", "instructions.md", "planner.md", "worker.md", "integrator.md"} <= names

    @pytest.mark.parametrize("path", plain_files(), ids=lambda path: str(path.relative_to(TEMPLATES)))
    def test_a_plain_file_holds_no_icon_of_the_list(self, path: Path) -> None:
        text = path.read_text(encoding="utf-8")
        found = [icon for icon in DocumentIcons().every_icon() if icon in text]
        assert found == []

    @pytest.mark.parametrize("path", plain_files(), ids=lambda path: str(path.relative_to(TEMPLATES)))
    @pytest.mark.parametrize("placeholder", ["{{icon:", "{{badge:", "{{legend:"])
    def test_a_plain_file_holds_no_icon_placeholder(self, path: Path, placeholder: str) -> None:
        assert placeholder not in path.read_text(encoding="utf-8")
