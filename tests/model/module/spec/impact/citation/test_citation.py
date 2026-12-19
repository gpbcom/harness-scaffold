from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.impact.citation.citation import SpecCitation
from hscaffold.model.module.spec.impact.citation.exception import (
    SEInvalidSpecCitationException,
    SESpecCitationInvalidIds,
    SESpecCitationInvalidKind,
    SESpecCitationInvalidLine,
    SESpecCitationInvalidPath,
    SESpecCitationInvalidTask,
)
from hscaffold.model.module.spec.impact.enums import SpecCitationKind


def a_citation(**changes: JsonValue) -> SpecCitation:
    data: Dict[str, JsonValue] = {"kind": "page", "path": "a/b.md", "line": 3, "ids": ["F4-01"]}
    data.update(changes)
    return SpecCitation.model_validate(data)


class TestSpecCitation:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            SpecCitation.model_validate({})
        assert a_citation().task is None

    @pytest.mark.parametrize("field", ["kind", "path", "line", "ids"])
    def test_no_required_field_has_a_default(self, field: str) -> None:
        data: Dict[str, JsonValue] = {"kind": "page", "path": "a/b.md", "line": 3, "ids": ["F4-01"]}
        del data[field]
        with pytest.raises(ValidationError):
            SpecCitation.model_validate(data)

    def test_full_valid_construction(self) -> None:
        citation = SpecCitation(
            kind=SpecCitationKind.TASK, path="docs/tickets/T3.35/PLAN.md", line=7, ids=["F4-01", "F4-02"], task="K01"
        )
        assert (citation.kind, citation.path, citation.line, citation.ids, citation.task) == (
            SpecCitationKind.TASK,
            "docs/tickets/T3.35/PLAN.md",
            7,
            ["F4-01", "F4-02"],
            "K01",
        )

    def test_none_becomes_the_default(self) -> None:
        assert a_citation(task=None).task is None

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("kind", SESpecCitationInvalidKind),
            ("path", SESpecCitationInvalidPath),
            ("line", SESpecCitationInvalidLine),
            ("ids", SESpecCitationInvalidIds),
        ],
    )
    def test_a_required_field_set_to_none_is_refused(
        self, field: str, exception: Type[SEInvalidModelException]
    ) -> None:
        with pytest.raises(exception):
            a_citation(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("kind", "unknown", SESpecCitationInvalidKind),
            ("kind", "", SESpecCitationInvalidKind),
            ("kind", 3, SESpecCitationInvalidKind),
            ("path", "", SESpecCitationInvalidPath),
            ("path", "   ", SESpecCitationInvalidPath),
            ("path", 3, SESpecCitationInvalidPath),
            ("path", "a\\b.md", SESpecCitationInvalidPath),
            ("path", "/a/b.md", SESpecCitationInvalidPath),
            ("path", "C:/a/b.md", SESpecCitationInvalidPath),
            ("path", "a/../b.md", SESpecCitationInvalidPath),
            ("path", "../b.md", SESpecCitationInvalidPath),
            ("path", "a/./b.md", SESpecCitationInvalidPath),
            ("path", "a//b.md", SESpecCitationInvalidPath),
            ("path", ".", SESpecCitationInvalidPath),
            ("line", 0, SESpecCitationInvalidLine),
            ("line", -1, SESpecCitationInvalidLine),
            ("line", True, SESpecCitationInvalidLine),
            ("line", "3", SESpecCitationInvalidLine),
            ("line", 1.5, SESpecCitationInvalidLine),
            ("ids", [], SESpecCitationInvalidIds),
            ("ids", "F4-01", SESpecCitationInvalidIds),
            ("ids", [""], SESpecCitationInvalidIds),
            ("ids", ["  "], SESpecCitationInvalidIds),
            ("ids", [3], SESpecCitationInvalidIds),
            ("ids", ["F4-01", None], SESpecCitationInvalidIds),
            ("task", "", SESpecCitationInvalidTask),
            ("task", "   ", SESpecCitationInvalidTask),
            ("task", 3, SESpecCitationInvalidTask),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_citation(**{field: bad})

    def test_a_task_citation_without_a_task_is_refused(self) -> None:
        with pytest.raises(SESpecCitationInvalidTask):
            a_citation(kind="task")

    @pytest.mark.parametrize("kind", ["file", "page", "test", "ticket"])
    def test_any_other_kind_with_a_task_is_refused(self, kind: str) -> None:
        with pytest.raises(SESpecCitationInvalidTask):
            a_citation(kind=kind, task="K01")

    def test_a_task_citation_with_a_task_is_accepted(self) -> None:
        assert a_citation(kind="task", task="K01").task == "K01"

    def test_the_line_minimum_is_one(self) -> None:
        assert SpecCitation.LINE_MIN == 1
        assert a_citation(line=1).line == 1

    def test_the_texts_are_stripped(self) -> None:
        citation = a_citation(kind="task", path=" a/b.md ", ids=[" F4-01 ", "F4-02"], task=" K01 ")
        assert (citation.path, citation.ids, citation.task) == ("a/b.md", ["F4-01", "F4-02"], "K01")

    def test_the_ids_keep_the_order_given(self) -> None:
        assert a_citation(ids=["F4-03", "F4-01", "F4-02"]).ids == ["F4-03", "F4-01", "F4-02"]

    @pytest.mark.parametrize("kind", ["file", "page", "task", "test", "ticket"])
    def test_a_kind_is_accepted_as_its_value(self, kind: str) -> None:
        assert a_citation(kind=kind, task="K01" if kind == "task" else None).kind == SpecCitationKind(kind)

    def test_a_kind_is_accepted_as_the_enum_member(self) -> None:
        assert a_citation(kind=SpecCitationKind.TEST).kind is SpecCitationKind.TEST

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_citation(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_citation().line = 4

    @pytest.mark.parametrize(
        "exception",
        [
            SESpecCitationInvalidIds,
            SESpecCitationInvalidKind,
            SESpecCitationInvalidLine,
            SESpecCitationInvalidPath,
            SESpecCitationInvalidTask,
        ],
    )
    def test_each_citation_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidSpecCitationException)
        assert issubclass(SEInvalidSpecCitationException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        citation = a_citation(kind="task", task="K01")
        assert SpecCitation.model_validate(citation.model_dump(by_alias=True)) == citation
        assert SpecCitation.model_validate_json(citation.model_dump_json(by_alias=True)) == citation
