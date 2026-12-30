from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.registry.source.licence.exception import SEPackLicenceInvalidText
from hscaffold.model.extension.registry.source.link.exception import SEPackLinkInvalidUrl
from hscaffold.model.extension.registry.source.link.link import PackLink


class PackLicence(BaseModel):
    """The licence a pack states, whose form alone is checked (D61).

    Attributes:
        PROPRIETARY (ClassVar[str]): The word that opens a proprietary licence, followed by the URL of its terms.
        NOT_STATED (ClassVar[str]): The words shown for a pack that states no licence, refused as a licence.
        SPDX_PATTERN (ClassVar[str]): The pattern of an SPDX identifier or expression.
        text (str): An SPDX identifier or expression, or ``proprietary <URL>``.
    """

    PROPRIETARY: ClassVar[str] = "proprietary"
    NOT_STATED: ClassVar[str] = "not stated"
    SPDX_PATTERN: ClassVar[str] = r"^[A-Za-z0-9][A-Za-z0-9.+-]*( (AND|OR|WITH) [A-Za-z0-9][A-Za-z0-9.+-]*)*$"

    model_config = ConfigDict(extra="forbid", frozen=True)

    text: str = Field(description="An SPDX identifier or expression, or proprietary followed by the URL of the terms.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("text", mode="before")
    def validate_text(cls, value: JsonValue) -> str:
        """Check the form of ``text`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped licence.

        Raises:
            SEPackLicenceInvalidText: If the value is neither an SPDX expression nor ``proprietary <URL>``.

        Notes:
            - **A value holding ``@`` is never quoted**, since its URL may hold a password.
        """
        shown = repr(value)
        if isinstance(value, str) and "@" in value:
            shown = "not shown, as it may hold a credential"
        refusal = SEPackLicenceInvalidText(
            f"Invalid text: {shown}.",
            "Must be an SPDX identifier or expression, or proprietary followed by the URL of the terms.",
        )
        text = value.strip() if isinstance(value, str) else ""
        word, separator, url = text.partition(" ")
        if word == cls.PROPRIETARY and separator:
            if url != url.strip():
                raise refusal
            try:
                PackLink(url=url)
            except SEPackLinkInvalidUrl as error:
                raise refusal from error
            return text
        if text.lower() == cls.PROPRIETARY or not re.match(cls.SPDX_PATTERN, text):
            raise refusal
        return text

    @property
    def terms(self) -> Optional[str]:
        """Return the URL of the terms of a proprietary licence.

        Returns:
            Optional[str]: The URL, or ``None`` for an SPDX licence.
        """
        word, _, url = self.text.partition(" ")
        return url if word == self.PROPRIETARY else None
