from __future__ import annotations

# Standard library imports
import ast
import hashlib
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet

# Third-party imports
import pytest

# First-party imports
from tests.e2e.parity.check.check import ParityCheck
from tests.e2e.parity.checklist.checklist import ParityChecklist


class TestParityRepository:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[4]
    PAGE: ClassVar[Path] = ROOT / ParityCheck.PAGE
    SKIPPED: ClassVar[FrozenSet[str]] = frozenset({"__pycache__", ".mypy_cache", "worktrees"})

    def _snapshot(self) -> Dict[str, str]:
        return {
            path.relative_to(self.ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for folder in (".claude", ".github/scripts")
            for path in sorted((self.ROOT / folder).rglob("*"))
            if path.is_file() and not self.SKIPPED & set(path.relative_to(self.ROOT).parts)
        }

    def _is_marked_strict_xfail(self, test_file: str, test: str) -> bool:
        path = self.ROOT / test_file
        if not path.is_file():
            return False
        class_name, _, function_name = test.partition(".")
        for node in ast.parse(path.read_text(encoding="utf-8")).body:
            if not isinstance(node, ast.ClassDef) or node.name != class_name:
                continue
            for member in node.body:
                if isinstance(member, (ast.FunctionDef, ast.AsyncFunctionDef)) and member.name == function_name:
                    return any(
                        isinstance(mark, ast.Call)
                        and ast.unparse(mark.func) == "pytest.mark.xfail"
                        and any(
                            word.arg == "strict" and isinstance(word.value, ast.Constant) and word.value.value is True
                            for word in mark.keywords
                        )
                        for mark in [*node.decorator_list, *member.decorator_list]
                    )
        return False

    def test_the_parity_page_exists_and_every_row_is_read(self) -> None:
        assert self.PAGE.is_file(), f"{ParityCheck.PAGE} does not exist."
        written = [
            line
            for line in self.PAGE.read_text(encoding="utf-8").splitlines()
            if line.lstrip().startswith("|")
            and line.strip().strip("|").split("|")[0].strip().strip("`") in ParityChecklist.SOURCES
        ]

        rows = ParityChecklist(self.PAGE).rows()

        assert rows
        assert len(rows) == len(written)

    @pytest.mark.parametrize("finding", ["missing", "stale", "untested", "undecided"])
    def test_the_checklist_of_the_repository_has_no_finding(self, finding: str) -> None:
        check = ParityCheck(self.ROOT)

        found = getattr(check, finding)()

        assert found == [], "\n".join(check.verdict().lines())

    def test_every_failing_row_names_a_test_marked_as_a_strict_expected_failure(self) -> None:
        unmarked = [
            f"Line {row.line}: {row.source} {row.item} is failing and its test is no strict expected failure."
            for row in ParityChecklist(self.PAGE).rows()
            if row.state == "failing" and not self._is_marked_strict_xfail(row.test_file, row.test)
        ]

        assert unmarked == [], "\n".join(unmarked)

    def test_every_carried_row_names_a_test_that_is_not_marked_as_an_expected_failure(self) -> None:
        marked = [
            f"Line {row.line}: {row.source} {row.item} is carried and its test is a strict expected failure."
            for row in ParityChecklist(self.PAGE).rows()
            if row.state == "carried" and self._is_marked_strict_xfail(row.test_file, row.test)
        ]

        assert marked == [], "\n".join(marked)

    def test_the_check_of_the_repository_changes_no_byte_of_the_bootstrap(self) -> None:
        before = self._snapshot()

        ParityCheck(self.ROOT).verdict()

        assert self._snapshot() == before
