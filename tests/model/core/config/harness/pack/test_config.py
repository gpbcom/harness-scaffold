from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey
from hscaffold.model.core.config.harness.pack.config import PacksConfig
from hscaffold.model.core.config.harness.pack.exception import SEPacksConfigInvalidIndex
from hscaffold.model.core.config.harness.pack.index.index import PackIndexConfig


class TestPacksConfig:
    @staticmethod
    def two_indexes() -> List[Dict[str, str]]:
        return [
            {"url": "https://example.com/zulu/index.git", "tag": "v2"},
            {"url": "https://example.com/acme/index.git", "tag": "v1"},
        ]

    def test_defaults(self) -> None:
        assert PacksConfig.model_validate({}).index == []

    def test_full_valid_construction(self) -> None:
        config = PacksConfig.model_validate({"index": self.two_indexes()})

        assert all(isinstance(index, PackIndexConfig) for index in config.index)
        assert [index.tag for index in config.index] == ["v2", "v1"]

    def test_none_becomes_the_default(self) -> None:
        assert PacksConfig.model_validate({"index": None}).index == []

    @pytest.mark.parametrize(
        "value",
        [
            "https://example.com/acme/index.git",
            {"url": "/srv/index", "tag": "v1"},
            5,
            True,
            [{"url": "/srv/index", "tag": "v1"}, {"url": "/srv/index", "tag": "v1"}],
            [{"url": "/srv/index", "tag": "v1"}, {"url": "/srv/index", "tag": "v2"}],
        ],
    )
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEPacksConfigInvalidIndex):
            PacksConfig.model_validate({"index": value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            PacksConfig.model_validate({"indexes": []})

        assert "packs.indexes" in caught.value.cause

    def test_round_trip(self) -> None:
        config = PacksConfig.model_validate({"index": self.two_indexes()})

        dumped = yaml.safe_load(yaml.safe_dump(config.model_dump(mode="json"), sort_keys=False))

        assert dumped == {"index": self.two_indexes()}
        assert PacksConfig.model_validate(dumped) == config

    def test_the_order_of_the_indexes_is_kept(self) -> None:
        config = PacksConfig.model_validate({"index": self.two_indexes()})

        assert [index.url for index in config.index] == [entry["url"] for entry in self.two_indexes()]

    def test_an_index_without_a_tag_is_refused(self) -> None:
        with pytest.raises(SEHarnessConfigMissingKey) as caught:
            PacksConfig.model_validate({"index": [{"url": "/srv/index"}]})

        assert "packs.index.tag" in caught.value.cause
