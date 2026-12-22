from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.enums import FindingKind, Impact, Severity
from hscaffold.model.module.qa.judge.answer.answer import TriageAnswer
from hscaffold.model.module.qa.judge.answer.exception import (
    SEInvalidTriageAnswerException,
    SETriageAnswerInvalidCandidate,
    SETriageAnswerInvalidImpact,
    SETriageAnswerInvalidKind,
    SETriageAnswerInvalidQuote,
    SETriageAnswerInvalidSeverity,
    SETriageAnswerInvalidSpecRefs,
    SETriageAnswerNoQuote,
    SETriageAnswerNoSeverity,
    SETriageAnswerNoSpecRefs,
    SETriageAnswerUnknownSpecRef,
)


def with_spec_refs(*ids: str) -> Dict[str, JsonValue]:
    refs: List[JsonValue] = list(ids)
    return {"spec-refs": refs}


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {"candidate": "CAND-1", "kind": "ambiguity", "impact": "low"}
    data.update(changes)
    return data


def a_bug_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data = a_data(
        kind="bug",
        severity="S2",
        **with_spec_refs("UC-A1-04"),
        quote="A line of the specification.",
    )
    data.update(changes)
    return data


def an_answer(**changes: JsonValue) -> TriageAnswer:
    return TriageAnswer.model_validate(a_data(**changes))


