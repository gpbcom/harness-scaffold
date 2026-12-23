# 🎫 T0.05: Package, entry point and `hscaffold --version`

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- The package depends on Typer and declares one console script, `hscaffold`.
- `hscaffold --version` prints `hscaffold <version>` on stdout only and exits 0.
- `hscaffold` with no argument prints the help, which lists the commands built so far (none yet).
- Running `--version` twice gives the same output and exit code.

## 🏗️ How it works

1. **Console script:** the installed `hscaffold` calls the class method `HscaffoldCommand.main`, declared in [`pyproject.toml:12`](../../../pyproject.toml#L12), with `typer>=0.12` as the dependency at [`pyproject.toml:9`](../../../pyproject.toml#L9). Nothing sits at module level.
2. **Entry:** `main` builds the command and calls its Typer application with the program name, in [`src/hscaffold/commands/hscaffold_command.py:80-82`](../../../src/hscaffold/commands/hscaffold_command.py#L80-L82).
3. **Construction:** the constructor takes a `PackageVersion` reader and a logger, with defaults, in [`src/hscaffold/commands/hscaffold_command.py:30-38`](../../../src/hscaffold/commands/hscaffold_command.py#L30-L38).
4. **Application:** `application` builds the `typer.Typer` with `no_args_is_help=True`, so a bare call prints the help, and registers `_root` as the root callback, in [`src/hscaffold/commands/hscaffold_command.py:62-77`](../../../src/hscaffold/commands/hscaffold_command.py#L62-L77).
5. **Root callback:** `_root` takes an eager `--version` option and hands it to `VersionFlag`, in [`src/hscaffold/commands/hscaffold_command.py:44-56`](../../../src/hscaffold/commands/hscaffold_command.py#L44-L56). The help is written `HscaffoldCommand.VERSION_HELP` because the future import makes Typer evaluate the annotation in module globals ([`line 47`](../../../src/hscaffold/commands/hscaffold_command.py#L47)).
6. **Version read:** `PackageVersion.read` asks the installed metadata for the version of `harness-scaffold`, in [`src/hscaffold/commands/package_version.py:31-42`](../../../src/hscaffold/commands/package_version.py#L31-L42).
7. **Flag:** `VersionFlag.show` holds the one `if`: when the flag is given it writes `<name> <version>` to stdout and calls the stop callable (`ctx.exit`), in [`src/hscaffold/terminal/version_flag.py:34-45`](../../../src/hscaffold/terminal/version_flag.py#L34-L45).

```mermaid
flowchart LR
    S[hscaffold script] --> M[HscaffoldCommand.main]
    M --> A[Typer application]
    A --> R[_root callback]
    R --> P[PackageVersion.read]
    R --> F[VersionFlag.show]
    F -->|flag given| O[stdout line, then ctx.exit]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [9-12](../../../pyproject.toml#L9) | +4 | −1 |
| [`src/hscaffold/README.md`](../../../src/hscaffold/README.md) | Modified | [1-3](../../../src/hscaffold/README.md#L1), [5-9](../../../src/hscaffold/README.md#L5), [11-131](../../../src/hscaffold/README.md#L11) | +129 | −3 |
| [`src/hscaffold/commands/README.md`](../../../src/hscaffold/commands/README.md) | Modified | [1-3](../../../src/hscaffold/commands/README.md#L1), [5-10](../../../src/hscaffold/commands/README.md#L5), [12-149](../../../src/hscaffold/commands/README.md#L12) | +147 | −3 |
| [`src/hscaffold/commands/hscaffold_command.py`](../../../src/hscaffold/commands/hscaffold_command.py) | Added | [1-82](../../../src/hscaffold/commands/hscaffold_command.py#L1) | +82 | −0 |
| [`src/hscaffold/commands/package_version.py`](../../../src/hscaffold/commands/package_version.py) | Added | [1-42](../../../src/hscaffold/commands/package_version.py#L1) | +42 | −0 |
| [`src/hscaffold/terminal/README.md`](../../../src/hscaffold/terminal/README.md) | Modified | [1-3](../../../src/hscaffold/terminal/README.md#L1), [5-9](../../../src/hscaffold/terminal/README.md#L5), [11-110](../../../src/hscaffold/terminal/README.md#L11) | +108 | −3 |
| [`src/hscaffold/terminal/version_flag.py`](../../../src/hscaffold/terminal/version_flag.py) | Added | [1-45](../../../src/hscaffold/terminal/version_flag.py#L1) | +45 | −0 |
| [`tests/commands/test_console_script.py`](../../../tests/commands/test_console_script.py) | Added | [1-65](../../../tests/commands/test_console_script.py#L1) | +65 | −0 |
| [`tests/commands/test_hscaffold_command.py`](../../../tests/commands/test_hscaffold_command.py) | Added | [1-53](../../../tests/commands/test_hscaffold_command.py#L1) | +53 | −0 |
| [`tests/commands/test_package_version.py`](../../../tests/commands/test_package_version.py) | Added | [1-34](../../../tests/commands/test_package_version.py#L1) | +34 | −0 |
| [`tests/commands/test_second_run.py`](../../../tests/commands/test_second_run.py) | Added | [1-56](../../../tests/commands/test_second_run.py#L1) | +56 | −0 |
| [`tests/terminal/test_version_flag.py`](../../../tests/terminal/test_version_flag.py) | Added | [1-33](../../../tests/terminal/test_version_flag.py#L1) | +33 | −0 |
| [`uv.lock`](../../../uv.lock) | Modified | 🔄 generated | +72 | −0 |
| **13 files** | | | **+870** | **−10** |
<!-- /changes -->

- [`pyproject.toml`](../../../pyproject.toml), lines [`9-12`](../../../pyproject.toml#L9-L12): the Typer dependency and the one console script. [`uv.lock`](../../../uv.lock) follows.
- [`src/hscaffold/commands/hscaffold_command.py`](../../../src/hscaffold/commands/hscaffold_command.py): the new root command class (lines [`15-82`](../../../src/hscaffold/commands/hscaffold_command.py#L15-L82)), with no branch.
- [`src/hscaffold/commands/package_version.py`](../../../src/hscaffold/commands/package_version.py): the reader of the installed version (lines [`9-42`](../../../src/hscaffold/commands/package_version.py#L9-L42)).
- [`src/hscaffold/terminal/version_flag.py`](../../../src/hscaffold/terminal/version_flag.py): the flag, which keeps the logic out of the command class (lines [`9-45`](../../../src/hscaffold/terminal/version_flag.py#L9-L45)).
- [`tests/commands/test_hscaffold_command.py`](../../../tests/commands/test_hscaffold_command.py), [`tests/commands/test_package_version.py`](../../../tests/commands/test_package_version.py), [`tests/commands/test_console_script.py`](../../../tests/commands/test_console_script.py), [`tests/commands/test_second_run.py`](../../../tests/commands/test_second_run.py) and [`tests/terminal/test_version_flag.py`](../../../tests/terminal/test_version_flag.py): the in-process and child-process tests of the five acceptance criteria.
- [`src/hscaffold/README.md`](../../../src/hscaffold/README.md), [`src/hscaffold/commands/README.md`](../../../src/hscaffold/commands/README.md) and [`src/hscaffold/terminal/README.md`](../../../src/hscaffold/terminal/README.md): rewritten in the root README's shape, with diagrams and graphs (TKT-29). The generated `.graphify/` folders sit beside them.

## 🧪 How to test it

```bash
uv run hscaffold --version
uv run hscaffold --help
uv run pytest tests/commands tests/terminal -n 2
uv run pytest tests/conventions -n 2
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 279 passed.
- [pytest of the harness](tests-evidences/pytest-harness.txt), [onto develop](tests-evidences/onto-develop.txt).
- [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt) and [mypy](tests-evidences/mypy.txt).
- [ticket references](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt) and [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

- K09: a registered command's name is `info.name`, or its callback's `__name__` when `None`, and its help is `info.help`. This is how Typer works, and no command is registered yet.
- K09: the stop passed to `VersionFlag.show` in tests is a lambda that calls a recording helper raising `SystemExit(0)`. It is a real callable, not a mock, and matches `ctx.exit`'s `NoReturn` contract.
- K07: [`pyproject.toml`](../../../pyproject.toml) already held `typer>=0.12` and the one console script when K07 ran. The ticket's diff against develop adds both, and they match REQ-T01-01 and AGENT.md.
- K08: the commands graph was drawn before the README text. The graph covers code only.
- K08: the package container graph is shown, not redrawn, and is left to integrate, as the approved plan says (TKT-29).
- K08: the terminal graph is shown as it is. It is a generated folder outside the task's files, and integrate redraws it.
- K08: the empty folders are described by technical capability (T1, T2 to T9, F1 to F8) from repository-layout.md, with no roadmap ticket IDs (TKT-8).
- K08: the licence badge and footer say Apache-2.0, as [`pyproject.toml`](../../../pyproject.toml) declares.
- K08: the sub-command phases are called only "later phases of the roadmap" (TKT-8).
- TICKET.md: the unknown-command behaviour (exit 2, nearest name) and `python -m hscaffold` are Proposed and left out, as they are not in the roadmap row's "done when".
- TICKET.md: the under 1 second start-up target is a budget, not a gate, as the target is Proposed.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/commands/package_version.py`](../../../src/hscaffold/commands/package_version.py), [`tests/commands/test_package_version.py`](../../../tests/commands/test_package_version.py), [`src/hscaffold/commands/hscaffold_command.py`](../../../src/hscaffold/commands/hscaffold_command.py), [`src/hscaffold/commands/README.md`](../../../src/hscaffold/commands/README.md) | `PackageVersion` is not a command, but it sits in `commands/`. When `modules/` gets its first code (or with T0.09 in `terminal/`), move it to a module and mirror its tests there, so that `commands/` holds only command classes. |
| [`src/hscaffold/commands/hscaffold_command.py`](../../../src/hscaffold/commands/hscaffold_command.py), [`tests/conventions/scanners/commands/command_logic_scanner.py`](../../../tests/conventions/scanners/commands/command_logic_scanner.py) | `self.version = version or PackageVersion(self.logger)` is a second conditional default in a command class. The scanner passes because it does not count `BoolOp`. Either accept it explicitly in the rule and the scanner, or build the reader without the `or`. |
| [`src/hscaffold/commands/hscaffold_command.py`](../../../src/hscaffold/commands/hscaffold_command.py), [`src/hscaffold/terminal/version_flag.py`](../../../src/hscaffold/terminal/version_flag.py), [`tests/terminal/test_version_flag.py`](../../../tests/terminal/test_version_flag.py) | `_root` reads the installed metadata on every invocation, even without `--version`. Read the version only when the flag is given, for example by passing the reader to `VersionFlag`. The cost is a few milliseconds and is not measured by this ticket. |
| [`tests/commands/test_hscaffold_command.py`](../../../tests/commands/test_hscaffold_command.py) | `test_help_lists_every_command_with_one_line_of_help` loops over zero registered commands, so it passes without checking anything today. When the first sub-command arrives, add an assertion that the list is not empty, or a contract test against the commands of I-T01-01. |
| [`tests/commands/test_console_script.py`](../../../tests/commands/test_console_script.py), [`tests/commands/test_second_run.py`](../../../tests/commands/test_second_run.py) | Both files check that running `--version` twice gives the same result and leaves the folder unchanged. Keep the second-run checks in `test_second_run.py` only. |
| [`src/hscaffold/README.md`](../../../src/hscaffold/README.md) | The REQ-T01-05 row links to the T1 README, not to its own page. Link [the page](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md). |
