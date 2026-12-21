from __future__ import annotations

# Standard library imports
import posixpath
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.model.module.spec.mockup.state.state import ScreenState
from hscaffold.module.spec.exception import SESpecPageUnreadable


class ScreenStateReader:
    """Reads the states of every screen page of the specifications folder.

    Attributes:
        SCREEN_PATTERN (ClassVar[str]): The pattern of the file name of a screen page.
        HEADING (ClassVar[str]): The heading of the section that lists the states.
        OWNER_PATTERN (ClassVar[str]): The pattern of an owner capability folder name.
        PERSONA_PATTERN (ClassVar[str]): The pattern of a persona ID in a cell.
        ENTITY_PATTERN (ClassVar[str]): The pattern of an entity ID in a cell.
        LINK_PATTERN (ClassVar[str]): The pattern of a Markdown link, with its target in the group.
        EXTERNAL_PATTERN (ClassVar[str]): The pattern of a link target that is no page of the project.
        CELLS (ClassVar[int]): The number of cells of a row.
        HEADER_ROWS (ClassVar[int]): The number of table lines before the first data row.
        root (Path): The project root.
        folder (str): The specifications folder, relative to the root.
        logger (Logger): The logger of the reader.
    """

    SCREEN_PATTERN: ClassVar[str] = r"^s-f[1-9][0-9]*-[0-9]{2,}-.*\.md$"
    HEADING: ClassVar[str] = "## States"
    OWNER_PATTERN: ClassVar[str] = r"^(f[0-9]+)-"
    PERSONA_PATTERN: ClassVar[str] = r"\bU[0-9]+\b"
    ENTITY_PATTERN: ClassVar[str] = r"\bE-F[1-9][0-9]*-[0-9]{2,}\b"
    LINK_PATTERN: ClassVar[str] = r"\[[^\]]*\]\(([^)\s]+)\)"
    EXTERNAL_PATTERN: ClassVar[str] = r"^([A-Za-z][A-Za-z0-9+.-]*:|#)"
    CELLS: ClassVar[int] = 8
    HEADER_ROWS: ClassVar[int] = 2

    def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None:
        """Create a reader.

        Args:
            root (Path): The project root.
            folder (str): The specifications folder relative to the root, with ``/`` separators.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.root = root
        self.folder = folder

    ############################
    # Internal Helpers Methods #
    ############################

    def _cells(self, line: str) -> List[str]:
        """Split a table row into its stripped cells.

        Args:
            line (str): The row.

        Returns:
            List[str]: The cells, without the empty ones around the outer bars.
        """
        text = line.strip()
        text = text[1:] if text.startswith("|") else text
        text = text[:-1] if text.endswith("|") else text
        cells = [cell.strip() for cell in text.split("|")]
        self.logger.debug("Split a row into %d cells.", len(cells))
        return cells

    def _owner(self, path: Path) -> str:
        """Find the capability code of the nearest parent folder named ``f<digits>-...``.

        Args:
            path (Path): The path of the page.

        Returns:
            str: The code such as ``f06``, empty when no folder has one.
        """
        for parent in path.parents:
            match = re.match(self.OWNER_PATTERN, parent.name)
            if match:
                self.logger.debug("The owner of %s is %s.", path, match.group(1))
                return match.group(1)
        self.logger.debug("The page %s has no owner folder.", path)
        return ""

    def _links(self, cells: Sequence[str], page: Path) -> Tuple[List[str], Optional[str]]:
        """Resolve the links of cells against the folder of the page.

        Args:
            cells (Sequence[str]): The cells whose links are read.
            page (Path): The path of the page, relative to the root.

        Returns:
            Tuple[List[str], Optional[str]]: The targets relative to the root, and the first missing one.
        """
        links: List[str] = []
        base = page.parent.as_posix()
        for cell in cells:
            for target in re.findall(self.LINK_PATTERN, cell):
                if re.match(self.EXTERNAL_PATTERN, target):
                    self.logger.debug("Left out the external link %s.", target)
                    continue
                resolved = posixpath.normpath(posixpath.join(base, target.split("#", 1)[0]))
                if not (self.root / resolved).is_file():
                    return links, target
                links.append(resolved)
        return links, None

    def _row(self, cells: List[str], path: Path, number: int) -> Tuple[Optional[ScreenState], str]:
        """Read one data row into a state.

        Args:
            cells (List[str]): The cells of the row.
            path (Path): The path of the page, relative to the root.
            number (int): The 1-based line of the row.

        Returns:
            Tuple[Optional[ScreenState], str]: The state, or ``None`` and the reason.
        """
        if len(cells) != self.CELLS:
            return None, f"The row has {len(cells)} cells, not {self.CELLS}."
        links, missing = self._links([cells[2], cells[3]], path)
        if missing is not None:
            return None, f"The linked page {missing} does not exist."
        parts = path.name.split("-")
        try:
            state = ScreenState(
                screen="-".join(parts[:3]).upper(),
                owner=self._owner(path),
                state=cells[0],
                personas=re.findall(self.PERSONA_PATTERN, cells[2]),
                entities=re.findall(self.ENTITY_PATTERN, cells[3]),
                links=links,
                devices=[device.strip() for device in cells[5].split(",") if device.strip()],
                images=cells[6],
                page=path.as_posix(),
                line=number,
            )
        except (SEInvalidModelException, ValidationError) as error:
            self.logger.debug("The row at line %d is invalid: %s.", number, type(error).__name__)
            return None, f"The row cannot be read: {error}"
        return state, ""

    def _page(self, path: Path, names: Sequence[str]) -> Tuple[List[ScreenState], List[str]]:
        """Read the states of one page, none when one row is refused.

        Args:
            path (Path): The file of the page.
            names (Sequence[str]): The state names that are allowed.

        Returns:
            Tuple[List[ScreenState], List[str]]: The states of the page, and its problems.

        Raises:
            SESpecPageUnreadable: If the page is not UTF-8 text.
        """
        relative = path.relative_to(self.root)
        name = relative.as_posix()
        try:
            lines = path.read_bytes().decode("utf-8").splitlines()
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("The page %s cannot be read: %s", path, type(error).__name__)
            raise SESpecPageUnreadable(
                f"{name} cannot be read as UTF-8 text.",
                "Restore the file as UTF-8 text.",
            ) from error
        start = next((index for index, line in enumerate(lines) if line.strip() == self.HEADING), None)
        if start is None:
            title = next((index for index, line in enumerate(lines) if line.startswith("# ")), 0)
            self.logger.warning("Skipped the screen %s: it has no %s section.", name, self.HEADING)
            return [], [f"{name}:{title + 1}: The page has no {self.HEADING} section."]
        states: List[ScreenState] = []
        problems: List[str] = []
        table = 0
        for index in range(start + 1, len(lines)):
            line = lines[index]
            if line.startswith("## "):
                break
            if not line.lstrip().startswith("|"):
                continue
            table += 1
            if table <= self.HEADER_ROWS:
                continue
            state, reason = self._row(self._cells(line), relative, index + 1)
            if state is None:
                problems.append(f"{name}:{index + 1}: {reason}")
            elif state.state not in names:
                problems.append(f"{name}:{index + 1}: The state {state.state} is not one of {', '.join(names)}.")
            else:
                states.append(state)
        if problems:
            self.logger.warning("Skipped the screen %s: %d row(s) refused.", name, len(problems))
            return [], problems
        self.logger.debug("Read %d states of %s.", len(states), name)
        return states, []

    ############################
    # Publicly Exposed Methods #
    ############################

    def states(self, names: Sequence[str]) -> Tuple[List[ScreenState], List[str]]:
        """List the states of every screen page, leaving out each screen with a refused row.

        Args:
            names (Sequence[str]): The state names that are allowed.

        Returns:
            Tuple[List[ScreenState], List[str]]: The states in sorted path order, and the problems as
                ``<page>:<line>: <reason>``.
        """
        states: List[ScreenState] = []
        problems: List[str] = []
        pages = sorted(
            path for path in (self.root / self.folder).rglob("*.md") if re.match(self.SCREEN_PATTERN, path.name)
        )
        for path in pages:
            found, refused = self._page(path, names)
            states.extend(found)
            problems.extend(refused)
        self.logger.debug("Read %d states from %d screen pages, %d problems.", len(states), len(pages), len(problems))
        return states, problems
