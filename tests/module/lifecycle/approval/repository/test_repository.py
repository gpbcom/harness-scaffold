from __future__ import annotations

# Standard library imports
import asyncio
import inspect
import subprocess
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.lifecycle.approval.repository.repository import OwnRepositoryGuard
from hscaffold.module.lifecycle.exception import SELifecycleDogfoodingOff

OWN_NAME = "harness-scaffold"


def a_project(root: Path, name: str) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    (root / "pyproject.toml").write_text(f'[project]\nname = "{name}"\nversion = "1.0.0"\n', encoding="utf-8")
    return root


def with_origin(root: Path, url: str) -> Path:
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    subprocess.run(["git", "remote", "add", "origin", url], cwd=root, check=True)
    return root


def with_config(root: Path, text: str) -> Path:
    (root / "harness.yaml").write_text(text, encoding="utf-8")
    return root


class TestOwnRepositoryGuard:
    def test_a_folder_with_no_pyproject_is_not_own(self, tmp_path: Path) -> None:
        assert asyncio.run(OwnRepositoryGuard().is_own(tmp_path)) is False

    def test_a_project_with_another_name_is_not_own(self, tmp_path: Path) -> None:
        assert asyncio.run(OwnRepositoryGuard().is_own(a_project(tmp_path, "acme-api"))) is False

    def test_an_unreadable_pyproject_is_not_own(self, tmp_path: Path) -> None:
        (tmp_path / "pyproject.toml").write_text("[project\n", encoding="utf-8")
        assert asyncio.run(OwnRepositoryGuard().is_own(tmp_path)) is False

    def test_the_own_name_with_no_git_is_own(self, tmp_path: Path) -> None:
        assert asyncio.run(OwnRepositoryGuard().is_own(a_project(tmp_path, OWN_NAME))) is True

    def test_the_own_name_with_a_git_that_cannot_run_is_own(self, tmp_path: Path) -> None:
        guard = OwnRepositoryGuard(executable="hscaffold-no-such-git")
        assert asyncio.run(guard.is_own(a_project(tmp_path, OWN_NAME))) is True

    @pytest.mark.parametrize(
        "url",
        [
            "https://github.com/gpbcom/harness-scaffold.git",
            "git@github.com:gpbcom/harness-scaffold.git",
            "https://github.com/gpbcom/Harness-Scaffold",
        ],
    )
    def test_the_own_name_with_an_own_origin_is_own(self, tmp_path: Path, url: str) -> None:
        root = with_origin(a_project(tmp_path, OWN_NAME), url)
        assert asyncio.run(OwnRepositoryGuard().is_own(root)) is True

    def test_the_own_name_with_another_origin_is_not_own(self, tmp_path: Path) -> None:
        root = with_origin(a_project(tmp_path, OWN_NAME), "git@host:someone/other-project.git")
        assert asyncio.run(OwnRepositoryGuard().is_own(root)) is False

    def test_the_own_name_in_a_git_repository_with_no_origin_is_own(self, tmp_path: Path) -> None:
        root = a_project(tmp_path, OWN_NAME)
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        assert asyncio.run(OwnRepositoryGuard().is_own(root)) is True

    def test_is_own_is_a_coroutine_function_that_runs_inside_a_running_event_loop(self, tmp_path: Path) -> None:
        root = with_origin(a_project(tmp_path, OWN_NAME), "https://github.com/gpbcom/harness-scaffold.git")

        async def ask_inside_the_loop() -> bool:
            return await OwnRepositoryGuard().is_own(root)

        assert inspect.iscoroutinefunction(OwnRepositoryGuard.is_own)
        assert asyncio.run(ask_inside_the_loop()) is True

    def test_dogfooding_is_off_with_no_harness_yaml(self, tmp_path: Path) -> None:
        assert OwnRepositoryGuard().dogfooding_on(tmp_path) is False

    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("dogfooding: true\n", True),
            ("dogfooding: false\n", False),
            ('dogfooding: "yes"\n', False),
            ("dogfooding: [\n", False),
            ("ai-tools:\n  - claude-code\n", False),
            ("- just\n- a list\n", False),
        ],
    )
    def test_dogfooding_is_on_only_for_the_boolean_true(self, tmp_path: Path, text: str, expected: bool) -> None:
        assert OwnRepositoryGuard().dogfooding_on(with_config(tmp_path, text)) is expected

    def test_an_own_folder_with_dogfooding_off_is_refused_with_its_root_in_the_cause(self, tmp_path: Path) -> None:
        root = a_project(tmp_path, OWN_NAME)
        with pytest.raises(SELifecycleDogfoodingOff) as raised:
            asyncio.run(OwnRepositoryGuard().check(root))
        assert str(root) in raised.value.cause
        assert OWN_NAME in raised.value.cause
        assert "dogfooding" in raised.value.cause

    def test_another_project_passes_the_check(self, tmp_path: Path) -> None:
        asyncio.run(OwnRepositoryGuard().check(a_project(tmp_path, "acme-api")))

    def test_an_own_folder_with_dogfooding_on_passes_the_check(self, tmp_path: Path) -> None:
        root = with_config(a_project(tmp_path, OWN_NAME), "dogfooding: true\n")
        asyncio.run(OwnRepositoryGuard().check(root))
