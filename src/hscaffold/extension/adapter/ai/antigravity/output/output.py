from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.extension.adapter.ai.envelope import JsonEnvelopeReader


class AntigravityOutputReader(JsonEnvelopeReader):
    """Read the JSON envelope that ``agy -p --output-format json`` prints into an agent output.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The identifier of the adapter, ``antigravity``.
        DISPLAY_NAME (ClassVar[str]): The name of the tool in the logs.
    """

    ADAPTER_ID: ClassVar[str] = "antigravity"
    DISPLAY_NAME: ClassVar[str] = "Antigravity"
