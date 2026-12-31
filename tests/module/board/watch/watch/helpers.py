from __future__ import annotations

import asyncio
import subprocess
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.orchestrator.notify.notify import Notifier
from hscaffold.model.core.config.orchestrator.notify.config import OrchestratorNotifyConfig
from hscaffold.model.extension.adapter.git.enums import CheckState
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun
from hscaffold.model.module.board.claim.enums import ClaimVerification
from hscaffold.model.module.board.claim.record.record import ClaimRecord
from hscaffold.model.module.board.claim.register.register import ClaimRegister
from hscaffold.model.module.board.watch.catalog.catalog import BoardWatchCatalog
from hscaffold.model.module.board.watch.catalog.enums import WatchReason
from hscaffold.model.module.board.watch.round.round import FixRound
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.module.board.claim.file.file import ClaimFile
from hscaffold.module.board.watch.catalog.catalog import BoardWatchCatalogSection
from hscaffold.module.board.watch.exception import SEWatchRoundHeld
from hscaffold.module.board.watch.fix.fix import FixRoundGate
from hscaffold.module.board.watch.notice.notice import WatchNotices
from hscaffold.module.board.watch.store.store import PullRequestWatchFile
from hscaffold.module.board.watch.watch import BoardWatch
from tests.core.git.sample_repository import SampleRepository
from tests.module.board.watch.watch.fake.classifier import ScriptedClassifier
from tests.module.board.watch.watch.fake.host import WatchHost
from tests.module.board.watch.watch.fake.lookup import HostLookup
from tests.module.board.watch.watch.fake.sink import RecordingSink

NOW = datetime(2026, 12, 1, 12, 0, 0, tzinfo=UTC)
LATER = NOW + timedelta(hours=2)
BEFORE = NOW - timedelta(days=1)
HELD_CAUSE = "The start rule holds this round."
RESERVED = frozenset(
    {
        "merge_pull_request",
        "push_branch",
        "delete_branch",
        "set_branch_protection",
        "start_workflow",
        "create_release",
        "label_pull_request",
        "ensure_label",
        "enable_automerge",
        "open_pull_request",
        "reply_to_comment",
        "create_issue",
        "close_milestone",
    }
)
HARNESS_YAML = """\
project:
  name: demo
languages: [python]
git:
  host: github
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
    - {id: ada, name: Ada Byron, git-account: fake-person, roles: [developer]}
    - {id: ben, name: Ben Stone, git-account: ben-stone, roles: [developer]}
    - {id: carol, name: Carol Gone, git-account: carol-gone, roles: [developer], active: false}
  roles:
    - {name: developer}
  approvers:
    plan: [developer]
    push: [developer]
    release: [developer]
board:
  watch:
    review-bots: [lint-bot]
    max-comments: 5
    max-files: 2
    max-lines: 20
"""
HEADS = ("feature/T9.01", "feature/T9.02", "feature/cleanup")


class HeldGate(FixRoundGate):
    """A gate that the start rule always refuses."""

    async def open_round(self, watch: PullRequestWatch, comments: Sequence[str]) -> FixRound:
        raise SEWatchRoundHeld(HELD_CAUSE, "Wait for the next round.")


def git(root: Path, *arguments: str) -> str:
    done = subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True, text=True)
    return done.stdout.strip()


def a_project(folder: Path) -> Tuple[Path, Dict[str, str]]:
    """A repository on ``develop`` with a branch for each pull request, and the person's claim on T9.01."""
    root = SampleRepository().create(folder)
    git(root, "checkout", "-q", "-B", "develop")
    (root / "harness.yaml").write_text(HARNESS_YAML, encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "Configure the harness")
    heads: Dict[str, str] = {}
    for branch in HEADS:
        git(root, "checkout", "-q", "-b", branch, "develop")
        (root / "src" / "app.py").write_text(f"print('{branch}')\n", encoding="utf-8")
        git(root, "commit", "-q", "-a", "-m", f"Change on {branch}")
        heads[branch] = git(root, "rev-parse", "HEAD")
    git(root, "checkout", "-q", "develop")
    claims = [
        ClaimRecord(
            ticket=ticket,
            person=person,
            verified=ClaimVerification.STATED,
            claimed_at=BEFORE,
            last_activity_at=BEFORE,
        )
        for ticket, person in (("T9.01", "ada"), ("T9.02", "ben"))
    ]
    ClaimFile(root).write(ClaimRegister(claims=claims))
    return root, heads


def a_pull(
    number: int,
    heads: Dict[str, str],
    head: str = "feature/T9.01",
    draft: bool = False,
    check: CheckState = CheckState.SUCCESS,
) -> PullRequest:
    return PullRequest(
        number=number,
        address=f"https://host.example/pull/{number}",
        head=head,
        base="develop",
        draft=draft,
        labels=["automerge"],
        checks=[CheckRun(name="ci", state=check)],
        head_commit=heads[head],
        mergeable=True,
    )


def a_comment(
    comment_id: str,
    body: str = "Rename the variable to name.",
    author: str = "ben-stone",
    path: str = "src/app.py",
    at: datetime = BEFORE,
    edited: bool = False,
) -> ReviewComment:
    return ReviewComment(
        id=comment_id,
        author=author,
        body=body,
        path=path,
        line=1,
        thread=comment_id,
        posted_at=BEFORE,
        edited=edited,
        changed_at=at if edited else None,
    )


def serve(host: WatchHost, pull: PullRequest, *comments: ReviewComment) -> None:
    host.pulls[pull.number] = pull
    host.comments[pull.number] = list(comments)


def a_board_watch(
    root: Path,
    host: WatchHost,
    classifier: ScriptedClassifier,
    sink: RecordingSink,
    now: datetime = NOW,
    gate: Optional[FixRoundGate] = None,
) -> BoardWatch:
    config = HarnessConfigFile().load(root / "harness.yaml")
    notify = OrchestratorNotifyConfig(sinks=[sink.config])
    notices = WatchNotices(root, config.project.name, notify, notifier=Notifier(root, notify, sinks=[sink]))
    return BoardWatch(
        root, lookup=HostLookup(host), classifier=classifier, gate=gate, notices=notices, clock=lambda: now
    )


def babysit(watch: BoardWatch) -> ExitCode:
    return asyncio.run(watch.babysit())


def the_watch(root: Path, number: int) -> PullRequestWatch:
    found = PullRequestWatchFile(root).read(number)
    assert found is not None
    return found


def watch_files(root: Path) -> Dict[str, bytes]:
    folder = PullRequestWatchFile(root).folder()
    return {path.name: path.read_bytes() for path in sorted(folder.iterdir())} if folder.is_dir() else {}


def catalog() -> BoardWatchCatalog:
    return BoardWatchCatalogSection().read()


def sentence(reason: WatchReason) -> str:
    return catalog().reason(reason)


def lines_of(output: str, start: str) -> List[str]:
    return [line for line in output.splitlines() if line.strip().startswith(start)]
