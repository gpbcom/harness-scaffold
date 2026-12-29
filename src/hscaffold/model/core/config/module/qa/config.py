from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.module.qa.exception import SEQaConfigInvalidBuildEnvironment


class QaConfig(HarnessSection):
    """The ``qa`` section of harness.yaml, which configures the QA module.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``qa``.
        build_environment (Optional[List[str]]): The command, as a list of arguments, that starts the test
            environment of a commit, absent unless the file writes it.
    """

    SECTION: ClassVar[str] = "qa"

    build_environment: Optional[List[str]] = Field(
        default=None,
        description="The command, as a list of arguments, that starts the test environment of a commit.",
    )

    @field_validator("build_environment", mode="before")
    def validate_build_environment(cls, value: JsonValue) -> Optional[List[str]]:
        """Check that the command is a list of at least one non-empty string.

        Args:
            value (JsonValue): The raw command.

        Returns:
            Optional[List[str]]: ``None`` for ``None``, else the stripped arguments.

        Raises:
            SEQaConfigInvalidBuildEnvironment: If the value is not a non-empty list of non-blank strings.
        """
        if value is None:
            return None
        if isinstance(value, (list, tuple)):
            arguments = [item.strip() for item in value if isinstance(item, str) and item.strip()]
            if arguments and len(arguments) == len(value):
                return arguments
        raise SEQaConfigInvalidBuildEnvironment(
            f"Invalid qa.build-environment: {value!r}.",
            "Give the command as a list of arguments, such as [make, environment].",
        )
