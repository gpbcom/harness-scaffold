from __future__ import annotations

import subprocess
from asyncio import run
from pathlib import Path
from typing import List

import pytest

from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.rule.scope.scope import RuleScope
from hscaffold.module.rule.exception import SERuleEnforcerRunError
from hscaffold.module.rule.pack.backlog.backlog import RuleBacklogFile
from tests.module.rule.pack.backlog.helpers import FORBIDDEN, UNRUNNABLE, a_config, a_definition, settings_of, write


class TestBreaking:
    def _git(self, root: Path, *arguments: str) -> None:
        subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True)

    def _listed(self, root: Path, config: HarnessConfig) -> List[str]:
        return run(RuleBacklogFile(root).project_files(config))

    def _left_out(self, root: Path, config: HarnessConfig) -> None:
        settings = settings_of(config)
        write(root, ".git/config", "[core]\n")
        write(root, ".hscaffold/state.yaml", "a: 1\n")
        write(root, f"{settings.rules_dir}/backlogs/RULE-1.yaml", "rule: RULE-1\nfiles: []\n")
        write(root, f"{settings.pages_dir}/rule-1.md", "# Rule\n")

    def test_without_git_the_folders_are_walked_and_sorted(self, tmp_path: Path) -> None:
        config = a_config()
        write(tmp_path, "b.py", "x\n")
        write(tmp_path, "a/z.py", "x\n")
        write(tmp_path, "a/c.txt", "x\n")
        assert self._listed(tmp_path, config) == ["a/c.txt", "a/z.py", "b.py"]

    def test_without_git_what_is_always_left_out_is_not_listed(self, tmp_path: Path) -> None:
        config = a_config()
        write(tmp_path, "kept.py", "x\n")
        self._left_out(tmp_path, config)
        assert self._listed(tmp_path, config) == ["kept.py"]

    def test_with_git_tracked_and_new_files_are_listed_and_ignored_ones_are_not(self, tmp_path: Path) -> None:
        config = a_config()
        self._git(tmp_path, "init")
        write(tmp_path, ".gitignore", "ignored.py\n")
        write(tmp_path, "tracked.py", "x\n")
        write(tmp_path, "ignored.py", "x\n")
        self._git(tmp_path, "add", "tracked.py")
        write(tmp_path, "new/fresh.py", "x\n")
        assert self._listed(tmp_path, config) == [".gitignore", "new/fresh.py", "tracked.py"]

    def test_with_git_what_is_always_left_out_is_not_listed(self, tmp_path: Path) -> None:
        config = a_config()
        self._git(tmp_path, "init")
        write(tmp_path, "kept.py", "x\n")
        self._left_out(tmp_path, config)
        self._git(tmp_path, "add", "--force", ".hscaffold", f"{settings_of(config).rules_dir}")
        assert self._listed(tmp_path, config) == ["kept.py"]

    @pytest.mark.parametrize(
        ("paths", "languages", "files", "expected"),
        [
            (["**"], [], ["a.py", "b.ts", "c.txt"], ["a.py", "b.ts", "c.txt"]),
            (["src/**"], [], ["src/a.py", "lib/b.py"], ["src/a.py"]),
            (["**"], ["python"], ["a.py", "b.ts", "c.txt"], ["a.py"]),
            (["src/**"], ["python"], ["src/a.py", "src/b.ts", "lib/c.py"], ["src/a.py"]),
        ],
    )
    def test_a_scope_keeps_the_files_of_its_globs_and_its_languages(
        self, tmp_path: Path, paths: List[str], languages: List[str], files: List[str], expected: List[str]
    ) -> None:
        config = a_config(["python", "typescript"] if "python" not in languages else ["python"])
        scope = RuleScope(paths=paths, languages=languages)
        assert RuleBacklogFile(tmp_path).in_scope(config, scope, files) == expected

    def test_a_language_the_project_does_not_use_covers_nothing(self, tmp_path: Path) -> None:
        config = a_config(["python"])
        scope = RuleScope(languages=["typescript"])
        assert RuleBacklogFile(tmp_path).in_scope(config, scope, ["a.py", "b.ts"]) == []

    def test_the_files_that_break_the_rule_are_given_sorted(self, tmp_path: Path) -> None:
        write(tmp_path, "z.txt", f"a {FORBIDDEN} word\n")
        write(tmp_path, "a.txt", f"a {FORBIDDEN} word\n")
        write(tmp_path, "clean.txt", "all good\n")
        files = ["z.txt", "clean.txt", "a.txt"]
        assert run(RuleBacklogFile(tmp_path).breaking(a_definition(), files)) == ["a.txt", "z.txt"]

    def test_a_binary_file_is_skipped_for_a_pattern_enforcer(self, tmp_path: Path) -> None:
        (tmp_path / "image.bin").write_bytes(b"\xff\xfe\x00" + FORBIDDEN.encode("utf-8"))
        write(tmp_path, "a.txt", f"{FORBIDDEN}\n")
        assert run(RuleBacklogFile(tmp_path).breaking(a_definition(), ["image.bin", "a.txt"])) == ["a.txt"]

    def test_a_command_that_cannot_start_raises_the_run_error(self, tmp_path: Path) -> None:
        write(tmp_path, "a.txt", "text\n")
        with pytest.raises(SERuleEnforcerRunError):
            run(RuleBacklogFile(tmp_path).breaking(a_definition(command=UNRUNNABLE), ["a.txt"]))
