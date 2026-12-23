from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.core.config.interface.enums import InterfaceKind
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.module.adoption.screen.enums import ScreenOrigin
from hscaffold.model.module.adoption.screen.found.exception import (
    SEFoundScreenInvalidAccounts,
    SEFoundScreenInvalidFile,
    SEFoundScreenInvalidInterface,
    SEFoundScreenInvalidKind,
    SEFoundScreenInvalidLine,
    SEFoundScreenInvalidOrigin,
    SEFoundScreenInvalidPack,
    SEFoundScreenInvalidProposed,
    SEFoundScreenInvalidRoute,
    SEFoundScreenInvalidStates,
    SEFoundScreenNoSource,
)


class FoundScreen(BaseModel):
    """One screen found in an existing application, proposed until a person confirms it.

    Attributes:
        LINE_MIN (int): The smallest line number.
        interface (str): The name of the interface the screen belongs to.
        kind (InterfaceKind): The kind of that interface.
        route (str): The route of the screen, starting with ``/``.
        origin (ScreenOrigin): How the screen was found.
        file (Optional[str]): The relative POSIX file of the route, ``None`` for a link.
        line (Optional[int]): The line of the route in its file, ``None`` for a link.
        pack (Optional[str]): The id of the pack that found the route, ``None`` for a link.
        accounts (List[str]): The names of the test accounts that reached it, sorted and unique.
        states (List[str]): The states reached, sorted and unique.
        proposed (bool): Always ``True`` (BR-F10-05).
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    LINE_MIN: ClassVar[int] = 1

    interface: str = Field(description="The name of the interface the screen belongs to.")
    kind: InterfaceKind = Field(description="The kind of that interface.")
    route: str = Field(description="The route of the screen, starting with /.")
    origin: ScreenOrigin = Field(description="How the screen was found.")
    file: Optional[str] = Field(default=None, description="The relative POSIX file of the route.")
    line: Optional[int] = Field(default=None, description="The line of the route in its file.")
    pack: Optional[str] = Field(default=None, description="The id of the pack that found the route.")
    accounts: List[str] = Field(default=[], description="The names of the test accounts that reached it.")
    states: List[str] = Field(default=[], description="The states reached.")
    proposed: bool = Field(default=True, description="Always True, until a person confirms the screen.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("interface", mode="before")
    def validate_interface(cls, value: JsonValue) -> str:
        """Check that ``interface`` is a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEFoundScreenInvalidInterface: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEFoundScreenInvalidInterface(f"Invalid interface: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> InterfaceKind:
        """Check that ``kind`` is an InterfaceKind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            InterfaceKind: The kind.

        Raises:
            SEFoundScreenInvalidKind: If the value is not an InterfaceKind.
        """
        if isinstance(value, InterfaceKind):
            return value
        allowed = [member.value for member in InterfaceKind]
        if isinstance(value, str) and value.strip() in allowed:
            return InterfaceKind(value.strip())
        raise SEFoundScreenInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("route", mode="before")
    def validate_route(cls, value: JsonValue) -> str:
        """Check that ``route`` starts with ``/``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped route.

        Raises:
            SEFoundScreenInvalidRoute: If the value is not a string starting with ``/``.
        """
        if not isinstance(value, str) or not value.strip().startswith("/"):
            raise SEFoundScreenInvalidRoute(f"Invalid route: {value!r}.", "Must start with /.")
        return value.strip()

    @field_validator("origin", mode="before")
    def validate_origin(cls, value: JsonValue) -> ScreenOrigin:
        """Check that ``origin`` is a ScreenOrigin or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ScreenOrigin: The origin.

        Raises:
            SEFoundScreenInvalidOrigin: If the value is not a ScreenOrigin.
        """
        if isinstance(value, ScreenOrigin):
            return value
        allowed = [member.value for member in ScreenOrigin]
        if isinstance(value, str) and value.strip() in allowed:
            return ScreenOrigin(value.strip())
        raise SEFoundScreenInvalidOrigin(f"Invalid origin: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("file", mode="before")
    def validate_file(cls, value: JsonValue) -> Optional[str]:
        """Keep ``None`` and check that any other ``file`` is a relative POSIX path.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped path, or ``None``.

        Raises:
            SEFoundScreenInvalidFile: If the value is not a relative POSIX path.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not RelativePath().is_relative(value, allow_root=False):
            raise SEFoundScreenInvalidFile(
                f"Invalid file: {value!r}.", "Must be a relative path with / separators, no drive and no .. segment."
            )
        return value.strip()

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> Optional[int]:
        """Keep ``None`` and check that any other ``line`` is at least ``LINE_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[int]: The line, or ``None``.

        Raises:
            SEFoundScreenInvalidLine: If the value is not an integer of at least the minimum.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SEFoundScreenInvalidLine(
                f"Invalid line: {value!r}.", f"Must be an integer of at least {cls.LINE_MIN}."
            )
        return value

    @field_validator("pack", mode="before")
    def validate_pack(cls, value: JsonValue) -> Optional[str]:
        """Keep ``None`` and check that any other ``pack`` is a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEFoundScreenInvalidPack: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEFoundScreenInvalidPack(f"Invalid pack: {value!r}.", "Must be a non-empty string or None.")
        return value.strip()

    @field_validator("accounts", mode="before")
    def validate_accounts(cls, value: JsonValue) -> List[str]:
        """Check that ``accounts`` is a list of strings, kept sorted and unique.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The sorted names, empty for ``None``.

        Raises:
            SEFoundScreenInvalidAccounts: If the value is not a list of strings.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, str) for item in value):
            raise SEFoundScreenInvalidAccounts("Invalid accounts.", "Must be a list of strings.")
        return sorted({str(item) for item in value})

    @field_validator("states", mode="before")
    def validate_states(cls, value: JsonValue) -> List[str]:
        """Check that ``states`` is a list of strings, kept sorted and unique.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The sorted names, empty for ``None``.

        Raises:
            SEFoundScreenInvalidStates: If the value is not a list of strings.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, str) for item in value):
            raise SEFoundScreenInvalidStates("Invalid states.", "Must be a list of strings.")
        return sorted({str(item) for item in value})

    @field_validator("proposed", mode="before")
    def validate_proposed(cls, value: JsonValue) -> bool:
        """Check that ``proposed`` is ``True``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: ``True``, also for ``None``.

        Raises:
            SEFoundScreenInvalidProposed: If the value is neither ``None`` nor ``True``.
        """
        if value is not None and value is not True:
            raise SEFoundScreenInvalidProposed(f"Invalid proposed: {value!r}.", "Must be True.")
        return True

    @model_validator(mode="after")
    def validate_source(self) -> FoundScreen:  # noqa: N804
        """Check that the file, line and pack agree with the origin.

        Returns:
            FoundScreen: The screen.

        Raises:
            SEFoundScreenNoSource: If a route screen lacks one of them, or a link screen has one.
        """
        source = (self.file, self.line, self.pack)
        match self.origin:
            case ScreenOrigin.ROUTE:
                if any(part is None for part in source):
                    raise SEFoundScreenNoSource(
                        f"The route screen {self.route!r} lacks its source.", "Must have a file, a line and a pack."
                    )
            case ScreenOrigin.LINK:
                if any(part is not None for part in source):
                    raise SEFoundScreenNoSource(
                        f"The link screen {self.route!r} has a source.", "Must have no file, line or pack."
                    )
        return self

    def with_state(self, state: str, account: Optional[str]) -> FoundScreen:
        """Return a copy with one more state reached, and the account that reached it.

        Args:
            state (str): The state reached.
            account (Optional[str]): The test account, ``None`` when none was used.

        Returns:
            FoundScreen: The validated copy, this screen being left unchanged.
        """
        data = self.model_dump()
        data["states"] = [*self.states, state]
        if account is not None:
            data["accounts"] = [*self.accounts, account]
        return FoundScreen.model_validate(data)
