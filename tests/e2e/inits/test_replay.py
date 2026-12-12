from __future__ import annotations

import shutil
from pathlib import Path

from tests.e2e.inits.conftest import Initialiser, Starter, TreeComparer


class TestInitReplay:
    def test_the_saved_harness_yaml_replayed_in_another_folder_gives_the_same_files(
        self, tmp_path: Path, start: Starter, init_project: Initialiser, assert_same_tree: TreeComparer
    ) -> None:
        original, replayed = tmp_path / "original", tmp_path / "replayed"
        code, output = init_project(original)
        assert code == 0, output
        replayed.mkdir()
        shutil.copyfile(original / "harness.yaml", replayed / "harness.yaml")
        session = start(replayed, "init", "--config", "harness.yaml")
        assert session.wait(timeout_s=900) == 0, session.output
        assert_same_tree(original, replayed)
