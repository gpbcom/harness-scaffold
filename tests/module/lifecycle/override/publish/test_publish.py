from __future__ import annotations

# Standard library imports
import asyncio
import os
from pathlib import Path
from typing import List, Tuple, Union

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.exception import SEGitHostRefusedError
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.module.lifecycle.override.enums import OverrideLevel
from hscaffold.model.module.lifecycle.override.proposal.proposal import OverrideProposal
from hscaffold.module.lifecycle.override.exception import SEProposePublishError
from hscaffold.module.lifecycle.override.publish.publish import OverridePublish
from tests.extension.adapter.git.helpers import git
from tests.module.lifecycle.override.publish.stand_in_host import StandInHost

TARGET = "overrides/agents/reviewer.md"
TEXT = "Review the tests first.\n"
BRANCH = "feature/override-reviewer-0123abcd"
DESCRIPTION = "The description of the proposal."
SECRET = "https://ada:s3cret-token@example.invalid/acme/api.git"

PUSH_REFUSED = SEGitHostRefusedError("plain", "push_branch", f"Refused by {SECRET}.", "Try again.")
REQUEST_REFUSED = SEGitHostRefusedError("plain", "open_pull_request", f"Refused by {SECRET}.", "Try again.")
PUSH_OFF = Degradation(operation="push_branch", reason="No remote.", instead="Push it by hand.")
REQUEST_OFF = Degradation(operation="open_pull_request", reason="No pull requests.", instead="Merge it by hand.")


@pytest.fixture(autouse=True)
def private_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for name in ("GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL", "EMAIL"):
        monkeypatch.delenv(name, raising=False)


@pytest.fixture
def repositories(tmp_path: Path) -> Tuple[Path, Path]:
    origin = tmp_path / "origin.git"
    checkout = tmp_path / "checkout"
    git(tmp_path, "init", "--bare", "--initial-branch=develop", str(origin))
    git(tmp_path, "clone", str(origin), str(checkout))
    git(checkout, "config", "user.name", "Ada Person")
    git(checkout, "config", "user.email", "ada@example.invalid")
    git(checkout, "checkout", "-b", "develop")
    (checkout / "README.md").write_text("Demo.\n", encoding="utf-8")
    git(checkout, "add", "README.md")
    git(checkout, "commit", "-m", "Start")
    git(checkout, "push", "--set-upstream", "origin", "develop")
    git(checkout, "checkout", "-b", "feature/work")
    (checkout / "work.txt").write_text("Unpushed.\n", encoding="utf-8")
    git(checkout, "add", "work.txt")
    git(checkout, "commit", "-m", "Work")
    (checkout / "draft.txt").write_text("Uncommitted.\n", encoding="utf-8")
    return origin, checkout


@pytest.fixture
def proposal() -> OverrideProposal:
    return OverrideProposal(
        level=OverrideLevel.PROJECT,
        source="agents/reviewer.md",
        target=TARGET,
        hash="sha256:" + "0123abcd" * 8,
        text=TEXT,
        repository="checkout",
        base="develop",
        branch=BRANCH,
    )


def publish(checkout: Path, host: StandInHost, proposal: OverrideProposal) -> PullRequest:
    return asyncio.run(OverridePublish().publish(checkout, host, proposal, DESCRIPTION))


def snapshot(checkout: Path) -> List[str]:
    return [
        git(checkout, "symbolic-ref", "HEAD"),
        git(checkout, "rev-parse", "HEAD"),
        git(checkout, "status", "--porcelain", "--untracked-files=all"),
    ]


def worktrees(checkout: Path) -> int:
    lines = git(checkout, "worktree", "list", "--porcelain").splitlines()
    return len([line for line in lines if line.startswith("worktree ")])


