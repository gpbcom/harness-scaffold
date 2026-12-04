from __future__ import annotations

import re
from pathlib import Path

from tests.conventions.catalog.rule_catalog import RuleCatalog


class TestAgentMd:
    ROOT = Path(__file__).resolve().parents[2]
    FOLDER = "tests/conventions/"
    TEXT = (ROOT / "AGENT.md").read_text(encoding="utf-8").split("\n---\n")[0]

    def test_every_rule_a_test_enforces_is_named_with_its_scanner_and_its_fixture(self) -> None:
        for rule in RuleCatalog().rules():
            rows = [line for line in self.TEXT.splitlines() if f"`{rule.rule_id}`" in line]
            assert len(rows) == 1, rule.rule_id
            assert f"`{rule.scanner_path.removeprefix(self.FOLDER)}`" in rows[0], rule.rule_id
            assert f"`{rule.fixture_folder.removeprefix(self.FOLDER)}/`" in rows[0], rule.rule_id

    def test_every_path_the_table_names_exists(self) -> None:
        paths = re.findall(r"`((?:scanners|fixtures)/[^`]+)`", self.TEXT)
        assert paths
        for path in paths:
            assert (self.ROOT / self.FOLDER / path).exists(), path

    def test_every_rule_of_the_table_is_in_the_catalog(self) -> None:
        ids = set(RuleCatalog().rule_ids())
        rows = re.findall(r"^\| `([a-z-]+)` \|", self.TEXT, flags=re.MULTILINE)
        assert set(rows) == ids
