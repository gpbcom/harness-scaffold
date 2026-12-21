from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.model.module.document.catalog.catalog import DocumentIconCatalog
from hscaffold.model.module.document.icon.icon import DocumentIcon
from hscaffold.model.module.ticket.draft.draft import TicketDraft
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.ticket.opening.opening import TicketOpening


def a_page(opening: TicketOpening) -> str:
    row = RoadmapTicketRow(
        id="T5.30",
        title="Sample ticket",
        phase_title="P5: Sample",
        phase_page="05-p5-sample.md",
        sprint="S01",
        epic="E5.1 Sample epic",
        delivers="A sample.",
        where="src/sample/",
        done_when="The roadmap criterion.",
        prerequisites=[],
    )
    draft = TicketDraft(delivers="A sample.", criteria="- Criterion.", sections="- Extra", out_of_scope="Nothing.")
    return opening.render(row, "../../specs/roadmap.md#s01", {}, draft)


def a_changed_catalog() -> DocumentIconCatalog:
    names = ["ticket", "phase", "delivers", "specifications", "acceptance-criteria", "out-of-scope"]
    icons = [DocumentIcon.model_construct(name=name, group=None, icon=f"<{name}>", words=[]) for name in names]
    return DocumentIconCatalog.model_construct(icons=icons)


class TestTicketPageIcons:
    @pytest.mark.parametrize(
        "heading",
        [
            "# 🎫 T5.30: Sample ticket",
            "## 🛣️ Roadmap",
            "## 🔭 What it delivers",
            "## 📚 Specifications",
            "## ☑️ Acceptance criteria",
            "## 🚫 Out of scope",
        ],
    )
    def test_the_title_and_each_section_carry_their_icon(self, heading: str) -> None:
        lines = a_page(TicketOpening(Path.cwd())).splitlines()

        assert heading in lines

    def test_no_placeholder_is_left(self) -> None:
        text = a_page(TicketOpening(Path.cwd()))

        assert "{{" not in text
        assert "}}" not in text

    def test_a_changed_catalog_writes_the_new_icons(self) -> None:
        icons = DocumentIcons(catalog=a_changed_catalog())
        lines = a_page(TicketOpening(Path.cwd(), icons=icons)).splitlines()

        assert "# <ticket> T5.30: Sample ticket" in lines
        assert "## <phase> Roadmap" in lines
        assert "## <out-of-scope> Out of scope" in lines
