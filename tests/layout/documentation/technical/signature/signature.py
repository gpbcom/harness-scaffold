from __future__ import annotations

# Standard library imports
import ast
from typing import Dict, List, Union


class InterfaceSignature:
    """Compare the signatures of an interface page with the abstract class in the code."""

    def __init__(self, class_name: str) -> None:
        self.class_name = class_name

    def _find_class(self, source: str) -> ast.ClassDef:
        for node in ast.parse(source).body:
            if isinstance(node, ast.ClassDef) and node.name == self.class_name:
                return node
        raise AssertionError(f"The class {self.class_name} is not in the source.")

    def _is_abstract(self, node: Union[ast.FunctionDef, ast.AsyncFunctionDef]) -> bool:
        for decorator in node.decorator_list:
            if isinstance(decorator, ast.Name) and decorator.id == "abstractmethod":
                return True
            if isinstance(decorator, ast.Attribute) and decorator.attr == "abstractmethod":
                return True
        return False

    def _render(self, node: Union[ast.FunctionDef, ast.AsyncFunctionDef]) -> str:
        copy = ast.parse(ast.unparse(node)).body[0]
        assert isinstance(copy, (ast.FunctionDef, ast.AsyncFunctionDef))
        copy.decorator_list = []
        copy.body = [ast.Expr(value=ast.Constant(value=Ellipsis))]
        return ast.unparse(copy)

    def _collect(self, source: str, public_only: bool) -> Dict[str, str]:
        found: Dict[str, str] = {}
        for node in self._find_class(source).body:
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            kept = (
                not public_only or not node.name.startswith("_") or node.name == "__init__" or self._is_abstract(node)
            )
            if kept:
                found[node.name] = self._render(node)
        return found

    def from_source(self, source: str) -> Dict[str, str]:
        return self._collect(source, True)

    def from_block(self, block: str) -> Dict[str, str]:
        return self._collect(block, False)

    def differences(self, page: Dict[str, str], code: Dict[str, str]) -> List[str]:
        lines: List[str] = []
        for name in sorted(set(page) | set(code)):
            if name not in page:
                lines.append(f"missing on the page: {name}")
            elif name not in code:
                lines.append(f"not in the code: {name}")
            elif page[name] != code[name]:
                lines.append(f"differs: {name}: page {page[name]} != code {code[name]}")
        return lines
