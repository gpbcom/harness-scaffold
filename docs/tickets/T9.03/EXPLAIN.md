# 🎫 T9.03: Homebrew tap

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Writes the Homebrew formula of a release from its `SHA256SUMS` file: version, the URL of each platform's archive and its checksum.
- A CI job freezes the engine, writes the formula into a throw-away local tap, installs it, tests it and audits it on Linux and macOS.
- Homebrew refuses an archive with one changed byte, because its checksum differs.
- A README says how to add the tap and install. Publishing to a real tap is left to T9.07.

## 🏗️ How it works

1. **The generator is read:** `HomebrewFormula` takes a version, the sums file, an optional base URL and template, in [`packaging/homebrew/formula.py:50`](../../../packaging/homebrew/formula.py#L50). The default URL is the GitHub release of the version ([`packaging/homebrew/formula.py:41`](../../../packaging/homebrew/formula.py#L41)).
2. **The sums are read:** `archives()` refuses a blank version, a missing file and a malformed line, keeps the four known archive names and ignores the others, in [`packaging/homebrew/formula.py:79-114`](../../../packaging/homebrew/formula.py#L79-L114). The line pattern is [`packaging/homebrew/formula.py:48`](../../../packaging/homebrew/formula.py#L48) and the platform to Homebrew block map [`packaging/homebrew/formula.py:42-47`](../../../packaging/homebrew/formula.py#L42-L47).
3. **The archive blocks are built:** `text()` loops over `on_macos` then `on_linux`, and `on_arm` then `on_intel` inside each, giving a `url` line then a `sha256` line, in [`packaging/homebrew/formula.py:116-147`](../../../packaging/homebrew/formula.py#L116-L147).
4. **The template is filled:** the fixed lines (class, `desc`, `homepage`, `version`, `license`, `install`, `test do`) are in [`packaging/homebrew/hscaffold.rb.template:1-17`](../../../packaging/homebrew/hscaffold.rb.template#L1-L17); `$archives` at [`packaging/homebrew/hscaffold.rb.template:7`](../../../packaging/homebrew/hscaffold.rb.template#L7) takes the blocks. `brew test` runs `hscaffold --version` ([`packaging/homebrew/hscaffold.rb.template:14-16`](../../../packaging/homebrew/hscaffold.rb.template#L14-L16)).
5. **The formula is written:** `write()` creates the folder and writes one final newline, so a second run gives the same bytes, in [`packaging/homebrew/formula.py:149-168`](../../../packaging/homebrew/formula.py#L149-L168).
6. **The script runs by path:** `main()` reads `HSCAFFOLD_RELEASE_VERSION`, `HSCAFFOLD_RELEASE_SUMS`, and optionally `HSCAFFOLD_RELEASE_URL` and `HSCAFFOLD_FORMULA_FOLDER`. It exits 2 for a missing variable, 1 for an unusable file, 0 and prints the path otherwise, in [`packaging/homebrew/formula.py:170-200`](../../../packaging/homebrew/formula.py#L170-L200).
7. **CI checks it for real:** the job freezes, licenses and archives ([`.github/workflows/package-homebrew.yml:40-49`](../../../.github/workflows/package-homebrew.yml#L40-L49)), then runs `pytest tests/packaging/homebrew` with the archive and tap names in the environment ([`.github/workflows/package-homebrew.yml:50-58`](../../../.github/workflows/package-homebrew.yml#L50-L58)). It only reads the repository ([`.github/workflows/package-homebrew.yml:17-18`](../../../.github/workflows/package-homebrew.yml#L17-L18)).
8. **The brew tests build a local tap:** `release` makes a release folder and its `SHA256SUMS` from the frozen archive ([`tests/packaging/homebrew/brew/conftest.py:45-58`](../../../tests/packaging/homebrew/brew/conftest.py#L45-L58)), `tap` runs `brew tap-new` ([`tests/packaging/homebrew/brew/conftest.py:61-70`](../../../tests/packaging/homebrew/brew/conftest.py#L61-L70)) and `write_formula` writes the formula with a `file://` base URL ([`tests/packaging/homebrew/brew/conftest.py:74-90`](../../../tests/packaging/homebrew/brew/conftest.py#L74-L90)). Without `brew` or the variables, they skip ([`tests/packaging/homebrew/brew/conftest.py:30-42`](../../../tests/packaging/homebrew/brew/conftest.py#L30-L42)).
9. **The criteria are asserted:** install and version, `brew test`, `brew audit --strict` and the tamper refusal are in [`tests/packaging/homebrew/brew/test_tap.py:12-70`](../../../tests/packaging/homebrew/brew/test_tap.py#L12-L70). The tamper test flips one byte, then expects a non-zero exit, a checksum mismatch message ([`tests/packaging/homebrew/brew/test_tap.py:67`](../../../tests/packaging/homebrew/brew/test_tap.py#L67)) and nothing installed.

```mermaid
flowchart LR
    S[SHA256SUMS] --> F[formula.py]
    T[hscaffold.rb.template] --> F
    F --> R[hscaffold.rb]
    R --> L[local tap]
    L --> B[brew install, test, audit]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`.github/workflows/README.md`](../../../.github/workflows/README.md) | Modified | [29-31](../../../.github/workflows/README.md#L29), [45](../../../.github/workflows/README.md#L45), [58](../../../.github/workflows/README.md#L58), [63](../../../.github/workflows/README.md#L63), [98-101](../../../.github/workflows/README.md#L98), [139-140](../../../.github/workflows/README.md#L139), [245-262](../../../.github/workflows/README.md#L245), [361-363](../../../.github/workflows/README.md#L361), [374-375](../../../.github/workflows/README.md#L374), [396-398](../../../.github/workflows/README.md#L396), [404-405](../../../.github/workflows/README.md#L404) | +40 | −2 |
| [`.github/workflows/package-homebrew.yml`](../../../.github/workflows/package-homebrew.yml) | Added | [1-58](../../../.github/workflows/package-homebrew.yml#L1) | +58 | −0 |
| [`packaging/README.md`](../../../packaging/README.md) | Modified | [23-24](../../../packaging/README.md#L23), [51](../../../packaging/README.md#L51), [84-87](../../../packaging/README.md#L84), [193-199](../../../packaging/README.md#L193), [238-247](../../../packaging/README.md#L238), [275-277](../../../packaging/README.md#L275), [297-298](../../../packaging/README.md#L297) | +29 | −9 |
| [`packaging/homebrew/README.md`](../../../packaging/homebrew/README.md) | Added | [1-163](../../../packaging/homebrew/README.md#L1) | +163 | −0 |
| [`packaging/homebrew/formula.py`](../../../packaging/homebrew/formula.py) | Added | [1-204](../../../packaging/homebrew/formula.py#L1) | +204 | −0 |
| [`packaging/homebrew/hscaffold.rb.template`](../../../packaging/homebrew/hscaffold.rb.template) | Added | [1-17](../../../packaging/homebrew/hscaffold.rb.template#L1) | +17 | −0 |
| [`tests/packaging/homebrew/brew/conftest.py`](../../../tests/packaging/homebrew/brew/conftest.py) | Added | [1-90](../../../tests/packaging/homebrew/brew/conftest.py#L1) | +90 | −0 |
| [`tests/packaging/homebrew/brew/test_tap.py`](../../../tests/packaging/homebrew/brew/test_tap.py) | Added | [1-70](../../../tests/packaging/homebrew/brew/test_tap.py#L1) | +70 | −0 |
| [`tests/packaging/homebrew/formula/test_script.py`](../../../tests/packaging/homebrew/formula/test_script.py) | Added | [1-89](../../../tests/packaging/homebrew/formula/test_script.py#L1) | +89 | −0 |
| [`tests/packaging/homebrew/formula/test_text.py`](../../../tests/packaging/homebrew/formula/test_text.py) | Added | [1-188](../../../tests/packaging/homebrew/formula/test_text.py#L1) | +188 | −0 |
| [`tests/packaging/homebrew/workflow/test_package_homebrew.py`](../../../tests/packaging/homebrew/workflow/test_package_homebrew.py) | Added | [1-159](../../../tests/packaging/homebrew/workflow/test_package_homebrew.py#L1) | +159 | −0 |
| **11 files** | | | **+1107** | **−11** |
<!-- /changes -->

- [`packaging/homebrew/formula.py`](../../../packaging/homebrew/formula.py), lines [`14-204`](../../../packaging/homebrew/formula.py#L14-L204): the generator class and its entry point, standard library only.
- [`packaging/homebrew/hscaffold.rb.template`](../../../packaging/homebrew/hscaffold.rb.template), lines [`1-17`](../../../packaging/homebrew/hscaffold.rb.template#L1-L17): the fixed text of the formula, with `$version` and `$archives`.
- [`.github/workflows/package-homebrew.yml`](../../../.github/workflows/package-homebrew.yml), lines [`1-58`](../../../.github/workflows/package-homebrew.yml#L1-L58): the job on Linux and macOS, modelled on `package-binaries.yml`, publishing nothing.
- [`tests/packaging/homebrew/formula/test_text.py`](../../../tests/packaging/homebrew/formula/test_text.py) and [`tests/packaging/homebrew/formula/test_script.py`](../../../tests/packaging/homebrew/formula/test_script.py): the generator and its environment entry point.
- [`tests/packaging/homebrew/brew/conftest.py`](../../../tests/packaging/homebrew/brew/conftest.py) and [`tests/packaging/homebrew/brew/test_tap.py`](../../../tests/packaging/homebrew/brew/test_tap.py): the real Homebrew checks, skipped where `brew` is missing.
- [`tests/packaging/homebrew/workflow/test_package_homebrew.py`](../../../tests/packaging/homebrew/workflow/test_package_homebrew.py): the shape of the workflow file.
- [`packaging/homebrew/README.md`](../../../packaging/homebrew/README.md) and [`packaging/README.md`](../../../packaging/README.md): the tap README (AC6) and the parent's tree and test commands.
- [`.github/workflows/README.md`](../../../.github/workflows/README.md), lines [`245-262`](../../../.github/workflows/README.md#L245-L262): section 8b for the new workflow, plus its variables in the table.

## 🧪 How to test it

```bash
uv run pytest tests/packaging/homebrew/formula tests/packaging/homebrew/workflow
HSCAFFOLD_FROZEN_ARCHIVE=build/archive HSCAFFOLD_BREW_TAP=hscaffold-test/local uv run pytest tests/packaging/homebrew/brew
```

The first line runs anywhere. The second needs Homebrew and a frozen archive, so it runs in the `package-homebrew` job.

## 🧾 Evidence

- [Verdict](tests-evidences/verdict.json): every check passed.
- [pytest](tests-evidences/pytest.txt): 28236 passed, 34 skipped (the brew tests skip on this machine).
- [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt), [mypy](tests-evidences/mypy.txt): clean on the five test files.
- [Ticket references](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt), [structure with open tickets](tests-evidences/structure-with-open-tickets.txt), [merge onto develop](tests-evidences/onto-develop.txt): pass.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`packaging/homebrew/hscaffold.rb.template`](../../../packaging/homebrew/hscaffold.rb.template), [`tests/packaging/homebrew/formula/test_text.py`](../../../tests/packaging/homebrew/formula/test_text.py) | `brew audit` may report the explicit `version` line as redundant with the version scanned from the URL. Read the first `package-homebrew` run. If reported, remove the line from the template and the `version` case from `test_the_formula_holds_its_fixed_lines`. |
| [`packaging/homebrew/formula.py`](../../../packaging/homebrew/formula.py), [`packaging/homebrew/README.md`](../../../packaging/homebrew/README.md) | The class Notes and the README say the release pipeline runs the file by path, but publishing is T9.07. Say that T9.07 will run it, or that it is written to be run by path. |
| [`packaging/homebrew/formula.py`](../../../packaging/homebrew/formula.py) | The `checks.py` ruff evidence lists only the five test files, while CI lints this file. Run `ruff check` and `ruff format --check` on it before the push, or let `checks.py` include `packaging/`. |
