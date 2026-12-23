from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.spec.clarification.edit.edit import ClarificationEdit
from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.model.module.spec.clarification.finding.finding import ClarificationFinding
from hscaffold.model.module.spec.clarification.option.option import ClarificationOption
from hscaffold.module.spec.clarification.record.record import ClarificationRecord
from tests.module.spec.clarification.clarification.helpers import ClarificationProject
from tests.module.spec.clarification.clarification.stand_in_check import StandInCheck


class TestMergeAnswer:
    OTHER = "b.md"
    OTHER_LINES = ["See the board page.", "The cards are listed on the board page."]

    def _other(self, project: ClarificationProject) -> Path:
        page = project.specs / self.OTHER
        page.write_text("\n".join(self.OTHER_LINES) + "\n", encoding="utf-8")
        project.tree.add(page)
        return page

    def _edits(self, project: ClarificationProject) -> List[ClarificationEdit]:
        return [
            project.edit(3, "The dashboard should update quickly."),
            ClarificationEdit(page=self.OTHER, line=1, before=self.OTHER_LINES[0], after="See the dashboard page."),
            ClarificationEdit(
                page=self.OTHER,
                line=2,
                before=self.OTHER_LINES[1],
                after="The cards are listed on the dashboard page.",
            ),
        ]

    def _check(self, edits: List[ClarificationEdit]) -> StandInCheck:
        options = [
            ClarificationOption(label="Merge into the dashboard page", edit=edits[0], more_edits=edits[1:]),
            ClarificationOption(label="Keep both pages"),
        ]
        finding = ClarificationFinding(
            check=ClarificationCheck.WORDING,
            page=ClarificationProject.PAGE,
            line=3,
            finding="Two pages describe one entity.",
            options=options,
        )
        return StandInCheck(lambda: [finding])

    def _bytes(self, project: ClarificationProject) -> Tuple[bytes, bytes]:
        return project.page.read_bytes(), (project.specs / self.OTHER).read_bytes()

    def _recorded(self, root: Path) -> Dict[str, Optional[str]]:
        (path,) = (root / ClarificationRecord.FOLDER).glob("*.json")
        (entry,) = json.loads(path.read_text(encoding="utf-8"))["questions"]
        return {"answer": str(entry["answer"]), "applied": entry["applied"]}

    def test_picking_the_option_and_y_writes_all_three_edits_and_records_it_applied(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers="1\ny\n")
        other = self._other(project)
        flow = project.clarification()
        questions = flow.raise_all([self._check(self._edits(project))], project.config)
        (question,) = flow.settle(questions, 0, ExitCode.SUCCESS)
        assert project.page_lines() == [
            "# Board",
            "",
            "The dashboard should update quickly.",
            "It lists the cards.",
        ]
        assert other.read_text(encoding="utf-8") == (
            "See the dashboard page.\nThe cards are listed on the dashboard page.\n"
        )
        assert str(question.answer) == "1"
        assert question.applied is True
        assert self._recorded(tmp_path) == {"answer": "1", "applied": True}

    def test_every_edit_is_shown_in_order_before_the_one_confirmation(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers="1\ny\n")
        self._other(project)
        edits = self._edits(project)
        flow = project.clarification()
        flow.settle(flow.raise_all([self._check(edits)], project.config), 0, ExitCode.SUCCESS)
        out = project.out.getvalue()
        assert out.count("Write this edit?") == 1
        shown = [line for edit in edits for line in (f"- {edit.before}", f"+ {edit.after}")]
        places = [out.index(line) for line in shown]
        assert places == sorted(places)
        assert places[-1] < out.index("Write this edit?")

    @pytest.mark.parametrize(
        ("answers", "interrupt_after"),
        [("1\nn\n", None), ("1\n\n", None), ("1\ny\n", 1)],
        ids=["n", "enter", "ctrl-c"],
    )
    def test_a_declined_confirmation_writes_nothing_and_records_the_number_not_applied(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, answers: str, interrupt_after: Optional[int]
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers=answers)
        self._other(project)
        held = self._bytes(project)
        if interrupt_after is not None:
            project.interrupt_after(interrupt_after)
        flow = project.clarification()
        questions = flow.raise_all([self._check(self._edits(project))], project.config)
        (question,) = flow.settle(questions, 0, ExitCode.SUCCESS)
        assert self._bytes(project) == held
        assert str(question.answer) == "1"
        assert question.applied is False
        assert self._recorded(tmp_path) == {"answer": "1", "applied": False}

    def test_a_page_changed_before_the_answer_writes_nothing_and_leaves_the_question_open(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers="1\ny\n")
        other = self._other(project)
        flow = project.clarification()
        questions = flow.raise_all([self._check(self._edits(project))], project.config)
        other.write_text("See the board page.\nSomeone rewrote this line.\n", encoding="utf-8")
        held = self._bytes(project)
        (question,) = flow.settle(questions, 0, ExitCode.SUCCESS)
        out = " ".join(project.out.getvalue().split())
        assert "WARN The edit was not written: " in out
        assert "The question stays open." in out
        assert self._bytes(project) == held
        assert question.answer is None
        assert not question.is_closed
        assert ClarificationRecord(tmp_path).closed() == set()

    def test_an_option_without_more_edits_writes_its_one_edit_as_before(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, answers="1\ny\n")
        other = self._other(project)
        held = other.read_bytes()
        (question,) = project.asked(project.finding())
        assert project.page_lines()[2] == project.AFTER
        assert other.read_bytes() == held
        assert project.out.getvalue().count("Proposed edit, ") == 1
        assert question.applied is True
