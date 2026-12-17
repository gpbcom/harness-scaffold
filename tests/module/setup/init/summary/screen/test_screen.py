from __future__ import annotations

import io
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pytest
from pydantic import JsonValue

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.setup.summary.summary import SetupSummary
from hscaffold.module.setup.init.summary.screen.screen import SummaryScreen

CLASH_ACTION = "Choose one source for it or change the answers of the step that chose them."


def a_summary(
    groups: List[Dict[str, JsonValue]],
    clashes: Optional[List[Dict[str, JsonValue]]] = None,
    skipped: Optional[List[str]] = None,
    warnings: Optional[List[str]] = None,
) -> SetupSummary:
    return SetupSummary.model_validate(
        {
            "folder": "demo",
            "answers": {
                "project": "demo, a shop",
                "languages": "python",
                "git": "github",
                "project-management": "github-projects",
                "ai-tools": "claude-code",
                "modules": "billing",
            },
            "groups": groups,
            "clashes": clashes or [],
            "skipped": skipped or [],
            "warnings": warnings or [],
        }
    )


def a_group(source: str, paths: List[JsonValue], kind: str = "module", step: str = "modules") -> Dict[str, JsonValue]:
    return {"kind": kind, "source": source, "step": step, "paths": paths}


def a_screen(environment: Optional[Dict[str, str]] = None) -> Tuple[SummaryScreen, io.StringIO]:
    output = io.StringIO()
    probe = ModeProbe(environment=environment, stdout=output, plain=True)
    return SummaryScreen(console=TerminalConsole(probe=probe)), output


def shown(summary: SetupSummary, environment: Optional[Dict[str, str]] = None) -> str:
    screen, output = a_screen(environment)
    screen.display(summary)
    return output.getvalue()


class TestSummaryScreen:
    def test_every_answer_is_shown_with_its_label(self) -> None:
        text = shown(a_summary([a_group("billing", ["a.md"])]))
        for label, value in [
            ("Project", "demo, a shop"),
            ("Languages", "python"),
            ("Git host", "github"),
            ("Management", "github-projects"),
            ("AI tools", "claude-code"),
            ("Modules", "billing"),
        ]:
            assert label in text
            assert value in text

    def test_the_folder_is_shown(self) -> None:
        assert "Folder demo" in shown(a_summary([]))

    def test_the_count_of_files_and_folders_is_shown(self) -> None:
        groups = [a_group("billing", ["docs/a.md", "docs/b.md", "src/c.py"])]
        assert "Will write 3 files in 2 folders" in shown(a_summary(groups))

    def test_a_group_shows_its_source_its_count_and_its_paths(self) -> None:
        text = shown(a_summary([a_group("billing", ["a.md", "b.md"])]))
        assert "billing  2 files  a.md, b.md" in text
        assert "..." not in text

    def test_a_group_of_one_file_says_file_in_the_singular(self) -> None:
        assert "billing  1 file  a.md" in shown(a_summary([a_group("billing", ["a.md"])]))

    def test_a_group_of_more_than_three_paths_ends_with_dots(self) -> None:
        text = shown(a_summary([a_group("billing", ["a.md", "b.md", "c.md", "d.md"])]))
        assert "billing  4 files  a.md, b.md, c.md ..." in text
        assert "d.md" not in text

    def test_a_group_of_exactly_three_paths_has_no_dots(self) -> None:
        text = shown(a_summary([a_group("billing", ["a.md", "b.md", "c.md"])]))
        assert "a.md, b.md, c.md" in text
        assert "..." not in text

    def test_each_skipped_item_is_shown(self) -> None:
        text = shown(a_summary([], skipped=["Sales module: not chosen", "Docs pack: not needed"]))
        assert "Sales module: not chosen" in text
        assert "Docs pack: not needed" in text

    def test_each_warning_is_shown_with_the_warn_word(self) -> None:
        text = shown(a_summary([], warnings=["No tests folder", "No licence"]))
        assert "warning" in text
        assert "No tests folder" in text
        assert "No licence" in text

    def test_a_clash_names_its_path_and_both_sources_then_the_next_step(self) -> None:
        clash: Dict[str, JsonValue] = {"path": "AGENTS.md", "sources": ["claude-code", "codex"], "steps": ["ai-tools"]}
        text = shown(a_summary([], clashes=[clash]))
        assert "claude-code and codex both write AGENTS.md" in text
        assert text.index("both write AGENTS.md") < text.index(CLASH_ACTION)

    def test_the_next_step_is_absent_without_a_clash(self) -> None:
        assert CLASH_ACTION not in shown(a_summary([a_group("billing", ["a.md"])]))

    def test_the_next_step_is_shown_once_for_several_clashes(self) -> None:
        clashes: List[Dict[str, JsonValue]] = [
            {"path": "A.md", "sources": ["x", "y"], "steps": ["modules"]},
            {"path": "B.md", "sources": ["x", "z"], "steps": ["modules"]},
        ]
        text = shown(a_summary([], clashes=clashes))
        assert "x and y both write A.md" in text
        assert "x and z both write B.md" in text
        assert text.count(CLASH_ACTION) == 1

    def test_plain_output_holds_no_escape_code(self) -> None:
        clash: Dict[str, JsonValue] = {"path": "A.md", "sources": ["x", "y"], "steps": ["modules"]}
        summary = a_summary([a_group("billing", ["a.md"])], [clash], ["skip"], ["warn"])
        assert "\x1b" not in shown(summary, {"NO_COLOR": "1"})

    def test_displaying_writes_no_file(self, tmp_path: Path) -> None:
        shown(a_summary([a_group("billing", ["a.md"])]))
        assert list(tmp_path.iterdir()) == []

    @pytest.mark.parametrize("key", ["project", "languages", "git", "project-management", "ai-tools", "modules"])
    def test_every_answer_key_has_a_label(self, key: str) -> None:
        assert key in SummaryScreen.LABELS
