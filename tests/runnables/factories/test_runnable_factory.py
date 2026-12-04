from __future__ import annotations

from logging import getLogger

from hscaffold.runnables.factories.runnable_factory import RunnableFactory
from tests.runnables.factories.recording_runnable_factory import RecordingRunnableFactory


class TestRunnableFactory:
    def test_create_builds_a_new_runnable_not_yet_initialised(self) -> None:
        factory = RecordingRunnableFactory("run")
        first, second = factory.create(), factory.create()
        assert first is not second
        assert first.steps == []
        assert first.fail_at == "run"

    def test_without_a_logger_the_factory_makes_its_own(self) -> None:
        assert RecordingRunnableFactory().logger is getLogger("hscaffold.runnables.factories.runnable_factory")

    def test_create_is_abstract(self) -> None:
        assert RunnableFactory.__abstractmethods__ == frozenset({"create"})
