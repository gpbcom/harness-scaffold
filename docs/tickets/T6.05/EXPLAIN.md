# 🎫 T6.05: Branch verdicts and prune

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `hscaffold board branches` gives every branch, local and on the host, one verdict (keep, merged, abandoned or live) against the development branch, and prints the table.
- `hscaffold board prune` deletes the merged and abandoned branches, locally and on the host, only after it has written and verified a backup bundle that restores them, with the uncommitted work of their worktrees.
- `--dry-run` writes and deletes nothing, `--rebase-live` rebases the live local branches afterwards without pushing, and `--force` widens nothing: the main and development branches are always refused.
- A repository with no development branch is judged against the main branch, and a shallow clone works: a branch that cannot be compared is live.

## 🏗️ How it works

1. **Command:** `hscaffold` registers the `board` group in [`src/hscaffold/command/hscaffold.py:115`](../../../src/hscaffold/command/hscaffold.py#L115). [`src/hscaffold/command/board/branches.py:70`](../../../src/hscaffold/command/board/branches.py#L70) and [`:80`](../../../src/hscaffold/command/board/branches.py#L80) hold no logic: they run `BranchListing` or `BranchPrune` through `asyncio.run`.
2. **Configuration:** `BoardFlow.harness()` loads `harness.yaml` and refuses a missing file or a board module that is off, in [`src/hscaffold/module/board/flow.py:53`](../../../src/hscaffold/module/board/flow.py#L53).
3. **Survey:** `BranchSurvey.survey` checks the repository, fetches the remote and asks the host for its branches, in [`src/hscaffold/module/board/branch/survey/survey.py:180`](../../../src/hscaffold/module/board/branch/survey/survey.py#L180). When the fetch fails, the host raises or it degrades, only the local branches are judged and a note says so ([`survey.py:127`](../../../src/hscaffold/module/board/branch/survey/survey.py#L127)).
4. **Base:** `_base` prefers the remote's development branch, then the local one, then the main branch, and raises `SEBranchBaseMissing` when none exists, in [`survey.py:80`](../../../src/hscaffold/module/board/branch/survey/survey.py#L80). The done tickets are the ticket IDs that start a subject of the base ([`src/hscaffold/module/board/branch/ticket/ticket.py:62`](../../../src/hscaffold/module/board/branch/ticket/ticket.py#L62)).
5. **Git reads:** every read and delete goes through `BranchRepository`, the only class that calls Git on branches, in [`src/hscaffold/module/board/branch/repository/repository.py:15`](../../../src/hscaffold/module/board/branch/repository/repository.py#L15). `own_subjects` takes the commits `git cherry` marks with `+`, then the branch's own merge commits ([`repository.py:235`](../../../src/hscaffold/module/board/branch/repository/repository.py#L235)).
6. **Verdict:** `BranchJudge.judge` applies a fixed order, in [`src/hscaffold/module/board/branch/judge/judge.py:173`](../../../src/hscaffold/module/board/branch/judge/judge.py#L173): protected, in use, ticket not done, then each reference ([`judge.py:144`](../../../src/hscaffold/module/board/branch/judge/judge.py#L144)): not comparable, ancestor, integrated, superseded, own commits. When the local and the host copies differ, the verdict that keeps most wins (live, then abandoned, then merged).
7. **Verdict model:** the action must fit the verdict (keep none, merged and abandoned delete, live rebase or none), checked in [`src/hscaffold/model/module/board/branch/verdict/verdict.py:253`](../../../src/hscaffold/model/module/board/branch/verdict/verdict.py#L253) against the table at [`verdict.py:52`](../../../src/hscaffold/model/module/board/branch/verdict/verdict.py#L52). `BranchReport` holds the sorted verdicts, with `doomed()` and `live()`.
8. **Listing:** `BranchListing.branches` prints the notes, then `BranchTable.show` prints one row per verdict ([`src/hscaffold/module/board/branch/listing/listing.py:52`](../../../src/hscaffold/module/board/branch/listing/listing.py#L52), [`src/hscaffold/module/board/branch/table/table.py:104`](../../../src/hscaffold/module/board/branch/table/table.py#L104)).
9. **Prune and backup:** `BranchPrune.prune` surveys, then calls `BranchBackup.write` before any deletion ([`src/hscaffold/module/board/branch/prune/prune.py:181`](../../../src/hscaffold/module/board/branch/prune/prune.py#L181)). `write` saves the uncommitted work of each worktree as a commit on an index of its own (`GIT_INDEX_FILE`) under `refs/hscaffold-backup/`, creates the bundle in `<common Git folder>/hscaffold/backups/`, verifies it, and removes the temporary references and indexes ([`src/hscaffold/module/board/branch/backup/backup.py:139`](../../../src/hscaffold/module/board/branch/backup/backup.py#L139), [`backup.py:92`](../../../src/hscaffold/module/board/branch/backup/backup.py#L92)). Any failure raises `SEBranchBackupFailed` and nothing is deleted.
10. **Deletion:** per branch, the host's copy first, then the worktree, the local branch and the tracking reference; a refusal keeps what is left and goes on, in [`prune.py:142`](../../../src/hscaffold/module/board/branch/prune/prune.py#L142). The bundle path and the restore command are printed with `write`, so they are never wrapped ([`prune.py:217-218`](../../../src/hscaffold/module/board/branch/prune/prune.py#L217-L218)).
11. **Rebase:** with `--rebase-live`, `BranchRebase.rebase` rebases each live local branch in its clean worktree, or in a temporary one, and aborts on a conflict, in [`src/hscaffold/module/board/branch/rebase/rebase.py:76`](../../../src/hscaffold/module/board/branch/rebase/rebase.py#L76) and [`rebase.py:108`](../../../src/hscaffold/module/board/branch/rebase/rebase.py#L108). Nothing is pushed.
12. **Git environment:** `GitCommand` takes extra variables that win over the process's, except `GIT_TERMINAL_PROMPT`, in [`src/hscaffold/core/git/command/command.py:84`](../../../src/hscaffold/core/git/command/command.py#L84).

```mermaid
flowchart LR
  C[command board] --> L[BranchListing]
  C --> P[BranchPrune]
  L --> S[BranchSurvey]
  P --> S
  S --> R[BranchRepository]
  S --> J[BranchJudge]
  P --> B[BranchBackup]
  P --> RB[BranchRebase]
  B --> R
  RB --> R
  R --> G[core/git]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/.graphify/graph.svg`](../../../src/hscaffold/.graphify/graph.svg) | Modified | 🔄 generated | +256668 | −247583 |
| [`src/hscaffold/README.md`](../../../src/hscaffold/README.md) | Modified | [19-21](../../../src/hscaffold/README.md#L19), [185](../../../src/hscaffold/README.md#L185) | +4 | −4 |
| [`src/hscaffold/command/.graphify/graph.svg`](../../../src/hscaffold/command/.graphify/graph.svg) | Modified | 🔄 generated | +4780 | −3948 |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [35-38](../../../src/hscaffold/command/README.md#L35), [64](../../../src/hscaffold/command/README.md#L64), [90-92](../../../src/hscaffold/command/README.md#L90), [195-201](../../../src/hscaffold/command/README.md#L195), [219](../../../src/hscaffold/command/README.md#L219), [230-231](../../../src/hscaffold/command/README.md#L230), [445-461](../../../src/hscaffold/command/README.md#L445), [479-480](../../../src/hscaffold/command/README.md#L479), [508-511](../../../src/hscaffold/command/README.md#L508), [567-569](../../../src/hscaffold/command/README.md#L567), [614-620](../../../src/hscaffold/command/README.md#L614), [687-690](../../../src/hscaffold/command/README.md#L687) | +55 | −5 |
| [`src/hscaffold/command/board/__init__.py`](../../../src/hscaffold/command/board/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/command/board/board.py`](../../../src/hscaffold/command/board/board.py) | Added | [1-59](../../../src/hscaffold/command/board/board.py#L1) | +59 | −0 |
| [`src/hscaffold/command/board/branches.py`](../../../src/hscaffold/command/board/branches.py) | Added | [1-97](../../../src/hscaffold/command/board/branches.py#L1) | +97 | −0 |
| [`src/hscaffold/command/hscaffold.py`](../../../src/hscaffold/command/hscaffold.py) | Modified | [12](../../../src/hscaffold/command/hscaffold.py#L12), [90-91](../../../src/hscaffold/command/hscaffold.py#L90), [115](../../../src/hscaffold/command/hscaffold.py#L115) | +4 | −1 |
| [`src/hscaffold/core/.graphify/graph.svg`](../../../src/hscaffold/core/.graphify/graph.svg) | Modified | 🔄 generated | +9835 | −9835 |
| [`src/hscaffold/core/git/command/command.py`](../../../src/hscaffold/core/git/command/command.py) | Modified | [25](../../../src/hscaffold/core/git/command/command.py#L25), [47](../../../src/hscaffold/core/git/command/command.py#L47), [57-58](../../../src/hscaffold/core/git/command/command.py#L57), [66](../../../src/hscaffold/core/git/command/command.py#L66), [81-82](../../../src/hscaffold/core/git/command/command.py#L81), [84](../../../src/hscaffold/core/git/command/command.py#L84), [113-119](../../../src/hscaffold/core/git/command/command.py#L113) | +15 | −3 |
| [`src/hscaffold/core/git/command/factory/factory.py`](../../../src/hscaffold/core/git/command/factory/factory.py) | Modified | [6](../../../src/hscaffold/core/git/command/factory/factory.py#L6), [21](../../../src/hscaffold/core/git/command/factory/factory.py#L21), [31](../../../src/hscaffold/core/git/command/factory/factory.py#L31), [41-42](../../../src/hscaffold/core/git/command/factory/factory.py#L41), [50](../../../src/hscaffold/core/git/command/factory/factory.py#L50), [64](../../../src/hscaffold/core/git/command/factory/factory.py#L64) | +7 | −2 |
| [`src/hscaffold/core/git/process/process.py`](../../../src/hscaffold/core/git/process/process.py) | Modified | [6](../../../src/hscaffold/core/git/process/process.py#L6), [58-60](../../../src/hscaffold/core/git/process/process.py#L58), [66](../../../src/hscaffold/core/git/process/process.py#L66), [74](../../../src/hscaffold/core/git/process/process.py#L74), [83](../../../src/hscaffold/core/git/process/process.py#L83), [89](../../../src/hscaffold/core/git/process/process.py#L89), [97](../../../src/hscaffold/core/git/process/process.py#L97), [99](../../../src/hscaffold/core/git/process/process.py#L99), [105](../../../src/hscaffold/core/git/process/process.py#L105), [113](../../../src/hscaffold/core/git/process/process.py#L113), [123-125](../../../src/hscaffold/core/git/process/process.py#L123), [131](../../../src/hscaffold/core/git/process/process.py#L131), [139](../../../src/hscaffold/core/git/process/process.py#L139) | +17 | −9 |
| [`src/hscaffold/model/.graphify/graph.svg`](../../../src/hscaffold/model/.graphify/graph.svg) | Modified | 🔄 generated | +101102 | −98496 |
| [`src/hscaffold/model/README.md`](../../../src/hscaffold/model/README.md) | Modified | [61](../../../src/hscaffold/model/README.md#L61) | +1 | −1 |
| [`src/hscaffold/model/module/board/.graphify/graph.svg`](../../../src/hscaffold/model/module/board/.graphify/graph.svg) | Added | 🔄 generated | +2784 | −0 |
| [`src/hscaffold/model/module/board/README.md`](../../../src/hscaffold/model/module/board/README.md) | Added | [1-200](../../../src/hscaffold/model/module/board/README.md#L1) | +200 | −0 |
| [`src/hscaffold/model/module/board/__init__.py`](../../../src/hscaffold/model/module/board/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/board/branch/__init__.py`](../../../src/hscaffold/model/module/board/branch/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/board/branch/enums.py`](../../../src/hscaffold/model/module/board/branch/enums.py) | Added | [1-74](../../../src/hscaffold/model/module/board/branch/enums.py#L1) | +74 | −0 |
| [`src/hscaffold/model/module/board/branch/report/__init__.py`](../../../src/hscaffold/model/module/board/branch/report/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/board/branch/report/exception/__init__.py`](../../../src/hscaffold/model/module/board/branch/report/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/module/board/branch/report/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/board/branch/report/exception/branch_report_exceptions.py`](../../../src/hscaffold/model/module/board/branch/report/exception/branch_report_exceptions.py) | Added | [1-28](../../../src/hscaffold/model/module/board/branch/report/exception/branch_report_exceptions.py#L1) | +28 | −0 |
| [`src/hscaffold/model/module/board/branch/report/report.py`](../../../src/hscaffold/model/module/board/branch/report/report.py) | Added | [1-187](../../../src/hscaffold/model/module/board/branch/report/report.py#L1) | +187 | −0 |
| [`src/hscaffold/model/module/board/branch/verdict/__init__.py`](../../../src/hscaffold/model/module/board/branch/verdict/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/board/branch/verdict/exception/__init__.py`](../../../src/hscaffold/model/module/board/branch/verdict/exception/__init__.py) | Added | [1-27](../../../src/hscaffold/model/module/board/branch/verdict/exception/__init__.py#L1) | +27 | −0 |
| [`src/hscaffold/model/module/board/branch/verdict/exception/branch_verdict_exceptions.py`](../../../src/hscaffold/model/module/board/branch/verdict/exception/branch_verdict_exceptions.py) | Added | [1-44](../../../src/hscaffold/model/module/board/branch/verdict/exception/branch_verdict_exceptions.py#L1) | +44 | −0 |
| [`src/hscaffold/model/module/board/branch/verdict/verdict.py`](../../../src/hscaffold/model/module/board/branch/verdict/verdict.py) | Added | [1-288](../../../src/hscaffold/model/module/board/branch/verdict/verdict.py#L1) | +288 | −0 |
| [`src/hscaffold/module/.graphify/graph.svg`](../../../src/hscaffold/module/.graphify/graph.svg) | Modified | 🔄 generated | +62219 | −56305 |
| [`src/hscaffold/module/README.md`](../../../src/hscaffold/module/README.md) | Modified | [20-21](../../../src/hscaffold/module/README.md#L20), [47](../../../src/hscaffold/module/README.md#L47), [165](../../../src/hscaffold/module/README.md#L165) | +4 | −4 |
| [`src/hscaffold/module/board/.graphify/graph.svg`](../../../src/hscaffold/module/board/.graphify/graph.svg) | Modified | 🔄 generated | +6276 | −16 |
| [`src/hscaffold/module/board/README.md`](../../../src/hscaffold/module/board/README.md) | Modified | [6-7](../../../src/hscaffold/module/board/README.md#L6), [13-15](../../../src/hscaffold/module/board/README.md#L13), [19-23](../../../src/hscaffold/module/board/README.md#L19), [32](../../../src/hscaffold/module/board/README.md#L32), [38-49](../../../src/hscaffold/module/board/README.md#L38), [78](../../../src/hscaffold/module/board/README.md#L78), [86](../../../src/hscaffold/module/board/README.md#L86), [94-121](../../../src/hscaffold/module/board/README.md#L94), [124](../../../src/hscaffold/module/board/README.md#L124), [127-137](../../../src/hscaffold/module/board/README.md#L127), [140-242](../../../src/hscaffold/module/board/README.md#L140), [248-251](../../../src/hscaffold/module/board/README.md#L248), [257-280](../../../src/hscaffold/module/board/README.md#L257), [287-289](../../../src/hscaffold/module/board/README.md#L287), [removed after 60](../../../src/hscaffold/module/board/README.md#L60), [removed after 88](../../../src/hscaffold/module/board/README.md#L88) | +199 | −41 |
| [`src/hscaffold/module/board/branch/__init__.py`](../../../src/hscaffold/module/board/branch/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/branch/backup/__init__.py`](../../../src/hscaffold/module/board/branch/backup/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/branch/backup/backup.py`](../../../src/hscaffold/module/board/branch/backup/backup.py) | Added | [1-185](../../../src/hscaffold/module/board/branch/backup/backup.py#L1) | +185 | −0 |
| [`src/hscaffold/module/board/branch/exception/__init__.py`](../../../src/hscaffold/module/board/branch/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/module/board/branch/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/module/board/branch/exception/branch_errors.py`](../../../src/hscaffold/module/board/branch/exception/branch_errors.py) | Added | [1-48](../../../src/hscaffold/module/board/branch/exception/branch_errors.py#L1) | +48 | −0 |
| [`src/hscaffold/module/board/branch/judge/__init__.py`](../../../src/hscaffold/module/board/branch/judge/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/branch/judge/judge.py`](../../../src/hscaffold/module/board/branch/judge/judge.py) | Added | [1-208](../../../src/hscaffold/module/board/branch/judge/judge.py#L1) | +208 | −0 |
| [`src/hscaffold/module/board/branch/listing/__init__.py`](../../../src/hscaffold/module/board/branch/listing/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/branch/listing/listing.py`](../../../src/hscaffold/module/board/branch/listing/listing.py) | Added | [1-64](../../../src/hscaffold/module/board/branch/listing/listing.py#L1) | +64 | −0 |
| [`src/hscaffold/module/board/branch/prune/__init__.py`](../../../src/hscaffold/module/board/branch/prune/__init__.py) | Added | [1](../../../src/hscaffold/module/board/branch/prune/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/branch/prune/prune.py`](../../../src/hscaffold/module/board/branch/prune/prune.py) | Added | [1-224](../../../src/hscaffold/module/board/branch/prune/prune.py#L1) | +224 | −0 |
| [`src/hscaffold/module/board/branch/rebase/__init__.py`](../../../src/hscaffold/module/board/branch/rebase/__init__.py) | Added | [1](../../../src/hscaffold/module/board/branch/rebase/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/branch/rebase/rebase.py`](../../../src/hscaffold/module/board/branch/rebase/rebase.py) | Added | [1-162](../../../src/hscaffold/module/board/branch/rebase/rebase.py#L1) | +162 | −0 |
| [`src/hscaffold/module/board/branch/repository/__init__.py`](../../../src/hscaffold/module/board/branch/repository/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/branch/repository/repository.py`](../../../src/hscaffold/module/board/branch/repository/repository.py) | Added | [1-360](../../../src/hscaffold/module/board/branch/repository/repository.py#L1) | +360 | −0 |
| [`src/hscaffold/module/board/branch/survey/__init__.py`](../../../src/hscaffold/module/board/branch/survey/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/branch/survey/survey.py`](../../../src/hscaffold/module/board/branch/survey/survey.py) | Added | [1-227](../../../src/hscaffold/module/board/branch/survey/survey.py#L1) | +227 | −0 |
| [`src/hscaffold/module/board/branch/table/__init__.py`](../../../src/hscaffold/module/board/branch/table/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/branch/table/table.py`](../../../src/hscaffold/module/board/branch/table/table.py) | Added | [1-116](../../../src/hscaffold/module/board/branch/table/table.py#L1) | +116 | −0 |
| [`src/hscaffold/module/board/branch/ticket/__init__.py`](../../../src/hscaffold/module/board/branch/ticket/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/branch/ticket/ticket.py`](../../../src/hscaffold/module/board/branch/ticket/ticket.py) | Added | [1-73](../../../src/hscaffold/module/board/branch/ticket/ticket.py#L1) | +73 | −0 |
| [`src/hscaffold/module/board/exception/__init__.py`](../../../src/hscaffold/module/board/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/module/board/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/module/board/exception/board_errors.py`](../../../src/hscaffold/module/board/exception/board_errors.py) | Added | [1-38](../../../src/hscaffold/module/board/exception/board_errors.py#L1) | +38 | −0 |
| [`src/hscaffold/module/board/flow.py`](../../../src/hscaffold/module/board/flow.py) | Added | [1-76](../../../src/hscaffold/module/board/flow.py#L1) | +76 | −0 |
| [`tests/command/board/conftest.py`](../../../tests/command/board/conftest.py) | Added | [1-84](../../../tests/command/board/conftest.py#L1) | +84 | −0 |
| [`tests/command/board/test_board.py`](../../../tests/command/board/test_board.py) | Added | [1-28](../../../tests/command/board/test_board.py#L1) | +28 | −0 |
| [`tests/command/board/test_branches.py`](../../../tests/command/board/test_branches.py) | Added | [1-77](../../../tests/command/board/test_branches.py#L1) | +77 | −0 |
| [`tests/command/board/test_prune.py`](../../../tests/command/board/test_prune.py) | Added | [1-105](../../../tests/command/board/test_prune.py#L1) | +105 | −0 |
| [`tests/command/test_hscaffold.py`](../../../tests/command/test_hscaffold.py) | Modified | [73-79](../../../tests/command/test_hscaffold.py#L73) | +7 | −0 |
| [`tests/core/git/command/factory/test_factory.py`](../../../tests/core/git/command/factory/test_factory.py) | Modified | [33-46](../../../tests/core/git/command/factory/test_factory.py#L33) | +14 | −0 |
| [`tests/core/git/command/test_command.py`](../../../tests/core/git/command/test_command.py) | Modified | [7](../../../tests/core/git/command/test_command.py#L7), [101-144](../../../tests/core/git/command/test_command.py#L101) | +45 | −1 |
| [`tests/core/git/process/test_process.py`](../../../tests/core/git/process/test_process.py) | Modified | [67-103](../../../tests/core/git/process/test_process.py#L67) | +37 | −0 |
| [`tests/model/module/board/branch/report/test_report.py`](../../../tests/model/module/board/branch/report/test_report.py) | Added | [1-197](../../../tests/model/module/board/branch/report/test_report.py#L1) | +197 | −0 |
| [`tests/model/module/board/branch/test_enums.py`](../../../tests/model/module/board/branch/test_enums.py) | Added | [1-58](../../../tests/model/module/board/branch/test_enums.py#L1) | +58 | −0 |
| [`tests/model/module/board/branch/verdict/test_verdict.py`](../../../tests/model/module/board/branch/verdict/test_verdict.py) | Added | [1-262](../../../tests/model/module/board/branch/verdict/test_verdict.py#L1) | +262 | −0 |
| [`tests/module/board/branch/backup/conftest.py`](../../../tests/module/board/branch/backup/conftest.py) | Added | [1-83](../../../tests/module/board/branch/backup/conftest.py#L1) | +83 | −0 |
| [`tests/module/board/branch/backup/test_bundle.py`](../../../tests/module/board/branch/backup/test_bundle.py) | Added | [1-117](../../../tests/module/board/branch/backup/test_bundle.py#L1) | +117 | −0 |
| [`tests/module/board/branch/backup/test_failure.py`](../../../tests/module/board/branch/backup/test_failure.py) | Added | [1-57](../../../tests/module/board/branch/backup/test_failure.py#L1) | +57 | −0 |
| [`tests/module/board/branch/backup/test_worktree.py`](../../../tests/module/board/branch/backup/test_worktree.py) | Added | [1-111](../../../tests/module/board/branch/backup/test_worktree.py#L1) | +111 | −0 |
| [`tests/module/board/branch/exception/test_branch_errors.py`](../../../tests/module/board/branch/exception/test_branch_errors.py) | Added | [1-41](../../../tests/module/board/branch/exception/test_branch_errors.py#L1) | +41 | −0 |
| [`tests/module/board/branch/judge/conftest.py`](../../../tests/module/board/branch/judge/conftest.py) | Added | [1-49](../../../tests/module/board/branch/judge/conftest.py#L1) | +49 | −0 |
| [`tests/module/board/branch/judge/test_deletion.py`](../../../tests/module/board/branch/judge/test_deletion.py) | Added | [1-64](../../../tests/module/board/branch/judge/test_deletion.py#L1) | +64 | −0 |
| [`tests/module/board/branch/judge/test_keep.py`](../../../tests/module/board/branch/judge/test_keep.py) | Added | [1-75](../../../tests/module/board/branch/judge/test_keep.py#L1) | +75 | −0 |
| [`tests/module/board/branch/judge/test_live.py`](../../../tests/module/board/branch/judge/test_live.py) | Added | [1-87](../../../tests/module/board/branch/judge/test_live.py#L1) | +87 | −0 |
| [`tests/module/board/branch/listing/test_listing.py`](../../../tests/module/board/branch/listing/test_listing.py) | Added | [1-117](../../../tests/module/board/branch/listing/test_listing.py#L1) | +117 | −0 |
| [`tests/module/board/branch/prune/conftest.py`](../../../tests/module/board/branch/prune/conftest.py) | Added | [1-125](../../../tests/module/board/branch/prune/conftest.py#L1) | +125 | −0 |
| [`tests/module/board/branch/prune/stand_in_host.py`](../../../tests/module/board/branch/prune/stand_in_host.py) | Added | [1-32](../../../tests/module/board/branch/prune/stand_in_host.py#L1) | +32 | −0 |
| [`tests/module/board/branch/prune/test_deletion.py`](../../../tests/module/board/branch/prune/test_deletion.py) | Added | [1-141](../../../tests/module/board/branch/prune/test_deletion.py#L1) | +141 | −0 |
| [`tests/module/board/branch/prune/test_option.py`](../../../tests/module/board/branch/prune/test_option.py) | Added | [1-61](../../../tests/module/board/branch/prune/test_option.py#L1) | +61 | −0 |
| [`tests/module/board/branch/prune/test_refusal.py`](../../../tests/module/board/branch/prune/test_refusal.py) | Added | [1-79](../../../tests/module/board/branch/prune/test_refusal.py#L1) | +79 | −0 |
| [`tests/module/board/branch/rebase/conftest.py`](../../../tests/module/board/branch/rebase/conftest.py) | Added | [1-75](../../../tests/module/board/branch/rebase/conftest.py#L1) | +75 | −0 |
| [`tests/module/board/branch/rebase/test_conflict.py`](../../../tests/module/board/branch/rebase/test_conflict.py) | Added | [1-65](../../../tests/module/board/branch/rebase/test_conflict.py#L1) | +65 | −0 |
| [`tests/module/board/branch/rebase/test_rebase.py`](../../../tests/module/board/branch/rebase/test_rebase.py) | Added | [1-169](../../../tests/module/board/branch/rebase/test_rebase.py#L1) | +169 | −0 |
| [`tests/module/board/branch/repository/conftest.py`](../../../tests/module/board/branch/repository/conftest.py) | Added | [1-65](../../../tests/module/board/branch/repository/conftest.py#L1) | +65 | −0 |
| [`tests/module/board/branch/repository/test_comparison.py`](../../../tests/module/board/branch/repository/test_comparison.py) | Added | [1-67](../../../tests/module/board/branch/repository/test_comparison.py#L1) | +67 | −0 |
| [`tests/module/board/branch/repository/test_deletion.py`](../../../tests/module/board/branch/repository/test_deletion.py) | Added | [1-46](../../../tests/module/board/branch/repository/test_deletion.py#L1) | +46 | −0 |
| [`tests/module/board/branch/repository/test_reading.py`](../../../tests/module/board/branch/repository/test_reading.py) | Added | [1-96](../../../tests/module/board/branch/repository/test_reading.py#L1) | +96 | −0 |
| [`tests/module/board/branch/repository/test_worktree.py`](../../../tests/module/board/branch/repository/test_worktree.py) | Added | [1-53](../../../tests/module/board/branch/repository/test_worktree.py#L1) | +53 | −0 |
| [`tests/module/board/branch/survey/conftest.py`](../../../tests/module/board/branch/survey/conftest.py) | Added | [1-73](../../../tests/module/board/branch/survey/conftest.py#L1) | +73 | −0 |
| [`tests/module/board/branch/survey/stand_in_host.py`](../../../tests/module/board/branch/survey/stand_in_host.py) | Added | [1-32](../../../tests/module/board/branch/survey/stand_in_host.py#L1) | +32 | −0 |
| [`tests/module/board/branch/survey/test_base.py`](../../../tests/module/board/branch/survey/test_base.py) | Added | [1-54](../../../tests/module/board/branch/survey/test_base.py#L1) | +54 | −0 |
| [`tests/module/board/branch/survey/test_remote.py`](../../../tests/module/board/branch/survey/test_remote.py) | Added | [1-87](../../../tests/module/board/branch/survey/test_remote.py#L1) | +87 | −0 |
| [`tests/module/board/branch/survey/test_survey.py`](../../../tests/module/board/branch/survey/test_survey.py) | Added | [1-102](../../../tests/module/board/branch/survey/test_survey.py#L1) | +102 | −0 |
| [`tests/module/board/branch/table/test_table.py`](../../../tests/module/board/branch/table/test_table.py) | Added | [1-144](../../../tests/module/board/branch/table/test_table.py#L1) | +144 | −0 |
| [`tests/module/board/branch/ticket/test_ticket.py`](../../../tests/module/board/branch/ticket/test_ticket.py) | Added | [1-42](../../../tests/module/board/branch/ticket/test_ticket.py#L1) | +42 | −0 |
| [`tests/module/board/exception/test_board_errors.py`](../../../tests/module/board/exception/test_board_errors.py) | Added | [1-35](../../../tests/module/board/exception/test_board_errors.py#L1) | +35 | −0 |
| [`tests/module/board/test_flow.py`](../../../tests/module/board/test_flow.py) | Added | [1-62](../../../tests/module/board/test_flow.py#L1) | +62 | −0 |
| **98 files** | | | **+450224** | **−416254** |
<!-- /changes -->

- [`src/hscaffold/core/git/`](../../../src/hscaffold/core/git/command/command.py): an optional `environment` on `GitCommand` (lines [`47-66`](../../../src/hscaffold/core/git/command/command.py#L47-L66)), the factory and `GitProcess.call`, `call_bytes` and `probe`, so the backup can stage a worktree on an index of its own. Existing callers do not change.
- [`src/hscaffold/model/module/board/`](../../../src/hscaffold/model/module/board/branch/enums.py): the four enums, `BranchVerdict` and `BranchReport` with their exceptions, and a README.
- [`src/hscaffold/module/board/flow.py`](../../../src/hscaffold/module/board/flow.py) and [`exception/board_errors.py`](../../../src/hscaffold/module/board/exception/board_errors.py): the flow every board command shares.
- [`src/hscaffold/module/board/branch/`](../../../src/hscaffold/module/board/branch/repository/repository.py): `repository`, `ticket`, `judge`, `survey`, `backup`, `rebase`, `table`, `listing`, `prune` and the `SEBranch*` errors ([`branch_errors.py:11-48`](../../../src/hscaffold/module/board/branch/exception/branch_errors.py#L11-L48)), one class per folder.
- [`src/hscaffold/command/board/`](../../../src/hscaffold/command/board/board.py) and [`hscaffold.py`](../../../src/hscaffold/command/hscaffold.py): the `board` group with `branches` and `prune`, no logic.
- `tests/`: the tests of each class above, on real repositories, with two stand-in hosts (a subclass of `PlainGitAdapter`) in [`tests/module/board/branch/survey/stand_in_host.py`](../../../tests/module/board/branch/survey/stand_in_host.py) and [`tests/module/board/branch/prune/stand_in_host.py`](../../../tests/module/board/branch/prune/stand_in_host.py).
- READMEs and graphs of `board/`, `model/module/board/`, `command/`, `module/`, `model/` and `src/hscaffold/`: the parent READMEs show `board` as partly built (the plan's README task was widened to them after approval).

## 🧪 How to test it

```bash
uv run pytest tests/module/board tests/model/module/board tests/command/board tests/core/git -n 2
uv run pytest tests/convention -n 2
uv run ruff check src tests
uv run mypy src
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 17531 passed, 21 skipped.
- [mypy](tests-evidences/mypy.txt): no issues found in 2591 source files.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): pass.
- [onto develop](tests-evidences/onto-develop.txt): the checks ran on the ticket's changes merged onto `origin/develop`.
- [verdict.json](tests-evidences/verdict.json): every check passed.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/board/branch/prune/prune.py`](../../../src/hscaffold/module/board/branch/prune/prune.py), [`tests/module/board/branch/prune/test_refusal.py`](../../../tests/module/board/branch/prune/test_refusal.py), [`tests/command/board/test_prune.py`](../../../tests/command/board/test_prune.py) | `prune --force` prints the refusal and still deletes every merged or abandoned branch after the backup, then exits 1. Read conservatively, "the command refuses" in 7b means it refuses before the bundle or any deletion. Either refuse up front, or record the current reading as an assumption. The protected branches are safe either way. |
| [`src/hscaffold/module/board/branch/repository/repository.py`](../../../src/hscaffold/module/board/branch/repository/repository.py) | `fetch` logs Git's stderr at DEBUG. On an HTTPS remote whose URL embeds a token, that text can quote the URL. Log only the exit code, or pass it through `SecretMask`. |
| [`src/hscaffold/module/board/branch/backup/backup.py`](../../../src/hscaffold/module/board/branch/backup/backup.py), [`src/hscaffold/module/board/branch/repository/repository.py`](../../../src/hscaffold/module/board/branch/repository/repository.py) | `remove_worktree` deletes the doomed worktree's folder, ignored files included (for example `.env`), and the bundle cannot hold them. The README states this limit. Consider listing the ignored files that will be lost, or refusing unless asked. |
| [`src/hscaffold/module/board/branch/survey/survey.py`](../../../src/hscaffold/module/board/branch/survey/survey.py), [`src/hscaffold/module/board/branch/judge/judge.py`](../../../src/hscaffold/module/board/branch/judge/judge.py) | Each branch is judged in turn, with three to five Git processes per reference, and `subjects()` reads the whole log of the base. Fine today. With hundreds of branches, consider batching (`for-each-ref --merged`) or a bounded `asyncio.gather`. |
| [`src/hscaffold/module/README.md`](../../../src/hscaffold/module/README.md) | The status note says "five of the eight modules are built" and then adds `board/` as partly built. Say "five of the eight modules are built and `board/` in part". |
| [`docs/tickets/T6.05/PLAN.md`](PLAN.md) | The fix added the three parent READMEs to the README task's `files` after the plan was approved. Name this in PROGRESS.md or the review note so the person approves it at code review (TKT-11). Documentation ownership only. |
