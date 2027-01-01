from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigUnknownKey
from hscaffold.model.core.config.language.command.config import LanguageCommandConfig
from hscaffold.model.core.config.language.command.set.set import LanguageCommandSet
from hscaffold.model.core.config.language.config import LanguageConfig
from hscaffold.model.core.config.language.release.config import LanguageReleaseConfig
from hscaffold.model.core.config.language.release.exception import SELanguageReleaseConfigInvalidPublish


class TestLanguageConfigRelease:
    def test_an_entry_without_a_release_keeps_none_and_is_the_bare_id(self) -> None:
        config = LanguageConfig(id="generic")

        assert config.release is None
        assert LanguageConfig(id="generic", release=None).release is None
        assert config.model_dump(mode="json") == "generic"

    def test_an_entry_without_a_release_is_written_as_before(self) -> None:
        config = LanguageConfig(
            id="go",
            toolchain="modules",
            commands=LanguageCommandSet(lint=LanguageCommandConfig(command="go vet")),
        )

        assert config.model_dump(mode="json") == {
            "id": "go",
            "toolchain": "modules",
            "commands": {"lint": {"command": "go vet", "working-folder": "."}},
        }

    def test_an_entry_with_a_release_holds_its_model(self) -> None:
        config = LanguageConfig.model_validate(
            {"id": "generic", "release": {"build": {"command": "make dist"}, "files": ["dist/*"]}}
        )

        assert config.release == LanguageReleaseConfig.model_validate(
            {"build": {"command": "make dist"}, "files": ["dist/*"]}
        )

    def test_an_entry_with_a_release_only_is_written_as_a_mapping_without_none_values(self) -> None:
        config = LanguageConfig.model_validate({"id": "generic", "release": {"version": {"command": "bump {version}"}}})

        assert config.model_dump(mode="json") == {
            "id": "generic",
            "release": {"version": {"command": "bump {version}", "working-folder": "."}, "files": []},
        }

    def test_the_release_is_written_after_the_commands(self) -> None:
        config = LanguageConfig.model_validate(
            {
                "id": "generic",
                "release": {"build": {"command": "make dist"}, "files": ["dist/*"]},
                "commands": {"test": {"command": "make test"}},
                "toolchain": "make",
            }
        )

        dumped = config.model_dump(mode="json")

        assert isinstance(dumped, dict)
        assert list(dumped) == ["id", "toolchain", "commands", "release"]

    def test_a_bad_release_raises_the_exception_of_the_release(self) -> None:
        with pytest.raises(SELanguageReleaseConfigInvalidPublish):
            LanguageConfig.model_validate({"id": "generic", "release": {"publish": {"command": "make push"}}})

    def test_the_release_key_is_listed_among_the_keys_of_an_entry(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            LanguageConfig.model_validate({"id": "generic", "colour": "red"})

        assert "release" in caught.value.action

    def test_a_round_trip_of_an_entry_with_a_release(self) -> None:
        config = LanguageConfig.model_validate(
            {
                "id": "generic",
                "release": {
                    "version": {"command": "bump {version}"},
                    "build": {"command": "make dist", "working-folder": "app"},
                    "files": ["dist/*"],
                    "publish": {"command": "make push"},
                },
            }
        )

        assert LanguageConfig.model_validate(config.model_dump(mode="json")) == config
