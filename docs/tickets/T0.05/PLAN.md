# 🎫 T0.05 plan: Package, entry point and `hscaffold --version`

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T01-01](../../specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md)
- [🔌 I-T01-01](../../specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)
- [📌 REQ-T01-03](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
- [📜 D2: Python, with rich and Typer](../../specs/06-decisions/vision/d2-python-with-rich-and-typer.md)
- [📜 D16: Name: harness-scaffold, command `hscaffold`](../../specs/06-decisions/vision/d16-name-harness-scaffold-and-hscaffold.md)
- [⚙️ T1 Engine core](../../specs/03-technical/t01-engine-core/README.md)
- [Performance](../../specs/05-non-functional/performance.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md)
<!-- /ticket:specs -->

## 📑 Summary

T0.05 adds the `harness-scaffold` package's Typer application and its `hscaffold` console script. Two modules go in `src/hscaffold/commands/`, the ticket's area, and one in `src/hscaffold/terminal/`. `PackageVersion` reads the installed version. `HscaffoldCommand` is the root command class: it builds the Typer application, whose root callback hands its `--version` option to `VersionFlag`, which prints the version, so the command class holds no branch, which the `command-logic` scanner requires. Its classmethod `main` is the one console script declared in `pyproject.toml`.

Four test-writer tasks run first, each on its own file in `tests/commands/`: the version reader, the in-process `--version`/`--help` contract, the console script's metadata and child-process runs, and the REQ-T01-03 second-run test. Next, one implementer task adds the Typer dependency, the `[project.scripts]` entry and the new `uv.lock`, while another writes `PackageVersion`. Then comes `HscaffoldCommand`. Last, a doc-writer task brings `src/hscaffold/commands/README.md` and the text of the `src/hscaffold/README.md` container to the TKT-29 shape and draws the commands graph.

The facts file reports no other open ticket, every shared file is free, and no folder is near the five-file limit (`tests/commands/` ends with four files). No prerequisite has a Python interface to build on, so the plan defines the whole interface itself.

## 🧐 Assumptions

- The roadmap row names no use case, business rule, entity or flow, so the acceptance criteria cite the technical requirements and interface instead of BR/UC IDs.
- The unknown-command behaviour of REQ-T01-01 (usage with nearest name, exit 2) is Proposed and absent from the row's done-when, so it is left out of the criteria.
- The Python versions CI runs are open question Q1; the ticket takes what `pyproject.toml` already fixes.
- The under 1 second start-up target (NFR-PERF-01) is Proposed; it is a budget to keep, not a gate of the done-when.
- The sprint has no dates (sprints are ordering groups, D33); the epic and ticket link to the phase page anchors `#epics` and `#s02` since rows carry no own anchor.
- No sub-command of I-T01-01 (`init`, `adopt`, upgrade...) is built in T0.05: its roadmap row and `TICKET.md` deliver only the package, the entry point, `--version` and `--help`. So `hscaffold --help` lists no command yet. `HscaffoldCommand` is the one command class, and the contract test (every listed command has one line of help) passes vacuously and binds later tickets.
- The version reader `PackageVersion` lives in `src/hscaffold/commands/`, the ticket's area (roadmap row: `pyproject.toml`, `src/hscaffold/commands/`). No feature module of `src/hscaffold/modules/` is about the package itself, and `registry/` belongs to T0.07. The reader holds no logic, so the `command-logic` scanner passes.
- `hscaffold --version` prints `hscaffold <version>` (for example `hscaffold 0.1.0.dev0`). The specifications only say "prints the version", so this format, the program name then the version, is the planner's choice.
- `--version` is a boolean option of the Typer root callback, which passes it with Typer's `ctx.exit` to `VersionFlag.show` (`src/hscaffold/terminal/version_flag.py`): the one `if` lives there, since the `command-logic` scanner refuses it in `commands/`, and `VersionFlag` imports no Typer, which only `commands/` may import. Plan change of 2026-12-04, approved by the person: the plan first used `click.version_option`, but the lock resolves Typer 0.29.3, and Typer 0.26 and later carry their own copy of click and no longer depend on it. K09 replaces K02, whose integrated tests imported click. Typer is the only runtime dependency added: rich comes with it, and the rest of the terminal kit is T0.09.
- Shell completion options are disabled (`add_completion=False`), since I-T01-01 lists only `--version` and `--help` for the bare command. Typer's pretty tracebacks never show locals (`pretty_exceptions_show_locals=False`), the conservative reading of AGENT.md's rule that never logs a typed value. The traceback and error policy itself is T0.08's.
- A bare `hscaffold` prints the help (`no_args_is_help=True`), with the exit code click gives it. It is not tested: neither `TICKET.md` nor I-T01-01 states it. The unknown-command behaviour (Proposed) is out of scope per `TICKET.md`.
- `python -m hscaffold` (Proposed in I-T01-01) is not delivered: a `__main__.py` needs module-level code, which the `module-level-code` rule refuses, and `TICKET.md` does not ask for it.
- A missing distribution (`importlib.metadata.PackageNotFoundError`) is not wrapped in an SE exception. The SE bases and error messages come with T0.08, and the frozen binary's metadata with T0.10.
- The `requires-python` and ruff/mypy targets in `pyproject.toml` are left as they are (Q1 open, per `TICKET.md`). The under 1 second start-up budget (NFR-PERF-01, Proposed) is not a gate of this ticket.
- `src/hscaffold/` is a container folder (a README folder above other READMEs, with no project of its own). The doc-writer rewrites its README text, since its prose changes, but its `.graphify/` is redrawn by `ticket_tree.py integrate`. `tests/commands/` needs no README: test folders are outside the README check.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K03](#k03), [K04](#k04), [K09](#k09) | 4 of 4 |
| 2 | [K05](#k05), [K06](#k06) | 2 of 2 |
| 3 | [K07](#k07) | 1 of 1 |
| 4 | [K08](#k08) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of PackageVersion, the installed version reader | 🧪 test-writer | none | [K06](#k06) |
| 1 | [K03](#k03) Tests of the console script: one entry point, --version and --help as a child process | 🧪 test-writer | none | [K05](#k05), [K07](#k07) |
| 1 | [K04](#k04) Second-run tests of the first commands (REQ-T01-03) | 🧪 test-writer | none | [K07](#k07) |
| 2 | [K05](#k05) Declare the Typer dependency and the hscaffold console script in pyproject.toml, and relock | 🐍 implementer | [K03](#k03) | [K07](#k07), [K08](#k08) |
| 2 | [K06](#k06) PackageVersion: read the installed version of harness-scaffold | 🐍 implementer | [K01](#k01) | [K07](#k07), [K08](#k08) |
| 3 | [K07](#k07) HscaffoldCommand and VersionFlag: the Typer application, --version and the console-script entry | 🐍 implementer | [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K09](#k09) | [K08](#k08) |
| 4 | [K08](#k08) READMEs of src/hscaffold/commands and src/hscaffold, and the commands graph | 📝 doc-writer | [K05](#k05), [K06](#k06), [K07](#k07) | none |
| 1 | [K09](#k09) Tests of HscaffoldCommand without click, and of VersionFlag (replaces K02, plan change) | 🧪 test-writer | none | [K07](#k07) |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of PackageVersion, the installed version reader"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the console script: one entry point, --version and --help as a child process"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Second-run tests of the first commands (REQ-T01-03)"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests of HscaffoldCommand without click, and of VersionFlag (replaces K02, plan change)"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K05["K05 · 🐍 implementer<br/>Declare the Typer dependency and the hscaffold console script in pyproject.toml, and relock"]:::implementer
    K06["K06 · 🐍 implementer<br/>PackageVersion: read the installed version of harness-scaffold"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K07["K07 · 🐍 implementer<br/>HscaffoldCommand and VersionFlag: the Typer application, --version and the console-script entry"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K08["K08 · 📝 doc-writer<br/>READMEs of src/hscaffold/commands and src/hscaffold, and the commands graph"]:::doc_writer
  end
  K03 --> K05
  K01 --> K06
  K03 --> K07
  K04 --> K07
  K05 --> K07
  K06 --> K07
  K09 --> K07
  K05 --> K08
  K06 --> K08
  K07 --> K08
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of PackageVersion, the installed version reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K06](#k06) |

**Files** (only this task may change them in its wave):

- `tests/commands/test_package_version.py`

**Done when:** `uv run pytest --collect-only -q tests/commands/test_package_version.py` reports only the expected ImportError of `hscaffold.commands.package_version` (code not written yet), and `uv run ruff check tests/commands/test_package_version.py` and `uv run ruff format --check tests/commands/test_package_version.py` pass.

**Brief:**

Write the tests of the module that reads the installed version of the `harness-scaffold` package, before the code exists. The version is the one `hscaffold --version` prints, per REQ-T01-01 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md) and I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md). The package name comes from D16 (docs/specs/06-decisions/vision/d16-name-harness-scaffold-and-hscaffold.md). The folder is the one docs/specs/03-technical/repository-layout.md places.

File: `tests/commands/test_package_version.py`, holding one class `TestPackageVersion` (AGENT.md, Tests): no `__init__.py`, sentence names, no `unittest.mock`, no docstrings needed. Cover these cases:
- `PackageVersion.DISTRIBUTION == "harness-scaffold"`.
- `PackageVersion().read()` equals `importlib.metadata.version("harness-scaffold")`.
- `read()` equals the `[project] version` of the root `pyproject.toml`, read with `tomllib` (standard library on 3.11) from `Path(__file__).resolve().parents[2] / "pyproject.toml"` with `encoding` handled (open in `rb`). The current version is `0.1.0.dev0`, already in normalised form.
- Two calls return the same string (REQ-T01-03, docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md).
- A logger passed to the constructor is the one stored on `self.logger`. Without one, `self.logger` is a `logging.Logger`.

The import of `hscaffold.commands.package_version` fails until the implementer writes it. That is the one expected collection error: report it (TKT-4). Follow AGENT.md's test rules, and `tests/conventions` must still pass on your file.

Interface (the tests and the code meet on it): Module src/hscaffold/commands/package_version.py (import: `from hscaffold.commands.package_version import PackageVersion`)
  class PackageVersion  (no base class)
    DISTRIBUTION: ClassVar[str] = "harness-scaffold"
    def __init__(self, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)
    def read(self) -> str   # returns importlib.metadata.version(DISTRIBUTION), e.g. "0.1.0.dev0"; no try/except (commands/ holds no logic): importlib.metadata.PackageNotFoundError propagates when the distribution is not installed; no SE exception in this ticket

Module src/hscaffold/terminal/version_flag.py (import: `from hscaffold.terminal.version_flag import VersionFlag`)
  class VersionFlag  (no base class; imports neither typer nor click, nor anything of commands/)
    def __init__(self, name: str, version: str, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)
    def show(self, given: bool, stop: Callable[[], NoReturn]) -> None   # when given is True: writes f"{name} {version}\n" to sys.stdout (sys.stdout.write, never print) and calls stop(); when False: only a DEBUG log, writes nothing and returns

Module src/hscaffold/commands/hscaffold_command.py (import: `from hscaffold.commands.hscaffold_command import HscaffoldCommand`)
  class HscaffoldCommand  (no base class)
    NAME: ClassVar[str] = "hscaffold"
    HELP: ClassVar[str] = "Battle-tested AI-agent harness and full SDLC for spec-driven development."
    VERSION_HELP: ClassVar[str] = "Print the version and exit."
    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__) (the one form AGENT.md allows, L-60); self.version = version or PackageVersion(self.logger)
    def _root(self, ctx: typer.Context, version: Annotated[bool, typer.Option("--version", help=VERSION_HELP, is_eager=True)] = False) -> None   # the Typer root callback (Internal Helpers Methods banner): VersionFlag(self.NAME, self.version.read(), self.logger).show(version, ctx.exit), and a DEBUG log; no if
    def application(self) -> typer.Typer   # typer.Typer(name=NAME, help=HELP, add_completion=False, no_args_is_help=True, pretty_exceptions_show_locals=False) with app.callback(invoke_without_command=True, help=HELP)(self._root); registers every command class built so far (none in T0.05)
    @classmethod
    def main(cls) -> None   # the console script: cls().application()(prog_name=cls.NAME); standalone mode ends the process with SystemExit (code 0 for --version and --help)

Behaviour the tests check:
- `hscaffold --version` writes exactly f"hscaffold {importlib.metadata.version('harness-scaffold')}\n" to stdout, nothing to stderr, and exits 0. A second run gives the same stdout, stderr and exit code, and creates or changes no file in its working folder.
- `hscaffold --help` exits 0 and its stdout contains "Usage:", HscaffoldCommand.HELP, "--version" and "--help", plus the name of every command of `application().registered_commands` (none in T0.05), each with a non-empty help.
- In-process: `typer.testing.CliRunner().invoke(HscaffoldCommand().application(), ["--version"], prog_name="hscaffold")`. No test imports click: Typer 0.26 and later carry their own copy and no longer depend on it (plan change of 2026-12-04).
- `VersionFlag(...).show(False, stop)` writes nothing and never calls stop; `show(True, stop)` writes the line once and calls stop once (a test passes a stop that records its call and raises SystemExit(0)).
- Child process: the console script `shutil.which("hscaffold", path=sysconfig.get_path("scripts"))` (hscaffold.exe on Windows), run with cwd set to a tmp_path.

pyproject.toml:
- `[project] dependencies` holds `typer` (lower bound >=0.12 or the current release), and not click.
- `[project.scripts]` holds exactly one entry: `hscaffold = "hscaffold.commands.hscaffold_command:HscaffoldCommand.main"`.
- No `[project.gui-scripts]`.
- So the installed distribution `harness-scaffold` has exactly one entry point of group `console_scripts`, named `hscaffold`, with that value, and none of group `gui_scripts`.

Exceptions: the engine raises none of its own in T0.05 (the SE bases come with T0.08).

### <a id="k03"></a>K03: Tests of the console script: one entry point, --version and --help as a child process

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K05](#k05), [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/commands/test_console_script.py`

**Done when:** `uv run pytest --collect-only -q tests/commands/test_console_script.py` collects the tests with no error, and `uv run ruff check tests/commands/test_console_script.py` and `uv run ruff format --check tests/commands/test_console_script.py` pass.

**Brief:**

Write the tests of the installed console script, before the code exists. They apply these pages:
- REQ-T01-01 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md): acceptance criteria 1, 3 and 4, and its Tests section (run as a child process).
- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md): Implementations, the console script `hscaffold` in `pyproject.toml`, and Tests, `tests/commands/` runs every command as a child process in a temporary folder.
- D16 (docs/specs/06-decisions/vision/d16-name-harness-scaffold-and-hscaffold.md).
- NFR-PLAT-01 (docs/specs/05-non-functional/platforms.md): the same behaviour on Windows, macOS and Linux.

File: `tests/commands/test_console_script.py`, holding one class `TestConsoleScript`. Cover these cases:
1. The installed distribution `harness-scaffold`, read with `importlib.metadata.distribution`, declares exactly one entry point of group `console_scripts`, named `hscaffold`, with the value `hscaffold.commands.hscaffold_command:HscaffoldCommand.main`, and no entry point of group `gui_scripts` (TICKET acceptance 2).
2. The script exists: `shutil.which("hscaffold", path=sysconfig.get_path("scripts"))` is not None. This works on Windows, where it is `hscaffold.exe`.
3. Running it with `--version` as a child process (`subprocess.run([script, "--version"], cwd=tmp_path, capture_output=True, timeout=60)`) exits 0, with stdout decoded as UTF-8 equal to f"hscaffold {importlib.metadata.version('harness-scaffold')}" plus a line ending, and an empty stderr. Normalise `\r\n` to `\n` for Windows.
4. Running it with `--help` exits 0, and its stdout contains "Usage:", "--version" and "--help".

Run the child with `os.environ` plus `NO_COLOR=1` and `COLUMNS=120`. Decode with `errors="replace"`, since rich falls back to ASCII boxes on a non-UTF-8 Windows console. Keep the helpers as methods or fixtures of the class (no shared helper file). This file imports no `hscaffold` module, so it must collect cleanly. Its tests fail until the implementers declare the script and write the class. Follow AGENT.md's test rules.

Interface (the tests and the code meet on it): Module src/hscaffold/commands/package_version.py (import: `from hscaffold.commands.package_version import PackageVersion`)
  class PackageVersion  (no base class)
    DISTRIBUTION: ClassVar[str] = "harness-scaffold"
    def __init__(self, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)
    def read(self) -> str   # returns importlib.metadata.version(DISTRIBUTION), e.g. "0.1.0.dev0"; no try/except (commands/ holds no logic): importlib.metadata.PackageNotFoundError propagates when the distribution is not installed; no SE exception in this ticket

Module src/hscaffold/terminal/version_flag.py (import: `from hscaffold.terminal.version_flag import VersionFlag`)
  class VersionFlag  (no base class; imports neither typer nor click, nor anything of commands/)
    def __init__(self, name: str, version: str, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)
    def show(self, given: bool, stop: Callable[[], NoReturn]) -> None   # when given is True: writes f"{name} {version}\n" to sys.stdout (sys.stdout.write, never print) and calls stop(); when False: only a DEBUG log, writes nothing and returns

Module src/hscaffold/commands/hscaffold_command.py (import: `from hscaffold.commands.hscaffold_command import HscaffoldCommand`)
  class HscaffoldCommand  (no base class)
    NAME: ClassVar[str] = "hscaffold"
    HELP: ClassVar[str] = "Battle-tested AI-agent harness and full SDLC for spec-driven development."
    VERSION_HELP: ClassVar[str] = "Print the version and exit."
    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__) (the one form AGENT.md allows, L-60); self.version = version or PackageVersion(self.logger)
    def _root(self, ctx: typer.Context, version: Annotated[bool, typer.Option("--version", help=VERSION_HELP, is_eager=True)] = False) -> None   # the Typer root callback (Internal Helpers Methods banner): VersionFlag(self.NAME, self.version.read(), self.logger).show(version, ctx.exit), and a DEBUG log; no if
    def application(self) -> typer.Typer   # typer.Typer(name=NAME, help=HELP, add_completion=False, no_args_is_help=True, pretty_exceptions_show_locals=False) with app.callback(invoke_without_command=True, help=HELP)(self._root); registers every command class built so far (none in T0.05)
    @classmethod
    def main(cls) -> None   # the console script: cls().application()(prog_name=cls.NAME); standalone mode ends the process with SystemExit (code 0 for --version and --help)

Behaviour the tests check:
- `hscaffold --version` writes exactly f"hscaffold {importlib.metadata.version('harness-scaffold')}\n" to stdout, nothing to stderr, and exits 0. A second run gives the same stdout, stderr and exit code, and creates or changes no file in its working folder.
- `hscaffold --help` exits 0 and its stdout contains "Usage:", HscaffoldCommand.HELP, "--version" and "--help", plus the name of every command of `application().registered_commands` (none in T0.05), each with a non-empty help.
- In-process: `typer.testing.CliRunner().invoke(HscaffoldCommand().application(), ["--version"], prog_name="hscaffold")`. No test imports click: Typer 0.26 and later carry their own copy and no longer depend on it (plan change of 2026-12-04).
- `VersionFlag(...).show(False, stop)` writes nothing and never calls stop; `show(True, stop)` writes the line once and calls stop once (a test passes a stop that records its call and raises SystemExit(0)).
- Child process: the console script `shutil.which("hscaffold", path=sysconfig.get_path("scripts"))` (hscaffold.exe on Windows), run with cwd set to a tmp_path.

pyproject.toml:
- `[project] dependencies` holds `typer` (lower bound >=0.12 or the current release), and not click.
- `[project.scripts]` holds exactly one entry: `hscaffold = "hscaffold.commands.hscaffold_command:HscaffoldCommand.main"`.
- No `[project.gui-scripts]`.
- So the installed distribution `harness-scaffold` has exactly one entry point of group `console_scripts`, named `hscaffold`, with that value, and none of group `gui_scripts`.

Exceptions: the engine raises none of its own in T0.05 (the SE bases come with T0.08).

### <a id="k04"></a>K04: Second-run tests of the first commands (REQ-T01-03)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/commands/test_second_run.py`

**Done when:** `uv run pytest --collect-only -q tests/commands/test_second_run.py` collects the tests with no error, and `uv run ruff check tests/commands/test_second_run.py` and `uv run ruff format --check tests/commands/test_second_run.py` pass.

**Brief:**

Write the second-run tests of the first commands, before the code exists. They apply these pages:
- REQ-T01-03 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md): acceptance criteria 1 and 6, and its Tests section, which runs each command twice in a temporary folder and compares the folder, the output and the exit code.
- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md): Tests.
- TICKET acceptance 4.

File: `tests/commands/test_second_run.py`, holding one class `TestSecondRun`. Use `pytest.mark.parametrize` over the first commands' argument lists `["--version"]` and `["--help"]`. For each:
1. Find the console script with `shutil.which("hscaffold", path=sysconfig.get_path("scripts"))`.
2. Run it twice as a child process with `cwd=tmp_path`, `capture_output=True`, `timeout=60`, and an environment of `os.environ` plus `NO_COLOR=1` and `COLUMNS=120`.
3. Assert that both runs have the same exit code (0), the same stdout and the same stderr, decoded as UTF-8 with `errors="replace"`.
4. Assert that `tmp_path` is unchanged: snapshot it before the first run and after the second, as a sorted list of (relative path, bytes, `st_mtime_ns`). The folder starts empty and must still be empty.

This file imports no `hscaffold` module, so it must collect cleanly. Its tests fail until the implementers declare the script and write the class. Keep the helpers inside the class (no shared helper file). Follow AGENT.md's test rules.

Interface (the tests and the code meet on it): Module src/hscaffold/commands/package_version.py (import: `from hscaffold.commands.package_version import PackageVersion`)
  class PackageVersion  (no base class)
    DISTRIBUTION: ClassVar[str] = "harness-scaffold"
    def __init__(self, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)
    def read(self) -> str   # returns importlib.metadata.version(DISTRIBUTION), e.g. "0.1.0.dev0"; no try/except (commands/ holds no logic): importlib.metadata.PackageNotFoundError propagates when the distribution is not installed; no SE exception in this ticket

Module src/hscaffold/terminal/version_flag.py (import: `from hscaffold.terminal.version_flag import VersionFlag`)
  class VersionFlag  (no base class; imports neither typer nor click, nor anything of commands/)
    def __init__(self, name: str, version: str, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)
    def show(self, given: bool, stop: Callable[[], NoReturn]) -> None   # when given is True: writes f"{name} {version}\n" to sys.stdout (sys.stdout.write, never print) and calls stop(); when False: only a DEBUG log, writes nothing and returns

Module src/hscaffold/commands/hscaffold_command.py (import: `from hscaffold.commands.hscaffold_command import HscaffoldCommand`)
  class HscaffoldCommand  (no base class)
    NAME: ClassVar[str] = "hscaffold"
    HELP: ClassVar[str] = "Battle-tested AI-agent harness and full SDLC for spec-driven development."
    VERSION_HELP: ClassVar[str] = "Print the version and exit."
    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__) (the one form AGENT.md allows, L-60); self.version = version or PackageVersion(self.logger)
    def _root(self, ctx: typer.Context, version: Annotated[bool, typer.Option("--version", help=VERSION_HELP, is_eager=True)] = False) -> None   # the Typer root callback (Internal Helpers Methods banner): VersionFlag(self.NAME, self.version.read(), self.logger).show(version, ctx.exit), and a DEBUG log; no if
    def application(self) -> typer.Typer   # typer.Typer(name=NAME, help=HELP, add_completion=False, no_args_is_help=True, pretty_exceptions_show_locals=False) with app.callback(invoke_without_command=True, help=HELP)(self._root); registers every command class built so far (none in T0.05)
    @classmethod
    def main(cls) -> None   # the console script: cls().application()(prog_name=cls.NAME); standalone mode ends the process with SystemExit (code 0 for --version and --help)

Behaviour the tests check:
- `hscaffold --version` writes exactly f"hscaffold {importlib.metadata.version('harness-scaffold')}\n" to stdout, nothing to stderr, and exits 0. A second run gives the same stdout, stderr and exit code, and creates or changes no file in its working folder.
- `hscaffold --help` exits 0 and its stdout contains "Usage:", HscaffoldCommand.HELP, "--version" and "--help", plus the name of every command of `application().registered_commands` (none in T0.05), each with a non-empty help.
- In-process: `typer.testing.CliRunner().invoke(HscaffoldCommand().application(), ["--version"], prog_name="hscaffold")`. No test imports click: Typer 0.26 and later carry their own copy and no longer depend on it (plan change of 2026-12-04).
- `VersionFlag(...).show(False, stop)` writes nothing and never calls stop; `show(True, stop)` writes the line once and calls stop once (a test passes a stop that records its call and raises SystemExit(0)).
- Child process: the console script `shutil.which("hscaffold", path=sysconfig.get_path("scripts"))` (hscaffold.exe on Windows), run with cwd set to a tmp_path.

pyproject.toml:
- `[project] dependencies` holds `typer` (lower bound >=0.12 or the current release), and not click.
- `[project.scripts]` holds exactly one entry: `hscaffold = "hscaffold.commands.hscaffold_command:HscaffoldCommand.main"`.
- No `[project.gui-scripts]`.
- So the installed distribution `harness-scaffold` has exactly one entry point of group `console_scripts`, named `hscaffold`, with that value, and none of group `gui_scripts`.

Exceptions: the engine raises none of its own in T0.05 (the SE bases come with T0.08).

### <a id="k05"></a>K05: Declare the Typer dependency and the hscaffold console script in pyproject.toml, and relock

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K07](#k07), [K08](#k08) |

**Files** (only this task may change them in its wave):

- `pyproject.toml`
- `uv.lock`

**Done when:** `uv lock --locked` exits 0. `uv sync --locked` exits 0. `uv run pytest tests/commands/test_console_script.py -k entry` (the metadata test) passes. `uv run python -c "import typer"` exits 0.

**Brief:**

Make `harness-scaffold` an installable package with one command. This applies REQ-T01-01 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md), acceptance criterion 3: exactly one console script. It also applies I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), Implementations; D2 (docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md), Typer; D16 (docs/specs/06-decisions/vision/d16-name-harness-scaffold-and-hscaffold.md), the command `hscaffold`; and docs/specs/03-technical/repository-layout.md, `pyproject.toml` at the root.

In `pyproject.toml`:
- Add `typer` to `[project] dependencies`, with `uv add "typer>=0.12"` or the current release as the lower bound. Typer brings click and rich. Add no other runtime dependency.
- Add a `[project.scripts]` table with exactly one entry: `hscaffold = "hscaffold.commands.hscaffold_command:HscaffoldCommand.main"`.
- Add no `[project.gui-scripts]` and no other console script. Change nothing else: keep `requires-python`, since Q1 is open and the ticket takes what the project already fixes.

Regenerate `uv.lock` with `uv lock`, never by hand, so that `uv sync --locked` in CI (`.github/workflows/ci.yml`) passes on the three systems.

The module the script points to is written by another task, so `uv run hscaffold` fails until that task is integrated. The metadata test of `tests/commands/test_console_script.py` (the one entry point) must already pass.

Interface (the tests and the code meet on it): Module src/hscaffold/commands/package_version.py (import: `from hscaffold.commands.package_version import PackageVersion`)
  class PackageVersion  (no base class)
    DISTRIBUTION: ClassVar[str] = "harness-scaffold"
    def __init__(self, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)
    def read(self) -> str   # returns importlib.metadata.version(DISTRIBUTION), e.g. "0.1.0.dev0"; no try/except (commands/ holds no logic): importlib.metadata.PackageNotFoundError propagates when the distribution is not installed; no SE exception in this ticket

Module src/hscaffold/terminal/version_flag.py (import: `from hscaffold.terminal.version_flag import VersionFlag`)
  class VersionFlag  (no base class; imports neither typer nor click, nor anything of commands/)
    def __init__(self, name: str, version: str, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)
    def show(self, given: bool, stop: Callable[[], NoReturn]) -> None   # when given is True: writes f"{name} {version}\n" to sys.stdout (sys.stdout.write, never print) and calls stop(); when False: only a DEBUG log, writes nothing and returns

Module src/hscaffold/commands/hscaffold_command.py (import: `from hscaffold.commands.hscaffold_command import HscaffoldCommand`)
  class HscaffoldCommand  (no base class)
    NAME: ClassVar[str] = "hscaffold"
    HELP: ClassVar[str] = "Battle-tested AI-agent harness and full SDLC for spec-driven development."
    VERSION_HELP: ClassVar[str] = "Print the version and exit."
    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__) (the one form AGENT.md allows, L-60); self.version = version or PackageVersion(self.logger)
    def _root(self, ctx: typer.Context, version: Annotated[bool, typer.Option("--version", help=VERSION_HELP, is_eager=True)] = False) -> None   # the Typer root callback (Internal Helpers Methods banner): VersionFlag(self.NAME, self.version.read(), self.logger).show(version, ctx.exit), and a DEBUG log; no if
    def application(self) -> typer.Typer   # typer.Typer(name=NAME, help=HELP, add_completion=False, no_args_is_help=True, pretty_exceptions_show_locals=False) with app.callback(invoke_without_command=True, help=HELP)(self._root); registers every command class built so far (none in T0.05)
    @classmethod
    def main(cls) -> None   # the console script: cls().application()(prog_name=cls.NAME); standalone mode ends the process with SystemExit (code 0 for --version and --help)

Behaviour the tests check:
- `hscaffold --version` writes exactly f"hscaffold {importlib.metadata.version('harness-scaffold')}\n" to stdout, nothing to stderr, and exits 0. A second run gives the same stdout, stderr and exit code, and creates or changes no file in its working folder.
- `hscaffold --help` exits 0 and its stdout contains "Usage:", HscaffoldCommand.HELP, "--version" and "--help", plus the name of every command of `application().registered_commands` (none in T0.05), each with a non-empty help.
- In-process: `typer.testing.CliRunner().invoke(HscaffoldCommand().application(), ["--version"], prog_name="hscaffold")`. No test imports click: Typer 0.26 and later carry their own copy and no longer depend on it (plan change of 2026-12-04).
- `VersionFlag(...).show(False, stop)` writes nothing and never calls stop; `show(True, stop)` writes the line once and calls stop once (a test passes a stop that records its call and raises SystemExit(0)).
- Child process: the console script `shutil.which("hscaffold", path=sysconfig.get_path("scripts"))` (hscaffold.exe on Windows), run with cwd set to a tmp_path.

pyproject.toml:
- `[project] dependencies` holds `typer` (lower bound >=0.12 or the current release), and not click.
- `[project.scripts]` holds exactly one entry: `hscaffold = "hscaffold.commands.hscaffold_command:HscaffoldCommand.main"`.
- No `[project.gui-scripts]`.
- So the installed distribution `harness-scaffold` has exactly one entry point of group `console_scripts`, named `hscaffold`, with that value, and none of group `gui_scripts`.

Exceptions: the engine raises none of its own in T0.05 (the SE bases come with T0.08).

### <a id="k06"></a>K06: PackageVersion: read the installed version of harness-scaffold

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K07](#k07), [K08](#k08) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/commands/package_version.py`

**Done when:** `uv run pytest tests/commands/test_package_version.py -n 2` passes. `uv run pytest tests/conventions -n 2` passes. `uv run ruff check src/hscaffold/commands` and `uv run ruff format --check src/hscaffold/commands/package_version.py` pass. `uv run mypy src/hscaffold` passes.

**Brief:**

Write `src/hscaffold/commands/package_version.py` with the class `PackageVersion`, the module that the `hscaffold` command class calls for the version it prints. This applies REQ-T01-01 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md), I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md) and D16 (docs/specs/06-decisions/vision/d16-name-harness-scaffold-and-hscaffold.md). Its place in `src/hscaffold/commands/` follows docs/specs/03-technical/repository-layout.md: it is a file directly in a feature folder, about no entity.

