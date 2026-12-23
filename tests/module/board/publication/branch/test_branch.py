from __future__ import annotations

# Standard library imports
import asyncio
import subprocess
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.module.board.publication.branch.branch import PublicationBranch
from hscaffold.module.board.publication.exception import SEPublicationBranchRefused


class TestPublicationBranch:
    @staticmethod
    def _config(main_branch: str = "main", development_branch: str = "develop") -> GitConfig:
        return GitConfig.model_validate(
            {"host": "plain", "main-branch": main_branch, "development-branch": development_branch}
        )

    @staticmethod
    def _git(folder: Path, *arguments: str) -> None:
        identity = ["-c", "user.name=Tester", "-c", "user.email=tester@example.com"]
        isolation = ["-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null"]
        subprocess.run(["git", *identity, *isolation, *arguments], cwd=folder, check=True, capture_output=True)

    def _repository(self, folder: Path, branch: str) -> Path:
        self._git(folder, "init", "--quiet", "--initial-branch=main")
        self._git(folder, "commit", "--quiet", "--allow-empty", "-m", "initial")
        if branch != "main":
            self._git(folder, "switch", "--quiet", "-c", branch)
        return folder

    @pytest.mark.parametrize(
        "branch",
        ["main", "develop", "  develop  ", "feature/tickets", "wip/x", "billing", "feature/"],
    )
    def test_a_branch_that_is_not_one_to_publish_is_refused(self, tmp_path: Path, branch: str) -> None:
        rule = PublicationBranch(tmp_path, self._config())
        with pytest.raises(SEPublicationBranchRefused):
            rule.check(branch)

    @pytest.mark.parametrize("branch", ["release/stable", "feature/integration"])
    def test_a_renamed_long_lived_branch_is_refused_even_with_a_gitflow_prefix(
        self, tmp_path: Path, branch: str
    ) -> None:
        rule = PublicationBranch(tmp_path, self._config("release/stable", "feature/integration"))
        with pytest.raises(SEPublicationBranchRefused):
            rule.check(branch)

    def test_a_refusal_names_the_branch_and_says_which_branch_to_switch_to(self, tmp_path: Path) -> None:
        rule = PublicationBranch(tmp_path, self._config())
        with pytest.raises(SEPublicationBranchRefused) as caught:
            rule.check("wip/x")
        assert "wip/x" in caught.value.cause
        for prefix in ("feature/", "bugfix/", "release/", "hotfix/"):
            assert prefix in caught.value.action

    @pytest.mark.parametrize("branch", ["feature/billing", "bugfix/x", "release/1.2.0", "hotfix/1.2.1-crash"])
    def test_a_gitflow_branch_is_accepted(self, tmp_path: Path, branch: str) -> None:
        PublicationBranch(tmp_path, self._config()).check(branch)

    @pytest.mark.parametrize(
        ("branch", "base"),
        [
            ("feature/billing", "develop"),
            ("bugfix/x", "develop"),
            ("hotfix/1.2.1-crash", "main"),
            ("release/1.2.0", "main"),
        ],
    )
    def test_the_base_follows_the_prefix(self, tmp_path: Path, branch: str, base: str) -> None:
        assert PublicationBranch(tmp_path, self._config()).base(branch) == base

    @pytest.mark.parametrize(
        ("branch", "base"),
        [
            ("feature/billing", "integration"),
            ("bugfix/x", "integration"),
            ("hotfix/1.2.1-crash", "trunk"),
            ("release/1.2.0", "trunk"),
        ],
    )
    def test_the_base_follows_the_configured_names(self, tmp_path: Path, branch: str, base: str) -> None:
        rule = PublicationBranch(tmp_path, self._config("trunk", "integration"))
        assert rule.base(branch) == base

    def test_current_reads_the_checked_out_branch(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path, "feature/billing")
        assert asyncio.run(PublicationBranch(root, self._config()).current()) == "feature/billing"

    def test_current_refuses_a_detached_head(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path, "feature/billing")
        self._git(root, "switch", "--quiet", "--detach")
        with pytest.raises(SEPublicationBranchRefused):
            asyncio.run(PublicationBranch(root, self._config()).current())

    def test_current_refuses_a_folder_that_is_no_repository(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
        with pytest.raises(SEPublicationBranchRefused):
            asyncio.run(PublicationBranch(tmp_path, self._config()).current())

    def test_the_gitflow_constants_hold_their_values(self) -> None:
        assert PublicationBranch.PREFIXES == ("feature/", "bugfix/", "release/", "hotfix/")
        assert PublicationBranch.MAIN_PREFIXES == ("release/", "hotfix/")
        assert PublicationBranch.SHARED_BRANCH == "feature/tickets"
