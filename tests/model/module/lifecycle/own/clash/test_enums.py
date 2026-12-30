from __future__ import annotations

# First-party imports
from hscaffold.model.module.lifecycle.own.clash.enums import ClashChoice


class TestEnums:
    def test_the_clash_choices_are_kebab_case_values(self) -> None:
        assert {choice.name: choice.value for choice in ClashChoice} == {
            "OVERRIDE": "override",
            "RENAME": "rename",
            "REPLACE": "replace",
        }
