from __future__ import annotations

from pathlib import Path

import pytest


class TestRepositoryLayout:
    ROOT = Path(__file__).resolve().parents[2]
    PACKAGES = (
        "src/hscaffold",
        "src/hscaffold/commands",
        "src/hscaffold/models",
        "src/hscaffold/config",
        "src/hscaffold/registry",
        "src/hscaffold/terminal",
        "src/hscaffold/managed",
        "src/hscaffold/credentials",
        "src/hscaffold/orchestrator",
        "src/hscaffold/modules",
        "src/hscaffold/modules/setup",
        "src/hscaffold/modules/adoption",
        "src/hscaffold/modules/lifecycle",
        "src/hscaffold/modules/specs",
        "src/hscaffold/modules/tickets",
        "src/hscaffold/modules/board",
        "src/hscaffold/modules/rules",
        "src/hscaffold/modules/qa",
        "src/hscaffold/packs",
        "src/hscaffold/packs/python",
        "src/hscaffold/packs/typescript",
        "src/hscaffold/adapters",
        "src/hscaffold/adapters/git",
        "src/hscaffold/adapters/git/github",
        "src/hscaffold/adapters/git/gitlab",
        "src/hscaffold/adapters/git/bitbucket",
        "src/hscaffold/adapters/git/plain",
        "src/hscaffold/adapters/pm",
        "src/hscaffold/adapters/pm/github_projects",
        "src/hscaffold/adapters/pm/jira",
        "src/hscaffold/adapters/pm/gitlab",
        "src/hscaffold/adapters/ai",
        "src/hscaffold/adapters/ai/claude_code",
        "src/hscaffold/adapters/ai/codex",
        "src/hscaffold/adapters/ai/gemini",
        "src/hscaffold/adapters/ai/cursor",
        "src/hscaffold/adapters/ai/antigravity",
    )
    FOLDERS = (
        "tests",
        "tests/conventions",
        "tests/contracts",
        "tests/e2e",
        "tests/layout",
        "packaging",
        "docs",
        "docs/specs",
        "docs/manual",
        "docs/technical",
        "docs/tickets",
        "assets",
        ".github/workflows",
    )

    @pytest.mark.parametrize("folder", PACKAGES + FOLDERS)
    def test_every_folder_of_the_layout_exists_with_its_readme(self, folder: str) -> None:
        assert (self.ROOT / folder / "README.md").is_file()

    @pytest.mark.parametrize("folder", PACKAGES)
    def test_every_folder_of_the_package_is_a_python_package(self, folder: str) -> None:
        assert (self.ROOT / folder / "__init__.py").is_file()

    def test_the_licence_is_the_apache_licence_2_0(self) -> None:
        text = (self.ROOT / "LICENSE").read_text(encoding="utf-8")
        assert "Apache License" in text
        assert "Version 2.0, January 2004" in text

    def test_the_repository_settings_hold_twenty_topics(self) -> None:
        lines = (self.ROOT / ".github/repository.yaml").read_text(encoding="utf-8").splitlines()
        topics = [line for line in lines if line.startswith("  - ")]
        assert len(topics) == 20
        assert {"  - sdlc", "  - bmad-method", "  - spec-driven-development"} <= set(topics)
