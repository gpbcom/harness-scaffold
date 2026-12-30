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
from hscaffold.core.git.exception import SEGitError
from hscaffold.engine.orchestrator.fix.proof.proof import ClaimProver
from hscaffold.engine.orchestrator.fix.target.target import ClaimTarget
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.engine.orchestrator.fix.claim.claim import BlockerClaim
from hscaffold.model.engine.orchestrator.fix.proof.enums import ClaimOutcome
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from tests.engine.orchestrator.fix.scripted_check import ScriptedClaimCheck

TARGET = "tests/test_app.py"


class TestClaimProver:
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

    def _prover(self, repository: Path, check: ScriptedClaimCheck) -> ClaimProver:
        tasks = [
            self._task("K01", "worker", [], ["README.md"]),
            self._task("K02", "worker", ["K03"], ["src/app.py"]),
            self._task("K03", "test-writer", [], [TARGET]),
        ]
        return ClaimProver(repository, "T9.99", check, ClaimTarget(tasks))

    def _claim(self) -> BlockerClaim:
        return BlockerClaim(task="K01", file="src/app.py", change="make it pass")

    def _patch(self, repository: Path, folder: Path, name: str, text: str) -> Path:
        target = repository / name
        original = target.read_bytes()
        target.write_text(text, encoding="utf-8")
        diff = subprocess.run(
            ["git", "diff", "--binary", "--", name], cwd=repository, check=True, capture_output=True
        ).stdout
        target.write_bytes(original)
        patch = folder / "K01.patch"
        patch.write_bytes(diff)
        return patch

    def _fail_the_tree(self, repository: Path) -> None:
        (repository / TARGET).write_text("# fails\n", encoding="utf-8")

    def _assert_no_worktree(self, repository: Path) -> None:
        folder = WorktreeFolder(repository, "T9.99")
        assert asyncio.run(folder.paths()) == []
        assert not folder.worktree_path("K01-claim").exists()

    def test_a_check_failing_on_the_tree_proves_the_claim(self, sample_repository: Path) -> None:
        self._fail_the_tree(sample_repository)
        check = ScriptedClaimCheck()
        proof = asyncio.run(self._prover(sample_repository, check).prove(self._claim(), None, 1))
        assert proof.outcome == ClaimOutcome.PROVED_ON_TREE
        assert proof.claim == self._claim()
        assert proof.target == TARGET
        assert proof.output == f"{TARGET}: failed"
        assert check.runs == [(WorktreeFolder(sample_repository, "T9.99").worktree_path("K01-claim"), TARGET)]
        self._assert_no_worktree(sample_repository)

    def test_a_check_failing_only_with_the_change_proves_the_claim(
        self, sample_repository: Path, tmp_path: Path
    ) -> None:
        patch = self._patch(sample_repository, tmp_path, TARGET, "# fails\n")
        before = (sample_repository / TARGET).read_bytes()
        check = ScriptedClaimCheck()
        proof = asyncio.run(self._prover(sample_repository, check).prove(self._claim(), patch, 1))
        assert proof.outcome == ClaimOutcome.PROVED_WITH_CHANGE
        assert proof.output == f"{TARGET}: failed"
        assert len(check.runs) == 2
        assert (sample_repository / TARGET).read_bytes() == before
        self._assert_no_worktree(sample_repository)

    def test_a_check_passing_with_and_without_the_change_proves_nothing(
        self, sample_repository: Path, tmp_path: Path
    ) -> None:
        patch = self._patch(sample_repository, tmp_path, "README.md", "# Changed\n")
        check = ScriptedClaimCheck()
        proof = asyncio.run(self._prover(sample_repository, check).prove(self._claim(), patch, 1))
        assert proof.outcome == ClaimOutcome.NOT_PROVED
        assert proof.output == f"{TARGET}: passed"
        assert len(check.runs) == 2

    @pytest.mark.parametrize("content", [None, b""], ids=["no-patch", "empty-patch"])
    def test_a_passing_check_with_no_change_runs_once_and_proves_nothing(
        self, sample_repository: Path, tmp_path: Path, content: Optional[bytes]
    ) -> None:
        patch: Optional[Path] = None
        if content is not None:
            patch = tmp_path / "empty.patch"
            patch.write_bytes(content)
        check = ScriptedClaimCheck()
        proof = asyncio.run(self._prover(sample_repository, check).prove(self._claim(), patch, 1))
        assert proof.outcome == ClaimOutcome.NOT_PROVED
        assert len(check.runs) == 1

    def test_a_patch_that_does_not_apply_leaves_the_claim_unchecked(
        self, sample_repository: Path, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        patch = self._patch(sample_repository, tmp_path, TARGET, "# fails\n")
        (sample_repository / TARGET).write_text("something else entirely\n", encoding="utf-8")
        check = ScriptedClaimCheck()
        with caplog.at_level(logging.WARNING):
            proof = asyncio.run(self._prover(sample_repository, check).prove(self._claim(), patch, 1))
        assert proof.outcome == ClaimOutcome.UNCHECKED
        assert len(check.runs) == 1
        assert any(record.levelno == logging.WARNING for record in caplog.records)
        self._assert_no_worktree(sample_repository)

    def test_a_check_that_cannot_run_leaves_the_claim_unchecked(self, sample_repository: Path) -> None:
        check = ScriptedClaimCheck(unrunnable=True)
        proof = asyncio.run(self._prover(sample_repository, check).prove(self._claim(), None, 1))
        assert proof.outcome == ClaimOutcome.UNCHECKED
        assert proof.target == TARGET
        assert proof.output == f"{TARGET}: cannot run"

    def test_a_claim_with_no_target_runs_nothing(self, sample_repository: Path) -> None:
        check = ScriptedClaimCheck()
        claim = BlockerClaim(task="K01", file="docs/guide.md")
        proof = asyncio.run(self._prover(sample_repository, check).prove(claim, None, 1))
        assert proof.outcome == ClaimOutcome.UNCHECKED
        assert proof.target is None
        assert check.runs == []
        assert not WorktreeFolder(sample_repository, "T9.99").path.exists()

    def test_the_key_of_a_claim_holds_the_round_the_task_the_file_and_the_target(self, sample_repository: Path) -> None:
        prover = self._prover(sample_repository, ScriptedClaimCheck())
        assert prover.key(self._claim(), 1) == f"1|K01|src/app.py|{TARGET}"
        assert prover.key(BlockerClaim(task="K01", file="docs/guide.md"), 2) == "2|K01|docs/guide.md|"

    def test_the_same_claim_is_not_run_again_in_its_round_but_is_in_the_next(self, sample_repository: Path) -> None:
        check = ScriptedClaimCheck()
        prover = self._prover(sample_repository, check)
        assert prover.recorded_proof(self._claim(), 1) is None
        first = asyncio.run(prover.prove(self._claim(), None, 1))
        assert prover.recorded_proof(self._claim(), 1) == first
        assert asyncio.run(prover.prove(self._claim(), None, 1)) == first
        assert len(check.runs) == 1
        asyncio.run(prover.prove(self._claim(), None, 2))
        assert len(check.runs) == 2

    def test_no_worktree_is_left_when_the_check_raises(self, sample_repository: Path) -> None:
        check = ScriptedClaimCheck(error=OSError("The check broke."))
        with pytest.raises(OSError, match=r"The check broke\."):
            asyncio.run(self._prover(sample_repository, check).prove(self._claim(), None, 1))
        assert len(check.runs) == 1
        self._assert_no_worktree(sample_repository)

    def test_a_worktree_that_cannot_be_created_raises_a_git_error(self, tmp_path: Path) -> None:
        folder = tmp_path / "not-a-repository"
        folder.mkdir()
        with pytest.raises(SEGitError):
            asyncio.run(self._prover(folder, ScriptedClaimCheck()).prove(self._claim(), None, 1))
