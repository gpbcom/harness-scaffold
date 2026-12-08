from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.packs.language_pack import LanguagePack
from tests.contracts.language_packs.fakes.incomplete_language_pack import IncompleteLanguagePack
from tests.contracts.language_packs.language_pack_contract import LanguagePackContract


class TestLanguagePackContractFailures:
    @pytest.mark.parametrize("operation", LanguagePack.OPERATIONS)
    def test_a_pack_missing_one_operation_fails_naming_it(self, operation: str) -> None:
        pack_class = IncompleteLanguagePack().without(operation)

        with pytest.raises(AssertionError) as caught:
            LanguagePackContract().check_operations(pack_class)

        assert operation in str(caught.value)

    @pytest.mark.parametrize("operation", LanguagePack.OPERATIONS)
    def test_the_incomplete_class_holds_every_other_operation(self, operation: str) -> None:
        pack_class = IncompleteLanguagePack().without(operation)

        present = [name for name in LanguagePack.OPERATIONS if hasattr(pack_class, name)]

        assert sorted([*present, operation]) == sorted(LanguagePack.OPERATIONS)
        assert not issubclass(pack_class, LanguagePack)
