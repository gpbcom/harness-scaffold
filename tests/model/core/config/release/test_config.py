from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigUnknownKey
from hscaffold.model.core.config.release import exception as release_exception
from hscaffold.model.core.config.release.config import ReleaseConfig
from hscaffold.model.core.config.release.exception import (
    SEReleaseConfigInvalidArtefacts,
    SEReleaseConfigInvalidArtefactsDir,
)


class TestReleaseConfig:
    ARTEFACTS: ClassVar[List[Dict[str, JsonValue]]] = [
        {"name": "lib", "kind": "package", "pack": "python"},
        {"name": "web", "kind": "image", "image": "acme/web"},
        {"name": "cli", "kind": "binary", "command": "make build", "outputs": ["bin/cli"]},
        {"name": "docs", "kind": "archive", "paths": ["docs"]},
    ]

    def test_defaults(self) -> None:
        config = ReleaseConfig.model_validate({})

        assert ReleaseConfig.SECTION == "release"
        assert config.artefacts == []
        assert config.artefacts_dir == "artefacts"

    def test_full_valid_construction(self) -> None:
        config = ReleaseConfig.model_validate({"artefacts": self.ARTEFACTS, "artefacts-dir": "build/release"})

        assert [artefact.name for artefact in config.artefacts] == ["lib", "web", "cli", "docs"]
        assert config.artefacts_dir == "build/release"

    def test_none_becomes_the_default(self) -> None:
        config = ReleaseConfig.model_validate({"artefacts": None, "artefacts-dir": None})

        assert config.artefacts == []
        assert config.artefacts_dir == "artefacts"

    @pytest.mark.parametrize("value", ["lib", 5, True, {"name": "lib"}])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEReleaseConfigInvalidArtefacts):
            ReleaseConfig.model_validate({"artefacts": value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            ReleaseConfig.model_validate({"colour": "red"})

        assert "release.colour" in caught.value.cause

    def test_round_trip(self) -> None:
        config = ReleaseConfig.model_validate({"artefacts": self.ARTEFACTS, "artefacts-dir": "dist"})

        dumped = yaml.safe_load(yaml.safe_dump(config.model_dump(mode="json"), sort_keys=False))

        assert dumped["artefacts-dir"] == "dist"
        assert [artefact["name"] for artefact in dumped["artefacts"]] == ["lib", "web", "cli", "docs"]
        assert ReleaseConfig.model_validate(dumped) == config

    def test_two_artefacts_with_the_same_name_are_refused(self) -> None:
        with pytest.raises(SEReleaseConfigInvalidArtefacts):
            ReleaseConfig.model_validate({"artefacts": [self.ARTEFACTS[0], self.ARTEFACTS[0]]})

    @pytest.mark.parametrize("value", ["../x", "a/../b", "/x", "~/x", "C:/x", "a\\b", "", 5, True])
    def test_a_bad_artefacts_folder_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEReleaseConfigInvalidArtefactsDir):
            ReleaseConfig.model_validate({"artefacts-dir": value})

    def test_the_definitions_file_defaults_to_the_roadmap_releases_page(self) -> None:
        config = ReleaseConfig.model_validate({})

        assert ReleaseConfig.DEFINITIONS_FILE_DEFAULT == "docs/specs/00-vision/roadmap/releases.md"
        assert config.definitions_file == ReleaseConfig.DEFINITIONS_FILE_DEFAULT

    def test_a_definitions_file_of_none_becomes_the_default(self) -> None:
        config = ReleaseConfig.model_validate({"definitions-file": None})

        assert config.definitions_file == ReleaseConfig.DEFINITIONS_FILE_DEFAULT

    def test_a_definitions_file_is_stripped(self) -> None:
        config = ReleaseConfig.model_validate({"definitions-file": "  docs/releases.md  "})

        assert config.definitions_file == "docs/releases.md"

    @pytest.mark.parametrize(
        "value",
        [
            "../releases.md",
            "docs/../releases.md",
            "/docs/releases.md",
            "docs\\releases.md",
            "C:/docs/releases.md",
            "docs/releases.yaml",
            "docs/releases",
            "",
            5,
            True,
        ],
    )
    def test_a_bad_definitions_file_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(release_exception.SEReleaseConfigInvalidDefinitionsFile):
            ReleaseConfig.model_validate({"definitions-file": value})

    def test_the_artefact_names_are_given_in_file_order(self) -> None:
        config = ReleaseConfig.model_validate({"artefacts": self.ARTEFACTS})

        assert config.artefact_names() == ["lib", "web", "cli", "docs"]

    def test_a_release_without_artefacts_has_no_artefact_name(self) -> None:
        config = ReleaseConfig.model_validate({})

        assert config.artefact_names() == []

    def test_the_round_trip_keeps_the_definitions_file(self) -> None:
        config = ReleaseConfig.model_validate({"definitions-file": "docs/releases.md"})

        dumped = yaml.safe_load(yaml.safe_dump(config.model_dump(mode="json"), sort_keys=False))

        assert dumped["definitions-file"] == "docs/releases.md"
        assert ReleaseConfig.model_validate(dumped) == config
