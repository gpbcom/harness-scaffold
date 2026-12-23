# 🎫 T2.05: Review note (round 2, confirm fixes)

**Verdict:** ✅ Approved · **Branch:** `feature/tickets`

## 🆕 What changed

- The setup module's README now says what the code does. The machine check covers the system, the terminal, Git and write access, and it also refuses a folder that cannot be written. The folder check only refuses a folder that holds a project or a finished setup.
- The README's flow diagram now numbers the steps as the code does: Git host and project management share step 3 of 5.
- The test evidence files were re-run on the ticket's own files. ruff and mypy are clean, and pytest shows 5827 passed and 13 skipped. The round-1 failures (a Yoda condition, an unused import, 22 mypy union-attr and arg-type errors, and the exit-code assertion of the pseudo-terminal `init` test) are gone.

## ☑️ Acceptance criteria

This round only confirms the fix. Round 1 checked the criteria against `docs/tickets/T2.05/tests-evidences/`. The refreshed `pytest.txt`, `mypy.txt` and `ruff-check.txt` all pass.

| Criterion | Evidence | Result |
| --- | --- | --- |
| Every criterion of TICKET.md, as reviewed in round 1 | tests-evidences/pytest.txt, mypy.txt, ruff-check.txt | ✅ Pass |

## 🔦 Look at first

- The README claims against the code: `/home/guillaume/Documents/Projects/Others/harness-scaffold/src/hscaffold/modules/setup/README.md` (lines 70-71 and 97-108), against `/home/guillaume/Documents/Projects/Others/harness-scaffold/src/hscaffold/modules/setup/machines/machine_check.py` and `/home/guillaume/Documents/Projects/Others/harness-scaffold/src/hscaffold/modules/setup/folders/folder_check.py`.
- This ticket touches no company data, identity or permissions.

## 🧐 Assumptions accepted

- No new assumption was made this round.

## 🔜 Follow-ups

- Diagram nodes s1 and s2 still read '1 Project' and '2 Languages and toolchain'. Write them as 'Step n of 5: ...' like the other nodes.
