from __future__ import annotations

import re

import pytest

from hscaffold.module.spec.glossary.variant.variant import GlossaryVariant


class TestGlossaryVariant:
    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("Installation Scopes", "installation scope"),
            ("hand-off", "hand off"),
            ("snake_case  word", "snake case word"),
            ("  Padded  ", "padded"),
            ("aliases", "alias"),
            ("alias", "alias"),
            ("boxes", "box"),
            ("process", "process"),
            ("pages", "page"),
            ("bus", "bus"),
            ("status", "status"),
            ("basis", "basis"),
            ("capabilities", "capability"),
            ("entities", "entity"),
            ("phases", "phase"),
            ("releases", "release"),
            ("databases", "database"),
            ("sizes", "size"),
            ("classes", "class"),
        ],
    )
    def test_normalised_lowers_splits_and_drops_plurals(self, text: str, expected: str) -> None:
        assert GlossaryVariant().normalised(text) == expected

    @pytest.mark.parametrize("text", ["hand-off", "hand off", "Handoffs"])
    def test_key_removes_the_spaces(self, text: str) -> None:
        assert GlossaryVariant().key(text) == "handoff"

    def test_exact_matches_a_plural_and_a_hyphen(self) -> None:
        found = re.search(GlossaryVariant().exact("installation scope"), "the Installation-Scopes are")
        assert found is not None
        assert found.group(0) == "Installation-Scopes"

    @pytest.mark.parametrize("text", ["the scoped view", "rescope", "scope2"])
    def test_exact_does_not_match_inside_a_longer_word(self, text: str) -> None:
        assert re.search(GlossaryVariant().exact("scope"), text) is None

    def test_exact_is_case_insensitive(self) -> None:
        assert re.search(GlossaryVariant().exact("scope"), "A SCOPE.") is not None

    @pytest.mark.parametrize("text", ["install scope", "installation scope", "Installing scopes"])
    def test_pattern_matches_words_sharing_a_stem(self, text: str) -> None:
        assert re.search(GlossaryVariant().pattern("installation scope"), text) is not None

    def test_pattern_does_not_match_the_short_word_alone(self) -> None:
        assert re.search(GlossaryVariant().pattern("installation scope"), "the scope only") is None

    def test_pattern_keeps_a_short_word_whole(self) -> None:
        assert re.search(GlossaryVariant().pattern("scope"), "scoped") is None

    def test_the_stem_is_five_letters(self) -> None:
        assert GlossaryVariant.STEM_LETTERS == 5
