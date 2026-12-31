from __future__ import annotations

# Standard library imports
import asyncio
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.orchestrator.notify.notify import Notifier
from hscaffold.model.core.config.orchestrator.notify.config import OrchestratorNotifyConfig
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.module.board.claim.enums import ClaimVerification
from hscaffold.model.module.board.claim.record.record import ClaimRecord
from hscaffold.model.module.board.claim.register.register import ClaimRegister
from hscaffold.model.module.board.watch.answer.answer import GateAnswer
from hscaffold.model.module.board.watch.comment.comment import WatchedComment
from hscaffold.model.module.board.watch.enums import CommentOutcome, GateDecision, RoundGate
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.module.board.babysit.answer.answer import RoundAnswers
from hscaffold.module.board.babysit.approval.approval import RoundApproval
from hscaffold.module.board.babysit.babysit import BoardBabysit
from hscaffold.module.board.babysit.bound.bound import FixDiffMeasure
from hscaffold.module.board.babysit.clean.clean import RoundWorktrees
from hscaffold.module.board.babysit.gate.gate import TicketGates
from hscaffold.module.board.babysit.notice.notice import RoundNotices
from hscaffold.module.board.babysit.plan.writer.writer import FixPlanWriter
from hscaffold.module.board.babysit.qa.qa import RoundQa
from hscaffold.module.board.babysit.round.round import FixRounds
from hscaffold.module.board.claim.file.file import ClaimFile
from hscaffold.module.board.watch.catalog.catalog import BoardWatchCatalogSection
from hscaffold.module.board.watch.store.store import PullRequestWatchFile
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.core.git.sample_repository import SampleRepository
from tests.e2e.board.babysit.fake.agent import AgentBuild
from tests.e2e.board.babysit.fake.host import RecordingHost
from tests.e2e.board.babysit.fake.lookup import HostLookup
from tests.e2e.board.babysit.fake.push import BarePush
from tests.module.board.watch.watch.fake.classifier import ScriptedClassifier
from tests.module.board.watch.watch.fake.sink import RecordingSink
from tests.module.board.watch.watch.helpers import RESERVED, a_comment, a_pull, git, serve

NOW = datetime(2026, 12, 1, 12, 0, 0, tzinfo=UTC)
TOKEN = "ghp_SampleTokenThatNoFileMayHold0123456789"
STEPS = 6
TICKETS = ("T9.01", "T9.02")
BASE = {"src/app.py": "print('app')\n", "src/util.py": "print('util')\n", "src/other.py": "print('other')\n"}
CHANGED = {"T9.01": ("src/app.py", "src/util.py"), "T9.02": ("src/other.py",)}
FIXES = {ticket: {name: f"{BASE[name]}name = 1\n" for name in names} for ticket, names in CHANGED.items()}
# The host's address is a closed local port: the account of an approver is then the Git user, with no network.
HARNESS_YAML = """\
project:
  name: demo
languages: [python]
git:
  host: github
  site: http://127.0.0.1:9
project-management:
  tool: none
ai-tools:
  - {id: claude-code, scope: project}
modules:
  tickets: true
  specs: true
  board: true
team:
  people:
    - {id: ada, name: Ada Byron, git-account: fake-person, email: sample@example.com, roles: [developer]}
    - {id: ben, name: Ben Stone, git-account: ben-stone, roles: [developer]}
  roles:
    - {name: developer}
  approvers:
    plan: [developer]
    push: [developer]
    release: [developer]
board:
  watch:
    max-comments: 5
    max-files: 2
    max-lines: 20
"""


class ScriptedApproval(RoundApproval):
    """The person at the terminal: it records each question and answers from a map, ``waiting`` by default."""

    def __init__(self) -> None:
        super().__init__(TerminalConsole())
        self.decisions: Dict[Tuple[RoundGate, int], GateDecision] = {}
        self.asks: List[Tuple[RoundGate, List[int]]] = []

    def ask(self, gate: RoundGate, watches: Sequence[PullRequestWatch]) -> List[GateAnswer]:
        if watches:
            self.asks.append((gate, [watch.number for watch in watches]))
        return [
            GateAnswer(number=watch.number, decision=self.decisions.get((gate, watch.number), GateDecision.WAITING))
            for watch in watches
        ]


def a_ticket_plan(root: Path, ticket: str) -> None:
    """Write the approved plan of a finished ticket: a tests task, then the code task that built its files."""
    tasks = [
        PlanTask(
            id="K01",
            title="Tests of the change",
            agent="test-writer",
            depends_on=[],
            files=[f"tests/test_{ticket.replace('.', '_').lower()}.py"],
            brief="Write the tests.",
            done_when="The tests load.",
            interface="The function main.",
        ),
        PlanTask(
            id="K02",
            title="The change",
            agent="implementer",
            depends_on=["K01"],
            files=list(CHANGED[ticket]),
            brief="Make the change.",
            done_when="The tests pass.",
        ),
    ]
    plan = TicketPlanFile(root / "docs" / "tickets" / ticket)
    plan.folder.mkdir(parents=True, exist_ok=True)
    plan.write("Sample", tasks)
    plan.approve()


