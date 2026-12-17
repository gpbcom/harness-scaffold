from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.lock.exception import SEPackLockDuplicatePin, SEPackLockInvalidPacks
from hscaffold.model.extension.registry.source.pin.pin import PackPin


class PackLock(BaseModel):
    """The content of the lock file ``hscaffold.lock``.

    Attributes:
        packs (List[PackPin]): The pinned packs, sorted by kind then name, one per kind and name.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    packs: List[PackPin] = Field(
        default_factory=list, description="The pinned packs, sorted by kind then name, one per kind and name."
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("packs", mode="before")
    def validate_packs(cls, value: JsonValue) -> List[PackPin]:
        """Check that ``packs`` is a list of pins with no duplicate, and sort it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[PackPin]: The pins, sorted by kind value then name.

        Raises:
            SEPackLockInvalidPacks: If the value is no list.
            SEPackLockDuplicatePin: If two pins share a kind and a name.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)):
            raise SEPackLockInvalidPacks(f"Invalid packs: {value!r}.", "Must be a list of pinned packs.")
        pins = [item if isinstance(item, PackPin) else PackPin.model_validate(item) for item in value]
        seen = set()
        for pin in pins:
            key = (pin.kind.value, pin.name)
            if key in seen:
                raise SEPackLockDuplicatePin(
                    f"Invalid packs: {pin.kind.value} {pin.name} is pinned twice.",
                    "Must hold one pin per kind and name.",
                )
            seen.add(key)
        return sorted(pins, key=lambda pin: (pin.kind.value, pin.name))

    def find(self, kind: PackKind, name: str) -> Optional[PackPin]:
        """Find the pin of a kind and name.

        Args:
            kind (PackKind): The kind of the pack.
            name (str): The name of the pack.

        Returns:
            Optional[PackPin]: The pin, or ``None`` when it is absent.
        """
        for pin in self.packs:
            if pin.kind == kind and pin.name == name:
                return pin
        return None

    def with_pin(self, pin: PackPin) -> PackLock:
        """Return a lock where a pin replaces the one of its kind and name, or is added.

        Args:
            pin (PackPin): The pin to set.

        Returns:
            PackLock: The new lock, sorted.
        """
        kept = [item for item in self.packs if not (item.kind == pin.kind and item.name == pin.name)]
        return PackLock(packs=[*kept, pin])

    def without(self, kind: PackKind, name: str) -> PackLock:
        """Return a lock without the pin of a kind and name.

        Args:
            kind (PackKind): The kind of the pack.
            name (str): The name of the pack.

        Returns:
            PackLock: The new lock, equal to this one when the pin is absent.
        """
        return PackLock(packs=[item for item in self.packs if not (item.kind == kind and item.name == name)])
