# <a id="tkt-12"></a>TKT-12: The review converges

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-12).

**Rule:**

- The reviewer classifies every finding as **blocking** (wrong behaviour, security or safety, an unmet acceptance
  criterion, a rule violation that breaks the checks, a budget missed) or **follow-up** (everything else). When in
  doubt, it is a follow-up.
- Only blocking findings go to the fixers. Follow-ups are listed in `PROGRESS.md` (and `EXPLAIN.md`) under
  **🔜 Follow-ups** and never hold the merge; the person may turn them into tickets.
- Round 1 is a **full review**. Every later round only **confirms the fixes**: it checks that each previous blocking
  finding is resolved and looks only at the diff of the fixes for blocking defects they introduced.
- The ticket is approved when no blocking finding is left. If blocking findings remain after the fix rounds of TKT-6,
  the run stops and the person decides; there is never a new full review in the same run.
- **A re-run continues the review; it does not start it again.** Every run that reviews writes
  `docs/tickets/<ID>/tests-evidences/review-findings.json`: the blocking findings left open and the tree the last
  review saw (`{"tree": ..., "blocking": [...]}`, an empty list once approved). The gate of the next run reads it;
  when it holds blocking findings, the review of that run starts in **confirm-only** mode on them, over the diff from
  that tree (what the person or the fixers changed since), with the fix rounds of TKT-6. Only a ticket with no open
  finding (a first run, or one whose last review approved) gets a full review. A file that is missing or does not
  parse means no open finding, as for a ticket started before this rule.
- **A fixed README is checked before the verifier** (L-180). After each review fix round, the run lists the
  `README.md` files the fixes changed (`ticket_tree.py diff --from` the tree the reviewer saw) and runs their own
  check, `readmes.py check` on their folders, before the next verification; its problems go back to each README's
  owner once, like the other fixers' retries. No check sees a false statement, so the reviewer of a confirm round
  re-reads every README line a fix changed.
- **The verify after a review fix runs the selection** (TKT-6, L-214): `checks.py --select` runs only what the files
  changed since the last full run reach. Before `**Push:** 🟡 Awaiting code review`, one more full run is made when a
  selected round touched a module imported by more than one package.

**Why:** a fresh full review finds new things every time; without severity and a confirm-only mode, a ticket never
converges and every round costs an opus review. In P0 (`docs/tickets/HARNESS-EFFICIENCY-P0.md`, LV-P0-07) 25 tickets
had 33 full reviews: the 8 extra were re-runs after a stop on blocking findings, each a new full opus review of 1.76M
tokens that found new things instead of confirming the old ones. A review fix that broke a README was found only by the
next full verification, 21 minutes later, or never when it wrote a false statement (L-180). The verify after a review fix ran
the whole suite again, 19 to 31 minutes, for a fix of a few files (L-214).

**Check:** `PROGRESS.md` shows at most one full review per run, and the merge happens with follow-ups open. The tests
of `tests/harness/workflows/test_review_continues.py` pass: a re-run after blocking findings sends the reviewer only a
confirm-only review of them, from the tree it saw; a first run, an approved review or an unreadable file gives a full
review; the findings left open are written for the next run. The tests of
`tests/harness/workflows/readme/test_review_fix_readmes.py` pass: a README a review fix changed is checked before the
verifier and its failure goes back to its owner once, one that passes or is of no README folder goes to no fixer, and
the reviewer re-reads every README line a fix changed. `tests/harness/workflows/selection/test_selected_rounds.py` fails when the verify after a
review fix runs the whole suite rather than the selection.
