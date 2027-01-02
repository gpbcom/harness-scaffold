from __future__ import annotations

# Standard library imports
import os
import shlex
import subprocess
import sys
from pathlib import Path
from subprocess import CompletedProcess
from textwrap import dedent
from typing import ClassVar, Dict, List, Tuple

# Third-party imports
import pytest

# First-party imports
import hscaffold


class TestShardCheck:
    HOSTS: ClassVar[Tuple[str, ...]] = ("github", "gitlab", "bitbucket")
    REPORT: ClassVar[str] = "test-shard-python"

    def _program(self, host: str) -> str:
        templates = Path(hscaffold.__file__).parent / "conf" / "templates" / "adapter" / "git"
        lines = (templates / host / "pipeline" / "shard" / "check.yml").read_text(encoding="utf-8").splitlines()
        start = next(number for number, line in enumerate(lines) if line.endswith("python3 - <<'EOF'")) + 1
        end = next(number for number in range(start, len(lines)) if lines[number].strip() == "EOF")
        return dedent("\n".join(lines[start:end])) + "\n"

    def _command(self, arguments: List[str]) -> str:
        return subprocess.list2cmdline(arguments) if os.name == "nt" else shlex.join(arguments)

    def _check(self, host: str, folder: Path, reports: Dict[int, List[str]], count: int) -> CompletedProcess[str]:
        for index, ids in reports.items():
            text = "".join(f"{test_id}\n" for test_id in ids)
            (folder / f"{self.REPORT}-{index}.txt").write_text(text, encoding="utf-8")
        suite = "print('a.py::t1'); print('a.py::t2'); print('b.py::t3')"
        environment = {
            **os.environ,
            "HSCAFFOLD_SHARD_COLLECT": self._command([sys.executable, "-c", suite]),
            "HSCAFFOLD_SHARD_COUNT": str(count),
            "HSCAFFOLD_SHARD_FOLDER": ".",
            "HSCAFFOLD_SHARD_REPORT": self.REPORT,
        }
        return subprocess.run(
            [sys.executable, "-"],
            input=self._program(host),
            cwd=folder,
            env=environment,
            capture_output=True,
            encoding="utf-8",
            check=False,
        )

    def test_the_check_program_is_the_same_on_every_host(self) -> None:
        assert len({self._program(host) for host in self.HOSTS}) == 1

    @pytest.mark.parametrize("host", HOSTS)
    def test_reports_that_cover_the_suite_once_pass(self, host: str, tmp_path: Path) -> None:
        done = self._check(host, tmp_path, {1: ["a.py::t1", "b.py::t3"], 2: ["a.py::t2"]}, 2)

        assert done.returncode == 0, done.stderr
        assert done.stdout.splitlines() == ["Every one of the 3 tests ran in exactly one shard."]

    @pytest.mark.parametrize("host", HOSTS)
    @pytest.mark.parametrize(
        ("reports", "problem"),
        [
            ({1: ["a.py::t1"], 2: ["a.py::t2"]}, "Missed: b.py::t3"),
            ({1: ["a.py::t1", "b.py::t3"], 2: ["a.py::t1", "a.py::t2"]}, "Twice: a.py::t1"),
            ({1: ["a.py::t1", "b.py::t3"], 2: ["a.py::t2", "c.py::t9"]}, "Unknown: c.py::t9"),
        ],
        ids=["missed", "twice", "unknown"],
    )
    def test_a_suite_not_run_exactly_once_fails_and_names_the_test(
        self, host: str, reports: Dict[int, List[str]], problem: str, tmp_path: Path
    ) -> None:
        done = self._check(host, tmp_path, reports, 2)

        assert done.returncode == 1, done.stderr
        assert done.stdout.splitlines() == [problem]

    @pytest.mark.parametrize("host", HOSTS)
    def test_a_missing_report_fails_and_names_the_file(self, host: str, tmp_path: Path) -> None:
        done = self._check(host, tmp_path, {1: ["a.py::t1", "b.py::t3"], 2: ["a.py::t2"]}, 3)

        assert done.returncode == 1, done.stderr
        assert done.stdout.splitlines() == ["No report: test-shard-python-3.txt"]

    @pytest.mark.parametrize("host", HOSTS)
    def test_the_problems_are_printed_sorted(self, host: str, tmp_path: Path) -> None:
        done = self._check(host, tmp_path, {1: ["c.py::t9", "a.py::t1"], 2: ["a.py::t1"]}, 3)

        assert done.returncode == 1, done.stderr
        assert done.stdout.splitlines() == [
            "Missed: a.py::t2",
            "Missed: b.py::t3",
            "No report: test-shard-python-3.txt",
            "Twice: a.py::t1",
            "Unknown: c.py::t9",
        ]
