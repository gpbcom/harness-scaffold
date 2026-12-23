# 🎫 T9.01: Review note

**Verdict:** ✅ Approved · **Branch:** `ticket/T9.01`

## 🆕 What changed

- A new workflow, `package-binaries.yml`, runs one `binary` job on Linux, Windows and macOS. Each job freezes the engine, adds the licences, packs one archive per system, tests the build and the archive with no Python on the PATH, and uploads the archive for 7 days. It signs and releases nothing.
- `BundledLicences` walks the runtime dependencies of `harness-scaffold` and stops the build on any GPL, LGPL, AGPL or SSPL library, or on a library with no licence at all. It copies `LICENSE` and each library's licence files into the build, and writes a `NOTICE` for a library that ships no file.
- `BuildArchive` packs the build under one top folder named `hscaffold-<version>-<os>-<arch>`: a `.zip` on Windows, a `.tar.gz` elsewhere with the file modes kept. It refuses a build that has no `LICENSE` and replaces an archive of the same name.
- New end-to-end tests run on the frozen build. They check that the frozen `init` gives the same tree as the Python package, that running it twice changes nothing, that every `conf/` file and every pack or adapter template is in the build, and that the binary writes only in its work folder and in HOME.
- `freeze_setup.py` is unchanged, because T0.10 already freezes the whole `hscaffold` package and its dist-info. This ticket proves the result with tests.

## ☑️ Acceptance criteria

The frozen-binary tests skip when `HSCAFFOLD_FROZEN_BUILD` or `HSCAFFOLD_FROZEN_ARCHIVE` is unset, so they did not run locally (`tests-evidences/pytest.txt`: 22307 passed, 30 skipped). They run in the `binary` job on each system.

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. `--version` from the downloaded binary, no Python on the PATH, on Windows, macOS and Linux | `archive/test_content.py::test_the_unpacked_program_prints_its_version_the_same_way_twice`; `test_frozen_binary.py::test_no_python_is_on_the_path_of_the_run` | ⏳ Not run yet: runs in CI on the three systems |
| 2. `init --config` from the binary gives what the Python package gives | `binary/test_init.py::test_the_frozen_init_generates_what_the_package_generates` | ⏳ Not run yet: runs in CI |
| 3. The registry finds the first-party entry points, and the templates are next to the binary | `test_frozen_binary.py::test_the_frozen_registry_matches_the_entry_points_of_pyproject`; `binary/test_template.py` | ⏳ Not run yet: runs in CI |
| 4. `--version` twice gives the same output | `archive/test_content.py` (two runs compared); `test_frozen_binary.py::test_version_twice_gives_the_same_result_and_touches_no_file` | ⏳ Not run yet: runs in CI |
| 5. The archive holds the binary, the Apache-2.0 `LICENSE` and the licences of the bundled libraries | `archive/test_content.py`; `archive/test_build_archive.py`; `licence/test_bundled_licences.py` (unit tests and real-environment test pass locally) | ✅ Pass for the library licences; the interpreter's licence is a follow-up |
| 6. Writes nothing outside the work folder and the user's configuration folder | `binary/test_footprint.py::test_the_frozen_binary_writes_only_in_its_work_folder_and_home` | ⏳ Not run yet: runs in CI |

## 🔦 Look at first

- **Check that the pull request's `Package binaries` run is green on all three systems before you merge.** That run is the only evidence for criteria 1 to 4 and 6. The pull request changes `.github/workflows/`, so automerge will label it `needs-person` and you merge it yourself: check the run then. Files: `.github/workflows/package-binaries.yml`, `tests/packaging/freeze/binary/`, `tests/packaging/freeze/archive/test_content.py`.
- **The copyleft rule.** `COPYLEFT_PATTERN` and `_problems()` in `packaging/freeze/bundled_licences.py` refuse LGPL too, which matches the Proposed rule of NFR-LIC-02 for frozen binaries. Requirements behind a platform marker count only when they are installed.
- **How the frozen `init` is compared with the package.** `TestFrozenInit._normalised` in `tests/packaging/freeze/binary/test_init.py` replaces only the program's own path. If the generated files hold another path that depends on the machine, the test fails in CI.
- No identity, permissions or company data is involved. No secret is in the code or the logs: the scripts log paths and counts only.

## 🧐 Assumptions accepted

- Only the three systems of the roadmap are built: accepted, because the architecture split is Proposed in REQ-T10-01.
- The 2-second target and loading third-party packs are not criteria here: accepted, because both are Proposed.
- The archive name is Proposed and T9.07 applies it on a tag: accepted. It is already used for the CI artefact and marked Proposed in the code.
- The binaries are unsigned: accepted, because signing is still open as Q4.

## 🔜 Follow-ups

- Add the licence of the bundled Python runtime (PSF-2.0) and of the cx_Freeze base to `licences/`, with a test.
- `bundled_licences.py`: list `NAME_PATTERN` and `EXTRA_PATTERN` under `Attributes:`.
- Both scripts: raise SE exceptions instead of `ValueError` and `FileNotFoundError`, and put one sentence on each line of a message.
- Licence files that share a basename in different sub-folders overwrite each other: keep their relative paths.
- Every change under `src/**` now runs a 3-system freeze, which overlaps the `freeze` job of `ci.yml`. Record this choice in `IMPLEMENTATION.md`, or narrow the triggers.
- The ticket's own checks did not run ruff on `packaging/freeze/*.py`; CI's `ruff check .` will.
- READMEs: wrap the new Status line of `.github/workflows/README.md`, and mention the root-level test files in the Testing section of `packaging/README.md`.
