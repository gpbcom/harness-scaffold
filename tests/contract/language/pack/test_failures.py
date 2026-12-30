from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from tests.contract.language.pack.contract import LanguagePackContract
from tests.contract.language.pack.fake.incomplete_language_pack import IncompleteLanguagePack
from tests.contract.language.pack.fake.no_comment_style_pack import NoCommentStylePack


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

    def test_a_pack_with_a_file_type_without_comment_style_fails_naming_it(self, harness_config: HarnessConfig) -> None:
        pack = NoCommentStylePack()

        with pytest.raises(AssertionError) as caught:
            LanguagePackContract().check_comment_styles(pack, harness_config)

        assert str(caught.value).endswith("describe() gives no comment style for .fake.")
