from __future__ import annotations

# Standard library imports
from logging import Logger

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.pack.scanner import CodeItemScanner


class TestScanner:
    def test_the_base_scanner_declares_no_kind(self) -> None:
        assert CodeItemScanner.KINDS == ()

    def test_the_logger_defaults_to_a_logger(self) -> None:
        assert isinstance(CodeItemScanner().logger, Logger)

    @pytest.mark.parametrize(
        "source",
        [
            "",
            "class Customer:\n    pass\n",
            "def broken(:\n    <<<\n",
            "\x00\x01 not source at all",
            "   \n\n\t",
        ],
    )
    def test_the_base_scanner_gives_no_item_for_any_source(self, source: str) -> None:
        assert CodeItemScanner().items_of("src/app/customer.py", source) == []
