from __future__ import annotations

from pathlib import Path
from typing import ClassVar, List, Type

import pytest

from tests.convention.base.scanner import RuleScanner
from tests.convention.catalog.catalog import RuleCatalog


class TestFixtures:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[2]
    SCANNERS: ClassVar[List[Type[RuleScanner]]] = RuleCatalog().scanners()

    def _copy(self, rule: str, target: Path) -> List[str]:
        folder = self.ROOT / RuleScanner.FIXTURES_FOLDER / rule
        copied: List[str] = []
        for path in sorted(folder.rglob("*")):
            if not path.is_file():
                continue
            relative = path.relative_to(folder)
            if relative.name.endswith(".py.txt"):
                relative = relative.with_suffix("")
            destination = target / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(path.read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
            copied.append(relative.as_posix())
        return copied

    @pytest.mark.parametrize("scanner", SCANNERS, ids=lambda scanner: scanner.RULE)
    def test_each_rule_fails_on_its_broken_fixture(self, scanner: Type[RuleScanner], tmp_path: Path) -> None:
        copied = self._copy(scanner.RULE, tmp_path)
        breaches = scanner(tmp_path).breaches()
        assert len(breaches) == 1, breaches
        assert any(name in breaches[0] for name in copied), breaches

    @pytest.mark.parametrize("scanner", SCANNERS, ids=lambda scanner: scanner.RULE)
    def test_every_rule_has_a_broken_fixture(self, scanner: Type[RuleScanner]) -> None:
        folder = self.ROOT / RuleScanner.FIXTURES_FOLDER / scanner.RULE
        assert folder.is_dir()
        assert [path for path in folder.rglob("*") if path.is_file()]
