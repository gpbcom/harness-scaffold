from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.spec.kind.kind import SpecKind
from hscaffold.model.module.spec.page.enums import SpecPageVariant
from hscaffold.model.module.spec.template.template import SpecTemplate
from hscaffold.module.spec.exception import SESpecInterfaceMissing, SESpecPageRequestInvalid
from hscaffold.module.spec.page.template.template import SpecPageTemplate


class SpecScreenTemplate(SpecPageTemplate):
    """The GUI screen and list-view templates, offered only when the project declares a graphical interface.

    Attributes:
        SECTION (ClassVar[str]): The section of ``app.yaml`` that lists the two templates.
        KIND_CODE (ClassVar[str]): The code of the kind of the screen pages.
        SCREEN_ID (ClassVar[str]): The id of the screen template.
        LIST_ID (ClassVar[str]): The id of the list-view template.
        logger (Logger): The logger of the screen templates.

    Notes:
        - A project with no interface has no screen page (BR-F10-01), so nothing here is rendered for it.
    """

    SECTION: ClassVar[str] = "spec-screen-templates"
    KIND_CODE: ClassVar[str] = "s"
    SCREEN_ID: ClassVar[str] = "gui-screen"
    LIST_ID: ClassVar[str] = "gui-list"

    def __init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader of the screen templates.

        Args:
            folder (Optional[Path]): The folder of a ``templates.yaml`` and its files, the section of ``app.yaml``
                by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(folder)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def is_declared(self, config: HarnessConfig) -> bool:
        """Tell whether the project declares a graphical interface.

        Args:
            config (HarnessConfig): The configuration of the project.

        Returns:
            bool: ``True`` when ``gui`` is set and lists an interface.
        """
        return config.gui is not None and config.gui.is_declared

    def declared_entries(self, config: HarnessConfig) -> List[SpecTemplate]:
        """Read the entries to render for the project.

        Args:
            config (HarnessConfig): The configuration of the project.

        Returns:
            List[SpecTemplate]: The two entries when an interface is declared, else none.
        """
        if not self.is_declared(config):
            self.logger.debug("No graphical interface is declared, so no screen template is rendered.")
            return []
        return self.entries()

    def report(self, config: HarnessConfig) -> str:
        """Describe the graphical interfaces of the project.

        Args:
            config (HarnessConfig): The configuration of the project.

        Returns:
            str: The information line, saying the capability is off or listing the interfaces.
        """
        if config.gui is None or not config.gui.is_declared:
            self.logger.debug("No graphical interface is declared.")
            return "Graphical interfaces: off, none is declared in harness.yaml."
        names = ", ".join(f"{item.name} ({item.kind.value})" for item in config.gui.interfaces)
        self.logger.debug("The project declares %d graphical interfaces.", len(config.gui.interfaces))
        return (
            f"Graphical interfaces: {names}. "
            "Make a screen page with hscaffold spec new s, and add --variant list for a list view."
        )

    def kinds(self, kind: SpecKind) -> List[SpecKind]:
        """Make the two copies of the screen kind, one per template.

        Args:
            kind (SpecKind): The screen kind of the catalogue.

        Returns:
            List[SpecKind]: The copies with the templates ``gui-screen`` then ``gui-list``.
        """
        self.logger.debug("Making the screen kinds of %s.", kind.code)
        return [
            kind.model_copy(update={"template": self.SCREEN_ID}),
            kind.model_copy(update={"template": self.LIST_ID}),
        ]

    def kind_for(self, kind: SpecKind, variant: Optional[SpecPageVariant], config: HarnessConfig) -> SpecKind:
        """Choose the kind of a page request.

        Args:
            kind (SpecKind): The kind of the request.
            variant (Optional[SpecPageVariant]): The variant asked for, if any.
            config (HarnessConfig): The configuration of the project.

        Returns:
            SpecKind: The kind itself, or for the screen kind a copy with the template of the variant.

        Raises:
            SESpecPageRequestInvalid: If a variant is given for a kind other than the screen.
            SESpecInterfaceMissing: If the screen kind is asked for and no interface is declared.
        """
        if kind.code != self.KIND_CODE:
            if variant is not None:
                self.logger.error("The kind %s has no variant %s.", kind.code, variant.value)
                raise SESpecPageRequestInvalid(
                    f"The kind {kind.code} has no variant {variant.value}.",
                    "Leave out --variant, which only the screen kind takes.",
                )
            return kind
        if not self.is_declared(config):
            self.logger.error("A screen page is asked for and no graphical interface is declared.")
            raise SESpecInterfaceMissing(
                "No graphical interface declared in harness.yaml.",
                "Declare one under gui.interfaces in harness.yaml.",
            )
        template = self.LIST_ID if variant == SpecPageVariant.LIST else self.SCREEN_ID
        self.logger.debug("The screen kind takes the template %s.", template)
        return kind.model_copy(update={"template": template})
