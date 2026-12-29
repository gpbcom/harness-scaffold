# 🎫 T9.60: Finish and the fix-up commit

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A person can fix a finished ticket whose pull request went red with `hscaffold ticket fixup <ID> <PATHS>... --subject <text> [--dry-run]`: one more commit of only the paths named, pushed to the same pull request.
- The finish of a ticket now runs the done check before it makes its commit, and commits nothing when the check fails.
- `hscaffold ticket diff <ID>` prints the diff of the ticket's own files, exactly as it is, for the person to review.
- The parity rows `TKT-18` and `ticket-tree-diff` are now `carried`.

## 🏗️ How it works

### The fix-up

1. **Command:** `fixup` is registered next to the other ticket commands ([`src/hscaffold/command/ticket/ticket.py:91`](../../../src/hscaffold/command/ticket/ticket.py#L91)). `fixup_ticket` builds the run through the factory and runs it once with `asyncio.run` ([`src/hscaffold/command/ticket/ticket.py:159`](../../../src/hscaffold/command/ticket/ticket.py#L159)).
2. **Factory:** `TicketFixupFactory.create` returns a new, not yet initialised `TicketFixup` ([`src/hscaffold/module/ticket/finish/fixup/factory/factory.py:66`](../../../src/hscaffold/module/ticket/finish/fixup/factory/factory.py#L66)).
3. **Who may run it:** `initialize` validates the ID, reads the configuration ([`src/hscaffold/module/ticket/finish/fixup/fixup.py:326-328`](../../../src/hscaffold/module/ticket/finish/fixup/fixup.py#L326-L328)) and calls `_refuse_start`, which refuses an agent, a blank subject and an empty list of paths ([`src/hscaffold/module/ticket/finish/fixup/fixup.py:155`](../../../src/hscaffold/module/ticket/finish/fixup/fixup.py#L155)).
4. **Checkout and branch:** `FixupCheckout.locate` picks the ticket's own worktree when Git lists it on `feature/<ID>`, else the main checkout ([`src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py:170`](../../../src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py#L170)). A long-lived branch of the host is refused ([`src/hscaffold/module/ticket/finish/fixup/fixup.py:339-344`](../../../src/hscaffold/module/ticket/finish/fixup/fixup.py#L339-L344)).
5. **Finished and open:** `run` calls `verify` ([`src/hscaffold/module/ticket/finish/fixup/fixup.py:369`](../../../src/hscaffold/module/ticket/finish/fixup/fixup.py#L369)), which fetches `origin` ([`src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py:205`](../../../src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py#L205)), refuses a branch that was never pushed, is merged, or whose remote holds commits the local one lacks ([`src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py:129`](../../../src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py#L129)), then wants an open pull request ([`src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py:208-216`](../../../src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py#L208-L216)). A host with no pull requests answers a `Degradation`: a warning is logged and the fix-up goes on ([`src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py:209-211`](../../../src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py#L209-L211)).
6. **Kept or already pushed:** `kept` looks for an unpushed fix-up commit with the same message ([`src/hscaffold/module/ticket/finish/fixup/commit/commit.py:415`](../../../src/hscaffold/module/ticket/finish/fixup/commit/commit.py#L415)). With none and no changed path, `pushed` looks for one already on the remote, and the run says that nothing is pushed ([`src/hscaffold/module/ticket/finish/fixup/fixup.py:371-379`](../../../src/hscaffold/module/ticket/finish/fixup/fixup.py#L371-L379)).
7. **Paths:** every named path must differ from the tip of the branch ([`src/hscaffold/module/ticket/finish/fixup/fixup.py:183`](../../../src/hscaffold/module/ticket/finish/fixup/fixup.py#L183)), and none may be held by another open ticket ([`src/hscaffold/module/ticket/finish/fixup/fixup.py:201`](../../../src/hscaffold/module/ticket/finish/fixup/fixup.py#L201)).
8. **Done check:** `_check` runs `DoneCheck` on the ticket's own files and the named paths ([`src/hscaffold/module/ticket/finish/fixup/fixup.py:253`](../../../src/hscaffold/module/ticket/finish/fixup/fixup.py#L253)). `DoneCheck` checks the changes merged onto the development branch ([`src/hscaffold/module/ticket/done/check/check.py:31`](../../../src/hscaffold/module/ticket/done/check/check.py#L31)). A failure raises `SETicketFixupCheckFailed`. A kept commit skips steps 7 and 8 ([`src/hscaffold/module/ticket/finish/fixup/fixup.py:372`](../../../src/hscaffold/module/ticket/finish/fixup/fixup.py#L372)).
9. **Dry run:** it prints what would be committed and returns before the lock ([`src/hscaffold/module/ticket/finish/fixup/fixup.py:383-385`](../../../src/hscaffold/module/ticket/finish/fixup/fixup.py#L383-L385)).
10. **Lock:** `_take_lock` waits for `hscaffold/finish.lock` in the common Git directory, in a thread ([`src/hscaffold/module/ticket/finish/fixup/fixup.py:277`](../../../src/hscaffold/module/ticket/finish/fixup/fixup.py#L277)). The kept commit is then looked for again ([`src/hscaffold/module/ticket/finish/fixup/fixup.py:387`](../../../src/hscaffold/module/ticket/finish/fixup/fixup.py#L387)).
11. **Merge of the development branch:** only when `git merge-tree` finds a conflict ([`src/hscaffold/module/ticket/finish/fixup/commit/commit.py:451`](../../../src/hscaffold/module/ticket/finish/fixup/commit/commit.py#L451), [`src/hscaffold/module/ticket/finish/fixup/fixup.py:303`](../../../src/hscaffold/module/ticket/finish/fixup/fixup.py#L303)). `merge_development` merges in a temporary worktree ([`src/hscaffold/module/ticket/finish/fixup/commit/commit.py:472`](../../../src/hscaffold/module/ticket/finish/fixup/commit/commit.py#L472)), resolves mergeable files with no agent ([`src/hscaffold/module/ticket/finish/fixup/commit/commit.py:292`](../../../src/hscaffold/module/ticket/finish/fixup/commit/commit.py#L292)) and refuses any other conflict ([`src/hscaffold/module/ticket/finish/fixup/commit/commit.py:142`](../../../src/hscaffold/module/ticket/finish/fixup/commit/commit.py#L142)).
12. **One commit:** `commit` stages exactly the named paths and commits them as `<ID>: <subject>` ([`src/hscaffold/module/ticket/finish/fixup/commit/commit.py:509`](../../../src/hscaffold/module/ticket/finish/fixup/commit/commit.py#L509)), in the ticket's own worktree, or in a temporary one that moves the branch with `update-ref` ([`src/hscaffold/module/ticket/finish/fixup/commit/commit.py:355`](../../../src/hscaffold/module/ticket/finish/fixup/commit/commit.py#L355)). It refuses when the main checkout is on the ticket's branch ([`src/hscaffold/module/ticket/finish/fixup/commit/commit.py:233`](../../../src/hscaffold/module/ticket/finish/fixup/commit/commit.py#L233)).
13. **Push:** `unmoved` asks `git ls-remote` again ([`src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py:218`](../../../src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py#L218)), then `FinishPublish.push` pushes the branch ([`src/hscaffold/module/ticket/finish/fixup/fixup.py:389-391`](../../../src/hscaffold/module/ticket/finish/fixup/fixup.py#L389-L391), [`src/hscaffold/module/ticket/finish/publish/publish.py:153`](../../../src/hscaffold/module/ticket/finish/publish/publish.py#L153)).
14. **Record:** the event is added to the ticket's progress file once, and the commit and the pull request are printed ([`src/hscaffold/module/ticket/finish/fixup/fixup.py:236`](../../../src/hscaffold/module/ticket/finish/fixup/fixup.py#L236)).
15. **Clean-up:** `close` removes the temporary worktree and releases the lock ([`src/hscaffold/module/ticket/finish/fixup/fixup.py:398`](../../../src/hscaffold/module/ticket/finish/fixup/fixup.py#L398)).

```mermaid
sequenceDiagram
    participant P as Person
    participant F as TicketFixup
    participant C as FixupCheckout
    participant M as FixupCommit
    participant D as DoneCheck
    participant R as origin and Git host
    P->>F: ticket fixup ID PATHS
    F->>C: locate, verify
    C->>R: fetch, find the pull request
    F->>M: kept, changed
    F->>D: check own files and paths
    F->>F: take the finish lock
    F->>M: conflicts, merge_development, commit
    F->>C: unmoved
    C->>R: ls-remote
    F->>R: push
```

### The finish

1. `run` checks only while the ticket's commit does not exist yet, then takes the lock and looks for the commit again ([`src/hscaffold/module/ticket/finish/finish.py:315-319`](../../../src/hscaffold/module/ticket/finish/finish.py#L315-L319)).
2. `_check` runs no check when no own file changed. Otherwise a failed check raises `SETicketFinishCheckFailed` ([`src/hscaffold/module/ticket/finish/finish.py:172-193`](../../../src/hscaffold/module/ticket/finish/finish.py#L172-L193)).
3. The lock is the same file the fix-up takes ([`src/hscaffold/module/ticket/finish/finish.py:96`](../../../src/hscaffold/module/ticket/finish/finish.py#L96), [`src/hscaffold/module/ticket/finish/finish.py:195`](../../../src/hscaffold/module/ticket/finish/finish.py#L195)), and `close` releases it ([`src/hscaffold/module/ticket/finish/finish.py:371`](../../../src/hscaffold/module/ticket/finish/finish.py#L371)).

### The diff

1. `diff` is registered in [`src/hscaffold/command/ticket/ticket.py:92`](../../../src/hscaffold/command/ticket/ticket.py#L92) and `diff_ticket` calls `TicketDiff.show` ([`src/hscaffold/command/ticket/ticket.py:181`](../../../src/hscaffold/command/ticket/ticket.py#L181)).
2. `text` takes the ticket's own files from `DoneCheck.own_files` and gives their diff through `ReviewDiff` ([`src/hscaffold/module/ticket/push/diff/diff.py:55-75`](../../../src/hscaffold/module/ticket/push/diff/diff.py#L55-L75)). It reads the checkout it runs in.
3. `show` prints it with `TerminalConsole.write`, which does not wrap, so indentation and long lines stay intact ([`src/hscaffold/module/ticket/push/diff/diff.py:92`](../../../src/hscaffold/module/ticket/push/diff/diff.py#L92)).

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`docs/manual/f05-tickets.md`](../../../docs/manual/f05-tickets.md) | Modified | [9-11](../../../docs/manual/f05-tickets.md#L9), [138-203](../../../docs/manual/f05-tickets.md#L138), [208](../../../docs/manual/f05-tickets.md#L208), [224-225](../../../docs/manual/f05-tickets.md#L224) | +72 | −4 |
| [`docs/technical/parity.md`](../../../docs/technical/parity.md) | Modified | [73](../../../docs/technical/parity.md#L73), [100](../../../docs/technical/parity.md#L100), [removed after 156](../../../docs/technical/parity.md#L156), [removed after 169](../../../docs/technical/parity.md#L169) | +2 | −4 |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [699-701](../../../src/hscaffold/command/README.md#L699), [728-735](../../../src/hscaffold/command/README.md#L728), [881](../../../src/hscaffold/command/README.md#L881), [979](../../../src/hscaffold/command/README.md#L979), [1058-1059](../../../src/hscaffold/command/README.md#L1058) | +15 | −4 |
| [`src/hscaffold/command/ticket/ticket.py`](../../../src/hscaffold/command/ticket/ticket.py) | Modified | [13](../../../src/hscaffold/command/ticket/ticket.py#L13), [18](../../../src/hscaffold/command/ticket/ticket.py#L18), [31-32](../../../src/hscaffold/command/ticket/ticket.py#L31), [36-38](../../../src/hscaffold/command/ticket/ticket.py#L36), [48-49](../../../src/hscaffold/command/ticket/ticket.py#L48), [55-57](../../../src/hscaffold/command/ticket/ticket.py#L55), [81](../../../src/hscaffold/command/ticket/ticket.py#L81), [91-92](../../../src/hscaffold/command/ticket/ticket.py#L91), [158-194](../../../src/hscaffold/command/ticket/ticket.py#L158) | +52 | −1 |
| [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) | Modified | [947-957](../../../src/hscaffold/module/ticket/README.md#L947), [967-972](../../../src/hscaffold/module/ticket/README.md#L967), [977-978](../../../src/hscaffold/module/ticket/README.md#L977), [980](../../../src/hscaffold/module/ticket/README.md#L980), [985](../../../src/hscaffold/module/ticket/README.md#L985), [1002-1010](../../../src/hscaffold/module/ticket/README.md#L1002), [1024-1087](../../../src/hscaffold/module/ticket/README.md#L1024), [1295-1299](../../../src/hscaffold/module/ticket/README.md#L1295), [1301](../../../src/hscaffold/module/ticket/README.md#L1301), [1306-1312](../../../src/hscaffold/module/ticket/README.md#L1306), [1385-1388](../../../src/hscaffold/module/ticket/README.md#L1385), [1392](../../../src/hscaffold/module/ticket/README.md#L1392), [1444-1447](../../../src/hscaffold/module/ticket/README.md#L1444), [1476-1480](../../../src/hscaffold/module/ticket/README.md#L1476) | +121 | −12 |
| [`src/hscaffold/module/ticket/finish/exception/__init__.py`](../../../src/hscaffold/module/ticket/finish/exception/__init__.py) | Modified | [5](../../../src/hscaffold/module/ticket/finish/exception/__init__.py#L5), [16](../../../src/hscaffold/module/ticket/finish/exception/__init__.py#L16) | +2 | −0 |
| [`src/hscaffold/module/ticket/finish/exception/ticket_finish_errors.py`](../../../src/hscaffold/module/ticket/finish/exception/ticket_finish_errors.py) | Modified | [31-40](../../../src/hscaffold/module/ticket/finish/exception/ticket_finish_errors.py#L31) | +10 | −0 |
| [`src/hscaffold/module/ticket/finish/finish.py`](../../../src/hscaffold/module/ticket/finish/finish.py) | Modified | [4](../../../src/hscaffold/module/ticket/finish/finish.py#L4), [11](../../../src/hscaffold/module/ticket/finish/finish.py#L11), [23](../../../src/hscaffold/module/ticket/finish/finish.py#L23), [26](../../../src/hscaffold/module/ticket/finish/finish.py#L26), [51-52](../../../src/hscaffold/module/ticket/finish/finish.py#L51), [68-70](../../../src/hscaffold/module/ticket/finish/finish.py#L68), [75-79](../../../src/hscaffold/module/ticket/finish/finish.py#L75), [96-97](../../../src/hscaffold/module/ticket/finish/finish.py#L96), [107](../../../src/hscaffold/module/ticket/finish/finish.py#L107), [119](../../../src/hscaffold/module/ticket/finish/finish.py#L119), [138-140](../../../src/hscaffold/module/ticket/finish/finish.py#L138), [172-207](../../../src/hscaffold/module/ticket/finish/finish.py#L172), [298](../../../src/hscaffold/module/ticket/finish/finish.py#L298), [301-304](../../../src/hscaffold/module/ticket/finish/finish.py#L301), [316-318](../../../src/hscaffold/module/ticket/finish/finish.py#L316), [351](../../../src/hscaffold/module/ticket/finish/finish.py#L351), [369-371](../../../src/hscaffold/module/ticket/finish/finish.py#L369) | +69 | −3 |
| [`src/hscaffold/module/ticket/finish/fixup/__init__.py`](../../../src/hscaffold/module/ticket/finish/fixup/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/finish/fixup/checkout/__init__.py`](../../../src/hscaffold/module/ticket/finish/fixup/checkout/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py`](../../../src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py) | Added | [1-234](../../../src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py#L1) | +234 | −0 |
| [`src/hscaffold/module/ticket/finish/fixup/commit/__init__.py`](../../../src/hscaffold/module/ticket/finish/fixup/commit/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/finish/fixup/commit/commit.py`](../../../src/hscaffold/module/ticket/finish/fixup/commit/commit.py) | Added | [1-562](../../../src/hscaffold/module/ticket/finish/fixup/commit/commit.py#L1) | +562 | −0 |
| [`src/hscaffold/module/ticket/finish/fixup/exception/__init__.py`](../../../src/hscaffold/module/ticket/finish/fixup/exception/__init__.py) | Added | [1-25](../../../src/hscaffold/module/ticket/finish/fixup/exception/__init__.py#L1) | +25 | −0 |
| [`src/hscaffold/module/ticket/finish/fixup/exception/ticket_fixup_errors.py`](../../../src/hscaffold/module/ticket/finish/fixup/exception/ticket_fixup_errors.py) | Added | [1-98](../../../src/hscaffold/module/ticket/finish/fixup/exception/ticket_fixup_errors.py#L1) | +98 | −0 |
| [`src/hscaffold/module/ticket/finish/fixup/factory/__init__.py`](../../../src/hscaffold/module/ticket/finish/fixup/factory/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/finish/fixup/factory/factory.py`](../../../src/hscaffold/module/ticket/finish/fixup/factory/factory.py) | Added | [1-73](../../../src/hscaffold/module/ticket/finish/fixup/factory/factory.py#L1) | +73 | −0 |
| [`src/hscaffold/module/ticket/finish/fixup/fixup.py`](../../../src/hscaffold/module/ticket/finish/fixup/fixup.py) | Added | [1-419](../../../src/hscaffold/module/ticket/finish/fixup/fixup.py#L1) | +419 | −0 |
| [`src/hscaffold/module/ticket/push/diff/__init__.py`](../../../src/hscaffold/module/ticket/push/diff/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/push/diff/diff.py`](../../../src/hscaffold/module/ticket/push/diff/diff.py) | Added | [1-94](../../../src/hscaffold/module/ticket/push/diff/diff.py#L1) | +94 | −0 |
| [`tests/command/ticket/ticket/test_diff.py`](../../../tests/command/ticket/ticket/test_diff.py) | Added | [1-48](../../../tests/command/ticket/ticket/test_diff.py#L1) | +48 | −0 |
| [`tests/command/ticket/ticket/test_fixup.py`](../../../tests/command/ticket/ticket/test_fixup.py) | Added | [1-88](../../../tests/command/ticket/ticket/test_fixup.py#L1) | +88 | −0 |
| [`tests/e2e/parity/review/test_push.py`](../../../tests/e2e/parity/review/test_push.py) | Modified | [103](../../../tests/e2e/parity/review/test_push.py#L103), [removed after 95](../../../tests/e2e/parity/review/test_push.py#L95) | +1 | −3 |
| [`tests/e2e/parity/run/test_worktree.py`](../../../tests/e2e/parity/run/test_worktree.py) | Modified | [removed after 163](../../../tests/e2e/parity/run/test_worktree.py#L163) | +0 | −1 |
| [`tests/module/ticket/finish/exception/test_ticket_finish_errors.py`](../../../tests/module/ticket/finish/exception/test_ticket_finish_errors.py) | Modified | [12](../../../tests/module/ticket/finish/exception/test_ticket_finish_errors.py#L12), [23](../../../tests/module/ticket/finish/exception/test_ticket_finish_errors.py#L23), [52](../../../tests/module/ticket/finish/exception/test_ticket_finish_errors.py#L52), [56](../../../tests/module/ticket/finish/exception/test_ticket_finish_errors.py#L56), [64](../../../tests/module/ticket/finish/exception/test_ticket_finish_errors.py#L64) | +5 | −2 |
| [`tests/module/ticket/finish/finish/check/test_check.py`](../../../tests/module/ticket/finish/finish/check/test_check.py) | Added | [1-98](../../../tests/module/ticket/finish/finish/check/test_check.py#L1) | +98 | −0 |
| [`tests/module/ticket/finish/fixup/checkout/test_checkout.py`](../../../tests/module/ticket/finish/fixup/checkout/test_checkout.py) | Added | [1-155](../../../tests/module/ticket/finish/fixup/checkout/test_checkout.py#L1) | +155 | −0 |
| [`tests/module/ticket/finish/fixup/commit/commit/helpers.py`](../../../tests/module/ticket/finish/fixup/commit/commit/helpers.py) | Added | [1-105](../../../tests/module/ticket/finish/fixup/commit/commit/helpers.py#L1) | +105 | −0 |
| [`tests/module/ticket/finish/fixup/commit/commit/test_commit.py`](../../../tests/module/ticket/finish/fixup/commit/commit/test_commit.py) | Added | [1-183](../../../tests/module/ticket/finish/fixup/commit/commit/test_commit.py#L1) | +183 | −0 |
| [`tests/module/ticket/finish/fixup/commit/commit/test_merge.py`](../../../tests/module/ticket/finish/fixup/commit/commit/test_merge.py) | Added | [1-119](../../../tests/module/ticket/finish/fixup/commit/commit/test_merge.py#L1) | +119 | −0 |
| [`tests/module/ticket/finish/fixup/exception/test_ticket_fixup_errors.py`](../../../tests/module/ticket/finish/fixup/exception/test_ticket_fixup_errors.py) | Added | [1-66](../../../tests/module/ticket/finish/fixup/exception/test_ticket_fixup_errors.py#L1) | +66 | −0 |
| [`tests/module/ticket/finish/fixup/factory/test_factory.py`](../../../tests/module/ticket/finish/fixup/factory/test_factory.py) | Added | [1-30](../../../tests/module/ticket/finish/fixup/factory/test_factory.py#L1) | +30 | −0 |
| [`tests/module/ticket/finish/fixup/fixup/helpers.py`](../../../tests/module/ticket/finish/fixup/fixup/helpers.py) | Added | [1-106](../../../tests/module/ticket/finish/fixup/fixup/helpers.py#L1) | +106 | −0 |
| [`tests/module/ticket/finish/fixup/fixup/test_fixup.py`](../../../tests/module/ticket/finish/fixup/fixup/test_fixup.py) | Added | [1-113](../../../tests/module/ticket/finish/fixup/fixup/test_fixup.py#L1) | +113 | −0 |
| [`tests/module/ticket/finish/fixup/fixup/test_refusal.py`](../../../tests/module/ticket/finish/fixup/fixup/test_refusal.py) | Added | [1-131](../../../tests/module/ticket/finish/fixup/fixup/test_refusal.py#L1) | +131 | −0 |
| [`tests/module/ticket/finish/fixup/fixup/test_repeat.py`](../../../tests/module/ticket/finish/fixup/fixup/test_repeat.py) | Added | [1-108](../../../tests/module/ticket/finish/fixup/fixup/test_repeat.py#L1) | +108 | −0 |
| [`tests/module/ticket/group/run/test_run.py`](../../../tests/module/ticket/group/run/test_run.py) | Modified | [14](../../../tests/module/ticket/group/run/test_run.py#L14), [194-195](../../../tests/module/ticket/group/run/test_run.py#L194) | +3 | −0 |
| [`tests/module/ticket/push/diff/test_diff.py`](../../../tests/module/ticket/push/diff/test_diff.py) | Added | [1-124](../../../tests/module/ticket/push/diff/test_diff.py#L1) | +124 | −0 |
| **38 files** | | | **+3331** | **−34** |
<!-- /changes -->

- [`src/hscaffold/module/ticket/finish/fixup/fixup.py`](../../../src/hscaffold/module/ticket/finish/fixup/fixup.py), [`src/hscaffold/module/ticket/finish/fixup/factory/factory.py`](../../../src/hscaffold/module/ticket/finish/fixup/factory/factory.py) and [`src/hscaffold/module/ticket/finish/fixup/exception/ticket_fixup_errors.py`](../../../src/hscaffold/module/ticket/finish/fixup/exception/ticket_fixup_errors.py) (new): the fix-up runnable, its factory and its eight errors under the base `SETicketFixupError` ([`src/hscaffold/module/ticket/finish/fixup/exception/ticket_fixup_errors.py:11`](../../../src/hscaffold/module/ticket/finish/fixup/exception/ticket_fixup_errors.py#L11)).
- [`src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py`](../../../src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py) (new): finds the checkout, and checks the branch, the pull request and the remote ([`src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py:162-234`](../../../src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py#L162-L234)).
- [`src/hscaffold/module/ticket/finish/fixup/commit/commit.py`](../../../src/hscaffold/module/ticket/finish/fixup/commit/commit.py) (new): the kept and pushed commit, the merge of the development branch and the one commit ([`src/hscaffold/module/ticket/finish/fixup/commit/commit.py:376-562`](../../../src/hscaffold/module/ticket/finish/fixup/commit/commit.py#L376-L562)). Git runs with `core.autocrlf` off and literal paths ([`src/hscaffold/module/ticket/finish/fixup/commit/commit.py:54-59`](../../../src/hscaffold/module/ticket/finish/fixup/commit/commit.py#L54-L59)).
- [`src/hscaffold/module/ticket/finish/finish.py`](../../../src/hscaffold/module/ticket/finish/finish.py): the done check before the commit and the finish lock ([`src/hscaffold/module/ticket/finish/finish.py:172-201`](../../../src/hscaffold/module/ticket/finish/finish.py#L172-L201), [`src/hscaffold/module/ticket/finish/finish.py:315-319`](../../../src/hscaffold/module/ticket/finish/finish.py#L315-L319)).
- [`src/hscaffold/module/ticket/finish/exception/ticket_finish_errors.py`](../../../src/hscaffold/module/ticket/finish/exception/ticket_finish_errors.py): adds `SETicketFinishCheckFailed` ([`src/hscaffold/module/ticket/finish/exception/ticket_finish_errors.py:31`](../../../src/hscaffold/module/ticket/finish/exception/ticket_finish_errors.py#L31)), re-exported by the package.
- [`src/hscaffold/module/ticket/push/diff/diff.py`](../../../src/hscaffold/module/ticket/push/diff/diff.py) (new): the diff of one ticket ([`src/hscaffold/module/ticket/push/diff/diff.py:17`](../../../src/hscaffold/module/ticket/push/diff/diff.py#L17)).
- [`src/hscaffold/command/ticket/ticket.py`](../../../src/hscaffold/command/ticket/ticket.py): the `fixup` and `diff` commands ([`src/hscaffold/command/ticket/ticket.py:159-194`](../../../src/hscaffold/command/ticket/ticket.py#L159-L194)).
- The `__init__.py` files of the new packages, and of the finish exceptions, make them importable.
- [`docs/manual/f05-tickets.md`](../../../docs/manual/f05-tickets.md): the chapter now lists six commands, with a section for each new one ([`docs/manual/f05-tickets.md:138`](../../../docs/manual/f05-tickets.md#L138), [`docs/manual/f05-tickets.md:176`](../../../docs/manual/f05-tickets.md#L176)).
- [`docs/technical/parity.md`](../../../docs/technical/parity.md): the two rows become `carried` ([`docs/technical/parity.md:73`](../../../docs/technical/parity.md#L73), [`docs/technical/parity.md:100`](../../../docs/technical/parity.md#L100)) and leave the list of failing rows.
- [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) and [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md): describe the diff, the finish's done check and the fix-up ([`src/hscaffold/module/ticket/README.md:947`](../../../src/hscaffold/module/ticket/README.md#L947), [`src/hscaffold/module/ticket/README.md:1024`](../../../src/hscaffold/module/ticket/README.md#L1024), [`src/hscaffold/command/README.md:728-736`](../../../src/hscaffold/command/README.md#L728-L736)).
- [`tests/e2e/parity/review/test_push.py`](../../../tests/e2e/parity/review/test_push.py) and [`tests/e2e/parity/run/test_worktree.py`](../../../tests/e2e/parity/run/test_worktree.py): the `xfail` marks are removed ([`tests/e2e/parity/review/test_push.py:96`](../../../tests/e2e/parity/review/test_push.py#L96), [`tests/e2e/parity/run/test_worktree.py:164`](../../../tests/e2e/parity/run/test_worktree.py#L164)), and the push test now also expects one commit above `origin/develop`.
- [`tests/module/ticket/group/run/test_run.py`](../../../tests/module/ticket/group/run/test_run.py): the sample project is given a configuration with no language, so that the new done check of the finish needs no tool ([`tests/module/ticket/group/run/test_run.py:194`](../../../tests/module/ticket/group/run/test_run.py#L194)).
- The new tests under [`tests/module/ticket/`](../../../tests/module/ticket) and [`tests/command/ticket/ticket/`](../../../tests/command/ticket/ticket) cover the finish check ([`tests/module/ticket/finish/finish/check/test_check.py:23`](../../../tests/module/ticket/finish/finish/check/test_check.py#L23)), the fix-up ([`tests/module/ticket/finish/fixup/fixup/test_fixup.py:25`](../../../tests/module/ticket/finish/fixup/fixup/test_fixup.py#L25)), its refusals ([`tests/module/ticket/finish/fixup/fixup/test_refusal.py:38`](../../../tests/module/ticket/finish/fixup/fixup/test_refusal.py#L38)), a second run ([`tests/module/ticket/finish/fixup/fixup/test_repeat.py:30`](../../../tests/module/ticket/finish/fixup/fixup/test_repeat.py#L30)) and the diff on a terminal ([`tests/module/ticket/push/diff/test_diff.py:83`](../../../tests/module/ticket/push/diff/test_diff.py#L83)). The finish exception test gains the new error.

## 🧪 How to test it

```bash
uv run --all-packages pytest tests/module/ticket/finish -n 2
uv run --all-packages pytest tests/module/ticket/push tests/command/ticket -n 2
uv run --all-packages pytest tests/e2e/parity/review/test_push.py tests/e2e/parity/run/test_worktree.py
```

The first runs the finish and fix-up tests, the second the diff and the commands, and the third the two parity rows.

```bash
uv run hscaffold ticket diff <ID>
uv run hscaffold ticket fixup <ID> <path> --subject "Fix the import" --dry-run
```

The first prints the ticket's own diff. The second says what would be committed, without committing or pushing it. It still fetches `origin` and runs the done check.

## 🧾 Evidence

- [Verdict of the checks](tests-evidences/verdict.json): passed.
- [Onto the development branch](tests-evidences/onto-develop.txt): the code checks ran on the ticket's changes merged onto `origin/develop` at `c1c39898f6ba`.
- [pytest](tests-evidences/pytest.txt): 47268 passed, 59 skipped, 70 xfailed, 0 failed.
- [mypy](tests-evidences/mypy.txt): no issues.
- [ruff check](tests-evidences/ruff-check.txt): passed.
- [ruff format](tests-evidences/ruff-format.txt): passed.
- [Structure with the open tickets](tests-evidences/structure-with-open-tickets.txt): no folder goes over the limit.
- [Ticket references](tests-evidences/ticket-refs.txt) and [plan view](tests-evidences/plan-view.txt): nothing reported.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/ticket/README.md:1037`](../../../src/hscaffold/module/ticket/README.md#L1037) | Step 2 of 'Fixing up a finished ticket' says that when the host cannot answer, 'a warning is printed and the fix-up goes on'. `FixupCheckout.verify` only logs it (`self.logger.warning`) and prints nothing to the console. Write 'a warning is logged'. |
| [`src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py`](../../../src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py) | The warning 'The pull request of %s cannot be checked: %s' ([`src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py:210`](../../../src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py#L210)) and the debug line 'Refusing the fix-up of %s: %s' ([`src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py:82`](../../../src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py#L82)) end on the interpolated reason, with no full stop of their own. Add one, or put the reason in a sentence of its own. |
| [`src/hscaffold/module/ticket/finish/fixup/commit/commit.py:1`](../../../src/hscaffold/module/ticket/finish/fixup/commit/commit.py#L1) | This is the only new file of the fix-up package with a module docstring. Its siblings put that text in the class docstring. Drop it for consistency (the rules allow it). |
| [`docs/tickets/T9.60/PLAN.md`](../../../docs/tickets/T9.60/PLAN.md) | The fix printed the diff through `console.write` rather than `console.text`, which is correct. But the pinned interface of K06 and K14 in the plan still says `show` "prints text(ticket_id) through console.text". Record the change as an approved plan change, or reword the interface to `console.write`, so the plan matches the code. |
