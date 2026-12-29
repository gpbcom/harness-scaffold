from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.qa.commit.environment.exception import (
    SEBuildEnvironmentInvalidAddress,
    SEBuildEnvironmentInvalidBuild,
    SEBuildEnvironmentInvalidContract,
)
from hscaffold.model.module.qa.model import QaModel


class BuildEnvironment(QaModel):
    """The test environment of one build, which the ``build-environment`` command prints as one JSON line.

    Attributes:
        address (str): The public address of the test environment.
        build (str): The build identifier.
        contract (Optional[str]): The URL of the test-environment contract, ``None`` for none.
    """

    address: str = Field(description="The public address of the test environment.")
    build: str = Field(description="The build identifier.")
    contract: Optional[str] = Field(default=None, description="The URL of the test-environment contract.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("address", mode="before")
    def validate_address(cls, value: JsonValue) -> str:
        """Check that ``address`` is an HTTP or HTTPS URL without user information.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped address.

        Raises:
            SEBuildEnvironmentInvalidAddress: If the value is refused.
        """
        result = cls._matching(value, cls.URL_PATTERN)
        if result is None:
            raise SEBuildEnvironmentInvalidAddress(f"Invalid address: {value!r}.", "Must be an HTTP or HTTPS URL.")
        return result

    @field_validator("build", mode="before")
    def validate_build(cls, value: JsonValue) -> str:
        """Check that ``build`` is a string without white space.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped build identifier.

        Raises:
            SEBuildEnvironmentInvalidBuild: If the value is refused.
        """
        result = cls._matching(value, cls.NAME_PATTERN)
        if result is None:
            raise SEBuildEnvironmentInvalidBuild(f"Invalid build: {value!r}.", "Must be a string without white space.")
        return result

    @field_validator("contract", mode="before")
    def validate_contract(cls, value: JsonValue) -> Optional[str]:
        """Check that ``contract`` is ``None`` or an HTTP or HTTPS URL without user information.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped URL, or ``None``.

        Raises:
            SEBuildEnvironmentInvalidContract: If the value is refused.
        """
        if value is None:
            return None
        result = cls._matching(value, cls.URL_PATTERN)
        if result is None:
            raise SEBuildEnvironmentInvalidContract(f"Invalid contract: {value!r}.", "Must be an HTTP or HTTPS URL.")
        return result
