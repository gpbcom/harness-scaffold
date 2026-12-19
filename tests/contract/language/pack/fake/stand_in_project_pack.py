from __future__ import annotations

# Standard library imports
from logging import Logger
from typing import Dict, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.pack.generic.generic import GenericPack
from hscaffold.model.core.config.language.config import LanguageConfig


class StandInProjectPack(GenericPack):
    """The generic pack of a stand-in project that declares all five commands, each ``stand-in <name>``."""

    def __init__(self, logger: Optional[Logger] = None) -> None:
        commands: Dict[str, JsonValue] = {
            name: {"command": f"stand-in {name}", "working-folder": "."} for name in self.COMMAND_NAMES
        }
        declared = LanguageConfig.model_validate({"id": "generic", "commands": commands})
        super().__init__(declared, logger)
