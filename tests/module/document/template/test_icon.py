from __future__ import annotations

import re
from pathlib import Path
from typing import List

import pytest

import hscaffold
from hscaffold.module.document.icon.icon import DocumentIcons

TEMPLATES = Path(hscaffold.__file__).parent / "conf" / "templates"


def spec_and_ticket_templates() -> List[Path]:
    return [*sorted((TEMPLATES / "spec").glob("**/*.md")), TEMPLATES / "ticket" / "ticket.md"]


def outside_fences(text: str) -> List[str]:
    lines: List[str] = []
    fenced = False
    for line in text.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        elif not fenced:
            lines.append(line)
    return lines


def headings(text: str) -> List[str]:
    lines = outside_fences(text)
    first = next(line for line in lines if line.startswith("# "))
    return [first] + [line for line in lines if line.startswith("## ")]


class TestTemplateIcons:
    def test_the_glob_finds_the_spec_templates_and_the_ticket_template(self) -> None:
        names = {path.name for path in spec_and_ticket_templates()}
        assert {"decision.md", "root.md", "ticket.md"} <= names

    @pytest.mark.parametrize("path", spec_and_ticket_templates(), ids=lambda path: path.name)
    def test_every_heading_starts_with_an_icon_placeholder_of_the_list(self, path: Path) -> None:
        names = {icon.name for icon in DocumentIcons().catalog().icons}
        for heading in headings(path.read_text(encoding="utf-8")):
            match = re.match(r"^#+ \{\{icon:([a-z-]+)\}\}", heading)
            assert match, f"{path.name}: no icon placeholder in {heading!r}"
            assert match.group(1) in names, f"{path.name}: unknown icon in {heading!r}"

    @pytest.mark.parametrize("path", spec_and_ticket_templates(), ids=lambda path: path.name)
    def test_every_status_line_holds_a_state_badge(self, path: Path) -> None:
        states = {icon.name for icon in DocumentIcons().catalog().icons if icon.group == "state"}
        for line in outside_fences(path.read_text(encoding="utf-8")):
            if line.startswith("**Status:**"):
                match = re.search(r"\{\{badge:([a-z-]+)(:[^}]*)?\}\}", line)
                assert match, f"{path.name}: no badge in {line!r}"
                assert match.group(1) in states, f"{path.name}: {match.group(1)} is no state"

    @pytest.mark.parametrize("path", spec_and_ticket_templates(), ids=lambda path: path.name)
    def test_no_heading_lacks_its_icon_once_the_template_is_filled(self, path: Path) -> None:
        icons = DocumentIcons()
        filled = icons.fill(path.read_text(encoding="utf-8"))
        every = icons.every_icon()
        for heading in headings(filled):
            text = heading.lstrip("#").lstrip(" ")
            assert any(text.startswith(icon) for icon in every), f"{path.name}: no icon in {heading!r}"
