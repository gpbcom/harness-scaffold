from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.model.module.ticket.verdict.enums import CheckStatus
from hscaffold.module.ticket.review.record.record import ReviewRecordFile
from tests.e2e.benchmark.agent.stand_in_agent import StandInAgent
from tests.e2e.benchmark.agent.usage import UsageLog
from tests.e2e.benchmark.agent.wrapper import AgentWrapper
from tests.e2e.replay.reference.ticket import FrozenTicket
from tests.e2e.replay.run.run import ReplayRun
from tests.e2e.replay.run.stand_in_engine import StandInEngine
from tests.e2e.replay.run.variant import EngineVariant


@pytest.mark.skipif(sys.platform == "win32", reason="The stand-ins are shebang scripts.")
@pytest.mark.skipif(
    shutil.which("git") is None or shutil.which("python3") is None, reason="git and python3 are needed."
)
class TestReplayRun:
    TOKENS_PER_CALL: ClassVar[int] = StandInAgent.INPUT_TOKENS + StandInAgent.OUTPUT_TOKENS
    MEASURES: ClassVar[List[str]] = ["cost-usd", "done-passed", "review-findings", "rework-rounds", "time-s", "tokens"]
    SET_UP: ClassVar[List[Dict[str, JsonValue]]] = [
        {
            "step": "set-up",
            "kind": "command",
            "run": ["cp", "{ticket}/harness.yaml", "{project}/harness.yaml"],
            "interventions": 0,
        },
        {
            "step": "set-up",
            "kind": "agent",
            "run": ["{engine}", "init", "--config", "{project}/harness.yaml"],
            "interventions": 0,
        },
    ]
    RUN: ClassVar[Dict[str, JsonValue]] = {
        "step": "run",
        "kind": "agent",
        "run": ["{engine}", "ticket", "run", "{id}"],
        "interventions": 1,
    }
    PASSING: ClassVar[List[Dict[str, JsonValue]]] = [{"name": "passes", "run": ["true"]}]

    def _ticket(
        self,
        folder: Path,
        name: str = "first",
        ticket_id: str = "T9.01",
        steps: Optional[Sequence[Dict[str, JsonValue]]] = None,
        done_check: Optional[Sequence[Dict[str, JsonValue]]] = None,
    ) -> FrozenTicket:
        home = folder / "reference" / name
        (home / "spec").mkdir(parents=True)
        (home / "acceptance").mkdir()
        document = {
            "id": ticket_id,
            "sample": "new",
            "start-tree": "0" * 40,
            "steps": [*self.SET_UP, self.RUN] if steps is None else list(steps),
            "done-check": list(self.PASSING if done_check is None else done_check),
        }
        (home / "ticket.yaml").write_text(yaml.safe_dump(document, sort_keys=False), encoding="utf-8")
        (home / "TICKET.md").write_text(f"# {ticket_id}\n", encoding="utf-8")
        (home / "PLAN.md").write_text("**Plan:** 🟢 Approved\n", encoding="utf-8")
        (home / "harness.yaml").write_text("project:\n  name: replayed\n", encoding="utf-8")
        (home / "spec" / "page.md").write_text("# Page\n", encoding="utf-8")
        (home / "acceptance" / "test-sample.py.txt").write_text("\n", encoding="utf-8")
        return FrozenTicket(name, folder / "reference")

    def _run(self, folder: Path, tickets: Sequence[FrozenTicket]) -> ReplayRun:
        stand_in_folder = folder / "stand-in"
        wrapper_folder = folder / "wrapper"
        stand_in_folder.mkdir()
        wrapper_folder.mkdir()
        log = folder / "usage.jsonl"
        AgentWrapper().write(wrapper_folder, StandInAgent().write(stand_in_folder), log)
        environment = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        environment["PATH"] = f"{wrapper_folder}{os.pathsep}{environment.get('PATH', '')}"
        return ReplayRun(tickets, folder / "work", environment, UsageLog(log))

    def _variant(
        self,
        folder: Path,
        name: str = "current",
        rounds: int = 2,
        findings: int = 3,
        overrides: Optional[Dict[str, str]] = None,
    ) -> EngineVariant:
        engine_folder = folder / f"engine-{name}"
        engine_folder.mkdir()
        engine = StandInEngine().write(engine_folder, rounds, findings)
        return EngineVariant(name, engine, {} if overrides is None else overrides)

    def test_each_ticket_gives_one_set_of_measures_named_after_the_variant(self, tmp_path: Path) -> None:
        tickets = [self._ticket(tmp_path, "second", "T9.02"), self._ticket(tmp_path, "first", "T9.01")]

        measured = self._run(tmp_path, tickets).run(self._variant(tmp_path, "changed"))

        assert [(measures.contender, measures.sample, measures.version) for measures in measured] == [
            ("changed", "second", "changed"),
            ("changed", "first", "changed"),
        ]

    def test_the_values_are_exactly_the_six_measures_of_a_replay(self, tmp_path: Path) -> None:
        (measures,) = self._run(tmp_path, [self._ticket(tmp_path)]).run(self._variant(tmp_path))

        assert sorted(measures.values) == self.MEASURES

    @pytest.mark.parametrize(("rounds", "findings"), [(0, 0), (2, 3)])
    def test_the_rework_rounds_and_findings_are_those_of_the_engine_s_review_record(
        self, tmp_path: Path, rounds: int, findings: int
    ) -> None:
        ticket = self._ticket(tmp_path)
        replay = self._run(tmp_path, [ticket])
        variant = self._variant(tmp_path, rounds=rounds, findings=findings)

        (measures,) = replay.run(variant)

        record = ReviewRecordFile(replay.folder(variant, ticket) / "project" / "docs" / "tickets" / "T9.01").read()
        assert record is not None
        assert measures.values["rework-rounds"] == rounds
        assert measures.values["review-findings"] == findings

    def test_a_missing_review_record_gives_no_round_and_no_finding(self, tmp_path: Path) -> None:
        ticket = self._ticket(tmp_path, steps=self.SET_UP)

        (measures,) = self._run(tmp_path, [ticket]).run(self._variant(tmp_path))

        assert measures.values["rework-rounds"] == 0
        assert measures.values["review-findings"] == 0

    def test_the_tokens_and_cost_are_what_the_usage_log_holds(self, tmp_path: Path) -> None:
        tickets = [self._ticket(tmp_path, "first", "T9.01"), self._ticket(tmp_path, "second", "T9.02")]
        replay = self._run(tmp_path, tickets)

        measured = replay.run(self._variant(tmp_path))

        for measures in measured:
            assert measures.values["tokens"] == self.TOKENS_PER_CALL
            assert measures.values["cost-usd"] == pytest.approx(StandInAgent.COST_USD)
        input_tokens, output_tokens, cost_usd = replay.usage.since(0)
        assert sum(measures.values["tokens"] for measures in measured) == input_tokens + output_tokens
        assert sum(measures.values["cost-usd"] for measures in measured) == pytest.approx(cost_usd)

    def test_the_steps_and_the_time_are_those_of_the_frozen_steps_alone(self, tmp_path: Path) -> None:
        ticket = self._ticket(tmp_path, done_check=[{"name": "waits", "run": ["sleep", "1"]}])

        (measures,) = self._run(tmp_path, [ticket]).run(self._variant(tmp_path))

        assert [step.step for step in measures.steps] == ["set-up", "set-up", "run"]
        assert all(step.exit_code == 0 for step in measures.steps), [step.output for step in measures.steps]
        assert measures.values["time-s"] == pytest.approx(sum(step.time_s for step in measures.steps))

    @pytest.mark.parametrize(
        ("program", "exit_code", "status", "done_passed"),
        [("true", 0, CheckStatus.PASSED, 1.0), ("false", 1, CheckStatus.FAILED, 0.0)],
    )
    def test_the_done_check_decides_done_passed_and_the_verdict(
        self, tmp_path: Path, program: str, exit_code: int, status: CheckStatus, done_passed: float
    ) -> None:
        ticket = self._ticket(tmp_path, done_check=[{"name": "judge", "run": [program]}])
        replay = self._run(tmp_path, [ticket])
        variant = self._variant(tmp_path)

        (measures,) = replay.run(variant)

        record = replay.verdict_file(variant, ticket).read()
        assert measures.values["done-passed"] == done_passed
        assert record.passed is (exit_code == 0)
        assert [(check.name, check.command, check.exit_code, check.status) for check in record.checks] == [
            ("judge", [program], exit_code, status)
        ]

    def test_the_one_verdict_file_holds_every_command_of_the_done_check(self, tmp_path: Path) -> None:
        done_check: List[Dict[str, JsonValue]] = [
            {"name": "acceptance", "run": ["test", "-f", "{acceptance}/test_sample.py"]},
            {"name": "fails", "run": ["false"]},
        ]
        ticket = self._ticket(tmp_path, done_check=done_check)
        replay = self._run(tmp_path, [ticket])
        variant = self._variant(tmp_path)

        (measures,) = replay.run(variant)

        verdict = replay.verdict_file(variant, ticket)
        acceptance = replay.folder(variant, ticket) / "acceptance" / "test_sample.py"
        record = verdict.read()
        assert verdict.path.is_file()
        assert record.ticket == "T9.01"
        assert record.passed is False
        assert measures.values["done-passed"] == 0.0
        assert [(check.name, check.command, check.exit_code) for check in record.checks] == [
            ("acceptance", ["test", "-f", str(acceptance)], 0),
            ("fails", ["false"], 1),
        ]

    def test_a_run_is_kept_under_the_work_folder_by_variant_and_ticket(self, tmp_path: Path) -> None:
        ticket = self._ticket(tmp_path)
        replay = self._run(tmp_path, [ticket])
        variant = self._variant(tmp_path, "changed")

        folder = replay.folder(variant, ticket)

        assert folder == tmp_path / "work" / "changed" / "first"
        assert replay.verdict_file(variant, ticket).path.is_relative_to(folder / "judge")

    def test_an_override_fills_its_placeholder(self, tmp_path: Path) -> None:
        lens: Dict[str, JsonValue] = {"step": "lens", "kind": "command", "run": ["echo", "{lens}"], "interventions": 0}
        ticket = self._ticket(tmp_path, steps=[lens])
        variant = self._variant(tmp_path, overrides={"lens": "security"})

        (measures,) = self._run(tmp_path, [ticket]).run(variant)

        assert [step.output.strip() for step in measures.steps] == ["security"]

    @pytest.mark.parametrize("placeholder", ["engine", "project", "ticket", "id", "run", "acceptance"])
    def test_an_override_named_like_a_base_placeholder_is_refused(self, tmp_path: Path, placeholder: str) -> None:
        replay = self._run(tmp_path, [self._ticket(tmp_path)])
        variant = self._variant(tmp_path, overrides={placeholder: "other"})

        with pytest.raises(ValueError, match=placeholder):
            replay.run(variant)

    def test_a_placeholder_without_a_value_is_refused(self, tmp_path: Path) -> None:
        lens: Dict[str, JsonValue] = {"step": "lens", "kind": "command", "run": ["echo", "{lens}"], "interventions": 0}
        replay = self._run(tmp_path, [self._ticket(tmp_path, steps=[lens])])

        with pytest.raises(ValueError, match="lens"):
            replay.run(self._variant(tmp_path))

    def test_a_ticket_that_fails_its_check_is_refused(self, tmp_path: Path) -> None:
        ticket = self._ticket(tmp_path)
        (ticket.folder / "PLAN.md").unlink()
        replay = self._run(tmp_path, [ticket])

        with pytest.raises(ValueError, match=r"PLAN\.md"):
            replay.run(self._variant(tmp_path))
