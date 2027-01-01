from __future__ import annotations

# Standard library imports
from typing import Dict, List, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_serializer, field_validator

# First-party imports
from hscaffold.model.core.entry.text.exception import SEInvalidTextEntryException
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.module.adoption.install.rendering.exception import SERenderedRuleFilesInvalidTexts


class RenderedRuleFiles(BaseModel):
    """The rule files of an adoption, rendered and not yet written.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the default.
        texts (List[TextEntry]): Each file's project-relative POSIX path, as ``key``, and its text, empty when no
            rule is kept.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    texts: List[TextEntry] = Field(default_factory=list, description="The text of each file by its relative path.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("texts", mode="before")
    def validate_texts(cls, value: Union[JsonValue, List[TextEntry]]) -> List[TextEntry]:
        """Read ``texts`` from a mapping of project-relative POSIX path to text or from a list, and strip the paths.

        Args:
            value (Union[JsonValue, List[TextEntry]]): The raw input.

        Returns:
            List[TextEntry]: The texts as given, with their stripped paths, in their order, empty if None.

        Raises:
            SERenderedRuleFilesInvalidTexts: If the value is no such mapping or list, holds a blank text or names a
                path twice.

        Notes:
            - A text is never stripped, since it is the whole content of a file.
        """
        if value is None:
            return []
        refusal = SERenderedRuleFilesInvalidTexts(
            f"Invalid texts: a {type(value).__name__}.", "Must map relative paths to texts."
        )
        items: List[Union[JsonValue, TextEntry]] = []
        if isinstance(value, dict):
            items.extend({"key": key, "value": item} for key, item in value.items())
        elif isinstance(value, list):
            items.extend(value)
        else:
            raise refusal
        try:
            read = [TextEntry.model_validate(item) for item in items]
        except (SEInvalidTextEntryException, ValidationError) as error:
            raise refusal from error
        texts: Dict[str, TextEntry] = {}
        for entry in read:
            if not RelativePath().is_relative(entry.key, allow_root=False):
                raise SERenderedRuleFilesInvalidTexts(
                    f"Invalid texts: the path {entry.key!r}.",
                    "Must be a relative path with / separators and no .. part.",
                )
            if not entry.value.strip():
                raise SERenderedRuleFilesInvalidTexts(
                    f"Invalid texts: the text of {entry.key!r}.", "Must be a text that is not blank."
                )
            path = entry.key.strip()
            if path in texts:
                raise SERenderedRuleFilesInvalidTexts(f"Invalid texts: the path {path!r}.", "Must be given once.")
            texts[path] = TextEntry(key=path, value=entry.value)
        return list(texts.values())

    @field_serializer("texts")
    def serialize_texts(self, texts: List[TextEntry]) -> Dict[str, str]:
        """Write ``texts`` back as the mapping of path to text.

        Args:
            texts (List[TextEntry]): The rendered files.

        Returns:
            Dict[str, str]: The mapping, in the list's order.
        """
        return {entry.key: entry.value for entry in texts}
