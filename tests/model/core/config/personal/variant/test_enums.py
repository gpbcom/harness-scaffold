from __future__ import annotations

# Standard library imports
import re

# First-party imports
from hscaffold.model.core.config.personal.variant.enums import VariantPartKind


class TestEnums:
    def test_the_variant_part_kinds_have_their_values(self) -> None:
        assert {kind.name: kind.value for kind in VariantPartKind} == {
            "OVERRIDE": "override",
            "RULE": "rule",
            "WORKFLOW": "workflow",
        }

    def test_every_value_is_kebab_case(self) -> None:
        assert all(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", kind.value) for kind in VariantPartKind)

    def test_every_value_is_unique(self) -> None:
        values = [kind.value for kind in VariantPartKind.__members__.values()]

        assert len(values) == len(set(values))
