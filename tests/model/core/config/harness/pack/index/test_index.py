from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.exception import (
    SEHarnessConfigCredential,
    SEHarnessConfigMissingKey,
    SEHarnessConfigUnknownKey,
)
from hscaffold.model.core.config.harness.pack.index.exception import (
    SEInvalidPackIndexConfigException,
    SEPackIndexConfigInvalidTag,
    SEPackIndexConfigInvalidUrl,
)
from hscaffold.model.core.config.harness.pack.index.index import PackIndexConfig


class TestPackIndexConfig:
    @staticmethod
    def minimal() -> Dict[str, JsonValue]:
        return {"url": "https://example.com/acme/index.git", "tag": "v1.0.0"}

    @pytest.mark.parametrize("key", ["url", "tag"])
    def test_defaults(self, key: str) -> None:
        data = self.minimal()
        del data[key]

        with pytest.raises(SEHarnessConfigMissingKey) as caught:
            PackIndexConfig.model_validate(data)

        assert f"packs.index.{key}" in caught.value.cause

    def test_full_valid_construction(self) -> None:
        index = PackIndexConfig.model_validate(self.minimal())

        assert index.url == "https://example.com/acme/index.git"
        assert index.tag == "v1.0.0"

    @pytest.mark.parametrize(
        ("key", "error_type"),
        [("url", SEPackIndexConfigInvalidUrl), ("tag", SEPackIndexConfigInvalidTag)],
    )
    def test_none_becomes_the_default(self, key: str, error_type: Type[SEInvalidPackIndexConfigException]) -> None:
        data = self.minimal()
        data[key] = None

        with pytest.raises(error_type):
            PackIndexConfig.model_validate(data)

    @pytest.mark.parametrize(
        ("key", "value", "error_type"),
        [
            ("url", "", SEPackIndexConfigInvalidUrl),
            ("url", "   ", SEPackIndexConfigInvalidUrl),
            ("url", "https://example.com/acme index.git", SEPackIndexConfigInvalidUrl),
            ("url", "/srv/pack\tindex", SEPackIndexConfigInvalidUrl),
            ("url", "https://user:s3cret@example.com/index.git", SEPackIndexConfigInvalidUrl),
            ("url", "http://user@example.com/index.git", SEPackIndexConfigInvalidUrl),
            ("url", "https://user@example.com/index.git", SEPackIndexConfigInvalidUrl),
            ("url", "ssh://git:s3cret@example.com/index.git", SEPackIndexConfigInvalidUrl),
            ("url", 5, SEPackIndexConfigInvalidUrl),
            ("tag", "", SEPackIndexConfigInvalidTag),
            ("tag", "   ", SEPackIndexConfigInvalidTag),
            ("tag", "v 1", SEPackIndexConfigInvalidTag),
            ("tag", 1, SEPackIndexConfigInvalidTag),
        ],
    )
    def test_rejects_bad_values(
        self,
        key: str,
        value: JsonValue,
        error_type: Type[SEInvalidPackIndexConfigException],
    ) -> None:
        data = self.minimal()
        data[key] = value

        with pytest.raises(error_type):
            PackIndexConfig.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = self.minimal()
        data["branch"] = "main"

        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            PackIndexConfig.model_validate(data)

        assert "packs.index.branch" in caught.value.cause
        assert "url, tag" in caught.value.action

    def test_round_trip(self) -> None:
        index = PackIndexConfig.model_validate(self.minimal())

        dumped = yaml.safe_load(yaml.safe_dump(index.model_dump(mode="json"), sort_keys=False))

        assert dumped == self.minimal()
        assert PackIndexConfig.model_validate(dumped) == index

    def test_the_url_and_the_tag_are_stripped(self) -> None:
        index = PackIndexConfig.model_validate({"url": "  /srv/index  ", "tag": " v1 "})

        assert index.url == "/srv/index"
        assert index.tag == "v1"

    @pytest.mark.parametrize(
        "url",
        ["/srv/index", "git@example.com:acme/index.git", "ssh://git@example.com/acme/index.git"],
    )
    def test_a_path_or_an_ssh_url_is_accepted(self, url: str) -> None:
        data = self.minimal()
        data["url"] = url

        assert PackIndexConfig.model_validate(data).url == url

    def test_the_reference_is_the_url_at_the_tag(self) -> None:
        index = PackIndexConfig.model_validate(self.minimal())

        assert index.reference == "https://example.com/acme/index.git@v1.0.0"

    def test_a_credential_key_is_refused_without_its_value(self) -> None:
        data = self.minimal()
        data["token"] = "s3cret-value"

        with pytest.raises(SEHarnessConfigCredential) as caught:
            PackIndexConfig.model_validate(data)

        assert "s3cret-value" not in str(caught.value)
