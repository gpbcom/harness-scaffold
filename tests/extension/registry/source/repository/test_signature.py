from __future__ import annotations

# Standard library imports
from asyncio import run
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.registry.source.exception import SEPackSourceSignatureError
from hscaffold.extension.registry.source.repository.repository import PackRepository
from hscaffold.extension.registry.source.repository.signature import TagSignature
from tests.extension.registry.source.local_source import LocalSource


class TestTagSignature:
    def _checkout(self, source: LocalSource, version: str, tmp_path: Path) -> Path:
        target = tmp_path / "checkout"
        run(PackRepository().clone(source.url, version, target))
        return target

    def test_a_trusted_tag_gives_the_key_fingerprint(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = local_source("trusted").with_manifest("rule", "demo", ">=0.1,<1")
        source.tag("v1.0.0", "trusted")
        checkout = self._checkout(source, "v1.0.0", tmp_path)
        signature = run(TagSignature().signature_of(source.url, checkout, "v1.0.0"))
        assert signature.startswith("ssh:SHA256:")
        assert signature == f"ssh:{source.trusted_fingerprint}"

    def test_an_untrusted_tag_is_refused_and_names_the_version(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = local_source("untrusted").with_manifest("rule", "demo", ">=0.1,<1")
        source.tag("v1.0.0", "untrusted")
        checkout = self._checkout(source, "v1.0.0", tmp_path)
        with pytest.raises(SEPackSourceSignatureError) as raised:
            run(TagSignature().signature_of(source.url, checkout, "v1.0.0"))
        assert "v1.0.0" in raised.value.cause

    def test_an_unsigned_tag_gives_unsigned(self, local_source: Callable[[str], LocalSource], tmp_path: Path) -> None:
        source = local_source("unsigned").with_manifest("rule", "demo", ">=0.1,<1")
        source.tag("v1.0.0", "none")
        checkout = self._checkout(source, "v1.0.0", tmp_path)
        assert run(TagSignature().signature_of(source.url, checkout, "v1.0.0")) == "unsigned"
