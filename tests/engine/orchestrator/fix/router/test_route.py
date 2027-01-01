from __future__ import annotations

# Standard library imports
from typing import Dict, List

# First-party imports
from hscaffold.engine.orchestrator.fix.router.router import FixRouter
from hscaffold.model.engine.orchestrator.fix.blocker.blocker import FixBlocker
from hscaffold.model.engine.orchestrator.fix.routing.route.route import FixRoute
from tests.engine.orchestrator.fix.router.stand_in_review import StandInReview


class TestRoute:
    def routed(self, routes: List[FixRoute]) -> Dict[str, List[FixBlocker]]:
        return {route.task_id: route.blockers for route in routes}

    def test_a_blocker_naming_a_check_goes_to_the_owners_of_the_files_its_text_names(self) -> None:
        review = StandInReview()
        routing = FixRouter(review.tasks()).route([review.by_check()], ["K01", "K02", "K03"])
        assert [b.file for b in self.routed(routing.routes)["K01"]] == ["src/pkg/a.py"]
        assert [b.file for b in self.routed(routing.routes)["K02"]] == ["pyproject.toml"]
        assert routing.assumptions == []

    def test_the_owner_of_a_dot_folder_file_receives_its_blocker(self) -> None:
        tasks = [StandInReview().task("K04", [".github/workflows/ci.yml"])]
        blocker = FixBlocker(source="checks", check="lint", text="Fails in .github/workflows/ci.yml:3.")
        routing = FixRouter(tasks).route([blocker], ["K04"])
        assert [b.file for b in self.routed(routing.routes)["K04"]] == [".github/workflows/ci.yml"]
        assert routing.assumptions == []

    def test_a_file_blocker_goes_to_its_owner(self) -> None:
        review = StandInReview()
        routing = FixRouter(review.tasks()).route([review.by_file()], ["K01"])
        assert self.routed(routing.routes) == {"K01": [review.by_file()]}

    def test_an_owner_that_did_not_run_keeps_the_blocker(self) -> None:
        review = StandInReview()
        routing = FixRouter(review.tasks()).route([review.by_check()], ["K01"])
        assert list(self.routed(routing.routes)) == ["K01"]
        assert [b.file for b in self.routed(routing.kept)["K02"]] == ["pyproject.toml"]

    def test_a_path_matching_no_glob_goes_to_its_closest_owner(self) -> None:
        review = StandInReview()
        routing = FixRouter(review.tasks()).route([review.near()], ["K01"])
        assert self.routed(routing.routes) == {"K01": [review.near()]}

    def test_a_path_no_task_owns_becomes_one_assumption(self) -> None:
        review = StandInReview()
        routing = FixRouter(review.tasks()).route([review.unowned(), review.unowned()], ["K01", "K02", "K03"])
        assert self.routed(routing.routes) == {}
        assert self.routed(routing.kept) == {}
        assert routing.assumptions == [FixRouter.ASSUMPTION.format(path="elsewhere/zzz/other.py")]

    def test_a_blocker_naming_no_file_becomes_the_unnamed_assumption(self) -> None:
        review = StandInReview()
        routing = FixRouter(review.tasks()).route([review.unnamed(), review.unnamed()], ["K01"])
        assert self.routed(routing.routes) == {}
        assert routing.assumptions == [FixRouter.UNNAMED.format(source="lint")]

    def test_a_brace_group_glob_routes_its_files(self) -> None:
        blocker = FixBlocker(source="review", file="src/brace/y.py", text="Wrong.")
        routing = FixRouter(StandInReview().tasks()).route([blocker], ["K03"])
        assert self.routed(routing.routes) == {"K03": [blocker]}

    def test_routing_twice_gives_an_equal_result(self) -> None:
        review = StandInReview()
        router = FixRouter(review.tasks())
        ran = ["K01", "K03"]
        assert router.route(review.blockers(), ran) == router.route(review.blockers(), ran)

    def test_no_blockers_give_an_empty_routing(self) -> None:
        routing = FixRouter(StandInReview().tasks()).route([], ["K01"])
        assert routing.empty