class TestTriageAnswer:
    def test_defaults(self) -> None:
        answer = an_answer()
        assert answer.severity is None
        assert answer.spec_refs == []
        assert answer.quote is None
        assert TriageAnswer.QUOTE_WORDS_MAX == 25

    @pytest.mark.parametrize("field", ["candidate", "kind", "impact"])
    def test_a_missing_required_key_is_located_at_its_key(self, field: str) -> None:
        data = a_data()
        del data[field]
        with pytest.raises(ValidationError) as caught:
            TriageAnswer.model_validate(data)
        assert caught.value.errors()[0]["loc"] == (field,)

    def test_full_valid_construction(self) -> None:
        answer = TriageAnswer(
            candidate="CAND-1",
            kind=FindingKind.BUG,
            impact=Impact.HIGH,
            severity=Severity.S1,
            spec_refs=["UC-A1-04", "BR-F8-03"],
            quote="A line of the specification.",
        )
        assert answer.kind is FindingKind.BUG
        assert answer.impact is Impact.HIGH
        assert answer.severity is Severity.S1
        assert answer.spec_refs == ["UC-A1-04", "BR-F8-03"]
        assert answer.quote == "A line of the specification."

    @pytest.mark.parametrize("kind", [kind.value for kind in FindingKind if kind is not FindingKind.BUG])
    def test_a_kind_other_than_a_bug_needs_no_citation(self, kind: str) -> None:
        assert an_answer(kind=kind).kind == FindingKind(kind)

    @pytest.mark.parametrize(
        ("field", "default"),
        [("severity", None), ("spec-refs", []), ("quote", None)],
    )
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        answer = an_answer(**{field: None})
        assert getattr(answer, field.replace("-", "_")) == default

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("candidate", "", SETriageAnswerInvalidCandidate),
            ("candidate", "two words", SETriageAnswerInvalidCandidate),
            ("candidate", 3, SETriageAnswerInvalidCandidate),
            ("candidate", None, SETriageAnswerInvalidCandidate),
            ("kind", "unknown", SETriageAnswerInvalidKind),
            ("kind", 3, SETriageAnswerInvalidKind),
            ("kind", None, SETriageAnswerInvalidKind),
            ("impact", "huge", SETriageAnswerInvalidImpact),
            ("impact", 2, SETriageAnswerInvalidImpact),
            ("impact", None, SETriageAnswerInvalidImpact),
            ("severity", "S5", SETriageAnswerInvalidSeverity),
            ("severity", 1, SETriageAnswerInvalidSeverity),
            ("spec-refs", "UC-A1-04", SETriageAnswerInvalidSpecRefs),
            ("spec-refs", ["not an id"], SETriageAnswerInvalidSpecRefs),
            ("spec-refs", ["UC-A1-04", "UC-A1-04"], SETriageAnswerInvalidSpecRefs),
            ("spec-refs", ["src/hscaffold/core/config.py"], SETriageAnswerInvalidSpecRefs),
            ("spec-refs", ["config.py:12"], SETriageAnswerInvalidSpecRefs),
            ("spec-refs", [3], SETriageAnswerInvalidSpecRefs),
            ("quote", "", SETriageAnswerInvalidQuote),
            ("quote", "   ", SETriageAnswerInvalidQuote),
            ("quote", " ".join(["word"] * 26), SETriageAnswerInvalidQuote),
            ("quote", 3, SETriageAnswerInvalidQuote),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_answer(**{field: bad})

    def test_the_message_of_an_exception_names_the_kebab_case_key(self) -> None:
        with pytest.raises(SETriageAnswerInvalidSpecRefs, match="spec-refs"):
            an_answer(**{"spec-refs": "UC-A1-04"})

    def test_a_bug_answer_with_a_citation_loads(self) -> None:
        answer = TriageAnswer.model_validate(a_bug_data())
        assert answer.kind is FindingKind.BUG
        assert answer.spec_refs == ["UC-A1-04"]

    def test_a_bug_answer_with_no_severity_is_refused(self) -> None:
        with pytest.raises(SETriageAnswerNoSeverity):
            TriageAnswer.model_validate(a_bug_data(severity=None))

    @pytest.mark.parametrize("spec_refs", [[], None])
    def test_a_bug_answer_with_no_spec_refs_is_refused(self, spec_refs: JsonValue) -> None:
        with pytest.raises(SETriageAnswerNoSpecRefs):
            TriageAnswer.model_validate(a_bug_data(**{"spec-refs": spec_refs}))

    def test_a_bug_answer_with_no_quote_is_refused(self) -> None:
        with pytest.raises(SETriageAnswerNoQuote):
            TriageAnswer.model_validate(a_bug_data(quote=None))

    def test_a_bug_answer_with_a_code_path_as_spec_ref_is_refused(self) -> None:
        with pytest.raises(SETriageAnswerInvalidSpecRefs):
            TriageAnswer.model_validate(a_bug_data(**with_spec_refs("src/app/main.py")))

    def test_a_bug_answer_with_a_quote_of_26_words_is_refused(self) -> None:
        with pytest.raises(SETriageAnswerInvalidQuote):
            TriageAnswer.model_validate(a_bug_data(quote=" ".join(["word"] * 26)))

    @pytest.mark.parametrize("words", [1, 25])
    def test_a_quote_of_at_most_25_words_loads(self, words: int) -> None:
        quote = " ".join(["word"] * words)
        assert TriageAnswer.model_validate(a_bug_data(quote=quote)).quote == quote

    def test_an_id_absent_from_the_context_is_refused_and_named(self) -> None:
        with pytest.raises(SETriageAnswerUnknownSpecRef, match="UC-A1-04"):
            TriageAnswer.model_validate(a_bug_data(), context={"known-ids": ["UC-A1-05"]})

    def test_an_unknown_id_is_refused_for_any_kind(self) -> None:
        with pytest.raises(SETriageAnswerUnknownSpecRef):
            TriageAnswer.model_validate(a_data(**with_spec_refs("UC-A1-04")), context={"known-ids": ["UC-A1-05"]})

    def test_known_ids_load(self) -> None:
        known: List[str] = ["UC-A1-04", "UC-A1-05"]
        answer = TriageAnswer.model_validate(a_bug_data(), context={"known-ids": known})
        assert answer.spec_refs == ["UC-A1-04"]

    def test_an_answer_loads_without_a_context(self) -> None:
        assert TriageAnswer.model_validate(a_bug_data()).spec_refs == ["UC-A1-04"]

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            an_answer().kind = FindingKind.BUG

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            an_answer(colour="red")

    def test_the_exceptions_derive_from_the_model_base(self) -> None:
        bases: List[type] = [SETriageAnswerInvalidKind, SETriageAnswerNoQuote, SETriageAnswerUnknownSpecRef]
        for exception in bases:
            assert issubclass(exception, SEInvalidTriageAnswerException)
        assert issubclass(SEInvalidTriageAnswerException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        answer = TriageAnswer.model_validate(a_bug_data())
        assert TriageAnswer.model_validate(answer.model_dump(by_alias=True)) == answer
        assert TriageAnswer.model_validate_json(answer.model_dump_json(by_alias=True)) == answer
