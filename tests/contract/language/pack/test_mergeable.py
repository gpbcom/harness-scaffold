from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional, Tuple, Type

# First-party imports
from hscaffold.extension.pack.pack import LanguagePack
from tests.contract.language.pack.contract import LanguagePackContract


class TestMergeableFiles:
    contract = LanguagePackContract()
    CATALOGUE: Dict[str, List[Tuple[str, str, Optional[str]]]] = {
        "python": [("pyproject.toml", "list", None), ("uv.lock", "generated", "install"), ("mkdocs.yml", "list", None)],
        "typescript": [("package.json", "list", None), ("pnpm-lock.yaml", "generated", "install")],
    }

    def test_every_pack_passes_the_mergeable_files_check(self, pack_class: Type[LanguagePack]) -> None:
        self.contract.check_mergeable_files(pack_class())

    def test_a_pack_gives_the_list_the_catalogue_names_or_nothing(self, pack_class: Type[LanguagePack]) -> None:
        pack = pack_class()
        found = [(file.pattern, str(file.kind), file.command) for file in pack.mergeable_files()]
        assert found == self.CATALOGUE.get(pack.describe().id, [])

    def test_the_interface_version_stays_one_and_the_operation_is_optional(self) -> None:
        assert LanguagePack.INTERFACE_VERSION == "1"
        assert "mergeable_files" not in LanguagePack.OPERATIONS
