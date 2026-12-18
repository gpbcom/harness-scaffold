from __future__ import annotations

# Standard library imports
from enum import StrEnum

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.telemetry.enums import CommandOutcome, SystemFamily, TelemetryConsent


class TestEnums:
    def test_the_command_outcomes_have_their_values(self) -> None:
        assert {member.name: member.value for member in CommandOutcome} == {
            "FAILED": "failed",
            "OK": "ok",
            "REFUSED": "refused",
        }

    def test_the_system_families_have_their_values(self) -> None:
        assert {member.name: member.value for member in SystemFamily} == {
            "LINUX": "linux",
            "MACOS": "macos",
            "OTHER": "other",
            "WINDOWS": "windows",
        }

    def test_the_telemetry_consents_have_their_values(self) -> None:
        assert {member.name: member.value for member in TelemetryConsent} == {
            "GRANTED": "granted",
            "REFUSED": "refused",
        }

    def test_a_system_family_is_built_from_its_value(self) -> None:
        assert SystemFamily("macos") is SystemFamily.MACOS

    def test_an_unknown_consent_is_refused(self) -> None:
        with pytest.raises(ValueError, match="not a valid TelemetryConsent"):
            TelemetryConsent("maybe")

    @pytest.mark.parametrize("member", [*CommandOutcome, *SystemFamily, *TelemetryConsent])
    def test_every_value_is_kebab_case(self, member: StrEnum) -> None:
        assert "_" not in member.value
        assert member.value == member.value.lower()
