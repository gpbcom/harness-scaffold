from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.model import PmModel
from hscaffold.model.extension.adapter.pm.notion.paragraph.exception import (
    SENotionParagraphInvalidChunks,
)


class NotionParagraph(PmModel):
    """One paragraph of a page body, cut in chunks Notion accepts.

    Attributes:
        chunks (List[str]): The text of the paragraph, cut in chunks, in order.
    """

    chunks: List[str] = Field(description="The text of the paragraph, cut in chunks, in order.")

    @field_validator("chunks", mode="before")
    def validate_chunks(cls, value: JsonValue) -> List[str]:
        """Check that the chunks are a non-empty list of non-empty strings.

        Args:
            value (JsonValue): The raw chunks.

        Returns:
            List[str]: The chunks, their spaces kept.

        Raises:
            SENotionParagraphInvalidChunks: If the value is no list, is empty, or an item is no string or is empty.
        """
        if not isinstance(value, list) or not value or not all(isinstance(item, str) and item for item in value):
            raise SENotionParagraphInvalidChunks(
                f"Invalid chunks: {value!r}.",
                "Must be a non-empty list of non-empty strings.",
            )
        return [str(item) for item in value]
