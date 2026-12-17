from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection


class TokenSection(HarnessSection):
    SECTION: ClassVar[str] = "token"

    token: str = Field(description="A credential, which validation refuses.")
