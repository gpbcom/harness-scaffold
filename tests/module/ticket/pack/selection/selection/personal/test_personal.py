from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.model.core.config.personal.variant.enums import VariantPartKind
from hscaffold.model.core.config.personal.variant.part.part import VariantPart
from hscaffold.model.core.config.personal.variant.variant import PersonalVariant
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from hscaffold.module.ticket.pack.exception import SETicketPackRefused
from hscaffold.module.ticket.pack.proposal.proposal import WorkflowPackProposal
from hscaffold.module.ticket.pack.selection.selection import TicketPackSelection
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.engine.orchestrator.pack.file.helpers import (
    ENGINE_VERSION,
    smallest_pack,
    smallest_pack_without_step,
    write_pack,
)
from tests.module.ticket.assignee.helpers import console
from tests.module.ticket.pack.selection.selection.helpers import SMALL, packs_folder, write_project
from tests.module.ticket.plan.helpers import a_plan


class TestTicketPackSelectionPersonal:
    MINE = "mine"
    HASH = "sha256:" + "a" * 64

    def _own_folder(self, root: Path, data: Dict[str, JsonValue], name: str) -> Path:
        folder = root / "own-packs"
        folder.mkdir(exist_ok=True)
        write_pack(folder, data, name)
        return folder

    def _plan(self, root: Path, pack: Optional[WorkflowPack], variant: Optional[PersonalVariant]) -> TicketPlanFile:
        folder = root / "docs" / "tickets" / SMALL
        folder.mkdir(parents=True)
        plan = TicketPlanFile(folder, console=console([]))
        plan.write("A plan", a_plan(), pack=pack, variant=variant)
        return plan

    def _personal_plan(self, root: Path) -> TicketPlanFile:
        pack = WorkflowPack.model_validate(smallest_pack(self.MINE))
        part = VariantPart(kind=VariantPartKind.WORKFLOW, name=pack.name, version=pack.version, hash=self.HASH)
        return self._plan(root, pack, PersonalVariant(parts=[part], pack=pack))

    def _selection(self, root: Path, own_folder: Path) -> TicketPackSelection:
        return TicketPackSelection(
            root,
            console=console([]),
            packs=WorkflowPackFile(folder=packs_folder(root), version=ENGINE_VERSION),
            proposal=WorkflowPackProposal(root),
            personal=WorkflowPackFile(folder=own_folder, version=ENGINE_VERSION),
        )

    def test_a_personal_pack_the_plan_records_is_read_from_the_own_folder(self, tmp_path: Path) -> None:
        root = write_project(tmp_path)
        own_folder = self._own_folder(root, smallest_pack(self.MINE), self.MINE)
        plan = self._personal_plan(root)

        pack = self._selection(root, own_folder).recorded(plan)

        assert pack == WorkflowPack.model_validate(smallest_pack(self.MINE))

    @pytest.mark.parametrize(
        "variant",
        [
            None,
            PersonalVariant(parts=[VariantPart(kind=VariantPartKind.OVERRIDE, name="agents/planner.md", hash=HASH)]),
        ],
        ids=["no-variant", "variant-without-a-workflow"],
    )
    def test_a_shipped_pack_the_plan_records_is_read_from_the_shipped_packs(
        self, tmp_path: Path, variant: Optional[PersonalVariant]
    ) -> None:
        root = write_project(tmp_path)
        own_folder = self._own_folder(root, {**smallest_pack("quick"), "version": "9"}, "quick")
        plan = self._plan(root, WorkflowPack.model_validate(smallest_pack("quick")), variant)

        pack = self._selection(root, own_folder).recorded(plan)

        assert (pack.name, pack.version) == ("quick", "1")

    def test_a_plan_with_no_variant_and_no_workflow_gives_the_default_pack(self, tmp_path: Path) -> None:
        root = write_project(tmp_path)
        own_folder = self._own_folder(root, {**smallest_pack("default"), "version": "9"}, "default")
        plan = self._plan(root, None, None)

        pack = self._selection(root, own_folder).recorded(plan)

        assert (pack.name, pack.version) == ("default", "1")

    def test_a_personal_pack_that_is_gone_is_refused_by_name(self, tmp_path: Path) -> None:
        root = write_project(tmp_path)
        own_folder = self._own_folder(root, smallest_pack(self.MINE), self.MINE)
        plan = self._personal_plan(root)
        (own_folder / f"{self.MINE}.yaml").unlink()

        with pytest.raises(SETicketPackRefused) as raised:
            self._selection(root, own_folder).recorded(plan)

        assert self.MINE in raised.value.cause

    def test_a_personal_pack_that_lost_its_code_review_is_refused_by_name(self, tmp_path: Path) -> None:
        root = write_project(tmp_path)
        own_folder = self._own_folder(root, smallest_pack(self.MINE), self.MINE)
        plan = self._personal_plan(root)
        write_pack(own_folder, {**smallest_pack_without_step("code-review"), "name": self.MINE}, self.MINE)

        with pytest.raises(SETicketPackRefused) as raised:
            self._selection(root, own_folder).recorded(plan)

        assert self.MINE in raised.value.cause
