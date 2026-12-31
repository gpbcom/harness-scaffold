from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.plain.plain import PlainGitAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.exception import SEGitHostNotFoundError


@pytest.mark.usefixtures("offline")
class TestPlainGitDone:
    def test_the_base_branch_is_develop_when_it_exists_locally(
        self, make_adapter: Callable[..., PlainGitAdapter], clone: Path
    ) -> None:
        assert asyncio.run(make_adapter(clone).base_branch()) == "develop"

    def test_the_base_branch_is_develop_when_it_exists_only_on_the_remote(
        self, make_adapter: Callable[..., PlainGitAdapter], clone: Path, git: Callable[..., str]
    ) -> None:
        git(clone, "switch", "main")
        git(clone, "branch", "--delete", "--force", "develop")

        assert asyncio.run(make_adapter(clone).base_branch()) == "develop"

    def test_the_base_branch_is_main_when_develop_is_missing(
        self, make_adapter: Callable[..., PlainGitAdapter], lonely: Path
    ) -> None:
        assert asyncio.run(make_adapter(lonely).base_branch()) == "main"

    def test_the_base_branch_of_a_repository_with_neither_is_not_found(
        self, make_adapter: Callable[..., PlainGitAdapter], lonely: Path, git: Callable[..., str]
    ) -> None:
        git(lonely, "branch", "--move", "trunk")

        with pytest.raises(SEGitHostNotFoundError) as raised:
            asyncio.run(make_adapter(lonely).base_branch())

        assert raised.value.operation == "base_branch"

    def test_a_branch_is_not_merged_before_and_merged_after_a_no_ff_merge(
        self,
        make_adapter: Callable[..., PlainGitAdapter],
        clone: Path,
        git: Callable[..., str],
        commit: Callable[[Path, str], str],
    ) -> None:
        git(clone, "switch", "--create", "feature/one")
        commit(clone, "work on one")
        git(clone, "switch", "develop")
        adapter = make_adapter(clone)

        assert asyncio.run(adapter.is_merged("feature/one")) is False

        git(clone, "merge", "--no-ff", "--message", "merge one", "feature/one")

        assert asyncio.run(adapter.is_merged("feature/one")) is True

    def test_a_branch_is_merged_after_a_fast_forward(
        self,
        make_adapter: Callable[..., PlainGitAdapter],
        clone: Path,
        git: Callable[..., str],
        commit: Callable[[Path, str], str],
    ) -> None:
        git(clone, "switch", "--create", "feature/two")
        commit(clone, "work on two")
        git(clone, "switch", "develop")
        adapter = make_adapter(clone)

        assert asyncio.run(adapter.is_merged("feature/two")) is False

        git(clone, "merge", "--ff-only", "feature/two")

        assert asyncio.run(adapter.is_merged("feature/two")) is True

    def test_an_unknown_branch_is_not_found(self, make_adapter: Callable[..., PlainGitAdapter], clone: Path) -> None:
        with pytest.raises(SEGitHostNotFoundError) as raised:
            asyncio.run(make_adapter(clone).is_merged("feature/missing"))

        assert raised.value.operation == "is_merged"

    def test_the_pipeline_gives_no_file_because_the_feature_is_off(
        self, make_adapter: Callable[..., PlainGitAdapter], clone: Path, plain_config: HarnessConfig
    ) -> None:
        answer = make_adapter(clone).pipeline_files(plain_config)

        assert isinstance(answer, Degradation)
        assert answer.off is True
        assert "pipeline" in answer.reason
