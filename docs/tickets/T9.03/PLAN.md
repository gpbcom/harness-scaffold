# 🎫 T9.03: Homebrew tap

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T10-03 Homebrew tap](../../specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md)
- [📜 D17 Install channels](../../specs/06-decisions/distribution/d17-install-channels.md)
- [📌 REQ-T10-01 Frozen binaries for every platform](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md)
- [📌 REQ-T10-06 Checksums and signatures](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)
- [📌 REQ-T10-07 One release pipeline for every channel](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)
- [⚙️ T10 Distribution](../../specs/03-technical/t10-distribution/README.md)
- [🏗️ Repository layout](../../technical/layout.md)
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.03 adds the Homebrew channel of D17 and REQ-T10-03 in a new folder, `packaging/homebrew/`. The folder holds two files:

- **`formula.py`** (`HomebrewFormula`), a standard-library script run by path like `packaging/pypi/index.py`. It reads `SHA256SUMS`, keeps the macOS and Linux archives of the version (`hscaffold-<version>-<os>-<arch>.tar.gz`, as `BuildArchive` of T9.01 names them) and fills in the template.
- **`hscaffold.rb.template`**, the Ruby template, which holds the version, one `url`/`sha256` pair per platform inside `on_macos`/`on_linux` and `on_arm`/`on_intel` blocks, an `install` that wraps the frozen program with `bin.write_exec_script`, and a `test do` block that runs `hscaffold --version`.

A new workflow, `package-homebrew.yml`, runs on ubuntu-latest and macos-latest. It freezes and archives the engine as `package-binaries.yml` does, then runs `tests/packaging/homebrew`. The brew tests in that folder:

- build a test release with its own `SHA256SUMS`;
- write the formula into a local tap made with `brew tap-new --no-git`, pointing at `file://` URLs;
- install it and check that `hscaffold --version` prints the version;
- run `brew test` and `brew audit --strict`;
- check that Homebrew refuses an archive with one byte changed.

The brew tests skip unless `HSCAFFOLD_BREW_TAP` is set, so the normal suite never touches a developer's Homebrew.

The plan has three waves:

- **Wave 1, tests first:** the formula generator (K01), the local-tap behaviour (K02) and the shape of the workflow (K03).
- **Wave 2, implementation:** the generator and its template (K04) and the workflow (K05).
- **Wave 3, READMEs:** the tap README `packaging/homebrew/README.md` and `packaging/README.md` (K06), and `.github/workflows/README.md` (K07).

No task holds a file of the open tickets T5.26 or T6.08. No task touches a shared file such as `pyproject.toml`, `uv.lock` or a container README. No task touches `.graphify/` either.

The relayed request "Claim all the tickets. Only start planning those who will run simultaneously first" was addressed to the coordinator, not to this planner: I took no action on it beyond planning T9.03 (TKT-19).

## 🧐 Assumptions