`read()` returns `importlib.metadata.version(self.DISTRIBUTION)` and logs it at DEBUG through `self.logger`.

Every file under `src/hscaffold/commands/` is read by the `command-logic` convention scanner. It must hold no `if`, conditional expression, loop, `try`, `with`, `match` or comprehension, so a `PackageNotFoundError` simply propagates (the SE exception bases come with T0.08). The constructor may use `logger if logger else getLogger(__name__)`? No: a conditional expression is logic there, so write `self.logger = logger or getLogger(__name__)`, a boolean operation the scanner allows.

Follow AGENT.md and CLAUDE.md in full:
- `from __future__ import annotations` first, then the import groups with their comments.
- `typing.Optional`, a `ClassVar` constant in UPPER_CASE.
- A Google docstring on the class (with `Attributes:`) and on every method (`Args:` and `Returns:`), in British English.
- The logger as the last constructor argument, lazy log arguments, and no `print`.

Interface (the tests and the code meet on it): Module src/hscaffold/commands/package_version.py (import: `from hscaffold.commands.package_version import PackageVersion`)
  class PackageVersion  (no base class)
    DISTRIBUTION: ClassVar[str] = "harness-scaffold"
    def __init__(self, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)
    def read(self) -> str   # returns importlib.metadata.version(DISTRIBUTION), e.g. "0.1.0.dev0"; no try/except (commands/ holds no logic): importlib.metadata.PackageNotFoundError propagates when the distribution is not installed; no SE exception in this ticket

