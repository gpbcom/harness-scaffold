## Review of T9.80, round 2 (confirm fixes)

**Verdict:** approved. The one blocking finding from round 1 is fixed, and the fix adds no new blocking defect.

### What changed in this round
- Both adoption READMEs now describe the carry-over as the code does it. A ticket counts as done when the board says so (issue closed or card in the Done column) or when its folder is on `origin/develop`. Done tickets are left out of the preview and never written or carried.
- The module README now explains how a pull request is matched: by the head branch `feature/<ID>`, or else by a commit subject that contains the ticket id. It also says what happens to a ticket nobody could settle: it is listed with `NOT_CHECKED_LINE` and nothing is carried for it.
- The model README now lists `DoneCheck` and the `done` field of `CarriedTicket`, and says `CarryPreview` holds only the tickets that are not done.

### Acceptance criteria
This round changes no code, so the round 1 results for each criterion still hold. The refreshed evidence passes: `tests-evidences/pytest.txt` shows 63981 passed, 88 skipped and 38 xfailed, and `tests-evidences/verdict.json` has `passed: true`.

### What to look at first
- `/home/guillaume/Documents/Projects/Others/harness-scaffold/src/hscaffold/module/adoption/README.md`, run step 3 (lines 845-851). I read it against `/home/guillaume/Documents/Projects/Others/harness-scaffold/src/hscaffold/module/adoption/ticket/lookup/lookup.py`. `check` skips a DONE ticket; `_git_done` runs `git ls-tree --name-only origin/develop -- docs/tickets/<ID>`; `_addresses` tries the head branch first, then commit subjects. I also read it against `/home/guillaume/Documents/Projects/Others/harness-scaffold/src/hscaffold/module/adoption/ticket/carry/carry.py`: `_is_left` excludes NOT_CHECKED tickets and `_show_unsettled` prints `NOT_CHECKED_LINE`. Every statement matches.
- `/home/guillaume/Documents/Projects/Others/harness-scaffold/src/hscaffold/model/module/adoption/README.md`: the model table, the enum list, the class diagram and the tree. They match `ticket/enums.py` (`DoneCheck`: `done`, `open`, `not-checked`).

### Assumptions accepted
The agents reported no new assumptions in this round.

### Follow-ups
- Module README, run step 3: change the wording "carried by nothing" to "nothing is carried for it".