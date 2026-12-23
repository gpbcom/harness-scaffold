from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, Optional, Tuple, Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.bitbucket.bitbucket import BitbucketAdapter
from hscaffold.extension.adapter.git.github.github import GitHubAdapter
from hscaffold.extension.adapter.git.gitlab.gitlab import GitLabAdapter
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.extension.adapter.git.enums import GitHostCapability
from hscaffold.module.board.publication.publication import BranchPublication
from tests.module.board.publication.publication.stand_in_host import StandInHost
from tests.module.lifecycle.tty import TtyProbe


class TestPublicationOnHosts:
    HOSTS: ClassVar[Tuple[Type[GitHostAdapter], ...]] = (GitHubAdapter, GitLabAdapter, BitbucketAdapter)
    LABELLING_CALLS: ClassVar[List[str]] = [
        "push_branch",
        "find_pull_request",
        "open_pull_request",
        "ensure_label",
        "label_pull_request",
        "enable_automerge",
    ]
    CALLS: ClassVar[Dict[str, List[str]]] = {
        GitHubAdapter.ID: LABELLING_CALLS,
        GitLabAdapter.ID: LABELLING_CALLS,
        BitbucketAdapter.ID: ["push_branch", "find_pull_request", "open_pull_request"],
    }
    BRANCH: ClassVar[str] = "feature/own-work"

    def _publish(
        self,
        root: Path,
        probe: TtyProbe,
        host: GitHostAdapter,
        title: Optional[str] = None,
        body_file: Optional[Path] = None,
    ) -> int:
        flow = BranchPublication(
            root, title=title, body_file=body_file, host=host, console=TerminalConsole(probe=probe)
        )
        return asyncio.run(flow.publish())

    @pytest.mark.parametrize("adapter", HOSTS)
    def test_a_feature_branch_is_pushed_and_its_pull_request_is_opened_to_develop(
        self,
        adapter: Type[GitHostAdapter],
        project: Path,
        probe: TtyProbe,
        words: Callable[[], str],
        on_branch: Callable[[str], None],
        remote_branches: Callable[[], List[str]],
    ) -> None:
        on_branch(self.BRANCH)
        host = StandInHost(project, adapter)

        code = self._publish(project, probe, host)

        assert code == ExitCode.SUCCESS
        assert self.BRANCH in remote_branches()
        assert [(head, base, draft) for head, base, _, _, draft in host.opened] == [(self.BRANCH, "develop", False)]
        text = words()
        assert f"Branch: {self.BRANCH}" in text
        assert "Base: develop" in text
        assert f"Pull request: {StandInHost.ADDRESS.format(number=1)}" in text

    @pytest.mark.parametrize("adapter", HOSTS)
    def test_the_pull_request_is_labelled_automerge_where_the_host_has_labels_and_said_not_to_merge_where_not(
        self,
        adapter: Type[GitHostAdapter],
        project: Path,
        probe: TtyProbe,
        words: Callable[[], str],
        on_branch: Callable[[str], None],
    ) -> None:
        on_branch(self.BRANCH)
        host = StandInHost(project, adapter)

        self._publish(project, probe, host)

        labelled = GitHostCapability.LABELS in adapter.CAPABILITIES
        assert host.pulls[self.BRANCH].labels == (["automerge"] if labelled else [])
        assert host.ensured == ([("automerge", "0e8a16")] if labelled else [])
        assert ("will not merge by itself" in words()) is not labelled

    @pytest.mark.parametrize("adapter", HOSTS)
    @pytest.mark.parametrize(
        ("branch", "base"),
        [("hotfix/urgent", "main"), ("release/1.2.0", "main"), ("bugfix/typo", "develop")],
    )
    def test_the_base_follows_the_prefix_of_the_branch(
        self,
        adapter: Type[GitHostAdapter],
        branch: str,
        base: str,
        project: Path,
        probe: TtyProbe,
        words: Callable[[], str],
        on_branch: Callable[[str], None],
        remote_branches: Callable[[], List[str]],
    ) -> None:
        on_branch(branch)
        host = StandInHost(project, adapter)

        self._publish(project, probe, host)

        assert branch in remote_branches()
        assert host.pulls[branch].base == base
        assert f"Base: {base}" in words()

    @pytest.mark.parametrize("adapter", HOSTS)
    def test_a_second_run_opens_no_second_pull_request_and_prints_the_address_again(
        self,
        adapter: Type[GitHostAdapter],
        project: Path,
        probe: TtyProbe,
        words: Callable[[], str],
        on_branch: Callable[[str], None],
    ) -> None:
        on_branch(self.BRANCH)
        host = StandInHost(project, adapter)
        self._publish(project, probe, host)
        labels = list(host.pulls[self.BRANCH].labels)
        host.calls.clear()

        code = self._publish(project, probe, host)

        assert code == ExitCode.SUCCESS
        assert len(host.opened) == 1
        assert host.pulls[self.BRANCH].labels == labels
        assert "open_pull_request" not in host.calls
        assert "label_pull_request" not in host.calls
        assert "ensure_label" not in host.calls
        assert words().count(f"Pull request: {StandInHost.ADDRESS.format(number=1)}") == 2

    @pytest.mark.parametrize("adapter", HOSTS)
    def test_the_host_is_called_in_the_pinned_order_and_never_for_what_a_person_does(
        self,
        adapter: Type[GitHostAdapter],
        project: Path,
        probe: TtyProbe,
        on_branch: Callable[[str], None],
    ) -> None:
        on_branch(self.BRANCH)
        host = StandInHost(project, adapter)

        self._publish(project, probe, host)

        assert host.calls == self.CALLS[adapter.ID]
        reserved = {
            "merge_pull_request",
            "delete_branch",
            "set_branch_protection",
            "start_workflow",
            "create_release",
        }
        assert reserved.isdisjoint(host.calls)

    def test_the_automerge_label_of_the_configuration_replaces_the_default(
        self,
        project: Path,
        probe: TtyProbe,
        on_branch: Callable[[str], None],
    ) -> None:
        on_branch(self.BRANCH)
        harness = project / "harness.yaml"
        text = harness.read_text(encoding="utf-8")
        harness.write_text(
            text.replace("  host: plain\n", "  host: plain\n  automerge-label: ship-it\n"), encoding="utf-8"
        )
        host = StandInHost(project)

        self._publish(project, probe, host)

        assert host.pulls[self.BRANCH].labels == ["ship-it"]
        assert host.ensured == [("ship-it", "0e8a16")]

    @pytest.mark.parametrize(
        ("title", "expected"),
        [(None, BRANCH), ("   ", BRANCH), ("  Add the flow  ", "Add the flow")],
    )
    def test_the_title_defaults_to_the_branch_name(
        self,
        title: Optional[str],
        expected: str,
        project: Path,
        probe: TtyProbe,
        on_branch: Callable[[str], None],
    ) -> None:
        on_branch(self.BRANCH)
        host = StandInHost(project)

        self._publish(project, probe, host, title=title)

        assert host.opened[0][2:4] == (expected, "")

    def test_the_text_of_the_body_file_is_the_body_of_the_pull_request(
        self,
        tmp_path: Path,
        project: Path,
        probe: TtyProbe,
        on_branch: Callable[[str], None],
    ) -> None:
        on_branch(self.BRANCH)
        body = tmp_path / "body.md"
        body.write_text("Why: the flow is new.\nÉté.\n", encoding="utf-8")
        host = StandInHost(project)

        self._publish(project, probe, host, body_file=body)

        assert host.opened[0][3] == "Why: the flow is new.\nÉté.\n"
