from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.extension.adapter.ai.envelope import JsonEnvelopeReader


class GeminiOutputReader(JsonEnvelopeReader):
    """Read the JSON envelope that ``gemini -p --output-format json`` prints into an agent output.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The identifier of the adapter, ``gemini``.
        DISPLAY_NAME (ClassVar[str]): The name of the tool in the logs.
    """

    ADAPTER_ID: ClassVar[str] = "gemini"
    DISPLAY_NAME: ClassVar[str] = "Gemini"
