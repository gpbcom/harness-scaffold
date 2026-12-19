from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.exception import (
    SEHarnessConfigUnknownKey,
    SEInvalidHarnessConfigException,
)
from hscaffold.model.core.config.interface.picture.config import PictureConfig
from hscaffold.model.core.config.interface.picture.exception import (
    SEInvalidPictureConfigException,
    SEPictureConfigInvalidFolder,
)


class TestPictureConfig:
    def test_defaults(self) -> None:
        config = PictureConfig.model_validate({})

        assert config.folder is None
        assert PictureConfig.SECTION == "gui"

    def test_full_valid_construction(self) -> None:
        assert PictureConfig.model_validate({"folder": "docs/ux/pictures"}).folder == "docs/ux/pictures"

    def test_none_becomes_the_default(self) -> None:
        assert PictureConfig.model_validate({"folder": None}) == PictureConfig()

    def test_the_folder_is_stripped(self) -> None:
        assert PictureConfig.model_validate({"folder": " docs/ux "}).folder == "docs/ux"

    @pytest.mark.parametrize(
        "value",
        ["", "   ", "/abs/path", "C:/ux", "C:ux", "../up", "a/../b", "a/..", "a\\b", "..\\a", 5, True, ["a"]],
    )
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEPictureConfigInvalidFolder):
            PictureConfig.model_validate({"folder": value})

    def test_a_dotted_name_is_not_a_parent_segment(self) -> None:
        assert PictureConfig.model_validate({"folder": "a/..b/c.d"}).folder == "a/..b/c.d"

    def test_a_refusal_names_the_section(self) -> None:
        with pytest.raises(SEPictureConfigInvalidFolder) as caught:
            PictureConfig.model_validate({"folder": "/x"})

        assert "Invalid gui.folder: '/x'." in str(caught.value)

    def test_a_refusal_is_an_invalid_harness_config_exception(self) -> None:
        assert issubclass(SEPictureConfigInvalidFolder, SEInvalidPictureConfigException)
        assert issubclass(SEInvalidPictureConfigException, SEInvalidHarnessConfigException)

    @pytest.mark.parametrize("key", ["folder_path", "colour", "path"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            PictureConfig.model_validate({key: "x"})

        assert key in caught.value.cause

    def test_round_trip(self) -> None:
        config = PictureConfig.model_validate({"folder": "docs/ux"})

        dumped = config.model_dump(mode="json", by_alias=True)

        assert dumped == {"folder": "docs/ux"}
        assert PictureConfig.model_validate(dumped) == config
        assert PictureConfig.model_validate(config) == config

    def test_the_unsafe_path_pattern_is_a_class_constant(self) -> None:
        assert PictureConfig.UNSAFE_PATH.search("../a") is not None
        assert PictureConfig.UNSAFE_PATH.search("a/b") is None
