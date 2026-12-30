## Review: T9.53, round 2 (confirm fixes)

**Verdict:** approve. The last open part of the previous blocking finding is fixed, and the fix adds no blocking defect.

### What changed in this round
- The orchestrator README's section "The scratch folder of a run" now matches the code. Each agent run has its own `<task id>-<uuid hex>` folder inside the shared `<worktree>.tmp`. `ScratchFolder.remove()` deletes only what its own `create()` made, and the shared folder only when it is empty. `DoneTree` empties `<tree>.tmp` itself through `_empty_scratch()`, including what a killed run left.
- "Where a run takes its slot" now says `AgentRun.close()` removes the run's own folder, and the shared folder only when it is empty and this run made it.
- The evidence files were refreshed by a new `checks.py` run, merged onto origin/develop `d9b0487ce9e9`. mypy finds no issues and pytest passes.

### Acceptance criteria
Not checked again in this round, which only confirms fixes. The round 1 results stand. The fix touches only the README and `tests-evidences/` (`mypy.txt`, `pytest.txt`, `onto-develop.txt`, `ruff-format.txt`, `verdict.json`).

### What to look at first
- `src/hscaffold/engine/orchestrator/README.md`, lines 583 to 597. I read each claim against `run/scratch/scratch.py` (`_make`, `_remove_folder`, `_remove_shared`, `remove`), `run/agent/agent.py` (line 96 and `close()` at line 439) and `module/ticket/done/check/tree/tree.py` (`_empty_scratch()` and `remove()`). All of them hold.
- The same README, lines 609 to 612. A stale copy of the old text survived the edit: it starts mid-sentence and repeats lines 605 to 608. It makes no false claim, so it is a follow-up, but it is a one-minute fix before the merge.

### Assumptions accepted
None were reported in this round.

### Follow-ups
- README lines 609 to 612: delete the leftover fragment.
- README line 593: say that a shared folder whose creator closed first is left in place even after the other runs empty it. Only the run that made it calls `os.rmdir` on it.