from __future__ import annotations

import shutil
from pathlib import Path
from typing import ClassVar, List, Tuple

import pytest
import yaml

from tests.e2e.benchmark.sample.sample import SampleProject
from tests.e2e.replay.reference.suite import ReferenceSuite
from tests.e2e.replay.reference.ticket import FrozenTicket


class TestReferenceSuite:
    SHIPPED: ClassVar[Tuple[str, ...]] = ("reading", "archive", "monthly")

    def _frozen(self, root: Path, count: int) -> List[str]:
        names = [f"ticket-{number}" for number in range(1, count + 1)]
        for number, name in enumerate(names, start=1):
            shutil.copytree(FrozenTicket.FOLDER / "reading", root / name)
            self._identify(root / name, f"T9.0{number}")
        return names

    def _identify(self, folder: Path, ticket_id: str) -> None:
        descriptor = folder / "ticket.yaml"
        document = yaml.safe_load(descriptor.read_text(encoding="utf-8"))
        document["id"] = ticket_id
        descriptor.write_text(yaml.safe_dump(document, sort_keys=False), encoding="utf-8")

    def test_the_shipped_suite_passes_the_check(self) -> None:
        suite = ReferenceSuite(self.SHIPPED)

        suite.check()

        assert suite.names == list(self.SHIPPED)
        assert suite.folder == FrozenTicket.FOLDER

    def test_the_tickets_come_in_the_order_given(self) -> None:
        names = ["monthly", "reading", "archive"]

        tickets = ReferenceSuite(names).tickets()

        assert [ticket.name for ticket in tickets] == names
        assert [ticket.ticket_id() for ticket in tickets] == ["T1.03", "T1.01", "T1.02"]

    def test_every_sample_is_one_of_the_head_to_head(self) -> None:
        samples = {ticket.sample() for ticket in ReferenceSuite(self.SHIPPED).tickets()}

        assert samples <= set(SampleProject.NAMES)

    def test_the_bounds_are_three_and_five_tickets(self) -> None:
        assert (ReferenceSuite.TICKETS_MIN, ReferenceSuite.TICKETS_MAX) == (3, 5)

    @pytest.mark.parametrize("count", [3, 5])
    def test_a_count_within_the_bounds_passes_the_check(self, count: int, tmp_path: Path) -> None:
        names = self._frozen(tmp_path, count)

        ReferenceSuite(names, tmp_path).check()

    @pytest.mark.parametrize("count", [2, 6])
    def test_a_count_outside_the_bounds_is_refused(self, count: int, tmp_path: Path) -> None:
        names = self._frozen(tmp_path, count)

        with pytest.raises(ValueError, match=r"\b5\b"):
            ReferenceSuite(names, tmp_path).check()

    def test_a_repeated_name_is_refused(self, tmp_path: Path) -> None:
        names = self._frozen(tmp_path, 3)

        with pytest.raises(ValueError, match="ticket-1"):
            ReferenceSuite([*names, names[0]], tmp_path).check()

    def test_a_repeated_ticket_id_is_refused(self, tmp_path: Path) -> None:
        names = self._frozen(tmp_path, 3)
        self._identify(tmp_path / names[2], "T9.01")

        with pytest.raises(ValueError, match=r"T9\.01"):
            ReferenceSuite(names, tmp_path).check()

    def test_a_ticket_that_fails_its_check_is_refused(self, tmp_path: Path) -> None:
        names = self._frozen(tmp_path, 3)
        (tmp_path / names[1] / "TICKET.md").unlink()

        with pytest.raises(ValueError, match=r"TICKET\.md"):
            ReferenceSuite(names, tmp_path).check()
