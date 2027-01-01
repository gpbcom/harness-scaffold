from __future__ import annotations

# Standard library imports
import asyncio
import logging
import subprocess
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.fix.drift.drift import DevelopmentDrift
from hscaffold.engine.orchestrator.fix.judge.judge import ClaimJudge
from hscaffold.engine.orchestrator.fix.proof.proof import ClaimProver
from hscaffold.engine.orchestrator.fix.target.target import ClaimTarget
from hscaffold.model.engine.orchestrator.fix.claim.claim import BlockerClaim
from hscaffold.model.engine.orchestrator.fix.judgement.enums import ClaimDecision
from hscaffold.model.engine.orchestrator.fix.judgement.judgement import ClaimJudgement
from hscaffold.model.engine.orchestrator.fix.proof.enums import ClaimOutcome
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from tests.engine.orchestrator.fix.scripted_check import ScriptedClaimCheck

TARGET = "tests/test_app.py"


class TestClaimJudgeAreas:
    def _task(self, task_id: str, agent: str, depends_on: List[str], files: List[str]) -> PlanTask:
        return PlanTask(
            id=task_id,
            title=f"Task {task_id}",
            agent=agent,
            depends_on=depends_on,
            files=files,
            brief="Does the work.",
            done_when="It passes.",
        )

    def _judge(self, repository: Path, areas: Optional[List[str]]) -> ClaimJudge:
        tasks = [
            self._task("K01", "test-writer", [], [TARGET]),
            self._task("K02", "worker", ["K01"], ["src/app.py"]),
            self._task("K03", "worker", ["K01"], ["README.md"]),
            self._task("K04", "test-writer", [], ["tests/test_other.py"]),
        ]
        ownership = {task.id: list(task.files) for task in tasks}
        prover = ClaimProver(repository, "T9.99", ScriptedClaimCheck(), ClaimTarget(tasks, ownership))
        return ClaimJudge(tasks, ownership, prover, DevelopmentDrift(repository, "develop"), areas=areas)

    def _judged(
        self, repository: Path, areas: Optional[List[str]], task: str, file: str, check: Optional[str] = TARGET
    ) -> ClaimJudgement:
        claim = BlockerClaim(task=task, file=file, check=check)
        return asyncio.run(self._judge(repository, areas).judge(claim, None, 1))

    def _git(self, repository: Path, *arguments: str) -> None:
        subprocess.run(["git", *arguments], cwd=repository, check=True, capture_output=True)

    def _change_on_develop(self, repository: Path, name: str) -> None:
        self._git(repository, "branch", "-M", "feature")
        self._git(repository, "checkout", "-q", "-b", "develop")
        target = repository / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("changed on develop\n", encoding="utf-8")
        self._git(repository, "add", "-A")
        self._git(repository, "commit", "-q", "-m", f"Change {name}")
        self._git(repository, "checkout", "-q", "feature")

    def _fail_the_tree(self, repository: Path) -> None:
        (repository / TARGET).write_text("# fails\n", encoding="utf-8")

    @pytest.mark.parametrize("areas", [["docs/"], ["docs/guide.md"], ["src/", "./docs/"]])
    def test_a_proved_unowned_file_inside_the_areas_is_given_to_the_blocked_task(
        self, sample_repository: Path, areas: List[str]
    ) -> None:
        self._fail_the_tree(sample_repository)

        judgement = self._judged(sample_repository, areas, "K03", "docs/guide.md")

        assert judgement.decision == ClaimDecision.GIVE
        assert judgement.owner == "K03"
        assert judgement.proof.outcome == ClaimOutcome.PROVED_ON_TREE

    @pytest.mark.parametrize("areas", [[], ["src/"], ["docs/other.md"], ["*"]])
    def test_a_proved_unowned_file_outside_the_areas_stops_the_run(
        self, sample_repository: Path, areas: List[str], caplog: pytest.LogCaptureFixture
    ) -> None:
        self._fail_the_tree(sample_repository)

        with caplog.at_level(logging.WARNING):
            judgement = self._judged(sample_repository, areas, "K03", "docs/guide.md")

        assert judgement.decision == ClaimDecision.STOP_OUTSIDE
        assert judgement.owner is None
        assert judgement.stops is True
        assert judgement.proof.outcome == ClaimOutcome.PROVED_ON_TREE
        assert judgement.reason == ClaimJudge.OUTSIDE_REASON.format(path="docs/guide.md")
        assert "docs/guide.md" in judgement.reason
        assert any(
            record.levelno == logging.WARNING and "docs/guide.md" in record.getMessage() for record in caplog.records
        )

    def test_without_areas_a_proved_unowned_file_is_given_to_the_blocked_task(self, sample_repository: Path) -> None:
        self._fail_the_tree(sample_repository)

        judgement = self._judged(sample_repository, None, "K03", "docs/guide.md")

        assert judgement.decision == ClaimDecision.GIVE
        assert judgement.owner == "K03"

    @pytest.mark.parametrize("areas", [None, [], ["docs/"], ["src/"]])
    def test_an_owned_file_is_fixed_by_its_owner_whatever_the_areas(
        self, sample_repository: Path, areas: Optional[List[str]]
    ) -> None:
        self._fail_the_tree(sample_repository)

        judgement = self._judged(sample_repository, areas, "K03", "src/app.py")

        assert judgement.decision == ClaimDecision.FIX
        assert judgement.owner == "K02"

    @pytest.mark.parametrize("areas", [[], ["docs/"], ["src/"]])
    def test_an_unowned_file_that_develop_changed_stops_for_a_rebuild_whatever_the_areas(
        self, sample_repository: Path, areas: List[str]
    ) -> None:
        self._change_on_develop(sample_repository, "docs/guide.md")

        judgement = self._judged(sample_repository, areas, "K03", "docs/guide.md")

        assert judgement.decision == ClaimDecision.STOP_REBUILD
        assert judgement.owner is None

    @pytest.mark.parametrize("areas", [[], ["tests/"], ["src/"]])
    def test_a_source_file_of_a_test_writer_goes_to_its_coding_task_whatever_the_areas(
        self, sample_repository: Path, areas: List[str]
    ) -> None:
        self._fail_the_tree(sample_repository)

        judgement = self._judged(sample_repository, areas, "K01", "src/helper.py")

        assert judgement.decision == ClaimDecision.GIVE
        assert judgement.owner == "K02"

    @pytest.mark.parametrize("areas", [[], ["tests/"], ["src/"]])
    def test_a_source_file_of_a_test_writer_with_no_coding_task_stops_for_the_plan_whatever_the_areas(
        self, sample_repository: Path, areas: List[str]
    ) -> None:
        self._fail_the_tree(sample_repository)

        judgement = self._judged(sample_repository, areas, "K04", "src/helper.py")

        assert judgement.decision == ClaimDecision.STOP_PLAN
        assert judgement.owner is None

    @pytest.mark.parametrize("areas", [[], ["docs/"], ["src/"]])
    def test_a_claim_that_is_not_proved_goes_back_whatever_the_areas(
        self, sample_repository: Path, areas: List[str]
    ) -> None:
        judgement = self._judged(sample_repository, areas, "K03", "docs/guide.md")

        assert judgement.decision == ClaimDecision.RETURN
        assert judgement.owner is None

    @pytest.mark.parametrize(
        ("areas", "path", "held"),
        [
            (None, "docs/guide.md", True),
            ([], "docs/guide.md", False),
            (["docs/"], "docs/guide.md", True),
            (["docs/"], "src/helper.py", False),
        ],
    )
    def test_a_path_is_in_the_areas_when_there_are_none_to_hold_it_or_one_holds_it(
        self, sample_repository: Path, areas: Optional[List[str]], path: str, held: bool
    ) -> None:
        assert self._judge(sample_repository, areas).in_areas(path) is held

    def test_a_judge_without_areas_has_no_ticket_area(self, sample_repository: Path) -> None:
        assert self._judge(sample_repository, None).area is None

    def test_a_judge_with_areas_keeps_them_as_its_ticket_area(self, sample_repository: Path) -> None:
        area = self._judge(sample_repository, ["./docs/", "*"]).area

        assert area is not None
        assert area.areas == ["docs/"]
