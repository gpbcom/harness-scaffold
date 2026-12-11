from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.exceptions import SEInvalidModelException
from hscaffold.models.managed.safety_scans.enums import SafetyScanAnswer, SafetyScanKind
from hscaffold.models.managed.safety_scans.findings.exceptions import SESafetyScanFindingInvalidPath
from hscaffold.models.managed.safety_scans.findings.safety_scan_finding import SafetyScanFinding
from hscaffold.models.managed.safety_scans.questions.exceptions import (
    SEInvalidSafetyScanQuestionException,
    SESafetyScanQuestionInvalidFinding,
    SESafetyScanQuestionInvalidOptions,
)
from hscaffold.models.managed.safety_scans.questions.safety_scan_question import SafetyScanQuestion


def a_finding() -> SafetyScanFinding:
    return SafetyScanFinding(path="skills/a.md", line=3, kind=SafetyScanKind.NETWORK, check="curl-pipe", what="w")


class TestSafetyScanQuestion:
    def test_defaults(self) -> None:
        question = SafetyScanQuestion(finding=a_finding())

        assert question.finding == a_finding()
        assert question.options == [SafetyScanAnswer.SKIP, SafetyScanAnswer.WRITE, SafetyScanAnswer.OTHER]
        assert question.recommended is SafetyScanAnswer.SKIP

    def test_full_valid_construction(self) -> None:
        options = [SafetyScanAnswer.WRITE, SafetyScanAnswer.OTHER]
        question = SafetyScanQuestion(finding=a_finding(), options=options)

        assert question.options == options
        assert question.recommended is SafetyScanAnswer.WRITE

    def test_none_becomes_the_default(self) -> None:
        question = SafetyScanQuestion.model_validate({"finding": a_finding(), "options": None})

        assert question.options == [SafetyScanAnswer.SKIP, SafetyScanAnswer.WRITE, SafetyScanAnswer.OTHER]

    def test_a_finding_given_as_a_mapping_is_validated(self) -> None:
        data = {"path": "a.md", "line": 1, "kind": "secret", "check": "key", "what": "w"}
        question = SafetyScanQuestion.model_validate({"finding": data})

        assert question.finding.path == "a.md"
        assert question.finding.kind is SafetyScanKind.SECRET

    def test_a_bad_mapping_raises_the_findings_own_exception(self) -> None:
        data = {"path": "/a.md", "line": 1, "kind": "secret", "check": "key", "what": "w"}

        with pytest.raises(SESafetyScanFindingInvalidPath):
            SafetyScanQuestion.model_validate({"finding": data})

    def test_options_given_as_values_become_members(self) -> None:
        question = SafetyScanQuestion.model_validate({"finding": a_finding(), "options": ["other", "write", "skip"]})

        assert question.options == [SafetyScanAnswer.OTHER, SafetyScanAnswer.WRITE, SafetyScanAnswer.SKIP]
        assert question.recommended is SafetyScanAnswer.OTHER

    @pytest.mark.parametrize("finding", [5, "a.md", None, ["a"]])
    def test_a_non_finding_is_refused(self, finding: JsonValue) -> None:
        with pytest.raises(SESafetyScanQuestionInvalidFinding):
            SafetyScanQuestion.model_validate({"finding": finding})

    @pytest.mark.parametrize(
        "options",
        [
            ["write"],
            ["skip", "write", "other", "write", "skip"],
            ["write", "write", "other"],
            ["skip", "write"],
            ["skip", "other"],
            ["skip"],
            [],
            ["write", "other", "maybe"],
            ["write", "other", 5],
            "write",
            5,
            {"write": "other"},
        ],
    )
    def test_rejects_bad_values(self, options: JsonValue) -> None:
        data: Dict[str, JsonValue] = {"finding": {"path": "a", "line": 1, "kind": "secret", "check": "k", "what": "w"}}
        data["options"] = options

        with pytest.raises(SESafetyScanQuestionInvalidOptions):
            SafetyScanQuestion.model_validate(data)

    @pytest.mark.parametrize(
        "options",
        [
            ["write", "other"],
            ["skip", "write", "other"],
            ["other", "skip", "write"],
        ],
    )
    def test_accepts_two_to_four_distinct_options_with_write_and_other(self, options: List[str]) -> None:
        question = SafetyScanQuestion.model_validate({"finding": a_finding(), "options": options})

        assert [answer.value for answer in question.options] == options
        assert question.recommended.value == options[0]

    @pytest.mark.parametrize(
        "exception",
        [SESafetyScanQuestionInvalidFinding, SESafetyScanQuestionInvalidOptions],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidSafetyScanQuestionException)
        assert issubclass(SEInvalidSafetyScanQuestionException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            SafetyScanQuestion.model_validate({"finding": a_finding(), "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        question = SafetyScanQuestion(finding=a_finding())

        with pytest.raises(ValidationError):
            question.options = [SafetyScanAnswer.WRITE, SafetyScanAnswer.OTHER]

    def test_round_trip(self) -> None:
        question = SafetyScanQuestion(finding=a_finding(), options=[SafetyScanAnswer.WRITE, SafetyScanAnswer.OTHER])

        assert SafetyScanQuestion.model_validate(question.model_dump(by_alias=True)) == question
        assert SafetyScanQuestion.model_validate(question.model_dump(mode="json", by_alias=True)) == question
        assert question.model_dump(mode="json", by_alias=True)["options"] == ["write", "other"]
