from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigUnknownKey
from hscaffold.model.core.config.interface.picture.config import PictureConfig
from hscaffold.model.core.config.interface.picture.exception import SEPictureConfigInvalidFolder
from hscaffold.model.core.config.interface.picture.mockup.config import MockupConfig


class TestMockupConfig:
    def test_defaults(self) -> None:
        config = MockupConfig.model_validate({})

        assert config.folder is None
        assert MockupConfig.SECTION == "gui.mockups"

    def test_it_is_a_picture_config(self) -> None:
        assert issubclass(MockupConfig, PictureConfig)

    def test_full_valid_construction(self) -> None:
        assert MockupConfig.model_validate({"folder": "docs/ux/mockups"}).folder == "docs/ux/mockups"

    def test_none_becomes_the_default(self) -> None:
        assert MockupConfig.model_validate({"folder": None}) == MockupConfig()

    @pytest.mark.parametrize("value", ["", "/x", "C:/x", "../up", "a/../b", "a\\b", 5, True, ["a"]])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEPictureConfigInvalidFolder):
            MockupConfig.model_validate({"folder": value})

    def test_an_invalid_folder_names_its_section(self) -> None:
        with pytest.raises(SEPictureConfigInvalidFolder) as caught:
            MockupConfig.model_validate({"folder": "/x"})

        assert "Invalid gui.mockups.folder: '/x'." in str(caught.value)

    @pytest.mark.parametrize("key", ["folder_path", "colour"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            MockupConfig.model_validate({key: "x"})

        assert key in caught.value.cause

    def test_round_trip(self) -> None:
        config = MockupConfig.model_validate({"folder": "docs/ux/mockups"})

        dumped = config.model_dump(mode="json", by_alias=True)

        assert dumped == {"folder": "docs/ux/mockups"}
        assert MockupConfig.model_validate(dumped) == config
