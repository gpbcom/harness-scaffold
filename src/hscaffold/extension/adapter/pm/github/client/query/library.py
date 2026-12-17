from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolRefusedError


class QueryLibrary:
    """Read the GraphQL documents of the GitHub Projects adapter, one file per operation.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id of the adapter that errors name.
        OPERATION (ClassVar[str]): The operation that errors name.
        SUFFIX (ClassVar[str]): The suffix of a document file.
        folder (Path): The folder that holds the documents.
        logger (Logger): The logger of the class.
    """

    ADAPTER_ID: ClassVar[str] = "github-projects"
    OPERATION: ClassVar[str] = "query"
    SUFFIX: ClassVar[str] = ".graphql"

    def __init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the library on a folder of documents.

        Args:
            folder (Optional[Path]): The folder of the documents, the ``query`` package folder by default.
            logger (Optional[Logger]): The logger of the class.
        """
        self.folder = folder if folder is not None else Path(__file__).resolve().parent
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _file_name(self, name: str) -> str:
        """Turn an operation name into its file name.

        Args:
            name (str): The operation name in PascalCase.

        Returns:
            str: The file name in kebab-case, such as ``create-project.graphql``.
        """
        return re.sub(r"(?<!^)(?=[A-Z])", "-", name).lower() + self.SUFFIX

    def _operation_name(self, path: Path) -> str:
        """Turn a document file into its operation name.

        Args:
            path (Path): The document file.

        Returns:
            str: The operation name in PascalCase.
        """
        return "".join(part.capitalize() for part in path.name[: -len(self.SUFFIX)].split("-"))

    ############################
    # Publicly Exposed Methods #
    ############################

    def document(self, name: str) -> str:
        """Read the document of one operation.

        Args:
            name (str): The operation name in PascalCase, such as ``CreateProject``.

        Returns:
            str: The text of the document.

        Raises:
            SEProjectToolRefusedError: When the library has no document of that name.
        """
        path = self.folder / self._file_name(name)
        if not name.isalnum() or not path.is_file():
            self.logger.error("%s has no GraphQL document named %r.", self.ADAPTER_ID, name)
            raise SEProjectToolRefusedError(
                self.ADAPTER_ID,
                self.OPERATION,
                f"The library has no GraphQL document named {name!r}.",
                "Use one of the operation names of the library.",
            )
        self.logger.debug("Read the GraphQL document %s.", name)
        return path.read_text(encoding="utf-8")

    def names(self) -> List[str]:
        """List the operations of the documents.

        Returns:
            List[str]: The operation names in PascalCase, sorted.
        """
        names = sorted(self._operation_name(path) for path in self.folder.glob(f"*{self.SUFFIX}"))
        self.logger.debug("Found %d GraphQL documents.", len(names))
        return names
