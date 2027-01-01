from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Tuple

import pytest

from tests.module.ticket.done.check.helpers import HARNESS_YAML
from tests.module.ticket.done.check.push.helpers import (
    ROOT_FILES,
    a_covered_project,
    move_base,
    run_full,
    run_push,
)
from tests.module.ticket.done.check.reuse.helpers import PACK_CHECKS, mark_evidence, rewritten, verdict_file

ALL_RAN = dict.fromkeys(PACK_CHECKS, True)


class TestDoneCheckPushRerun:
    @pytest.mark.parametrize(
        ("name", "text"),
        [("src/feature.py", "x = 2\n"), ("src/feature.py", "x = 1\r\n"), ("tests/test_feature.py", "\n")],
    )
    def test_one_changed_byte_of_an_own_file_runs_every_check_again(self, tmp_path: Path, name: str, text: str) -> None:
        root = a_covered_project(tmp_path)
        run_full(root)
        marked = mark_evidence(root)
        move_base(tmp_path, root)
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_bytes(text.encode("utf-8"))

        report = run_push(root)

        assert not report.reused
        assert rewritten(marked) == ALL_RAN
        assert verdict_file(root).read().reuse is None

    @pytest.mark.parametrize(
        ("name", "text"),
        [
            ("uv.lock", ROOT_FILES["uv.lock"] + "# changed\n"),
            ("pyproject.toml", ROOT_FILES["pyproject.toml"] + "# changed\n"),
            ("harness.yaml", HARNESS_YAML % "true" + "# changed\n"),
            (".hscaffold/overrides/note.txt", "An override.\n"),
        ],
    )
    def test_a_changed_file_of_the_checks_runs_every_check_again(self, tmp_path: Path, name: str, text: str) -> None:
        root = a_covered_project(tmp_path)
        run_full(root)
        first = verdict_file(root).read()
        marked = mark_evidence(root)
        move_base(tmp_path, root, {name: text})

        report = run_push(root)

        assert not report.reused
        assert report.passed
        assert rewritten(marked) == ALL_RAN
        assert verdict_file(root).read().suite != first.suite

    def test_a_changed_command_of_a_pack_runs_every_check_again(self, tmp_path: Path) -> None:
        root = a_covered_project(tmp_path)
        run_full(root)
        marked = mark_evidence(root)

        report = run_push(root, lint_program=sys.executable)

        assert not report.reused
        assert rewritten(marked) == ALL_RAN

    def test_without_a_verdict_file_every_check_runs(self, tmp_path: Path) -> None:
        root = a_covered_project(tmp_path)
        run_full(root)
        marked = mark_evidence(root)
        verdict_file(root).path.unlink()
        move_base(tmp_path, root)

        report = run_push(root)

        assert not report.reused
        assert rewritten(marked) == ALL_RAN

    @pytest.mark.parametrize("content", [b"not json", b"{}", b"\xff\xfe"])
    def test_an_unreadable_verdict_file_runs_every_check_again(self, tmp_path: Path, content: bytes) -> None:
        root = a_covered_project(tmp_path)
        run_full(root)
        marked = mark_evidence(root)
        verdict_file(root).path.write_bytes(content)
        move_base(tmp_path, root)

        report = run_push(root)

        assert not report.reused
        assert report.passed
        assert rewritten(marked) == ALL_RAN

    @pytest.mark.parametrize("keys", [("suite",), ("run",), ("suite", "run")])
    def test_a_record_without_a_suite_or_a_run_runs_every_check_again(
        self, tmp_path: Path, keys: Tuple[str, ...]
    ) -> None:
        root = a_covered_project(tmp_path)
        run_full(root)
        marked = mark_evidence(root)
        path = verdict_file(root).path
        record = json.loads(path.read_text(encoding="utf-8"))
        for key in keys:
            del record[key]
        path.write_text(json.dumps(record), encoding="utf-8")
        move_base(tmp_path, root)

        report = run_push(root)

        assert not report.reused
        assert rewritten(marked) == ALL_RAN
