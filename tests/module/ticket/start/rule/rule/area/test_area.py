from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.ticket.start.enums import StartState
from hscaffold.module.ticket.start.rule.rule import StartRule
from tests.module.ticket.group.run.helpers import PHASES_FOLDER, write_roadmap
from tests.module.ticket.start.rule.rule.helpers import OTHER, TICKET, a_row, a_rule, begin_journal, judge, write_plan


class TestStartRuleArea:
    def test_a_folder_area_is_held_by_a_running_ticket_on_a_file_below_it(self, root: Path) -> None:
        write_plan(root, TICKET, ["backend/x/a.py"])
        write_plan(root, OTHER, ["src/b.py"])
        begin_journal(root, TICKET)
        row = a_row(OTHER).model_copy(update={"where": "`backend/x/`"})
        verdict = judge(a_rule(root), row, [TICKET, OTHER], {TICKET})
        assert verdict.state is StartState.HELD
        assert verdict.reasons == [StartRule.FILE_REASON.format(file="backend/x/", ticket=TICKET)]

    @pytest.mark.parametrize(
        ("held_file", "blocked"),
        [("docs/index.md", []), ("mkdocs.yml", ["mkdocs.yml"])],
        ids=["another-file", "the-same-file"],
    )
    def test_a_root_file_area_locks_that_file_only(self, root: Path, held_file: str, blocked: List[str]) -> None:
        write_plan(root, TICKET, [held_file])
        write_plan(root, OTHER, ["src/b.py"])
        begin_journal(root, TICKET)
        row = a_row(OTHER).model_copy(update={"where": "`mkdocs.yml`"})
        rule = a_rule(root)
        verdict = judge(rule, row, [TICKET, OTHER], {TICKET})
        assert rule.paths(row) == ["mkdocs.yml", "src/b.py"]
        assert verdict.reasons == [StartRule.FILE_REASON.format(file=path, ticket=TICKET) for path in blocked]
        assert verdict.state is (StartState.HELD if blocked else StartState.READY)

    def test_the_area_of_a_running_ticket_holds_a_file_of_the_plan_below_it(self, root: Path) -> None:
        write_roadmap(root, {TICKET: [], OTHER: []})
        page = root / PHASES_FOLDER / "p1.md"
        text = page.read_text(encoding="utf-8")
        plain = f"| {TICKET} Ticket {TICKET} | Delivers | Where |"
        assert plain in text
        area = f"| {TICKET} Ticket {TICKET} | Delivers | `backend/x/` |"
        page.write_text(text.replace(plain, area), encoding="utf-8")
        write_plan(root, TICKET, ["src/a.py"])
        write_plan(root, OTHER, ["backend/x/b.py"])
        begin_journal(root, TICKET)
        verdict = judge(a_rule(root), a_row(OTHER), [TICKET, OTHER], {TICKET})
        assert verdict.state is StartState.HELD
        assert verdict.reasons == [StartRule.FILE_REASON.format(file="backend/x/b.py", ticket=TICKET)]
