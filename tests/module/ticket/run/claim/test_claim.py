from __future__ import annotations

# Standard library imports
import asyncio
import subprocess
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.model.engine.orchestrator.fix.judgement.enums import ClaimDecision
from hscaffold.model.engine.orchestrator.fix.proof.enums import ClaimOutcome
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.run.check.check import PackClaimCheck
from hscaffold.module.ticket.run.claim.claim import TicketClaims
from hscaffold.module.ticket.run.integration.integration import TicketIntegration
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.claim.scripted_check import ScriptedClaimCheck
from tests.module.ticket.run.helpers import TICKET, a_config, a_task
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter


class TestTicketClaims:
    def _tasks(self) -> List[PlanTask]:
        return [a_task("K01"), a_task("K02", agent="implementer", files=["src/k02.py", "src/extra.py"])]

    def _build(
        self, tmp_path: Path
    ) -> Tuple[Path, TicketClaims, ScriptedClaimCheck, TicketIntegration, JournalRecorder, TicketProgressFile]:
        root = SampleRepository().create(tmp_path)
        tasks = self._tasks()
        recorder = JournalRecorder(root / ".git", TICKET)
        own_files = sorted({name for task in tasks for name in task.files})
        recorder.begin(own_files, [task.model_dump(mode="json", by_alias=True) for task in tasks])
        progress = TicketProgressFile(root / "docs" / "tickets" / TICKET)
        progress.create()
        adapter = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks)
        integration = TicketIntegration(root, TICKET, tasks, recorder, progress, adapter)
        check = ScriptedClaimCheck()
        load = TicketTestLoad(a_config())
        claims = TicketClaims(root, TICKET, tasks, integration, load, check=check, areas=["src/"])
        return root, claims, check, integration, recorder, progress

    def _pending_patch(self, root: Path, task_id: str, name: str, text: str) -> None:
        target = root / name
        before = target.read_bytes()
        target.write_text(text, encoding="utf-8")
        diff = subprocess.run(["git", "diff", "--binary", name], cwd=root, check=True, capture_output=True).stdout
        target.write_bytes(before)
        patch = asyncio.run(HandoffFile(root, TICKET).patch_path(task_id))
        patch.parent.mkdir(parents=True, exist_ok=True)
        patch.write_bytes(diff)

    def _claim_events(self, progress: TicketProgressFile) -> List[str]:
        return [event for event in progress.events() if " claimed " in event]

    def test_the_default_check_runs_the_tests_of_the_language_packs(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path)
        tasks = self._tasks()
        recorder = JournalRecorder(root / ".git", TICKET)
        progress = TicketProgressFile(root / "docs" / "tickets" / TICKET)
        adapter = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks)
        integration = TicketIntegration(root, TICKET, tasks, recorder, progress, adapter)

        claims = TicketClaims(root, TICKET, tasks, integration, TicketTestLoad(a_config()))

        assert isinstance(claims.check, PackClaimCheck)
        assert claims.round_number == 0

    def test_each_round_has_the_next_number(self, tmp_path: Path) -> None:
        _, claims, _, _, _, _ = self._build(tmp_path)

        assert [claims.next_round(), claims.next_round()] == [1, 2]
        assert claims.round_number == 2

    def test_one_judgement_per_claim_is_returned_in_order_and_an_event_written_for_each_but_a_needless_one(
        self, tmp_path: Path
    ) -> None:
        _, claims, _, _, _, progress = self._build(tmp_path)
        claims.next_round()

        judgements = asyncio.run(claims.judge("K02", ["src/extra.py: add a function", "src/k01.py: add a function"]))

        assert [judgement.decision for judgement in judgements] == [ClaimDecision.NEEDLESS, ClaimDecision.FIX]
        assert judgements[1].owner == "K01"
        expected = TicketClaims.CLAIM_EVENT.format(
            task="K02", path="src/k01.py", outcome=ClaimOutcome.UNCHECKED.value, decision=ClaimDecision.FIX.value
        )
        events = self._claim_events(progress)
        assert len(events) == 1
        assert expected in events[0]

    @pytest.mark.parametrize(
        ("patched", "outcome", "decision"),
        [
            (True, ClaimOutcome.PROVED_WITH_CHANGE, ClaimDecision.FIX),
            (False, ClaimOutcome.NOT_PROVED, ClaimDecision.RETURN),
        ],
    )
    def test_the_pending_patch_of_the_task_is_its_change(
        self, tmp_path: Path, patched: bool, outcome: ClaimOutcome, decision: ClaimDecision
    ) -> None:
        root, claims, _, _, _, _ = self._build(tmp_path)
        if patched:
            self._pending_patch(root, "K02", "src/app.py", "fails\n")
        claims.next_round()

        judgements = asyncio.run(claims.judge("K02", ["src/k01.py: src/app.py::test_app must pass"]))

        assert [judgement.proof.outcome for judgement in judgements] == [outcome]
        assert [judgement.decision for judgement in judgements] == [decision]
        assert (root / "src" / "app.py").read_text(encoding="utf-8") == "print('app')\n"

    def test_a_given_file_is_added_to_the_task_and_to_the_files_of_the_ticket(self, tmp_path: Path) -> None:
        root, claims, _, integration, recorder, progress = self._build(tmp_path)
        (root / "tests" / "test_app.py").write_text("fails\n", encoding="utf-8")
        claims.next_round()
        judgements = asyncio.run(claims.judge("K02", ["src/helper.py: tests/test_app.py::test_app fails"]))
        assert [judgement.decision for judgement in judgements] == [ClaimDecision.GIVE]

        claims.give(judgements[0])

        assert "src/helper.py" in integration.ownership["K02"]
        journal = recorder.journal()
        assert journal is not None
        assert "src/helper.py" in journal.own_files
        given = TicketIntegration.GIVEN_EVENT.format(path="src/helper.py", task="K02")
        assert any(given in event for event in progress.events())

    def test_a_judgement_that_gives_no_file_changes_nothing(self, tmp_path: Path) -> None:
        _, claims, _, integration, _, _ = self._build(tmp_path)
        claims.next_round()
        judgements = asyncio.run(claims.judge("K02", ["src/k01.py: add a function"]))

        claims.give(judgements[0])

        assert "src/k01.py" not in integration.ownership["K02"]

    def test_a_claim_judged_twice_in_one_round_runs_once_and_again_in_the_next(self, tmp_path: Path) -> None:
        _, claims, check, _, _, _ = self._build(tmp_path)
        entries = ["src/k01.py: src/app.py::test_app must pass"]
        claims.next_round()

        asyncio.run(claims.judge("K02", entries))
        asyncio.run(claims.judge("K02", entries))
        first = len(check.runs)
        claims.next_round()
        asyncio.run(claims.judge("K02", entries))

        assert first == 1
        assert len(check.runs) == 2
