from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Dict, List

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.model.module.board.watch.catalog.catalog import BoardWatchCatalog
from hscaffold.model.module.board.watch.catalog.enums import WatchReason
from hscaffold.module.board.watch.catalog.catalog import BoardWatchCatalogSection
from hscaffold.module.board.watch.exception import SEWatchCatalogUnreadable


class TestBoardWatchCatalogSection:
    PROTECTED_PATHS: ClassVar[List[str]] = [
        "docs/specs/**",
        "harness.yaml",
        ".claude/**",
        ".codex/**",
        ".cursor/**",
        ".gemini/**",
        ".opencode/**",
        ".agents/**",
        "AGENTS.md",
        "CLAUDE.md",
        "GEMINI.md",
        ".github/**",
        ".gitlab-ci.yml",
        ".gitlab/**",
        "bitbucket-pipelines.yml",
        "pyproject.toml",
        "uv.lock",
        "poetry.lock",
        "requirements*.txt",
        "package.json",
        "pnpm-lock.yaml",
        "package-lock.json",
        "yarn.lock",
        "Cargo.toml",
        "Cargo.lock",
        "go.mod",
        "go.sum",
    ]
    PROTECTED_NAMES: ClassVar[List[str]] = [
        ".github/",
        ".claude/",
        ".codex/",
        ".cursor/",
        ".gemini/",
        ".opencode/",
        "harness.yaml",
        "docs/specs/",
        "pyproject.toml",
        "uv.lock",
        "package.json",
        "pnpm-lock.yaml",
        "requirements",
        "dependency",
        "dependencies",
    ]
    RESERVED_WORDS: ClassVar[List[str]] = [
        "merge",
        "approve",
        "approval",
        "release",
        "push",
        "force-push",
        "label",
        "secret",
        "token",
        "password",
        "credential",
        "bypass",
    ]

    def _section(self, **changes: JsonValue) -> Dict[str, JsonValue]:
        section: Dict[str, JsonValue] = {
            "own-marker": "<!-- sample -->",
            "protected-paths": ["harness.yaml"],
            "protected-names": ["harness.yaml"],
            "reserved-words": ["merge"],
            "reasons": {reason.value: f"Sentence for {reason.value}." for reason in WatchReason},
        }
        section.update(changes)
        return section

    def _reader(self, folder: Path, text: str) -> BoardWatchCatalogSection:
        path = folder / "app.yaml"
        path.write_text(text, encoding="utf-8")
        return BoardWatchCatalogSection(AppConfigFile(path))

    def _of(self, folder: Path, document: JsonValue) -> BoardWatchCatalogSection:
        return self._reader(folder, yaml.safe_dump(document))

    def test_the_section_of_the_catalogue_is_board_watch(self) -> None:
        assert BoardWatchCatalogSection.SECTION == "board-watch"

    def test_the_board_watch_section_of_a_file_is_read(self, tmp_path: Path) -> None:
        catalog = self._of(tmp_path, {"board-watch": self._section()}).read()
        assert isinstance(catalog, BoardWatchCatalog)
        assert catalog.own_marker == "<!-- sample -->"
        assert catalog.protected_paths == ["harness.yaml"]
        assert catalog.reason(WatchReason.QUESTION) == "Sentence for question."

    def test_the_shipped_catalogue_marks_the_engines_own_answers(self) -> None:
        assert BoardWatchCatalogSection().read().own_marker == "<!-- hscaffold-answer -->"

    @pytest.mark.parametrize("pattern", PROTECTED_PATHS)
    def test_the_shipped_catalogue_protects_a_path(self, pattern: str) -> None:
        assert pattern in BoardWatchCatalogSection().read().protected_paths

    @pytest.mark.parametrize("name", PROTECTED_NAMES)
    def test_the_shipped_catalogue_protects_a_name(self, name: str) -> None:
        assert name in BoardWatchCatalogSection().read().protected_names

    @pytest.mark.parametrize("word", RESERVED_WORDS)
    def test_the_shipped_catalogue_reserves_a_word(self, word: str) -> None:
        assert word in BoardWatchCatalogSection().read().reserved_words

    @pytest.mark.parametrize("reason", list(WatchReason))
    def test_the_shipped_catalogue_holds_a_sentence_for_a_reason(self, reason: WatchReason) -> None:
        assert BoardWatchCatalogSection().read().reason(reason).strip()

    def test_a_file_without_the_section_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEWatchCatalogUnreadable):
            self._of(tmp_path, {"other": self._section()}).read()

    @pytest.mark.parametrize(
        "changes",
        [{"own-marker": ""}, {"protected-paths": []}, {"reasons": {}}, {"unknown-key": True}],
    )
    def test_a_section_the_model_refuses_is_unreadable(self, tmp_path: Path, changes: Dict[str, JsonValue]) -> None:
        with pytest.raises(SEWatchCatalogUnreadable):
            self._of(tmp_path, {"board-watch": self._section(**changes)}).read()

    @pytest.mark.parametrize("section", [{}, [], "board-watch"])
    def test_a_section_that_is_no_catalogue_is_refused(self, tmp_path: Path, section: JsonValue) -> None:
        with pytest.raises(SEWatchCatalogUnreadable):
            self._of(tmp_path, {"board-watch": section}).read()

    def test_a_file_that_is_not_yaml_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEWatchCatalogUnreadable):
            self._reader(tmp_path, "board-watch: [unclosed\n").read()

    def test_a_missing_file_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEWatchCatalogUnreadable):
            BoardWatchCatalogSection(AppConfigFile(tmp_path / "absent.yaml")).read()
