# 🎫 T4.17: Review note (confirm fixes, round 2)

**Verdict:** ✅ Approved · **Branch:** `feature/T4.17`

## 🆕 What changed

- One README sentence is fixed. `src/hscaffold/conf/README.md` now says what the code does: every host with a pipeline carries all four project parts (`image`, `scan`, `document`, `playwright`) under `pipeline/project/`, and a missing part stops the render with `SETextFileUnreadable` naming the file. The old text said a host without a part simply gets none of the job, which was false.
- The test evidence was regenerated. The `mypy` failures in `tests/extension/adapter/git/pipeline/project/test_bare.py` and `test_playwright.py` are gone, and `verdict.json` now reports `passed: true`.

## ☑️ Acceptance criteria

The full table is in the round 1 note. This round reviewed only the fix diff. It changes no behaviour, so no criterion moves.

| Criterion | Evidence | Result |
| --- | --- | --- |
| All criteria of TICKET.md (unchanged since round 1) | tests-evidences/verdict.json, tests-evidences/pytest.txt, tests-evidences/mypy.txt | ✅ Pass |

## 🔦 Look at first

- **README claim against the code:** `src/hscaffold/conf/README.md` lines 216-218, compared with `src/hscaffold/module/setup/generation/pipeline/project/project.py` (`_fill`) and `src/hscaffold/core/file/text/text.py` (`read` raises `SETextFileUnreadable`).
- **Missing parts now present:** the `document.yml` files are now under `conf/templates/adapter/git/gitlab/pipeline/project/` and `conf/templates/adapter/git/bitbucket/pipeline/project/`. So all three hosts carry the four parts the README now requires.

## 🧐 Assumptions accepted

- No new assumptions this round.

## 🔜 Follow-ups

- None new.

Side note: the relayed user request was "Yes", the person's answer to the coordinator's question about changing T4.17's plan. It was addressed to the coordinator, not to this review, and nothing was done for it here.