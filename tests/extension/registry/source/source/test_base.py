from __future__ import annotations

# Standard library imports
import logging
from asyncio import run
from pathlib import Path
from typing import Callable, Dict, List, Optional

# Third-party imports
import pytest
import yaml

# First-party imports
from hscaffold.extension.registry.source.exception import SEPackSourceBaseError
from hscaffold.extension.registry.source.lock.lock import PackLockFile
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.extension.registry.source.store.store import PackStore
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from tests.extension.registry.source.local_source import LocalSource

ENGINE = "0.5.0"
EXTENDS = "base@>=1,<2"

PackOf = Callable[[str, str, str, Optional[str]], LocalSource]


class TestPackSourceBase:
    def _install(self, packs: PackSource, kind: PackKind, source: LocalSource, version: str, name: str) -> PackPin:
        preview = run(packs.preview(kind, source.url, version))
        return packs.install(preview, trusted_name=name)

    def _locked(self, root: Path) -> Dict[str, Dict[str, str]]:
        data = yaml.safe_load((root / "hscaffold.lock").read_text(encoding="utf-8"))
        return {pin["name"]: pin for pin in data["packs"]}

    def _checkouts(self, root: Path) -> List[str]:
        return [item.name for item in (root / ".hscaffold").glob("pack-*")]

    @pytest.mark.parametrize("kind", [PackKind.WORKFLOW, PackKind.AGENT, PackKind.RULE])
    def test_an_extension_previewed_over_a_pinned_base_names_the_base_and_its_version(
        self, pack_of: PackOf, tmp_path: Path, kind: PackKind
    ) -> None:
        base = pack_of(kind.value, "base", "1.4.0", None)
        extension = pack_of(kind.value, "team", "1.0.0", EXTENDS)
        packs = PackSource(tmp_path / "project", engine_version=ENGINE)
        self._install(packs, kind, base, "1.4.0", "base")
        preview = run(packs.preview(kind, extension.url, "1.0.0"))
        assert preview.pin.base == "base@1.4.0"

    def test_installing_an_extension_writes_its_base_to_the_lock(self, pack_of: PackOf, tmp_path: Path) -> None:
        base = pack_of("rule", "base", "1.4.0", None)
        extension = pack_of("rule", "team", "1.0.0", EXTENDS)
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        self._install(packs, PackKind.RULE, base, "1.4.0", "base")
        pin = self._install(packs, PackKind.RULE, extension, "1.0.0", "team")
        assert pin.base == "base@1.4.0"
        assert self._locked(root)["team"]["base"] == "base@1.4.0"
        assert "base" not in self._locked(root)["base"]
        assert PackLockFile().read(root).find(PackKind.RULE, "team") == pin

    def test_an_extension_whose_base_is_not_pinned_is_refused_and_leaves_no_checkout(
        self, pack_of: PackOf, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        extension = pack_of("rule", "team", "1.0.0", EXTENDS)
        root = tmp_path / "project"
        with caplog.at_level(logging.ERROR), pytest.raises(SEPackSourceBaseError):
            run(PackSource(root, engine_version=ENGINE).preview(PackKind.RULE, extension.url, "1.0.0"))
        assert any(record.levelno == logging.ERROR for record in caplog.records)
        assert self._checkouts(root) == []
        assert not (root / "hscaffold.lock").exists()
        assert not PackStore(root).holds(PackKind.RULE, "team")

    def test_a_base_pinned_only_under_another_kind_is_refused(self, pack_of: PackOf, tmp_path: Path) -> None:
        base = pack_of("agent", "base", "1.4.0", None)
        extension = pack_of("rule", "team", "1.0.0", EXTENDS)
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        self._install(packs, PackKind.AGENT, base, "1.4.0", "base")
        with pytest.raises(SEPackSourceBaseError):
            run(packs.preview(PackKind.RULE, extension.url, "1.0.0"))
        assert self._checkouts(root) == []

    @pytest.mark.parametrize("version", ["0.9.0", "2.0.0"])
    def test_a_base_pinned_outside_the_range_is_refused_and_leaves_the_lock_as_it_was(
        self, pack_of: PackOf, tmp_path: Path, version: str
    ) -> None:
        base = pack_of("rule", "base", version, None)
        extension = pack_of("rule", "team", "1.0.0", EXTENDS)
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        self._install(packs, PackKind.RULE, base, version, "base")
        before = (root / "hscaffold.lock").read_bytes()
        with pytest.raises(SEPackSourceBaseError):
            run(packs.preview(PackKind.RULE, extension.url, "1.0.0"))
        assert self._checkouts(root) == []
        assert (root / "hscaffold.lock").read_bytes() == before
        assert not PackStore(root).holds(PackKind.RULE, "team")

    def test_a_pack_that_extends_nothing_has_no_base(self, pack_of: PackOf, tmp_path: Path) -> None:
        source = pack_of("rule", "team", "1.0.0", None)
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        preview = run(packs.preview(PackKind.RULE, source.url, "1.0.0"))
        assert preview.pin.base is None
        assert packs.install(preview, trusted_name="team").base is None
        assert "base" not in self._locked(root)["team"]
