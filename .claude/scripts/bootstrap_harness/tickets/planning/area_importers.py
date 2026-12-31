from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.plans.importer.source_importers import SourceImporters
from bootstrap_harness.plans.importer.ticket_areas import TicketAreas


class AreaImporters:
    """The planner facts' section of the files that import each public name of the ticket's areas (TKT-3).

    Attributes:
        NAME_CAP (int): How many names are listed at most.
        FILE_CAP (int): How many importers of one name are listed at most.
        sources (SourceImporters): Reads the importers of the tree.
        areas (TicketAreas): Tells whether a file lies in the areas.
        logger (Logger): Logger instance.

    Notes:
        The planner does not know yet which names it changes, so every public name its areas define is listed with its
        importers: the files a change of that name breaks, each of which needs an owner task. A cap is always said.
    """

    NAME_CAP: ClassVar[int] = 120
    FILE_CAP: ClassVar[int] = 10

    def __init__(
        self,
        sources: Optional[SourceImporters] = None,
        areas: Optional[TicketAreas] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the section.

        Args:
            sources (Optional[SourceImporters]): Reads the importers. Defaults to a new one.
            areas (Optional[TicketAreas]): The areas of the ticket. Defaults to new ones.
            logger (Optional[Logger]): Logger instance.
        """
        self.sources = sources if sources else SourceImporters()
        self.areas = areas if areas else TicketAreas()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _listed(self, names: List[str]) -> str:
        """Write the importers of one name, the cap said.

        Args:
            names (List[str]): The files, sorted.

        Returns:
            str: The files between backticks, and how many more there are.
        """
        shown = ", ".join(f"`{name}`" for name in names[: self.FILE_CAP])
        more = len(names) - self.FILE_CAP
        return f"{shown} and {more} more" if more > 0 else shown

    ############################
    # Publicly Exposed Methods #
    ############################

    def importers_section(self, main: Path, areas: Set[str]) -> List[str]:
        """Write the public names of the areas with the files that import each.

        Args:
            main (Path): The main checkout.
            areas (Set[str]): The ticket's areas.

        Returns:
            List[str]: The lines of the section.
        """
        lines = [
            "## 📥 Importers of the public names of the ticket's areas",
            "",
            "A task that renames, moves, removes or changes the signature of one of these names lists it in `changes`, "
            "and every file below it has an owner task: `check_plan.py` refuses the plan otherwise (TKT-3, TKT-4).",
            "",
        ]
        if self.areas.EVERY in areas:
            self.logger.debug("Every folder is an area: the importers are not listed.")
            return [*lines, "- Not listed: the ticket's areas are every folder.", ""]
        index = self.sources.read(main)
        found: List[Tuple[str, str, List[str]]] = sorted(
            (f"{module}.{name}", index.files[module], sorted(files))
            for (module, name), files in index.importers.items()
            if self.areas.holds(areas, index.files[module])
        )
        if not found:
            return [*lines, "- None: no file imports a name the areas define.", ""]
        lines += [f"- `{dotted}` (`{path}`): {self._listed(files)}" for dotted, path, files in found[: self.NAME_CAP]]
        if len(found) > self.NAME_CAP:
            lines.append(f"- Truncated: {len(found) - self.NAME_CAP} more names are imported and not listed.")
        self.logger.info("Listed the importers of %d names.", min(len(found), self.NAME_CAP))
        return [*lines, ""]
