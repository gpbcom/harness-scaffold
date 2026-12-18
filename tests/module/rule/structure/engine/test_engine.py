from __future__ import annotations

import ast
from pathlib import Path
from typing import List

import pytest

import hscaffold
from hscaffold.module.rule.structure.engine.engine import SyntaxTreeEngine
from hscaffold.module.rule.structure.engine.sitter.sitter import TreeSitterEngine


class TestEngine:
    def importers(self) -> List[str]:
        package = Path(hscaffold.__file__).resolve().parent
        found: List[str] = []
        for path in sorted(package.rglob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            names: List[str] = []
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    names.extend(alias.name for alias in node.names)
                elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                    names.append(node.module)
            if any(name.split(".")[0].startswith("tree_sitter") for name in names):
                found.append(path.relative_to(package).as_posix())
        return found

    def test_the_interface_cannot_be_instantiated(self) -> None:
        with pytest.raises(TypeError):
            SyntaxTreeEngine()  # type: ignore[abstract]

    def test_the_tree_sitter_engine_implements_the_interface(self) -> None:
        assert issubclass(TreeSitterEngine, SyntaxTreeEngine)

    def test_only_the_sitter_module_imports_tree_sitter(self) -> None:
        assert self.importers() == ["module/rule/structure/engine/sitter/sitter.py"]
