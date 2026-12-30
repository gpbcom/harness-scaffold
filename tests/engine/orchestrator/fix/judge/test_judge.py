from __future__ import annotations

# Standard library imports
import asyncio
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
from hscaffold.model.engine.orchestrator.fix.proof.enums import ClaimOutcome
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from tests.engine.orchestrator.fix.scripted_check import ScriptedClaimCheck

TARGET = "tests/test_app.py"


class TestClaimJudge:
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

    def _tasks(self) -> List[PlanTask]:
        return [
            self._task("K01", "test-writer", [], [TARGET]),
            self._task("K02", "worker", ["K01"], ["src/app.py"]),
            self._task("K03", "worker", ["K01"], ["README.md"]),
            self._task("K04", "test-writer", [], ["tests/test_other.py"]),
            self._task("K05", "worker", [], ["conf/app.yaml"]),
        ]

    def _judge(self, repository: Path, check: ScriptedClaimCheck) -> ClaimJudge:
        tasks = self._tasks()
        ownership = {task.id: list(task.files) for task in tasks}
        prover = ClaimProver(repository, "T9.99", check, ClaimTarget(tasks, ownership))
        return ClaimJudge(tasks, ownership, prover, DevelopmentDrift(repository, "develop"))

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

    def _failing_patch(self, repository: Path, folder: Path) -> Path:
        target = repository / TARGET
        original = target.read_bytes()
        target.write_text("# fails\n", encoding="utf-8")
        diff = subprocess.run(
            ["git", "diff", "--binary", "--", TARGET], cwd=repository, check=True, capture_output=True
        ).stdout
        target.write_bytes(original)
        patch = folder / "K03.patch"
        patch.write_bytes(diff)
        return patch

    @pytest.mark.parametrize(
        ("path", "owner"), [("src/app.py", "K02"), (TARGET, "K01"), ("src/other.py", None), ("docs/a.md", None)]
    )
    def test_the_owner_of_a_file_is_never_the_closest_one(
        self, sample_repository: Path, path: str, owner: Optional[str]
    ) -> None:
        assert self._judge(sample_repository, ScriptedClaimCheck()).owner_of(path) == owner

    @pytest.mark.parametrize(
        ("path", "expected"), [("src/helper.py", True), ("README.md", True), ("tests/helpers.py", False)]
    )
    def test_a_file_outside_the_folders_of_the_tests_is_source(
        self, sample_repository: Path, path: str, expected: bool
    ) -> None:
        assert self._judge(sample_repository, ScriptedClaimCheck()).is_source(path) is expected

    @pytest.mark.parametrize(("test_writer", "coder"), [("K01", "K02"), ("K04", None)])
    def test_the_coding_task_of_a_test_writer_is_the_first_that_depends_on_it(
        self, sample_repository: Path, test_writer: str, coder: Optional[str]
    ) -> None:
        assert self._judge(sample_repository, ScriptedClaimCheck()).coding_task(test_writer) == coder

    @pytest.mark.parametrize(("task", "file"), [("K02", "src/app.py"), ("K03", "README.md")])
    def test_a_claim_on_a_file_of_the_task_needs_no_proof(self, sample_repository: Path, task: str, file: str) -> None:
        check = ScriptedClaimCheck()
        claim = BlockerClaim(task=task, file=file)
        judgement = asyncio.run(self._judge(sample_repository, check).judge(claim, None, 1))
        assert judgement.decision == ClaimDecision.NEEDLESS
        assert judgement.proof.outcome == ClaimOutcome.UNCHECKED
        assert judgement.proof.target is None
        assert judgement.owner is None
        assert check.runs == []

    def test_an_unowned_file_that_develop_changed_stops_for_a_rebuild(self, sample_repository: Path) -> None:
        self._change_on_develop(sample_repository, "docs/guide.md")
        check = ScriptedClaimCheck()
        claim = BlockerClaim(task="K03", file="docs/guide.md")
        judgement = asyncio.run(self._judge(sample_repository, check).judge(claim, None, 1))
        assert judgement.decision == ClaimDecision.STOP_REBUILD
        assert judgement.reason == ClaimJudge.REBUILD_REASON.format(path="docs/guide.md")
        assert judgement.owner is None
        assert check.runs == []

    def test_an_owned_file_that_develop_changed_is_still_fixed_by_its_owner(self, sample_repository: Path) -> None:
        self._change_on_develop(sample_repository, "src/app.py")
        self._fail_the_tree(sample_repository)
        claim = BlockerClaim(task="K03", file="src/app.py")
        judgement = asyncio.run(self._judge(sample_repository, ScriptedClaimCheck()).judge(claim, None, 1))
        assert judgement.decision == ClaimDecision.FIX
        assert judgement.owner == "K02"

    def test_a_claim_proved_on_the_tree_goes_to_the_owner_of_its_file(self, sample_repository: Path) -> None:
        self._fail_the_tree(sample_repository)
        claim = BlockerClaim(task="K03", file="src/app.py")
        judgement = asyncio.run(self._judge(sample_repository, ScriptedClaimCheck()).judge(claim, None, 1))
        assert judgement.decision == ClaimDecision.FIX
        assert judgement.owner == "K02"
        assert judgement.proof.outcome == ClaimOutcome.PROVED_ON_TREE

    def test_a_claim_proved_with_the_change_goes_to_the_owner_of_its_file(
        self, sample_repository: Path, tmp_path: Path
    ) -> None:
        patch = self._failing_patch(sample_repository, tmp_path)
        claim = BlockerClaim(task="K03", file="src/app.py")
        judgement = asyncio.run(self._judge(sample_repository, ScriptedClaimCheck()).judge(claim, patch, 1))
        assert judgement.decision == ClaimDecision.FIX
        assert judgement.owner == "K02"
        assert judgement.proof.outcome == ClaimOutcome.PROVED_WITH_CHANGE

    def test_a_claim_that_is_not_proved_goes_back_with_the_output_of_the_check(self, sample_repository: Path) -> None:
        claim = BlockerClaim(task="K03", file="src/app.py")
        judgement = asyncio.run(self._judge(sample_repository, ScriptedClaimCheck()).judge(claim, None, 1))
        assert judgement.decision == ClaimDecision.RETURN
        assert judgement.owner is None
        assert judgement.proof.outcome == ClaimOutcome.NOT_PROVED
        assert judgement.reason == ClaimJudge.RETURN_REASON.format(
            target=TARGET, path="src/app.py", output=f"{TARGET}: passed"
        )

    def test_an_unchecked_claim_on_an_owned_file_goes_to_its_owner(self, sample_repository: Path) -> None:
        claim = BlockerClaim(task="K03", file="src/app.py")
        judge = self._judge(sample_repository, ScriptedClaimCheck(unrunnable=True))
        judgement = asyncio.run(judge.judge(claim, None, 1))
        assert judgement.decision == ClaimDecision.FIX
        assert judgement.owner == "K02"
        assert judgement.proof.outcome == ClaimOutcome.UNCHECKED

    def test_an_unchecked_claim_on_an_unowned_file_stops(self, sample_repository: Path) -> None:
        claim = BlockerClaim(task="K05", file="docs/guide.md")
        judgement = asyncio.run(self._judge(sample_repository, ScriptedClaimCheck()).judge(claim, None, 1))
        assert judgement.decision == ClaimDecision.STOP_UNOWNED
        assert judgement.owner is None
        assert judgement.reason == ClaimJudge.UNOWNED_REASON.format(path="docs/guide.md")

    @pytest.mark.parametrize(
        ("task", "file", "owner"),
        [("K03", "docs/guide.md", "K03"), ("K01", "tests/helpers.py", "K01"), ("K01", "src/helper.py", "K02")],
        ids=["worker", "test-writer-on-a-test-file", "test-writer-on-a-source-file"],
    )
    def test_a_proved_claim_on_an_unowned_file_gives_it(
        self, sample_repository: Path, task: str, file: str, owner: str
    ) -> None:
        self._fail_the_tree(sample_repository)
        claim = BlockerClaim(task=task, file=file, check=TARGET)
        judgement = asyncio.run(self._judge(sample_repository, ScriptedClaimCheck()).judge(claim, None, 1))
        assert judgement.decision == ClaimDecision.GIVE
        assert judgement.owner == owner
        assert judgement.proof.outcome == ClaimOutcome.PROVED_ON_TREE

    def test_a_source_file_of_a_test_writer_with_no_coding_task_stops_for_the_plan(
        self, sample_repository: Path
    ) -> None:
        self._fail_the_tree(sample_repository)
        claim = BlockerClaim(task="K04", file="src/helper.py", check=TARGET)
        judgement = asyncio.run(self._judge(sample_repository, ScriptedClaimCheck()).judge(claim, None, 1))
        assert judgement.decision == ClaimDecision.STOP_PLAN
        assert judgement.owner is None
        assert judgement.reason == ClaimJudge.PLAN_REASON.format(task="K04", path="src/helper.py")

    def test_the_same_claim_in_a_round_is_judged_without_running_again(self, sample_repository: Path) -> None:
        check = ScriptedClaimCheck()
        judge = self._judge(sample_repository, check)
        claim = BlockerClaim(task="K03", file="src/app.py")
        first = asyncio.run(judge.judge(claim, None, 1))
        assert asyncio.run(judge.judge(claim, None, 1)) == first
        assert len(check.runs) == 1
