from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.module.ticket.start.rule.area.area import StartArea
from tests.module.ticket.group.run.helpers import PHASES_FOLDER, write_roadmap
from tests.module.ticket.start.rule.rule.helpers import OTHER, TICKET, a_row, a_rule


def a_row_of(where: str) -> RoadmapTicketRow:
    return a_row().model_copy(update={"where": where})


def name_where(root: Path, where: str) -> None:
    page = root / PHASES_FOLDER / "p1.md"
    text = page.read_text(encoding="utf-8")
    page.write_text(text.replace("| Delivers | Where |", f"| Delivers | {where} |"), encoding="utf-8")


class TestStartArea:
    def test_a_row_naming_no_path_between_backticks_has_no_area(self, tmp_path: Path) -> None:
        assert StartArea(tmp_path).paths(a_row_of("The backend/x/ folder and mkdocs.yml.")) == []

    @pytest.mark.parametrize(
        ("where", "areas"),
        [
            ("`backend/x/`", ["backend/x/"]),
            ("`backend\\x\\`", ["backend/x/"]),
            ("`backend\\x\\y.py`", ["backend/x/y.py"]),
            ("`./backend/x/`", ["backend/x/"]),
            ("`./mkdocs.yml`", ["mkdocs.yml"]),
        ],
    )
    def test_a_path_is_normalised(self, tmp_path: Path, where: str, areas: List[str]) -> None:
        assert StartArea(tmp_path).paths(a_row_of(where)) == areas

    @pytest.mark.parametrize("where", ["`backend/x`", "`backend\\x`", "`./backend/x`"])
    def test_a_folder_on_disk_is_written_with_one_trailing_slash(self, tmp_path: Path, where: str) -> None:
        (tmp_path / "backend" / "x").mkdir(parents=True)

        assert StartArea(tmp_path).paths(a_row_of(where)) == ["backend/x/"]

    def test_a_path_that_is_no_folder_on_disk_is_kept_as_written(self, tmp_path: Path) -> None:
        assert StartArea(tmp_path).paths(a_row_of("`backend/x`")) == ["backend/x"]

    @pytest.mark.parametrize("on_disk", [False, True])
    def test_a_file_at_the_repository_root_stays_one_file(self, tmp_path: Path, on_disk: bool) -> None:
        if on_disk:
            (tmp_path / "mkdocs.yml").write_text("site_name: Sample\n", encoding="utf-8")
            (tmp_path / "docs").mkdir()

        assert StartArea(tmp_path).paths(a_row_of("`mkdocs.yml`, `docs/`")) == ["docs/", "mkdocs.yml"]

    @pytest.mark.parametrize("where", ["`*`", "`./`", "`*` and `./`"])
    def test_a_star_and_an_empty_item_are_skipped(self, tmp_path: Path, where: str) -> None:
        assert StartArea(tmp_path).paths(a_row_of(f"{where}, `docs/`")) == ["docs/"]

    def test_the_areas_come_back_sorted_and_once_each(self, tmp_path: Path) -> None:
        (tmp_path / "backend" / "x").mkdir(parents=True)
        row = a_row_of("`mkdocs.yml`, `docs/`, `backend/x`, `./backend/x/`, `docs\\`, `mkdocs.yml`")

        assert StartArea(tmp_path).paths(row) == ["backend/x/", "docs/", "mkdocs.yml"]

    def test_the_area_held_by_a_ticket_is_read_from_its_roadmap_row(self, tmp_path: Path) -> None:
        write_roadmap(tmp_path, {TICKET: []})
        name_where(tmp_path, "`mkdocs.yml`, `docs/`")

        assert StartArea(tmp_path).held(TICKET) == ["docs/", "mkdocs.yml"]

    def test_an_unknown_ticket_holds_nothing_and_is_warned_about(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        write_roadmap(tmp_path, {TICKET: []})

        assert StartArea(tmp_path).held(OTHER) == []
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_a_ticket_of_a_project_with_no_roadmap_holds_nothing_and_is_warned_about(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        assert StartArea(tmp_path).held(TICKET) == []
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    @pytest.mark.parametrize(
        ("other", "overlaps"),
        [("`mkdocs.yml`", [("mkdocs.yml", "mkdocs.yml")]), ("`docs/index.md`", []), ("`docs/`", [])],
    )
    def test_a_root_file_overlaps_only_itself(
        self, tmp_path: Path, other: str, overlaps: List[Tuple[str, str]]
    ) -> None:
        area = StartArea(tmp_path)

        own = area.paths(a_row_of("`mkdocs.yml`"))
        held = area.paths(a_row_of(other))

        assert a_rule(tmp_path).shared(own, held) == overlaps
