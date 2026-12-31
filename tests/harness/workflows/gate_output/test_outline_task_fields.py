from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from tests.harness.workflows.helpers import RUN, TASKS, calls_of, gate_commands, repo_root, simulate, step

NOT_READ = "The plan outline or the integrated tasks could not be read"
WORKERS = ("test-writer", "implementer", "verifier", "reviewer")


class TestOutlineTaskFields:
    """TKT-7, L-215: an outline part whose tasks lost a field the run reads is asked again, never a run with no wave.

    In T9.28's run wf_d0668034-cc6 the haiku runner of outline part 1/2 relayed a valid JSON list but dropped the
    ``"wave"`` of task K14, which ``plan.py outline`` had printed. The number of waves became NaN, the wave loop never
    ran, and the run went to Verify and Review with no task integrated: the reviewer sent all 29 tasks to one fixer.
    A part is now refused unless each task has a string ``id``, ``title`` and ``agent``, an integer ``wave`` of at least
    1, a ``depends_on`` list and its ``files``; and the joined outline stops the run at its gate if a task still lacks
    one.
    """

    def without(self, field: str, value: JsonValue = None) -> List[Dict[str, JsonValue]]:
        tasks = [dict(task) for task in TASKS]
        if value is None:
            del tasks[1][field]
        else:
            tasks[1][field] = value
        return tasks

    def relayed(self, tasks: List[Dict[str, JsonValue]]) -> Dict[str, JsonValue]:
        return {"exit_code": 0, "output": ["HS_STEP=outline", json.dumps(tasks), "HS_EXIT_CODE=outline:0", "HS_DONE"]}

    def outline_calls(self, ran: Dict[str, JsonValue]) -> List[Dict[str, JsonValue]]:
        return [c for c in calls_of(ran, "runner") if str(c["label"]).startswith("outline")]

    def test_a_part_whose_task_lost_its_wave_is_asked_again(self, tmp_path: Path) -> None:
        bad = self.relayed(self.without("wave"))
        ran = simulate(tmp_path, RUN, gate_commands(), {}, replies=["shell", bad])
        assert [c["label"] for c in self.outline_calls(ran)] == ["outline 1/1 T9.99", "outline 1/1 T9.99"]
        assert [c["label"] for c in calls_of(ran, "implementer")] == ["K02 implementer"]
        assert ran["result"]["awaitingReview"] is True

    @pytest.mark.parametrize(
        ("field", "value"),
        [
            ("id", None),
            ("title", None),
            ("agent", None),
            ("depends_on", None),
            ("files", None),
            ("wave", 0),
            ("wave", "2"),
            ("wave", 1.5),
            ("agent", 3),
            ("depends_on", "K01"),
            ("files", "src/a.py"),
        ],
    )
    def test_a_part_whose_task_lost_or_bent_a_field_is_asked_again(
        self, tmp_path: Path, field: str, value: JsonValue
    ) -> None:
        bad = self.relayed(self.without(field, value))
        ran = simulate(tmp_path, RUN, gate_commands(), {}, replies=["shell", bad])
        assert len(self.outline_calls(ran)) == 2
        assert ran["result"]["awaitingReview"] is True

    def test_files_grouped_by_folder_count_as_files(self, tmp_path: Path) -> None:
        grouped = self.without("files", {"src/": ["a.py"]})
        ran = simulate(tmp_path, RUN, gate_commands(**{"plan.py outline": step([json.dumps(grouped)])}), {})
        assert len(self.outline_calls(ran)) == 1
        assert ran["result"]["awaitingReview"] is True

    def test_the_retry_is_told_which_task_lost_which_field(self, tmp_path: Path) -> None:
        bad = self.relayed(self.without("wave"))
        ran = simulate(tmp_path, RUN, gate_commands(), {}, replies=["shell", bad])
        retry = str(self.outline_calls(ran)[1]["prompt"])
        assert "task K02 has no integer wave of at least 1" in retry

    def test_a_part_whose_task_lacks_its_wave_at_every_attempt_stops_before_any_wave(self, tmp_path: Path) -> None:
        bad = self.relayed(self.without("wave"))
        ran = simulate(tmp_path, RUN, gate_commands(), {}, replies=["shell", bad, bad, bad])
        assert len(self.outline_calls(ran)) == 3
        assert ran["result"]["stopped"] == NOT_READ
        assert any("task K02 has no integer wave" in str(p) for p in ran["result"]["problems"])
        for kind in WORKERS:
            assert calls_of(ran, kind) == [], kind

    def test_a_joined_outline_without_a_wave_stops_at_the_gate_never_skipping_the_waves(self, tmp_path: Path) -> None:
        source = (repo_root() / RUN).read_text(encoding="utf-8")
        declared = "{ name: 'outline', json: 'tasks', "
        assert source.count(declared) == 1
        undeclared = tmp_path / "ticket-run.js"
        undeclared.write_text(source.replace(declared, "{ name: 'outline', "), encoding="utf-8")
        commands = gate_commands(**{"plan.py outline": step([json.dumps(self.without("wave"))])})
        ran = simulate(tmp_path, str(undeclared), commands, {})
        assert ran["result"]["stopped"] == NOT_READ
        assert ran["result"]["problems"] == ["plan outline: task K02 has no integer wave of at least 1"]
        for kind in WORKERS:
            assert calls_of(ran, kind) == [], kind
