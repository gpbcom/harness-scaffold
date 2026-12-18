from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.model.module.spec.clarification.finding.exception import (
    SEClarificationFindingInvalidCheck,
    SEClarificationFindingInvalidFinding,
    SEClarificationFindingInvalidLine,
    SEClarificationFindingInvalidOptions,
    SEClarificationFindingInvalidPage,
    SEClarificationFindingInvalidRecommended,
)
from hscaffold.model.module.spec.clarification.option.exception import SEInvalidClarificationOptionException
from hscaffold.model.module.spec.clarification.option.option import ClarificationOption


class ClarificationFinding(BaseModel):
    """One semantic problem found in the specifications, with the options that settle it.

    Attributes:
        LINE_MIN (ClassVar[int]): The smallest line number.
        OPTIONS_MIN (ClassVar[int]): The fewest options a finding proposes.
        RECOMMENDED (ClassVar[int]): The number of the recommended option, always the first.
        PATH_SEPARATOR (ClassVar[str]): The separator of the segments of a path.
        DRIVE_PATTERN (ClassVar[str]): The pattern of a path that starts with a drive letter and a colon.
        check (ClarificationCheck): The check that found it.
        page (str): The path of the page, relative to the specifications folder, with ``/``.
        line (int): The line of the page the finding is about, from ``LINE_MIN``.
        finding (str): What is wrong, on one line.
        options (List[ClarificationOption]): The answers proposed, at least ``OPTIONS_MIN``.
        recommended (int): The number of the recommended option, always ``RECOMMENDED``.
    """

    LINE_MIN: ClassVar[int] = 1
    OPTIONS_MIN: ClassVar[int] = 2
    RECOMMENDED: ClassVar[int] = 1
    PATH_SEPARATOR: ClassVar[str] = "/"
    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
        validate_default=True,
    )

    check: ClarificationCheck = Field(description="The check that found it.")
    page: str = Field(description="The path of the page, relative to the specifications folder.")
    line: int = Field(description="The line of the page the finding is about.")
    finding: str = Field(description="What is wrong, on one line.")
    options: List[ClarificationOption] = Field(description="The answers proposed, the recommended one first.")
    recommended: int = Field(default=1, description="The number of the recommended option, always the first.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("check", mode="before")
    def validate_check(cls, value: JsonValue) -> ClarificationCheck:
        """Check that ``check`` is a check or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ClarificationCheck: The check.

        Raises:
            SEClarificationFindingInvalidCheck: If the value is no check.
        """
        if isinstance(value, ClarificationCheck):
            return value
        allowed = [check.value for check in ClarificationCheck]
        text: Optional[str] = value.strip() if isinstance(value, str) else None
        if text is not None and text in allowed:
            return ClarificationCheck(text)
        raise SEClarificationFindingInvalidCheck(f"Invalid check: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("page", mode="before")
    def validate_page(cls, value: JsonValue) -> str:
        """Check that ``page`` is a relative path inside the specifications folder and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEClarificationFindingInvalidPage: If the value is not a relative path.
        """
        text = value.strip() if isinstance(value, str) else ""
        if (
            not text
            or "\\" in text
            or text.startswith(cls.PATH_SEPARATOR)
            or re.match(cls.DRIVE_PATTERN, text)
            or any(segment in ("", ".", "..") for segment in text.split(cls.PATH_SEPARATOR))
        ):
            raise SEClarificationFindingInvalidPage(
                f"Invalid page: {value!r}.",
                "Must be a relative path with forward slashes that stays inside the specifications folder.",
            )
        return text

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> int:
        """Check that ``line`` is an integer from ``LINE_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The line number.

        Raises:
            SEClarificationFindingInvalidLine: If the value is no integer, is a bool or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SEClarificationFindingInvalidLine(
                f"Invalid line: {value!r}.", f"Must be an integer of at least {cls.LINE_MIN}."
            )
        return value

    @field_validator("finding", mode="before")
    def validate_finding(cls, value: JsonValue) -> str:
        """Check that ``finding`` is a non-empty one-line string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped finding.

        Raises:
            SEClarificationFindingInvalidFinding: If the value is no string, is empty or holds a line break.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or "\r" in text or "\n" in text:
            raise SEClarificationFindingInvalidFinding(
                f"Invalid finding: {value!r}.", "Must be a non-empty single line."
            )
        return text

    @field_validator("options", mode="before")
    def validate_options(cls, value: JsonValue) -> List[ClarificationOption]:
        """Check that ``options`` holds at least ``OPTIONS_MIN`` options, each an instance or a mapping of one.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[ClarificationOption]: The options.

        Raises:
            SEClarificationFindingInvalidOptions: If the value is no list, is too short or holds a bad option.
        """
        if not isinstance(value, (list, tuple)) or len(value) < cls.OPTIONS_MIN:
            raise SEClarificationFindingInvalidOptions(
                f"Invalid options: {value!r}.", f"Must be a list of at least {cls.OPTIONS_MIN} options."
            )
        options: List[ClarificationOption] = []
        for item in value:
            if isinstance(item, ClarificationOption):
                options.append(item)
                continue
            if not isinstance(item, dict):
                raise SEClarificationFindingInvalidOptions(
                    f"Invalid options: {item!r}.", "Must be a clarification option or a mapping of one."
                )
            try:
                options.append(ClarificationOption.model_validate(item))
            except (SEInvalidClarificationOptionException, ValidationError) as error:
                raise SEClarificationFindingInvalidOptions(
                    f"Invalid options: {item!r}.", "Must be a valid clarification option."
                ) from error
        return options

    @field_validator("recommended", mode="before")
    def validate_recommended(cls, value: JsonValue) -> int:
        """Check that ``recommended`` is ``RECOMMENDED``, ``None`` becoming it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number of the recommended option.

        Raises:
            SEClarificationFindingInvalidRecommended: If the value is not ``RECOMMENDED``.
        """
        if value is None:
            return cls.RECOMMENDED
        if isinstance(value, bool) or not isinstance(value, int) or value != cls.RECOMMENDED:
            raise SEClarificationFindingInvalidRecommended(
                f"Invalid recommended: {value!r}.", f"Must be {cls.RECOMMENDED}, the first option."
            )
        return value