Module src/hscaffold/terminal/version_flag.py (import: `from hscaffold.terminal.version_flag import VersionFlag`)
  class VersionFlag  (no base class; imports neither typer nor click, nor anything of commands/)
    def __init__(self, name: str, version: str, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)
    def show(self, given: bool, stop: Callable[[], NoReturn]) -> None   # when given is True: writes f"{name} {version}\n" to sys.stdout (sys.stdout.write, never print) and calls stop(); when False: only a DEBUG log, writes nothing and returns

Module src/hscaffold/commands/hscaffold_command.py (import: `from hscaffold.commands.hscaffold_command import HscaffoldCommand`)
  class HscaffoldCommand  (no base class)
    NAME: ClassVar[str] = "hscaffold"
    HELP: ClassVar[str] = "Battle-tested AI-agent harness and full SDLC for spec-driven development."
    VERSION_HELP: ClassVar[str] = "Print the version and exit."
    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__) (the one form AGENT.md allows, L-60); self.version = version or PackageVersion(self.logger)
    def _root(self, ctx: typer.Context, version: Annotated[bool, typer.Option("--version", help=VERSION_HELP, is_eager=True)] = False) -> None   # the Typer root callback (Internal Helpers Methods banner): VersionFlag(self.NAME, self.version.read(), self.logger).show(version, ctx.exit), and a DEBUG log; no if
    def application(self) -> typer.Typer   # typer.Typer(name=NAME, help=HELP, add_completion=False, no_args_is_help=True, pretty_exceptions_show_locals=False) with app.callback(invoke_without_command=True, help=HELP)(self._root); registers every command class built so far (none in T0.05)
    @classmethod
    def main(cls) -> None   # the console script: cls().application()(prog_name=cls.NAME); standalone mode ends the process with SystemExit (code 0 for --version and --help)

Behaviour the tests check:
- `hscaffold --version` writes exactly f"hscaffold {importlib.metadata.version('harness-scaffold')}\n" to stdout, nothing to stderr, and exits 0. A second run gives the same stdout, stderr and exit code, and creates or changes no file in its working folder.
- `hscaffold --help` exits 0 and its stdout contains "Usage:", HscaffoldCommand.HELP, "--version" and "--help", plus the name of every command of `application().registered_commands` (none in T0.05), each with a non-empty help.
- In-process: `typer.testing.CliRunner().invoke(HscaffoldCommand().application(), ["--version"], prog_name="hscaffold")`. No test imports click: Typer 0.26 and later carry their own copy and no longer depend on it (plan change of 2026-12-04).
- `VersionFlag(...).show(False, stop)` writes nothing and never calls stop; `show(True, stop)` writes the line once and calls stop once (a test passes a stop that records its call and raises SystemExit(0)).
- Child process: the console script `shutil.which("hscaffold", path=sysconfig.get_path("scripts"))` (hscaffold.exe on Windows), run with cwd set to a tmp_path.

pyproject.toml:
- `[project] dependencies` holds `typer` (lower bound >=0.12 or the current release), and not click.
- `[project.scripts]` holds exactly one entry: `hscaffold = "hscaffold.commands.hscaffold_command:HscaffoldCommand.main"`.
- No `[project.gui-scripts]`.
- So the installed distribution `harness-scaffold` has exactly one entry point of group `console_scripts`, named `hscaffold`, with that value, and none of group `gui_scripts`.

Exceptions: the engine raises none of its own in T0.05 (the SE bases come with T0.08).

### <a id="k07"></a>K07: HscaffoldCommand and VersionFlag: the Typer application, --version and the console-script entry

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K09](#k09) | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/commands/hscaffold_command.py`
- `src/hscaffold/terminal/version_flag.py`

**Done when:** `uv run pytest tests/commands tests/terminal -n 2` passes. `uv run pytest tests/conventions -n 2` passes. `uv run pytest tests/layout -n 2` passes. `uv run ruff check src/hscaffold tests/commands tests/terminal` passes. `uv run ruff format --check src/hscaffold/commands/hscaffold_command.py src/hscaffold/terminal/version_flag.py` passes. `uv run mypy src/hscaffold` passes. `uv run hscaffold --version` prints `hscaffold 0.1.0.dev0` and exits 0.

**Brief:**

Write `src/hscaffold/commands/hscaffold_command.py` with the class `HscaffoldCommand` (the root command class of `hscaffold`, its Typer application and the classmethod `main` that the console script of `pyproject.toml` points to), and `src/hscaffold/terminal/version_flag.py` with the class `VersionFlag`, which prints the version. This applies these pages:
- REQ-T01-01 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md): acceptance criteria 1, 3, 4 and 6.
- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md): `--version` and `--help` with exit 0, the result on stdout and nothing else there.
- REQ-T01-03 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md): a second run gives the same output and writes nothing.
- D2 (docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md) and D16 (docs/specs/06-decisions/vision/d16-name-harness-scaffold-and-hscaffold.md).
- docs/specs/03-technical/repository-layout.md: one Typer command class per command in `commands/`, with no logic; `terminal/` is the engine's output kit.

Plan change of 2026-12-04, approved by the person (TKT-11): the lock resolves Typer 0.29.3, and Typer 0.26 and later no longer depend on click. Use no click at all, and do not add it to `pyproject.toml`.

The rules that shape the code:
- Typer is imported only in `src/hscaffold/commands/` (`command-line-library` scanner). `VersionFlag` imports neither typer nor click, nor anything of `commands/`.
- The command class holds no logic (`command-logic` scanner): no `if`, conditional expression, loop, `try`, `with`, `match` or comprehension, but the logger default `self.logger = logger if logger else getLogger(__name__)` in `__init__`, the one form AGENT.md allows (L-60).
- So `--version` is a plain boolean option of the root callback, `_root(self, ctx: typer.Context, version: Annotated[bool, typer.Option("--version", help=VERSION_HELP, is_eager=True)] = False)`, registered with `app.callback(invoke_without_command=True, help=self.HELP)(self._root)`. `_root` calls `VersionFlag(self.NAME, self.version.read(), self.logger).show(version, ctx.exit)`. `VersionFlag.show` holds the one `if`: when the flag is given it writes the line with `sys.stdout.write` (never `print`) and calls `stop()`.
- Nothing reads `sys.argv`, and nothing sits at module level: the Typer application is built in `application()`.
- Build the Typer with `add_completion=False`, `no_args_is_help=True` and `pretty_exceptions_show_locals=False`. `main` runs `cls().application()(prog_name=cls.NAME)` and returns `None`.
- Log what is done (DEBUG and INFO, lazy arguments) through the logger, which goes to stderr. Typer prints the help; only `VersionFlag` writes the version.

Follow AGENT.md and CLAUDE.md in full: the import groups with their comments, `Optional` and `Callable` from typing, the constants as `ClassVar`, the banners (`_root` under "Internal Helpers Methods", `application` and `main` under "Publicly Exposed Methods"; `show` under "Publicly Exposed Methods"), Google docstrings in British English with `Attributes:`, `Args:` and `Returns:`, the logger as the last constructor argument, and no `print`.

All the tests of `tests/commands/` and `tests/terminal/` must pass, on Windows, macOS and Linux alike.

Interface (the tests and the code meet on it): Module src/hscaffold/commands/package_version.py (import: `from hscaffold.commands.package_version import PackageVersion`)
  class PackageVersion  (no base class)
    DISTRIBUTION: ClassVar[str] = "harness-scaffold"
    def __init__(self, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)
    def read(self) -> str   # returns importlib.metadata.version(DISTRIBUTION), e.g. "0.1.0.dev0"; no try/except (commands/ holds no logic): importlib.metadata.PackageNotFoundError propagates when the distribution is not installed; no SE exception in this ticket

Module src/hscaffold/terminal/version_flag.py (import: `from hscaffold.terminal.version_flag import VersionFlag`)
  class VersionFlag  (no base class; imports neither typer nor click, nor anything of commands/)
    def __init__(self, name: str, version: str, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)
    def show(self, given: bool, stop: Callable[[], NoReturn]) -> None   # when given is True: writes f"{name} {version}\n" to sys.stdout (sys.stdout.write, never print) and calls stop(); when False: only a DEBUG log, writes nothing and returns

Module src/hscaffold/commands/hscaffold_command.py (import: `from hscaffold.commands.hscaffold_command import HscaffoldCommand`)
  class HscaffoldCommand  (no base class)
    NAME: ClassVar[str] = "hscaffold"
    HELP: ClassVar[str] = "Battle-tested AI-agent harness and full SDLC for spec-driven development."
    VERSION_HELP: ClassVar[str] = "Print the version and exit."
    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__) (the one form AGENT.md allows, L-60); self.version = version or PackageVersion(self.logger)
    def _root(self, ctx: typer.Context, version: Annotated[bool, typer.Option("--version", help=VERSION_HELP, is_eager=True)] = False) -> None   # the Typer root callback (Internal Helpers Methods banner): VersionFlag(self.NAME, self.version.read(), self.logger).show(version, ctx.exit), and a DEBUG log; no if
    def application(self) -> typer.Typer   # typer.Typer(name=NAME, help=HELP, add_completion=False, no_args_is_help=True, pretty_exceptions_show_locals=False) with app.callback(invoke_without_command=True, help=HELP)(self._root); registers every command class built so far (none in T0.05)
    @classmethod
    def main(cls) -> None   # the console script: cls().application()(prog_name=cls.NAME); standalone mode ends the process with SystemExit (code 0 for --version and --help)

Behaviour the tests check:
- `hscaffold --version` writes exactly f"hscaffold {importlib.metadata.version('harness-scaffold')}\n" to stdout, nothing to stderr, and exits 0. A second run gives the same stdout, stderr and exit code, and creates or changes no file in its working folder.
- `hscaffold --help` exits 0 and its stdout contains "Usage:", HscaffoldCommand.HELP, "--version" and "--help", plus the name of every command of `application().registered_commands` (none in T0.05), each with a non-empty help.
- In-process: `typer.testing.CliRunner().invoke(HscaffoldCommand().application(), ["--version"], prog_name="hscaffold")`. No test imports click: Typer 0.26 and later carry their own copy and no longer depend on it (plan change of 2026-12-04).
- `VersionFlag(...).show(False, stop)` writes nothing and never calls stop; `show(True, stop)` writes the line once and calls stop once (a test passes a stop that records its call and raises SystemExit(0)).
- Child process: the console script `shutil.which("hscaffold", path=sysconfig.get_path("scripts"))` (hscaffold.exe on Windows), run with cwd set to a tmp_path.

pyproject.toml:
- `[project] dependencies` holds `typer` (lower bound >=0.12 or the current release), and not click.
- `[project.scripts]` holds exactly one entry: `hscaffold = "hscaffold.commands.hscaffold_command:HscaffoldCommand.main"`.
- No `[project.gui-scripts]`.
- So the installed distribution `harness-scaffold` has exactly one entry point of group `console_scripts`, named `hscaffold`, with that value, and none of group `gui_scripts`.

Exceptions: the engine raises none of its own in T0.05 (the SE bases come with T0.08).

### <a id="k08"></a>K08: READMEs of src/hscaffold/commands and src/hscaffold, and the commands graph

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K05](#k05), [K06](#k06), [K07](#k07) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/commands/README.md`
- `src/hscaffold/commands/.graphify/`
- `src/hscaffold/README.md`
- `src/hscaffold/terminal/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/commands` prints nothing.

**Brief:**

T0.05 adds the first code to `src/hscaffold/commands/`. Under TKT-29 (docs/harness/rules/tkt-29.md), rewrite its `README.md` in the shape of the `readme` skill (`.claude/skills/readme/SKILL.md` and its template `.claude/skills/readme/templates/README.md`):
- The header, the status callout and the table of contents.
- The sections Overview, Business logic, How it works, Code graph and Structure, in this order.

Describe how the folder works, with each step linked to its file:
1. The console script `hscaffold` declared in `pyproject.toml`.
2. `HscaffoldCommand.main` in `hscaffold_command.py`.
3. The Typer application from `application()`, whose root callback hands `--version` to `VersionFlag.show` in `src/hscaffold/terminal/version_flag.py`.
4. `PackageVersion.read` in `package_version.py`, which reads the installed metadata.

Give at least one Mermaid diagram of that flow. State the rules with their IDs and links:
- REQ-T01-01 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md): one package, one console script, and one command class per command, holding no logic.
- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md): stdout and exit codes are the contract.
- REQ-T01-03 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md): every command has a second-run test, in `tests/commands/`.
- D2 (docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md) and D16 (docs/specs/06-decisions/vision/d16-name-harness-scaffold-and-hscaffold.md).

Say how to run it: `uv run hscaffold --version` and `uv run hscaffold --help`. Draw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/commands`, which writes `src/hscaffold/commands/.graphify/`, and show it under Code graph.

Invent nothing (TKT-8). Say what is still to come, and from which ticket:
- The sub-commands `init`, `adopt` and the rest of I-T01-01 come in later phases.
- The logging set-up and the SE error messages come with T0.08.
- The frozen binary comes with T0.10.
- The unknown-command behaviour and `python -m hscaffold` are Proposed and not built.

Also rewrite the text of `src/hscaffold/README.md` (the package container folder) to the same shape. It currently says "Filled from T0.05": describe the package as it now stands, with its `hscaffold` command and the folders still empty and the tickets that fill them, per docs/specs/03-technical/repository-layout.md. Do not draw or edit `src/hscaffold/.graphify/`: a container's graph is redrawn by `ticket_tree.py integrate` (TKT-29), so it belongs to no task. Do not change any other README. Write plain British English with no em dash.

Plan change of 2026-12-04: also update `src/hscaffold/terminal/README.md` to say that the folder now holds `version_flag.py` (`VersionFlag`, which writes the version for `hscaffold --version`), and that the rest of the terminal kit (theme, prompts, progress, plain and non-interactive output) comes with T0.09. Keep its shape; invent nothing.

### <a id="k09"></a>K09: Tests of HscaffoldCommand without click, and of VersionFlag (replaces K02, plan change)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/commands/test_hscaffold_command.py`
- `tests/terminal/test_version_flag.py`

**Done when:** `uv run ruff check tests/commands/test_hscaffold_command.py tests/terminal/test_version_flag.py` and `uv run ruff format --check` on both pass, `grep -rn "click" tests/commands tests/terminal` finds no import of click, and `uv run pytest --collect-only -q tests/terminal/test_version_flag.py` reports only the expected ImportError of `hscaffold.terminal.version_flag`.

**Brief:**

Plan change of 2026-12-04, approved by the person (TKT-11): the lock resolves Typer 0.29.3, and Typer 0.26 and later no longer depend on click (they carry their own copy). So no test may import click, `command()` is gone, and `--version` is a plain Typer option of the root callback that hands its value to `VersionFlag` (src/hscaffold/terminal/version_flag.py), which holds the one `if`: a command class holds no logic (`command-logic` scanner), and only commands/ may import typer (`command-line-library` scanner), so `HscaffoldCommand` passes Typer's `ctx.exit` to `VersionFlag.show` as its `stop`.

