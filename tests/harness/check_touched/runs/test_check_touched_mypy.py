"""Type errors only in the ticket's other tasks' tests are theirs, not the worker's (TKT-13, TKT-19, L-148).

On T6.08 (run ``wf_e7c61c85-c18``) implementer K12 was refused twice by the engine's ``mypy``, its own files passing,
for errors only in ``tests/module/lifecycle/doctor/team/test_people.py``: a test written first by another task, which
K12 may not touch. The pytest rule already left such failures to their owners; the mypy rule had no such judgement.
"""

from __future__ import annotations

# Standard library imports
import copy
import json
import sys
from pathlib import Path
from typing import Dict, List, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from tests.harness.check_touched.helpers import (
    catalogue_text,
    make_repo,
    real_catalogue,
    run_hook,
    start_ticket_worker,
    write,
)

MYPY_RULE_NAME = "mypy engine"
OTHER_TEST = "tests/module/lifecycle/doctor/team/test_people.py"
OWN_FILE = "src/hscaffold/module/lifecycle/doctor/team/people.py"
OTHER_ERRORS = [
    f'{OTHER_TEST}:45: error: "type[CheckSection]" has no attribute "TEAM"  [attr-defined]',
    f'{OTHER_TEST}:58: error: Argument 1 to "build" of "PeopleHost" has incompatible type  [arg-type]',
    f'{OTHER_TEST}:58: note: "dict" is invariant -- see https://mypy.readthedocs.io/en/stable/common_issues.html',
    "Found 2 errors in 1 file (checked 12 source files)",
]
OWN_ERROR = f'{OWN_FILE}:7: error: Incompatible return value type (got "int", expected "str")  [return-value]'
NOTE_ONLY = [f"{OWN_FILE}:7: note: By default the bodies of untyped functions are not checked"]


def mypy_rule(printed: List[str]) -> Dict[str, JsonValue]:
    """Return the engine's mypy rule of this repository's catalogue, its command printing ``printed`` and failing."""
    rules = json.loads(real_catalogue())["rules"]
    rule: Dict[str, JsonValue] = copy.deepcopy(next(r for r in rules if r["name"] == MYPY_RULE_NAME))
    code = f"import sys\nprint({chr(10).join(printed)!r})\nsys.exit(1)"
    rule["run"] = [sys.executable, "-c", code]
    return rule


class TestCheckTouchedMypy:
    def hook(self, tmp_path: Path, printed: List[str]) -> Tuple[int, str]:
        main = make_repo(tmp_path, catalogue_text([mypy_rule(printed)]))
        worker = start_ticket_worker(main, tmp_path, {OTHER_TEST: "def test_people() -> None:\n    pass\n"})
        write(worker, {OWN_FILE: "def people() -> str:\n    return 'people'\n"})
        result = run_hook(worker)
        return result.returncode, result.stderr

    def test_mypy_errors_only_in_another_task_s_tests_do_not_send_the_worker_back(self, tmp_path: Path) -> None:
        code, stderr = self.hook(tmp_path, OTHER_ERRORS)
        assert code == 0, stderr
        assert "only files of the ticket's other tasks fail mypy" in stderr
        assert OTHER_TEST in stderr

    @pytest.mark.parametrize(
        "printed", [[*OTHER_ERRORS, OWN_ERROR], [OWN_ERROR], NOTE_ONLY], ids=["mixed", "own", "no-error-line"]
    )
    def test_a_mypy_failure_not_only_in_other_tasks_tests_still_sends_the_worker_back(
        self, tmp_path: Path, printed: List[str]
    ) -> None:
        code, stderr = self.hook(tmp_path, printed)
        assert code == 2, stderr
