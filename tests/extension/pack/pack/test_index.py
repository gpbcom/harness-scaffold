from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.pack.generic.generic import GenericPack
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.extension.pack.typescript.typescript import TypeScriptPack


class TestPackageIndexes:
    @pytest.mark.parametrize(
        ("pack_class", "indexes"),
        [
            (PythonPack, ["files.pythonhosted.org", "pypi.org"]),
            (TypeScriptPack, ["registry.npmjs.org"]),
        ],
        ids=["PythonPack", "TypeScriptPack"],
    )
    def test_a_pack_gives_the_package_indexes_of_its_shipped_data(
        self, pack_class: Type[LanguagePack], indexes: List[str]
    ) -> None:
        assert pack_class().package_indexes() == indexes

    def test_a_pack_without_the_key_gives_no_package_index(self) -> None:
        assert GenericPack().package_indexes() == []

    def test_the_package_indexes_are_not_one_of_the_required_operations(self) -> None:
        assert LanguagePack.PACKAGE_INDEXES_KEY == "package-indexes"
        assert callable(LanguagePack.package_indexes)
        assert "package_indexes" not in LanguagePack.OPERATIONS
        assert "package_indexes" not in LanguagePack.CONTRACT.operations
        assert "package_indexes" not in LanguagePack.__abstractmethods__
