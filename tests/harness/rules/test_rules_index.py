"""The TKT rules are a short index every session loads, and one page per rule read on demand (TKT-22, LV-P0-08).

Every session, the main one and each agent step, loaded the whole text of the rules: 93,659 bytes of
``.claude/rules/tickets.md`` once P0's levers were merged. The index keeps one entry per rule; each page keeps the
rule's Rule, Why and Check, and the files every session loads stay under their byte budget.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from tests.harness.rules.helpers import (
    ALWAYS_LOADED_BUDGET,
    INDEX,
    INDEX_BUDGET,
    PAGES,
    ROOT,
    STATEMENT_LINES_MAX,
    always_loaded,
    entries,
    index_text,
    page_numbers,
    page_text,
    rule_numbers,
)


class TestRulesIndex:
    def test_what_every_session_loads_stays_under_its_budget(self) -> None:
        sizes = always_loaded()
        assert INDEX in sizes
        assert sum(sizes.values()) <= ALWAYS_LOADED_BUDGET, sizes
        assert sizes[INDEX] <= INDEX_BUDGET, sizes[INDEX]

    def test_the_index_lists_every_rule_page_and_nothing_else(self) -> None:
        assert rule_numbers()
        assert rule_numbers() == sorted(page_numbers(ROOT / PAGES))

    @pytest.mark.parametrize("number", rule_numbers())
    def test_each_entry_links_its_own_page(self, number: int) -> None:
        entry = next(e for e in entries(index_text()) if e[0] == number)
        assert entry[1] == number
        assert entry[2] == f"../../{PAGES}/tkt-{number}.md"
        assert (ROOT / ".claude/rules" / entry[2]).resolve() == (ROOT / PAGES / f"tkt-{number}.md").resolve()

    @pytest.mark.parametrize("number", rule_numbers())
    def test_each_entry_states_its_rule_in_at_most_three_lines(self, number: int) -> None:
        entry = next(e for e in entries(index_text()) if e[0] == number)
        statement = " ".join(entry[4]).split(f"**{entry[3]}.**", 1)[1].strip()
        assert statement
        assert len(entry[4]) - 1 <= STATEMENT_LINES_MAX

    @pytest.mark.parametrize("number", rule_numbers())
    def test_each_page_holds_its_rule_why_and_check_under_the_title_of_its_entry(self, number: int) -> None:
        text = page_text(number)
        entry = next(e for e in entries(index_text()) if e[0] == number)
        assert text.splitlines()[0] == f'# <a id="tkt-{number}"></a>TKT-{number}: {entry[3]}'
        positions = [text.find(part) for part in ("**Rule:**", "**Why:**", "**Check:**")]
        assert -1 not in positions, positions
        assert positions == sorted(positions)

    def test_a_long_statement_is_found(self) -> None:
        text = index_text()
        first = entries(text)[0][4]
        longer = text.replace("\n".join(first), "\n".join([*first, *(["  and more."] * STATEMENT_LINES_MAX)]), 1)
        assert len(entries(longer)[0][4]) - 1 > STATEMENT_LINES_MAX

    def test_a_page_with_another_rule_s_heading_is_not_counted(self, tmp_path: Path) -> None:
        (tmp_path / "tkt-1.md").write_text('# <a id="tkt-2"></a>TKT-2: Not this one\n', encoding="utf-8")
        (tmp_path / "tkt-3.md").write_text('# <a id="tkt-3"></a>TKT-3: This one\n', encoding="utf-8")
        assert page_numbers(tmp_path) == {3}
