from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Tuple

from hscaffold.engine.orchestrator.fix.router.router import FixRouter
from hscaffold.model.engine.orchestrator.fix.blocker.blocker import FixBlocker
from hscaffold.model.engine.orchestrator.fix.routing.route.route import FixRoute
from hscaffold.model.engine.orchestrator.fix.routing.routing import FixRouting
from tests.module.ticket.verdict.verdict.helpers import UNOWNED, a_written_file, sample_tasks

RAN = ["K01", "K02", "K03"]


def key(blocker: FixBlocker) -> Tuple[Optional[str], Optional[int], str]:
    """Give what tells a blocker apart: its file, line and text."""
    return blocker.file, blocker.line, blocker.text


class TestVerdictRoute:
    def _routing(self, tmp_path: Path) -> Tuple[List[FixBlocker], FixRouting]:
        blockers = a_written_file(tmp_path).blockers()
        return blockers, FixRouter(sample_tasks()).route(blockers, RAN)

    def _by_task(self, entries: List[FixRoute]) -> Dict[str, List[FixBlocker]]:
        return {entry.task_id: entry.blockers for entry in entries}

    def test_a_failure_in_a_file_goes_to_the_owner_of_the_file(self, tmp_path: Path) -> None:
        _, routing = self._routing(tmp_path)

        assert {(blocker.file, blocker.line) for blocker in self._by_task(routing.routes)["K01"]} >= {
            ("src/pkg/a.py", 3)
        }
        assert {(blocker.file, blocker.line) for blocker in self._by_task(routing.routes)["K02"]} >= {
            ("src/pkg/b.py", 9),
            ("src/pkg/b.py", 7),
        }

    def test_a_failure_in_the_root_file_goes_to_its_owner(self, tmp_path: Path) -> None:
        _, routing = self._routing(tmp_path)

        assert [blocker.file for blocker in self._by_task(routing.routes)["K03"]] == ["pyproject.toml"]

    def test_a_failure_whose_owner_has_not_run_is_kept_and_not_routed(self, tmp_path: Path) -> None:
        _, routing = self._routing(tmp_path)

        assert "K04" not in self._by_task(routing.routes)
        kept = self._by_task(routing.kept)
        assert len(kept["K04"]) == 20
        assert {blocker.file for blocker in kept["K04"]} == {"tests/test_a.py"}

    def test_a_failure_in_a_file_no_task_owns_becomes_an_assumption_naming_it(self, tmp_path: Path) -> None:
        blockers, routing = self._routing(tmp_path)

        assert any(UNOWNED in assumption for assumption in routing.assumptions)
        routed = [
            key(blocker)
            for group in [entry.blockers for entry in [*routing.routes, *routing.kept]]
            for blocker in group
        ]
        assert not any(file == UNOWNED for file, _, _ in routed)
        assert any(blocker.file == UNOWNED for blocker in blockers)

    def test_every_failure_of_the_run_is_routed_kept_or_assumed_and_none_is_lost(self, tmp_path: Path) -> None:
        blockers, routing = self._routing(tmp_path)

        accounted = [
            key(blocker)
            for group in [entry.blockers for entry in [*routing.routes, *routing.kept]]
            for blocker in group
        ]
        for blocker in blockers:
            if blocker.file is None:
                continue
            if blocker.file == UNOWNED:
                assert any(blocker.file in assumption for assumption in routing.assumptions)
            else:
                assert key(blocker) in accounted

    def test_a_blocker_with_no_file_is_never_dropped_silently(self, tmp_path: Path) -> None:
        blockers, routing = self._routing(tmp_path)

        assert [blocker for blocker in blockers if blocker.file is None]
        assert routing.assumptions

    def test_routing_the_file_again_gives_the_same_routes(self, tmp_path: Path) -> None:
        file = a_written_file(tmp_path)
        router = FixRouter(sample_tasks())

        first = router.route(file.blockers(), RAN)
        second = router.route(file.blockers(), RAN)

        assert first == second

    def test_every_owner_has_run_so_nothing_is_kept(self, tmp_path: Path) -> None:
        blockers = a_written_file(tmp_path).blockers()

        routing = FixRouter(sample_tasks()).route(blockers, ["K01", "K02", "K03", "K04"])

        assert routing.kept == []
        assert len(self._by_task(routing.routes)["K04"]) == 20
