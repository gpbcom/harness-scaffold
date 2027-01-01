from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Type, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationInfo, field_serializer, field_validator

# First-party imports
from hscaffold.model.module.board.watch.catalog.enums import WatchReason
from hscaffold.model.module.board.watch.catalog.exception import (
    SEBoardWatchCatalogInvalidOwnMarker,
    SEBoardWatchCatalogInvalidProtectedNames,
    SEBoardWatchCatalogInvalidProtectedPaths,
    SEBoardWatchCatalogInvalidReasons,
    SEBoardWatchCatalogInvalidReservedWords,
    SEBoardWatchCatalogMissingReason,
    SEInvalidBoardWatchCatalogException,
)
from hscaffold.model.module.board.watch.catalog.reason.reason import WatchReasonTexts


class BoardWatchCatalog(BaseModel):
    """The data of the board watch: its marker, what it protects and its sentences (UC-F6-08, BR-F6-08).

    Attributes:
        LIST_EXCEPTIONS (ClassVar[Dict[str, Type[SEInvalidBoardWatchCatalogException]]]): The exception of each list.
        model_config (ConfigDict): Forbids extra keys, freezes the model and reads aliases and field names.
        own_marker (str): The mark of the comments the engine wrote.
        protected_paths (List[str]): The ``fnmatch`` patterns, on POSIX paths, of the protected files.
        protected_names (List[str]): The names of the protected files.
        reserved_words (List[str]): The words of the reserved actions, in lower case.
        reasons (WatchReasonTexts): The sentence of each reason.
    """

    LIST_EXCEPTIONS: ClassVar[Dict[str, Type[SEInvalidBoardWatchCatalogException]]] = {
        "protected_paths": SEBoardWatchCatalogInvalidProtectedPaths,
        "protected_names": SEBoardWatchCatalogInvalidProtectedNames,
        "reserved_words": SEBoardWatchCatalogInvalidReservedWords,
    }

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)

    own_marker: str = Field(alias="own-marker", description="The mark of the comments the engine wrote.")
    protected_paths: List[str] = Field(alias="protected-paths", description="The patterns of the protected files.")
    protected_names: List[str] = Field(alias="protected-names", description="The names of the protected files.")
    reserved_words: List[str] = Field(alias="reserved-words", description="The words of the reserved actions.")
    reasons: WatchReasonTexts = Field(description="The sentence of each reason.")

    @field_validator("own_marker", mode="before")
    def validate_own_marker(cls, value: JsonValue) -> str:
        """Check that ``own_marker`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEBoardWatchCatalogInvalidOwnMarker: If the value is refused.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEBoardWatchCatalogInvalidOwnMarker(f"Invalid own_marker: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("protected_paths", "protected_names", "reserved_words", mode="before")
    def validate_texts(cls, value: JsonValue, info: ValidationInfo) -> List[str]:
        """Check that a list holds non-empty strings only, at least one, and strip each.

        Args:
            value (JsonValue): The raw input.
            info (ValidationInfo): Names the field being checked.

        Returns:
            List[str]: The stripped texts, in lower case for ``reserved_words``.

        Raises:
            SEInvalidBoardWatchCatalogException: If the value is refused, as the subclass of its field.
        """
        field = str(info.field_name)
        items = value if isinstance(value, (list, tuple)) else []
        texts = [item.strip() for item in items if isinstance(item, str) and item.strip()]
        if not items or len(texts) != len(items):
            raise cls.LIST_EXCEPTIONS[field](
                f"Invalid {field}: {value!r}.", "Must be a non-empty list of non-empty strings."
            )
        if field == "reserved_words":
            return [text.lower() for text in texts]
        return texts

    @field_validator("reasons", mode="before")
    def validate_reasons(cls, value: Union[JsonValue, WatchReasonTexts]) -> WatchReasonTexts:
        """Check that ``reasons`` gives a non-empty sentence to every ``WatchReason``, and to nothing else.

        Args:
            value (Union[JsonValue, WatchReasonTexts]): The raw input, a mapping or the model.

        Returns:
            WatchReasonTexts: The stripped sentences.

        Raises:
            SEBoardWatchCatalogInvalidReasons: If the value, a key or a sentence is refused.
            SEBoardWatchCatalogMissingReason: If a reason has no sentence.
        """
        must = "Must be a mapping of each reason to a non-empty sentence."
        if isinstance(value, WatchReasonTexts):
            return value
        if not isinstance(value, dict):
            raise SEBoardWatchCatalogInvalidReasons(f"Invalid reasons: {value!r}.", must)
        allowed = [member.value for member in WatchReason]
        sentences: Dict[str, str] = {}
        for key, sentence in value.items():
            if key not in allowed or not isinstance(sentence, str) or not sentence.strip():
                raise SEBoardWatchCatalogInvalidReasons(f"Invalid reasons: {key!r} is {sentence!r}.", must)
            sentences[key] = sentence.strip()
        missing = [member.value for member in WatchReason if member.value not in sentences]
        if missing:
            raise SEBoardWatchCatalogMissingReason(f"Invalid reasons: {', '.join(missing)} missing.", must)
        return WatchReasonTexts.model_validate(sentences)

    @field_serializer("reasons")
    def serialize_reasons(self, reasons: WatchReasonTexts) -> Dict[str, str]:
        """Write the sentences back as the mapping they are read from.

        Args:
            reasons (WatchReasonTexts): The sentences.

        Returns:
            Dict[str, str]: Each reason's value and its sentence, in the order of ``WatchReason``.
        """
        return {member.value: reasons.text(member) for member in WatchReason}

    ############################
    # Publicly Exposed Methods #
    ############################

    def reason(self, key: WatchReason) -> str:
        """Give the sentence of one reason.

        Args:
            key (WatchReason): The reason.

        Returns:
            str: Its sentence.
        """
        return self.reasons.text(key)
