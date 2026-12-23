# 🎫 T0.10: Plan

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T10-01](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md)
- [📜 D17](../../specs/06-decisions/distribution/d17-install-channels.md)
- [📌 REQ-T01-05: Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- [⚙️ T10 Distribution](../../specs/03-technical/t10-distribution/README.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [Performance](../../specs/05-non-functional/performance.md#measure)
- [📌 REQ-T01-03](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
<!-- /ticket:specs -->

## 📑 Summary

T0.10 freezes `hscaffold` with cx_Freeze. All new code goes in `packaging/freeze/`, the CI job goes in `.github/workflows/ci.yml`, and nothing in `src/hscaffold/` changes, because the ticket's areas are `.github` and `packaging`.

What gets built:

- `packaging/freeze/freeze_setup.py` builds two programs into `build/freeze/`: `hscaffold` itself, and a small check program, `hscaffold-registry-listing`, that prints the registry as one line of JSON. The second program is needed because no `hscaffold` command lists the registry yet.
- `pyproject.toml` and `uv.lock` get a `freeze` dependency group for cx_Freeze. The normal install does not pull it in.
- A `freeze` job in `ci.yml` runs on Windows, macOS and Linux. It installs the project with `--no-editable`, freezes it, and runs the binary's tests with `HSCAFFOLD_FROZEN_BUILD` set. It then uploads the build folder whenever the freeze step worked, even if the tests fail.
- The binary's tests copy the build folder into a temporary folder and run it with a `PATH` that holds no Python. They check that:
  - `--version` matches the installed package, exits 0 and gives the same output twice;
  - the registry listing equals what the Python package's registry lists and what `pyproject.toml` declares.

The plan has 9 tasks in 4 waves:

- **Wave 1, tests first:** K01 to K04, four test-writer tasks, each pinning the same interface as its implementer.
- **Wave 2:** K05 adds the `freeze` group, K06 writes the registry listing script and K08 adds the CI job.
- **Wave 3:** K07 writes the cx_Freeze set-up and the `hscaffold` entry script. It is checked by freezing on Linux and running the binary's tests.
- **Wave 4:** K09 updates `packaging/README.md` and `.github/workflows/README.md`.

Two notes:

- Merging this ticket's pull request will need a person, because it changes `.github/workflows/`.
- Scripts in `packaging/` cannot be imported as a package, because the folder name clashes with the PyPI `packaging` library. Tests load them by file path or run them as child processes.

## 🧐 Assumptions

- The roadmap row names no use case, business rule, entity or flow, so the acceptance criteria cite the technical requirements that state them.
- Criteria 1 and 2 are the done-when of the roadmap row; criterion 3 comes from REQ-T10-01 (criterion 6); criterion 4 comes from the P0 risk mitigation, marked Proposed there.
- The `init --config` run, third-party packs, archive names and contents, and the 2 second target of REQ-T10-01 are left to P9, since the roadmap row does not give them to T0.10.
- The under 1 second start-up of NFR-PERF-01 is a Proposed target, a budget to keep and not a measured gate.
- I could not run `check_ticket.py` or `ticket_refs.py sync` (no shell tool). `PROGRESS.md` has the title, status and empty Events table only, without the synced Specifications section. I added `tests-evidences/.gitkeep` to create the folder, and I did not check that REQ-T01-03 and Q4 link paths exist beyond the names seen in the specs.
- The registry listing in the binary is checked by a second program, `hscaffold-registry-listing`, frozen from `packaging/freeze/registry_listing_entry.py` into the same build as `hscaffold`. No `hscaffold` command lists the registry yet and the specifications name none, so no command is invented and `src/hscaffold/` is unchanged. This keeps the ticket within its areas, `.github` and `packaging`. Whether this program ships in the release archive is left to P9, with the other archive contents.
- The freeze job is a job `freeze` in `.github/workflows/ci.yml`, not a workflow of its own. `automerge.yml` is triggered only by the `CI` and `gitflow` workflows, so a separate workflow could leave a pull request waiting.
- The freeze uses Python 3.11. It is the lowest Python the project supports (Q1's proposed option) and the one the main matrix already tests on all three systems. The specifications do not fix the Python bundled in the binary.
- cx_Freeze is installed through a `freeze` dependency group (`cx-freeze>=7.2`), not the `dev` group or the project's dependencies. The main matrix does not install it and the PyPI package does not depend on it. The lower bound is a conservative choice the implementer may adjust if the lock does not resolve.
- "No Python on its path" is tested by running a copy of the build folder with an environment built from scratch: `PATH` holds only the copy's folder, and `PYTHONPATH`, `PYTHONHOME` and `VIRTUAL_ENV` are not set. The GitHub runners still have Python installed elsewhere. A clean machine with no Python at all is left to P9 and T9.01.
- The build is written to `build/freeze/`, which `.gitignore` already ignores. The artefact is uploaded as `hscaffold-<runner.os>-<runner.arch>`. The archive names of REQ-T10-01 criterion 1, the `LICENSE` files of criterion 7 and the third-party packs of criterion 5 are left to P9, as TICKET.md says.
- The scripts in `packaging/freeze/` are loaded by file path or run as child processes, never imported as `packaging.*`, because the folder name collides with the PyPI `packaging` library. The entry script of the command line is named `hscaffold_entry.py` so that it never shadows the `hscaffold` package. The scripts follow AGENT.md, but `tests/conventions/` does not scan `packaging/`. Their only module-level code is an `if __name__ == "__main__":` block, as in the harness's command files.
- The frozen build installs the project with `--no-editable`, so that cx_Freeze can include the `harness-scaffold` dist-info that `PackageVersion.read` and the registry's entry points need.
- No first-party pack or adapter declares an entry point yet, so today the frozen listing is every kind with an empty list. The test compares it with the Python package's registry and with the entry points declared in `pyproject.toml`, so it keeps working once P1 and P2 add them.
- The start-up targets (under 1 second in NFR-PERF-01, under 2 seconds in REQ-T10-01) are Proposed budgets, not gates of this ticket, as TICKET.md says. No test measures them.
- The relayed request asked for nothing beyond planning T0.10, and nothing in the plan comes from it.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04) | 4 of 4 |
| 2 | [K05](#k05), [K06](#k06), [K08](#k08) | 3 of 3 |
| 3 | [K07](#k07) | 1 of 1 |
| 4 | [K09](#k09) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the registry listing entry script | 🧪 test-writer | none | [K06](#k06) |
| 1 | [K02](#k02) Tests of the frozen binary, run with no Python on its path | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K03](#k03) Tests of the CI freeze job | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K04](#k04) Tests of the freeze dependency group | 🧪 test-writer | none | [K05](#k05) |
| 2 | [K05](#k05) Add the freeze dependency group and relock | 🐍 implementer | [K04](#k04) | [K07](#k07) |
| 2 | [K06](#k06) Registry listing entry script for the frozen build | 🐍 implementer | [K01](#k01) | [K07](#k07), [K09](#k09) |
| 2 | [K08](#k08) CI job that freezes, tests and uploads on three systems | 🐍 implementer | [K03](#k03) | [K09](#k09) |
| 3 | [K07](#k07) cx_Freeze set-up and the hscaffold entry script | 🐍 implementer | [K02](#k02), [K05](#k05), [K06](#k06) | [K09](#k09) |
| 4 | [K09](#k09) READMEs of packaging/ and .github/workflows/ | 📝 doc-writer | [K06](#k06), [K07](#k07), [K08](#k08) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the registry listing entry script"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the frozen binary, run with no Python on its path"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the CI freeze job"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the freeze dependency group"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K05["K05 · 🐍 implementer<br/>Add the freeze dependency group and relock"]:::implementer
    K06["K06 · 🐍 implementer<br/>Registry listing entry script for the frozen build"]:::implementer
    K08["K08 · 🐍 implementer<br/>CI job that freezes, tests and uploads on three systems"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K07["K07 · 🐍 implementer<br/>cx_Freeze set-up and the hscaffold entry script"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K09["K09 · 📝 doc-writer<br/>READMEs of packaging/ and .github/workflows/"]:::doc_writer
  end
  K04 --> K05
  K01 --> K06
  K03 --> K08
  K02 --> K07
  K05 --> K07
  K06 --> K07
  K06 --> K09
  K07 --> K09
  K08 --> K09
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the registry listing entry script

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K06](#k06) |

**Files** (only this task may change them in its wave):

- `tests/packaging/freeze/test_registry_listing_entry.py`

**Done when:** `uv run pytest tests/packaging/freeze/test_registry_listing_entry.py` collects every test, and they fail only because `packaging/freeze/registry_listing_entry.py` does not exist yet. `uv run ruff check tests/packaging/freeze/test_registry_listing_entry.py`, `uv run ruff format --check` on the file and `uv run mypy tests/packaging/freeze/test_registry_listing_entry.py` pass, and so does `uv run pytest tests/conventions -n 2`.

**Brief:**

Write the tests of `packaging/freeze/registry_listing_entry.py`. This script is frozen beside `hscaffold` so that a registry listing can be checked in the binary. The ticket asks that the frozen registry works as the Python package's registry does: see docs/tickets/T0.10/TICKET.md, criterion 4; REQ-T10-01 (docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md, criterion 4 and its Tests section); REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md); and the cx_Freeze risk row of docs/specs/00-vision/roadmap/phases/01-p0-foundations.md#risks.

One file, `tests/packaging/freeze/test_registry_listing_entry.py`, holds one class, `TestRegistryListingEntry`. There is no `__init__.py`. The rest of AGENT.md, Tests, applies: sentence names, real things and no `unittest.mock`.

The folder `packaging/` cannot be imported as a package because its name collides with the PyPI `packaging` library. Load the module by path:
- Find the repository root from `Path(__file__).resolve().parents[3]`.
- Call `importlib.util.spec_from_file_location("registry_listing_entry", root / "packaging/freeze/registry_listing_entry.py")`, then `module_from_spec` and `spec.loader.exec_module`.
- Do this in a private method or a fixture of the class.

Build the registries on a temporary site:
- Use `Registry(scanner=EntryPointScanner(paths=[str(tmp_path)]))`.
- Write the throw-away packages with `tests.registry.throw_away_package.ThrowAwayPackage(site, package, version)`. Its methods are `.declare(group, name, target)` and `.install()`. Use `RegistryKind.<X>.group` for the group.
- Do not use a module of `tests/registry/` other than `throw_away_package`.

Cases:
- With nothing installed on the site, `listing()` holds every `RegistryKind` value as a key, each mapped to `[]`.
- Names declared out of order for one kind come back sorted, and the other kinds stay `[]`.
- A target whose module does not exist is still listed, because listing imports nothing.
- Two packages that declare one name for one kind raise `SERegistryDuplicateNameError`.
- `text()` is `json.dumps(listing, sort_keys=True) + "\n"`: one line, ending with exactly one newline, and `json.loads` gives back `listing()`.
- The default constructor uses the installed registry: `RegistryListingEntry().listing()` equals `{kind.value: Registry().names(kind) for kind in Registry().kinds()}`.
- Running the script as a child process, `subprocess.run([sys.executable, str(script)], capture_output=True, timeout=60)`, exits 0. Its stdout decodes, with `\r\n` replaced by `\n`, to the `text()` of the default instance.

Use `pytest.mark.parametrize` where cases share a behaviour.

Interface (the tests and the code meet on it): Module file `packaging/freeze/registry_listing_entry.py`.
- It cannot be imported as a package, because the folder name `packaging` collides with the PyPI `packaging` library.
- Tests load it with `importlib.util.spec_from_file_location("registry_listing_entry", <repository root>/packaging/freeze/registry_listing_entry.py)`, `importlib.util.module_from_spec` and `spec.loader.exec_module`.
- They run it as a child process with `sys.executable <path>`.

class RegistryListingEntry (no base class):
- `def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None`. `registry` defaults to `Registry()` of `hscaffold.registry.registry`, and `logger` to `getLogger(__name__)`. It sets `self.registry` and `self.logger`.
- `def listing(self) -> Dict[str, List[str]]`. It has one key per kind of `self.registry.kinds()`: the kind's `.value` (`language-pack`, `git-host`, `pm-tool`, `ai-tool`), mapped to `self.registry.names(kind)`, which is sorted and `[]` when the kind has no name. It imports no target. It raises `SERegistryDuplicateNameError` (of `hscaffold.registry.exceptions`) unchanged when two packages declare one name for one kind.
- `def text(self) -> str`. It returns `json.dumps(self.listing(), sort_keys=True) + "\n"`: one line, keys sorted, ending with exactly one newline.
- `@staticmethod def main() -> None`. It configures the logs on stderr with `LogSetup(mask=SecretMask()).configure()`, writes `RegistryListingEntry().text()` to `sys.stdout` and returns, so the process exits 0.

Module level holds only `from __future__ import annotations`, the grouped imports, the class and `if __name__ == "__main__": RegistryListingEntry.main()`.

Prerequisites it uses, unchanged:
- `hscaffold.registry.registry.Registry(contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None)`, with `kinds() -> List[RegistryKind]` and `names(kind: RegistryKind) -> List[str]`.
- `hscaffold.registry.entry_point_scanner.EntryPointScanner(paths: Optional[List[str]] = None, logger: Optional[Logger] = None)`.
- `hscaffold.models.registry.enums.RegistryKind(StrEnum)`, whose `.group` property returns `hscaffold.<value>s`.
- `hscaffold.registry.exceptions.SERegistryDuplicateNameError`.
- `hscaffold.terminal.log_setup.LogSetup(environment=None, mask=None, logger=None)` with `configure()`.
- `hscaffold.terminal.secret_mask.SecretMask()`.

Test helper: `tests.registry.throw_away_package.ThrowAwayPackage(site: Path, package: str, version: str = "1.0.0")`, with `declare(group: str, name: str, target: str) -> ThrowAwayPackage` and `install() -> None`.

### <a id="k02"></a>K02: Tests of the frozen binary, run with no Python on its path

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/packaging/freeze/test_frozen_binary.py`

**Done when:** With `HSCAFFOLD_FROZEN_BUILD` unset, `uv run pytest tests/packaging/freeze/test_frozen_binary.py` collects every test and reports them all skipped. `uv run ruff check`, `uv run ruff format --check` and `uv run mypy` pass on the file, and so does `uv run pytest tests/conventions -n 2`.

**Brief:**

Write the tests that run the frozen build. They run in the CI job `freeze` on Windows, macOS and Linux and are skipped everywhere else. They check four criteria of docs/tickets/T0.10/TICKET.md:
1. The binary prints `--version` and exits 0 with no Python on its path.
2. (Criterion 3.) Two runs give the same output.
3. (Criterion 4.) The registry listing in the binary matches the Python package's registry.
4. Nothing is written in the working folder.

The pages they apply:
- REQ-T10-01 (docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md): criteria 2, 4 and 6, and its Tests section, which says to run the binary from a copy with a `PATH` that holds no Python, and to compare the frozen registry with the entry points `pyproject.toml` declares.
- REQ-T01-03 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md).
- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).
- NFR-PLAT-02 (docs/specs/05-non-functional/platforms.md).
- D17 (docs/specs/06-decisions/distribution/d17-install-channels.md).

One file, `tests/packaging/freeze/test_frozen_binary.py`, holds one class, `TestFrozenBinary`. There is no `__init__.py`. Model the style on `tests/commands/test_console_script.py`.

Set-up:
- A fixture reads `HSCAFFOLD_FROZEN_BUILD` and calls `pytest.skip` when it is unset.
- The fixture resolves the path against the repository root, `Path(__file__).resolve().parents[3]`, and copies the folder with `shutil.copytree` into `tmp_path / "build"`.
- Every run uses an empty working folder.
- Build the environment from scratch, never from `os.environ`:
  - `PATH` holds the copy's folder only;
  - `NO_COLOR=1`, `TERM=dumb`, `COLUMNS=120`;
  - `HOME`, and `USERPROFILE`, `SYSTEMROOT`, `TEMP` and `TMP` on Windows, copied only when `os.environ` has them;
  - never `PYTHONPATH`, `PYTHONHOME` or `VIRTUAL_ENV`.
- Executable names get `.exe` when `sys.platform == "win32"`.

Tests:
- `shutil.which("python", path=PATH)` and `shutil.which("python3", path=PATH)` are `None` for the environment used.
- `hscaffold --version` exits 0. Its stdout, with `\r\n` replaced by `\n`, is exactly `f"hscaffold {importlib.metadata.version('harness-scaffold')}\n"`, and stderr is empty.
- `--version` run twice gives the same return code, stdout and stderr, and leaves the working folder empty.
- `hscaffold --help` exits 0 and its stdout contains `Usage:`.
- `hscaffold-registry-listing` exits 0, and `json.loads` of its stdout equals `{kind.value: Registry().names(kind) for kind in Registry().kinds()}`, computed in the test process.
- The same listing equals, for each kind, the sorted names declared in `pyproject.toml` under `[project.entry-points."<kind.group>"]`, read with `tomllib`. A missing table means `[]`.

Use `subprocess.run([...], cwd=..., env=..., capture_output=True, timeout=60)`.

Interface (the tests and the code meet on it): Build command, from the repository root, after `uv sync --locked --group freeze --no-editable`: `uv run --no-sync python packaging/freeze/freeze_setup.py`. It takes no command-line argument, because the script passes `script_args=["build_exe"]` to `cx_Freeze.setup`. It writes the frozen build into `build/freeze/`.

Contents of the build folder:
- Two executables at its top: `hscaffold` and `hscaffold-registry-listing`, or `hscaffold.exe` and `hscaffold-registry-listing.exe` when `sys.platform == "win32"`.
- The bundled Python and its `lib/`.
- The dist-info of the `harness-scaffold` distribution, so that `importlib.metadata` finds its version and its entry points in the frozen program.

Behaviour of the frozen programs:
- `hscaffold --version` prints `hscaffold <version>\n` on stdout, where `<version>` is `importlib.metadata.version("harness-scaffold")` of the installed package. It exits 0, leaves stderr empty and writes no file in its working folder.
- `hscaffold --help` exits 0 and prints `Usage:`.
- `hscaffold-registry-listing` prints one JSON line, `json.dumps(listing, sort_keys=True) + "\n"`, and exits 0. Its keys are every `RegistryKind` value (`language-pack`, `git-host`, `pm-tool`, `ai-tool`), each mapped to the sorted list `Registry().names(kind)`.

Test switch: the environment variable `HSCAFFOLD_FROZEN_BUILD` holds the path of the build folder, absolute or relative to the repository root. When it is unset, every test of `tests/packaging/freeze/test_frozen_binary.py` is skipped.

Run conditions in the test:
- The build folder is copied with `shutil.copytree` under `tmp_path`, and the programs run from the copy in an empty working folder.
- The environment is built from scratch: `PATH` = the copy's folder only, `NO_COLOR=1`, `TERM=dumb`, `COLUMNS=120`, plus `HOME`, and `USERPROFILE`, `SYSTEMROOT`, `TEMP` and `TMP` on Windows, copied when set. There is no `PYTHONPATH`, `PYTHONHOME` or `VIRTUAL_ENV`.

Module `packaging/freeze/freeze_setup.py`:
- class `FreezeSetup` (no base class), with `BUILD_FOLDER: ClassVar[str] = "build/freeze"`.
- `def __init__(self, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None`. `root` defaults to `Path(__file__).resolve().parents[2]`.
- `def freeze(self) -> None`. It calls `cx_Freeze.setup` with `script_args=["build_exe"]`, two `cx_Freeze.Executable`s and the `build_exe` options, and lets cx_Freeze's errors propagate. The two executables are `packaging/freeze/hscaffold_entry.py` with `target_name="hscaffold"`, and `packaging/freeze/registry_listing_entry.py` with `target_name="hscaffold-registry-listing"`.
- Module level holds only the imports, the class and `if __name__ == "__main__": FreezeSetup().freeze()`.

Module `packaging/freeze/hscaffold_entry.py`: it imports `HscaffoldCommand` from `hscaffold.commands.hscaffold_command` and calls `HscaffoldCommand.main()` under `if __name__ == "__main__":`. It has no class.

Prerequisites used, unchanged:
- `hscaffold.commands.hscaffold_command.HscaffoldCommand`, with `@staticmethod main() -> None`.
- `hscaffold.registry.registry.Registry()`, with `kinds() -> List[RegistryKind]` and `names(kind: RegistryKind) -> List[str]`.
- `hscaffold.models.registry.enums.RegistryKind`, whose `.group` property returns `hscaffold.<value>s`.

### <a id="k03"></a>K03: Tests of the CI freeze job

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/packaging/freeze/test_freeze_job.py`

**Done when:** `uv run pytest tests/packaging/freeze/test_freeze_job.py` collects every test, and the tests about the `freeze` job fail because it does not exist yet. `uv run ruff check`, `uv run ruff format --check` and `uv run mypy` pass on the file, and so does `uv run pytest tests/conventions -n 2`.

**Brief:**

Write the tests that pin the CI job `freeze` of `.github/workflows/ci.yml`. They check criteria 1 and 2 of docs/tickets/T0.10/TICKET.md:
1. A job on Windows, macOS and Linux runners freezes `hscaffold` and runs the built binary.
2. The build artefact is uploaded when the job ends.

The pages they apply:
- REQ-T10-01 (docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), Tests section: a CI job on a Windows, a macOS and a Linux runner.
- D17 (docs/specs/06-decisions/distribution/d17-install-channels.md).
- The repository layout (docs/specs/03-technical/repository-layout.md): `.github/workflows/` and `packaging/`.

One file, `tests/packaging/freeze/test_freeze_job.py`, holds one class, `TestFreezeJob`. There is no `__init__.py`. Read the workflow with `yaml.safe_load`, from the path `Path(__file__).resolve().parents[3] / ".github/workflows/ci.yml"` opened with `encoding="utf-8"`.

Check every fact of the interface:
- the job id and its `runs-on`;
- `strategy.fail-fast` is `False`, and `strategy.matrix.os` is exactly the three runners;
- the setup-uv step's `python-version` is "3.11";
- the `Install`, `Freeze`, `Binary` and `Upload` steps, found by `name`, with their `run`, `env`, `id`, `uses`, `if` and `with` values;
- the order of the steps: Install, then Freeze, then Binary, then Upload;
- the jobs `checks` and `harness` are still present.

Assert each fact in a test named as a sentence, and use parametrize where facts share a behaviour.

Interface (the tests and the code meet on it): The file `.github/workflows/ci.yml` gains one job, id `freeze`. The jobs `checks` and `harness` stay unchanged.

The job's keys:
- `name: Freeze · ${{ matrix.os }}` and `runs-on: ${{ matrix.os }}`;
- `timeout-minutes: 30`;
- `strategy.fail-fast: false`, and `strategy.matrix.os` exactly `[ubuntu-latest, macos-latest, windows-latest]`.

Its steps, in this order:
1. `uses: actions/checkout@v5`.
2. `uses: astral-sh/setup-uv@v6` with `with.python-version: "3.11"` and `with.enable-cache: true`.
3. `name: Install`, with `run: uv sync --locked --group freeze --no-editable`.
4. `name: Freeze`, with `id: freeze` and `run: uv run --no-sync python packaging/freeze/freeze_setup.py`. This writes `build/freeze/`.
5. `name: Binary`, with `env.HSCAFFOLD_FROZEN_BUILD: build/freeze` and `run: uv run --no-sync pytest tests/packaging/freeze`.
6. `name: Upload`, with `uses: actions/upload-artifact@v4`, `if: always() && steps.freeze.outcome == 'success'`, `with.name: hscaffold-${{ runner.os }}-${{ runner.arch }}`, `with.path: build/freeze` and `with.if-no-files-found: error`.

Python reading in the tests: `yaml.safe_load` of the file opened with `encoding="utf-8"`. Steps are found by their `name`, or by `uses` for the first two.

### <a id="k04"></a>K04: Tests of the freeze dependency group

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K05](#k05) |

**Files** (only this task may change them in its wave):

- `tests/packaging/freeze/test_freeze_group.py`

**Done when:** `uv run pytest tests/packaging/freeze/test_freeze_group.py` collects every test, and the tests about the group fail because it does not exist yet. `uv run ruff check`, `uv run ruff format --check` and `uv run mypy` pass on the file, and so does `uv run pytest tests/conventions -n 2`.

**Brief:**

Write the tests that pin how cx_Freeze is installed: in its own uv dependency group, `freeze`, locked in `uv.lock`, and not installed by the default `uv sync` that the main CI matrix runs.

The pages they apply:
- D17 (docs/specs/06-decisions/distribution/d17-install-channels.md), which chooses cx_Freeze binaries.
- REQ-T10-01 (docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md).
- docs/tickets/T0.10/TICKET.md, "What it delivers", first bullet.

One file, `tests/packaging/freeze/test_freeze_group.py`, holds one class, `TestFreezeGroup`. There is no `__init__.py`. Read `pyproject.toml` and `uv.lock` at the repository root, `Path(__file__).resolve().parents[3]`, with `tomllib`, opened in binary mode.

Cases:
- `[dependency-groups]` has a `freeze` list, and one of its requirements names cx_Freeze. Compare the name lower-cased, with `_` replaced by `-`, against `cx-freeze`.
- `freeze` is not among `[tool.uv].default-groups` when that key exists.
- The `dev` group no longer holds cx_Freeze.
- `uv.lock` has a `[[package]]` named `cx-freeze`.
- The `[project].dependencies` do not hold cx_Freeze, so the PyPI package stays free of it.

Interface (the tests and the code meet on it): `pyproject.toml`:
- `[dependency-groups]` gains `freeze = ["cx-freeze>=7.2"]`. The requirement's name, lower-cased with `_` replaced by `-`, is `cx-freeze`.
- `freeze` is not added to `[tool.uv].default-groups`, so the main CI's `uv sync --locked` does not install it.
- Neither the `dev` group nor `[project].dependencies` holds cx_Freeze.

`uv.lock`: it is regenerated with `uv lock`, holds a `[[package]]` with `name = "cx-freeze"`, and `uv lock --check` passes.

The group is installed with `uv sync --locked --group freeze --no-editable`, and the build runs with `uv run --no-sync python packaging/freeze/freeze_setup.py`.

Python reading in the tests: `tomllib.load` of each file opened in binary mode, from the repository root `Path(__file__).resolve().parents[3]`.

### <a id="k05"></a>K05: Add the freeze dependency group and relock

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `pyproject.toml`
- `uv.lock`

**Done when:** `uv lock --check`, `uv sync --locked` and `uv run pytest tests/packaging/freeze/test_freeze_group.py` pass, and `uv sync --locked --group freeze` installs cx_Freeze on Linux.

**Brief:**

Add cx_Freeze to a dependency group of its own, so that the CI job `freeze` can build the binary and the main matrix never installs it.

The pages it applies:
- D17 (docs/specs/06-decisions/distribution/d17-install-channels.md): cx_Freeze binaries.
- REQ-T10-01 (docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md).
- The repository layout (docs/specs/03-technical/repository-layout.md): `pyproject.toml` and `uv.lock`.

Steps:
1. In `pyproject.toml`, add `freeze = ["cx-freeze>=7.2"]` under `[dependency-groups]`. Keep `dev` as it is, and do not add `default-groups`.
2. Run `uv lock` to regenerate `uv.lock`.
3. The lock must resolve for `requires-python = ">=3.11"`. If cx_Freeze cannot lock on some Python, add a marker or adjust the lower bound, and say why in your report.
4. Do not touch any other section of `pyproject.toml`.

Interface (the tests and the code meet on it): `pyproject.toml`:
- `[dependency-groups]` gains `freeze = ["cx-freeze>=7.2"]`. The requirement's name, lower-cased with `_` replaced by `-`, is `cx-freeze`.
- `freeze` is not added to `[tool.uv].default-groups`, so the main CI's `uv sync --locked` does not install it.
- Neither the `dev` group nor `[project].dependencies` holds cx_Freeze.

`uv.lock`: it is regenerated with `uv lock`, holds a `[[package]]` with `name = "cx-freeze"`, and `uv lock --check` passes.

The group is installed with `uv sync --locked --group freeze --no-editable`, and the build runs with `uv run --no-sync python packaging/freeze/freeze_setup.py`.

Python reading in the tests: `tomllib.load` of each file opened in binary mode, from the repository root `Path(__file__).resolve().parents[3]`.

### <a id="k06"></a>K06: Registry listing entry script for the frozen build

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K07](#k07), [K09](#k09) |

**Files** (only this task may change them in its wave):

- `packaging/freeze/registry_listing_entry.py`

**Done when:** `uv run pytest tests/packaging/freeze/test_registry_listing_entry.py` passes. `uv run ruff check packaging/freeze/registry_listing_entry.py`, `uv run ruff format --check packaging/freeze/registry_listing_entry.py` and `uv run mypy packaging/freeze/registry_listing_entry.py` pass. `uv run python packaging/freeze/registry_listing_entry.py` prints one JSON line with the four kinds.

**Brief:**

Write `packaging/freeze/registry_listing_entry.py`. cx_Freeze freezes it as a second program, `hscaffold-registry-listing`, beside `hscaffold`, so that CI can check that the frozen registry finds what the Python package's registry finds. No `hscaffold` command lists the registry yet, and the specifications name none, so this ticket adds no command to `src/`.

The pages it applies:
- REQ-T10-01 (docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), criterion 4 and its Tests section.
- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).
- The P0 risk row (docs/specs/00-vision/roadmap/phases/01-p0-foundations.md#risks).
- docs/tickets/T0.10/TICKET.md, criterion 4.

Follow AGENT.md, although `tests/conventions/` does not scan `packaging/`:
- `from __future__ import annotations` first, then the grouped import comments;
- one class, with Google docstrings on the class and every method, and the two banners;
- `List`, `Dict` and `Optional` from `typing`, and no `Any` or `object`;
- the logger as the last argument, lazy log calls, and a DEBUG or INFO log in `listing` and `main`;
- no `print`: write to `sys.stdout`;
- British English, and no em dash.

The only module-level code is the `if __name__ == "__main__":` block, as in the harness's command files. Do not name the file `hscaffold.py`, and never import the folder as `packaging.*`: the PyPI `packaging` library would shadow it.

Interface (the tests and the code meet on it): Module file `packaging/freeze/registry_listing_entry.py`.
- It cannot be imported as a package, because the folder name `packaging` collides with the PyPI `packaging` library.
- Tests load it with `importlib.util.spec_from_file_location("registry_listing_entry", <repository root>/packaging/freeze/registry_listing_entry.py)`, `importlib.util.module_from_spec` and `spec.loader.exec_module`.
- They run it as a child process with `sys.executable <path>`.

class RegistryListingEntry (no base class):
- `def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None`. `registry` defaults to `Registry()` of `hscaffold.registry.registry`, and `logger` to `getLogger(__name__)`. It sets `self.registry` and `self.logger`.
- `def listing(self) -> Dict[str, List[str]]`. It has one key per kind of `self.registry.kinds()`: the kind's `.value` (`language-pack`, `git-host`, `pm-tool`, `ai-tool`), mapped to `self.registry.names(kind)`, which is sorted and `[]` when the kind has no name. It imports no target. It raises `SERegistryDuplicateNameError` (of `hscaffold.registry.exceptions`) unchanged when two packages declare one name for one kind.
- `def text(self) -> str`. It returns `json.dumps(self.listing(), sort_keys=True) + "\n"`: one line, keys sorted, ending with exactly one newline.
- `@staticmethod def main() -> None`. It configures the logs on stderr with `LogSetup(mask=SecretMask()).configure()`, writes `RegistryListingEntry().text()` to `sys.stdout` and returns, so the process exits 0.

Module level holds only `from __future__ import annotations`, the grouped imports, the class and `if __name__ == "__main__": RegistryListingEntry.main()`.

Prerequisites it uses, unchanged:
- `hscaffold.registry.registry.Registry(contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None)`, with `kinds() -> List[RegistryKind]` and `names(kind: RegistryKind) -> List[str]`.
- `hscaffold.registry.entry_point_scanner.EntryPointScanner(paths: Optional[List[str]] = None, logger: Optional[Logger] = None)`.
- `hscaffold.models.registry.enums.RegistryKind(StrEnum)`, whose `.group` property returns `hscaffold.<value>s`.
- `hscaffold.registry.exceptions.SERegistryDuplicateNameError`.
- `hscaffold.terminal.log_setup.LogSetup(environment=None, mask=None, logger=None)` with `configure()`.
- `hscaffold.terminal.secret_mask.SecretMask()`.

Test helper: `tests.registry.throw_away_package.ThrowAwayPackage(site: Path, package: str, version: str = "1.0.0")`, with `declare(group: str, name: str, target: str) -> ThrowAwayPackage` and `install() -> None`.

### <a id="k08"></a>K08: CI job that freezes, tests and uploads on three systems

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `.github/workflows/ci.yml`

**Done when:** `uv run pytest tests/packaging/freeze/test_freeze_job.py` passes, `python3 -c "import yaml,sys; yaml.safe_load(open('.github/workflows/ci.yml', encoding='utf-8'))"` succeeds, and the `checks` and `harness` jobs are byte-for-byte unchanged.

**Brief:**

Add the job `freeze` to `.github/workflows/ci.yml`. On each of the Windows, macOS and Linux runners, it:
- installs the `freeze` group;
- freezes `hscaffold` with `packaging/freeze/freeze_setup.py`;
- runs `tests/packaging/freeze` with `HSCAFFOLD_FROZEN_BUILD=build/freeze`, so the frozen binary runs from a copy with no Python on its `PATH`;
- uploads `build/freeze` as the build artefact, even when the binary's tests fail.

The pages it applies:
- REQ-T10-01 (docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), Tests section.
- D17 (docs/specs/06-decisions/distribution/d17-install-channels.md).
- NFR-PLAT-02 (docs/specs/05-non-functional/platforms.md).
- The repository layout (docs/specs/03-technical/repository-layout.md): `.github/workflows/`.
- docs/tickets/T0.10/TICKET.md, criteria 1 and 2.

Rules for the edit:
- Put it in `ci.yml`, not in a workflow of its own. `automerge.yml` is triggered only by the `CI` and `gitflow` workflows, so a separate workflow could leave a pull request waiting.
- Keep the jobs `checks` and `harness` unchanged.
- Update the header comment of `ci.yml` to name the new job, in plain British English with no em dash.
- The main matrix keeps running `pytest` on all of `tests/`. The frozen-binary tests skip themselves there, because `HSCAFFOLD_FROZEN_BUILD` is unset.

Interface (the tests and the code meet on it): The file `.github/workflows/ci.yml` gains one job, id `freeze`. The jobs `checks` and `harness` stay unchanged.

The job's keys:
- `name: Freeze · ${{ matrix.os }}` and `runs-on: ${{ matrix.os }}`;
- `timeout-minutes: 30`;
- `strategy.fail-fast: false`, and `strategy.matrix.os` exactly `[ubuntu-latest, macos-latest, windows-latest]`.

Its steps, in this order:
1. `uses: actions/checkout@v5`.
2. `uses: astral-sh/setup-uv@v6` with `with.python-version: "3.11"` and `with.enable-cache: true`.
3. `name: Install`, with `run: uv sync --locked --group freeze --no-editable`.
4. `name: Freeze`, with `id: freeze` and `run: uv run --no-sync python packaging/freeze/freeze_setup.py`. This writes `build/freeze/`.
5. `name: Binary`, with `env.HSCAFFOLD_FROZEN_BUILD: build/freeze` and `run: uv run --no-sync pytest tests/packaging/freeze`.
6. `name: Upload`, with `uses: actions/upload-artifact@v4`, `if: always() && steps.freeze.outcome == 'success'`, `with.name: hscaffold-${{ runner.os }}-${{ runner.arch }}`, `with.path: build/freeze` and `with.if-no-files-found: error`.

Python reading in the tests: `yaml.safe_load` of the file opened with `encoding="utf-8"`. Steps are found by their `name`, or by `uses` for the first two.

### <a id="k07"></a>K07: cx_Freeze set-up and the hscaffold entry script

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K05](#k05), [K06](#k06) | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `packaging/freeze/freeze_setup.py`
- `packaging/freeze/hscaffold_entry.py`

**Done when:** On Linux, `uv sync --locked --group freeze --no-editable && uv run --no-sync python packaging/freeze/freeze_setup.py && HSCAFFOLD_FROZEN_BUILD=build/freeze uv run --no-sync pytest tests/packaging/freeze/test_frozen_binary.py` passes with no test skipped. `uv run ruff check packaging/freeze`, `uv run ruff format --check packaging/freeze` and `uv run mypy packaging/freeze/freeze_setup.py packaging/freeze/hscaffold_entry.py` pass. `build/freeze` is removed afterwards, and `uv sync --locked` has been run again.

**Brief:**

Write the cx_Freeze set-up that freezes `hscaffold` into a build that needs no Python. It also freezes the registry listing program of `packaging/freeze/registry_listing_entry.py`, which is already written.

The pages it applies:
- REQ-T10-01 (docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md): criteria 2, 4 and 6.
- D17 (docs/specs/06-decisions/distribution/d17-install-channels.md).
- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).
- The repository layout (docs/specs/03-technical/repository-layout.md): `packaging/` holds the cx_Freeze set-up.
- The P0 risk row (docs/specs/00-vision/roadmap/phases/01-p0-foundations.md#risks): cx_Freeze can miss modules loaded through entry points.
- NFR-PLAT-02 (docs/specs/05-non-functional/platforms.md).
- docs/tickets/T0.10/TICKET.md: criteria 1, 3 and 4.

Files:
- `packaging/freeze/hscaffold_entry.py`. Never name it `hscaffold.py`: it would shadow the package.
- `packaging/freeze/freeze_setup.py`, with class `FreezeSetup`. Follow AGENT.md: docstrings, banners, typing with no `Any`, the logger as the last argument, and lazy logs. Type the options as precise `Dict[str, Union[...]]` values.

What the freeze must do:
- Include the whole `hscaffold` package in `packages`, since registry targets and Typer load modules dynamically.
- Include the `harness-scaffold` dist-info, so that `importlib.metadata.version("harness-scaffold")` and the entry points work in the frozen program. The job installs with `--no-editable`, so cx_Freeze can map the package to its distribution. If it still does not copy the metadata, add the dist-info folder through `include_files`, found with `importlib.metadata.distribution("harness-scaffold")`.
- Write to `build/freeze/` under the repository root, and add no Python launcher to that folder.
- If cx_Freeze does not run the script as `__main__`, so that the `if __name__ == "__main__":` guard does not fire, use the form cx_Freeze runs, and say so in your report.

Check on Linux:
- `uv sync --locked --group freeze --no-editable`
- `uv run --no-sync python packaging/freeze/freeze_setup.py`
- `HSCAFFOLD_FROZEN_BUILD=build/freeze uv run --no-sync pytest tests/packaging/freeze/test_frozen_binary.py`

Then clean up (TKT-27): remove `build/freeze` and `build/` when it is empty, and run `uv sync --locked` to bring back the editable install. Do not change `pyproject.toml`, `uv.lock` or `.github/`.

Interface (the tests and the code meet on it): Build command, from the repository root, after `uv sync --locked --group freeze --no-editable`: `uv run --no-sync python packaging/freeze/freeze_setup.py`. It takes no command-line argument, because the script passes `script_args=["build_exe"]` to `cx_Freeze.setup`. It writes the frozen build into `build/freeze/`.

Contents of the build folder:
- Two executables at its top: `hscaffold` and `hscaffold-registry-listing`, or `hscaffold.exe` and `hscaffold-registry-listing.exe` when `sys.platform == "win32"`.
- The bundled Python and its `lib/`.
- The dist-info of the `harness-scaffold` distribution, so that `importlib.metadata` finds its version and its entry points in the frozen program.

Behaviour of the frozen programs:
- `hscaffold --version` prints `hscaffold <version>\n` on stdout, where `<version>` is `importlib.metadata.version("harness-scaffold")` of the installed package. It exits 0, leaves stderr empty and writes no file in its working folder.
- `hscaffold --help` exits 0 and prints `Usage:`.
- `hscaffold-registry-listing` prints one JSON line, `json.dumps(listing, sort_keys=True) + "\n"`, and exits 0. Its keys are every `RegistryKind` value (`language-pack`, `git-host`, `pm-tool`, `ai-tool`), each mapped to the sorted list `Registry().names(kind)`.

Test switch: the environment variable `HSCAFFOLD_FROZEN_BUILD` holds the path of the build folder, absolute or relative to the repository root. When it is unset, every test of `tests/packaging/freeze/test_frozen_binary.py` is skipped.

Run conditions in the test:
- The build folder is copied with `shutil.copytree` under `tmp_path`, and the programs run from the copy in an empty working folder.
- The environment is built from scratch: `PATH` = the copy's folder only, `NO_COLOR=1`, `TERM=dumb`, `COLUMNS=120`, plus `HOME`, and `USERPROFILE`, `SYSTEMROOT`, `TEMP` and `TMP` on Windows, copied when set. There is no `PYTHONPATH`, `PYTHONHOME` or `VIRTUAL_ENV`.

Module `packaging/freeze/freeze_setup.py`:
- class `FreezeSetup` (no base class), with `BUILD_FOLDER: ClassVar[str] = "build/freeze"`.
- `def __init__(self, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None`. `root` defaults to `Path(__file__).resolve().parents[2]`.
- `def freeze(self) -> None`. It calls `cx_Freeze.setup` with `script_args=["build_exe"]`, two `cx_Freeze.Executable`s and the `build_exe` options, and lets cx_Freeze's errors propagate. The two executables are `packaging/freeze/hscaffold_entry.py` with `target_name="hscaffold"`, and `packaging/freeze/registry_listing_entry.py` with `target_name="hscaffold-registry-listing"`.
- Module level holds only the imports, the class and `if __name__ == "__main__": FreezeSetup().freeze()`.

Module `packaging/freeze/hscaffold_entry.py`: it imports `HscaffoldCommand` from `hscaffold.commands.hscaffold_command` and calls `HscaffoldCommand.main()` under `if __name__ == "__main__":`. It has no class.

Prerequisites used, unchanged:
- `hscaffold.commands.hscaffold_command.HscaffoldCommand`, with `@staticmethod main() -> None`.
- `hscaffold.registry.registry.Registry()`, with `kinds() -> List[RegistryKind]` and `names(kind: RegistryKind) -> List[str]`.
- `hscaffold.models.registry.enums.RegistryKind`, whose `.group` property returns `hscaffold.<value>s`.

### <a id="k09"></a>K09: READMEs of packaging/ and .github/workflows/

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K06](#k06), [K07](#k07), [K08](#k08) | none |

**Files** (only this task may change them in its wave):

- `packaging/README.md`
- `packaging/.graphify/graph.svg`
- `packaging/.graphify/GRAPH_REPORT.md`
- `.github/workflows/README.md`
- `.github/workflows/.graphify/GRAPH_REPORT.md`
- `.github/workflows/.graphify/graph.svg`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder packaging` and `python3 .claude/scripts/docs/readmes.py check --folder .github/workflows` print nothing.

**Brief:**

Update the READMEs of the two folders this ticket changes (TKT-29), in the shape the `readme` skill (`.claude/skills/readme/`) gives.

`packaging/README.md` now explains the cx_Freeze set-up of `packaging/freeze/`:
- What it builds: `hscaffold` and the check program `hscaffold-registry-listing`, in `build/freeze/`, with no Python needed.
- How to build it on a laptop: `uv sync --locked --group freeze --no-editable`, then `uv run --no-sync python packaging/freeze/freeze_setup.py`, then `uv sync --locked` to go back.
- How it is tested: `HSCAFFOLD_FROZEN_BUILD=build/freeze uv run --no-sync pytest tests/packaging/freeze`, with the copy of the build and the `PATH` that holds no Python.
- Why the scripts are loaded by path: the folder name collides with the PyPI `packaging` library.
- A Mermaid diagram from the sources, through cx_Freeze and the build folder, to the CI artefact.
- What stays for P9: the Homebrew, winget and Scoop manifests, the install scripts, archive names and contents, signing (Q4), and the timing targets.

Mark the Proposed items as Proposed. Draw the code graph with `python3 .claude/scripts/docs/readmes.py graph --folder packaging` if `readmes.py check` asks for one; otherwise write `> No code graph: <why>`.

`.github/workflows/README.md` gains the `freeze` job in its table:
- its three runners and its steps;
- the uploaded artefact `hscaffold-<os>-<arch>`;
- the note that a change to `.github/workflows/` is merged by a person.

Link the pages by their IDs, as relative links from each README:
- REQ-T10-01 (docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md);
- D17 (docs/specs/06-decisions/distribution/d17-install-channels.md);
- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md);
- T10 (docs/specs/03-technical/t10-distribution/README.md);
- the repository layout (docs/specs/03-technical/repository-layout.md);
- NFR-PLAT-02 (docs/specs/05-non-functional/platforms.md) and NFR-PERF-01 (docs/specs/05-non-functional/performance.md).

Use plain British English and no em dash. Do not touch container READMEs, `docs/specs/` or any code.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the registry listing entry script",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/freeze/test_registry_listing_entry.py"
    ],
    "brief": "Write the tests of `packaging/freeze/registry_listing_entry.py`. This script is frozen beside `hscaffold` so that a registry listing can be checked in the binary. The ticket asks that the frozen registry works as the Python package's registry does: see docs/tickets/T0.10/TICKET.md, criterion 4; REQ-T10-01 (docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md, criterion 4 and its Tests section); REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md); and the cx_Freeze risk row of docs/specs/00-vision/roadmap/phases/01-p0-foundations.md#risks.\n\nOne file, `tests/packaging/freeze/test_registry_listing_entry.py`, holds one class, `TestRegistryListingEntry`. There is no `__init__.py`. The rest of AGENT.md, Tests, applies: sentence names, real things and no `unittest.mock`.\n\nThe folder `packaging/` cannot be imported as a package because its name collides with the PyPI `packaging` library. Load the module by path:\n- Find the repository root from `Path(__file__).resolve().parents[3]`.\n- Call `importlib.util.spec_from_file_location(\"registry_listing_entry\", root / \"packaging/freeze/registry_listing_entry.py\")`, then `module_from_spec` and `spec.loader.exec_module`.\n- Do this in a private method or a fixture of the class.\n\nBuild the registries on a temporary site:\n- Use `Registry(scanner=EntryPointScanner(paths=[str(tmp_path)]))`.\n- Write the throw-away packages with `tests.registry.throw_away_package.ThrowAwayPackage(site, package, version)`. Its methods are `.declare(group, name, target)` and `.install()`. Use `RegistryKind.<X>.group` for the group.\n- Do not use a module of `tests/registry/` other than `throw_away_package`.\n\nCases:\n- With nothing installed on the site, `listing()` holds every `RegistryKind` value as a key, each mapped to `[]`.\n- Names declared out of order for one kind come back sorted, and the other kinds stay `[]`.\n- A target whose module does not exist is still listed, because listing imports nothing.\n- Two packages that declare one name for one kind raise `SERegistryDuplicateNameError`.\n- `text()` is `json.dumps(listing, sort_keys=True) + \"\\n\"`: one line, ending with exactly one newline, and `json.loads` gives back `listing()`.\n- The default constructor uses the installed registry: `RegistryListingEntry().listing()` equals `{kind.value: Registry().names(kind) for kind in Registry().kinds()}`.\n- Running the script as a child process, `subprocess.run([sys.executable, str(script)], capture_output=True, timeout=60)`, exits 0. Its stdout decodes, with `\\r\\n` replaced by `\\n`, to the `text()` of the default instance.\n\nUse `pytest.mark.parametrize` where cases share a behaviour.\n\nInterface (the tests and the code meet on it): Module file `packaging/freeze/registry_listing_entry.py`.\n- It cannot be imported as a package, because the folder name `packaging` collides with the PyPI `packaging` library.\n- Tests load it with `importlib.util.spec_from_file_location(\"registry_listing_entry\", <repository root>/packaging/freeze/registry_listing_entry.py)`, `importlib.util.module_from_spec` and `spec.loader.exec_module`.\n- They run it as a child process with `sys.executable <path>`.\n\nclass RegistryListingEntry (no base class):\n- `def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None`. `registry` defaults to `Registry()` of `hscaffold.registry.registry`, and `logger` to `getLogger(__name__)`. It sets `self.registry` and `self.logger`.\n- `def listing(self) -> Dict[str, List[str]]`. It has one key per kind of `self.registry.kinds()`: the kind's `.value` (`language-pack`, `git-host`, `pm-tool`, `ai-tool`), mapped to `self.registry.names(kind)`, which is sorted and `[]` when the kind has no name. It imports no target. It raises `SERegistryDuplicateNameError` (of `hscaffold.registry.exceptions`) unchanged when two packages declare one name for one kind.\n- `def text(self) -> str`. It returns `json.dumps(self.listing(), sort_keys=True) + \"\\n\"`: one line, keys sorted, ending with exactly one newline.\n- `@staticmethod def main() -> None`. It configures the logs on stderr with `LogSetup(mask=SecretMask()).configure()`, writes `RegistryListingEntry().text()` to `sys.stdout` and returns, so the process exits 0.\n\nModule level holds only `from __future__ import annotations`, the grouped imports, the class and `if __name__ == \"__main__\": RegistryListingEntry.main()`.\n\nPrerequisites it uses, unchanged:\n- `hscaffold.registry.registry.Registry(contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None)`, with `kinds() -> List[RegistryKind]` and `names(kind: RegistryKind) -> List[str]`.\n- `hscaffold.registry.entry_point_scanner.EntryPointScanner(paths: Optional[List[str]] = None, logger: Optional[Logger] = None)`.\n- `hscaffold.models.registry.enums.RegistryKind(StrEnum)`, whose `.group` property returns `hscaffold.<value>s`.\n- `hscaffold.registry.exceptions.SERegistryDuplicateNameError`.\n- `hscaffold.terminal.log_setup.LogSetup(environment=None, mask=None, logger=None)` with `configure()`.\n- `hscaffold.terminal.secret_mask.SecretMask()`.\n\nTest helper: `tests.registry.throw_away_package.ThrowAwayPackage(site: Path, package: str, version: str = \"1.0.0\")`, with `declare(group: str, name: str, target: str) -> ThrowAwayPackage` and `install() -> None`.",
    "done_when": "`uv run pytest tests/packaging/freeze/test_registry_listing_entry.py` collects every test, and they fail only because `packaging/freeze/registry_listing_entry.py` does not exist yet. `uv run ruff check tests/packaging/freeze/test_registry_listing_entry.py`, `uv run ruff format --check` on the file and `uv run mypy tests/packaging/freeze/test_registry_listing_entry.py` pass, and so does `uv run pytest tests/conventions -n 2`.",
    "interface": "Module file `packaging/freeze/registry_listing_entry.py`.\n- It cannot be imported as a package, because the folder name `packaging` collides with the PyPI `packaging` library.\n- Tests load it with `importlib.util.spec_from_file_location(\"registry_listing_entry\", <repository root>/packaging/freeze/registry_listing_entry.py)`, `importlib.util.module_from_spec` and `spec.loader.exec_module`.\n- They run it as a child process with `sys.executable <path>`.\n\nclass RegistryListingEntry (no base class):\n- `def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None`. `registry` defaults to `Registry()` of `hscaffold.registry.registry`, and `logger` to `getLogger(__name__)`. It sets `self.registry` and `self.logger`.\n- `def listing(self) -> Dict[str, List[str]]`. It has one key per kind of `self.registry.kinds()`: the kind's `.value` (`language-pack`, `git-host`, `pm-tool`, `ai-tool`), mapped to `self.registry.names(kind)`, which is sorted and `[]` when the kind has no name. It imports no target. It raises `SERegistryDuplicateNameError` (of `hscaffold.registry.exceptions`) unchanged when two packages declare one name for one kind.\n- `def text(self) -> str`. It returns `json.dumps(self.listing(), sort_keys=True) + \"\\n\"`: one line, keys sorted, ending with exactly one newline.\n- `@staticmethod def main() -> None`. It configures the logs on stderr with `LogSetup(mask=SecretMask()).configure()`, writes `RegistryListingEntry().text()` to `sys.stdout` and returns, so the process exits 0.\n\nModule level holds only `from __future__ import annotations`, the grouped imports, the class and `if __name__ == \"__main__\": RegistryListingEntry.main()`.\n\nPrerequisites it uses, unchanged:\n- `hscaffold.registry.registry.Registry(contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None)`, with `kinds() -> List[RegistryKind]` and `names(kind: RegistryKind) -> List[str]`.\n- `hscaffold.registry.entry_point_scanner.EntryPointScanner(paths: Optional[List[str]] = None, logger: Optional[Logger] = None)`.\n- `hscaffold.models.registry.enums.RegistryKind(StrEnum)`, whose `.group` property returns `hscaffold.<value>s`.\n- `hscaffold.registry.exceptions.SERegistryDuplicateNameError`.\n- `hscaffold.terminal.log_setup.LogSetup(environment=None, mask=None, logger=None)` with `configure()`.\n- `hscaffold.terminal.secret_mask.SecretMask()`.\n\nTest helper: `tests.registry.throw_away_package.ThrowAwayPackage(site: Path, package: str, version: str = \"1.0.0\")`, with `declare(group: str, name: str, target: str) -> ThrowAwayPackage` and `install() -> None`.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the frozen binary, run with no Python on its path",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/freeze/test_frozen_binary.py"
    ],
    "brief": "Write the tests that run the frozen build. They run in the CI job `freeze` on Windows, macOS and Linux and are skipped everywhere else. They check four criteria of docs/tickets/T0.10/TICKET.md:\n1. The binary prints `--version` and exits 0 with no Python on its path.\n2. (Criterion 3.) Two runs give the same output.\n3. (Criterion 4.) The registry listing in the binary matches the Python package's registry.\n4. Nothing is written in the working folder.\n\nThe pages they apply:\n- REQ-T10-01 (docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md): criteria 2, 4 and 6, and its Tests section, which says to run the binary from a copy with a `PATH` that holds no Python, and to compare the frozen registry with the entry points `pyproject.toml` declares.\n- REQ-T01-03 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md).\n- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).\n- NFR-PLAT-02 (docs/specs/05-non-functional/platforms.md).\n- D17 (docs/specs/06-decisions/distribution/d17-install-channels.md).\n\nOne file, `tests/packaging/freeze/test_frozen_binary.py`, holds one class, `TestFrozenBinary`. There is no `__init__.py`. Model the style on `tests/commands/test_console_script.py`.\n\nSet-up:\n- A fixture reads `HSCAFFOLD_FROZEN_BUILD` and calls `pytest.skip` when it is unset.\n- The fixture resolves the path against the repository root, `Path(__file__).resolve().parents[3]`, and copies the folder with `shutil.copytree` into `tmp_path / \"build\"`.\n- Every run uses an empty working folder.\n- Build the environment from scratch, never from `os.environ`:\n  - `PATH` holds the copy's folder only;\n  - `NO_COLOR=1`, `TERM=dumb`, `COLUMNS=120`;\n  - `HOME`, and `USERPROFILE`, `SYSTEMROOT`, `TEMP` and `TMP` on Windows, copied only when `os.environ` has them;\n  - never `PYTHONPATH`, `PYTHONHOME` or `VIRTUAL_ENV`.\n- Executable names get `.exe` when `sys.platform == \"win32\"`.\n\nTests:\n- `shutil.which(\"python\", path=PATH)` and `shutil.which(\"python3\", path=PATH)` are `None` for the environment used.\n- `hscaffold --version` exits 0. Its stdout, with `\\r\\n` replaced by `\\n`, is exactly `f\"hscaffold {importlib.metadata.version('harness-scaffold')}\\n\"`, and stderr is empty.\n- `--version` run twice gives the same return code, stdout and stderr, and leaves the working folder empty.\n- `hscaffold --help` exits 0 and its stdout contains `Usage:`.\n- `hscaffold-registry-listing` exits 0, and `json.loads` of its stdout equals `{kind.value: Registry().names(kind) for kind in Registry().kinds()}`, computed in the test process.\n- The same listing equals, for each kind, the sorted names declared in `pyproject.toml` under `[project.entry-points.\"<kind.group>\"]`, read with `tomllib`. A missing table means `[]`.\n\nUse `subprocess.run([...], cwd=..., env=..., capture_output=True, timeout=60)`.\n\nInterface (the tests and the code meet on it): Build command, from the repository root, after `uv sync --locked --group freeze --no-editable`: `uv run --no-sync python packaging/freeze/freeze_setup.py`. It takes no command-line argument, because the script passes `script_args=[\"build_exe\"]` to `cx_Freeze.setup`. It writes the frozen build into `build/freeze/`.\n\nContents of the build folder:\n- Two executables at its top: `hscaffold` and `hscaffold-registry-listing`, or `hscaffold.exe` and `hscaffold-registry-listing.exe` when `sys.platform == \"win32\"`.\n- The bundled Python and its `lib/`.\n- The dist-info of the `harness-scaffold` distribution, so that `importlib.metadata` finds its version and its entry points in the frozen program.\n\nBehaviour of the frozen programs:\n- `hscaffold --version` prints `hscaffold <version>\\n` on stdout, where `<version>` is `importlib.metadata.version(\"harness-scaffold\")` of the installed package. It exits 0, leaves stderr empty and writes no file in its working folder.\n- `hscaffold --help` exits 0 and prints `Usage:`.\n- `hscaffold-registry-listing` prints one JSON line, `json.dumps(listing, sort_keys=True) + \"\\n\"`, and exits 0. Its keys are every `RegistryKind` value (`language-pack`, `git-host`, `pm-tool`, `ai-tool`), each mapped to the sorted list `Registry().names(kind)`.\n\nTest switch: the environment variable `HSCAFFOLD_FROZEN_BUILD` holds the path of the build folder, absolute or relative to the repository root. When it is unset, every test of `tests/packaging/freeze/test_frozen_binary.py` is skipped.\n\nRun conditions in the test:\n- The build folder is copied with `shutil.copytree` under `tmp_path`, and the programs run from the copy in an empty working folder.\n- The environment is built from scratch: `PATH` = the copy's folder only, `NO_COLOR=1`, `TERM=dumb`, `COLUMNS=120`, plus `HOME`, and `USERPROFILE`, `SYSTEMROOT`, `TEMP` and `TMP` on Windows, copied when set. There is no `PYTHONPATH`, `PYTHONHOME` or `VIRTUAL_ENV`.\n\nModule `packaging/freeze/freeze_setup.py`:\n- class `FreezeSetup` (no base class), with `BUILD_FOLDER: ClassVar[str] = \"build/freeze\"`.\n- `def __init__(self, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None`. `root` defaults to `Path(__file__).resolve().parents[2]`.\n- `def freeze(self) -> None`. It calls `cx_Freeze.setup` with `script_args=[\"build_exe\"]`, two `cx_Freeze.Executable`s and the `build_exe` options, and lets cx_Freeze's errors propagate. The two executables are `packaging/freeze/hscaffold_entry.py` with `target_name=\"hscaffold\"`, and `packaging/freeze/registry_listing_entry.py` with `target_name=\"hscaffold-registry-listing\"`.\n- Module level holds only the imports, the class and `if __name__ == \"__main__\": FreezeSetup().freeze()`.\n\nModule `packaging/freeze/hscaffold_entry.py`: it imports `HscaffoldCommand` from `hscaffold.commands.hscaffold_command` and calls `HscaffoldCommand.main()` under `if __name__ == \"__main__\":`. It has no class.\n\nPrerequisites used, unchanged:\n- `hscaffold.commands.hscaffold_command.HscaffoldCommand`, with `@staticmethod main() -> None`.\n- `hscaffold.registry.registry.Registry()`, with `kinds() -> List[RegistryKind]` and `names(kind: RegistryKind) -> List[str]`.\n- `hscaffold.models.registry.enums.RegistryKind`, whose `.group` property returns `hscaffold.<value>s`.",
    "done_when": "With `HSCAFFOLD_FROZEN_BUILD` unset, `uv run pytest tests/packaging/freeze/test_frozen_binary.py` collects every test and reports them all skipped. `uv run ruff check`, `uv run ruff format --check` and `uv run mypy` pass on the file, and so does `uv run pytest tests/conventions -n 2`.",
    "interface": "Build command, from the repository root, after `uv sync --locked --group freeze --no-editable`: `uv run --no-sync python packaging/freeze/freeze_setup.py`. It takes no command-line argument, because the script passes `script_args=[\"build_exe\"]` to `cx_Freeze.setup`. It writes the frozen build into `build/freeze/`.\n\nContents of the build folder:\n- Two executables at its top: `hscaffold` and `hscaffold-registry-listing`, or `hscaffold.exe` and `hscaffold-registry-listing.exe` when `sys.platform == \"win32\"`.\n- The bundled Python and its `lib/`.\n- The dist-info of the `harness-scaffold` distribution, so that `importlib.metadata` finds its version and its entry points in the frozen program.\n\nBehaviour of the frozen programs:\n- `hscaffold --version` prints `hscaffold <version>\\n` on stdout, where `<version>` is `importlib.metadata.version(\"harness-scaffold\")` of the installed package. It exits 0, leaves stderr empty and writes no file in its working folder.\n- `hscaffold --help` exits 0 and prints `Usage:`.\n- `hscaffold-registry-listing` prints one JSON line, `json.dumps(listing, sort_keys=True) + \"\\n\"`, and exits 0. Its keys are every `RegistryKind` value (`language-pack`, `git-host`, `pm-tool`, `ai-tool`), each mapped to the sorted list `Registry().names(kind)`.\n\nTest switch: the environment variable `HSCAFFOLD_FROZEN_BUILD` holds the path of the build folder, absolute or relative to the repository root. When it is unset, every test of `tests/packaging/freeze/test_frozen_binary.py` is skipped.\n\nRun conditions in the test:\n- The build folder is copied with `shutil.copytree` under `tmp_path`, and the programs run from the copy in an empty working folder.\n- The environment is built from scratch: `PATH` = the copy's folder only, `NO_COLOR=1`, `TERM=dumb`, `COLUMNS=120`, plus `HOME`, and `USERPROFILE`, `SYSTEMROOT`, `TEMP` and `TMP` on Windows, copied when set. There is no `PYTHONPATH`, `PYTHONHOME` or `VIRTUAL_ENV`.\n\nModule `packaging/freeze/freeze_setup.py`:\n- class `FreezeSetup` (no base class), with `BUILD_FOLDER: ClassVar[str] = \"build/freeze\"`.\n- `def __init__(self, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None`. `root` defaults to `Path(__file__).resolve().parents[2]`.\n- `def freeze(self) -> None`. It calls `cx_Freeze.setup` with `script_args=[\"build_exe\"]`, two `cx_Freeze.Executable`s and the `build_exe` options, and lets cx_Freeze's errors propagate. The two executables are `packaging/freeze/hscaffold_entry.py` with `target_name=\"hscaffold\"`, and `packaging/freeze/registry_listing_entry.py` with `target_name=\"hscaffold-registry-listing\"`.\n- Module level holds only the imports, the class and `if __name__ == \"__main__\": FreezeSetup().freeze()`.\n\nModule `packaging/freeze/hscaffold_entry.py`: it imports `HscaffoldCommand` from `hscaffold.commands.hscaffold_command` and calls `HscaffoldCommand.main()` under `if __name__ == \"__main__\":`. It has no class.\n\nPrerequisites used, unchanged:\n- `hscaffold.commands.hscaffold_command.HscaffoldCommand`, with `@staticmethod main() -> None`.\n- `hscaffold.registry.registry.Registry()`, with `kinds() -> List[RegistryKind]` and `names(kind: RegistryKind) -> List[str]`.\n- `hscaffold.models.registry.enums.RegistryKind`, whose `.group` property returns `hscaffold.<value>s`.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the CI freeze job",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/freeze/test_freeze_job.py"
    ],
    "brief": "Write the tests that pin the CI job `freeze` of `.github/workflows/ci.yml`. They check criteria 1 and 2 of docs/tickets/T0.10/TICKET.md:\n1. A job on Windows, macOS and Linux runners freezes `hscaffold` and runs the built binary.\n2. The build artefact is uploaded when the job ends.\n\nThe pages they apply:\n- REQ-T10-01 (docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), Tests section: a CI job on a Windows, a macOS and a Linux runner.\n- D17 (docs/specs/06-decisions/distribution/d17-install-channels.md).\n- The repository layout (docs/specs/03-technical/repository-layout.md): `.github/workflows/` and `packaging/`.\n\nOne file, `tests/packaging/freeze/test_freeze_job.py`, holds one class, `TestFreezeJob`. There is no `__init__.py`. Read the workflow with `yaml.safe_load`, from the path `Path(__file__).resolve().parents[3] / \".github/workflows/ci.yml\"` opened with `encoding=\"utf-8\"`.\n\nCheck every fact of the interface:\n- the job id and its `runs-on`;\n- `strategy.fail-fast` is `False`, and `strategy.matrix.os` is exactly the three runners;\n- the setup-uv step's `python-version` is \"3.11\";\n- the `Install`, `Freeze`, `Binary` and `Upload` steps, found by `name`, with their `run`, `env`, `id`, `uses`, `if` and `with` values;\n- the order of the steps: Install, then Freeze, then Binary, then Upload;\n- the jobs `checks` and `harness` are still present.\n\nAssert each fact in a test named as a sentence, and use parametrize where facts share a behaviour.\n\nInterface (the tests and the code meet on it): The file `.github/workflows/ci.yml` gains one job, id `freeze`. The jobs `checks` and `harness` stay unchanged.\n\nThe job's keys:\n- `name: Freeze · ${{ matrix.os }}` and `runs-on: ${{ matrix.os }}`;\n- `timeout-minutes: 30`;\n- `strategy.fail-fast: false`, and `strategy.matrix.os` exactly `[ubuntu-latest, macos-latest, windows-latest]`.\n\nIts steps, in this order:\n1. `uses: actions/checkout@v5`.\n2. `uses: astral-sh/setup-uv@v6` with `with.python-version: \"3.11\"` and `with.enable-cache: true`.\n3. `name: Install`, with `run: uv sync --locked --group freeze --no-editable`.\n4. `name: Freeze`, with `id: freeze` and `run: uv run --no-sync python packaging/freeze/freeze_setup.py`. This writes `build/freeze/`.\n5. `name: Binary`, with `env.HSCAFFOLD_FROZEN_BUILD: build/freeze` and `run: uv run --no-sync pytest tests/packaging/freeze`.\n6. `name: Upload`, with `uses: actions/upload-artifact@v4`, `if: always() && steps.freeze.outcome == 'success'`, `with.name: hscaffold-${{ runner.os }}-${{ runner.arch }}`, `with.path: build/freeze` and `with.if-no-files-found: error`.\n\nPython reading in the tests: `yaml.safe_load` of the file opened with `encoding=\"utf-8\"`. Steps are found by their `name`, or by `uses` for the first two.",
    "done_when": "`uv run pytest tests/packaging/freeze/test_freeze_job.py` collects every test, and the tests about the `freeze` job fail because it does not exist yet. `uv run ruff check`, `uv run ruff format --check` and `uv run mypy` pass on the file, and so does `uv run pytest tests/conventions -n 2`.",
    "interface": "The file `.github/workflows/ci.yml` gains one job, id `freeze`. The jobs `checks` and `harness` stay unchanged.\n\nThe job's keys:\n- `name: Freeze · ${{ matrix.os }}` and `runs-on: ${{ matrix.os }}`;\n- `timeout-minutes: 30`;\n- `strategy.fail-fast: false`, and `strategy.matrix.os` exactly `[ubuntu-latest, macos-latest, windows-latest]`.\n\nIts steps, in this order:\n1. `uses: actions/checkout@v5`.\n2. `uses: astral-sh/setup-uv@v6` with `with.python-version: \"3.11\"` and `with.enable-cache: true`.\n3. `name: Install`, with `run: uv sync --locked --group freeze --no-editable`.\n4. `name: Freeze`, with `id: freeze` and `run: uv run --no-sync python packaging/freeze/freeze_setup.py`. This writes `build/freeze/`.\n5. `name: Binary`, with `env.HSCAFFOLD_FROZEN_BUILD: build/freeze` and `run: uv run --no-sync pytest tests/packaging/freeze`.\n6. `name: Upload`, with `uses: actions/upload-artifact@v4`, `if: always() && steps.freeze.outcome == 'success'`, `with.name: hscaffold-${{ runner.os }}-${{ runner.arch }}`, `with.path: build/freeze` and `with.if-no-files-found: error`.\n\nPython reading in the tests: `yaml.safe_load` of the file opened with `encoding=\"utf-8\"`. Steps are found by their `name`, or by `uses` for the first two.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the freeze dependency group",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/freeze/test_freeze_group.py"
    ],
    "brief": "Write the tests that pin how cx_Freeze is installed: in its own uv dependency group, `freeze`, locked in `uv.lock`, and not installed by the default `uv sync` that the main CI matrix runs.\n\nThe pages they apply:\n- D17 (docs/specs/06-decisions/distribution/d17-install-channels.md), which chooses cx_Freeze binaries.\n- REQ-T10-01 (docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md).\n- docs/tickets/T0.10/TICKET.md, \"What it delivers\", first bullet.\n\nOne file, `tests/packaging/freeze/test_freeze_group.py`, holds one class, `TestFreezeGroup`. There is no `__init__.py`. Read `pyproject.toml` and `uv.lock` at the repository root, `Path(__file__).resolve().parents[3]`, with `tomllib`, opened in binary mode.\n\nCases:\n- `[dependency-groups]` has a `freeze` list, and one of its requirements names cx_Freeze. Compare the name lower-cased, with `_` replaced by `-`, against `cx-freeze`.\n- `freeze` is not among `[tool.uv].default-groups` when that key exists.\n- The `dev` group no longer holds cx_Freeze.\n- `uv.lock` has a `[[package]]` named `cx-freeze`.\n- The `[project].dependencies` do not hold cx_Freeze, so the PyPI package stays free of it.\n\nInterface (the tests and the code meet on it): `pyproject.toml`:\n- `[dependency-groups]` gains `freeze = [\"cx-freeze>=7.2\"]`. The requirement's name, lower-cased with `_` replaced by `-`, is `cx-freeze`.\n- `freeze` is not added to `[tool.uv].default-groups`, so the main CI's `uv sync --locked` does not install it.\n- Neither the `dev` group nor `[project].dependencies` holds cx_Freeze.\n\n`uv.lock`: it is regenerated with `uv lock`, holds a `[[package]]` with `name = \"cx-freeze\"`, and `uv lock --check` passes.\n\nThe group is installed with `uv sync --locked --group freeze --no-editable`, and the build runs with `uv run --no-sync python packaging/freeze/freeze_setup.py`.\n\nPython reading in the tests: `tomllib.load` of each file opened in binary mode, from the repository root `Path(__file__).resolve().parents[3]`.",
    "done_when": "`uv run pytest tests/packaging/freeze/test_freeze_group.py` collects every test, and the tests about the group fail because it does not exist yet. `uv run ruff check`, `uv run ruff format --check` and `uv run mypy` pass on the file, and so does `uv run pytest tests/conventions -n 2`.",
    "interface": "`pyproject.toml`:\n- `[dependency-groups]` gains `freeze = [\"cx-freeze>=7.2\"]`. The requirement's name, lower-cased with `_` replaced by `-`, is `cx-freeze`.\n- `freeze` is not added to `[tool.uv].default-groups`, so the main CI's `uv sync --locked` does not install it.\n- Neither the `dev` group nor `[project].dependencies` holds cx_Freeze.\n\n`uv.lock`: it is regenerated with `uv lock`, holds a `[[package]]` with `name = \"cx-freeze\"`, and `uv lock --check` passes.\n\nThe group is installed with `uv sync --locked --group freeze --no-editable`, and the build runs with `uv run --no-sync python packaging/freeze/freeze_setup.py`.\n\nPython reading in the tests: `tomllib.load` of each file opened in binary mode, from the repository root `Path(__file__).resolve().parents[3]`.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Add the freeze dependency group and relock",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "pyproject.toml",
      "uv.lock"
    ],
    "brief": "Add cx_Freeze to a dependency group of its own, so that the CI job `freeze` can build the binary and the main matrix never installs it.\n\nThe pages it applies:\n- D17 (docs/specs/06-decisions/distribution/d17-install-channels.md): cx_Freeze binaries.\n- REQ-T10-01 (docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md).\n- The repository layout (docs/specs/03-technical/repository-layout.md): `pyproject.toml` and `uv.lock`.\n\nSteps:\n1. In `pyproject.toml`, add `freeze = [\"cx-freeze>=7.2\"]` under `[dependency-groups]`. Keep `dev` as it is, and do not add `default-groups`.\n2. Run `uv lock` to regenerate `uv.lock`.\n3. The lock must resolve for `requires-python = \">=3.11\"`. If cx_Freeze cannot lock on some Python, add a marker or adjust the lower bound, and say why in your report.\n4. Do not touch any other section of `pyproject.toml`.\n\nInterface (the tests and the code meet on it): `pyproject.toml`:\n- `[dependency-groups]` gains `freeze = [\"cx-freeze>=7.2\"]`. The requirement's name, lower-cased with `_` replaced by `-`, is `cx-freeze`.\n- `freeze` is not added to `[tool.uv].default-groups`, so the main CI's `uv sync --locked` does not install it.\n- Neither the `dev` group nor `[project].dependencies` holds cx_Freeze.\n\n`uv.lock`: it is regenerated with `uv lock`, holds a `[[package]]` with `name = \"cx-freeze\"`, and `uv lock --check` passes.\n\nThe group is installed with `uv sync --locked --group freeze --no-editable`, and the build runs with `uv run --no-sync python packaging/freeze/freeze_setup.py`.\n\nPython reading in the tests: `tomllib.load` of each file opened in binary mode, from the repository root `Path(__file__).resolve().parents[3]`.",
    "done_when": "`uv lock --check`, `uv sync --locked` and `uv run pytest tests/packaging/freeze/test_freeze_group.py` pass, and `uv sync --locked --group freeze` installs cx_Freeze on Linux.",
    "interface": "`pyproject.toml`:\n- `[dependency-groups]` gains `freeze = [\"cx-freeze>=7.2\"]`. The requirement's name, lower-cased with `_` replaced by `-`, is `cx-freeze`.\n- `freeze` is not added to `[tool.uv].default-groups`, so the main CI's `uv sync --locked` does not install it.\n- Neither the `dev` group nor `[project].dependencies` holds cx_Freeze.\n\n`uv.lock`: it is regenerated with `uv lock`, holds a `[[package]]` with `name = \"cx-freeze\"`, and `uv lock --check` passes.\n\nThe group is installed with `uv sync --locked --group freeze --no-editable`, and the build runs with `uv run --no-sync python packaging/freeze/freeze_setup.py`.\n\nPython reading in the tests: `tomllib.load` of each file opened in binary mode, from the repository root `Path(__file__).resolve().parents[3]`.",
    "wave": 2
  },
  {
    "id": "K06",
    "title": "Registry listing entry script for the frozen build",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "packaging/freeze/registry_listing_entry.py"
    ],
    "brief": "Write `packaging/freeze/registry_listing_entry.py`. cx_Freeze freezes it as a second program, `hscaffold-registry-listing`, beside `hscaffold`, so that CI can check that the frozen registry finds what the Python package's registry finds. No `hscaffold` command lists the registry yet, and the specifications name none, so this ticket adds no command to `src/`.\n\nThe pages it applies:\n- REQ-T10-01 (docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), criterion 4 and its Tests section.\n- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).\n- The P0 risk row (docs/specs/00-vision/roadmap/phases/01-p0-foundations.md#risks).\n- docs/tickets/T0.10/TICKET.md, criterion 4.\n\nFollow AGENT.md, although `tests/conventions/` does not scan `packaging/`:\n- `from __future__ import annotations` first, then the grouped import comments;\n- one class, with Google docstrings on the class and every method, and the two banners;\n- `List`, `Dict` and `Optional` from `typing`, and no `Any` or `object`;\n- the logger as the last argument, lazy log calls, and a DEBUG or INFO log in `listing` and `main`;\n- no `print`: write to `sys.stdout`;\n- British English, and no em dash.\n\nThe only module-level code is the `if __name__ == \"__main__\":` block, as in the harness's command files. Do not name the file `hscaffold.py`, and never import the folder as `packaging.*`: the PyPI `packaging` library would shadow it.\n\nInterface (the tests and the code meet on it): Module file `packaging/freeze/registry_listing_entry.py`.\n- It cannot be imported as a package, because the folder name `packaging` collides with the PyPI `packaging` library.\n- Tests load it with `importlib.util.spec_from_file_location(\"registry_listing_entry\", <repository root>/packaging/freeze/registry_listing_entry.py)`, `importlib.util.module_from_spec` and `spec.loader.exec_module`.\n- They run it as a child process with `sys.executable <path>`.\n\nclass RegistryListingEntry (no base class):\n- `def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None`. `registry` defaults to `Registry()` of `hscaffold.registry.registry`, and `logger` to `getLogger(__name__)`. It sets `self.registry` and `self.logger`.\n- `def listing(self) -> Dict[str, List[str]]`. It has one key per kind of `self.registry.kinds()`: the kind's `.value` (`language-pack`, `git-host`, `pm-tool`, `ai-tool`), mapped to `self.registry.names(kind)`, which is sorted and `[]` when the kind has no name. It imports no target. It raises `SERegistryDuplicateNameError` (of `hscaffold.registry.exceptions`) unchanged when two packages declare one name for one kind.\n- `def text(self) -> str`. It returns `json.dumps(self.listing(), sort_keys=True) + \"\\n\"`: one line, keys sorted, ending with exactly one newline.\n- `@staticmethod def main() -> None`. It configures the logs on stderr with `LogSetup(mask=SecretMask()).configure()`, writes `RegistryListingEntry().text()` to `sys.stdout` and returns, so the process exits 0.\n\nModule level holds only `from __future__ import annotations`, the grouped imports, the class and `if __name__ == \"__main__\": RegistryListingEntry.main()`.\n\nPrerequisites it uses, unchanged:\n- `hscaffold.registry.registry.Registry(contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None)`, with `kinds() -> List[RegistryKind]` and `names(kind: RegistryKind) -> List[str]`.\n- `hscaffold.registry.entry_point_scanner.EntryPointScanner(paths: Optional[List[str]] = None, logger: Optional[Logger] = None)`.\n- `hscaffold.models.registry.enums.RegistryKind(StrEnum)`, whose `.group` property returns `hscaffold.<value>s`.\n- `hscaffold.registry.exceptions.SERegistryDuplicateNameError`.\n- `hscaffold.terminal.log_setup.LogSetup(environment=None, mask=None, logger=None)` with `configure()`.\n- `hscaffold.terminal.secret_mask.SecretMask()`.\n\nTest helper: `tests.registry.throw_away_package.ThrowAwayPackage(site: Path, package: str, version: str = \"1.0.0\")`, with `declare(group: str, name: str, target: str) -> ThrowAwayPackage` and `install() -> None`.",
    "done_when": "`uv run pytest tests/packaging/freeze/test_registry_listing_entry.py` passes. `uv run ruff check packaging/freeze/registry_listing_entry.py`, `uv run ruff format --check packaging/freeze/registry_listing_entry.py` and `uv run mypy packaging/freeze/registry_listing_entry.py` pass. `uv run python packaging/freeze/registry_listing_entry.py` prints one JSON line with the four kinds.",
    "interface": "Module file `packaging/freeze/registry_listing_entry.py`.\n- It cannot be imported as a package, because the folder name `packaging` collides with the PyPI `packaging` library.\n- Tests load it with `importlib.util.spec_from_file_location(\"registry_listing_entry\", <repository root>/packaging/freeze/registry_listing_entry.py)`, `importlib.util.module_from_spec` and `spec.loader.exec_module`.\n- They run it as a child process with `sys.executable <path>`.\n\nclass RegistryListingEntry (no base class):\n- `def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None`. `registry` defaults to `Registry()` of `hscaffold.registry.registry`, and `logger` to `getLogger(__name__)`. It sets `self.registry` and `self.logger`.\n- `def listing(self) -> Dict[str, List[str]]`. It has one key per kind of `self.registry.kinds()`: the kind's `.value` (`language-pack`, `git-host`, `pm-tool`, `ai-tool`), mapped to `self.registry.names(kind)`, which is sorted and `[]` when the kind has no name. It imports no target. It raises `SERegistryDuplicateNameError` (of `hscaffold.registry.exceptions`) unchanged when two packages declare one name for one kind.\n- `def text(self) -> str`. It returns `json.dumps(self.listing(), sort_keys=True) + \"\\n\"`: one line, keys sorted, ending with exactly one newline.\n- `@staticmethod def main() -> None`. It configures the logs on stderr with `LogSetup(mask=SecretMask()).configure()`, writes `RegistryListingEntry().text()` to `sys.stdout` and returns, so the process exits 0.\n\nModule level holds only `from __future__ import annotations`, the grouped imports, the class and `if __name__ == \"__main__\": RegistryListingEntry.main()`.\n\nPrerequisites it uses, unchanged:\n- `hscaffold.registry.registry.Registry(contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None)`, with `kinds() -> List[RegistryKind]` and `names(kind: RegistryKind) -> List[str]`.\n- `hscaffold.registry.entry_point_scanner.EntryPointScanner(paths: Optional[List[str]] = None, logger: Optional[Logger] = None)`.\n- `hscaffold.models.registry.enums.RegistryKind(StrEnum)`, whose `.group` property returns `hscaffold.<value>s`.\n- `hscaffold.registry.exceptions.SERegistryDuplicateNameError`.\n- `hscaffold.terminal.log_setup.LogSetup(environment=None, mask=None, logger=None)` with `configure()`.\n- `hscaffold.terminal.secret_mask.SecretMask()`.\n\nTest helper: `tests.registry.throw_away_package.ThrowAwayPackage(site: Path, package: str, version: str = \"1.0.0\")`, with `declare(group: str, name: str, target: str) -> ThrowAwayPackage` and `install() -> None`.",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "CI job that freezes, tests and uploads on three systems",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      ".github/workflows/ci.yml"
    ],
    "brief": "Add the job `freeze` to `.github/workflows/ci.yml`. On each of the Windows, macOS and Linux runners, it:\n- installs the `freeze` group;\n- freezes `hscaffold` with `packaging/freeze/freeze_setup.py`;\n- runs `tests/packaging/freeze` with `HSCAFFOLD_FROZEN_BUILD=build/freeze`, so the frozen binary runs from a copy with no Python on its `PATH`;\n- uploads `build/freeze` as the build artefact, even when the binary's tests fail.\n\nThe pages it applies:\n- REQ-T10-01 (docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), Tests section.\n- D17 (docs/specs/06-decisions/distribution/d17-install-channels.md).\n- NFR-PLAT-02 (docs/specs/05-non-functional/platforms.md).\n- The repository layout (docs/specs/03-technical/repository-layout.md): `.github/workflows/`.\n- docs/tickets/T0.10/TICKET.md, criteria 1 and 2.\n\nRules for the edit:\n- Put it in `ci.yml`, not in a workflow of its own. `automerge.yml` is triggered only by the `CI` and `gitflow` workflows, so a separate workflow could leave a pull request waiting.\n- Keep the jobs `checks` and `harness` unchanged.\n- Update the header comment of `ci.yml` to name the new job, in plain British English with no em dash.\n- The main matrix keeps running `pytest` on all of `tests/`. The frozen-binary tests skip themselves there, because `HSCAFFOLD_FROZEN_BUILD` is unset.\n\nInterface (the tests and the code meet on it): The file `.github/workflows/ci.yml` gains one job, id `freeze`. The jobs `checks` and `harness` stay unchanged.\n\nThe job's keys:\n- `name: Freeze · ${{ matrix.os }}` and `runs-on: ${{ matrix.os }}`;\n- `timeout-minutes: 30`;\n- `strategy.fail-fast: false`, and `strategy.matrix.os` exactly `[ubuntu-latest, macos-latest, windows-latest]`.\n\nIts steps, in this order:\n1. `uses: actions/checkout@v5`.\n2. `uses: astral-sh/setup-uv@v6` with `with.python-version: \"3.11\"` and `with.enable-cache: true`.\n3. `name: Install`, with `run: uv sync --locked --group freeze --no-editable`.\n4. `name: Freeze`, with `id: freeze` and `run: uv run --no-sync python packaging/freeze/freeze_setup.py`. This writes `build/freeze/`.\n5. `name: Binary`, with `env.HSCAFFOLD_FROZEN_BUILD: build/freeze` and `run: uv run --no-sync pytest tests/packaging/freeze`.\n6. `name: Upload`, with `uses: actions/upload-artifact@v4`, `if: always() && steps.freeze.outcome == 'success'`, `with.name: hscaffold-${{ runner.os }}-${{ runner.arch }}`, `with.path: build/freeze` and `with.if-no-files-found: error`.\n\nPython reading in the tests: `yaml.safe_load` of the file opened with `encoding=\"utf-8\"`. Steps are found by their `name`, or by `uses` for the first two.",
    "done_when": "`uv run pytest tests/packaging/freeze/test_freeze_job.py` passes, `python3 -c \"import yaml,sys; yaml.safe_load(open('.github/workflows/ci.yml', encoding='utf-8'))\"` succeeds, and the `checks` and `harness` jobs are byte-for-byte unchanged.",
    "interface": "The file `.github/workflows/ci.yml` gains one job, id `freeze`. The jobs `checks` and `harness` stay unchanged.\n\nThe job's keys:\n- `name: Freeze · ${{ matrix.os }}` and `runs-on: ${{ matrix.os }}`;\n- `timeout-minutes: 30`;\n- `strategy.fail-fast: false`, and `strategy.matrix.os` exactly `[ubuntu-latest, macos-latest, windows-latest]`.\n\nIts steps, in this order:\n1. `uses: actions/checkout@v5`.\n2. `uses: astral-sh/setup-uv@v6` with `with.python-version: \"3.11\"` and `with.enable-cache: true`.\n3. `name: Install`, with `run: uv sync --locked --group freeze --no-editable`.\n4. `name: Freeze`, with `id: freeze` and `run: uv run --no-sync python packaging/freeze/freeze_setup.py`. This writes `build/freeze/`.\n5. `name: Binary`, with `env.HSCAFFOLD_FROZEN_BUILD: build/freeze` and `run: uv run --no-sync pytest tests/packaging/freeze`.\n6. `name: Upload`, with `uses: actions/upload-artifact@v4`, `if: always() && steps.freeze.outcome == 'success'`, `with.name: hscaffold-${{ runner.os }}-${{ runner.arch }}`, `with.path: build/freeze` and `with.if-no-files-found: error`.\n\nPython reading in the tests: `yaml.safe_load` of the file opened with `encoding=\"utf-8\"`. Steps are found by their `name`, or by `uses` for the first two.",
    "wave": 2
  },
  {
    "id": "K07",
    "title": "cx_Freeze set-up and the hscaffold entry script",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K05",
      "K06"
    ],
    "files": [
      "packaging/freeze/freeze_setup.py",
      "packaging/freeze/hscaffold_entry.py"
    ],
    "brief": "Write the cx_Freeze set-up that freezes `hscaffold` into a build that needs no Python. It also freezes the registry listing program of `packaging/freeze/registry_listing_entry.py`, which is already written.\n\nThe pages it applies:\n- REQ-T10-01 (docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md): criteria 2, 4 and 6.\n- D17 (docs/specs/06-decisions/distribution/d17-install-channels.md).\n- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).\n- The repository layout (docs/specs/03-technical/repository-layout.md): `packaging/` holds the cx_Freeze set-up.\n- The P0 risk row (docs/specs/00-vision/roadmap/phases/01-p0-foundations.md#risks): cx_Freeze can miss modules loaded through entry points.\n- NFR-PLAT-02 (docs/specs/05-non-functional/platforms.md).\n- docs/tickets/T0.10/TICKET.md: criteria 1, 3 and 4.\n\nFiles:\n- `packaging/freeze/hscaffold_entry.py`. Never name it `hscaffold.py`: it would shadow the package.\n- `packaging/freeze/freeze_setup.py`, with class `FreezeSetup`. Follow AGENT.md: docstrings, banners, typing with no `Any`, the logger as the last argument, and lazy logs. Type the options as precise `Dict[str, Union[...]]` values.\n\nWhat the freeze must do:\n- Include the whole `hscaffold` package in `packages`, since registry targets and Typer load modules dynamically.\n- Include the `harness-scaffold` dist-info, so that `importlib.metadata.version(\"harness-scaffold\")` and the entry points work in the frozen program. The job installs with `--no-editable`, so cx_Freeze can map the package to its distribution. If it still does not copy the metadata, add the dist-info folder through `include_files`, found with `importlib.metadata.distribution(\"harness-scaffold\")`.\n- Write to `build/freeze/` under the repository root, and add no Python launcher to that folder.\n- If cx_Freeze does not run the script as `__main__`, so that the `if __name__ == \"__main__\":` guard does not fire, use the form cx_Freeze runs, and say so in your report.\n\nCheck on Linux:\n- `uv sync --locked --group freeze --no-editable`\n- `uv run --no-sync python packaging/freeze/freeze_setup.py`\n- `HSCAFFOLD_FROZEN_BUILD=build/freeze uv run --no-sync pytest tests/packaging/freeze/test_frozen_binary.py`\n\nThen clean up (TKT-27): remove `build/freeze` and `build/` when it is empty, and run `uv sync --locked` to bring back the editable install. Do not change `pyproject.toml`, `uv.lock` or `.github/`.\n\nInterface (the tests and the code meet on it): Build command, from the repository root, after `uv sync --locked --group freeze --no-editable`: `uv run --no-sync python packaging/freeze/freeze_setup.py`. It takes no command-line argument, because the script passes `script_args=[\"build_exe\"]` to `cx_Freeze.setup`. It writes the frozen build into `build/freeze/`.\n\nContents of the build folder:\n- Two executables at its top: `hscaffold` and `hscaffold-registry-listing`, or `hscaffold.exe` and `hscaffold-registry-listing.exe` when `sys.platform == \"win32\"`.\n- The bundled Python and its `lib/`.\n- The dist-info of the `harness-scaffold` distribution, so that `importlib.metadata` finds its version and its entry points in the frozen program.\n\nBehaviour of the frozen programs:\n- `hscaffold --version` prints `hscaffold <version>\\n` on stdout, where `<version>` is `importlib.metadata.version(\"harness-scaffold\")` of the installed package. It exits 0, leaves stderr empty and writes no file in its working folder.\n- `hscaffold --help` exits 0 and prints `Usage:`.\n- `hscaffold-registry-listing` prints one JSON line, `json.dumps(listing, sort_keys=True) + \"\\n\"`, and exits 0. Its keys are every `RegistryKind` value (`language-pack`, `git-host`, `pm-tool`, `ai-tool`), each mapped to the sorted list `Registry().names(kind)`.\n\nTest switch: the environment variable `HSCAFFOLD_FROZEN_BUILD` holds the path of the build folder, absolute or relative to the repository root. When it is unset, every test of `tests/packaging/freeze/test_frozen_binary.py` is skipped.\n\nRun conditions in the test:\n- The build folder is copied with `shutil.copytree` under `tmp_path`, and the programs run from the copy in an empty working folder.\n- The environment is built from scratch: `PATH` = the copy's folder only, `NO_COLOR=1`, `TERM=dumb`, `COLUMNS=120`, plus `HOME`, and `USERPROFILE`, `SYSTEMROOT`, `TEMP` and `TMP` on Windows, copied when set. There is no `PYTHONPATH`, `PYTHONHOME` or `VIRTUAL_ENV`.\n\nModule `packaging/freeze/freeze_setup.py`:\n- class `FreezeSetup` (no base class), with `BUILD_FOLDER: ClassVar[str] = \"build/freeze\"`.\n- `def __init__(self, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None`. `root` defaults to `Path(__file__).resolve().parents[2]`.\n- `def freeze(self) -> None`. It calls `cx_Freeze.setup` with `script_args=[\"build_exe\"]`, two `cx_Freeze.Executable`s and the `build_exe` options, and lets cx_Freeze's errors propagate. The two executables are `packaging/freeze/hscaffold_entry.py` with `target_name=\"hscaffold\"`, and `packaging/freeze/registry_listing_entry.py` with `target_name=\"hscaffold-registry-listing\"`.\n- Module level holds only the imports, the class and `if __name__ == \"__main__\": FreezeSetup().freeze()`.\n\nModule `packaging/freeze/hscaffold_entry.py`: it imports `HscaffoldCommand` from `hscaffold.commands.hscaffold_command` and calls `HscaffoldCommand.main()` under `if __name__ == \"__main__\":`. It has no class.\n\nPrerequisites used, unchanged:\n- `hscaffold.commands.hscaffold_command.HscaffoldCommand`, with `@staticmethod main() -> None`.\n- `hscaffold.registry.registry.Registry()`, with `kinds() -> List[RegistryKind]` and `names(kind: RegistryKind) -> List[str]`.\n- `hscaffold.models.registry.enums.RegistryKind`, whose `.group` property returns `hscaffold.<value>s`.",
    "done_when": "On Linux, `uv sync --locked --group freeze --no-editable && uv run --no-sync python packaging/freeze/freeze_setup.py && HSCAFFOLD_FROZEN_BUILD=build/freeze uv run --no-sync pytest tests/packaging/freeze/test_frozen_binary.py` passes with no test skipped. `uv run ruff check packaging/freeze`, `uv run ruff format --check packaging/freeze` and `uv run mypy packaging/freeze/freeze_setup.py packaging/freeze/hscaffold_entry.py` pass. `build/freeze` is removed afterwards, and `uv sync --locked` has been run again.",
    "interface": "Build command, from the repository root, after `uv sync --locked --group freeze --no-editable`: `uv run --no-sync python packaging/freeze/freeze_setup.py`. It takes no command-line argument, because the script passes `script_args=[\"build_exe\"]` to `cx_Freeze.setup`. It writes the frozen build into `build/freeze/`.\n\nContents of the build folder:\n- Two executables at its top: `hscaffold` and `hscaffold-registry-listing`, or `hscaffold.exe` and `hscaffold-registry-listing.exe` when `sys.platform == \"win32\"`.\n- The bundled Python and its `lib/`.\n- The dist-info of the `harness-scaffold` distribution, so that `importlib.metadata` finds its version and its entry points in the frozen program.\n\nBehaviour of the frozen programs:\n- `hscaffold --version` prints `hscaffold <version>\\n` on stdout, where `<version>` is `importlib.metadata.version(\"harness-scaffold\")` of the installed package. It exits 0, leaves stderr empty and writes no file in its working folder.\n- `hscaffold --help` exits 0 and prints `Usage:`.\n- `hscaffold-registry-listing` prints one JSON line, `json.dumps(listing, sort_keys=True) + \"\\n\"`, and exits 0. Its keys are every `RegistryKind` value (`language-pack`, `git-host`, `pm-tool`, `ai-tool`), each mapped to the sorted list `Registry().names(kind)`.\n\nTest switch: the environment variable `HSCAFFOLD_FROZEN_BUILD` holds the path of the build folder, absolute or relative to the repository root. When it is unset, every test of `tests/packaging/freeze/test_frozen_binary.py` is skipped.\n\nRun conditions in the test:\n- The build folder is copied with `shutil.copytree` under `tmp_path`, and the programs run from the copy in an empty working folder.\n- The environment is built from scratch: `PATH` = the copy's folder only, `NO_COLOR=1`, `TERM=dumb`, `COLUMNS=120`, plus `HOME`, and `USERPROFILE`, `SYSTEMROOT`, `TEMP` and `TMP` on Windows, copied when set. There is no `PYTHONPATH`, `PYTHONHOME` or `VIRTUAL_ENV`.\n\nModule `packaging/freeze/freeze_setup.py`:\n- class `FreezeSetup` (no base class), with `BUILD_FOLDER: ClassVar[str] = \"build/freeze\"`.\n- `def __init__(self, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None`. `root` defaults to `Path(__file__).resolve().parents[2]`.\n- `def freeze(self) -> None`. It calls `cx_Freeze.setup` with `script_args=[\"build_exe\"]`, two `cx_Freeze.Executable`s and the `build_exe` options, and lets cx_Freeze's errors propagate. The two executables are `packaging/freeze/hscaffold_entry.py` with `target_name=\"hscaffold\"`, and `packaging/freeze/registry_listing_entry.py` with `target_name=\"hscaffold-registry-listing\"`.\n- Module level holds only the imports, the class and `if __name__ == \"__main__\": FreezeSetup().freeze()`.\n\nModule `packaging/freeze/hscaffold_entry.py`: it imports `HscaffoldCommand` from `hscaffold.commands.hscaffold_command` and calls `HscaffoldCommand.main()` under `if __name__ == \"__main__\":`. It has no class.\n\nPrerequisites used, unchanged:\n- `hscaffold.commands.hscaffold_command.HscaffoldCommand`, with `@staticmethod main() -> None`.\n- `hscaffold.registry.registry.Registry()`, with `kinds() -> List[RegistryKind]` and `names(kind: RegistryKind) -> List[str]`.\n- `hscaffold.models.registry.enums.RegistryKind`, whose `.group` property returns `hscaffold.<value>s`.",
    "wave": 3
  },
  {
    "id": "K09",
    "title": "READMEs of packaging/ and .github/workflows/",
    "agent": "doc-writer",
    "depends_on": [
      "K06",
      "K07",
      "K08"
    ],
    "files": [
      "packaging/README.md",
      "packaging/.graphify/graph.svg",
      "packaging/.graphify/GRAPH_REPORT.md",
      ".github/workflows/README.md",
      ".github/workflows/.graphify/GRAPH_REPORT.md",
      ".github/workflows/.graphify/graph.svg"
    ],
    "brief": "Update the READMEs of the two folders this ticket changes (TKT-29), in the shape the `readme` skill (`.claude/skills/readme/`) gives.\n\n`packaging/README.md` now explains the cx_Freeze set-up of `packaging/freeze/`:\n- What it builds: `hscaffold` and the check program `hscaffold-registry-listing`, in `build/freeze/`, with no Python needed.\n- How to build it on a laptop: `uv sync --locked --group freeze --no-editable`, then `uv run --no-sync python packaging/freeze/freeze_setup.py`, then `uv sync --locked` to go back.\n- How it is tested: `HSCAFFOLD_FROZEN_BUILD=build/freeze uv run --no-sync pytest tests/packaging/freeze`, with the copy of the build and the `PATH` that holds no Python.\n- Why the scripts are loaded by path: the folder name collides with the PyPI `packaging` library.\n- A Mermaid diagram from the sources, through cx_Freeze and the build folder, to the CI artefact.\n- What stays for P9: the Homebrew, winget and Scoop manifests, the install scripts, archive names and contents, signing (Q4), and the timing targets.\n\nMark the Proposed items as Proposed. Draw the code graph with `python3 .claude/scripts/docs/readmes.py graph --folder packaging` if `readmes.py check` asks for one; otherwise write `> No code graph: <why>`.\n\n`.github/workflows/README.md` gains the `freeze` job in its table:\n- its three runners and its steps;\n- the uploaded artefact `hscaffold-<os>-<arch>`;\n- the note that a change to `.github/workflows/` is merged by a person.\n\nLink the pages by their IDs, as relative links from each README:\n- REQ-T10-01 (docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md);\n- D17 (docs/specs/06-decisions/distribution/d17-install-channels.md);\n- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md);\n- T10 (docs/specs/03-technical/t10-distribution/README.md);\n- the repository layout (docs/specs/03-technical/repository-layout.md);\n- NFR-PLAT-02 (docs/specs/05-non-functional/platforms.md) and NFR-PERF-01 (docs/specs/05-non-functional/performance.md).\n\nUse plain British English and no em dash. Do not touch container READMEs, `docs/specs/` or any code.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder packaging` and `python3 .claude/scripts/docs/readmes.py check --folder .github/workflows` print nothing.",
    "interface": "",
    "wave": 4
  }
]
```

</details>
