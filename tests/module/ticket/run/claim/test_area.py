from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.fix.judgement.enums import ClaimDecision
from hscaffold.model.engine.orchestrator.fix.judgement.judgement import ClaimJudgement
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.run.claim.claim import TicketClaims
from hscaffold.module.ticket.run.integration.integration import TicketIntegration
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.group.run.helpers import PHASES_FOLDER, write_roadmap
from tests.module.ticket.run.claim.scripted_check import ScriptedClaimCheck
from tests.module.ticket.run.helpers import TICKET, a_config, a_task, git, write_approved_plan
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter


class TestTicketClaimsAreas:
    UNOWNED = "src/helper.py"
    CLAIM = "src/helper.py: tests/test_app.py::test_app fails"
    OUTSIDE_REASON = (
        "src/helper.py is outside the ticket's areas and no task owns it. "
        "Give it to a task in the plan and have the plan approved."
    )

    def _tasks(self) -> List[PlanTask]:
        return [a_task("K01"), a_task("K02")]

    def _build(
        self, tmp_path: Path, areas: Optional[Sequence[str]] = None, tasks: Optional[List[PlanTask]] = None
    ) -> Tuple[Path, TicketClaims, TicketIntegration, JournalRecorder, TicketProgressFile]:
        root = SampleRepository().create(tmp_path)
        tasks = tasks if tasks is not None else self._tasks()
        write_approved_plan(root, tasks)
        (root / "tests" / "test_app.py").write_text("fails\n", encoding="utf-8")
        recorder = JournalRecorder(root / ".git", TICKET)
        own_files = sorted({name for task in tasks for name in task.files})
        recorder.begin(own_files, [task.model_dump(mode="json", by_alias=True) for task in tasks])
        progress = TicketProgressFile(root / "docs" / "tickets" / TICKET)
        progress.create()
        adapter = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks)
        integration = TicketIntegration(root, TICKET, tasks, recorder, progress, adapter)
        load = TicketTestLoad(a_config())
        claims = TicketClaims(root, TICKET, tasks, integration, load, check=ScriptedClaimCheck(), areas=areas)
        claims.next_round()
        return root, claims, integration, recorder, progress

    def _roadmap(self, root: Path, where: str) -> None:
        write_roadmap(root, {TICKET: []})
        page = root / PHASES_FOLDER / "p1.md"
        text = page.read_text(encoding="utf-8")
        page.write_text(text.replace("| Where | Done |", f"| {where} | Done |"), encoding="utf-8")

    def _judge(self, claims: TicketClaims, task_id: str, entries: List[str]) -> List[ClaimJudgement]:
        return asyncio.run(claims.judge(task_id, entries))

    def _claim_events(self, progress: TicketProgressFile) -> List[str]:
        return [event for event in progress.events() if " claimed " in event]

    def _event(self, judgement: ClaimJudgement) -> str:
        return TicketClaims.CLAIM_EVENT.format(
            task=judgement.proof.claim.task,
            path=judgement.proof.claim.file,
            outcome=judgement.proof.outcome.value,
            decision=judgement.decision.value,
        )

    @pytest.mark.parametrize("areas", [["src/"], ["docs/", "src/helper.py"]])
    def test_a_proved_unowned_file_inside_the_areas_is_given_to_the_blocked_task(
        self, tmp_path: Path, areas: List[str]
    ) -> None:
        _, claims, integration, recorder, _ = self._build(tmp_path, areas=areas)

        judgements = self._judge(claims, "K02", [self.CLAIM])
        claims.give(judgements[0])

        assert [(judgement.decision, judgement.owner) for judgement in judgements] == [(ClaimDecision.GIVE, "K02")]
        assert not judgements[0].stops
        assert self.UNOWNED in integration.ownership["K02"]
        journal = recorder.journal()
        assert journal is not None
        assert self.UNOWNED in journal.own_files

    def test_giving_a_file_inside_the_areas_leaves_the_plan_unchanged_and_approved(self, tmp_path: Path) -> None:
        root, claims, _, _, _ = self._build(tmp_path, areas=["src/"])
        plan = TicketPlanFile(root / "docs" / "tickets" / TICKET)
        before = plan.path.read_bytes()

        claims.give(self._judge(claims, "K02", [self.CLAIM])[0])

        assert plan.path.read_bytes() == before
        assert plan.approved_line() in plan.path.read_text(encoding="utf-8")

    def test_each_judgement_writes_one_event_that_names_the_task_and_the_file(self, tmp_path: Path) -> None:
        _, claims, _, _, progress = self._build(tmp_path, areas=["src/"])

        judgements = self._judge(claims, "K02", [self.CLAIM, "src/other.py: tests/test_app.py::test_app fails"])

        events = self._claim_events(progress)
        assert len(events) == 2
        for event, judgement, path in zip(events, judgements, [self.UNOWNED, "src/other.py"], strict=True):
            assert "K02" in event
            assert path in event
            assert self._event(judgement) in event

    def test_a_claim_judged_again_on_a_second_round_writes_its_event_again(self, tmp_path: Path) -> None:
        _, claims, _, _, progress = self._build(tmp_path, areas=["src/"])
        first = self._judge(claims, "K02", [self.CLAIM])
        claims.next_round()

        second = self._judge(claims, "K02", [self.CLAIM])

        events = self._claim_events(progress)
        assert len(events) == 2
        assert self._event(first[0]) in events[0]
        assert self._event(second[0]) in events[1]

    @pytest.mark.parametrize("areas", [["docs/"], ["src/k02.py", "tests/"], []])
    def test_a_proved_unowned_file_outside_the_areas_stops_the_run_and_is_not_given(
        self, tmp_path: Path, areas: List[str]
    ) -> None:
        _, claims, integration, recorder, progress = self._build(tmp_path, areas=areas)

        judgements = self._judge(claims, "K02", [self.CLAIM])
        claims.give(judgements[0])

        assert [judgement.decision for judgement in judgements] == [ClaimDecision.STOP_OUTSIDE]
        assert judgements[0].stops
        assert judgements[0].owner is None
        assert judgements[0].reason == self.OUTSIDE_REASON
        assert self.UNOWNED not in integration.ownership["K02"]
        journal = recorder.journal()
        assert journal is not None
        assert self.UNOWNED not in journal.own_files
        events = self._claim_events(progress)
        assert len(events) == 1
        assert self._event(judgements[0]) in events[0]

    def test_without_areas_those_of_the_roadmap_row_of_the_ticket_are_read_when_judging(self, tmp_path: Path) -> None:
        root, claims, _, _, _ = self._build(tmp_path)
        self._roadmap(root, "The `src/` folder and `mkdocs.yml`")
        assert claims.areas is None

        judgements = self._judge(claims, "K02", [self.CLAIM])

        assert claims.areas == ["mkdocs.yml", "src/"]
        assert [(judgement.decision, judgement.owner) for judgement in judgements] == [(ClaimDecision.GIVE, "K02")]

    def test_a_file_outside_the_areas_of_the_roadmap_row_stops_the_run(self, tmp_path: Path) -> None:
        root, claims, _, _, _ = self._build(tmp_path)
        self._roadmap(root, "`docs/`")

        judgements = self._judge(claims, "K02", [self.CLAIM])

        assert [judgement.decision for judgement in judgements] == [ClaimDecision.STOP_OUTSIDE]
        assert judgements[0].reason == self.OUTSIDE_REASON

    def test_the_areas_of_the_roadmap_row_are_read_once(self, tmp_path: Path) -> None:
        root, claims, _, _, _ = self._build(tmp_path)
        self._roadmap(root, "`src/`")
        self._judge(claims, "K02", [self.CLAIM])
        self._roadmap(root, "`docs/`")
        claims.next_round()

        judgements = self._judge(claims, "K02", [self.CLAIM])

        assert claims.areas == ["src/"]
        assert [judgement.decision for judgement in judgements] == [ClaimDecision.GIVE]

    def test_the_areas_given_win_over_the_roadmap_row(self, tmp_path: Path) -> None:
        root, claims, _, _, _ = self._build(tmp_path, areas=["docs/"])
        self._roadmap(root, "`src/`")

        judgements = self._judge(claims, "K02", [self.CLAIM])

        assert claims.areas == ["docs/"]
        assert [judgement.decision for judgement in judgements] == [ClaimDecision.STOP_OUTSIDE]

    def test_with_no_roadmap_row_every_proved_unowned_file_stops_the_run(self, tmp_path: Path) -> None:
        _, claims, _, _, _ = self._build(tmp_path)

        judgements = self._judge(claims, "K02", [self.CLAIM, "docs/page.md: tests/test_app.py::test_app fails"])

        assert claims.areas == []
        assert [judgement.decision for judgement in judgements] == [ClaimDecision.STOP_OUTSIDE] * 2

    @pytest.mark.parametrize("areas", [["src/"], ["docs/"], []])
    def test_an_owned_file_is_fixed_by_its_owner_whatever_the_areas(self, tmp_path: Path, areas: List[str]) -> None:
        _, claims, _, _, _ = self._build(tmp_path, areas=areas)

        judgements = self._judge(claims, "K02", ["src/k01.py: add a function"])

        assert [(judgement.decision, judgement.owner) for judgement in judgements] == [(ClaimDecision.FIX, "K01")]

    @pytest.mark.parametrize("areas", [["src/"], ["docs/"], []])
    def test_a_source_file_claimed_by_a_test_writer_goes_to_its_coding_task_whatever_the_areas(
        self, tmp_path: Path, areas: List[str]
    ) -> None:
        tasks = [
            a_task("K01", agent="test-writer", files=["tests/test_new.py"]),
            a_task("K02", agent="implementer", depends_on=["K01"], files=["src/k02.py"]),
        ]
        _, claims, _, _, _ = self._build(tmp_path, areas=areas, tasks=tasks)

        judgements = self._judge(claims, "K01", [self.CLAIM])

        assert [(judgement.decision, judgement.owner) for judgement in judgements] == [(ClaimDecision.GIVE, "K02")]

    @pytest.mark.parametrize("areas", [["src/"], ["docs/"]])
    def test_a_file_changed_on_the_development_branch_stops_for_a_rebuild_whatever_the_areas(
        self, tmp_path: Path, areas: List[str]
    ) -> None:
        root, claims, _, _, _ = self._build(tmp_path, areas=areas)
        branch = a_config().git.development_branch
        started = git(root, "rev-parse", "--abbrev-ref", "HEAD")
        git(root, "checkout", "-q", "-b", branch)
        (root / self.UNOWNED).write_text("fixed\n", encoding="utf-8")
        git(root, "add", self.UNOWNED)
        git(root, "commit", "-q", "-m", "Fix the helper")
        git(root, "checkout", "-q", started)

        judgements = self._judge(claims, "K02", [self.CLAIM])

        assert [judgement.decision for judgement in judgements] == [ClaimDecision.STOP_REBUILD]
