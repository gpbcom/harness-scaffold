from __future__ import annotations

import logging
from pathlib import Path

import pytest

from hscaffold.module.spec.duplicate.candidate.candidate import CandidatePairs
from hscaffold.module.spec.duplicate.duplicate import DuplicateCheck
from tests.module.spec.duplicate.duplicate.helpers import DuplicateProject
from tests.module.spec.duplicate.duplicate.stand_in_tool import SameAnswerAdapter


class TestQuestions:
    def test_customer_and_customers_give_one_question_and_write_nothing(self, tmp_path: Path) -> None:
        project = DuplicateProject(tmp_path)
        first = project.entity(1, "Customer")
        second = project.entity(2, "Customers")
        before = project.snapshot()
        check = DuplicateCheck()

        findings = check.questions(project.tree(), project.config())

        assert len(findings) == 1
        assert findings[0].page == first
        assert second in findings[0].finding
        assert check.notices == []
        assert project.snapshot() == before

    def test_a_persona_and_an_entity_with_the_same_name_give_no_question(self, tmp_path: Path) -> None:
        project = DuplicateProject(tmp_path)
        project.persona(1, "Customer")
        project.entity(1, "Customer")

        assert DuplicateCheck().questions(project.tree(), project.config()) == []

    def test_the_persona_questions_come_before_the_entity_ones(self, tmp_path: Path) -> None:
        project = DuplicateProject(tmp_path)
        entity = project.entity(1, "Invoice")
        project.entity(2, "Invoices")
        persona = project.persona(1, "Customer")
        project.persona(2, "Customers")

        findings = DuplicateCheck().questions(project.tree(), project.config())

        assert [finding.page for finding in findings] == [persona, entity]

    def test_a_pair_the_agent_clears_gives_no_question(self, tmp_path: Path) -> None:
        project = DuplicateProject(tmp_path)
        project.entity(1, "Customer")
        project.entity(2, "Customers")
        check = DuplicateCheck(adapter=SameAnswerAdapter(SameAnswerAdapter.DIFFERENT))

        assert check.questions(project.tree(), project.config(with_tool=True)) == []

    def test_a_page_whose_ids_check_fails_is_skipped_and_named_once(self, tmp_path: Path) -> None:
        project = DuplicateProject(tmp_path)
        first = project.entity(1, "Customer")
        project.entity(2, "Customers")
        failing = project.entity(3, "Customer", body="Sees E-F4-98 and E-F4-99.")
        check = DuplicateCheck()

        findings = check.questions(project.tree(), project.config())

        assert [finding.page for finding in findings] == [first]
        assert failing not in findings[0].finding
        assert check.notices == [DuplicateCheck.SKIPPED_NOTICE.format(count=1, pages=failing)]

    def test_an_unreadable_glossary_is_told_and_the_names_are_still_compared(self, tmp_path: Path) -> None:
        project = DuplicateProject(tmp_path)
        project.entity(1, "Customer")
        project.entity(2, "Customers")
        project.glossary(["| Customer | Client |"], header="| Term | Also called |")
        check = DuplicateCheck()

        findings = check.questions(project.tree(), project.config())

        assert len(findings) == 1
        assert CandidatePairs.UNREADABLE.format(page=project.GLOSSARY) in check.notices

    def test_the_notices_are_emptied_at_each_call(self, tmp_path: Path) -> None:
        project = DuplicateProject(tmp_path)
        project.entity(1, "Customer", body="Sees E-F4-99.")
        check = DuplicateCheck()
        check.questions(project.tree(), project.config())

        check.questions(project.tree(), project.config())

        assert len(check.notices) == 1

    def test_no_page_text_is_logged(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        project = DuplicateProject(tmp_path)
        project.entity(1, "Customer", body=SameAnswerAdapter.MARK)
        project.entity(2, "Customers", body=SameAnswerAdapter.MARK)
        check = DuplicateCheck(adapter=SameAnswerAdapter(SameAnswerAdapter.SAME))

        with caplog.at_level(logging.DEBUG):
            findings = check.questions(project.tree(), project.config(with_tool=True))

        assert len(findings) == 1
        assert SameAnswerAdapter.MARK not in caplog.text
