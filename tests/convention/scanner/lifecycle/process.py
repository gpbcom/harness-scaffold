from __future__ import annotations

import ast
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Set

from tests.convention.base.rule import RuleScanner


class ProcessScanner(RuleScanner):
    """A process of ``src/`` is started only by a class that subclasses ``AsyncRunnable``, one instance per run."""

    ROOTS: ClassVar[FrozenSet[str]] = frozenset({"AsyncRunnable"})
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
                names |= {alias.asname or alias.name for alias in node.names if alias.name in starters}
        return names

    def _starts(self, call: ast.Call, imported: Set[str]) -> Optional[str]:
        function = call.func
        if isinstance(function, ast.Name) and function.id in imported:
            return function.id
        if not (isinstance(function, ast.Attribute) and isinstance(function.value, ast.Name)):
            return None
        module, name = function.value.id, function.attr
        if name in self.STARTERS.get(module, frozenset()):
            return f"{module}.{name}"
        if module == "os" and any(name.startswith(prefix) for prefix in self.OS_PREFIXES):
            return f"{module}.{name}"
        return None

    def _file_breaches(self, path: Path, allowed: Set[str]) -> List[str]:
        tree = self.parse(path)
        imported = self._imported(tree)
        found: List[str] = []
        for node in tree.body:
            owner = node.name if isinstance(node, ast.ClassDef) else None
            if owner in allowed:
                continue
            for call in ast.walk(node):
                if not isinstance(call, ast.Call):
                    continue
                started = self._starts(call, imported)
                if started:
                    where = self.where(path, call.lineno)
                    found.append(f"{where} starts a process with {started} outside an AsyncRunnable")
        return found

    def breaches(self) -> List[str]:
        classes = [node for _, node in self.source_classes()]
        allowed = self.derived(classes, self.ROOTS)
        found: List[str] = []
        for path in self.source_files():
            found.extend(self._file_breaches(path, allowed))
        return sorted(found)
