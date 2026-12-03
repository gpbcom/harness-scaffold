"""Tests written first load before their hand-off, and only the worker's own failures send it back (TKT-4, TKT-19).

In P0, 25 rounds sent 49 blocking files back to their owner and the test-writer had 65 fix steps: tests that did not
load were found only by the implementer that ran them.
"""

from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from tests.harness.check_touched.helpers import (
    add_worktree,
    catalogue_text,
    make_repo,
    run_hook,
    start_ticket_worker,
    write,
)

COLLECT_RULE: Dict[str, JsonValue] = {
    "name": "pytest collect {1}",
    "match": "(?!)",
    "select": "test-roots",
    "run": [sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", "{files}"],
    "only_when_only_tests": True,
    "classify": "pytest-collect",
}
TEST_FILE = "tests/quotes/test_quote_service.py"
TS_MISSING = "tests/a.spec.ts(1,20): error TS2307: Cannot find module '../src/QuoteList.vue' or its declarations."
TS_WRONG = "tests/a.spec.ts(4,7): error TS2322: Type 'string' is not assignable to type 'number'."


def printing(name: str, text: str, kind: str, match: str) -> Dict[str, JsonValue]:
    """Return a rule that prints ``text`` and fails, its failures judged by the classifier ``kind``."""
    code = f"import sys\nprint({text!r})\nsys.exit(1)"
    return {"name": name, "match": match, "run": [sys.executable, "-c", code], "classify": kind}


class TestCheckTouchedTestsFirst:
    def collect(self, tmp_path: Path, source: str) -> int:
        main = make_repo(tmp_path, catalogue_text([COLLECT_RULE]))
        worker = add_worktree(main, tmp_path)
        write(worker, {TEST_FILE: source})
        return run_hook(worker).returncode

    def test_a_test_importing_code_not_written_yet_is_expected(self, tmp_path: Path) -> None:
        source = "from erp_quotes.service import QuoteService\n\n\ndef test_x() -> None:\n    assert QuoteService\n"
        assert self.collect(tmp_path, source) == 0

    @pytest.mark.parametrize(
        "source",
        [
            "from tests.quotes.helpers import a_quote\n\n\ndef test_x() -> None:\n    assert a_quote\n",
            "def test_x(:\n    pass\n",
            "raise ValueError('a test module that fails on import')\n",
        ],
    )
    def test_a_test_that_does_not_load_for_its_own_fault_sends_the_test_writer_back(
        self, tmp_path: Path, source: str
    ) -> None:
        assert self.collect(tmp_path, source) == 2

    def test_tests_that_load_pass(self, tmp_path: Path) -> None:
        assert self.collect(tmp_path, "def test_x() -> None:\n    assert True\n") == 0

    def test_a_failure_only_in_another_task_s_tests_does_not_send_the_worker_back(self, tmp_path: Path) -> None:
        rule = printing("suite", "FAILED tests/other/test_other.py::TestOther::test_y - assert", "pytest", r"\.txt$")
        main = make_repo(tmp_path, catalogue_text([rule]))
        worker = start_ticket_worker(main, tmp_path, {"tests/other/test_other.py": "def test_y():\n    assert 0\n"})
        write(worker, {"mine.txt": "mine\n"})
        result = run_hook(worker)
        assert result.returncode == 0, result.stderr
        assert "other tasks" in result.stderr

    def test_a_failure_in_a_committed_test_sends_the_worker_back(self, tmp_path: Path) -> None:
        rule = printing("suite", "FAILED tests/ci/test_layout.py::TestLayout::test_z - assert", "pytest", r"\.txt$")
        main = make_repo(tmp_path, catalogue_text([rule]), {"tests/ci/test_layout.py": "def test_z():\n    pass\n"})
        worker = start_ticket_worker(main, tmp_path, {"tests/other/test_other.py": "def test_y():\n    assert 0\n"})
        write(worker, {"mine.txt": "mine\n"})
        assert run_hook(worker).returncode == 2

    @pytest.mark.parametrize(
        ("changed", "printed", "code"),
        [
            ("frontend/app/tests/a.spec.ts", TS_MISSING, 0),
            ("frontend/app/tests/a.spec.ts", TS_WRONG, 2),
            ("frontend/app/src/a.ts", TS_MISSING, 2),
        ],
    )
    def test_a_type_check_of_tests_written_first_expects_only_missing_modules(
        self, tmp_path: Path, changed: str, printed: str, code: int
    ) -> None:
        main = make_repo(tmp_path, catalogue_text([printing("typecheck", printed, "typescript", "^frontend/")]))
        worker = add_worktree(main, tmp_path)
        write(worker, {changed: "export {}\n"})
        assert run_hook(worker).returncode == code
