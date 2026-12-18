"""A file that does not merge onto ``origin/develop`` hands its owner the 3-way merge and the hunks that conflict.

On T6.05 (2026-12-18) the ``onto develop`` failure of ``src/hscaffold/command/README.md`` only told its doc-writer to
merge develop's version into the change. The doc-writer wrote the file again and kept its own wording in the one
paragraph develop had also changed, so three check rounds failed on the same file and the run stopped, although the
rest of develop's changes merged cleanly. Here the ticket and ``develop`` change the same paragraph of a guide, and
other lines apart.
"""

from __future__ import annotations

# Standard library imports
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from tests.harness.checks.pre_push.helpers import copy_checks, git

TICKET = "T9.09"
GUIDE = "docs/guide.md"
MERGE = f"docs/tickets/{TICKET}/tests-evidences/onto-develop/docs-guide.md.merge"
BASE_TEXT = (
    "# Guide\n\nThe guide opens here.\n\n"
    "The command reads the configuration and writes the files.\n\n"
    "## Usage\n\nRun it.\n\n## Notes\n\nThe end.\n"
)
DEVELOP_PARAGRAPH = "The command reads the configuration, checks it and writes the managed files."
TICKET_PARAGRAPH = "The command reads the project's configuration and writes every file."
DEVELOP_TEXT = BASE_TEXT.replace(
    "The command reads the configuration and writes the files.", DEVELOP_PARAGRAPH
).replace("The end.", "The end of the guide.")
TICKET_TEXT = BASE_TEXT.replace("The command reads the configuration and writes the files.", TICKET_PARAGRAPH).replace(
    "Run it.", "Run it.\nRun it from the root of the project."
)
UV_STAND_IN = "import sys\nsys.exit(0)\n"


