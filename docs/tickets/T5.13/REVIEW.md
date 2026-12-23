# 🎫 T5.13: Review note

**Verdict:** ✅ Approved (confirm fixes, round 2) · **Branch:** `feature/T5.13`

## 🆕 What changed

- On the recovery path of UC-F4-04 and BR-F4-04: when the person deletes a further page the reviewer refused, the next `hscaffold spec generate` drops that page's ledger entry before the topic loop, saves the ledger and logs it at INFO. Before, it crashed or failed every time.
- When an accepted further page disappears while its topic runs, it is no longer recorded: the code logs a WARNING instead of raising `FileNotFoundError`.
- A full two-run flow test checks this: the refusal, then the deletion, then a clean second run that leaves no `page:` ledger entry.

## ☑️ Acceptance criteria

These were not reviewed again in this round. The fix touches only the recovery path of criterion 3, and the whole suite passes.

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Confirmed record generates decision and question pages, `spec check` exits zero | tests-evidences/pytest.txt | ✅ Pass |
| 2. Unconfirmed record exits non-zero, generates nothing | tests-evidences/pytest.txt | ✅ Pass |
| 3. Invented statement is refused | tests-evidences/pytest.txt, `test_a_deleted_refused_further_page_leaves_the_ledger` for the recovery after a refusal | ✅ Pass |
| 4. Second run changes nothing | tests-evidences/pytest.txt | ✅ Pass |
| 5. No agent commits, `INTERVIEW.md` unchanged | tests-evidences/pytest.txt | ✅ Pass |

## 🔦 Look at first

- The cleanup of deleted refused pages and its placement, before `extras_ids` and `ledger_pages` are computed: `src/hscaffold/module/spec/generation/generation.py` lines 409-416.
- The guard on a missing accepted page: `src/hscaffold/module/spec/generation/generation.py` lines 263-267.
- The two-run test: `tests/module/spec/generation/test_generation.py`, `test_a_deleted_refused_further_page_leaves_the_ledger`.
- There is no identity, permission or company data isolation surface in this fix.

## 🧐 Assumptions accepted

- No new assumption in this round.

## 🔜 Follow-ups

- Add a direct test for the `_remember` guard, and make its INFO count the pages actually recorded.
- Check the wording of the evidence headers (`on the main checkout`) for a ticket that ran in its own worktree.

The relayed request ("The T5.09 code is reviewed") and the background note about updating the board were addressed to the coordinator. I did not act on either.
