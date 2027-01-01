from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, List

# Third-party imports
import pytest

# First-party imports
from tests.layout.documentation.spec.command.command import EngineCommands
from tests.layout.documentation.spec.drift import SpecDrift
from tests.layout.documentation.spec.key.key import ConfigKeys
from tests.layout.documentation.spec.page.page import SpecPage


class TestSpecDrift:
    DRIFT: ClassVar[SpecDrift] = SpecDrift(EngineCommands(), ConfigKeys())
    PAGES: ClassVar[List[Path]] = sorted(SpecPage.FOLDER.rglob("*.md"))
    IDS: ClassVar[List[str]] = [path.relative_to(SpecPage.FOLDER).as_posix() for path in PAGES]

    def _page(self, root: Path, text: str) -> SpecPage:
        path = root / "page.md"
        path.write_text(text, encoding="utf-8")
        return SpecPage(path, root)

    def _findings(self, root: Path, text: str) -> List[str]:
        drift = SpecDrift(self.DRIFT.commands, self.DRIFT.keys, root)
        return drift.findings(self._page(root, text))

    @pytest.mark.parametrize("path", PAGES, ids=IDS)
    def test_every_name_of_a_page_is_in_the_code_or_marked_as_not_built(self, path: Path) -> None:
        assert self.DRIFT.findings(SpecPage(path)) == []

    @pytest.mark.parametrize("path", PAGES, ids=IDS)
    def test_no_page_marks_as_not_built_a_name_the_code_has(self, path: Path) -> None:
        assert self.DRIFT.stale(SpecPage(path)) == []

    @pytest.mark.parametrize(
        ("text", "name"),
        [
            ("Run `hscaffold frobnicate <ID>`.", "hscaffold frobnicate"),
            ("Run `hscaffold ticket frobnicate`.", "hscaffold ticket frobnicate"),
            ("```console\n$ hscaffold frobnicate\n```", "hscaffold frobnicate"),
            ("See `src/hscaffold/made_up.py`.", "src/hscaffold/made_up.py"),
            ("Set `specs.made-up`.", "specs.made-up"),
            ("| T9.99 Done |\n\nSee `tests/made_up`.", "tests/made_up"),
        ],
    )
    def test_a_made_up_name_is_found_with_its_page(self, tmp_path: Path, text: str, name: str) -> None:
        assert [finding.split(" ", 1)[1] for finding in self._findings(tmp_path, text)] == [name]
        assert self._findings(tmp_path, text)[0].startswith("page.md:")

    @pytest.mark.parametrize(
        "text",
        [
            "```text\nwriting tests/plan_test.py\n```",
            "| Name | Example |\n|---|---|\n| `path` | `tests/x.py` |",
            "| T9.99 A ticket that is not done | `tests/made_up` |",
            "**Built:** ⬜ not yet\n\nRun `hscaffold frobnicate`.",
            "**Built:** 🟡 partly. ⬜ not yet: `hscaffold frobnicate`.\n\nRun `hscaffold frobnicate <ID>`.",
            "Run `hscaffold ticket run <ID>` with `specs.change-format: delta` and `tests/layout/`.",
        ],
    )
    def test_examples_marks_and_open_tickets_are_left_out(self, tmp_path: Path, text: str) -> None:
        (tmp_path / "tests" / "layout").mkdir(parents=True)
        assert self._findings(tmp_path, text) == []

    def test_a_mark_that_names_a_built_command_is_stale(self, tmp_path: Path) -> None:
        page = self._page(tmp_path, "**Built:** 🟡 partly. ⬜ not yet: `hscaffold doctor`.")
        drift = SpecDrift(self.DRIFT.commands, self.DRIFT.keys, tmp_path)
        assert drift.stale(page) == ["page.md hscaffold doctor"]
