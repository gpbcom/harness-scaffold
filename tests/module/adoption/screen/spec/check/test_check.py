from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.screen.draft.enums import DraftCause
from hscaffold.module.adoption.screen.spec.check.check import DraftCheck


class TestDraftCheck:
    CODE = "src/app.py"
    SHOT = "shots/home.png"
    STATES = ("empty", "error")
    TEMPLATE = "## Purpose\n\n<!-- What it is for. -->\n\n## Layout\n\nDescribe it.\n\n## States\n\nList them.\n"
    MARKED = "(Proposed). Source: `src/app.py#L1`"
    PURPOSE = f"## Purpose\n\nLists the orders {MARKED}\n\n"
    LAYOUT = "## Layout\n\nA table of orders (Proposed). Source: `shots/home.png`\n\n"
    STATES_SECTION = (
        "## States\n\n"
        "| State | What is shown |\n"
        "| --- | --- |\n"
        f"| empty | No order {MARKED} |\n"
        "| error | A message (Proposed). Source: `src/app.py#L3` |\n"
    )
    VALID = PURPOSE + LAYOUT + STATES_SECTION

    def _root(self, root: Path) -> Path:
        (root / "src").mkdir()
        (root / "shots").mkdir()
        (root / self.CODE).write_text("first = 1\nsecond = 2\nthird = 3\n", encoding="utf-8")
        (root / self.SHOT).write_bytes(b"\x89PNG\r\n\x1a\n")
        return root

    def _check(self, root: Path) -> DraftCheck:
        return DraftCheck(self._root(root))

    def _body(self, statement: str) -> str:
        return f"## Purpose\n\n{statement}\n"

    def _tree(self, root: Path) -> Dict[str, Tuple[int, bytes]]:
        return {
            path.relative_to(root).as_posix(): (path.stat().st_mtime_ns, path.read_bytes() if path.is_file() else b"")
            for path in root.rglob("*")
        }

    def test_a_marked_and_sourced_body_with_known_states_has_no_problem(self, tmp_path: Path) -> None:
        assert self._check(tmp_path).problems(self.VALID, self.TEMPLATE, self.STATES) == []

    def test_headings_comments_fences_and_table_headers_are_no_statements(self, tmp_path: Path) -> None:
        body = (
            "## Purpose\n\n"
            "### Detail\n\n"
            "<!-- A note. -->\n\n"
            "```text\nnot a statement\n```\n\n"
            "| Field | Value |\n"
            "| --- | --- |\n"
            f"| Total | A sum {self.MARKED} |\n"
        )
        assert self._check(tmp_path).source_problems(body) == []

    @pytest.mark.parametrize(
        "statement",
        [
            "Lists the orders. Source: `src/app.py#L1`",
            "- Lists the orders. Source: `shots/home.png`",
            "| Total | A sum. Source: `src/app.py#L2` |",
        ],
    )
    def test_a_statement_without_the_mark_is_named(self, tmp_path: Path, statement: str) -> None:
        findings = self._check(tmp_path).source_problems(self._body(statement))
        assert [(one.line, one.statement, one.cause) for one in findings] == [(3, statement, DraftCause.NO_MARK)]

    @pytest.mark.parametrize(
        "statement",
        [
            "Lists the orders (Proposed).",
            "Lists the orders (Proposed). Source: src/app.py#L1",
            "- Lists the orders (Proposed). Seen in `src/app.py`",
        ],
    )
    def test_a_statement_without_a_source_is_named(self, tmp_path: Path, statement: str) -> None:
        findings = self._check(tmp_path).source_problems(self._body(statement))
        assert [(one.line, one.statement, one.cause) for one in findings] == [(3, statement, DraftCause.NO_SOURCE)]

    def test_a_statement_without_mark_or_source_gives_both_causes(self, tmp_path: Path) -> None:
        findings = self._check(tmp_path).source_problems(self._body("Lists the orders."))
        assert sorted(one.cause for one in findings) == [DraftCause.NO_MARK, DraftCause.NO_SOURCE]

    def test_the_last_line_of_a_file_is_a_source(self, tmp_path: Path) -> None:
        body = self._body("Lists the orders (Proposed). Source: `src/app.py#L3`")
        assert self._check(tmp_path).source_problems(body) == []

    @pytest.mark.parametrize(
        "source",
        [
            "src/missing.py#L1",
            "shots/missing.png",
            "src",
            "src/app.py#L4",
            "{root}/src/app.py#L1",
            "src\\app.py#L1",
            "src/../src/app.py#L1",
        ],
        ids=["no-file", "no-screenshot", "folder", "past-the-end", "absolute", "backslash", "parent-segment"],
    )
    def test_a_source_that_is_not_a_line_of_a_file_below_the_root_is_named(self, tmp_path: Path, source: str) -> None:
        check = self._check(tmp_path)
        (tmp_path / "src\\app.py").write_text("first = 1\n", encoding="utf-8")
        statement = f"Lists the orders (Proposed). Source: `{source.replace('{root}', tmp_path.as_posix())}`"
        findings = check.source_problems(self._body(statement))
        assert [(one.line, one.statement, one.cause) for one in findings] == [(3, statement, DraftCause.MISSING_SOURCE)]

    @pytest.mark.parametrize("state", ["loading", "Empty", "empty state"])
    def test_a_states_row_with_a_state_not_given_is_named(self, tmp_path: Path, state: str) -> None:
        body = self.VALID + f"| {state} | A spinner {self.MARKED} |\n"
        findings = self._check(tmp_path).state_problems(body, self.STATES)
        line = len(body.splitlines())
        assert [(one.line, one.cause) for one in findings] == [(line, DraftCause.UNKNOWN_STATE)]
        assert state in findings[0].statement

    def test_a_table_outside_the_states_section_names_no_state(self, tmp_path: Path) -> None:
        body = f"## Layout\n\n| Field | Value |\n| --- | --- |\n| Total | A sum {self.MARKED} |\n\n"
        assert self._check(tmp_path).state_problems(body + self.STATES_SECTION, self.STATES) == []

    def test_the_sections_of_the_template_in_order_have_no_problem(self, tmp_path: Path) -> None:
        assert self._check(tmp_path).section_problems(self.VALID, self.TEMPLATE) == []

    @pytest.mark.parametrize(
        ("body", "heading", "line"),
        [
            (PURPOSE + STATES_SECTION, "## Layout", 1),
            (PURPOSE + "## Layout\n\n" + STATES_SECTION, "## Layout", 5),
            (PURPOSE + LAYOUT + STATES_SECTION + "\n## Notes\n\nMore.\n", "## Notes", 16),
        ],
        ids=["missing", "blank", "extra"],
    )
    def test_a_missing_blank_or_extra_section_is_named(
        self, tmp_path: Path, body: str, heading: str, line: int
    ) -> None:
        findings = self._check(tmp_path).section_problems(body, self.TEMPLATE)
        assert [(one.line, one.statement, one.cause) for one in findings] == [(line, heading, DraftCause.SECTION)]

    def test_a_reordered_section_is_named_with_its_line(self, tmp_path: Path) -> None:
        body = self.PURPOSE + self.STATES_SECTION + "\n" + self.LAYOUT
        findings = self._check(tmp_path).section_problems(body, self.TEMPLATE)
        lines: List[str] = body.splitlines()
        assert findings
        for one in findings:
            assert one.cause == DraftCause.SECTION
            assert one.statement in ("## Layout", "## States")
            assert one.line == lines.index(one.statement) + 1

    def test_problems_are_those_of_all_checks_sorted_by_line_then_cause(self, tmp_path: Path) -> None:
        body = (
            "## Purpose\n\n"
            "Lists the orders.\n\n"
            "## States\n\n"
            "| State | What is shown |\n"
            "| --- | --- |\n"
            "| loading | A spinner. Source: `src/missing.py#L1` |\n"
        )
        findings = self._check(tmp_path).problems(body, self.TEMPLATE, self.STATES)
        assert [(one.line, one.cause) for one in findings] == [
            (1, DraftCause.SECTION),
            (3, DraftCause.NO_MARK),
            (3, DraftCause.NO_SOURCE),
            (9, DraftCause.MISSING_SOURCE),
            (9, DraftCause.NO_MARK),
            (9, DraftCause.UNKNOWN_STATE),
        ]

    def test_the_check_writes_no_file(self, tmp_path: Path) -> None:
        check = self._check(tmp_path)
        before = self._tree(tmp_path)
        check.problems(self.VALID, self.TEMPLATE, self.STATES)
        check.problems(self._body("Lists (Proposed). Source: `src/missing.py`"), self.TEMPLATE, self.STATES)
        assert self._tree(tmp_path) == before
