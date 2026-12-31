from __future__ import annotations

# Standard library imports
from logging import DEBUG, ERROR, getLogger
from typing import Dict, List, Optional, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.layer.chain.chain import PackChain
from hscaffold.engine.managed.layer.exception import (
    SEPackLayerBaseMissingError,
    SEPackLayerError,
    SEPackLayerLoopError,
    SEPackLayerTooDeepError,
)

BASES: Dict[str, Optional[str]] = {
    "default": None,
    "company": "default",
    "team": "company",
    "squad": "team",
    "mine": "squad",
    "other": None,
}


class TestPackChain:
    def test_a_chain_holds_three_extensions_at_most(self) -> None:
        assert PackChain.DEPTH_MAX == 3

    @pytest.mark.parametrize(
        ("name", "chain"),
        [
            ("default", ["default"]),
            ("other", ["other"]),
            ("company", ["default", "company"]),
            ("team", ["default", "company", "team"]),
            ("squad", ["default", "company", "team", "squad"]),
        ],
    )
    def test_a_chain_is_ordered_from_the_deepest_base_up(self, name: str, chain: List[str]) -> None:
        assert PackChain().order(name, BASES) == chain

    def test_a_fourth_extension_is_refused(self) -> None:
        with pytest.raises(SEPackLayerTooDeepError):
            PackChain().order("mine", BASES)

    @pytest.mark.parametrize(
        ("name", "bases"),
        [
            ("a", {"a": "a"}),
            ("a", {"a": "b", "b": "a"}),
            ("b", {"a": "b", "b": "a"}),
            ("a", {"a": "b", "b": "c", "c": "a"}),
            ("top", {"top": "a", "a": "b", "b": "a"}),
        ],
    )
    def test_a_chain_that_comes_back_to_a_pack_is_refused(self, name: str, bases: Dict[str, Optional[str]]) -> None:
        with pytest.raises(SEPackLayerLoopError):
            PackChain().order(name, bases)

    @pytest.mark.parametrize(
        ("name", "bases"),
        [
            ("ghost", {}),
            ("ghost", {"default": None}),
            ("team", {"team": "ghost"}),
            ("team", {"team": "company", "company": "ghost"}),
        ],
    )
    def test_a_pack_or_base_that_is_not_known_is_refused_by_its_name(
        self, name: str, bases: Dict[str, Optional[str]]
    ) -> None:
        with pytest.raises(SEPackLayerBaseMissingError) as raised:
            PackChain().order(name, bases)

        assert "ghost" in raised.value.cause

    @pytest.mark.parametrize(
        ("name", "bases", "error_type"),
        [
            ("mine", BASES, SEPackLayerTooDeepError),
            ("a", {"a": "a"}, SEPackLayerLoopError),
            ("team", {"team": "ghost"}, SEPackLayerBaseMissingError),
        ],
    )
    def test_a_refusal_is_logged_as_an_error(
        self,
        name: str,
        bases: Dict[str, Optional[str]],
        error_type: Type[SEPackLayerError],
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        with caplog.at_level(DEBUG), pytest.raises(error_type):
            PackChain(getLogger("tests.pack-chain")).order(name, bases)

        assert [record.name for record in caplog.records if record.levelno == ERROR] == ["tests.pack-chain"]

    def test_the_chain_found_is_logged_for_debugging(self, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(DEBUG):
            PackChain(getLogger("tests.pack-chain")).order("team", BASES)

        assert any(record.levelno == DEBUG and "company" in record.getMessage() for record in caplog.records)
