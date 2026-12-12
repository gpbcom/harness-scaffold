from __future__ import annotations

import json
import time
from pathlib import Path

from tests.e2e.inits.conftest import Answerer, Initialiser, Starter, TreeComparer, TreeReader
from tests.e2e.inits.terminal_session import TerminalSession


class TestInitResume:
    def wait_for_a_later_step_running(self, session: TerminalSession, state_file: Path, timeout_s: float = 600) -> None:
        deadline = time.monotonic() + timeout_s
        while time.monotonic() < deadline:
            if state_file.is_file():
                try:
                    steps = json.loads(state_file.read_text(encoding="utf-8"))["steps"]
                except (ValueError, KeyError, OSError):
                    steps = []
                if any(step["state"] == "running" and step["order"] > 1 for step in steps):
                    return
            assert session.process.poll() is None, f"The init ended before a later step ran:\n{session.output}"
            time.sleep(0.01)
        raise AssertionError(f"No later step was recorded running within {timeout_s} s:\n{session.output}")

    def test_a_killed_init_is_resumed_before_any_question_and_gives_the_files_of_an_uninterrupted_run(
        self,
        tmp_path: Path,
        start: Starter,
        answer_wizard: Answerer,
        init_project: Initialiser,
        assert_same_tree: TreeComparer,
    ) -> None:
        interrupted, uninterrupted = tmp_path / "interrupted", tmp_path / "uninterrupted"
        state_file = interrupted / ".hscaffold" / "setup.json"
        first = start(interrupted, "init")
        answer_wizard(first)
        first.send("y")
        self.wait_for_a_later_step_running(first, state_file)
        first.kill()
        assert state_file.is_file()

        second = start(interrupted, "init")
        second.expect("Resuming a setup that stopped at step", timeout_s=120)
        second.expect("Resume the setup?", timeout_s=120)
        second.send("y")
        second.expect("Setup finished", timeout_s=900)
        assert second.wait() == 0, second.output
        output = second.output
        step_one = output.find("Step 1 of 5")
        assert step_one == -1 or output.find("Resuming a setup that stopped at step") < step_one
        assert "already done, skipped" in output
        assert not state_file.exists()

        code, uninterrupted_output = init_project(uninterrupted)
        assert code == 0, uninterrupted_output
        assert_same_tree(uninterrupted, interrupted)

    def test_an_init_run_again_on_a_finished_setup_is_refused_and_changes_no_file(
        self, tmp_path: Path, start: Starter, init_project: Initialiser, tree_of: TreeReader
    ) -> None:
        folder = tmp_path / "project"
        code, output = init_project(folder)
        assert code == 0, output
        before = tree_of(folder)
        third = start(folder, "init")
        assert third.wait(timeout_s=120) == 1, third.output
        assert tree_of(folder) == before
