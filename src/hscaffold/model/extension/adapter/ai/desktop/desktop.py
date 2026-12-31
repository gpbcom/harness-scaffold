from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional, Tuple

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.adapter.ai.desktop.exception import (
    SEDesktopProfileCapabilityConflict,
    SEDesktopProfileInvalidLacks,
    SEDesktopProfileInvalidList,
    SEDesktopProfileInvalidText,
    SEDesktopProfileMissingParent,
)
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.lack.exception import SEInvalidLackException
from hscaffold.model.extension.adapter.ai.lack.lack import Lack


class DesktopProfile(BaseModel):
    """What the desktop side of an AI tool offers, and what it lacks.

    Attributes:
        CAPABILITIES (ClassVar[Tuple[AdapterCapability, ...]]): The desktop capabilities, in their order.
        plugin_manifest (Optional[str]): The path of the plugin manifest.
        plugin_marketplace (Optional[str]): The path of the marketplace file the manifest is read from.
        mcp_file (Optional[str]): The file of the MCP servers.
        mcp_key (Optional[str]): The key of the MCP servers in their file.
        notify_event (Optional[str]): The tool's event mapped to 'hscaffold hook notify'.
        scheduler (Optional[str]): The name of the tool's scheduler, which may be filled in by the person only.
        scheduler_steps (List[str]): The steps of the scheduler's form.
        conversation_commands (List[str]): The commands that name and resume a conversation.
        pull_request_hint (Optional[str]): A command template holding '{number}'.
        unknowns (List[str]): The facts the vendor's pages do not state.
        lacks (List[Lack]): The desktop capabilities the tool lacks.
    """

    CAPABILITIES: ClassVar[Tuple[AdapterCapability, ...]] = (
        AdapterCapability.PLUGIN_BUNDLE,
        AdapterCapability.MCP_CLIENT,
        AdapterCapability.NOTIFY,
        AdapterCapability.SCHEDULED_RUN,
        AdapterCapability.CONVERSATION,
    )

    model_config = ConfigDict(extra="forbid", frozen=True)

    plugin_manifest: Optional[str] = Field(default=None, description="The path of the plugin manifest.")
    plugin_marketplace: Optional[str] = Field(
        default=None, description="The path of the marketplace file the manifest is read from."
    )
    mcp_file: Optional[str] = Field(default=None, description="The file of the MCP servers.")
    mcp_key: Optional[str] = Field(default=None, description="The key of the MCP servers in their file.")
    notify_event: Optional[str] = Field(default=None, description="The tool's event mapped to 'hscaffold hook notify'.")
    scheduler: Optional[str] = Field(default=None, description="The name of the tool's scheduler.")
    scheduler_steps: List[str] = Field(default=[], description="The steps of the scheduler's form.")
    conversation_commands: List[str] = Field(
        default=[], description="The commands that name and resume a conversation."
    )
    pull_request_hint: Optional[str] = Field(default=None, description="A command template holding '{number}'.")
    unknowns: List[str] = Field(default=[], description="The facts the vendor's pages do not state.")
    lacks: List[Lack] = Field(default=[], description="The desktop capabilities the tool lacks.")

    @field_validator("plugin_manifest", mode="before")
    def validate_plugin_manifest(cls, value: JsonValue) -> Optional[str]:
        """Check that the plugin manifest is absent or a non-empty string.

        Args:
            value (JsonValue): The raw plugin manifest.

        Returns:
            Optional[str]: The stripped plugin manifest, ``None`` if absent.

        Raises:
            SEDesktopProfileInvalidText: If the value is not a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEDesktopProfileInvalidText(
                f"Invalid plugin_manifest: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("plugin_marketplace", mode="before")
    def validate_plugin_marketplace(cls, value: JsonValue) -> Optional[str]:
        """Check that the marketplace file is absent or a non-empty string.

        Args:
            value (JsonValue): The raw marketplace file.

        Returns:
            Optional[str]: The stripped marketplace file, ``None`` if absent.

        Raises:
            SEDesktopProfileInvalidText: If the value is not a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEDesktopProfileInvalidText(
                f"Invalid plugin_marketplace: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("mcp_file", mode="before")
    def validate_mcp_file(cls, value: JsonValue) -> Optional[str]:
        """Check that the MCP file is absent or a non-empty string.

        Args:
            value (JsonValue): The raw MCP file.

        Returns:
            Optional[str]: The stripped MCP file, ``None`` if absent.

        Raises:
            SEDesktopProfileInvalidText: If the value is not a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEDesktopProfileInvalidText(
                f"Invalid mcp_file: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("mcp_key", mode="before")
    def validate_mcp_key(cls, value: JsonValue) -> Optional[str]:
        """Check that the MCP key is absent or a non-empty string.

        Args:
            value (JsonValue): The raw MCP key.

        Returns:
            Optional[str]: The stripped MCP key, ``None`` if absent.

        Raises:
            SEDesktopProfileInvalidText: If the value is not a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEDesktopProfileInvalidText(
                f"Invalid mcp_key: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("notify_event", mode="before")
    def validate_notify_event(cls, value: JsonValue) -> Optional[str]:
        """Check that the notify event is absent or a non-empty string.

        Args:
            value (JsonValue): The raw notify event.

        Returns:
            Optional[str]: The stripped notify event, ``None`` if absent.

        Raises:
            SEDesktopProfileInvalidText: If the value is not a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEDesktopProfileInvalidText(
                f"Invalid notify_event: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("scheduler", mode="before")
    def validate_scheduler(cls, value: JsonValue) -> Optional[str]:
        """Check that the scheduler is absent or a non-empty string.

        Args:
            value (JsonValue): The raw scheduler.

        Returns:
            Optional[str]: The stripped scheduler, ``None`` if absent.

        Raises:
            SEDesktopProfileInvalidText: If the value is not a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEDesktopProfileInvalidText(
                f"Invalid scheduler: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("scheduler_steps", mode="before")
    def validate_scheduler_steps(cls, value: JsonValue) -> List[str]:
        """Check that the scheduler steps are a list of non-empty strings.

        Args:
            value (JsonValue): The raw scheduler steps.

        Returns:
            List[str]: The stripped scheduler steps, empty if absent.

        Raises:
            SEDesktopProfileInvalidList: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        items: List[str] = []
        if isinstance(value, list):
            items = [item.strip() for item in value if isinstance(item, str) and item.strip()]
        if not isinstance(value, list) or len(items) != len(value):
            raise SEDesktopProfileInvalidList(
                f"Invalid scheduler_steps: {value!r}.",
                "Must be a list of non-empty strings.",
            )
        return items

    @field_validator("conversation_commands", mode="before")
    def validate_conversation_commands(cls, value: JsonValue) -> List[str]:
        """Check that the conversation commands are a list of non-empty strings.

        Args:
            value (JsonValue): The raw conversation commands.

        Returns:
            List[str]: The stripped conversation commands, empty if absent.

        Raises:
            SEDesktopProfileInvalidList: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        items: List[str] = []
        if isinstance(value, list):
            items = [item.strip() for item in value if isinstance(item, str) and item.strip()]
        if not isinstance(value, list) or len(items) != len(value):
            raise SEDesktopProfileInvalidList(
                f"Invalid conversation_commands: {value!r}.",
                "Must be a list of non-empty strings.",
            )
        return items

    @field_validator("pull_request_hint", mode="before")
    def validate_pull_request_hint(cls, value: JsonValue) -> Optional[str]:
        """Check that the pull request hint is absent or a non-empty string.

        Args:
            value (JsonValue): The raw pull request hint.

        Returns:
            Optional[str]: The stripped pull request hint, ``None`` if absent.

        Raises:
            SEDesktopProfileInvalidText: If the value is not a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEDesktopProfileInvalidText(
                f"Invalid pull_request_hint: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("unknowns", mode="before")
    def validate_unknowns(cls, value: JsonValue) -> List[str]:
        """Check that the unknowns are a list of non-empty strings.

        Args:
            value (JsonValue): The raw unknowns.

        Returns:
            List[str]: The stripped unknowns, empty if absent.

        Raises:
            SEDesktopProfileInvalidList: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        items: List[str] = []
        if isinstance(value, list):
            items = [item.strip() for item in value if isinstance(item, str) and item.strip()]
        if not isinstance(value, list) or len(items) != len(value):
            raise SEDesktopProfileInvalidList(
                f"Invalid unknowns: {value!r}.",
                "Must be a list of non-empty strings.",
            )
        return items

    @field_validator("lacks", mode="before")
    def validate_lacks(cls, value: JsonValue) -> List[Lack]:
        """Check that the lacks are a list of lacks, or of mappings that make one.

        Args:
            value (JsonValue): The raw lacks.

        Returns:
            List[Lack]: The lacks, empty if absent.

        Raises:
            SEDesktopProfileInvalidLacks: If the value is not a list of lacks.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, (Lack, dict)) for item in value):
            raise SEDesktopProfileInvalidLacks(
                f"Invalid lacks: {value!r}.",
                "Must be a list of lacks.",
            )
        try:
            return [Lack.model_validate(item) for item in value]
        except (SEInvalidLackException, ValidationError) as error:
            raise SEDesktopProfileInvalidLacks(
                f"Invalid lacks: {value!r}.",
                "Must give each lack a capability, a replacement and a message.",
            ) from error

    @model_validator(mode="after")
    def validate_capabilities(self) -> DesktopProfile:  # noqa: N804
        """Check the lacks against what the profile has, and each field against the one it needs.

        Returns:
            DesktopProfile: The profile.

        Raises:
            SEDesktopProfileInvalidLacks: If a lack is not of a desktop capability.
            SEDesktopProfileCapabilityConflict: If a capability is lacked twice, or both had and lacked.
            SEDesktopProfileMissingParent: If a field is set without the one it belongs to.
        """
        lacked: List[AdapterCapability] = [lack.capability for lack in self.lacks]
        if any(capability not in self.CAPABILITIES for capability in lacked):
            raise SEDesktopProfileInvalidLacks(
                f"Invalid lacks: {', '.join(lacked)}.",
                f"Must lack only {', '.join(self.CAPABILITIES)}.",
            )
        if len(set(lacked)) != len(lacked) or set(lacked) & set(self.has()):
            raise SEDesktopProfileCapabilityConflict(
                f"Conflicting lacks: {', '.join(lacked)}.",
                "Must lack each capability once, and none that the profile has.",
            )
        orphans: List[str] = [
            child
            for child, value, parent in (
                ("plugin_marketplace", self.plugin_marketplace, self.plugin_manifest),
                ("mcp_key", self.mcp_key, self.mcp_file),
                ("scheduler_steps", self.scheduler_steps, self.scheduler),
            )
            if value and not parent
        ]
        if orphans:
            raise SEDesktopProfileMissingParent(
                f"Missing parent of {', '.join(orphans)}.",
                "Set plugin_manifest, mcp_file or scheduler beside the field that belongs to it.",
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    def has(self) -> List[AdapterCapability]:
        """List the desktop capabilities the profile gives.

        Returns:
            List[AdapterCapability]: The capabilities had, in the order of ``CAPABILITIES``.

        Notes:
            - ``scheduled-run`` is the creation of a run by file or API: a profile that lacks it may still name the
              app's scheduler and the steps of its form, which the person fills in.
        """
        given = {
            AdapterCapability.PLUGIN_BUNDLE: self.plugin_manifest,
            AdapterCapability.MCP_CLIENT: self.mcp_file,
            AdapterCapability.NOTIFY: self.notify_event,
            AdapterCapability.SCHEDULED_RUN: self.scheduler
            and all(lack.capability is not AdapterCapability.SCHEDULED_RUN for lack in self.lacks),
            AdapterCapability.CONVERSATION: self.conversation_commands,
        }
        return [capability for capability in self.CAPABILITIES if given[capability]]

    def lacking(self) -> List[AdapterCapability]:
        """List the desktop capabilities the profile lacks.

        Returns:
            List[AdapterCapability]: The capabilities of ``lacks``, in the order of ``CAPABILITIES``.
        """
        lacked = {lack.capability for lack in self.lacks}
        return [capability for capability in self.CAPABILITIES if capability in lacked]
