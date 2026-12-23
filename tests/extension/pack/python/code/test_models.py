from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.model.extension.pack.code.model.enums import CodeModelKind


class TestPythonCodeModels:
    def test_a_py_path_joins_the_models_and_the_migration_columns(self) -> None:
        source = "class A(BaseModel):\n    a: int\n\n\nop.add_column('t', sa.Column('c'))\n"

        models = PythonPack().code_models("src/app.py", source)

        assert [(model.kind, model.name, model.fields) for model in models] == [
            (CodeModelKind.MODEL, "A", ["a"]),
            (CodeModelKind.MIGRATION, "t", ["c"]),
        ]

    @pytest.mark.parametrize("path", ["src/app.ts", "README.md", "src/app.pyi", "Makefile"])
    def test_another_path_gives_nothing(self, path: str) -> None:
        assert PythonPack().code_models(path, "class A(BaseModel):\n    a: int\n") == []