1. Rewrite `tests/commands/test_hscaffold_command.py` (written by K02, which this task replaces: K02's tests are integrated but import click) to the new interface, keeping every case K02 covered:
- Use `typer.testing.CliRunner` and invoke `HscaffoldCommand().application()`, never click.
- Drop `test_the_command_is_a_click_group` and anything about `command()`.
- The contract test reads `application().registered_commands`: each name appears in `--help` and has a non-empty help. It passes vacuously in T0.05.
- Keep: `application()` returns a `typer.Typer`; `--version` exits 0 with exactly f"hscaffold {importlib.metadata.version('harness-scaffold')}\n" on stdout; the injected `PackageVersion` is the one read; `--help` holds "Usage:", `HscaffoldCommand.HELP`, "--version" and "--help"; two `--version` runs give the same output and exit code (REQ-T01-03).
2. Write `tests/terminal/test_version_flag.py`, one class `TestVersionFlag`:
- `show(False, stop)` writes nothing to stdout (capsys) and never calls stop.
- `show(True, stop)` writes f"{name} {version}\n" once and calls stop once; the test's stop records the call and raises `SystemExit(0)`, so assert with `pytest.raises(SystemExit)`.
- A logger passed to the constructor is stored on `self.logger`.

Pages: REQ-T01-01 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md), I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), REQ-T01-03, D2, D16. Invoke with `prog_name="hscaffold"` and `env={"NO_COLOR": "1", "COLUMNS": "120"}`. Follow AGENT.md's test rules: one class per file, sentence names, no mocks, no `__init__.py`. The imports of `hscaffold.terminal.version_flag` and of the new `HscaffoldCommand` interface fail until K07 writes them: that is the expected failure (TKT-4).

Interface (the tests and the code meet on it): Module src/hscaffold/commands/package_version.py (import: `from hscaffold.commands.package_version import PackageVersion`)
  class PackageVersion  (no base class)
    DISTRIBUTION: ClassVar[str] = "harness-scaffold"
    def __init__(self, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)
    def read(self) -> str   # returns importlib.metadata.version(DISTRIBUTION), e.g. "0.1.0.dev0"; no try/except (commands/ holds no logic): importlib.metadata.PackageNotFoundError propagates when the distribution is not installed; no SE exception in this ticket

Module src/hscaffold/terminal/version_flag.py (import: `from hscaffold.terminal.version_flag import VersionFlag`)
  class VersionFlag  (no base class; imports neither typer nor click, nor anything of commands/)
    def __init__(self, name: str, version: str, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)
    def show(self, given: bool, stop: Callable[[], NoReturn]) -> None   # when given is True: writes f"{name} {version}\n" to sys.stdout (sys.stdout.write, never print) and calls stop(); when False: only a DEBUG log, writes nothing and returns

Module src/hscaffold/commands/hscaffold_command.py (import: `from hscaffold.commands.hscaffold_command import HscaffoldCommand`)
  class HscaffoldCommand  (no base class)
    NAME: ClassVar[str] = "hscaffold"
    HELP: ClassVar[str] = "Battle-tested AI-agent harness and full SDLC for spec-driven development."
    VERSION_HELP: ClassVar[str] = "Print the version and exit."
    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__) (the one form AGENT.md allows, L-60); self.version = version or PackageVersion(self.logger)
    def _root(self, ctx: typer.Context, version: Annotated[bool, typer.Option("--version", help=VERSION_HELP, is_eager=True)] = False) -> None   # the Typer root callback (Internal Helpers Methods banner): VersionFlag(self.NAME, self.version.read(), self.logger).show(version, ctx.exit), and a DEBUG log; no if
    def application(self) -> typer.Typer   # typer.Typer(name=NAME, help=HELP, add_completion=False, no_args_is_help=True, pretty_exceptions_show_locals=False) with app.callback(invoke_without_command=True, help=HELP)(self._root); registers every command class built so far (none in T0.05)
    @classmethod
    def main(cls) -> None   # the console script: cls().application()(prog_name=cls.NAME); standalone mode ends the process with SystemExit (code 0 for --version and --help)

Behaviour the tests check:
- `hscaffold --version` writes exactly f"hscaffold {importlib.metadata.version('harness-scaffold')}\n" to stdout, nothing to stderr, and exits 0. A second run gives the same stdout, stderr and exit code, and creates or changes no file in its working folder.
- `hscaffold --help` exits 0 and its stdout contains "Usage:", HscaffoldCommand.HELP, "--version" and "--help", plus the name of every command of `application().registered_commands` (none in T0.05), each with a non-empty help.
- In-process: `typer.testing.CliRunner().invoke(HscaffoldCommand().application(), ["--version"], prog_name="hscaffold")`. No test imports click: Typer 0.26 and later carry their own copy and no longer depend on it (plan change of 2026-12-04).
- `VersionFlag(...).show(False, stop)` writes nothing and never calls stop; `show(True, stop)` writes the line once and calls stop once (a test passes a stop that records its call and raises SystemExit(0)).
- Child process: the console script `shutil.which("hscaffold", path=sysconfig.get_path("scripts"))` (hscaffold.exe on Windows), run with cwd set to a tmp_path.

pyproject.toml:
- `[project] dependencies` holds `typer` (lower bound >=0.12 or the current release), and not click.
- `[project.scripts]` holds exactly one entry: `hscaffold = "hscaffold.commands.hscaffold_command:HscaffoldCommand.main"`.
- No `[project.gui-scripts]`.
- So the installed distribution `harness-scaffold` has exactly one entry point of group `console_scripts`, named `hscaffold`, with that value, and none of group `gui_scripts`.

