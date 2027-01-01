from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set

# Third-party imports
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.config.app.exception import SEAppConfigSectionMissing, SEAppConfigUnreadable
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.template.template import Template
from hscaffold.model.module.spec.kind.kind import SpecKind
from hscaffold.model.module.spec.template.exception import SEInvalidSpecTemplateException
from hscaffold.model.module.spec.template.template import SpecTemplate
from hscaffold.module.document.heading.heading import DocumentHeading
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.spec.exception import (
    SESpecTemplateNoSection,
    SESpecTemplateSectionRemoved,
    SESpecTemplateSetUnreadable,
)


class SpecPageTemplate:
    """The templates of the specification pages: the shipped ones, the project's overrides and a new page's text.

    Attributes:
        SECTION (ClassVar[str]): The section of ``app.yaml`` that lists the shipped templates.
        TEMPLATES_OWNER (ClassVar[str]): The folder of the shipped template files, below ``conf/templates``.
        CATALOG_FILE (ClassVar[str]): The name of the file that lists the templates of a folder on disk.
        LIST_KEY (ClassVar[str]): The key of the list of entries.
        TEMPLATES_FOLDER (ClassVar[str]): The folder of the page templates, below the specifications folder.
        STATUS_PREFIX (ClassVar[str]): The start of a status line.
        STATUS_ENTRY (ClassVar[str]): The entry of the document icon list that gives the status icon of a new page.
        STATUS_WORD (ClassVar[str]): The word of the status of a new page.
        SECTION_PREFIX (ClassVar[str]): The start of a level-two heading.
        FENCE (ClassVar[str]): The start of a code fence line.
        folder (Path): The folder of the shipped template files, with the ``templates.yaml`` when one is read.
        on_disk (bool): Whether the list is read from a ``templates.yaml`` in the folder rather than ``app.yaml``.
        source (str): Where the list is read from, shown in messages.
        icons (DocumentIcons): The document icon list.
        heading (DocumentHeading): The comparer of headings by their words.
        logger (Logger): The logger of the templates.

    Notes:
        - **No template text is logged**, only paths, IDs and counts.
        - An overriding template must keep the sections a page needs. The check of existing pages is not done here.
    """

    SECTION: ClassVar[str] = "spec-templates"
    TEMPLATES_OWNER: ClassVar[str] = "spec"
    CATALOG_FILE: ClassVar[str] = "templates.yaml"
    LIST_KEY: ClassVar[str] = "templates"
    TEMPLATES_FOLDER: ClassVar[str] = "_templates"
    STATUS_PREFIX: ClassVar[str] = "**Status:**"
    STATUS_ENTRY: ClassVar[str] = "not-started"
    STATUS_WORD: ClassVar[str] = "to specify"
    SECTION_PREFIX: ClassVar[str] = "## "
    FENCE: ClassVar[str] = "```"

    def __init__(
        self,
        folder: Optional[Path] = None,
        icons: Optional[DocumentIcons] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader of the templates.

        Args:
            folder (Optional[Path]): The folder of a ``templates.yaml`` and its files, ``conf/templates/spec`` and
                the section of ``app.yaml`` by default.
            icons (Optional[DocumentIcons]): The document icon list, the shipped one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.icons = icons if icons else DocumentIcons()
        self.heading = DocumentHeading()
        self.on_disk = folder is not None
        self.folder = folder if folder else AppConfigFile().templates(self.TEMPLATES_OWNER)
        self.source = (
            str(self.folder / self.CATALOG_FILE) if self.on_disk else f"the section {self.SECTION} of app.yaml"
        )

    ############################
    # Internal Helpers Methods #
    ############################

    def _text_data(self, path: Path) -> JsonValue:
        """Read and parse a ``templates.yaml`` on disk.

        Args:
            path (Path): The file.

        Returns:
            JsonValue: The parsed document.

        Raises:
            SESpecTemplateSetUnreadable: If the file is missing, unreadable or not YAML.
        """
        self.logger.debug("Reading the template set %s.", path)
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("The template set %s cannot be read: %s", path, type(error).__name__)
            raise SESpecTemplateSetUnreadable(
                f"{path} cannot be read.",
                "Restore the file as UTF-8 text.",
            ) from error
        try:
            data: JsonValue = yaml.safe_load(text)
        except yaml.YAMLError as error:
            self.logger.error("The template set %s is not YAML: %s", path, type(error).__name__)
            raise SESpecTemplateSetUnreadable(
                f"{path} is not valid YAML.",
                "Fix the YAML syntax of the file.",
            ) from error
        return data

    def _section_data(self) -> JsonValue:
        """Read the section of ``app.yaml``.

        Returns:
            JsonValue: The section.

        Raises:
            SESpecTemplateSetUnreadable: If ``app.yaml`` is unreadable or has no such section.
        """
        self.logger.debug("Reading the template set from %s.", self.source)
        try:
            return AppConfigFile().section(self.SECTION)
        except (SEAppConfigUnreadable, SEAppConfigSectionMissing) as error:
            self.logger.error("The template set %s cannot be read: %s", self.source, type(error).__name__)
            raise SESpecTemplateSetUnreadable(
                f"{self.source} cannot be read.",
                "Restore the section of app.yaml.",
            ) from error

    def _items(self) -> List[JsonValue]:
        """Read the raw entries of the template set.

        Returns:
            List[JsonValue]: The list held under ``templates``.

        Raises:
            SESpecTemplateSetUnreadable: If the source is unreadable, not YAML or not a mapping with a list.
        """
        data = self._text_data(self.folder / self.CATALOG_FILE) if self.on_disk else self._section_data()
        items = data.get(self.LIST_KEY) if isinstance(data, dict) else None
        if not isinstance(items, list):
            self.logger.error("The template set %s holds no list under %s.", self.source, self.LIST_KEY)
            raise SESpecTemplateSetUnreadable(
                f"{self.source} is not a mapping with a list under {self.LIST_KEY}.",
                f"Write the source as a mapping with the key {self.LIST_KEY} holding a list.",
            )
        return items

    def _validated(self, item: JsonValue) -> SpecTemplate:
        """Validate one raw entry.

        Args:
            item (JsonValue): The raw entry.

        Returns:
            SpecTemplate: The validated entry.

        Raises:
            SESpecTemplateSetUnreadable: If the model refuses the entry.
        """
        try:
            return SpecTemplate.model_validate(item)
        except (SEInvalidSpecTemplateException, ValidationError, ValueError) as error:
            self.logger.error("An entry of the template set is refused: %s", type(error).__name__)
            raise SESpecTemplateSetUnreadable(
                f"{self.source} holds an entry that is refused: {error}",
                "Fix the entry.",
            ) from error

    def _find(self, template_id: str) -> SpecTemplate:
        """Find the shipped entry of a template id.

        Args:
            template_id (str): The id of the template.

        Returns:
            SpecTemplate: The entry.

        Raises:
            SESpecTemplateSetUnreadable: When no entry has the id.
        """
        for entry in self.entries():
            if entry.id == template_id:
                return entry
        self.logger.error("No shipped template has the id %s.", template_id)
        raise SESpecTemplateSetUnreadable(
            f"No shipped template has the id {template_id}.",
            "Use a kind whose template is one of the shipped ones.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def entries(self) -> List[SpecTemplate]:
        """Read the entries of the template set.

        Returns:
            List[SpecTemplate]: The validated entries, in file order.

        Raises:
            SESpecTemplateSetUnreadable: If the file is unreadable or invalid, two entries share an id or a target,
                or a template file does not exist.
        """
        entries = [self._validated(item) for item in self._items()]
        ids: Set[str] = set()
        targets: Set[str] = set()
        for entry in entries:
            if entry.id in ids:
                self.logger.error("The template set %s holds the id %s twice.", self.source, entry.id)
                raise SESpecTemplateSetUnreadable(
                    f"{self.source} holds the id {entry.id} twice.",
                    "Give each entry its own id.",
                )
            if entry.target in targets:
                self.logger.error("The template set %s holds the target %s twice.", self.source, entry.target)
                raise SESpecTemplateSetUnreadable(
                    f"{self.source} holds the target {entry.target} twice.",
                    "Give each entry its own target.",
                )
            if not (self.folder / entry.file).is_file():
                self.logger.error("The template set %s names the missing file %s.", self.source, entry.file)
                raise SESpecTemplateSetUnreadable(
                    f"{self.source} names the missing file {entry.file}.",
                    "Add the file or remove the entry.",
                )
            ids.add(entry.id)
            targets.add(entry.target)
        self.logger.info("Read %d template entries from %s.", len(entries), self.folder)
        return entries

    def templates(self) -> List[Template]:
        """Give the entries as the templates a renderer renders.

        Returns:
            List[Template]: One template per entry, in file order.

        Raises:
            SESpecTemplateSetUnreadable: If the set is unreadable or invalid.
        """
        templates = [
            Template(id=entry.id, version=entry.version, path=self.folder / entry.file) for entry in self.entries()
        ]
        self.logger.debug("Built %d templates from %s.", len(templates), self.folder)
        return templates

    def status(self) -> str:
        """Give the status of a new page.

        Returns:
            str: The icon of ``STATUS_ENTRY`` and ``STATUS_WORD``.
        """
        return self.icons.badge(self.STATUS_ENTRY, self.STATUS_WORD)

    def sections(self, text: str) -> List[str]:
        """List the level-two headings of a template text, in order.

        Args:
            text (str): The template text.

        Returns:
            List[str]: Each line that starts with ``## `` outside code fences, right-stripped.
        """
        found: List[str] = []
        fenced = False
        for line in text.splitlines():
            if line.lstrip().startswith(self.FENCE):
                fenced = not fenced
            elif not fenced and line.startswith(self.SECTION_PREFIX):
                found.append(line.rstrip())
        self.logger.debug("Found %d sections.", len(found))
        return found

    def check_sections(self, template: SpecTemplate, text: str, source: str) -> None:
        """Refuse an override that has no section or drops a required one.

        Args:
            template (SpecTemplate): The shipped template the override replaces.
            text (str): The text of the override.
            source (str): The path of the override, shown to the person.

        Raises:
            SESpecTemplateNoSection: If the text has no ``## `` section.
            SESpecTemplateSectionRemoved: If a required section of the template is missing.
        """
        found = self.sections(text)
        if not found:
            self.logger.error("The override %s has no section.", source)
            raise SESpecTemplateNoSection(
                f"The override {source} has no section.",  # noqa: E501
                "Add the sections of the shipped template to the override.",
            )
        present = [self.heading.words(line) for line in found]
        for required in template.required_sections:
            if self.heading.words(required) not in present:
                self.logger.error("The override %s drops the section %s.", source, required)
                raise SESpecTemplateSectionRemoved(
                    f"The override {source} drops the required section {required}.",  # noqa: E501
                    f"Put the section {required} back in the override.",
                )

    def text(self, root: Path, specs_folder: str, kind: SpecKind, config: HarnessConfig) -> str:
        """Return the template of a kind: the project's override if there is one, else the shipped one.

        Args:
            root (Path): The project root.
            specs_folder (str): The specifications folder relative to the root, with ``/`` separators.
            kind (SpecKind): The kind of the page.
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            str: The template text.

        Raises:
            SESpecTemplateSetUnreadable: When the template set cannot be read or has no such template.
            SETemplateNotFound: When the template is missing.
            SETemplateVariableMissing: When a template variable has no value.
            SETemplateVariableInvalid: When a template variable is invalid.
            SESpecTemplateNoSection: When an override has no section.
            SESpecTemplateSectionRemoved: When an override lacks a required section.
        """
        entry = self._find(kind.template)
        shipped = TemplateRenderer(self.templates()).render(entry.id, config).text
        path = f"{specs_folder}/{self.TEMPLATES_FOLDER}/{entry.id}.md"
        report = OverrideFolder(root).merge_all({path: shipped})
        texts = {merge.key: merge.value for merge in report.merged}
        merged = self.icons.fill(texts[path])
        if path in report.applied:
            self.check_sections(entry, merged, f"{OverrideFolder.DEFAULT_FOLDER}/{path}")
            self.logger.info("Using the override of the template %s.", entry.id)
        else:
            self.logger.debug("Using the shipped template %s.", entry.id)
        return merged

    def page(self, template_text: str, heading: str, breadcrumb: str, footer: str) -> str:
        """Build the text of a new page from its template.

        Args:
            template_text (str): The template text.
            heading (str): The heading line of the page.
            breadcrumb (str): The breadcrumb line of the page.
            footer (str): The footer line of the page.

        Returns:
            str: The page: breadcrumb, heading, status, the template below its heading, a rule and the footer.
        """
        lines = template_text.splitlines()
        start = 0
        for index, line in enumerate(lines):
            if line.startswith("# "):
                start = index + 1
                break
        body: List[str] = [line for line in lines[start:] if not line.startswith(self.STATUS_PREFIX)]
        while body and not body[0].strip():
            body.pop(0)
        while body and not body[-1].strip():
            body.pop()
        parts = [breadcrumb, "", heading, "", f"{self.STATUS_PREFIX} {self.status()}", ""]
        parts.extend(body)
        parts.extend(["", "---", "", footer])
        self.logger.debug("Built a page of %d lines.", len(parts))
        return "\n".join(parts) + "\n"
