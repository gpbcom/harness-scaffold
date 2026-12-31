from __future__ import annotations

import logging
from pathlib import Path
from typing import Dict

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.model.module.board.schedule.catalog.catalog import BoardScheduleCatalog
from hscaffold.module.board.schedule.catalog.catalog import BoardScheduleCatalogSection
from hscaffold.module.board.schedule.exception import SEScheduleCatalogUnreadableError


class TestBoardScheduleCatalogSection:
    def _section(self, **changes: JsonValue) -> Dict[str, JsonValue]:
        section: Dict[str, JsonValue] = {
            "task-name": "sample-task",
            "prompt": "Call the sample skill.",
            "schedule": "daily at noon",
            "permissions": ["Allow the sample read."],
            "always-allow": ["sample-tool status"],
            "cloud-reason": "A sample cloud run starts from a fresh clone.",
        }
        section.update(changes)
        return section

    def _reader(self, folder: Path, text: str) -> BoardScheduleCatalogSection:
        path = folder / "app.yaml"
        path.write_text(text, encoding="utf-8")
        return BoardScheduleCatalogSection(AppConfigFile(path))

    def _of(self, folder: Path, document: JsonValue) -> BoardScheduleCatalogSection:
        return self._reader(folder, yaml.safe_dump(document))

    def test_the_section_of_the_catalogue_is_board_schedule(self) -> None:
        assert BoardScheduleCatalogSection.SECTION == "board-schedule"

    def test_the_board_schedule_section_of_a_file_is_read(self, tmp_path: Path) -> None:
        catalog = self._of(tmp_path, {"board-schedule": self._section()}).read()

        assert isinstance(catalog, BoardScheduleCatalog)
        assert catalog.task_name == "sample-task"
        assert catalog.always_allow == ["sample-tool status"]

    def test_the_shipped_section_holds_the_scheduled_task(self) -> None:
        catalog = BoardScheduleCatalogSection().read()

        assert isinstance(catalog, BoardScheduleCatalog)
        assert catalog.task_name == "hscaffold-babysit"
        assert "board-babysit" in catalog.prompt
        assert catalog.schedule == "hourly on weekdays"
        assert catalog.permissions
        assert catalog.always_allow == ["hscaffold board watch", "hscaffold doctor"]
        assert "fresh clone" in catalog.cloud_reason

    @pytest.mark.parametrize(
        "document",
        [{"other": {}}, {"board-schedule": []}, {"board-schedule": "board-schedule"}],
        ids=["no-section", "list", "string"],
    )
    def test_a_file_without_a_usable_section_is_refused(
        self, tmp_path: Path, document: JsonValue, caplog: pytest.LogCaptureFixture
    ) -> None:
        with pytest.raises(SEScheduleCatalogUnreadableError):
            self._of(tmp_path, document).read()

        assert any(record.levelno == logging.ERROR for record in caplog.records)

    @pytest.mark.parametrize(
        "changes",
        [
            {"task-name": "Not Kebab"},
            {"prompt": ""},
            {"schedule": ""},
            {"permissions": []},
            {"always-allow": ["hscaffold *"]},
            {"cloud-reason": ""},
            {"unknown-key": True},
        ],
    )
    def test_a_section_the_model_refuses_is_unreadable(self, tmp_path: Path, changes: Dict[str, JsonValue]) -> None:
        with pytest.raises(SEScheduleCatalogUnreadableError):
            self._of(tmp_path, {"board-schedule": self._section(**changes)}).read()

    def test_a_file_that_is_not_yaml_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEScheduleCatalogUnreadableError):
            self._reader(tmp_path, "board-schedule: [unclosed\n").read()

    def test_a_missing_file_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEScheduleCatalogUnreadableError):
            BoardScheduleCatalogSection(AppConfigFile(tmp_path / "absent.yaml")).read()
