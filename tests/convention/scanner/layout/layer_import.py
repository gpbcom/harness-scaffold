from __future__ import annotations

import ast
from typing import ClassVar, FrozenSet, List, Tuple

from tests.convention.base.rule import RuleScanner
from tests.convention.helpers import SOURCE_FOLDER


class LayerImportScanner(RuleScanner):
    """Each layer of the engine imports only itself and the ones below it (D54), and no folder stands beside them.

    The one exception is D37's: a file of ``model/`` imports, of ``core/``, only ``hscaffold.core.exception``. It never
    imports ``logging`` either, because a model raises and never logs.
    """

    LAYERS: ClassVar[Tuple[str, ...]] = ("model", "core", "extension", "engine", "module", "command")
    MODEL_EXCEPTION: ClassVar[Tuple[str, ...]] = ("core", "exception")
    PACKAGE_FILES: ClassVar[FrozenSet[str]] = frozenset({"__init__.py"})

    def _targets(self, node: ast.AST, package: Tuple[str, ...]) -> List[Tuple[str, ...]]:
        if isinstance(node, ast.Import):
            return [tuple(alias.name.split(".")) for alias in node.names]
        if isinstance(node, ast.ImportFrom):
            module = tuple(node.module.split(".")) if node.module else ()
            if node.level:
                module = ("hscaffold", *package[: len(package) - node.level + 1], *module)
            if module == ("hscaffold",):
                return [("hscaffold", alias.name) for alias in node.names]
            return [module]
        return []

    def _problem(self, layer: str, target: Tuple[str, ...]) -> str:
        if layer == "model" and target[:1] == ("logging",):
            return "model imports logging"
        if target[:1] != ("hscaffold",) or len(target) < 2 or target[1] not in self.LAYERS:
            return ""
        if layer == "model" and target[1:3] == self.MODEL_EXCEPTION:
            return ""
        if self.LAYERS.index(target[1]) > self.LAYERS.index(layer):
            return f"{layer} imports {'.'.join(target[:3])}, of a layer above it"
        return ""

    def breaches(self) -> List[str]:
        found: List[str] = []
        base = self.root / SOURCE_FOLDER
        for path in self.source_files():
            parts = path.relative_to(base).parts
            if len(parts) < 2 and path.name in self.PACKAGE_FILES:
                continue
            if parts[0] not in self.LAYERS:
                found.append(f"{self.where(path, 1)} is in no layer")
                continue
            for node in ast.walk(self.parse(path)):
                for target in self._targets(node, parts[:-1]):
                    problem = self._problem(parts[0], target)
                    if problem:
                        found.append(f"{self.where(path, getattr(node, 'lineno', 0))} {problem}")
        return sorted(found)
