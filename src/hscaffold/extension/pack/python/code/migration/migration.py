from __future__ import annotations

# Standard library imports
import ast
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.model.extension.pack.code.model.enums import CodeModelKind
from hscaffold.model.extension.pack.code.model.model import CodeModel


class PythonMigrationReader:
    """Read the columns a Python migration adds, on its syntax tree.

    Attributes:
        ADD_COLUMN (ClassVar[str]): The last name of the call that adds a column to a table.
        CREATE_TABLE (ClassVar[str]): The last name of the call that creates a table.
        COLUMN (ClassVar[str]): The last name of the call that declares a column.
        logger (Logger): The logger of the reader.

    Notes:
        - The tree is read, never run: nothing of the scanned code is imported.
    """

    ADD_COLUMN: ClassVar[str] = "add_column"
    CREATE_TABLE: ClassVar[str] = "create_table"
    COLUMN: ClassVar[str] = "Column"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _call_name(self, call: ast.Call) -> str:
        """Give the last name of the function a call applies.

        Args:
            call (ast.Call): The call.

        Returns:
            str: The last name, or an empty string when there is none.
        """
        if isinstance(call.func, ast.Attribute):
            return call.func.attr
        if isinstance(call.func, ast.Name):
            return call.func.id
        self.logger.debug("No name for the call at line %d.", call.lineno)
        return ""

    def _text_of(self, node: Optional[ast.expr]) -> Optional[str]:
        """Give the text of a string literal.

        Args:
            node (Optional[ast.expr]): The expression, or ``None``.

        Returns:
            Optional[str]: The text, or ``None`` when the expression is no string literal.
        """
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            return node.value
        self.logger.debug("Not a string literal.")
        return None

    def _column_name(self, node: ast.expr) -> Optional[str]:
        """Give the name a column call declares.

        Args:
            node (ast.expr): The expression.

        Returns:
            Optional[str]: The first string argument, or ``None`` when the expression is no such column call.
        """
        if not isinstance(node, ast.Call) or self._call_name(node) != self.COLUMN or not node.args:
            self.logger.debug("Not a column call with a name.")
            return None
        return self._text_of(node.args[0])

    def _migration(self, path: str, call: ast.Call) -> Optional[CodeModel]:
        """Read one call as a migration.

        Args:
            path (str): The path of the file.
            call (ast.Call): The call.

        Returns:
            Optional[CodeModel]: The migration, or ``None`` when the call adds no named column of a named table.
        """
        verb = self._call_name(call)
        if verb not in (self.ADD_COLUMN, self.CREATE_TABLE):
            return None
        table = self._text_of(call.args[0]) if call.args else None
        if not table:
            self.logger.debug("Skipped the call at line %d: no table name.", call.lineno)
            return None
        names = [self._column_name(argument) for argument in call.args[1:]]
        if verb == self.ADD_COLUMN:
            names = names[:1]
        fields: List[str] = []
        for name in names:
            if name and name not in fields:
                fields.append(name)
        if not fields:
            self.logger.debug("Skipped the call at line %d: no named column.", call.lineno)
            return None
        return CodeModel(kind=CodeModelKind.MIGRATION, name=table, file=path, line=call.lineno, fields=fields)

    ############################
    # Publicly Exposed Methods #
    ############################

    def columns(self, path: str, source: str) -> List[CodeModel]:
        """Find the columns the migrations of one source file add.

        Args:
            path (str): The path of the file, relative to the project.
            source (str): The text of the file.

        Returns:
            List[CodeModel]: One migration per call, in source order, empty when the source cannot be parsed.

        Notes:
            - Source that cannot be parsed is logged at ``WARNING``, never raised.
        """
        try:
            tree = ast.parse(source.replace("\r\n", "\n"), filename=path)
        except (SyntaxError, ValueError, RecursionError) as error:
            self.logger.warning("Cannot parse %s for its migrations: %s", path, type(error).__name__)
            return []
        found: List[CodeModel] = []
        for node in ast.walk(tree):
            migration = self._migration(path, node) if isinstance(node, ast.Call) else None
            if migration is not None:
                found.append(migration)
        found.sort(key=lambda migration: migration.line)
        self.logger.info("Found %d migrations in %s.", len(found), path)
        return found
