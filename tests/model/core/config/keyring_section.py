from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection


class KeyringSection(HarnessSection):
    SECTION: ClassVar[str] = "keyring"

    name: str
    token_key: Optional[str] = None
    password_key: Optional[str] = None
