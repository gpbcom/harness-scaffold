from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class RegistryKind(StrEnum):
    """Kind of plug-in the registry of packs and adapters holds.

    Attributes:
        LANGUAGE_PACK: A language pack.
        GIT_HOST: A Git host adapter.
        PM_TOOL: A project management tool adapter.
        AI_TOOL: An AI tool adapter.
        CAPTURE: A screen capture driver.
    """

    LANGUAGE_PACK = "language-pack"
    GIT_HOST = "git-host"
    PM_TOOL = "pm-tool"
    AI_TOOL = "ai-tool"
    CAPTURE = "capture"

    @property
    def group(self) -> str:
        """Return the entry-point group of this kind.

        Returns:
            str: The group, ``hscaffold.`` followed by the value with underscores for its hyphens and an ``s``.
        """
        return f"hscaffold.{self.value.replace('-', '_')}s"
