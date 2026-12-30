from __future__ import annotations

import asyncio
import json
import logging
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pytest
from pydantic import JsonValue

from hscaffold.engine.orchestrator.fix.check.check import ClaimCheck
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.ticket.run.check.check import PackClaimCheck
from tests.module.ticket.run.helpers import a_config
from tests.module.ticket.run.load.stand_in_pack_set import StandInPackSet

RECORDER = """
import json
import os
import sys

log, code, count = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
with open(log, "a", encoding="utf-8") as stream:
    stream.write(json.dumps({"arguments": sys.argv[4:], "folder": os.getcwd()}) + "\\n")
for number in range(1, count + 1):
    print(f"output line {number}")
    print()
raise SystemExit(code)
"""


class TestPackClaimCheck:
    def _command(self, tmp_path: Path, code: int = 0, lines: int = 1) -> Tuple[str, ...]:
        script = tmp_path / "recorder.py"
        script.write_text(RECORDER, encoding="utf-8")
        return (sys.executable, str(script), str(tmp_path / "runs.jsonl"), str(code), str(lines), "--own-argument")

    def _runs(self, tmp_path: Path) -> List[Dict[str, JsonValue]]:
        log = tmp_path / "runs.jsonl"
        if not log.exists():
            return []
        return [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]

    def _project(self, tmp_path: Path, *files: str) -> Path:
        root = tmp_path / "project"
        root.mkdir()
        for file in files:
            path = root / file
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("def test_it() -> None:\n    pass\n", encoding="utf-8")
        return root

    def _check(self, command: Tuple[str, ...], languages: Optional[List[str]] = None) -> PackClaimCheck:
        config = a_config(languages if languages is not None else ["python"])
        return PackClaimCheck(config, StandInPackSet(command))

    def _warnings(self, caplog: pytest.LogCaptureFixture) -> List[logging.LogRecord]:
        return [
            record
            for record in caplog.records
            if record.levelno == logging.WARNING and record.name == PackClaimCheck.__module__
        ]

    def test_it_is_a_claim_check(self) -> None:
        assert isinstance(PackClaimCheck(a_config(["python"])), ClaimCheck)

    def test_with_no_pack_set_given_it_reads_the_packs_of_the_project(self) -> None:
        assert type(PackClaimCheck(a_config(["python"])).packs) is PackSet

    def test_a_target_whose_test_command_exits_zero_passes(self, tmp_path: Path) -> None:
        root = self._project(tmp_path, "tests/test_a.py")
        check = self._check(self._command(tmp_path))
        result = asyncio.run(check.result(root, "tests/test_a.py"))
        assert result.passed is True
        assert result.output == "output line 1"

    @pytest.mark.parametrize("code", [1, 2, 5])
    def test_a_non_zero_exit_does_not_pass_and_gives_the_output(self, tmp_path: Path, code: int) -> None:
        root = self._project(tmp_path, "tests/test_a.py")
        check = self._check(self._command(tmp_path, code=code, lines=3))
        result = asyncio.run(check.result(root, "tests/test_a.py"))
        assert result.passed is False
        assert result.output == "output line 1\noutput line 2\noutput line 3"

    def test_the_output_is_its_last_forty_lines_that_are_not_empty(self, tmp_path: Path) -> None:
        root = self._project(tmp_path, "tests/test_a.py")
        check = self._check(self._command(tmp_path, code=1, lines=50))
        result = asyncio.run(check.result(root, "tests/test_a.py"))
        assert result.output == "\n".join(f"output line {number}" for number in range(11, 51))

    def test_the_output_is_never_logged(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        root = self._project(tmp_path, "tests/test_a.py")
        check = self._check(self._command(tmp_path, code=1, lines=3))
        with caplog.at_level(logging.DEBUG):
            asyncio.run(check.result(root, "tests/test_a.py"))
        assert all("output line" not in record.getMessage() for record in caplog.records)

    def test_the_command_runs_once_with_the_one_target_after_its_own_arguments(self, tmp_path: Path) -> None:
        root = self._project(tmp_path, "tests/test_a.py", "tests/test_b.py")
        check = self._check(self._command(tmp_path))
        asyncio.run(check.result(root, "tests/test_a.py"))
        runs = self._runs(tmp_path)
        assert [run["arguments"] for run in runs] == [["--own-argument", "tests/test_a.py"]]
        assert Path(str(runs[0]["folder"])).resolve() == root.resolve()

    @pytest.mark.parametrize(
        ("target", "folder", "given"),
        [
            ("python/tests/test_a.py", "python", "tests/test_a.py"),
            ("typescript/tests/test_a.py", "typescript", "tests/test_a.py"),
            ("python/tests/test_a.py::TestA::test_it", "python", "tests/test_a.py::TestA::test_it"),
        ],
    )
    def test_the_target_is_given_relative_to_the_folder_of_its_pack(
        self, tmp_path: Path, target: str, folder: str, given: str
    ) -> None:
        root = self._project(tmp_path, target.split("::")[0])
        check = self._check(self._command(tmp_path), ["python", "typescript"])
        result = asyncio.run(check.result(root, target))
        runs = self._runs(tmp_path)
        assert result.passed is True
        assert [run["arguments"] for run in runs] == [["--own-argument", given]]
        assert Path(str(runs[0]["folder"])).resolve() == (root / folder).resolve()

    def test_a_node_id_is_matched_on_its_path(self, tmp_path: Path) -> None:
        root = self._project(tmp_path, "tests/test_a.py")
        check = self._check(self._command(tmp_path))
        result = asyncio.run(check.result(root, "tests/test_a.py::test_it"))
        assert result.passed is True
        assert [run["arguments"] for run in self._runs(tmp_path)] == [["--own-argument", "tests/test_a.py::test_it"]]

    @pytest.mark.parametrize(
        ("languages", "target"),
        [
            ([], "tests/test_a.py"),
            (["python"], "tests/test_a.rs"),
            (["python"], "tests/test_a.rs::test_it.py"),
            (["python", "typescript"], "tests/test_a.py"),
        ],
    )
    def test_a_target_no_pack_holds_cannot_be_checked(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, languages: List[str], target: str
    ) -> None:
        root = self._project(tmp_path, target.split("::")[0])
        check = self._check(self._command(tmp_path), languages)
        result = asyncio.run(check.result(root, target))
        assert result.passed is None
        assert self._runs(tmp_path) == []
        assert self._warnings(caplog)

    def test_a_pack_with_no_test_command_cannot_check(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        root = self._project(tmp_path, "tests/test_a.go")
        check = PackClaimCheck(a_config(["generic"]))
        result = asyncio.run(check.result(root, "tests/test_a.go"))
        assert result.passed is None
        assert self._warnings(caplog)

    def test_a_command_that_cannot_start_cannot_check(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        root = self._project(tmp_path, "tests/test_a.py")
        check = self._check((str(tmp_path / "no-such-program"),))
        result = asyncio.run(check.result(root, "tests/test_a.py"))
        assert result.passed is None
        assert self._warnings(caplog)
