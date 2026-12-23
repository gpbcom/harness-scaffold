from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.pack.python.code.model.model import PythonModelReader
from hscaffold.model.extension.pack.code.model.enums import CodeModelKind


class TestPythonModelReader:
    def _fields(self, source: str) -> List[List[str]]:
        return [model.fields for model in PythonModelReader().models("src/app.py", source)]

    def test_the_bases_decorators_and_column_calls_are_pinned(self) -> None:
        assert PythonModelReader.BASES == ("BaseModel", "SQLModel", "DeclarativeBase", "Base")
        assert PythonModelReader.DECORATORS == ("dataclass",)
        assert PythonModelReader.COLUMN_CALLS == ("Column", "mapped_column")

    def test_a_pydantic_model_gives_one_model_with_its_fields_in_source_order(self) -> None:
        source = "from pydantic import BaseModel\n\n\nclass Customer(BaseModel):\n    name: str\n    age: int = 3\n"

        models = PythonModelReader().models("src/app.py", source)

        assert len(models) == 1
        assert models[0].kind == CodeModelKind.MODEL
        assert models[0].name == "Customer"
        assert models[0].file == "src/app.py"
        assert models[0].line == 4
        assert models[0].fields == ["name", "age"]

    def test_a_sqlalchemy_class_gives_its_column_and_mapped_column_attributes(self) -> None:
        source = (
            "class Order(Base):\n"
            "    __tablename__ = 'orders'\n"
            "    id = Column(Integer, primary_key=True)\n"
            "    total = mapped_column(Integer)\n"
            "    label = sa.Column(String)\n"
        )

        models = PythonModelReader().models("src/app.py", source)

        assert [model.name for model in models] == ["Order"]
        assert models[0].kind == CodeModelKind.MODEL
        assert models[0].fields == ["id", "total", "label"]

    def test_a_dataclass_gives_one_model(self) -> None:
        source = "@dataclasses.dataclass\nclass Point:\n    x: int\n    y: int\n"

        models = PythonModelReader().models("src/app.py", source)

        assert [(model.name, model.line, model.fields) for model in models] == [("Point", 2, ["x", "y"])]

    def test_classvar_private_names_and_methods_are_left_out(self) -> None:
        source = (
            "class Item(BaseModel):\n"
            "    LIMIT: ClassVar[int] = 3\n"
            "    other: typing.ClassVar[int] = 4\n"
            "    _secret: str = ''\n"
            "    name: str\n"
            "    def label(self) -> str:\n"
            "        return self.name\n"
        )

        assert self._fields(source) == [["name"]]

    def test_a_plain_class_gives_nothing(self) -> None:
        assert self._fields("class Plain:\n    name: str\n") == []

    @pytest.mark.parametrize("source", ["class Broken(BaseModel\n    name: str\n", "x = \x00\n"])
    def test_source_that_cannot_be_parsed_gives_nothing_without_raising(self, source: str) -> None:
        assert PythonModelReader().models("src/app.py", source) == []

    def test_the_code_is_never_run(self) -> None:
        source = "raise RuntimeError('run')\nclass A(BaseModel):\n    a: int\n"

        assert self._fields(source) == [["a"]]
