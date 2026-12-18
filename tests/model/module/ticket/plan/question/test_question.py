from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.plan.question.enums import PlanQuestionAnswer, PlanQuestionKind
from hscaffold.model.module.ticket.plan.question.exception import (
    SEInvalidPlanQuestionException,
    SEPlanQuestionInvalidFinding,
    SEPlanQuestionInvalidKind,
    SEPlanQuestionInvalidOptions,
    SEPlanQuestionInvalidSubject,
    SEPlanQuestionInvalidTarget,
    SEPlanQuestionInvalidTaskIds,
)
from hscaffold.model.module.ticket.plan.question.question import PlanQuestion


def valid_data() -> Dict[str, JsonValue]:
    return {
        "kind": "requirement",
        "subject": "REQ-T01-02",
        "finding": "No task covers this requirement.",
        "options": ["add-task", "keep", "other"],
    }


class TestPlanQuestion:
    def test_defaults(self) -> None:
        question = PlanQuestion.model_validate(valid_data())

        assert question.task_ids == []
        assert question.target is None
        for name in ("kind", "subject", "finding", "options"):
            assert PlanQuestion.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        question = PlanQuestion.model_validate(
            {
                "kind": PlanQuestionKind.COMPOSE_FILE,
                "subject": " compose.yaml, Dockerfile ",
                "finding": " The compose file changed. ",
                "options": [PlanQuestionAnswer.CHANGE_FILE, "keep", PlanQuestionAnswer.OTHER],
                "task-ids": [" K01 ", "K02"],
                "target": " compose.yaml ",
            }
        )

        assert question.kind is PlanQuestionKind.COMPOSE_FILE
        assert question.subject == "compose.yaml, Dockerfile"
        assert question.finding == "The compose file changed."
        assert question.options == [PlanQuestionAnswer.CHANGE_FILE, PlanQuestionAnswer.KEEP, PlanQuestionAnswer.OTHER]
        assert question.task_ids == ["K01", "K02"]
        assert question.target == "compose.yaml"

    @pytest.mark.parametrize(("field", "default"), [("task-ids", []), ("target", None)])
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        data = valid_data()
        data[field] = None

        question = PlanQuestion.model_validate(data)

        assert getattr(question, field.replace("-", "_")) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("kind", "screen", SEPlanQuestionInvalidKind),
            ("kind", "", SEPlanQuestionInvalidKind),
            ("kind", 5, SEPlanQuestionInvalidKind),
            ("kind", None, SEPlanQuestionInvalidKind),
            ("subject", "", SEPlanQuestionInvalidSubject),
            ("subject", "   ", SEPlanQuestionInvalidSubject),
            ("subject", 5, SEPlanQuestionInvalidSubject),
            ("subject", None, SEPlanQuestionInvalidSubject),
            ("finding", "", SEPlanQuestionInvalidFinding),
            ("finding", "  ", SEPlanQuestionInvalidFinding),
            ("finding", 5, SEPlanQuestionInvalidFinding),
            ("finding", None, SEPlanQuestionInvalidFinding),
            ("options", None, SEPlanQuestionInvalidOptions),
            ("options", "keep", SEPlanQuestionInvalidOptions),
            ("options", [], SEPlanQuestionInvalidOptions),
            ("options", ["keep"], SEPlanQuestionInvalidOptions),
            ("options", ["keep", "keep", "other"], SEPlanQuestionInvalidOptions),
            ("options", ["add-task", "keep"], SEPlanQuestionInvalidOptions),
            ("options", ["add-task", "other"], SEPlanQuestionInvalidOptions),
            ("options", ["keep", "other", "skip"], SEPlanQuestionInvalidOptions),
            ("options", ["add-task", "add-covers", "change-file", "keep", "other"], SEPlanQuestionInvalidOptions),
            ("options", [5, "keep", "other"], SEPlanQuestionInvalidOptions),
            ("task-ids", "K01", SEPlanQuestionInvalidTaskIds),
            ("task-ids", [""], SEPlanQuestionInvalidTaskIds),
            ("task-ids", ["  "], SEPlanQuestionInvalidTaskIds),
            ("task-ids", [5], SEPlanQuestionInvalidTaskIds),
            ("task-ids", ["K01", "K01"], SEPlanQuestionInvalidTaskIds),
            ("target", "", SEPlanQuestionInvalidTarget),
            ("target", "   ", SEPlanQuestionInvalidTarget),
            ("target", 5, SEPlanQuestionInvalidTarget),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            PlanQuestion.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            PlanQuestion.model_validate(data)

    def test_round_trip(self) -> None:
        question = PlanQuestion.model_validate({**valid_data(), "task-ids": ["K01"], "target": "a.py"})

        assert PlanQuestion.model_validate(question.model_dump()) == question
        assert PlanQuestion.model_validate_json(question.model_dump_json()) == question

    def test_the_recommended_option_is_the_first_one(self) -> None:
        data = valid_data()
        data["options"] = ["keep", "add-task", "other"]

        assert PlanQuestion.model_validate(data).recommended is PlanQuestionAnswer.KEEP
        assert PlanQuestion.model_validate(valid_data()).recommended is PlanQuestionAnswer.ADD_TASK

    def test_the_key_is_the_kind_and_the_subject(self) -> None:
        assert PlanQuestion.model_validate(valid_data()).key == "requirement REQ-T01-02"

    def test_the_option_bounds_are_pinned(self) -> None:
        assert PlanQuestion.OPTIONS_MIN == 2
        assert PlanQuestion.OPTIONS_MAX == 4

    @pytest.mark.parametrize(
        "options",
        [
            ["keep", "other"],
            ["add-task", "keep", "other"],
            ["add-task", "add-covers", "keep", "other"],
        ],
    )
    def test_two_to_four_options_holding_keep_and_other_are_valid(self, options: JsonValue) -> None:
        data = valid_data()
        data["options"] = options

        assert len(PlanQuestion.model_validate(data).options) == len(options)  # type: ignore[arg-type]

    @pytest.mark.parametrize(
        "exception",
        [
            SEPlanQuestionInvalidFinding,
            SEPlanQuestionInvalidKind,
            SEPlanQuestionInvalidOptions,
            SEPlanQuestionInvalidSubject,
            SEPlanQuestionInvalidTarget,
            SEPlanQuestionInvalidTaskIds,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidPlanQuestionException)
        assert issubclass(SEInvalidPlanQuestionException, SEInvalidModelException)

    def test_the_model_is_frozen(self) -> None:
        question = PlanQuestion.model_validate(valid_data())

        with pytest.raises(ValidationError):
            question.subject = "Other"

    def test_the_dump_writes_kebab_case_keys(self) -> None:
        dumped = PlanQuestion.model_validate(valid_data()).model_dump()

        assert "task-ids" in dumped
        assert "task_ids" not in dumped

    def test_both_the_kebab_and_the_snake_case_keys_are_accepted(self) -> None:
        kebab = PlanQuestion.model_validate({**valid_data(), "task-ids": ["K01"]})

        assert PlanQuestion.model_validate({**valid_data(), "task_ids": ["K01"]}) == kebab
