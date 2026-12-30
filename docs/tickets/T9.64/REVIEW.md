## Review: T9.64, round 2 (confirm fixes)

**Verdict:** approve. Round 1 had one blocking finding and it is fixed. The fix adds no new blocking defect.

### What changed in this round
- The `module/spec` README now describes the sixth structural check, `releases` (SpecReleaseCheck). Its row says what the check refuses: each refused row of the releases page, checked against the roadmap IDs, `release.artefacts` and the local tags, and a page with no releases table, at line 1. It also says every message ends "The page defines no release until it is fixed.", and that without a releases page the check finds nothing and reads neither Git nor the roadmap.
- The `ids` row now states the exemption from the file-name ID rule: the releases page and the pages directly in `00-vision/roadmap/phases/`. Pages in a sub-folder of the phases folder are still refused.
- K14 now owns the README (an addition to PLAN.md files, recorded in the PROGRESS events).

### Acceptance criteria
No acceptance criterion changed in this round. Round 1 accepted the delivery of every criterion. The refreshed evidence in `docs/tickets/T9.64/tests-evidences/` (pytest, mypy, ruff, onto-develop, verdict.json) shows the checks passing with the README included.

### What to look at first
- `src/hscaffold/module/spec/README.md`, the `ids` and `releases` rows of the checks table. They match `src/hscaffold/module/spec/check/structure/reference/id.py` (the exemption at line 75), `src/hscaffold/module/spec/check/structure/release/release.py` and `src/hscaffold/module/board/release/definition/check/check.py` (`findings`, `NO_TABLE`, `UNTIL_FIXED`).
- Nothing in this round touches identity, permissions or data isolation. The check reads only the local page, the roadmap and the local tags, never the Git host.

### Assumptions accepted
None were reported in this round.

### Follow-ups
None.