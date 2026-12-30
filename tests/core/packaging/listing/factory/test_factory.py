from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path

# First-party imports
from hscaffold.core.packaging.listing.factory.factory import RegistryListingFactory
from hscaffold.core.packaging.listing.listing import RegistryListing


class TestRegistryListingFactory:
    def test_each_call_creates_a_new_listing_that_has_not_run(self, tmp_path: Path) -> None:
        interpreter = Path(sys.executable)
        script = tmp_path / "listing_script.py"
        factory = RegistryListingFactory(interpreter=interpreter, script=script)

        first = factory.create()
        second = factory.create()

        assert first is not second
        for listing in (first, second):
            assert isinstance(listing, RegistryListing)
            assert listing.interpreter == interpreter
            assert listing.script == script
            assert listing.exit_code is None
            assert listing.process is None
