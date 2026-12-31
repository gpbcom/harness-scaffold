from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.exception import (
    SEHarnessConfigCredential,
    SEHarnessConfigUnknownKey,
)
from hscaffold.model.core.config.personal.exception import (
    SEPersonalSettingsInvalidMethod,
    SEPersonalSettingsInvalidTeam,
)
from hscaffold.model.core.config.personal.method.method import PersonalMethod
from hscaffold.model.core.config.personal.settings import PersonalSettings
from hscaffold.model.core.config.personal.team.exception import SEPersonalTeamInvalidMe
from hscaffold.model.core.config.personal.team.team import PersonalTeam


class TestPersonalSettings:
    def test_defaults(self) -> None:
        settings = PersonalSettings()
        assert settings.team == PersonalTeam()
        assert settings.team.me is None
        assert PersonalSettings.SECTION == ""

    def test_full_valid_construction(self) -> None:
        settings = PersonalSettings.model_validate({"team": {"me": "ana"}})
        assert settings.team.me == "ana"

    def test_a_team_model_is_accepted(self) -> None:
        assert PersonalSettings(team=PersonalTeam(me="ana")).team.me == "ana"

    def test_none_becomes_the_default(self) -> None:
        assert PersonalSettings.model_validate({"team": None}).team == PersonalTeam()

    @pytest.mark.parametrize("value", ["ana", 7, True, ["ana"]])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEPersonalSettingsInvalidTeam):
            PersonalSettings.model_validate({"team": value})

    def test_a_bad_id_inside_team_is_refused(self) -> None:
        with pytest.raises(SEPersonalTeamInvalidMe):
            PersonalSettings.model_validate({"team": {"me": "Ana"}})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey):
            PersonalSettings.model_validate({"colour": "red"})

    def test_a_shared_key_is_refused(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as error:
            PersonalSettings.model_validate({"team": {"approvers": ["ana"]}})
        assert "team.approvers" in error.value.cause

    @pytest.mark.parametrize("values", [{"token": "s3cr3t-value"}, {"team": {"token": "s3cr3t-value"}}])
    def test_a_credential_is_refused_and_never_echoed(self, values: Dict[str, JsonValue]) -> None:
        with pytest.raises(SEHarnessConfigCredential) as error:
            PersonalSettings.model_validate(values)
        assert "s3cr3t-value" not in str(error.value)

    def test_round_trip(self) -> None:
        settings = PersonalSettings(team=PersonalTeam(me="ana"))
        dumped: Dict[str, JsonValue] = dict(settings.model_dump())
        assert PersonalSettings.model_validate(dumped) == settings

    def test_the_method_defaults_to_an_empty_method(self) -> None:
        assert PersonalSettings().method == PersonalMethod()

    def test_a_method_mapping_is_accepted(self) -> None:
        settings = PersonalSettings.model_validate({"method": {"workflow": "my-pack", "overrides-dir": "~/method"}})
        assert settings.method.workflow == "my-pack"
        assert settings.method.overrides_dir == "~/method"

    def test_a_method_model_is_accepted(self) -> None:
        method = PersonalMethod(workflow="my-pack")
        assert PersonalSettings(method=method).method == method

    def test_a_none_method_becomes_the_default(self) -> None:
        assert PersonalSettings.model_validate({"method": None}).method == PersonalMethod()

    @pytest.mark.parametrize("value", ["my-pack", 7, True, ["my-pack"]])
    def test_a_method_that_is_not_a_mapping_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEPersonalSettingsInvalidMethod):
            PersonalSettings.model_validate({"method": value})

    def test_an_unknown_key_inside_method_is_refused(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as error:
            PersonalSettings.model_validate({"method": {"colour": "red"}})
        assert "method.colour" in error.value.cause

    @pytest.mark.parametrize("key", ["workflow", "overrides-dir", "rules", "harness", "methods"])
    def test_every_other_top_level_key_is_refused(self, key: str) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey):
            PersonalSettings.model_validate({key: None})

    def test_a_method_survives_a_round_trip(self) -> None:
        settings = PersonalSettings.model_validate({"method": {"overrides-dir": "~/method", "rules": ["~/r.yaml"]}})
        dumped: Dict[str, JsonValue] = dict(settings.model_dump())
        assert PersonalSettings.model_validate(dumped) == settings
