from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Optional, Tuple, cast

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.file.text.exception import SETextFileUnreadable, SETextFileUnwritable
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.ticket.schedule.calibration.calibration import Calibration
from hscaffold.model.module.ticket.schedule.graph.graph import TicketGraph
from hscaffold.module.ticket.schedule.exception import SETicketScheduleRoadmapError, SETicketScheduleWriteError


class TicketGraphFile:
    """The ticket graph file of the roadmap, read and, for a calibration, written (REQ-T04-12).

    Attributes:
        PHASES_FOLDER (ClassVar[str]): The folder of the roadmap's phases, from the root.
        GRAPH_FILE (ClassVar[str]): The graph file, from the phases' folder.
        ACTION (ClassVar[str]): The action a refused graph suggests.
        root (Path): The root of the project.
        text_file (TextFile): The reader and writer of text files.
        logger (Logger): The logger of the class.

    Notes:
        - **No content of the file is ever logged.**
    """

    PHASES_FOLDER: ClassVar[str] = "docs/specs/00-vision/roadmap/phases"
    GRAPH_FILE: ClassVar[str] = "gantt/ticket-graph.json"
    ACTION: ClassVar[str] = "Correct the ticket graph, then run the command again."

    def __init__(self, root: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader and writer of the graph.

        Args:
            root (Path): The root of the project.
            text_file (Optional[TextFile]): The reader and writer of text files, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.text_file = text_file if text_file else TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refused(self, cause: str) -> SETicketScheduleRoadmapError:
        """Build the exception of a graph that is refused.

        Args:
            cause (str): One sentence that says what is wrong.

        Returns:
            SETicketScheduleRoadmapError: The exception to raise.
        """
        return SETicketScheduleRoadmapError(cause, self.ACTION)

    def _load(self) -> Tuple[Dict[str, JsonValue], TicketGraph]:
        """Read the graph file both as it is written and as a ticket graph.

        Returns:
            Tuple[Dict[str, JsonValue], TicketGraph]: The JSON object, its keys in the file's order, and the graph.

        Raises:
            SETicketScheduleRoadmapError: When the file is missing, unreadable, no JSON object or refused by the model.
        """
        name = f"{self.PHASES_FOLDER}/{self.GRAPH_FILE}"
        try:
            data = json.loads(self.text_file.read(self.path))
        except SETextFileUnreadable as error:
            self.logger.error("Cannot read the ticket graph %s.", self.path)
            raise self._refused(f"Cannot read {name}.") from error
        except json.JSONDecodeError as error:
            self.logger.error("The ticket graph %s is no JSON.", self.path)
            raise self._refused(f"Invalid {name}: it is no JSON at line {error.lineno}.") from error
        if not isinstance(data, dict):
            self.logger.error("The ticket graph %s is no JSON object.", self.path)
            raise self._refused(f"Invalid {name}: it is no JSON object.")
        try:
            graph = TicketGraph.model_validate(data)
        except SEInvalidModelException as error:
            self.logger.error("The ticket graph %s is refused: %s.", self.path, type(error).__name__)
            raise self._refused(f"Invalid {name}: {error.cause}") from error
        except ValidationError as error:
            self.logger.error("The ticket graph %s is refused: %s.", self.path, type(error).__name__)
            details = "; ".join(
                f"{'.'.join(str(part) for part in item['loc'])}: {item['msg']}" for item in error.errors()
            )
            raise self._refused(f"Invalid {name}: {details}.") from error
        self.logger.debug("The ticket graph holds %d tickets.", len(graph.tickets))
        return data, graph

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def path(self) -> Path:
        """Return the graph file.

        Returns:
            Path: The file under the root.
        """
        return self.root / self.PHASES_FOLDER / self.GRAPH_FILE

    def read(self) -> TicketGraph:
        """Read the ticket graph.

        Returns:
            TicketGraph: The graph.

        Raises:
            SETicketScheduleRoadmapError: When the file is missing, unreadable, no JSON object or refused by the model.
        """
        _, graph = self._load()
        self.logger.info("Read the ticket graph %s.", self.path)
        return graph

    def write_calibration(self, calibration: Calibration) -> bool:
        """Write a calibration into the graph, keeping every other key and its order.

        Args:
            calibration (Calibration): The calibration, whose agent hours replace those of the graph.

        Returns:
            bool: ``True`` when the file was written, ``False`` when it already held the text.

        Raises:
            SETicketScheduleRoadmapError: When the graph is refused, as ``read`` does.
            SETicketScheduleWriteError: When the file cannot be written, and then it is as it was.
        """
        data, _ = self._load()
        hours = cast(Dict[str, JsonValue], data["hours"])
        dumped = calibration.model_dump(mode="json")
        hours["agent"] = dumped.pop("agent")
        hours["calibration"] = dumped
        text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
        try:
            written = self.text_file.replace(self.path, text.encode("utf-8"))
        except (SETextFileUnwritable, UnicodeEncodeError) as error:
            self.logger.error("Cannot write the ticket graph %s: %s.", self.path, type(error).__name__)
            raise SETicketScheduleWriteError(
                f"Cannot write {self.PHASES_FOLDER}/{self.GRAPH_FILE}.",
                "Check that you may write to it and to its folder.",
            ) from error
        self.logger.info("Calibrated the ticket graph %s, written: %s.", self.path, written)
        return written
