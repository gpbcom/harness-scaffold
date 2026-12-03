from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List, Set

# Third-party imports
import pytest

# First-party imports
from tests.harness.rules.helpers import PAGES, entries, page_numbers

ROOT = Path(__file__).resolve().parents[3]
REGISTRY = ROOT / ".claude" / "rules" / "enforcement.json"
RULE_FILES = (".claude/rules/tickets.md",)
KINDS = {"test", "script", "hook", "workflow", "agent", "ci"}


def rule_ids() -> Set[str]:
    found: Set[str] = set()
    for name in RULE_FILES:
        found |= ids_in((ROOT / name).read_text(encoding="utf-8"))
    return found


def ids_in(text: str) -> Set[str]:
    return {f"TKT-{entry[0]}" for entry in entries(text)}


def numbering_problems(text: str, pages: Set[int]) -> List[str]:
    """Return what is wrong with the numbering of the rules index, counted from the files, never by hand."""
    numbers = sorted(entry[0] for entry in entries(text))
    problems: List[str] = []
    if numbers != list(range(1, len(numbers) + 1)):
        problems.append(f"the rules are not TKT-1 to TKT-{len(numbers)} without a gap or a repeat: {numbers}")
    if sorted(set(numbers) - pages):
        problems.append(f"rules without their page: {sorted(set(numbers) - pages)}")
    return problems


def with_rule(text: str, number: int) -> str:
    """Return the rules index with one more entry, as a ticket adding a rule writes it."""
    entry = f'- <a id="tkt-{number}"></a>[**TKT-{number}**](../../{PAGES}/tkt-{number}.md) **A new rule.** It says so.'
    return text.rstrip("\n") + "\n" + entry + "\n"


def registry() -> Dict[str, List[Dict[str, str]]]:
    loaded: Dict[str, List[Dict[str, str]]] = json.loads(REGISTRY.read_text(encoding="utf-8"))["rules"]
    return loaded


class TestEnforcement:
    def test_every_rule_names_how_it_is_enforced(self) -> None:
        missing = sorted(rule_ids() - set(registry()))
        assert missing == [], f"rules without an entry in {REGISTRY.name}: {missing}"

    def test_the_registry_names_no_rule_that_does_not_exist(self) -> None:
        assert sorted(set(registry()) - rule_ids()) == []

    def test_the_rules_are_numbered_from_one_without_a_gap_each_with_its_page(self) -> None:
        text = (ROOT / RULE_FILES[0]).read_text(encoding="utf-8")
        assert ids_in(text)
        assert numbering_problems(text, page_numbers(ROOT / PAGES)) == []

    def test_a_ticket_that_adds_a_rule_needs_no_change_to_these_tests(self) -> None:
        text = (ROOT / RULE_FILES[0]).read_text(encoding="utf-8")
        number = len(ids_in(text)) + 1
        assert numbering_problems(with_rule(text, number), page_numbers(ROOT / PAGES) | {number}) == []

    @pytest.mark.parametrize(
        ("offset", "heading"),
        [(2, True), (0, True), (1, False)],
        ids=["a gap", "a repeated ID", "a rule without its page"],
    )
    def test_a_badly_numbered_rule_is_found(self, offset: int, heading: bool) -> None:
        text = (ROOT / RULE_FILES[0]).read_text(encoding="utf-8")
        number = len(ids_in(text)) + offset
        pages = page_numbers(ROOT / PAGES) | ({number} if heading else set())
        assert numbering_problems(with_rule(text, number), pages) != []

    @pytest.mark.parametrize("rule", sorted(rule_ids()))
    def test_each_rule_has_an_enforcer_that_exists(self, rule: str) -> None:
        enforcers = registry().get(rule, [])
        assert enforcers, f"{rule} has no enforcer"
        for enforcer in enforcers:
            assert enforcer["kind"] in KINDS, enforcer
            assert enforcer["what"].strip(), enforcer
            assert (ROOT / enforcer["path"]).exists(), f"{rule}: {enforcer['path']} does not exist"
            if enforcer["kind"] == "agent":
                assert enforcer["path"].startswith(".claude/agents/"), enforcer

    @pytest.mark.parametrize("rule", sorted(rule_ids()))
    def test_each_rule_is_enforced_by_more_than_reading_alone(self, rule: str) -> None:
        kinds = {enforcer["kind"] for enforcer in registry().get(rule, [])}
        assert kinds - {"agent"}, f"{rule} is only checked by reading: add a test or a script"
