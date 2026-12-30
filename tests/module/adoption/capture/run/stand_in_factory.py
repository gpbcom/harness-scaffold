from __future__ import annotations

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.extension.adapter.capture.capture import Capture
from tests.module.adoption.capture.run.stand_in_capture import StandInCapture


class StandInCaptureFactory(RunnableFactory[Capture]):
    """The factory hook of the run: it gives the stand-in capture it holds."""

    def __init__(self, capture: StandInCapture) -> None:
        super().__init__()
        self.capture = capture

    def create(self) -> Capture:
        return self.capture
