from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import Optional, Union

import pytest

from hscaffold.extension.adapter.git.plain.plain import PlainGitAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostError,
    SEGitHostRefusedError,
    SEGitHostReservedError,
    SEGitHostUnreachableError,
)
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.module.ticket.finish.exception import (
    SETicketFinishPullRequestFailed,
    SETicketFinishPushFailed,
)
from hscaffold.module.ticket.finish.publish.publish import FinishPublish
from tests.module.ticket.finish.stand_in_host import StandInHost
from tests.module.ticket.run.helpers import git

BRANCH = "feature/T1.01"
BASE = "develop"
TITLE = "T1.01: Sample ticket"
BODY = "The body.\n"
LABEL = "automerge"
PUBLISH_LOGGER = "hscaffold.module.ticket.finish.publish.publish"
CONFIG = GitConfig.model_validate({"host": "github"})


class TestFinishPublish:
    @pytest.fixture
    def checkout(self, tmp_path: Path) -> Path:
        origin = tmp_path / "origin.git"
        root = tmp_path / "checkout"
        root.mkdir()
        git(tmp_path, "init", "-q", "--bare", "-b", BASE, str(origin))
        git(root, "init", "-q", "-b", BASE)
        git(root, "config", "user.name", "Tester")
        git(root, "config", "user.email", "tester@example.com")
        git(root, "config", "commit.gpgsign", "false")
        git(root, "remote", "add", "origin", str(origin))
        (root / "README.md").write_text("# Sample\n", encoding="utf-8")
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "Initial")
        git(root, "push", "-q", "-u", "origin", BASE)
        git(root, "checkout", "-q", "-b", BRANCH)
        (root / "new.txt").write_text("new\n", encoding="utf-8")
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", TITLE)
        return root

    def _origin(self, checkout: Path) -> Path:
        return checkout.parent / "origin.git"

    def _on_origin(self, checkout: Path, branch: str) -> str:
        return git(self._origin(checkout), "for-each-ref", "--format=%(objectname)", f"refs/heads/{branch}")

    def _fetched(self, checkout: Path, branch: str) -> bool:
        return git(checkout, "for-each-ref", f"refs/remotes/origin/{branch}") != ""

    def _open(self, host: PlainGitAdapter, root: Path, label: Optional[str] = LABEL) -> Optional[PullRequest]:
        publish = FinishPublish(root, host)
        return asyncio.run(publish.open_pull_request(BRANCH, BASE, TITLE, BODY, label))

    def test_a_push_puts_the_branch_on_origin(self, checkout: Path) -> None:
        host = StandInHost(CONFIG, checkout)

        asyncio.run(FinishPublish(checkout, host).push(BRANCH))

        assert self._on_origin(checkout, BRANCH) == git(checkout, "rev-parse", BRANCH)
        assert host.pushes == [BRANCH]

    def test_a_push_refused_once_is_tried_again_after_a_fetch(self, checkout: Path) -> None:
        git(self._origin(checkout), "branch", "elsewhere", BASE)
        host = StandInHost(CONFIG, checkout, push_failures=1)

        asyncio.run(FinishPublish(checkout, host).push(BRANCH))

        assert host.pushes == [BRANCH, BRANCH]
        assert self._fetched(checkout, "elsewhere")
        assert self._on_origin(checkout, BRANCH) == git(checkout, "rev-parse", BRANCH)

    def test_a_push_refused_twice_fails_with_the_action_of_the_host_and_no_secret(
        self, checkout: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        git(checkout, "config", "remote.origin.pushurl", "https://user:s3cret-token@host.invalid/sample.git")
        host = StandInHost(CONFIG, checkout, push_failures=5)

        with caplog.at_level(logging.DEBUG), pytest.raises(SETicketFinishPushFailed) as raised:
            asyncio.run(FinishPublish(checkout, host).push(BRANCH))

        assert host.pushes == [BRANCH, BRANCH]
        assert raised.value.action == StandInHost.PUSH_ACTION
        assert isinstance(raised.value.__cause__, SEGitHostRefusedError)
        assert "s3cret-token" not in raised.value.message
        assert "s3cret-token" not in caplog.text

    def test_a_push_to_a_repository_with_no_remote_fails(self, checkout: Path) -> None:
        git(checkout, "remote", "remove", "origin")
        host = PlainGitAdapter(CONFIG, root=checkout)

        with pytest.raises(SETicketFinishPushFailed):
            asyncio.run(FinishPublish(checkout, host).push(BRANCH))

    def test_a_push_of_the_development_branch_is_reserved_and_not_tried_again(self, checkout: Path) -> None:
        git(self._origin(checkout), "branch", "elsewhere", BASE)
        host = StandInHost(CONFIG, checkout)

        with pytest.raises(SEGitHostReservedError):
            asyncio.run(FinishPublish(checkout, host).push(BASE))

        assert host.pushes == []
        assert not self._fetched(checkout, "elsewhere")

    def test_a_pull_request_is_opened_once_labelled_and_set_to_automerge(self, checkout: Path) -> None:
        host = StandInHost(CONFIG, checkout)

        request = self._open(host, checkout)

        assert request is not None
        assert (request.head, request.base) == (BRANCH, BASE)
        assert host.opened == [(BRANCH, BASE, TITLE, BODY)]
        assert host.labelled == [(request.number, LABEL)]
        assert host.automerged == [request.number]

    def test_a_second_opening_returns_the_same_pull_request_and_does_nothing_twice(self, checkout: Path) -> None:
        host = StandInHost(CONFIG, checkout)

        first = self._open(host, checkout)
        second = self._open(host, checkout)

        assert first is not None
        assert second == first
        assert len(host.opened) == 1
        assert len(host.labelled) == 1
        assert len(host.automerged) == 1

    def test_no_label_labels_nothing(self, checkout: Path) -> None:
        host = StandInHost(CONFIG, checkout)

        request = self._open(host, checkout, label=None)

        assert request is not None
        assert host.labelled == []
        assert host.automerged == [request.number]

    def test_a_host_without_pull_requests_gives_none_and_opens_nothing(
        self, checkout: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        host = PlainGitAdapter(CONFIG, root=checkout)

        with caplog.at_level(logging.DEBUG):
            request = self._open(host, checkout)

        assert request is None
        assert "for open_pull_request" not in caplog.text

    def test_a_degraded_opening_gives_none(self, checkout: Path) -> None:
        host = StandInHost(CONFIG, checkout)
        host.open_answer = Degradation(operation="open_pull_request", reason="Not here.", instead="Open it by hand.")

        assert self._open(host, checkout) is None
        assert host.labelled == []
        assert host.automerged == []

    @pytest.mark.parametrize(
        ("call", "error"),
        [
            ("find_answer", SEGitHostUnreachableError("plain", "find_pull_request", "No answer.", "Try again.")),
            ("open_answer", SEGitHostRefusedError("plain", "open_pull_request", "Refused.", "Try again.")),
        ],
    )
    def test_a_host_error_fails_with_the_way_to_open_the_pull_request_by_hand(
        self, checkout: Path, call: str, error: SEGitHostError
    ) -> None:
        host = StandInHost(CONFIG, checkout)
        setattr(host, call, error)

        with pytest.raises(SETicketFinishPullRequestFailed) as raised:
            self._open(host, checkout)

        assert raised.value.action == FinishPublish.HAND_ACTION.format(branch=BRANCH, base=BASE)
        assert raised.value.__cause__ is error

    @pytest.mark.parametrize("call", ["label_answer", "automerge_answer"])
    @pytest.mark.parametrize(
        "answer",
        [
            SEGitHostRefusedError("plain", "enable_automerge", "Refused.", "Do it by hand."),
            Degradation(operation="enable_automerge", reason="Not here.", instead="Do it by hand."),
        ],
    )
    def test_a_refused_label_or_automerge_is_only_a_warning(
        self,
        checkout: Path,
        caplog: pytest.LogCaptureFixture,
        call: str,
        answer: Union[SEGitHostError, Degradation],
    ) -> None:
        host = StandInHost(CONFIG, checkout)
        setattr(host, call, answer)

        with caplog.at_level(logging.WARNING, logger=PUBLISH_LOGGER):
            request = self._open(host, checkout)

        assert request is not None
        assert host.automerged == [request.number]
        assert any(record.name == PUBLISH_LOGGER and record.levelno == logging.WARNING for record in caplog.records)

    def test_publishing_never_merges_and_an_agent_may_not_merge(self, checkout: Path) -> None:
        host = StandInHost(CONFIG, checkout)

        asyncio.run(FinishPublish(checkout, host).push(BRANCH))
        request = self._open(host, checkout)

        assert request is not None
        assert host.merge_attempts == []
        with pytest.raises(SEGitHostReservedError):
            asyncio.run(host.merge_pull_request(request.number))
