from __future__ import annotations

# Standard library imports
import subprocess
from asyncio import run
from logging import DEBUG, getLogger
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.file.tree.tree import FileTree
from hscaffold.extension.registry.source.exception import (
    SEPackSourceIndexError,
    SEPackSourceIndexMissingError,
    SEPackSourceIndexNameError,
    SEPackSourceIndexUnsignedError,
    SEPackSourceSignatureError,
    SEPackSourceUnreachableError,
    SEPackSourceWithdrawnError,
)
from hscaffold.extension.registry.source.index.index import PackIndexFile
from hscaffold.extension.registry.source.repository.repository import PackRepository
from hscaffold.model.core.config.harness.pack.index.index import PackIndexConfig
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.index.index import PackIndex
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from tests.extension.registry.source.local_source import LocalSource


class TestPackIndexFile:
    FILE: str = "hscaffold-index.yaml"
    REASON: str = "The author found a harmful rule."
    PACK_URL: str = "https://packs.example.invalid/demo.git"

    def _entry(self, name: str, kind: str = "rule", source: str = PACK_URL, withdrawn: Optional[str] = None) -> str:
        lines = [
            f"  - name: {name}",
            f"    kind: {kind}",
            f"    source: {source}",
            "    owner: Pack Author",
            "    licence: MIT",
            "    homepage: https://packs.example.invalid/demo",
        ]
        if withdrawn is not None:
            lines.append(f"    withdrawn: {withdrawn}")
        return "\n".join(lines) + "\n"

    def _text(self, *entries: str) -> str:
        return "packs:\n" + "".join(entries)

    def _index(
        self, local_source: Callable[[str], LocalSource], name: str, text: str, signing: str = "trusted"
    ) -> LocalSource:
        return local_source(name).with_file(self.FILE, text).tag("v1", signing)

    def _config(self, source: LocalSource, tag: str = "v1") -> PackIndexConfig:
        return PackIndexConfig(url=source.url, tag=tag)

    def _root(self, tmp_path: Path) -> Path:
        root = tmp_path / "project"
        root.mkdir(exist_ok=True)
        return root

    def _file(self, tmp_path: Path) -> PackIndexFile:
        return PackIndexFile(self._root(tmp_path))

    def _without_git(self, tmp_path: Path) -> PackIndexFile:
        return PackIndexFile(self._root(tmp_path), PackRepository(executable="no-such-git"))

    def _absent(self, tmp_path: Path) -> PackIndexConfig:
        return PackIndexConfig(url=(tmp_path / "absent").as_uri(), tag="v1")

    def _leftovers(self, tmp_path: Path) -> List[Path]:
        return list((tmp_path / "project" / ".hscaffold").glob("index-*"))

    def _folder(self, tmp_path: Path, content: Optional[bytes]) -> Path:
        folder = tmp_path / "folder"
        folder.mkdir()
        if content is not None:
            (folder / self.FILE).write_bytes(content)
        return folder

    def _git(self, source: LocalSource, *arguments: str) -> str:
        done = subprocess.run(
            ["git", *arguments], cwd=source.folder, check=True, capture_output=True, text=True, encoding="utf-8"
        )
        return done.stdout

    def _state(self, source: LocalSource) -> Tuple[str, str, Dict[str, bytes]]:
        files = {
            path.relative_to(source.folder).as_posix(): path.read_bytes()
            for path in source.folder.rglob("*")
            if path.is_file() and ".git" not in path.relative_to(source.folder).parts
        }
        return self._git(source, "rev-parse", "HEAD"), self._git(source, "for-each-ref"), files

    def _pin(self, name: str, index: Optional[str], kind: PackKind = PackKind.RULE) -> PackPin:
        return PackPin(
            kind=kind,
            name=name,
            source=self.PACK_URL,
            version="1.0.0",
            engine=">=0.1,<1",
            signature=PackPin.UNSIGNED,
            hash="sha256:" + "0" * 64,
            index=index,
        )

    def test_it_keeps_its_root_and_makes_its_collaborators(self, tmp_path: Path) -> None:
        file = PackIndexFile(tmp_path)

        assert file.root == tmp_path
        assert isinstance(file.repository, PackRepository)
        assert isinstance(file.tree, FileTree)
        assert (PackIndexFile.TEMP_FOLDER, PackIndexFile.TEMP_PREFIX) == (".hscaffold", "index-")

    def test_it_keeps_the_repository_it_is_given(self, tmp_path: Path) -> None:
        repository = PackRepository()

        assert PackIndexFile(tmp_path, repository).repository is repository

    def test_load_reads_the_index_of_a_folder(self, tmp_path: Path) -> None:
        text = self._text(self._entry("first"), self._entry("second", withdrawn=self.REASON))
        folder = self._folder(tmp_path, text.encode("utf-8"))

        index = self._file(tmp_path).load(folder)

        assert isinstance(index, PackIndex)
        assert [entry.name for entry in index.packs] == ["first", "second"]
        assert index.packs[0].source == self.PACK_URL
        assert index.packs[1].withdrawn == self.REASON

    @pytest.mark.parametrize(
        "content",
        [
            None,
            b"packs: [unclosed\n",
            b"\xff\xfe\x00",
            b"- name: demo\n",
            b"just text\n",
            b"packs: demo\n",
            b"packs:\n  - name: Not_Kebab\n",
            b"packs:\n  - name: demo\n    kind: rule\n    source: s\n    owner: o\n    colour: red\n",
            b"packs:\n  - {name: demo, kind: rule, source: s, owner: o}\n"
            b"  - {name: demo, kind: rule, source: s, owner: o}\n",
        ],
        ids=[
            "missing",
            "bad-yaml",
            "not-utf-8",
            "list",
            "scalar",
            "packs-not-a-list",
            "invalid-name",
            "unknown-key",
            "duplicate-name",
        ],
    )
    def test_load_refuses_a_bad_index(self, tmp_path: Path, content: Optional[bytes]) -> None:
        folder = self._folder(tmp_path, content)

        with pytest.raises(SEPackSourceIndexError):
            self._file(tmp_path).load(folder)

    def test_read_returns_the_entries_of_a_signed_index(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._index(local_source, "index-a", self._text(self._entry("demo")))

        index = run(self._file(tmp_path).read(self._config(source)))

        assert [entry.name for entry in index.packs] == ["demo"]
        assert self._leftovers(tmp_path) == []

    def test_read_takes_the_index_at_the_pinned_tag(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._index(local_source, "index-a", self._text(self._entry("old")))
        source.with_file(self.FILE, self._text(self._entry("new"))).tag("v2")

        index = run(self._file(tmp_path).read(self._config(source)))

        assert [entry.name for entry in index.packs] == ["old"]

    @pytest.mark.parametrize("signing", ["none", "untrusted"])
    def test_read_refuses_an_index_that_does_not_verify(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path, signing: str
    ) -> None:
        source = self._index(local_source, "index-a", self._text(self._entry("demo")), signing)

        with pytest.raises(SEPackSourceIndexUnsignedError) as raised:
            run(self._file(tmp_path).read(self._config(source)))

        if signing == "untrusted":
            assert isinstance(raised.value.__cause__, SEPackSourceSignatureError)
        assert self._leftovers(tmp_path) == []

    def test_read_checks_the_signature_before_it_reads_the_file(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._index(local_source, "index-a", "packs: [unclosed\n", "none")

        with pytest.raises(SEPackSourceIndexUnsignedError):
            run(self._file(tmp_path).read(self._config(source)))

    def test_read_refuses_a_signed_index_without_its_file(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = local_source("index-a").with_file("README.md", "An index.\n").tag("v1")

        with pytest.raises(SEPackSourceIndexError):
            run(self._file(tmp_path).read(self._config(source)))

        assert self._leftovers(tmp_path) == []

    def test_read_passes_an_unreachable_index_through(self, tmp_path: Path) -> None:
        with pytest.raises(SEPackSourceUnreachableError):
            run(self._file(tmp_path).read(self._absent(tmp_path)))

        assert self._leftovers(tmp_path) == []

    def test_read_leaves_the_index_repository_unchanged(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._index(local_source, "index-a", self._text(self._entry("demo")))
        before = self._state(source)

        run(self._file(tmp_path).read(self._config(source)))

        assert self._state(source) == before
        assert self._git(source, "status", "--porcelain") == ""

    def test_resolve_finds_a_name_in_the_first_index(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        first = self._index(local_source, "index-a", self._text(self._entry("demo")))

        match = run(self._file(tmp_path).resolve(PackKind.RULE, "demo", [self._config(first)]))

        assert match.entry.name == "demo"
        assert match.entry.source == self.PACK_URL
        assert match.index == f"{first.url}@v1"
        assert self._leftovers(tmp_path) == []

    def test_resolve_finds_a_name_only_the_second_index_holds(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        first = self._index(local_source, "index-a", self._text(self._entry("other")))
        second = self._index(local_source, "index-b", self._text(self._entry("demo")))

        match = run(self._file(tmp_path).resolve(PackKind.RULE, "demo", [self._config(first), self._config(second)]))

        assert match.entry.name == "demo"
        assert match.index == f"{second.url}@v1"
        assert self._leftovers(tmp_path) == []

    def test_resolve_takes_a_name_of_both_indexes_from_the_first(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        first = self._index(local_source, "index-a", self._text(self._entry("demo", source="https://a.invalid/x")))
        second = self._index(local_source, "index-b", self._text(self._entry("demo", source="https://b.invalid/x")))

        match = run(self._file(tmp_path).resolve(PackKind.RULE, "demo", [self._config(first), self._config(second)]))

        assert match.entry.source == "https://a.invalid/x"
        assert match.index == f"{first.url}@v1"

    def test_resolve_reads_no_index_after_the_one_that_holds_the_name(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        first = self._index(local_source, "index-a", self._text(self._entry("demo")))
        indexes = [self._config(first), self._absent(tmp_path)]

        match = run(self._file(tmp_path).resolve(PackKind.RULE, "demo", indexes))

        assert match.index == f"{first.url}@v1"

    def test_resolve_without_an_index_says_how_to_go_on(self, tmp_path: Path) -> None:
        with pytest.raises(SEPackSourceIndexMissingError) as raised:
            run(self._without_git(tmp_path).resolve(PackKind.RULE, "demo", []))

        assert "packs.index" in raised.value.cause
        assert "packs.index" in raised.value.action
        assert "URL" in raised.value.action

    def test_resolve_refuses_a_name_no_index_holds(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        first = self._index(local_source, "index-a", self._text(self._entry("other")))
        second = self._index(local_source, "index-b", self._text(self._entry("another")))

        with pytest.raises(SEPackSourceIndexNameError):
            run(self._file(tmp_path).resolve(PackKind.RULE, "demo", [self._config(first), self._config(second)]))

        assert self._leftovers(tmp_path) == []

    def test_resolve_refuses_a_name_of_another_kind(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        first = self._index(local_source, "index-a", self._text(self._entry("demo", kind="workflow")))

        with pytest.raises(SEPackSourceIndexError):
            run(self._file(tmp_path).resolve(PackKind.RULE, "demo", [self._config(first)]))

    def test_resolve_refuses_a_withdrawn_entry_and_quotes_its_reason(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        first = self._index(local_source, "index-a", self._text(self._entry("demo", withdrawn=self.REASON)))

        with pytest.raises(SEPackSourceWithdrawnError) as raised:
            run(self._file(tmp_path).resolve(PackKind.RULE, "demo", [self._config(first)]))

        assert self.REASON in raised.value.cause
        assert self._leftovers(tmp_path) == []

    @pytest.mark.parametrize("signing", ["none", "untrusted"])
    def test_resolve_stops_at_a_first_index_that_does_not_verify(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path, signing: str
    ) -> None:
        first = self._index(local_source, "index-a", self._text(self._entry("other")), signing)
        second = self._index(local_source, "index-b", self._text(self._entry("demo")))

        with pytest.raises(SEPackSourceIndexUnsignedError):
            run(self._file(tmp_path).resolve(PackKind.RULE, "demo", [self._config(first), self._config(second)]))

        assert self._leftovers(tmp_path) == []

    def test_resolve_logs_neither_a_url_nor_a_source(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        first = self._index(local_source, "index-a", self._text(self._entry("demo")))
        file = PackIndexFile(self._root(tmp_path), logger=getLogger("tests.pack-index"))

        with caplog.at_level(DEBUG, logger="tests.pack-index"):
            run(file.resolve(PackKind.RULE, "demo", [self._config(first)]))

        logged = "\n".join(record.getMessage() for record in caplog.records if record.name == "tests.pack-index")
        assert first.url not in logged
        assert self.PACK_URL not in logged

    def test_withdrawn_returns_the_pins_their_index_has_withdrawn_in_order(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        text = self._text(
            self._entry("first", withdrawn=self.REASON),
            self._entry("kept"),
            self._entry("second", withdrawn=self.REASON),
        )
        source = self._index(local_source, "index-a", text)
        recorded = f"{source.url}@v1"
        pins = [self._pin("second", recorded), self._pin("kept", recorded), self._pin("first", recorded)]

        matches = run(self._file(tmp_path).withdrawn(pins, [self._config(source)]))

        assert [match.entry.name for match in matches] == ["second", "first"]
        assert [match.entry.withdrawn for match in matches] == [self.REASON, self.REASON]
        assert [match.index for match in matches] == [recorded, recorded]
        assert self._leftovers(tmp_path) == []

    def test_withdrawn_reads_the_configured_tag_of_the_recorded_index(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._index(local_source, "index-a", self._text(self._entry("demo")))
        source.with_file(self.FILE, self._text(self._entry("demo", withdrawn=self.REASON))).tag("v2")
        pins = [self._pin("demo", f"{source.url}@v1")]

        matches = run(self._file(tmp_path).withdrawn(pins, [self._config(source, "v2")]))

        assert [match.index for match in matches] == [f"{source.url}@v2"]

    def test_withdrawn_leaves_out_an_entry_of_another_kind(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._index(local_source, "index-a", self._text(self._entry("demo", withdrawn=self.REASON)))
        pins = [self._pin("demo", f"{source.url}@v1", PackKind.WORKFLOW)]

        assert run(self._file(tmp_path).withdrawn(pins, [self._config(source)])) == []

    @pytest.mark.parametrize("index", [None, "https://other.example.invalid/index.git@v1"])
    def test_withdrawn_runs_no_git_for_a_pin_no_configured_index_matches(
        self, tmp_path: Path, index: Optional[str]
    ) -> None:
        pins = [self._pin("demo", index)]

        assert run(self._without_git(tmp_path).withdrawn(pins, [self._absent(tmp_path)])) == []

    def test_withdrawn_without_an_index_returns_nothing(self, tmp_path: Path) -> None:
        pins = [self._pin("demo", "https://other.example.invalid/index.git@v1")]

        assert run(self._without_git(tmp_path).withdrawn(pins, [])) == []

    def test_withdrawn_passes_on_the_refusal_of_an_unsigned_index(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        source = self._index(local_source, "index-a", self._text(self._entry("demo")), "none")
        pins = [self._pin("demo", f"{source.url}@v1")]

        with pytest.raises(SEPackSourceIndexUnsignedError):
            run(self._file(tmp_path).withdrawn(pins, [self._config(source)]))

        assert self._leftovers(tmp_path) == []
