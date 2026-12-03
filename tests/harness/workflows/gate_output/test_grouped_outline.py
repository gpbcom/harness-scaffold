from __future__ import annotations

import json
from pathlib import Path

from tests.harness.workflows.helpers import RUN, TASKS, calls_of, gate_commands, simulate, step


class TestGroupedOutline:
    """TKT-7: the outline groups each task's files by folder, and the workflow gives the tasks flat lists."""

    def test_a_grouped_outline_gives_the_tasks_their_flat_file_lists(self, tmp_path: Path) -> None:
        grouped = [
            {**TASKS[0], "files": {"tests/": ["a.py", "b.py"], "": ["pyproject.toml"]}},
            {**TASKS[1], "files": {"src/deep/": ["a.py"]}},
        ]
        commands = gate_commands(**{"plan.py outline": step([json.dumps(grouped)])})
        ran = simulate(tmp_path, RUN, commands, {})
        prompts = " ".join(str(c["prompt"]) for c in calls_of(ran, "test-writer") + calls_of(ran, "implementer"))
        assert "Files you may change: tests/a.py, tests/b.py, pyproject.toml." in prompts
        assert "Files you may change: src/deep/a.py." in prompts

    def test_a_flat_outline_still_works(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {})
        prompts = " ".join(str(c["prompt"]) for c in calls_of(ran, "test-writer"))
        assert "Files you may change: tests/a.py." in prompts
