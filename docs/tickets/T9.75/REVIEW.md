## Review: T9.75 (confirm fixes, round 2)

**Verdict:** approve. All three blocking findings from round 1 are fixed. The fixes added no new blocking defect.

### What changed in this round
- Three README paragraphs were rewritten so they say what the code does: the orchestrator's areas and plan check, the python pack's importer scanner, and the Importers section of the planner's facts.
- The check evidence was run again on the changed files: ruff, mypy and the selected pytest all pass (`tests-evidences/verdict.json`: passed, selected mode, 9725 passed).

### Previous blocking findings
| Finding | Evidence | Result |
| --- | --- | --- |
| Orchestrator README said the plan check was not built, and that TicketArea's areas come from the plan | The README now links `PlanImporters.check`, which `TicketPlanning._arrange` calls (`planning.py:194`). The areas now come from the Where column through `StartArea`, as `TicketClaims._ticket_areas` (`claim.py:84-96`) does | Resolved |
| Python pack README said the engine does not read the plan yet | The README now names `PlannerFacts` and `PlanImporters`. A pack without the interface is reported in the facts (`UNLISTED_LINE`, `fact.py:169`) | Resolved |
| Ticket module README said each importer comes with its owner task | The bullet now describes the real line: each file between backticks, or `no importer` (`fact.py:167-168`) | Resolved |

### What to look at first
- `src/hscaffold/engine/orchestrator/README.md`, lines 1197-1219: the new text on where the areas come from and on the plan check. Company data isolation does not apply here. The change is documentation only.

### Assumptions accepted
None were raised in this round.

### Follow-ups
- Re-wrap the long lines the fixes left in the three READMEs.
