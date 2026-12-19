from __future__ import annotations

from pathlib import Path
from typing import List, Sequence, Type

import pytest

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.extension.pack.generic.generic import GenericPack
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.extension.pack.typescript.typescript import TypeScriptPack
from hscaffold.module.rule.hook.set.set import HookSetFile
from hscaffold.module.setup.generation.pack.set import PackSet
from tests.e2e.generation.helpers import LanguageEntry, write_config

Entries = Sequence[LanguageEntry]
Packs = List[Type[LanguagePack]]


class TestUnchangedProject:
    PROJECTS = [
        pytest.param(["python"], [PythonPack], id="python"),
        pytest.param(["typescript"], [TypeScriptPack], id="typescript"),
        pytest.param(["python", "typescript"], [PythonPack, TypeScriptPack], id="mixed"),
        pytest.param([{"id": "python", "toolchain": "poetry"}], [PythonPack], id="python-toolchain"),
    ]

    @pytest.mark.parametrize(("languages", "expected"), PROJECTS)
    def test_the_configuration_is_written_as_it_was_read(
        self, tmp_path: Path, languages: Entries, expected: Packs
    ) -> None:
        path = write_config(tmp_path / "project", languages=languages)
        config_file = HarnessConfigFile()
        config = config_file.load(path)
        written = tmp_path / "written.yaml"
        config_file.write(config, written)
        assert config.model_dump(mode="json", by_alias=True)["languages"] == languages
        assert config_file.load(written) == config
        assert "commands" not in written.read_text(encoding="utf-8")

    @pytest.mark.parametrize(("languages", "expected"), PROJECTS)
    def test_the_pack_set_builds_the_same_packs_and_no_generic_one(
        self, tmp_path: Path, languages: Entries, expected: Packs
    ) -> None:
        config = HarnessConfigFile().load(write_config(tmp_path / "project", languages=languages))
        packs = PackSet().packs(config)
        assert [type(pack) for pack in packs] == expected
        assert not any(isinstance(pack, GenericPack) for pack in packs)

    @pytest.mark.parametrize(("languages", "expected"), PROJECTS)
    def test_no_lack_is_reported(self, tmp_path: Path, languages: Entries, expected: Packs) -> None:
        config = HarnessConfigFile().load(write_config(tmp_path / "project", languages=languages))
        assert PackSet().lacks(config) == []

    @pytest.mark.parametrize(("languages", "expected"), PROJECTS)
    def test_the_skeleton_files_hold_nothing_of_the_generic_pack(
        self, tmp_path: Path, languages: Entries, expected: Packs
    ) -> None:
        config = HarnessConfigFile().load(write_config(tmp_path / "project", languages=languages))
        pack_set = PackSet()
        files = [
            file for pack in pack_set.packs(config) for file in pack.skeleton(config, pack_set.folders(config, pack))
        ]
        assert files
        owned = [file for file in files if "builtin-generics" not in f"{file.target_path} {file.template}"]
        assert not [file for file in owned if "generic" in f"{file.target_path} {file.template}".lower()]

    def test_the_generic_pack_has_no_hook_set(self) -> None:
        assert HookSetFile().of_pack(GenericPack) is None
