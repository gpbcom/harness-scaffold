from __future__ import annotations

# Standard library imports
import sys

# First-party imports
from hscaffold.core.packaging.process.factory.factory import PackagingProcessFactory
from hscaffold.core.packaging.process.process import PackagingProcess


class TestPackagingProcessFactory:
    def test_each_call_creates_a_new_process_that_has_not_run(self) -> None:
        arguments = [sys.executable, "-c", "pass"]
        factory = PackagingProcessFactory(arguments)

        first = factory.create()
        second = factory.create()

        assert first is not second
        for process in (first, second):
            assert isinstance(process, PackagingProcess)
            assert process.arguments == arguments
            assert process.exit_code is None
            assert process.process is None
