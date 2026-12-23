from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

import pytest
from pydantic import JsonValue

from tests.harness.ticket_tree.helpers import (
    TICKET,
    TICKET_FOLDER,
    make_repo,
    run,
    run_json,
    state_path,
    worker_writes,
)

FIRST = "src/first/one.py"
SECOND = "src/second/two.py"
ADDED = "src/first/more.py"


class TestTicketTreeChangedTask:
    """TKT-11: an integrated task whose definition the person changed afterwards is run again.

    In T7.08 a test file had to be added to the integrated task K11: a re-run would have skipped it, so a new task K18
    was written by hand.
    """

    def task(self, ident: str, files: List[str], depends_on: List[str]) -> Dict[str, JsonValue]:
        return {
            "id": ident,
            "title": ident,
            "agent": "implementer",
            "depends_on": list(depends_on),
            "files": list(files),
            "brief": f"Build {ident}.",
            "done_when": "It passes.",
            "interface": "",
            "wave": 1 + len(depends_on),
        }

    def write_plan(self, main: Path, graph: List[Dict[str, JsonValue]]) -> None:
        text = f"# Plan\n\n**Plan:** 🟢 Approved\n\n```json\n{json.dumps(graph, indent=2)}\n```\n"
        (main / TICKET_FOLDER / "PLAN.md").write_text(text, encoding="utf-8")

    def graph(self, main: Path) -> List[Dict[str, JsonValue]]:
        text = (main / TICKET_FOLDER / "PLAN.md").read_text(encoding="utf-8")
        loaded: List[Dict[str, JsonValue]] = json.loads(text.split("```json\n")[1].split("\n```")[0])
        return loaded

    def checkout(self, tmp_path: Path) -> Path:
        main = make_repo(tmp_path)
        self.write_plan(main, [self.task("K01", [FIRST], []), self.task("K02", [SECOND], ["K01"])])
        assert run(main, "prepare").returncode == 0
        worker_writes(main, "w1", "K01", {FIRST: "ONE = 1\n"})
        run_json(main, "integrate", "--task", "K01")
        worker_writes(main, "w2", "K02", {SECOND: "TWO = 2\n"})
        run_json(main, "integrate", "--task", "K02")
        return main

    def change(self, main: Path, field: str, value: JsonValue) -> None:
        graph = self.graph(main)
        graph[0][field] = value
        self.write_plan(main, graph)

    @pytest.mark.parametrize(
        ("field", "value"),
        [
            ("files", [FIRST, "tests/test_one.py"]),
            ("brief", "Build K01 and its test."),
            ("done_when", "The new test passes."),
            ("interface", "ONE: int"),
        ],
    )
    def test_a_task_changed_since_its_integration_is_listed_as_changed_and_its_dependant_stays(
        self, tmp_path: Path, field: str, value: JsonValue
    ) -> None:
        main = self.checkout(tmp_path)
        self.change(main, field, value)
        status = run_json(main, "status")
        assert status["integrated"] == ["K02"]
        assert status["changed"] == ["K01"]
        assert run_json(main, "prepare")["integrated"] == ["K02"]

    def test_a_task_integrated_again_counts_as_integrated_with_its_new_definition(self, tmp_path: Path) -> None:
        main = self.checkout(tmp_path)
        self.change(main, "brief", "Build K01 again.")
        worker_writes(main, "w3", "K01", {FIRST: "ONE = 11\n"})
        run_json(main, "integrate", "--task", "K01")
        status = run_json(main, "status")
        assert status["integrated"] == ["K01", "K02"]
        assert status["changed"] == []

    def test_a_title_or_the_order_of_the_files_is_no_change(self, tmp_path: Path) -> None:
        main = self.checkout(tmp_path)
        self.change(main, "title", "A better title")
        self.change(main, "files", [FIRST, FIRST])
        assert run_json(main, "status")["changed"] == []

    def test_a_task_integrated_with_no_recorded_definition_stays_integrated(self, tmp_path: Path) -> None:
        main = self.checkout(tmp_path)
        path = state_path(main, TICKET)
        state = json.loads(path.read_text(encoding="utf-8"))
        del state["definitions"]
        path.write_text(json.dumps(state), encoding="utf-8")
        self.change(main, "brief", "Another brief.")
        status = run_json(main, "status")
        assert status["integrated"] == ["K01", "K02"]
        assert status["changed"] == []

    def test_a_file_adopted_by_an_integrated_task_is_no_change(self, tmp_path: Path) -> None:
        main = self.checkout(tmp_path)
        (main / ADDED).write_text("MORE = 3\n", encoding="utf-8")
        adopted = run_json(main, "adopt", "--task", "K01", "--path", ADDED)["adopted"]
        assert adopted == [{"task": "K01", "file": ADDED}]
        assert run_json(main, "status")["changed"] == []

    def test_a_new_file_a_fixer_adds_under_its_task_folder_is_no_change(self, tmp_path: Path) -> None:
        main = self.checkout(tmp_path)
        worker_writes(main, "w3", "FIX-K01+K02", {ADDED: "MORE = 3\n"})
        assert run_json(main, "integrate", "--task", "FIX-K01+K02")["added"] == [{"task": "K01", "file": ADDED}]
        assert run_json(main, "status")["changed"] == []

    def test_an_adoption_keeps_a_change_already_approved(self, tmp_path: Path) -> None:
        main = self.checkout(tmp_path)
        self.change(main, "brief", "Another brief.")
        (main / ADDED).write_text("MORE = 3\n", encoding="utf-8")
        run_json(main, "adopt", "--task", "K01", "--path", ADDED)
        assert run_json(main, "status")["changed"] == ["K01"]
