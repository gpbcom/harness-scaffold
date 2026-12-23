## 🔍 Review of T5.24, confirm fixes (round 1, continued)

**Verdict:** approve. Both earlier blocking findings are fixed, and the fix adds no new blocking defect. Two follow-ups remain.

### What changed in the fix
- `FixRouter._clean` now keeps a path's leading dot. It strips decoration in front of a word without `.`, still strips trailing dots, and removes leading `./` prefixes in a loop. `.github/workflows/ci.yml:3`, `.gitignore` and `./src/pkg/a.py` now come out as `.github/workflows/ci.yml`, `.gitignore` and `src/pkg/a.py`.
- `PATH_PATTERN` now also accepts a dotfile at the root (`.gitignore`), and `files_named` leaves out any path with a `..` segment.
- The ticket module README now says `VerdictFile.blockers()` gives the blockers, `FixRouter` can send them to their owners, and the review fix round adopts it later (T5.09). The intro sentence that claimed routing is gone, and the Mermaid edge reads "Blockers of the failing checks, for FixRouter".
- The worktree sentence now matches `TaskWorker.close` (`run/worker/worker.py:272-277`): the worktree is kept only when no hand-off was saved, and a hand-off that integration later refuses loses its worktree.

### Acceptance criteria touched by the fix
- **Criterion 2 (REQ-T06-10, a blocker goes to the owner of its file):** met.
  - New `TestFilesNamed.test_decoration_is_removed` cases cover `.github/workflows/ci.yml:3`, `` `.gitignore` `` and `(./src/pkg/a.py)`.
  - New tests `TestFilesNamed.test_a_path_leaving_its_folder_is_left_out` and `TestRoute.test_the_owner_of_a_dot_folder_file_receives_its_blocker`.
  - Evidence: `tests-evidences/pytest.txt` shows 33162 passed, 58 skipped; `mypy.txt` and `ruff-check.txt` are clean; `verdict.json` has `passed: true`.
- The other criteria are unchanged since the round 1 review.

### What to look at first
- `src/hscaffold/engine/orchestrator/fix/router/router.py:74-77`: the asymmetric strip and the `./` loop.
- `router.py:114`: the `..` segment filter, which keeps a blocker from naming a path outside the ticket's tree.
- No identity, permission or company-data path is touched.

### Assumptions accepted
- A blocker path with a `..` segment is named as no file. This is the conservative choice under TKT-8.

### Follow-ups
- `PATH_PATTERN` treats a bare decimal such as `.5` as a dotfile. This adds noise to the assumptions; nothing is misrouted.
- README line 522: change "are routed through" to "are read through".
