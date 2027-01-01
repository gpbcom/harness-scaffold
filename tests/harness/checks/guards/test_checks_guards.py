"""``checks.py --guard`` judges a guard test on the ticket's own tree, never on the shared checkout (TKT-19, TKT-6).

On 2027-01-01 T9.68 stopped in wave 3: ``tests/convention/test_broken_fixtures.py`` failed in the shared main checkout
on the fixture folder T9.71 had written first, uncommitted, and ``test_model_dict.py``, T9.71's new test, imported a
scanner not written yet. The workflow re-ran both there and stopped T9.68 on a guard test that fails on its code. On
T9.68's own changes, what CI checks, neither failed (L-221). Here the stand-in ``uv`` fails its pytest wherever T9.71's
fixture folder exists, or wherever the ticket's own ``src/a.py`` is broken.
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

TICKET = "T9.68"
OWN = "src/a.py"
GUARD = "tests/convention/test_broken_fixtures.py"
OTHER_TEST = "tests/convention/scanner/field/test_model_dict.py"
OTHER_FIXTURE = "tests/convention/fixtures/model-dict-field/missing.txt"
OTHER_ENGINE_TEST = "tests/engine/field/test_model_dict_use.py"
UV = (
    "import json, os, pathlib, sys\n"
    "with open({log!r}, 'a', encoding='utf-8') as log:\n"
    "    log.write(json.dumps({{'argv': sys.argv[1:], 'cwd': os.getcwd()}}) + '\\n')\n"
    "broken = pathlib.Path('tests/convention/fixtures/model-dict-field').exists()\n"
    "broken = broken or 'BROKEN' in pathlib.Path('src/a.py').read_text(encoding='utf-8')\n"
    "sys.exit(1 if broken else 0)\n"
)


def a_checkout_with_another_ticket_s_tests_first(tmp_path: Path, own_text: str) -> Tuple[Path, Path, Path]:
    """Return the main checkout on ``feature/tickets``, holding the ticket's change to ``src/a.py`` and another ticket's
    uncommitted tests first, the stand-in tools folder and the log of the stand-in ``uv``."""
    main = tmp_path / "main"
    main.mkdir()
    git(main, "init", "-q", "-b", "develop")
    copy_checks(main, {".claude/scripts/tickets/ticket_refs.py": "import sys\n", OWN: "A = 1\n", GUARD: "X = 1\n"})
    git(main, "add", "-A")
    git(main, "commit", "-q", "-m", "base")
    git(main, "checkout", "-q", "-b", "feature/tickets")
    state = main / ".git" / "erp" / TICKET
    state.mkdir(parents=True)
    (state / "state.json").write_text(
        json.dumps({"ticket": TICKET, "paths": [OWN, f"docs/tickets/{TICKET}/"]}), encoding="utf-8"
    )
    for name, text in {OWN: own_text, OTHER_TEST: "import missing\n", OTHER_FIXTURE: "x\n"}.items():
        (main / name).parent.mkdir(parents=True, exist_ok=True)
        (main / name).write_text(text, encoding="utf-8")
    (main / OTHER_ENGINE_TEST).parent.mkdir(parents=True)
    (main / OTHER_ENGINE_TEST).write_text("import missing\n", encoding="utf-8")
    tools = tmp_path / "bin"
    tools.mkdir()
    log = tmp_path / "uv.log"
    (tools / "uv").write_text(f"#!{sys.executable}\n" + UV.format(log=str(log)), encoding="utf-8")
    (tools / "uv").chmod(0o755)
    return main, tools, log


def checks(main: Path, tools: Path, *args: str) -> Tuple[int, str, str]:
    env: Dict[str, str] = {**os.environ, "PATH": f"{tools}{os.pathsep}{os.environ['PATH']}"}
    result = subprocess.run(
        [sys.executable, str(main / ".claude" / "scripts" / "tickets" / "checks.py"), "--ticket", TICKET, *args],
        cwd=main,
        capture_output=True,
        text=True,
        check=False,
        env=env,
        timeout=120,
    )
    return result.returncode, result.stdout, result.stderr


def guards_of(stdout: str) -> JsonTypes.Object:
    printed: JsonTypes.Object = json.loads(stdout.splitlines()[-1])
    return printed


def pytest_runs(log: Path) -> List[JsonTypes.Object]:
    lines = log.read_text(encoding="utf-8").splitlines() if log.is_file() else []
    runs = [json.loads(line) for line in lines]
    return [run for run in runs if run["argv"][:2] == ["run", "pytest"]]


def leftover_trees(tmp_path: Path) -> List[str]:
    folder = tmp_path / ".main-erp-checks"
    return sorted(path.name for path in folder.glob("erp-checks-*")) if folder.is_dir() else []


def fails_in_the_shared_checkout(main: Path, tools: Path) -> bool:
    ran = subprocess.run([str(tools / "uv"), "run", "pytest", GUARD], cwd=main, check=False)
    return ran.returncode != 0


class TestChecksGuards:
    def test_a_convention_test_failing_only_on_another_ticket_s_uncommitted_files_passes_on_the_ticket_s_own_tree(
        self, tmp_path: Path
    ) -> None:
        main, tools, log = a_checkout_with_another_ticket_s_tests_first(tmp_path, "A = 2\n")
        assert fails_in_the_shared_checkout(main, tools)
        log.unlink()
        code, out, err = checks(main, tools, "--guard", GUARD, "--guard", OTHER_TEST)
        assert code == 0, err
        printed = guards_of(out)
        assert printed["passed"] is True
        assert [(g["path"], g["target"], g["passed"], g["exit_code"]) for g in printed["guards"]] == [  # type: ignore[union-attr, index]
            (GUARD, GUARD, True, 0),
            (OTHER_TEST, "tests/convention", True, 0),
        ]
        runs = pytest_runs(log)
        assert [run["argv"][2:6] for run in runs] == [[GUARD, "-q", "-n", "2"], ["tests/convention", "-q", "-n", "2"]]
        assert all(Path(str(run["cwd"])).resolve() != main.resolve() for run in runs)
        assert leftover_trees(tmp_path) == []

    def test_a_guard_test_that_breaks_on_the_ticket_s_own_file_fails_and_the_command_still_exits_0(
        self, tmp_path: Path
    ) -> None:
        main, tools, _ = a_checkout_with_another_ticket_s_tests_first(tmp_path, "A = 'BROKEN'\n")
        code, out, err = checks(main, tools, "--guard", GUARD)
        assert code == 0, err
        printed = guards_of(out)
        assert printed["passed"] is False
        assert printed["guards"] == [
            {
                "path": GUARD,
                "target": GUARD,
                "passed": False,
                "exit_code": 1,
                "reason": f"{GUARD} fails (exit code 1) on the ticket's own tree",
            }
        ]
        assert leftover_trees(tmp_path) == []

    def test_a_test_of_another_ticket_outside_the_conventions_passes_as_absent_from_the_ticket_s_own_tree(
        self, tmp_path: Path
    ) -> None:
        main, tools, log = a_checkout_with_another_ticket_s_tests_first(tmp_path, "A = 2\n")
        code, out, err = checks(main, tools, "--guard", OTHER_ENGINE_TEST)
        assert code == 0, err
        assert guards_of(out) == {
            "guards": [
                {
                    "path": OTHER_ENGINE_TEST,
                    "target": "",
                    "passed": True,
                    "exit_code": None,
                    "reason": "absent from the ticket's own tree",
                }
            ],
            "passed": True,
        }
        assert pytest_runs(log) == []

    def test_several_convention_paths_run_the_convention_suite_once(self, tmp_path: Path) -> None:
        main, tools, log = a_checkout_with_another_ticket_s_tests_first(tmp_path, "A = 2\n")
        code, out, err = checks(main, tools, "--guard", OTHER_FIXTURE, "--guard", OTHER_TEST)
        assert code == 0, err
        assert guards_of(out)["passed"] is True
        assert [run["argv"][2] for run in pytest_runs(log)] == ["tests/convention"]

    def test_a_guard_option_without_a_path_prints_the_usage(self, tmp_path: Path) -> None:
        main, tools, _ = a_checkout_with_another_ticket_s_tests_first(tmp_path, "A = 2\n")
        code, _, err = checks(main, tools, "--guard")
        assert code == 2
        assert "--guard <path>" in err
