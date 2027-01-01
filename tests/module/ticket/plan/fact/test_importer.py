from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.module.ticket.plan.fact.fact import PlannerFacts
from hscaffold.module.ticket.plan.importer.importer import PlanImporters


class TestPlannerFactsImporters:
    def _write(self, root: Path, path: str, text: str) -> None:
        file = root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")

    def _tree(self, root: Path) -> None:
        self._write(root, "src/pkg/mod.py", "class Name:\n    pass\n\n\ndef lonely() -> None:\n    pass\n")
        self._write(root, "src/pkg/user.py", "from pkg.mod import Name\n")
        self._write(root, "src/other/user.py", "from pkg.mod import Name\n")

    def _row(self, where: str) -> RoadmapTicketRow:
        return RoadmapTicketRow(
            id="T1.01",
            title="The ticket",
            phase_title="Phase one",
            phase_page="docs/specs/phase.md",
            sprint="S1",
            delivers="Something.",
            where=where,
            done_when="It works.",
            prerequisites=[],
        )

    def _facts(self, root: Path, where: str, pack_ids: Optional[List[str]]) -> str:
        importers = PlanImporters(root, pack_ids) if pack_ids is not None else None
        path = PlannerFacts(root, root / "tickets", importers=importers).write(self._row(where))
        return path.read_text(encoding="utf-8")

    def _section(self, text: str) -> List[str]:
        parts = text.split(f"{PlannerFacts.IMPORTERS_TITLE}\n", 1)
        assert len(parts) == 2, "No section Importers."
        return parts[1].split("\n## ", 1)[0].splitlines()

    def test_the_title_is_pinned(self) -> None:
        assert PlannerFacts.IMPORTERS_TITLE == "## Importers"

    def test_the_section_follows_the_prerequisites_and_opens_with_the_rule(self, tmp_path: Path) -> None:
        self._tree(tmp_path)
        text = self._facts(tmp_path, "`src/pkg/`", ["python"])
        assert text.index("## Prerequisites") < text.index(PlannerFacts.IMPORTERS_TITLE)
        assert self._section(text)[:3] == ["", PlannerFacts.IMPORTERS_RULE, ""]

    @pytest.mark.parametrize("where", ["`src/pkg/`", "`src/pkg`", "`src\\pkg`"])
    def test_each_name_of_the_areas_is_given_with_its_file_and_importers(self, tmp_path: Path, where: str) -> None:
        self._tree(tmp_path)
        section = self._section(self._facts(tmp_path, where, ["python"]))
        assert "- `pkg.mod.Name` (`src/pkg/mod.py`): `src/other/user.py`, `src/pkg/user.py`" in section
        assert "- `pkg.mod.lonely` (`src/pkg/mod.py`): no importer" in section

    def test_the_pack_that_lists_nothing_is_said(self, tmp_path: Path) -> None:
        self._tree(tmp_path)
        section = self._section(self._facts(tmp_path, "`src/pkg/`", ["python", "typescript"]))
        assert f"- {PlanImporters.UNLISTED_LINE.format(pack='typescript')}" in section
        assert "None." not in section

    def test_a_section_with_no_name_and_no_unlisted_pack_says_none(self, tmp_path: Path) -> None:
        section = self._section(self._facts(tmp_path, "`src/fresh/`", ["python"]))
        assert "None." in section

    def test_without_importers_the_section_says_no_language_pack_was_given(self, tmp_path: Path) -> None:
        self._tree(tmp_path)
        section = self._section(self._facts(tmp_path, "`src/pkg/`", None))
        assert PlannerFacts.NO_PACK_LINE in section
        assert not any("pkg.mod" in line for line in section)

    def test_the_same_inputs_give_the_same_bytes(self, tmp_path: Path) -> None:
        self._tree(tmp_path)
        facts = PlannerFacts(
            tmp_path, tmp_path / "tickets", importers=PlanImporters(tmp_path, ["python", "typescript"])
        )
        row = self._row("`src/pkg/`, `src/other/`")
        path = facts.write(row)
        first = path.read_bytes()
        facts.write(row)
        assert path.read_bytes() == first
