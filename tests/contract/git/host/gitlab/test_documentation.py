from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.extension.adapter.git.gitlab.gitlab import GitLabAdapter


class TestGitLabDocumentation:
    page = Path(__file__).resolve().parents[5] / "docs" / "technical" / "adapters" / "gitlab.md"

    def test_the_page_exists(self) -> None:
        assert self.page.is_file()

    def test_the_page_names_each_scope_the_adapter_needs_in_backticks(self) -> None:
        text = self.page.read_text(encoding="utf-8")
        for scope in GitLabAdapter.NEEDED_SCOPES:
            assert f"`{scope}`" in text

    def test_the_page_names_each_degraded_operation_in_backticks(self) -> None:
        text = self.page.read_text(encoding="utf-8")
        for operation in GitLabAdapter.DEGRADED_OPERATIONS:
            assert f"`{operation}`" in text
