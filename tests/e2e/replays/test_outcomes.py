from __future__ import annotations

from pathlib import Path

from pydantic import JsonValue

from hscaffold.config.harness_config_file import HarnessConfigFile
from hscaffold.packs.python.python import PythonPack
from tests.e2e.replays.conftest import ConfigWriter, DataFactory, Runner, TreeReader


class TestReplayOutcomes:
    def test_the_same_file_replayed_in_two_folders_gives_the_same_bytes(
        self, tmp_path: Path, run: Runner, write_harness: ConfigWriter, tree_of: TreeReader
    ) -> None:
        first, second = tmp_path / "first", tmp_path / "second"
        for folder in (first, second):
            write_harness(folder)
            code, stdout, stderr = run(folder, "init", "--config", "harness.yaml")
            assert code == 0, f"{stdout}\n{stderr}"
        assert len(tree_of(first)) > 1
        assert tree_of(first) == tree_of(second)

    def test_a_poetry_language_entry_gives_the_poetry_skeleton(
        self, tmp_path: Path, run: Runner, write_harness: ConfigWriter, harness_data: DataFactory
    ) -> None:
        bare, poetry = tmp_path / "bare", tmp_path / "poetry"
        write_harness(bare)
        data = harness_data()
        languages: JsonValue = [{"id": "python", "toolchain": "poetry"}]
        data["languages"] = languages
        write_harness(poetry, data)
        for folder in (bare, poetry):
            code, stdout, stderr = run(folder, "init", "--config", "harness.yaml")
            assert code == 0, f"{stdout}\n{stderr}"
        config = HarnessConfigFile().load(poetry / "harness.yaml")
        for skeleton_file in PythonPack().toolchain_skeleton(config, ["."], "poetry"):
            assert (poetry / skeleton_file.target_path).is_file()
        assert (poetry / "pyproject.toml").read_bytes() != (bare / "pyproject.toml").read_bytes()

    def test_a_run_without_a_terminal_prints_plain_output_and_asks_nothing(
        self, tmp_path: Path, run: Runner, write_harness: ConfigWriter
    ) -> None:
        write_harness(tmp_path)
        code, stdout, stderr = run(tmp_path, "init", "--config", "harness.yaml")
        assert code == 0, f"{stdout}\n{stderr}"
        assert "\x1b" not in stdout
        assert "Summary" in stdout
        assert "Will write" in stdout
        assert "Setup finished" in stdout
        assert stdout.index("Summary") < stdout.index("Will write") < stdout.index("Setup finished")
        assert "Write these files?" not in stdout
        assert "?" not in stdout

    def test_a_second_run_in_the_same_folder_changes_no_file(
        self, tmp_path: Path, run: Runner, write_harness: ConfigWriter, tree_of: TreeReader
    ) -> None:
        write_harness(tmp_path)
        code, stdout, stderr = run(tmp_path, "init", "--config", "harness.yaml")
        assert code == 0, f"{stdout}\n{stderr}"
        before = tree_of(tmp_path)
        times = {name: (tmp_path / name).stat().st_mtime_ns for name in before}
        code, stdout, stderr = run(tmp_path, "init", "--config", "harness.yaml")
        assert code == 0, f"{stdout}\n{stderr}"
        assert tree_of(tmp_path) == before
        assert {name: (tmp_path / name).stat().st_mtime_ns for name in before} == times
