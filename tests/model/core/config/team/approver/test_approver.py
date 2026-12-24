from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.exception import (
    SEHarnessConfigCredential,
    SEHarnessConfigMissingKey,
    SEHarnessConfigUnknownKey,
)
from hscaffold.model.core.config.team.approver.approver import TeamApprovers
from hscaffold.model.core.config.team.approver.exception import (
    SEInvalidTeamApproversException,
    SETeamApproversInvalidPlan,
    SETeamApproversInvalidPush,
    SETeamApproversInvalidRelease,
)
from hscaffold.model.core.config.team.step.step import ApprovalStep


class TestTeamApprovers:
    FULL_YAML = """
plan:
  - lead
push:
  - lead
  - reviewer
release:
  - lead
"""

    MINIMAL: Dict[str, JsonValue] = {"plan": ["lead"], "push": ["lead"], "release": ["lead"]}

    ERRORS: Dict[str, Type[SEInvalidTeamApproversException]] = {
        "plan": SETeamApproversInvalidPlan,
        "push": SETeamApproversInvalidPush,
        "release": SETeamApproversInvalidRelease,
    }

    def test_defaults(self) -> None:
        approvers = TeamApprovers.model_validate(self.MINIMAL)

        assert approvers.plan == ["lead"]
        assert approvers.push == ["lead"]
        assert approvers.release == ["lead"]
        assert TeamApprovers.SECTION == "team.approvers"

    def test_full_valid_construction(self) -> None:
        approvers = TeamApprovers.model_validate(yaml.safe_load(self.FULL_YAML))

        assert approvers.plan == ["lead"]
        assert approvers.push == ["lead", "reviewer"]
        assert approvers.release == ["lead"]

    @pytest.mark.parametrize("key", ["plan", "push", "release"])
    def test_none_becomes_the_default(self, key: str) -> None:
        with pytest.raises(self.ERRORS[key]):
            TeamApprovers.model_validate({**self.MINIMAL, key: None})

    @pytest.mark.parametrize("key", ["plan", "push", "release"])
    @pytest.mark.parametrize(
        "value", [[], "lead", 5, True, [""], ["  "], [5], [True], [["lead"]], ["lead", "lead"], ["lead", " lead "]]
    )
    def test_rejects_bad_values(self, key: str, value: JsonValue) -> None:
        with pytest.raises(self.ERRORS[key]):
            TeamApprovers.model_validate({**self.MINIMAL, key: value})

    def test_an_empty_list_of_roles_is_refused(self) -> None:
        with pytest.raises(SEInvalidTeamApproversException):
            TeamApprovers.model_validate({**self.MINIMAL, "push": []})

    @pytest.mark.parametrize("key", ["plan", "push", "release"])
    def test_a_missing_kind_is_refused(self, key: str) -> None:
        values = {name: value for name, value in self.MINIMAL.items() if name != key}

        with pytest.raises(SEHarnessConfigMissingKey):
            TeamApprovers.model_validate(values)

    @pytest.mark.parametrize("kind", ["deploy", "merge", "Plan"])
    def test_a_kind_other_than_plan_push_or_release_is_refused(self, kind: str) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey):
            TeamApprovers.model_validate({**self.MINIMAL, kind: ["lead"]})

    def test_role_names_are_stripped(self) -> None:
        assert TeamApprovers.model_validate({**self.MINIMAL, "plan": [" lead "]}).plan == ["lead"]

    def test_by_kind_lists_the_roles_in_the_order_plan_push_release(self) -> None:
        approvers = TeamApprovers.model_validate(yaml.safe_load(self.FULL_YAML))

        assert approvers.by_kind() == [
            ApprovalStep(kind="plan", roles=["lead"]),
            ApprovalStep(kind="push", roles=["lead", "reviewer"]),
            ApprovalStep(kind="release", roles=["lead"]),
        ]

    def test_a_credential_key_is_refused(self) -> None:
        with pytest.raises(SEHarnessConfigCredential):
            TeamApprovers.model_validate({**self.MINIMAL, "token": "x"})

    @pytest.mark.parametrize("key", ["approve", "colour", "Push"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            TeamApprovers.model_validate({**self.MINIMAL, key: ["lead"]})

        assert key in caught.value.cause

    def test_round_trip(self) -> None:
        approvers = TeamApprovers.model_validate(yaml.safe_load(self.FULL_YAML))

        dumped = yaml.safe_load(yaml.safe_dump(approvers.model_dump(mode="json", by_alias=True), sort_keys=False))

        assert set(dumped) == {"plan", "push", "release"}
        assert TeamApprovers.model_validate(dumped) == approvers
        assert TeamApprovers.model_validate(approvers) == approvers
