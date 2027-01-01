from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.registry.source.hook.entry.entry import PackHookEntry
from hscaffold.model.extension.registry.source.hook.exception import (
    SEPackHooksDuplicateName,
    SEPackHooksInvalidHooks,
)


class PackHooks(BaseModel):
    """The file ``hooks.yaml`` of a hook pack (REQ-T01-12).

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the file of the pack that holds the hooks.
        hooks (List[PackHookEntry]): The hooks of the pack, at least one, their names unique.
    """

    FILE_NAME: ClassVar[str] = "hooks.yaml"

    model_config = ConfigDict(extra="forbid", frozen=True)

    hooks: List[PackHookEntry] = Field(description="The hooks of the pack, at least one.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("hooks", mode="before")
    def validate_hooks(cls, value: Union[JsonValue, List[PackHookEntry]]) -> List[Union[JsonValue, PackHookEntry]]:
        """Check that ``hooks`` is a list of at least one hook.

        Args:
            value (Union[JsonValue, List[PackHookEntry]]): The raw input.

        Returns:
            List[Union[JsonValue, PackHookEntry]]: The items, each validated next as a ``PackHookEntry``.

        Raises:
            SEPackHooksInvalidHooks: If the value is no list of hooks or is empty.
        """
        if isinstance(value, list) and value and all(isinstance(item, (dict, PackHookEntry)) for item in value):
            return list(value)
        raise SEPackHooksInvalidHooks(f"Invalid hooks: {type(value).__name__}.", "Must be a list of at least one hook.")

    @model_validator(mode="after")
    def validate_names(self) -> PackHooks:  # noqa: N804
        """Check that no two hooks share one name.

        Returns:
            PackHooks: The model.

        Raises:
            SEPackHooksDuplicateName: If a name is given twice.
        """
        names: List[str] = [item.name for item in self.hooks]
        repeated: List[str] = sorted({name for name in names if names.count(name) > 1})
        if repeated:
            raise SEPackHooksDuplicateName(
                f"Invalid hooks: the name {', '.join(repeated)} is given twice.", "Must be unique names."
            )
        return self

    def find(self, name: str) -> Optional[PackHookEntry]:
        """Find one hook by its name.

        Args:
            name (str): The name of the hook.

        Returns:
            Optional[PackHookEntry]: The hook, or ``None``.
        """
        return next((item for item in self.hooks if item.name == name), None)
