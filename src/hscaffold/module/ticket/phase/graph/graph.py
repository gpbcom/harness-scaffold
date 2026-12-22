from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from re import split as split_text
from typing import ClassVar, List, Optional, Sequence


class CodeGraphPath:
    """Tells the path of a code graph from any other path.

    Attributes:
        FOLDER (ClassVar[str]): The name of the folder that holds a code graph.
        logger (Logger): The logger of the class.

    Notes:
        - A code graph is drawn only when a phase ends (D57), so no other step writes or commits one.
    """

    FOLDER: ClassVar[str] = ".graphify"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the path reader.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def is_graph(self, path: str) -> bool:
        """Tell whether a path is a code graph path.

        Args:
            path (str): A path with POSIX or Windows separators.

        Returns:
            bool: ``True`` when a segment of the path equals ``FOLDER``.
        """
        return self.FOLDER in split_text(r"[/\\]", path)

    def graph_paths(self, paths: Sequence[str]) -> List[str]:
        """Keep the code graph paths of a list.

        Args:
            paths (Sequence[str]): The paths to filter.

        Returns:
            List[str]: The code graph paths, in their order.
        """
        kept = [path for path in paths if self.is_graph(path)]
        self.logger.debug("Kept %d code graph paths of %d.", len(kept), len(paths))
        return kept
