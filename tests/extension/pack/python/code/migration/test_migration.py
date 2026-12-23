from __future__ import annotations

# Standard library imports
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.pack.python.code.migration.migration import PythonMigrationReader
from hscaffold.model.extension.pack.code.model.enums import CodeModelKind


class TestPythonMigrationReader:
    def _found(self, source: str) -> List[Tuple[str, int, List[str]]]:
        return [(model.name, model.line, model.fields) for model in PythonMigrationReader().columns("m.py", source)]

    def test_the_call_names_are_pinned(self) -> None:
        assert PythonMigrationReader.ADD_COLUMN == "add_column"
        assert PythonMigrationReader.CREATE_TABLE == "create_table"
        assert PythonMigrationReader.COLUMN == "Column"

    def test_add_column_gives_a_migration_named_after_the_table(self) -> None:
        source = "def upgrade():\n    op.add_column('t', sa.Column('c', sa.Integer()))\n"

        models = PythonMigrationReader().columns("m.py", source)

        assert len(models) == 1
        assert models[0].kind == CodeModelKind.MIGRATION
        assert models[0].name == "t"
        assert models[0].file == "m.py"
        assert models[0].line == 2
        assert models[0].fields == ["c"]

    def test_create_table_gives_every_column_in_order(self) -> None:
        source = "op.create_table(\n    't',\n    sa.Column('a', sa.Integer()),\n    sa.Column('b', sa.String()),\n)\n"

        assert self._found(source) == [("t", 1, ["a", "b"])]

    def test_an_add_column_without_a_string_table_gives_nothing(self) -> None:
        assert self._found("op.add_column(table, sa.Column('c'))\n") == []

    @pytest.mark.parametrize("source", ["op.add_column('t', sa.Column(\n", "x = \x00\n"])
    def test_unparseable_source_gives_nothing_without_raising(self, source: str) -> None:
        assert self._found(source) == []
