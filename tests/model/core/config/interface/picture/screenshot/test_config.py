from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigUnknownKey
from hscaffold.model.core.config.interface.picture.config import PictureConfig
from hscaffold.model.core.config.interface.picture.exception import SEPictureConfigInvalidFolder
from hscaffold.model.core.config.interface.picture.screenshot.config import ScreenshotConfig


class TestScreenshotConfig:
    def test_defaults(self) -> None:
        config = ScreenshotConfig.model_validate({})

        assert config.folder is None
        assert ScreenshotConfig.SECTION == "gui.screenshots"

    def test_it_is_a_picture_config(self) -> None:
        assert issubclass(ScreenshotConfig, PictureConfig)

    def test_full_valid_construction(self) -> None:
        assert ScreenshotConfig.model_validate({"folder": "docs/ux/screenshots"}).folder == "docs/ux/screenshots"

    def test_none_becomes_the_default(self) -> None:
        assert ScreenshotConfig.model_validate({"folder": None}) == ScreenshotConfig()

    @pytest.mark.parametrize("value", ["", "/x", "C:/x", "../up", "a/../b", "a\\b", 5, True, ["a"]])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEPictureConfigInvalidFolder):
            ScreenshotConfig.model_validate({"folder": value})

    def test_an_invalid_folder_names_its_section(self) -> None:
        with pytest.raises(SEPictureConfigInvalidFolder) as caught:
            ScreenshotConfig.model_validate({"folder": "/x"})

        assert "Invalid gui.screenshots.folder: '/x'." in str(caught.value)

    @pytest.mark.parametrize("key", ["folder_path", "colour"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            ScreenshotConfig.model_validate({key: "x"})

        assert key in caught.value.cause

    def test_round_trip(self) -> None:
        config = ScreenshotConfig.model_validate({"folder": "docs/ux/screenshots"})

        dumped = config.model_dump(mode="json", by_alias=True)

        assert dumped == {"folder": "docs/ux/screenshots"}
        assert ScreenshotConfig.model_validate(dumped) == config
