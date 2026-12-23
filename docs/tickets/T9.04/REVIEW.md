# 🎫 T9.04: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T9.04`

Round 2 (confirm fixes). Both blocking findings of round 1 are fixed, and the fix diff brings no new blocking defect. The relayed message "Yes on T9.04 plan's fix" was meant for the coordinator, not for this review, so nothing was done about it (TKT-19).

## 🆕 What changed

- The winget installer manifest now sets `ArchiveBinariesDependOnPath: true`. winget puts the install folder on the path instead of making a symlink in `Links`, so the frozen `hscaffold.exe` finds its DLLs and `lib/` when it starts.
- The installer-manifest unit test pins the new key, and the winget section of the packaging README says why it is set.
- The workflows README no longer claims a signature check. It now names only the SHA-256 each manifest checks at install. Signing stays with T9.06.
- `checks.py` evidences were refreshed after the fixes: ruff, mypy and pytest (28281 passed, 31 skipped) pass on the ticket's changes merged onto `origin/develop` 1d95cb75b.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. The winget files (version, installer, locale) and the Scoop manifest hold the archive URL, its hash and the version | `tests/packaging/winget/test_manifest.py`, `tests/packaging/scoop/test_manifest.py`, tests-evidences/pytest.txt | ✅ Pass |
| 2. `winget validate` passes on the manifest | `Validate with winget` step of `package-winget-scoop.yml`, pinned by `tests/packaging/winget/workflow/test_package_winget_scoop.py` | ✅ Pass (runs on Windows CI) |
| 3. `scoop install` from the local bucket gives a working `hscaffold --version` | `Install with Scoop` step, pinned by the workflow test | ✅ Pass (runs on Windows CI) |
| 4. `winget install --manifest` gives a working `hscaffold --version` | `Install with winget` step and `test_the_installer_manifest_loads_to_its_dictionary` (now with `ArchiveBinariesDependOnPath`) | ✅ Pass (the round-1 defect is fixed; runs on Windows CI) |
| 5. An archive with one changed byte is refused because its hash differs | `Refused by winget` and `Refused by Scoop` steps, pinned by the workflow test | ✅ Pass (runs on Windows CI) |

## 🔦 Look at first

- The new installer key and how the workflow finds the program after the install: `packaging/winget/manifest.py` (`_installer_text`), and `.github/workflows/package-winget-scoop.yml` lines 108-123. With no symlink, the step now finds the program through its search of the `Packages` folder.
- The ticket touches no identity, permissions or company data. The only security point is the SHA-256 check, and it is unchanged.

## 🧐 Assumptions accepted

- `ArchiveBinariesDependOnPath: true` on schema 1.6.0: accepted. It keeps the frozen program beside its runtime files, and the specifications do not settle how winget exposes the program.

## 🔜 Follow-ups

- Add a `Notes:` bullet to the docstring of `_installer_text` that says why the key is set (K04).
- Add a comment to the `Install with winget` step saying that the search of the `Packages` folder is now the expected path, or make it the main path (K05).
