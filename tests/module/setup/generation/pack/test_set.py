from __future__ import annotations

from pathlib import Path
from typing import List, Optional, Tuple

import pytest
import yaml

from hscaffold.core.config.company.exception import SECompanyLevelPinError
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.engine.managed.override.company.company import CompanyOverrideFolder
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.extension.registry.exception.registry_errors import SERegistryError
from hscaffold.extension.registry.source.lock.lock import PackLockFile
from hscaffold.extension.registry.source.store.store import PackStore
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import CommentStyle
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.lock.lock import PackLock
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.module.setup.generation.pack.exception import SEPackSetPackUnknown
from hscaffold.module.setup.generation.pack.set import PackSet


class TestPackSet:
    def _config(self, languages: str, extends: str = "") -> HarnessConfig:
        text = (
            "project:\n  name: demo\n"
            f"languages:\n{languages}"
            "git:\n  host: github\n  main-branch: main\n  development-branch: develop\n"
            "project-management:\n  tool: jira\n  site: https://acme.atlassian.net\n  project: PRJ\n"
            "ai-tools: []\n"
        )
        if extends:
            text += f"extends: {extends}\n"
        return HarnessConfigFile().validate(yaml.safe_load(text))

    def _company(self, root: Path, overrides: bool) -> str:
        folder = PackStore(root).folder(PackKind.COMPANY, "acme")
        folder.mkdir(parents=True)
        (folder / "harness.yaml").write_text("orchestrator:\n  max-agents: 6\n", encoding="utf-8")
        if overrides:
            (folder / "overrides").mkdir()
            (folder / "overrides" / "README.md").write_text("company\n", encoding="utf-8")
        pin = PackPin(
            kind=PackKind.COMPANY,
            name="acme",
            source="https://example.invalid/acme.git",
            version="v1.0.0",
            engine=">=0",
            signature="ssh:SHA256:abc",
            hash=PackStore(root).hash_of(folder),
        )
        PackLockFile().write(root, PackLock(packs=[pin]))
        return "https://example.invalid/acme.git@v1.0.0"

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

    def test_a_config_without_extends_gets_a_plain_override_folder(self, tmp_path: Path) -> None:
        folder = PackSet().overrides(self._config("  - python\n"), tmp_path)
        assert type(folder) is OverrideFolder

    def test_a_company_without_an_overrides_folder_gives_a_plain_override_folder(self, tmp_path: Path) -> None:
        extends = self._company(tmp_path, overrides=False)
        folder = PackSet().overrides(self._config("  - python\n", extends), tmp_path)
        assert type(folder) is OverrideFolder

    def test_a_company_with_an_overrides_folder_gives_a_company_override_folder(self, tmp_path: Path) -> None:
        extends = self._company(tmp_path, overrides=True)
        folder = PackSet().overrides(self._config("  - typescript\n  - python\n", extends), tmp_path)
        assert isinstance(folder, CompanyOverrideFolder)
        assert folder.root == tmp_path
        assert folder.company.path == PackStore(tmp_path).folder(PackKind.COMPANY, "acme") / "overrides"
        assert folder.styles[".tsx"] == CommentStyle.SLASH
        assert folder.company.styles[".py"] == CommentStyle.HASH

    def test_an_extended_company_that_is_not_pinned_is_refused(self, tmp_path: Path) -> None:
        config = self._config("  - python\n", "https://example.invalid/acme.git@v1.0.0")
        with pytest.raises(SECompanyLevelPinError):
            PackSet().overrides(config, tmp_path)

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
