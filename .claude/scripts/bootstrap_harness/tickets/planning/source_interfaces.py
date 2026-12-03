from __future__ import annotations

# Standard library imports
import ast
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple


class SourceInterfaces:
    """The public interface of one source file, as the planner pins a ticket on it (LV-P0-03, LV-P0-06).

    Attributes:
        TYPESCRIPT_EXPORT (re.Pattern[str]): An exported declaration of a TypeScript file.
        PUBLIC_DUNDERS (Tuple[str, ...]): The dunder methods that are part of an interface.
        VALIDATOR_PREFIX (str): The prefix of a Pydantic validator, left out.
        CALL_DECORATORS (Tuple[str, ...]): The decorators that change how a function is called, kept in its signature.
        logger (Logger): Logger instance.

    Notes:
        A Python module gives its public classes with their bases, fields and method signatures, its public
        functions and what its ``__all__`` re-exports; validators and private helpers are left out. A TypeScript file
        gives its exported declarations, and a Vue file the name of its component.
    """

    TYPESCRIPT_EXPORT: ClassVar[re.Pattern[str]] = re.compile(
        r"^export\s+(default\s+)?(async\s+)?(function|const|class|interface|type|enum)\b.*"
    )
    PUBLIC_DUNDERS: ClassVar[Tuple[str, ...]] = ("__init__", "__call__")
    VALIDATOR_PREFIX: ClassVar[str] = "validate_"
    CALL_DECORATORS: ClassVar[Tuple[str, ...]] = ("classmethod", "property")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reading of the interfaces.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _module_of(self, path: str) -> str:
        """Return the dotted module of a Python file under a ``src/`` folder.

        Args:
            path (str): The file, relative to the repository.

        Returns:
            str: The module, ``erp_models.customers.customer``.
        """
        self.logger.debug("Module of: path %s.", path)
        parts = list(Path(path).with_suffix("").parts)
        inner = parts[parts.index("src") + 1 :] if "src" in parts else parts
        if inner and inner[-1] == "__init__":
            inner = inner[:-1]
        return ".".join(inner)

    def _signature(self, node: ast.AST) -> str:
        """Return the signature of a function, with its decorators that change how it is called.

        Args:
            node (ast.AST): The function.

        Returns:
            str: The signature, or an empty string for a node that is no function.
        """
        self.logger.debug("Signature.")
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            return ""
        marks = [ast.unparse(d) for d in node.decorator_list if ast.unparse(d) in self.CALL_DECORATORS]
        prefix = "".join(f"@{mark} " for mark in marks) + (
            "async def " if isinstance(node, ast.AsyncFunctionDef) else "def "
        )
        returns = f" -> {ast.unparse(node.returns)}" if node.returns is not None else ""
        return f"{prefix}{node.name}({ast.unparse(node.args)}){returns}"

    def _is_public(self, name: str) -> bool:
        """Tell whether a name is part of a module's public interface.

        Args:
            name (str): The name of a class, function or attribute.

        Returns:
            bool: ``True`` for a name without a leading underscore, or one of ``PUBLIC_DUNDERS``.
        """
        return not name.startswith("_") or name in self.PUBLIC_DUNDERS

    def _class_members(self, node: ast.ClassDef) -> List[str]:
        """Return the public fields and method signatures of one class.

        Args:
            node (ast.ClassDef): The class.

        Returns:
            List[str]: One line per member.
        """
        self.logger.debug("Class members.")
        members: List[str] = []
        for item in node.body:
            if (
                isinstance(item, ast.AnnAssign)
                and isinstance(item.target, ast.Name)
                and self._is_public(item.target.id)
            ):
                members.append(f"  - `{item.target.id}: {ast.unparse(item.annotation)}`")
            elif (
                isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
                and self._is_public(item.name)
                and not item.name.startswith(self.VALIDATOR_PREFIX)
            ):
                members.append(f"  - `{self._signature(item)}`")
        return members

    ############################
    # Publicly Exposed Methods #
    ############################

    def python_interface(self, path: str, text: str) -> List[str]:
        """Return the public classes, fields and signatures of one Python module.

        Args:
            path (str): The file, relative to the repository.
            text (str): Its source.

        Returns:
            List[str]: The lines of its interface, or nothing when it has none.
        """
        try:
            tree = ast.parse(text)
        except SyntaxError:
            self.logger.debug("%s does not parse.", path)
            return [f"- `{path}`: does not parse."]
        heads: List[str] = []
        members: List[str] = []
        for node in tree.body:
            if isinstance(node, ast.ClassDef) and self._is_public(node.name):
                bases = ", ".join(ast.unparse(base) for base in node.bases)
                heads.append(f"class `{node.name}({bases})`" if bases else f"class `{node.name}`")
                members += self._class_members(node)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and self._is_public(node.name):
                members.append(f"  - `{self._signature(node)}`")
            elif isinstance(node, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id == "__all__" for t in node.targets
            ):
                exported = node.value.elts if isinstance(node.value, (ast.List, ast.Tuple)) else []
                names = [str(item.value) for item in exported if isinstance(item, ast.Constant)]
                heads.append("re-exports " + ", ".join(f"`{name}`" for name in names))
        if not heads and not members:
            return []
        return [f"- `{self._module_of(path)}`: {'; '.join(heads) or 'functions'}", *members]

    def typescript_interface(self, path: str, text: str) -> List[str]:
        """Return the exported declarations of one TypeScript file, or the name of a Vue component.

        Args:
            path (str): The file, relative to the repository.
            text (str): Its source.

        Returns:
            List[str]: The lines of its interface, or nothing when it exports nothing.
        """
        self.logger.debug("Typescript interface: path %s.", path)
        if path.endswith(".vue"):
            return [f"- `{path}`: component `{Path(path).stem}`"]
        exported = [
            match.group(0).split("{")[0].split("=")[0].strip()
            for match in map(self.TYPESCRIPT_EXPORT.match, text.splitlines())
            if match
        ]
        if not exported:
            return []
        return [f"- `{path}`", *(f"  - `{line}`" for line in exported)]
