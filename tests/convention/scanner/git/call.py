from __future__ import annotations

import ast
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Set

from tests.convention.base.rule import RuleScanner


class GitCallScanner(RuleScanner):
    """A Git call of ``src/`` starts only through ``GitCommand`` of ``core/git/`` (REQ-T03-09)."""

    ALLOWED: ClassVar[str] = "src/hscaffold/core/git/"
    PROGRAM: ClassVar[str] = "git"
    STARTERS: ClassVar[Dict[str, FrozenSet[str]]] = {
        "subprocess": frozenset({"run", "Popen", "call", "check_call", "check_output", "getoutput", "getstatusoutput"}),
        "asyncio": frozenset({"create_subprocess_exec", "create_subprocess_shell"}),
        "os": frozenset({"system", "popen", "startfile", "posix_spawn", "posix_spawnp"}),
    }
    OS_PREFIXES: ClassVar[FrozenSet[str]] = frozenset({"spawn", "exec"})

    def _imported(self, tree: ast.Module) -> Set[str]:
        names: Set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module in self.STARTERS:
                starters = self.STARTERS[node.module]
                names |= {
                    alias.asname or alias.name
                    for alias in node.names
                    if alias.name in starters or self._is_os_start(node.module, alias.name)
                }
        return names

    def _is_os_start(self, module: str, name: str) -> bool:
        return module == "os" and any(name.startswith(prefix) for prefix in self.OS_PREFIXES)

    def _is_start(self, call: ast.Call, imported: Set[str]) -> bool:
        function = call.func
        if isinstance(function, ast.Name):
            return function.id in imported
        if not (isinstance(function, ast.Attribute) and isinstance(function.value, ast.Name)):
            return False
        module, name = function.value.id, function.attr
        return name in self.STARTERS.get(module, frozenset()) or self._is_os_start(module, name)

    def _is_program(self, node: ast.AST) -> bool:
        return isinstance(node, ast.Constant) and node.value == self.PROGRAM

    def _docstrings(self, tree: ast.Module) -> Set[ast.AST]:
        found: Set[ast.AST] = set()
        for node in ast.walk(tree):
            if not isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            if node.body and isinstance(node.body[0], ast.Expr):
                found.add(node.body[0].value)
        return found

    def _names_program(self, tree: ast.Module) -> bool:
        docstrings = self._docstrings(tree)
        return any(self._is_program(node) and node not in docstrings for node in ast.walk(tree))

    def _file_breaches(self, path: Path) -> List[str]:
        tree = self.parse(path)
        imported = self._imported(tree)
        names_program = self._names_program(tree)
        lines: List[int] = []
        for node in ast.walk(tree):
            if names_program and isinstance(node, ast.Call) and self._is_start(node, imported):
                lines.append(node.lineno)
            if isinstance(node, (ast.List, ast.Tuple)) and node.elts and self._is_program(node.elts[0]):
                lines.append(node.lineno)
        return [f"{self.where(path, line)} starts git outside GitCommand" for line in lines]

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.source_files():
            if not self.relative(path).startswith(self.ALLOWED):
                found.extend(self._file_breaches(path))
        return sorted(found)
