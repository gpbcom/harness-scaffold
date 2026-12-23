# 🎫 T1.04: Review note

**Verdict:** ✅ Approved · **Branch:** `ticket/T1.04`

## 🆕 What changed

- `DriftCheck` (`src/hscaffold/managed/drift/drift_check.py`) compares each file listed in a scope's manifest with its expected hash. The result is a `DriftReport` of findings sorted by path, and each finding is drifted, missing or unreadable. The check reads only the files the manifest lists, so the overrides folder is never read, and it writes nothing.
- `ContentDigest` gains `normalise()` and `of_file()`. `of_file()` hashes a file in 64 KiB chunks and removes the same byte order mark and CRLF line endings as `of()`, including a CRLF split across two chunks. Its tests check that it gives the same result as `of()`.
- New frozen Pydantic models `DriftFinding` and `DriftReport`, with the `DriftState` enum and their `SE` exceptions. `DriftReport.exit_code` reuses `ExitCode` (SUCCESS 0, FAILURE 1) rather than adding a new enum.
- `DriftReportPrinter` prints `No drift.` alone for a clean report. Otherwise it prints a FAILED line and a fix line for each finding, in the wording of the S-F3-02 mock-up.
- The `managed/` and `models/managed/` READMEs now describe the drift check, with a Mermaid flowchart and a redrawn graph.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. A file edited by hand is listed as drifted, exit non-zero | `test_a_file_edited_by_hand_is_drifted`, tests-evidences/pytest.txt | ✅ Pass |
| 2. A deleted file is listed as missing, exit non-zero | `test_a_deleted_file_is_missing` | ✅ Pass |
| 3. Only an override changed: no drift, exit 0 | `test_a_changed_override_is_no_drift` | ✅ Pass |
| 4. CRLF against LF, or a byte order mark: no drift | `test_line_endings_and_a_byte_order_mark_are_no_drift` (crlf, bom, bom-and-crlf), `test_of_file_equals_of_the_bytes_of_the_file` | ✅ Pass |
| 5. Nothing changed: prints only "No drift.", exit 0 | `test_nothing_changed_gives_a_clean_report`, `test_a_clean_report_prints_only_no_drift` | ✅ Pass |
| 6. No file or manifest changed, no network, no credential | `test_check_writes_nothing`, `test_check_needs_no_network_and_no_credential` | ✅ Pass |

The full suite passes: 2335 passed, 10 skipped (tests-evidences/pytest.txt). Ruff, ruff format and mypy evidence is also in tests-evidences/.

## 🔦 Look at first

- **How a missing file is told from an unreadable one:** `src/hscaffold/managed/drift/drift_check.py` lines 63 to 76. The `exists()` pre-check reports a file under a parent folder it cannot read as missing, not unreadable (follow-up).
- **The chunked hashing:** `src/hscaffold/managed/digests/digest.py` lines 80 to 98. The CR carried between chunks and the byte order mark removed from the first chunk only are what make CRLF and BOM files compare equal (AC 4).
- **The report's validation:** `src/hscaffold/models/managed/drift/reports/drift_report.py` lines 32 to 66 refuse two findings for one path and sort the findings.
- **Secrets and file contents:** nothing reads an environment variable or a credential. The logs name paths, byte counts and the exception's type name, never a file's content.
- **Data isolation:** not applicable. This is local, read-only file hashing with no company data.

## 🧐 Assumptions accepted

- The exit codes stay Proposed (non-zero on drift is enough), and exit code 2 for a missing manifest is out of scope. Accepted: this matches the roadmap row.
- The check takes a path-to-hash mapping, and the `doctor` command (T1.10) will build it from the manifest. Accepted. A full-flow test is a follow-up.
- A broken symlink, or a file that disappears during the read, is reported as missing. Accepted.
- The workers' test-side choices are all accepted: model_validate for bad values, the conftest NamedTuple, the snapshot that includes mtimes, and asserting order with `str.index`.
- The READMEs were edited in place rather than rewritten. Accepted: the T1.01 to T1.03 content stays accurate.

## 🔜 Follow-ups

- Drop `exists()` in `DriftCheck._finding`, so a file whose parent folder cannot be read is reported as unreadable, as UC-F3-04 E3 requires.
- Add a full-flow test (Generation, then ManifestFile, then DriftCheck), and optionally build DriftCheck from a `Manifest`, which already checks that paths stay inside root.
- Update the parent READMEs (`src/hscaffold/README.md`, `src/hscaffold/models/README.md`), which still say drift comes later. The parent `.graphify/` files changed outside the plan: claim them in the ticket or restore them.
- Make the status line of `models/managed/README.md` clearer about who runs the check.
- Move `DriftScope` from conftest.py to `tests/managed/drift/helpers.py`.
- Teach the file-encoding scanner that `Path.open("rb")` needs no encoding, then stop calling the builtin `open`.
- Log `of_file` at DEBUG rather than INFO.
