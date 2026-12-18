from __future__ import annotations

import ast
import inspect
import re
from typing import ClassVar, List, Set, Tuple

from tests.convention.base.scanner import FunctionNode, RuleScanner


class DocstringCompletenessScanner(RuleScanner):
    """A docstring lists every parameter under ``Args:``, and has ``Returns:`` and ``Raises:`` where they apply."""

    RULE: ClassVar[str] = "docstring-completeness"
    TITLE: ClassVar[str] = "docstring completeness"

    SKIPPED: ClassVar[Tuple[str, ...]] = ("self", "cls")
    NO_VALUE: ClassVar[Tuple[str, ...]] = ("None", "NoReturn")
    ENTRY: ClassVar[re.Pattern[str]] = re.compile(r"^\*{0,2}(\w+)")

    def _parameters(self, node: FunctionNode) -> List[str]:
        arguments = node.args
        every = [*arguments.posonlyargs, *arguments.args, *arguments.kwonlyargs]
        names = [argument.arg for argument in every]
        names += [argument.arg for argument in (arguments.vararg, arguments.kwarg) if argument]
        return [name for name in names if name not in self.SKIPPED]

    def _own(self, node: FunctionNode) -> List[ast.AST]:
        found: List[ast.AST] = []
        pending: List[ast.AST] = list(node.body)
        while pending:
            current = pending.pop()
            found.append(current)
            if not isinstance(current, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
                pending.extend(ast.iter_child_nodes(current))
        return found

    def _documented(self, lines: List[str]) -> Set[str]:
        stripped = [line.rstrip() for line in lines]
        if "Args:" not in stripped:
            return set()
        body: List[str] = []
        for line in lines[stripped.index("Args:") + 1 :]:
            if line.strip() and not line[0].isspace():
                break
            if line.strip():
                body.append(line)
        if not body:
            return set()
        indent = len(body[0]) - len(body[0].lstrip())
        names: Set[str] = set()
        for line in body:
            match = self.ENTRY.match(line.strip())
            if len(line) - len(line.lstrip()) == indent and match:
                names.add(match.group(1))
        return names

    def _breaches(self, node: FunctionNode, docstring: str) -> List[str]:
        lines = inspect.cleandoc(docstring).split("\n")
        headers = {line.rstrip() for line in lines}
        own = self._own(node)
        found: List[str] = []
        missing = [name for name in self._parameters(node) if name not in self._documented(lines)]
        if missing:
            found.append(f"Args: missing {', '.join(missing)}")
        annotation = ast.unparse(node.returns) if node.returns is not None else "None"
        returns = annotation not in self.NO_VALUE or any(
            (isinstance(item, ast.Return) and item.value is not None) or isinstance(item, (ast.Yield, ast.YieldFrom))
            for item in own
        )
        if returns and "Returns:" not in headers and "Yields:" not in headers:
            found.append("Returns: missing")
        if any(isinstance(item, ast.Raise) for item in own) and "Raises:" not in headers:
            found.append("Raises: missing")
        return found

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.source_files():
            for node in self.functions(self.parse(path)):
                docstring = ast.get_docstring(node, clean=False)
                if docstring is not None:
                    place = f"{self.where(path, node.lineno)} {node.name}"
                    found.extend(f"{place}: {breach}" for breach in self._breaches(node, docstring))
        return sorted(found)
