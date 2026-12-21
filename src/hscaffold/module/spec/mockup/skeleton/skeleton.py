from __future__ import annotations

# Standard library imports
from html import escape
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.model.module.spec.mockup.mockup import Mockup
from hscaffold.model.module.spec.mockup.state.state import ScreenState


class MockupSkeleton:
    """The mock-up drawn without an AI tool: a table of marked placeholders, one column per field.

    Attributes:
        TEMPLATE (ClassVar[str]): The skeleton template, below ``conf/templates``.
        FIELDS_HEADING (ClassVar[str]): The heading of the section that lists the fields of an entity.
        NO_TOKENS (ClassVar[str]): The text shown when there is no design tokens file.
        EVERY_PERSONA (ClassVar[str]): The persona text of a mock-up that has no persona.
        logger (Logger): The logger of the class.
    """

    TEMPLATE: ClassVar[str] = "spec/mockup/skeleton.html"
    FIELDS_HEADING: ClassVar[str] = "## Fields"
    NO_TOKENS: ClassVar[str] = "none"
    EVERY_PERSONA: ClassVar[str] = "every persona of the row"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the skeleton.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def fields(self, entity_page: Path) -> List[str]:
        """Read the fields of an entity page.

        Args:
            entity_page (Path): The entity page.

        Returns:
            List[str]: The first column of the table under ``## Fields``, without the header row.
        """
        found: List[str] = []
        inside = False
        rows = 0
        for line in TextFile().read(entity_page).splitlines():
            text = line.strip()
            if text.startswith("## "):
                inside = text == self.FIELDS_HEADING
                continue
            if not inside or not text.startswith("|"):
                continue
            rows += 1
            cells = [cell.strip() for cell in text.strip("|").split("|")]
            if rows <= 2 or not cells or not cells[0]:
                continue
            found.append(cells[0].strip("`").strip())
        self.logger.debug("Read %d fields of %s.", len(found), entity_page.name)
        return found

    def render(self, mockup: Mockup, state: ScreenState, fields: Sequence[str], tokens: Optional[str]) -> str:
        """Fill the skeleton template.

        Args:
            mockup (Mockup): The mock-up to draw.
            state (ScreenState): The screen state it shows.
            fields (Sequence[str]): The fields, one column each.
            tokens (Optional[str]): The design tokens file, when there is one.

        Returns:
            str: The HTML 5 page, every value escaped.

        Raises:
            SETemplateVariableMissing: When a placeholder has no value.
        """
        screen = escape(mockup.screen)
        values: Dict[str, str] = {
            "title": escape(f"{mockup.screen} {state.state} {mockup.device}"),
            "screen": screen,
            "state": escape(state.state),
            "device": escape(mockup.device),
            "persona": escape(mockup.persona if mockup.persona else self.EVERY_PERSONA),
            "tokens": escape(tokens if tokens else self.NO_TOKENS),
            "header": "".join(f"<th>{escape(field)}</th>" for field in fields),
            "cells": "".join(f'<td data-placeholder="true">[{escape(field)}]</td>' for field in fields),
        }
        template = AppConfigFile().templates() / self.TEMPLATE
        self.logger.debug("Drew the skeleton of %s with %d fields.", mockup.screen, len(fields))
        return TemplateRenderer().fill(template, values)
