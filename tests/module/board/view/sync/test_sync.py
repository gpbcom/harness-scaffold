from __future__ import annotations

# Standard library imports
import asyncio
import logging
import subprocess
from logging import getLogger
from pathlib import Path
from typing import List, Optional, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolError,
    SEProjectToolRateLimitedError,
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)
from hscaffold.model.module.board.cache.cache import BoardCache
from hscaffold.module.board.move.cache.cache import BoardCacheFile
from hscaffold.module.board.view.sync.sync import BoardSync
from tests.module.board.view.sync.stand_in_tool import ListingTool

LOGGER_NAME = "tests.board-sync"


def an_item(
    roadmap_id: str, column: Optional[TicketState] = None, closed: bool = False, title: str = "A title"
) -> BoardItem:
    return BoardItem(roadmap_id=roadmap_id, kind=BoardItemKind.TICKET, title=title, column=column, closed=closed)


def listed_items() -> List[BoardItem]:
    return [
        an_item("T6.01", TicketState.DONE, closed=True, title="a-title-never-logged"),
        an_item("T6.02", TicketState.RUNNING),
        an_item("T6.03"),
    ]


def an_old_cache() -> BoardCache:
    return BoardCache.model_validate(
        {
            "entries": [{"roadmap-id": "T5.01", "column": "done", "closed": True}],
            "pending": [{"roadmap-id": "T6.02", "state": "done"}],
        }
    )


def fresh_cache() -> BoardCache:
    return BoardCache.model_validate(
        {
            "entries": [
                {"roadmap-id": "T6.01", "column": "done", "closed": True},
                {"roadmap-id": "T6.02", "column": "running", "closed": False},
                {"roadmap-id": "T6.03", "column": None, "closed": False},
            ],
            "pending": [{"roadmap-id": "T6.02", "state": "done"}],
        }
    )


def a_failure(error_class: Type[SEProjectToolError]) -> SEProjectToolError:
    return error_class("stand-in", "list_items", "a-cause-never-logged.", "Try again later.")


def git(root: Path, *arguments: str) -> str:
    done = subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True, text=True)
    return done.stdout


def a_repository(root: Path) -> BoardCacheFile:
    git(root, "init", "--quiet")
    git(root, "config", "user.name", "Tester")
    git(root, "config", "user.email", "tester@example.com")
    git(root, "config", "commit.gpgsign", "false")
    (root / "tracked.txt").write_text("tracked\n", encoding="utf-8")
    git(root, "add", "--all")
    git(root, "commit", "--quiet", "--message", "Start")
    return BoardCacheFile(root)


def a_sync(tool: ListingTool, cache_file: BoardCacheFile) -> BoardSync:
    return BoardSync(tool, cache_file, getLogger(LOGGER_NAME))


def warnings_of_the_sync(caplog: pytest.LogCaptureFixture) -> List[str]:
    return [
        record.getMessage()
        for record in caplog.records
        if record.name == LOGGER_NAME and record.levelno == logging.WARNING
    ]


class TestBoardSync:
    def test_the_fresh_cache_holds_each_item_and_keeps_the_pending_moves(self, tmp_path: Path) -> None:
        sync = a_sync(ListingTool(listed_items()), a_repository(tmp_path))

        assert asyncio.run(sync.sync(an_old_cache())) == fresh_cache()

    def test_the_tool_is_asked_for_its_items_once(self, tmp_path: Path) -> None:
        tool = ListingTool(listed_items())

        asyncio.run(a_sync(tool, a_repository(tmp_path)).sync(BoardCache()))

        assert tool.listings == 1

    def test_the_first_item_of_a_roadmap_id_seen_twice_is_kept(self, tmp_path: Path) -> None:
        tool = ListingTool([an_item("T6.01", TicketState.RUNNING), an_item("T6.01", TicketState.DONE, closed=True)])

        cache = asyncio.run(a_sync(tool, a_repository(tmp_path)).sync(BoardCache()))

        assert cache is not None
        assert [(entry.roadmap_id, entry.column, entry.closed) for entry in cache.entries] == [
            ("T6.01", TicketState.RUNNING, False)
        ]

    def test_a_tool_with_no_item_empties_the_entries_and_keeps_the_pending_moves(self, tmp_path: Path) -> None:
        cache = asyncio.run(a_sync(ListingTool(), a_repository(tmp_path)).sync(an_old_cache()))

        assert cache == BoardCache(pending=an_old_cache().pending)

    def test_the_fresh_cache_is_written_under_the_git_folder(self, tmp_path: Path) -> None:
        cache_file = a_repository(tmp_path)
        cache_file.write(an_old_cache())

        asyncio.run(a_sync(ListingTool(listed_items()), cache_file).sync(an_old_cache()))

        assert (tmp_path / ".git" / "hscaffold" / "board-items.json").is_file()
        assert BoardCacheFile(tmp_path).read() == fresh_cache()

    def test_a_sync_changes_no_file_that_git_sees(self, tmp_path: Path) -> None:
        cache_file = a_repository(tmp_path)
        before = git(tmp_path, "status", "--porcelain", "--untracked-files=all")

        asyncio.run(a_sync(ListingTool(listed_items()), cache_file).sync(BoardCache()))

        assert git(tmp_path, "status", "--porcelain", "--untracked-files=all") == before

    @pytest.mark.parametrize(
        "error_class",
        [
            SEProjectToolError,
            SEProjectToolRateLimitedError,
            SEProjectToolRefusedError,
            SEProjectToolUnauthorizedError,
            SEProjectToolUnreachableError,
        ],
    )
    def test_a_failing_tool_gives_none_and_leaves_the_old_cache_file(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, error_class: Type[SEProjectToolError]
    ) -> None:
        cache_file = a_repository(tmp_path)
        cache_file.write(an_old_cache())
        old_bytes = cache_file.path().read_bytes()
        sync = a_sync(ListingTool(failure=a_failure(error_class)), cache_file)

        with caplog.at_level(logging.DEBUG):
            cache = asyncio.run(sync.sync(an_old_cache()))

        assert cache is None
        assert cache_file.path().read_bytes() == old_bytes
        warnings = warnings_of_the_sync(caplog)
        assert len(warnings) == 1
        assert error_class.__name__ in warnings[0]
        assert "a-cause-never-logged" not in caplog.text

    def test_a_failing_tool_creates_no_cache_file(self, tmp_path: Path) -> None:
        cache_file = a_repository(tmp_path)
        tool = ListingTool(failure=a_failure(SEProjectToolUnreachableError))

        assert asyncio.run(a_sync(tool, cache_file).sync(BoardCache())) is None
        assert not cache_file.path().exists()

    def test_an_unwritable_cache_still_gives_the_fresh_cache(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        cache_file = a_repository(tmp_path)
        (tmp_path / ".git" / "hscaffold").write_text("not a folder", encoding="utf-8")
        sync = a_sync(ListingTool(listed_items()), cache_file)

        with caplog.at_level(logging.DEBUG):
            cache = asyncio.run(sync.sync(an_old_cache()))

        assert cache == fresh_cache()
        assert len(warnings_of_the_sync(caplog)) == 1

    def test_no_item_content_is_logged(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        sync = a_sync(ListingTool(listed_items()), a_repository(tmp_path))

        with caplog.at_level(logging.DEBUG):
            asyncio.run(sync.sync(an_old_cache()))

        assert "a-title-never-logged" not in caplog.text
