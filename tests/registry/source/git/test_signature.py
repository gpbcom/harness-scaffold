from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.registry.source.exception import SEPackSourceSignatureError
from hscaffold.registry.source.git.repository import PackRepository
from hscaffold.registry.source.git.signature import TagSignature
from tests.registry.source.local_source import LocalSource


class TestTagSignature:
    async def _checkout(self, source: LocalSource, version: str, tmp_path: Path) -> Path:
        target = tmp_path / "checkout"
        await PackRepository().clone(source.url, version, target)
        return target

    async def test_a_trusted_tag_gives_the_key_fingerprint(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = local_source("trusted").with_manifest("rule", "demo", ">=0.1,<1")
        source.tag("v1.0.0", "trusted")
        checkout = await self._checkout(source, "v1.0.0", tmp_path)
        signature = await TagSignature().signature_of(source.url, checkout, "v1.0.0")
        assert signature.startswith("ssh:SHA256:")
        assert signature == f"ssh:{source.trusted_fingerprint}"

    async def test_an_untrusted_tag_is_refused_and_names_the_version(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = local_source("untrusted").with_manifest("rule", "demo", ">=0.1,<1")
        source.tag("v1.0.0", "untrusted")
        checkout = await self._checkout(source, "v1.0.0", tmp_path)
        with pytest.raises(SEPackSourceSignatureError) as raised:
            await TagSignature().signature_of(source.url, checkout, "v1.0.0")
        assert "v1.0.0" in raised.value.cause

    async def test_an_unsigned_tag_gives_unsigned(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = local_source("unsigned").with_manifest("rule", "demo", ">=0.1,<1")
        source.tag("v1.0.0", "none")
        checkout = await self._checkout(source, "v1.0.0", tmp_path)
        assert await TagSignature().signature_of(source.url, checkout, "v1.0.0") == "unsigned"
