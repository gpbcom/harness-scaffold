from __future__ import annotations

import asyncio
import io
from pathlib import Path
from typing import Callable, Dict, List, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.review.decision.decision import ReviewDecision
from hscaffold.model.module.adoption.review.decision.enums import DecisionStatus
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.flow.flow import AdoptFlow
from hscaffold.module.adoption.merge.step.step import MergeStep
from hscaffold.module.adoption.review.exception import SEReviewFileError
from hscaffold.module.adoption.review.file.file import ReviewFile
from hscaffold.module.adoption.review.step.step import ReviewStep
from hscaffold.module.adoption.review.view.view import ReviewView
from hscaffold.module.adoption.scan.step.step import ScanStep
from hscaffold.module.adoption.step.registry.registry import AdoptStepRegistry
from hscaffold.module.lifecycle.company.choice.choice import CompanyChoice
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.company.helpers import publish, signing_world


class TestReviewStep:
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

    def _rule(self, number: int) -> ExtractedRule:
        return ExtractedRule(
            id=f"AR-{number:02d}",
            statement=f"Rule number {number} holds.",
            origin=ExtractedRuleOrigin.LINTER,
            sources=[RuleSource(kind=RuleSourceKind.LINTER_CONFIG, path="pyproject.toml", read_by="python")],
        )

    def _decide(self, root: Path, statuses: Dict[int, DecisionStatus]) -> None:
        decisions = [
            ReviewDecision(id=f"AR-{number:02d}", statement=f"Rule number {number} holds.", status=status)
            for number, status in statuses.items()
        ]
        ReviewFile(root).write(decisions)

    def _step(self, root: Path, console: TerminalConsole, rules: List[ExtractedRule]) -> ReviewStep:
        return ReviewStep(AdoptState(root=root, rules=rules), console, Registry())

    def _project(self, root: Path) -> Path:
        (root / "src").mkdir()
        (root / "pyproject.toml").write_text('[project]\nname = "demo"\n', encoding="utf-8")
        (root / "src" / "app.py").write_text("VALUE = 1\n", encoding="utf-8")
        return root

    def _flow(self, root: Path, console: TerminalConsole) -> ExitCode:
        steps = AdoptStepRegistry([ScanStep, MergeStep, ReviewStep])
        return asyncio.run(AdoptFlow(folder=root, steps=steps, console=console).adopt())

    @pytest.fixture
    def local_source(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]:
        return signing_world(tmp_path, monkeypatch)

    def _company(self, local_source: Callable[[str], LocalSource]) -> LocalSource:
        return publish(local_source("company"), "1.0.0", engine=">=0.1")

    def test_the_step_performs_the_review_stage(self) -> None:
        assert ReviewStep.STAGE == AdoptStage.REVIEW

    def test_only_the_accepted_rules_stay_in_the_state_and_a_rejected_rule_is_gone(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._decide(tmp_path, {1: DecisionStatus.CONFIRMED, 2: DecisionStatus.REJECTED})
        console, _ = self._console(monkeypatch, ["y", "n"])
        step = self._step(tmp_path, console, [self._rule(1), self._rule(2)])
        asyncio.run(step.execute())
        assert [rule.id for rule in step.state.rules] == ["AR-01"]
        assert step.state.rules[0].status == ExtractedRuleStatus.CONFIRMED
        assert step.exit_code == ExitCode.SUCCESS

    def test_a_refused_summary_cancels_with_130_and_keeps_the_review_file(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._decide(tmp_path, {1: DecisionStatus.CONFIRMED})
        before = ReviewFile(tmp_path).path.read_bytes()
        console, _ = self._console(monkeypatch, ["n"])
        step = self._step(tmp_path, console, [self._rule(1)])
        asyncio.run(step.execute())
        assert step.exit_code == ExitCode.CANCELLED
        assert int(step.exit_code) == 130
        assert step.state.rules == []
        assert ReviewFile(tmp_path).path.read_bytes() == before

    def test_a_run_that_is_not_interactive_succeeds_and_keeps_only_the_decided_rules(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._decide(tmp_path, {1: DecisionStatus.CONFIRMED})
        console, out = self._console(monkeypatch, [], interactive=False)
        step = self._step(tmp_path, console, [self._rule(1), self._rule(2)])
        asyncio.run(step.execute())
        assert step.exit_code == ExitCode.SUCCESS
        assert [rule.id for rule in step.state.rules] == ["AR-01"]
        assert "1 waiting for review" in out.getvalue()

    def test_an_invalid_review_file_raises_the_review_file_error(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        path = ReviewFile(tmp_path).path
        path.parent.mkdir(parents=True)
        path.write_text("decisions: [\n", encoding="utf-8")
        console, _ = self._console(monkeypatch, [])
        step = self._step(tmp_path, console, [self._rule(1)])
        with pytest.raises(SEReviewFileError):
            asyncio.run(step.execute())

    def test_the_flow_asks_after_the_scan_then_reviews_no_rule_and_writes_no_file(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root = self._project(tmp_path)
        console, out = self._console(monkeypatch, ["", "n"])
        assert self._flow(root, console) == ExitCode.SUCCESS
        text = out.getvalue()
        assert text.count(AdoptFlow.QUESTION) == 1
        assert ReviewView.EMPTY_LINE in text
        assert AdoptFlow.NO_STEP_LINE not in text
        assert not ReviewFile(root).path.exists()

    def test_the_flow_ends_with_zero_when_the_person_stops_after_the_scan(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root = self._project(tmp_path)
        console, out = self._console(monkeypatch, ["n"])
        assert self._flow(root, console) == ExitCode.SUCCESS
        assert ReviewView.EMPTY_LINE not in out.getvalue()
        assert not ReviewFile(root).path.exists()

    def test_after_the_review_the_chosen_company_configuration_is_kept_in_the_state(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, local_source: Callable[[str], LocalSource]
    ) -> None:
        company = self._company(local_source)
        root = tmp_path / "project"
        root.mkdir()
        self._decide(root, {1: DecisionStatus.CONFIRMED})
        console, out = self._console(monkeypatch, ["y", "y", company.url, "y"])
        step = self._step(root, console, [self._rule(1)])
        asyncio.run(step.execute())
        assert step.exit_code == ExitCode.SUCCESS
        assert CompanyChoice.QUESTION in out.getvalue()
        assert step.state.extends == f"{company.url}@1.0.0"

    def test_a_declined_company_question_leaves_the_state_without_extends(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._decide(tmp_path, {1: DecisionStatus.CONFIRMED})
        console, out = self._console(monkeypatch, ["y", "n"])
        step = self._step(tmp_path, console, [self._rule(1)])
        asyncio.run(step.execute())
        assert CompanyChoice.QUESTION in out.getvalue()
        assert step.state.extends is None

    def test_a_cancelled_review_asks_nothing_about_the_company(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._decide(tmp_path, {1: DecisionStatus.CONFIRMED})
        console, out = self._console(monkeypatch, ["n", "y"])
        step = self._step(tmp_path, console, [self._rule(1)])
        asyncio.run(step.execute())
        assert step.exit_code == ExitCode.CANCELLED
        assert CompanyChoice.QUESTION not in out.getvalue()
        assert step.state.extends is None
