from __future__ import annotations

# Standard library imports
import asyncio
import json
import sys
import time
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.packaging.listing.listing import RegistryListing


class TestRegistryListing:
    INTERPRETER = Path(sys.executable)
    TIMEOUT_S = 0.5
    LIMIT_S = 10.0

    def _listing(self, folder: Path, body: str) -> RegistryListing:
        script = folder / "listing_script.py"
        script.write_text(body, encoding="utf-8")
        return RegistryListing(interpreter=self.INTERPRETER, script=script)

    def test_the_two_outputs_of_the_script_are_kept_apart(self, tmp_path: Path) -> None:
        body = (
            "import json\n"
            "import sys\n"
            "print(json.dumps({'name': 'tool'}), flush=True)\n"
            "print('a warning', file=sys.stderr, flush=True)\n"
        )
        listing = self._listing(tmp_path, body)

        asyncio.run(listing.execute())

        assert listing.output.strip() == json.dumps({"name": "tool"})
        assert listing.error_output.strip() == "a warning"
        assert listing.exit_code == 0

    def test_a_failing_script_leaves_its_exit_code_and_raises_nothing(self, tmp_path: Path) -> None:
        listing = self._listing(tmp_path, "import sys\nsys.exit(3)\n")

        asyncio.run(listing.execute())

        assert listing.exit_code == 3

    def test_the_arguments_are_the_interpreter_and_the_script(self, tmp_path: Path) -> None:
        listing = self._listing(tmp_path, "")

        assert listing.arguments == [str(self.INTERPRETER), str(tmp_path / "listing_script.py")]

    def test_a_listing_that_runs_past_its_timeout_is_killed(self, tmp_path: Path) -> None:
        listing = self._listing(tmp_path, "import time\ntime.sleep(30)\n")

        async def bounded() -> None:
            await asyncio.wait_for(listing.execute(), self.TIMEOUT_S)

        started = time.monotonic()
        with pytest.raises(TimeoutError):
            asyncio.run(bounded())

        assert time.monotonic() - started < self.LIMIT_S
        assert listing.process is not None
        assert listing.process.returncode is not None

    def test_an_interpreter_that_does_not_exist_is_reported(self, tmp_path: Path) -> None:
        listing = RegistryListing(interpreter=tmp_path / "no-such-python", script=tmp_path / "listing_script.py")

        with pytest.raises(FileNotFoundError):
            asyncio.run(listing.execute())

    def test_a_listing_can_be_closed_before_it_is_initialised(self, tmp_path: Path) -> None:
        listing = self._listing(tmp_path, "")

        asyncio.run(listing.close())

        assert listing.process is None

    def test_a_listing_that_has_not_run_holds_no_result(self, tmp_path: Path) -> None:
        listing = self._listing(tmp_path, "")

        assert listing.exit_code is None
        assert listing.output == ""
        assert listing.error_output == ""
        assert listing.process is None
