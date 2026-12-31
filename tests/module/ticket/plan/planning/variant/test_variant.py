from __future__ import annotations

# Standard library imports
import re
from asyncio import run
from datetime import UTC, datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.board.claim.enums import ClaimVerification
from hscaffold.model.module.board.claim.record.record import ClaimRecord
from hscaffold.module.board.claim.file.file import ClaimFile
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.plan.planning import TicketPlanning
from hscaffold.module.ticket.plan.variant.eligibility.eligibility import PersonalVariantEligibility
from hscaffold.module.ticket.plan.variant.exception import SEPersonalVariantRefused
from hscaffold.module.ticket.plan.variant.variant import PersonalVariantResolver
from tests.module.ticket.assignee.helpers import console
from tests.module.ticket.plan.planning.helpers import (
    TICKET,
    adapter,
    an_answer,
    project,
    prompts,
    valid_tasks,
)


class TestTicketPlanningVariant:
    PERSON = "ana"
    ADDITION = "Prefer small functions in my own tickets."
    HEADING = "Personal additions to this brief:"
    NONE_LINE = "**Personal variant:** no personal variant"
    HEAD_LINE = re.compile(r"\*\*Personal variant:\*\* (\d+) parts? \(variant sha256:[0-9a-f]{64}\)")
    OVERRIDE_LINE = re.compile(r"- override `agents/planner\.md` sha256:[0-9a-f]{64}")
    WORKFLOW_LINE = re.compile(r"- workflow `mine` version 1 sha256:[0-9a-f]{64}")

    def _root(self, tmp_path: Path) -> Path:
        root = tmp_path / "project"
        project(root)
        moment = datetime(2026, 12, 1, 9, 0, tzinfo=UTC)
        record = ClaimRecord(
            ticket=TICKET,
            person=self.PERSON,
            verified=ClaimVerification.HOST_CREDENTIAL,
            claimed_at=moment,
            last_activity_at=moment,
        )
        claims = ClaimFile(root)
        claims.write(claims.read().with_claim(record))
        return root

    def _method(self, tmp_path: Path, workflow: Optional[str] = None, brief: bool = False) -> Dict[str, JsonValue]:
        folder = tmp_path / "personal"
        folder.mkdir(exist_ok=True)
        method: Dict[str, JsonValue] = {"overrides-dir": str(folder)}
        if brief:
            (folder / "agents").mkdir(exist_ok=True)
            (folder / "agents" / "planner.md").write_text(self.ADDITION + "\n", encoding="utf-8")
        if workflow is not None:
            method["workflow"] = workflow
        return method

    def _pack(self, tmp_path: Path, code_review: bool = True) -> None:
        steps: List[Dict[str, JsonValue]] = [
            {"name": "plan", "kind": "run-agent", "agent-kind": "planner", "tier": "strong"},
            {"name": "plan-approval", "kind": "stop-for-person"},
            {"name": "start-gate", "kind": "run-gate"},
            {"name": "implement", "kind": "run-agent", "agent-kind": "implementer"},
            {"name": "integrate", "kind": "integrate-handoffs"},
            {"name": "done-check", "kind": "run-gate"},
        ]
        if code_review:
            steps.append({"name": "code-review", "kind": "stop-for-person"})
        steps.append({"name": "finish", "kind": "commit-and-publish"})
        packs = tmp_path / "personal" / "packs"
        packs.mkdir(parents=True, exist_ok=True)
        pack = {"name": "mine", "version": "1", "engine": ">=0.1", "steps": steps}
        (packs / "mine.yaml").write_text(yaml.safe_dump(pack), encoding="utf-8")

    def _flow(
        self,
        tmp_path: Path,
        root: Path,
        method: Optional[Dict[str, JsonValue]],
        environment: Optional[Dict[str, str]] = None,
    ) -> TicketPlanning:
        home = tmp_path / "home"
        settings = PersonalSettingsFile(home=home, environment={})
        data: Dict[str, JsonValue] = {"team": {"me": self.PERSON}}
        if method is not None:
            data["method"] = method
        settings.path().parent.mkdir(parents=True, exist_ok=True)
        settings.path().write_text(yaml.safe_dump(data), encoding="utf-8")
        eligibility = PersonalVariantEligibility(
            root,
            settings=settings,
            claims=ClaimFile(root),
            environment=environment if environment is not None else {},
        )
        variants = PersonalVariantResolver(root, settings=settings, eligibility=eligibility, home=home)
        tool = adapter(root, "log", [an_answer(valid_tasks())])
        return TicketPlanning(root, console=console([]), adapter=tool, variants=variants)

    def _lines(self, root: Path) -> List[str]:
        return (root / "docs" / "tickets" / TICKET / "PLAN.md").read_text(encoding="utf-8").splitlines()

    def _plan_file(self, root: Path) -> TicketPlanFile:
        return TicketPlanFile(root / "docs" / "tickets" / TICKET)

    def test_a_variant_that_applies_reaches_the_planner_and_is_listed_in_the_plan(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        flow = self._flow(tmp_path, root, self._method(tmp_path, brief=True))

        assert run(flow.plan(TICKET)) == ExitCode.SUCCESS

        [prompt] = prompts(root, "log", "planner")
        assert self.HEADING in prompt
        assert self.ADDITION in prompt
        lines = self._lines(root)
        heads = [match for match in map(self.HEAD_LINE.fullmatch, lines) if match]
        assert [match.group(1) for match in heads] == ["1"]
        assert any(self.OVERRIDE_LINE.fullmatch(line) for line in lines)
        assert self.NONE_LINE not in lines

    @pytest.mark.parametrize(("named", "recorded"), [(None, ("mine", "1")), ("quick", ("quick", "1"))])
    def test_the_personal_workflow_pack_is_used_unless_another_is_named(
        self, tmp_path: Path, named: Optional[str], recorded: Tuple[str, str]
    ) -> None:
        root = self._root(tmp_path)
        method = self._method(tmp_path, workflow="mine")
        self._pack(tmp_path)
        flow = self._flow(tmp_path, root, method)

        assert run(flow.plan(TICKET, named)) == ExitCode.SUCCESS

        assert self._plan_file(root).workflow() == recorded
        if named is None:
            assert any(self.WORKFLOW_LINE.fullmatch(line) for line in self._lines(root))

    @pytest.mark.parametrize("environment", [{"CI": "true"}, {"HSCAFFOLD_SCHEDULED": "1"}])
    def test_a_run_where_no_variant_applies_says_so_and_adds_nothing(
        self, tmp_path: Path, environment: Dict[str, str]
    ) -> None:
        root = self._root(tmp_path)
        method = self._method(tmp_path, workflow="mine", brief=True)
        self._pack(tmp_path)
        flow = self._flow(tmp_path, root, method, environment)

        assert run(flow.plan(TICKET)) == ExitCode.SUCCESS

        [prompt] = prompts(root, "log", "planner")
        assert self.HEADING not in prompt
        assert self.ADDITION not in prompt
        assert self.NONE_LINE in self._lines(root)
        assert self._plan_file(root).workflow() is None

    def test_a_personal_pack_without_the_code_review_is_refused_before_the_planner_is_asked(
        self, tmp_path: Path
    ) -> None:
        root = self._root(tmp_path)
        method = self._method(tmp_path, workflow="mine", brief=True)
        self._pack(tmp_path, code_review=False)
        flow = self._flow(tmp_path, root, method)

        with pytest.raises(SEPersonalVariantRefused):
            run(flow.plan(TICKET))

        folder = root / "docs" / "tickets" / TICKET
        assert not (folder / "PLAN.md").exists()
        assert not (folder / "PROGRESS.md").exists()
        assert not (folder / "tests-evidences" / "planner-facts.md").exists()
        assert prompts(root, "log", "planner") == []

    def test_with_no_personal_settings_the_plan_is_the_one_of_today_with_the_none_line(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        flow = self._flow(tmp_path, root, None)

        assert run(flow.plan(TICKET)) == ExitCode.SUCCESS

        plan = self._plan_file(root)
        lines = self._lines(root)
        head = lines[: lines.index(TicketPlanFile.VIEW_START)]
        title = "Sample ticket"
        assert head[0] == plan.awaiting_line()
        assert head[2].endswith(f"Plan of {TICKET}: {title}")
        assert head[3:] == ["", self.NONE_LINE, ""]
        assert plan.workflow() is None
        assert [task.id for task in plan.tasks()] == ["K01", "K02", "K03"]
        [prompt] = prompts(root, "log", "planner")
        assert self.HEADING not in prompt
