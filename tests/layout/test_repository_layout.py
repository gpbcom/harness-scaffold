from __future__ import annotations

from pathlib import Path

import pytest


class TestRepositoryLayout:
    ROOT = Path(__file__).resolve().parents[2]
    PACKAGES = (
        "src/hscaffold",
        "src/hscaffold/command",
        "src/hscaffold/model",
        "src/hscaffold/core/config",
        "src/hscaffold/extension/registry",
        "src/hscaffold/core/terminal",
        "src/hscaffold/engine/managed",
        "src/hscaffold/core/credential",
        "src/hscaffold/engine/orchestrator",
        "src/hscaffold/module",
        "src/hscaffold/module/setup",
        "src/hscaffold/module/adoption",
        "src/hscaffold/module/lifecycle",
        "src/hscaffold/module/spec",
        "src/hscaffold/module/ticket",
        "src/hscaffold/module/board",
        "src/hscaffold/module/rule",
        "src/hscaffold/module/qa",
        "src/hscaffold/extension/pack",
        "src/hscaffold/extension/pack/python",
        "src/hscaffold/extension/pack/typescript",
        "src/hscaffold/extension/adapter",
        "src/hscaffold/extension/adapter/git",
        "src/hscaffold/extension/adapter/git/github",
        "src/hscaffold/extension/adapter/git/gitlab",
        "src/hscaffold/extension/adapter/git/bitbucket",
        "src/hscaffold/extension/adapter/git/plain",
        "src/hscaffold/extension/adapter/pm",
        "src/hscaffold/extension/adapter/pm/github",
        "src/hscaffold/extension/adapter/pm/jira",
        "src/hscaffold/extension/adapter/pm/gitlab",
        "src/hscaffold/extension/adapter/ai",
        "src/hscaffold/extension/adapter/ai/claude",
        "src/hscaffold/extension/adapter/ai/codex",
        "src/hscaffold/extension/adapter/ai/gemini",
        "src/hscaffold/extension/adapter/ai/cursor",
        "src/hscaffold/extension/adapter/ai/antigravity",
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
