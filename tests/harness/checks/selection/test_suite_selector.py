"""A selected round runs the tests its changes reach, and the whole suite when a root changed (TKT-6, L-214, L-216).

The tree below is a small copy of the repository's layout: ``tests/`` mirrors ``src/hscaffold/`` folder by folder, a
module of another package imports the changed one, and an unrelated test never runs.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict

import pytest

from bootstrap_harness.checks.selection.suite_mode import SuiteMode
from bootstrap_harness.checks.selection.suite_selector import SuiteSelector

THING = "src/hscaffold/engine/alpha/beta/thing.py"
USER = "src/hscaffold/module/gamma/user.py"
LEAF = "src/hscaffold/module/gamma/leaf.py"
HARNESS = ".claude/scripts/bootstrap_harness/foo/bar.py"
HOOK = ".claude/hooks/guard_bar.py"
TREE: Dict[str, str] = {
    THING: "VALUE = 1\n",
    "src/hscaffold/engine/alpha/__init__.py": "from hscaffold.engine.alpha.beta.thing import VALUE\n",
    USER: "from hscaffold.engine.alpha.beta.thing import VALUE\n",
    LEAF: "LEAF = 1\n",
    "src/hscaffold/module/delta/other.py": "OTHER = 1\n",
    "src/hscaffold/module/epsilon/far.py": "from hscaffold.engine.alpha import VALUE\n",
    "tests/engine/alpha/beta/test_thing.py": "from hscaffold.engine.alpha.beta.thing import VALUE\n",
    "tests/module/gamma/test_user.py": "from hscaffold.module.gamma.user import VALUE\n",
    "tests/module/delta/test_other.py": "from hscaffold.module.delta.other import OTHER\n",
    "tests/module/epsilon/test_far.py": "from hscaffold.module.epsilon.far import VALUE\n",
    "tests/module/zeta/helpers.py": "from hscaffold.module.gamma.leaf import LEAF\n",
    "tests/module/zeta/test_zeta.py": "from tests.module.zeta.helpers import LEAF\n",
    "tests/convention/test_rules.py": "",
    "tests/layout/test_layout.py": "",
    HARNESS: "BAR = 1\n",
    ".claude/scripts/bootstrap_harness/foo/user.py": "from bootstrap_harness.foo.bar import BAR\n",
    HOOK: "from bootstrap_harness.foo.user import BAR\n",
    "tests/harness/foo/test_user.py": "from bootstrap_harness.foo.user import BAR\n",
    "tests/harness/hooks/test_guard.py": 'SCRIPT = ".claude/hooks/guard_bar.py"\n',
    "tests/harness/other/test_other.py": "",
    "tests/harness/rules/helpers.py": 'LOADED = ("CLAUDE.md", "AGENT.md")\n',
    "tests/harness/rules/test_rules_index.py": "from tests.harness.rules.helpers import LOADED\n",
    "tests/ci/test_ci.py": "",
}


def a_tree(root: Path) -> Path:
    for name, text in TREE.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text, encoding="utf-8")
    return root


class TestSuiteSelector:
    def test_a_changed_module_selects_its_mirror_its_importers_and_the_convention_tests(self, tmp_path: Path) -> None:
        selection = SuiteSelector().select(a_tree(tmp_path), [THING], "one change")
        assert selection.mode == SuiteMode.SELECTED
        assert selection.engine_tests == (
            "tests/convention",
            "tests/engine/alpha/beta",
            "tests/layout",
            "tests/module/epsilon",
            "tests/module/gamma",
        )
        assert "tests/module/delta" not in selection.engine_tests
        assert selection.harness_tests == ()

    def test_mypy_checks_the_changed_module_and_the_files_that_import_it(self, tmp_path: Path) -> None:
        selection = SuiteSelector().select(a_tree(tmp_path), [THING], "one change")
        assert THING in selection.mypy_files
        assert USER in selection.mypy_files
        assert "tests/module/gamma/test_user.py" not in selection.mypy_files
        assert "src/hscaffold/module/delta/other.py" not in selection.mypy_files

    def test_a_module_imported_by_more_than_one_package_is_wide(self, tmp_path: Path) -> None:
        root = a_tree(tmp_path)
        assert SuiteSelector().select(root, [THING], "r").wide == (THING,)
        assert SuiteSelector().select(root, ["src/hscaffold/module/delta/other.py"], "r").wide == ()

    def test_a_test_helper_passes_the_import_on_to_the_tests_of_its_folder(self, tmp_path: Path) -> None:
        selection = SuiteSelector().select(a_tree(tmp_path), [LEAF], "r")
        assert "tests/module/zeta" in selection.engine_tests
        assert "tests/module/gamma" in selection.engine_tests

    def test_a_changed_test_file_selects_itself(self, tmp_path: Path) -> None:
        selection = SuiteSelector().select(a_tree(tmp_path), ["tests/module/delta/test_other.py"], "r")
        assert selection.engine_tests == ("tests/convention", "tests/layout", "tests/module/delta/test_other.py")

    def test_a_harness_module_selects_the_tests_that_import_it_or_name_its_command(self, tmp_path: Path) -> None:
        selection = SuiteSelector().select(a_tree(tmp_path), [HARNESS], "r")
        assert selection.harness_tests == ("tests/harness/foo/test_user.py", "tests/harness/hooks/test_guard.py")
        assert selection.mypy_files == ()

    def test_a_harness_file_no_test_reaches_selects_the_whole_harness_job(self, tmp_path: Path) -> None:
        root = a_tree(tmp_path)
        (root / ".claude/scripts/bootstrap_harness/lone.py").write_text("", encoding="utf-8")
        selection = SuiteSelector().select(root, [".claude/scripts/bootstrap_harness/lone.py"], "r")
        assert selection.mode == SuiteMode.SELECTED
        assert selection.harness_tests == ("tests/ci", "tests/harness")
        assert "lone.py" in selection.reason

    @pytest.mark.parametrize(
        "root",
        [
            "pyproject.toml",
            "uv.lock",
            "tests/module/conftest.py",
            "src/hscaffold/core/config/loader.py",
            "src/hscaffold/conf/app.yaml",
            ".claude/scripts/bootstrap_harness/checks/kinds/python_checks.py",
            ".claude/scripts/tickets/checks.py",
        ],
    )
    def test_each_fallback_root_runs_the_whole_suite(self, tmp_path: Path, root: str) -> None:
        selection = SuiteSelector().select(a_tree(tmp_path), [THING, root], "r")
        assert selection.mode == SuiteMode.FULL
        assert root in selection.reason
        assert selection.engine_tests == ()

    def test_no_list_of_changed_files_runs_the_whole_suite(self, tmp_path: Path) -> None:
        selection = SuiteSelector().select(a_tree(tmp_path), None, "no full run of this build run to compare with")
        assert selection.mode == SuiteMode.FULL
        assert selection.reason == "no full run of this build run to compare with"

    def test_a_file_that_does_not_parse_runs_the_whole_suite(self, tmp_path: Path) -> None:
        root = a_tree(tmp_path)
        (root / "src/hscaffold/module/delta/other.py").write_text("def (:\n", encoding="utf-8")
        selection = SuiteSelector().select(root, [THING], "r")
        assert selection.mode == SuiteMode.FULL
        assert "other.py" in selection.reason

    def test_a_deleted_module_still_selects_the_tests_of_its_importers(self, tmp_path: Path) -> None:
        root = a_tree(tmp_path)
        (root / THING).unlink()
        selection = SuiteSelector().select(root, [THING], "r")
        assert "tests/module/gamma" in selection.engine_tests
        assert THING not in selection.mypy_files

    def test_a_changed_agent_md_selects_the_harness_tests_that_read_it(self, tmp_path: Path) -> None:
        # PR #700 grew AGENT.md: the selection held no harness test, and CI's harness job failed on the byte budget.
        selection = SuiteSelector().select(a_tree(tmp_path), ["AGENT.md"], "r")
        assert selection.mode == SuiteMode.SELECTED
        assert selection.harness_tests == ("tests/harness/rules",)
        assert selection.engine_tests == ("tests/convention", "tests/layout")

    @pytest.mark.parametrize(
        "watched", [".vscode/settings.json", ".gitignore", "docs/harness/rules/tkt-6.md", "tests/convention/x.py"]
    )
    def test_a_file_ci_s_harness_job_watches_that_no_test_names_selects_the_whole_harness_job(
        self, tmp_path: Path, watched: str
    ) -> None:
        selection = SuiteSelector().select(a_tree(tmp_path), [watched], "r")
        assert selection.harness_tests == ("tests/ci", "tests/harness")
        assert watched in selection.reason

    def test_an_enforcer_of_the_rules_is_watched_by_the_harness_job(self, tmp_path: Path) -> None:
        root = a_tree(tmp_path)
        enforcer = "tests/module/delta/test_other.py"
        (root / ".claude/rules").mkdir(parents=True)
        (root / SuiteSelector.ENFORCEMENT).write_text(
            json.dumps({"rules": {"TKT-6": [{"kind": "test", "path": enforcer, "what": "w"}]}}), encoding="utf-8"
        )
        selection = SuiteSelector().select(root, [enforcer], "r")
        assert selection.harness_tests == ("tests/ci", "tests/harness")
        assert enforcer in selection.engine_tests

    def test_a_file_ci_s_harness_job_does_not_watch_selects_no_harness_test(self, tmp_path: Path) -> None:
        root = a_tree(tmp_path)
        assert SuiteSelector().watched(root, ["docs/specs/ids.md", "README.md", "src/README.md"]) == ["README.md"]
        assert SuiteSelector().select(root, ["docs/specs/ids.md"], "r").harness_tests == ()

    def test_the_watched_files_are_those_of_ci_s_scope_step(self) -> None:
        workflow = Path(__file__).resolve().parents[4] / ".github/workflows/ci.yml"
        patterns = [
            pattern.strip().replace("/*", "/")
            for line in workflow.read_text(encoding="utf-8").splitlines()
            if line.strip().endswith(") harness=true ;;")
            for pattern in line.strip().split(")")[0].split("|")
        ]
        assert sorted(patterns) == sorted(SuiteSelector.HARNESS_WATCHED)
