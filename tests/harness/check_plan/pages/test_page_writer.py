from __future__ import annotations

# Standard library imports
import copy
import json
import re
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.plans.answers.answer_waves import AnswerWaves
from bootstrap_harness.plans.commands.plan_command import PlanCommand
from bootstrap_harness.plans.models.exceptions import SEPlanError
from bootstrap_harness.plans.rendering.plan_page import PlanPage
from bootstrap_harness.plans.rendering.plan_writer import PlanWriter

TICKET = "T9.01"
TICKET_TEXT = (
    "# T9.01: A title\n\n**Status:** Planned\n\n## Assumptions\n\n"
    "- The first assumption.\n- The second assumption,\n  continued on a second line.\n\n## Other\n\nText.\n"
)
ANSWER: JsonTypes.Object = {
    "summary": "What the plan does.",
    "assumptions": ["An assumption of the planner."],
    "tasks": [
        {
            "id": "K01",
            "title": "Tests of the thing",
            "agent": "test-writer",
            "depends_on": [],
            "files": ["tests/test_thing.py"],
            "brief": "Write the tests.",
            "done_when": "They fail.",
            "interface": "",
            "changes": [],
        },
        {
            "id": "K02",
            "title": "Build the thing",
            "agent": "implementer",
            "depends_on": ["K01"],
            "files": ["src/thing.py"],
            "brief": "Write the code.",
            "done_when": "They pass.",
            "interface": "class Thing: def run(self) -> None",
            "changes": [],
        },
    ],
}