- Where the tap repository lives is not decided: the roadmap proposes its own repository of the project's organisation (Proposed). This ticket delivers only the formula and its tap README under `packaging/homebrew/`, and creates no repository.
- The exact tap name is decided with this ticket (Proposed): the formula is tested from a local tap path, so the name is not needed to verify it.
- Until the binaries of T9.01 and the checksums of T9.06 exist, the tests use a test release's archives and checksums.
- Acceptance criterion 6 of REQ-T10-03 (formula updated by the pipeline, never by hand) is left to T9.07, which owns the pipeline.
- The relayed request 'Claim all the tickets. Only start planning those who will run simultaneously first' was addressed to the coordinator, not to this planner; no action was taken on it beyond planning T9.03 (TKT-19).
- There is no release yet, so no formula with real checksums is committed. The ticket delivers the generator `packaging/homebrew/formula.py` and the template `packaging/homebrew/hscaffold.rb.template`; the formula is generated from a release's `SHA256SUMS`, and T9.07 commits it to the tap on each release.
- The tap name is Proposed in REQ-T10-03 and the P9 phase page. This plan uses `gpbcom/tap` (repository `gpbcom/homebrew-tap`), after the project's GitHub organisation, only in the README and the default `RELEASE_URL` (`https://github.com/gpbcom/harness-scaffold/releases/download/v<version>`). The tests use a throw-away local tap, `hscaffold-test/local`.
- Archive names and platforms follow T9.01's `BuildArchive`: `hscaffold-<version>-<os>-<arch>.tar.gz` with os in {macos, linux} and arch in {x86_64, arm64}. The formula holds a `url`/`sha256` pair for each of these that `SHA256SUMS` lists, and refuses a `SHA256SUMS` with none. The Windows `.zip`, the wheel and the sdist are ignored.
- Until T9.06 publishes `SHA256SUMS`, the CI tests build a test release from the archive the same runner freezes, with a `SHA256SUMS` they write, as TICKET.md allows. So each runner's formula holds only its own platform: macOS arm64 on macos-latest and Linux x86_64 on ubuntu-latest.
- The formula carries an explicit `version` line, as acceptance criterion 1 asks. If `brew audit --strict` reports it as redundant with the version scanned from the URL, or refuses `url` inside `on_arm`/`on_intel` blocks, the template and its tests are changed in review, because only CI runners with Homebrew can judge it.
- The frozen program is installed under `libexec` with a `bin.write_exec_script` wrapper rather than a symbolic link, so that cx_Freeze finds its `lib/` beside the real executable.
- The brew tests change the global Homebrew state of the machine, so they run only when `HSCAFFOLD_BREW_TAP` is set (only in the `package-homebrew` workflow), and never with `-n`. They untap and uninstall on teardown (TKT-27).
- REQ-T10-03 criterion 6 (the pipeline updates the tap, with a dry run) is left to T9.07, as TICKET.md says. The new workflow publishes nothing.
- `packaging/README.md` is updated here because `packaging/homebrew/` is new below it (TKT-29). T9.04 (winget and Scoop), which may run beside this ticket, will update the same README, so the start rule (TKT-16) may run the two one after the other.
- `docs/technical/layout.md` already says `packaging/` holds the Homebrew manifest, so no page of `docs/technical/` changes. `pyproject.toml` and `uv.lock` need no change: the generator uses only the standard library.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03) | 3 of 3 |
| 2 | [K04](#k04), [K05](#k05) | 2 of 2 |
| 3 | [K06](#k06), [K07](#k07) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: the formula generated from SHA256SUMS | 🧪 test-writer | none | [K04](#k04) |
| 1 | [K02](#k02) Tests: install, test, audit and a changed archive from a local tap | 🧪 test-writer | none | [K04](#k04) |
| 1 | [K03](#k03) Tests: the package-homebrew workflow | 🧪 test-writer | none | [K05](#k05) |
| 2 | [K04](#k04) HomebrewFormula and its template: the formula of a release from SHA256SUMS | 🐍 implementer | [K01](#k01), [K02](#k02) | [K06](#k06) |
| 2 | [K05](#k05) The package-homebrew workflow on macOS and Linux | 🐍 implementer | [K03](#k03) | [K06](#k06), [K07](#k07) |
| 3 | [K06](#k06) READMEs of the tap (packaging/homebrew/) and of packaging/ | 📝 doc-writer | [K04](#k04), [K05](#k05) | none |
| 3 | [K07](#k07) README of .github/workflows/: the package-homebrew workflow | 📝 doc-writer | [K05](#k05) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: the formula generated from SHA256SUMS"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: install, test, audit and a changed archive from a local tap"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: the package-homebrew workflow"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K04["K04 · 🐍 implementer<br/>HomebrewFormula and its template: the formula of a release from SHA256SUMS"]:::implementer
    K05["K05 · 🐍 implementer<br/>The package-homebrew workflow on macOS and Linux"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K06["K06 · 📝 doc-writer<br/>READMEs of the tap (packaging/homebrew/) and of packaging/"]:::doc_writer
    K07["K07 · 📝 doc-writer<br/>README of .github/workflows/: the package-homebrew workflow"]:::doc_writer
  end
  K01 --> K04
  K02 --> K04
  K03 --> K05
  K04 --> K06
  K05 --> K06
  K05 --> K07
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: the formula generated from SHA256SUMS

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K04](#k04) |

**Files** (only this task may change them in its wave):

- `tests/packaging/homebrew/formula/test_text.py`
- `tests/packaging/homebrew/formula/test_script.py`

**Done when:** `uv run pytest tests/packaging/homebrew/formula` collects every test and fails only because `packaging/homebrew/formula.py` does not exist yet; `uv run ruff check tests/packaging/homebrew/formula` and `uv run ruff format --check tests/packaging/homebrew/formula` print no error; `uv run pytest tests/convention -n 2` passes.

**Brief:**

~~~~text
Write the tests of the new script `packaging/homebrew/formula.py` and its template `packaging/homebrew/hscaffold.rb.template`, both pinned in `interface`. Together they write the Homebrew formula of a release, as asked by:

- [REQ-T10-03](docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md), criterion 1;
- [REQ-T10-06](docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md), criteria 1 and 3: the SHA-256 is taken from `SHA256SUMS`;
- [D17](docs/specs/06-decisions/distribution/d17-install-channels.md), where Homebrew is one of the install channels.

The archive names are those of [REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), as `packaging/freeze/build_archive.py` writes them: `hscaffold-<version>-<os>-<arch>.tar.gz`.

Load the module by path with `importlib.util.spec_from_file_location`, as `tests/packaging/pypi/index/test_index.py` does. Never import `packaging` as a package: the folder's name would shadow the PyPI library. Write every `SHA256SUMS` and template into `tmp_path` (`encoding="utf-8"`). Use real files, never mocks.

**`tests/packaging/homebrew/formula/test_text.py`, class `TestHomebrewFormula`.** Tests named as sentences:

1. `archives()` keeps the four macOS and Linux archives of the version, keyed by platform in `PLATFORMS` order, with each sum lower-cased. It ignores:
   - the Windows `.zip`, the wheel and the source distribution;
   - an archive of another version;
   - blank lines.
   It accepts both the `<sum>  <name>` and the `<sum> *<name>` forms.
2. `archives()` raises `ValueError` when a non-blank line is malformed (parametrize: a sum of 63 hex digits, a sum that is not hex, a line with no name). It also raises `ValueError` when no archive of the version is listed, or when the version is blank.
3. `archives()` raises `FileNotFoundError` when the sums file is missing.
4. `text()` holds:
   - `class Hscaffold < Formula`;
   - `version "<version>"`;
   - `license "Apache-2.0"`;
   - `homepage "https://github.com/gpbcom/harness-scaffold"`;
   - `bin.write_exec_script libexec/"hscaffold"`;
   - a `test do` block that runs `hscaffold --version`.
5. For each archive, `text()` holds the line `url "<base_url>/<archive>"`, and the next non-blank line is `sha256 "<sum>"`. Its enclosing blocks are the nearest lines above it at a smaller indentation that start with `on_`. Assert they are `on_arm do` or `on_intel do`, then `on_macos do` or `on_linux do`, as `PLATFORMS` maps the archive's platform.
6. With only `linux-x86_64` listed, `text()` holds no `on_macos` and no `on_arm`. The `$archives` block equals exactly the pinned text for that one platform.
7. When `base_url` is `None`, the URLs start with `https://github.com/gpbcom/harness-scaffold/releases/download/v<version>/`. A trailing `/` in a given `base_url` is stripped.
8. `write(folder)` creates `folder` (parents included) and writes `folder/hscaffold.rb` holding `text()`, ending with exactly one newline. It returns that path. Running it twice gives the same bytes ([REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
9. `text()` raises `FileNotFoundError` when the template given does not exist.
10. With the real template (`template=None`), `text()` holds no `$` placeholder left.

**`tests/packaging/homebrew/formula/test_script.py`, class `TestHomebrewFormulaScript`.** Run the script as a child process (`[sys.executable, str(SCRIPT)]`), with the `HSCAFFOLD_*` variables of the environment removed and then set per case:

- with the version, sums, URL and folder set, it exits 0, prints the written path on stdout and writes the formula;
- with `HSCAFFOLD_RELEASE_VERSION` or `HSCAFFOLD_RELEASE_SUMS` missing, it exits 2, writes nothing and names the missing variable on stdout;
- with a malformed sums file, or one that is missing, it exits 1 and writes nothing.

Test rules (AGENT.md, Tests):

- one `Test<Subject>` class per file, no `__init__.py`;
- `from __future__ import annotations` first;
- `typing` generics, never a `|` union, `Any` or `object`;
- `pytest.mark.parametrize` for the cases of one behaviour;
- the specific exception asserted;
- British English, no em dash.

If a behaviour cannot be tested without a file of another task, report it in `blocked_by` (TKT-19).

Interface (the tests and the code meet on it): `packaging/homebrew/formula.py` is a script, run as a file (`uv run --no-project python packaging/homebrew/formula.py`). Tests load it by path with `importlib.util.spec_from_file_location`, and the folder `packaging` is never imported as a package. It imports the standard library only (`hashlib` is not needed; `string.Template`, `re`, `os`, `sys`, `logging`, `pathlib`, `typing`).

```python
class HomebrewFormula:
    PROGRAM: ClassVar[str] = "hscaffold"
    TEMPLATE_NAME: ClassVar[str] = "hscaffold.rb.template"
    FORMULA_NAME: ClassVar[str] = "hscaffold.rb"
    FORMULA_FOLDER: ClassVar[str] = "build/homebrew"
    RELEASE_URL: ClassVar[str] = "https://github.com/gpbcom/harness-scaffold/releases/download/v{version}"
    PLATFORMS: ClassVar[Dict[str, Tuple[str, str]]] = {
        "macos-arm64": ("on_macos", "on_arm"),
        "macos-x86_64": ("on_macos", "on_intel"),
        "linux-arm64": ("on_linux", "on_arm"),
        "linux-x86_64": ("on_linux", "on_intel"),
    }

    def __init__(self, version: str, sums: Path, base_url: Optional[str] = None, template: Optional[Path] = None, logger: Optional[Logger] = None) -> None: ...
    def archives(self) -> Dict[str, Tuple[str, str]]: ...
    def text(self) -> str: ...
    def write(self, folder: Path) -> Path: ...
    @staticmethod
    def main() -> int: ...
```

The file ends with `if __name__ == "__main__": sys.exit(HomebrewFormula.main())`.

**`__init__`:**

- `version` is the release version, stored stripped.
- `sums` is the path of `SHA256SUMS`.
- `base_url` is `RELEASE_URL.format(version=version)` when `None`, and has its trailing `/` stripped.
- `template` is `Path(__file__).resolve().parent / TEMPLATE_NAME` when `None`.
- The logger is stored as `self.logger = logger if logger else getLogger(__name__)`.

**`archives()`** maps each platform key of `PLATFORMS` that `SHA256SUMS` lists to `(archive file name, sha256)`, in `PLATFORMS` order.

- A line is `<64 hex digits> <space or *><file name>`, that is the regular expression `^([0-9a-fA-F]{64}) [ *](\S.*)$`, and the sum is lower-cased.
- An archive is the line whose name is exactly `hscaffold-<version>-<platform>.tar.gz`. Every other name (the Windows `.zip`, the wheel, the sdist, another version) is ignored and logged at `DEBUG`. Blank lines are ignored.
- It raises `FileNotFoundError` when `sums` does not exist.
- It raises `ValueError` when the version is blank, when a non-blank line does not match the expression, or when no archive of the version is listed.
- Each raise is logged at `ERROR` just before.

**`text()`** reads the template (`FileNotFoundError` when it is missing, logged at `ERROR`) and returns `string.Template(...).substitute(version=<version>, archives=<block>)`, where `<block>` is:

- For each OS present, macOS before Linux, a line `  on_macos do` or `  on_linux do`.
- Then, for each of its platforms present, arm before intel:
  - `    on_arm do` or `    on_intel do`;
  - `      url "<base_url>/<archive>"`;
  - `      sha256 "<sum>"`;
  - `    end`.
- Then `  end`.
- The lines are joined with `\n`, with no trailing newline.

Example with only `linux-x86_64`:

```
  on_linux do
    on_intel do
      url "<base_url>/hscaffold-<version>-linux-x86_64.tar.gz"
      sha256 "<sum>"
    end
  end
```

`packaging/homebrew/hscaffold.rb.template` is exactly this text, with the placeholders `$version` and `$archives` and no other `$`:

```ruby
class Hscaffold < Formula
  desc "Generic engine of the source project's ticket harness"
  homepage "https://github.com/gpbcom/harness-scaffold"
  version "$version"
  license "Apache-2.0"

$archives

  def install
    libexec.install Dir["*"]
    bin.write_exec_script libexec/"hscaffold"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/hscaffold --version")
  end
end
```

**`write(folder)`** creates `folder` with its parents and writes `folder / FORMULA_NAME`, holding `text()` ending with exactly one `\n`, in UTF-8 with `\n` line endings. It logs the path at `INFO` and returns it. Running it twice gives the same bytes. It raises what `text()` raises.

**`main()`** first calls `logging.basicConfig(stream=sys.stderr, level=logging.WARNING)`. It reads these environment variables:

- `HSCAFFOLD_RELEASE_VERSION` (required);
- `HSCAFFOLD_RELEASE_SUMS`, the path of `SHA256SUMS` (required);
- `HSCAFFOLD_RELEASE_URL`, the base URL (optional, `RELEASE_URL` when unset or empty);
- `HSCAFFOLD_FORMULA_FOLDER` (optional, `FORMULA_FOLDER` relative to the working folder when unset or empty).

It returns:

- **2** when a required variable is missing or empty. It writes `<NAME> is not set.` on stdout and writes nothing else.
- **1** when `write` raises `ValueError` or `FileNotFoundError`. It writes one sentence naming the problem's kind on stdout and writes no formula.
- **0** when the formula is written. It writes the formula's path and a newline on stdout.

**The local tap**, used by `tests/packaging/homebrew/brew/` in CI only, with no change to the module:

- `HSCAFFOLD_FROZEN_ARCHIVE` is a folder relative to the repository root (`build/archive`) holding exactly one `hscaffold-<version>-<platform>.tar.gz`, where `<version>` is `importlib.metadata.version("harness-scaffold")`.
- `HSCAFFOLD_BREW_TAP` is the name of a throw-away tap (`hscaffold-test/local` in CI).
- The brew tests skip when either variable is unset, when `brew` is not on `PATH`, or on Windows.
- The formula written by `HomebrewFormula(version, <release>/SHA256SUMS, base_url=<release folder>.as_uri()).write(<tap repository>/Formula)` behaves as follows:
  - `brew install <tap>/hscaffold` exits 0, and `<brew --prefix>/bin/hscaffold --version` prints `hscaffold <version>`;
  - `brew test <tap>/hscaffold` exits 0;
  - `brew audit --strict --formula <tap>/hscaffold` exits 0 and reports no problem;
  - with an archive changed by one byte but its original sum, `brew install` exits non-zero with `SHA256 mismatch` in its output, and installs nothing.
~~~~

### <a id="k02"></a>K02: Tests: install, test, audit and a changed archive from a local tap

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K04](#k04) |

**Files** (only this task may change them in its wave):

- `tests/packaging/homebrew/brew/conftest.py`
- `tests/packaging/homebrew/brew/test_tap.py`

**Done when:** `uv run pytest tests/packaging/homebrew/brew` collects every test and skips them all when `HSCAFFOLD_BREW_TAP` is unset; `uv run ruff check tests/packaging/homebrew/brew` and `uv run ruff format --check tests/packaging/homebrew/brew` print no error; `uv run pytest tests/convention -n 2` passes.

**Brief:**

~~~~text
Write the tests that install the formula from a throw-away local tap, the way a user on a clean macOS or Linux machine would install it. They apply these criteria of [REQ-T10-03](docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md):

- criterion 2: install, then `hscaffold --version` prints the version;
- criterion 3: `brew test` passes;
- criterion 4: `brew audit --strict` reports nothing;
- criterion 5: a changed archive is refused.

They also apply its Tests section, and criterion 3 of [REQ-T10-06](docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md), on the two systems of [Platforms](docs/specs/05-non-functional/platforms.md#measure). The binary is the frozen archive of [REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), which CI builds just before, and the tests use it as a test release (T9.03 assumption, until T9.06 publishes `SHA256SUMS`). The workflow `package-homebrew.yml` runs them on `ubuntu-latest` and `macos-latest`, in order and never with `-n`.

**`tests/packaging/homebrew/brew/conftest.py`** holds the fixtures, and no class:

- **`homebrew`:** skips when:
  - `HSCAFFOLD_FROZEN_ARCHIVE` or `HSCAFFOLD_BREW_TAP` is unset;
  - `shutil.which("brew")` is `None`;
  - `sys.platform == "win32"`.
  
  Otherwise it returns the tap name.
- **`release`** (module scope, with `tmp_path_factory`):
  - It finds the one `.tar.gz` of `<repo root>/<HSCAFFOLD_FROZEN_ARCHIVE>`, whose name must be `hscaffold-<version>-<platform>.tar.gz` with `<version>` = `importlib.metadata.version("harness-scaffold")`.
  - It copies the archive to `<tmp>/release/v<version>/`.
  - It writes `SHA256SUMS` there, one line `<sha256 hex>  <name>` (with `hashlib`).
  - It returns the folder and the version.
- **`tap`** (module scope):
  - It runs `brew tap-new --no-git <tap>`, then finds the tap's folder with `brew --repository <tap>`.
  - It loads `packaging/homebrew/formula.py` by path with `importlib.util.spec_from_file_location`, never as a package.
  - It writes the formula with `HomebrewFormula(version, release / "SHA256SUMS", base_url=release.as_uri()).write(<tap folder>/"Formula")`.
  - It yields.
  - On teardown it runs `brew uninstall --force hscaffold` and `brew untap --force <tap>`, even after a failure (TKT-27).

Every `subprocess.run` has captured text output, `check=False`, `stdin=DEVNULL` and a timeout of 900 s.

**`tests/packaging/homebrew/brew/test_tap.py`, class `TestHomebrewTap`.** Tests named as sentences, in this file order:

1. `brew install <tap>/hscaffold` exits 0. Then `<brew --prefix>/bin/hscaffold --version` exits 0 and prints `hscaffold <version>`.
2. `brew test <tap>/hscaffold` exits 0.
3. `brew audit --strict --formula <tap>/hscaffold` exits 0, and its output names no problem.
4. A changed archive is refused:
   - Copy the archive to `<tmp>/tampered/v<version>/` and flip one byte in its middle.
   - Rewrite the tap's formula with the original `SHA256SUMS`, but with `base_url` the tampered folder's URI.
   - Run `brew uninstall --force hscaffold`, and delete the file that `brew --cache <tap>/hscaffold` names, if it exists.
   - Assert that `brew install <tap>/hscaffold` exits non-zero with `SHA256 mismatch` in its output, and that `brew list --versions hscaffold` lists nothing.
   - In a `finally`, write the original formula back.

Each test that needs an installed formula installs it when `brew list --versions hscaffold` lists nothing, so that a test run alone still passes.

Without `HSCAFFOLD_BREW_TAP` every test skips, so the normal suite never touches a developer's Homebrew. Test rules (AGENT.md, Tests):

- one `Test<Subject>` class, no `__init__.py`;
- `from __future__ import annotations` first;
- `typing` generics, never a `|` union, `Any` or `object`;
- files opened with `encoding="utf-8"`;
- no `unittest.mock`;
- British English, no em dash.

If a behaviour cannot be tested without a file of another task, report it in `blocked_by` (TKT-19).

Interface (the tests and the code meet on it): `packaging/homebrew/formula.py` is a script, run as a file (`uv run --no-project python packaging/homebrew/formula.py`). Tests load it by path with `importlib.util.spec_from_file_location`, and the folder `packaging` is never imported as a package. It imports the standard library only (`hashlib` is not needed; `string.Template`, `re`, `os`, `sys`, `logging`, `pathlib`, `typing`).

```python
class HomebrewFormula:
    PROGRAM: ClassVar[str] = "hscaffold"
    TEMPLATE_NAME: ClassVar[str] = "hscaffold.rb.template"
    FORMULA_NAME: ClassVar[str] = "hscaffold.rb"
    FORMULA_FOLDER: ClassVar[str] = "build/homebrew"
    RELEASE_URL: ClassVar[str] = "https://github.com/gpbcom/harness-scaffold/releases/download/v{version}"
    PLATFORMS: ClassVar[Dict[str, Tuple[str, str]]] = {
        "macos-arm64": ("on_macos", "on_arm"),
        "macos-x86_64": ("on_macos", "on_intel"),
        "linux-arm64": ("on_linux", "on_arm"),
        "linux-x86_64": ("on_linux", "on_intel"),
    }

    def __init__(self, version: str, sums: Path, base_url: Optional[str] = None, template: Optional[Path] = None, logger: Optional[Logger] = None) -> None: ...
    def archives(self) -> Dict[str, Tuple[str, str]]: ...
    def text(self) -> str: ...
    def write(self, folder: Path) -> Path: ...
    @staticmethod
    def main() -> int: ...
```

The file ends with `if __name__ == "__main__": sys.exit(HomebrewFormula.main())`.

**`__init__`:**

- `version` is the release version, stored stripped.
- `sums` is the path of `SHA256SUMS`.
- `base_url` is `RELEASE_URL.format(version=version)` when `None`, and has its trailing `/` stripped.
- `template` is `Path(__file__).resolve().parent / TEMPLATE_NAME` when `None`.
- The logger is stored as `self.logger = logger if logger else getLogger(__name__)`.

**`archives()`** maps each platform key of `PLATFORMS` that `SHA256SUMS` lists to `(archive file name, sha256)`, in `PLATFORMS` order.

- A line is `<64 hex digits> <space or *><file name>`, that is the regular expression `^([0-9a-fA-F]{64}) [ *](\S.*)$`, and the sum is lower-cased.
- An archive is the line whose name is exactly `hscaffold-<version>-<platform>.tar.gz`. Every other name (the Windows `.zip`, the wheel, the sdist, another version) is ignored and logged at `DEBUG`. Blank lines are ignored.
- It raises `FileNotFoundError` when `sums` does not exist.
- It raises `ValueError` when the version is blank, when a non-blank line does not match the expression, or when no archive of the version is listed.
- Each raise is logged at `ERROR` just before.

**`text()`** reads the template (`FileNotFoundError` when it is missing, logged at `ERROR`) and returns `string.Template(...).substitute(version=<version>, archives=<block>)`, where `<block>` is:

- For each OS present, macOS before Linux, a line `  on_macos do` or `  on_linux do`.
- Then, for each of its platforms present, arm before intel:
  - `    on_arm do` or `    on_intel do`;
  - `      url "<base_url>/<archive>"`;
  - `      sha256 "<sum>"`;
  - `    end`.
- Then `  end`.
- The lines are joined with `\n`, with no trailing newline.

Example with only `linux-x86_64`:

```
  on_linux do
    on_intel do
      url "<base_url>/hscaffold-<version>-linux-x86_64.tar.gz"
      sha256 "<sum>"
    end
  end
```

`packaging/homebrew/hscaffold.rb.template` is exactly this text, with the placeholders `$version` and `$archives` and no other `$`:

```ruby
class Hscaffold < Formula
  desc "Generic engine of the source project's ticket harness"
  homepage "https://github.com/gpbcom/harness-scaffold"
  version "$version"
  license "Apache-2.0"

$archives

  def install
    libexec.install Dir["*"]
    bin.write_exec_script libexec/"hscaffold"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/hscaffold --version")
  end
end
```

**`write(folder)`** creates `folder` with its parents and writes `folder / FORMULA_NAME`, holding `text()` ending with exactly one `\n`, in UTF-8 with `\n` line endings. It logs the path at `INFO` and returns it. Running it twice gives the same bytes. It raises what `text()` raises.

**`main()`** first calls `logging.basicConfig(stream=sys.stderr, level=logging.WARNING)`. It reads these environment variables:

- `HSCAFFOLD_RELEASE_VERSION` (required);
- `HSCAFFOLD_RELEASE_SUMS`, the path of `SHA256SUMS` (required);
- `HSCAFFOLD_RELEASE_URL`, the base URL (optional, `RELEASE_URL` when unset or empty);
- `HSCAFFOLD_FORMULA_FOLDER` (optional, `FORMULA_FOLDER` relative to the working folder when unset or empty).

It returns:

- **2** when a required variable is missing or empty. It writes `<NAME> is not set.` on stdout and writes nothing else.
- **1** when `write` raises `ValueError` or `FileNotFoundError`. It writes one sentence naming the problem's kind on stdout and writes no formula.
- **0** when the formula is written. It writes the formula's path and a newline on stdout.

**The local tap**, used by `tests/packaging/homebrew/brew/` in CI only, with no change to the module:

- `HSCAFFOLD_FROZEN_ARCHIVE` is a folder relative to the repository root (`build/archive`) holding exactly one `hscaffold-<version>-<platform>.tar.gz`, where `<version>` is `importlib.metadata.version("harness-scaffold")`.
- `HSCAFFOLD_BREW_TAP` is the name of a throw-away tap (`hscaffold-test/local` in CI).
- The brew tests skip when either variable is unset, when `brew` is not on `PATH`, or on Windows.
- The formula written by `HomebrewFormula(version, <release>/SHA256SUMS, base_url=<release folder>.as_uri()).write(<tap repository>/Formula)` behaves as follows:
  - `brew install <tap>/hscaffold` exits 0, and `<brew --prefix>/bin/hscaffold --version` prints `hscaffold <version>`;
  - `brew test <tap>/hscaffold` exits 0;
  - `brew audit --strict --formula <tap>/hscaffold` exits 0 and reports no problem;
  - with an archive changed by one byte but its original sum, `brew install` exits non-zero with `SHA256 mismatch` in its output, and installs nothing.
~~~~

### <a id="k03"></a>K03: Tests: the package-homebrew workflow

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K05](#k05) |

**Files** (only this task may change them in its wave):

- `tests/packaging/homebrew/workflow/test_package_homebrew.py`

**Done when:** `uv run pytest tests/packaging/homebrew/workflow` collects the tests and fails only because `.github/workflows/package-homebrew.yml` does not exist yet; `uv run ruff check tests/packaging/homebrew/workflow` and `uv run ruff format --check tests/packaging/homebrew/workflow` print no error; `uv run pytest tests/convention -n 2` passes.

**Brief:**

~~~~text
Write `tests/packaging/homebrew/workflow/test_package_homebrew.py`, one class `TestPackageHomebrewWorkflow`. It reads `.github/workflows/package-homebrew.yml` with `yaml.safe_load` and checks the shape pinned in `interface`. That workflow is the job the Tests section of [REQ-T10-03](docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md) asks for: on a macOS and a Linux runner ([Platforms](docs/specs/05-non-functional/platforms.md#measure)), it taps the formula from a local path, installs it, runs `brew test` and `brew audit`, and checks that a changed archive is refused ([REQ-T10-06](docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)). It builds the frozen archive of [REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md) first, the same way `.github/workflows/package-binaries.yml` does.

Model the test on `tests/packaging/freeze/workflow/test_package_binaries.py`:

- fixtures `workflow`, `job` and `steps`;
- a helper that finds one named step;
- the triggers read with `workflow.get("on", workflow.get(True))`, because PyYAML reads the key `on` as `True`.

One test per pinned fact:

- the name;
- the triggers and their paths;
- the permissions;
- the one job and its keys;
- `fail-fast` false;
- the two runners, and no Windows runner;
- the checkout and setup-uv steps;
- each named step's `run`, `id`, `if` and `env`;
- the order of the named steps.

Do not test or change `.github/workflows/package-binaries.yml` or `ci.yml`. Test rules (AGENT.md, Tests):

- one class, no `__init__.py`;
- tests named as sentences;
- `pytest.mark.parametrize` for the cases of one behaviour;
- files opened with `encoding="utf-8"`;
- `typing` generics, never a `|` union, `Any` or `object`;
- British English.

Interface (the tests and the code meet on it): `.github/workflows/package-homebrew.yml`, read with `yaml.safe_load`, where the key `on` loads as `True`:

- **`name`:** `"Package Homebrew"`.
- **`on`:**
  - `pull_request` with `paths` equal to `["packaging/**", "src/**", "tests/packaging/**", "pyproject.toml", "uv.lock", ".github/workflows/package-homebrew.yml"]`;
  - `push` with `branches: ["develop", "master"]` and the same `paths`;
  - `workflow_dispatch` (empty, `null` or `{}`).
- **`permissions`:** `{"contents": "read"}`.
- **`jobs`:** one job, `formula`:
  - `name: "Homebrew · ${{ matrix.os }}"`;
  - `runs-on: "${{ matrix.os }}"`;
  - `timeout-minutes: 45`;
  - `strategy: {"fail-fast": False, "matrix": {"os": ["ubuntu-latest", "macos-latest"]}}`.
- **`steps`**, in this order (eight steps):
  1. `{"uses": "actions/checkout@v5"}`
  2. `{"uses": "astral-sh/setup-uv@v6", "with": {"python-version": "3.11", "enable-cache": True}}`
  3. `name: "Homebrew path"`, `if: "runner.os == 'Linux'"`, `run: 'echo "/home/linuxbrew/.linuxbrew/bin" >> "$GITHUB_PATH"'`
  4. `name: "Install"`, `run: "uv sync --locked --group freeze --no-editable"`
  5. `name: "Freeze"`, `id: "freeze"`, `run: "uv run --no-sync python packaging/freeze/freeze_setup.py"`
  6. `name: "Licences"`, `run: "uv run --no-sync python packaging/freeze/bundled_licences.py"`
  7. `name: "Archive"`, `id: "archive"`, `run: "uv run --no-sync python packaging/freeze/build_archive.py"`
  8. `name: "Formula"`, `run: "uv run --no-sync pytest tests/packaging/homebrew"`, and `env`:
     ```
     {"HSCAFFOLD_FROZEN_ARCHIVE": "build/archive", "HSCAFFOLD_BREW_TAP": "hscaffold-test/local", "HOMEBREW_NO_AUTO_UPDATE": "1", "HOMEBREW_NO_ANALYTICS": "1", "HOMEBREW_NO_ENV_HINTS": "1", "HOMEBREW_NO_INSTALL_CLEANUP": "1"}
     ```
- **Named steps in order:** `["Homebrew path", "Install", "Freeze", "Licences", "Archive", "Formula"]`.
- No step uploads, publishes, commits or opens a pull request: T9.07 does that.
~~~~

### <a id="k04"></a>K04: HomebrewFormula and its template: the formula of a release from SHA256SUMS

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01), [K02](#k02) | [K06](#k06) |

**Files** (only this task may change them in its wave):

- `packaging/homebrew/formula.py`
- `packaging/homebrew/hscaffold.rb.template`

**Done when:** `uv run pytest tests/packaging/homebrew/formula -n 2` passes and `uv run pytest tests/packaging/homebrew/brew` skips without `HSCAFFOLD_BREW_TAP`; `uv run ruff check packaging/homebrew/formula.py`, `uv run ruff format --check packaging/homebrew/formula.py` and `uv run mypy packaging/homebrew/formula.py` print no error; `HSCAFFOLD_RELEASE_VERSION=1.0.0 uv run --no-project python packaging/homebrew/formula.py` exits 2 and prints `HSCAFFOLD_RELEASE_SUMS is not set.`

**Brief:**

~~~~text
Create `packaging/homebrew/formula.py` (class `HomebrewFormula`) and the Ruby template `packaging/homebrew/hscaffold.rb.template`, exactly as pinned in `interface`. Two test folders must pass:

- `tests/packaging/homebrew/formula/` (written by K01);
- `tests/packaging/homebrew/brew/` (written by K02), which runs in the `package-homebrew` workflow on macOS and Linux and skips elsewhere.

The formula is the Homebrew channel of [D17](docs/specs/06-decisions/distribution/d17-install-channels.md) and [REQ-T10-03](docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md):

- It downloads the frozen release archive of each platform ([REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), named `hscaffold-<version>-<os>-<arch>.tar.gz` by `packaging/freeze/build_archive.py`).
- It checks each archive against its SHA-256 from `SHA256SUMS` ([REQ-T10-06](docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)).
- It installs the program with `bin.write_exec_script`, so that the frozen `hscaffold` runs from its own folder with its `lib/`.
- `brew test` runs `hscaffold --version`.

The script is run by T9.07's pipeline later ([REQ-T10-07](docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)), so it reads its inputs from the environment variables of `main()`. Running it again gives the same file ([REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).

Write it like `packaging/pypi/index.py`:

- `from __future__ import annotations`, then the commented import group (standard library only);
- a Google docstring on the class and every method, with `Attributes:` (every constant included), `Args:`, `Returns:`, `Raises:` and `Notes:`;
- the two banners of 28 `#`, sync methods before async ones;
- `typing` generics, never a `|` union, `Any` or `object`;
- files opened with `encoding="utf-8"`;
- lazy logging, with `ERROR` just before each `raise`;
- one sentence per message line, the first ending with `# noqa: E501` when there are two;
- British English, no em dash;
- nothing at module level but the imports, the class and the `__main__` block.

Never import the PyPI library `packaging`: the repository's `packaging/` folder would shadow it.

The template is Ruby data, not Python. Keep its text exactly as pinned, including the explicit `version` line, which acceptance criterion 1 asks for. If you can run `brew style` or `brew audit --strict` on the generated formula and it reports a problem, change neither the template nor the tests: report it in your hand-off with the exact message (TKT-8). Never touch `pyproject.toml`, `uv.lock` or the files of `packaging/freeze/`.

Interface (the tests and the code meet on it): `packaging/homebrew/formula.py` is a script, run as a file (`uv run --no-project python packaging/homebrew/formula.py`). Tests load it by path with `importlib.util.spec_from_file_location`, and the folder `packaging` is never imported as a package. It imports the standard library only (`hashlib` is not needed; `string.Template`, `re`, `os`, `sys`, `logging`, `pathlib`, `typing`).

```python
class HomebrewFormula:
    PROGRAM: ClassVar[str] = "hscaffold"
    TEMPLATE_NAME: ClassVar[str] = "hscaffold.rb.template"
    FORMULA_NAME: ClassVar[str] = "hscaffold.rb"
    FORMULA_FOLDER: ClassVar[str] = "build/homebrew"
    RELEASE_URL: ClassVar[str] = "https://github.com/gpbcom/harness-scaffold/releases/download/v{version}"
    PLATFORMS: ClassVar[Dict[str, Tuple[str, str]]] = {
        "macos-arm64": ("on_macos", "on_arm"),
        "macos-x86_64": ("on_macos", "on_intel"),
        "linux-arm64": ("on_linux", "on_arm"),
        "linux-x86_64": ("on_linux", "on_intel"),
    }

    def __init__(self, version: str, sums: Path, base_url: Optional[str] = None, template: Optional[Path] = None, logger: Optional[Logger] = None) -> None: ...
    def archives(self) -> Dict[str, Tuple[str, str]]: ...
    def text(self) -> str: ...
    def write(self, folder: Path) -> Path: ...
    @staticmethod
    def main() -> int: ...
```

The file ends with `if __name__ == "__main__": sys.exit(HomebrewFormula.main())`.

**`__init__`:**

- `version` is the release version, stored stripped.
- `sums` is the path of `SHA256SUMS`.
- `base_url` is `RELEASE_URL.format(version=version)` when `None`, and has its trailing `/` stripped.
- `template` is `Path(__file__).resolve().parent / TEMPLATE_NAME` when `None`.
- The logger is stored as `self.logger = logger if logger else getLogger(__name__)`.

**`archives()`** maps each platform key of `PLATFORMS` that `SHA256SUMS` lists to `(archive file name, sha256)`, in `PLATFORMS` order.

- A line is `<64 hex digits> <space or *><file name>`, that is the regular expression `^([0-9a-fA-F]{64}) [ *](\S.*)$`, and the sum is lower-cased.
- An archive is the line whose name is exactly `hscaffold-<version>-<platform>.tar.gz`. Every other name (the Windows `.zip`, the wheel, the sdist, another version) is ignored and logged at `DEBUG`. Blank lines are ignored.
- It raises `FileNotFoundError` when `sums` does not exist.
- It raises `ValueError` when the version is blank, when a non-blank line does not match the expression, or when no archive of the version is listed.
- Each raise is logged at `ERROR` just before.

**`text()`** reads the template (`FileNotFoundError` when it is missing, logged at `ERROR`) and returns `string.Template(...).substitute(version=<version>, archives=<block>)`, where `<block>` is:

- For each OS present, macOS before Linux, a line `  on_macos do` or `  on_linux do`.
- Then, for each of its platforms present, arm before intel:
  - `    on_arm do` or `    on_intel do`;
  - `      url "<base_url>/<archive>"`;
  - `      sha256 "<sum>"`;
  - `    end`.
- Then `  end`.
- The lines are joined with `\n`, with no trailing newline.

Example with only `linux-x86_64`:

```
  on_linux do
    on_intel do
      url "<base_url>/hscaffold-<version>-linux-x86_64.tar.gz"
      sha256 "<sum>"
    end
  end
```

`packaging/homebrew/hscaffold.rb.template` is exactly this text, with the placeholders `$version` and `$archives` and no other `$`:

```ruby
class Hscaffold < Formula
  desc "Generic engine of the source project's ticket harness"
  homepage "https://github.com/gpbcom/harness-scaffold"
  version "$version"
  license "Apache-2.0"

$archives

  def install
    libexec.install Dir["*"]
    bin.write_exec_script libexec/"hscaffold"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/hscaffold --version")
  end
end
```

**`write(folder)`** creates `folder` with its parents and writes `folder / FORMULA_NAME`, holding `text()` ending with exactly one `\n`, in UTF-8 with `\n` line endings. It logs the path at `INFO` and returns it. Running it twice gives the same bytes. It raises what `text()` raises.

**`main()`** first calls `logging.basicConfig(stream=sys.stderr, level=logging.WARNING)`. It reads these environment variables:

- `HSCAFFOLD_RELEASE_VERSION` (required);
- `HSCAFFOLD_RELEASE_SUMS`, the path of `SHA256SUMS` (required);
- `HSCAFFOLD_RELEASE_URL`, the base URL (optional, `RELEASE_URL` when unset or empty);
- `HSCAFFOLD_FORMULA_FOLDER` (optional, `FORMULA_FOLDER` relative to the working folder when unset or empty).

It returns:

- **2** when a required variable is missing or empty. It writes `<NAME> is not set.` on stdout and writes nothing else.
- **1** when `write` raises `ValueError` or `FileNotFoundError`. It writes one sentence naming the problem's kind on stdout and writes no formula.
- **0** when the formula is written. It writes the formula's path and a newline on stdout.

**The local tap**, used by `tests/packaging/homebrew/brew/` in CI only, with no change to the module:

- `HSCAFFOLD_FROZEN_ARCHIVE` is a folder relative to the repository root (`build/archive`) holding exactly one `hscaffold-<version>-<platform>.tar.gz`, where `<version>` is `importlib.metadata.version("harness-scaffold")`.
- `HSCAFFOLD_BREW_TAP` is the name of a throw-away tap (`hscaffold-test/local` in CI).
- The brew tests skip when either variable is unset, when `brew` is not on `PATH`, or on Windows.
- The formula written by `HomebrewFormula(version, <release>/SHA256SUMS, base_url=<release folder>.as_uri()).write(<tap repository>/Formula)` behaves as follows:
  - `brew install <tap>/hscaffold` exits 0, and `<brew --prefix>/bin/hscaffold --version` prints `hscaffold <version>`;
  - `brew test <tap>/hscaffold` exits 0;
  - `brew audit --strict --formula <tap>/hscaffold` exits 0 and reports no problem;
  - with an archive changed by one byte but its original sum, `brew install` exits non-zero with `SHA256 mismatch` in its output, and installs nothing.
~~~~

### <a id="k05"></a>K05: The package-homebrew workflow on macOS and Linux

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K06](#k06), [K07](#k07) |

**Files** (only this task may change them in its wave):

- `.github/workflows/package-homebrew.yml`

**Done when:** `uv run pytest tests/packaging/homebrew/workflow -n 2` passes, and `python3 -c "import yaml; yaml.safe_load(open('.github/workflows/package-homebrew.yml', encoding='utf-8'))"` exits 0.

**Brief:**

~~~~text
Create `.github/workflows/package-homebrew.yml` exactly as pinned in `interface`, so that `tests/packaging/homebrew/workflow/test_package_homebrew.py` (written by K03) passes. It is the job of the Tests section of [REQ-T10-03](docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md), on a macOS and a Linux runner ([Platforms](docs/specs/05-non-functional/platforms.md#measure)):

- It builds the frozen archive of [REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), with the same steps as `.github/workflows/package-binaries.yml`.
- It runs `tests/packaging/homebrew`. Those tests make a test release with its `SHA256SUMS` ([REQ-T10-06](docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)) and write the formula into a throw-away local tap. They install it, run `brew test` and `brew audit --strict`, and check that a changed archive is refused.

The workflow follows the conventions of `package-binaries.yml`: the action versions, a YAML anchor for the shared `paths`, `uv sync --locked --group freeze --no-editable` and `uv run --no-sync`. Change neither `package-binaries.yml` nor `ci.yml`.

On Linux, the runner's Homebrew is not on `PATH`, so the `Homebrew path` step adds `/home/linuxbrew/.linuxbrew/bin` to `$GITHUB_PATH`.

The workflow publishes nothing, opens no pull request to a tap and signs nothing. The publishing step and the dry run belong to T9.07 ([REQ-T10-07](docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)), and signing waits for [Q4](docs/specs/07-questions/q4-code-signing-of-the-binaries.md).

Add a short comment above the job saying what it does, in British English, with no em dash.

Interface (the tests and the code meet on it): `.github/workflows/package-homebrew.yml`, read with `yaml.safe_load`, where the key `on` loads as `True`:

- **`name`:** `"Package Homebrew"`.
- **`on`:**
  - `pull_request` with `paths` equal to `["packaging/**", "src/**", "tests/packaging/**", "pyproject.toml", "uv.lock", ".github/workflows/package-homebrew.yml"]`;
  - `push` with `branches: ["develop", "master"]` and the same `paths`;
  - `workflow_dispatch` (empty, `null` or `{}`).
- **`permissions`:** `{"contents": "read"}`.
- **`jobs`:** one job, `formula`:
  - `name: "Homebrew · ${{ matrix.os }}"`;
  - `runs-on: "${{ matrix.os }}"`;
  - `timeout-minutes: 45`;
  - `strategy: {"fail-fast": False, "matrix": {"os": ["ubuntu-latest", "macos-latest"]}}`.
- **`steps`**, in this order (eight steps):
  1. `{"uses": "actions/checkout@v5"}`
  2. `{"uses": "astral-sh/setup-uv@v6", "with": {"python-version": "3.11", "enable-cache": True}}`
  3. `name: "Homebrew path"`, `if: "runner.os == 'Linux'"`, `run: 'echo "/home/linuxbrew/.linuxbrew/bin" >> "$GITHUB_PATH"'`
  4. `name: "Install"`, `run: "uv sync --locked --group freeze --no-editable"`
  5. `name: "Freeze"`, `id: "freeze"`, `run: "uv run --no-sync python packaging/freeze/freeze_setup.py"`
  6. `name: "Licences"`, `run: "uv run --no-sync python packaging/freeze/bundled_licences.py"`
  7. `name: "Archive"`, `id: "archive"`, `run: "uv run --no-sync python packaging/freeze/build_archive.py"`
  8. `name: "Formula"`, `run: "uv run --no-sync pytest tests/packaging/homebrew"`, and `env`:
     ```
     {"HSCAFFOLD_FROZEN_ARCHIVE": "build/archive", "HSCAFFOLD_BREW_TAP": "hscaffold-test/local", "HOMEBREW_NO_AUTO_UPDATE": "1", "HOMEBREW_NO_ANALYTICS": "1", "HOMEBREW_NO_ENV_HINTS": "1", "HOMEBREW_NO_INSTALL_CLEANUP": "1"}
     ```
- **Named steps in order:** `["Homebrew path", "Install", "Freeze", "Licences", "Archive", "Formula"]`.
- No step uploads, publishes, commits or opens a pull request: T9.07 does that.
~~~~

### <a id="k06"></a>K06: READMEs of the tap (packaging/homebrew/) and of packaging/

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K04](#k04), [K05](#k05) | none |

**Files** (only this task may change them in its wave):

- `packaging/homebrew/README.md`
- `packaging/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder packaging/homebrew` and `python3 .claude/scripts/docs/readmes.py check --folder packaging` print nothing.

**Brief:**

Write the tap README `packaging/homebrew/README.md` and update `packaging/README.md`, with the `readme` skill (`.claude/skills/readme/`): the root README's header, the sections in order, prose on how it works and a Mermaid diagram (TKT-29).

**`packaging/homebrew/README.md`** is the README of the tap. It applies criterion 7 of [REQ-T10-03](docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md) and acceptance criterion 6 of [TICKET.md](docs/tickets/T9.03/TICKET.md), in the shape of [REQ-T11-01](docs/specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md). It says:

- **How to add the tap and install:** `brew tap gpbcom/tap`, `brew install gpbcom/tap/hscaffold` (or the one-line form), `brew upgrade hscaffold`, `hscaffold --version`. The tap name `gpbcom/tap` (repository `gpbcom/homebrew-tap`) is Proposed: say so in the status note, as [REQ-T10-03](docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md) and the P9 phase page leave it open.
- **Supported systems:** macOS and Linux, on the archives the release ships ([REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md)).
- **What the formula checks:** each archive is checked against its SHA-256 from `SHA256SUMS`, and Homebrew refuses a changed archive ([REQ-T10-06](docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)). The binaries are unsigned, because [Q4](docs/specs/07-questions/q4-code-signing-of-the-binaries.md) is open.
- **How it works**, with a Mermaid diagram, for maintainers:
  - `formula.py` (`HomebrewFormula`) reads `SHA256SUMS` and fills `hscaffold.rb.template` with the version, the URL of each platform's archive and its sum.
  - Its environment variables are `HSCAFFOLD_RELEASE_VERSION`, `HSCAFFOLD_RELEASE_SUMS`, `HSCAFFOLD_RELEASE_URL` and `HSCAFFOLD_FORMULA_FOLDER`, and it writes `build/homebrew/hscaffold.rb` by default.
  - The formula installs the frozen program with `write_exec_script`, and `brew test` runs `hscaffold --version`.
- **Testing:**
  - `uv run pytest tests/packaging/homebrew/formula -n 2` tests the generator.
  - The `package-homebrew` workflow (`.github/workflows/package-homebrew.yml`) runs the local-tap tests on `ubuntu-latest` and `macos-latest`, with `HSCAFFOLD_FROZEN_ARCHIVE` and `HSCAFFOLD_BREW_TAP`.
- **Not built here:** publishing the formula to the tap on each release, by a commit or a pull request with a dry run that changes nothing, is T9.07's ([REQ-T10-07](docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)). So is `SHA256SUMS` on a real release (T9.06).
- **Related documentation**, with links to [D17](docs/specs/06-decisions/distribution/d17-install-channels.md) and [T10](docs/specs/03-technical/t10-distribution/README.md).

**`packaging/README.md`:**

- Add the Homebrew formula to the table of what it delivers, to the business logic and to `## ⚙️ How it works` (a short sub-section linking `homebrew/README.md`), to the Structure tree and to Testing.
- Update the status note.
- Remove the Homebrew formula from the list of what is "Proposed for P9 and later, not built here".

Link every page as a relative path. Write British English, with no em dash. Do not draw or change a `.graphify/` folder (TKT-29): the graphs are drawn when the phase ends. Change no other README.

### <a id="k07"></a>K07: README of .github/workflows/: the package-homebrew workflow

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K05](#k05) | none |

**Files** (only this task may change them in its wave):

- `.github/workflows/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder .github/workflows` prints nothing.

**Brief:**

Update `.github/workflows/README.md` for the new workflow `package-homebrew.yml`, the way the `package-binaries` workflow is described there. Cover:

- what it does: on `ubuntu-latest` and `macos-latest`, it freezes and archives the engine, then runs `tests/packaging/homebrew`, which writes the formula into a throw-away local tap, installs it, runs `brew test` and `brew audit --strict`, and checks that a changed archive is refused;
- its triggers and paths;
- its environment variables (`HSCAFFOLD_FROZEN_ARCHIVE`, `HSCAFFOLD_BREW_TAP` and the `HOMEBREW_NO_*` ones);
- that it publishes nothing, since publishing to the tap is T9.07's.

It applies the Tests section of [REQ-T10-03](docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md) and [D17](docs/specs/06-decisions/distribution/d17-install-channels.md). Add the workflow to the README's lists, tables, diagram and structure where `package-binaries.yml` appears.

Follow the `readme` skill (`.claude/skills/readme/`): British English, no em dash, relative links. Do not draw or change a `.graphify/` folder (TKT-29).

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: the formula generated from SHA256SUMS",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/homebrew/formula/test_text.py",
      "tests/packaging/homebrew/formula/test_script.py"
    ],
    "brief": "Write the tests of the new script `packaging/homebrew/formula.py` and its template `packaging/homebrew/hscaffold.rb.template`, both pinned in `interface`. Together they write the Homebrew formula of a release, as asked by:\n\n- [REQ-T10-03](docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md), criterion 1;\n- [REQ-T10-06](docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md), criteria 1 and 3: the SHA-256 is taken from `SHA256SUMS`;\n- [D17](docs/specs/06-decisions/distribution/d17-install-channels.md), where Homebrew is one of the install channels.\n\nThe archive names are those of [REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), as `packaging/freeze/build_archive.py` writes them: `hscaffold-<version>-<os>-<arch>.tar.gz`.\n\nLoad the module by path with `importlib.util.spec_from_file_location`, as `tests/packaging/pypi/index/test_index.py` does. Never import `packaging` as a package: the folder's name would shadow the PyPI library. Write every `SHA256SUMS` and template into `tmp_path` (`encoding=\"utf-8\"`). Use real files, never mocks.\n\n**`tests/packaging/homebrew/formula/test_text.py`, class `TestHomebrewFormula`.** Tests named as sentences:\n\n1. `archives()` keeps the four macOS and Linux archives of the version, keyed by platform in `PLATFORMS` order, with each sum lower-cased. It ignores:\n   - the Windows `.zip`, the wheel and the source distribution;\n   - an archive of another version;\n   - blank lines.\n   It accepts both the `<sum>  <name>` and the `<sum> *<name>` forms.\n2. `archives()` raises `ValueError` when a non-blank line is malformed (parametrize: a sum of 63 hex digits, a sum that is not hex, a line with no name). It also raises `ValueError` when no archive of the version is listed, or when the version is blank.\n3. `archives()` raises `FileNotFoundError` when the sums file is missing.\n4. `text()` holds:\n   - `class Hscaffold < Formula`;\n   - `version \"<version>\"`;\n   - `license \"Apache-2.0\"`;\n   - `homepage \"https://github.com/gpbcom/harness-scaffold\"`;\n   - `bin.write_exec_script libexec/\"hscaffold\"`;\n   - a `test do` block that runs `hscaffold --version`.\n5. For each archive, `text()` holds the line `url \"<base_url>/<archive>\"`, and the next non-blank line is `sha256 \"<sum>\"`. Its enclosing blocks are the nearest lines above it at a smaller indentation that start with `on_`. Assert they are `on_arm do` or `on_intel do`, then `on_macos do` or `on_linux do`, as `PLATFORMS` maps the archive's platform.\n6. With only `linux-x86_64` listed, `text()` holds no `on_macos` and no `on_arm`. The `$archives` block equals exactly the pinned text for that one platform.\n7. When `base_url` is `None`, the URLs start with `https://github.com/gpbcom/harness-scaffold/releases/download/v<version>/`. A trailing `/` in a given `base_url` is stripped.\n8. `write(folder)` creates `folder` (parents included) and writes `folder/hscaffold.rb` holding `text()`, ending with exactly one newline. It returns that path. Running it twice gives the same bytes ([REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).\n9. `text()` raises `FileNotFoundError` when the template given does not exist.\n10. With the real template (`template=None`), `text()` holds no `$` placeholder left.\n\n**`tests/packaging/homebrew/formula/test_script.py`, class `TestHomebrewFormulaScript`.** Run the script as a child process (`[sys.executable, str(SCRIPT)]`), with the `HSCAFFOLD_*` variables of the environment removed and then set per case:\n\n- with the version, sums, URL and folder set, it exits 0, prints the written path on stdout and writes the formula;\n- with `HSCAFFOLD_RELEASE_VERSION` or `HSCAFFOLD_RELEASE_SUMS` missing, it exits 2, writes nothing and names the missing variable on stdout;\n- with a malformed sums file, or one that is missing, it exits 1 and writes nothing.\n\nTest rules (AGENT.md, Tests):\n\n- one `Test<Subject>` class per file, no `__init__.py`;\n- `from __future__ import annotations` first;\n- `typing` generics, never a `|` union, `Any` or `object`;\n- `pytest.mark.parametrize` for the cases of one behaviour;\n- the specific exception asserted;\n- British English, no em dash.\n\nIf a behaviour cannot be tested without a file of another task, report it in `blocked_by` (TKT-19).\n\nInterface (the tests and the code meet on it): `packaging/homebrew/formula.py` is a script, run as a file (`uv run --no-project python packaging/homebrew/formula.py`). Tests load it by path with `importlib.util.spec_from_file_location`, and the folder `packaging` is never imported as a package. It imports the standard library only (`hashlib` is not needed; `string.Template`, `re`, `os`, `sys`, `logging`, `pathlib`, `typing`).\n\n```python\nclass HomebrewFormula:\n    PROGRAM: ClassVar[str] = \"hscaffold\"\n    TEMPLATE_NAME: ClassVar[str] = \"hscaffold.rb.template\"\n    FORMULA_NAME: ClassVar[str] = \"hscaffold.rb\"\n    FORMULA_FOLDER: ClassVar[str] = \"build/homebrew\"\n    RELEASE_URL: ClassVar[str] = \"https://github.com/gpbcom/harness-scaffold/releases/download/v{version}\"\n    PLATFORMS: ClassVar[Dict[str, Tuple[str, str]]] = {\n        \"macos-arm64\": (\"on_macos\", \"on_arm\"),\n        \"macos-x86_64\": (\"on_macos\", \"on_intel\"),\n        \"linux-arm64\": (\"on_linux\", \"on_arm\"),\n        \"linux-x86_64\": (\"on_linux\", \"on_intel\"),\n    }\n\n    def __init__(self, version: str, sums: Path, base_url: Optional[str] = None, template: Optional[Path] = None, logger: Optional[Logger] = None) -> None: ...\n    def archives(self) -> Dict[str, Tuple[str, str]]: ...\n    def text(self) -> str: ...\n    def write(self, folder: Path) -> Path: ...\n    @staticmethod\n    def main() -> int: ...\n```\n\nThe file ends with `if __name__ == \"__main__\": sys.exit(HomebrewFormula.main())`.\n\n**`__init__`:**\n\n- `version` is the release version, stored stripped.\n- `sums` is the path of `SHA256SUMS`.\n- `base_url` is `RELEASE_URL.format(version=version)` when `None`, and has its trailing `/` stripped.\n- `template` is `Path(__file__).resolve().parent / TEMPLATE_NAME` when `None`.\n- The logger is stored as `self.logger = logger if logger else getLogger(__name__)`.\n\n**`archives()`** maps each platform key of `PLATFORMS` that `SHA256SUMS` lists to `(archive file name, sha256)`, in `PLATFORMS` order.\n\n- A line is `<64 hex digits> <space or *><file name>`, that is the regular expression `^([0-9a-fA-F]{64}) [ *](\\S.*)$`, and the sum is lower-cased.\n- An archive is the line whose name is exactly `hscaffold-<version>-<platform>.tar.gz`. Every other name (the Windows `.zip`, the wheel, the sdist, another version) is ignored and logged at `DEBUG`. Blank lines are ignored.\n- It raises `FileNotFoundError` when `sums` does not exist.\n- It raises `ValueError` when the version is blank, when a non-blank line does not match the expression, or when no archive of the version is listed.\n- Each raise is logged at `ERROR` just before.\n\n**`text()`** reads the template (`FileNotFoundError` when it is missing, logged at `ERROR`) and returns `string.Template(...).substitute(version=<version>, archives=<block>)`, where `<block>` is:\n\n- For each OS present, macOS before Linux, a line `  on_macos do` or `  on_linux do`.\n- Then, for each of its platforms present, arm before intel:\n  - `    on_arm do` or `    on_intel do`;\n  - `      url \"<base_url>/<archive>\"`;\n  - `      sha256 \"<sum>\"`;\n  - `    end`.\n- Then `  end`.\n- The lines are joined with `\\n`, with no trailing newline.\n\nExample with only `linux-x86_64`:\n\n```\n  on_linux do\n    on_intel do\n      url \"<base_url>/hscaffold-<version>-linux-x86_64.tar.gz\"\n      sha256 \"<sum>\"\n    end\n  end\n```\n\n`packaging/homebrew/hscaffold.rb.template` is exactly this text, with the placeholders `$version` and `$archives` and no other `$`:\n\n```ruby\nclass Hscaffold < Formula\n  desc \"Generic engine of the source project's ticket harness\"\n  homepage \"https://github.com/gpbcom/harness-scaffold\"\n  version \"$version\"\n  license \"Apache-2.0\"\n\n$archives\n\n  def install\n    libexec.install Dir[\"*\"]\n    bin.write_exec_script libexec/\"hscaffold\"\n  end\n\n  test do\n    assert_match version.to_s, shell_output(\"#{bin}/hscaffold --version\")\n  end\nend\n```\n\n**`write(folder)`** creates `folder` with its parents and writes `folder / FORMULA_NAME`, holding `text()` ending with exactly one `\\n`, in UTF-8 with `\\n` line endings. It logs the path at `INFO` and returns it. Running it twice gives the same bytes. It raises what `text()` raises.\n\n**`main()`** first calls `logging.basicConfig(stream=sys.stderr, level=logging.WARNING)`. It reads these environment variables:\n\n- `HSCAFFOLD_RELEASE_VERSION` (required);\n- `HSCAFFOLD_RELEASE_SUMS`, the path of `SHA256SUMS` (required);\n- `HSCAFFOLD_RELEASE_URL`, the base URL (optional, `RELEASE_URL` when unset or empty);\n- `HSCAFFOLD_FORMULA_FOLDER` (optional, `FORMULA_FOLDER` relative to the working folder when unset or empty).\n\nIt returns:\n\n- **2** when a required variable is missing or empty. It writes `<NAME> is not set.` on stdout and writes nothing else.\n- **1** when `write` raises `ValueError` or `FileNotFoundError`. It writes one sentence naming the problem's kind on stdout and writes no formula.\n- **0** when the formula is written. It writes the formula's path and a newline on stdout.\n\n**The local tap**, used by `tests/packaging/homebrew/brew/` in CI only, with no change to the module:\n\n- `HSCAFFOLD_FROZEN_ARCHIVE` is a folder relative to the repository root (`build/archive`) holding exactly one `hscaffold-<version>-<platform>.tar.gz`, where `<version>` is `importlib.metadata.version(\"harness-scaffold\")`.\n- `HSCAFFOLD_BREW_TAP` is the name of a throw-away tap (`hscaffold-test/local` in CI).\n- The brew tests skip when either variable is unset, when `brew` is not on `PATH`, or on Windows.\n- The formula written by `HomebrewFormula(version, <release>/SHA256SUMS, base_url=<release folder>.as_uri()).write(<tap repository>/Formula)` behaves as follows:\n  - `brew install <tap>/hscaffold` exits 0, and `<brew --prefix>/bin/hscaffold --version` prints `hscaffold <version>`;\n  - `brew test <tap>/hscaffold` exits 0;\n  - `brew audit --strict --formula <tap>/hscaffold` exits 0 and reports no problem;\n  - with an archive changed by one byte but its original sum, `brew install` exits non-zero with `SHA256 mismatch` in its output, and installs nothing.",
    "done_when": "`uv run pytest tests/packaging/homebrew/formula` collects every test and fails only because `packaging/homebrew/formula.py` does not exist yet; `uv run ruff check tests/packaging/homebrew/formula` and `uv run ruff format --check tests/packaging/homebrew/formula` print no error; `uv run pytest tests/convention -n 2` passes.",
    "interface": "`packaging/homebrew/formula.py` is a script, run as a file (`uv run --no-project python packaging/homebrew/formula.py`). Tests load it by path with `importlib.util.spec_from_file_location`, and the folder `packaging` is never imported as a package. It imports the standard library only (`hashlib` is not needed; `string.Template`, `re`, `os`, `sys`, `logging`, `pathlib`, `typing`).\n\n```python\nclass HomebrewFormula:\n    PROGRAM: ClassVar[str] = \"hscaffold\"\n    TEMPLATE_NAME: ClassVar[str] = \"hscaffold.rb.template\"\n    FORMULA_NAME: ClassVar[str] = \"hscaffold.rb\"\n    FORMULA_FOLDER: ClassVar[str] = \"build/homebrew\"\n    RELEASE_URL: ClassVar[str] = \"https://github.com/gpbcom/harness-scaffold/releases/download/v{version}\"\n    PLATFORMS: ClassVar[Dict[str, Tuple[str, str]]] = {\n        \"macos-arm64\": (\"on_macos\", \"on_arm\"),\n        \"macos-x86_64\": (\"on_macos\", \"on_intel\"),\n        \"linux-arm64\": (\"on_linux\", \"on_arm\"),\n        \"linux-x86_64\": (\"on_linux\", \"on_intel\"),\n    }\n\n    def __init__(self, version: str, sums: Path, base_url: Optional[str] = None, template: Optional[Path] = None, logger: Optional[Logger] = None) -> None: ...\n    def archives(self) -> Dict[str, Tuple[str, str]]: ...\n    def text(self) -> str: ...\n    def write(self, folder: Path) -> Path: ...\n    @staticmethod\n    def main() -> int: ...\n```\n\nThe file ends with `if __name__ == \"__main__\": sys.exit(HomebrewFormula.main())`.\n\n**`__init__`:**\n\n- `version` is the release version, stored stripped.\n- `sums` is the path of `SHA256SUMS`.\n- `base_url` is `RELEASE_URL.format(version=version)` when `None`, and has its trailing `/` stripped.\n- `template` is `Path(__file__).resolve().parent / TEMPLATE_NAME` when `None`.\n- The logger is stored as `self.logger = logger if logger else getLogger(__name__)`.\n\n**`archives()`** maps each platform key of `PLATFORMS` that `SHA256SUMS` lists to `(archive file name, sha256)`, in `PLATFORMS` order.\n\n- A line is `<64 hex digits> <space or *><file name>`, that is the regular expression `^([0-9a-fA-F]{64}) [ *](\\S.*)$`, and the sum is lower-cased.\n- An archive is the line whose name is exactly `hscaffold-<version>-<platform>.tar.gz`. Every other name (the Windows `.zip`, the wheel, the sdist, another version) is ignored and logged at `DEBUG`. Blank lines are ignored.\n- It raises `FileNotFoundError` when `sums` does not exist.\n- It raises `ValueError` when the version is blank, when a non-blank line does not match the expression, or when no archive of the version is listed.\n- Each raise is logged at `ERROR` just before.\n\n**`text()`** reads the template (`FileNotFoundError` when it is missing, logged at `ERROR`) and returns `string.Template(...).substitute(version=<version>, archives=<block>)`, where `<block>` is:\n\n- For each OS present, macOS before Linux, a line `  on_macos do` or `  on_linux do`.\n- Then, for each of its platforms present, arm before intel:\n  - `    on_arm do` or `    on_intel do`;\n  - `      url \"<base_url>/<archive>\"`;\n  - `      sha256 \"<sum>\"`;\n  - `    end`.\n- Then `  end`.\n- The lines are joined with `\\n`, with no trailing newline.\n\nExample with only `linux-x86_64`:\n\n```\n  on_linux do\n    on_intel do\n      url \"<base_url>/hscaffold-<version>-linux-x86_64.tar.gz\"\n      sha256 \"<sum>\"\n    end\n  end\n```\n\n`packaging/homebrew/hscaffold.rb.template` is exactly this text, with the placeholders `$version` and `$archives` and no other `$`:\n\n```ruby\nclass Hscaffold < Formula\n  desc \"Generic engine of the source project's ticket harness\"\n  homepage \"https://github.com/gpbcom/harness-scaffold\"\n  version \"$version\"\n  license \"Apache-2.0\"\n\n$archives\n\n  def install\n    libexec.install Dir[\"*\"]\n    bin.write_exec_script libexec/\"hscaffold\"\n  end\n\n  test do\n    assert_match version.to_s, shell_output(\"#{bin}/hscaffold --version\")\n  end\nend\n```\n\n**`write(folder)`** creates `folder` with its parents and writes `folder / FORMULA_NAME`, holding `text()` ending with exactly one `\\n`, in UTF-8 with `\\n` line endings. It logs the path at `INFO` and returns it. Running it twice gives the same bytes. It raises what `text()` raises.\n\n**`main()`** first calls `logging.basicConfig(stream=sys.stderr, level=logging.WARNING)`. It reads these environment variables:\n\n- `HSCAFFOLD_RELEASE_VERSION` (required);\n- `HSCAFFOLD_RELEASE_SUMS`, the path of `SHA256SUMS` (required);\n- `HSCAFFOLD_RELEASE_URL`, the base URL (optional, `RELEASE_URL` when unset or empty);\n- `HSCAFFOLD_FORMULA_FOLDER` (optional, `FORMULA_FOLDER` relative to the working folder when unset or empty).\n\nIt returns:\n\n- **2** when a required variable is missing or empty. It writes `<NAME> is not set.` on stdout and writes nothing else.\n- **1** when `write` raises `ValueError` or `FileNotFoundError`. It writes one sentence naming the problem's kind on stdout and writes no formula.\n- **0** when the formula is written. It writes the formula's path and a newline on stdout.\n\n**The local tap**, used by `tests/packaging/homebrew/brew/` in CI only, with no change to the module:\n\n- `HSCAFFOLD_FROZEN_ARCHIVE` is a folder relative to the repository root (`build/archive`) holding exactly one `hscaffold-<version>-<platform>.tar.gz`, where `<version>` is `importlib.metadata.version(\"harness-scaffold\")`.\n- `HSCAFFOLD_BREW_TAP` is the name of a throw-away tap (`hscaffold-test/local` in CI).\n- The brew tests skip when either variable is unset, when `brew` is not on `PATH`, or on Windows.\n- The formula written by `HomebrewFormula(version, <release>/SHA256SUMS, base_url=<release folder>.as_uri()).write(<tap repository>/Formula)` behaves as follows:\n  - `brew install <tap>/hscaffold` exits 0, and `<brew --prefix>/bin/hscaffold --version` prints `hscaffold <version>`;\n  - `brew test <tap>/hscaffold` exits 0;\n  - `brew audit --strict --formula <tap>/hscaffold` exits 0 and reports no problem;\n  - with an archive changed by one byte but its original sum, `brew install` exits non-zero with `SHA256 mismatch` in its output, and installs nothing.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: install, test, audit and a changed archive from a local tap",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/homebrew/brew/conftest.py",
      "tests/packaging/homebrew/brew/test_tap.py"
    ],
    "brief": "Write the tests that install the formula from a throw-away local tap, the way a user on a clean macOS or Linux machine would install it. They apply these criteria of [REQ-T10-03](docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md):\n\n- criterion 2: install, then `hscaffold --version` prints the version;\n- criterion 3: `brew test` passes;\n- criterion 4: `brew audit --strict` reports nothing;\n- criterion 5: a changed archive is refused.\n\nThey also apply its Tests section, and criterion 3 of [REQ-T10-06](docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md), on the two systems of [Platforms](docs/specs/05-non-functional/platforms.md#measure). The binary is the frozen archive of [REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), which CI builds just before, and the tests use it as a test release (T9.03 assumption, until T9.06 publishes `SHA256SUMS`). The workflow `package-homebrew.yml` runs them on `ubuntu-latest` and `macos-latest`, in order and never with `-n`.\n\n**`tests/packaging/homebrew/brew/conftest.py`** holds the fixtures, and no class:\n\n- **`homebrew`:** skips when:\n  - `HSCAFFOLD_FROZEN_ARCHIVE` or `HSCAFFOLD_BREW_TAP` is unset;\n  - `shutil.which(\"brew\")` is `None`;\n  - `sys.platform == \"win32\"`.\n  \n  Otherwise it returns the tap name.\n- **`release`** (module scope, with `tmp_path_factory`):\n  - It finds the one `.tar.gz` of `<repo root>/<HSCAFFOLD_FROZEN_ARCHIVE>`, whose name must be `hscaffold-<version>-<platform>.tar.gz` with `<version>` = `importlib.metadata.version(\"harness-scaffold\")`.\n  - It copies the archive to `<tmp>/release/v<version>/`.\n  - It writes `SHA256SUMS` there, one line `<sha256 hex>  <name>` (with `hashlib`).\n  - It returns the folder and the version.\n- **`tap`** (module scope):\n  - It runs `brew tap-new --no-git <tap>`, then finds the tap's folder with `brew --repository <tap>`.\n  - It loads `packaging/homebrew/formula.py` by path with `importlib.util.spec_from_file_location`, never as a package.\n  - It writes the formula with `HomebrewFormula(version, release / \"SHA256SUMS\", base_url=release.as_uri()).write(<tap folder>/\"Formula\")`.\n  - It yields.\n  - On teardown it runs `brew uninstall --force hscaffold` and `brew untap --force <tap>`, even after a failure (TKT-27).\n\nEvery `subprocess.run` has captured text output, `check=False`, `stdin=DEVNULL` and a timeout of 900 s.\n\n**`tests/packaging/homebrew/brew/test_tap.py`, class `TestHomebrewTap`.** Tests named as sentences, in this file order:\n\n1. `brew install <tap>/hscaffold` exits 0. Then `<brew --prefix>/bin/hscaffold --version` exits 0 and prints `hscaffold <version>`.\n2. `brew test <tap>/hscaffold` exits 0.\n3. `brew audit --strict --formula <tap>/hscaffold` exits 0, and its output names no problem.\n4. A changed archive is refused:\n   - Copy the archive to `<tmp>/tampered/v<version>/` and flip one byte in its middle.\n   - Rewrite the tap's formula with the original `SHA256SUMS`, but with `base_url` the tampered folder's URI.\n   - Run `brew uninstall --force hscaffold`, and delete the file that `brew --cache <tap>/hscaffold` names, if it exists.\n   - Assert that `brew install <tap>/hscaffold` exits non-zero with `SHA256 mismatch` in its output, and that `brew list --versions hscaffold` lists nothing.\n   - In a `finally`, write the original formula back.\n\nEach test that needs an installed formula installs it when `brew list --versions hscaffold` lists nothing, so that a test run alone still passes.\n\nWithout `HSCAFFOLD_BREW_TAP` every test skips, so the normal suite never touches a developer's Homebrew. Test rules (AGENT.md, Tests):\n\n- one `Test<Subject>` class, no `__init__.py`;\n- `from __future__ import annotations` first;\n- `typing` generics, never a `|` union, `Any` or `object`;\n- files opened with `encoding=\"utf-8\"`;\n- no `unittest.mock`;\n- British English, no em dash.\n\nIf a behaviour cannot be tested without a file of another task, report it in `blocked_by` (TKT-19).\n\nInterface (the tests and the code meet on it): `packaging/homebrew/formula.py` is a script, run as a file (`uv run --no-project python packaging/homebrew/formula.py`). Tests load it by path with `importlib.util.spec_from_file_location`, and the folder `packaging` is never imported as a package. It imports the standard library only (`hashlib` is not needed; `string.Template`, `re`, `os`, `sys`, `logging`, `pathlib`, `typing`).\n\n```python\nclass HomebrewFormula:\n    PROGRAM: ClassVar[str] = \"hscaffold\"\n    TEMPLATE_NAME: ClassVar[str] = \"hscaffold.rb.template\"\n    FORMULA_NAME: ClassVar[str] = \"hscaffold.rb\"\n    FORMULA_FOLDER: ClassVar[str] = \"build/homebrew\"\n    RELEASE_URL: ClassVar[str] = \"https://github.com/gpbcom/harness-scaffold/releases/download/v{version}\"\n    PLATFORMS: ClassVar[Dict[str, Tuple[str, str]]] = {\n        \"macos-arm64\": (\"on_macos\", \"on_arm\"),\n        \"macos-x86_64\": (\"on_macos\", \"on_intel\"),\n        \"linux-arm64\": (\"on_linux\", \"on_arm\"),\n        \"linux-x86_64\": (\"on_linux\", \"on_intel\"),\n    }\n\n    def __init__(self, version: str, sums: Path, base_url: Optional[str] = None, template: Optional[Path] = None, logger: Optional[Logger] = None) -> None: ...\n    def archives(self) -> Dict[str, Tuple[str, str]]: ...\n    def text(self) -> str: ...\n    def write(self, folder: Path) -> Path: ...\n    @staticmethod\n    def main() -> int: ...\n```\n\nThe file ends with `if __name__ == \"__main__\": sys.exit(HomebrewFormula.main())`.\n\n**`__init__`:**\n\n- `version` is the release version, stored stripped.\n- `sums` is the path of `SHA256SUMS`.\n- `base_url` is `RELEASE_URL.format(version=version)` when `None`, and has its trailing `/` stripped.\n- `template` is `Path(__file__).resolve().parent / TEMPLATE_NAME` when `None`.\n- The logger is stored as `self.logger = logger if logger else getLogger(__name__)`.\n\n**`archives()`** maps each platform key of `PLATFORMS` that `SHA256SUMS` lists to `(archive file name, sha256)`, in `PLATFORMS` order.\n\n- A line is `<64 hex digits> <space or *><file name>`, that is the regular expression `^([0-9a-fA-F]{64}) [ *](\\S.*)$`, and the sum is lower-cased.\n- An archive is the line whose name is exactly `hscaffold-<version>-<platform>.tar.gz`. Every other name (the Windows `.zip`, the wheel, the sdist, another version) is ignored and logged at `DEBUG`. Blank lines are ignored.\n- It raises `FileNotFoundError` when `sums` does not exist.\n- It raises `ValueError` when the version is blank, when a non-blank line does not match the expression, or when no archive of the version is listed.\n- Each raise is logged at `ERROR` just before.\n\n**`text()`** reads the template (`FileNotFoundError` when it is missing, logged at `ERROR`) and returns `string.Template(...).substitute(version=<version>, archives=<block>)`, where `<block>` is:\n\n- For each OS present, macOS before Linux, a line `  on_macos do` or `  on_linux do`.\n- Then, for each of its platforms present, arm before intel:\n  - `    on_arm do` or `    on_intel do`;\n  - `      url \"<base_url>/<archive>\"`;\n  - `      sha256 \"<sum>\"`;\n  - `    end`.\n- Then `  end`.\n- The lines are joined with `\\n`, with no trailing newline.\n\nExample with only `linux-x86_64`:\n\n```\n  on_linux do\n    on_intel do\n      url \"<base_url>/hscaffold-<version>-linux-x86_64.tar.gz\"\n      sha256 \"<sum>\"\n    end\n  end\n```\n\n`packaging/homebrew/hscaffold.rb.template` is exactly this text, with the placeholders `$version` and `$archives` and no other `$`:\n\n```ruby\nclass Hscaffold < Formula\n  desc \"Generic engine of the source project's ticket harness\"\n  homepage \"https://github.com/gpbcom/harness-scaffold\"\n  version \"$version\"\n  license \"Apache-2.0\"\n\n$archives\n\n  def install\n    libexec.install Dir[\"*\"]\n    bin.write_exec_script libexec/\"hscaffold\"\n  end\n\n  test do\n    assert_match version.to_s, shell_output(\"#{bin}/hscaffold --version\")\n  end\nend\n```\n\n**`write(folder)`** creates `folder` with its parents and writes `folder / FORMULA_NAME`, holding `text()` ending with exactly one `\\n`, in UTF-8 with `\\n` line endings. It logs the path at `INFO` and returns it. Running it twice gives the same bytes. It raises what `text()` raises.\n\n**`main()`** first calls `logging.basicConfig(stream=sys.stderr, level=logging.WARNING)`. It reads these environment variables:\n\n- `HSCAFFOLD_RELEASE_VERSION` (required);\n- `HSCAFFOLD_RELEASE_SUMS`, the path of `SHA256SUMS` (required);\n- `HSCAFFOLD_RELEASE_URL`, the base URL (optional, `RELEASE_URL` when unset or empty);\n- `HSCAFFOLD_FORMULA_FOLDER` (optional, `FORMULA_FOLDER` relative to the working folder when unset or empty).\n\nIt returns:\n\n- **2** when a required variable is missing or empty. It writes `<NAME> is not set.` on stdout and writes nothing else.\n- **1** when `write` raises `ValueError` or `FileNotFoundError`. It writes one sentence naming the problem's kind on stdout and writes no formula.\n- **0** when the formula is written. It writes the formula's path and a newline on stdout.\n\n**The local tap**, used by `tests/packaging/homebrew/brew/` in CI only, with no change to the module:\n\n- `HSCAFFOLD_FROZEN_ARCHIVE` is a folder relative to the repository root (`build/archive`) holding exactly one `hscaffold-<version>-<platform>.tar.gz`, where `<version>` is `importlib.metadata.version(\"harness-scaffold\")`.\n- `HSCAFFOLD_BREW_TAP` is the name of a throw-away tap (`hscaffold-test/local` in CI).\n- The brew tests skip when either variable is unset, when `brew` is not on `PATH`, or on Windows.\n- The formula written by `HomebrewFormula(version, <release>/SHA256SUMS, base_url=<release folder>.as_uri()).write(<tap repository>/Formula)` behaves as follows:\n  - `brew install <tap>/hscaffold` exits 0, and `<brew --prefix>/bin/hscaffold --version` prints `hscaffold <version>`;\n  - `brew test <tap>/hscaffold` exits 0;\n  - `brew audit --strict --formula <tap>/hscaffold` exits 0 and reports no problem;\n  - with an archive changed by one byte but its original sum, `brew install` exits non-zero with `SHA256 mismatch` in its output, and installs nothing.",
    "done_when": "`uv run pytest tests/packaging/homebrew/brew` collects every test and skips them all when `HSCAFFOLD_BREW_TAP` is unset; `uv run ruff check tests/packaging/homebrew/brew` and `uv run ruff format --check tests/packaging/homebrew/brew` print no error; `uv run pytest tests/convention -n 2` passes.",
    "interface": "`packaging/homebrew/formula.py` is a script, run as a file (`uv run --no-project python packaging/homebrew/formula.py`). Tests load it by path with `importlib.util.spec_from_file_location`, and the folder `packaging` is never imported as a package. It imports the standard library only (`hashlib` is not needed; `string.Template`, `re`, `os`, `sys`, `logging`, `pathlib`, `typing`).\n\n```python\nclass HomebrewFormula:\n    PROGRAM: ClassVar[str] = \"hscaffold\"\n    TEMPLATE_NAME: ClassVar[str] = \"hscaffold.rb.template\"\n    FORMULA_NAME: ClassVar[str] = \"hscaffold.rb\"\n    FORMULA_FOLDER: ClassVar[str] = \"build/homebrew\"\n    RELEASE_URL: ClassVar[str] = \"https://github.com/gpbcom/harness-scaffold/releases/download/v{version}\"\n    PLATFORMS: ClassVar[Dict[str, Tuple[str, str]]] = {\n        \"macos-arm64\": (\"on_macos\", \"on_arm\"),\n        \"macos-x86_64\": (\"on_macos\", \"on_intel\"),\n        \"linux-arm64\": (\"on_linux\", \"on_arm\"),\n        \"linux-x86_64\": (\"on_linux\", \"on_intel\"),\n    }\n\n    def __init__(self, version: str, sums: Path, base_url: Optional[str] = None, template: Optional[Path] = None, logger: Optional[Logger] = None) -> None: ...\n    def archives(self) -> Dict[str, Tuple[str, str]]: ...\n    def text(self) -> str: ...\n    def write(self, folder: Path) -> Path: ...\n    @staticmethod\n    def main() -> int: ...\n```\n\nThe file ends with `if __name__ == \"__main__\": sys.exit(HomebrewFormula.main())`.\n\n**`__init__`:**\n\n- `version` is the release version, stored stripped.\n- `sums` is the path of `SHA256SUMS`.\n- `base_url` is `RELEASE_URL.format(version=version)` when `None`, and has its trailing `/` stripped.\n- `template` is `Path(__file__).resolve().parent / TEMPLATE_NAME` when `None`.\n- The logger is stored as `self.logger = logger if logger else getLogger(__name__)`.\n\n**`archives()`** maps each platform key of `PLATFORMS` that `SHA256SUMS` lists to `(archive file name, sha256)`, in `PLATFORMS` order.\n\n- A line is `<64 hex digits> <space or *><file name>`, that is the regular expression `^([0-9a-fA-F]{64}) [ *](\\S.*)$`, and the sum is lower-cased.\n- An archive is the line whose name is exactly `hscaffold-<version>-<platform>.tar.gz`. Every other name (the Windows `.zip`, the wheel, the sdist, another version) is ignored and logged at `DEBUG`. Blank lines are ignored.\n- It raises `FileNotFoundError` when `sums` does not exist.\n- It raises `ValueError` when the version is blank, when a non-blank line does not match the expression, or when no archive of the version is listed.\n- Each raise is logged at `ERROR` just before.\n\n**`text()`** reads the template (`FileNotFoundError` when it is missing, logged at `ERROR`) and returns `string.Template(...).substitute(version=<version>, archives=<block>)`, where `<block>` is:\n\n- For each OS present, macOS before Linux, a line `  on_macos do` or `  on_linux do`.\n- Then, for each of its platforms present, arm before intel:\n  - `    on_arm do` or `    on_intel do`;\n  - `      url \"<base_url>/<archive>\"`;\n  - `      sha256 \"<sum>\"`;\n  - `    end`.\n- Then `  end`.\n- The lines are joined with `\\n`, with no trailing newline.\n\nExample with only `linux-x86_64`:\n\n```\n  on_linux do\n    on_intel do\n      url \"<base_url>/hscaffold-<version>-linux-x86_64.tar.gz\"\n      sha256 \"<sum>\"\n    end\n  end\n```\n\n`packaging/homebrew/hscaffold.rb.template` is exactly this text, with the placeholders `$version` and `$archives` and no other `$`:\n\n```ruby\nclass Hscaffold < Formula\n  desc \"Generic engine of the source project's ticket harness\"\n  homepage \"https://github.com/gpbcom/harness-scaffold\"\n  version \"$version\"\n  license \"Apache-2.0\"\n\n$archives\n\n  def install\n    libexec.install Dir[\"*\"]\n    bin.write_exec_script libexec/\"hscaffold\"\n  end\n\n  test do\n    assert_match version.to_s, shell_output(\"#{bin}/hscaffold --version\")\n  end\nend\n```\n\n**`write(folder)`** creates `folder` with its parents and writes `folder / FORMULA_NAME`, holding `text()` ending with exactly one `\\n`, in UTF-8 with `\\n` line endings. It logs the path at `INFO` and returns it. Running it twice gives the same bytes. It raises what `text()` raises.\n\n**`main()`** first calls `logging.basicConfig(stream=sys.stderr, level=logging.WARNING)`. It reads these environment variables:\n\n- `HSCAFFOLD_RELEASE_VERSION` (required);\n- `HSCAFFOLD_RELEASE_SUMS`, the path of `SHA256SUMS` (required);\n- `HSCAFFOLD_RELEASE_URL`, the base URL (optional, `RELEASE_URL` when unset or empty);\n- `HSCAFFOLD_FORMULA_FOLDER` (optional, `FORMULA_FOLDER` relative to the working folder when unset or empty).\n\nIt returns:\n\n- **2** when a required variable is missing or empty. It writes `<NAME> is not set.` on stdout and writes nothing else.\n- **1** when `write` raises `ValueError` or `FileNotFoundError`. It writes one sentence naming the problem's kind on stdout and writes no formula.\n- **0** when the formula is written. It writes the formula's path and a newline on stdout.\n\n**The local tap**, used by `tests/packaging/homebrew/brew/` in CI only, with no change to the module:\n\n- `HSCAFFOLD_FROZEN_ARCHIVE` is a folder relative to the repository root (`build/archive`) holding exactly one `hscaffold-<version>-<platform>.tar.gz`, where `<version>` is `importlib.metadata.version(\"harness-scaffold\")`.\n- `HSCAFFOLD_BREW_TAP` is the name of a throw-away tap (`hscaffold-test/local` in CI).\n- The brew tests skip when either variable is unset, when `brew` is not on `PATH`, or on Windows.\n- The formula written by `HomebrewFormula(version, <release>/SHA256SUMS, base_url=<release folder>.as_uri()).write(<tap repository>/Formula)` behaves as follows:\n  - `brew install <tap>/hscaffold` exits 0, and `<brew --prefix>/bin/hscaffold --version` prints `hscaffold <version>`;\n  - `brew test <tap>/hscaffold` exits 0;\n  - `brew audit --strict --formula <tap>/hscaffold` exits 0 and reports no problem;\n  - with an archive changed by one byte but its original sum, `brew install` exits non-zero with `SHA256 mismatch` in its output, and installs nothing.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: the package-homebrew workflow",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/homebrew/workflow/test_package_homebrew.py"
    ],
    "brief": "Write `tests/packaging/homebrew/workflow/test_package_homebrew.py`, one class `TestPackageHomebrewWorkflow`. It reads `.github/workflows/package-homebrew.yml` with `yaml.safe_load` and checks the shape pinned in `interface`. That workflow is the job the Tests section of [REQ-T10-03](docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md) asks for: on a macOS and a Linux runner ([Platforms](docs/specs/05-non-functional/platforms.md#measure)), it taps the formula from a local path, installs it, runs `brew test` and `brew audit`, and checks that a changed archive is refused ([REQ-T10-06](docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)). It builds the frozen archive of [REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md) first, the same way `.github/workflows/package-binaries.yml` does.\n\nModel the test on `tests/packaging/freeze/workflow/test_package_binaries.py`:\n\n- fixtures `workflow`, `job` and `steps`;\n- a helper that finds one named step;\n- the triggers read with `workflow.get(\"on\", workflow.get(True))`, because PyYAML reads the key `on` as `True`.\n\nOne test per pinned fact:\n\n- the name;\n- the triggers and their paths;\n- the permissions;\n- the one job and its keys;\n- `fail-fast` false;\n- the two runners, and no Windows runner;\n- the checkout and setup-uv steps;\n- each named step's `run`, `id`, `if` and `env`;\n- the order of the named steps.\n\nDo not test or change `.github/workflows/package-binaries.yml` or `ci.yml`. Test rules (AGENT.md, Tests):\n\n- one class, no `__init__.py`;\n- tests named as sentences;\n- `pytest.mark.parametrize` for the cases of one behaviour;\n- files opened with `encoding=\"utf-8\"`;\n- `typing` generics, never a `|` union, `Any` or `object`;\n- British English.\n\nInterface (the tests and the code meet on it): `.github/workflows/package-homebrew.yml`, read with `yaml.safe_load`, where the key `on` loads as `True`:\n\n- **`name`:** `\"Package Homebrew\"`.\n- **`on`:**\n  - `pull_request` with `paths` equal to `[\"packaging/**\", \"src/**\", \"tests/packaging/**\", \"pyproject.toml\", \"uv.lock\", \".github/workflows/package-homebrew.yml\"]`;\n  - `push` with `branches: [\"develop\", \"master\"]` and the same `paths`;\n  - `workflow_dispatch` (empty, `null` or `{}`).\n- **`permissions`:** `{\"contents\": \"read\"}`.\n- **`jobs`:** one job, `formula`:\n  - `name: \"Homebrew · ${{ matrix.os }}\"`;\n  - `runs-on: \"${{ matrix.os }}\"`;\n  - `timeout-minutes: 45`;\n  - `strategy: {\"fail-fast\": False, \"matrix\": {\"os\": [\"ubuntu-latest\", \"macos-latest\"]}}`.\n- **`steps`**, in this order (eight steps):\n  1. `{\"uses\": \"actions/checkout@v5\"}`\n  2. `{\"uses\": \"astral-sh/setup-uv@v6\", \"with\": {\"python-version\": \"3.11\", \"enable-cache\": True}}`\n  3. `name: \"Homebrew path\"`, `if: \"runner.os == 'Linux'\"`, `run: 'echo \"/home/linuxbrew/.linuxbrew/bin\" >> \"$GITHUB_PATH\"'`\n  4. `name: \"Install\"`, `run: \"uv sync --locked --group freeze --no-editable\"`\n  5. `name: \"Freeze\"`, `id: \"freeze\"`, `run: \"uv run --no-sync python packaging/freeze/freeze_setup.py\"`\n  6. `name: \"Licences\"`, `run: \"uv run --no-sync python packaging/freeze/bundled_licences.py\"`\n  7. `name: \"Archive\"`, `id: \"archive\"`, `run: \"uv run --no-sync python packaging/freeze/build_archive.py\"`\n  8. `name: \"Formula\"`, `run: \"uv run --no-sync pytest tests/packaging/homebrew\"`, and `env`:\n     ```\n     {\"HSCAFFOLD_FROZEN_ARCHIVE\": \"build/archive\", \"HSCAFFOLD_BREW_TAP\": \"hscaffold-test/local\", \"HOMEBREW_NO_AUTO_UPDATE\": \"1\", \"HOMEBREW_NO_ANALYTICS\": \"1\", \"HOMEBREW_NO_ENV_HINTS\": \"1\", \"HOMEBREW_NO_INSTALL_CLEANUP\": \"1\"}\n     ```\n- **Named steps in order:** `[\"Homebrew path\", \"Install\", \"Freeze\", \"Licences\", \"Archive\", \"Formula\"]`.\n- No step uploads, publishes, commits or opens a pull request: T9.07 does that.",
    "done_when": "`uv run pytest tests/packaging/homebrew/workflow` collects the tests and fails only because `.github/workflows/package-homebrew.yml` does not exist yet; `uv run ruff check tests/packaging/homebrew/workflow` and `uv run ruff format --check tests/packaging/homebrew/workflow` print no error; `uv run pytest tests/convention -n 2` passes.",
    "interface": "`.github/workflows/package-homebrew.yml`, read with `yaml.safe_load`, where the key `on` loads as `True`:\n\n- **`name`:** `\"Package Homebrew\"`.\n- **`on`:**\n  - `pull_request` with `paths` equal to `[\"packaging/**\", \"src/**\", \"tests/packaging/**\", \"pyproject.toml\", \"uv.lock\", \".github/workflows/package-homebrew.yml\"]`;\n  - `push` with `branches: [\"develop\", \"master\"]` and the same `paths`;\n  - `workflow_dispatch` (empty, `null` or `{}`).\n- **`permissions`:** `{\"contents\": \"read\"}`.\n- **`jobs`:** one job, `formula`:\n  - `name: \"Homebrew · ${{ matrix.os }}\"`;\n  - `runs-on: \"${{ matrix.os }}\"`;\n  - `timeout-minutes: 45`;\n  - `strategy: {\"fail-fast\": False, \"matrix\": {\"os\": [\"ubuntu-latest\", \"macos-latest\"]}}`.\n- **`steps`**, in this order (eight steps):\n  1. `{\"uses\": \"actions/checkout@v5\"}`\n  2. `{\"uses\": \"astral-sh/setup-uv@v6\", \"with\": {\"python-version\": \"3.11\", \"enable-cache\": True}}`\n  3. `name: \"Homebrew path\"`, `if: \"runner.os == 'Linux'\"`, `run: 'echo \"/home/linuxbrew/.linuxbrew/bin\" >> \"$GITHUB_PATH\"'`\n  4. `name: \"Install\"`, `run: \"uv sync --locked --group freeze --no-editable\"`\n  5. `name: \"Freeze\"`, `id: \"freeze\"`, `run: \"uv run --no-sync python packaging/freeze/freeze_setup.py\"`\n  6. `name: \"Licences\"`, `run: \"uv run --no-sync python packaging/freeze/bundled_licences.py\"`\n  7. `name: \"Archive\"`, `id: \"archive\"`, `run: \"uv run --no-sync python packaging/freeze/build_archive.py\"`\n  8. `name: \"Formula\"`, `run: \"uv run --no-sync pytest tests/packaging/homebrew\"`, and `env`:\n     ```\n     {\"HSCAFFOLD_FROZEN_ARCHIVE\": \"build/archive\", \"HSCAFFOLD_BREW_TAP\": \"hscaffold-test/local\", \"HOMEBREW_NO_AUTO_UPDATE\": \"1\", \"HOMEBREW_NO_ANALYTICS\": \"1\", \"HOMEBREW_NO_ENV_HINTS\": \"1\", \"HOMEBREW_NO_INSTALL_CLEANUP\": \"1\"}\n     ```\n- **Named steps in order:** `[\"Homebrew path\", \"Install\", \"Freeze\", \"Licences\", \"Archive\", \"Formula\"]`.\n- No step uploads, publishes, commits or opens a pull request: T9.07 does that.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "HomebrewFormula and its template: the formula of a release from SHA256SUMS",
    "agent": "implementer",
    "depends_on": [
      "K01",
      "K02"
    ],
    "files": [
      "packaging/homebrew/formula.py",
      "packaging/homebrew/hscaffold.rb.template"
    ],
    "brief": "Create `packaging/homebrew/formula.py` (class `HomebrewFormula`) and the Ruby template `packaging/homebrew/hscaffold.rb.template`, exactly as pinned in `interface`. Two test folders must pass:\n\n- `tests/packaging/homebrew/formula/` (written by K01);\n- `tests/packaging/homebrew/brew/` (written by K02), which runs in the `package-homebrew` workflow on macOS and Linux and skips elsewhere.\n\nThe formula is the Homebrew channel of [D17](docs/specs/06-decisions/distribution/d17-install-channels.md) and [REQ-T10-03](docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md):\n\n- It downloads the frozen release archive of each platform ([REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), named `hscaffold-<version>-<os>-<arch>.tar.gz` by `packaging/freeze/build_archive.py`).\n- It checks each archive against its SHA-256 from `SHA256SUMS` ([REQ-T10-06](docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)).\n- It installs the program with `bin.write_exec_script`, so that the frozen `hscaffold` runs from its own folder with its `lib/`.\n- `brew test` runs `hscaffold --version`.\n\nThe script is run by T9.07's pipeline later ([REQ-T10-07](docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)), so it reads its inputs from the environment variables of `main()`. Running it again gives the same file ([REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).\n\nWrite it like `packaging/pypi/index.py`:\n\n- `from __future__ import annotations`, then the commented import group (standard library only);\n- a Google docstring on the class and every method, with `Attributes:` (every constant included), `Args:`, `Returns:`, `Raises:` and `Notes:`;\n- the two banners of 28 `#`, sync methods before async ones;\n- `typing` generics, never a `|` union, `Any` or `object`;\n- files opened with `encoding=\"utf-8\"`;\n- lazy logging, with `ERROR` just before each `raise`;\n- one sentence per message line, the first ending with `# noqa: E501` when there are two;\n- British English, no em dash;\n- nothing at module level but the imports, the class and the `__main__` block.\n\nNever import the PyPI library `packaging`: the repository's `packaging/` folder would shadow it.\n\nThe template is Ruby data, not Python. Keep its text exactly as pinned, including the explicit `version` line, which acceptance criterion 1 asks for. If you can run `brew style` or `brew audit --strict` on the generated formula and it reports a problem, change neither the template nor the tests: report it in your hand-off with the exact message (TKT-8). Never touch `pyproject.toml`, `uv.lock` or the files of `packaging/freeze/`.\n\nInterface (the tests and the code meet on it): `packaging/homebrew/formula.py` is a script, run as a file (`uv run --no-project python packaging/homebrew/formula.py`). Tests load it by path with `importlib.util.spec_from_file_location`, and the folder `packaging` is never imported as a package. It imports the standard library only (`hashlib` is not needed; `string.Template`, `re`, `os`, `sys`, `logging`, `pathlib`, `typing`).\n\n```python\nclass HomebrewFormula:\n    PROGRAM: ClassVar[str] = \"hscaffold\"\n    TEMPLATE_NAME: ClassVar[str] = \"hscaffold.rb.template\"\n    FORMULA_NAME: ClassVar[str] = \"hscaffold.rb\"\n    FORMULA_FOLDER: ClassVar[str] = \"build/homebrew\"\n    RELEASE_URL: ClassVar[str] = \"https://github.com/gpbcom/harness-scaffold/releases/download/v{version}\"\n    PLATFORMS: ClassVar[Dict[str, Tuple[str, str]]] = {\n        \"macos-arm64\": (\"on_macos\", \"on_arm\"),\n        \"macos-x86_64\": (\"on_macos\", \"on_intel\"),\n        \"linux-arm64\": (\"on_linux\", \"on_arm\"),\n        \"linux-x86_64\": (\"on_linux\", \"on_intel\"),\n    }\n\n    def __init__(self, version: str, sums: Path, base_url: Optional[str] = None, template: Optional[Path] = None, logger: Optional[Logger] = None) -> None: ...\n    def archives(self) -> Dict[str, Tuple[str, str]]: ...\n    def text(self) -> str: ...\n    def write(self, folder: Path) -> Path: ...\n    @staticmethod\n    def main() -> int: ...\n```\n\nThe file ends with `if __name__ == \"__main__\": sys.exit(HomebrewFormula.main())`.\n\n**`__init__`:**\n\n- `version` is the release version, stored stripped.\n- `sums` is the path of `SHA256SUMS`.\n- `base_url` is `RELEASE_URL.format(version=version)` when `None`, and has its trailing `/` stripped.\n- `template` is `Path(__file__).resolve().parent / TEMPLATE_NAME` when `None`.\n- The logger is stored as `self.logger = logger if logger else getLogger(__name__)`.\n\n**`archives()`** maps each platform key of `PLATFORMS` that `SHA256SUMS` lists to `(archive file name, sha256)`, in `PLATFORMS` order.\n\n- A line is `<64 hex digits> <space or *><file name>`, that is the regular expression `^([0-9a-fA-F]{64}) [ *](\\S.*)$`, and the sum is lower-cased.\n- An archive is the line whose name is exactly `hscaffold-<version>-<platform>.tar.gz`. Every other name (the Windows `.zip`, the wheel, the sdist, another version) is ignored and logged at `DEBUG`. Blank lines are ignored.\n- It raises `FileNotFoundError` when `sums` does not exist.\n- It raises `ValueError` when the version is blank, when a non-blank line does not match the expression, or when no archive of the version is listed.\n- Each raise is logged at `ERROR` just before.\n\n**`text()`** reads the template (`FileNotFoundError` when it is missing, logged at `ERROR`) and returns `string.Template(...).substitute(version=<version>, archives=<block>)`, where `<block>` is:\n\n- For each OS present, macOS before Linux, a line `  on_macos do` or `  on_linux do`.\n- Then, for each of its platforms present, arm before intel:\n  - `    on_arm do` or `    on_intel do`;\n  - `      url \"<base_url>/<archive>\"`;\n  - `      sha256 \"<sum>\"`;\n  - `    end`.\n- Then `  end`.\n- The lines are joined with `\\n`, with no trailing newline.\n\nExample with only `linux-x86_64`:\n\n```\n  on_linux do\n    on_intel do\n      url \"<base_url>/hscaffold-<version>-linux-x86_64.tar.gz\"\n      sha256 \"<sum>\"\n    end\n  end\n```\n\n`packaging/homebrew/hscaffold.rb.template` is exactly this text, with the placeholders `$version` and `$archives` and no other `$`:\n\n```ruby\nclass Hscaffold < Formula\n  desc \"Generic engine of the source project's ticket harness\"\n  homepage \"https://github.com/gpbcom/harness-scaffold\"\n  version \"$version\"\n  license \"Apache-2.0\"\n\n$archives\n\n  def install\n    libexec.install Dir[\"*\"]\n    bin.write_exec_script libexec/\"hscaffold\"\n  end\n\n  test do\n    assert_match version.to_s, shell_output(\"#{bin}/hscaffold --version\")\n  end\nend\n```\n\n**`write(folder)`** creates `folder` with its parents and writes `folder / FORMULA_NAME`, holding `text()` ending with exactly one `\\n`, in UTF-8 with `\\n` line endings. It logs the path at `INFO` and returns it. Running it twice gives the same bytes. It raises what `text()` raises.\n\n**`main()`** first calls `logging.basicConfig(stream=sys.stderr, level=logging.WARNING)`. It reads these environment variables:\n\n- `HSCAFFOLD_RELEASE_VERSION` (required);\n- `HSCAFFOLD_RELEASE_SUMS`, the path of `SHA256SUMS` (required);\n- `HSCAFFOLD_RELEASE_URL`, the base URL (optional, `RELEASE_URL` when unset or empty);\n- `HSCAFFOLD_FORMULA_FOLDER` (optional, `FORMULA_FOLDER` relative to the working folder when unset or empty).\n\nIt returns:\n\n- **2** when a required variable is missing or empty. It writes `<NAME> is not set.` on stdout and writes nothing else.\n- **1** when `write` raises `ValueError` or `FileNotFoundError`. It writes one sentence naming the problem's kind on stdout and writes no formula.\n- **0** when the formula is written. It writes the formula's path and a newline on stdout.\n\n**The local tap**, used by `tests/packaging/homebrew/brew/` in CI only, with no change to the module:\n\n- `HSCAFFOLD_FROZEN_ARCHIVE` is a folder relative to the repository root (`build/archive`) holding exactly one `hscaffold-<version>-<platform>.tar.gz`, where `<version>` is `importlib.metadata.version(\"harness-scaffold\")`.\n- `HSCAFFOLD_BREW_TAP` is the name of a throw-away tap (`hscaffold-test/local` in CI).\n- The brew tests skip when either variable is unset, when `brew` is not on `PATH`, or on Windows.\n- The formula written by `HomebrewFormula(version, <release>/SHA256SUMS, base_url=<release folder>.as_uri()).write(<tap repository>/Formula)` behaves as follows:\n  - `brew install <tap>/hscaffold` exits 0, and `<brew --prefix>/bin/hscaffold --version` prints `hscaffold <version>`;\n  - `brew test <tap>/hscaffold` exits 0;\n  - `brew audit --strict --formula <tap>/hscaffold` exits 0 and reports no problem;\n  - with an archive changed by one byte but its original sum, `brew install` exits non-zero with `SHA256 mismatch` in its output, and installs nothing.",
    "done_when": "`uv run pytest tests/packaging/homebrew/formula -n 2` passes and `uv run pytest tests/packaging/homebrew/brew` skips without `HSCAFFOLD_BREW_TAP`; `uv run ruff check packaging/homebrew/formula.py`, `uv run ruff format --check packaging/homebrew/formula.py` and `uv run mypy packaging/homebrew/formula.py` print no error; `HSCAFFOLD_RELEASE_VERSION=1.0.0 uv run --no-project python packaging/homebrew/formula.py` exits 2 and prints `HSCAFFOLD_RELEASE_SUMS is not set.`",
    "interface": "`packaging/homebrew/formula.py` is a script, run as a file (`uv run --no-project python packaging/homebrew/formula.py`). Tests load it by path with `importlib.util.spec_from_file_location`, and the folder `packaging` is never imported as a package. It imports the standard library only (`hashlib` is not needed; `string.Template`, `re`, `os`, `sys`, `logging`, `pathlib`, `typing`).\n\n```python\nclass HomebrewFormula:\n    PROGRAM: ClassVar[str] = \"hscaffold\"\n    TEMPLATE_NAME: ClassVar[str] = \"hscaffold.rb.template\"\n    FORMULA_NAME: ClassVar[str] = \"hscaffold.rb\"\n    FORMULA_FOLDER: ClassVar[str] = \"build/homebrew\"\n    RELEASE_URL: ClassVar[str] = \"https://github.com/gpbcom/harness-scaffold/releases/download/v{version}\"\n    PLATFORMS: ClassVar[Dict[str, Tuple[str, str]]] = {\n        \"macos-arm64\": (\"on_macos\", \"on_arm\"),\n        \"macos-x86_64\": (\"on_macos\", \"on_intel\"),\n        \"linux-arm64\": (\"on_linux\", \"on_arm\"),\n        \"linux-x86_64\": (\"on_linux\", \"on_intel\"),\n    }\n\n    def __init__(self, version: str, sums: Path, base_url: Optional[str] = None, template: Optional[Path] = None, logger: Optional[Logger] = None) -> None: ...\n    def archives(self) -> Dict[str, Tuple[str, str]]: ...\n    def text(self) -> str: ...\n    def write(self, folder: Path) -> Path: ...\n    @staticmethod\n    def main() -> int: ...\n```\n\nThe file ends with `if __name__ == \"__main__\": sys.exit(HomebrewFormula.main())`.\n\n**`__init__`:**\n\n- `version` is the release version, stored stripped.\n- `sums` is the path of `SHA256SUMS`.\n- `base_url` is `RELEASE_URL.format(version=version)` when `None`, and has its trailing `/` stripped.\n- `template` is `Path(__file__).resolve().parent / TEMPLATE_NAME` when `None`.\n- The logger is stored as `self.logger = logger if logger else getLogger(__name__)`.\n\n**`archives()`** maps each platform key of `PLATFORMS` that `SHA256SUMS` lists to `(archive file name, sha256)`, in `PLATFORMS` order.\n\n- A line is `<64 hex digits> <space or *><file name>`, that is the regular expression `^([0-9a-fA-F]{64}) [ *](\\S.*)$`, and the sum is lower-cased.\n- An archive is the line whose name is exactly `hscaffold-<version>-<platform>.tar.gz`. Every other name (the Windows `.zip`, the wheel, the sdist, another version) is ignored and logged at `DEBUG`. Blank lines are ignored.\n- It raises `FileNotFoundError` when `sums` does not exist.\n- It raises `ValueError` when the version is blank, when a non-blank line does not match the expression, or when no archive of the version is listed.\n- Each raise is logged at `ERROR` just before.\n\n**`text()`** reads the template (`FileNotFoundError` when it is missing, logged at `ERROR`) and returns `string.Template(...).substitute(version=<version>, archives=<block>)`, where `<block>` is:\n\n- For each OS present, macOS before Linux, a line `  on_macos do` or `  on_linux do`.\n- Then, for each of its platforms present, arm before intel:\n  - `    on_arm do` or `    on_intel do`;\n  - `      url \"<base_url>/<archive>\"`;\n  - `      sha256 \"<sum>\"`;\n  - `    end`.\n- Then `  end`.\n- The lines are joined with `\\n`, with no trailing newline.\n\nExample with only `linux-x86_64`:\n\n```\n  on_linux do\n    on_intel do\n      url \"<base_url>/hscaffold-<version>-linux-x86_64.tar.gz\"\n      sha256 \"<sum>\"\n    end\n  end\n```\n\n`packaging/homebrew/hscaffold.rb.template` is exactly this text, with the placeholders `$version` and `$archives` and no other `$`:\n\n```ruby\nclass Hscaffold < Formula\n  desc \"Generic engine of the source project's ticket harness\"\n  homepage \"https://github.com/gpbcom/harness-scaffold\"\n  version \"$version\"\n  license \"Apache-2.0\"\n\n$archives\n\n  def install\n    libexec.install Dir[\"*\"]\n    bin.write_exec_script libexec/\"hscaffold\"\n  end\n\n  test do\n    assert_match version.to_s, shell_output(\"#{bin}/hscaffold --version\")\n  end\nend\n```\n\n**`write(folder)`** creates `folder` with its parents and writes `folder / FORMULA_NAME`, holding `text()` ending with exactly one `\\n`, in UTF-8 with `\\n` line endings. It logs the path at `INFO` and returns it. Running it twice gives the same bytes. It raises what `text()` raises.\n\n**`main()`** first calls `logging.basicConfig(stream=sys.stderr, level=logging.WARNING)`. It reads these environment variables:\n\n- `HSCAFFOLD_RELEASE_VERSION` (required);\n- `HSCAFFOLD_RELEASE_SUMS`, the path of `SHA256SUMS` (required);\n- `HSCAFFOLD_RELEASE_URL`, the base URL (optional, `RELEASE_URL` when unset or empty);\n- `HSCAFFOLD_FORMULA_FOLDER` (optional, `FORMULA_FOLDER` relative to the working folder when unset or empty).\n\nIt returns:\n\n- **2** when a required variable is missing or empty. It writes `<NAME> is not set.` on stdout and writes nothing else.\n- **1** when `write` raises `ValueError` or `FileNotFoundError`. It writes one sentence naming the problem's kind on stdout and writes no formula.\n- **0** when the formula is written. It writes the formula's path and a newline on stdout.\n\n**The local tap**, used by `tests/packaging/homebrew/brew/` in CI only, with no change to the module:\n\n- `HSCAFFOLD_FROZEN_ARCHIVE` is a folder relative to the repository root (`build/archive`) holding exactly one `hscaffold-<version>-<platform>.tar.gz`, where `<version>` is `importlib.metadata.version(\"harness-scaffold\")`.\n- `HSCAFFOLD_BREW_TAP` is the name of a throw-away tap (`hscaffold-test/local` in CI).\n- The brew tests skip when either variable is unset, when `brew` is not on `PATH`, or on Windows.\n- The formula written by `HomebrewFormula(version, <release>/SHA256SUMS, base_url=<release folder>.as_uri()).write(<tap repository>/Formula)` behaves as follows:\n  - `brew install <tap>/hscaffold` exits 0, and `<brew --prefix>/bin/hscaffold --version` prints `hscaffold <version>`;\n  - `brew test <tap>/hscaffold` exits 0;\n  - `brew audit --strict --formula <tap>/hscaffold` exits 0 and reports no problem;\n  - with an archive changed by one byte but its original sum, `brew install` exits non-zero with `SHA256 mismatch` in its output, and installs nothing.",
    "wave": 2
  },
  {
    "id": "K05",
    "title": "The package-homebrew workflow on macOS and Linux",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      ".github/workflows/package-homebrew.yml"
    ],
    "brief": "Create `.github/workflows/package-homebrew.yml` exactly as pinned in `interface`, so that `tests/packaging/homebrew/workflow/test_package_homebrew.py` (written by K03) passes. It is the job of the Tests section of [REQ-T10-03](docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md), on a macOS and a Linux runner ([Platforms](docs/specs/05-non-functional/platforms.md#measure)):\n\n- It builds the frozen archive of [REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), with the same steps as `.github/workflows/package-binaries.yml`.\n- It runs `tests/packaging/homebrew`. Those tests make a test release with its `SHA256SUMS` ([REQ-T10-06](docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)) and write the formula into a throw-away local tap. They install it, run `brew test` and `brew audit --strict`, and check that a changed archive is refused.\n\nThe workflow follows the conventions of `package-binaries.yml`: the action versions, a YAML anchor for the shared `paths`, `uv sync --locked --group freeze --no-editable` and `uv run --no-sync`. Change neither `package-binaries.yml` nor `ci.yml`.\n\nOn Linux, the runner's Homebrew is not on `PATH`, so the `Homebrew path` step adds `/home/linuxbrew/.linuxbrew/bin` to `$GITHUB_PATH`.\n\nThe workflow publishes nothing, opens no pull request to a tap and signs nothing. The publishing step and the dry run belong to T9.07 ([REQ-T10-07](docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)), and signing waits for [Q4](docs/specs/07-questions/q4-code-signing-of-the-binaries.md).\n\nAdd a short comment above the job saying what it does, in British English, with no em dash.\n\nInterface (the tests and the code meet on it): `.github/workflows/package-homebrew.yml`, read with `yaml.safe_load`, where the key `on` loads as `True`:\n\n- **`name`:** `\"Package Homebrew\"`.\n- **`on`:**\n  - `pull_request` with `paths` equal to `[\"packaging/**\", \"src/**\", \"tests/packaging/**\", \"pyproject.toml\", \"uv.lock\", \".github/workflows/package-homebrew.yml\"]`;\n  - `push` with `branches: [\"develop\", \"master\"]` and the same `paths`;\n  - `workflow_dispatch` (empty, `null` or `{}`).\n- **`permissions`:** `{\"contents\": \"read\"}`.\n- **`jobs`:** one job, `formula`:\n  - `name: \"Homebrew · ${{ matrix.os }}\"`;\n  - `runs-on: \"${{ matrix.os }}\"`;\n  - `timeout-minutes: 45`;\n  - `strategy: {\"fail-fast\": False, \"matrix\": {\"os\": [\"ubuntu-latest\", \"macos-latest\"]}}`.\n- **`steps`**, in this order (eight steps):\n  1. `{\"uses\": \"actions/checkout@v5\"}`\n  2. `{\"uses\": \"astral-sh/setup-uv@v6\", \"with\": {\"python-version\": \"3.11\", \"enable-cache\": True}}`\n  3. `name: \"Homebrew path\"`, `if: \"runner.os == 'Linux'\"`, `run: 'echo \"/home/linuxbrew/.linuxbrew/bin\" >> \"$GITHUB_PATH\"'`\n  4. `name: \"Install\"`, `run: \"uv sync --locked --group freeze --no-editable\"`\n  5. `name: \"Freeze\"`, `id: \"freeze\"`, `run: \"uv run --no-sync python packaging/freeze/freeze_setup.py\"`\n  6. `name: \"Licences\"`, `run: \"uv run --no-sync python packaging/freeze/bundled_licences.py\"`\n  7. `name: \"Archive\"`, `id: \"archive\"`, `run: \"uv run --no-sync python packaging/freeze/build_archive.py\"`\n  8. `name: \"Formula\"`, `run: \"uv run --no-sync pytest tests/packaging/homebrew\"`, and `env`:\n     ```\n     {\"HSCAFFOLD_FROZEN_ARCHIVE\": \"build/archive\", \"HSCAFFOLD_BREW_TAP\": \"hscaffold-test/local\", \"HOMEBREW_NO_AUTO_UPDATE\": \"1\", \"HOMEBREW_NO_ANALYTICS\": \"1\", \"HOMEBREW_NO_ENV_HINTS\": \"1\", \"HOMEBREW_NO_INSTALL_CLEANUP\": \"1\"}\n     ```\n- **Named steps in order:** `[\"Homebrew path\", \"Install\", \"Freeze\", \"Licences\", \"Archive\", \"Formula\"]`.\n- No step uploads, publishes, commits or opens a pull request: T9.07 does that.",
    "done_when": "`uv run pytest tests/packaging/homebrew/workflow -n 2` passes, and `python3 -c \"import yaml; yaml.safe_load(open('.github/workflows/package-homebrew.yml', encoding='utf-8'))\"` exits 0.",
    "interface": "`.github/workflows/package-homebrew.yml`, read with `yaml.safe_load`, where the key `on` loads as `True`:\n\n- **`name`:** `\"Package Homebrew\"`.\n- **`on`:**\n  - `pull_request` with `paths` equal to `[\"packaging/**\", \"src/**\", \"tests/packaging/**\", \"pyproject.toml\", \"uv.lock\", \".github/workflows/package-homebrew.yml\"]`;\n  - `push` with `branches: [\"develop\", \"master\"]` and the same `paths`;\n  - `workflow_dispatch` (empty, `null` or `{}`).\n- **`permissions`:** `{\"contents\": \"read\"}`.\n- **`jobs`:** one job, `formula`:\n  - `name: \"Homebrew · ${{ matrix.os }}\"`;\n  - `runs-on: \"${{ matrix.os }}\"`;\n  - `timeout-minutes: 45`;\n  - `strategy: {\"fail-fast\": False, \"matrix\": {\"os\": [\"ubuntu-latest\", \"macos-latest\"]}}`.\n- **`steps`**, in this order (eight steps):\n  1. `{\"uses\": \"actions/checkout@v5\"}`\n  2. `{\"uses\": \"astral-sh/setup-uv@v6\", \"with\": {\"python-version\": \"3.11\", \"enable-cache\": True}}`\n  3. `name: \"Homebrew path\"`, `if: \"runner.os == 'Linux'\"`, `run: 'echo \"/home/linuxbrew/.linuxbrew/bin\" >> \"$GITHUB_PATH\"'`\n  4. `name: \"Install\"`, `run: \"uv sync --locked --group freeze --no-editable\"`\n  5. `name: \"Freeze\"`, `id: \"freeze\"`, `run: \"uv run --no-sync python packaging/freeze/freeze_setup.py\"`\n  6. `name: \"Licences\"`, `run: \"uv run --no-sync python packaging/freeze/bundled_licences.py\"`\n  7. `name: \"Archive\"`, `id: \"archive\"`, `run: \"uv run --no-sync python packaging/freeze/build_archive.py\"`\n  8. `name: \"Formula\"`, `run: \"uv run --no-sync pytest tests/packaging/homebrew\"`, and `env`:\n     ```\n     {\"HSCAFFOLD_FROZEN_ARCHIVE\": \"build/archive\", \"HSCAFFOLD_BREW_TAP\": \"hscaffold-test/local\", \"HOMEBREW_NO_AUTO_UPDATE\": \"1\", \"HOMEBREW_NO_ANALYTICS\": \"1\", \"HOMEBREW_NO_ENV_HINTS\": \"1\", \"HOMEBREW_NO_INSTALL_CLEANUP\": \"1\"}\n     ```\n- **Named steps in order:** `[\"Homebrew path\", \"Install\", \"Freeze\", \"Licences\", \"Archive\", \"Formula\"]`.\n- No step uploads, publishes, commits or opens a pull request: T9.07 does that.",
    "wave": 2
  },
  {
    "id": "K06",
    "title": "READMEs of the tap (packaging/homebrew/) and of packaging/",
    "agent": "doc-writer",
    "depends_on": [
      "K04",
      "K05"
    ],
    "files": [
      "packaging/homebrew/README.md",
      "packaging/README.md"
    ],
    "brief": "Write the tap README `packaging/homebrew/README.md` and update `packaging/README.md`, with the `readme` skill (`.claude/skills/readme/`): the root README's header, the sections in order, prose on how it works and a Mermaid diagram (TKT-29).\n\n**`packaging/homebrew/README.md`** is the README of the tap. It applies criterion 7 of [REQ-T10-03](docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md) and acceptance criterion 6 of [TICKET.md](docs/tickets/T9.03/TICKET.md), in the shape of [REQ-T11-01](docs/specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md). It says:\n\n- **How to add the tap and install:** `brew tap gpbcom/tap`, `brew install gpbcom/tap/hscaffold` (or the one-line form), `brew upgrade hscaffold`, `hscaffold --version`. The tap name `gpbcom/tap` (repository `gpbcom/homebrew-tap`) is Proposed: say so in the status note, as [REQ-T10-03](docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md) and the P9 phase page leave it open.\n- **Supported systems:** macOS and Linux, on the archives the release ships ([REQ-T10-01](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md)).\n- **What the formula checks:** each archive is checked against its SHA-256 from `SHA256SUMS`, and Homebrew refuses a changed archive ([REQ-T10-06](docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)). The binaries are unsigned, because [Q4](docs/specs/07-questions/q4-code-signing-of-the-binaries.md) is open.\n- **How it works**, with a Mermaid diagram, for maintainers:\n  - `formula.py` (`HomebrewFormula`) reads `SHA256SUMS` and fills `hscaffold.rb.template` with the version, the URL of each platform's archive and its sum.\n  - Its environment variables are `HSCAFFOLD_RELEASE_VERSION`, `HSCAFFOLD_RELEASE_SUMS`, `HSCAFFOLD_RELEASE_URL` and `HSCAFFOLD_FORMULA_FOLDER`, and it writes `build/homebrew/hscaffold.rb` by default.\n  - The formula installs the frozen program with `write_exec_script`, and `brew test` runs `hscaffold --version`.\n- **Testing:**\n  - `uv run pytest tests/packaging/homebrew/formula -n 2` tests the generator.\n  - The `package-homebrew` workflow (`.github/workflows/package-homebrew.yml`) runs the local-tap tests on `ubuntu-latest` and `macos-latest`, with `HSCAFFOLD_FROZEN_ARCHIVE` and `HSCAFFOLD_BREW_TAP`.\n- **Not built here:** publishing the formula to the tap on each release, by a commit or a pull request with a dry run that changes nothing, is T9.07's ([REQ-T10-07](docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)). So is `SHA256SUMS` on a real release (T9.06).\n- **Related documentation**, with links to [D17](docs/specs/06-decisions/distribution/d17-install-channels.md) and [T10](docs/specs/03-technical/t10-distribution/README.md).\n\n**`packaging/README.md`:**\n\n- Add the Homebrew formula to the table of what it delivers, to the business logic and to `## ⚙️ How it works` (a short sub-section linking `homebrew/README.md`), to the Structure tree and to Testing.\n- Update the status note.\n- Remove the Homebrew formula from the list of what is \"Proposed for P9 and later, not built here\".\n\nLink every page as a relative path. Write British English, with no em dash. Do not draw or change a `.graphify/` folder (TKT-29): the graphs are drawn when the phase ends. Change no other README.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder packaging/homebrew` and `python3 .claude/scripts/docs/readmes.py check --folder packaging` print nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K07",
    "title": "README of .github/workflows/: the package-homebrew workflow",
    "agent": "doc-writer",
    "depends_on": [
      "K05"
    ],
    "files": [
      ".github/workflows/README.md"
    ],
    "brief": "Update `.github/workflows/README.md` for the new workflow `package-homebrew.yml`, the way the `package-binaries` workflow is described there. Cover:\n\n- what it does: on `ubuntu-latest` and `macos-latest`, it freezes and archives the engine, then runs `tests/packaging/homebrew`, which writes the formula into a throw-away local tap, installs it, runs `brew test` and `brew audit --strict`, and checks that a changed archive is refused;\n- its triggers and paths;\n- its environment variables (`HSCAFFOLD_FROZEN_ARCHIVE`, `HSCAFFOLD_BREW_TAP` and the `HOMEBREW_NO_*` ones);\n- that it publishes nothing, since publishing to the tap is T9.07's.\n\nIt applies the Tests section of [REQ-T10-03](docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md) and [D17](docs/specs/06-decisions/distribution/d17-install-channels.md). Add the workflow to the README's lists, tables, diagram and structure where `package-binaries.yml` appears.\n\nFollow the `readme` skill (`.claude/skills/readme/`): British English, no em dash, relative links. Do not draw or change a `.graphify/` folder (TKT-29).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder .github/workflows` prints nothing.",
    "interface": "",
    "wave": 3
  }
]
```

</details>
