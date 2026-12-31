from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.board.watch.enums import RoundGate
from hscaffold.module.board.babysit.babysit import BoardBabysit
from hscaffold.module.board.watch.store.store import PullRequestWatchFile
from hscaffold.module.board.watch.watch import BoardWatch
from tests.module.board.babysit.answer.stand_in_host import AnswerHost
from tests.module.board.babysit.round.round.fake.approval import ApprovalRecorder
from tests.module.board.babysit.round.round.fake.build import BuildRecorder
from tests.module.board.babysit.round.round.fake.clean.recorder import WorktreesRecorder
from tests.module.board.babysit.round.round.fake.gates import GatesRecorder
from tests.module.board.babysit.round.round.fake.push import PushRecorder
from tests.module.board.babysit.round.round.fake.qa import QaRecorder
from tests.module.board.babysit.round.round.helpers import TICKET, a_root, a_watch, rounds_of, store, the_config
from tests.module.board.watch.watch.fake.classifier import ScriptedClassifier
from tests.module.board.watch.watch.fake.lookup import HostLookup
from tests.module.board.watch.watch.fake.sink import RecordingSink


class TestBoardBabysit:
    @pytest.fixture(autouse=True)
    def _private_environment(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        home = tmp_path / "home"
        home.mkdir()
        for name in ("HOME", "USERPROFILE", "APPDATA", "XDG_CONFIG_HOME"):
            monkeypatch.setenv(name, str(home))
        monkeypatch.setenv("NO_COLOR", "1")
        monkeypatch.setenv("COLUMNS", "10000")

    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        return a_root(tmp_path)

    def test_on_plain_git_it_says_there_is_no_pull_request(
        self, root: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        path = root / "harness.yaml"
        path.write_text(path.read_text(encoding="utf-8").replace("host: github", "host: plain"), encoding="utf-8")

        code = asyncio.run(BoardBabysit(root).babysit())

        assert code is ExitCode.SUCCESS
        assert BoardWatch.PLAIN in capsys.readouterr().out

    def test_a_round_whose_pull_request_closed_is_dropped(self, root: Path) -> None:
        host = AnswerHost()
        worktrees = WorktreesRecorder(root)
        build = BuildRecorder(root)
        rounds = rounds_of(
            root,
            host,
            RecordingSink(),
            GatesRecorder(root),
            build,
            QaRecorder(),
            PushRecorder(root, host),
            ApprovalRecorder(),
            worktrees,
        )
        store(root, a_watch(RoundGate.RUNNING))
        babysit = BoardBabysit(
            root,
            lookup=HostLookup(host),
            classifier=ScriptedClassifier(the_config(root), root),
            rounds=rounds,
        )

        code = asyncio.run(babysit.babysit())

        assert code is ExitCode.SUCCESS
        assert PullRequestWatchFile(root).read(7) is None
        assert worktrees.calls == [TICKET]
        assert build.calls == []
