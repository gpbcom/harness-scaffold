"""Tests written first import only what the tree holds or the approved plan pins (TKT-3, TKT-4, L-181).

In T9.13 (2026-12-24) a test-writer's tests imported a dataclass interface the approved plan did not state, the
implementers had to follow it, and the run was stopped for a plan change with Pydantic models. The stop hook now reads
each test file the worker changed: a name of ``src/`` it imports that is neither in the worker's tree nor in the
``interface`` or ``brief`` of a task of the ticket's ``PLAN.md`` sends the worker back.
"""

from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from tests.harness.check_touched.helpers import (
    TICKET,
    add_worktree,
    catalogue_text,
    make_repo,
    run_hook,
    start_ticket_worker,
    write,
)

BUILTINS: List[Dict[str, JsonValue]] = [
    {"name": "imports the plan does not pin", "match": "(?!)", "run": [], "builtin": "interface"},
]
PLAN = f"docs/tickets/{TICKET}/PLAN.md"
TEST_FILE = "tests/quote/test_quote.py"
EXISTING = {"src/shop/__init__.py": "", "src/shop/money.py": "class Money:\n    pass\n"}
INTERFACE = "`src/shop/quote.py`: class `QuoteService` with `total(self) -> Money`."


def plan_text(interface: str) -> str:
    tasks = [
        {
            "id": "K01",
            "title": "Tests",
            "agent": "test-writer",
            "depends_on": [],
            "files": [TEST_FILE],
            "brief": f"Write the tests of the quote. {interface}",
            "done_when": "They load.",
            "interface": interface,
            "wave": 1,
        },
        {
            "id": "K02",
            "title": "Code",
            "agent": "implementer",
            "depends_on": ["K01"],
            "files": ["src/shop/quote.py"],
            "brief": f"Build the quote. {interface}",
            "done_when": "K01 passes.",
            "interface": interface,
            "wave": 2,
        },
    ]
    return f"# Plan\n\n**Plan:** 🟢 Approved\n\n```json\n{json.dumps(tasks, indent=2)}\n```\n"


def a_test(*imports: str) -> str:
    return "".join(f"{line}\n" for line in imports) + "\n\ndef test_x() -> None:\n    assert True\n"


class TestCheckTouchedPinnedImports:
    def hook(self, tmp_path: Path, source: str, interface: str = INTERFACE) -> Tuple[int, str]:
        main = make_repo(tmp_path, catalogue_text(BUILTINS), EXISTING)
        worker = start_ticket_worker(main, tmp_path, {PLAN: plan_text(interface)})
        write(worker, {TEST_FILE: source})
        result = run_hook(worker)
        return result.returncode, result.stderr

    @pytest.mark.parametrize(
        "source",
        [
            a_test("from shop.quote import QuoteService"),
            a_test("from shop.money import Money", "from shop.quote import QuoteService"),
            a_test("import shop.money"),
            a_test("from shop import money"),
            a_test("from tests.quote.helpers import a_quote"),
            a_test("import json"),
        ],
    )
    def test_a_test_importing_what_the_tree_holds_or_the_plan_pins_passes(self, tmp_path: Path, source: str) -> None:
        code, stderr = self.hook(tmp_path, source)
        assert code == 0, stderr

    @pytest.mark.parametrize(
        ("source", "named"),
        [
            (a_test("from shop.quote import QuoteRecord"), "QuoteRecord from shop.quote"),
            (a_test("from shop.money import Currency"), "Currency from shop.money"),
            (a_test("from shop.basket import Basket"), "Basket from shop.basket"),
            (a_test("import shop.basket"), "shop.basket"),
        ],
    )
    def test_a_test_importing_a_name_the_plan_does_not_pin_sends_the_worker_back(
        self, tmp_path: Path, source: str, named: str
    ) -> None:
        code, stderr = self.hook(tmp_path, source)
        assert code == 2
        assert f"{TEST_FILE} imports {named}" in stderr
        assert "blocked_by" in stderr

    def test_a_name_pinned_in_another_module_is_not_pinned_here(self, tmp_path: Path) -> None:
        code, _ = self.hook(tmp_path, a_test("from shop.basket import QuoteService"))
        assert code == 2

    def test_a_worktree_of_no_ticket_is_not_checked(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path, catalogue_text(BUILTINS), EXISTING)
        worker = add_worktree(main, tmp_path)
        write(worker, {TEST_FILE: a_test("from shop.basket import Basket")})
        assert run_hook(worker).returncode == 0

    def test_a_ticket_with_no_readable_plan_is_not_checked(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path, catalogue_text(BUILTINS), EXISTING)
        worker = start_ticket_worker(main, tmp_path, {PLAN: "# Plan\n\nNo graph yet.\n"})
        write(worker, {TEST_FILE: a_test("from shop.basket import Basket")})
        result = run_hook(worker)
        assert result.returncode == 0, result.stderr
