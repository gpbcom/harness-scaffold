from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.models.specs.spec_templates.spec_template import SpecTemplate
from hscaffold.modules.specs.exceptions import SESpecTemplateNoSection, SESpecTemplateSectionRemoved


class TemplateSectionCheck:
    """Checks that an overriding page template keeps the sections a page needs.

    Attributes:
        SECTION_PREFIX (ClassVar[str]): The start of a level-two heading.
        FENCE (ClassVar[str]): The start of a code fence line.
        logger (Logger): The logger of the check.

    Notes:
        - It reads only the override's text: the check of existing pages is not its work.
    """

    SECTION_PREFIX: ClassVar[str] = "## "
    FENCE: ClassVar[str] = "```"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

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

    def check(self, template: SpecTemplate, text: str, source: str) -> None:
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
        for required in template.required_sections:
            if required not in found:
                self.logger.error("The override %s drops the section %s.", source, required)
                raise SESpecTemplateSectionRemoved(
                    f"The override {source} drops the required section {required}.",  # noqa: E501
                    f"Put the section {required} back in the override.",
                )
