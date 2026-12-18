from __future__ import annotations

import shlex
import subprocess
import sys
from asyncio import run
from pathlib import Path
from typing import ClassVar, List

import pytest

from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.model.module.rule.enforcer.command.command import EnforcerCommand
from hscaffold.model.module.rule.enforcer.command.enums import OutputFormat
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.enforcer.pattern.enums import PatternPresence, PatternTarget
from hscaffold.model.module.rule.enforcer.pattern.pattern import EnforcerPattern
from hscaffold.model.module.rule.enums import EnforcerKind
from hscaffold.model.module.rule.scope.scope import RuleScope
from hscaffold.module.rule.draft.backlog.backlog import RuleBacklog


class TestRuleBacklog:
    CHECKER: ClassVar[str] = """\
import sys
from pathlib import Path

name = sys.argv[1]
if "forbidden" in Path(name).read_text(encoding="utf-8"):
    print(f"{name}:1: forbidden word")
    sys.exit(1)
"""

    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        return tmp_path.resolve()

    def _write(self, root: Path, name: str, text: str = "content\n") -> None:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def _git(self, root: Path, *arguments: str) -> None:
        subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True)

    def _files(self, root: Path, scope: RuleScope) -> List[str]:
        return run(RuleBacklog(root).files(RulesConfig(), scope))

    def _pattern(self) -> Enforcer:
        pattern = EnforcerPattern(expression="forbidden", presence=PatternPresence.FORBIDDEN, target=PatternTarget.TEXT)
        return Enforcer(kind=EnforcerKind.PATTERN, what="Refuses the word.", pattern=pattern)

    def _command(self, root: Path) -> Enforcer:
        self._write(root, "tools/check.py", self.CHECKER)
        python = shlex.quote(Path(sys.executable).as_posix())
        tool = shlex.quote((root / "tools" / "check.py").as_posix())
        command = EnforcerCommand(
            line=f"{python} {tool} {{file}}", output=OutputFormat.LINE, file_pattern=r"^(?P<file>.+?):\d+:"
        )
        return Enforcer(kind=EnforcerKind.COMMAND, what="Refuses the word.", command=command)

    def _project(self, root: Path) -> None:
        self._write(root, "src/bad.txt", "a forbidden word\n")
        self._write(root, "src/ok.txt", "all good\n")
        self._write(root, "src/also_bad.txt", "forbidden again\n")

    def test_the_most_files_judged_at_once_are_eight(self) -> None:
        assert RuleBacklog.JOBS_MAX == 8

    def test_a_project_that_is_no_git_repository_is_walked_and_sorted(self, root: Path) -> None:
        self._write(root, "b.txt")
        self._write(root, "a/z.txt")
        self._write(root, "a/y.txt")
        assert self._files(root, RuleScope()) == ["a/y.txt", "a/z.txt", "b.txt"]

    def test_the_git_folder_is_left_out_of_a_walk(self, root: Path) -> None:
        self._write(root, ".git/config")
        self._write(root, "a.txt")
        assert self._files(root, RuleScope()) == ["a.txt"]

    def test_a_walk_does_not_follow_links(self, root: Path) -> None:
        self._write(root, "real/a.txt")
        (root / "link-dir").symlink_to(root / "real", target_is_directory=True)
        (root / "link.txt").symlink_to(root / "real" / "a.txt")
        assert self._files(root, RuleScope()) == ["real/a.txt"]

    def test_a_git_project_lists_untracked_files_and_leaves_out_the_ignored_ones(self, root: Path) -> None:
        self._git(root, "init", "-q")
        self._write(root, ".gitignore", "ignored.txt\n")
        self._write(root, "ignored.txt")
        self._write(root, "tracked.txt")
        self._git(root, "add", "tracked.txt")
        self._write(root, "untracked.txt")
        assert self._files(root, RuleScope()) == [".gitignore", "tracked.txt", "untracked.txt"]

    def test_a_git_project_leaves_out_a_tracked_file_that_no_longer_exists(self, root: Path) -> None:
        self._git(root, "init", "-q")
        self._write(root, "gone.txt")
        self._write(root, "kept.txt")
        self._git(root, "add", ".")
        (root / "gone.txt").unlink()
        assert self._files(root, RuleScope()) == ["kept.txt"]

    def test_a_git_project_leaves_out_a_symbolic_link(self, root: Path) -> None:
        self._git(root, "init", "-q")
        self._write(root, "a.txt")
        (root / "link.txt").symlink_to(root / "a.txt")
        assert self._files(root, RuleScope()) == ["a.txt"]

    def test_the_scope_keeps_only_its_globs(self, root: Path) -> None:
        self._write(root, "src/a.txt")
        self._write(root, "docs/b.txt")
        assert self._files(root, RuleScope(paths=["src/**"])) == ["src/a.txt"]

    @pytest.mark.parametrize("use_git", [False, True])
    def test_the_files_of_the_harness_are_left_out(self, root: Path, use_git: bool) -> None:
        if use_git:
            self._git(root, "init", "-q")
        for name in (
            "src/a.py",
            "harness.yaml",
            ".harness/other.txt",
            ".harness/rules/index.md",
            ".harness/rules/enforcement.json",
            ".harness/rules/pages/rule-1.md",
            ".harness/rules/pages/examples/broken.txt",
            ".claude/agents/planner.md",
        ):
            self._write(root, name)
        manifest = Manifest.model_validate(
            {
                "manifest-version": 1,
                "engine-version": "0.1.0",
                "scope": "project",
                "root": ".",
                "files": [
                    {
                        "path": ".claude/agents/planner.md",
                        "tool": "claude-code",
                        "kind": "agent",
                        "template": "planner",
                        "hash": "sha256:" + "0" * 64,
                    }
                ],
            }
        )
        ManifestFile().save(manifest, ManifestFile().location(root))
        files = self._files(root, RuleScope())
        assert "src/a.py" in files
        for name in (
            "harness.yaml",
            ".harness/other.txt",
            ".harness/rules/index.md",
            ".harness/rules/enforcement.json",
            ".harness/rules/pages/rule-1.md",
            ".harness/rules/pages/examples/broken.txt",
            ".claude/agents/planner.md",
        ):
            assert name not in files

    def test_the_paths_of_the_settings_are_the_ones_left_out(self, root: Path) -> None:
        settings = RulesConfig.model_validate(
            {"index-path": "docs/rules.md", "pages-dir": "docs/pages", "registry-path": "docs/registry.json"}
        )
        for name in ("docs/rules.md", "docs/pages/a.md", "docs/registry.json", "docs/other.md", ".harness/x.txt"):
            self._write(root, name)
        files = run(RuleBacklog(root).files(settings, RuleScope()))
        assert files == ["docs/other.md"]

    def test_a_pattern_enforcer_names_only_the_breaking_files_sorted(self, root: Path) -> None:
        self._project(root)
        files = ["src/ok.txt", "src/bad.txt", "src/also_bad.txt"]
        found = run(RuleBacklog(root).find([self._pattern()], files))
        assert found == ["src/also_bad.txt", "src/bad.txt"]

    def test_a_command_enforcer_names_only_the_breaking_files_sorted(self, root: Path) -> None:
        self._project(root)
        files = ["src/ok.txt", "src/bad.txt", "src/also_bad.txt"]
        found = run(RuleBacklog(root).find([self._command(root)], files))
        assert found == ["src/also_bad.txt", "src/bad.txt"]

    def test_a_file_two_enforcers_flag_is_named_once(self, root: Path) -> None:
        self._project(root)
        files = ["src/ok.txt", "src/bad.txt"]
        found = run(RuleBacklog(root).find([self._pattern(), self._command(root)], files))
        assert found == ["src/bad.txt"]

    def test_an_enforcer_that_is_not_provable_is_left_out(self, root: Path) -> None:
        self._project(root)
        review = Enforcer(kind=EnforcerKind.REVIEW, path="docs/review.md", what="A reviewer reads it.")
        assert run(RuleBacklog(root).find([review], ["src/bad.txt"])) == []

    def test_a_file_that_is_not_utf8_is_skipped_and_the_others_are_still_judged(
        self, root: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        self._project(root)
        (root / "src" / "binary.txt").write_bytes(b"\xff\xfe\xfa forbidden \x80")
        files = ["src/binary.txt", "src/bad.txt", "src/ok.txt"]
        with caplog.at_level("WARNING"):
            found = run(RuleBacklog(root).find([self._pattern()], files))
        assert found == ["src/bad.txt"]
        assert any(record.levelname == "WARNING" for record in caplog.records)

    def test_no_file_gives_an_empty_list(self, root: Path) -> None:
        assert run(RuleBacklog(root).find([self._pattern()], [])) == []

    def test_a_clean_project_gives_an_empty_list(self, root: Path) -> None:
        self._project(root)
        assert run(RuleBacklog(root).find([self._pattern()], ["src/ok.txt"])) == []
