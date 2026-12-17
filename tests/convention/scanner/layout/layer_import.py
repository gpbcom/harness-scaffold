from __future__ import annotations

import ast
from typing import ClassVar, FrozenSet, List, Tuple

from tests.convention.base.rule import RuleScanner
from tests.convention.helpers import SOURCE_FOLDER


class LayerImportScanner(RuleScanner):
    """Each layer imports only the ones below it: ``command`` → the domains and modules → ``models`` (D37).

    A file of ``model/`` imports, of the engine, only ``hscaffold.model`` and ``hscaffold.core.exception``, and never
    ``logging``, because a model raises and never logs. No file outside ``command/`` imports ``hscaffold.command``.
    """

    MODELS_IMPORTS: ClassVar[FrozenSet[Tuple[str, ...]]] = frozenset({("model",), ("core", "exception")})

    def _targets(self, node: ast.AST, package: Tuple[str, ...]) -> List[Tuple[str, ...]]:
        if isinstance(node, ast.Import):
            return [tuple(alias.name.split(".")) for alias in node.names]
        if isinstance(node, ast.ImportFrom):
            if node.level:
                base = package[: len(package) - node.level + 1]
                module = tuple(node.module.split(".")) if node.module else ()
                return [("hscaffold", *base, *module)]
            return [tuple(node.module.split("."))] if node.module else []
        return []

    def _problem(self, layer: str, target: Tuple[str, ...]) -> str:
        if layer == "model" and target[:1] == ("logging",):
            return "model imports logging"
        if target[:1] != ("hscaffold",) or len(target) < 2:
            return ""
        if layer == "model" and not {target[1:2], target[1:3]} & self.MODELS_IMPORTS:
            return f"model imports {'.'.join(target[:3])}"
        if layer != "command" and target[1] == "command":
            return f"{layer} imports hscaffold.command"
        return ""

    def breaches(self) -> List[str]:
        found: List[str] = []
        base = self.root / SOURCE_FOLDER
        for path in self.source_files():
            parts = path.relative_to(base).parts
            if len(parts) < 2:
                continue
            for node in ast.walk(self.parse(path)):
                for target in self._targets(node, parts[:-1]):
                    problem = self._problem(parts[0], target)
                    if problem:
                        found.append(f"{self.where(path, getattr(node, 'lineno', 0))} {problem}")
        return sorted(found)
