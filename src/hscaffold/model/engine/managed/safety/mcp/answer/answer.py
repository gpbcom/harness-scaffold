from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.managed.safety.mcp.answer.exception import (
    SEMcpAnswerRecordInvalidAnswer,
    SEMcpAnswerRecordInvalidDigest,
    SEMcpAnswerRecordInvalidKind,
    SEMcpAnswerRecordInvalidPath,
    SEMcpAnswerRecordInvalidServer,
    SEMcpAnswerRecordInvalidSubject,
)
from hscaffold.model.engine.managed.safety.mcp.enums import McpAnswer, McpFindingKind


class McpAnswerRecord(BaseModel):
    """The answer the person gave to one MCP finding.

    Attributes:
        DIGEST_PATTERN (ClassVar[str]): The shape of a digest.
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        server (str): The name of the server.
        path (str): The relative path of the file holding the entry, with ``/``.
        digest (str): The digest of the entry the person answered for.
        kind (McpFindingKind): What the answered finding warns about.
        subject (str): What in the entry the answered finding is about.
        answer (McpAnswer): The answer of the person.
    """

    DIGEST_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"

    model_config = ConfigDict(extra="forbid", frozen=True)

    server: str = Field(description="The name of the server.")
    path: str = Field(description="The relative path of the file holding the entry, with /.")
    digest: str = Field(description="The digest of the entry the person answered for.")
    kind: McpFindingKind = Field(description="What the answered finding warns about.")
    subject: str = Field(description="What in the entry the answered finding is about.")
    answer: McpAnswer = Field(description="The answer of the person.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("server", mode="before")
    def validate_server(cls, value: JsonValue) -> str:
        """Check that ``server`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEMcpAnswerRecordInvalidServer: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEMcpAnswerRecordInvalidServer(
                f"Invalid server: {value!r}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a safe relative path, strip it and write it with ``/``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The path, with ``/``.

        Raises:
            SEMcpAnswerRecordInvalidPath: If the value is no string, is empty, is absolute, holds a colon, or holds an
                empty, ``.`` or ``..`` segment.
        """
        path = value.strip().replace("\\", "/") if isinstance(value, str) else ""
        if ":" in path or any(segment in ("", ".", "..") for segment in path.split("/")):
            raise SEMcpAnswerRecordInvalidPath(
                f"Invalid path: {value!r}.",  # noqa: E501
                "Must be a relative path with / and no empty, . or .. segment.",
            )
        return path

    @field_validator("digest", mode="before")
    def validate_digest(cls, value: JsonValue) -> str:
        """Check that ``digest`` is a SHA-256 digest and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped digest.

        Raises:
            SEMcpAnswerRecordInvalidDigest: If the value is no string matching ``DIGEST_PATTERN``.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.DIGEST_PATTERN, value.strip()):
            raise SEMcpAnswerRecordInvalidDigest(
                f"Invalid digest: {value!r}.",  # noqa: E501
                "Must be sha256: followed by 64 lowercase hexadecimal digits.",
            )
        return value.strip()

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> McpFindingKind:
        """Check that ``kind`` is one of ``McpFindingKind`` or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            McpFindingKind: The kind.

        Raises:
            SEMcpAnswerRecordInvalidKind: If the value is no ``McpFindingKind``.
        """
        allowed = [member.value for member in McpFindingKind]
        if not isinstance(value, str) or value not in allowed:
            raise SEMcpAnswerRecordInvalidKind(
                f"Invalid kind: {value!r}.",  # noqa: E501
                f"Must be one of {', '.join(allowed)}.",
            )
        return McpFindingKind(value)

    @field_validator("subject", mode="before")
    def validate_subject(cls, value: JsonValue) -> str:
        """Check that ``subject`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped subject.

        Raises:
            SEMcpAnswerRecordInvalidSubject: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEMcpAnswerRecordInvalidSubject(
                f"Invalid subject: {value!r}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("answer", mode="before")
    def validate_answer(cls, value: JsonValue) -> McpAnswer:
        """Check that ``answer`` is one of ``McpAnswer`` or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            McpAnswer: The answer.

        Raises:
            SEMcpAnswerRecordInvalidAnswer: If the value is no ``McpAnswer``.
        """
        allowed = [member.value for member in McpAnswer]
        if not isinstance(value, str) or value not in allowed:
            raise SEMcpAnswerRecordInvalidAnswer(
                f"Invalid answer: {value!r}.",  # noqa: E501
                f"Must be one of {', '.join(allowed)}.",
            )
        return McpAnswer(value)
