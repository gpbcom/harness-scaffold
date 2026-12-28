# 🎫 T5.27: Parity with the bootstrap harness

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Gives a developer one checklist of everything the bootstrap harness does: 36 ticket rules, 14 commands and 38 scripts and workflows, 88 rows in all.
- Says for each row whether the engine carries it (39 rows) or still lacks it (49 rows). No row is dropped.
- Proves each row with a test that runs on a small temporary project. A lacking feature has a strict expected failure, so the suite stays green today.
- Holds the removal of the bootstrap while any row fails or the checklist has a gap, and names each held row.
- Builds no missing engine feature and changes no engine source code.

## 🏗️ How it works

1. **The checklist page:** one Markdown table holds a row per item with its source, engine feature, test file, test, state, why and decision, in [`docs/technical/parity.md:54-143`](../../../docs/technical/parity.md#L54-L143). The failing rows are then listed in prose, in [`docs/technical/parity.md:145-197`](../../../docs/technical/parity.md#L145-L197).
2. **The inventory:** the bootstrap is read as it is on disk, in [`tests/e2e/parity/inventory/inventory.py:102`](../../../tests/e2e/parity/inventory/inventory.py#L102). The rules come from the rule pages ([`tests/e2e/parity/inventory/inventory.py:48`](../../../tests/e2e/parity/inventory/inventory.py#L48)), the commands from the command list ([`tests/e2e/parity/inventory/inventory.py:58`](../../../tests/e2e/parity/inventory/inventory.py#L58)), and the scripts from every Python file with a main block at column 0 plus every workflow ([`tests/e2e/parity/inventory/inventory.py:85`](../../../tests/e2e/parity/inventory/inventory.py#L85)).
3. **The reader:** the first table with the expected header, outside fenced blocks, is found ([`tests/e2e/parity/checklist/checklist.py:58`](../../../tests/e2e/parity/checklist/checklist.py#L58)). Each row is validated ([`tests/e2e/parity/checklist/checklist.py:86`](../../../tests/e2e/parity/checklist/checklist.py#L86)), and a repeated item is refused ([`tests/e2e/parity/checklist/checklist.py:128`](../../../tests/e2e/parity/checklist/checklist.py#L128)). A malformed row raises an error that names its line, so it is never skipped silently.
4. **The comparison:** items with no row ([`tests/e2e/parity/check/check.py:78`](../../../tests/e2e/parity/check/check.py#L78)), rows with no item ([`tests/e2e/parity/check/check.py:87`](../../../tests/e2e/parity/check/check.py#L87)), rows with no test ([`tests/e2e/parity/check/check.py:96`](../../../tests/e2e/parity/check/check.py#L96)), dropped rows with no why or decision ([`tests/e2e/parity/check/check.py:104`](../../../tests/e2e/parity/check/check.py#L104)) and failing rows ([`tests/e2e/parity/check/check.py:112`](../../../tests/e2e/parity/check/check.py#L112)) are each listed.
5. **The test lookup:** a row's test file is parsed, never imported, and must hold the named class with the named function, in [`tests/e2e/parity/check/check.py:52`](../../../tests/e2e/parity/check/check.py#L52).
6. **The verdict:** the five lists make one result ([`tests/e2e/parity/check/check.py:120`](../../../tests/e2e/parity/check/check.py#L120)). The removal is held when any list has an entry ([`tests/e2e/parity/check/verdict.py:32`](../../../tests/e2e/parity/check/verdict.py#L32)), and each entry is worded on its own line ([`tests/e2e/parity/check/verdict.py:41`](../../../tests/e2e/parity/check/verdict.py#L41)).
7. **The check on this repository:** the real page must have no missing, stale, untested or undecided row ([`tests/e2e/parity/check/test_repository.py:65-71`](../../../tests/e2e/parity/check/test_repository.py#L65-L71)). Failing rows are allowed, but each must name a test marked as a strict expected failure ([`tests/e2e/parity/check/test_repository.py:73-80`](../../../tests/e2e/parity/check/test_repository.py#L73-L80)), and no carried row may name one ([`tests/e2e/parity/check/test_repository.py:82-89`](../../../tests/e2e/parity/check/test_repository.py#L82-L89)).
8. **The forcing step:** once the engine does a failing feature, its test passes unexpectedly, strict mode turns that into a failure, and the row has to move to carried, as [`docs/technical/parity.md:33-37`](../../../docs/technical/parity.md#L33-L37) says.

```mermaid
flowchart LR
    B[Bootstrap on disk] --> I[BootstrapInventory]
    P[Checklist page] --> R[ParityChecklist]
    I --> C[ParityCheck]
    R --> C
    T[Test files] --> C
    C --> V[CheckVerdict]
    V -->|any entry| H[Removal held, each row named]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`docs/technical/README.md`](../../../docs/technical/README.md) | Modified | [41](../../../docs/technical/README.md#L41), [83](../../../docs/technical/README.md#L83), [107](../../../docs/technical/README.md#L107), [150](../../../docs/technical/README.md#L150), [178-179](../../../docs/technical/README.md#L178) | +6 | −0 |
| [`docs/technical/index.md`](../../../docs/technical/index.md) | Modified | [11](../../../docs/technical/index.md#L11) | +1 | −0 |
| [`docs/technical/parity.md`](../../../docs/technical/parity.md) | Added | [1-197](../../../docs/technical/parity.md#L1) | +197 | −0 |
| [`mkdocs.yml`](../../../mkdocs.yml) | Modified | [59](../../../mkdocs.yml#L59) | +1 | −0 |
| [`tests/e2e/README.md`](../../../tests/e2e/README.md) | Modified | [16-17](../../../tests/e2e/README.md#L16), [32-33](../../../tests/e2e/README.md#L32), [196-230](../../../tests/e2e/README.md#L196), [364-388](../../../tests/e2e/README.md#L364), [431-443](../../../tests/e2e/README.md#L431), [469](../../../tests/e2e/README.md#L469), [500-511](../../../tests/e2e/README.md#L500), [516](../../../tests/e2e/README.md#L516) | +91 | −1 |
| [`tests/e2e/parity/check/check.py`](../../../tests/e2e/parity/check/check.py) | Added | [1-132](../../../tests/e2e/parity/check/check.py#L1) | +132 | −0 |
| [`tests/e2e/parity/check/conftest.py`](../../../tests/e2e/parity/check/conftest.py) | Added | [1-73](../../../tests/e2e/parity/check/conftest.py#L1) | +73 | −0 |
| [`tests/e2e/parity/check/test_check.py`](../../../tests/e2e/parity/check/test_check.py) | Added | [1-161](../../../tests/e2e/parity/check/test_check.py#L1) | +161 | −0 |
| [`tests/e2e/parity/check/test_hold.py`](../../../tests/e2e/parity/check/test_hold.py) | Added | [1-59](../../../tests/e2e/parity/check/test_hold.py#L1) | +59 | −0 |
| [`tests/e2e/parity/check/test_repository.py`](../../../tests/e2e/parity/check/test_repository.py) | Added | [1-96](../../../tests/e2e/parity/check/test_repository.py#L1) | +96 | −0 |
| [`tests/e2e/parity/check/verdict.py`](../../../tests/e2e/parity/check/verdict.py) | Added | [1-59](../../../tests/e2e/parity/check/verdict.py#L1) | +59 | −0 |
| [`tests/e2e/parity/checklist/checklist.py`](../../../tests/e2e/parity/checklist/checklist.py) | Added | [1-149](../../../tests/e2e/parity/checklist/checklist.py#L1) | +149 | −0 |
| [`tests/e2e/parity/checklist/row.py`](../../../tests/e2e/parity/checklist/row.py) | Added | [1-30](../../../tests/e2e/parity/checklist/row.py#L1) | +30 | −0 |
| [`tests/e2e/parity/checklist/test_checklist.py`](../../../tests/e2e/parity/checklist/test_checklist.py) | Added | [1-126](../../../tests/e2e/parity/checklist/test_checklist.py#L1) | +126 | −0 |
| [`tests/e2e/parity/doc/conftest.py`](../../../tests/e2e/parity/doc/conftest.py) | Added | [1-169](../../../tests/e2e/parity/doc/conftest.py#L1) | +169 | −0 |
| [`tests/e2e/parity/doc/test_icon.py`](../../../tests/e2e/parity/doc/test_icon.py) | Added | [1-67](../../../tests/e2e/parity/doc/test_icon.py#L1) | +67 | −0 |
| [`tests/e2e/parity/doc/test_readme.py`](../../../tests/e2e/parity/doc/test_readme.py) | Added | [1-76](../../../tests/e2e/parity/doc/test_readme.py#L1) | +76 | −0 |
| [`tests/e2e/parity/git/conftest.py`](../../../tests/e2e/parity/git/conftest.py) | Added | [1-167](../../../tests/e2e/parity/git/conftest.py#L1) | +167 | −0 |
| [`tests/e2e/parity/git/test_board.py`](../../../tests/e2e/parity/git/test_board.py) | Added | [1-97](../../../tests/e2e/parity/git/test_board.py#L1) | +97 | −0 |
| [`tests/e2e/parity/git/test_branch.py`](../../../tests/e2e/parity/git/test_branch.py) | Added | [1-171](../../../tests/e2e/parity/git/test_branch.py#L1) | +171 | −0 |
| [`tests/e2e/parity/git/test_flow.py`](../../../tests/e2e/parity/git/test_flow.py) | Added | [1-112](../../../tests/e2e/parity/git/test_flow.py#L1) | +112 | −0 |
| [`tests/e2e/parity/git/test_publish.py`](../../../tests/e2e/parity/git/test_publish.py) | Added | [1-111](../../../tests/e2e/parity/git/test_publish.py#L1) | +111 | −0 |
| [`tests/e2e/parity/git/test_release.py`](../../../tests/e2e/parity/git/test_release.py) | Added | [1-134](../../../tests/e2e/parity/git/test_release.py#L1) | +134 | −0 |
| [`tests/e2e/parity/hook/conftest.py`](../../../tests/e2e/parity/hook/conftest.py) | Added | [1-64](../../../tests/e2e/parity/hook/conftest.py#L1) | +64 | −0 |
| [`tests/e2e/parity/hook/test_convention.py`](../../../tests/e2e/parity/hook/test_convention.py) | Added | [1-115](../../../tests/e2e/parity/hook/test_convention.py#L1) | +115 | −0 |
| [`tests/e2e/parity/hook/test_enforcer.py`](../../../tests/e2e/parity/hook/test_enforcer.py) | Added | [1-103](../../../tests/e2e/parity/hook/test_enforcer.py#L1) | +103 | −0 |
| [`tests/e2e/parity/hook/test_hook.py`](../../../tests/e2e/parity/hook/test_hook.py) | Added | [1-139](../../../tests/e2e/parity/hook/test_hook.py#L1) | +139 | −0 |
| [`tests/e2e/parity/hook/test_skill.py`](../../../tests/e2e/parity/hook/test_skill.py) | Added | [1-51](../../../tests/e2e/parity/hook/test_skill.py#L1) | +51 | −0 |
| [`tests/e2e/parity/inventory/inventory.py`](../../../tests/e2e/parity/inventory/inventory.py) | Added | [1-108](../../../tests/e2e/parity/inventory/inventory.py#L1) | +108 | −0 |
| [`tests/e2e/parity/inventory/item.py`](../../../tests/e2e/parity/inventory/item.py) | Added | [1-16](../../../tests/e2e/parity/inventory/item.py#L1) | +16 | −0 |
| [`tests/e2e/parity/inventory/test_inventory.py`](../../../tests/e2e/parity/inventory/test_inventory.py) | Added | [1-116](../../../tests/e2e/parity/inventory/test_inventory.py#L1) | +116 | −0 |
| [`tests/e2e/parity/plan/conftest.py`](../../../tests/e2e/parity/plan/conftest.py) | Added | [1-170](../../../tests/e2e/parity/plan/conftest.py#L1) | +170 | −0 |
| [`tests/e2e/parity/plan/test_approval.py`](../../../tests/e2e/parity/plan/test_approval.py) | Added | [1-140](../../../tests/e2e/parity/plan/test_approval.py#L1) | +140 | −0 |
| [`tests/e2e/parity/plan/test_graph.py`](../../../tests/e2e/parity/plan/test_graph.py) | Added | [1-105](../../../tests/e2e/parity/plan/test_graph.py#L1) | +105 | −0 |
| [`tests/e2e/parity/plan/test_opening.py`](../../../tests/e2e/parity/plan/test_opening.py) | Added | [1-131](../../../tests/e2e/parity/plan/test_opening.py#L1) | +131 | −0 |
| [`tests/e2e/parity/progress/conftest.py`](../../../tests/e2e/parity/progress/conftest.py) | Added | [1-105](../../../tests/e2e/parity/progress/conftest.py#L1) | +105 | −0 |
| [`tests/e2e/parity/progress/test_efficiency.py`](../../../tests/e2e/parity/progress/test_efficiency.py) | Added | [1-126](../../../tests/e2e/parity/progress/test_efficiency.py#L1) | +126 | −0 |
| [`tests/e2e/parity/progress/test_report.py`](../../../tests/e2e/parity/progress/test_report.py) | Added | [1-127](../../../tests/e2e/parity/progress/test_report.py#L1) | +127 | −0 |
| [`tests/e2e/parity/progress/test_throttle.py`](../../../tests/e2e/parity/progress/test_throttle.py) | Added | [1-125](../../../tests/e2e/parity/progress/test_throttle.py#L1) | +125 | −0 |
| [`tests/e2e/parity/progress/test_timing.py`](../../../tests/e2e/parity/progress/test_timing.py) | Added | [1-125](../../../tests/e2e/parity/progress/test_timing.py#L1) | +125 | −0 |
| [`tests/e2e/parity/review/conftest.py`](../../../tests/e2e/parity/review/conftest.py) | Added | [1-55](../../../tests/e2e/parity/review/conftest.py#L1) | +55 | −0 |
| [`tests/e2e/parity/review/test_done.py`](../../../tests/e2e/parity/review/test_done.py) | Added | [1-147](../../../tests/e2e/parity/review/test_done.py#L1) | +147 | −0 |
| [`tests/e2e/parity/review/test_push.py`](../../../tests/e2e/parity/review/test_push.py) | Added | [1-106](../../../tests/e2e/parity/review/test_push.py#L1) | +106 | −0 |
| [`tests/e2e/parity/review/test_review.py`](../../../tests/e2e/parity/review/test_review.py) | Added | [1-120](../../../tests/e2e/parity/review/test_review.py#L1) | +120 | −0 |
| [`tests/e2e/parity/run/conftest.py`](../../../tests/e2e/parity/run/conftest.py) | Added | [1-29](../../../tests/e2e/parity/run/conftest.py#L1) | +29 | −0 |
| [`tests/e2e/parity/run/test_fix.py`](../../../tests/e2e/parity/run/test_fix.py) | Added | [1-131](../../../tests/e2e/parity/run/test_fix.py#L1) | +131 | −0 |
| [`tests/e2e/parity/run/test_wave.py`](../../../tests/e2e/parity/run/test_wave.py) | Added | [1-221](../../../tests/e2e/parity/run/test_wave.py#L1) | +221 | −0 |
| [`tests/e2e/parity/run/test_worktree.py`](../../../tests/e2e/parity/run/test_worktree.py) | Added | [1-176](../../../tests/e2e/parity/run/test_worktree.py#L1) | +176 | −0 |
| [`tests/e2e/parity/start/conftest.py`](../../../tests/e2e/parity/start/conftest.py) | Added | [1-111](../../../tests/e2e/parity/start/conftest.py#L1) | +111 | −0 |
| [`tests/e2e/parity/start/test_assignee.py`](../../../tests/e2e/parity/start/test_assignee.py) | Added | [1-142](../../../tests/e2e/parity/start/test_assignee.py#L1) | +142 | −0 |
| [`tests/e2e/parity/start/test_group.py`](../../../tests/e2e/parity/start/test_group.py) | Added | [1-117](../../../tests/e2e/parity/start/test_group.py#L1) | +117 | −0 |
| [`tests/e2e/parity/start/test_rule.py`](../../../tests/e2e/parity/start/test_rule.py) | Added | [1-222](../../../tests/e2e/parity/start/test_rule.py#L1) | +222 | −0 |
| [`tests/e2e/parity/team/conftest.py`](../../../tests/e2e/parity/team/conftest.py) | Added | [1-83](../../../tests/e2e/parity/team/conftest.py#L1) | +83 | −0 |
| [`tests/e2e/parity/team/test_repair.py`](../../../tests/e2e/parity/team/test_repair.py) | Added | [1-125](../../../tests/e2e/parity/team/test_repair.py#L1) | +125 | −0 |
| [`tests/e2e/parity/team/test_role.py`](../../../tests/e2e/parity/team/test_role.py) | Added | [1-102](../../../tests/e2e/parity/team/test_role.py#L1) | +102 | −0 |
| [`tests/e2e/parity/team/test_screen.py`](../../../tests/e2e/parity/team/test_screen.py) | Added | [1-113](../../../tests/e2e/parity/team/test_screen.py#L1) | +113 | −0 |
| [`tests/e2e/parity/team/test_worker.py`](../../../tests/e2e/parity/team/test_worker.py) | Added | [1-202](../../../tests/e2e/parity/team/test_worker.py#L1) | +202 | −0 |
| [`tests/layout/documentation/test_site.py`](../../../tests/layout/documentation/test_site.py) | Modified | [38](../../../tests/layout/documentation/test_site.py#L38) | +1 | −0 |
| **58 files** | | | **+6354** | **−1** |
<!-- /changes -->

- [`docs/technical/parity.md`](../../../docs/technical/parity.md): the new checklist page. It describes the three sources ([`docs/technical/parity.md:10-19`](../../../docs/technical/parity.md#L10-L19)), how the removal is held ([`docs/technical/parity.md:33-47`](../../../docs/technical/parity.md#L33-L47)), the table ([`docs/technical/parity.md:54-143`](../../../docs/technical/parity.md#L54-L143)) and the failing rows ([`docs/technical/parity.md:145-197`](../../../docs/technical/parity.md#L145-L197)).
- [`docs/technical/README.md`](../../../docs/technical/README.md), [`docs/technical/index.md`](../../../docs/technical/index.md) and [`mkdocs.yml`](../../../mkdocs.yml): list the new page in the folder README, the index and the site navigation.
- [`tests/layout/documentation/test_site.py`](../../../tests/layout/documentation/test_site.py): adds the page to the technical pages the site test expects. The plan was changed for this during the run, as [PROGRESS.md](PROGRESS.md) records.
- [`tests/e2e/README.md`](../../../tests/e2e/README.md): describes the parity suite, how the criteria of the ticket are checked, the check, the failing rows, the folders and the commands.
- The checker: [`tests/e2e/parity/check/check.py`](../../../tests/e2e/parity/check/check.py) and [`tests/e2e/parity/check/verdict.py`](../../../tests/e2e/parity/check/verdict.py) compare and word the findings; [`tests/e2e/parity/checklist/checklist.py`](../../../tests/e2e/parity/checklist/checklist.py) and [`tests/e2e/parity/checklist/row.py`](../../../tests/e2e/parity/checklist/row.py) read the page; [`tests/e2e/parity/inventory/inventory.py`](../../../tests/e2e/parity/inventory/inventory.py) and [`tests/e2e/parity/inventory/item.py`](../../../tests/e2e/parity/inventory/item.py) read the bootstrap. All of it is test code.
- Tests of the checker: [`tests/e2e/parity/check/conftest.py`](../../../tests/e2e/parity/check/conftest.py), [`tests/e2e/parity/check/test_check.py`](../../../tests/e2e/parity/check/test_check.py), [`tests/e2e/parity/check/test_hold.py`](../../../tests/e2e/parity/check/test_hold.py), [`tests/e2e/parity/check/test_repository.py`](../../../tests/e2e/parity/check/test_repository.py), [`tests/e2e/parity/checklist/test_checklist.py`](../../../tests/e2e/parity/checklist/test_checklist.py), [`tests/e2e/parity/inventory/test_inventory.py`](../../../tests/e2e/parity/inventory/test_inventory.py) cover the reader, the inventory, the five findings, the hold, the real page and the read-only guarantee.
- Opening and planning rows: [`tests/e2e/parity/plan/conftest.py`](../../../tests/e2e/parity/plan/conftest.py), [`tests/e2e/parity/plan/test_opening.py`](../../../tests/e2e/parity/plan/test_opening.py), [`tests/e2e/parity/plan/test_graph.py`](../../../tests/e2e/parity/plan/test_graph.py), [`tests/e2e/parity/plan/test_approval.py`](../../../tests/e2e/parity/plan/test_approval.py).
- Run rows (waves, worktrees, fixes): [`tests/e2e/parity/run/conftest.py`](../../../tests/e2e/parity/run/conftest.py), [`tests/e2e/parity/run/test_wave.py`](../../../tests/e2e/parity/run/test_wave.py), [`tests/e2e/parity/run/test_worktree.py`](../../../tests/e2e/parity/run/test_worktree.py), [`tests/e2e/parity/run/test_fix.py`](../../../tests/e2e/parity/run/test_fix.py).
- Done, review and push rows: [`tests/e2e/parity/review/conftest.py`](../../../tests/e2e/parity/review/conftest.py), [`tests/e2e/parity/review/test_done.py`](../../../tests/e2e/parity/review/test_done.py), [`tests/e2e/parity/review/test_review.py`](../../../tests/e2e/parity/review/test_review.py), [`tests/e2e/parity/review/test_push.py`](../../../tests/e2e/parity/review/test_push.py).
- Start rule, group and assignee rows: [`tests/e2e/parity/start/conftest.py`](../../../tests/e2e/parity/start/conftest.py), [`tests/e2e/parity/start/test_rule.py`](../../../tests/e2e/parity/start/test_rule.py), [`tests/e2e/parity/start/test_group.py`](../../../tests/e2e/parity/start/test_group.py), [`tests/e2e/parity/start/test_assignee.py`](../../../tests/e2e/parity/start/test_assignee.py).
- Progress, timing, throttle and efficiency rows: [`tests/e2e/parity/progress/conftest.py`](../../../tests/e2e/parity/progress/conftest.py), [`tests/e2e/parity/progress/test_report.py`](../../../tests/e2e/parity/progress/test_report.py), [`tests/e2e/parity/progress/test_timing.py`](../../../tests/e2e/parity/progress/test_timing.py), [`tests/e2e/parity/progress/test_throttle.py`](../../../tests/e2e/parity/progress/test_throttle.py), [`tests/e2e/parity/progress/test_efficiency.py`](../../../tests/e2e/parity/progress/test_efficiency.py).
- Git flow, branch, board, publication and release rows: [`tests/e2e/parity/git/conftest.py`](../../../tests/e2e/parity/git/conftest.py), [`tests/e2e/parity/git/test_flow.py`](../../../tests/e2e/parity/git/test_flow.py), [`tests/e2e/parity/git/test_branch.py`](../../../tests/e2e/parity/git/test_branch.py), [`tests/e2e/parity/git/test_board.py`](../../../tests/e2e/parity/git/test_board.py), [`tests/e2e/parity/git/test_publish.py`](../../../tests/e2e/parity/git/test_publish.py), [`tests/e2e/parity/git/test_release.py`](../../../tests/e2e/parity/git/test_release.py).
- Hook, enforcer, skill and convention rows: [`tests/e2e/parity/hook/conftest.py`](../../../tests/e2e/parity/hook/conftest.py), [`tests/e2e/parity/hook/test_hook.py`](../../../tests/e2e/parity/hook/test_hook.py), [`tests/e2e/parity/hook/test_enforcer.py`](../../../tests/e2e/parity/hook/test_enforcer.py), [`tests/e2e/parity/hook/test_skill.py`](../../../tests/e2e/parity/hook/test_skill.py), [`tests/e2e/parity/hook/test_convention.py`](../../../tests/e2e/parity/hook/test_convention.py).
- Role, worker, repair and screen rows: [`tests/e2e/parity/team/conftest.py`](../../../tests/e2e/parity/team/conftest.py), [`tests/e2e/parity/team/test_role.py`](../../../tests/e2e/parity/team/test_role.py), [`tests/e2e/parity/team/test_worker.py`](../../../tests/e2e/parity/team/test_worker.py), [`tests/e2e/parity/team/test_repair.py`](../../../tests/e2e/parity/team/test_repair.py), [`tests/e2e/parity/team/test_screen.py`](../../../tests/e2e/parity/team/test_screen.py).
- Document rows: [`tests/e2e/parity/doc/conftest.py`](../../../tests/e2e/parity/doc/conftest.py), [`tests/e2e/parity/doc/test_icon.py`](../../../tests/e2e/parity/doc/test_icon.py), [`tests/e2e/parity/doc/test_readme.py`](../../../tests/e2e/parity/doc/test_readme.py).

## 🧪 How to test it

```bash
uv run pytest tests/e2e/parity -n 2
```

Runs the checker's tests and every row's test. The lacking features show as expected failures.

```bash
uv run pytest tests/e2e/parity/check -n 2
```

Runs the check on sample projects and on the real checklist page.

```bash
uv run pytest tests/layout/documentation/test_site.py -n 2
```

Checks that the site lists the new page.

## 🧾 Evidence

The runs below were made on the ticket's own files on one machine. They hold no result from the Windows and macOS runners of the CI matrix.

- [Verdict](tests-evidences/verdict.json): passed. The structure check with open tickets was skipped, since no other ticket was open.
- [Onto develop](tests-evidences/onto-develop.txt): the checks ran on a commit that holds the development branch.
- [Ruff check](tests-evidences/ruff-check.txt): all checks passed.
- [Ruff format](tests-evidences/ruff-format.txt): 53 files already formatted.
- [Mypy](tests-evidences/mypy.txt): no issues in 7042 source files.
- [Pytest](tests-evidences/pytest.txt): 43654 passed, 59 skipped and 73 expected failures, for the whole suite without the bootstrap's own tests.
- [Ticket refs](tests-evidences/ticket-refs.txt) and [plan view](tests-evidences/plan-view.txt): passed.
- [Review findings](tests-evidences/review-findings.json): the two blocking findings of the full review, both fixed and confirmed in [REVIEW.md](REVIEW.md).

## 🧐 Assumptions accepted

- All the assumptions of [TICKET.md](TICKET.md), accepted in round 1: the three sources of items, no row dropped without a decision, no feature built, the held verdict as the removal gate, and the smallest sample project each test needs.
- A row is failing when any test of its item is an expected failure: accepted as the stricter choice, with a follow-up to check it.
- The layout, wording and table choices of the page and the README, and the type narrowings in the review and start tests: accepted. Mypy now passes.
- Limiting the Engine feature column to classes of the engine layer was rejected in round 1. The column now names the class each carried row's test runs, in any layer.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`docs/technical/parity.md:51-52`](../../../docs/technical/parity.md#L51-L52) | Add one sentence on what the Engine feature column holds: a source class for a carried row, prose for a failing row. |
| [`docs/technical/parity.md:37`](../../../docs/technical/parity.md#L37) | Wrap the very long line at 120 characters. |
| [`tests/e2e/README.md:207-217`](../../../tests/e2e/README.md#L207-L217) | The links to the check folder leave out the parity folder. Fix them. |
| [`docs/technical/parity.md:46-47`](../../../docs/technical/parity.md#L46-L47) | Add a check for the claim that a row is never carried while one of its tests fails, or reword it. |
| [`tests/e2e/parity/hook/test_convention.py:110-115`](../../../tests/e2e/parity/hook/test_convention.py#L110-L115) | The expected failure for the rewrite command only tests that a command exists. Assert what it does before its row becomes carried. |
| [`tests/e2e/parity/hook/test_enforcer.py:98-103`](../../../tests/e2e/parity/hook/test_enforcer.py#L98-L103) | The same for the lessons command. |
