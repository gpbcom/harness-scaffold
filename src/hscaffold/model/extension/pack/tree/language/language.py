from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.pack.tree.language.exception import (
    SETreeLanguageInvalidFunction,
    SETreeLanguageInvalidId,
    SETreeLanguageInvalidModule,
    SETreeLanguageInvalidSuffixes,
)


class TreeLanguage(BaseModel):
    """One language whose syntax tree a structure rule can query, as a language pack declares it.

    Attributes:
        model_config (ConfigDict): Forbids unknown keys and freezes the model.
        ID_PATTERN (ClassVar[str]): The kebab-case pattern of an id.
        SUFFIX_PATTERN (ClassVar[str]): The pattern of a file suffix, a dot then at least one character.
        MODULE_PATTERN (ClassVar[str]): The pattern of a dotted Python module name.
        FUNCTION_PATTERN (ClassVar[str]): The pattern of a Python identifier.
        id (str): The id of the language.
        suffixes (List[str]): The file suffixes, in lower case, each starting with a dot.
        module (str): The importable module of the grammar.
        function (str): The function of that module that returns the grammar.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    ID_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"
    SUFFIX_PATTERN: ClassVar[str] = r"\.[^\s.]+"
    MODULE_PATTERN: ClassVar[str] = r"[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)*"
    FUNCTION_PATTERN: ClassVar[str] = r"[A-Za-z_][A-Za-z0-9_]*"

    id: str = Field(description="The id of the language, in kebab case.")
    suffixes: List[str] = Field(description="The file suffixes of the language, each starting with a dot.")
    module: str = Field(description="The importable module of the grammar, a dotted Python name.")
    function: str = Field(description="The function of the module that returns the grammar.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> JsonValue:
        """Check that the id is a kebab-case string.

        Args:
            value (JsonValue): The raw id.

        Returns:
            JsonValue: The stripped id.

        Raises:
            SETreeLanguageInvalidId: If the value is not a kebab-case string.
        """
        if isinstance(value, str) and re.fullmatch(cls.ID_PATTERN, value.strip()):
            return value.strip()
        raise SETreeLanguageInvalidId(
            f"Invalid id: {value!r}.",
            "Must be lower-case letters and digits, separated by single hyphens.",
        )

    @field_validator("suffixes", mode="before")
    def validate_suffixes(cls, value: JsonValue) -> JsonValue:
        """Check that the suffixes are a non-empty sequence of distinct dotted strings.

        Args:
            value (JsonValue): The raw suffixes.

        Returns:
            JsonValue: The stripped suffixes, in lower case.

        Raises:
            SETreeLanguageInvalidSuffixes: If the value is not such a sequence.
        """
        if isinstance(value, (list, tuple)) and value and all(isinstance(item, str) for item in value):
            suffixes: List[JsonValue] = [str(item).strip().lower() for item in value]
            if all(re.fullmatch(cls.SUFFIX_PATTERN, str(suffix)) for suffix in suffixes) and len(set(suffixes)) == len(
                suffixes
            ):
                return suffixes
        raise SETreeLanguageInvalidSuffixes(
            f"Invalid suffixes: {value!r}.",
            "Must be a non-empty list of distinct suffixes, each starting with a dot.",
        )

    @field_validator("module", mode="before")
    def validate_module(cls, value: JsonValue) -> JsonValue:
        """Check that the module is a dotted Python name.

        Args:
            value (JsonValue): The raw module.

        Returns:
            JsonValue: The stripped module.

        Raises:
            SETreeLanguageInvalidModule: If the value is not a dotted Python name.
        """
        if isinstance(value, str) and re.fullmatch(cls.MODULE_PATTERN, value.strip()):
            return value.strip()
        raise SETreeLanguageInvalidModule(
            f"Invalid module: {value!r}.",
            "Must be a dotted Python name.",
        )

    @field_validator("function", mode="before")
    def validate_function(cls, value: JsonValue) -> JsonValue:
        """Check that the function is a Python identifier.

        Args:
            value (JsonValue): The raw function.

        Returns:
            JsonValue: The stripped function.

        Raises:
            SETreeLanguageInvalidFunction: If the value is not a Python identifier.
        """
        if isinstance(value, str) and re.fullmatch(cls.FUNCTION_PATTERN, value.strip()):
            return value.strip()
        raise SETreeLanguageInvalidFunction(
            f"Invalid function: {value!r}.",
            "Must be a Python identifier.",
        )
