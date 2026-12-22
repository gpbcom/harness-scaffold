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
from hscaffold.model.core.config.personal.team.exception import SEPersonalTeamInvalidMe
from hscaffold.model.core.config.personal.team.team import PersonalTeam


class TestPersonalTeam:
    def test_defaults(self) -> None:
        team = PersonalTeam()
        assert team.me is None
        assert PersonalTeam.SECTION == "team"
        assert PersonalTeam.ID_PATTERN == r"^[a-z0-9-]+$"

    def test_full_valid_construction(self) -> None:
        assert PersonalTeam(me="  ana-2  ").me == "ana-2"

    def test_none_becomes_the_default(self) -> None:
        assert PersonalTeam.model_validate({"me": None}).me is None

    @pytest.mark.parametrize(
        "value",
        ["", "   ", "Ana", "ana smith", "ana_smith", "ana\nbob", "ana@example.com", True, 7, ["ana"]],
    )
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEPersonalTeamInvalidMe):
            PersonalTeam.model_validate({"me": value})

    def test_a_refused_id_names_the_field(self) -> None:
        with pytest.raises(SEPersonalTeamInvalidMe) as error:
            PersonalTeam.model_validate({"me": "Ana"})
        assert "team.me" in error.value.cause

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as error:
            PersonalTeam.model_validate({"me": "ana", "colour": "red"})
        assert "team.colour" in error.value.cause

    def test_a_shared_key_is_refused(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as error:
            PersonalTeam.model_validate({"approvers": ["ana"]})
        assert "team.approvers" in error.value.cause

    def test_a_token_is_refused_and_never_echoed(self) -> None:
        with pytest.raises(SEHarnessConfigCredential) as error:
            PersonalTeam.model_validate({"token": "s3cr3t-value"})
        assert "s3cr3t-value" not in str(error.value)

    def test_round_trip(self) -> None:
        team = PersonalTeam(me="ana")
        dumped: Dict[str, JsonValue] = dict(team.model_dump())
        assert PersonalTeam.model_validate(dumped) == team
