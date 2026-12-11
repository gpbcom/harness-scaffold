from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.reports.progress.report.progress_bars import ProgressBars

STEPS: List[Tuple[str, str]] = [("✅", "Gate"), ("⬜", "Waves"), ("🔄", "Verify"), ("⬜", "Review"), ("⬜", "Finish")]


class TestProgressBars:
    @pytest.mark.parametrize(
        ("done", "total", "expected"),
        [
            (0, 45, "▫️" * 10 + " 0%"),
            (18, 45, "🟦" * 4 + "▫️" * 6 + " 40%"),
            (2.5, 5, "🟦" * 5 + "▫️" * 5 + " 50%"),
            (1, 4, "🟦" * 3 + "▫️" * 7 + " 25%"),
            (44, 45, "🟦" * 10 + " 98%"),
            (45, 45, "🟩" * 10 + " 100%"),
            (3, 0, "▫️" * 10 + " 0%"),
        ],
    )
    def test_a_bar_has_ten_cells_its_colour_and_its_percentage(self, done: float, total: int, expected: str) -> None:
        bar = ProgressBars().bar(done, total)
        assert bar == expected
        cells = bar.rsplit(" ", 1)[0]
        assert cells.count("🟦") + cells.count("🟩") + cells.count("▫️") == 10

    def test_the_waves_count_done_once_every_task_of_the_plan_is_integrated(self) -> None:
        bars = ProgressBars()
        line = bars.steps_line(bars.step_states(STEPS, tasks_done=True))
        assert "🟦🟦🟦🟦🟦▫️▫️▫️▫️▫️ 50%" in line
        assert "2/5 done, now Verify" in line
        assert "✅ Waves" in line

    def test_the_waves_left_to_do_while_a_task_of_the_plan_is_not_integrated(self) -> None:
        bars = ProgressBars()
        line = bars.steps_line(bars.step_states(STEPS, tasks_done=False))
        assert "🟦🟦🟦▫️▫️▫️▫️▫️▫️▫️ 30%" in line
        assert "⬜ Waves" in line

    def test_a_fix_task_is_no_task_of_the_plan(self) -> None:
        line = ProgressBars().tasks_line(["K01", "K02"], ["K01", "FIX-tests/test_a.py", "FIX-backend/a.py"])
        assert line == "🧩 Tasks 🟦🟦🟦🟦🟦▫️▫️▫️▫️▫️ 50% · 1/2 plan tasks integrated"

    def test_each_file_of_the_plan_belongs_to_the_first_task_that_lists_it(self, tmp_path: Path) -> None:
        tasks = [{"id": "K01", "files": ["src/a.py"]}, {"id": "K02", "files": ["src/b.py", "src/a.py"]}]
        plan = tmp_path / "PLAN.md"
        plan.write_text(f"# Plan\n\n```json\n{json.dumps(tasks)}\n```\n", encoding="utf-8")
        bars = ProgressBars()
        assert bars.plan_file_owners(plan) == {"src/a.py": "K01", "src/b.py": "K02"}
        assert bars.plan_file_owners(tmp_path / "MISSING.md") == {}
