from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.orchestrator.enums import SandboxRequirement


class TestEnums:
    def test_the_only_sandbox_requirement_is_required(self) -> None:
        assert [(item.name, item.value) for item in SandboxRequirement] == [("REQUIRED", "required")]

    def test_no_sandbox_requirement_is_an_alias_of_another(self) -> None:
        assert list(SandboxRequirement.__members__) == [item.name for item in SandboxRequirement]

    def test_no_sandbox_requirement_value_holds_an_underscore(self) -> None:
        assert all("_" not in item.value for item in SandboxRequirement)
