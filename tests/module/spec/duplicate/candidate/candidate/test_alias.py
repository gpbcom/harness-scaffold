from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.model.module.spec.duplicate.enums import DuplicateKind, DuplicateReason
from hscaffold.model.module.spec.duplicate.term.term import TermAliases
from hscaffold.module.spec.glossary.page.page import GlossaryPage
from tests.module.spec.duplicate.candidate.candidate.helpers import PairProject


class TestAliasPairs:
    @pytest.mark.parametrize(("first_name", "second_name"), [("Buyer", "Purchaser"), ("Purchaser", "Buyer")])
    def test_a_persona_whose_name_is_an_alias_of_another_is_a_pair(
        self, tmp_path: Path, first_name: str, second_name: str
    ) -> None:
        project = PairProject(tmp_path)
        project.glossary([("Buyer", "Purchaser")])
        first = project.persona(1, first_name)
        second = project.persona(2, second_name)

        pairs = project.candidates()

        assert [(pair.kind, pair.first, pair.second, pair.reasons) for pair in pairs] == [
            (DuplicateKind.PERSONA, first, second, [DuplicateReason.ALIAS])
        ]

    def test_an_entity_whose_name_is_an_alias_of_another_is_a_pair(self, tmp_path: Path) -> None:
        project = PairProject(tmp_path)
        project.glossary([("Customer", "Account holder, Client")])
        project.entity(1, "Customer")
        project.entity(2, "Clients")

        pairs = project.candidates()

        assert [(pair.kind, pair.reasons) for pair in pairs] == [(DuplicateKind.ENTITY, [DuplicateReason.ALIAS])]

    def test_the_aliases_are_one_model_per_term_sorted_by_term_and_alias(self, tmp_path: Path) -> None:
        project = PairProject(tmp_path)
        project.glossary([("Customer", "Client, Account holder"), ("Invoice", ""), ("Buyer", "Purchaser")])
        finder = project.finder()
        key = finder.names.key

        assert finder.aliases() == [
            TermAliases(term=key("Buyer"), aliases=[key("Purchaser")]),
            TermAliases(term=key("Customer"), aliases=sorted([key("Account holder"), key("Client")])),
            TermAliases(term=key("Invoice"), aliases=[]),
        ]

    def test_with_no_glossary_page_there_is_no_pair_and_no_notice(self, tmp_path: Path) -> None:
        project = PairProject(tmp_path)
        project.persona(1, "Buyer")
        project.persona(2, "Purchaser")
        finder = project.finder()

        assert finder.aliases() == []
        assert finder.candidates(finder.tree.pages()) == []
        assert finder.notices == []

    def test_an_unreadable_glossary_is_one_notice_and_the_other_comparisons_still_run(self, tmp_path: Path) -> None:
        project = PairProject(tmp_path)
        project.write(GlossaryPage.DEFAULT_PAGE, "| Term | Also called |\n| --- | --- |\n| Buyer | Purchaser |\n")
        project.persona(1, "Buyer")
        project.persona(2, "Purchaser")
        project.entity(1, "Customer")
        project.entity(2, "Customers")
        finder = project.finder()

        finder.candidates(finder.tree.pages())
        pairs = finder.candidates(finder.tree.pages())

        assert [(pair.kind, pair.reasons) for pair in pairs] == [(DuplicateKind.ENTITY, [DuplicateReason.NAME])]
        assert finder.notices == [finder.UNREADABLE.format(page=GlossaryPage.DEFAULT_PAGE)]
