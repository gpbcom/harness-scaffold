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
from hscaffold.model.core.config.personal.exception import SEPersonalSettingsInvalidTeam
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
