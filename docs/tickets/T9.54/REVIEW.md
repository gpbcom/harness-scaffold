## Review: T9.54 (round 2, confirm fixes)

**Verdict:** approve. All three blocking findings from round 1 are fixed, and the fix diff adds no blocking defect.

### What changed in this round
- The orchestrator README now says what the watch really does with a run it cannot read: it leaves the run out of the round with a warning and counts it as over, so a watch whose runs all fail to read ends.
- The module/ticket README no longer says `ticket status --stopped` stops a run. It says the command records a stop the person already made: a STOP event in the journal and an event in `PROGRESS.md`, and it ends no process.
- The same README now describes `moments` correctly: it reads `PROGRESS.md` events, and `TicketReviewTimer` is its only caller. It says the review start and end go to the Events section, and that the meters now read the worktree folder's volume instead of the system's temporary folder.
- `ticket status` has its own help text for its argument, which offers ticket ids only. The manual's prose, its example and its help block match it, and a new test checks the help offers no epic or phase.

### Acceptance criteria
Only the fixes were re-checked in this round; the criteria were checked in round 1. The evidence was re-run after the fixes:
- `tests-evidences/verdict.json` passed.
- `tests-evidences/pytest.txt`: 52143 passed, 61 skipped, 45 xfailed.
- The new test is `tests/command/ticket/ticket/test_status.py::TestTicketStatusCommand::test_the_help_of_the_status_command_offers_ticket_ids_only`.

### Look at first
- `/home/guillaume/Documents/Projects/Others/harness-scaffold-tickets/T9.54/src/hscaffold/command/ticket/ticket.py` lines 65-67 and 252-257: `status_tickets` uses its own TICKET_REFS_HELP; plan, approve and run keep REFS_HELP (lines 147, 164, 179).
- `/home/guillaume/Documents/Projects/Others/harness-scaffold-tickets/T9.54/src/hscaffold/module/ticket/README.md`, section "Watching a run and timing the review". I re-read every changed line against the code:
  - `status.py:213-215` writes the STOP journal event and the `PROGRESS.md` event.
  - `review.py:105-106` is the only caller of `moments`.
  - `review.py:150` and `review.py:178` write the review start and end with `add_event`.
- `/home/guillaume/Documents/Projects/Others/harness-scaffold-tickets/T9.54/src/hscaffold/engine/orchestrator/README.md`, "The progress watch": the rewritten bullet matches `ProgressWatch._is_over`.

None of the fixes touches identity, permissions or company data isolation.

### Assumptions accepted
None new in this round.

### Follow-ups
- Rewrap the few prose lines in `docs/manual/f05-tickets.md` and `src/hscaffold/module/ticket/README.md` that the fix pushed past the paragraph width. No check fails on this.
