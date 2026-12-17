from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.kind.enums import SpecOwnerKind
from hscaffold.model.module.spec.kind.exception import (
    SEInvalidSpecKindException,
    SESpecKindInvalidCode,
    SESpecKindInvalidDigits,
    SESpecKindInvalidFolder,
    SESpecKindInvalidIcon,
    SESpecKindInvalidOwner,
    SESpecKindInvalidPrefix,
    SESpecKindInvalidSection,
    SESpecKindInvalidTemplate,
)
from hscaffold.model.module.spec.kind.kind import SpecKind


def a_kind(**changes: JsonValue) -> SpecKind:
    data: Dict[str, JsonValue] = {
        "code": "br",
        "prefix": "BR",
        "template": "business-rule",
        "icon": "📏",
        "section": "02-functional",
        "folder": "business-rules",
        "owner": "functional",
    }
    data.update(changes)
    return SpecKind.model_validate(data)


class TestSpecKind:
    def test_defaults(self) -> None:
        kind = a_kind(**{"owner": "none", "folder": None})
        assert kind.folder is None
        assert kind.digits == 2
        assert a_kind().digits == 2

    def test_full_valid_construction(self) -> None:
        kind = SpecKind(
            code="d",
            prefix="D",
            template="decision",
            icon="⚖️",
            section="06-decisions",
            folder=None,
            owner=SpecOwnerKind.NONE,
            digits=1,
        )
        assert kind.code == "d"
        assert kind.prefix == "D"
        assert kind.template == "decision"
        assert kind.section == "06-decisions"
        assert kind.owner is SpecOwnerKind.NONE
        assert kind.digits == 1

    def test_none_becomes_the_default(self) -> None:
        assert a_kind(digits=None).digits == 2
        assert a_kind(folder=None, owner="none").folder is None

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("code", "", SESpecKindInvalidCode),
            ("code", "BR", SESpecKindInvalidCode),
            ("code", "b1", SESpecKindInvalidCode),
            ("code", 3, SESpecKindInvalidCode),
            ("prefix", "", SESpecKindInvalidPrefix),
            ("prefix", "br", SESpecKindInvalidPrefix),
            ("prefix", "B1", SESpecKindInvalidPrefix),
            ("template", "", SESpecKindInvalidTemplate),
            ("template", "Business Rule", SESpecKindInvalidTemplate),
            ("template", "business-", SESpecKindInvalidTemplate),
            ("icon", "", SESpecKindInvalidIcon),
            ("icon", "  ", SESpecKindInvalidIcon),
            ("icon", 4, SESpecKindInvalidIcon),
            ("section", "", SESpecKindInvalidSection),
            ("section", "/02-functional", SESpecKindInvalidSection),
            ("section", "02\\functional", SESpecKindInvalidSection),
            ("section", "C:/specs", SESpecKindInvalidSection),
            ("section", "../02-functional", SESpecKindInvalidSection),
            ("section", "a/./b", SESpecKindInvalidSection),
            ("section", "a//b", SESpecKindInvalidSection),
            ("folder", "Business Rules", SESpecKindInvalidFolder),
            ("folder", "a/b", SESpecKindInvalidFolder),
            ("folder", "", SESpecKindInvalidFolder),
            ("owner", "product", SESpecKindInvalidOwner),
            ("owner", "", SESpecKindInvalidOwner),
            ("owner", 1, SESpecKindInvalidOwner),
            ("digits", 0, SESpecKindInvalidDigits),
            ("digits", 5, SESpecKindInvalidDigits),
            ("digits", True, SESpecKindInvalidDigits),
            ("digits", "2", SESpecKindInvalidDigits),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_kind(**{field: bad})

    @pytest.mark.parametrize(
        ("owner", "folder"),
        [("functional", None), ("technical", None), ("none", "business-rules")],
    )
    def test_an_owner_and_a_folder_that_disagree_are_refused(self, owner: str, folder: str) -> None:
        with pytest.raises(SESpecKindInvalidFolder):
            a_kind(owner=owner, folder=folder)

    @pytest.mark.parametrize(
        ("owner", "folder"),
        [("functional", "business-rules"), ("technical", "adapters"), ("none", None)],
    )
    def test_an_owner_and_a_folder_that_agree_are_accepted(self, owner: str, folder: str) -> None:
        kind = a_kind(owner=owner, folder=folder)
        assert kind.owner is SpecOwnerKind(owner)
        assert kind.folder == folder

    def test_the_text_fields_are_stripped(self) -> None:
        kind = a_kind(code=" br ", prefix=" BR ", template=" business-rule ", icon=" 📏 ")
        assert (kind.code, kind.prefix, kind.template, kind.icon) == ("br", "BR", "business-rule", "📏")

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_kind(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_kind().code = "dd"

    @pytest.mark.parametrize(
        "exception",
        [
            SESpecKindInvalidCode,
            SESpecKindInvalidDigits,
            SESpecKindInvalidFolder,
            SESpecKindInvalidIcon,
            SESpecKindInvalidOwner,
            SESpecKindInvalidPrefix,
            SESpecKindInvalidSection,
            SESpecKindInvalidTemplate,
        ],
    )
    def test_each_kind_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidSpecKindException)
        assert issubclass(SEInvalidSpecKindException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        kind = a_kind(digits=3)
        assert SpecKind.model_validate(kind.model_dump(by_alias=True)) == kind
        assert SpecKind.model_validate_json(kind.model_dump_json(by_alias=True)) == kind
