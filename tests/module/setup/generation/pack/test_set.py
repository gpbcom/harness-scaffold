from __future__ import annotations

from pathlib import Path
from typing import List, Optional, Tuple

import pytest
import yaml

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.extension.registry.exception.registry_errors import SERegistryError
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import CommentStyle
from hscaffold.module.setup.generation.pack.exception import SEPackSetPackUnknown
from hscaffold.module.setup.generation.pack.set import PackSet


class TestPackSet:
    def _config(self, languages: str) -> HarnessConfig:
        text = (
            "project:\n  name: demo\n"
            f"languages:\n{languages}"
            "git:\n  host: github\n  main-branch: main\n  development-branch: develop\n"
            "project-management:\n  tool: jira\n  site: https://acme.atlassian.net\n  project: PRJ\n"
            "ai-tools: []\n"
        )
        return HarnessConfigFile().validate(yaml.safe_load(text))

    @pytest.mark.parametrize(
        ("languages", "expected"),
        [
            ("  - python\n", [("python", None)]),
            ("  - id: python\n    toolchain: poetry\n", [("python", "poetry")]),
            ("  - python\n  - id: typescript\n", [("python", None), ("typescript", None)]),
        ],
    )
    def test_entries_give_the_id_and_the_toolchain_of_each_language(
        self, languages: str, expected: List[Tuple[str, Optional[str]]]
    ) -> None:
        assert PackSet().entries(self._config(languages)) == expected

    def test_packs_give_one_pack_per_entry_in_order(self) -> None:
        config = self._config("  - typescript\n  - python\n")
        packs = PackSet().packs(config)
        assert [pack.describe().id for pack in packs] == ["typescript", "python"]

    def test_the_override_folder_has_the_comment_styles_of_every_listed_pack(self, tmp_path: Path) -> None:
        folder = PackSet().overrides(self._config("  - typescript\n  - python\n"), tmp_path)
        assert folder.root == tmp_path
        styles = folder.styles
        assert styles[".tsx"] == CommentStyle.SLASH
        assert styles[".vue"] == CommentStyle.MARKUP
        assert styles[".py"] == CommentStyle.HASH

    def test_packs_are_new_instances_on_each_call(self) -> None:
        config = self._config("  - python\n")
        pack_set = PackSet()
        assert pack_set.packs(config)[0] is not pack_set.packs(config)[0]

    def test_an_id_no_pack_registers_raises_the_registry_error(self) -> None:
        config = self._config("  - cobol\n")
        with pytest.raises(SERegistryError):
            PackSet().packs(config)

    def test_pack_finds_a_listed_pack(self) -> None:
        config = self._config("  - python\n  - typescript\n")
        assert PackSet().pack(config, "typescript").describe().id == "typescript"

    def test_pack_refuses_an_id_the_config_does_not_list(self) -> None:
        config = self._config("  - python\n")
        with pytest.raises(SEPackSetPackUnknown):
            PackSet().pack(config, "typescript")

    def test_a_bare_id_gets_the_default_toolchain_of_the_pack(self) -> None:
        config = self._config("  - python\n")
        pack_set = PackSet()
        pack = pack_set.packs(config)[0]
        assert pack_set.toolchain(config, pack) == pack.describe().toolchains[0]

    def test_an_entry_toolchain_wins_over_the_default(self) -> None:
        config = self._config("  - id: python\n    toolchain: poetry\n")
        pack_set = PackSet()
        assert pack_set.toolchain(config, pack_set.packs(config)[0]) == "poetry"

    def test_one_language_owns_the_root_folder(self) -> None:
        config = self._config("  - python\n")
        pack_set = PackSet()
        assert pack_set.folders(config, pack_set.packs(config)[0]) == ["."]

    def test_several_languages_each_own_a_folder_named_after_the_pack(self) -> None:
        config = self._config("  - python\n  - typescript\n")
        pack_set = PackSet()
        assert [pack_set.folders(config, pack) for pack in pack_set.packs(config)] == [["python"], ["typescript"]]
