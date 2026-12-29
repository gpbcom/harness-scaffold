from __future__ import annotations

# Standard library imports
from re import fullmatch
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.brief.untrusted.exception import SEUntrustedBriefsInvalidTemplates


class UntrustedBriefs(BaseModel):
    """The catalogue of the brief templates that take outside text, the section ``untrusted-briefs`` of ``app.yaml``.

    Attributes:
        NAME_PATTERN (ClassVar[str]): The shape of a placeholder name, in kebab-case.
        templates (Dict[str, List[str]]): The untrusted placeholders of each brief template, by its path below
            ``conf/templates``.
    """

    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(?:-[a-z0-9]+)*$"

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    templates: Dict[str, List[str]] = Field(
        default_factory=dict,
        description="The untrusted placeholders of each brief template, by its path below conf/templates.",
    )

    ############################
    # Internal Helpers Methods #
    ############################

    def _path(self, value: JsonValue) -> Optional[str]:
        """Strip a template path and check that it stays below ``conf/templates``.

        Args:
            value (JsonValue): The raw key.

        Returns:
            Optional[str]: The stripped path, or ``None`` when it is no relative POSIX path of a ``.md`` file.
        """
        if not isinstance(value, str):
            return None
        path = value.strip()
        if not path.endswith(".md") or "\\" in path:
            return None
        if any(segment in ("", ".", "..") for segment in path.split("/")):
            return None
        return path

    def _names(self, value: JsonValue) -> Optional[List[str]]:
        """Strip the placeholder names of one template and check them.

        Args:
            value (JsonValue): The raw list.

        Returns:
            Optional[List[str]]: The stripped names, or ``None`` when the value is no non-empty list of distinct
                names that match ``NAME_PATTERN``.
        """
        if not isinstance(value, list) or not value:
            return None
        names: List[str] = []
        for item in value:
            if not isinstance(item, str):
                return None
            name = item.strip()
            if not fullmatch(self.NAME_PATTERN, name) or name in names:
                return None
            names.append(name)
        return names

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("templates", mode="before")
    def validate_templates(cls, value: JsonValue) -> Dict[str, List[str]]:
        """Check that ``templates`` maps template paths to placeholder names, and strip both.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Dict[str, List[str]]: The mapping with stripped paths and names, empty for ``None``.

        Raises:
            SEUntrustedBriefsInvalidTemplates: If the value is no mapping, a path or a list of names is invalid, or
                two keys are the same path once stripped.
        """
        if value is None:
            return {}
        if not isinstance(value, dict):
            raise SEUntrustedBriefsInvalidTemplates(f"Invalid templates: {value!r}.", "Must be a mapping.")
        templates: Dict[str, List[str]] = {}
        for key, items in value.items():
            path = cls._path(cls, key)  # type: ignore[call-arg,arg-type]
            if path is None or path in templates:
                raise SEUntrustedBriefsInvalidTemplates(
                    f"Invalid templates: {key!r}.",
                    "Must be a distinct relative path of a .md file below conf/templates.",
                )
            names = cls._names(cls, items)  # type: ignore[call-arg,arg-type]
            if names is None:
                raise SEUntrustedBriefsInvalidTemplates(
                    f"Invalid templates: {items!r}.",
                    f"Must be a non-empty list of distinct kebab-case names for {path}.",
                )
            templates[path] = names
        return templates
