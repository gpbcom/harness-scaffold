from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.scan.enums import GapKind, ScanPart
from hscaffold.model.module.adoption.scan.file.file import FileFinding
from hscaffold.module.adoption.pipeline.hook.hook import HookRuleReader
from hscaffold.module.adoption.pipeline.number.number import RuleNumbering

PRE_COMMIT = (
    "repos:\n"
    "  - repo: https://example.com/hooks\n"
    "    rev: v1\n"
    "    hooks:\n"
    "      - id: ruff\n"
    "      - id: mypy\n"
    "      - id: end-of-file-fixer\n"
)


def found(*paths: str) -> List[FileFinding]:
    return [FileFinding(path=path) for path in paths]


def reader_for(root: Path) -> HookRuleReader:
    return HookRuleReader(root, RuleNumbering([]))


class TestHookRuleReader:
    def test_a_pre_commit_config_with_three_hooks_gives_three_rules(self, tmp_path: Path) -> None:
        (tmp_path / ".pre-commit-config.yaml").write_text(PRE_COMMIT, encoding="utf-8")
        rules, gaps = reader_for(tmp_path).read(found(".pre-commit-config.yaml"))
        assert gaps == []
        assert [rule.id for rule in rules] == ["AR-01", "AR-02", "AR-03"]
        assert [rule.statement for rule in rules] == [
            "The pre-commit hook `ruff` passes before each commit.",
            "The pre-commit hook `mypy` passes before each commit.",
            "The pre-commit hook `end-of-file-fixer` passes before each commit.",
        ]
        assert [rule.enforcers for rule in rules] == [
            ["pre-commit hook ruff"],
            ["pre-commit hook mypy"],
            ["pre-commit hook end-of-file-fixer"],
        ]
        assert [rule.sources[0].line_start for rule in rules] == [5, 6, 7]
        for rule in rules:
            assert rule.origin == ExtractedRuleOrigin.HOOK
            assert rule.enforced is True
            assert rule.sources[0].kind == RuleSourceKind.HOOK
            assert rule.sources[0].path == ".pre-commit-config.yaml"
            assert rule.sources[0].read_by == "hscaffold"
        assert [rule.sources[0].tool for rule in rules] == ["ruff", "mypy", "end-of-file-fixer"]

    def test_each_file_of_the_hook_folders_gives_one_rule_and_husky_underscore_is_skipped(self, tmp_path: Path) -> None:
        (tmp_path / ".githooks").mkdir()
        (tmp_path / ".githooks" / "pre-push").write_text("#!/bin/sh\nmake test\n", encoding="utf-8")
        (tmp_path / ".husky" / "_").mkdir(parents=True)
        (tmp_path / ".husky" / "pre-commit").write_text("npx lint-staged\nnpx tsc\nnpx eslint .\n", encoding="utf-8")
        (tmp_path / ".husky" / "_" / "husky.sh").write_text("echo husky\n", encoding="utf-8")
        rules, gaps = reader_for(tmp_path).read(found(".githooks/", ".husky/"))
        assert gaps == []
        assert len(rules) == 2
        by_path = {rule.sources[0].path: rule for rule in rules}
        assert set(by_path) == {".githooks/pre-push", ".husky/pre-commit"}
        githook = by_path[".githooks/pre-push"]
        assert githook.statement == "The Git hook `pre-push` of `.githooks` passes."
        assert githook.enforcers == ["Git hook .githooks/pre-push"]
        assert (githook.sources[0].line_start, githook.sources[0].line_end) == (1, 2)
        assert githook.sources[0].tool == "pre-push"
        husky = by_path[".husky/pre-commit"]
        assert (husky.sources[0].line_start, husky.sources[0].line_end) == (1, 3)
        assert husky.origin == ExtractedRuleOrigin.HOOK

    def test_a_hook_is_read_and_never_run(self, tmp_path: Path) -> None:
        (tmp_path / ".githooks").mkdir()
        hook = tmp_path / ".githooks" / "pre-commit"
        hook.write_text("#!/bin/sh\ntouch ran.txt\n", encoding="utf-8")
        hook.chmod(0o755)
        rules, _ = reader_for(tmp_path).read(found(".githooks/"))
        assert len(rules) == 1
        assert not (tmp_path / "ran.txt").exists()
        assert not (Path.cwd() / "ran.txt").exists()

    def test_a_non_sample_file_of_git_hooks_gives_the_per_user_gap(self, tmp_path: Path) -> None:
        folder = tmp_path / ".git" / "hooks"
        folder.mkdir(parents=True)
        (folder / "pre-commit.sample").write_text("sample\n", encoding="utf-8")
        (folder / "pre-commit").write_text("#!/bin/sh\n", encoding="utf-8")
        rules, gaps = reader_for(tmp_path).read([])
        assert rules == []
        assert [(gap.kind, gap.part, gap.subject, gap.reason) for gap in gaps] == [
            (
                GapKind.NOT_READ,
                ScanPart.HOOK,
                ".git/hooks",
                "Hooks installed per user are outside the repository and are not read.",
            )
        ]

    def test_git_hooks_holding_only_samples_give_no_gap(self, tmp_path: Path) -> None:
        folder = tmp_path / ".git" / "hooks"
        folder.mkdir(parents=True)
        (folder / "pre-commit.sample").write_text("sample\n", encoding="utf-8")
        assert reader_for(tmp_path).read([]) == ([], [])

    @pytest.mark.parametrize("content", ["repos: [unclosed\n", "repos:\n  - hooks: 3\n", "- just\n- a list\n"])
    def test_an_invalid_pre_commit_config_gives_a_gap(
        self, tmp_path: Path, content: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        (tmp_path / ".pre-commit-config.yaml").write_text(content, encoding="utf-8")
        with caplog.at_level(logging.DEBUG):
            rules, gaps = reader_for(tmp_path).read(found(".pre-commit-config.yaml"))
        assert rules == []
        assert len(gaps) == 1
        gap = gaps[0]
        assert (gap.kind, gap.part, gap.subject) == (GapKind.NOT_READ, ScanPart.HOOK, ".pre-commit-config.yaml")
        assert "line" in gap.reason.lower()
