from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple, Type

from tests.convention.base.rule import RuleScanner
from tests.convention.catalog.form.form import RuleForm


@dataclass(frozen=True)
class ConventionRule:
    """One rule a test enforces: its id, its scanner, the text its broken fixture's breach holds and its forms."""

    rule_id: str
    scanner: Type[RuleScanner]
    culprit: str
    forms: Tuple[RuleForm, ...] = ()

    @property
    def scanner_path(self) -> str:
        return self.scanner.__module__.replace(".", "/") + ".py"

    @property
    def fixture_folder(self) -> str:
        return f"tests/convention/fixtures/{self.rule_id}"

    def cases(self) -> List[Tuple[str, str]]:
        if not self.forms:
            return [(self.rule_id, self.culprit)]
        return [(f"{self.rule_id}/{form.name}", form.culprit) for form in self.forms]
