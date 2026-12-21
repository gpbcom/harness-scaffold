from __future__ import annotations

from pathlib import Path
from typing import Tuple

import pytest

from hscaffold.module.ticket.opening.check.check import TicketCheck

PAGE = "02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket.md"
ROADMAP = "00-vision/roadmap/phases/p5.md"
ICONS = {
    "## Roadmap": "🛣️",
    "## What it delivers": "🔭",
    "## Specifications": "📚",
    "## Acceptance criteria": "☑️",
    "## Out of scope": "🚫",
}


def a_project(tmp_path: Path) -> Tuple[Path, Path]:
    specs = tmp_path / "docs" / "specs"
    for name in (PAGE, ROADMAP):
        path = specs / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# Page\n", encoding="utf-8")
    folder = tmp_path / "docs" / "tickets" / "T5.06"
    folder.mkdir(parents=True)
    return specs, folder


def a_text(icons: bool, skip: str = "") -> str:
    body = {"## Roadmap": f"[P5](../../specs/{ROADMAP})", "## Specifications": f"[UC-F5-01](../../specs/{PAGE})"}
    text = "# 🎫 T5.06\n\n" if icons else "# T5.06\n\n"
    for name in TicketCheck.SECTIONS:
        if name == skip:
            continue
        heading = name.replace("## ", f"## {ICONS[name]} ") if icons else name
        text += f"{heading}\n\n{body.get(name, 'Text.')}\n\n"
    return text


class TestTicketCheckWords:
    @pytest.mark.parametrize("icons", [True, False])
    def test_a_page_is_sound_whether_its_sections_carry_icons_or_not(self, tmp_path: Path, icons: bool) -> None:
        specs, folder = a_project(tmp_path)

        assert TicketCheck(specs).problems(a_text(icons), folder) == []

    @pytest.mark.parametrize("icons", [True, False])
    def test_a_missing_section_is_still_named(self, tmp_path: Path, icons: bool) -> None:
        specs, folder = a_project(tmp_path)
        problems = TicketCheck(specs).problems(a_text(icons, skip="## Out of scope"), folder)

        assert len(problems) == 1
        assert "## Out of scope" in problems[0]
