"""A test that lists several offenders sends a failure to each of them, in one round (L-45, TKT-6).

In T1.40 a convention test asserted that its list of offenders was empty. pytest ran with ``-q`` and cut the middle out
of the list, and ``FailingFiles`` read a line naming several changed files as a list, not a failure: the fixers met one
offender per round, and five were never fixed.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import List

from bootstrap_harness.checks.failures.failing_files import FailingFiles
from bootstrap_harness.checks.kinds.python_packages import PythonPackages

OFFENDERS = [
    "backend/devops/tests/storage/configuration/test_configuration_repository.py",
    "backend/devops/tests/storage/request/request_repository/test_writes.py",
    "backend/devops/tests/storage/request/request_repository/test_reads.py",
    "backend/devops/tests/service/user_feature/test_user_feature_service.py",
    "backend/devops/tests/service/user_ticket/user_ticket_service/test_lists.py",
]
LINES = [49, 93, 71, 55, 55]
CONVENTION_TEST = """
def offenders():
    return [
        {listed}
    ]


class TestStructure:
    def test_async_methods_come_after_the_sync_methods_of_their_section(self):
        assert not offenders()
"""


def offence(path: str, line: int) -> str:
    return f"{path}:{line} TestX.test_sync after async test_async"


def run_like_the_checks(tmp_path: Path) -> str:
    listed = ",\n        ".join(repr(offence(path, line)) for path, line in zip(OFFENDERS, LINES, strict=True))
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_structure.py").write_text(CONVENTION_TEST.format(listed=listed), encoding="utf-8")
    command = PythonPackages().pytest_command("tests", tmp_path)
    assert command[:3] == ["uv", "run", "pytest"]
    ran = subprocess.run(
        [sys.executable, "-m", "pytest", *command[3:], "-p", "no:cacheprovider"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert ran.returncode == 1, ran.stdout + ran.stderr
    return ran.stdout + ran.stderr


def failing(out: str, changed: List[str]) -> List[str]:
    return [name for name, _ in FailingFiles().failing_files(out, changed)]


class TestChecksOffenderLists:
    def test_the_checks_pytest_prints_every_offender_of_a_list_in_full(self, tmp_path: Path) -> None:
        out = run_like_the_checks(tmp_path)
        for path, line in zip(OFFENDERS, LINES, strict=True):
            assert offence(path, line) in out

    def test_every_offender_of_a_failed_convention_test_gets_its_own_failure(self, tmp_path: Path) -> None:
        out = run_like_the_checks(tmp_path)
        changed = ["backend/devops/src/erp_devops/api/app_factory.py", *OFFENDERS]
        assert failing(out, changed) == OFFENDERS

    def test_each_offender_s_failure_starts_with_its_own_offence(self) -> None:
        listed = ", ".join(repr(offence(path, line)) for path, line in zip(OFFENDERS, LINES, strict=True))
        out = f"E       AssertionError: assert not [{listed}]\n"
        found = dict(FailingFiles().failing_files(out, OFFENDERS))
        for path, line in zip(OFFENDERS, LINES, strict=True):
            assert found[path] == offence(path, line)

    def test_a_list_that_is_not_a_failure_still_names_no_file(self) -> None:
        out = f"$ uv run ruff check {' '.join(OFFENDERS)}\nAll checks passed!\n"
        assert failing(out, OFFENDERS) == []
