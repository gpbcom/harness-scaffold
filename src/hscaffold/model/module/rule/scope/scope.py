from __future__ import annotations

# Standard library imports
import re
from fnmatch import fnmatchcase
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.rule.scope.exception import SERuleScopeInvalidLanguages, SERuleScopeInvalidPaths


class RuleScope(BaseModel):
    """The paths and languages a rule applies to.

    Attributes:
        LANGUAGE_PATTERN (ClassVar[str]): The pattern a language name matches.
        DRIVE_PATTERN (ClassVar[str]): The pattern of a path that starts with a drive letter.
        paths (List[str]): The globs of the files the rule applies to, ``**`` by default.
        languages (List[str]): The languages the rule applies to, empty for every language.
    """

    LANGUAGE_PATTERN: ClassVar[str] = r"^[a-z][a-z0-9-]*$"
    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    paths: List[str] = Field(default_factory=lambda: ["**"], description="The globs of the files the rule covers.")
    languages: List[str] = Field(
        default_factory=list, description="The languages the rule covers, empty for every language."
    )

    ############################
    # Internal Helpers Methods #
    ############################

    def _match(self, patterns: List[str], parts: List[str]) -> bool:
        """Match path segments against glob segments, ``**`` standing for any number of segments.

        Args:
            patterns (List[str]): The glob's segments.
            parts (List[str]): The path's segments.

        Returns:
            bool: ``True`` when the whole path matches.
        """
        if not patterns:
            return not parts
        if patterns[0] == "**":
            if len(patterns) == 1:
                return bool(parts)
            return any(self._match(patterns[1:], parts[index:]) for index in range(len(parts) + 1))
        if not parts or not fnmatchcase(parts[0], patterns[0]):
            return False
        return self._match(patterns[1:], parts[1:])

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("paths", mode="before")
    def validate_paths(cls, value: JsonValue) -> List[str]:
        """Check that ``paths`` is a non-empty list of relative globs, ``None`` giving ``["**"]``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped globs.

        Raises:
            SERuleScopeInvalidPaths: If the value is no list, is empty or holds an invalid glob.
        """
        if value is None:
            return ["**"]
        if not isinstance(value, list) or not value:
            raise SERuleScopeInvalidPaths(f"Invalid paths: {value!r}.", "Must be a non-empty list of globs.")
        paths: List[str] = []
        for item in value:
            text = item.strip() if isinstance(item, str) else ""
            invalid = (
                not text
                or text.startswith("/")
                or re.match(cls.DRIVE_PATTERN, text) is not None
                or "\\" in text
                or ".." in text.split("/")
            )
            if invalid:
                raise SERuleScopeInvalidPaths(
                    f"Invalid paths: {value!r}.",
                    "Each must be a relative glob without a drive letter, a backslash or a parent segment.",
                )
            paths.append(text)
        return paths

    @field_validator("languages", mode="before")
    def validate_languages(cls, value: JsonValue) -> List[str]:
        """Check that ``languages`` is a list of language names, ``None`` giving an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped language names.

        Raises:
            SERuleScopeInvalidLanguages: If the value is no list or holds an invalid name.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SERuleScopeInvalidLanguages(f"Invalid languages: {value!r}.", "Must be a list of names.")
        languages: List[str] = []
        for item in value:
            text = item.strip() if isinstance(item, str) else ""
            if re.match(cls.LANGUAGE_PATTERN, text) is None:
                raise SERuleScopeInvalidLanguages(
                    f"Invalid languages: {value!r}.", f"Each must match {cls.LANGUAGE_PATTERN}."
                )
            languages.append(text)
        return languages

    def covers(self, path: str) -> bool:
        """Tell whether one glob of ``paths`` matches a project-relative path.

        Args:
            path (str): The path from the project root, backslashes read as slashes.

        Returns:
            bool: ``True`` when a glob matches the whole path, case-sensitively.

        Notes:
            - ``languages`` is not read.
        """
        parts = path.replace("\\", "/").split("/")
        return any(self._match(glob.split("/"), parts) for glob in self.paths)
