from __future__ import annotations

import hashlib
from pathlib import Path
from typing import List, Optional

import pytest

from hscaffold.model.module.spec.mockup.state.state import ScreenState
from hscaffold.module.spec.mockup.source.source import MockupSources


def a_state(links: List[str], personas: Optional[List[str]] = None) -> ScreenState:
    return ScreenState(
        screen="S-F6-01",
        owner="f06",
        state="default",
        personas=personas or ["U1", "U2"],
        entities=["E-F6-01"],
        links=links,
        devices=["desktop"],
        images="generated",
        page="docs/screens/s-f6-01-list.md",
        line=3,
    )


LINKS = [
    "docs/entities/e-f6-01-invoice.md",
    "docs/personas/u1-clerk.md",
    "docs/personas/u2-manager.md",
]


def a_root(tmp_path: Path) -> Path:
    for name in ["docs/screens/s-f6-01-list.md", "docs/design/tokens.md", *LINKS]:
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(f"content of {name}\n", encoding="utf-8")
    return tmp_path


class TestMockupSources:
    def test_the_sources_are_the_page_the_entities_and_every_persona(self, tmp_path: Path) -> None:
        root = a_root(tmp_path)
        paths = MockupSources(root).paths(a_state(LINKS), None, None)
        assert paths == sorted(root / name for name in ["docs/screens/s-f6-01-list.md", *LINKS])

    def test_a_persona_set_keeps_only_that_persona_page(self, tmp_path: Path) -> None:
        root = a_root(tmp_path)
        paths = MockupSources(root).paths(a_state(LINKS), "U2", None)
        assert root / "docs/personas/u2-manager.md" in paths
        assert root / "docs/personas/u1-clerk.md" not in paths
        assert root / "docs/entities/e-f6-01-invoice.md" in paths

    def test_the_tokens_are_included_when_given(self, tmp_path: Path) -> None:
        root = a_root(tmp_path)
        paths = MockupSources(root).paths(a_state(LINKS), None, "docs/design/tokens.md")
        assert root / "docs/design/tokens.md" in paths

    def test_the_paths_are_sorted_without_duplicates(self, tmp_path: Path) -> None:
        root = a_root(tmp_path)
        links = [*LINKS, LINKS[0]]
        paths = MockupSources(root).paths(a_state(links), None, "docs/design/tokens.md")
        assert paths == sorted(set(paths))

    def test_the_same_inputs_give_the_same_sha256_value(self, tmp_path: Path) -> None:
        root = a_root(tmp_path)
        sources = MockupSources(root)
        paths = sources.paths(a_state(LINKS), None, None)
        first = sources.fingerprint(paths)
        assert first == sources.fingerprint(paths)
        assert first.startswith("sha256:")
        assert len(first) == len("sha256:") + 64

    def test_the_fingerprint_follows_the_documented_digest(self, tmp_path: Path) -> None:
        root = a_root(tmp_path)
        page = root / "docs/screens/s-f6-01-list.md"
        digest = hashlib.sha256()
        digest.update(b"docs/screens/s-f6-01-list.md\0" + page.read_bytes() + b"\0")
        assert MockupSources(root).fingerprint([page]) == "sha256:" + digest.hexdigest()

    @pytest.mark.parametrize(
        "name",
        ["docs/screens/s-f6-01-list.md", "docs/entities/e-f6-01-invoice.md", "docs/personas/u1-clerk.md"],
    )
    def test_changing_one_byte_of_any_source_changes_it(self, tmp_path: Path, name: str) -> None:
        root = a_root(tmp_path)
        sources = MockupSources(root)
        paths = sources.paths(a_state(LINKS), None, None)
        before = sources.fingerprint(paths)
        target = root / name
        target.write_text(target.read_text(encoding="utf-8") + "x", encoding="utf-8")
        assert sources.fingerprint(paths) != before

    def test_crlf_and_lf_copies_of_a_page_give_the_same_value(self, tmp_path: Path) -> None:
        root = a_root(tmp_path)
        sources = MockupSources(root)
        page = root / "docs/screens/s-f6-01-list.md"
        page.write_bytes(b"one\ntwo\nthree\n")
        lf = sources.fingerprint([page])
        page.write_bytes(b"one\r\ntwo\r\nthree\r\n")
        assert sources.fingerprint([page]) == lf
        page.write_bytes(b"one\rtwo\rthree\r")
        assert sources.fingerprint([page]) == lf

    def test_the_order_of_the_given_paths_does_not_matter(self, tmp_path: Path) -> None:
        root = a_root(tmp_path)
        sources = MockupSources(root)
        paths = sources.paths(a_state(LINKS), None, None)
        assert sources.fingerprint(paths) == sources.fingerprint(list(reversed(paths)))

    def test_a_missing_file_still_has_a_fingerprint_that_differs_from_its_presence(self, tmp_path: Path) -> None:
        root = a_root(tmp_path)
        sources = MockupSources(root)
        page = root / "docs/screens/s-f6-01-list.md"
        present = sources.fingerprint([page])
        page.unlink()
        assert sources.fingerprint([page]).startswith("sha256:")
        assert sources.fingerprint([page]) != present
