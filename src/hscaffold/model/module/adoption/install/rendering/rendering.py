from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.module.adoption.install.rendering.exception import SERenderedRuleFilesInvalidTexts


class RenderedRuleFiles(BaseModel):
    """The rule files of an adoption, rendered and not yet written.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the default.
        texts (Dict[str, str]): The text of each file by its project-relative POSIX path, empty when no rule is kept.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    texts: Dict[str, str] = Field(default_factory=dict, description="The text of each file by its relative path.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("texts", mode="before")
    def validate_texts(cls, value: JsonValue) -> Dict[str, str]:
        """Check that ``texts`` maps project-relative POSIX paths to texts, and strip the paths.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Dict[str, str]: The texts as given, by stripped path, empty if None.

        Raises:
            SERenderedRuleFilesInvalidTexts: If the value is no such mapping or holds a blank text.

        Notes:
            - A text is never stripped, since it is the whole content of a file.
        """
        if value is None:
            return {}
        if not isinstance(value, dict):
            raise SERenderedRuleFilesInvalidTexts(
                f"Invalid texts: a {type(value).__name__}.", "Must map relative paths to texts."
            )
        texts: Dict[str, str] = {}
        for path, text in value.items():
            if not isinstance(path, str) or not RelativePath().is_relative(path, allow_root=False):
                raise SERenderedRuleFilesInvalidTexts(
                    f"Invalid texts: the path {path!r}.", "Must be a relative path with / separators and no .. part."
                )
            if not isinstance(text, str) or not text.strip():
                raise SERenderedRuleFilesInvalidTexts(
                    f"Invalid texts: the text of {path!r}.", "Must be a text that is not blank."
                )
            texts[path.strip()] = text
        return texts
