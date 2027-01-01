from __future__ import annotations

# Standard library imports
import asyncio
import sys
import time
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.packaging.process.process import PackagingProcess


class TestPackagingProcess:
    TIMEOUT_S = 0.5
    LIMIT_S = 10.0

    def _program(self, body: str) -> List[str]:
        return [sys.executable, "-c", body]

    def test_the_arguments_are_kept_as_given(self) -> None:
        arguments = [sys.executable, "-c", "pass", "a value with spaces", "$HOME"]

        process = PackagingProcess(arguments)

        assert process.arguments == arguments

    def test_the_two_outputs_of_the_program_are_kept_apart(self) -> None:
        body = "import sys\nprint('a result', flush=True)\nprint('a warning', file=sys.stderr, flush=True)\n"
        process = PackagingProcess(self._program(body))

        asyncio.run(process.execute())

        assert process.output.strip() == "a result"
        assert process.error_output.strip() == "a warning"
        assert process.exit_code == 0

    def test_a_failing_program_leaves_its_exit_code_and_raises_nothing(self) -> None:
        process = PackagingProcess(self._program("import sys\nsys.exit(3)\n"))

        asyncio.run(process.execute())

        assert process.exit_code == 3

    def test_output_that_is_not_utf_8_is_decoded_with_replacement_characters(self) -> None:
        body = "import sys\nsys.stdout.buffer.write(b'out\\xff')\nsys.stderr.buffer.write(b'err\\xfe')\n"
        process = PackagingProcess(self._program(body))

        asyncio.run(process.execute())

        assert process.output == "out\ufffd"
        assert process.error_output == "err\ufffd"

    def test_a_program_that_does_not_exist_is_reported(self, tmp_path: Path) -> None:
        process = PackagingProcess([str(tmp_path / "no-such-program")])

        with pytest.raises(FileNotFoundError):
            asyncio.run(process.execute())

    def test_a_process_that_runs_past_its_timeout_is_killed(self) -> None:
        process = PackagingProcess(self._program("import time\ntime.sleep(30)\n"))

        async def bounded() -> None:
            await asyncio.wait_for(process.execute(), self.TIMEOUT_S)

        started = time.monotonic()
        with pytest.raises(TimeoutError):
            asyncio.run(bounded())

        assert time.monotonic() - started < self.LIMIT_S
        assert process.process is not None
        assert process.process.returncode is not None

    def test_a_process_can_be_closed_before_it_is_initialised(self) -> None:
        process = PackagingProcess(self._program("pass"))

        asyncio.run(process.close())

        assert process.process is None

    def test_a_process_that_has_not_run_holds_no_result(self) -> None:
        process = PackagingProcess(self._program("pass"))

        assert process.output == ""
        assert process.error_output == ""
        assert process.exit_code is None
        assert process.process is None
