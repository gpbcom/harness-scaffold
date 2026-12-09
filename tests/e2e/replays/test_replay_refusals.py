from __future__ import annotations

from pathlib import Path
from typing import Callable, Dict, List

import pytest
from pydantic import JsonValue

from tests.e2e.replays.conftest import ConfigWriter, DataFactory, Runner, TreeReader

TOKEN = "ghp_" + "abcdefghijklmnopqrstuvwxyzABCDEFGHIJ"
Change = Callable[[Dict[str, JsonValue]], None]


def with_unknown_language(data: Dict[str, JsonValue]) -> None:
    languages: JsonValue = ["cobol"]
    data["languages"] = languages


def with_unknown_git_host(data: Dict[str, JsonValue]) -> None:
    data["git"] = {"host": "svn", "main-branch": "main", "development-branch": "develop"}


def without_languages(data: Dict[str, JsonValue]) -> None:
    del data["languages"]


def with_token_in_git(data: Dict[str, JsonValue]) -> None:
    data["git"] = {"host": "github", "main-branch": "main", "development-branch": "develop", "token": TOKEN}


def with_token_in_description(data: Dict[str, JsonValue]) -> None:
    data["project"] = {"name": "demo-project", "description": TOKEN}


class TestReplayRefusals:
    @pytest.mark.parametrize(
        ("change", "named"),
        [
            (with_unknown_language, ["languages", "cobol"]),
            (with_unknown_git_host, ["host", "svn"]),
            (without_languages, ["languages"]),
        ],
    )
    def test_an_invalid_file_exits_2_names_the_field_and_leaves_the_folder_as_it_was(
        self,
        tmp_path: Path,
        run: Runner,
        write_harness: ConfigWriter,
        harness_data: DataFactory,
        tree_of: TreeReader,
        change: Change,
        named: List[str],
    ) -> None:
        data = harness_data()
        change(data)
        write_harness(tmp_path, data)
        before = tree_of(tmp_path)
        code, stdout, stderr = run(tmp_path, "init", "--config", "harness.yaml")
        assert code == 2, f"{stdout}\n{stderr}"
        for name in named:
            assert name in stdout + stderr
        assert tree_of(tmp_path) == before

    @pytest.mark.parametrize(
        ("change", "field"),
        [(with_token_in_git, "token"), (with_token_in_description, "description")],
    )
    def test_a_file_holding_a_token_exits_2_names_the_field_and_never_prints_the_token(
        self,
        tmp_path: Path,
        run: Runner,
        write_harness: ConfigWriter,
        harness_data: DataFactory,
        tree_of: TreeReader,
        change: Change,
        field: str,
    ) -> None:
        data = harness_data()
        change(data)
        write_harness(tmp_path, data)
        before = tree_of(tmp_path)
        code, stdout, stderr = run(tmp_path, "init", "--config", "harness.yaml")
        assert code == 2, f"{stdout}\n{stderr}"
        assert field in stdout + stderr
        assert TOKEN not in stdout
        assert TOKEN not in stderr
        assert tree_of(tmp_path) == before

    def test_a_folder_that_holds_a_project_exits_1_and_names_the_folder(
        self, tmp_path: Path, run: Runner, write_harness: ConfigWriter, tree_of: TreeReader
    ) -> None:
        folder = tmp_path / "existing-project"
        write_harness(folder)
        (folder / "pyproject.toml").write_text("[project]\nname = 'old'\n", encoding="utf-8")
        before = tree_of(folder)
        code, stdout, stderr = run(folder, "init", "--config", "harness.yaml")
        assert code == 1, f"{stdout}\n{stderr}"
        assert "existing-project" in stdout + stderr
        assert tree_of(folder) == before

    def test_a_config_path_in_another_folder_exits_2(
        self, tmp_path: Path, run: Runner, write_harness: ConfigWriter, tree_of: TreeReader
    ) -> None:
        target, elsewhere = tmp_path / "target", tmp_path / "elsewhere"
        target.mkdir()
        other = write_harness(elsewhere)
        before = tree_of(target)
        code, stdout, stderr = run(target, "init", "--config", str(other))
        assert code == 2, f"{stdout}\n{stderr}"
        assert tree_of(target) == before
