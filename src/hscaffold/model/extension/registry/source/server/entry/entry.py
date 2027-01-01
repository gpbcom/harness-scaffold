from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Optional, Tuple
from urllib.parse import urlsplit

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.registry.source.server.entry.exception import (
    SEPackServerEntryInvalidArgs,
    SEPackServerEntryInvalidCommand,
    SEPackServerEntryInvalidEnv,
    SEPackServerEntryInvalidName,
    SEPackServerEntryInvalidTools,
    SEPackServerEntryInvalidUrl,
    SEPackServerEntryNoTarget,
)


class PackServerEntry(BaseModel):
    """One MCP server of a server pack, as tool-neutral data (REQ-T01-12).

    Attributes:
        NAME_PATTERN (ClassVar[str]): The pattern of a server name, kebab-case.
        ENV_PATTERN (ClassVar[str]): The pattern of an environment variable name.
        SCHEMES (ClassVar[Tuple[str, ...]]): The schemes of a server URL.
        name (str): The name of the server.
        command (Optional[str]): The program that starts a local server.
        args (List[str]): The arguments of ``command``.
        url (Optional[str]): The address of a remote server, without a credential.
        env (List[str]): The names of the environment variables the server reads, never their values.
        tools (List[str]): The names of the tools of the server.
    """

    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"
    ENV_PATTERN: ClassVar[str] = r"^[A-Za-z_][A-Za-z0-9_]*$"
    SCHEMES: ClassVar[Tuple[str, ...]] = ("https", "http")

    model_config = ConfigDict(extra="forbid", frozen=True)

    name: str = Field(description="The name of the server, in kebab-case.")
    command: Optional[str] = Field(default=None, description="The program that starts a local server.")
    args: List[str] = Field(default_factory=list, description="The arguments of the command.")
    url: Optional[str] = Field(default=None, description="The address of a remote server, without a credential.")
    env: List[str] = Field(default_factory=list, description="The names of the environment variables, never values.")
    tools: List[str] = Field(default_factory=list, description="The names of the tools of the server.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def remote(self) -> bool:
        """Tell whether the server is reached by its URL.

        Returns:
            bool: ``True`` when ``url`` is given.
        """
        return self.url is not None

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is kebab-case and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEPackServerEntryInvalidName: If the value is no kebab-case string.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.NAME_PATTERN, text):
            raise SEPackServerEntryInvalidName(
                f"Invalid name: {value!r}.", "Must be lower-case words of letters and digits joined by hyphens."
            )
        return text

    @field_validator("command", mode="before")
    def validate_command(cls, value: JsonValue) -> Optional[str]:
        """Check that ``command`` is empty or a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped command, or ``None``.

        Raises:
            SEPackServerEntryInvalidCommand: If the value is no string or is blank.
        """
        if value is None:
            return None
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEPackServerEntryInvalidCommand(f"Invalid command: {value!r}.", "Must be a program, or empty.")

    @field_validator("args", mode="before")
    def validate_args(cls, value: JsonValue) -> List[str]:
        """Check that ``args`` is a list of non-empty strings and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The arguments, none for ``None``.

        Raises:
            SEPackServerEntryInvalidArgs: If the value is no list of non-empty strings.
        """
        if value is None:
            return []
        if isinstance(value, list):
            texts: List[str] = [item.strip() for item in value if isinstance(item, str) and item.strip()]
            if len(texts) == len(value):
                return texts
        raise SEPackServerEntryInvalidArgs(
            f"Invalid args: {type(value).__name__}.", "Must be a list of non-empty strings."
        )

    @field_validator("url", mode="before")
    def validate_url(cls, value: JsonValue) -> Optional[str]:
        """Check that ``url`` is empty or a web address without a credential and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped URL, or ``None``.

        Raises:
            SEPackServerEntryInvalidUrl: If the scheme is not allowed, the host is missing or a credential is held.

        Notes:
            - **A value holding ``@`` is never quoted**, since it may hold a password.
        """
        if value is None:
            return None
        shown = repr(value)
        if isinstance(value, str) and "@" in value:
            shown = "not shown, as it may hold a credential"
        refusal = SEPackServerEntryInvalidUrl(
            f"Invalid url: {shown}.", "Must be an http or https URL with a host, without user name or password."
        )
        text = value.strip() if isinstance(value, str) else ""
        if re.search(r"\s", text):
            raise refusal
        try:
            parts = urlsplit(text)
            web = parts.scheme in cls.SCHEMES and bool(parts.hostname)
            credential = parts.username is not None or parts.password is not None
        except ValueError:
            raise refusal from None
        if not web or credential:
            raise refusal
        return text

    @field_validator("env", mode="before")
    def validate_env(cls, value: JsonValue) -> List[str]:
        """Check that ``env`` lists environment variable names, each once.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The names, none for ``None``.

        Raises:
            SEPackServerEntryInvalidEnv: If the value is no list of distinct names.

        Notes:
            - **The value is never quoted**, since a secret may have been written in place of its name.
        """
        if value is None:
            return []
        if isinstance(value, list):
            names: List[str] = [
                item.strip() for item in value if isinstance(item, str) and re.fullmatch(cls.ENV_PATTERN, item.strip())
            ]
            if len(names) == len(value) and len(set(names)) == len(names):
                return names
        raise SEPackServerEntryInvalidEnv(
            "Invalid env: it is not shown, as it may hold a secret.",
            "Must be a list of distinct environment variable names, never values.",
        )

    @field_validator("tools", mode="before")
    def validate_tools(cls, value: JsonValue) -> List[str]:
        """Check that ``tools`` lists non-empty names, each once, and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The names, none for ``None``.

        Raises:
            SEPackServerEntryInvalidTools: If the value is no list of distinct non-empty strings.
        """
        if value is None:
            return []
        if isinstance(value, list):
            names: List[str] = [item.strip() for item in value if isinstance(item, str) and item.strip()]
            if len(names) == len(value) and len(set(names)) == len(names):
                return names
        raise SEPackServerEntryInvalidTools(f"Invalid tools: {value!r}.", "Must be a list of distinct tool names.")

    @model_validator(mode="after")
    def validate_target(self) -> PackServerEntry:  # noqa: N804
        """Check that the server has one target, and arguments only with a command.

        Returns:
            PackServerEntry: The server.

        Raises:
            SEPackServerEntryNoTarget: If not exactly one of ``command`` and ``url`` is given.
            SEPackServerEntryInvalidArgs: If arguments are given without a command.
        """
        if (self.command is None) == (self.url is None):
            raise SEPackServerEntryNoTarget(
                f"Invalid server: {self.name!r}.", "Must give exactly one of command and url."
            )
        if self.args and self.command is None:
            raise SEPackServerEntryInvalidArgs(
                f"Invalid args of server {self.name!r}.", "Must be given only with a command."
            )
        return self
