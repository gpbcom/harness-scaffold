from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import Field, JsonValue, ValidationInfo, field_validator

# First-party imports
from hscaffold.model.module.qa.enums import Surface
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.persona.device.device import PersonaDevice
from hscaffold.model.module.qa.persona.enums import PersonaKind, PersonaPriority, PersonaSkill, PersonaStatus
from hscaffold.model.module.qa.persona.exception import (
    SEQaPersonaInvalidDevice,
    SEQaPersonaInvalidHabits,
    SEQaPersonaInvalidId,
    SEQaPersonaInvalidKind,
    SEQaPersonaInvalidLanguage,
    SEQaPersonaInvalidNeverDoes,
    SEQaPersonaInvalidPriority,
    SEQaPersonaInvalidSkill,
    SEQaPersonaInvalidSpecName,
    SEQaPersonaInvalidSpecRefs,
    SEQaPersonaInvalidStatus,
    SEQaPersonaInvalidSurfaces,
    SEQaPersonaInvalidVocabulary,
    SEQaPersonaUnknownSpecRef,
)


class QaPersona(QaModel):
    """One persona of the QA fleet, drawn from the specifications.

    Attributes:
        LANGUAGE_PATTERN (ClassVar[str]): The pattern of a language tag.
        id (str): The slug of the persona.
        spec_name (str): The name of the persona in the specifications.
        spec_refs (List[str]): The IDs of the specifications the persona comes from.
        kind (PersonaKind): How directly the persona uses the product.
        surfaces (List[Surface]): The surfaces the persona uses.
        skill (PersonaSkill): The skill of the persona.
        language (Optional[str]): The language tag of the persona.
        device (Optional[PersonaDevice]): The device of the persona.
        vocabulary (List[str]): The words the persona uses.
        never_does (List[str]): What the persona never does.
        habits (List[str]): The habits of the persona.
        priority (Optional[PersonaPriority]): The priority in the rollout.
        status (PersonaStatus): The status of the persona.
    """

    LANGUAGE_PATTERN: ClassVar[str] = r"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$"

    id: str = Field(description="The slug of the persona.")
    spec_name: str = Field(description="The name of the persona in the specifications.")
    spec_refs: List[str] = Field(description="The IDs of the specifications the persona comes from.")
    kind: PersonaKind = Field(description="How directly the persona uses the product.")
    surfaces: List[Surface] = Field(description="The surfaces the persona uses.")
    skill: PersonaSkill = Field(description="The skill of the persona.")
    language: Optional[str] = Field(default=None, description="The language tag of the persona.")
    device: Optional[PersonaDevice] = Field(default=None, description="The device of the persona.")
    vocabulary: List[str] = Field(default_factory=list, description="The words the persona uses.")
    never_does: List[str] = Field(default_factory=list, description="What the persona never does.")
    habits: List[str] = Field(default_factory=list, description="The habits of the persona.")
    priority: Optional[PersonaPriority] = Field(default=None, description="The priority in the rollout.")
    status: PersonaStatus = Field(description="The status of the persona.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that ``id`` is a lower-case kebab-case slug.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The slug.

        Raises:
            SEQaPersonaInvalidId: If the value is not a slug.
        """
        text = cls._matching(value, cls.SLUG_PATTERN)
        if text is None:
            raise SEQaPersonaInvalidId(f"Invalid id: {value!r}.", "Must be a lower-case kebab-case slug.")
        return text

    @field_validator("spec_name", mode="before")
    def validate_spec_name(cls, value: JsonValue) -> str:
        """Check that ``spec-name`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEQaPersonaInvalidSpecName: If the value is not a non-empty string.
        """
        text = cls._text(value)
        if text is None:
            raise SEQaPersonaInvalidSpecName(f"Invalid spec-name: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("spec_refs", mode="before")
    def validate_spec_refs(cls, value: JsonValue, info: ValidationInfo) -> List[str]:
        """Check that ``spec-refs`` lists specification IDs without duplicate, all known when the context lists them.

        Args:
            value (JsonValue): The raw input.
            info (ValidationInfo): The validation info, whose context may list the known IDs.

        Returns:
            List[str]: The IDs.

        Raises:
            SEQaPersonaInvalidSpecRefs: If the value is not a list of distinct specification IDs.
            SEQaPersonaUnknownSpecRef: If an ID is absent from the known IDs of the context.
        """
        spec_ids = cls._spec_ids(value)
        if spec_ids is None:
            raise SEQaPersonaInvalidSpecRefs(
                f"Invalid spec-refs: {value!r}.", "Must be a list of at least one distinct specification ID."
            )
        unknown = cls._unknown_ids(spec_ids, info)
        if unknown:
            raise SEQaPersonaUnknownSpecRef(
                f"Invalid spec-refs: {', '.join(unknown)}.", "Must be the ID of a specification that exists."
            )
        return spec_ids

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> PersonaKind:
        """Check that ``kind`` is a persona kind.

        Args:
            value (JsonValue): The raw input.

        Returns:
            PersonaKind: The kind.

        Raises:
            SEQaPersonaInvalidKind: If the value is no persona kind.
        """
        member = cls._member(value, PersonaKind)
        if member is None:
            raise SEQaPersonaInvalidKind(
                f"Invalid kind: {value!r}.", f"Must be one of {', '.join(item.value for item in PersonaKind)}."
            )
        return member

    @field_validator("surfaces", mode="before")
    def validate_surfaces(cls, value: JsonValue) -> List[Surface]:
        """Check that ``surfaces`` lists at least one distinct surface.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[Surface]: The surfaces.

        Raises:
            SEQaPersonaInvalidSurfaces: If the value is not a list of distinct surfaces.
        """
        members: Optional[List[Surface]] = None
        if isinstance(value, (list, tuple)) and value:
            found = [cls._member(item, Surface) for item in value]
            if None not in found and len(set(found)) == len(found):
                members = [item for item in found if item is not None]
        if members is None:
            raise SEQaPersonaInvalidSurfaces(
                f"Invalid surfaces: {value!r}.",
                f"Must be a list of at least one distinct surface of {', '.join(item.value for item in Surface)}.",
            )
        return members

    @field_validator("skill", mode="before")
    def validate_skill(cls, value: JsonValue) -> PersonaSkill:
        """Check that ``skill`` is a persona skill.

        Args:
            value (JsonValue): The raw input.

        Returns:
            PersonaSkill: The skill.

        Raises:
            SEQaPersonaInvalidSkill: If the value is no persona skill.
        """
        member = cls._member(value, PersonaSkill)
        if member is None:
            raise SEQaPersonaInvalidSkill(
                f"Invalid skill: {value!r}.", f"Must be one of {', '.join(item.value for item in PersonaSkill)}."
            )
        return member

    @field_validator("language", mode="before")
    def validate_language(cls, value: JsonValue) -> Optional[str]:
        """Check that ``language`` is a language tag, or ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The tag, or ``None`` for the default.

        Raises:
            SEQaPersonaInvalidLanguage: If the value is not a language tag.
        """
        if value is None:
            return None
        text = cls._matching(value, cls.LANGUAGE_PATTERN)
        if text is None:
            raise SEQaPersonaInvalidLanguage(
                f"Invalid language: {value!r}.", "Must be a language tag such as en or en-GB."
            )
        return text

    @field_validator("device", mode="before")
    def validate_device(cls, value: JsonValue) -> JsonValue:
        """Check that ``device`` is a mapping or a device, or ``None``, and leave its building to pydantic.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The value, unchanged.

        Raises:
            SEQaPersonaInvalidDevice: If the value is neither a mapping nor a device.
        """
        if value is None or isinstance(value, (dict, PersonaDevice)):
            return value
        raise SEQaPersonaInvalidDevice(
            f"Invalid device: {value!r}.", "Must be a mapping with a viewport or a terminal."
        )

    @field_validator("vocabulary", mode="before")
    def validate_vocabulary(cls, value: JsonValue) -> List[str]:
        """Check that ``vocabulary`` lists non-empty strings, or is ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped strings, empty for the default.

        Raises:
            SEQaPersonaInvalidVocabulary: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        texts = cls._texts(value, 0)
        if texts is None:
            raise SEQaPersonaInvalidVocabulary(
                f"Invalid vocabulary: {value!r}.", "Must be a list of non-empty strings."
            )
        return texts

    @field_validator("never_does", mode="before")
    def validate_never_does(cls, value: JsonValue) -> List[str]:
        """Check that ``never-does`` lists non-empty strings, or is ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped strings, empty for the default.

        Raises:
            SEQaPersonaInvalidNeverDoes: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        texts = cls._texts(value, 0)
        if texts is None:
            raise SEQaPersonaInvalidNeverDoes(f"Invalid never-does: {value!r}.", "Must be a list of non-empty strings.")
        return texts

    @field_validator("habits", mode="before")
    def validate_habits(cls, value: JsonValue) -> List[str]:
        """Check that ``habits`` lists non-empty strings, or is ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped strings, empty for the default.

        Raises:
            SEQaPersonaInvalidHabits: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        texts = cls._texts(value, 0)
        if texts is None:
            raise SEQaPersonaInvalidHabits(f"Invalid habits: {value!r}.", "Must be a list of non-empty strings.")
        return texts

    @field_validator("priority", mode="before")
    def validate_priority(cls, value: JsonValue) -> Optional[PersonaPriority]:
        """Check that ``priority`` is a persona priority, or ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[PersonaPriority]: The priority, or ``None`` for the default.

        Raises:
            SEQaPersonaInvalidPriority: If the value is no persona priority.
        """
        if value is None:
            return None
        member = cls._member(value, PersonaPriority)
        if member is None:
            raise SEQaPersonaInvalidPriority(
                f"Invalid priority: {value!r}.", f"Must be one of {', '.join(item.value for item in PersonaPriority)}."
            )
        return member

    @field_validator("status", mode="before")
    def validate_status(cls, value: JsonValue) -> PersonaStatus:
        """Check that ``status`` is a persona status.

        Args:
            value (JsonValue): The raw input.

        Returns:
            PersonaStatus: The status.

        Raises:
            SEQaPersonaInvalidStatus: If the value is no persona status.
        """
        member = cls._member(value, PersonaStatus)
        if member is None:
            raise SEQaPersonaInvalidStatus(
                f"Invalid status: {value!r}.", f"Must be one of {', '.join(item.value for item in PersonaStatus)}."
            )
        return member
