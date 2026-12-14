from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import Callable, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.registry.source.enums import PackKind
from hscaffold.model.registry.source.pin.pin import PackPin
from hscaffold.registry.source.digest.digest import ContentDigest
from hscaffold.registry.source.exception import (
    SEPackSourceCredentialError,
    SEPackSourceEngineRangeError,
    SEPackSourceLockError,
    SEPackSourceManifestError,
    SEPackSourceNotNeutralError,
    SEPackSourceReadError,
    SEPackSourceSignatureError,
    SEPackSourceUnsignedError,
    SEPackSourceWriteError,
)
from hscaffold.registry.source.lock.file import PackLockFile
from hscaffold.registry.source.source import PackSource
from hscaffold.registry.source.store.store import PackStore
from tests.registry.source.local_source import LocalSource

ENGINE = "0.5.0"
RANGE = ">=0.4,<0.6"


class TestPackSource:
    def _source(
        self,
        local_source: Callable[[str], LocalSource],
        kind: str = "rule",
        signing: str = "trusted",
        tags: Optional[List[str]] = None,
        engine: str = RANGE,
    ) -> LocalSource:
        source = local_source("pack").with_manifest(kind, "demo", engine).with_file("rules/one.md", "one\n")
        for tag in tags or ["1.0.0"]:
            source.tag(tag, signing)
        return source

    def _pack_folders(self, root: Path) -> List[str]:
        temporary = root / ".hscaffold"
        if not temporary.exists():
            return []
        return sorted(item.name for item in temporary.iterdir() if item.name.startswith("pack-"))

    def test_no_lock_gives_no_pins(self, tmp_path: Path) -> None:
        assert PackSource(tmp_path, engine_version=ENGINE).pinned() == []

    def test_removing_a_pack_that_is_not_pinned_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEPackSourceLockError):
            PackSource(tmp_path, engine_version=ENGINE).remove(PackKind.RULE, "demo")

    async def test_a_signed_pack_is_previewed_installed_stored_pinned_and_listed(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source)
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        preview = await packs.preview(PackKind.RULE, source.url, "1.0.0")
        pin = packs.install(preview)
        assert pin.kind == PackKind.RULE
        assert pin.name == "demo"
        assert pin.source == source.url
        assert pin.version == "1.0.0"
        assert pin.engine == RANGE
        assert pin.signature == f"ssh:{source.trusted_fingerprint}"
        assert pin.signed
        assert pin.hash.startswith("sha256:")
        assert pin.previous is None
        folder = PackStore(root).folder(PackKind.RULE, "demo")
        assert (folder / "rules" / "one.md").read_bytes() == b"one\n"
        assert ContentDigest().hash_of(folder) == pin.hash
        assert packs.pinned() == [pin]
        assert PackLockFile().read(root).packs == [pin]
        assert self._pack_folders(root) == []

    async def test_the_preview_lists_the_pack_and_writes_nothing_before_install(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source)
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        preview = await packs.preview(PackKind.RULE, source.url, "1.0.0")
        assert (preview.pin.name, preview.pin.kind) == ("demo", PackKind.RULE)
        assert (preview.pin.version, preview.pin.source) == ("1.0.0", source.url)
        assert "rules/one.md" in preview.files
        assert LocalSource.MANIFEST in preview.files
        assert sorted(item.name for item in root.iterdir()) == [".hscaffold"]
        assert self._pack_folders(root) == [preview.checkout.name]
        assert not (root / "hscaffold.lock").exists()
        assert not PackStore(root).holds(PackKind.RULE, "demo")

    async def test_a_symbolic_link_out_of_the_checkout_is_refused_at_preview(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        secret = tmp_path / "secret.txt"
        secret.write_text("secret", encoding="utf-8")
        source = self._source(local_source).with_link("rules/readme.md", str(secret))
        source.tag("1.0.1")
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        with pytest.raises(SEPackSourceReadError) as raised:
            await packs.preview(PackKind.RULE, source.url, "1.0.1")
        assert "rules/readme.md" in raised.value.cause
        assert packs.pinned() == []
        assert not (root / "hscaffold.lock").exists()
        assert not PackStore(root).holds(PackKind.RULE, "demo")

    async def test_discard_removes_the_temporary_folder_and_nothing_else(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source)
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        preview = await packs.preview(PackKind.RULE, source.url, "1.0.0")
        packs.discard(preview)
        assert not preview.checkout.exists()
        assert self._pack_folders(root) == []
        assert packs.pinned() == []
        assert not PackStore(root).holds(PackKind.RULE, "demo")

    async def test_a_bad_signature_is_named_and_nothing_is_installed(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source, signing="untrusted")
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        with pytest.raises(SEPackSourceSignatureError) as raised:
            await packs.preview(PackKind.RULE, source.url, "1.0.0")
        assert "1.0.0" in raised.value.cause
        assert self._pack_folders(root) == []
        assert packs.pinned() == []
        assert not PackStore(root).holds(PackKind.RULE, "demo")

    @pytest.mark.parametrize("trusted_name", [None, "other"])
    async def test_an_unsigned_pack_is_refused_unless_confirmed_by_name(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path, trusted_name: Optional[str]
    ) -> None:
        source = self._source(local_source, signing="none")
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        preview = await packs.preview(PackKind.RULE, source.url, "1.0.0")
        assert preview.pin.signature == PackPin.UNSIGNED
        with pytest.raises(SEPackSourceUnsignedError) as raised:
            packs.install(preview, trusted_name)
        assert "demo" in raised.value.cause
        assert packs.pinned() == []
        assert not PackStore(root).holds(PackKind.RULE, "demo")
        assert self._pack_folders(root) == []

    async def test_an_unsigned_pack_confirmed_by_name_is_installed_as_unsigned(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source, signing="none")
        packs = PackSource(tmp_path / "project", engine_version=ENGINE)
        preview = await packs.preview(PackKind.RULE, source.url, "1.0.0")
        pin = packs.install(preview, trusted_name="demo")
        assert pin.signature == "unsigned"
        assert not pin.signed
        assert packs.pinned() == [pin]

    async def test_an_engine_out_of_range_is_refused_with_the_range_and_the_version(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source, engine="<0.3")
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        with pytest.raises(SEPackSourceEngineRangeError) as raised:
            await packs.preview(PackKind.RULE, source.url, "1.0.0")
        assert "<0.3" in str(raised.value)
        assert ENGINE in str(raised.value)
        assert self._pack_folders(root) == []
        assert packs.pinned() == []

    async def test_a_manifest_of_another_kind_is_refused(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source)
        root = tmp_path / "project"
        with pytest.raises(SEPackSourceManifestError):
            await PackSource(root, engine_version=ENGINE).preview(PackKind.AGENT, source.url, "1.0.0")
        assert self._pack_folders(root) == []

    async def test_a_workflow_pack_naming_a_tool_is_refused(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source, kind="workflow").with_file("workflow.yaml", "steps:\n  - run: claude\n")
        source.tag("1.0.1")
        root = tmp_path / "project"
        with pytest.raises(SEPackSourceNotNeutralError):
            await PackSource(root, engine_version=ENGINE).preview(PackKind.WORKFLOW, source.url, "1.0.1")
        assert self._pack_folders(root) == []

    async def test_a_rule_pack_naming_a_tool_is_not_refused(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source).with_file("rules/two.md", "Ask claude.\n")
        source.tag("1.0.1")
        preview = await PackSource(tmp_path / "project", engine_version=ENGINE).preview(
            PackKind.RULE, source.url, "1.0.1"
        )
        assert "rules/two.md" in preview.files

    async def test_with_no_version_the_newest_fitting_tag_is_pinned(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source, tags=["1.0.0", "1.9.0", "1.10.0"])
        pack = PackSource(tmp_path / "project", engine_version=ENGINE)
        preview = await pack.preview(PackKind.RULE, source.url)
        assert preview.pin.version == "1.10.0"
        assert preview.pin.version != "latest"

    async def test_with_no_version_a_newer_tag_that_does_not_fit_is_skipped(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source, tags=["1.0.0"])
        source.with_manifest("rule", "demo", "<0.3").tag("1.1.0")
        preview = await PackSource(tmp_path / "project", engine_version=ENGINE).preview(PackKind.RULE, source.url)
        assert preview.pin.version == "1.0.0"

    async def test_with_no_version_and_no_fitting_tag_is_refused(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source, engine="<0.3")
        root = tmp_path / "project"
        with pytest.raises(SEPackSourceEngineRangeError):
            await PackSource(root, engine_version=ENGINE).preview(PackKind.RULE, source.url)
        assert self._pack_folders(root) == []

    async def test_two_installs_of_one_pin_in_two_roots_give_the_same_hash(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source)
        pins = []
        for name in ("first", "second"):
            packs = PackSource(tmp_path / name, engine_version=ENGINE)
            pins.append(packs.install(await packs.preview(PackKind.RULE, source.url, "1.0.0")))
        assert pins[0].hash == pins[1].hash
        assert (
            PackLockFile().read(tmp_path / "first").packs[0].hash
            == PackLockFile().read(tmp_path / "second").packs[0].hash
        )

    async def test_going_back_to_the_previous_version_restores_its_bytes_and_hash(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source)
        source.with_file("rules/one.md", "two\n").tag("1.1.0")
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        first = packs.install(await packs.preview(PackKind.RULE, source.url, "1.0.0"))
        second = packs.install(await packs.preview(PackKind.RULE, source.url, "1.1.0"))
        assert second.previous == "1.0.0"
        assert second.hash != first.hash
        back = packs.install(await packs.preview(PackKind.RULE, source.url, "1.0.0"))
        folder = PackStore(root).folder(PackKind.RULE, "demo")
        assert (folder / "rules" / "one.md").read_bytes() == b"one\n"
        assert back.hash == first.hash
        assert back.version == "1.0.0"
        assert back.previous == "1.1.0"
        assert packs.pinned() == [back]

    async def test_a_failed_write_leaves_the_lock_listing_only_what_is_in_the_store(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source)
        source.with_file("rules/one.md", "two\n").tag("1.1.0")
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        first = packs.install(await packs.preview(PackKind.RULE, source.url, "1.0.0"))
        preview = await packs.preview(PackKind.RULE, source.url, "1.1.0")
        wrong = preview.pin.model_copy(update={"hash": "sha256:" + "0" * 64})
        with pytest.raises(SEPackSourceWriteError):
            packs.install(preview.model_copy(update={"pin": wrong}))
        assert packs.pinned() == [first]
        folder = PackStore(root).folder(PackKind.RULE, "demo")
        assert (folder / "rules" / "one.md").read_bytes() == b"one\n"
        assert self._pack_folders(root) == []

    async def test_a_failed_first_write_leaves_nothing_in_the_store(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source)
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        preview = await packs.preview(PackKind.RULE, source.url, "1.0.0")
        wrong = preview.pin.model_copy(update={"hash": "sha256:" + "0" * 64})
        with pytest.raises(SEPackSourceWriteError):
            packs.install(preview.model_copy(update={"pin": wrong}))
        assert packs.pinned() == []
        assert not PackStore(root).holds(PackKind.RULE, "demo")
        assert self._pack_folders(root) == []

    @pytest.mark.parametrize(
        "url",
        [
            "https://user:token@example.invalid/x",
            "https://token@example.invalid/x",
            "ssh://user:token@example.invalid/x",
        ],
    )
    async def test_a_source_holding_a_credential_is_refused_and_never_quoted(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, url: str
    ) -> None:
        caplog.set_level(logging.DEBUG)
        root = tmp_path / "project"
        with pytest.raises(SEPackSourceCredentialError) as raised:
            await PackSource(root, engine_version=ENGINE).preview(PackKind.RULE, url)
        assert "token" not in str(raised.value)
        assert "token" not in caplog.text
        assert not (root / ".hscaffold").exists()

    async def test_pinned_lists_the_pins_sorted_by_kind_then_name(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        packs = PackSource(tmp_path / "project", engine_version=ENGINE)
        for kind, name in (("rule", "b"), ("agent", "z"), ("rule", "a")):
            source = local_source(f"{kind}-{name}").with_manifest(kind, name, RANGE).with_file("x.md", name)
            source.tag("1.0.0")
            packs.install(await packs.preview(PackKind(kind), source.url, "1.0.0"))
        assert [(pin.kind.value, pin.name) for pin in packs.pinned()] == [("agent", "z"), ("rule", "a"), ("rule", "b")]

    async def test_remove_deletes_the_pack_and_its_pin_and_returns_the_pin(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source)
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        pin = packs.install(await packs.preview(PackKind.RULE, source.url, "1.0.0"))
        other = PackStore(root).folder(PackKind.RULE, "unlisted")
        other.mkdir(parents=True)
        (other / "keep.md").write_bytes(b"keep\n")
        assert packs.remove(PackKind.RULE, "demo") == pin
        assert packs.pinned() == []
        assert not PackStore(root).holds(PackKind.RULE, "demo")
        assert (other / "keep.md").read_bytes() == b"keep\n"

    async def test_a_store_whose_hash_differs_from_the_lock_is_refused_and_named(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source)
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        packs.install(await packs.preview(PackKind.RULE, source.url, "1.0.0"))
        (PackStore(root).folder(PackKind.RULE, "demo") / "rules" / "one.md").write_bytes(b"changed\n")
        with pytest.raises(SEPackSourceLockError) as raised:
            packs.pinned()
        assert "demo" in raised.value.cause
        assert "hash" in raised.value.cause
