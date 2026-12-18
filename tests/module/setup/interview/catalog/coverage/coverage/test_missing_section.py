from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.module.setup.interview.catalog.coverage.coverage import CoverageFile
from hscaffold.module.setup.interview.exception import SEInterviewFileMissing


class TestCoverageFileMissingSection:
    def test_the_message_holds_the_path_of_the_file_without_the_section(self, tmp_path: Path) -> None:
        path = tmp_path / "app.yaml"
        path.write_text("other: {}\n", encoding="utf-8")
        reader = CoverageFile()
        reader.config = AppConfigFile(path)

        with pytest.raises(SEInterviewFileMissing) as raised:
            reader.load()

        assert str(path) in str(raised.value)
        assert "{self.config.path}" not in str(raised.value)
