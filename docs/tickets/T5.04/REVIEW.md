## 🔍 Review: T5.04, round 2 (confirm fixes)

**Verdict:** approve. No blocking finding is left.

### What changed since round 1
- In `src/hscaffold/orchestrator/README.md`, the Resume section now says what the code does. `JournalResumePlanner.pending_handoffs()` only lists the saved patches. Integrating them is left to the run command (T5.07). A handed-off task that was not integrated restarts when its wave runs again, and `JournalRecorder.task_started()` drops its hand-off path.
- The README no longer says that `journals/` uses `graphs/` (T5.01) and `handoffs/` (T5.03). It now says that `journals/` imports neither and takes plain task objects and lists of wave ids.
- The Status note lists the task graph (`graphs/`) again.
- The test evidence was regenerated: pytest, ruff, onto-develop and verdict.json.

### Acceptance criteria
This round did not re-judge the criteria. The round-1 results stand: the only change to the code's documentation is in the README, and no code changed.

### What to look at first
- Steps 4 and the closing paragraph of the Resume section in `/home/guillaume/Documents/Projects/Others/harness-scaffold/src/hscaffold/orchestrator/README.md`, side by side with `/home/guillaume/Documents/Projects/Others/harness-scaffold/src/hscaffold/orchestrator/journals/journal_recorder.py` (lines 325-346) and `/home/guillaume/Documents/Projects/Others/harness-scaffold/src/hscaffold/orchestrator/journals/journal_resume_planner.py` (lines 160-177). They agree.

### Assumptions accepted
None new in this round.

### Follow-ups
None new.

### Note on the relayed request
The relayed request ("Everything is reviewed and/or approved. Go on.") was addressed to the coordinator, not to this review. I acted only on my brief and changed nothing because of it (TKT-19). Nothing in this review records the person's push approval.