def a_project(folder: Path) -> Tuple[Path, Dict[str, str]]:
    """A repository on ``develop`` with a bare remote, two ticket branches, their plans and Ada's claims."""
    root = SampleRepository().create(folder)
    git(root, "checkout", "-q", "-B", "develop")
    (root / "harness.yaml").write_text(HARNESS_YAML, encoding="utf-8")
    for name, content in BASE.items():
        (root / name).write_text(content, encoding="utf-8", newline="\n")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "Configure the harness")
    remote = folder / "remote.git"
    git(folder, "init", "-q", "--bare", str(remote))
    git(root, "remote", "add", "origin", str(remote))
    git(root, "push", "-q", "origin", "develop")
    heads: Dict[str, str] = {}
    for ticket in TICKETS:
        branch = f"feature/{ticket}"
        git(root, "checkout", "-q", "-b", branch, "develop")
        for name in CHANGED[ticket]:
            (root / name).write_text(f"{BASE[name]}print('{ticket}')\n", encoding="utf-8", newline="\n")
        git(root, "commit", "-q", "-a", "-m", f"{ticket}: the change")
        git(root, "push", "-q", "origin", branch)
        heads[branch] = git(root, "rev-parse", "HEAD")
        git(root, "checkout", "-q", "develop")
    claims = [
        ClaimRecord(
            ticket=ticket,
            person="ada",
            verified=ClaimVerification.STATED,
            claimed_at=NOW - timedelta(days=1),
            last_activity_at=NOW - timedelta(days=1),
        )
        for ticket in TICKETS
    ]
    ClaimFile(root).write(ClaimRegister(claims=claims))
    for ticket in TICKETS:
        a_ticket_plan(root, ticket)
    return root, heads


def a_classifier(root: Path) -> ScriptedClassifier:
    return ScriptedClassifier(HarnessConfigFile().load(root / "harness.yaml"), root)


def a_first_pull(host: RecordingHost, heads: Dict[str, str], body: str = "Add a full stop.") -> None:
    """Serve pull request 1 of T9.01 with two comments, on two files."""
    serve(host, a_pull(1, heads), a_comment("c1"), a_comment("c2", body, path="src/util.py"))


def a_second_pull(host: RecordingHost, heads: Dict[str, str]) -> None:
    """Serve pull request 2 of T9.02 with one comment."""
    serve(host, a_pull(2, heads, "feature/T9.02"), a_comment("c3", path="src/other.py"))


def a_babysit(
    root: Path,
    host: RecordingHost,
    classifier: ScriptedClassifier,
    build: AgentBuild,
    qa: RoundQa,
    pusher: BarePush,
    approval: ScriptedApproval,
    now: datetime = NOW,
) -> BoardBabysit:
    store = PullRequestWatchFile(root)
    sink = RecordingSink()
    notify = OrchestratorNotifyConfig(sinks=[sink.config])
    rounds = FixRounds(
        root,
        store,
        TicketGates(root),
        FixPlanWriter(root),
        build,
        FixDiffMeasure(root),
        qa,
        pusher,
        RoundAnswers(host, BoardWatchCatalogSection().read()),
        approval,
        RoundNotices(root, "demo", notify, notifier=Notifier(root, notify, sinks=[sink])),
        RoundWorktrees(root),
    )
    return BoardBabysit(
        root, lookup=HostLookup(host), store=store, classifier=classifier, rounds=rounds, clock=lambda: now
    )


def babysit(command: BoardBabysit) -> ExitCode:
    return asyncio.run(command.babysit())


def settle(run: Callable[[], ExitCode], times: int = STEPS) -> None:
    """Run the schedule several times, however many steps one run takes."""
    for _ in range(times):
        run()


def until(run: Callable[[], ExitCode], reached: Callable[[], bool]) -> None:
    for _ in range(STEPS):
        run()
        if reached():
            return
    raise AssertionError(f"Not reached after {STEPS} runs.")


def the_watch(root: Path, number: int = 1) -> PullRequestWatch:
    found = PullRequestWatchFile(root).read(number)
    assert found is not None
    return found


def gate_of(root: Path, number: int = 1) -> Optional[RoundGate]:
    found = the_watch(root, number).round
    return found.gate if found else None


def comments_of(root: Path, number: int = 1) -> List[WatchedComment]:
    return [comment for comment in the_watch(root, number).comments if comment.id.startswith("c")]


def outcomes(root: Path, number: int = 1) -> List[CommentOutcome]:
    return [comment.outcome for comment in comments_of(root, number)]


def answered(root: Path, number: int = 1) -> bool:
    return set(outcomes(root, number)) == {CommentOutcome.ANSWERED}


def the_plan(root: Path, ticket: str = "T9.01") -> TicketPlanFile:
    return TicketPlanFile(root / "docs" / "tickets" / ticket)


def approve_plan(root: Path, ticket: str = "T9.01") -> None:
    """What ``tickets-approve`` leaves: the person's approval on the plan's first line."""
    the_plan(root, ticket).approve()


def approve_push(root: Path, ticket: str = "T9.01") -> None:
    """What the person writes after reviewing the code."""
    plan = the_plan(root, ticket)
    plan.write_push(plan.push_approved_line())


def writes(host: RecordingHost) -> List[Tuple[str, str]]:
    return [call for call in host.calls if call[0] in RESERVED]


def remote_head(root: Path, ticket: str = "T9.01") -> str:
    return git(root, "ls-remote", "origin", f"refs/heads/feature/{ticket}").split()[0]


def worktrees(root: Path) -> List[str]:
    return [line for line in git(root, "worktree", "list", "--porcelain").splitlines() if line.startswith("worktree ")]
