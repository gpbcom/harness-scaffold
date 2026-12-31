from __future__ import annotations

import asyncio
import hashlib
from pathlib import Path

import pytest

from hscaffold.module.ticket.exception import SETicketPlanStale
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.plan.variant.exception import SEPersonalVariantRefused
from hscaffold.module.ticket.plan.variant.section.section import PlanVariantSection
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from tests.module.ticket.plan.planning.helpers import prompts
from tests.module.ticket.plan.variant.scenario.helpers import (
    CHANGED_OVERRIDE,
    OVERRIDES,
    UNREVIEWED_PACK,
    a_gate,
    a_home,
    a_planning,
    a_project,
    an_unreviewed_pack,
    override_of,
    shared_files,
)

NO_VARIANT = f"{PlanVariantSection.PREFIX} {PlanVariantSection.NONE_TEXT}"


class TestPersonalVariantPeople:
    def _page(self, root: Path, ticket: str) -> str:
        return (root / "docs" / "tickets" / ticket / "PLAN.md").read_text(encoding="utf-8")

    def _override_line(self, home: Path) -> str:
        return f"- override `agents/planner.md` sha256:{hashlib.sha256(override_of(home).read_bytes()).hexdigest()}"

    def test_each_person_planning_their_own_ticket_lists_their_own_override(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        ana = a_home(tmp_path, "ana")
        bea = a_home(tmp_path, "bea")

        asyncio.run(a_planning(root, ana, "ana").plan("T0.01"))
        asyncio.run(a_planning(root, bea, "bea").plan("T0.02"))

        assert self._override_line(ana) in self._page(root, "T0.01")
        assert self._override_line(bea) in self._page(root, "T0.02")
        assert self._override_line(bea) not in self._page(root, "T0.01")
        assert self._override_line(ana) not in self._page(root, "T0.02")
        digests = [TicketPlanFile(root / "docs" / "tickets" / ticket).variant_digest() for ticket in ("T0.01", "T0.02")]
        assert digests[0] != digests[1]
        assert PlanVariantSection.NONE_DIGEST not in digests
        assert OVERRIDES["ana"].strip() in prompts(root, "ana", "planner")[0]
        assert OVERRIDES["bea"].strip() not in prompts(root, "ana", "planner")[0]
        assert OVERRIDES["bea"].strip() in prompts(root, "bea", "planner")[0]

    def test_a_ticket_claimed_by_the_other_person_gets_no_variant(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        ana = a_home(tmp_path, "ana")

        asyncio.run(a_planning(root, ana, "ana").plan("T0.02"))

        assert NO_VARIANT in self._page(root, "T0.02")
        assert OVERRIDES["ana"].strip() not in prompts(root, "ana", "planner")[0]

    def test_a_variant_that_removes_the_code_review_is_refused(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        ana = a_home(tmp_path, "ana", workflow=UNREVIEWED_PACK)
        an_unreviewed_pack(ana)

        with pytest.raises(SEPersonalVariantRefused) as refusal:
            asyncio.run(a_planning(root, ana, "ana").plan("T0.01"))

        assert UNREVIEWED_PACK in refusal.value.cause
        assert not (root / "docs" / "tickets" / "T0.01" / "PLAN.md").exists()
        assert prompts(root, "ana", "planner") == []

    def test_a_run_in_ci_has_no_variant(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        ana = a_home(tmp_path, "ana")

        asyncio.run(a_planning(root, ana, "ana", environment={"CI": "true"}).plan("T0.01"))

        assert NO_VARIANT in self._page(root, "T0.01")
        assert OVERRIDES["ana"].strip() not in prompts(root, "ana", "planner")[0]

    def test_a_changed_variant_asks_for_the_approval_of_the_plan_again(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        ana = a_home(tmp_path, "ana")
        folder = root / "docs" / "tickets" / "T0.01"
        asyncio.run(a_planning(root, ana, "ana").plan("T0.01"))
        TicketPlanFile(folder).approve()
        asyncio.run(a_gate(root, ana, "ana").check("T0.01"))
        override_of(ana).write_bytes(CHANGED_OVERRIDE.encode("utf-8"))

        with pytest.raises(SETicketPlanStale):
            asyncio.run(a_gate(root, ana, "ana").check("T0.01"))

        assert not TicketPlanFile(folder).approved()
        assert self._override_line(ana) in self._page(root, "T0.01")
        assert any(
            "Approval void: the personal variant changed" in event for event in TicketProgressFile(folder).events()
        )

    def test_planning_leaves_the_shared_files_of_the_project_as_they_were(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        ana = a_home(tmp_path, "ana")
        bea = a_home(tmp_path, "bea")
        before = shared_files(root)

        asyncio.run(a_planning(root, ana, "ana").plan("T0.01"))
        asyncio.run(a_planning(root, bea, "bea").plan("T0.02"))

        assert shared_files(root) == before

    def test_no_file_of_the_project_holds_a_variant_or_the_home_it_comes_from(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        homes = {person: a_home(tmp_path, person) for person in ("ana", "bea")}

        asyncio.run(a_planning(root, homes["ana"], "ana").plan("T0.01"))
        asyncio.run(a_planning(root, homes["bea"], "bea").plan("T0.02"))

        secrets = [text.strip() for text in OVERRIDES.values()]
        for home in homes.values():
            secrets += [str(home), home.as_posix(), home.name]
        leaks = [
            (path.relative_to(root).as_posix(), secret)
            for path in root.rglob("*")
            if path.is_file()
            for secret in secrets
            if secret.encode("utf-8") in path.read_bytes()
        ]
        assert leaks == []
