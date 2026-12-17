from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.rule.page.page import RulePage
from hscaffold.module.rule.exception import SERulePageExistsError


class RulePageFile:
    """The page of a rule, written once, in its Rule, Why and Check parts.

    Attributes:
        PARTS (ClassVar[Tuple[str, ...]]): The parts of a page, in order.
        SUFFIX (ClassVar[str]): The suffix of a page file.
        text (TextFile): The reader and writer of the files.
        logger (Logger): The logger of the class.

    Notes:
        - **No rule text is logged**, only paths and IDs.
    """

    PARTS: ClassVar[Tuple[str, ...]] = ("Rule", "Why", "Check")
    SUFFIX: ClassVar[str] = ".md"

    def __init__(self, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the page file.

        Args:
            text (Optional[TextFile]): The reader and writer to use, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.text = text if text else TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _sort_key(self, rule_id: str) -> Tuple[str, int]:
        """Build the sort key of an ID, its prefix then its number.

        Args:
            rule_id (str): The ID, such as ``RULE-10``.

        Returns:
            Tuple[str, int]: The prefix and the number, 0 when there is none.
        """
        self.logger.debug("Sorting the ID %s.", rule_id)
        prefix, _, number = rule_id.rpartition("-")
        return (prefix, int(number) if number.isdigit() else 0)

    ############################
    # Publicly Exposed Methods #
    ############################

    def page_path(self, folder: Path, rule_id: str) -> Path:
        """Give the path of the page of a rule.

        Args:
            folder (Path): The folder of the pages.
            rule_id (str): The ID of the rule.

        Returns:
            Path: The page file.
        """
        return folder / f"{rule_id}{self.SUFFIX}"

    def render_page(self, page: RulePage) -> str:
        """Render a page.

        Args:
            page (RulePage): The page to render.

        Returns:
            str: The Markdown of the page, ending with one line end.
        """
        return (
            f'# <a id="{page.anchor}"></a>{page.id}: {page.title}\n'
            f"\n## {self.PARTS[0]}\n\n{page.rule}\n"
            f"\n## {self.PARTS[1]}\n\n{page.why}\n"
            f"\n## {self.PARTS[2]}\n\n{page.check}\n"
        )

    def missing_parts(self, text: str) -> List[str]:
        """Find the parts a page lacks.

        Args:
            text (str): The Markdown of the page.

        Returns:
            List[str]: The parts whose heading is absent or comes before the previous part's, in order.
        """
        lines = [line.rstrip() for line in text.split("\n")]
        missing: List[str] = []
        position = 0
        for part in self.PARTS:
            heading = f"## {part}"
            found = next((index for index in range(position, len(lines)) if lines[index] == heading), None)
            if found is None:
                missing.append(part)
            else:
                position = found + 1
        self.logger.debug("The page lacks %d parts.", len(missing))
        return missing

    def ids(self, folder: Path) -> List[str]:
        """List the IDs of the pages of a folder.

        Args:
            folder (Path): The folder of the pages.

        Returns:
            List[str]: The stems of its Markdown files, by prefix then number, empty when it does not exist.
        """
        if not folder.is_dir():
            return []
        stems = [item.stem for item in folder.glob(f"*{self.SUFFIX}") if item.is_file()]
        self.logger.debug("Found %d pages in %s.", len(stems), folder)
        return sorted(stems, key=self._sort_key)

    def add(self, path: Path, page: RulePage) -> bool:
        """Write the page of a new rule.

        Args:
            path (Path): The page file.
            page (RulePage): The page to write.

        Returns:
            bool: ``True`` when the page was written.

        Raises:
            SERulePageExistsError: If the file already exists.
        """
        if path.exists():
            self.logger.error("The page %s already exists.", path)
            raise SERulePageExistsError(
                f"The page {path} already exists.",
                "Choose another rule, or edit the page by hand.",
            )
        return self.text.replace_text(path, self.render_page(page))
