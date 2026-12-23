from __future__ import annotations

# Standard library imports
import io
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.exception import SETerminalNonInteractiveError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.spec.data.model.draft.draft import DataModelDraft
from hscaffold.model.module.spec.data.model.entity.entity import DataEntity
from hscaffold.model.module.spec.data.model.enums import EntityVerdict
from hscaffold.module.spec.data.model.review.review import DataModelReview


class TestDataModelReview:
    def _console(self, monkeypatch: pytest.MonkeyPatch, answers: str, interactive: bool = True) -> TerminalConsole:
        out = io.StringIO()
        keys = io.StringIO(answers)
        monkeypatch.setattr(out, "isatty", lambda: True)
        monkeypatch.setattr(keys, "isatty", lambda: interactive)
        self.out = out
        probe = ModeProbe(environment={"NO_COLOR": "1", "COLUMNS": "120", "TERM": "dumb"}, stdout=out, stdin=keys)
        return TerminalConsole(probe)

    def _entity(self, name: str = "Invoice", known: bool = True) -> DataEntity:
        return DataEntity.model_validate(
            {
                "name": name,
                "fields": [{"name": "total", "type": "Decimal"}],
                "relations": [{"target": "Customer", "description": "billed to"}],
                "states": ["Draft", "Paid"],
                "invariants": ["Total is never negative"],
                "questions": ["Are credit notes entities?"],
                "known": known,
            }
        )

    def _draft(self, *entities: DataEntity) -> DataModelDraft:
        return DataModelDraft(entities=list(entities))

    def _review(self, monkeypatch: pytest.MonkeyPatch, answers: str, interactive: bool = True) -> DataModelReview:
        return DataModelReview(self._console(monkeypatch, answers, interactive))

    def test_the_constants_name_the_keys_and_the_texts(self) -> None:
        assert DataModelReview.APPROVE_KEY == "a"
        assert DataModelReview.CHANGE_KEY == "c"
        assert DataModelReview.REJECT_KEY == "r"
        assert DataModelReview.CHOICE_QUESTION == "Approve, change or reject this entity"
        assert DataModelReview.PROPOSAL_TEXT == "{name} is not in the record: approve it to add it."
        assert DataModelReview.ANSWER_FROM == "a terminal"

    def test_show_prints_the_entity_with_its_fields_relations_states_invariants_and_questions(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        review = self._review(monkeypatch, "")
        review.show(self._entity(), 1, 2)
        text = self.out.getvalue()
        for expected in ("Invoice", "total", "Decimal", "Customer", "billed to", "Draft", "Paid"):
            assert expected in text
        assert "Total is never negative" in text
        assert "Are credit notes entities?" in text
        assert "is not in the record" not in text

    def test_show_says_an_unknown_entity_is_a_proposal_to_add(self, monkeypatch: pytest.MonkeyPatch) -> None:
        review = self._review(monkeypatch, "")
        review.show(self._entity("Refund", known=False), 1, 1)
        assert DataModelReview.PROPOSAL_TEXT.format(name="Refund") in self.out.getvalue()

    def test_a_known_entity_offers_approve_first_and_enter_approves_it(self, monkeypatch: pytest.MonkeyPatch) -> None:
        review = self._review(monkeypatch, "\n")
        verdicts = review.verdicts(self._draft(self._entity()))
        assert verdicts == [EntityVerdict.APPROVED]
        assert "(a/c/r) [a]" in self.out.getvalue()

    def test_an_unknown_entity_offers_reject_first_and_enter_rejects_it(self, monkeypatch: pytest.MonkeyPatch) -> None:
        review = self._review(monkeypatch, "\n")
        verdicts = review.verdicts(self._draft(self._entity("Refund", known=False)))
        assert verdicts == [EntityVerdict.REJECTED]
        assert "(r/a/c) [r]" in self.out.getvalue()

    @pytest.mark.parametrize(
        ("answer", "verdict"),
        [("a", EntityVerdict.APPROVED), ("c", EntityVerdict.CHANGED), ("r", EntityVerdict.REJECTED)],
    )
    def test_each_answer_gives_its_verdict(
        self, monkeypatch: pytest.MonkeyPatch, answer: str, verdict: EntityVerdict
    ) -> None:
        review = self._review(monkeypatch, f"{answer}\n")
        assert review.verdicts(self._draft(self._entity())) == [verdict]

    def test_every_entity_is_asked_in_turn_and_the_verdicts_keep_the_order(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        review = self._review(monkeypatch, "r\na\nc\n")
        draft = self._draft(self._entity("One"), self._entity("Two"), self._entity("Three"))
        verdicts = review.verdicts(draft)
        assert verdicts == [EntityVerdict.REJECTED, EntityVerdict.APPROVED, EntityVerdict.CHANGED]
        text = self.out.getvalue()
        assert text.index("One") < text.index("Two") < text.index("Three")

    def test_an_answer_that_is_not_offered_is_asked_again(self, monkeypatch: pytest.MonkeyPatch) -> None:
        review = self._review(monkeypatch, "x\nc\n")
        assert review.verdicts(self._draft(self._entity())) == [EntityVerdict.CHANGED]

    def test_no_terminal_raises_the_non_interactive_error(self, monkeypatch: pytest.MonkeyPatch) -> None:
        review = self._review(monkeypatch, "", interactive=False)
        with pytest.raises(SETerminalNonInteractiveError):
            review.verdicts(self._draft(self._entity()))

    def test_approved_keeps_only_the_approved_entities_in_order(self, monkeypatch: pytest.MonkeyPatch) -> None:
        review = self._review(monkeypatch, "")
        draft = self._draft(self._entity("One"), self._entity("Two"), self._entity("Three"), self._entity("Four"))
        verdicts: List[EntityVerdict] = [
            EntityVerdict.APPROVED,
            EntityVerdict.CHANGED,
            EntityVerdict.REJECTED,
            EntityVerdict.APPROVED,
        ]
        kept = review.approved(draft, verdicts)
        assert [entity.name for entity in kept.entities] == ["One", "Four"]

    def test_approved_with_nothing_approved_is_an_empty_draft(self, monkeypatch: pytest.MonkeyPatch) -> None:
        review = self._review(monkeypatch, "")
        kept = review.approved(self._draft(self._entity()), [EntityVerdict.REJECTED])
        assert kept.entities == []
