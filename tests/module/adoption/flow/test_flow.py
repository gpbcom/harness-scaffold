from __future__ import annotations

import asyncio
import io
from pathlib import Path
from typing import Dict, List, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.module.adoption.exception import SEAdoptionNothingFoundError
from hscaffold.module.adoption.flow.flow import AdoptFlow
from hscaffold.module.adoption.scan.step.step import ScanStep
from hscaffold.module.adoption.step.registry.registry import AdoptStepRegistry
from tests.module.adoption.flow.following_step import FollowingStep
from tests.module.adoption.flow.stopping_step import StoppingStep


class TestAdoptFlow:
    @pytest.fixture(autouse=True)
    def _reset_runs(self) -> None:
        FollowingStep.RUNS.clear()

    def _console(
        self, monkeypatch: pytest.MonkeyPatch, lines: List[str], interactive: bool = True
    ) -> Tuple[TerminalConsole, io.StringIO]:
        out = io.StringIO()
        keys = io.StringIO("".join(line + "\n" for line in lines))
        monkeypatch.setattr(out, "isatty", lambda: True)
        monkeypatch.setattr(keys, "isatty", lambda: interactive)
        environment: Dict[str, str] = {"TERM": "xterm-256color", "COLUMNS": "120"}
        probe = ModeProbe(environment=environment, stdout=out, stdin=keys)
        return TerminalConsole(probe), out

    def _project(self, root: Path) -> Path:
        (root / "src").mkdir()
        (root / "pyproject.toml").write_text('[project]\nname = "demo"\n', encoding="utf-8")
        (root / "src" / "app.py").write_text("VALUE = 1\n", encoding="utf-8")
        return root

    def _snapshot(self, root: Path) -> Dict[str, str]:
        return {
            str(path.relative_to(root)): path.read_text(encoding="utf-8") if path.is_file() else ""
            for path in sorted(root.rglob("*"))
        }

    def _run(
        self,
        root: Path,
        console: TerminalConsole,
        scan_only: bool = False,
        later: bool = False,
        stopping: bool = False,
    ) -> ExitCode:
        steps = AdoptStepRegistry([ScanStep])
        if later:
            steps.register(FollowingStep)
        if stopping:
            steps.register(StoppingStep)
        flow = AdoptFlow(folder=root, scan_only=scan_only, steps=steps, console=console)
        return asyncio.run(flow.adopt())

    def test_scan_only_ends_with_zero_asks_nothing_and_runs_no_later_step(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root = self._project(tmp_path)
        console, out = self._console(monkeypatch, [])
        assert self._run(root, console, scan_only=True, later=True) == ExitCode.SUCCESS
        assert AdoptFlow.QUESTION not in out.getvalue()
        assert FollowingStep.RUNS == []

    def test_with_no_later_step_the_flow_says_so_asks_nothing_and_ends_with_zero(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root = self._project(tmp_path)
        console, out = self._console(monkeypatch, [])
        assert self._run(root, console) == ExitCode.SUCCESS
        assert AdoptFlow.NO_STEP_LINE in out.getvalue()
        assert AdoptFlow.QUESTION not in out.getvalue()

    def test_a_step_registered_later_runs_after_the_scan(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        root = self._project(tmp_path)
        console, _ = self._console(monkeypatch, [""])
        assert self._run(root, console, later=True) == ExitCode.SUCCESS
        assert [str(root.resolve())] == FollowingStep.RUNS

    def test_an_interactive_terminal_is_asked_once(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        root = self._project(tmp_path)
        console, out = self._console(monkeypatch, [""])
        self._run(root, console, later=True)
        assert out.getvalue().count(AdoptFlow.QUESTION) == 1

    def test_answering_no_ends_with_zero_and_runs_nothing_more(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root = self._project(tmp_path)
        console, _ = self._console(monkeypatch, ["n"])
        assert self._run(root, console, later=True) == ExitCode.SUCCESS
        assert FollowingStep.RUNS == []

    def test_an_empty_line_goes_on(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        root = self._project(tmp_path)
        console, _ = self._console(monkeypatch, [""])
        self._run(root, console, later=True)
        assert len(FollowingStep.RUNS) == 1

    def test_a_terminal_that_is_not_interactive_goes_on_without_a_question(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root = self._project(tmp_path)
        console, out = self._console(monkeypatch, [], interactive=False)
        assert self._run(root, console, later=True) == ExitCode.SUCCESS
        assert AdoptFlow.QUESTION not in out.getvalue()
        assert len(FollowingStep.RUNS) == 1

    def test_a_step_with_an_exit_code_that_is_not_zero_stops_the_flow_with_it(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root = self._project(tmp_path)
        console, _ = self._console(monkeypatch, [""])
        assert self._run(root, console, later=True, stopping=True) == ExitCode.FAILURE

    @pytest.mark.parametrize("marker", ["harness.yaml", ".hscaffold/manifest.json"])
    def test_a_managed_project_is_not_scanned_and_points_to_upgrade_and_doctor(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, marker: str
    ) -> None:
        root = self._project(tmp_path)
        (root / marker).parent.mkdir(parents=True, exist_ok=True)
        (root / marker).write_text("{}\n", encoding="utf-8")
        console, out = self._console(monkeypatch, [""])
        assert self._run(root, console, later=True) == ExitCode.SUCCESS
        assert "hscaffold upgrade" in out.getvalue()
        assert "hscaffold doctor" in out.getvalue()
        assert FollowingStep.RUNS == []

    def test_an_empty_folder_raises_the_nothing_found_error(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        console, _ = self._console(monkeypatch, [])
        with pytest.raises(SEAdoptionNothingFoundError):
            self._run(tmp_path, console)

    @pytest.mark.parametrize(
        ("scan_only", "later", "answers"),
        [(True, False, []), (False, False, []), (False, True, [""]), (False, True, ["n"])],
    )
    def test_nothing_is_written_in_any_case(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, scan_only: bool, later: bool, answers: List[str]
    ) -> None:
        root = self._project(tmp_path)
        before = self._snapshot(root)
        console, _ = self._console(monkeypatch, answers)
        self._run(root, console, scan_only=scan_only, later=later)
        assert self._snapshot(root) == before
