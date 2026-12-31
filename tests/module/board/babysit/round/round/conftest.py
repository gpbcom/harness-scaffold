from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.module.board.babysit.round.round import FixRounds
from tests.module.board.babysit.answer.stand_in_host import AnswerHost
from tests.module.board.babysit.round.round.fake.approval import ApprovalRecorder
from tests.module.board.babysit.round.round.fake.build import BuildRecorder
from tests.module.board.babysit.round.round.fake.clean.recorder import WorktreesRecorder
from tests.module.board.babysit.round.round.fake.gates import GatesRecorder
from tests.module.board.babysit.round.round.fake.push import PushRecorder
from tests.module.board.babysit.round.round.fake.qa import QaRecorder
from tests.module.board.babysit.round.round.helpers import COMMENTS, a_root, rounds_of
from tests.module.board.watch.watch.fake.sink import RecordingSink


@pytest.fixture(autouse=True)
def _private_environment(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    home = tmp_path / "home"
    home.mkdir()
    for name in ("HOME", "USERPROFILE", "APPDATA", "XDG_CONFIG_HOME"):
        monkeypatch.setenv(name, str(home))


@pytest.fixture
def root(tmp_path: Path) -> Path:
    return a_root(tmp_path)


@pytest.fixture
def host() -> AnswerHost:
    host = AnswerHost()
    for number in (7, 8):
        for comment_id in COMMENTS:
            host.add(number, comment_id, "Rename the variable.")
    return host


@pytest.fixture
def sink() -> RecordingSink:
    return RecordingSink()


@pytest.fixture
def gates(root: Path) -> GatesRecorder:
    return GatesRecorder(root)


@pytest.fixture
def build(root: Path) -> BuildRecorder:
    return BuildRecorder(root)


@pytest.fixture
def qa() -> QaRecorder:
    return QaRecorder()


@pytest.fixture
def pusher(root: Path, host: AnswerHost) -> PushRecorder:
    return PushRecorder(root, host)


@pytest.fixture
def approval() -> ApprovalRecorder:
    return ApprovalRecorder()


@pytest.fixture
def worktrees(root: Path) -> WorktreesRecorder:
    return WorktreesRecorder(root)


@pytest.fixture
def rounds(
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
    return rounds_of(root, host, sink, gates, build, qa, pusher, approval, worktrees)
