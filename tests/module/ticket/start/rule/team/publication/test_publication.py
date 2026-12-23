from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.ticket.start.rule.team.publication.publication import StartPublication

TICKET = "T6.10"
OTHER = "T6.11"
MARKER = "<!-- hscaffold-start: T6.10 -->"
HEADER = f"{MARKER}\n\nThe areas and plan files of T6.10, published by its start rule:\n"


class TestStartPublication:
    def test_the_body_holds_the_marker_the_heading_and_one_line_per_path(self) -> None:
        body = StartPublication().body(TICKET, ["src/b.py", "src/a.py"])
        assert body == f"{HEADER}\n- `src/a.py`\n- `src/b.py`\n"

    def test_a_body_with_no_path_ends_after_the_heading(self) -> None:
        assert StartPublication().body(TICKET, []) == HEADER

    @pytest.mark.parametrize(
        ("paths", "written"),
        [
            (["src/b.py", "src/a.py", "src/b.py"], ["src/a.py", "src/b.py"]),
            (["src\\hscaffold\\module\\ticket\\"], ["src/hscaffold/module/ticket/"]),
            (["src\\a.py", "src/a.py"], ["src/a.py"]),
            (["  src/a.py \n", "src/a.py"], ["src/a.py"]),
            (["", "   ", "src/a.py"], ["src/a.py"]),
        ],
        ids=["sorted-and-unique", "windows-path", "same-path-written-both-ways", "stripped", "empty-left-out"],
    )
    def test_the_paths_are_normalised_before_they_are_written(self, paths: List[str], written: List[str]) -> None:
        lines = "".join(f"- `{path}`\n" for path in written)
        assert StartPublication().body(TICKET, paths) == f"{HEADER}\n{lines}"

    @pytest.mark.parametrize(
        ("paths", "read"),
        [
            (["src/b.py", "src/a.py"], ["src/a.py", "src/b.py"]),
            (["docs\\specs\\", "pyproject.toml"], ["docs/specs/", "pyproject.toml"]),
            (["docs/a page.md"], ["docs/a page.md"]),
        ],
        ids=["two-files", "windows-folder", "name-with-a-space"],
    )
    def test_the_paths_read_back_are_the_ones_written(self, paths: List[str], read: List[str]) -> None:
        publication = StartPublication()
        assert publication.paths(TICKET, [publication.body(TICKET, paths)]) == read

    @pytest.mark.parametrize(
        "comment",
        [
            f"{HEADER}\n- `src/b.py`\n- `src/a.py`\n",
            f"\n\n  {MARKER}  \n\n- `src/b.py`\n- `src/a.py`\n",
            f"{MARKER}\nEdited by hand.\n- `src/b.py`\n- not a path line\n- `src/a.py`\n",
        ],
        ids=["out-of-order", "blank-lines-and-spaces-before-the-marker", "other-lines-ignored"],
    )
    def test_a_record_gives_its_path_lines_sorted(self, comment: str) -> None:
        assert StartPublication().paths(TICKET, [comment]) == ["src/a.py", "src/b.py"]

    def test_the_last_record_of_the_ticket_wins(self) -> None:
        publication = StartPublication()
        comments = [
            publication.body(TICKET, ["src/old.py"]),
            publication.body(TICKET, ["src/new.py"]),
            publication.body(OTHER, ["src/other.py"]),
            "Looks good to me.",
        ]
        assert publication.paths(TICKET, comments) == ["src/new.py"]

    @pytest.mark.parametrize(
        "comments",
        [
            [],
            [""],
            ["Looks good to me.\n\n- `src/a.py`\n"],
            [f"<!-- hscaffold-start: {OTHER} -->\n\n- `src/a.py`\n"],
            ["<!-- hscaffold-start: T6.1 -->\n\n- `src/a.py`\n"],
            [f"Quoting the record:\n\n{MARKER}\n\n- `src/a.py`\n"],
        ],
        ids=["no-comment", "empty-comment", "ordinary-comment", "other-ticket", "shorter-id", "marker-not-first"],
    )
    def test_comments_with_no_record_of_the_ticket_give_none(self, comments: List[str]) -> None:
        assert StartPublication().paths(TICKET, comments) is None

    def test_a_record_with_no_path_gives_an_empty_list(self) -> None:
        publication = StartPublication()
        comments = [publication.body(TICKET, ["src/old.py"]), publication.body(TICKET, [])]
        assert publication.paths(TICKET, comments) == []
