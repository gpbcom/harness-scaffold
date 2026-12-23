# 🎫 T9.01: Binaries for every platform

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Builds the engine as a frozen binary on Linux, Windows and macOS in CI, with no Python needed to run it.
- Puts the Apache-2.0 licence and the licences of every bundled library in the build, and stops on a copyleft or unlicensed library.
- Packs the build into one archive per system and uploads it as a CI artefact kept for 7 days.
- Tests the frozen build and the archive end to end: `--version`, `init`, templates, and where the binary writes.

## 🏗️ How it works

1. **Trigger:** the workflow runs on pull requests and pushes to `develop` and `master` that touch the packaging, `src/`, the lock or itself, and by hand, in [`.github/workflows/package-binaries.yml:3-15`](../../../.github/workflows/package-binaries.yml#L3-L15).
2. **Matrix:** one `binary` job runs on `ubuntu-latest`, `windows-latest` and `macos-latest`, without `fail-fast`, in [`.github/workflows/package-binaries.yml:23-30`](../../../.github/workflows/package-binaries.yml#L23-L30).
3. **Freeze:** the job installs the locked `freeze` group and runs the existing set-up of T0.10, in [`.github/workflows/package-binaries.yml:37-41`](../../../.github/workflows/package-binaries.yml#L37-L41). `freeze_setup.py` is not changed.
4. **Licences:** `BundledLicences.write` checks every runtime dependency of `harness-scaffold` through `_problems`, which refuses copyleft or a library with no file and no licence, in [`packaging/freeze/bundled_licences.py:129`](../../../packaging/freeze/bundled_licences.py#L129). It then copies [`LICENSE`](../../../LICENSE), each library's licence files, and a `NOTICE` where a library ships none, in [`packaging/freeze/bundled_licences.py:229`](../../../packaging/freeze/bundled_licences.py#L229). The workflow calls it at [`.github/workflows/package-binaries.yml:42-43`](../../../.github/workflows/package-binaries.yml#L42-L43).
5. **Archive:** `BuildArchive.name` builds `hscaffold-<version>-<os>-<arch>` and refuses an unknown system or machine, in [`packaging/freeze/build_archive.py:119`](../../../packaging/freeze/build_archive.py#L119). `write` refuses a build with no [`LICENSE`](../../../LICENSE), replaces an archive of the same name, and packs a `.zip` on Windows or a `.tar.gz` elsewhere, in [`packaging/freeze/build_archive.py:144-170`](../../../packaging/freeze/build_archive.py#L144-L170). Both writers keep one top folder ([`tar`](../../../packaging/freeze/build_archive.py#L89), [`zip`](../../../packaging/freeze/build_archive.py#L101)).
6. **Tests on the binary:** with `HSCAFFOLD_FROZEN_BUILD` and `HSCAFFOLD_FROZEN_ARCHIVE` set, the whole `tests/packaging/freeze` folder runs, in [`.github/workflows/package-binaries.yml:47-51`](../../../.github/workflows/package-binaries.yml#L47-L51). They skip when these are unset.
7. **Upload:** the archive is uploaded even after a failed test, once the archive step succeeded, in [`.github/workflows/package-binaries.yml:52-59`](../../../.github/workflows/package-binaries.yml#L52-L59).

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`.github/workflows/.graphify/graph.svg`](../../../.github/workflows/.graphify/graph.svg) | Modified | 🔄 generated | +2548 | −1797 |
| [`.github/workflows/README.md`](../../../.github/workflows/README.md) | Modified | [19-21](../../../.github/workflows/README.md#L19), [38](../../../.github/workflows/README.md#L38), [49](../../../.github/workflows/README.md#L49), [81-83](../../../.github/workflows/README.md#L81), [98-99](../../../.github/workflows/README.md#L98), [189-211](../../../.github/workflows/README.md#L189), [259-260](../../../.github/workflows/README.md#L259) | +35 | −5 |
| [`.github/workflows/package-binaries.yml`](../../../.github/workflows/package-binaries.yml) | Added | [1-59](../../../.github/workflows/package-binaries.yml#L1) | +59 | −0 |
| [`packaging/README.md`](../../../packaging/README.md) | Modified | [14-15](../../../packaging/README.md#L14), [19-22](../../../packaging/README.md#L19), [38-40](../../../packaging/README.md#L38), [43-44](../../../packaging/README.md#L43), [50-51](../../../packaging/README.md#L50), [61-69](../../../packaging/README.md#L61), [83-86](../../../packaging/README.md#L83), [88-89](../../../packaging/README.md#L88), [110-123](../../../packaging/README.md#L110), [130-131](../../../packaging/README.md#L130), [137](../../../packaging/README.md#L137), [145-147](../../../packaging/README.md#L145), [158](../../../packaging/README.md#L158), [161-162](../../../packaging/README.md#L161), [169-170](../../../packaging/README.md#L169), [175-176](../../../packaging/README.md#L175), [180-182](../../../packaging/README.md#L180), [186](../../../packaging/README.md#L186), [189](../../../packaging/README.md#L189), [192-195](../../../packaging/README.md#L192) … and 3 more | +73 | −33 |
| [`packaging/freeze/build_archive.py`](../../../packaging/freeze/build_archive.py) | Added | [1-186](../../../packaging/freeze/build_archive.py#L1) | +186 | −0 |
| [`packaging/freeze/bundled_licences.py`](../../../packaging/freeze/bundled_licences.py) | Added | [1-291](../../../packaging/freeze/bundled_licences.py#L1) | +291 | −0 |
| [`tests/packaging/freeze/archive/test_build_archive.py`](../../../tests/packaging/freeze/archive/test_build_archive.py) | Added | [1-110](../../../tests/packaging/freeze/archive/test_build_archive.py#L1) | +110 | −0 |
| [`tests/packaging/freeze/archive/test_content.py`](../../../tests/packaging/freeze/archive/test_content.py) | Added | [1-102](../../../tests/packaging/freeze/archive/test_content.py#L1) | +102 | −0 |
| [`tests/packaging/freeze/binary/helpers.py`](../../../tests/packaging/freeze/binary/helpers.py) | Added | [1-94](../../../tests/packaging/freeze/binary/helpers.py#L1) | +94 | −0 |
| [`tests/packaging/freeze/binary/test_footprint.py`](../../../tests/packaging/freeze/binary/test_footprint.py) | Added | [1-40](../../../tests/packaging/freeze/binary/test_footprint.py#L1) | +40 | −0 |
| [`tests/packaging/freeze/binary/test_init.py`](../../../tests/packaging/freeze/binary/test_init.py) | Added | [1-88](../../../tests/packaging/freeze/binary/test_init.py#L1) | +88 | −0 |
| [`tests/packaging/freeze/binary/test_template.py`](../../../tests/packaging/freeze/binary/test_template.py) | Added | [1-56](../../../tests/packaging/freeze/binary/test_template.py#L1) | +56 | −0 |
| [`tests/packaging/freeze/licence/test_bundled_licences.py`](../../../tests/packaging/freeze/licence/test_bundled_licences.py) | Added | [1-252](../../../tests/packaging/freeze/licence/test_bundled_licences.py#L1) | +252 | −0 |
| [`tests/packaging/freeze/workflow/test_package_binaries.py`](../../../tests/packaging/freeze/workflow/test_package_binaries.py) | Added | [1-152](../../../tests/packaging/freeze/workflow/test_package_binaries.py#L1) | +152 | −0 |
| **14 files** | | | **+4086** | **−1835** |
<!-- /changes -->

- [`.github/workflows/package-binaries.yml`](../../../.github/workflows/package-binaries.yml), lines [`1-59`](../../../.github/workflows/package-binaries.yml#L1-L59): the new workflow. It only reads the repository, signs nothing and releases nothing.
- [`packaging/freeze/bundled_licences.py`](../../../packaging/freeze/bundled_licences.py), lines [`16-46`](../../../packaging/freeze/bundled_licences.py#L16-L46) and [`229-286`](../../../packaging/freeze/bundled_licences.py#L229-L286): the licence gate and copier, with `COPYLEFT_PATTERN` at [line 40](../../../packaging/freeze/bundled_licences.py#L40).
- [`packaging/freeze/build_archive.py`](../../../packaging/freeze/build_archive.py), lines [`18-182`](../../../packaging/freeze/build_archive.py#L18-L182): the archive builder.
- [`tests/packaging/freeze/binary/`](../../../tests/packaging/freeze/binary/test_init.py): [`test_init.py:43`](../../../tests/packaging/freeze/binary/test_init.py#L43) compares the frozen `init` with the package's and [`test_init.py:74`](../../../tests/packaging/freeze/binary/test_init.py#L74) runs it twice; [`test_template.py:40`](../../../tests/packaging/freeze/binary/test_template.py#L40) and [`:50`](../../../tests/packaging/freeze/binary/test_template.py#L50) check `conf/` and the templates; [`test_footprint.py:21`](../../../tests/packaging/freeze/binary/test_footprint.py#L21) checks the binary writes only in its work folder and HOME; [`helpers.py`](../../../tests/packaging/freeze/binary/helpers.py) holds the shared functions.
- [`tests/packaging/freeze/archive/`](../../../tests/packaging/freeze/archive/test_build_archive.py): unit tests of `BuildArchive` ([`test_build_archive.py`](../../../tests/packaging/freeze/archive/test_build_archive.py)) and a CI-only check of the real archive ([`test_content.py:62-83`](../../../tests/packaging/freeze/archive/test_content.py#L62-L83)).
- [`tests/packaging/freeze/licence/test_bundled_licences.py`](../../../tests/packaging/freeze/licence/test_bundled_licences.py): unit tests, plus [a real-environment test](../../../tests/packaging/freeze/licence/test_bundled_licences.py#L249) that no installed dependency is copyleft.
- [`tests/packaging/freeze/workflow/test_package_binaries.py`](../../../tests/packaging/freeze/workflow/test_package_binaries.py): checks the triggers, matrix and the eight steps in order.
- [`.github/workflows/README.md`](../../../.github/workflows/README.md), [`packaging/README.md`](../../../packaging/README.md) and the `graph.svg` of `.github/workflows/`: document the new workflow and scripts.

## 🧪 How to test it

```bash
uv run pytest tests/packaging/freeze -n 2
uv run python packaging/freeze/freeze_setup.py && uv run python packaging/freeze/bundled_licences.py && uv run python packaging/freeze/build_archive.py
HSCAFFOLD_FROZEN_BUILD=build/freeze HSCAFFOLD_FROZEN_ARCHIVE=build/archive uv run pytest tests/packaging/freeze
```

The first command runs the unit tests and skips the frozen ones. The last two freeze, add licences, pack, and run the tests on the real build.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 22307 passed, 30 skipped. The frozen-binary tests skip locally and run in the `binary` job on each system.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): run on the new test files only.
- [mypy](tests-evidences/mypy.txt), [onto develop](tests-evidences/onto-develop.txt), [ticket refs](tests-evidences/ticket-refs.txt), [verdict](tests-evidences/verdict.json).

## 🧐 Assumptions accepted

- Only the three systems of the roadmap are built (no separate macOS arm64/x86-64 or Linux arm64 archives): accepted. REQ-T10-01 marks the split as Proposed, so the roadmap row decides.
- The 2-second timing target for `--version` and loading third-party packs from the frozen binary are not acceptance criteria: accepted. Both are Proposed in REQ-T10-01.
- The name `hscaffold-<version>-<os>-<arch>` is Proposed and T9.07 applies it on a tag: accepted. [`packaging/freeze/build_archive.py`](../../../packaging/freeze/build_archive.py) already uses it for the CI artefact and its docstring says it is Proposed, which is the conservative reading.
- The binaries are unsigned: accepted. Code signing is still open as Q4.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`packaging/freeze/bundled_licences.py`](../../../packaging/freeze/bundled_licences.py), [`tests/packaging/freeze/licence/test_bundled_licences.py`](../../../tests/packaging/freeze/licence/test_bundled_licences.py), [`tests/packaging/freeze/archive/test_content.py`](../../../tests/packaging/freeze/archive/test_content.py) | `write()` (around line 229) copies the licences of the distribution's runtime closure only. The Python runtime and standard library that cx_Freeze bundles (PSF-2.0, whose text must be kept in a derivative distribution) and cx_Freeze's own base are not covered. Copy the runtime's [`LICENSE`](../../../LICENSE) (from `sys.base_prefix`) to `licences/python/` and check that cx_Freeze's licence file is in the build. Add a test that fails without it. |
| [`packaging/freeze/bundled_licences.py`](../../../packaging/freeze/bundled_licences.py) | `NAME_PATTERN` and `EXTRA_PATTERN` (lines [45-46](../../../packaging/freeze/bundled_licences.py#L45-L46)) are not listed under `Attributes:` in the class docstring. List them there. |
| [`packaging/freeze/bundled_licences.py`](../../../packaging/freeze/bundled_licences.py), [`packaging/freeze/build_archive.py`](../../../packaging/freeze/build_archive.py), [`tests/packaging/freeze/licence/test_bundled_licences.py`](../../../tests/packaging/freeze/licence/test_bundled_licences.py), [`tests/packaging/freeze/archive/test_build_archive.py`](../../../tests/packaging/freeze/archive/test_build_archive.py) | Both scripts raise the built-in `ValueError` and `FileNotFoundError`. [`packaging/freeze/bundled_licences.py`](../../../packaging/freeze/bundled_licences.py) (line ~254) joins several sentences into one string, and [`packaging/freeze/build_archive.py`](../../../packaging/freeze/build_archive.py) (line ~130) puts two sentences on one line. Use SE exceptions from an errors file, and put one sentence on each line with `# noqa: E501` on the first. The tests then assert the specific exception. |
| [`packaging/freeze/bundled_licences.py`](../../../packaging/freeze/bundled_licences.py), [`tests/packaging/freeze/licence/test_bundled_licences.py`](../../../tests/packaging/freeze/licence/test_bundled_licences.py) | `write()` (line ~265) copies each licence file to `licences/<name>/<basename>`. If two declared License-File entries share a basename in different sub-folders, the second file overwrites the first and is listed twice in the result. Keep the relative path below the dist-info, and add a test. |
| [`.github/workflows/package-binaries.yml`](../../../.github/workflows/package-binaries.yml), [`.github/workflows/README.md`](../../../.github/workflows/README.md), [`tests/packaging/freeze/workflow/test_package_binaries.py`](../../../tests/packaging/freeze/workflow/test_package_binaries.py) | Every pull request that touches `src/**` now runs a 30-minute freeze on Linux, Windows and macOS, as well as the existing freeze job of `ci.yml`. That overlaps with `ci.yml`, and macOS minutes cost the most. This choice is recorded in IMPLEMENTATION.md, or the triggers can be narrowed (`packaging/**`, [`pyproject.toml`](../../../pyproject.toml), [`uv.lock`](../../../uv.lock), push to `develop`/`master`, `workflow_dispatch`). |
| [`docs/tickets/T9.01/tests-evidences/verdict.json`](../../../docs/tickets/T9.01/tests-evidences/verdict.json) | `ruff check` and `ruff format --check` ran only on the new test files, not on [`packaging/freeze/build_archive.py`](../../../packaging/freeze/build_archive.py) or [`packaging/freeze/bundled_licences.py`](../../../packaging/freeze/bundled_licences.py). CI runs ruff on the whole repository, so a format problem would only show on the pull request. The harness's list of touched files for the checks should include `packaging/`. |
| [`.github/workflows/README.md`](../../../.github/workflows/README.md), [`packaging/README.md`](../../../packaging/README.md) | The new Status line of [`.github/workflows/README.md`](../../../.github/workflows/README.md) (line ~21) is not wrapped at 120 characters like its neighbours. In [`packaging/README.md`](../../../packaging/README.md), Testing says the tests are grouped into `binary/`, `licence/`, `archive/`, `workflow/` and `grammar/`, but five test files still sit at the root of `tests/packaging/freeze/` (`test_frozen_binary.py`, `test_job.py` and others). Name them too. |
