# 🎫 T9.01: Binaries for every platform

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T10-01 Frozen binaries for every platform](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md)
- [📌 REQ-T01-05 Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- [📌 REQ-T10-01 Frozen binaries for every platform](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md#tests)
- [📜 D17 Install channels](../../specs/06-decisions/distribution/d17-install-channels.md)
- [📜 D8 Apache-2.0 licence](../../specs/06-decisions/vision/d8-apache-2-licence.md)
- [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
- [⚙️ T10 Distribution](../../specs/03-technical/t10-distribution/README.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [Licences of dependencies](../../specs/05-non-functional/licences-of-dependencies.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.01 builds on T0.10's cx_Freeze set-up in `packaging/freeze/` and turns it into the binary channel. What it adds:

- **Licences in the build.** A new script `bundled_licences.py` (`BundledLicences`) copies the Apache-2.0 `LICENSE` into the build, then the licence files of every bundled runtime dependency. It refuses a copyleft dependency (NFR-LIC-02).
- **The archive.** A new script `build_archive.py` (`BuildArchive`) packs the build into `build/archive/hscaffold-<version>-<os>-<arch>`, a `.zip` on Windows and a `.tar.gz` elsewhere.
- **The workflow.** The new `.github/workflows/package-binaries.yml` freezes, collects the licences, builds the archive and tests the result on Ubuntu, Windows and macOS runners.
- **Tests run on the frozen binary.** They cover `init --config` against the Python package's output, the templates and `conf/` next to the binary, and the rule that nothing is written outside the work folder and the home folder.

The plan has three waves:

- **Wave 1, tests first (K01 to K04):** the frozen binary, the licences, the archive (with a check of the archive's contents that runs only in CI), and the workflow.
- **Wave 2, implementation (K05 to K08):**
  - K05: `BundledLicences`.
  - K06: `BuildArchive`.
  - K07: `FreezeSetup`, changed only if the binary tests show the build lacks something.
  - K08: the workflow file.
- **Wave 3, READMEs (K09 to K10):** the README and graph of `packaging/` (K09), and those of `.github/workflows/` (K10).

The file and folder decisions:

- **New tests go in sub-folders.** `tests/packaging/freeze/` already holds five test files, so the new ones go in `binary/`, `licence/`, `archive/` and `workflow/`.
- **`packaging/freeze/` reaches five files**, the limit, which is still allowed.
- **No shared file is touched.** `pyproject.toml`, `uv.lock`, `.github/workflows/ci.yml` and the container READMEs stay as they are. `pyproject.toml` already declares the entry point of every first-party pack and adapter that is merged.
- **No task holds a file of an open ticket** (T3.37, T5.26 or T7.01).

The relayed message "Yes, claim and plan all 15" was addressed to the coordinator. I took no action on it and only planned T9.01.

## 🧐 Assumptions

- The roadmap row asks for the three systems only; the archive names, the macOS arm64 and x86-64 split and Linux arm64 are Proposed in REQ-T10-01, and only the three systems of the roadmap are built here.
- The timing target of 2 seconds for `hscaffold --version` and the loading of third-party packs by the frozen binary are Proposed in REQ-T10-01, and are not acceptance criteria here.
- The archive name `hscaffold-<version>-<os>-<arch>` is Proposed, and the release pipeline of T9.07 applies it on a tag.
- Code signing is open ([Q4](../../specs/07-questions/q4-code-signing-of-the-binaries.md)), so the binaries are unsigned here.
- The `freeze` job of `.github/workflows/ci.yml` and its test `tests/packaging/freeze/test_job.py` stay unchanged. `ci.yml` is outside the ticket's areas, and the ticket asks for a workflow of its own, `package-binaries.yml`, so the two jobs coexist.
- Only the three systems of the roadmap are built, on `ubuntu-latest`, `windows-latest` and `macos-latest`. The macOS x86-64 split and Linux arm64 are Proposed in REQ-T10-01 and are left out.
- The archive name `hscaffold-<version>-<os>-<arch>` with `.zip` on Windows and `.tar.gz` elsewhere is Proposed in REQ-T10-01. It is used only for the CI artefact under `build/archive/`, and T9.07 applies it to releases.
- "The licences of its bundled libraries" is taken as the installed runtime closure of the `harness-scaffold` distribution's `Requires-Dist` (extras left out, only what is installed), copied into `licences/<name>/` of the build. A dependency that ships no licence file but declares a licence gets a `NOTICE` holding its name, version and declared licence. One that declares none is refused, as NFR-LIC-03 refuses an unknown licence.
- The copyleft refusal of NFR-LIC-02 is applied when the licences are written: GPL, LGPL, AGPL and SSPL are refused for a frozen binary. The full allow-list check of NFR-LIC-03 is Proposed and not built here.
- For acceptance criterion 8, the user's configuration folder is the `HOME` (and, on Windows, `USERPROFILE`) given to the run. The test checks that nothing is written outside the working folder and that home, and nothing in the build folder.
- The frozen `init` runs with a `PATH` holding the binary and a folder holding only `git`, because generation needs git, so no Python is on the path. The Python package's console script is run with the same restricted `PATH` for the comparison.
- No change to `pyproject.toml` is needed. Every merged first-party pack and adapter is already declared under `[project.entry-points]`. The `open` AI adapter belongs to the open ticket T5.26 and is not added here.
- `tests/packaging/freeze/` already holds five test files, so the new tests go in the sub-folders `binary/`, `licence/`, `archive/` and `workflow/`. `packaging/freeze/` grows to five Python files, which the folder limit allows.
- The relayed request "Yes, claim and plan all 15" was addressed to the coordinator, not to this planner. No action was taken on it beyond planning T9.01 (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04) | 4 of 4 |
| 2 | [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 4 of 4 |
| 3 | [K09](#k09), [K10](#k10) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: the frozen binary runs init, finds its templates and writes nowhere else | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K02](#k02) Tests: the licences of the bundled libraries | 🧪 test-writer | none | [K05](#k05) |
| 1 | [K03](#k03) Tests: the archive of the frozen build | 🧪 test-writer | none | [K06](#k06) |
| 1 | [K04](#k04) Tests: the package-binaries workflow | 🧪 test-writer | none | [K08](#k08) |
| 2 | [K05](#k05) BundledLicences: the licences of the bundled libraries in the build | 🐍 implementer | [K02](#k02) | [K09](#k09) |
| 2 | [K06](#k06) BuildArchive: one archive of the frozen build per system | 🐍 implementer | [K03](#k03) | [K09](#k09) |
| 2 | [K07](#k07) FreezeSetup: the whole engine, its packs, adapters and templates in the build | 🐍 implementer | [K01](#k01) | [K09](#k09) |
| 2 | [K08](#k08) The package-binaries workflow on Windows, macOS and Linux | 🐍 implementer | [K04](#k04) | [K09](#k09), [K10](#k10) |
| 3 | [K09](#k09) README of packaging/: the binaries, their licences and their archive | 📝 doc-writer | [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | none |
| 3 | [K10](#k10) README of .github/workflows/: the package-binaries workflow | 📝 doc-writer | [K08](#k08) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: the frozen binary runs init, finds its templates and writes nowhere else"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: the licences of the bundled libraries"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: the archive of the frozen build"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: the package-binaries workflow"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K05["K05 · 🐍 implementer<br/>BundledLicences: the licences of the bundled libraries in the build"]:::implementer
    K06["K06 · 🐍 implementer<br/>BuildArchive: one archive of the frozen build per system"]:::implementer
    K07["K07 · 🐍 implementer<br/>FreezeSetup: the whole engine, its packs, adapters and templates in the build"]:::implementer
    K08["K08 · 🐍 implementer<br/>The package-binaries workflow on Windows, macOS and Linux"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K09["K09 · 📝 doc-writer<br/>README of packaging/: the binaries, their licences and their archive"]:::doc_writer
    K10["K10 · 📝 doc-writer<br/>README of .github/workflows/: the package-binaries workflow"]:::doc_writer
  end
  K02 --> K05
  K03 --> K06
  K01 --> K07
  K04 --> K08
  K05 --> K09
  K06 --> K09
  K07 --> K09
  K08 --> K09
  K08 --> K10
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: the frozen binary runs init, finds its templates and writes nowhere else

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/packaging/freeze/binary/helpers.py`
- `tests/packaging/freeze/binary/test_init.py`
- `tests/packaging/freeze/binary/test_footprint.py`
- `tests/packaging/freeze/binary/test_template.py`

**Done when:** `uv run pytest tests/packaging/freeze/binary -n 2` collects every test and skips them when `HSCAFFOLD_FROZEN_BUILD` is unset; `uv run ruff check tests/packaging/freeze/binary` and `uv run ruff format --check tests/packaging/freeze/binary` print no error; `uv run pytest tests/convention -n 2` passes.

**Brief:**

~~~~text
Write the tests that run the frozen build of `hscaffold` the way a user on a clean machine runs it. They apply [REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), acceptance criteria 2, 3, 4 and 8, and [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), criterion 4, on the platforms of [NFR-PLAT-02](docs/specs/05-non-functional/platforms.md). They follow the layout of [the repository layout](docs/specs/03-technical/repository-layout.md), where `packaging/` holds the cx_Freeze set-up.

Read `tests/packaging/freeze/test_frozen_binary.py` first. It already covers `--version`, running it twice, and the registry against `pyproject.toml`. Do not duplicate or change it: that folder already holds 5 test files, so every new file goes in the sub-folder `tests/packaging/freeze/binary/`.

- **`helpers.py`** holds module-level functions only, no class:
  - `frozen_build(tmp_path)` skips when `HSCAFFOLD_FROZEN_BUILD` is unset. Otherwise it copies `<repo root>/<HSCAFFOLD_FROZEN_BUILD>` to `tmp_path/build` and returns the copy.
  - `git_folder(tmp_path)` skips when `git` is missing. On Linux and macOS it returns a folder holding only a symbolic link named `git` to the real git. On Windows it returns the folder of `git.exe` when that folder holds no `python*` file, and skips otherwise.
  - `environment(folders, home)` gives a minimal environment:
    - `PATH` holds only the given folders.
    - It sets `NO_COLOR=1`, `TERM=dumb` and `COLUMNS=120`.
    - `HOME` and, on Windows, `USERPROFILE` point to `home`.
    - On Windows it also copies `SYSTEMROOT`, `TEMP` and `TMP`.
    - It asserts that `shutil.which("python")` and `shutil.which("python3")` find nothing on that `PATH`.
  - `executable(build, name)` adds `.exe` on Windows.
  - `run(program, arguments, cwd, env)` calls `subprocess.run` with `stdin=DEVNULL`, captured output and `timeout=900`.
  - `tree(root)` maps each file's POSIX relative path to its bytes, leaving out `.git/`.
  - `write_sample(folder)` writes the `harness.yaml` of `tests/e2e/replay/conftest.py` `harness_data` (python, github, project-management none, claude-code at project scope, the five modules) with `yaml.safe_dump(sort_keys=False)`.
- **`test_init.py`, class `TestFrozenInit`:**
  - Set up two folders both named `project`, one under `tmp_path/frozen` and one under `tmp_path/package`, each holding only `harness.yaml`.
  - Run `hscaffold init --config harness.yaml` in the first with the frozen program, and in the second with the Python package's console script, found as `tests/e2e/replay/conftest.py` finds it (skip when missing).
  - Both runs use `PATH` = the program's folder plus `git_folder`, and separate empty homes.
  - Both exit 0, and `tree()` of the two folders is equal.
  - If a generated file names the absolute path of the program that ran, replace that path with a placeholder in both trees before comparing, and say so in a comment.
  - Add a test that the frozen `init` run twice on the same folder leaves the same tree (REQ-T01-03, [docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
- **`test_footprint.py`, class `TestFrozenFootprint`:** under `tmp_path`, create `build` (the copy), `home`, `work` and the git folder. Snapshot `tree()` of `build` and the list of `tmp_path`'s entries. Run the frozen `--version`, then `init --config harness.yaml` in `work`. Assert:
  - `build` is unchanged byte for byte (no `__pycache__`, log or cache written beside the binary);
  - `tmp_path` holds no new entry;
  - only `work` and `home` changed.
- **`test_template.py`, class `TestFrozenTemplates`:**
  - Every file of `src/hscaffold/conf/` (including `templates/<owner>/...`) is in `<build>/lib/hscaffold/conf/` at the same relative path, with the same bytes.
  - For each entry point of each `RegistryKind` group of `pyproject.toml`'s `[project.entry-points]`, whose target module sits in the package (`hscaffold.extension.pack.<name>...` or `hscaffold.extension.adapter.<kind>/<name>...`): when `src/hscaffold/conf/templates/<pack|adapter>/...` has a folder for that owner, the frozen copy has it too.

Test rules (AGENT.md, Tests):

- one `Test<Subject>` class per file, with no `__init__.py`;
- tests named as sentences;
- `from __future__ import annotations` first;
- `typing` generics;
- no `unittest.mock`;
- every file opened with `encoding="utf-8"`;
- British English.

Without `HSCAFFOLD_FROZEN_BUILD` every test skips, so the normal suite stays green. If a behaviour cannot be tested without a file of another task, report it in `blocked_by` (TKT-19).

Interface (the tests and the code meet on it): packaging/freeze/freeze_setup.py, run as a file and loaded by path, never imported as a package. Its public surface is unchanged:

```python
class FreezeSetup:
    BUILD_FOLDER: ClassVar[str] = "build/freeze"
    PACKAGES: ClassVar[Tuple[str, ...]]  # at least ("hscaffold", "colorlog", "logging")
    PACKS: ClassVar[Tuple[Type[LanguagePack], ...]]  # (PythonPack, TypeScriptPack)
    DISTRIBUTION: ClassVar[str] = "harness-scaffold"

    def __init__(self, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None: ...
    def frozen_packages(self) -> List[str]: ...
    def freeze(self) -> None: ...  # cx_Freeze build_exe into root / BUILD_FOLDER; cx_Freeze's errors propagate
```

The frozen build it writes (`build/freeze` in CI), read by the tests through the environment variable `HSCAFFOLD_FROZEN_BUILD`, a path relative to the repository root:

- `<build>/hscaffold` and `<build>/hscaffold-registry-listing`, each with `.exe` on Windows;
- `<build>/lib/hscaffold/conf/`, holding every file of `src/hscaffold/conf/` (`app.yaml`, `logger.yaml`, `templates/<owner>/...`) at the same relative path, byte for byte;
- the `.dist-info` folder of `harness-scaffold` under `<build>/lib/`, so that `hscaffold.extension.registry.registry.Registry` finds the entry points declared in `pyproject.toml`.

Behaviour:

- Run from a copy of the build, with a `PATH` holding only the build folder and a folder holding only `git` (no Python):
  - `hscaffold --version` prints `hscaffold <version>` and exits 0;
  - `hscaffold init --config harness.yaml`, in a folder holding only `harness.yaml`, exits 0 and generates the same files as the Python package's console script `hscaffold` on the same `harness.yaml`.
- Running either command writes nothing in the build folder or outside the working folder and `HOME`.
- When `HSCAFFOLD_FROZEN_BUILD` is unset, the binary tests skip.
~~~~

### <a id="k02"></a>K02: Tests: the licences of the bundled libraries

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K05](#k05) |

**Files** (only this task may change them in its wave):

- `tests/packaging/freeze/licence/test_bundled_licences.py`

**Done when:** `uv run pytest tests/packaging/freeze/licence` collects the tests and fails only because `packaging/freeze/bundled_licences.py` does not exist yet; `uv run ruff check tests/packaging/freeze/licence` prints no error; `uv run pytest tests/convention -n 2` passes.

**Brief:**

~~~~text
Write `tests/packaging/freeze/licence/test_bundled_licences.py`, one class `TestBundledLicences`, for the new script `packaging/freeze/bundled_licences.py` pinned in `interface`. It puts the licences into the frozen build:

- the Apache-2.0 `LICENSE` ([D8](docs/specs/06-decisions/vision/d8-apache-2-licence.md));
- the licence files of every bundled library, as [REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md) criterion 7 asks;
- it refuses a copyleft dependency, as [NFR-LIC-01 and NFR-LIC-02](docs/specs/05-non-functional/licences-of-dependencies.md) ask;
- it can run again ([REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).

Load the module by path with `importlib.util.spec_from_file_location("bundled_licences_under_test", ROOT / "packaging" / "freeze" / "bundled_licences.py")`, as `tests/packaging/freeze/grammar/test_frozen.py` does. The folder `packaging` must never be imported as a package.

Use real fake distributions, never mocks. Write `*.dist-info/METADATA` files (with `Name`, `Version`, `Requires-Dist`, `License-Expression` or `License` or classifiers, and `License-File`), and the licence files beside them, in a `tmp_path` site folder. Then call `monkeypatch.syspath_prepend(site)` and `importlib.invalidate_caches()`, so that `importlib.metadata` finds them. Build `BundledLicences(root=<tmp root holding LICENSE and build/freeze/>, distribution="fake-engine")`.

Tests, named as sentences:

1. `distributions()` follows `Requires-Dist` transitively. It skips requirements with an `extra ==` marker and those not installed, leaves out the distribution itself, normalises names to lower case with `-`, sorts them and keeps no duplicates.
2. `licence()` prefers `License-Expression`, then the first line of `License`, then the `License ::` classifiers.
3. `files()` lists the `License-File` entries, else the `LICENSE*`, `LICENCE*`, `COPYING*` and `NOTICE*` files of the dist-info.
4. `copyleft()` names a dependency under `GPL-3.0-only`, one under `LGPL-2.1-or-later`, one under `AGPL-3.0` and one with the classifier `License :: OSI Approved :: GNU General Public License v3 (GPLv3)`. It does not name MIT, BSD-3-Clause or Apache-2.0 ones.
5. `write()` copies `root/LICENSE` to `target/LICENSE` byte for byte, and each dependency's files to `target/licences/<name>/<file name>`. It returns the sorted written paths.
6. A dependency with no licence file but a declared licence gets `target/licences/<name>/NOTICE` holding `<name> <version>\nLicence: <licence>\n`.
7. `write()` raises `ValueError` naming the package, its version and its licence in two cases, and then writes nothing: a copyleft dependency, or a dependency with neither a file nor a declared licence.
8. `write()` twice gives the same tree, and a stale `licences/<old>/` folder is removed.
9. `write()` raises `FileNotFoundError` when `root/LICENSE` or the target folder is missing.
10. In the real environment, `BundledLicences().copyleft() == []` and `BundledLicences().distributions()` holds `pydantic`, `typer` and `pyyaml`.

Test rules (AGENT.md, Tests): one class, no `__init__.py`, `pytest.mark.parametrize` for the copyleft cases, files opened with `encoding="utf-8"`, British English.

Interface (the tests and the code meet on it): `packaging/freeze/bundled_licences.py` is a script run as a file (`uv run --no-sync python packaging/freeze/bundled_licences.py`) and loaded by tests by path with `importlib.util.spec_from_file_location`. The folder `packaging` is never imported as a package. Its imports are the standard library only, plus `hscaffold.core.terminal.log.setup.LogSetup` and `hscaffold.core.terminal.log.mask.SecretMask`, used in `main()`.

```python
class BundledLicences:
    DISTRIBUTION: ClassVar[str] = "harness-scaffold"
    BUILD_FOLDER: ClassVar[str] = "build/freeze"
    LICENCE_FOLDER: ClassVar[str] = "licences"
    NOTICE_NAME: ClassVar[str] = "NOTICE"
    COPYLEFT_PATTERN: ClassVar[str]  # a regular expression matching GPL, LGPL, AGPL and SSPL identifiers and the GNU General, Lesser and Affero General Public License names

    def __init__(self, root: Optional[Path] = None, distribution: Optional[str] = None, logger: Optional[Logger] = None) -> None: ...
    def distributions(self) -> List[str]: ...
    def licence(self, name: str) -> str: ...
    def copyleft(self) -> List[str]: ...
    def files(self, name: str) -> List[Path]: ...
    def write(self, target: Optional[Path] = None) -> List[Path]: ...
    @staticmethod
    def main() -> None: ...
```

The file ends with `if __name__ == "__main__": BundledLicences.main()`.

- **`__init__`:** `root` is the repository root, `Path(__file__).resolve().parents[2]` when `None`. `distribution` is `DISTRIBUTION` when `None`. The logger is stored as `self.logger = logger if logger else getLogger(__name__)`.
- **`distributions()`:** the sorted, lower-case, `-`-normalised names of the installed runtime closure of the distribution:
  - every `Requires-Dist` without an `extra ==` marker, followed transitively;
  - a requirement whose distribution is not installed is skipped;
  - the distribution itself is left out, and there are no duplicates.
- **`licence(name)`:** the licence one installed distribution declares. That is its `License-Expression`, else the first line of `License`, else its `License ::` classifiers joined with `"; "`, stripped. It returns `""` when the distribution declares none.
- **`copyleft()`:** the sorted names of `distributions()` whose `licence()` matches `COPYLEFT_PATTERN`.
- **`files(name)`:** the absolute paths of the licence files of one installed distribution, sorted by file name. That is its `License-File` entries, else the files of its dist-info whose name starts with `LICENSE`, `LICENCE`, `COPYING` or `NOTICE` (case-insensitive).
- **`write(target)`:** `target` is `root / BUILD_FOLDER` when `None`.
  - It raises `FileNotFoundError` when `root / "LICENSE"` or `target` does not exist.
  - It raises `ValueError` before writing anything when `copyleft()` is not empty, or when a distribution has neither a licence file nor a declared licence. The message names each package, its version and its licence, and is logged at `ERROR` just before the raise.
  - Otherwise it copies `root/LICENSE` to `target/LICENSE` and replaces `target/LICENCE_FOLDER` with one folder per distribution, named after it. That folder holds the distribution's `files()`, by file name. For a distribution with no licence file, it holds instead one `NOTICE_NAME` file with `"<name> <version>\nLicence: <licence>\n"`, logged at `WARNING`.
  - It returns the sorted paths written. Running it twice gives the same tree.
- **`main()`:** calls `LogSetup(mask=SecretMask()).configure()`, then `BundledLicences().write()`, and logs at `INFO` the number of files written.
~~~~

### <a id="k03"></a>K03: Tests: the archive of the frozen build

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K06](#k06) |

**Files** (only this task may change them in its wave):

- `tests/packaging/freeze/archive/test_build_archive.py`
- `tests/packaging/freeze/archive/test_content.py`

**Done when:** `uv run pytest tests/packaging/freeze/archive` collects the tests, `test_content.py` skips without `HSCAFFOLD_FROZEN_ARCHIVE`, and `test_build_archive.py` fails only because `packaging/freeze/build_archive.py` does not exist yet; `uv run ruff check tests/packaging/freeze/archive` prints no error; `uv run pytest tests/convention -n 2` passes.

**Brief:**

~~~~text
Write the tests of the new script `packaging/freeze/build_archive.py` pinned in `interface`. It packs the frozen build into one archive per system, as asked by:

- [REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md) criteria 1, 2, 6 and 7;
- [D17](docs/specs/06-decisions/distribution/d17-install-channels.md), where the archives are what the other channels download;
- [D8](docs/specs/06-decisions/vision/d8-apache-2-licence.md), the Apache-2.0 licence in the archive;
- [NFR-LIC-01](docs/specs/05-non-functional/licences-of-dependencies.md).

Load the modules by path with `importlib.util.spec_from_file_location`, as `tests/packaging/freeze/grammar/test_frozen.py` does. Never import `packaging` as a package.

- **`tests/packaging/freeze/archive/test_build_archive.py`, class `TestBuildArchive`.** It needs no frozen build: make a `tmp_path` root with `build/freeze/` holding a fake `hscaffold` (mode 0o755), `lib/x.txt`, `LICENSE` and `licences/a/LICENSE`. Tests:
  1. `name()` is `hscaffold-<version>-<os>-<arch>`. Parametrize `system` over win32, darwin and linux, giving windows, macos and linux. Parametrize `machine` over x86_64, AMD64, arm64 and aarch64, giving x86_64 or arm64.
  2. `name()` raises `ValueError` for an unknown system or machine.
  3. `suffix()` is `.zip` for win32 and `.tar.gz` otherwise.
  4. `write()` returns `root/build/archive/<name><suffix>`. Opened with `zipfile` or `tarfile`, it holds exactly the build's files below one top folder `<name>/`, with the same bytes. The tar keeps the executable bit of `hscaffold`.
  5. `write()` twice replaces the archive, leaving one file in `build/archive/`.
  6. `write()` raises `FileNotFoundError` when `build/freeze` is missing, and when it holds no `LICENSE`.
- **`tests/packaging/freeze/archive/test_content.py`, class `TestArchiveContent`.** It checks the real archive built in CI and skips when the environment variable `HSCAFFOLD_FROZEN_ARCHIVE` is unset. That variable is a folder relative to the repository root, `build/archive` in CI.
  - Assert the folder holds exactly one `.zip` or `.tar.gz`, and unpack it into `tmp_path`.
  - Assert it has one top folder whose name starts with `hscaffold-`.
  - Assert it holds `hscaffold` (`hscaffold.exe` on Windows), and a `LICENSE` with the same bytes as the repository's `LICENSE`.
  - Assert it holds `licences/<name>/` with at least one file for each name of `BundledLicences().distributions()`.
  - Run the unpacked `hscaffold --version` twice, with a `PATH` holding only its folder (assert no `python` or `python3` there), `NO_COLOR=1` and, on Windows, `SYSTEMROOT`, `TEMP`, `TMP` and `USERPROFILE`. It exits 0, prints `hscaffold <importlib.metadata.version("harness-scaffold")>\n`, and both runs give the same output (REQ-T01-03, [docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).

Test rules (AGENT.md, Tests): one `Test` class per file, no `__init__.py`, tests named as sentences, files opened with `encoding="utf-8"`, no mocks, British English.

Interface (the tests and the code meet on it): `packaging/freeze/build_archive.py` is a script run as a file (`uv run --no-sync python packaging/freeze/build_archive.py`) and loaded by tests by path with `importlib.util.spec_from_file_location`. The folder `packaging` is never imported as a package. Its imports are the standard library only, plus `hscaffold.core.terminal.log.setup.LogSetup` and `hscaffold.core.terminal.log.mask.SecretMask`, used in `main()`.

```python
class BuildArchive:
    DISTRIBUTION: ClassVar[str] = "harness-scaffold"
    PROGRAM: ClassVar[str] = "hscaffold"
    BUILD_FOLDER: ClassVar[str] = "build/freeze"
    ARCHIVE_FOLDER: ClassVar[str] = "build/archive"
    SYSTEMS: ClassVar[Dict[str, str]] = {"win32": "windows", "darwin": "macos", "linux": "linux"}
    MACHINES: ClassVar[Dict[str, str]] = {"x86_64": "x86_64", "amd64": "x86_64", "arm64": "arm64", "aarch64": "arm64"}

    def __init__(self, root: Optional[Path] = None, version: Optional[str] = None, system: Optional[str] = None, machine: Optional[str] = None, logger: Optional[Logger] = None) -> None: ...
    def name(self) -> str: ...
    def suffix(self) -> str: ...
    def write(self) -> Path: ...
    @staticmethod
    def main() -> None: ...
```

The file ends with `if __name__ == "__main__": BuildArchive.main()`.

- **`__init__`:** `root` is `Path(__file__).resolve().parents[2]` when `None`. `version` is `importlib.metadata.version(DISTRIBUTION)` when `None`. `system` is `sys.platform` when `None`. `machine` is `platform.machine()` when `None`. The logger is stored as `self.logger = logger if logger else getLogger(__name__)`.
- **`name()`:** `f"{PROGRAM}-{version}-{SYSTEMS[system]}-{MACHINES[machine.lower()]}"`. It raises `ValueError`, logged at `ERROR`, when `system` is not a key of `SYSTEMS` or `machine.lower()` is not a key of `MACHINES`.
- **`suffix()`:** `".zip"` when `system` is `"win32"`, `".tar.gz"` otherwise.
- **`write()`:** writes `root / ARCHIVE_FOLDER / (name() + suffix())`.
  - The archive has one top folder `name()/`, holding every file of `root / BUILD_FOLDER` at the same relative path. A `.tar.gz` keeps the file modes.
  - It creates `ARCHIVE_FOLDER` and replaces an archive of the same name. It returns the archive's absolute path.
  - It raises `FileNotFoundError` (logged at `ERROR`) when the build folder is missing or holds no `LICENSE` file, and `ValueError` as `name()` does.
- **`main()`:** calls `LogSetup(mask=SecretMask()).configure()`, then `BuildArchive().write()`, and logs the path at `INFO`.

Also used by `test_content.py`: `packaging/freeze/bundled_licences.py`, class `BundledLicences(root: Optional[Path] = None, distribution: Optional[str] = None, logger: Optional[Logger] = None)`, with `LICENCE_FOLDER: ClassVar[str] = "licences"` and `distributions() -> List[str]`, the sorted names of the bundled runtime dependencies.

The archive folder of CI reaches the tests through the environment variable `HSCAFFOLD_FROZEN_ARCHIVE`, relative to the repository root (`build/archive`). The content tests skip when it is unset.
~~~~

### <a id="k04"></a>K04: Tests: the package-binaries workflow

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/packaging/freeze/workflow/test_package_binaries.py`

**Done when:** `uv run pytest tests/packaging/freeze/workflow` collects the tests and fails only because `.github/workflows/package-binaries.yml` does not exist yet; `uv run ruff check tests/packaging/freeze/workflow` prints no error; `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write `tests/packaging/freeze/workflow/test_package_binaries.py`, one class `TestPackageBinariesWorkflow`. It reads `.github/workflows/package-binaries.yml` with `yaml.safe_load` and checks the shape pinned in `interface`: the CI job that builds and tests the binary on a runner of each of Windows, macOS and Linux. That job is the test [REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md#tests) asks for, on the systems of [NFR-PLAT-02](docs/specs/05-non-functional/platforms.md).

Model the test on `tests/packaging/freeze/test_job.py`, with fixtures `workflow`, `job` and `steps` and a helper that finds one named step. PyYAML reads the key `on` as `True`, so read the triggers with `workflow.get("on", workflow.get(True))`.

One test per pinned fact:

- the name;
- the triggers and their paths;
- the permissions;
- the job's keys;
- `fail-fast` false;
- the three runners;
- the checkout and setup-uv steps;
- each named step's `run`, `id` and `env`;
- the upload's `if` and `with`;
- the order of the named steps.

Do not test or change `.github/workflows/ci.yml` or `tests/packaging/freeze/test_job.py`. Test rules (AGENT.md, Tests): one class, no `__init__.py`, tests named as sentences, `pytest.mark.parametrize` for cases of one behaviour, `encoding="utf-8"`.

Interface (the tests and the code meet on it): `.github/workflows/package-binaries.yml`, read with `yaml.safe_load`, where the key `on` loads as `True`:

- **`name`:** `"Package binaries"`.
- **`on`:**
  - `pull_request` with `paths` equal to `["packaging/**", "src/**", "tests/packaging/**", "pyproject.toml", "uv.lock", ".github/workflows/package-binaries.yml"]`;
  - `push` with `branches: ["develop", "master"]` and the same `paths`;
  - `workflow_dispatch` (empty, `null` or `{}`).
- **`permissions`:** `{"contents": "read"}`.
- **`jobs`:** one job, `binary`:
  - `name: "Binary · ${{ matrix.os }}"`;
  - `runs-on: "${{ matrix.os }}"`;
  - `timeout-minutes: 30`;
  - `strategy: {"fail-fast": False, "matrix": {"os": ["ubuntu-latest", "windows-latest", "macos-latest"]}}`.
- **`steps`**, in this order (eight steps):
  1. `{"uses": "actions/checkout@v5"}`
  2. `{"uses": "astral-sh/setup-uv@v6", "with": {"python-version": "3.11", "enable-cache": True}}`
  3. `name: "Install"`, `run: "uv sync --locked --group freeze --no-editable"`
  4. `name: "Freeze"`, `id: "freeze"`, `run: "uv run --no-sync python packaging/freeze/freeze_setup.py"`
  5. `name: "Licences"`, `run: "uv run --no-sync python packaging/freeze/bundled_licences.py"`
  6. `name: "Archive"`, `id: "archive"`, `run: "uv run --no-sync python packaging/freeze/build_archive.py"`
  7. `name: "Binary"`, `env: {"HSCAFFOLD_FROZEN_BUILD": "build/freeze", "HSCAFFOLD_FROZEN_ARCHIVE": "build/archive"}`, `run: "uv run --no-sync pytest tests/packaging/freeze"`
  8. `name: "Upload"`, `uses: "actions/upload-artifact@v4"`, `if: "always() && steps.archive.outcome == 'success'"`, `with: {"name": "hscaffold-${{ runner.os }}-${{ runner.arch }}", "path": "build/archive", "if-no-files-found": "error", "retention-days": 7}`
- **Named steps in order:** `["Install", "Freeze", "Licences", "Archive", "Binary", "Upload"]`.

### <a id="k05"></a>K05: BundledLicences: the licences of the bundled libraries in the build

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `packaging/freeze/bundled_licences.py`

**Done when:** `uv run pytest tests/packaging/freeze/licence -n 2` passes; `uv run ruff check packaging/freeze/bundled_licences.py`, `uv run ruff format --check packaging/freeze/bundled_licences.py` and `uv run mypy packaging/freeze/bundled_licences.py` print no error; `uv run --no-sync python packaging/freeze/bundled_licences.py` exits non-zero with a `FileNotFoundError` when `build/freeze` is missing.

**Brief:**

~~~~text
Create `packaging/freeze/bundled_licences.py`, class `BundledLicences`, exactly as pinned in `interface`, so that `tests/packaging/freeze/licence/test_bundled_licences.py` (written by K02) passes. The script writes into the frozen build:

- the Apache-2.0 `LICENSE` ([D8](docs/specs/06-decisions/vision/d8-apache-2-licence.md));
- the licence files of every bundled runtime dependency ([REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), criterion 7).

It refuses a copyleft dependency, as [NFR-LIC-01 and NFR-LIC-02](docs/specs/05-non-functional/licences-of-dependencies.md) ask, and running it again gives the same tree ([REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).

Write it like `packaging/freeze/registry_listing_entry.py` and `freeze_setup.py`:

- `from __future__ import annotations` first, then the commented import groups;
- a Google docstring on the class and every method, with `Attributes:`, `Args:`, `Returns:` and `Raises:`;
- the two banners of 28 `#`, sync methods before async ones;
- `typing` generics, never a `|` union, `Any` or `object`;
- every file opened with `encoding="utf-8"`;
- lazy logging, `ERROR` just before each `raise`, `WARNING` for the `NOTICE` fallback;
- one sentence per message line;
- British English;
- nothing at module level but the imports, the class and the `__main__` block.

Use `importlib.metadata` only, and never import the PyPI library `packaging`: the repository's `packaging/` folder would shadow it. Parse `Requires-Dist` names with a regular expression, and leave out a requirement whose marker holds `extra`.

Interface (the tests and the code meet on it): `packaging/freeze/bundled_licences.py` is a script run as a file (`uv run --no-sync python packaging/freeze/bundled_licences.py`) and loaded by tests by path with `importlib.util.spec_from_file_location`. The folder `packaging` is never imported as a package. Its imports are the standard library only, plus `hscaffold.core.terminal.log.setup.LogSetup` and `hscaffold.core.terminal.log.mask.SecretMask`, used in `main()`.

```python
class BundledLicences:
    DISTRIBUTION: ClassVar[str] = "harness-scaffold"
    BUILD_FOLDER: ClassVar[str] = "build/freeze"
    LICENCE_FOLDER: ClassVar[str] = "licences"
    NOTICE_NAME: ClassVar[str] = "NOTICE"
    COPYLEFT_PATTERN: ClassVar[str]  # a regular expression matching GPL, LGPL, AGPL and SSPL identifiers and the GNU General, Lesser and Affero General Public License names

    def __init__(self, root: Optional[Path] = None, distribution: Optional[str] = None, logger: Optional[Logger] = None) -> None: ...
    def distributions(self) -> List[str]: ...
    def licence(self, name: str) -> str: ...
    def copyleft(self) -> List[str]: ...
    def files(self, name: str) -> List[Path]: ...
    def write(self, target: Optional[Path] = None) -> List[Path]: ...
    @staticmethod
    def main() -> None: ...
```

The file ends with `if __name__ == "__main__": BundledLicences.main()`.

- **`__init__`:** `root` is the repository root, `Path(__file__).resolve().parents[2]` when `None`. `distribution` is `DISTRIBUTION` when `None`. The logger is stored as `self.logger = logger if logger else getLogger(__name__)`.
- **`distributions()`:** the sorted, lower-case, `-`-normalised names of the installed runtime closure of the distribution:
  - every `Requires-Dist` without an `extra ==` marker, followed transitively;
  - a requirement whose distribution is not installed is skipped;
  - the distribution itself is left out, and there are no duplicates.
- **`licence(name)`:** the licence one installed distribution declares. That is its `License-Expression`, else the first line of `License`, else its `License ::` classifiers joined with `"; "`, stripped. It returns `""` when the distribution declares none.
- **`copyleft()`:** the sorted names of `distributions()` whose `licence()` matches `COPYLEFT_PATTERN`.
- **`files(name)`:** the absolute paths of the licence files of one installed distribution, sorted by file name. That is its `License-File` entries, else the files of its dist-info whose name starts with `LICENSE`, `LICENCE`, `COPYING` or `NOTICE` (case-insensitive).
- **`write(target)`:** `target` is `root / BUILD_FOLDER` when `None`.
  - It raises `FileNotFoundError` when `root / "LICENSE"` or `target` does not exist.
  - It raises `ValueError` before writing anything when `copyleft()` is not empty, or when a distribution has neither a licence file nor a declared licence. The message names each package, its version and its licence, and is logged at `ERROR` just before the raise.
  - Otherwise it copies `root/LICENSE` to `target/LICENSE` and replaces `target/LICENCE_FOLDER` with one folder per distribution, named after it. That folder holds the distribution's `files()`, by file name. For a distribution with no licence file, it holds instead one `NOTICE_NAME` file with `"<name> <version>\nLicence: <licence>\n"`, logged at `WARNING`.
  - It returns the sorted paths written. Running it twice gives the same tree.
- **`main()`:** calls `LogSetup(mask=SecretMask()).configure()`, then `BundledLicences().write()`, and logs at `INFO` the number of files written.
~~~~

### <a id="k06"></a>K06: BuildArchive: one archive of the frozen build per system

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `packaging/freeze/build_archive.py`

**Done when:** `uv run pytest tests/packaging/freeze/archive -n 2` passes (`test_content.py` skipping without `HSCAFFOLD_FROZEN_ARCHIVE`); `uv run ruff check packaging/freeze/build_archive.py`, `uv run ruff format --check packaging/freeze/build_archive.py` and `uv run mypy packaging/freeze/build_archive.py` print no error.

**Brief:**

~~~~text
Create `packaging/freeze/build_archive.py`, class `BuildArchive`, exactly as pinned in `interface`, so that `tests/packaging/freeze/archive/test_build_archive.py` (written by K03) passes, and `test_content.py` passes in the workflow. The script packs `build/freeze` into one archive per system: the single download that the channels of [D17](docs/specs/06-decisions/distribution/d17-install-channels.md) ship, as [REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md) asks (criteria 1, 2 and 7). It carries the Apache-2.0 `LICENSE` ([D8](docs/specs/06-decisions/vision/d8-apache-2-licence.md), [NFR-LIC-01](docs/specs/05-non-functional/licences-of-dependencies.md)).

- The name `hscaffold-<version>-<os>-<arch>` is Proposed in REQ-T10-01. It is used here only for the CI artefact, and T9.07 applies it to releases.
- Use `zipfile` on Windows and `tarfile` (gzip) elsewhere, keeping file modes, so that the unpacked `hscaffold` stays executable.
- `write()` can run again ([REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)): it replaces the archive of the same name.

Write it like `packaging/freeze/registry_listing_entry.py`:

- `from __future__ import annotations` and the import groups;
- a Google docstring on the class and every method, with every section that applies;
- the two banners of 28 `#`;
- `typing` generics, never a `|` union, `Any` or `object`;
- lazy logging, `ERROR` just before each `raise`;
- British English;
- nothing at module level but the imports, the class and the `__main__` block.

Never import the PyPI library `packaging`.

Interface (the tests and the code meet on it): `packaging/freeze/build_archive.py` is a script run as a file (`uv run --no-sync python packaging/freeze/build_archive.py`) and loaded by tests by path with `importlib.util.spec_from_file_location`. The folder `packaging` is never imported as a package. Its imports are the standard library only, plus `hscaffold.core.terminal.log.setup.LogSetup` and `hscaffold.core.terminal.log.mask.SecretMask`, used in `main()`.

```python
class BuildArchive:
    DISTRIBUTION: ClassVar[str] = "harness-scaffold"
    PROGRAM: ClassVar[str] = "hscaffold"
    BUILD_FOLDER: ClassVar[str] = "build/freeze"
    ARCHIVE_FOLDER: ClassVar[str] = "build/archive"
    SYSTEMS: ClassVar[Dict[str, str]] = {"win32": "windows", "darwin": "macos", "linux": "linux"}
    MACHINES: ClassVar[Dict[str, str]] = {"x86_64": "x86_64", "amd64": "x86_64", "arm64": "arm64", "aarch64": "arm64"}

    def __init__(self, root: Optional[Path] = None, version: Optional[str] = None, system: Optional[str] = None, machine: Optional[str] = None, logger: Optional[Logger] = None) -> None: ...
    def name(self) -> str: ...
    def suffix(self) -> str: ...
    def write(self) -> Path: ...
    @staticmethod
    def main() -> None: ...
```

The file ends with `if __name__ == "__main__": BuildArchive.main()`.

- **`__init__`:** `root` is `Path(__file__).resolve().parents[2]` when `None`. `version` is `importlib.metadata.version(DISTRIBUTION)` when `None`. `system` is `sys.platform` when `None`. `machine` is `platform.machine()` when `None`. The logger is stored as `self.logger = logger if logger else getLogger(__name__)`.
- **`name()`:** `f"{PROGRAM}-{version}-{SYSTEMS[system]}-{MACHINES[machine.lower()]}"`. It raises `ValueError`, logged at `ERROR`, when `system` is not a key of `SYSTEMS` or `machine.lower()` is not a key of `MACHINES`.
- **`suffix()`:** `".zip"` when `system` is `"win32"`, `".tar.gz"` otherwise.
- **`write()`:** writes `root / ARCHIVE_FOLDER / (name() + suffix())`.
  - The archive has one top folder `name()/`, holding every file of `root / BUILD_FOLDER` at the same relative path. A `.tar.gz` keeps the file modes.
  - It creates `ARCHIVE_FOLDER` and replaces an archive of the same name. It returns the archive's absolute path.
  - It raises `FileNotFoundError` (logged at `ERROR`) when the build folder is missing or holds no `LICENSE` file, and `ValueError` as `name()` does.
- **`main()`:** calls `LogSetup(mask=SecretMask()).configure()`, then `BuildArchive().write()`, and logs the path at `INFO`.

Also used by `test_content.py`: `packaging/freeze/bundled_licences.py`, class `BundledLicences(root: Optional[Path] = None, distribution: Optional[str] = None, logger: Optional[Logger] = None)`, with `LICENCE_FOLDER: ClassVar[str] = "licences"` and `distributions() -> List[str]`, the sorted names of the bundled runtime dependencies.

The archive folder of CI reaches the tests through the environment variable `HSCAFFOLD_FROZEN_ARCHIVE`, relative to the repository root (`build/archive`). The content tests skip when it is unset.
~~~~

### <a id="k07"></a>K07: FreezeSetup: the whole engine, its packs, adapters and templates in the build

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `packaging/freeze/freeze_setup.py`

**Done when:** After `uv sync --locked --group freeze --no-editable` and `uv run --no-sync python packaging/freeze/freeze_setup.py`, `HSCAFFOLD_FROZEN_BUILD=build/freeze uv run --no-sync pytest tests/packaging/freeze/binary tests/packaging/freeze/test_frozen_binary.py tests/packaging/freeze/grammar` passes on Linux; then `uv sync --locked`, `uv run pytest tests/packaging/freeze -n 2` passes and `uv run ruff check packaging/freeze/freeze_setup.py` prints no error.

**Brief:**

~~~~text
Make the frozen build of `packaging/freeze/freeze_setup.py` hold the whole engine, its first-party packs and adapters, their entry points and their templates. The binary tests of `tests/packaging/freeze/binary/` (written by K01) and the existing `tests/packaging/freeze/test_frozen_binary.py` must pass on a fresh build. This applies:

- [REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), criteria 2, 3, 4, 6 and 8;
- [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md);
- [REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md);
- [D17](docs/specs/06-decisions/distribution/d17-install-channels.md).

Steps:

1. Build it:
   ```bash
   uv sync --locked --group freeze --no-editable
   uv run --no-sync python packaging/freeze/freeze_setup.py
   HSCAFFOLD_FROZEN_BUILD=build/freeze uv run --no-sync pytest tests/packaging/freeze
   ```
2. For each failure, change only `FreezeSetup`, keeping its public surface pinned in `interface`. Likely fixes:
   - add `src/hscaffold/conf/` to `include_files` (as `lib/hscaffold/conf`) when cx_Freeze does not copy it as package data;
   - add a package that is loaded by name only to `PACKAGES`;
   - add a shipped pack to `PACKS`, with its `Notes:` in the docstring.
3. If the build already passes, leave the file unchanged and say so in your hand-off.
4. Finish with `uv sync --locked` to restore the development install.

If a failure comes from code in `src/hscaffold/` (for example `init` writing beside the binary, or a path that only works unfrozen), do not work around it: report it in `blocked_by` with the file and the failing test (TKT-19).

Keep the file's style: Google docstrings with `Notes:`, the two banners of 28 `#`, `typing` generics, lazy logging, British English. Never touch `pyproject.toml`, `uv.lock` or `.github/workflows/ci.yml`.

Interface (the tests and the code meet on it): packaging/freeze/freeze_setup.py, run as a file and loaded by path, never imported as a package. Its public surface is unchanged:

```python
class FreezeSetup:
    BUILD_FOLDER: ClassVar[str] = "build/freeze"
    PACKAGES: ClassVar[Tuple[str, ...]]  # at least ("hscaffold", "colorlog", "logging")
    PACKS: ClassVar[Tuple[Type[LanguagePack], ...]]  # (PythonPack, TypeScriptPack)
    DISTRIBUTION: ClassVar[str] = "harness-scaffold"

    def __init__(self, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None: ...
    def frozen_packages(self) -> List[str]: ...
    def freeze(self) -> None: ...  # cx_Freeze build_exe into root / BUILD_FOLDER; cx_Freeze's errors propagate
```

The frozen build it writes (`build/freeze` in CI), read by the tests through the environment variable `HSCAFFOLD_FROZEN_BUILD`, a path relative to the repository root:

- `<build>/hscaffold` and `<build>/hscaffold-registry-listing`, each with `.exe` on Windows;
- `<build>/lib/hscaffold/conf/`, holding every file of `src/hscaffold/conf/` (`app.yaml`, `logger.yaml`, `templates/<owner>/...`) at the same relative path, byte for byte;
- the `.dist-info` folder of `harness-scaffold` under `<build>/lib/`, so that `hscaffold.extension.registry.registry.Registry` finds the entry points declared in `pyproject.toml`.

Behaviour:

- Run from a copy of the build, with a `PATH` holding only the build folder and a folder holding only `git` (no Python):
  - `hscaffold --version` prints `hscaffold <version>` and exits 0;
  - `hscaffold init --config harness.yaml`, in a folder holding only `harness.yaml`, exits 0 and generates the same files as the Python package's console script `hscaffold` on the same `harness.yaml`.
- Running either command writes nothing in the build folder or outside the working folder and `HOME`.
- When `HSCAFFOLD_FROZEN_BUILD` is unset, the binary tests skip.
~~~~

### <a id="k08"></a>K08: The package-binaries workflow on Windows, macOS and Linux

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K09](#k09), [K10](#k10) |

**Files** (only this task may change them in its wave):

- `.github/workflows/package-binaries.yml`

**Done when:** `uv run pytest tests/packaging/freeze/workflow -n 2` passes, and `python3 -c "import yaml,sys; yaml.safe_load(open('.github/workflows/package-binaries.yml', encoding='utf-8'))"` exits 0.

**Brief:**

Create `.github/workflows/package-binaries.yml` exactly as pinned in `interface`, so that `tests/packaging/freeze/workflow/test_package_binaries.py` (written by K04) passes. It is the CI job of [REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md#tests): on a runner of each of Linux, Windows and macOS ([NFR-PLAT-02](docs/specs/05-non-functional/platforms.md)), it freezes the engine, puts the Apache-2.0 `LICENSE` and the licences of the bundled libraries into the build ([D8](docs/specs/06-decisions/vision/d8-apache-2-licence.md), [NFR-LIC-01](docs/specs/05-non-functional/licences-of-dependencies.md)), packs the archive ([D17](docs/specs/06-decisions/distribution/d17-install-channels.md)), runs `tests/packaging/freeze` on the build and the archive, and uploads the archive.

Take the conventions of the `freeze` job of `.github/workflows/ci.yml`: the action versions, `uv sync --locked --group freeze --no-editable` and `uv run --no-sync`. Do not change `ci.yml`.

The workflow:

- builds only the three systems of the roadmap, with no macOS x86-64 or Linux arm64 runner, which are Proposed;
- attaches nothing to a release (T9.07);
- signs nothing ([Q4](docs/specs/07-questions/q4-code-signing-of-the-binaries.md)).

Add a short comment above the job saying what it does, in British English, with no em dash.

Interface (the tests and the code meet on it): `.github/workflows/package-binaries.yml`, read with `yaml.safe_load`, where the key `on` loads as `True`:

- **`name`:** `"Package binaries"`.
- **`on`:**
  - `pull_request` with `paths` equal to `["packaging/**", "src/**", "tests/packaging/**", "pyproject.toml", "uv.lock", ".github/workflows/package-binaries.yml"]`;
  - `push` with `branches: ["develop", "master"]` and the same `paths`;
  - `workflow_dispatch` (empty, `null` or `{}`).
- **`permissions`:** `{"contents": "read"}`.
- **`jobs`:** one job, `binary`:
  - `name: "Binary · ${{ matrix.os }}"`;
  - `runs-on: "${{ matrix.os }}"`;
  - `timeout-minutes: 30`;
  - `strategy: {"fail-fast": False, "matrix": {"os": ["ubuntu-latest", "windows-latest", "macos-latest"]}}`.
- **`steps`**, in this order (eight steps):
  1. `{"uses": "actions/checkout@v5"}`
  2. `{"uses": "astral-sh/setup-uv@v6", "with": {"python-version": "3.11", "enable-cache": True}}`
  3. `name: "Install"`, `run: "uv sync --locked --group freeze --no-editable"`
  4. `name: "Freeze"`, `id: "freeze"`, `run: "uv run --no-sync python packaging/freeze/freeze_setup.py"`
  5. `name: "Licences"`, `run: "uv run --no-sync python packaging/freeze/bundled_licences.py"`
  6. `name: "Archive"`, `id: "archive"`, `run: "uv run --no-sync python packaging/freeze/build_archive.py"`
  7. `name: "Binary"`, `env: {"HSCAFFOLD_FROZEN_BUILD": "build/freeze", "HSCAFFOLD_FROZEN_ARCHIVE": "build/archive"}`, `run: "uv run --no-sync pytest tests/packaging/freeze"`
  8. `name: "Upload"`, `uses: "actions/upload-artifact@v4"`, `if: "always() && steps.archive.outcome == 'success'"`, `with: {"name": "hscaffold-${{ runner.os }}-${{ runner.arch }}", "path": "build/archive", "if-no-files-found": "error", "retention-days": 7}`
- **Named steps in order:** `["Install", "Freeze", "Licences", "Archive", "Binary", "Upload"]`.

### <a id="k09"></a>K09: README of packaging/: the binaries, their licences and their archive

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | none |

**Files** (only this task may change them in its wave):

- `packaging/README.md`
- `packaging/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder packaging` prints nothing.

**Brief:**

Update `packaging/README.md` to the shape of the `readme` skill (`.claude/skills/readme/`) and of its current text (TKT-29), for what T9.01 adds:

- **The licences.** `bundled_licences.py` (`BundledLicences`) copies `LICENSE` and the licence files of every bundled runtime dependency into `build/freeze/` (`licences/<name>/`, or a `NOTICE` when a dependency ships no file), and refuses a copyleft dependency.
- **The archive.** `build_archive.py` (`BuildArchive`) packs the build into `build/archive/hscaffold-<version>-<os>-<arch>`, a `.zip` on Windows and a `.tar.gz` elsewhere.
- **The workflow.** `.github/workflows/package-binaries.yml` builds and tests on Linux, Windows and macOS, and uploads the archive.
- **The binary tests.** The new sub-folders of `tests/packaging/freeze/` (`binary/`, `licence/`, `archive/`, `workflow/`) and the variables `HSCAFFOLD_FROZEN_BUILD` and `HSCAFFOLD_FROZEN_ARCHIVE`.

Update:

- the Status note: the archives and licences are built, while release attachment (T9.07), signing ([Q4](docs/specs/07-questions/q4-code-signing-of-the-binaries.md)), the channels and the timing target stay Proposed or later;
- the Mermaid flow (freeze, licences, archive, tests, upload);
- the steps of "How it works";
- the class table;
- Structure;
- Usage (the two new commands after the freeze);
- Testing.

Link [REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md), [D17](docs/specs/06-decisions/distribution/d17-install-channels.md), [D8](docs/specs/06-decisions/vision/d8-apache-2-licence.md), [NFR-LIC-01 and NFR-LIC-02](docs/specs/05-non-functional/licences-of-dependencies.md) and [NFR-PLAT-02](docs/specs/05-non-functional/platforms.md) with paths relative to `packaging/`.

Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder packaging`. British English, no em dash. Change no specification page.

### <a id="k10"></a>K10: README of .github/workflows/: the package-binaries workflow

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K08](#k08) | none |

**Files** (only this task may change them in its wave):

- `.github/workflows/README.md`
- `.github/workflows/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder .github/workflows` prints nothing.

**Brief:**

Update `.github/workflows/README.md` (TKT-29, the shape of the `readme` skill in `.claude/skills/readme/` and of its current text). Add the new workflow `package-binaries.yml`, keeping the other workflows' text as it is:

- its triggers (pull requests and pushes to `develop` and `master` that touch `packaging/`, `src/`, `tests/packaging/`, `pyproject.toml`, `uv.lock` or the workflow itself, and a manual run);
- its job `binary` on `ubuntu-latest`, `windows-latest` and `macos-latest`;
- its steps: install, freeze, licences, archive, tests on the build and the archive, upload of `build/archive` as `hscaffold-<os>-<arch>`;
- how it differs from the `freeze` job of `ci.yml`, which stays.

Add it to the Mermaid diagram and the structure listing. Link [REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md) and [D17](docs/specs/06-decisions/distribution/d17-install-channels.md) with paths relative to `.github/workflows/`, and say that attaching archives to a release is T9.07.

Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder .github/workflows`, or keep its `> No code graph: <why>` line if the folder has no code. British English, no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: the frozen binary runs init, finds its templates and writes nowhere else",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/freeze/binary/helpers.py",
      "tests/packaging/freeze/binary/test_init.py",
      "tests/packaging/freeze/binary/test_footprint.py",
      "tests/packaging/freeze/binary/test_template.py"
    ],
    "brief": "Write the tests that run the frozen build of `hscaffold` the way a user on a clean machine runs it. They apply [REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), acceptance criteria 2, 3, 4 and 8, and [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), criterion 4, on the platforms of [NFR-PLAT-02](docs/specs/05-non-functional/platforms.md). They follow the layout of [the repository layout](docs/specs/03-technical/repository-layout.md), where `packaging/` holds the cx_Freeze set-up.\n\nRead `tests/packaging/freeze/test_frozen_binary.py` first. It already covers `--version`, running it twice, and the registry against `pyproject.toml`. Do not duplicate or change it: that folder already holds 5 test files, so every new file goes in the sub-folder `tests/packaging/freeze/binary/`.\n\n- **`helpers.py`** holds module-level functions only, no class:\n  - `frozen_build(tmp_path)` skips when `HSCAFFOLD_FROZEN_BUILD` is unset. Otherwise it copies `<repo root>/<HSCAFFOLD_FROZEN_BUILD>` to `tmp_path/build` and returns the copy.\n  - `git_folder(tmp_path)` skips when `git` is missing. On Linux and macOS it returns a folder holding only a symbolic link named `git` to the real git. On Windows it returns the folder of `git.exe` when that folder holds no `python*` file, and skips otherwise.\n  - `environment(folders, home)` gives a minimal environment:\n    - `PATH` holds only the given folders.\n    - It sets `NO_COLOR=1`, `TERM=dumb` and `COLUMNS=120`.\n    - `HOME` and, on Windows, `USERPROFILE` point to `home`.\n    - On Windows it also copies `SYSTEMROOT`, `TEMP` and `TMP`.\n    - It asserts that `shutil.which(\"python\")` and `shutil.which(\"python3\")` find nothing on that `PATH`.\n  - `executable(build, name)` adds `.exe` on Windows.\n  - `run(program, arguments, cwd, env)` calls `subprocess.run` with `stdin=DEVNULL`, captured output and `timeout=900`.\n  - `tree(root)` maps each file's POSIX relative path to its bytes, leaving out `.git/`.\n  - `write_sample(folder)` writes the `harness.yaml` of `tests/e2e/replay/conftest.py` `harness_data` (python, github, project-management none, claude-code at project scope, the five modules) with `yaml.safe_dump(sort_keys=False)`.\n- **`test_init.py`, class `TestFrozenInit`:**\n  - Set up two folders both named `project`, one under `tmp_path/frozen` and one under `tmp_path/package`, each holding only `harness.yaml`.\n  - Run `hscaffold init --config harness.yaml` in the first with the frozen program, and in the second with the Python package's console script, found as `tests/e2e/replay/conftest.py` finds it (skip when missing).\n  - Both runs use `PATH` = the program's folder plus `git_folder`, and separate empty homes.\n  - Both exit 0, and `tree()` of the two folders is equal.\n  - If a generated file names the absolute path of the program that ran, replace that path with a placeholder in both trees before comparing, and say so in a comment.\n  - Add a test that the frozen `init` run twice on the same folder leaves the same tree (REQ-T01-03, [docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).\n- **`test_footprint.py`, class `TestFrozenFootprint`:** under `tmp_path`, create `build` (the copy), `home`, `work` and the git folder. Snapshot `tree()` of `build` and the list of `tmp_path`'s entries. Run the frozen `--version`, then `init --config harness.yaml` in `work`. Assert:\n  - `build` is unchanged byte for byte (no `__pycache__`, log or cache written beside the binary);\n  - `tmp_path` holds no new entry;\n  - only `work` and `home` changed.\n- **`test_template.py`, class `TestFrozenTemplates`:**\n  - Every file of `src/hscaffold/conf/` (including `templates/<owner>/...`) is in `<build>/lib/hscaffold/conf/` at the same relative path, with the same bytes.\n  - For each entry point of each `RegistryKind` group of `pyproject.toml`'s `[project.entry-points]`, whose target module sits in the package (`hscaffold.extension.pack.<name>...` or `hscaffold.extension.adapter.<kind>/<name>...`): when `src/hscaffold/conf/templates/<pack|adapter>/...` has a folder for that owner, the frozen copy has it too.\n\nTest rules (AGENT.md, Tests):\n\n- one `Test<Subject>` class per file, with no `__init__.py`;\n- tests named as sentences;\n- `from __future__ import annotations` first;\n- `typing` generics;\n- no `unittest.mock`;\n- every file opened with `encoding=\"utf-8\"`;\n- British English.\n\nWithout `HSCAFFOLD_FROZEN_BUILD` every test skips, so the normal suite stays green. If a behaviour cannot be tested without a file of another task, report it in `blocked_by` (TKT-19).\n\nInterface (the tests and the code meet on it): packaging/freeze/freeze_setup.py, run as a file and loaded by path, never imported as a package. Its public surface is unchanged:\n\n```python\nclass FreezeSetup:\n    BUILD_FOLDER: ClassVar[str] = \"build/freeze\"\n    PACKAGES: ClassVar[Tuple[str, ...]]  # at least (\"hscaffold\", \"colorlog\", \"logging\")\n    PACKS: ClassVar[Tuple[Type[LanguagePack], ...]]  # (PythonPack, TypeScriptPack)\n    DISTRIBUTION: ClassVar[str] = \"harness-scaffold\"\n\n    def __init__(self, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None: ...\n    def frozen_packages(self) -> List[str]: ...\n    def freeze(self) -> None: ...  # cx_Freeze build_exe into root / BUILD_FOLDER; cx_Freeze's errors propagate\n```\n\nThe frozen build it writes (`build/freeze` in CI), read by the tests through the environment variable `HSCAFFOLD_FROZEN_BUILD`, a path relative to the repository root:\n\n- `<build>/hscaffold` and `<build>/hscaffold-registry-listing`, each with `.exe` on Windows;\n- `<build>/lib/hscaffold/conf/`, holding every file of `src/hscaffold/conf/` (`app.yaml`, `logger.yaml`, `templates/<owner>/...`) at the same relative path, byte for byte;\n- the `.dist-info` folder of `harness-scaffold` under `<build>/lib/`, so that `hscaffold.extension.registry.registry.Registry` finds the entry points declared in `pyproject.toml`.\n\nBehaviour:\n\n- Run from a copy of the build, with a `PATH` holding only the build folder and a folder holding only `git` (no Python):\n  - `hscaffold --version` prints `hscaffold <version>` and exits 0;\n  - `hscaffold init --config harness.yaml`, in a folder holding only `harness.yaml`, exits 0 and generates the same files as the Python package's console script `hscaffold` on the same `harness.yaml`.\n- Running either command writes nothing in the build folder or outside the working folder and `HOME`.\n- When `HSCAFFOLD_FROZEN_BUILD` is unset, the binary tests skip.",
    "done_when": "`uv run pytest tests/packaging/freeze/binary -n 2` collects every test and skips them when `HSCAFFOLD_FROZEN_BUILD` is unset; `uv run ruff check tests/packaging/freeze/binary` and `uv run ruff format --check tests/packaging/freeze/binary` print no error; `uv run pytest tests/convention -n 2` passes.",
    "interface": "packaging/freeze/freeze_setup.py, run as a file and loaded by path, never imported as a package. Its public surface is unchanged:\n\n```python\nclass FreezeSetup:\n    BUILD_FOLDER: ClassVar[str] = \"build/freeze\"\n    PACKAGES: ClassVar[Tuple[str, ...]]  # at least (\"hscaffold\", \"colorlog\", \"logging\")\n    PACKS: ClassVar[Tuple[Type[LanguagePack], ...]]  # (PythonPack, TypeScriptPack)\n    DISTRIBUTION: ClassVar[str] = \"harness-scaffold\"\n\n    def __init__(self, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None: ...\n    def frozen_packages(self) -> List[str]: ...\n    def freeze(self) -> None: ...  # cx_Freeze build_exe into root / BUILD_FOLDER; cx_Freeze's errors propagate\n```\n\nThe frozen build it writes (`build/freeze` in CI), read by the tests through the environment variable `HSCAFFOLD_FROZEN_BUILD`, a path relative to the repository root:\n\n- `<build>/hscaffold` and `<build>/hscaffold-registry-listing`, each with `.exe` on Windows;\n- `<build>/lib/hscaffold/conf/`, holding every file of `src/hscaffold/conf/` (`app.yaml`, `logger.yaml`, `templates/<owner>/...`) at the same relative path, byte for byte;\n- the `.dist-info` folder of `harness-scaffold` under `<build>/lib/`, so that `hscaffold.extension.registry.registry.Registry` finds the entry points declared in `pyproject.toml`.\n\nBehaviour:\n\n- Run from a copy of the build, with a `PATH` holding only the build folder and a folder holding only `git` (no Python):\n  - `hscaffold --version` prints `hscaffold <version>` and exits 0;\n  - `hscaffold init --config harness.yaml`, in a folder holding only `harness.yaml`, exits 0 and generates the same files as the Python package's console script `hscaffold` on the same `harness.yaml`.\n- Running either command writes nothing in the build folder or outside the working folder and `HOME`.\n- When `HSCAFFOLD_FROZEN_BUILD` is unset, the binary tests skip.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: the licences of the bundled libraries",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/freeze/licence/test_bundled_licences.py"
    ],
    "brief": "Write `tests/packaging/freeze/licence/test_bundled_licences.py`, one class `TestBundledLicences`, for the new script `packaging/freeze/bundled_licences.py` pinned in `interface`. It puts the licences into the frozen build:\n\n- the Apache-2.0 `LICENSE` ([D8](docs/specs/06-decisions/vision/d8-apache-2-licence.md));\n- the licence files of every bundled library, as [REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md) criterion 7 asks;\n- it refuses a copyleft dependency, as [NFR-LIC-01 and NFR-LIC-02](docs/specs/05-non-functional/licences-of-dependencies.md) ask;\n- it can run again ([REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).\n\nLoad the module by path with `importlib.util.spec_from_file_location(\"bundled_licences_under_test\", ROOT / \"packaging\" / \"freeze\" / \"bundled_licences.py\")`, as `tests/packaging/freeze/grammar/test_frozen.py` does. The folder `packaging` must never be imported as a package.\n\nUse real fake distributions, never mocks. Write `*.dist-info/METADATA` files (with `Name`, `Version`, `Requires-Dist`, `License-Expression` or `License` or classifiers, and `License-File`), and the licence files beside them, in a `tmp_path` site folder. Then call `monkeypatch.syspath_prepend(site)` and `importlib.invalidate_caches()`, so that `importlib.metadata` finds them. Build `BundledLicences(root=<tmp root holding LICENSE and build/freeze/>, distribution=\"fake-engine\")`.\n\nTests, named as sentences:\n\n1. `distributions()` follows `Requires-Dist` transitively. It skips requirements with an `extra ==` marker and those not installed, leaves out the distribution itself, normalises names to lower case with `-`, sorts them and keeps no duplicates.\n2. `licence()` prefers `License-Expression`, then the first line of `License`, then the `License ::` classifiers.\n3. `files()` lists the `License-File` entries, else the `LICENSE*`, `LICENCE*`, `COPYING*` and `NOTICE*` files of the dist-info.\n4. `copyleft()` names a dependency under `GPL-3.0-only`, one under `LGPL-2.1-or-later`, one under `AGPL-3.0` and one with the classifier `License :: OSI Approved :: GNU General Public License v3 (GPLv3)`. It does not name MIT, BSD-3-Clause or Apache-2.0 ones.\n5. `write()` copies `root/LICENSE` to `target/LICENSE` byte for byte, and each dependency's files to `target/licences/<name>/<file name>`. It returns the sorted written paths.\n6. A dependency with no licence file but a declared licence gets `target/licences/<name>/NOTICE` holding `<name> <version>\\nLicence: <licence>\\n`.\n7. `write()` raises `ValueError` naming the package, its version and its licence in two cases, and then writes nothing: a copyleft dependency, or a dependency with neither a file nor a declared licence.\n8. `write()` twice gives the same tree, and a stale `licences/<old>/` folder is removed.\n9. `write()` raises `FileNotFoundError` when `root/LICENSE` or the target folder is missing.\n10. In the real environment, `BundledLicences().copyleft() == []` and `BundledLicences().distributions()` holds `pydantic`, `typer` and `pyyaml`.\n\nTest rules (AGENT.md, Tests): one class, no `__init__.py`, `pytest.mark.parametrize` for the copyleft cases, files opened with `encoding=\"utf-8\"`, British English.\n\nInterface (the tests and the code meet on it): `packaging/freeze/bundled_licences.py` is a script run as a file (`uv run --no-sync python packaging/freeze/bundled_licences.py`) and loaded by tests by path with `importlib.util.spec_from_file_location`. The folder `packaging` is never imported as a package. Its imports are the standard library only, plus `hscaffold.core.terminal.log.setup.LogSetup` and `hscaffold.core.terminal.log.mask.SecretMask`, used in `main()`.\n\n```python\nclass BundledLicences:\n    DISTRIBUTION: ClassVar[str] = \"harness-scaffold\"\n    BUILD_FOLDER: ClassVar[str] = \"build/freeze\"\n    LICENCE_FOLDER: ClassVar[str] = \"licences\"\n    NOTICE_NAME: ClassVar[str] = \"NOTICE\"\n    COPYLEFT_PATTERN: ClassVar[str]  # a regular expression matching GPL, LGPL, AGPL and SSPL identifiers and the GNU General, Lesser and Affero General Public License names\n\n    def __init__(self, root: Optional[Path] = None, distribution: Optional[str] = None, logger: Optional[Logger] = None) -> None: ...\n    def distributions(self) -> List[str]: ...\n    def licence(self, name: str) -> str: ...\n    def copyleft(self) -> List[str]: ...\n    def files(self, name: str) -> List[Path]: ...\n    def write(self, target: Optional[Path] = None) -> List[Path]: ...\n    @staticmethod\n    def main() -> None: ...\n```\n\nThe file ends with `if __name__ == \"__main__\": BundledLicences.main()`.\n\n- **`__init__`:** `root` is the repository root, `Path(__file__).resolve().parents[2]` when `None`. `distribution` is `DISTRIBUTION` when `None`. The logger is stored as `self.logger = logger if logger else getLogger(__name__)`.\n- **`distributions()`:** the sorted, lower-case, `-`-normalised names of the installed runtime closure of the distribution:\n  - every `Requires-Dist` without an `extra ==` marker, followed transitively;\n  - a requirement whose distribution is not installed is skipped;\n  - the distribution itself is left out, and there are no duplicates.\n- **`licence(name)`:** the licence one installed distribution declares. That is its `License-Expression`, else the first line of `License`, else its `License ::` classifiers joined with `\"; \"`, stripped. It returns `\"\"` when the distribution declares none.\n- **`copyleft()`:** the sorted names of `distributions()` whose `licence()` matches `COPYLEFT_PATTERN`.\n- **`files(name)`:** the absolute paths of the licence files of one installed distribution, sorted by file name. That is its `License-File` entries, else the files of its dist-info whose name starts with `LICENSE`, `LICENCE`, `COPYING` or `NOTICE` (case-insensitive).\n- **`write(target)`:** `target` is `root / BUILD_FOLDER` when `None`.\n  - It raises `FileNotFoundError` when `root / \"LICENSE\"` or `target` does not exist.\n  - It raises `ValueError` before writing anything when `copyleft()` is not empty, or when a distribution has neither a licence file nor a declared licence. The message names each package, its version and its licence, and is logged at `ERROR` just before the raise.\n  - Otherwise it copies `root/LICENSE` to `target/LICENSE` and replaces `target/LICENCE_FOLDER` with one folder per distribution, named after it. That folder holds the distribution's `files()`, by file name. For a distribution with no licence file, it holds instead one `NOTICE_NAME` file with `\"<name> <version>\\nLicence: <licence>\\n\"`, logged at `WARNING`.\n  - It returns the sorted paths written. Running it twice gives the same tree.\n- **`main()`:** calls `LogSetup(mask=SecretMask()).configure()`, then `BundledLicences().write()`, and logs at `INFO` the number of files written.",
    "done_when": "`uv run pytest tests/packaging/freeze/licence` collects the tests and fails only because `packaging/freeze/bundled_licences.py` does not exist yet; `uv run ruff check tests/packaging/freeze/licence` prints no error; `uv run pytest tests/convention -n 2` passes.",
    "interface": "`packaging/freeze/bundled_licences.py` is a script run as a file (`uv run --no-sync python packaging/freeze/bundled_licences.py`) and loaded by tests by path with `importlib.util.spec_from_file_location`. The folder `packaging` is never imported as a package. Its imports are the standard library only, plus `hscaffold.core.terminal.log.setup.LogSetup` and `hscaffold.core.terminal.log.mask.SecretMask`, used in `main()`.\n\n```python\nclass BundledLicences:\n    DISTRIBUTION: ClassVar[str] = \"harness-scaffold\"\n    BUILD_FOLDER: ClassVar[str] = \"build/freeze\"\n    LICENCE_FOLDER: ClassVar[str] = \"licences\"\n    NOTICE_NAME: ClassVar[str] = \"NOTICE\"\n    COPYLEFT_PATTERN: ClassVar[str]  # a regular expression matching GPL, LGPL, AGPL and SSPL identifiers and the GNU General, Lesser and Affero General Public License names\n\n    def __init__(self, root: Optional[Path] = None, distribution: Optional[str] = None, logger: Optional[Logger] = None) -> None: ...\n    def distributions(self) -> List[str]: ...\n    def licence(self, name: str) -> str: ...\n    def copyleft(self) -> List[str]: ...\n    def files(self, name: str) -> List[Path]: ...\n    def write(self, target: Optional[Path] = None) -> List[Path]: ...\n    @staticmethod\n    def main() -> None: ...\n```\n\nThe file ends with `if __name__ == \"__main__\": BundledLicences.main()`.\n\n- **`__init__`:** `root` is the repository root, `Path(__file__).resolve().parents[2]` when `None`. `distribution` is `DISTRIBUTION` when `None`. The logger is stored as `self.logger = logger if logger else getLogger(__name__)`.\n- **`distributions()`:** the sorted, lower-case, `-`-normalised names of the installed runtime closure of the distribution:\n  - every `Requires-Dist` without an `extra ==` marker, followed transitively;\n  - a requirement whose distribution is not installed is skipped;\n  - the distribution itself is left out, and there are no duplicates.\n- **`licence(name)`:** the licence one installed distribution declares. That is its `License-Expression`, else the first line of `License`, else its `License ::` classifiers joined with `\"; \"`, stripped. It returns `\"\"` when the distribution declares none.\n- **`copyleft()`:** the sorted names of `distributions()` whose `licence()` matches `COPYLEFT_PATTERN`.\n- **`files(name)`:** the absolute paths of the licence files of one installed distribution, sorted by file name. That is its `License-File` entries, else the files of its dist-info whose name starts with `LICENSE`, `LICENCE`, `COPYING` or `NOTICE` (case-insensitive).\n- **`write(target)`:** `target` is `root / BUILD_FOLDER` when `None`.\n  - It raises `FileNotFoundError` when `root / \"LICENSE\"` or `target` does not exist.\n  - It raises `ValueError` before writing anything when `copyleft()` is not empty, or when a distribution has neither a licence file nor a declared licence. The message names each package, its version and its licence, and is logged at `ERROR` just before the raise.\n  - Otherwise it copies `root/LICENSE` to `target/LICENSE` and replaces `target/LICENCE_FOLDER` with one folder per distribution, named after it. That folder holds the distribution's `files()`, by file name. For a distribution with no licence file, it holds instead one `NOTICE_NAME` file with `\"<name> <version>\\nLicence: <licence>\\n\"`, logged at `WARNING`.\n  - It returns the sorted paths written. Running it twice gives the same tree.\n- **`main()`:** calls `LogSetup(mask=SecretMask()).configure()`, then `BundledLicences().write()`, and logs at `INFO` the number of files written.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: the archive of the frozen build",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/freeze/archive/test_build_archive.py",
      "tests/packaging/freeze/archive/test_content.py"
    ],
    "brief": "Write the tests of the new script `packaging/freeze/build_archive.py` pinned in `interface`. It packs the frozen build into one archive per system, as asked by:\n\n- [REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md) criteria 1, 2, 6 and 7;\n- [D17](docs/specs/06-decisions/distribution/d17-install-channels.md), where the archives are what the other channels download;\n- [D8](docs/specs/06-decisions/vision/d8-apache-2-licence.md), the Apache-2.0 licence in the archive;\n- [NFR-LIC-01](docs/specs/05-non-functional/licences-of-dependencies.md).\n\nLoad the modules by path with `importlib.util.spec_from_file_location`, as `tests/packaging/freeze/grammar/test_frozen.py` does. Never import `packaging` as a package.\n\n- **`tests/packaging/freeze/archive/test_build_archive.py`, class `TestBuildArchive`.** It needs no frozen build: make a `tmp_path` root with `build/freeze/` holding a fake `hscaffold` (mode 0o755), `lib/x.txt`, `LICENSE` and `licences/a/LICENSE`. Tests:\n  1. `name()` is `hscaffold-<version>-<os>-<arch>`. Parametrize `system` over win32, darwin and linux, giving windows, macos and linux. Parametrize `machine` over x86_64, AMD64, arm64 and aarch64, giving x86_64 or arm64.\n  2. `name()` raises `ValueError` for an unknown system or machine.\n  3. `suffix()` is `.zip` for win32 and `.tar.gz` otherwise.\n  4. `write()` returns `root/build/archive/<name><suffix>`. Opened with `zipfile` or `tarfile`, it holds exactly the build's files below one top folder `<name>/`, with the same bytes. The tar keeps the executable bit of `hscaffold`.\n  5. `write()` twice replaces the archive, leaving one file in `build/archive/`.\n  6. `write()` raises `FileNotFoundError` when `build/freeze` is missing, and when it holds no `LICENSE`.\n- **`tests/packaging/freeze/archive/test_content.py`, class `TestArchiveContent`.** It checks the real archive built in CI and skips when the environment variable `HSCAFFOLD_FROZEN_ARCHIVE` is unset. That variable is a folder relative to the repository root, `build/archive` in CI.\n  - Assert the folder holds exactly one `.zip` or `.tar.gz`, and unpack it into `tmp_path`.\n  - Assert it has one top folder whose name starts with `hscaffold-`.\n  - Assert it holds `hscaffold` (`hscaffold.exe` on Windows), and a `LICENSE` with the same bytes as the repository's `LICENSE`.\n  - Assert it holds `licences/<name>/` with at least one file for each name of `BundledLicences().distributions()`.\n  - Run the unpacked `hscaffold --version` twice, with a `PATH` holding only its folder (assert no `python` or `python3` there), `NO_COLOR=1` and, on Windows, `SYSTEMROOT`, `TEMP`, `TMP` and `USERPROFILE`. It exits 0, prints `hscaffold <importlib.metadata.version(\"harness-scaffold\")>\\n`, and both runs give the same output (REQ-T01-03, [docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).\n\nTest rules (AGENT.md, Tests): one `Test` class per file, no `__init__.py`, tests named as sentences, files opened with `encoding=\"utf-8\"`, no mocks, British English.\n\nInterface (the tests and the code meet on it): `packaging/freeze/build_archive.py` is a script run as a file (`uv run --no-sync python packaging/freeze/build_archive.py`) and loaded by tests by path with `importlib.util.spec_from_file_location`. The folder `packaging` is never imported as a package. Its imports are the standard library only, plus `hscaffold.core.terminal.log.setup.LogSetup` and `hscaffold.core.terminal.log.mask.SecretMask`, used in `main()`.\n\n```python\nclass BuildArchive:\n    DISTRIBUTION: ClassVar[str] = \"harness-scaffold\"\n    PROGRAM: ClassVar[str] = \"hscaffold\"\n    BUILD_FOLDER: ClassVar[str] = \"build/freeze\"\n    ARCHIVE_FOLDER: ClassVar[str] = \"build/archive\"\n    SYSTEMS: ClassVar[Dict[str, str]] = {\"win32\": \"windows\", \"darwin\": \"macos\", \"linux\": \"linux\"}\n    MACHINES: ClassVar[Dict[str, str]] = {\"x86_64\": \"x86_64\", \"amd64\": \"x86_64\", \"arm64\": \"arm64\", \"aarch64\": \"arm64\"}\n\n    def __init__(self, root: Optional[Path] = None, version: Optional[str] = None, system: Optional[str] = None, machine: Optional[str] = None, logger: Optional[Logger] = None) -> None: ...\n    def name(self) -> str: ...\n    def suffix(self) -> str: ...\n    def write(self) -> Path: ...\n    @staticmethod\n    def main() -> None: ...\n```\n\nThe file ends with `if __name__ == \"__main__\": BuildArchive.main()`.\n\n- **`__init__`:** `root` is `Path(__file__).resolve().parents[2]` when `None`. `version` is `importlib.metadata.version(DISTRIBUTION)` when `None`. `system` is `sys.platform` when `None`. `machine` is `platform.machine()` when `None`. The logger is stored as `self.logger = logger if logger else getLogger(__name__)`.\n- **`name()`:** `f\"{PROGRAM}-{version}-{SYSTEMS[system]}-{MACHINES[machine.lower()]}\"`. It raises `ValueError`, logged at `ERROR`, when `system` is not a key of `SYSTEMS` or `machine.lower()` is not a key of `MACHINES`.\n- **`suffix()`:** `\".zip\"` when `system` is `\"win32\"`, `\".tar.gz\"` otherwise.\n- **`write()`:** writes `root / ARCHIVE_FOLDER / (name() + suffix())`.\n  - The archive has one top folder `name()/`, holding every file of `root / BUILD_FOLDER` at the same relative path. A `.tar.gz` keeps the file modes.\n  - It creates `ARCHIVE_FOLDER` and replaces an archive of the same name. It returns the archive's absolute path.\n  - It raises `FileNotFoundError` (logged at `ERROR`) when the build folder is missing or holds no `LICENSE` file, and `ValueError` as `name()` does.\n- **`main()`:** calls `LogSetup(mask=SecretMask()).configure()`, then `BuildArchive().write()`, and logs the path at `INFO`.\n\nAlso used by `test_content.py`: `packaging/freeze/bundled_licences.py`, class `BundledLicences(root: Optional[Path] = None, distribution: Optional[str] = None, logger: Optional[Logger] = None)`, with `LICENCE_FOLDER: ClassVar[str] = \"licences\"` and `distributions() -> List[str]`, the sorted names of the bundled runtime dependencies.\n\nThe archive folder of CI reaches the tests through the environment variable `HSCAFFOLD_FROZEN_ARCHIVE`, relative to the repository root (`build/archive`). The content tests skip when it is unset.",
    "done_when": "`uv run pytest tests/packaging/freeze/archive` collects the tests, `test_content.py` skips without `HSCAFFOLD_FROZEN_ARCHIVE`, and `test_build_archive.py` fails only because `packaging/freeze/build_archive.py` does not exist yet; `uv run ruff check tests/packaging/freeze/archive` prints no error; `uv run pytest tests/convention -n 2` passes.",
    "interface": "`packaging/freeze/build_archive.py` is a script run as a file (`uv run --no-sync python packaging/freeze/build_archive.py`) and loaded by tests by path with `importlib.util.spec_from_file_location`. The folder `packaging` is never imported as a package. Its imports are the standard library only, plus `hscaffold.core.terminal.log.setup.LogSetup` and `hscaffold.core.terminal.log.mask.SecretMask`, used in `main()`.\n\n```python\nclass BuildArchive:\n    DISTRIBUTION: ClassVar[str] = \"harness-scaffold\"\n    PROGRAM: ClassVar[str] = \"hscaffold\"\n    BUILD_FOLDER: ClassVar[str] = \"build/freeze\"\n    ARCHIVE_FOLDER: ClassVar[str] = \"build/archive\"\n    SYSTEMS: ClassVar[Dict[str, str]] = {\"win32\": \"windows\", \"darwin\": \"macos\", \"linux\": \"linux\"}\n    MACHINES: ClassVar[Dict[str, str]] = {\"x86_64\": \"x86_64\", \"amd64\": \"x86_64\", \"arm64\": \"arm64\", \"aarch64\": \"arm64\"}\n\n    def __init__(self, root: Optional[Path] = None, version: Optional[str] = None, system: Optional[str] = None, machine: Optional[str] = None, logger: Optional[Logger] = None) -> None: ...\n    def name(self) -> str: ...\n    def suffix(self) -> str: ...\n    def write(self) -> Path: ...\n    @staticmethod\n    def main() -> None: ...\n```\n\nThe file ends with `if __name__ == \"__main__\": BuildArchive.main()`.\n\n- **`__init__`:** `root` is `Path(__file__).resolve().parents[2]` when `None`. `version` is `importlib.metadata.version(DISTRIBUTION)` when `None`. `system` is `sys.platform` when `None`. `machine` is `platform.machine()` when `None`. The logger is stored as `self.logger = logger if logger else getLogger(__name__)`.\n- **`name()`:** `f\"{PROGRAM}-{version}-{SYSTEMS[system]}-{MACHINES[machine.lower()]}\"`. It raises `ValueError`, logged at `ERROR`, when `system` is not a key of `SYSTEMS` or `machine.lower()` is not a key of `MACHINES`.\n- **`suffix()`:** `\".zip\"` when `system` is `\"win32\"`, `\".tar.gz\"` otherwise.\n- **`write()`:** writes `root / ARCHIVE_FOLDER / (name() + suffix())`.\n  - The archive has one top folder `name()/`, holding every file of `root / BUILD_FOLDER` at the same relative path. A `.tar.gz` keeps the file modes.\n  - It creates `ARCHIVE_FOLDER` and replaces an archive of the same name. It returns the archive's absolute path.\n  - It raises `FileNotFoundError` (logged at `ERROR`) when the build folder is missing or holds no `LICENSE` file, and `ValueError` as `name()` does.\n- **`main()`:** calls `LogSetup(mask=SecretMask()).configure()`, then `BuildArchive().write()`, and logs the path at `INFO`.\n\nAlso used by `test_content.py`: `packaging/freeze/bundled_licences.py`, class `BundledLicences(root: Optional[Path] = None, distribution: Optional[str] = None, logger: Optional[Logger] = None)`, with `LICENCE_FOLDER: ClassVar[str] = \"licences\"` and `distributions() -> List[str]`, the sorted names of the bundled runtime dependencies.\n\nThe archive folder of CI reaches the tests through the environment variable `HSCAFFOLD_FROZEN_ARCHIVE`, relative to the repository root (`build/archive`). The content tests skip when it is unset.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: the package-binaries workflow",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/freeze/workflow/test_package_binaries.py"
    ],
    "brief": "Write `tests/packaging/freeze/workflow/test_package_binaries.py`, one class `TestPackageBinariesWorkflow`. It reads `.github/workflows/package-binaries.yml` with `yaml.safe_load` and checks the shape pinned in `interface`: the CI job that builds and tests the binary on a runner of each of Windows, macOS and Linux. That job is the test [REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md#tests) asks for, on the systems of [NFR-PLAT-02](docs/specs/05-non-functional/platforms.md).\n\nModel the test on `tests/packaging/freeze/test_job.py`, with fixtures `workflow`, `job` and `steps` and a helper that finds one named step. PyYAML reads the key `on` as `True`, so read the triggers with `workflow.get(\"on\", workflow.get(True))`.\n\nOne test per pinned fact:\n\n- the name;\n- the triggers and their paths;\n- the permissions;\n- the job's keys;\n- `fail-fast` false;\n- the three runners;\n- the checkout and setup-uv steps;\n- each named step's `run`, `id` and `env`;\n- the upload's `if` and `with`;\n- the order of the named steps.\n\nDo not test or change `.github/workflows/ci.yml` or `tests/packaging/freeze/test_job.py`. Test rules (AGENT.md, Tests): one class, no `__init__.py`, tests named as sentences, `pytest.mark.parametrize` for cases of one behaviour, `encoding=\"utf-8\"`.\n\nInterface (the tests and the code meet on it): `.github/workflows/package-binaries.yml`, read with `yaml.safe_load`, where the key `on` loads as `True`:\n\n- **`name`:** `\"Package binaries\"`.\n- **`on`:**\n  - `pull_request` with `paths` equal to `[\"packaging/**\", \"src/**\", \"tests/packaging/**\", \"pyproject.toml\", \"uv.lock\", \".github/workflows/package-binaries.yml\"]`;\n  - `push` with `branches: [\"develop\", \"master\"]` and the same `paths`;\n  - `workflow_dispatch` (empty, `null` or `{}`).\n- **`permissions`:** `{\"contents\": \"read\"}`.\n- **`jobs`:** one job, `binary`:\n  - `name: \"Binary · ${{ matrix.os }}\"`;\n  - `runs-on: \"${{ matrix.os }}\"`;\n  - `timeout-minutes: 30`;\n  - `strategy: {\"fail-fast\": False, \"matrix\": {\"os\": [\"ubuntu-latest\", \"windows-latest\", \"macos-latest\"]}}`.\n- **`steps`**, in this order (eight steps):\n  1. `{\"uses\": \"actions/checkout@v5\"}`\n  2. `{\"uses\": \"astral-sh/setup-uv@v6\", \"with\": {\"python-version\": \"3.11\", \"enable-cache\": True}}`\n  3. `name: \"Install\"`, `run: \"uv sync --locked --group freeze --no-editable\"`\n  4. `name: \"Freeze\"`, `id: \"freeze\"`, `run: \"uv run --no-sync python packaging/freeze/freeze_setup.py\"`\n  5. `name: \"Licences\"`, `run: \"uv run --no-sync python packaging/freeze/bundled_licences.py\"`\n  6. `name: \"Archive\"`, `id: \"archive\"`, `run: \"uv run --no-sync python packaging/freeze/build_archive.py\"`\n  7. `name: \"Binary\"`, `env: {\"HSCAFFOLD_FROZEN_BUILD\": \"build/freeze\", \"HSCAFFOLD_FROZEN_ARCHIVE\": \"build/archive\"}`, `run: \"uv run --no-sync pytest tests/packaging/freeze\"`\n  8. `name: \"Upload\"`, `uses: \"actions/upload-artifact@v4\"`, `if: \"always() && steps.archive.outcome == 'success'\"`, `with: {\"name\": \"hscaffold-${{ runner.os }}-${{ runner.arch }}\", \"path\": \"build/archive\", \"if-no-files-found\": \"error\", \"retention-days\": 7}`\n- **Named steps in order:** `[\"Install\", \"Freeze\", \"Licences\", \"Archive\", \"Binary\", \"Upload\"]`.",
    "done_when": "`uv run pytest tests/packaging/freeze/workflow` collects the tests and fails only because `.github/workflows/package-binaries.yml` does not exist yet; `uv run ruff check tests/packaging/freeze/workflow` prints no error; `uv run pytest tests/convention -n 2` passes.",
    "interface": "`.github/workflows/package-binaries.yml`, read with `yaml.safe_load`, where the key `on` loads as `True`:\n\n- **`name`:** `\"Package binaries\"`.\n- **`on`:**\n  - `pull_request` with `paths` equal to `[\"packaging/**\", \"src/**\", \"tests/packaging/**\", \"pyproject.toml\", \"uv.lock\", \".github/workflows/package-binaries.yml\"]`;\n  - `push` with `branches: [\"develop\", \"master\"]` and the same `paths`;\n  - `workflow_dispatch` (empty, `null` or `{}`).\n- **`permissions`:** `{\"contents\": \"read\"}`.\n- **`jobs`:** one job, `binary`:\n  - `name: \"Binary · ${{ matrix.os }}\"`;\n  - `runs-on: \"${{ matrix.os }}\"`;\n  - `timeout-minutes: 30`;\n  - `strategy: {\"fail-fast\": False, \"matrix\": {\"os\": [\"ubuntu-latest\", \"windows-latest\", \"macos-latest\"]}}`.\n- **`steps`**, in this order (eight steps):\n  1. `{\"uses\": \"actions/checkout@v5\"}`\n  2. `{\"uses\": \"astral-sh/setup-uv@v6\", \"with\": {\"python-version\": \"3.11\", \"enable-cache\": True}}`\n  3. `name: \"Install\"`, `run: \"uv sync --locked --group freeze --no-editable\"`\n  4. `name: \"Freeze\"`, `id: \"freeze\"`, `run: \"uv run --no-sync python packaging/freeze/freeze_setup.py\"`\n  5. `name: \"Licences\"`, `run: \"uv run --no-sync python packaging/freeze/bundled_licences.py\"`\n  6. `name: \"Archive\"`, `id: \"archive\"`, `run: \"uv run --no-sync python packaging/freeze/build_archive.py\"`\n  7. `name: \"Binary\"`, `env: {\"HSCAFFOLD_FROZEN_BUILD\": \"build/freeze\", \"HSCAFFOLD_FROZEN_ARCHIVE\": \"build/archive\"}`, `run: \"uv run --no-sync pytest tests/packaging/freeze\"`\n  8. `name: \"Upload\"`, `uses: \"actions/upload-artifact@v4\"`, `if: \"always() && steps.archive.outcome == 'success'\"`, `with: {\"name\": \"hscaffold-${{ runner.os }}-${{ runner.arch }}\", \"path\": \"build/archive\", \"if-no-files-found\": \"error\", \"retention-days\": 7}`\n- **Named steps in order:** `[\"Install\", \"Freeze\", \"Licences\", \"Archive\", \"Binary\", \"Upload\"]`.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "BundledLicences: the licences of the bundled libraries in the build",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "packaging/freeze/bundled_licences.py"
    ],
    "brief": "Create `packaging/freeze/bundled_licences.py`, class `BundledLicences`, exactly as pinned in `interface`, so that `tests/packaging/freeze/licence/test_bundled_licences.py` (written by K02) passes. The script writes into the frozen build:\n\n- the Apache-2.0 `LICENSE` ([D8](docs/specs/06-decisions/vision/d8-apache-2-licence.md));\n- the licence files of every bundled runtime dependency ([REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), criterion 7).\n\nIt refuses a copyleft dependency, as [NFR-LIC-01 and NFR-LIC-02](docs/specs/05-non-functional/licences-of-dependencies.md) ask, and running it again gives the same tree ([REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).\n\nWrite it like `packaging/freeze/registry_listing_entry.py` and `freeze_setup.py`:\n\n- `from __future__ import annotations` first, then the commented import groups;\n- a Google docstring on the class and every method, with `Attributes:`, `Args:`, `Returns:` and `Raises:`;\n- the two banners of 28 `#`, sync methods before async ones;\n- `typing` generics, never a `|` union, `Any` or `object`;\n- every file opened with `encoding=\"utf-8\"`;\n- lazy logging, `ERROR` just before each `raise`, `WARNING` for the `NOTICE` fallback;\n- one sentence per message line;\n- British English;\n- nothing at module level but the imports, the class and the `__main__` block.\n\nUse `importlib.metadata` only, and never import the PyPI library `packaging`: the repository's `packaging/` folder would shadow it. Parse `Requires-Dist` names with a regular expression, and leave out a requirement whose marker holds `extra`.\n\nInterface (the tests and the code meet on it): `packaging/freeze/bundled_licences.py` is a script run as a file (`uv run --no-sync python packaging/freeze/bundled_licences.py`) and loaded by tests by path with `importlib.util.spec_from_file_location`. The folder `packaging` is never imported as a package. Its imports are the standard library only, plus `hscaffold.core.terminal.log.setup.LogSetup` and `hscaffold.core.terminal.log.mask.SecretMask`, used in `main()`.\n\n```python\nclass BundledLicences:\n    DISTRIBUTION: ClassVar[str] = \"harness-scaffold\"\n    BUILD_FOLDER: ClassVar[str] = \"build/freeze\"\n    LICENCE_FOLDER: ClassVar[str] = \"licences\"\n    NOTICE_NAME: ClassVar[str] = \"NOTICE\"\n    COPYLEFT_PATTERN: ClassVar[str]  # a regular expression matching GPL, LGPL, AGPL and SSPL identifiers and the GNU General, Lesser and Affero General Public License names\n\n    def __init__(self, root: Optional[Path] = None, distribution: Optional[str] = None, logger: Optional[Logger] = None) -> None: ...\n    def distributions(self) -> List[str]: ...\n    def licence(self, name: str) -> str: ...\n    def copyleft(self) -> List[str]: ...\n    def files(self, name: str) -> List[Path]: ...\n    def write(self, target: Optional[Path] = None) -> List[Path]: ...\n    @staticmethod\n    def main() -> None: ...\n```\n\nThe file ends with `if __name__ == \"__main__\": BundledLicences.main()`.\n\n- **`__init__`:** `root` is the repository root, `Path(__file__).resolve().parents[2]` when `None`. `distribution` is `DISTRIBUTION` when `None`. The logger is stored as `self.logger = logger if logger else getLogger(__name__)`.\n- **`distributions()`:** the sorted, lower-case, `-`-normalised names of the installed runtime closure of the distribution:\n  - every `Requires-Dist` without an `extra ==` marker, followed transitively;\n  - a requirement whose distribution is not installed is skipped;\n  - the distribution itself is left out, and there are no duplicates.\n- **`licence(name)`:** the licence one installed distribution declares. That is its `License-Expression`, else the first line of `License`, else its `License ::` classifiers joined with `\"; \"`, stripped. It returns `\"\"` when the distribution declares none.\n- **`copyleft()`:** the sorted names of `distributions()` whose `licence()` matches `COPYLEFT_PATTERN`.\n- **`files(name)`:** the absolute paths of the licence files of one installed distribution, sorted by file name. That is its `License-File` entries, else the files of its dist-info whose name starts with `LICENSE`, `LICENCE`, `COPYING` or `NOTICE` (case-insensitive).\n- **`write(target)`:** `target` is `root / BUILD_FOLDER` when `None`.\n  - It raises `FileNotFoundError` when `root / \"LICENSE\"` or `target` does not exist.\n  - It raises `ValueError` before writing anything when `copyleft()` is not empty, or when a distribution has neither a licence file nor a declared licence. The message names each package, its version and its licence, and is logged at `ERROR` just before the raise.\n  - Otherwise it copies `root/LICENSE` to `target/LICENSE` and replaces `target/LICENCE_FOLDER` with one folder per distribution, named after it. That folder holds the distribution's `files()`, by file name. For a distribution with no licence file, it holds instead one `NOTICE_NAME` file with `\"<name> <version>\\nLicence: <licence>\\n\"`, logged at `WARNING`.\n  - It returns the sorted paths written. Running it twice gives the same tree.\n- **`main()`:** calls `LogSetup(mask=SecretMask()).configure()`, then `BundledLicences().write()`, and logs at `INFO` the number of files written.",
    "done_when": "`uv run pytest tests/packaging/freeze/licence -n 2` passes; `uv run ruff check packaging/freeze/bundled_licences.py`, `uv run ruff format --check packaging/freeze/bundled_licences.py` and `uv run mypy packaging/freeze/bundled_licences.py` print no error; `uv run --no-sync python packaging/freeze/bundled_licences.py` exits non-zero with a `FileNotFoundError` when `build/freeze` is missing.",
    "interface": "`packaging/freeze/bundled_licences.py` is a script run as a file (`uv run --no-sync python packaging/freeze/bundled_licences.py`) and loaded by tests by path with `importlib.util.spec_from_file_location`. The folder `packaging` is never imported as a package. Its imports are the standard library only, plus `hscaffold.core.terminal.log.setup.LogSetup` and `hscaffold.core.terminal.log.mask.SecretMask`, used in `main()`.\n\n```python\nclass BundledLicences:\n    DISTRIBUTION: ClassVar[str] = \"harness-scaffold\"\n    BUILD_FOLDER: ClassVar[str] = \"build/freeze\"\n    LICENCE_FOLDER: ClassVar[str] = \"licences\"\n    NOTICE_NAME: ClassVar[str] = \"NOTICE\"\n    COPYLEFT_PATTERN: ClassVar[str]  # a regular expression matching GPL, LGPL, AGPL and SSPL identifiers and the GNU General, Lesser and Affero General Public License names\n\n    def __init__(self, root: Optional[Path] = None, distribution: Optional[str] = None, logger: Optional[Logger] = None) -> None: ...\n    def distributions(self) -> List[str]: ...\n    def licence(self, name: str) -> str: ...\n    def copyleft(self) -> List[str]: ...\n    def files(self, name: str) -> List[Path]: ...\n    def write(self, target: Optional[Path] = None) -> List[Path]: ...\n    @staticmethod\n    def main() -> None: ...\n```\n\nThe file ends with `if __name__ == \"__main__\": BundledLicences.main()`.\n\n- **`__init__`:** `root` is the repository root, `Path(__file__).resolve().parents[2]` when `None`. `distribution` is `DISTRIBUTION` when `None`. The logger is stored as `self.logger = logger if logger else getLogger(__name__)`.\n- **`distributions()`:** the sorted, lower-case, `-`-normalised names of the installed runtime closure of the distribution:\n  - every `Requires-Dist` without an `extra ==` marker, followed transitively;\n  - a requirement whose distribution is not installed is skipped;\n  - the distribution itself is left out, and there are no duplicates.\n- **`licence(name)`:** the licence one installed distribution declares. That is its `License-Expression`, else the first line of `License`, else its `License ::` classifiers joined with `\"; \"`, stripped. It returns `\"\"` when the distribution declares none.\n- **`copyleft()`:** the sorted names of `distributions()` whose `licence()` matches `COPYLEFT_PATTERN`.\n- **`files(name)`:** the absolute paths of the licence files of one installed distribution, sorted by file name. That is its `License-File` entries, else the files of its dist-info whose name starts with `LICENSE`, `LICENCE`, `COPYING` or `NOTICE` (case-insensitive).\n- **`write(target)`:** `target` is `root / BUILD_FOLDER` when `None`.\n  - It raises `FileNotFoundError` when `root / \"LICENSE\"` or `target` does not exist.\n  - It raises `ValueError` before writing anything when `copyleft()` is not empty, or when a distribution has neither a licence file nor a declared licence. The message names each package, its version and its licence, and is logged at `ERROR` just before the raise.\n  - Otherwise it copies `root/LICENSE` to `target/LICENSE` and replaces `target/LICENCE_FOLDER` with one folder per distribution, named after it. That folder holds the distribution's `files()`, by file name. For a distribution with no licence file, it holds instead one `NOTICE_NAME` file with `\"<name> <version>\\nLicence: <licence>\\n\"`, logged at `WARNING`.\n  - It returns the sorted paths written. Running it twice gives the same tree.\n- **`main()`:** calls `LogSetup(mask=SecretMask()).configure()`, then `BundledLicences().write()`, and logs at `INFO` the number of files written.",
    "wave": 2
  },
  {
    "id": "K06",
    "title": "BuildArchive: one archive of the frozen build per system",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "packaging/freeze/build_archive.py"
    ],
    "brief": "Create `packaging/freeze/build_archive.py`, class `BuildArchive`, exactly as pinned in `interface`, so that `tests/packaging/freeze/archive/test_build_archive.py` (written by K03) passes, and `test_content.py` passes in the workflow. The script packs `build/freeze` into one archive per system: the single download that the channels of [D17](docs/specs/06-decisions/distribution/d17-install-channels.md) ship, as [REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md) asks (criteria 1, 2 and 7). It carries the Apache-2.0 `LICENSE` ([D8](docs/specs/06-decisions/vision/d8-apache-2-licence.md), [NFR-LIC-01](docs/specs/05-non-functional/licences-of-dependencies.md)).\n\n- The name `hscaffold-<version>-<os>-<arch>` is Proposed in REQ-T10-01. It is used here only for the CI artefact, and T9.07 applies it to releases.\n- Use `zipfile` on Windows and `tarfile` (gzip) elsewhere, keeping file modes, so that the unpacked `hscaffold` stays executable.\n- `write()` can run again ([REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)): it replaces the archive of the same name.\n\nWrite it like `packaging/freeze/registry_listing_entry.py`:\n\n- `from __future__ import annotations` and the import groups;\n- a Google docstring on the class and every method, with every section that applies;\n- the two banners of 28 `#`;\n- `typing` generics, never a `|` union, `Any` or `object`;\n- lazy logging, `ERROR` just before each `raise`;\n- British English;\n- nothing at module level but the imports, the class and the `__main__` block.\n\nNever import the PyPI library `packaging`.\n\nInterface (the tests and the code meet on it): `packaging/freeze/build_archive.py` is a script run as a file (`uv run --no-sync python packaging/freeze/build_archive.py`) and loaded by tests by path with `importlib.util.spec_from_file_location`. The folder `packaging` is never imported as a package. Its imports are the standard library only, plus `hscaffold.core.terminal.log.setup.LogSetup` and `hscaffold.core.terminal.log.mask.SecretMask`, used in `main()`.\n\n```python\nclass BuildArchive:\n    DISTRIBUTION: ClassVar[str] = \"harness-scaffold\"\n    PROGRAM: ClassVar[str] = \"hscaffold\"\n    BUILD_FOLDER: ClassVar[str] = \"build/freeze\"\n    ARCHIVE_FOLDER: ClassVar[str] = \"build/archive\"\n    SYSTEMS: ClassVar[Dict[str, str]] = {\"win32\": \"windows\", \"darwin\": \"macos\", \"linux\": \"linux\"}\n    MACHINES: ClassVar[Dict[str, str]] = {\"x86_64\": \"x86_64\", \"amd64\": \"x86_64\", \"arm64\": \"arm64\", \"aarch64\": \"arm64\"}\n\n    def __init__(self, root: Optional[Path] = None, version: Optional[str] = None, system: Optional[str] = None, machine: Optional[str] = None, logger: Optional[Logger] = None) -> None: ...\n    def name(self) -> str: ...\n    def suffix(self) -> str: ...\n    def write(self) -> Path: ...\n    @staticmethod\n    def main() -> None: ...\n```\n\nThe file ends with `if __name__ == \"__main__\": BuildArchive.main()`.\n\n- **`__init__`:** `root` is `Path(__file__).resolve().parents[2]` when `None`. `version` is `importlib.metadata.version(DISTRIBUTION)` when `None`. `system` is `sys.platform` when `None`. `machine` is `platform.machine()` when `None`. The logger is stored as `self.logger = logger if logger else getLogger(__name__)`.\n- **`name()`:** `f\"{PROGRAM}-{version}-{SYSTEMS[system]}-{MACHINES[machine.lower()]}\"`. It raises `ValueError`, logged at `ERROR`, when `system` is not a key of `SYSTEMS` or `machine.lower()` is not a key of `MACHINES`.\n- **`suffix()`:** `\".zip\"` when `system` is `\"win32\"`, `\".tar.gz\"` otherwise.\n- **`write()`:** writes `root / ARCHIVE_FOLDER / (name() + suffix())`.\n  - The archive has one top folder `name()/`, holding every file of `root / BUILD_FOLDER` at the same relative path. A `.tar.gz` keeps the file modes.\n  - It creates `ARCHIVE_FOLDER` and replaces an archive of the same name. It returns the archive's absolute path.\n  - It raises `FileNotFoundError` (logged at `ERROR`) when the build folder is missing or holds no `LICENSE` file, and `ValueError` as `name()` does.\n- **`main()`:** calls `LogSetup(mask=SecretMask()).configure()`, then `BuildArchive().write()`, and logs the path at `INFO`.\n\nAlso used by `test_content.py`: `packaging/freeze/bundled_licences.py`, class `BundledLicences(root: Optional[Path] = None, distribution: Optional[str] = None, logger: Optional[Logger] = None)`, with `LICENCE_FOLDER: ClassVar[str] = \"licences\"` and `distributions() -> List[str]`, the sorted names of the bundled runtime dependencies.\n\nThe archive folder of CI reaches the tests through the environment variable `HSCAFFOLD_FROZEN_ARCHIVE`, relative to the repository root (`build/archive`). The content tests skip when it is unset.",
    "done_when": "`uv run pytest tests/packaging/freeze/archive -n 2` passes (`test_content.py` skipping without `HSCAFFOLD_FROZEN_ARCHIVE`); `uv run ruff check packaging/freeze/build_archive.py`, `uv run ruff format --check packaging/freeze/build_archive.py` and `uv run mypy packaging/freeze/build_archive.py` print no error.",
    "interface": "`packaging/freeze/build_archive.py` is a script run as a file (`uv run --no-sync python packaging/freeze/build_archive.py`) and loaded by tests by path with `importlib.util.spec_from_file_location`. The folder `packaging` is never imported as a package. Its imports are the standard library only, plus `hscaffold.core.terminal.log.setup.LogSetup` and `hscaffold.core.terminal.log.mask.SecretMask`, used in `main()`.\n\n```python\nclass BuildArchive:\n    DISTRIBUTION: ClassVar[str] = \"harness-scaffold\"\n    PROGRAM: ClassVar[str] = \"hscaffold\"\n    BUILD_FOLDER: ClassVar[str] = \"build/freeze\"\n    ARCHIVE_FOLDER: ClassVar[str] = \"build/archive\"\n    SYSTEMS: ClassVar[Dict[str, str]] = {\"win32\": \"windows\", \"darwin\": \"macos\", \"linux\": \"linux\"}\n    MACHINES: ClassVar[Dict[str, str]] = {\"x86_64\": \"x86_64\", \"amd64\": \"x86_64\", \"arm64\": \"arm64\", \"aarch64\": \"arm64\"}\n\n    def __init__(self, root: Optional[Path] = None, version: Optional[str] = None, system: Optional[str] = None, machine: Optional[str] = None, logger: Optional[Logger] = None) -> None: ...\n    def name(self) -> str: ...\n    def suffix(self) -> str: ...\n    def write(self) -> Path: ...\n    @staticmethod\n    def main() -> None: ...\n```\n\nThe file ends with `if __name__ == \"__main__\": BuildArchive.main()`.\n\n- **`__init__`:** `root` is `Path(__file__).resolve().parents[2]` when `None`. `version` is `importlib.metadata.version(DISTRIBUTION)` when `None`. `system` is `sys.platform` when `None`. `machine` is `platform.machine()` when `None`. The logger is stored as `self.logger = logger if logger else getLogger(__name__)`.\n- **`name()`:** `f\"{PROGRAM}-{version}-{SYSTEMS[system]}-{MACHINES[machine.lower()]}\"`. It raises `ValueError`, logged at `ERROR`, when `system` is not a key of `SYSTEMS` or `machine.lower()` is not a key of `MACHINES`.\n- **`suffix()`:** `\".zip\"` when `system` is `\"win32\"`, `\".tar.gz\"` otherwise.\n- **`write()`:** writes `root / ARCHIVE_FOLDER / (name() + suffix())`.\n  - The archive has one top folder `name()/`, holding every file of `root / BUILD_FOLDER` at the same relative path. A `.tar.gz` keeps the file modes.\n  - It creates `ARCHIVE_FOLDER` and replaces an archive of the same name. It returns the archive's absolute path.\n  - It raises `FileNotFoundError` (logged at `ERROR`) when the build folder is missing or holds no `LICENSE` file, and `ValueError` as `name()` does.\n- **`main()`:** calls `LogSetup(mask=SecretMask()).configure()`, then `BuildArchive().write()`, and logs the path at `INFO`.\n\nAlso used by `test_content.py`: `packaging/freeze/bundled_licences.py`, class `BundledLicences(root: Optional[Path] = None, distribution: Optional[str] = None, logger: Optional[Logger] = None)`, with `LICENCE_FOLDER: ClassVar[str] = \"licences\"` and `distributions() -> List[str]`, the sorted names of the bundled runtime dependencies.\n\nThe archive folder of CI reaches the tests through the environment variable `HSCAFFOLD_FROZEN_ARCHIVE`, relative to the repository root (`build/archive`). The content tests skip when it is unset.",
    "wave": 2
  },
  {
    "id": "K07",
    "title": "FreezeSetup: the whole engine, its packs, adapters and templates in the build",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "packaging/freeze/freeze_setup.py"
    ],
    "brief": "Make the frozen build of `packaging/freeze/freeze_setup.py` hold the whole engine, its first-party packs and adapters, their entry points and their templates. The binary tests of `tests/packaging/freeze/binary/` (written by K01) and the existing `tests/packaging/freeze/test_frozen_binary.py` must pass on a fresh build. This applies:\n\n- [REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), criteria 2, 3, 4, 6 and 8;\n- [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md);\n- [REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md);\n- [D17](docs/specs/06-decisions/distribution/d17-install-channels.md).\n\nSteps:\n\n1. Build it:\n   ```bash\n   uv sync --locked --group freeze --no-editable\n   uv run --no-sync python packaging/freeze/freeze_setup.py\n   HSCAFFOLD_FROZEN_BUILD=build/freeze uv run --no-sync pytest tests/packaging/freeze\n   ```\n2. For each failure, change only `FreezeSetup`, keeping its public surface pinned in `interface`. Likely fixes:\n   - add `src/hscaffold/conf/` to `include_files` (as `lib/hscaffold/conf`) when cx_Freeze does not copy it as package data;\n   - add a package that is loaded by name only to `PACKAGES`;\n   - add a shipped pack to `PACKS`, with its `Notes:` in the docstring.\n3. If the build already passes, leave the file unchanged and say so in your hand-off.\n4. Finish with `uv sync --locked` to restore the development install.\n\nIf a failure comes from code in `src/hscaffold/` (for example `init` writing beside the binary, or a path that only works unfrozen), do not work around it: report it in `blocked_by` with the file and the failing test (TKT-19).\n\nKeep the file's style: Google docstrings with `Notes:`, the two banners of 28 `#`, `typing` generics, lazy logging, British English. Never touch `pyproject.toml`, `uv.lock` or `.github/workflows/ci.yml`.\n\nInterface (the tests and the code meet on it): packaging/freeze/freeze_setup.py, run as a file and loaded by path, never imported as a package. Its public surface is unchanged:\n\n```python\nclass FreezeSetup:\n    BUILD_FOLDER: ClassVar[str] = \"build/freeze\"\n    PACKAGES: ClassVar[Tuple[str, ...]]  # at least (\"hscaffold\", \"colorlog\", \"logging\")\n    PACKS: ClassVar[Tuple[Type[LanguagePack], ...]]  # (PythonPack, TypeScriptPack)\n    DISTRIBUTION: ClassVar[str] = \"harness-scaffold\"\n\n    def __init__(self, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None: ...\n    def frozen_packages(self) -> List[str]: ...\n    def freeze(self) -> None: ...  # cx_Freeze build_exe into root / BUILD_FOLDER; cx_Freeze's errors propagate\n```\n\nThe frozen build it writes (`build/freeze` in CI), read by the tests through the environment variable `HSCAFFOLD_FROZEN_BUILD`, a path relative to the repository root:\n\n- `<build>/hscaffold` and `<build>/hscaffold-registry-listing`, each with `.exe` on Windows;\n- `<build>/lib/hscaffold/conf/`, holding every file of `src/hscaffold/conf/` (`app.yaml`, `logger.yaml`, `templates/<owner>/...`) at the same relative path, byte for byte;\n- the `.dist-info` folder of `harness-scaffold` under `<build>/lib/`, so that `hscaffold.extension.registry.registry.Registry` finds the entry points declared in `pyproject.toml`.\n\nBehaviour:\n\n- Run from a copy of the build, with a `PATH` holding only the build folder and a folder holding only `git` (no Python):\n  - `hscaffold --version` prints `hscaffold <version>` and exits 0;\n  - `hscaffold init --config harness.yaml`, in a folder holding only `harness.yaml`, exits 0 and generates the same files as the Python package's console script `hscaffold` on the same `harness.yaml`.\n- Running either command writes nothing in the build folder or outside the working folder and `HOME`.\n- When `HSCAFFOLD_FROZEN_BUILD` is unset, the binary tests skip.",
    "done_when": "After `uv sync --locked --group freeze --no-editable` and `uv run --no-sync python packaging/freeze/freeze_setup.py`, `HSCAFFOLD_FROZEN_BUILD=build/freeze uv run --no-sync pytest tests/packaging/freeze/binary tests/packaging/freeze/test_frozen_binary.py tests/packaging/freeze/grammar` passes on Linux; then `uv sync --locked`, `uv run pytest tests/packaging/freeze -n 2` passes and `uv run ruff check packaging/freeze/freeze_setup.py` prints no error.",
    "interface": "packaging/freeze/freeze_setup.py, run as a file and loaded by path, never imported as a package. Its public surface is unchanged:\n\n```python\nclass FreezeSetup:\n    BUILD_FOLDER: ClassVar[str] = \"build/freeze\"\n    PACKAGES: ClassVar[Tuple[str, ...]]  # at least (\"hscaffold\", \"colorlog\", \"logging\")\n    PACKS: ClassVar[Tuple[Type[LanguagePack], ...]]  # (PythonPack, TypeScriptPack)\n    DISTRIBUTION: ClassVar[str] = \"harness-scaffold\"\n\n    def __init__(self, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None: ...\n    def frozen_packages(self) -> List[str]: ...\n    def freeze(self) -> None: ...  # cx_Freeze build_exe into root / BUILD_FOLDER; cx_Freeze's errors propagate\n```\n\nThe frozen build it writes (`build/freeze` in CI), read by the tests through the environment variable `HSCAFFOLD_FROZEN_BUILD`, a path relative to the repository root:\n\n- `<build>/hscaffold` and `<build>/hscaffold-registry-listing`, each with `.exe` on Windows;\n- `<build>/lib/hscaffold/conf/`, holding every file of `src/hscaffold/conf/` (`app.yaml`, `logger.yaml`, `templates/<owner>/...`) at the same relative path, byte for byte;\n- the `.dist-info` folder of `harness-scaffold` under `<build>/lib/`, so that `hscaffold.extension.registry.registry.Registry` finds the entry points declared in `pyproject.toml`.\n\nBehaviour:\n\n- Run from a copy of the build, with a `PATH` holding only the build folder and a folder holding only `git` (no Python):\n  - `hscaffold --version` prints `hscaffold <version>` and exits 0;\n  - `hscaffold init --config harness.yaml`, in a folder holding only `harness.yaml`, exits 0 and generates the same files as the Python package's console script `hscaffold` on the same `harness.yaml`.\n- Running either command writes nothing in the build folder or outside the working folder and `HOME`.\n- When `HSCAFFOLD_FROZEN_BUILD` is unset, the binary tests skip.",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "The package-binaries workflow on Windows, macOS and Linux",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      ".github/workflows/package-binaries.yml"
    ],
    "brief": "Create `.github/workflows/package-binaries.yml` exactly as pinned in `interface`, so that `tests/packaging/freeze/workflow/test_package_binaries.py` (written by K04) passes. It is the CI job of [REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md#tests): on a runner of each of Linux, Windows and macOS ([NFR-PLAT-02](docs/specs/05-non-functional/platforms.md)), it freezes the engine, puts the Apache-2.0 `LICENSE` and the licences of the bundled libraries into the build ([D8](docs/specs/06-decisions/vision/d8-apache-2-licence.md), [NFR-LIC-01](docs/specs/05-non-functional/licences-of-dependencies.md)), packs the archive ([D17](docs/specs/06-decisions/distribution/d17-install-channels.md)), runs `tests/packaging/freeze` on the build and the archive, and uploads the archive.\n\nTake the conventions of the `freeze` job of `.github/workflows/ci.yml`: the action versions, `uv sync --locked --group freeze --no-editable` and `uv run --no-sync`. Do not change `ci.yml`.\n\nThe workflow:\n\n- builds only the three systems of the roadmap, with no macOS x86-64 or Linux arm64 runner, which are Proposed;\n- attaches nothing to a release (T9.07);\n- signs nothing ([Q4](docs/specs/07-questions/q4-code-signing-of-the-binaries.md)).\n\nAdd a short comment above the job saying what it does, in British English, with no em dash.\n\nInterface (the tests and the code meet on it): `.github/workflows/package-binaries.yml`, read with `yaml.safe_load`, where the key `on` loads as `True`:\n\n- **`name`:** `\"Package binaries\"`.\n- **`on`:**\n  - `pull_request` with `paths` equal to `[\"packaging/**\", \"src/**\", \"tests/packaging/**\", \"pyproject.toml\", \"uv.lock\", \".github/workflows/package-binaries.yml\"]`;\n  - `push` with `branches: [\"develop\", \"master\"]` and the same `paths`;\n  - `workflow_dispatch` (empty, `null` or `{}`).\n- **`permissions`:** `{\"contents\": \"read\"}`.\n- **`jobs`:** one job, `binary`:\n  - `name: \"Binary · ${{ matrix.os }}\"`;\n  - `runs-on: \"${{ matrix.os }}\"`;\n  - `timeout-minutes: 30`;\n  - `strategy: {\"fail-fast\": False, \"matrix\": {\"os\": [\"ubuntu-latest\", \"windows-latest\", \"macos-latest\"]}}`.\n- **`steps`**, in this order (eight steps):\n  1. `{\"uses\": \"actions/checkout@v5\"}`\n  2. `{\"uses\": \"astral-sh/setup-uv@v6\", \"with\": {\"python-version\": \"3.11\", \"enable-cache\": True}}`\n  3. `name: \"Install\"`, `run: \"uv sync --locked --group freeze --no-editable\"`\n  4. `name: \"Freeze\"`, `id: \"freeze\"`, `run: \"uv run --no-sync python packaging/freeze/freeze_setup.py\"`\n  5. `name: \"Licences\"`, `run: \"uv run --no-sync python packaging/freeze/bundled_licences.py\"`\n  6. `name: \"Archive\"`, `id: \"archive\"`, `run: \"uv run --no-sync python packaging/freeze/build_archive.py\"`\n  7. `name: \"Binary\"`, `env: {\"HSCAFFOLD_FROZEN_BUILD\": \"build/freeze\", \"HSCAFFOLD_FROZEN_ARCHIVE\": \"build/archive\"}`, `run: \"uv run --no-sync pytest tests/packaging/freeze\"`\n  8. `name: \"Upload\"`, `uses: \"actions/upload-artifact@v4\"`, `if: \"always() && steps.archive.outcome == 'success'\"`, `with: {\"name\": \"hscaffold-${{ runner.os }}-${{ runner.arch }}\", \"path\": \"build/archive\", \"if-no-files-found\": \"error\", \"retention-days\": 7}`\n- **Named steps in order:** `[\"Install\", \"Freeze\", \"Licences\", \"Archive\", \"Binary\", \"Upload\"]`.",
    "done_when": "`uv run pytest tests/packaging/freeze/workflow -n 2` passes, and `python3 -c \"import yaml,sys; yaml.safe_load(open('.github/workflows/package-binaries.yml', encoding='utf-8'))\"` exits 0.",
    "interface": "`.github/workflows/package-binaries.yml`, read with `yaml.safe_load`, where the key `on` loads as `True`:\n\n- **`name`:** `\"Package binaries\"`.\n- **`on`:**\n  - `pull_request` with `paths` equal to `[\"packaging/**\", \"src/**\", \"tests/packaging/**\", \"pyproject.toml\", \"uv.lock\", \".github/workflows/package-binaries.yml\"]`;\n  - `push` with `branches: [\"develop\", \"master\"]` and the same `paths`;\n  - `workflow_dispatch` (empty, `null` or `{}`).\n- **`permissions`:** `{\"contents\": \"read\"}`.\n- **`jobs`:** one job, `binary`:\n  - `name: \"Binary · ${{ matrix.os }}\"`;\n  - `runs-on: \"${{ matrix.os }}\"`;\n  - `timeout-minutes: 30`;\n  - `strategy: {\"fail-fast\": False, \"matrix\": {\"os\": [\"ubuntu-latest\", \"windows-latest\", \"macos-latest\"]}}`.\n- **`steps`**, in this order (eight steps):\n  1. `{\"uses\": \"actions/checkout@v5\"}`\n  2. `{\"uses\": \"astral-sh/setup-uv@v6\", \"with\": {\"python-version\": \"3.11\", \"enable-cache\": True}}`\n  3. `name: \"Install\"`, `run: \"uv sync --locked --group freeze --no-editable\"`\n  4. `name: \"Freeze\"`, `id: \"freeze\"`, `run: \"uv run --no-sync python packaging/freeze/freeze_setup.py\"`\n  5. `name: \"Licences\"`, `run: \"uv run --no-sync python packaging/freeze/bundled_licences.py\"`\n  6. `name: \"Archive\"`, `id: \"archive\"`, `run: \"uv run --no-sync python packaging/freeze/build_archive.py\"`\n  7. `name: \"Binary\"`, `env: {\"HSCAFFOLD_FROZEN_BUILD\": \"build/freeze\", \"HSCAFFOLD_FROZEN_ARCHIVE\": \"build/archive\"}`, `run: \"uv run --no-sync pytest tests/packaging/freeze\"`\n  8. `name: \"Upload\"`, `uses: \"actions/upload-artifact@v4\"`, `if: \"always() && steps.archive.outcome == 'success'\"`, `with: {\"name\": \"hscaffold-${{ runner.os }}-${{ runner.arch }}\", \"path\": \"build/archive\", \"if-no-files-found\": \"error\", \"retention-days\": 7}`\n- **Named steps in order:** `[\"Install\", \"Freeze\", \"Licences\", \"Archive\", \"Binary\", \"Upload\"]`.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "README of packaging/: the binaries, their licences and their archive",
    "agent": "doc-writer",
    "depends_on": [
      "K05",
      "K06",
      "K07",
      "K08"
    ],
    "files": [
      "packaging/README.md",
      "packaging/.graphify/"
    ],
    "brief": "Update `packaging/README.md` to the shape of the `readme` skill (`.claude/skills/readme/`) and of its current text (TKT-29), for what T9.01 adds:\n\n- **The licences.** `bundled_licences.py` (`BundledLicences`) copies `LICENSE` and the licence files of every bundled runtime dependency into `build/freeze/` (`licences/<name>/`, or a `NOTICE` when a dependency ships no file), and refuses a copyleft dependency.\n- **The archive.** `build_archive.py` (`BuildArchive`) packs the build into `build/archive/hscaffold-<version>-<os>-<arch>`, a `.zip` on Windows and a `.tar.gz` elsewhere.\n- **The workflow.** `.github/workflows/package-binaries.yml` builds and tests on Linux, Windows and macOS, and uploads the archive.\n- **The binary tests.** The new sub-folders of `tests/packaging/freeze/` (`binary/`, `licence/`, `archive/`, `workflow/`) and the variables `HSCAFFOLD_FROZEN_BUILD` and `HSCAFFOLD_FROZEN_ARCHIVE`.\n\nUpdate:\n\n- the Status note: the archives and licences are built, while release attachment (T9.07), signing ([Q4](docs/specs/07-questions/q4-code-signing-of-the-binaries.md)), the channels and the timing target stay Proposed or later;\n- the Mermaid flow (freeze, licences, archive, tests, upload);\n- the steps of \"How it works\";\n- the class table;\n- Structure;\n- Usage (the two new commands after the freeze);\n- Testing.\n\nLink [REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md), [D17](docs/specs/06-decisions/distribution/d17-install-channels.md), [D8](docs/specs/06-decisions/vision/d8-apache-2-licence.md), [NFR-LIC-01 and NFR-LIC-02](docs/specs/05-non-functional/licences-of-dependencies.md) and [NFR-PLAT-02](docs/specs/05-non-functional/platforms.md) with paths relative to `packaging/`.\n\nRedraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder packaging`. British English, no em dash. Change no specification page.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder packaging` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K10",
    "title": "README of .github/workflows/: the package-binaries workflow",
    "agent": "doc-writer",
    "depends_on": [
      "K08"
    ],
    "files": [
      ".github/workflows/README.md",
      ".github/workflows/.graphify/"
    ],
    "brief": "Update `.github/workflows/README.md` (TKT-29, the shape of the `readme` skill in `.claude/skills/readme/` and of its current text). Add the new workflow `package-binaries.yml`, keeping the other workflows' text as it is:\n\n- its triggers (pull requests and pushes to `develop` and `master` that touch `packaging/`, `src/`, `tests/packaging/`, `pyproject.toml`, `uv.lock` or the workflow itself, and a manual run);\n- its job `binary` on `ubuntu-latest`, `windows-latest` and `macos-latest`;\n- its steps: install, freeze, licences, archive, tests on the build and the archive, upload of `build/archive` as `hscaffold-<os>-<arch>`;\n- how it differs from the `freeze` job of `ci.yml`, which stays.\n\nAdd it to the Mermaid diagram and the structure listing. Link [REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md) and [D17](docs/specs/06-decisions/distribution/d17-install-channels.md) with paths relative to `.github/workflows/`, and say that attaching archives to a release is T9.07.\n\nRedraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder .github/workflows`, or keep its `> No code graph: <why>` line if the folder has no code. British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder .github/workflows` prints nothing.",
    "interface": "",
    "wave": 3
  }
]
```

</details>
