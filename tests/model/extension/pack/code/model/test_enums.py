from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.pack.code.model.enums import CodeModelKind


class TestEnums:
    def test_the_kinds_have_their_values_in_order(self) -> None:
        assert [kind.value for kind in CodeModelKind] == ["migration", "model"]
        assert CodeModelKind.MIGRATION.value == "migration"
        assert CodeModelKind.MODEL.value == "model"

    def test_every_value_is_unique_and_kebab_case(self) -> None:
        values = [kind.value for kind in CodeModelKind]

        assert len(set(values)) == len(values)
        assert all("_" not in value for value in values)

    def test_a_member_is_built_from_its_value(self) -> None:
        assert CodeModelKind("model") is CodeModelKind.MODEL
        assert CodeModelKind.MIGRATION == "migration"

    def test_an_unknown_kind_is_refused(self) -> None:
        with pytest.raises(ValueError, match="table"):
            CodeModelKind("table")
