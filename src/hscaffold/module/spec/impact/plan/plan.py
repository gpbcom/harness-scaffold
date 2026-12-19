from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from typing import Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.module.spec.impact.citation.citation import SpecCitation
from hscaffold.model.module.spec.impact.enums import SpecCitationKind
from hscaffold.module.spec.impact.search.search import IdSearch
from hscaffold.module.ticket.plan.document.document import TicketPlanFile


class PlanCitations:
    """The tasks of a ``PLAN.md`` that cite the asked IDs.

    Attributes:
        search (IdSearch): The search of the asked IDs in a text.
        logger (Logger): The logger of the class.
    """

    def __init__(self, search: IdSearch, logger: Optional[Logger] = None) -> None:
        """Create the reader of the citations of a plan.

        Args:
            search (IdSearch): The search of the asked IDs.
            logger (Optional[Logger]): The logger to use. Defaults to the logger of the module.
        """
        self.search = search
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _skip(self, block: str, index: int) -> int:
        """Skip the white space from an index.

        Args:
            block (str): The text of the json block.
            index (int): Where to start.

        Returns:
            int: The index of the first character that is not white space.
        """
        while index < len(block) and block[index] in " \t\r\n":
            index += 1
        self.logger.debug("Skipped the white space up to %d.", index)
        return index

    def _objects(self, block: str) -> Optional[List[Tuple[int, Dict[str, JsonValue]]]]:
        """Read the objects of a json array, with the index where each starts.

        Args:
            block (str): The text of the json block.

        Returns:
            Optional[List[Tuple[int, Dict[str, JsonValue]]]]: The start and the object of each item,
                or ``None`` when the block is no JSON array of objects.
        """
        decoder = json.JSONDecoder()
        index = self._skip(block, 0)
        if index >= len(block) or block[index] != "[":
            return None
        index = self._skip(block, index + 1)
        items: List[Tuple[int, Dict[str, JsonValue]]] = []
        if index < len(block) and block[index] == "]":
            return items
        while True:
            try:
                item, end = decoder.raw_decode(block, index)
            except ValueError:
                return None
            if not isinstance(item, dict):
                self.logger.debug("The item at %d is no object.", index)
                return None
            items.append((index, item))
            index = self._skip(block, end)
            if index >= len(block):
                return None
            if block[index] == "]":
                return items
            if block[index] != ",":
                return None
            index = self._skip(block, index + 1)

    ############################
    # Publicly Exposed Methods #
    ############################

    def of_plan(self, path: str, text: str) -> Optional[List[SpecCitation]]:
        """List the citations of the tasks of the first json block of a plan.

        Args:
            path (str): The file, relative to the project root, with ``/``.
            text (str): The content of the file, with newline line ends.

        Returns:
            Optional[List[SpecCitation]]: One citation per task and line that holds an asked ID, in file order,
                or ``None`` when the block is missing or is no array of objects with a text ``id``.
        """
        match = TicketPlanFile.JSON_BLOCK.search(text)
        if match is None:
            self.logger.warning("No json block in the plan %s.", path)
            return None
        block = match.group(1)
        objects = self._objects(block)
        if objects is None or not all(isinstance(item.get("id"), str) for _, item in objects):
            self.logger.warning("The json block of the plan %s is no array of tasks.", path)
            return None
        block_line = text.count("\n", 0, match.start(1))
        citations: List[SpecCitation] = []
        decoder = json.JSONDecoder()
        for start, item in objects:
            _, end = decoder.raw_decode(block, start)
            object_line = block_line + block.count("\n", 0, start)
            for line, ids in self.search.in_text(block[start:end]):
                citations.append(
                    SpecCitation(
                        kind=SpecCitationKind.TASK,
                        path=path,
                        line=object_line + line,
                        ids=ids,
                        task=str(item["id"]),
                    )
                )
        self.logger.info("Found %d citations in %d tasks of the plan %s.", len(citations), len(objects), path)
        return citations
