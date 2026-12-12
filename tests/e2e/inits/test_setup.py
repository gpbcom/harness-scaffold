from __future__ import annotations

from pathlib import Path
from typing import List

from hscaffold.config.harness_config_file import HarnessConfigFile
from tests.e2e.inits.conftest import PROJECT_NAME, Answerer, Initialiser, Starter


class TestInitSetup:
    def test_the_screens_come_in_order_and_the_setup_ends_with_a_healthy_done_screen(
        self, tmp_path: Path, start: Starter, answer_wizard: Answerer
    ) -> None:
        session = start(tmp_path / "project", "init")
        answer_wizard(session)
        session.send("y")
        session.expect("Setup finished", timeout_s=900)
        code = session.wait()
        output = session.output
        assert code == 0, output
        markers: List[str] = [
            "Harness-Scaffold project setup",
            *[f"Step {number} of 5" for number in range(1, 6)],
            "Write these files?",
            f"Generating {PROJECT_NAME}",
            f"Setup finished: {PROJECT_NAME}",
        ]
        position = 0
        for marker in markers:
            found = output.find(marker, position)
            assert found >= 0, f"{marker!r} is missing or out of order in:\n{output}"
            position = found
        assert "Setup finished with problems" not in output

    def test_harness_yaml_is_saved_and_loads_and_the_state_file_is_gone(
        self, tmp_path: Path, init_project: Initialiser
    ) -> None:
        folder = tmp_path / "project"
        code, output = init_project(folder)
        assert code == 0, output
        config = HarnessConfigFile().load(folder / "harness.yaml")
        assert config.project.name == PROJECT_NAME
        assert not (folder / ".hscaffold" / "setup.json").exists()
        assert (folder / ".git").is_dir()
