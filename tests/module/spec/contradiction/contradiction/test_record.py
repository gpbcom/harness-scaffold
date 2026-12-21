from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import List

from hscaffold.model.module.spec.clarification.question.question import ClarificationQuestion
from hscaffold.module.spec.clarification.clarification import SpecClarification
from hscaffold.module.spec.clarification.record.record import ClarificationRecord
from hscaffold.module.spec.contradiction.contradiction import ContradictionCheck
from tests.module.spec.contradiction.contradiction.helpers import ContradictionProject


class TestRecord:
    BOTH_HOLD = 3

    def _raise(self, project: ContradictionProject, run: str) -> List[ClarificationQuestion]:
        record = ClarificationRecord(project.root, run=run)
        flow = SpecClarification(project.root, project.tree(), record=record)
        return flow.raise_all([ContradictionCheck()], project.config())

    def _answer_both_hold(self, project: ContradictionProject) -> None:
        questions = self._raise(project, "first")
        assert len(questions) == 1
        answered = questions[0].answered(self.BOTH_HOLD, datetime.now(UTC))
        ClarificationRecord(project.root, run="first").write([answered])

    def test_a_question_answered_with_both_hold_is_not_raised_again(self, tmp_path: Path) -> None:
        project = ContradictionProject(tmp_path)
        before = project.snapshot()
        self._answer_both_hold(project)

        assert self._raise(project, "second") == []
        assert project.snapshot() == before

    def test_the_question_comes_back_when_the_second_statement_changes_its_value(self, tmp_path: Path) -> None:
        project = ContradictionProject(tmp_path)
        self._answer_both_hold(project)
        project.write(project.SECOND, project.page("UC-F4-01", "Second case", "12 seconds"))
        before = project.snapshot()

        questions = self._raise(project, "second")

        assert len(questions) == 1
        assert "12 seconds" in questions[0].finding
        assert project.snapshot() == before
