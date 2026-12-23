from __future__ import annotations

# Third-party imports
import pytest
import yaml

# First-party imports
from hscaffold.model.core.config.harness.config.exception import (
    SEHarnessConfigInvalidSection,
    SEHarnessConfigUnknownKey,
)
from hscaffold.model.core.config.interface.adopt.config import AdoptConfig
from hscaffold.model.core.config.interface.adopt.exception import SEAdoptConfigInvalidMaxScreens
from hscaffold.model.core.config.interface.gui.config import GuiConfig


class TestGuiConfigAdopt:
    def test_adopt_is_absent_by_default(self) -> None:
        assert GuiConfig.model_validate({}).adopt is None
        assert GuiConfig.model_validate({"adopt": None}) == GuiConfig()

    def test_a_mapping_becomes_an_adopt_config(self) -> None:
        config = GuiConfig.model_validate({"adopt": {"base-url": "http://localhost:3000"}})

        assert isinstance(config.adopt, AdoptConfig)
        assert config.adopt.base_url == "http://localhost:3000"

    def test_an_empty_mapping_takes_the_defaults(self) -> None:
        assert GuiConfig.model_validate({"adopt": {}}).adopt == AdoptConfig()

    def test_a_bad_adopt_raises_the_adopt_config_exception(self) -> None:
        with pytest.raises(SEAdoptConfigInvalidMaxScreens):
            GuiConfig.model_validate({"adopt": {"max-screens": 0}})

    def test_an_adopt_that_is_not_a_mapping_is_refused(self) -> None:
        with pytest.raises(SEHarnessConfigInvalidSection):
            GuiConfig.model_validate({"adopt": "yes"})

    def test_an_unknown_key_under_adopt_is_refused(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            GuiConfig.model_validate({"adopt": {"colour": "red"}})

        assert "colour" in caught.value.cause

    def test_an_adopt_section_survives_a_round_trip(self) -> None:
        config = GuiConfig.model_validate(
            {"adopt": {"accounts": [{"name": "admin", "kind": "test", "credential-key": "acme-admin"}]}}
        )

        dumped = yaml.safe_load(
            yaml.safe_dump(config.model_dump(mode="json", by_alias=True, exclude_none=True), sort_keys=False)
        )

        assert dumped["adopt"]["accounts"][0]["credential-key"] == "acme-admin"
        assert GuiConfig.model_validate(dumped) == config
