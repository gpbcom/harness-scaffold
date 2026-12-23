# 🎫 T7.02: Review note (round 2, confirm fixes)

**Verdict:** ✅ Approved · **Branch:** `feature/T7.02`

The relayed message "I approve the changes for T7.02" was meant for the coordinator, not for this review. I took no action on it (TKT-19).

## 🆕 What changed

- An instruction file that resolves outside the project (for example `AGENTS.md` as a symlink to a file outside the repository) no longer crashes the step:
  - `InstructionExtractor._relative` now returns `None` for such a file.
  - The file is recorded as an `UNREADABLE` gap under its file name, so `InstructionGap.path` stays relative.
- When a reader adapter reaches such a file, `InstructionDocument._read` records the same gap and logs a WARNING. Before, it dropped the file with only a DEBUG log.
- `core/instruction/README.md` now says the four first-party adapters (Claude Code, Codex, Gemini, Cursor) subclass the reader and links their `instruction/` folders. `core/README.md` lists the new `instruction/` folder.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. CLAUDE.md with 3 instructions + .cursor/rules with 2 give 5 cited rules | tests-evidences/pytest.txt (unchanged since round 1) | ✅ Pass |
| 2. No instruction file gives no rule and no error | tests-evidences/pytest.txt | ✅ Pass |
| 3. Included AGENT.md is cited | tests-evidences/pytest.txt | ✅ Pass |
| 4. Instruction with no enforcer is unenforced | tests-evidences/pytest.txt | ✅ Pass |
| 5. A password in an instruction never reaches output or logs | tests-evidences/pytest.txt | ✅ Pass |
| 6. An unreadable file: the run continues and the file is listed as not read | `test_a_symlinked_file_outside_the_project_is_a_gap_and_the_step_goes_on`, `test_a_file_resolving_outside_the_project_is_a_gap`, tests-evidences/pytest.txt (25744 passed) | ✅ Pass |
| 7. A paragraph repeated in CLAUDE.md and AGENTS.md gives one rule with both sources | tests-evidences/pytest.txt | ✅ Pass |

The tests-evidences/verdict.json file shows every check passing: onto develop, ruff check, ruff format, mypy and pytest.

## 🔦 Look at first

- **The handling of files outside the root:** `src/hscaffold/module/adoption/instruction/extraction/extraction.py` lines 53-66 and 117-124, and `src/hscaffold/module/adoption/instruction/document/document.py` lines 110-119.
  - Only `path.name` is logged and stored. The resolved target, which can name a place outside the repository, is never logged or stored.
- **The two symlink tests:**
  - `tests/module/adoption/instruction/extraction/test_extraction.py`, last test.
  - `tests/module/adoption/instruction/document/test_document.py`, last test.

## 🧐 Assumptions accepted

- **A file outside the project is a gap:** it is recorded under its file name with reason UNREADABLE. Accepted, because it meets UC-F2-02 error flow 1 and keeps gap paths relative.
- **Round-1 assumptions:** unchanged and still accepted.

## 🔜 Follow-ups

- **Duplicate gap:** a file claimed outside the root by both a reader adapter and a reader-less adapter gives two gaps that differ only in `read_by`.
- **Gap reason:** UNREADABLE was chosen over OUTSIDE_PROJECT for these files. Record that choice in IMPLEMENTATION.md.
- **README order:** in `core/README.md`, move `instruction/` below `file/` so the layout tree is alphabetical.

## ❓ Resolved

- **Finding 1 (crash on a file outside the root):** fixed in extraction.py and document.py, with tests.
- **Finding 2 (TKT-29, README status):** the status in `core/instruction/README.md` is rewritten.
