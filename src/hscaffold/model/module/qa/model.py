from __future__ import annotations

# Standard library imports
import re
from enum import StrEnum
from typing import ClassVar, List, Optional, Sequence, Type, TypeVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, JsonValue, ValidationInfo

EnumT = TypeVar("EnumT", bound=StrEnum)


class QaModel(BaseModel):
    """Base of every model of the QA fleet, which reads and writes kebab-case keys and refuses unknown ones.

    Attributes:
        SPEC_ID_PATTERN (ClassVar[str]): The pattern of the ID of a specification of the product under test.
        SLUG_PATTERN (ClassVar[str]): The pattern of a lower-case kebab-case identifier.
        NAME_PATTERN (ClassVar[str]): The pattern of a name without any white space.
        DRIVE_PATTERN (ClassVar[str]): The pattern of a path that starts with a drive letter and a colon.
        URL_PATTERN (ClassVar[str]): The pattern of an HTTP or HTTPS URL without user information.
        PATH_SEPARATOR (ClassVar[str]): The separator of the segments of a path.
        KNOWN_IDS (ClassVar[str]): The key of the validation context that lists the specification IDs that exist.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates defaults, and reads and writes
            the keys of the files in kebab-case (D38) while the fields keep their snake_case names.
    """

    SPEC_ID_PATTERN: ClassVar[str] = r"^(?=.*[0-9])[A-Z][A-Z0-9]*(-[A-Z0-9]+)*$"
    SLUG_PATTERN: ClassVar[str] = r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$"
    NAME_PATTERN: ClassVar[str] = r"^\S+$"
    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"
    URL_PATTERN: ClassVar[str] = r"^https?://[^\s/@]+(/[^\s]*)?$"
    PATH_SEPARATOR: ClassVar[str] = "/"
    KNOWN_IDS: ClassVar[str] = "known-ids"

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    ############################
    # Internal Helpers Methods #
    ############################

    @staticmethod
    def _text(value: JsonValue) -> Optional[str]:
        """Strip a string and refuse it when it is empty.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None`` for a refused value.
        """
        if not isinstance(value, str):
            return None
        text = value.strip()
        return text if text else None

    @staticmethod
    def _matching(value: JsonValue, pattern: str) -> Optional[str]:
        """Strip a string and check that the whole of it matches a pattern.

        Args:
            value (JsonValue): The raw input.
            pattern (str): The regular expression the text must match.

        Returns:
            Optional[str]: The stripped text, or ``None`` for a refused value.
        """
        text = QaModel._text(value)
        if text is None or re.fullmatch(pattern, text) is None:
            return None
        return text

    @staticmethod
    def _texts(value: JsonValue, count_min: int = 1) -> Optional[List[str]]:
        """Strip a list of strings and refuse it when one is empty or there are too few.

        Args:
            value (JsonValue): The raw input.
            count_min (int): The fewest strings the list may hold.

        Returns:
            Optional[List[str]]: The stripped texts, or ``None`` for a refused value.
        """
        if not isinstance(value, (list, tuple)) or len(value) < count_min:
            return None
        texts: List[str] = []
        for item in value:
            text = QaModel._text(item)
            if text is None:
                return None
            texts.append(text)
        return texts

    @staticmethod
    def _spec_ids(value: JsonValue, count_min: int = 1) -> Optional[List[str]]:
        """Check a list of specification IDs without duplicate.

        Args:
            value (JsonValue): The raw input.
            count_min (int): The fewest IDs the list may hold.

        Returns:
            Optional[List[str]]: The IDs, or ``None`` for a refused value.
        """
        texts = QaModel._texts(value, count_min)
        if texts is None or len(set(texts)) != len(texts):
            return None
        if any(re.fullmatch(QaModel.SPEC_ID_PATTERN, text) is None for text in texts):
            return None
        return texts

    @staticmethod
    def _path(value: JsonValue) -> Optional[str]:
        """Check a relative path with forward slashes that stays inside its folder.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped path, or ``None`` for a refused value.
        """
        text = QaModel._text(value)
        if (
            text is None
            or "\\" in text
            or text.startswith(QaModel.PATH_SEPARATOR)
            or re.match(QaModel.DRIVE_PATTERN, text)
            or any(segment in ("", ".", "..") for segment in text.split(QaModel.PATH_SEPARATOR))
        ):
            return None
        return text

    @staticmethod
    def _link(value: JsonValue) -> Optional[str]:
        """Check a relative path or an HTTP or HTTPS URL without user information.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped link, or ``None`` for a refused value.
        """
        path = QaModel._path(value)
        if path is not None:
            return path
        return QaModel._matching(value, QaModel.URL_PATTERN)

    @staticmethod
    def _count(value: JsonValue, count_min: int = 0) -> Optional[int]:
        """Check an integer of at least a minimum, never a bool.

        Args:
            value (JsonValue): The raw input.
            count_min (int): The smallest accepted number.

        Returns:
            Optional[int]: The number, or ``None`` for a refused value.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < count_min:
            return None
        return value

    @staticmethod
    def _member(value: JsonValue, kind: Type[EnumT]) -> Optional[EnumT]:
        """Read a member of an enum from the member itself or from its value.

        Args:
            value (JsonValue): The raw input.
            kind (Type[EnumT]): The enum.

        Returns:
            Optional[EnumT]: The member, or ``None`` for a refused value.
        """
        if isinstance(value, kind):
            return value
        text = QaModel._text(value)
        if text is None:
            return None
        for member in kind:
            if member.value == text:
                return member
        return None

    @staticmethod
    def _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str]:
        """List the specification IDs that the validation context does not know.

        Args:
            spec_ids (Sequence[str]): The IDs to look up.
            info (ValidationInfo): The validation info, whose context may hold ``KNOWN_IDS``.

        Returns:
            List[str]: The unknown IDs, empty when there is no context or no such key.
        """
        context = info.context
        if not isinstance(context, dict) or QaModel.KNOWN_IDS not in context:
            return []
        known = context[QaModel.KNOWN_IDS]
        return [spec_id for spec_id in spec_ids if spec_id not in known]