class TestOverridePublish:
    def test_the_branch_holds_the_override_in_one_commit_from_the_remote_development_branch(
        self, repositories: Tuple[Path, Path], proposal: OverrideProposal
    ) -> None:
        origin, checkout = repositories
        develop = git(origin, "rev-parse", "develop")
        host = StandInHost(checkout)

        publish(checkout, host, proposal)

        assert host.pushed == [BRANCH]
        assert git(origin, "rev-parse", f"{BRANCH}^") == develop
        assert git(origin, "rev-list", "--count", f"develop..{BRANCH}") == "1"
        assert git(origin, "diff", "--name-only", "develop", BRANCH) == TARGET
        assert git(origin, "show", f"{BRANCH}:{TARGET}") == TEXT.strip()

    def test_the_commit_has_the_configured_identity_and_the_subject(
        self, repositories: Tuple[Path, Path], proposal: OverrideProposal
    ) -> None:
        origin, checkout = repositories

        publish(checkout, StandInHost(checkout), proposal)

        identity = "Ada Person <ada@example.invalid>"
        assert git(origin, "log", "-1", "--format=%an <%ae>|%cn <%ce>", BRANCH) == f"{identity}|{identity}"
        assert git(origin, "log", "-1", "--format=%s", BRANCH) == OverridePublish.SUBJECT.format(target=TARGET)

    def test_the_pull_request_goes_from_the_branch_to_the_development_branch(
        self, repositories: Tuple[Path, Path], proposal: OverrideProposal
    ) -> None:
        _, checkout = repositories
        host = StandInHost(checkout)

        opened = publish(checkout, host, proposal)

        title = OverridePublish.SUBJECT.format(target=TARGET)
        assert host.requests == [(BRANCH, "develop", title, DESCRIPTION)]
        assert opened.address == "https://example.invalid/pull/1"
        assert (opened.head, opened.base) == (BRANCH, "develop")

    def test_the_checkout_keeps_its_branch_and_working_tree(
        self, repositories: Tuple[Path, Path], proposal: OverrideProposal
    ) -> None:
        _, checkout = repositories
        before = snapshot(checkout)

        publish(checkout, StandInHost(checkout), proposal)

        assert snapshot(checkout) == before
        assert not (checkout / TARGET).exists()
        assert worktrees(checkout) == 1

    @pytest.mark.parametrize(
        ("push_failure", "request_failure", "cause"),
        [
            (PUSH_REFUSED, None, "SEGitHostRefusedError"),
            (PUSH_OFF, None, "Degradation"),
            (None, REQUEST_REFUSED, "SEGitHostRefusedError"),
            (None, REQUEST_OFF, "Degradation"),
        ],
        ids=["push-refused", "push-degraded", "request-refused", "request-degraded"],
    )
    def test_a_failed_publication_leaves_no_branch_and_no_worktree(
        self,
        repositories: Tuple[Path, Path],
        proposal: OverrideProposal,
        push_failure: Union[SEGitHostRefusedError, Degradation, None],
        request_failure: Union[SEGitHostRefusedError, Degradation, None],
        cause: str,
    ) -> None:
        _, checkout = repositories
        before = snapshot(checkout)

        with pytest.raises(SEProposePublishError) as raised:
            publish(checkout, StandInHost(checkout, push_failure, request_failure), proposal)

        assert cause in str(raised.value)
        assert "s3cret-token" not in str(raised.value)
        assert git(checkout, "branch", "--list", BRANCH) == ""
        assert worktrees(checkout) == 1
        assert snapshot(checkout) == before

    @pytest.mark.parametrize("branch", ["develop", "trunk"])
    def test_clone_returns_the_checked_out_branch(self, tmp_path: Path, branch: str) -> None:
        origin = tmp_path / "company.git"
        seed = tmp_path / "seed"
        git(tmp_path, "init", "--bare", f"--initial-branch={branch}", str(origin))
        git(tmp_path, "clone", str(origin), str(seed))
        (seed / "company.yaml").write_text("name: acme\n", encoding="utf-8")
        git(seed, "add", "company.yaml")
        git(seed, "-c", "user.name=Ada", "-c", "user.email=ada@example.invalid", "commit", "-m", "Start")
        git(seed, "push", "origin", f"HEAD:{branch}")

        cloned = asyncio.run(OverridePublish().clone(str(origin), tmp_path / "clone"))

        assert cloned == branch
        assert (tmp_path / "clone" / "company.yaml").is_file()

    def test_a_failed_clone_is_refused_without_quoting_the_address(self, tmp_path: Path) -> None:
        missing = tmp_path / "s3cret-token" / "company.git"

        with pytest.raises(SEProposePublishError) as raised:
            asyncio.run(OverridePublish().clone(str(missing), tmp_path / "clone"))

        assert "s3cret-token" not in str(raised.value)