Exceptions: the engine raises none of its own in T0.05 (the SE bases come with T0.08).

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of PackageVersion, the installed version reader",
    "agent": "test-writer",
    "wave": 1,
    "depends_on": [],
    "files": [
      "tests/commands/test_package_version.py"
    ],
    "brief": "Write the tests of the module that reads the installed version of the `harness-scaffold` package, before the code exists. The version is the one `hscaffold --version` prints, per REQ-T01-01 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md) and I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md). The package name comes from D16 (docs/specs/06-decisions/vision/d16-name-harness-scaffold-and-hscaffold.md). The folder is the one docs/specs/03-technical/repository-layout.md places.\n\nFile: `tests/commands/test_package_version.py`, holding one class `TestPackageVersion` (AGENT.md, Tests): no `__init__.py`, sentence names, no `unittest.mock`, no docstrings needed. Cover these cases:\n- `PackageVersion.DISTRIBUTION == \"harness-scaffold\"`.\n- `PackageVersion().read()` equals `importlib.metadata.version(\"harness-scaffold\")`.\n- `read()` equals the `[project] version` of the root `pyproject.toml`, read with `tomllib` (standard library on 3.11) from `Path(__file__).resolve().parents[2] / \"pyproject.toml\"` with `encoding` handled (open in `rb`). The current version is `0.1.0.dev0`, already in normalised form.\n- Two calls return the same string (REQ-T01-03, docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md).\n- A logger passed to the constructor is the one stored on `self.logger`. Without one, `self.logger` is a `logging.Logger`.\n\nThe import of `hscaffold.commands.package_version` fails until the implementer writes it. That is the one expected collection error: report it (TKT-4). Follow AGENT.md's test rules, and `tests/conventions` must still pass on your file.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/commands/package_version.py (import: `from hscaffold.commands.package_version import PackageVersion`)\n  class PackageVersion  (no base class)\n    DISTRIBUTION: ClassVar[str] = \"harness-scaffold\"\n    def __init__(self, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def read(self) -> str   # returns importlib.metadata.version(DISTRIBUTION), e.g. \"0.1.0.dev0\"; no try/except (commands/ holds no logic): importlib.metadata.PackageNotFoundError propagates when the distribution is not installed; no SE exception in this ticket\n\nModule src/hscaffold/terminal/version_flag.py (import: `from hscaffold.terminal.version_flag import VersionFlag`)\n  class VersionFlag  (no base class; imports neither typer nor click, nor anything of commands/)\n    def __init__(self, name: str, version: str, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def show(self, given: bool, stop: Callable[[], NoReturn]) -> None   # when given is True: writes f\"{name} {version}\\n\" to sys.stdout (sys.stdout.write, never print) and calls stop(); when False: only a DEBUG log, writes nothing and returns\n\nModule src/hscaffold/commands/hscaffold_command.py (import: `from hscaffold.commands.hscaffold_command import HscaffoldCommand`)\n  class HscaffoldCommand  (no base class)\n    NAME: ClassVar[str] = \"hscaffold\"\n    HELP: ClassVar[str] = \"Battle-tested AI-agent harness and full SDLC for spec-driven development.\"\n    VERSION_HELP: ClassVar[str] = \"Print the version and exit.\"\n    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__) (the one form AGENT.md allows, L-60); self.version = version or PackageVersion(self.logger)\n    def _root(self, ctx: typer.Context, version: Annotated[bool, typer.Option(\"--version\", help=VERSION_HELP, is_eager=True)] = False) -> None   # the Typer root callback (Internal Helpers Methods banner): VersionFlag(self.NAME, self.version.read(), self.logger).show(version, ctx.exit), and a DEBUG log; no if\n    def application(self) -> typer.Typer   # typer.Typer(name=NAME, help=HELP, add_completion=False, no_args_is_help=True, pretty_exceptions_show_locals=False) with app.callback(invoke_without_command=True, help=HELP)(self._root); registers every command class built so far (none in T0.05)\n    @classmethod\n    def main(cls) -> None   # the console script: cls().application()(prog_name=cls.NAME); standalone mode ends the process with SystemExit (code 0 for --version and --help)\n\nBehaviour the tests check:\n- `hscaffold --version` writes exactly f\"hscaffold {importlib.metadata.version('harness-scaffold')}\\n\" to stdout, nothing to stderr, and exits 0. A second run gives the same stdout, stderr and exit code, and creates or changes no file in its working folder.\n- `hscaffold --help` exits 0 and its stdout contains \"Usage:\", HscaffoldCommand.HELP, \"--version\" and \"--help\", plus the name of every command of `application().registered_commands` (none in T0.05), each with a non-empty help.\n- In-process: `typer.testing.CliRunner().invoke(HscaffoldCommand().application(), [\"--version\"], prog_name=\"hscaffold\")`. No test imports click: Typer 0.26 and later carry their own copy and no longer depend on it (plan change of 2026-12-04).\n- `VersionFlag(...).show(False, stop)` writes nothing and never calls stop; `show(True, stop)` writes the line once and calls stop once (a test passes a stop that records its call and raises SystemExit(0)).\n- Child process: the console script `shutil.which(\"hscaffold\", path=sysconfig.get_path(\"scripts\"))` (hscaffold.exe on Windows), run with cwd set to a tmp_path.\n\npyproject.toml:\n- `[project] dependencies` holds `typer` (lower bound >=0.12 or the current release), and not click.\n- `[project.scripts]` holds exactly one entry: `hscaffold = \"hscaffold.commands.hscaffold_command:HscaffoldCommand.main\"`.\n- No `[project.gui-scripts]`.\n- So the installed distribution `harness-scaffold` has exactly one entry point of group `console_scripts`, named `hscaffold`, with that value, and none of group `gui_scripts`.\n\nExceptions: the engine raises none of its own in T0.05 (the SE bases come with T0.08).",
    "done_when": "`uv run pytest --collect-only -q tests/commands/test_package_version.py` reports only the expected ImportError of `hscaffold.commands.package_version` (code not written yet), and `uv run ruff check tests/commands/test_package_version.py` and `uv run ruff format --check tests/commands/test_package_version.py` pass.",
    "interface": "Module src/hscaffold/commands/package_version.py (import: `from hscaffold.commands.package_version import PackageVersion`)\n  class PackageVersion  (no base class)\n    DISTRIBUTION: ClassVar[str] = \"harness-scaffold\"\n    def __init__(self, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def read(self) -> str   # returns importlib.metadata.version(DISTRIBUTION), e.g. \"0.1.0.dev0\"; no try/except (commands/ holds no logic): importlib.metadata.PackageNotFoundError propagates when the distribution is not installed; no SE exception in this ticket\n\nModule src/hscaffold/terminal/version_flag.py (import: `from hscaffold.terminal.version_flag import VersionFlag`)\n  class VersionFlag  (no base class; imports neither typer nor click, nor anything of commands/)\n    def __init__(self, name: str, version: str, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def show(self, given: bool, stop: Callable[[], NoReturn]) -> None   # when given is True: writes f\"{name} {version}\\n\" to sys.stdout (sys.stdout.write, never print) and calls stop(); when False: only a DEBUG log, writes nothing and returns\n\nModule src/hscaffold/commands/hscaffold_command.py (import: `from hscaffold.commands.hscaffold_command import HscaffoldCommand`)\n  class HscaffoldCommand  (no base class)\n    NAME: ClassVar[str] = \"hscaffold\"\n    HELP: ClassVar[str] = \"Battle-tested AI-agent harness and full SDLC for spec-driven development.\"\n    VERSION_HELP: ClassVar[str] = \"Print the version and exit.\"\n    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__) (the one form AGENT.md allows, L-60); self.version = version or PackageVersion(self.logger)\n    def _root(self, ctx: typer.Context, version: Annotated[bool, typer.Option(\"--version\", help=VERSION_HELP, is_eager=True)] = False) -> None   # the Typer root callback (Internal Helpers Methods banner): VersionFlag(self.NAME, self.version.read(), self.logger).show(version, ctx.exit), and a DEBUG log; no if\n    def application(self) -> typer.Typer   # typer.Typer(name=NAME, help=HELP, add_completion=False, no_args_is_help=True, pretty_exceptions_show_locals=False) with app.callback(invoke_without_command=True, help=HELP)(self._root); registers every command class built so far (none in T0.05)\n    @classmethod\n    def main(cls) -> None   # the console script: cls().application()(prog_name=cls.NAME); standalone mode ends the process with SystemExit (code 0 for --version and --help)\n\nBehaviour the tests check:\n- `hscaffold --version` writes exactly f\"hscaffold {importlib.metadata.version('harness-scaffold')}\\n\" to stdout, nothing to stderr, and exits 0. A second run gives the same stdout, stderr and exit code, and creates or changes no file in its working folder.\n- `hscaffold --help` exits 0 and its stdout contains \"Usage:\", HscaffoldCommand.HELP, \"--version\" and \"--help\", plus the name of every command of `application().registered_commands` (none in T0.05), each with a non-empty help.\n- In-process: `typer.testing.CliRunner().invoke(HscaffoldCommand().application(), [\"--version\"], prog_name=\"hscaffold\")`. No test imports click: Typer 0.26 and later carry their own copy and no longer depend on it (plan change of 2026-12-04).\n- `VersionFlag(...).show(False, stop)` writes nothing and never calls stop; `show(True, stop)` writes the line once and calls stop once (a test passes a stop that records its call and raises SystemExit(0)).\n- Child process: the console script `shutil.which(\"hscaffold\", path=sysconfig.get_path(\"scripts\"))` (hscaffold.exe on Windows), run with cwd set to a tmp_path.\n\npyproject.toml:\n- `[project] dependencies` holds `typer` (lower bound >=0.12 or the current release), and not click.\n- `[project.scripts]` holds exactly one entry: `hscaffold = \"hscaffold.commands.hscaffold_command:HscaffoldCommand.main\"`.\n- No `[project.gui-scripts]`.\n- So the installed distribution `harness-scaffold` has exactly one entry point of group `console_scripts`, named `hscaffold`, with that value, and none of group `gui_scripts`.\n\nExceptions: the engine raises none of its own in T0.05 (the SE bases come with T0.08)."
  },
  {
    "id": "K03",
    "title": "Tests of the console script: one entry point, --version and --help as a child process",
    "agent": "test-writer",
    "wave": 1,
    "depends_on": [],
    "files": [
      "tests/commands/test_console_script.py"
    ],
    "brief": "Write the tests of the installed console script, before the code exists. They apply these pages:\n- REQ-T01-01 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md): acceptance criteria 1, 3 and 4, and its Tests section (run as a child process).\n- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md): Implementations, the console script `hscaffold` in `pyproject.toml`, and Tests, `tests/commands/` runs every command as a child process in a temporary folder.\n- D16 (docs/specs/06-decisions/vision/d16-name-harness-scaffold-and-hscaffold.md).\n- NFR-PLAT-01 (docs/specs/05-non-functional/platforms.md): the same behaviour on Windows, macOS and Linux.\n\nFile: `tests/commands/test_console_script.py`, holding one class `TestConsoleScript`. Cover these cases:\n1. The installed distribution `harness-scaffold`, read with `importlib.metadata.distribution`, declares exactly one entry point of group `console_scripts`, named `hscaffold`, with the value `hscaffold.commands.hscaffold_command:HscaffoldCommand.main`, and no entry point of group `gui_scripts` (TICKET acceptance 2).\n2. The script exists: `shutil.which(\"hscaffold\", path=sysconfig.get_path(\"scripts\"))` is not None. This works on Windows, where it is `hscaffold.exe`.\n3. Running it with `--version` as a child process (`subprocess.run([script, \"--version\"], cwd=tmp_path, capture_output=True, timeout=60)`) exits 0, with stdout decoded as UTF-8 equal to f\"hscaffold {importlib.metadata.version('harness-scaffold')}\" plus a line ending, and an empty stderr. Normalise `\\r\\n` to `\\n` for Windows.\n4. Running it with `--help` exits 0, and its stdout contains \"Usage:\", \"--version\" and \"--help\".\n\nRun the child with `os.environ` plus `NO_COLOR=1` and `COLUMNS=120`. Decode with `errors=\"replace\"`, since rich falls back to ASCII boxes on a non-UTF-8 Windows console. Keep the helpers as methods or fixtures of the class (no shared helper file). This file imports no `hscaffold` module, so it must collect cleanly. Its tests fail until the implementers declare the script and write the class. Follow AGENT.md's test rules.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/commands/package_version.py (import: `from hscaffold.commands.package_version import PackageVersion`)\n  class PackageVersion  (no base class)\n    DISTRIBUTION: ClassVar[str] = \"harness-scaffold\"\n    def __init__(self, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def read(self) -> str   # returns importlib.metadata.version(DISTRIBUTION), e.g. \"0.1.0.dev0\"; no try/except (commands/ holds no logic): importlib.metadata.PackageNotFoundError propagates when the distribution is not installed; no SE exception in this ticket\n\nModule src/hscaffold/terminal/version_flag.py (import: `from hscaffold.terminal.version_flag import VersionFlag`)\n  class VersionFlag  (no base class; imports neither typer nor click, nor anything of commands/)\n    def __init__(self, name: str, version: str, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def show(self, given: bool, stop: Callable[[], NoReturn]) -> None   # when given is True: writes f\"{name} {version}\\n\" to sys.stdout (sys.stdout.write, never print) and calls stop(); when False: only a DEBUG log, writes nothing and returns\n\nModule src/hscaffold/commands/hscaffold_command.py (import: `from hscaffold.commands.hscaffold_command import HscaffoldCommand`)\n  class HscaffoldCommand  (no base class)\n    NAME: ClassVar[str] = \"hscaffold\"\n    HELP: ClassVar[str] = \"Battle-tested AI-agent harness and full SDLC for spec-driven development.\"\n    VERSION_HELP: ClassVar[str] = \"Print the version and exit.\"\n    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__) (the one form AGENT.md allows, L-60); self.version = version or PackageVersion(self.logger)\n    def _root(self, ctx: typer.Context, version: Annotated[bool, typer.Option(\"--version\", help=VERSION_HELP, is_eager=True)] = False) -> None   # the Typer root callback (Internal Helpers Methods banner): VersionFlag(self.NAME, self.version.read(), self.logger).show(version, ctx.exit), and a DEBUG log; no if\n    def application(self) -> typer.Typer   # typer.Typer(name=NAME, help=HELP, add_completion=False, no_args_is_help=True, pretty_exceptions_show_locals=False) with app.callback(invoke_without_command=True, help=HELP)(self._root); registers every command class built so far (none in T0.05)\n    @classmethod\n    def main(cls) -> None   # the console script: cls().application()(prog_name=cls.NAME); standalone mode ends the process with SystemExit (code 0 for --version and --help)\n\nBehaviour the tests check:\n- `hscaffold --version` writes exactly f\"hscaffold {importlib.metadata.version('harness-scaffold')}\\n\" to stdout, nothing to stderr, and exits 0. A second run gives the same stdout, stderr and exit code, and creates or changes no file in its working folder.\n- `hscaffold --help` exits 0 and its stdout contains \"Usage:\", HscaffoldCommand.HELP, \"--version\" and \"--help\", plus the name of every command of `application().registered_commands` (none in T0.05), each with a non-empty help.\n- In-process: `typer.testing.CliRunner().invoke(HscaffoldCommand().application(), [\"--version\"], prog_name=\"hscaffold\")`. No test imports click: Typer 0.26 and later carry their own copy and no longer depend on it (plan change of 2026-12-04).\n- `VersionFlag(...).show(False, stop)` writes nothing and never calls stop; `show(True, stop)` writes the line once and calls stop once (a test passes a stop that records its call and raises SystemExit(0)).\n- Child process: the console script `shutil.which(\"hscaffold\", path=sysconfig.get_path(\"scripts\"))` (hscaffold.exe on Windows), run with cwd set to a tmp_path.\n\npyproject.toml:\n- `[project] dependencies` holds `typer` (lower bound >=0.12 or the current release), and not click.\n- `[project.scripts]` holds exactly one entry: `hscaffold = \"hscaffold.commands.hscaffold_command:HscaffoldCommand.main\"`.\n- No `[project.gui-scripts]`.\n- So the installed distribution `harness-scaffold` has exactly one entry point of group `console_scripts`, named `hscaffold`, with that value, and none of group `gui_scripts`.\n\nExceptions: the engine raises none of its own in T0.05 (the SE bases come with T0.08).",
    "done_when": "`uv run pytest --collect-only -q tests/commands/test_console_script.py` collects the tests with no error, and `uv run ruff check tests/commands/test_console_script.py` and `uv run ruff format --check tests/commands/test_console_script.py` pass.",
    "interface": "Module src/hscaffold/commands/package_version.py (import: `from hscaffold.commands.package_version import PackageVersion`)\n  class PackageVersion  (no base class)\n    DISTRIBUTION: ClassVar[str] = \"harness-scaffold\"\n    def __init__(self, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def read(self) -> str   # returns importlib.metadata.version(DISTRIBUTION), e.g. \"0.1.0.dev0\"; no try/except (commands/ holds no logic): importlib.metadata.PackageNotFoundError propagates when the distribution is not installed; no SE exception in this ticket\n\nModule src/hscaffold/terminal/version_flag.py (import: `from hscaffold.terminal.version_flag import VersionFlag`)\n  class VersionFlag  (no base class; imports neither typer nor click, nor anything of commands/)\n    def __init__(self, name: str, version: str, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def show(self, given: bool, stop: Callable[[], NoReturn]) -> None   # when given is True: writes f\"{name} {version}\\n\" to sys.stdout (sys.stdout.write, never print) and calls stop(); when False: only a DEBUG log, writes nothing and returns\n\nModule src/hscaffold/commands/hscaffold_command.py (import: `from hscaffold.commands.hscaffold_command import HscaffoldCommand`)\n  class HscaffoldCommand  (no base class)\n    NAME: ClassVar[str] = \"hscaffold\"\n    HELP: ClassVar[str] = \"Battle-tested AI-agent harness and full SDLC for spec-driven development.\"\n    VERSION_HELP: ClassVar[str] = \"Print the version and exit.\"\n    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__) (the one form AGENT.md allows, L-60); self.version = version or PackageVersion(self.logger)\n    def _root(self, ctx: typer.Context, version: Annotated[bool, typer.Option(\"--version\", help=VERSION_HELP, is_eager=True)] = False) -> None   # the Typer root callback (Internal Helpers Methods banner): VersionFlag(self.NAME, self.version.read(), self.logger).show(version, ctx.exit), and a DEBUG log; no if\n    def application(self) -> typer.Typer   # typer.Typer(name=NAME, help=HELP, add_completion=False, no_args_is_help=True, pretty_exceptions_show_locals=False) with app.callback(invoke_without_command=True, help=HELP)(self._root); registers every command class built so far (none in T0.05)\n    @classmethod\n    def main(cls) -> None   # the console script: cls().application()(prog_name=cls.NAME); standalone mode ends the process with SystemExit (code 0 for --version and --help)\n\nBehaviour the tests check:\n- `hscaffold --version` writes exactly f\"hscaffold {importlib.metadata.version('harness-scaffold')}\\n\" to stdout, nothing to stderr, and exits 0. A second run gives the same stdout, stderr and exit code, and creates or changes no file in its working folder.\n- `hscaffold --help` exits 0 and its stdout contains \"Usage:\", HscaffoldCommand.HELP, \"--version\" and \"--help\", plus the name of every command of `application().registered_commands` (none in T0.05), each with a non-empty help.\n- In-process: `typer.testing.CliRunner().invoke(HscaffoldCommand().application(), [\"--version\"], prog_name=\"hscaffold\")`. No test imports click: Typer 0.26 and later carry their own copy and no longer depend on it (plan change of 2026-12-04).\n- `VersionFlag(...).show(False, stop)` writes nothing and never calls stop; `show(True, stop)` writes the line once and calls stop once (a test passes a stop that records its call and raises SystemExit(0)).\n- Child process: the console script `shutil.which(\"hscaffold\", path=sysconfig.get_path(\"scripts\"))` (hscaffold.exe on Windows), run with cwd set to a tmp_path.\n\npyproject.toml:\n- `[project] dependencies` holds `typer` (lower bound >=0.12 or the current release), and not click.\n- `[project.scripts]` holds exactly one entry: `hscaffold = \"hscaffold.commands.hscaffold_command:HscaffoldCommand.main\"`.\n- No `[project.gui-scripts]`.\n- So the installed distribution `harness-scaffold` has exactly one entry point of group `console_scripts`, named `hscaffold`, with that value, and none of group `gui_scripts`.\n\nExceptions: the engine raises none of its own in T0.05 (the SE bases come with T0.08)."
  },
  {
    "id": "K04",
    "title": "Second-run tests of the first commands (REQ-T01-03)",
    "agent": "test-writer",
    "wave": 1,
    "depends_on": [],
    "files": [
      "tests/commands/test_second_run.py"
    ],
    "brief": "Write the second-run tests of the first commands, before the code exists. They apply these pages:\n- REQ-T01-03 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md): acceptance criteria 1 and 6, and its Tests section, which runs each command twice in a temporary folder and compares the folder, the output and the exit code.\n- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md): Tests.\n- TICKET acceptance 4.\n\nFile: `tests/commands/test_second_run.py`, holding one class `TestSecondRun`. Use `pytest.mark.parametrize` over the first commands' argument lists `[\"--version\"]` and `[\"--help\"]`. For each:\n1. Find the console script with `shutil.which(\"hscaffold\", path=sysconfig.get_path(\"scripts\"))`.\n2. Run it twice as a child process with `cwd=tmp_path`, `capture_output=True`, `timeout=60`, and an environment of `os.environ` plus `NO_COLOR=1` and `COLUMNS=120`.\n3. Assert that both runs have the same exit code (0), the same stdout and the same stderr, decoded as UTF-8 with `errors=\"replace\"`.\n4. Assert that `tmp_path` is unchanged: snapshot it before the first run and after the second, as a sorted list of (relative path, bytes, `st_mtime_ns`). The folder starts empty and must still be empty.\n\nThis file imports no `hscaffold` module, so it must collect cleanly. Its tests fail until the implementers declare the script and write the class. Keep the helpers inside the class (no shared helper file). Follow AGENT.md's test rules.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/commands/package_version.py (import: `from hscaffold.commands.package_version import PackageVersion`)\n  class PackageVersion  (no base class)\n    DISTRIBUTION: ClassVar[str] = \"harness-scaffold\"\n    def __init__(self, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def read(self) -> str   # returns importlib.metadata.version(DISTRIBUTION), e.g. \"0.1.0.dev0\"; no try/except (commands/ holds no logic): importlib.metadata.PackageNotFoundError propagates when the distribution is not installed; no SE exception in this ticket\n\nModule src/hscaffold/terminal/version_flag.py (import: `from hscaffold.terminal.version_flag import VersionFlag`)\n  class VersionFlag  (no base class; imports neither typer nor click, nor anything of commands/)\n    def __init__(self, name: str, version: str, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def show(self, given: bool, stop: Callable[[], NoReturn]) -> None   # when given is True: writes f\"{name} {version}\\n\" to sys.stdout (sys.stdout.write, never print) and calls stop(); when False: only a DEBUG log, writes nothing and returns\n\nModule src/hscaffold/commands/hscaffold_command.py (import: `from hscaffold.commands.hscaffold_command import HscaffoldCommand`)\n  class HscaffoldCommand  (no base class)\n    NAME: ClassVar[str] = \"hscaffold\"\n    HELP: ClassVar[str] = \"Battle-tested AI-agent harness and full SDLC for spec-driven development.\"\n    VERSION_HELP: ClassVar[str] = \"Print the version and exit.\"\n    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__) (the one form AGENT.md allows, L-60); self.version = version or PackageVersion(self.logger)\n    def _root(self, ctx: typer.Context, version: Annotated[bool, typer.Option(\"--version\", help=VERSION_HELP, is_eager=True)] = False) -> None   # the Typer root callback (Internal Helpers Methods banner): VersionFlag(self.NAME, self.version.read(), self.logger).show(version, ctx.exit), and a DEBUG log; no if\n    def application(self) -> typer.Typer   # typer.Typer(name=NAME, help=HELP, add_completion=False, no_args_is_help=True, pretty_exceptions_show_locals=False) with app.callback(invoke_without_command=True, help=HELP)(self._root); registers every command class built so far (none in T0.05)\n    @classmethod\n    def main(cls) -> None   # the console script: cls().application()(prog_name=cls.NAME); standalone mode ends the process with SystemExit (code 0 for --version and --help)\n\nBehaviour the tests check:\n- `hscaffold --version` writes exactly f\"hscaffold {importlib.metadata.version('harness-scaffold')}\\n\" to stdout, nothing to stderr, and exits 0. A second run gives the same stdout, stderr and exit code, and creates or changes no file in its working folder.\n- `hscaffold --help` exits 0 and its stdout contains \"Usage:\", HscaffoldCommand.HELP, \"--version\" and \"--help\", plus the name of every command of `application().registered_commands` (none in T0.05), each with a non-empty help.\n- In-process: `typer.testing.CliRunner().invoke(HscaffoldCommand().application(), [\"--version\"], prog_name=\"hscaffold\")`. No test imports click: Typer 0.26 and later carry their own copy and no longer depend on it (plan change of 2026-12-04).\n- `VersionFlag(...).show(False, stop)` writes nothing and never calls stop; `show(True, stop)` writes the line once and calls stop once (a test passes a stop that records its call and raises SystemExit(0)).\n- Child process: the console script `shutil.which(\"hscaffold\", path=sysconfig.get_path(\"scripts\"))` (hscaffold.exe on Windows), run with cwd set to a tmp_path.\n\npyproject.toml:\n- `[project] dependencies` holds `typer` (lower bound >=0.12 or the current release), and not click.\n- `[project.scripts]` holds exactly one entry: `hscaffold = \"hscaffold.commands.hscaffold_command:HscaffoldCommand.main\"`.\n- No `[project.gui-scripts]`.\n- So the installed distribution `harness-scaffold` has exactly one entry point of group `console_scripts`, named `hscaffold`, with that value, and none of group `gui_scripts`.\n\nExceptions: the engine raises none of its own in T0.05 (the SE bases come with T0.08).",
    "done_when": "`uv run pytest --collect-only -q tests/commands/test_second_run.py` collects the tests with no error, and `uv run ruff check tests/commands/test_second_run.py` and `uv run ruff format --check tests/commands/test_second_run.py` pass.",
    "interface": "Module src/hscaffold/commands/package_version.py (import: `from hscaffold.commands.package_version import PackageVersion`)\n  class PackageVersion  (no base class)\n    DISTRIBUTION: ClassVar[str] = \"harness-scaffold\"\n    def __init__(self, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def read(self) -> str   # returns importlib.metadata.version(DISTRIBUTION), e.g. \"0.1.0.dev0\"; no try/except (commands/ holds no logic): importlib.metadata.PackageNotFoundError propagates when the distribution is not installed; no SE exception in this ticket\n\nModule src/hscaffold/terminal/version_flag.py (import: `from hscaffold.terminal.version_flag import VersionFlag`)\n  class VersionFlag  (no base class; imports neither typer nor click, nor anything of commands/)\n    def __init__(self, name: str, version: str, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def show(self, given: bool, stop: Callable[[], NoReturn]) -> None   # when given is True: writes f\"{name} {version}\\n\" to sys.stdout (sys.stdout.write, never print) and calls stop(); when False: only a DEBUG log, writes nothing and returns\n\nModule src/hscaffold/commands/hscaffold_command.py (import: `from hscaffold.commands.hscaffold_command import HscaffoldCommand`)\n  class HscaffoldCommand  (no base class)\n    NAME: ClassVar[str] = \"hscaffold\"\n    HELP: ClassVar[str] = \"Battle-tested AI-agent harness and full SDLC for spec-driven development.\"\n    VERSION_HELP: ClassVar[str] = \"Print the version and exit.\"\n    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__) (the one form AGENT.md allows, L-60); self.version = version or PackageVersion(self.logger)\n    def _root(self, ctx: typer.Context, version: Annotated[bool, typer.Option(\"--version\", help=VERSION_HELP, is_eager=True)] = False) -> None   # the Typer root callback (Internal Helpers Methods banner): VersionFlag(self.NAME, self.version.read(), self.logger).show(version, ctx.exit), and a DEBUG log; no if\n    def application(self) -> typer.Typer   # typer.Typer(name=NAME, help=HELP, add_completion=False, no_args_is_help=True, pretty_exceptions_show_locals=False) with app.callback(invoke_without_command=True, help=HELP)(self._root); registers every command class built so far (none in T0.05)\n    @classmethod\n    def main(cls) -> None   # the console script: cls().application()(prog_name=cls.NAME); standalone mode ends the process with SystemExit (code 0 for --version and --help)\n\nBehaviour the tests check:\n- `hscaffold --version` writes exactly f\"hscaffold {importlib.metadata.version('harness-scaffold')}\\n\" to stdout, nothing to stderr, and exits 0. A second run gives the same stdout, stderr and exit code, and creates or changes no file in its working folder.\n- `hscaffold --help` exits 0 and its stdout contains \"Usage:\", HscaffoldCommand.HELP, \"--version\" and \"--help\", plus the name of every command of `application().registered_commands` (none in T0.05), each with a non-empty help.\n- In-process: `typer.testing.CliRunner().invoke(HscaffoldCommand().application(), [\"--version\"], prog_name=\"hscaffold\")`. No test imports click: Typer 0.26 and later carry their own copy and no longer depend on it (plan change of 2026-12-04).\n- `VersionFlag(...).show(False, stop)` writes nothing and never calls stop; `show(True, stop)` writes the line once and calls stop once (a test passes a stop that records its call and raises SystemExit(0)).\n- Child process: the console script `shutil.which(\"hscaffold\", path=sysconfig.get_path(\"scripts\"))` (hscaffold.exe on Windows), run with cwd set to a tmp_path.\n\npyproject.toml:\n- `[project] dependencies` holds `typer` (lower bound >=0.12 or the current release), and not click.\n- `[project.scripts]` holds exactly one entry: `hscaffold = \"hscaffold.commands.hscaffold_command:HscaffoldCommand.main\"`.\n- No `[project.gui-scripts]`.\n- So the installed distribution `harness-scaffold` has exactly one entry point of group `console_scripts`, named `hscaffold`, with that value, and none of group `gui_scripts`.\n\nExceptions: the engine raises none of its own in T0.05 (the SE bases come with T0.08)."
  },
  {
    "id": "K05",
    "title": "Declare the Typer dependency and the hscaffold console script in pyproject.toml, and relock",
    "agent": "implementer",
    "wave": 2,
    "depends_on": [
      "K03"
    ],
    "files": [
      "pyproject.toml",
      "uv.lock"
    ],
    "brief": "Make `harness-scaffold` an installable package with one command. This applies REQ-T01-01 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md), acceptance criterion 3: exactly one console script. It also applies I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), Implementations; D2 (docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md), Typer; D16 (docs/specs/06-decisions/vision/d16-name-harness-scaffold-and-hscaffold.md), the command `hscaffold`; and docs/specs/03-technical/repository-layout.md, `pyproject.toml` at the root.\n\nIn `pyproject.toml`:\n- Add `typer` to `[project] dependencies`, with `uv add \"typer>=0.12\"` or the current release as the lower bound. Typer brings click and rich. Add no other runtime dependency.\n- Add a `[project.scripts]` table with exactly one entry: `hscaffold = \"hscaffold.commands.hscaffold_command:HscaffoldCommand.main\"`.\n- Add no `[project.gui-scripts]` and no other console script. Change nothing else: keep `requires-python`, since Q1 is open and the ticket takes what the project already fixes.\n\nRegenerate `uv.lock` with `uv lock`, never by hand, so that `uv sync --locked` in CI (`.github/workflows/ci.yml`) passes on the three systems.\n\nThe module the script points to is written by another task, so `uv run hscaffold` fails until that task is integrated. The metadata test of `tests/commands/test_console_script.py` (the one entry point) must already pass.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/commands/package_version.py (import: `from hscaffold.commands.package_version import PackageVersion`)\n  class PackageVersion  (no base class)\n    DISTRIBUTION: ClassVar[str] = \"harness-scaffold\"\n    def __init__(self, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def read(self) -> str   # returns importlib.metadata.version(DISTRIBUTION), e.g. \"0.1.0.dev0\"; no try/except (commands/ holds no logic): importlib.metadata.PackageNotFoundError propagates when the distribution is not installed; no SE exception in this ticket\n\nModule src/hscaffold/terminal/version_flag.py (import: `from hscaffold.terminal.version_flag import VersionFlag`)\n  class VersionFlag  (no base class; imports neither typer nor click, nor anything of commands/)\n    def __init__(self, name: str, version: str, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def show(self, given: bool, stop: Callable[[], NoReturn]) -> None   # when given is True: writes f\"{name} {version}\\n\" to sys.stdout (sys.stdout.write, never print) and calls stop(); when False: only a DEBUG log, writes nothing and returns\n\nModule src/hscaffold/commands/hscaffold_command.py (import: `from hscaffold.commands.hscaffold_command import HscaffoldCommand`)\n  class HscaffoldCommand  (no base class)\n    NAME: ClassVar[str] = \"hscaffold\"\n    HELP: ClassVar[str] = \"Battle-tested AI-agent harness and full SDLC for spec-driven development.\"\n    VERSION_HELP: ClassVar[str] = \"Print the version and exit.\"\n    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__) (the one form AGENT.md allows, L-60); self.version = version or PackageVersion(self.logger)\n    def _root(self, ctx: typer.Context, version: Annotated[bool, typer.Option(\"--version\", help=VERSION_HELP, is_eager=True)] = False) -> None   # the Typer root callback (Internal Helpers Methods banner): VersionFlag(self.NAME, self.version.read(), self.logger).show(version, ctx.exit), and a DEBUG log; no if\n    def application(self) -> typer.Typer   # typer.Typer(name=NAME, help=HELP, add_completion=False, no_args_is_help=True, pretty_exceptions_show_locals=False) with app.callback(invoke_without_command=True, help=HELP)(self._root); registers every command class built so far (none in T0.05)\n    @classmethod\n    def main(cls) -> None   # the console script: cls().application()(prog_name=cls.NAME); standalone mode ends the process with SystemExit (code 0 for --version and --help)\n\nBehaviour the tests check:\n- `hscaffold --version` writes exactly f\"hscaffold {importlib.metadata.version('harness-scaffold')}\\n\" to stdout, nothing to stderr, and exits 0. A second run gives the same stdout, stderr and exit code, and creates or changes no file in its working folder.\n- `hscaffold --help` exits 0 and its stdout contains \"Usage:\", HscaffoldCommand.HELP, \"--version\" and \"--help\", plus the name of every command of `application().registered_commands` (none in T0.05), each with a non-empty help.\n- In-process: `typer.testing.CliRunner().invoke(HscaffoldCommand().application(), [\"--version\"], prog_name=\"hscaffold\")`. No test imports click: Typer 0.26 and later carry their own copy and no longer depend on it (plan change of 2026-12-04).\n- `VersionFlag(...).show(False, stop)` writes nothing and never calls stop; `show(True, stop)` writes the line once and calls stop once (a test passes a stop that records its call and raises SystemExit(0)).\n- Child process: the console script `shutil.which(\"hscaffold\", path=sysconfig.get_path(\"scripts\"))` (hscaffold.exe on Windows), run with cwd set to a tmp_path.\n\npyproject.toml:\n- `[project] dependencies` holds `typer` (lower bound >=0.12 or the current release), and not click.\n- `[project.scripts]` holds exactly one entry: `hscaffold = \"hscaffold.commands.hscaffold_command:HscaffoldCommand.main\"`.\n- No `[project.gui-scripts]`.\n- So the installed distribution `harness-scaffold` has exactly one entry point of group `console_scripts`, named `hscaffold`, with that value, and none of group `gui_scripts`.\n\nExceptions: the engine raises none of its own in T0.05 (the SE bases come with T0.08).",
    "done_when": "`uv lock --locked` exits 0. `uv sync --locked` exits 0. `uv run pytest tests/commands/test_console_script.py -k entry` (the metadata test) passes. `uv run python -c \"import typer\"` exits 0.",
    "interface": "Module src/hscaffold/commands/package_version.py (import: `from hscaffold.commands.package_version import PackageVersion`)\n  class PackageVersion  (no base class)\n    DISTRIBUTION: ClassVar[str] = \"harness-scaffold\"\n    def __init__(self, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def read(self) -> str   # returns importlib.metadata.version(DISTRIBUTION), e.g. \"0.1.0.dev0\"; no try/except (commands/ holds no logic): importlib.metadata.PackageNotFoundError propagates when the distribution is not installed; no SE exception in this ticket\n\nModule src/hscaffold/terminal/version_flag.py (import: `from hscaffold.terminal.version_flag import VersionFlag`)\n  class VersionFlag  (no base class; imports neither typer nor click, nor anything of commands/)\n    def __init__(self, name: str, version: str, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def show(self, given: bool, stop: Callable[[], NoReturn]) -> None   # when given is True: writes f\"{name} {version}\\n\" to sys.stdout (sys.stdout.write, never print) and calls stop(); when False: only a DEBUG log, writes nothing and returns\n\nModule src/hscaffold/commands/hscaffold_command.py (import: `from hscaffold.commands.hscaffold_command import HscaffoldCommand`)\n  class HscaffoldCommand  (no base class)\n    NAME: ClassVar[str] = \"hscaffold\"\n    HELP: ClassVar[str] = \"Battle-tested AI-agent harness and full SDLC for spec-driven development.\"\n    VERSION_HELP: ClassVar[str] = \"Print the version and exit.\"\n    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__) (the one form AGENT.md allows, L-60); self.version = version or PackageVersion(self.logger)\n    def _root(self, ctx: typer.Context, version: Annotated[bool, typer.Option(\"--version\", help=VERSION_HELP, is_eager=True)] = False) -> None   # the Typer root callback (Internal Helpers Methods banner): VersionFlag(self.NAME, self.version.read(), self.logger).show(version, ctx.exit), and a DEBUG log; no if\n    def application(self) -> typer.Typer   # typer.Typer(name=NAME, help=HELP, add_completion=False, no_args_is_help=True, pretty_exceptions_show_locals=False) with app.callback(invoke_without_command=True, help=HELP)(self._root); registers every command class built so far (none in T0.05)\n    @classmethod\n    def main(cls) -> None   # the console script: cls().application()(prog_name=cls.NAME); standalone mode ends the process with SystemExit (code 0 for --version and --help)\n\nBehaviour the tests check:\n- `hscaffold --version` writes exactly f\"hscaffold {importlib.metadata.version('harness-scaffold')}\\n\" to stdout, nothing to stderr, and exits 0. A second run gives the same stdout, stderr and exit code, and creates or changes no file in its working folder.\n- `hscaffold --help` exits 0 and its stdout contains \"Usage:\", HscaffoldCommand.HELP, \"--version\" and \"--help\", plus the name of every command of `application().registered_commands` (none in T0.05), each with a non-empty help.\n- In-process: `typer.testing.CliRunner().invoke(HscaffoldCommand().application(), [\"--version\"], prog_name=\"hscaffold\")`. No test imports click: Typer 0.26 and later carry their own copy and no longer depend on it (plan change of 2026-12-04).\n- `VersionFlag(...).show(False, stop)` writes nothing and never calls stop; `show(True, stop)` writes the line once and calls stop once (a test passes a stop that records its call and raises SystemExit(0)).\n- Child process: the console script `shutil.which(\"hscaffold\", path=sysconfig.get_path(\"scripts\"))` (hscaffold.exe on Windows), run with cwd set to a tmp_path.\n\npyproject.toml:\n- `[project] dependencies` holds `typer` (lower bound >=0.12 or the current release), and not click.\n- `[project.scripts]` holds exactly one entry: `hscaffold = \"hscaffold.commands.hscaffold_command:HscaffoldCommand.main\"`.\n- No `[project.gui-scripts]`.\n- So the installed distribution `harness-scaffold` has exactly one entry point of group `console_scripts`, named `hscaffold`, with that value, and none of group `gui_scripts`.\n\nExceptions: the engine raises none of its own in T0.05 (the SE bases come with T0.08)."
  },
  {
    "id": "K06",
    "title": "PackageVersion: read the installed version of harness-scaffold",
    "agent": "implementer",
    "wave": 2,
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/commands/package_version.py"
    ],
    "brief": "Write `src/hscaffold/commands/package_version.py` with the class `PackageVersion`, the module that the `hscaffold` command class calls for the version it prints. This applies REQ-T01-01 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md), I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md) and D16 (docs/specs/06-decisions/vision/d16-name-harness-scaffold-and-hscaffold.md). Its place in `src/hscaffold/commands/` follows docs/specs/03-technical/repository-layout.md: it is a file directly in a feature folder, about no entity.\n\n`read()` returns `importlib.metadata.version(self.DISTRIBUTION)` and logs it at DEBUG through `self.logger`.\n\nEvery file under `src/hscaffold/commands/` is read by the `command-logic` convention scanner. It must hold no `if`, conditional expression, loop, `try`, `with`, `match` or comprehension, so a `PackageNotFoundError` simply propagates (the SE exception bases come with T0.08). The constructor may use `logger if logger else getLogger(__name__)`? No: a conditional expression is logic there, so write `self.logger = logger or getLogger(__name__)`, a boolean operation the scanner allows.\n\nFollow AGENT.md and CLAUDE.md in full:\n- `from __future__ import annotations` first, then the import groups with their comments.\n- `typing.Optional`, a `ClassVar` constant in UPPER_CASE.\n- A Google docstring on the class (with `Attributes:`) and on every method (`Args:` and `Returns:`), in British English.\n- The logger as the last constructor argument, lazy log arguments, and no `print`.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/commands/package_version.py (import: `from hscaffold.commands.package_version import PackageVersion`)\n  class PackageVersion  (no base class)\n    DISTRIBUTION: ClassVar[str] = \"harness-scaffold\"\n    def __init__(self, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def read(self) -> str   # returns importlib.metadata.version(DISTRIBUTION), e.g. \"0.1.0.dev0\"; no try/except (commands/ holds no logic): importlib.metadata.PackageNotFoundError propagates when the distribution is not installed; no SE exception in this ticket\n\nModule src/hscaffold/terminal/version_flag.py (import: `from hscaffold.terminal.version_flag import VersionFlag`)\n  class VersionFlag  (no base class; imports neither typer nor click, nor anything of commands/)\n    def __init__(self, name: str, version: str, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def show(self, given: bool, stop: Callable[[], NoReturn]) -> None   # when given is True: writes f\"{name} {version}\\n\" to sys.stdout (sys.stdout.write, never print) and calls stop(); when False: only a DEBUG log, writes nothing and returns\n\nModule src/hscaffold/commands/hscaffold_command.py (import: `from hscaffold.commands.hscaffold_command import HscaffoldCommand`)\n  class HscaffoldCommand  (no base class)\n    NAME: ClassVar[str] = \"hscaffold\"\n    HELP: ClassVar[str] = \"Battle-tested AI-agent harness and full SDLC for spec-driven development.\"\n    VERSION_HELP: ClassVar[str] = \"Print the version and exit.\"\n    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__) (the one form AGENT.md allows, L-60); self.version = version or PackageVersion(self.logger)\n    def _root(self, ctx: typer.Context, version: Annotated[bool, typer.Option(\"--version\", help=VERSION_HELP, is_eager=True)] = False) -> None   # the Typer root callback (Internal Helpers Methods banner): VersionFlag(self.NAME, self.version.read(), self.logger).show(version, ctx.exit), and a DEBUG log; no if\n    def application(self) -> typer.Typer   # typer.Typer(name=NAME, help=HELP, add_completion=False, no_args_is_help=True, pretty_exceptions_show_locals=False) with app.callback(invoke_without_command=True, help=HELP)(self._root); registers every command class built so far (none in T0.05)\n    @classmethod\n    def main(cls) -> None   # the console script: cls().application()(prog_name=cls.NAME); standalone mode ends the process with SystemExit (code 0 for --version and --help)\n\nBehaviour the tests check:\n- `hscaffold --version` writes exactly f\"hscaffold {importlib.metadata.version('harness-scaffold')}\\n\" to stdout, nothing to stderr, and exits 0. A second run gives the same stdout, stderr and exit code, and creates or changes no file in its working folder.\n- `hscaffold --help` exits 0 and its stdout contains \"Usage:\", HscaffoldCommand.HELP, \"--version\" and \"--help\", plus the name of every command of `application().registered_commands` (none in T0.05), each with a non-empty help.\n- In-process: `typer.testing.CliRunner().invoke(HscaffoldCommand().application(), [\"--version\"], prog_name=\"hscaffold\")`. No test imports click: Typer 0.26 and later carry their own copy and no longer depend on it (plan change of 2026-12-04).\n- `VersionFlag(...).show(False, stop)` writes nothing and never calls stop; `show(True, stop)` writes the line once and calls stop once (a test passes a stop that records its call and raises SystemExit(0)).\n- Child process: the console script `shutil.which(\"hscaffold\", path=sysconfig.get_path(\"scripts\"))` (hscaffold.exe on Windows), run with cwd set to a tmp_path.\n\npyproject.toml:\n- `[project] dependencies` holds `typer` (lower bound >=0.12 or the current release), and not click.\n- `[project.scripts]` holds exactly one entry: `hscaffold = \"hscaffold.commands.hscaffold_command:HscaffoldCommand.main\"`.\n- No `[project.gui-scripts]`.\n- So the installed distribution `harness-scaffold` has exactly one entry point of group `console_scripts`, named `hscaffold`, with that value, and none of group `gui_scripts`.\n\nExceptions: the engine raises none of its own in T0.05 (the SE bases come with T0.08).",
    "done_when": "`uv run pytest tests/commands/test_package_version.py -n 2` passes. `uv run pytest tests/conventions -n 2` passes. `uv run ruff check src/hscaffold/commands` and `uv run ruff format --check src/hscaffold/commands/package_version.py` pass. `uv run mypy src/hscaffold` passes.",
    "interface": "Module src/hscaffold/commands/package_version.py (import: `from hscaffold.commands.package_version import PackageVersion`)\n  class PackageVersion  (no base class)\n    DISTRIBUTION: ClassVar[str] = \"harness-scaffold\"\n    def __init__(self, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def read(self) -> str   # returns importlib.metadata.version(DISTRIBUTION), e.g. \"0.1.0.dev0\"; no try/except (commands/ holds no logic): importlib.metadata.PackageNotFoundError propagates when the distribution is not installed; no SE exception in this ticket\n\nModule src/hscaffold/terminal/version_flag.py (import: `from hscaffold.terminal.version_flag import VersionFlag`)\n  class VersionFlag  (no base class; imports neither typer nor click, nor anything of commands/)\n    def __init__(self, name: str, version: str, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def show(self, given: bool, stop: Callable[[], NoReturn]) -> None   # when given is True: writes f\"{name} {version}\\n\" to sys.stdout (sys.stdout.write, never print) and calls stop(); when False: only a DEBUG log, writes nothing and returns\n\nModule src/hscaffold/commands/hscaffold_command.py (import: `from hscaffold.commands.hscaffold_command import HscaffoldCommand`)\n  class HscaffoldCommand  (no base class)\n    NAME: ClassVar[str] = \"hscaffold\"\n    HELP: ClassVar[str] = \"Battle-tested AI-agent harness and full SDLC for spec-driven development.\"\n    VERSION_HELP: ClassVar[str] = \"Print the version and exit.\"\n    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__) (the one form AGENT.md allows, L-60); self.version = version or PackageVersion(self.logger)\n    def _root(self, ctx: typer.Context, version: Annotated[bool, typer.Option(\"--version\", help=VERSION_HELP, is_eager=True)] = False) -> None   # the Typer root callback (Internal Helpers Methods banner): VersionFlag(self.NAME, self.version.read(), self.logger).show(version, ctx.exit), and a DEBUG log; no if\n    def application(self) -> typer.Typer   # typer.Typer(name=NAME, help=HELP, add_completion=False, no_args_is_help=True, pretty_exceptions_show_locals=False) with app.callback(invoke_without_command=True, help=HELP)(self._root); registers every command class built so far (none in T0.05)\n    @classmethod\n    def main(cls) -> None   # the console script: cls().application()(prog_name=cls.NAME); standalone mode ends the process with SystemExit (code 0 for --version and --help)\n\nBehaviour the tests check:\n- `hscaffold --version` writes exactly f\"hscaffold {importlib.metadata.version('harness-scaffold')}\\n\" to stdout, nothing to stderr, and exits 0. A second run gives the same stdout, stderr and exit code, and creates or changes no file in its working folder.\n- `hscaffold --help` exits 0 and its stdout contains \"Usage:\", HscaffoldCommand.HELP, \"--version\" and \"--help\", plus the name of every command of `application().registered_commands` (none in T0.05), each with a non-empty help.\n- In-process: `typer.testing.CliRunner().invoke(HscaffoldCommand().application(), [\"--version\"], prog_name=\"hscaffold\")`. No test imports click: Typer 0.26 and later carry their own copy and no longer depend on it (plan change of 2026-12-04).\n- `VersionFlag(...).show(False, stop)` writes nothing and never calls stop; `show(True, stop)` writes the line once and calls stop once (a test passes a stop that records its call and raises SystemExit(0)).\n- Child process: the console script `shutil.which(\"hscaffold\", path=sysconfig.get_path(\"scripts\"))` (hscaffold.exe on Windows), run with cwd set to a tmp_path.\n\npyproject.toml:\n- `[project] dependencies` holds `typer` (lower bound >=0.12 or the current release), and not click.\n- `[project.scripts]` holds exactly one entry: `hscaffold = \"hscaffold.commands.hscaffold_command:HscaffoldCommand.main\"`.\n- No `[project.gui-scripts]`.\n- So the installed distribution `harness-scaffold` has exactly one entry point of group `console_scripts`, named `hscaffold`, with that value, and none of group `gui_scripts`.\n\nExceptions: the engine raises none of its own in T0.05 (the SE bases come with T0.08)."
  },
  {
    "id": "K07",
    "title": "HscaffoldCommand and VersionFlag: the Typer application, --version and the console-script entry",
    "agent": "implementer",
    "wave": 3,
    "depends_on": [
      "K03",
      "K04",
      "K05",
      "K06",
      "K09"
    ],
    "files": [
      "src/hscaffold/commands/hscaffold_command.py",
      "src/hscaffold/terminal/version_flag.py"
    ],
    "brief": "Write `src/hscaffold/commands/hscaffold_command.py` with the class `HscaffoldCommand` (the root command class of `hscaffold`, its Typer application and the classmethod `main` that the console script of `pyproject.toml` points to), and `src/hscaffold/terminal/version_flag.py` with the class `VersionFlag`, which prints the version. This applies these pages:\n- REQ-T01-01 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md): acceptance criteria 1, 3, 4 and 6.\n- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md): `--version` and `--help` with exit 0, the result on stdout and nothing else there.\n- REQ-T01-03 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md): a second run gives the same output and writes nothing.\n- D2 (docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md) and D16 (docs/specs/06-decisions/vision/d16-name-harness-scaffold-and-hscaffold.md).\n- docs/specs/03-technical/repository-layout.md: one Typer command class per command in `commands/`, with no logic; `terminal/` is the engine's output kit.\n\nPlan change of 2026-12-04, approved by the person (TKT-11): the lock resolves Typer 0.29.3, and Typer 0.26 and later no longer depend on click. Use no click at all, and do not add it to `pyproject.toml`.\n\nThe rules that shape the code:\n- Typer is imported only in `src/hscaffold/commands/` (`command-line-library` scanner). `VersionFlag` imports neither typer nor click, nor anything of `commands/`.\n- The command class holds no logic (`command-logic` scanner): no `if`, conditional expression, loop, `try`, `with`, `match` or comprehension, but the logger default `self.logger = logger if logger else getLogger(__name__)` in `__init__`, the one form AGENT.md allows (L-60).\n- So `--version` is a plain boolean option of the root callback, `_root(self, ctx: typer.Context, version: Annotated[bool, typer.Option(\"--version\", help=VERSION_HELP, is_eager=True)] = False)`, registered with `app.callback(invoke_without_command=True, help=self.HELP)(self._root)`. `_root` calls `VersionFlag(self.NAME, self.version.read(), self.logger).show(version, ctx.exit)`. `VersionFlag.show` holds the one `if`: when the flag is given it writes the line with `sys.stdout.write` (never `print`) and calls `stop()`.\n- Nothing reads `sys.argv`, and nothing sits at module level: the Typer application is built in `application()`.\n- Build the Typer with `add_completion=False`, `no_args_is_help=True` and `pretty_exceptions_show_locals=False`. `main` runs `cls().application()(prog_name=cls.NAME)` and returns `None`.\n- Log what is done (DEBUG and INFO, lazy arguments) through the logger, which goes to stderr. Typer prints the help; only `VersionFlag` writes the version.\n\nFollow AGENT.md and CLAUDE.md in full: the import groups with their comments, `Optional` and `Callable` from typing, the constants as `ClassVar`, the banners (`_root` under \"Internal Helpers Methods\", `application` and `main` under \"Publicly Exposed Methods\"; `show` under \"Publicly Exposed Methods\"), Google docstrings in British English with `Attributes:`, `Args:` and `Returns:`, the logger as the last constructor argument, and no `print`.\n\nAll the tests of `tests/commands/` and `tests/terminal/` must pass, on Windows, macOS and Linux alike.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/commands/package_version.py (import: `from hscaffold.commands.package_version import PackageVersion`)\n  class PackageVersion  (no base class)\n    DISTRIBUTION: ClassVar[str] = \"harness-scaffold\"\n    def __init__(self, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def read(self) -> str   # returns importlib.metadata.version(DISTRIBUTION), e.g. \"0.1.0.dev0\"; no try/except (commands/ holds no logic): importlib.metadata.PackageNotFoundError propagates when the distribution is not installed; no SE exception in this ticket\n\nModule src/hscaffold/terminal/version_flag.py (import: `from hscaffold.terminal.version_flag import VersionFlag`)\n  class VersionFlag  (no base class; imports neither typer nor click, nor anything of commands/)\n    def __init__(self, name: str, version: str, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def show(self, given: bool, stop: Callable[[], NoReturn]) -> None   # when given is True: writes f\"{name} {version}\\n\" to sys.stdout (sys.stdout.write, never print) and calls stop(); when False: only a DEBUG log, writes nothing and returns\n\nModule src/hscaffold/commands/hscaffold_command.py (import: `from hscaffold.commands.hscaffold_command import HscaffoldCommand`)\n  class HscaffoldCommand  (no base class)\n    NAME: ClassVar[str] = \"hscaffold\"\n    HELP: ClassVar[str] = \"Battle-tested AI-agent harness and full SDLC for spec-driven development.\"\n    VERSION_HELP: ClassVar[str] = \"Print the version and exit.\"\n    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__) (the one form AGENT.md allows, L-60); self.version = version or PackageVersion(self.logger)\n    def _root(self, ctx: typer.Context, version: Annotated[bool, typer.Option(\"--version\", help=VERSION_HELP, is_eager=True)] = False) -> None   # the Typer root callback (Internal Helpers Methods banner): VersionFlag(self.NAME, self.version.read(), self.logger).show(version, ctx.exit), and a DEBUG log; no if\n    def application(self) -> typer.Typer   # typer.Typer(name=NAME, help=HELP, add_completion=False, no_args_is_help=True, pretty_exceptions_show_locals=False) with app.callback(invoke_without_command=True, help=HELP)(self._root); registers every command class built so far (none in T0.05)\n    @classmethod\n    def main(cls) -> None   # the console script: cls().application()(prog_name=cls.NAME); standalone mode ends the process with SystemExit (code 0 for --version and --help)\n\nBehaviour the tests check:\n- `hscaffold --version` writes exactly f\"hscaffold {importlib.metadata.version('harness-scaffold')}\\n\" to stdout, nothing to stderr, and exits 0. A second run gives the same stdout, stderr and exit code, and creates or changes no file in its working folder.\n- `hscaffold --help` exits 0 and its stdout contains \"Usage:\", HscaffoldCommand.HELP, \"--version\" and \"--help\", plus the name of every command of `application().registered_commands` (none in T0.05), each with a non-empty help.\n- In-process: `typer.testing.CliRunner().invoke(HscaffoldCommand().application(), [\"--version\"], prog_name=\"hscaffold\")`. No test imports click: Typer 0.26 and later carry their own copy and no longer depend on it (plan change of 2026-12-04).\n- `VersionFlag(...).show(False, stop)` writes nothing and never calls stop; `show(True, stop)` writes the line once and calls stop once (a test passes a stop that records its call and raises SystemExit(0)).\n- Child process: the console script `shutil.which(\"hscaffold\", path=sysconfig.get_path(\"scripts\"))` (hscaffold.exe on Windows), run with cwd set to a tmp_path.\n\npyproject.toml:\n- `[project] dependencies` holds `typer` (lower bound >=0.12 or the current release), and not click.\n- `[project.scripts]` holds exactly one entry: `hscaffold = \"hscaffold.commands.hscaffold_command:HscaffoldCommand.main\"`.\n- No `[project.gui-scripts]`.\n- So the installed distribution `harness-scaffold` has exactly one entry point of group `console_scripts`, named `hscaffold`, with that value, and none of group `gui_scripts`.\n\nExceptions: the engine raises none of its own in T0.05 (the SE bases come with T0.08).",
    "done_when": "`uv run pytest tests/commands tests/terminal -n 2` passes. `uv run pytest tests/conventions -n 2` passes. `uv run pytest tests/layout -n 2` passes. `uv run ruff check src/hscaffold tests/commands tests/terminal` passes. `uv run ruff format --check src/hscaffold/commands/hscaffold_command.py src/hscaffold/terminal/version_flag.py` passes. `uv run mypy src/hscaffold` passes. `uv run hscaffold --version` prints `hscaffold 0.1.0.dev0` and exits 0.",
    "interface": "Module src/hscaffold/commands/package_version.py (import: `from hscaffold.commands.package_version import PackageVersion`)\n  class PackageVersion  (no base class)\n    DISTRIBUTION: ClassVar[str] = \"harness-scaffold\"\n    def __init__(self, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def read(self) -> str   # returns importlib.metadata.version(DISTRIBUTION), e.g. \"0.1.0.dev0\"; no try/except (commands/ holds no logic): importlib.metadata.PackageNotFoundError propagates when the distribution is not installed; no SE exception in this ticket\n\nModule src/hscaffold/terminal/version_flag.py (import: `from hscaffold.terminal.version_flag import VersionFlag`)\n  class VersionFlag  (no base class; imports neither typer nor click, nor anything of commands/)\n    def __init__(self, name: str, version: str, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def show(self, given: bool, stop: Callable[[], NoReturn]) -> None   # when given is True: writes f\"{name} {version}\\n\" to sys.stdout (sys.stdout.write, never print) and calls stop(); when False: only a DEBUG log, writes nothing and returns\n\nModule src/hscaffold/commands/hscaffold_command.py (import: `from hscaffold.commands.hscaffold_command import HscaffoldCommand`)\n  class HscaffoldCommand  (no base class)\n    NAME: ClassVar[str] = \"hscaffold\"\n    HELP: ClassVar[str] = \"Battle-tested AI-agent harness and full SDLC for spec-driven development.\"\n    VERSION_HELP: ClassVar[str] = \"Print the version and exit.\"\n    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__) (the one form AGENT.md allows, L-60); self.version = version or PackageVersion(self.logger)\n    def _root(self, ctx: typer.Context, version: Annotated[bool, typer.Option(\"--version\", help=VERSION_HELP, is_eager=True)] = False) -> None   # the Typer root callback (Internal Helpers Methods banner): VersionFlag(self.NAME, self.version.read(), self.logger).show(version, ctx.exit), and a DEBUG log; no if\n    def application(self) -> typer.Typer   # typer.Typer(name=NAME, help=HELP, add_completion=False, no_args_is_help=True, pretty_exceptions_show_locals=False) with app.callback(invoke_without_command=True, help=HELP)(self._root); registers every command class built so far (none in T0.05)\n    @classmethod\n    def main(cls) -> None   # the console script: cls().application()(prog_name=cls.NAME); standalone mode ends the process with SystemExit (code 0 for --version and --help)\n\nBehaviour the tests check:\n- `hscaffold --version` writes exactly f\"hscaffold {importlib.metadata.version('harness-scaffold')}\\n\" to stdout, nothing to stderr, and exits 0. A second run gives the same stdout, stderr and exit code, and creates or changes no file in its working folder.\n- `hscaffold --help` exits 0 and its stdout contains \"Usage:\", HscaffoldCommand.HELP, \"--version\" and \"--help\", plus the name of every command of `application().registered_commands` (none in T0.05), each with a non-empty help.\n- In-process: `typer.testing.CliRunner().invoke(HscaffoldCommand().application(), [\"--version\"], prog_name=\"hscaffold\")`. No test imports click: Typer 0.26 and later carry their own copy and no longer depend on it (plan change of 2026-12-04).\n- `VersionFlag(...).show(False, stop)` writes nothing and never calls stop; `show(True, stop)` writes the line once and calls stop once (a test passes a stop that records its call and raises SystemExit(0)).\n- Child process: the console script `shutil.which(\"hscaffold\", path=sysconfig.get_path(\"scripts\"))` (hscaffold.exe on Windows), run with cwd set to a tmp_path.\n\npyproject.toml:\n- `[project] dependencies` holds `typer` (lower bound >=0.12 or the current release), and not click.\n- `[project.scripts]` holds exactly one entry: `hscaffold = \"hscaffold.commands.hscaffold_command:HscaffoldCommand.main\"`.\n- No `[project.gui-scripts]`.\n- So the installed distribution `harness-scaffold` has exactly one entry point of group `console_scripts`, named `hscaffold`, with that value, and none of group `gui_scripts`.\n\nExceptions: the engine raises none of its own in T0.05 (the SE bases come with T0.08)."
  },
  {
    "id": "K08",
    "title": "READMEs of src/hscaffold/commands and src/hscaffold, and the commands graph",
    "agent": "doc-writer",
    "wave": 4,
    "depends_on": [
      "K05",
      "K06",
      "K07"
    ],
    "files": [
      "src/hscaffold/commands/README.md",
      "src/hscaffold/commands/.graphify/",
      "src/hscaffold/README.md",
      "src/hscaffold/terminal/README.md"
    ],
    "brief": "T0.05 adds the first code to `src/hscaffold/commands/`. Under TKT-29 (docs/harness/rules/tkt-29.md), rewrite its `README.md` in the shape of the `readme` skill (`.claude/skills/readme/SKILL.md` and its template `.claude/skills/readme/templates/README.md`):\n- The header, the status callout and the table of contents.\n- The sections Overview, Business logic, How it works, Code graph and Structure, in this order.\n\nDescribe how the folder works, with each step linked to its file:\n1. The console script `hscaffold` declared in `pyproject.toml`.\n2. `HscaffoldCommand.main` in `hscaffold_command.py`.\n3. The Typer application from `application()`, whose root callback hands `--version` to `VersionFlag.show` in `src/hscaffold/terminal/version_flag.py`.\n4. `PackageVersion.read` in `package_version.py`, which reads the installed metadata.\n\nGive at least one Mermaid diagram of that flow. State the rules with their IDs and links:\n- REQ-T01-01 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md): one package, one console script, and one command class per command, holding no logic.\n- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md): stdout and exit codes are the contract.\n- REQ-T01-03 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md): every command has a second-run test, in `tests/commands/`.\n- D2 (docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md) and D16 (docs/specs/06-decisions/vision/d16-name-harness-scaffold-and-hscaffold.md).\n\nSay how to run it: `uv run hscaffold --version` and `uv run hscaffold --help`. Draw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/commands`, which writes `src/hscaffold/commands/.graphify/`, and show it under Code graph.\n\nInvent nothing (TKT-8). Say what is still to come, and from which ticket:\n- The sub-commands `init`, `adopt` and the rest of I-T01-01 come in later phases.\n- The logging set-up and the SE error messages come with T0.08.\n- The frozen binary comes with T0.10.\n- The unknown-command behaviour and `python -m hscaffold` are Proposed and not built.\n\nAlso rewrite the text of `src/hscaffold/README.md` (the package container folder) to the same shape. It currently says \"Filled from T0.05\": describe the package as it now stands, with its `hscaffold` command and the folders still empty and the tickets that fill them, per docs/specs/03-technical/repository-layout.md. Do not draw or edit `src/hscaffold/.graphify/`: a container's graph is redrawn by `ticket_tree.py integrate` (TKT-29), so it belongs to no task. Do not change any other README. Write plain British English with no em dash.\n\nPlan change of 2026-12-04: also update `src/hscaffold/terminal/README.md` to say that the folder now holds `version_flag.py` (`VersionFlag`, which writes the version for `hscaffold --version`), and that the rest of the terminal kit (theme, prompts, progress, plain and non-interactive output) comes with T0.09. Keep its shape; invent nothing.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/commands` prints nothing.",
    "interface": ""
  },
  {
    "id": "K09",
    "title": "Tests of HscaffoldCommand without click, and of VersionFlag (replaces K02, plan change)",
    "agent": "test-writer",
    "wave": 1,
    "depends_on": [],
    "files": [
      "tests/commands/test_hscaffold_command.py",
      "tests/terminal/test_version_flag.py"
    ],
    "brief": "Plan change of 2026-12-04, approved by the person (TKT-11): the lock resolves Typer 0.29.3, and Typer 0.26 and later no longer depend on click (they carry their own copy). So no test may import click, `command()` is gone, and `--version` is a plain Typer option of the root callback that hands its value to `VersionFlag` (src/hscaffold/terminal/version_flag.py), which holds the one `if`: a command class holds no logic (`command-logic` scanner), and only commands/ may import typer (`command-line-library` scanner), so `HscaffoldCommand` passes Typer's `ctx.exit` to `VersionFlag.show` as its `stop`.\n\n1. Rewrite `tests/commands/test_hscaffold_command.py` (written by K02, which this task replaces: K02's tests are integrated but import click) to the new interface, keeping every case K02 covered:\n- Use `typer.testing.CliRunner` and invoke `HscaffoldCommand().application()`, never click.\n- Drop `test_the_command_is_a_click_group` and anything about `command()`.\n- The contract test reads `application().registered_commands`: each name appears in `--help` and has a non-empty help. It passes vacuously in T0.05.\n- Keep: `application()` returns a `typer.Typer`; `--version` exits 0 with exactly f\"hscaffold {importlib.metadata.version('harness-scaffold')}\\n\" on stdout; the injected `PackageVersion` is the one read; `--help` holds \"Usage:\", `HscaffoldCommand.HELP`, \"--version\" and \"--help\"; two `--version` runs give the same output and exit code (REQ-T01-03).\n2. Write `tests/terminal/test_version_flag.py`, one class `TestVersionFlag`:\n- `show(False, stop)` writes nothing to stdout (capsys) and never calls stop.\n- `show(True, stop)` writes f\"{name} {version}\\n\" once and calls stop once; the test's stop records the call and raises `SystemExit(0)`, so assert with `pytest.raises(SystemExit)`.\n- A logger passed to the constructor is stored on `self.logger`.\n\nPages: REQ-T01-01 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md), I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), REQ-T01-03, D2, D16. Invoke with `prog_name=\"hscaffold\"` and `env={\"NO_COLOR\": \"1\", \"COLUMNS\": \"120\"}`. Follow AGENT.md's test rules: one class per file, sentence names, no mocks, no `__init__.py`. The imports of `hscaffold.terminal.version_flag` and of the new `HscaffoldCommand` interface fail until K07 writes them: that is the expected failure (TKT-4).\n\nInterface (the tests and the code meet on it): Module src/hscaffold/commands/package_version.py (import: `from hscaffold.commands.package_version import PackageVersion`)\n  class PackageVersion  (no base class)\n    DISTRIBUTION: ClassVar[str] = \"harness-scaffold\"\n    def __init__(self, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def read(self) -> str   # returns importlib.metadata.version(DISTRIBUTION), e.g. \"0.1.0.dev0\"; no try/except (commands/ holds no logic): importlib.metadata.PackageNotFoundError propagates when the distribution is not installed; no SE exception in this ticket\n\nModule src/hscaffold/terminal/version_flag.py (import: `from hscaffold.terminal.version_flag import VersionFlag`)\n  class VersionFlag  (no base class; imports neither typer nor click, nor anything of commands/)\n    def __init__(self, name: str, version: str, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def show(self, given: bool, stop: Callable[[], NoReturn]) -> None   # when given is True: writes f\"{name} {version}\\n\" to sys.stdout (sys.stdout.write, never print) and calls stop(); when False: only a DEBUG log, writes nothing and returns\n\nModule src/hscaffold/commands/hscaffold_command.py (import: `from hscaffold.commands.hscaffold_command import HscaffoldCommand`)\n  class HscaffoldCommand  (no base class)\n    NAME: ClassVar[str] = \"hscaffold\"\n    HELP: ClassVar[str] = \"Battle-tested AI-agent harness and full SDLC for spec-driven development.\"\n    VERSION_HELP: ClassVar[str] = \"Print the version and exit.\"\n    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__) (the one form AGENT.md allows, L-60); self.version = version or PackageVersion(self.logger)\n    def _root(self, ctx: typer.Context, version: Annotated[bool, typer.Option(\"--version\", help=VERSION_HELP, is_eager=True)] = False) -> None   # the Typer root callback (Internal Helpers Methods banner): VersionFlag(self.NAME, self.version.read(), self.logger).show(version, ctx.exit), and a DEBUG log; no if\n    def application(self) -> typer.Typer   # typer.Typer(name=NAME, help=HELP, add_completion=False, no_args_is_help=True, pretty_exceptions_show_locals=False) with app.callback(invoke_without_command=True, help=HELP)(self._root); registers every command class built so far (none in T0.05)\n    @classmethod\n    def main(cls) -> None   # the console script: cls().application()(prog_name=cls.NAME); standalone mode ends the process with SystemExit (code 0 for --version and --help)\n\nBehaviour the tests check:\n- `hscaffold --version` writes exactly f\"hscaffold {importlib.metadata.version('harness-scaffold')}\\n\" to stdout, nothing to stderr, and exits 0. A second run gives the same stdout, stderr and exit code, and creates or changes no file in its working folder.\n- `hscaffold --help` exits 0 and its stdout contains \"Usage:\", HscaffoldCommand.HELP, \"--version\" and \"--help\", plus the name of every command of `application().registered_commands` (none in T0.05), each with a non-empty help.\n- In-process: `typer.testing.CliRunner().invoke(HscaffoldCommand().application(), [\"--version\"], prog_name=\"hscaffold\")`. No test imports click: Typer 0.26 and later carry their own copy and no longer depend on it (plan change of 2026-12-04).\n- `VersionFlag(...).show(False, stop)` writes nothing and never calls stop; `show(True, stop)` writes the line once and calls stop once (a test passes a stop that records its call and raises SystemExit(0)).\n- Child process: the console script `shutil.which(\"hscaffold\", path=sysconfig.get_path(\"scripts\"))` (hscaffold.exe on Windows), run with cwd set to a tmp_path.\n\npyproject.toml:\n- `[project] dependencies` holds `typer` (lower bound >=0.12 or the current release), and not click.\n- `[project.scripts]` holds exactly one entry: `hscaffold = \"hscaffold.commands.hscaffold_command:HscaffoldCommand.main\"`.\n- No `[project.gui-scripts]`.\n- So the installed distribution `harness-scaffold` has exactly one entry point of group `console_scripts`, named `hscaffold`, with that value, and none of group `gui_scripts`.\n\nExceptions: the engine raises none of its own in T0.05 (the SE bases come with T0.08).",
    "done_when": "`uv run ruff check tests/commands/test_hscaffold_command.py tests/terminal/test_version_flag.py` and `uv run ruff format --check` on both pass, `grep -rn \"click\" tests/commands tests/terminal` finds no import of click, and `uv run pytest --collect-only -q tests/terminal/test_version_flag.py` reports only the expected ImportError of `hscaffold.terminal.version_flag`.",
    "interface": "Module src/hscaffold/commands/package_version.py (import: `from hscaffold.commands.package_version import PackageVersion`)\n  class PackageVersion  (no base class)\n    DISTRIBUTION: ClassVar[str] = \"harness-scaffold\"\n    def __init__(self, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def read(self) -> str   # returns importlib.metadata.version(DISTRIBUTION), e.g. \"0.1.0.dev0\"; no try/except (commands/ holds no logic): importlib.metadata.PackageNotFoundError propagates when the distribution is not installed; no SE exception in this ticket\n\nModule src/hscaffold/terminal/version_flag.py (import: `from hscaffold.terminal.version_flag import VersionFlag`)\n  class VersionFlag  (no base class; imports neither typer nor click, nor anything of commands/)\n    def __init__(self, name: str, version: str, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__)\n    def show(self, given: bool, stop: Callable[[], NoReturn]) -> None   # when given is True: writes f\"{name} {version}\\n\" to sys.stdout (sys.stdout.write, never print) and calls stop(); when False: only a DEBUG log, writes nothing and returns\n\nModule src/hscaffold/commands/hscaffold_command.py (import: `from hscaffold.commands.hscaffold_command import HscaffoldCommand`)\n  class HscaffoldCommand  (no base class)\n    NAME: ClassVar[str] = \"hscaffold\"\n    HELP: ClassVar[str] = \"Battle-tested AI-agent harness and full SDLC for spec-driven development.\"\n    VERSION_HELP: ClassVar[str] = \"Print the version and exit.\"\n    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[logging.Logger] = None) -> None   # self.logger = logger if logger else getLogger(__name__) (the one form AGENT.md allows, L-60); self.version = version or PackageVersion(self.logger)\n    def _root(self, ctx: typer.Context, version: Annotated[bool, typer.Option(\"--version\", help=VERSION_HELP, is_eager=True)] = False) -> None   # the Typer root callback (Internal Helpers Methods banner): VersionFlag(self.NAME, self.version.read(), self.logger).show(version, ctx.exit), and a DEBUG log; no if\n    def application(self) -> typer.Typer   # typer.Typer(name=NAME, help=HELP, add_completion=False, no_args_is_help=True, pretty_exceptions_show_locals=False) with app.callback(invoke_without_command=True, help=HELP)(self._root); registers every command class built so far (none in T0.05)\n    @classmethod\n    def main(cls) -> None   # the console script: cls().application()(prog_name=cls.NAME); standalone mode ends the process with SystemExit (code 0 for --version and --help)\n\nBehaviour the tests check:\n- `hscaffold --version` writes exactly f\"hscaffold {importlib.metadata.version('harness-scaffold')}\\n\" to stdout, nothing to stderr, and exits 0. A second run gives the same stdout, stderr and exit code, and creates or changes no file in its working folder.\n- `hscaffold --help` exits 0 and its stdout contains \"Usage:\", HscaffoldCommand.HELP, \"--version\" and \"--help\", plus the name of every command of `application().registered_commands` (none in T0.05), each with a non-empty help.\n- In-process: `typer.testing.CliRunner().invoke(HscaffoldCommand().application(), [\"--version\"], prog_name=\"hscaffold\")`. No test imports click: Typer 0.26 and later carry their own copy and no longer depend on it (plan change of 2026-12-04).\n- `VersionFlag(...).show(False, stop)` writes nothing and never calls stop; `show(True, stop)` writes the line once and calls stop once (a test passes a stop that records its call and raises SystemExit(0)).\n- Child process: the console script `shutil.which(\"hscaffold\", path=sysconfig.get_path(\"scripts\"))` (hscaffold.exe on Windows), run with cwd set to a tmp_path.\n\npyproject.toml:\n- `[project] dependencies` holds `typer` (lower bound >=0.12 or the current release), and not click.\n- `[project.scripts]` holds exactly one entry: `hscaffold = \"hscaffold.commands.hscaffold_command:HscaffoldCommand.main\"`.\n- No `[project.gui-scripts]`.\n- So the installed distribution `harness-scaffold` has exactly one entry point of group `console_scripts`, named `hscaffold`, with that value, and none of group `gui_scripts`.\n\nExceptions: the engine raises none of its own in T0.05 (the SE bases come with T0.08)."
  }
]
```

</details>
