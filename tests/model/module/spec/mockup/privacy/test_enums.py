from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.spec.mockup.privacy.enums import PrivacyKind


class TestEnums:
    def test_the_privacy_kinds_have_their_values(self) -> None:
        assert PrivacyKind.CARD.value == "card"
        assert PrivacyKind.EMAIL.value == "email"
        assert PrivacyKind.PHONE.value == "phone"

    def test_the_enum_has_exactly_its_pinned_members_sorted(self) -> None:
        assert [kind.name for kind in PrivacyKind] == ["CARD", "EMAIL", "PHONE"]

    @pytest.mark.parametrize("kind", list(PrivacyKind))
    def test_every_value_is_kebab_case_text(self, kind: PrivacyKind) -> None:
        assert isinstance(kind, str)
        assert "_" not in kind.value
        assert kind.value == kind.value.lower()
