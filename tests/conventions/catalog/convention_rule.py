from __future__ import annotations

from dataclasses import dataclass
from typing import Type

from tests.conventions.base.rule_scanner import RuleScanner


@dataclass(frozen=True)
class ConventionRule:
    """One rule a test enforces: its id, its scanner and the text its broken fixture's breach holds."""

    rule_id: str
    scanner: Type[RuleScanner]
    culprit: str

    @property
    def scanner_path(self) -> str:
        return self.scanner.__module__.replace(".", "/") + ".py"

    @property
    def fixture_folder(self) -> str:
        return f"tests/conventions/fixtures/{self.rule_id}"
