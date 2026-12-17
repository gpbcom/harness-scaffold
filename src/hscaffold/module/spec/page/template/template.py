from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.spec.kind.kind import SpecKind
from hscaffold.model.module.spec.template.template import SpecTemplate
from hscaffold.module.spec.exception import SESpecTemplateSetUnreadable
from hscaffold.module.spec.page.template.section.check import TemplateSectionCheck
from hscaffold.module.spec.page.template.set import SpecTemplateSet


class PageTemplateSource:
    """The template of a kind, the project's override first, and the text of a new page built from it.

    Attributes:
        TEMPLATES_FOLDER (ClassVar[str]): The folder of the page templates, below the specifications folder.
        STATUS_PREFIX (ClassVar[str]): The start of a status line.
        STATUS (ClassVar[str]): The status of a new page.
        root (Path): The project root.
        folder (str): The specifications folder relative to the root, with ``/`` separators.
        template_set (SpecTemplateSet): The shipped templates.
        section_check (TemplateSectionCheck): The check of an overriding template.
        logger (Logger): The logger of the source.

    Notes:
        - No content of a file is logged, only paths and counts.
    """

    TEMPLATES_FOLDER: ClassVar[str] = "_templates"
    STATUS_PREFIX: ClassVar[str] = "**Status:**"
    STATUS: ClassVar[str] = "⬜ to specify"

    def __init__(
        self,
        root: Path,
        folder: str,
        template_set: Optional[SpecTemplateSet] = None,
        section_check: Optional[TemplateSectionCheck] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the source.

        Args:
            root (Path): The project root.
            folder (str): The specifications folder relative to the root, with ``/`` separators.
            template_set (Optional[SpecTemplateSet]): The templates, a new set when ``None``.
            section_check (Optional[TemplateSectionCheck]): The section check, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.root = root
        self.folder = folder
        self.template_set = template_set if template_set else SpecTemplateSet()
        self.section_check = section_check if section_check else TemplateSectionCheck()

    ############################
    # Internal Helpers Methods #
    ############################

    def _entry(self, template_id: str) -> SpecTemplate:
        """Find the shipped entry of a template id.

        Args:
            template_id (str): The id of the template.

        Returns:
            SpecTemplate: The entry.

        Raises:
            SESpecTemplateSetUnreadable: When no entry has the id.
        """
        for entry in self.template_set.entries():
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

    def text(self, kind: SpecKind, config: HarnessConfig) -> str:
        """Return the template of a kind: the project's override if there is one, else the shipped one.

        Args:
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
        entry = self._entry(kind.template)
        shipped = TemplateRenderer(self.template_set.templates()).render(entry.id, config).text
        path = f"{self.folder}/{self.TEMPLATES_FOLDER}/{entry.id}.md"
        report = OverrideFolder(self.root).merge_all({path: shipped})
        merged = report.merged[path]
        if path in report.applied:
            self.section_check.check(entry, merged, f"{OverrideFolder.DEFAULT_FOLDER}/{path}")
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
        parts = [breadcrumb, "", heading, "", f"{self.STATUS_PREFIX} {self.STATUS}", ""]
        parts.extend(body)
        parts.extend(["", "---", "", footer])
        self.logger.debug("Built a page of %d lines.", len(parts))
        return "\n".join(parts) + "\n"
