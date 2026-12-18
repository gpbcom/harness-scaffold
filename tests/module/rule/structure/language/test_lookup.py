from __future__ import annotations

from typing import List

import pytest

from hscaffold.model.extension.pack.tree.language.language import TreeLanguage
from hscaffold.module.rule.exception import SERuleEnforcerRunError
from hscaffold.module.rule.structure.language.language import PackTreeLanguages
from hscaffold.module.rule.structure.structure import StructureEnforcer


class TestLookup:
    def enforcer(self, languages: List[TreeLanguage]) -> StructureEnforcer:
        stand_in = type("FixedLanguages", (PackTreeLanguages,), {"languages": lambda self: languages})
        return StructureEnforcer(languages=stand_in())

    def alpha(self, language_id: str = "alpha") -> TreeLanguage:
        return TreeLanguage(id=language_id, suffixes=[".alp", ".al"], module="alpha_grammar", function="language")

    @pytest.mark.parametrize("relative", ["a/b.alp", "b.al", "c.ALP", "d.Al"])
    def test_a_language_is_found_by_suffix_case_ignored(self, relative: str) -> None:
        alpha = self.alpha()
        beta = TreeLanguage(id="beta", suffixes=[".bet"], module="beta_grammar", function="language")
        assert self.enforcer([beta, alpha]).language(relative) == alpha

    def test_the_first_language_wins_when_two_declare_one_suffix(self) -> None:
        first, second = self.alpha("first"), self.alpha("second")
        assert self.enforcer([first, second]).language("x.alp").id == "first"

    @pytest.mark.parametrize("relative", ["x.unknown", "Makefile", "x.alpx"])
    def test_a_suffix_no_language_declares_is_refused_without_naming_a_language(self, relative: str) -> None:
        with pytest.raises(SERuleEnforcerRunError) as caught:
            self.enforcer([self.alpha()]).language(relative)
        assert relative in caught.value.cause
        assert "alpha" not in str(caught.value)
