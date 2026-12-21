from __future__ import annotations

from pathlib import Path
from typing import List, Optional

import pytest

from hscaffold.module.spec.exception import SESpecPageUnreadable
from hscaffold.module.spec.mockup.state.state import ScreenStateReader

FOLDER = "docs/specs"
HEADER = (
    "| State | What it shows | Personas | Entities | Entity states | Devices | Images | Source |\n"
    "| --- | --- | --- | --- | --- | --- | --- | --- |\n"
)
PERSONA = "[U1](../../../01-personas/u1-buyer.md)"
ENTITY = "[E-F6-01](../data/e-f6-01-order.md)"


def row(state: str, personas: str = PERSONA, entities: str = ENTITY, images: str = "generated") -> str:
    return f"| {state} | Shows it | {personas} | {entities} | open | desktop, mobile | {images} | specified |\n"


def screen(rows: List[str], heading: Optional[str] = "## States") -> str:
    text = "# Screen\n\n## Purpose\n\nText.\n\n"
    if heading is not None:
        text += f"{heading}\n\n{HEADER}" + "".join(rows)
    return text


class TestScreenStateReader:
    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        base = tmp_path / FOLDER
        (base / "01-personas").mkdir(parents=True)
        (base / "01-personas" / "u1-buyer.md").write_text("# Buyer\n", encoding="utf-8")
        (base / "02-functional" / "f06-pipeline" / "data").mkdir(parents=True)
        (base / "02-functional" / "f06-pipeline" / "data" / "e-f6-01-order.md").write_text(
            "# Order\n", encoding="utf-8"
        )
        (base / "02-functional" / "f06-pipeline" / "screens").mkdir(parents=True)
        return tmp_path

    def write(self, root: Path, name: str, text: str) -> None:
        path = root / FOLDER / "02-functional" / "f06-pipeline" / "screens" / name
        path.write_text(text, encoding="utf-8")

    def page(self, name: str) -> str:
        return f"{FOLDER}/02-functional/f06-pipeline/screens/{name}"

    def test_two_screens_of_three_states_give_six_states_in_path_order(self, root: Path) -> None:
        names = ["empty", "filled", "error"]
        self.write(root, "s-f6-02-b.md", screen([row(n) for n in names]))
        self.write(root, "s-f6-01-a.md", screen([row(n) for n in names]))
        states, problems = ScreenStateReader(root, FOLDER).states(names)
        assert problems == []
        assert [(s.screen, s.state) for s in states] == [
            ("S-F6-01", "empty"),
            ("S-F6-01", "filled"),
            ("S-F6-01", "error"),
            ("S-F6-02", "empty"),
            ("S-F6-02", "filled"),
            ("S-F6-02", "error"),
        ]

    def test_a_state_carries_every_field_of_its_row(self, root: Path) -> None:
        self.write(root, "s-f6-01-a.md", screen([row("empty"), row("filled")]))
        states, _ = ScreenStateReader(root, FOLDER).states(["empty", "filled"])
        state = states[1]
        assert state.screen == "S-F6-01"
        assert state.owner == "f06"
        assert state.state == "filled"
        assert list(state.personas) == ["U1"]
        assert list(state.entities) == ["E-F6-01"]
        assert list(state.links) == [
            f"{FOLDER}/01-personas/u1-buyer.md",
            f"{FOLDER}/02-functional/f06-pipeline/data/e-f6-01-order.md",
        ]
        assert list(state.devices) == ["desktop", "mobile"]
        assert state.images == "generated"
        assert state.has_images is True
        assert state.page == self.page("s-f6-01-a.md")
        assert state.line == 12

    def test_an_images_cell_of_none_is_read_without_images(self, root: Path) -> None:
        self.write(root, "s-f6-01-a.md", screen([row("empty", images="none: never seen")]))
        states, problems = ScreenStateReader(root, FOLDER).states(["empty"])
        assert problems == []
        assert states[0].images == "none: never seen"
        assert states[0].has_images is False

    def test_a_page_without_a_states_section_is_skipped_with_one_problem(self, root: Path) -> None:
        self.write(root, "s-f6-01-a.md", screen([], heading=None))
        self.write(root, "s-f6-02-b.md", screen([row("empty")]))
        states, problems = ScreenStateReader(root, FOLDER).states(["empty"])
        assert [s.screen for s in states] == ["S-F6-02"]
        assert len(problems) == 1
        assert problems[0].startswith(f"{self.page('s-f6-01-a.md')}:1: ")

    def test_a_state_not_in_the_names_leaves_its_whole_screen_out(self, root: Path) -> None:
        self.write(root, "s-f6-01-a.md", screen([row("empty"), row("unknown")]))
        self.write(root, "s-f6-02-b.md", screen([row("empty")]))
        states, problems = ScreenStateReader(root, FOLDER).states(["empty"])
        assert [s.screen for s in states] == ["S-F6-02"]
        assert len(problems) == 1
        assert problems[0].startswith(f"{self.page('s-f6-01-a.md')}:12: ")

    def test_a_row_linking_a_missing_page_leaves_its_whole_screen_out(self, root: Path) -> None:
        missing = "[U2](../../../01-personas/u2-ghost.md)"
        self.write(root, "s-f6-01-a.md", screen([row("empty"), row("filled", personas=missing)]))
        self.write(root, "s-f6-02-b.md", screen([row("empty")]))
        states, problems = ScreenStateReader(root, FOLDER).states(["empty", "filled"])
        assert [s.screen for s in states] == ["S-F6-02"]
        assert len(problems) == 1
        assert problems[0].startswith(f"{self.page('s-f6-01-a.md')}:12: ")

    def test_a_file_that_does_not_match_the_screen_pattern_is_ignored(self, root: Path) -> None:
        self.write(root, "notes.md", "not a screen")
        self.write(root, "s-f6-01-a.md", screen([row("empty")]))
        states, problems = ScreenStateReader(root, FOLDER).states(["empty"])
        assert len(states) == 1
        assert problems == []

    def test_a_page_that_is_not_utf_8_is_refused(self, root: Path) -> None:
        path = root / FOLDER / "02-functional" / "f06-pipeline" / "screens" / "s-f6-01-a.md"
        path.write_bytes(b"# Screen\n\xff\xfe\n")
        with pytest.raises(SESpecPageUnreadable):
            ScreenStateReader(root, FOLDER).states(["empty"])
