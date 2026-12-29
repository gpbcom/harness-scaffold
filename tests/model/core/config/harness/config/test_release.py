from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigUnknownKey
from hscaffold.model.core.config.release.config import ReleaseConfig


class TestHarnessConfigRelease:
    @staticmethod
    def minimal() -> Dict[str, JsonValue]:
        return {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }

    def test_a_config_without_a_release_key_has_no_release(self) -> None:
        config = HarnessConfig.model_validate(self.minimal())

        assert config.release is None
        assert "release" not in config.model_dump(mode="json", exclude_none=True)

    def test_an_empty_release_key_has_no_release(self) -> None:
        config = HarnessConfig.model_validate({**self.minimal(), "release": None})

        assert config.release is None

    def test_a_release_mapping_becomes_a_release_config(self) -> None:
        release: Dict[str, JsonValue] = {
            "artefacts": [{"name": "lib", "kind": "package", "pack": "python"}],
            "artefacts-dir": "dist",
        }

        config = HarnessConfig.model_validate({**self.minimal(), "release": release})

        assert isinstance(config.release, ReleaseConfig)
        assert config.release.artefacts_dir == "dist"
        assert [artefact.name for artefact in config.release.artefacts] == ["lib"]

    def test_a_release_section_survives_a_round_trip(self) -> None:
        release: Dict[str, JsonValue] = {"artefacts": [{"name": "docs", "kind": "archive", "paths": ["docs"]}]}
        config = HarnessConfig.model_validate({**self.minimal(), "release": release})

        dumped = yaml.safe_load(yaml.safe_dump(config.model_dump(mode="json", exclude_none=True), sort_keys=False))

        assert HarnessConfig.model_validate(dumped) == config

    @pytest.mark.parametrize(
        ("release", "path"),
        [
            ({"colour": "red"}, "release.colour"),
            (
                {"artefacts": [{"name": "lib", "kind": "package", "pack": "python", "colour": "red"}]},
                "release.artefacts.colour",
            ),
        ],
    )
    def test_an_unknown_key_under_release_is_refused(self, release: JsonValue, path: str) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            HarnessConfig.model_validate({**self.minimal(), "release": release})

        assert path in caught.value.cause

    def test_a_plain_value_for_a_credential_key_is_accepted(self) -> None:
        artefact: Dict[str, JsonValue] = {
            "name": "lib",
            "kind": "package",
            "pack": "python",
            "credential-key": "index-token",
        }

        config = HarnessConfig.model_validate({**self.minimal(), "release": {"artefacts": [artefact]}})

        assert config.release is not None
        assert config.release.artefacts[0].credential_key == "index-token"
