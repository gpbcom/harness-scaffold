from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.lifecycle.override.enums import OverrideLevel
from tests.module.lifecycle.override.propose.fake.host import StandInHost
from tests.module.lifecycle.override.propose.helpers import (
    BRIEF,
    OTHERS,
    OUTSIDE,
    SHAPED,
    TARGET,
    TICKET_CONTENT,
    a_branch_name,
    a_personal_file,
    a_repository,
    branches,
    digest,
    git,
    printed,
    propose,
    pull_requests,
    step_records,
)


class TestProjectProposal:
    def _nothing_was_pushed(self, root: Path, built: List[StandInHost]) -> None:
        assert branches(root.parent / "origin.git") == ["develop"]
        assert branches(root) == ["develop"]
        assert pull_requests(built) == []

    def _line_with(self, text: str, ticket: str) -> str:
        return next(line for line in text.splitlines() if ticket in line)

    def test_a_variant_that_shaped_three_tickets_opens_a_pull_request_to_develop(
        self, tmp_path: Path, home: Path, built: List[StandInHost]
    ) -> None:
        root = a_repository(tmp_path)
        step_records(root)
        brief = a_personal_file(home)

        code, probe = propose(root, home, brief, OverrideLevel.PROJECT, built, yes=True, interactive=False)

        assert code == ExitCode.SUCCESS
        [(head, base, title, body)] = pull_requests(built)
        assert (head, base) == (a_branch_name(), "develop")
        assert title == f"Propose the override {TARGET}"
        assert git(tmp_path / "origin.git", "show", f"{head}:{TARGET}") == BRIEF
        assert "https://fake.example/pull/1" in printed(probe)
        assert TARGET in body
        assert f"sha256:{digest(BRIEF)}" in body
        assert all(ticket in body for ticket in (*SHAPED, *OTHERS))
        assert OUTSIDE not in body
        assert "not known" in body
        assert "not measured" not in body
        shaped = self._line_with(body, SHAPED[0])
        others = self._line_with(body, OTHERS[0])
        assert re.search(r"\b3\b", shaped)
        assert re.search(r"\b900\b", shaped)
        assert re.search(r"\b2\b", others)
        assert re.search(r"\b840\b", others)

    def test_the_commit_carries_the_persons_identity_and_the_checkout_is_unchanged(
        self, tmp_path: Path, home: Path, built: List[StandInHost]
    ) -> None:
        root = a_repository(tmp_path)

        code, _ = propose(root, home, a_personal_file(home), OverrideLevel.PROJECT, built, yes=True)

        assert code == ExitCode.SUCCESS
        author = git(tmp_path / "origin.git", "log", "-1", "--format=%an <%ae>", a_branch_name())
        assert author.strip() == "Pack Author <author@example.invalid>"
        assert git(root, "status", "--porcelain") == ""
        assert git(root, "branch", "--show-current").strip() == "develop"
        assert len(git(root, "worktree", "list").splitlines()) == 1

    def test_a_confirmed_proposal_is_published(self, tmp_path: Path, home: Path, built: List[StandInHost]) -> None:
        root = a_repository(tmp_path)

        code, _ = propose(root, home, a_personal_file(home), OverrideLevel.PROJECT, built, answers="y\n")

        assert code == ExitCode.SUCCESS
        assert len(pull_requests(built)) == 1

    def test_a_variant_that_shaped_no_ticket_reads_not_measured_and_is_still_proposed(
        self, tmp_path: Path, home: Path, built: List[StandInHost]
    ) -> None:
        root = a_repository(tmp_path)

        code, probe = propose(root, home, a_personal_file(home), OverrideLevel.PROJECT, built, yes=True)

        assert code == ExitCode.SUCCESS
        assert "not measured" in printed(probe)
        assert "not measured" in pull_requests(built)[0][3]

    def test_a_dry_run_stops_after_the_preview_and_pushes_nothing(
        self, tmp_path: Path, home: Path, built: List[StandInHost]
    ) -> None:
        root = a_repository(tmp_path)

        code, probe = propose(root, home, a_personal_file(home), OverrideLevel.PROJECT, built, dry_run=True)

        assert code == ExitCode.SUCCESS
        assert TARGET in printed(probe)
        self._nothing_was_pushed(root, built)

    def test_no_terminal_and_no_yes_prints_the_preview_and_pushes_nothing(
        self, tmp_path: Path, home: Path, built: List[StandInHost]
    ) -> None:
        root = a_repository(tmp_path)
        step_records(root)

        code, probe = propose(root, home, a_personal_file(home), OverrideLevel.PROJECT, built, interactive=False)

        assert code == ExitCode.FAILURE
        shown = printed(probe)
        for part in ("acme-api", "develop", a_branch_name(), TARGET, BRIEF.strip(), *SHAPED, *OTHERS, "900", "840"):
            assert part in shown
        self._nothing_was_pushed(root, built)

    def test_a_declined_confirmation_pushes_nothing_and_succeeds(
        self, tmp_path: Path, home: Path, built: List[StandInHost]
    ) -> None:
        root = a_repository(tmp_path)

        code, _ = propose(root, home, a_personal_file(home), OverrideLevel.PROJECT, built, answers="n\n")

        assert code == ExitCode.SUCCESS
        self._nothing_was_pushed(root, built)

    @pytest.mark.parametrize("fail_on", ["push_branch", "open_pull_request"])
    def test_a_failing_publication_leaves_no_local_branch_and_names_the_cause(
        self, tmp_path: Path, home: Path, built: List[StandInHost], fail_on: Optional[str]
    ) -> None:
        root = a_repository(tmp_path)

        code, probe = propose(
            root, home, a_personal_file(home), OverrideLevel.PROJECT, built, yes=True, fail_on=fail_on
        )

        assert code == ExitCode.FAILURE
        assert "SEGitHostRefusedError" in printed(probe)
        assert branches(root) == ["develop"]
        assert len(git(root, "worktree", "list").splitlines()) == 1
        assert pull_requests(built) == []

    def test_neither_the_output_nor_the_body_holds_a_path_a_credential_or_a_ticket_content(
        self, tmp_path: Path, home: Path, built: List[StandInHost], monkeypatch: pytest.MonkeyPatch
    ) -> None:
        secret = "ghp_" + "s3cretTokenValue0123456789"
        monkeypatch.setenv("GITHUB_TOKEN", secret)
        root = a_repository(tmp_path)
        step_records(root)

        code, probe = propose(root, home, a_personal_file(home), OverrideLevel.PROJECT, built, yes=True)

        assert code == ExitCode.SUCCESS
        for text in (probe.output.getvalue(), pull_requests(built)[0][3]):
            joined = "".join(text.split())
            assert str(tmp_path) not in joined
            assert str(Path.home()) not in joined
            assert secret not in joined
            assert "".join(TICKET_CONTENT.split()) not in joined
