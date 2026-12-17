from __future__ import annotations

from pathlib import Path
from typing import ClassVar, List, Type

import pytest

from tests.convention.base.scanner import RuleScanner
from tests.convention.catalog.catalog import RuleCatalog


class TestConventions:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[2]
    SCANNERS: ClassVar[List[Type[RuleScanner]]] = RuleCatalog().scanners()

    @pytest.mark.parametrize("scanner", SCANNERS, ids=lambda scanner: scanner.RULE)
    def test_the_project_breaks_no_rule(self, scanner: Type[RuleScanner]) -> None:
        breaches = scanner(self.ROOT).breaches()
        message = f"Rule {scanner.RULE} ({scanner.TITLE}) is broken:\n" + "\n".join(breaches)
        assert breaches == [], message

    def test_every_rule_has_its_own_name(self) -> None:
        names = RuleCatalog().rule_names()
        assert len(names) == len(set(names))
