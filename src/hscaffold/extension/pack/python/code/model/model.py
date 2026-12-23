from __future__ import annotations

# Standard library imports
import ast
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.model.extension.pack.code.model.enums import CodeModelKind
from hscaffold.model.extension.pack.code.model.model import CodeModel


class PythonModelReader:
    """Read the data models of a Python source file, on its syntax tree.

    Attributes:
        BASES (ClassVar[Tuple[str, ...]]): The last names of the bases that make a class a model.
        DECORATORS (ClassVar[Tuple[str, ...]]): The last names of the decorators that make a class a model.
        COLUMN_CALLS (ClassVar[Tuple[str, ...]]): The last names of the calls that declare a column.
        CLASS_VAR (ClassVar[str]): The last name of the annotation of a class constant.
        logger (Logger): The logger of the reader.

    Notes:
        - The tree is read, never run: nothing of the scanned code is imported.
    """

    BASES: ClassVar[Tuple[str, ...]] = ("BaseModel", "SQLModel", "DeclarativeBase", "Base")
    DECORATORS: ClassVar[Tuple[str, ...]] = ("dataclass",)
    COLUMN_CALLS: ClassVar[Tuple[str, ...]] = ("Column", "mapped_column")
    CLASS_VAR: ClassVar[str] = "ClassVar"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _last_name(self, node: ast.expr) -> str:
        """Give the last name of a decorator, a base, a call or an annotation.

        Args:
            node (ast.expr): The expression, such as ``dataclasses.dataclass(frozen=True)``.

        Returns:
            str: The last name, or an empty string when there is none.
        """
        if isinstance(node, (ast.Call, ast.Subscript)):
            return self._last_name(node.func if isinstance(node, ast.Call) else node.value)
        if isinstance(node, ast.Attribute):
            return node.attr
        if isinstance(node, ast.Name):
            return node.id
        self.logger.debug("No last name for a %s.", type(node).__name__)
        return ""

    def _is_model(self, node: ast.ClassDef) -> bool:
        """Tell whether a class is a model.

        Args:
            node (ast.ClassDef): The class.

        Returns:
            bool: ``True`` when a base or a decorator has a last name that makes a model.
        """
        if any(self._last_name(base) in self.BASES for base in node.bases):
            self.logger.debug("The class %s has a model base.", node.name)
            return True
        return any(self._last_name(decorator) in self.DECORATORS for decorator in node.decorator_list)

    def _fields_of(self, node: ast.ClassDef) -> List[str]:
        """List the fields of a model, in source order and distinct.

        Args:
            node (ast.ClassDef): The class.

        Returns:
            List[str]: The annotated names and the names assigned a column call.
        """
        fields: List[str] = []
        for statement in node.body:
            names: List[str] = []
            if isinstance(statement, ast.AnnAssign) and isinstance(statement.target, ast.Name):
                if self._last_name(statement.annotation) != self.CLASS_VAR:
                    names = [statement.target.id]
            elif (
                isinstance(statement, ast.Assign)
                and isinstance(statement.value, ast.Call)
                and self._last_name(statement.value) in self.COLUMN_CALLS
            ):
                names = [target.id for target in statement.targets if isinstance(target, ast.Name)]
            for name in names:
                if not name.startswith("_") and name not in fields:
                    fields.append(name)
        self.logger.debug("Read %d fields of %s.", len(fields), node.name)
        return fields

    ############################
    # Publicly Exposed Methods #
    ############################

    def models(self, path: str, source: str) -> List[CodeModel]:
        """Find the models of one source file.

        Args:
            path (str): The path of the file, relative to the project.
            source (str): The text of the file.

        Returns:
            List[CodeModel]: One model per class, in source order, empty when the source cannot be parsed.

        Notes:
            - Source that cannot be parsed is logged at ``WARNING``, never raised.
        """
        try:
            tree = ast.parse(source.replace("\r\n", "\n"), filename=path)
        except (SyntaxError, ValueError, RecursionError) as error:
            self.logger.warning("Cannot parse %s for its models: %s", path, type(error).__name__)
            return []
        found = [
            CodeModel(
                kind=CodeModelKind.MODEL,
                name=node.name,
                file=path,
                line=node.lineno,
                fields=self._fields_of(node),
            )
            for node in ast.walk(tree)
            if isinstance(node, ast.ClassDef) and self._is_model(node)
        ]
        found.sort(key=lambda model: model.line)
        self.logger.info("Found %d models in %s.", len(found), path)
        return found
