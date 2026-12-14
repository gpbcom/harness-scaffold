from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.registry.source.exception import SEPackSourceUnreachableError
from hscaffold.registry.source.git.repository import PackRepository
from tests.registry.source.local_source import LocalSource


class TestPackRepository:
    async def test_versions_keeps_only_exact_version_tags_newest_first(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = local_source("versions").with_manifest("rule", "demo", ">=0.1,<1").with_file("rules/one.md", "one\n")
        for tag in ("1.2.0", "1.10.0", "1.9.0", "v2.0.0", "nightly", "1.0.0-rc1"):
            source.tag(tag, "none")
        assert await PackRepository().versions(source.url, tmp_path) == ["v2.0.0", "1.10.0", "1.9.0", "1.2.0"]

    async def test_versions_lists_a_single_tag(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = local_source("single").with_manifest("rule", "demo", ">=0.1,<1")
        source.tag("1.0.0", "none")
        assert await PackRepository().versions(source.url, tmp_path) == ["1.0.0"]

    async def test_clone_gets_the_tagged_content(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = local_source("clone").with_manifest("rule", "demo", ">=0.1,<1").with_file("rules/one.md", "first\n")
        source.tag("1.0.0", "none")
        source.with_file("rules/one.md", "second\n").tag("1.1.0", "none")
        target = tmp_path / "checkout"
        await PackRepository().clone(source.url, "1.0.0", target)
        assert (target / "rules" / "one.md").read_bytes() == b"first\n"
        assert (target / LocalSource.MANIFEST).is_file()

    async def test_an_unknown_version_is_unreachable_and_named(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = local_source("unknown").with_manifest("rule", "demo", ">=0.1,<1")
        source.tag("1.0.0", "none")
        with pytest.raises(SEPackSourceUnreachableError) as raised:
            await PackRepository().clone(source.url, "9.9.9", tmp_path / "checkout")
        assert "9.9.9" in raised.value.cause

    async def test_versions_of_a_missing_source_is_unreachable_and_named(self, tmp_path: Path) -> None:
        with pytest.raises(SEPackSourceUnreachableError) as raised:
            await PackRepository().versions((tmp_path / "missing").as_uri(), tmp_path)
        assert "missing" in raised.value.cause

    async def test_clone_of_a_missing_source_is_unreachable_and_named(self, tmp_path: Path) -> None:
        with pytest.raises(SEPackSourceUnreachableError) as raised:
            await PackRepository().clone((tmp_path / "missing").as_uri(), "1.0.0", tmp_path / "checkout")
        assert "missing" in raised.value.cause