class TestPageWriter:
    def _root(self, tmp_path: Path, ticket_text: str = TICKET_TEXT) -> Path:
        folder = tmp_path / "docs" / "tickets" / TICKET
        folder.mkdir(parents=True)
        if ticket_text:
            (folder / "TICKET.md").write_text(ticket_text, encoding="utf-8")
        return tmp_path

    def _plan(self, root: Path) -> Path:
        return root / "docs" / "tickets" / TICKET / "PLAN.md"

    def _answer_file(self, root: Path, answer: JsonTypes.Object) -> Path:
        path = root / "answer.json"
        path.write_text(json.dumps(answer), encoding="utf-8")
        return path

    def _page(self, assumptions: List[str], answer: JsonTypes.Object) -> str:
        graph = AnswerWaves().graph(answer["tasks"])  # type: ignore[arg-type]
        bullets = "\n".join(f"- {text}" for text in assumptions) if assumptions else "None."
        page = (
            f"# 🎫 {TICKET}: A title\n\n**Plan:** 🟡 Awaiting approval\n\n## 📑 Summary\n\n{answer['summary']}\n\n"
            f"## 🧐 Assumptions\n\n{bullets}\n\n## 🕸️ Task graph\n\n"
            f"```json\n{json.dumps(graph, indent=2, ensure_ascii=False)}\n```\n"
        )
        return PlanPage().render(page)

    def _journal(self, config: Path, main: Path, answer: JsonTypes.Object) -> None:
        session = config / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(main.resolve())) / "session"
        run = session / "subagents" / "workflows" / "wf_ticket-plan"
        run.mkdir(parents=True)
        events: List[JsonTypes.Object] = [
            {"type": "launched"},
            {"type": "started", "key": "k1", "label": f"planner {TICKET}"},
            {"type": "result", "key": "k1", "result": answer},
        ]
        (run / "journal.jsonl").write_text("\n".join(json.dumps(event) for event in events) + "\n", encoding="utf-8")

    def test_the_text_is_the_page_the_scribe_was_told_to_write(self) -> None:
        text = PlanWriter().text(TICKET, "A title", ANSWER, ["The first assumption."])
        assert text == self._page(["The first assumption.", "An assumption of the planner."], ANSWER)

    def test_no_assumption_at_all_is_written_as_none(self) -> None:
        answer = copy.deepcopy(ANSWER)
        answer["assumptions"] = []
        assert PlanWriter().text(TICKET, "A title", answer, []) == self._page([], answer)

    def test_a_cycle_is_refused(self) -> None:
        answer = copy.deepcopy(ANSWER)
        answer["tasks"][0]["depends_on"] = ["K02"]  # type: ignore[index]
        with pytest.raises(SEPlanError):
            PlanWriter().text(TICKET, "A title", answer, [])

    def test_write_writes_the_plan_and_returns_the_graph(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        graph = PlanWriter().write(root, TICKET, ANSWER)
        expected = self._page(
            [
                "The first assumption.",
                "The second assumption, continued on a second line.",
                "An assumption of the planner.",
            ],
            ANSWER,
        )
        assert self._plan(root).read_text(encoding="utf-8") == expected
        assert graph == AnswerWaves().graph(ANSWER["tasks"])  # type: ignore[arg-type]

    def test_the_plan_written_passes_check_and_render_leaves_it_alone(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        PlanWriter().write(root, TICKET, ANSWER)
        before = self._plan(root).read_bytes()
        assert PlanCommand(root=root).main(["check", "--ticket", TICKET]) == 0
        assert PlanCommand(root=root).main(["render", "--ticket", TICKET]) == 0
        assert self._plan(root).read_bytes() == before

    @pytest.mark.parametrize("ticket_text", ["", "No title here.\n\n## Assumptions\n\n- One.\n"])
    def test_a_ticket_missing_or_without_a_title_is_refused_and_writes_nothing(
        self, tmp_path: Path, ticket_text: str
    ) -> None:
        root = self._root(tmp_path, ticket_text)
        with pytest.raises(SEPlanError):
            PlanWriter().write(root, TICKET, ANSWER)
        assert not self._plan(root).exists()

    def test_the_command_writes_from_an_answer_file_and_prints_the_shape(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        root = self._root(tmp_path)
        answer_file = self._answer_file(root, ANSWER)
        code = PlanCommand(root=root).main(["write", "--ticket", TICKET, "--answer", str(answer_file)])
        last = capsys.readouterr().out.strip().splitlines()[-1]
        assert code == 0
        assert last == json.dumps({"tasks": 2, "waves": 2, "widest": 1})
        assert self._plan(root).is_file()

    def test_an_empty_field_is_refused_and_writes_nothing(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        root = self._root(tmp_path)
        answer = copy.deepcopy(ANSWER)
        answer["tasks"][0]["brief"] = ""  # type: ignore[index]
        answer_file = self._answer_file(root, answer)
        code = PlanCommand(root=root).main(["write", "--ticket", TICKET, "--answer", str(answer_file)])
        lines = capsys.readouterr().out.splitlines()
        assert code == 1
        assert any(line.startswith("tasks[0].brief: ") for line in lines)
        assert not self._plan(root).exists()

    def test_an_empty_field_leaves_an_existing_plan_byte_identical(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        self._plan(root).write_text("# Old plan\n", encoding="utf-8")
        before = self._plan(root).read_bytes()
        answer = copy.deepcopy(ANSWER)
        answer["tasks"][0]["brief"] = ""  # type: ignore[index]
        answer_file = self._answer_file(root, answer)
        assert PlanCommand(root=root).main(["write", "--ticket", TICKET, "--answer", str(answer_file)]) == 1
        assert self._plan(root).read_bytes() == before

    def test_without_an_answer_file_the_command_reads_the_workflow_journal(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root = self._root(tmp_path / "main")
        config = tmp_path / "config"
        self._journal(config, root, ANSWER)
        monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(config))
        assert PlanCommand(root=root).main(["write", "--ticket", TICKET]) == 0
        assert self._plan(root).is_file()

    def test_without_a_journal_the_command_returns_1_and_writes_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root = self._root(tmp_path / "main")
        config = tmp_path / "config"
        config.mkdir()
        monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(config))
        assert PlanCommand(root=root).main(["write", "--ticket", TICKET]) == 1
        assert not self._plan(root).exists()

    def test_a_ticket_id_that_is_not_one_exits_2(self, tmp_path: Path) -> None:
        with pytest.raises(SystemExit) as raised:
            PlanCommand(root=tmp_path).main(["write", "--ticket", "T9"])
        assert raised.value.code == 2
