from __future__ import annotations

# Standard library imports
import asyncio
import hashlib
import json
import re
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.graph.exception import SEGraphError
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.module.board.watch.enums import RoundGate
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.module.board.babysit.plan.plan import FixPlanGate
from hscaffold.module.board.watch.exception import SEWatchRoundHeld
from hscaffold.module.board.watch.fix.fix import FixRoundGate
from hscaffold.module.ticket.plan.arrangement.arrangement import PlanArrangement
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.core.git.sample_repository import SampleRepository
from tests.module.board.babysit.plan.stand_in_host import StandInHost
from tests.module.ticket.plan.helpers import a_task


class TestFixPlanGate:
    TICKET = "T1.01"
    ROUND = "T1.01-r20261231120005"

    def _git(self, root: Path, *arguments: str) -> str:
        done = subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True, text=True)
        return done.stdout.strip()

    def _project(self, folder: Path) -> Path:
        root = SampleRepository().create(folder)
        self._git(root, "checkout", "-q", "-B", "develop")
        self._git(root, "checkout", "-q", "-b", f"feature/{self.TICKET}")
        (root / "src" / "app.py").write_text("print('changed')\n", encoding="utf-8")
        (root / "tests" / "test_app.py").write_text("def test_app() -> None:\n    assert 1\n", encoding="utf-8")
        self._git(root, "commit", "-q", "-a", "-m", "Change the app")
        ticket = root / "docs" / "tickets" / self.TICKET
        ticket.mkdir(parents=True)
        tasks = [
            a_task("K01", agent="test-writer", files=["tests/test_old.py"]),
            a_task("K02", agent="implementer", depends_on=["K01"], files=["src/old.py"]),
        ]
        TicketPlanFile(ticket).write("A title", tasks)
        return root

    def _plan(self, root: Path) -> TicketPlanFile:
        return TicketPlanFile(root / "docs" / "tickets" / self.TICKET)

    def _comment(self, comment_id: str, path: str = "src/app.py") -> ReviewComment:
        return ReviewComment(
            id=comment_id,
            author="ana-martin",
            body="rename `cfg` to `config`",
            path=path,
            line=1,
            thread=comment_id,
            posted_at=datetime(2026, 12, 31, 11, tzinfo=UTC),
        )

    def _watch(self, root: Path, ticket: Optional[str] = TICKET) -> PullRequestWatch:
        comments = [
            {
                "id": comment_id,
                "author": "ana-martin",
                "allowed": True,
                "path": "src/app.py",
                "line": 1,
                "body-sha": hashlib.sha256(b"rename `cfg` to `config`").hexdigest(),
                "verdict": "simple",
            }
            for comment_id in ("101", "102")
        ]
        return PullRequestWatch.model_validate(
            {
                "number": 7,
                "url": "https://stand-in.example/pull/7",
                "ticket": ticket,
                "head": f"feature/{self.TICKET}",
                "base": "develop",
                "head-sha": self._git(root, "rev-parse", "HEAD"),
                "draft": False,
                "automerge": True,
                "checks": "success",
                "review": "changes-requested",
                "merge": "will-merge",
                "comments": comments,
                "read-at": datetime(2026, 12, 31, 12, 0, 5, tzinfo=UTC),
            }
        )

    def _break_dependency(self, plan: TicketPlanFile) -> str:
        data = [task.model_dump(mode="json", by_alias=True) for task in plan.tasks()]
        data[1]["depends-on"] = ["K09"]
        block = json.dumps(data, indent=2)
        text = plan.path.read_text(encoding="utf-8")
        broken = re.sub(r"```json\n.*?\n```", lambda _: f"```json\n{block}\n```", text, flags=re.DOTALL)
        plan.path.write_text(broken, encoding="utf-8")
        return broken

    def test_the_gate_is_a_fix_round_gate(self, tmp_path: Path) -> None:
        assert isinstance(FixPlanGate(tmp_path, StandInHost(tmp_path)), FixRoundGate)

    def test_a_round_is_opened_at_the_plan_approval_gate(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        host = StandInHost(root, [self._comment("101")])
        opened = asyncio.run(FixPlanGate(root, host).open_round(self._watch(root), ["101"]))
        assert opened.id == self.ROUND
        assert opened.comments == ["101"]
        assert opened.gate is RoundGate.PLAN_APPROVAL
        assert host.reads == [7]

    def test_the_plan_of_the_given_comments_only_is_written_and_awaits_approval(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        host = StandInHost(root, [self._comment("101"), self._comment("999", "src/unasked.py")])
        asyncio.run(FixPlanGate(root, host).open_round(self._watch(root), ["101"]))
        plan = self._plan(root)
        added = plan.tasks()[2:]
        assert [task.id for task in added] == ["K03", "K04"]
        assert all(task.title.startswith(self.ROUND) and "101" in task.title for task in added)
        assert "src/app.py" in added[1].files
        assert all("src/unasked.py" not in task.files for task in added)
        assert not plan.approved()

    def test_opening_a_round_writes_nothing_to_the_host(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        host = StandInHost(root, [self._comment("101")])
        asyncio.run(FixPlanGate(root, host).open_round(self._watch(root), ["101"]))
        assert host.writes == []

    def test_a_plan_the_check_refuses_holds_the_round_with_the_message_of_the_check(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        plan = self._plan(root)
        before = self._break_dependency(plan)
        with pytest.raises(SEGraphError) as check:
            PlanArrangement().waves(plan.tasks())
        host = StandInHost(root, [self._comment("101")])
        with pytest.raises(SEWatchRoundHeld) as held:
            asyncio.run(FixPlanGate(root, host).open_round(self._watch(root), ["101"]))
        assert check.value.cause in held.value.cause
        assert plan.path.read_text(encoding="utf-8") == before
        assert host.writes == []

    @pytest.mark.parametrize(
        ("ticket", "asked", "degraded"),
        [
            (None, ["101"], False),
            (TICKET, [], False),
            (TICKET, ["101"], True),
        ],
        ids=["no-ticket", "no-comment", "host-degrades"],
    )
    def test_a_round_that_cannot_be_planned_is_held_and_writes_nothing(
        self, tmp_path: Path, ticket: Optional[str], asked: List[str], degraded: bool
    ) -> None:
        root = self._project(tmp_path)
        before = self._plan(root).path.read_text(encoding="utf-8")
        host = StandInHost(root, [self._comment("101")], degraded=degraded)
        with pytest.raises(SEWatchRoundHeld):
            asyncio.run(FixPlanGate(root, host).open_round(self._watch(root, ticket), asked))
        assert self._plan(root).path.read_text(encoding="utf-8") == before
        assert host.writes == []
