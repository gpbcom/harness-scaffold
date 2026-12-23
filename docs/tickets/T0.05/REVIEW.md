# 🎫 T0.05: Review note

**Verdict:** ✅ Approved · **Branch:** `ticket/T0.05`

## 🆕 What changed

- The package now depends on Typer and declares one console script, `hscaffold`. It points to the class method `HscaffoldCommand.main`, so nothing sits at module level.
- `HscaffoldCommand` builds the Typer application. Its root callback handles an eager `--version`, and with no argument the application prints the help. The command class holds no branch.
- The one `if` is in `VersionFlag.show` (terminal/). It writes `hscaffold <version>` to stdout only, then calls `ctx.exit`. `PackageVersion` reads the version from the installed metadata.
- Plan change approved by the person: Typer 0.29 ships without click, so the flag is implemented through a stop callable rather than a click callback.
- The READMEs of `src/hscaffold/`, `commands/` and `terminal/` are rewritten in the root README's shape, with Mermaid diagrams and graphs.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. `uv run hscaffold --version` prints the version and exits 0, on Windows, macOS and Linux | `TestConsoleScript::test_version_prints_the_name_and_the_version_only` (child process, stdout exact, stderr empty) and `TestHscaffoldCommand::test_version_prints_the_installed_version_and_exits_zero`; `tests-evidences/pytest.txt` (Linux). The ci.yml matrix runs the same tests on all three systems | ✅ Pass (Linux locally, the other two in CI) |
| 2. The metadata declares one console script, `hscaffold`, and no other | `TestConsoleScript::test_the_distribution_declares_exactly_one_console_script`, `test_the_distribution_declares_no_gui_script` | ✅ Pass |
| 3. `hscaffold --help` lists the commands built so far, each with one line of help, and exits 0 | `TestConsoleScript::test_help_lists_the_usage_and_the_options`, `TestHscaffoldCommand::test_help_lists_every_command_with_one_line_of_help` (vacuous today: no sub-command exists yet) | ✅ Pass |
| 4. A second `--version` gives the same output and exit code | `TestSecondRun::test_a_second_run_gives_the_same_output_and_exit_code`, `test_a_second_run_leaves_the_working_folder_unchanged` | ✅ Pass |
| 5. Each command is one class in `src/hscaffold/commands/` that holds no logic and calls a module | Convention tests `command-logic`, `one-class-per-file` and `sys-argv` in `tests-evidences/pytest.txt` | ✅ Pass |

## 🔦 Look at first

- The console script and the annotation of the root option: the `--version` help is written `HscaffoldCommand.VERSION_HELP` because of the future import. Files: `pyproject.toml`, `src/hscaffold/commands/hscaffold_command.py`.
- Where the logic sits: the one `if` is in `VersionFlag.show`, and the command constructor has an `or` default for the version reader, which the scanner does not count. Files: `src/hscaffold/terminal/version_flag.py`, `src/hscaffold/commands/hscaffold_command.py`.
- The stdout contract (I-T01-01): the version line goes to stdout, and the INFO and DEBUG logs stay off stderr while logging is not configured (T0.08 configures it). File: `tests/commands/test_console_script.py`.
- No identity, permission, company data or secret is involved.

## 🧐 Assumptions accepted

- K07 to K09 and TICKET.md: all accepted. Typer's command info shape, the recording stop callable, the dependency and console script already present when K07 ran, the graphs handled by integrate, the capability names rather than invented ticket IDs, Apache-2.0, and leaving out the Proposed unknown-command, `python -m` and the 1 s target.

## 🔜 Follow-ups

- Move `PackageVersion` out of `commands/`, which the layout reserves for command classes.
- Decide whether the `version or PackageVersion(...)` default is allowed in a command class, and make the command-logic scanner agree.
- Read the version only when `--version` is given.
- Make the help contract test assert something once sub-commands exist.
- Remove the duplicate second-run checks from `test_console_script.py`.
- Link REQ-T01-05 to its own page in `src/hscaffold/README.md`.
