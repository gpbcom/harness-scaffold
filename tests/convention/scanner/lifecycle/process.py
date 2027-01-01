from __future__ import annotations

import ast
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Set, Tuple

from tests.convention.base.class_index import ClassSite
from tests.convention.base.rule import RuleScanner
from tests.convention.scanner.call.target import CallTarget


class ProcessScanner(RuleScanner):
    """Processes, network calls and threads of ``src/`` and ``packaging/`` stay where their owner is.

    A process is started, and the network is reached, only by a class that subclasses ``AsyncRunnable``, one instance
    per run. A thread or a pool is started only by the class ``THREAD_OWNER`` names by path and name.
    """

    ROOTS: ClassVar[FrozenSet[str]] = frozenset({"AsyncRunnable"})
    STARTERS: ClassVar[Dict[str, FrozenSet[str]]] = {
        "subprocess": frozenset({"run", "Popen", "call", "check_call", "check_output", "getoutput", "getstatusoutput"}),
        "asyncio": frozenset({"create_subprocess_exec", "create_subprocess_shell"}),
        "os": frozenset({"system", "popen", "startfile", "posix_spawn", "posix_spawnp"}),
    }
    OS_PREFIXES: ClassVar[FrozenSet[str]] = frozenset({"spawn", "exec"})
    NETWORK_CALLS: ClassVar[FrozenSet[str]] = frozenset(
        {
            "urllib.request.urlopen",
            "http.client.HTTPConnection",
            "http.client.HTTPSConnection",
            "httpx.AsyncClient",
            "httpx.Client",
            "asyncio.open_connection",
            "asyncio.start_server",
            "socket.socket",
            "socket.create_connection",
        }
    )
    THREAD_CALLS: ClassVar[FrozenSet[str]] = frozenset(
        {
            "threading.Thread",
            "concurrent.futures.ThreadPoolExecutor",
            "concurrent.futures.ProcessPoolExecutor",
            "asyncio.to_thread",
        }
    )
    EXECUTOR_METHOD: ClassVar[str] = "run_in_executor"
    THREAD_OWNER: ClassVar[Tuple[str, str]] = ("src/hscaffold/module/telemetry/worker/worker.py", "TelemetryWorker")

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

    def _threads(self, call: ast.Call, target: CallTarget) -> Optional[str]:
        if isinstance(call.func, ast.Attribute) and call.func.attr == self.EXECUTOR_METHOD:
            return self.EXECUTOR_METHOD
        dotted = target.dotted(call)
        return dotted if dotted in self.THREAD_CALLS else None

    def _refusal(
        self, call: ast.Call, imported: Set[str], target: CallTarget, runnable: bool, owner: bool
    ) -> Optional[str]:
        threaded = self._threads(call, target)
        if threaded:
            return None if owner else f"starts a thread or a pool with {threaded} outside TelemetryWorker"
        if runnable:
            return None
        started = self._starts(call, imported)
        if started:
            return f"starts a process with {started} outside an AsyncRunnable"
        dotted = target.dotted(call)
        if dotted in self.NETWORK_CALLS:
            return f"does network input and output with {dotted} outside an AsyncRunnable"
        return None

    def _file_breaches(self, path: Path, allowed: Set[ClassSite]) -> List[str]:
        tree = self.parse(path)
        imported = self._imported(tree)
        target = CallTarget(tree)
        found: List[str] = []
        for node in tree.body:
            name = node.name if isinstance(node, ast.ClassDef) else ""
            runnable = (path, name) in allowed
            owner = (self.relative(path), name) == self.THREAD_OWNER
            for call in ast.walk(node):
                if not isinstance(call, ast.Call):
                    continue
                refusal = self._refusal(call, imported, target, runnable, owner)
                if refusal:
                    found.append(f"{self.where(path, call.lineno)} {refusal}")
        return found

    def breaches(self) -> List[str]:
        packaged = [(path, node) for path in self.packaging_files() for node in self.top_classes(path)]
        allowed = self.derived(self.source_classes() + packaged, self.ROOTS)
        found: List[str] = []
        for path in self.source_files() + self.packaging_files():
            found.extend(self._file_breaches(path, allowed))
        return sorted(found)
