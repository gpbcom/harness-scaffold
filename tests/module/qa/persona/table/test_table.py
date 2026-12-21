from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.qa.persona.persona import QaPersona
from hscaffold.module.qa.persona.table.table import PersonaTable


def a_persona(persona_id: str, spec_name: str, kind: str, status: str, spec_refs: List[str]) -> QaPersona:
    return QaPersona.model_validate(
        {
            "id": persona_id,
            "spec-name": spec_name,
            "spec-refs": spec_refs,
            "kind": kind,
            "surfaces": ["gui"],
            "skill": "novice",
            "status": status,
        }
    )


def some_personas() -> List[QaPersona]:
    return [
        a_persona("field-technician", "Field technician", "direct", "approved", ["U03", "UC-A1-04"]),
        a_persona("auditor", "External auditor", "indirect", "draft", ["U07"]),
        a_persona("clerk", "Clerk", "direct", "retired", ["U01", "U02", "U04"]),
    ]


class TestPersonaTable:
    def test_the_first_line_holds_the_headers_in_order(self) -> None:
        lines = PersonaTable().lines(some_personas())

        assert lines[0].split() == ["id", "spec-name", "kind", "status", "specs"]
        assert tuple(lines[0].split()) == PersonaTable.HEADERS

    def test_there_is_one_line_per_persona_after_the_header(self) -> None:
        assert len(PersonaTable().lines(some_personas())) == 4

    def test_each_line_holds_the_fields_of_its_persona_in_the_given_order(self) -> None:
        lines = PersonaTable().lines(some_personas())

        assert lines[1].startswith("field-technician  Field technician")
        assert lines[1].split("  ")[0] == "field-technician"
        assert lines[1].split()[-3:] == ["direct", "approved", "2"]
        assert lines[2].split()[0] == "auditor"
        assert lines[2].split()[-3:] == ["indirect", "draft", "1"]
        assert lines[3].split()[0] == "clerk"
        assert lines[3].split()[-3:] == ["direct", "retired", "3"]

    def test_the_order_of_the_personas_is_kept(self) -> None:
        personas = list(reversed(some_personas()))

        lines = PersonaTable().lines(personas)

        assert [line.split()[0] for line in lines[1:]] == ["clerk", "auditor", "field-technician"]

    @pytest.mark.parametrize("column", [0, 1, 2, 3])
    def test_columns_are_aligned_on_the_same_offset_on_every_line(self, column: int) -> None:
        personas = some_personas()
        rows = [list(PersonaTable.HEADERS)] + [
            [p.id, p.spec_name, p.kind.value, p.status.value, str(len(p.spec_refs))] for p in personas
        ]
        widths = [max(len(row[index]) for row in rows) for index in range(5)]
        offset = sum(widths[: column + 1]) + len(PersonaTable.SEPARATOR) * (column + 1)

        lines = PersonaTable().lines(personas)

        for line, row in zip(lines, rows, strict=True):
            assert line[offset : offset + len(row[column + 1])] == row[column + 1]

    def test_cells_are_joined_by_the_separator_and_padded_to_the_widest_cell(self) -> None:
        lines = PersonaTable().lines(some_personas())

        assert lines[0].startswith("id" + " " * (len("field-technician") - 2) + PersonaTable.SEPARATOR + "spec-name")

    def test_no_line_ends_with_a_space(self) -> None:
        lines = PersonaTable().lines(some_personas())

        assert all(line == line.rstrip() for line in lines)

    def test_the_text_is_plain(self) -> None:
        text = "\n".join(PersonaTable().lines(some_personas()))

        assert "\x1b" not in text
        assert all(ord(character) < 0x2500 or ord(character) > 0x257F for character in text)

    def test_an_empty_list_gives_only_the_header_line(self) -> None:
        lines = PersonaTable().lines([])

        assert len(lines) == 1
        assert lines[0].split() == ["id", "spec-name", "kind", "status", "specs"]
