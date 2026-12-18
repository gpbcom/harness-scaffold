from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, NoReturn, Optional, Tuple

# Third-party imports
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.page.page import RulePage
from hscaffold.module.rule.exception import SERuleDefinitionUnreadableError, SERulePageExistsError


class RulePageFile:
    """The page of a rule, written once in its Rule, Why and Check parts, and the rule file beside it.

    Attributes:
        PARTS (ClassVar[Tuple[str, ...]]): The parts of a page, in order.
        SUFFIX (ClassVar[str]): The suffix of a page file.
        DEFINITION_SUFFIX (ClassVar[str]): The suffix of a rule file, the definition of the new format.
        text (TextFile): The reader and writer of the files.
        logger (Logger): The logger of the class.

    Notes:
        - A rule file is read by ``read_definition`` and rendered by ``render_definition``, which writes no file.
        - **No rule text is logged**, only paths and IDs.
    """

    PARTS: ClassVar[Tuple[str, ...]] = ("Rule", "Why", "Check")
    SUFFIX: ClassVar[str] = ".md"
    DEFINITION_SUFFIX: ClassVar[str] = ".yaml"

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

    def _refuse_definition(self, cause: str, path: Path, error: Optional[BaseException] = None) -> NoReturn:
        """Log an unusable rule file and raise its error.

        Args:
            cause (str): The sentence that says what is wrong.
            path (Path): The rule file, named in the log.
            error (Optional[BaseException]): The error that led to the refusal.

        Raises:
            SERuleDefinitionUnreadableError: Always.
        """
        self.logger.error("The rule file %s is unusable.", path)
        raise SERuleDefinitionUnreadableError(cause, "Fix the rule file.") from error

    def _enforcer_data(self, enforcer: Enforcer) -> Dict[str, JsonValue]:
        """Build the mapping of one enforcer of a rule file.

        Args:
            enforcer (Enforcer): The enforcer.

        Returns:
            Dict[str, JsonValue]: Its kind, path unless ``None``, what, then its command and pattern when present.
        """
        self.logger.debug("Building the mapping of a %s enforcer.", enforcer.kind.value)
        data: Dict[str, JsonValue] = {"kind": enforcer.kind.value}
        if enforcer.path is not None:
            data["path"] = enforcer.path
        data["what"] = enforcer.what
        if enforcer.command is not None:
            data["command"] = enforcer.command.model_dump(mode="json", exclude_none=True)
        if enforcer.pattern is not None:
            data["pattern"] = enforcer.pattern.model_dump(mode="json")
        return data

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

    def definition_path(self, pages_dir: Path, rule_id: str) -> Path:
        """Give the path of the rule file of a rule.

        Args:
            pages_dir (Path): The folder of the rule pages.
            rule_id (str): The rule ID.

        Returns:
            Path: The rule file, beside the page of the rule.
        """
        return pages_dir / f"{rule_id}{self.DEFINITION_SUFFIX}"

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

    def render_definition(self, definition: RuleDefinition) -> str:
        """Render a rule file.

        Args:
            definition (RuleDefinition): The definition to render.

        Returns:
            str: The YAML of the rule file, ending with one line end, its keys in the order of the rule file.
        """
        data: Dict[str, JsonValue] = {
            "id": definition.id,
            "scope": {"paths": list(definition.scope.paths), "languages": list(definition.scope.languages)},
            "severity": definition.severity.value,
        }
        if definition.backlog:
            data["backlog"] = list(definition.backlog)
        data["examples"] = {"broken": definition.examples.broken, "clean": definition.examples.clean}
        data["enforcers"] = [self._enforcer_data(item) for item in definition.enforcers]
        self.logger.debug("Rendering the rule file of %s.", definition.id)
        return yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=1000000)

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

    def read_definition(self, path: Path) -> Optional[RuleDefinition]:
        """Read a rule file into its definition.

        Args:
            path (Path): The rule file.

        Returns:
            Optional[RuleDefinition]: The definition, or ``None`` when the file does not exist.

        Raises:
            SERuleDefinitionUnreadableError: If the file is not UTF-8 or YAML, is not a mapping, is refused by the
                model, or holds an ID that is not its file name.
        """
        if not path.exists():
            self.logger.debug("No rule file at %s.", path)
            return None
        try:
            content = self.text.read(path)
        except SETextFileUnreadable as error:
            self._refuse_definition(f"Cannot read the rule file {path}.", path, error)
        try:
            data = yaml.safe_load(content)
        except yaml.YAMLError as error:
            mark = getattr(error, "problem_mark", None)
            where = f" at line {mark.line + 1}" if mark is not None else ""
            self._refuse_definition(f"Invalid YAML in {path}{where}.", path, error)
        if not isinstance(data, dict):
            self._refuse_definition(f"The rule file {path} is not a mapping.", path)
        try:
            definition = RuleDefinition.model_validate(data)
        except (SEInvalidModelException, ValidationError) as error:
            self._refuse_definition(f"The rule file {path} is invalid.", path, error)
        if definition.id != path.stem:
            self._refuse_definition(f"The ID {definition.id!r} of {path} is not its file name.", path)
        self.logger.info("Read the rule file %s.", path)
        return definition
