from __future__ import annotations

from typing import List

import pytest

from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.extension.pack.typescript.typescript import TypeScriptPack
from hscaffold.model.extension.pack.merge.enums import MergeKind
from hscaffold.model.extension.pack.merge.file.file import MergeableFile
from hscaffold.module.ticket.start.rule.mergeable.set import MergeableFileSet
from tests.contract.language.pack.fake.stand_in_project_pack import StandInProjectPack


class TestMergeableFileSet:
    @pytest.mark.parametrize("path", ["README.md", "src/a/README.md", "src/a/.graphify", "src/a/.graphify/graph.svg"])
    def test_every_project_files_are_mergeable_with_no_pack(self, path: str) -> None:
        assert MergeableFileSet([], AppConfigFile()).is_mergeable(path)

    @pytest.mark.parametrize("path", ["pyproject.toml", "package.json", "src/a/b.py"])
    def test_other_files_are_not_mergeable_with_no_pack(self, path: str) -> None:
        assert not MergeableFileSet([], AppConfigFile()).is_mergeable(path)

    @pytest.mark.parametrize("path", ["pyproject.toml", "uv.lock"])
    def test_the_python_pack_makes_its_manifest_and_lock_mergeable(self, path: str) -> None:
        assert MergeableFileSet([PythonPack()], AppConfigFile()).is_mergeable(path)

    @pytest.mark.parametrize("path", ["package.json", "pnpm-lock.yaml"])
    def test_the_typescript_pack_makes_its_manifest_and_lock_mergeable(self, path: str) -> None:
        assert MergeableFileSet([TypeScriptPack()], AppConfigFile()).is_mergeable(path)

    def test_the_python_pack_does_not_make_the_typescript_manifest_mergeable(self) -> None:
        assert not MergeableFileSet([PythonPack()], AppConfigFile()).is_mergeable("package.json")

    def test_a_pack_that_declares_nothing_keeps_the_lock_on_its_manifest(self) -> None:
        files = MergeableFileSet([StandInProjectPack()], AppConfigFile())
        assert not files.is_mergeable("pyproject.toml")
        assert not files.is_mergeable("package.json")

    def test_readme_and_generated_files_are_mergeable_with_a_pack_that_declares_nothing(self) -> None:
        files = MergeableFileSet([StandInProjectPack()], AppConfigFile())
        assert files.is_mergeable("README.md")
        assert files.is_mergeable("a/.graphify/graph.svg")

    @pytest.mark.parametrize("path", ["src/a/.graphify/", "src/a/README.md/"])
    def test_a_trailing_slash_is_ignored(self, path: str) -> None:
        assert MergeableFileSet([], AppConfigFile()).is_mergeable(path)

    def test_a_back_slash_path_is_handled(self) -> None:
        assert MergeableFileSet([], AppConfigFile()).is_mergeable("src\\a\\.graphify\\graph.svg")

    def test_a_back_slash_path_of_a_pack_file_is_handled(self) -> None:
        assert MergeableFileSet([PythonPack()], AppConfigFile()).is_mergeable("sub\\pyproject.toml")

    def test_match_returns_the_entry(self) -> None:
        entry = MergeableFileSet([PythonPack()], AppConfigFile()).match("uv.lock")
        assert entry is not None
        assert entry.pattern == "uv.lock"
        assert entry.kind == MergeKind.GENERATED
        assert entry.command == "install"

    def test_match_returns_the_every_project_entry_of_a_readme(self) -> None:
        entry = MergeableFileSet([], AppConfigFile()).match("docs/README.md")
        assert entry is not None
        assert entry.kind == MergeKind.LIST

    def test_match_returns_none_when_nothing_matches(self) -> None:
        assert MergeableFileSet([PythonPack()], AppConfigFile()).match("src/a/b.py") is None

    def test_files_keep_the_every_project_entries_first(self) -> None:
        section = AppConfigFile().find(MergeableFileSet.SECTION)
        assert isinstance(section, list)
        every = [MergeableFile.model_validate(entry) for entry in section]
        files = MergeableFileSet([PythonPack(), TypeScriptPack()], AppConfigFile()).files()
        assert files[: len(every)] == every
        assert len(files) > len(every)

    def test_files_follow_the_pack_order(self) -> None:
        packs: List[LanguagePack] = [TypeScriptPack(), PythonPack()]
        patterns = [entry.pattern for entry in MergeableFileSet(packs, AppConfigFile()).files()]
        assert patterns.index("package.json") < patterns.index("pyproject.toml")

    def test_each_entry_is_kept_once(self) -> None:
        files = MergeableFileSet([PythonPack(), PythonPack()], AppConfigFile()).files()
        patterns = [entry.pattern for entry in files]
        assert len(patterns) == len(set(patterns))

    def test_the_section_is_mergeable_files(self) -> None:
        assert MergeableFileSet.SECTION == "mergeable-files"
