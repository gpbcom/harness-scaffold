from __future__ import annotations

from typing import List, Optional

import pytest

from hscaffold.model.module.spec.contradiction.enums import ContradictionValueKind
from hscaffold.model.module.spec.contradiction.value.value import StatementValue
from hscaffold.model.module.spec.contradiction.vocabulary.vocabulary import ContradictionVocabulary
from hscaffold.module.spec.contradiction.value.value import StatementValues


class TestStatementValues:
    def _vocabulary(self) -> ContradictionVocabulary:
        return ContradictionVocabulary.model_validate(
            {
                "units": {"second": ["s", "sec", "second", "seconds"], "page": ["page", "pages"]},
                "limits": {"at-most": ["at most", "under"], "at-least": ["at least"]},
                "modals": {"must": ["must"], "must-not": ["must not", "never"], "may": ["may"]},
            }
        )

    def _values(self, text: str) -> List[StatementValue]:
        return StatementValues(self._vocabulary()).of_line(text)

    def _value(self, kind: ContradictionValueKind, value: str, unit: Optional[str] = None) -> StatementValue:
        return StatementValue(kind=kind, unit=unit, value=value, span=value)

    def test_a_number_with_a_unit_gives_one_number_value(self) -> None:
        values = self._values("a timeout of 5 seconds")
        assert len(values) == 1
        assert values[0].kind == ContradictionValueKind.NUMBER
        assert values[0].unit == "second"
        assert values[0].value == "5"
        assert values[0].span == "5 seconds"

    def test_the_thousands_separator_is_removed(self) -> None:
        values = self._values("up to 1,000 pages")
        assert [value.value for value in values] == ["1000"]
        assert values[0].unit == "page"

    def test_a_limit_gives_one_limit_value_and_no_number(self) -> None:
        values = self._values("under 10 s")
        assert len(values) == 1
        assert values[0].kind == ContradictionValueKind.LIMIT
        assert values[0].value == "at-most 10"
        assert values[0].unit == "second"
        assert values[0].span == "under 10 s"
        assert not [value for value in values if value.kind == ContradictionValueKind.NUMBER]

    def test_must_not_gives_the_must_not_modal_and_not_must(self) -> None:
        values = self._values("it must not fail")
        assert [(value.kind, value.value, value.unit) for value in values] == [
            (ContradictionValueKind.MODAL, "must-not", None)
        ]
        assert values[0].span == "must not"

    @pytest.mark.parametrize(
        ("text", "expected"),
        [("it must stop", "must"), ("it MAY stop", "may"), ("it never stops", "must-not")],
    )
    def test_a_modal_spelling_gives_its_key(self, text: str, expected: str) -> None:
        assert [value.value for value in self._values(text)] == [expected]

    def test_a_code_span_with_a_kebab_case_token_gives_an_enum_value(self) -> None:
        values = self._values("the status is `in-progress` now")
        assert len(values) == 1
        assert values[0].kind == ContradictionValueKind.ENUM
        assert values[0].value == "in-progress"
        assert values[0].unit is None
        assert values[0].span == "`in-progress`"

    @pytest.mark.parametrize(
        "text",
        ["a count of 7 items", "see UC-F4-09", "decision D47 applies", "`Not Kebab`"],
    )
    def test_a_number_with_no_known_unit_or_in_an_id_gives_nothing(self, text: str) -> None:
        assert self._values(text) == []

    def test_values_come_in_the_order_of_their_start(self) -> None:
        values = self._values("`fast-mode` it must finish under 10 s or 5 pages")
        assert [value.kind for value in values] == [
            ContradictionValueKind.ENUM,
            ContradictionValueKind.MODAL,
            ContradictionValueKind.LIMIT,
            ContradictionValueKind.NUMBER,
        ]

    def test_an_empty_line_gives_no_value(self) -> None:
        assert self._values("") == []

    def test_differences_gives_one_pair_per_key_whose_values_differ(self) -> None:
        extractor = StatementValues(self._vocabulary())
        first = [self._value(ContradictionValueKind.NUMBER, "5", "second")]
        second = [self._value(ContradictionValueKind.NUMBER, "9", "second")]
        assert extractor.differences(first, second) == [(first[0], second[0])]

    def test_differences_follows_the_order_of_the_keys_of_the_first_side(self) -> None:
        extractor = StatementValues(self._vocabulary())
        first = [
            self._value(ContradictionValueKind.NUMBER, "5", "second"),
            self._value(ContradictionValueKind.NUMBER, "2", "page"),
        ]
        second = [
            self._value(ContradictionValueKind.NUMBER, "3", "page"),
            self._value(ContradictionValueKind.NUMBER, "6", "second"),
        ]
        pairs = extractor.differences(first, second)
        assert [pair[0].unit for pair in pairs] == ["second", "page"]

    def test_differences_is_empty_when_the_sets_are_equal(self) -> None:
        extractor = StatementValues(self._vocabulary())
        first = [
            self._value(ContradictionValueKind.NUMBER, "5", "second"),
            self._value(ContradictionValueKind.NUMBER, "6", "second"),
        ]
        second = [
            self._value(ContradictionValueKind.NUMBER, "6", "second"),
            self._value(ContradictionValueKind.NUMBER, "5", "second"),
        ]
        assert extractor.differences(first, second) == []

    def test_differences_is_empty_when_a_key_is_on_one_side_only(self) -> None:
        extractor = StatementValues(self._vocabulary())
        first = [self._value(ContradictionValueKind.NUMBER, "5", "second")]
        second = [self._value(ContradictionValueKind.NUMBER, "5", "page")]
        assert extractor.differences(first, second) == []

    def test_no_vocabulary_reads_the_packaged_section(self) -> None:
        values = StatementValues().of_line("a timeout of 5 seconds")
        assert [value.value for value in values] == ["5"]
