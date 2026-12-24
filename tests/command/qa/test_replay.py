from __future__ import annotations

import json
import re
from pathlib import Path
from typing import ClassVar, Dict, Tuple

import pytest

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.error.report import ErrorReport
from hscaffold.model.module.qa.enums import ContractName
from hscaffold.module.qa.contract.contract import FleetContract


class TestQaReplayCommand:
    ENVIRONMENT: ClassVar[Dict[str, str]] = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}
    BUILD: ClassVar[str] = "build-1.4.0-rc2"

    def _project(self, tmp_path: Path, name: str = "project") -> Path:
        project = tmp_path / name
        report = FleetContract(ContractName.BUG_REPORT).example().model_dump(mode="json", exclude_unset=True)
        scenario = FleetContract(ContractName.SCENARIO).example().model_dump(mode="json", exclude_unset=True)
        report["script"] = "qa/scripts/1.4/test_sc_0042.py"
        ledger = project / "qa" / "ledger" / f"{report['fingerprint']}.json"
        scenarios = project / "qa" / "scenarios" / str(scenario["release"]) / f"{scenario['id']}.yaml"
        script = project / str(report["script"])
        for path in (ledger, scenarios, script):
            path.parent.mkdir(parents=True, exist_ok=True)
        ledger.write_text(json.dumps(report), encoding="utf-8")
        scenarios.write_text(json.dumps(scenario), encoding="utf-8")
        script.write_text(self._script(project / "fixed.flag", str(scenario["id"])), encoding="utf-8")
        return project

    def _script(self, flag: Path, scenario: str) -> str:
        lines = [
            "import json",
            "import os",
            "from pathlib import Path",
            "",
            f"passed = Path({str(flag)!r}).exists()",
            'evidence = Path(os.environ["HSCAFFOLD_QA_EVIDENCE"]) / "response.txt"',
            'evidence.write_text("the answer of the product\\n", encoding="utf-8")',
            f'attempt = {{"scenario": {scenario!r}, "passed": passed, "evidence": ["response.txt"]}}',
            'attempt["outcome"] = "line-refused" if passed else "line-added"',
            "if not passed:",
            '    attempt["failed-then"] = 0',
            "print(json.dumps(attempt))",
        ]
        return "\n".join(lines) + "\n"

    def _fingerprint(self) -> str:
        return str(
            FleetContract(ContractName.BUG_REPORT).example().model_dump(mode="json", exclude_unset=True)["fingerprint"]
        )

    def _ledger(self, project: Path) -> Dict[str, bytes]:
        return {path.name: path.read_bytes() for path in sorted((project / "qa" / "ledger").iterdir())}

    def _run(
        self,
        project: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
        *arguments: str,
    ) -> Tuple[int, str]:
        monkeypatch.chdir(project)
        for key, value in self.ENVIRONMENT.items():
            monkeypatch.setenv(key, value)
        app = HscaffoldCommand().application()

        def application(prog_name: str) -> None:
            app(["qa", "replay", *arguments], prog_name=prog_name)

        capsys.readouterr()
        try:
            code = int(ErrorReport().guard(application, "hscaffold"))
        except SystemExit as error:
            code = int(error.code) if isinstance(error.code, int) else int(ExitCode.SUCCESS)
        captured = capsys.readouterr()
        return code, captured.out + captured.err

    def _without_run_number(self, output: str) -> str:
        return re.sub(rf"(replay-{self._fingerprint()})-\d+", r"\1-N", output)

    def test_a_reproduced_bug_exits_one_and_prints_the_failure_its_quotation_evidence_and_build(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path)
        code, output = self._run(project, monkeypatch, capsys, self._fingerprint(), "--build", self.BUILD, "--local")
        assert code == int(ExitCode.FAILURE)
        assert "outside the isolated runner" in output
        assert f"Reproduced {self._fingerprint()} on build {self.BUILD}." in output
        assert "Failed: The new line is refused (UC-A1-04)" in output
        assert 'Specification (UC-A1-04): "A closed order refuses new lines"' in output
        assert f"Evidence: qa/runs/replay-{self._fingerprint()}-1/response.txt" in output

    def test_two_replays_of_the_same_build_print_the_same_output(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path)
        arguments = (self._fingerprint(), "--build", self.BUILD, "--local")
        first_code, first = self._run(project, monkeypatch, capsys, *arguments)
        second_code, second = self._run(project, monkeypatch, capsys, *arguments)
        assert first_code == second_code == int(ExitCode.FAILURE)
        assert f"Reproduced {self._fingerprint()} on build {self.BUILD}." in first
        assert self._without_run_number(first) == self._without_run_number(second)

    def test_two_projects_print_the_same_output_with_forward_slashes(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        arguments = (self._fingerprint(), "--build", self.BUILD, "--local")
        _, first = self._run(self._project(tmp_path, "first"), monkeypatch, capsys, *arguments)
        _, second = self._run(self._project(tmp_path, "second"), monkeypatch, capsys, *arguments)
        assert "Evidence: qa/runs/" in first
        assert "\\" not in first
        assert first == second

    def test_a_fixed_build_exits_zero_and_records_a_passing_replay(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path)
        (project / "fixed.flag").write_text("", encoding="utf-8")
        code, output = self._run(project, monkeypatch, capsys, self._fingerprint(), "--build", self.BUILD, "--local")
        assert code == int(ExitCode.SUCCESS)
        assert f"Not reproduced on this build: {self.BUILD}." in output
        record = json.loads(self._ledger(project)[f"{self._fingerprint()}.json"])
        assert [(entry["build"], entry["outcome"]) for entry in record["replays"]] == [(self.BUILD, "not-reproduced")]

    def test_an_unknown_fingerprint_exits_one_and_leaves_the_ledger_unchanged(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path)
        before = self._ledger(project)
        code, output = self._run(project, monkeypatch, capsys, "bug-0000000000000000", "--local")
        assert code == int(ExitCode.FAILURE)
        assert "bug-0000000000000000" in output
        assert self._ledger(project) == before

    @pytest.mark.parametrize("arguments", [(), ("bug-5c0d2f19a7e3b641", "--item", "42")])
    def test_neither_or_both_of_a_fingerprint_and_an_item_exit_two(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
        arguments: Tuple[str, ...],
    ) -> None:
        project = self._project(tmp_path)
        before = self._ledger(project)
        code, output = self._run(project, monkeypatch, capsys, *arguments)
        assert code == int(ExitCode.USAGE)
        assert "No such command" not in output
        assert self._ledger(project) == before

    def test_without_local_the_replay_is_refused_and_the_script_is_not_played(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path)
        before = self._ledger(project)
        code, output = self._run(project, monkeypatch, capsys, self._fingerprint(), "--build", self.BUILD)
        assert code == int(ExitCode.USAGE)
        assert "--local" in output
        assert not (project / "qa" / "runs").exists()
        assert self._ledger(project) == before

    def test_help_lists_the_item_target_and_build_options(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code, output = self._run(self._project(tmp_path), monkeypatch, capsys, "--help")
        assert code == int(ExitCode.SUCCESS)
        for option in ("--item", "--target", "--build", "--local"):
            assert option in output
