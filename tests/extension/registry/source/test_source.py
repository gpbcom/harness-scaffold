from __future__ import annotations

# Standard library imports
import logging
import os
import sys
from asyncio import run
from pathlib import Path
from typing import Callable, Dict, List, Optional

# Third-party imports
import pytest
import yaml

# First-party imports
from hscaffold.extension.registry.source.exception import (
    SEPackSourceCredentialError,
    SEPackSourceEngineRangeError,
    SEPackSourceIndexMissingError,
    SEPackSourceIndexNameError,
    SEPackSourceIndexUnsignedError,
    SEPackSourceLockError,
    SEPackSourceManifestError,
    SEPackSourceNotNeutralError,
    SEPackSourceReadError,
    SEPackSourceSignatureError,
    SEPackSourceUnsignedError,
    SEPackSourceWithdrawnError,
    SEPackSourceWriteError,
)
from hscaffold.extension.registry.source.lock.lock import PackLockFile
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.extension.registry.source.store.store import PackStore
from hscaffold.model.core.config.harness.pack.index.index import PackIndexConfig
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from tests.extension.registry.source.local_source import LocalSource

ENGINE = "0.5.0"
RANGE = ">=0.4,<0.6"
HOMEPAGE = "https://example.invalid/demo"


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

    def _pack(
        self, local_source: Callable[[str], LocalSource], folder: str, name: str = "demo", extra: str = ""
    ) -> LocalSource:
        source = local_source(folder).with_file("rules/one.md", f"{folder}\n")
        return self._tag_manifest(source, "1.0.0", name, extra)

    def _tag_manifest(self, source: LocalSource, version: str, name: str = "demo", extra: str = "") -> LocalSource:
        manifest = f"kind: rule\nname: {name}\nengine: '{RANGE}'\n{extra}"
        return source.with_file(LocalSource.MANIFEST, manifest).tag(version)

    def _entry(self, name: str, source: str, withdrawn: Optional[str] = None) -> Dict[str, str]:
        entry = {"name": name, "kind": "rule", "source": source, "owner": "team"}
        if withdrawn:
            entry["withdrawn"] = withdrawn
        return entry

    def _index(
        self,
        local_source: Callable[[str], LocalSource],
        folder: str,
        entries: List[Dict[str, str]],
        signing: str = "trusted",
    ) -> PackIndexConfig:
        index = local_source(folder).with_file("hscaffold-index.yaml", yaml.safe_dump({"packs": entries}))
        index.tag("1.0.0", signing)
        return PackIndexConfig(url=index.url, tag="1.0.0")

    def _locked(self, root: Path) -> Dict[str, str]:
        return yaml.safe_load((root / "hscaffold.lock").read_text(encoding="utf-8"))["packs"][0]

    def _assert_no_checkout_left(self, root: Path) -> None:
        names = [item.name for item in (root / ".hscaffold").glob("*")]
        assert [name for name in names if name.startswith(("pack-", "index-"))] == []

    def _assert_nothing_written(self, root: Path) -> None:
        self._assert_no_checkout_left(root)
        assert not (root / "hscaffold.lock").exists()
        assert not PackStore(root).holds(PackKind.RULE, "demo")

    def test_no_lock_gives_no_pins(self, tmp_path: Path) -> None:
        assert PackSource(tmp_path, engine_version=ENGINE).pinned() == []

    def test_removing_a_pack_that_is_not_pinned_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEPackSourceLockError):
            PackSource(tmp_path, engine_version=ENGINE).remove(PackKind.RULE, "demo")

    def test_a_signed_pack_is_previewed_installed_stored_pinned_and_listed(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source)
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        preview = run(packs.preview(PackKind.RULE, source.url, "1.0.0"))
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
        assert PackStore(root).hash_of(folder) == pin.hash
        assert packs.pinned() == [pin]
        assert PackLockFile().read(root).packs == [pin]
        assert self._pack_folders(root) == []

    def test_the_preview_lists_the_pack_and_writes_nothing_before_install(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source)
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        preview = run(packs.preview(PackKind.RULE, source.url, "1.0.0"))
        assert (preview.pin.name, preview.pin.kind) == ("demo", PackKind.RULE)
        assert (preview.pin.version, preview.pin.source) == ("1.0.0", source.url)
        assert "rules/one.md" in preview.files
        assert LocalSource.MANIFEST in preview.files
        assert sorted(item.name for item in root.iterdir()) == [".hscaffold"]
        assert self._pack_folders(root) == [preview.checkout.name]
        assert not (root / "hscaffold.lock").exists()
        assert not PackStore(root).holds(PackKind.RULE, "demo")

    @pytest.mark.skipif(sys.platform == "win32", reason="Git for Windows writes a link as a plain text file.")
    def test_a_symbolic_link_out_of_the_checkout_is_refused_at_preview(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        secret = tmp_path / "secret.txt"
        secret.write_text("secret", encoding="utf-8")
        source = self._source(local_source).with_link("rules/readme.md", str(secret))
        source.tag("1.0.1")
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        with pytest.raises(SEPackSourceReadError) as raised:
            run(packs.preview(PackKind.RULE, source.url, "1.0.1"))
        assert "rules/readme.md" in raised.value.cause
        assert packs.pinned() == []
        assert not (root / "hscaffold.lock").exists()
        assert not PackStore(root).holds(PackKind.RULE, "demo")

    def test_discard_removes_the_temporary_folder_and_nothing_else(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source)
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        preview = run(packs.preview(PackKind.RULE, source.url, "1.0.0"))
        packs.discard(preview)
        assert not preview.checkout.exists()
        assert self._pack_folders(root) == []
        assert packs.pinned() == []
        assert not PackStore(root).holds(PackKind.RULE, "demo")

    def test_a_bad_signature_is_named_and_nothing_is_installed(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source, signing="untrusted")
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        with pytest.raises(SEPackSourceSignatureError) as raised:
            run(packs.preview(PackKind.RULE, source.url, "1.0.0"))
        assert "1.0.0" in raised.value.cause
        assert self._pack_folders(root) == []
        assert packs.pinned() == []
        assert not PackStore(root).holds(PackKind.RULE, "demo")

    @pytest.mark.parametrize("trusted_name", [None, "other"])
    def test_an_unsigned_pack_is_refused_unless_confirmed_by_name(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path, trusted_name: Optional[str]
    ) -> None:
        source = self._source(local_source, signing="none")
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        preview = run(packs.preview(PackKind.RULE, source.url, "1.0.0"))
        assert preview.pin.signature == PackPin.UNSIGNED
        with pytest.raises(SEPackSourceUnsignedError) as raised:
            packs.install(preview, trusted_name)
        assert "demo" in raised.value.cause
        assert packs.pinned() == []
        assert not PackStore(root).holds(PackKind.RULE, "demo")
        assert self._pack_folders(root) == []

    def test_an_unsigned_pack_confirmed_by_name_is_installed_as_unsigned(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source, signing="none")
        packs = PackSource(tmp_path / "project", engine_version=ENGINE)
        preview = run(packs.preview(PackKind.RULE, source.url, "1.0.0"))
        pin = packs.install(preview, trusted_name="demo")
        assert pin.signature == "unsigned"
        assert not pin.signed
        assert packs.pinned() == [pin]

    def test_an_engine_out_of_range_is_refused_with_the_range_and_the_version(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source, engine="<0.3")
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        with pytest.raises(SEPackSourceEngineRangeError) as raised:
            run(packs.preview(PackKind.RULE, source.url, "1.0.0"))
        assert "<0.3" in str(raised.value)
        assert ENGINE in str(raised.value)
        assert self._pack_folders(root) == []
        assert packs.pinned() == []

    def test_a_manifest_of_another_kind_is_refused(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source)
        root = tmp_path / "project"
        with pytest.raises(SEPackSourceManifestError):
            run(PackSource(root, engine_version=ENGINE).preview(PackKind.AGENT, source.url, "1.0.0"))
        assert self._pack_folders(root) == []

    def test_a_workflow_pack_naming_a_tool_is_refused(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source, kind="workflow").with_file("workflow.yaml", "steps:\n  - run: claude\n")
        source.tag("1.0.1")
        root = tmp_path / "project"
        with pytest.raises(SEPackSourceNotNeutralError):
            run(PackSource(root, engine_version=ENGINE).preview(PackKind.WORKFLOW, source.url, "1.0.1"))
        assert self._pack_folders(root) == []

    def test_a_rule_pack_naming_a_tool_is_not_refused(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source).with_file("rules/two.md", "Ask claude.\n")
        source.tag("1.0.1")
        preview = run(
            PackSource(tmp_path / "project", engine_version=ENGINE).preview(PackKind.RULE, source.url, "1.0.1")
        )
        assert "rules/two.md" in preview.files

    def test_with_no_version_the_newest_fitting_tag_is_pinned(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source, tags=["1.0.0", "1.9.0", "1.10.0"])
        pack = PackSource(tmp_path / "project", engine_version=ENGINE)
        preview = run(pack.preview(PackKind.RULE, source.url))
        assert preview.pin.version == "1.10.0"
        assert preview.pin.version != "latest"

    def test_with_no_version_a_newer_tag_that_does_not_fit_is_skipped(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source, tags=["1.0.0"])
        source.with_manifest("rule", "demo", "<0.3").tag("1.1.0")
        preview = run(PackSource(tmp_path / "project", engine_version=ENGINE).preview(PackKind.RULE, source.url))
        assert preview.pin.version == "1.0.0"

    def test_with_no_version_and_no_fitting_tag_is_refused(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source, engine="<0.3")
        root = tmp_path / "project"
        with pytest.raises(SEPackSourceEngineRangeError):
            run(PackSource(root, engine_version=ENGINE).preview(PackKind.RULE, source.url))
        assert self._pack_folders(root) == []

    def test_two_installs_of_one_pin_in_two_roots_give_the_same_hash(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source)
        pins = []
        for name in ("first", "second"):
            packs = PackSource(tmp_path / name, engine_version=ENGINE)
            pins.append(packs.install(run(packs.preview(PackKind.RULE, source.url, "1.0.0"))))
        assert pins[0].hash == pins[1].hash
        assert (
            PackLockFile().read(tmp_path / "first").packs[0].hash
            == PackLockFile().read(tmp_path / "second").packs[0].hash
        )

    def test_going_back_to_the_previous_version_restores_its_bytes_and_hash(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source)
        source.with_file("rules/one.md", "two\n").tag("1.1.0")
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        first = packs.install(run(packs.preview(PackKind.RULE, source.url, "1.0.0")))
        second = packs.install(run(packs.preview(PackKind.RULE, source.url, "1.1.0")))
        assert second.previous == "1.0.0"
        assert second.hash != first.hash
        back = packs.install(run(packs.preview(PackKind.RULE, source.url, "1.0.0")))
        folder = PackStore(root).folder(PackKind.RULE, "demo")
        assert (folder / "rules" / "one.md").read_bytes() == b"one\n"
        assert back.hash == first.hash
        assert back.version == "1.0.0"
        assert back.previous == "1.1.0"
        assert packs.pinned() == [back]

    def test_a_failed_write_leaves_the_lock_listing_only_what_is_in_the_store(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source)
        source.with_file("rules/one.md", "two\n").tag("1.1.0")
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        first = packs.install(run(packs.preview(PackKind.RULE, source.url, "1.0.0")))
        preview = run(packs.preview(PackKind.RULE, source.url, "1.1.0"))
        wrong = preview.pin.model_copy(update={"hash": "sha256:" + "0" * 64})
        with pytest.raises(SEPackSourceWriteError):
            packs.install(preview.model_copy(update={"pin": wrong}))
        assert packs.pinned() == [first]
        folder = PackStore(root).folder(PackKind.RULE, "demo")
        assert (folder / "rules" / "one.md").read_bytes() == b"one\n"
        assert self._pack_folders(root) == []

    def test_a_failed_first_write_leaves_nothing_in_the_store(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source)
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        preview = run(packs.preview(PackKind.RULE, source.url, "1.0.0"))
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
    def test_a_source_holding_a_credential_is_refused_and_never_quoted(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, url: str
    ) -> None:
        caplog.set_level(logging.DEBUG)
        root = tmp_path / "project"
        with pytest.raises(SEPackSourceCredentialError) as raised:
            run(PackSource(root, engine_version=ENGINE).preview(PackKind.RULE, url))
        assert "token" not in str(raised.value)
        assert "token" not in caplog.text
        assert not (root / ".hscaffold").exists()

    def test_pinned_lists_the_pins_sorted_by_kind_then_name(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        packs = PackSource(tmp_path / "project", engine_version=ENGINE)
        for kind, name in (("rule", "b"), ("agent", "z"), ("rule", "a")):
            source = local_source(f"{kind}-{name}").with_manifest(kind, name, RANGE).with_file("x.md", name)
            source.tag("1.0.0")
            packs.install(run(packs.preview(PackKind(kind), source.url, "1.0.0")))
        assert [(pin.kind.value, pin.name) for pin in packs.pinned()] == [("agent", "z"), ("rule", "a"), ("rule", "b")]

    def test_remove_deletes_the_pack_and_its_pin_and_returns_the_pin(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source)
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        pin = packs.install(run(packs.preview(PackKind.RULE, source.url, "1.0.0")))
        other = PackStore(root).folder(PackKind.RULE, "unlisted")
        other.mkdir(parents=True)
        (other / "keep.md").write_bytes(b"keep\n")
        assert packs.remove(PackKind.RULE, "demo") == pin
        assert packs.pinned() == []
        assert not PackStore(root).holds(PackKind.RULE, "demo")
        assert (other / "keep.md").read_bytes() == b"keep\n"

    def test_a_store_whose_hash_differs_from_the_lock_is_refused_and_named(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._source(local_source)
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        packs.install(run(packs.preview(PackKind.RULE, source.url, "1.0.0")))
        (PackStore(root).folder(PackKind.RULE, "demo") / "rules" / "one.md").write_bytes(b"changed\n")
        with pytest.raises(SEPackSourceLockError) as raised:
            packs.pinned()
        assert "demo" in raised.value.cause
        assert "hash" in raised.value.cause

    def test_a_name_is_resolved_from_the_first_index_that_holds_it_and_the_lock_records_the_index(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        winner = self._pack(local_source, "winner", extra="licence: MIT\n")
        loser = self._pack(local_source, "loser")
        first = self._index(local_source, "first-index", [self._entry("demo", winner.url)])
        second = self._index(local_source, "second-index", [self._entry("demo", loser.url)])
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        preview = run(packs.preview(PackKind.RULE, "demo", indexes=[first, second]))
        assert preview.pin.source == winner.url
        assert preview.pin.index == f"{first.url}@1.0.0"
        assert f"index: {first.reference}" in preview.terms()
        pin = packs.install(preview)
        locked = self._locked(root)
        assert (locked["source"], locked["index"], locked["licence"]) == (winner.url, first.reference, "MIT")
        assert packs.pinned() == [pin]
        self._assert_no_checkout_left(root)

    def test_a_name_only_in_the_second_index_is_resolved_there(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        other = self._pack(local_source, "other", name="other")
        pack = self._pack(local_source, "pack")
        first = self._index(local_source, "first-index", [self._entry("other", other.url)])
        second = self._index(local_source, "second-index", [self._entry("demo", pack.url)])
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        preview = run(packs.preview(PackKind.RULE, "demo", "1.0.0", indexes=[first, second]))
        assert preview.pin.source == pack.url
        assert preview.pin.index == second.reference

    def test_the_url_of_the_pinned_pack_keeps_the_index_of_the_pin(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        pack = self._pack(local_source, "pack")
        index = self._index(local_source, "first-index", [self._entry("demo", pack.url)])
        packs = PackSource(tmp_path / "project", engine_version=ENGINE)
        packs.install(run(packs.preview(PackKind.RULE, "demo", indexes=[index])))
        assert run(packs.preview(PackKind.RULE, pack.url)).pin.index == index.reference

    @pytest.mark.parametrize("indexes", [None, []])
    def test_a_name_with_no_index_is_refused_and_writes_nothing(
        self, tmp_path: Path, indexes: Optional[List[PackIndexConfig]]
    ) -> None:
        root = tmp_path / "project"
        with pytest.raises(SEPackSourceIndexMissingError) as raised:
            run(PackSource(root, engine_version=ENGINE).preview(PackKind.RULE, "demo", indexes=indexes))
        assert "packs.index" in raised.value.cause
        self._assert_nothing_written(root)

    def test_a_name_that_no_index_holds_is_refused_and_writes_nothing(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        other = self._pack(local_source, "other", name="other")
        index = self._index(local_source, "first-index", [self._entry("other", other.url)])
        root = tmp_path / "project"
        with pytest.raises(SEPackSourceIndexNameError):
            run(PackSource(root, engine_version=ENGINE).preview(PackKind.RULE, "demo", indexes=[index]))
        self._assert_nothing_written(root)

    @pytest.mark.parametrize("signing", ["none", "untrusted"])
    def test_an_index_that_does_not_verify_is_refused_and_writes_nothing(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path, signing: str
    ) -> None:
        pack = self._pack(local_source, "pack")
        index = self._index(local_source, "first-index", [self._entry("demo", pack.url)], signing)
        root = tmp_path / "project"
        with pytest.raises(SEPackSourceIndexUnsignedError):
            run(PackSource(root, engine_version=ENGINE).preview(PackKind.RULE, "demo", indexes=[index]))
        self._assert_nothing_written(root)

    def test_a_withdrawn_entry_is_refused_with_its_reason_and_writes_nothing(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        pack = self._pack(local_source, "pack")
        entry = self._entry("demo", pack.url, withdrawn="It deletes files.")
        index = self._index(local_source, "first-index", [entry])
        root = tmp_path / "project"
        with pytest.raises(SEPackSourceWithdrawnError) as raised:
            run(PackSource(root, engine_version=ENGINE).preview(PackKind.RULE, "demo", indexes=[index]))
        assert "It deletes files." in raised.value.cause
        self._assert_nothing_written(root)

    def test_an_entry_whose_manifest_names_another_pack_is_refused(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        pack = self._pack(local_source, "pack", name="other")
        index = self._index(local_source, "first-index", [self._entry("demo", pack.url)])
        root = tmp_path / "project"
        with pytest.raises(SEPackSourceManifestError):
            run(PackSource(root, engine_version=ENGINE).preview(PackKind.RULE, "demo", indexes=[index]))
        self._assert_nothing_written(root)
        assert not PackStore(root).holds(PackKind.RULE, "other")

    @pytest.mark.parametrize(
        ("source", "expected"),
        [
            ("team-rules", True),
            (" team-rules ", True),
            ("file:///srv/team-rules", False),
            ("./team-rules", False),
            ("packs/team-rules", False),
            ("packs\\team-rules", False),
            ("host:team-rules", False),
            ("team.rules", False),
        ],
    )
    def test_a_name_is_told_apart_from_a_source(self, tmp_path: Path, source: str, expected: bool) -> None:
        assert PackSource(tmp_path, engine_version=ENGINE).is_name(source) is expected

    def test_an_existing_folder_of_the_root_is_a_source_and_not_a_name(self, tmp_path: Path) -> None:
        (tmp_path / "team-rules").mkdir()
        assert not PackSource(tmp_path, engine_version=ENGINE).is_name("team-rules")

    def test_the_licence_and_homepage_of_a_pack_are_shown_with_its_source_and_locked(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._pack(local_source, "pack", extra=f"licence: MIT\nhomepage: {HOMEPAGE}\n")
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        preview = run(packs.preview(PackKind.RULE, source.url, "1.0.0"))
        assert (preview.pin.licence, preview.homepage) == ("MIT", HOMEPAGE)
        assert (preview.licence_changed, preview.previous_licence) == (False, None)
        for line in (f"source: {source.url}", "licence: MIT", f"homepage: {HOMEPAGE}"):
            assert line in preview.terms()
        assert packs.install(preview).licence == "MIT"
        assert self._locked(root)["licence"] == "MIT"

    def test_a_pack_with_no_licence_is_shown_as_not_stated_and_locked_without_one(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._pack(local_source, "pack")
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        preview = run(packs.preview(PackKind.RULE, source.url, "1.0.0"))
        assert preview.pin.licence is None
        assert "licence: not stated" in preview.terms()
        packs.install(preview)
        assert "licence" not in self._locked(root)
        assert "index" not in self._locked(root)

    @pytest.mark.parametrize(
        ("new_licence", "changed", "previous"),
        [("Apache-2.0", True, "MIT"), ("MIT", False, None)],
    )
    def test_a_licence_that_differs_from_the_pinned_one_is_reported_in_the_preview(
        self,
        local_source: Callable[[str], LocalSource],
        tmp_path: Path,
        new_licence: str,
        changed: bool,
        previous: Optional[str],
    ) -> None:
        source = self._pack(local_source, "pack", extra="licence: MIT\n")
        self._tag_manifest(source, "1.1.0", extra=f"licence: {new_licence}\n")
        packs = PackSource(tmp_path / "project", engine_version=ENGINE)
        packs.install(run(packs.preview(PackKind.RULE, source.url, "1.0.0")))
        preview = run(packs.preview(PackKind.RULE, source.url, "1.1.0"))
        assert (preview.licence_changed, preview.previous_licence) == (changed, previous)
        assert ("licence changed: MIT -> Apache-2.0" in preview.terms()) is changed

    def test_a_named_pack_is_fetched_with_the_persons_git_configuration_and_no_credential_is_stored(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        pack = self._pack(local_source, "pack")
        address = "https://example.invalid/team/demo"
        with Path(os.environ["GIT_CONFIG_GLOBAL"]).open("a", encoding="utf-8") as configuration:
            configuration.write(f'[url "{pack.url}"]\n\tinsteadOf = {address}\n')
        index = self._index(local_source, "first-index", [self._entry("demo", address)])
        root = tmp_path / "project"
        packs = PackSource(root, engine_version=ENGINE)
        pin = packs.install(run(packs.preview(PackKind.RULE, "demo", indexes=[index])))
        assert pin.source == address
        assert self._locked(root)["source"] == address

    def test_a_source_holding_a_password_is_still_refused_beside_indexes(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        pack = self._pack(local_source, "pack")
        index = self._index(local_source, "first-index", [self._entry("demo", pack.url)])
        root = tmp_path / "project"
        with pytest.raises(SEPackSourceCredentialError):
            run(
                PackSource(root, engine_version=ENGINE).preview(
                    PackKind.RULE, "https://user:token@example.invalid/x", indexes=[index]
                )
            )
        self._assert_nothing_written(root)
