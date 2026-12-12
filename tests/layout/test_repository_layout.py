from __future__ import annotations

from pathlib import Path

import pytest


class TestRepositoryLayout:
    ROOT = Path(__file__).resolve().parents[2]
    PACKAGES = (
        "src/hscaffold",
        "src/hscaffold/command",
        "src/hscaffold/model",
        "src/hscaffold/config",
        "src/hscaffold/registry",
        "src/hscaffold/terminal",
        "src/hscaffold/managed",
        "src/hscaffold/credential",
        "src/hscaffold/orchestrator",
        "src/hscaffold/module",
        "src/hscaffold/module/setup",
        "src/hscaffold/module/adoption",
        "src/hscaffold/module/lifecycle",
        "src/hscaffold/module/spec",
        "src/hscaffold/module/ticket",
        "src/hscaffold/module/board",
        "src/hscaffold/module/rule",
        "src/hscaffold/module/qa",
        "src/hscaffold/pack",
        "src/hscaffold/pack/python",
        "src/hscaffold/pack/typescript",
        "src/hscaffold/adapter",
        "src/hscaffold/adapter/git",
        "src/hscaffold/adapter/git/github",
        "src/hscaffold/adapter/git/gitlab",
        "src/hscaffold/adapter/git/bitbucket",
        "src/hscaffold/adapter/git/plain",
        "src/hscaffold/adapter/pm",
        "src/hscaffold/adapter/pm/github/project",
        "src/hscaffold/adapter/pm/jira",
        "src/hscaffold/adapter/pm/gitlab",
        "src/hscaffold/adapter/ai",
        "src/hscaffold/adapter/ai/claude",
        "src/hscaffold/adapter/ai/codex",
        "src/hscaffold/adapter/ai/gemini",
        "src/hscaffold/adapter/ai/cursor",
        "src/hscaffold/adapter/ai/antigravity",
    )
    FOLDERS = (
        "tests",
        "tests/convention",
        "tests/contract",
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