def commit(repo: Path, files: Dict[str, str], message: str) -> None:
    for name, text in files.items():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text(text, encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", message)


def a_ticket_and_develop(tmp_path: Path, develop_text: str) -> Tuple[Path, Path]:
    """Return the shared branch's clone, ``develop`` having moved to ``develop_text`` after it left, and the folder of
    the stand-in tools."""
    upstream = tmp_path / "origin"
    upstream.mkdir()
    git(upstream, "init", "-q", "-b", "develop")
    copy_checks(upstream, {".claude/scripts/tickets/ticket_refs.py": "import sys\n", GUIDE: BASE_TEXT})
    commit(upstream, {}, "base")
    main = tmp_path / "main"
    git(tmp_path, "clone", "-q", "-b", "develop", str(upstream), str(main))
    git(main, "checkout", "-q", "-b", "feature/tickets")
    commit(main, {"docs/other-ticket.md": "Another ticket, its pull request open.\n"}, "T9.01: another ticket")
    state = main / ".git" / "erp" / TICKET
    state.mkdir(parents=True)
    (state / "state.json").write_text(
        json.dumps({"ticket": TICKET, "paths": ["docs/guide.md", f"docs/tickets/{TICKET}/"]}), encoding="utf-8"
    )
    (main / f"docs/tickets/{TICKET}/PROGRESS.md").parent.mkdir(parents=True)
    (main / f"docs/tickets/{TICKET}/PROGRESS.md").write_text("# Progress\n", encoding="utf-8")
    commit(upstream, {GUIDE: develop_text}, "develop changes the guide")
    tools = tmp_path / "bin"
    tools.mkdir()
    (tools / "uv").write_text(f"#!{sys.executable}\n{UV_STAND_IN}", encoding="utf-8")
    (tools / "uv").chmod(0o755)
    return main, tools


def verify(repo: Path, tools: Path) -> JsonTypes.Object:
    env: Dict[str, str] = {**os.environ, "PATH": f"{tools}{os.pathsep}{os.environ['PATH']}"}
    result = subprocess.run(
        [sys.executable, str(repo / ".claude/scripts/tickets/checks.py"), "--ticket", TICKET, "--no-reuse"],
        cwd=repo,
        capture_output=True,
        text=True,
        check=False,
        env=env,
        timeout=120,
    )
    verdict: JsonTypes.Object = json.loads(result.stdout.splitlines()[-1])
    return verdict


def onto_develop_failures(verdict: JsonTypes.Object) -> List[JsonTypes.Object]:
    listed = verdict["failures"]
    assert isinstance(listed, list)
    return [failure for failure in listed if isinstance(failure, dict) and failure["check"] == "onto develop"]


class TestChecksOntoDevelopMerge:
    def test_a_paragraph_both_changed_writes_the_merge_and_quotes_both_sides_of_its_hunk(self, tmp_path: Path) -> None:
        main, tools = a_ticket_and_develop(tmp_path, DEVELOP_TEXT)
        (main / GUIDE).write_text(TICKET_TEXT, encoding="utf-8")
        found = onto_develop_failures(verify(main, tools))
        assert [failure["file"] for failure in found] == [GUIDE]
        detail = str(found[0]["detail"])
        merge = (main / MERGE).read_text(encoding="utf-8")
        assert "<<<<<<< ticket" in merge
        assert ">>>>>>> origin/develop" in merge
        assert "The end of the guide." in merge
        assert "Run it from the root of the project." in merge
        assert MERGE in detail
        assert ": 1 conflicting hunk." in detail
        ticket_side, develop_side = detail.split("the ticket's side:")[1].split("develop's side:")
        assert TICKET_PARAGRAPH in ticket_side
        assert DEVELOP_PARAGRAPH not in ticket_side
        assert DEVELOP_PARAGRAPH in develop_side
        assert TICKET_PARAGRAPH not in develop_side
        assert "equals develop's text or the base text" in detail
        assert "keep develop's wording in those hunks" in detail

    def test_the_change_merges_once_its_hunk_keeps_develop_s_wording_and_the_old_merge_is_removed(
        self, tmp_path: Path
    ) -> None:
        main, tools = a_ticket_and_develop(tmp_path, DEVELOP_TEXT)
        (main / GUIDE).write_text(TICKET_TEXT, encoding="utf-8")
        assert onto_develop_failures(verify(main, tools))
        assert (main / MERGE).is_file()
        (main / GUIDE).write_text(TICKET_TEXT.replace(TICKET_PARAGRAPH, DEVELOP_PARAGRAPH), encoding="utf-8")
        verdict = verify(main, tools)
        assert onto_develop_failures(verdict) == []
        assert "onto develop" in verdict["passed_checks"]  # type: ignore[operator]
        assert not (main / MERGE).parent.exists()

    def test_a_file_that_merges_cleanly_gives_no_failure_and_no_merge(self, tmp_path: Path) -> None:
        main, tools = a_ticket_and_develop(tmp_path, DEVELOP_TEXT)
        (main / GUIDE).write_text(BASE_TEXT.replace("Run it.", "Run it.\nRun it from the root."), encoding="utf-8")
        verdict = verify(main, tools)
        assert onto_develop_failures(verdict) == []
        assert "onto develop" in verdict["passed_checks"]  # type: ignore[operator]
        assert not (main / MERGE).parent.exists()

    def test_a_long_hunk_is_cut_to_a_sane_length_and_its_detail_reaches_the_verdict_whole(self, tmp_path: Path) -> None:
        long_develop = "\n".join(f"Develop's line {number} of a long paragraph, written again." for number in range(40))
        long_ticket = "\n".join(
            f"The ticket's line {number} of a long paragraph, written again." for number in range(40)
        )
        paragraph = "The command reads the configuration and writes the files."
        main, tools = a_ticket_and_develop(tmp_path, BASE_TEXT.replace(paragraph, long_develop))
        (main / GUIDE).write_text(BASE_TEXT.replace(paragraph, long_ticket), encoding="utf-8")
        found = onto_develop_failures(verify(main, tools))
        detail = str(found[0]["detail"])
        assert len(detail) > 1500
        assert "The ticket's line 0 of a long paragraph" in detail
        assert "Develop's line 0 of a long paragraph" in detail
        assert "more lines in the merge file]" in detail
        assert "Develop's line 39 of a long paragraph" not in detail
        assert len(detail) < 6000
        assert "Develop's line 39 of a long paragraph" in (main / MERGE).read_text(encoding="utf-8")
