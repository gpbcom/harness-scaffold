from __future__ import annotations

# Standard library imports
import threading
from logging import Logger, getLogger
from typing import Callable, List, Optional, Tuple, Union


class ReportGuard:
    """Runs one source of the progress report so that its failure, or its silence, costs one ⚠️ line (TKT-9).

    Attributes:
        logger (Logger): Logger instance.

    Notes:
        - Each source runs in a daemon thread, joined for at most its own time limit: a source that hangs (GitHub
          offline, a git lock) neither holds the report nor keeps the process alive once the watch ends.
        - **Any failure is reported, never raised**: the report is the person's view of the work every two minutes,
          and a section that cannot be read must not hide the others. This is the one place the report catches every
          exception.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the guard.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _call[T](self, box: List[Union[T, Exception]], source: Callable[[], T]) -> None:
        """Run a source and put its value, or the exception it raised, in the box.

        Args:
            box (List[Union[T, Exception]]): The list that receives the value, or the exception the source raised.
            source (Callable[[], T]): The function to run.
        """
        try:
            box.append(source())
        except Exception as error:  # noqa: BLE001
            box.append(error)

    ############################
    # Publicly Exposed Methods #
    ############################

    def call[T](self, title: str, source: Callable[[], T], timeout_s: float) -> Tuple[Optional[T], str]:
        """Run one source of the report.

        Args:
            title (str): What the source reads, for the ⚠️ line.
            source (Callable[[], T]): The source, which takes no argument.
            timeout_s (float): The seconds it may take.

        Returns:
            Tuple[Optional[T], str]: Its value and an empty line, or ``None`` and the ⚠️ line that replaces it.
        """
        box: List[Union[T, Exception]] = []
        worker = threading.Thread(target=self._call, args=(box, source), daemon=True)
        worker.start()
        worker.join(timeout_s)
        if not box:
            self.logger.warning("%s gave no answer in %d s.", title, timeout_s)
            return None, f"⚠️ {title}: no answer in {int(timeout_s)} s, skipped this time."
        if isinstance(box[0], Exception):
            error = box[0]
            self.logger.warning("%s failed: %s.", title, type(error).__name__)
            return None, f"⚠️ {title}: could not be read ({type(error).__name__}: {str(error)[:160]})."
        return box[0], ""

    def lines(self, title: str, source: Callable[[], List[str]], timeout_s: float) -> List[str]:
        """Return the lines of a section, or the one ⚠️ line that replaces them.

        Args:
            title (str): What the section reads, for the ⚠️ line.
            source (Callable[[], List[str]]): The section, which takes no argument.
            timeout_s (float): The seconds it may take.

        Returns:
            List[str]: The section's lines, or its ⚠️ line.
        """
        self.logger.debug("Returning the lines of a section, or the one ⚠️ line that replaces them.")
        value, warning = self.call(title, source, timeout_s)
        return [str(line) for line in value] if isinstance(value, list) else [warning]
