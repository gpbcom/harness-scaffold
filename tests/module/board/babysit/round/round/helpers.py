from __future__ import annotations

# Standard library imports
import asyncio
from datetime import UTC, datetime
from pathlib import Path
from typing import List, Optional

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.engine.orchestrator.notify.notify import Notifier
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.orchestrator.notify.config import OrchestratorNotifyConfig
from hscaffold.model.module.board.watch.enums import CommentOutcome, RoundGate
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.module.board.babysit.answer.answer import RoundAnswers
from hscaffold.module.board.babysit.bound.bound import FixDiffMeasure
from hscaffold.module.board.babysit.notice.notice import RoundNotices
from hscaffold.module.board.babysit.plan.writer.writer import FixPlanWriter
from hscaffold.module.board.babysit.round.round import FixRounds
from hscaffold.module.board.watch.store.store import PullRequestWatchFile
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.core.git.sample_repository import SampleRepository
from tests.module.board.babysit.answer.stand_in_host import AnswerHost
from tests.module.board.babysit.round.round.fake.approval import ApprovalRecorder
from tests.module.board.babysit.round.round.fake.build import BuildRecorder
from tests.module.board.babysit.round.round.fake.clean.recorder import WorktreesRecorder
from tests.module.board.babysit.round.round.fake.gates import GatesRecorder
from tests.module.board.babysit.round.round.fake.push import PushRecorder
from tests.module.board.babysit.round.round.fake.qa import QaRecorder
from tests.module.board.watch.watch.fake.sink import RecordingSink
from tests.module.board.watch.watch.helpers import HARNESS_YAML, catalog
from tests.module.ticket.plan.helpers import a_task

TICKET = "T1.01"
OTHER_TICKET = "T1.02"
ROUND = "T1.01-r1"
COMMENTS = ["c1", "c2"]
PATHS = ["src/app.py", "tests/test_app.py"]


def a_root(folder: Path) -> Path:
    """A repository with a configuration and, for two tickets, a plan that holds the fix tasks of their round."""
    root = SampleRepository().create(folder)
    (root / "harness.yaml").write_text(HARNESS_YAML, encoding="utf-8")
    for ticket in (TICKET, OTHER_TICKET):
        plan = root / "docs" / "tickets" / ticket
        plan.mkdir(parents=True)
        title = f"{ticket}-r1: answer the comment c1"
        tasks = [
            a_task("K01", agent="test-writer", files=["tests/test_app.py"], title=title),
            a_task("K02", agent="implementer", depends_on=["K01"], files=["src/app.py"], title=title),
        ]
        TicketPlanFile(plan).write("A title", tasks)
    return root


def the_config(root: Path) -> HarnessConfig:
    return HarnessConfigFile().load(root / "harness.yaml")


def a_watch(
    gate: Optional[RoundGate] = RoundGate.PLAN_APPROVAL,
    number: int = 7,
    ticket: Optional[str] = TICKET,
    outcome: CommentOutcome = CommentOutcome.PLANNED,
) -> PullRequestWatch:
    comments = [
        {
            "id": comment_id,
            "author": "ben-stone",
            "allowed": True,
            "body-sha": "b" * 64,
            "verdict": "simple",
            "outcome": outcome.value,
        }
        for comment_id in COMMENTS
    ]
    opened = None
    if gate is not None:
        opened = {"id": f"{ticket or TICKET}-r1", "comments": COMMENTS, "gate": gate.value}
    return PullRequestWatch.model_validate(
        {
            "number": number,
            "url": f"https://host.example/pull/{number}",
            "ticket": ticket,
            "head": f"feature/{ticket or TICKET}",
            "base": "develop",
            "head-sha": "a" * 40,
            "draft": False,
            "automerge": True,
            "checks": "success",
            "review": "changes-requested",
            "merge": "waits-for-approval",
            "comments": comments,
            "round": opened,
            "read-at": datetime(2026, 12, 1, tzinfo=UTC),
        }
    )


def rounds_of(
    root: Path,
    host: AnswerHost,
    sink: RecordingSink,
    gates: GatesRecorder,
    build: BuildRecorder,
    qa: QaRecorder,
    pusher: PushRecorder,
    approval: ApprovalRecorder,
    worktrees: WorktreesRecorder,
) -> FixRounds:
    notify = OrchestratorNotifyConfig(sinks=[sink.config])
    notices = RoundNotices(root, "demo", notify, notifier=Notifier(root, notify, sinks=[sink]))
    return FixRounds(
        root,
        PullRequestWatchFile(root),
        gates,
        FixPlanWriter(root),
        build,
        FixDiffMeasure(root),
        qa,
        pusher,
        RoundAnswers(host, catalog()),
        approval,
        notices,
        worktrees,
    )


def store(root: Path, *watches: PullRequestWatch) -> None:
    for watch in watches:
        PullRequestWatchFile(root).write(watch)


def stored(root: Path, number: int = 7) -> PullRequestWatch:
    found = PullRequestWatchFile(root).read(number)
    assert found is not None
    return found


def advance(rounds: FixRounds, root: Path) -> List[str]:
    return asyncio.run(rounds.advance(the_config(root)))
