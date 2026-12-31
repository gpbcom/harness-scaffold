# 🎫 T9.33: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A fix goes through the ticket flow, its tests and the QA fleet, and a failed or declined one is never pushed ([BR-F6-09](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md)).
- A fix past the size bounds is dropped, tests not counted ([BR-F6-08](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-08-only-the-comments-of-the-team-s-people-are-acted-on.md)).
- Nothing is built before the plan is approved, and nothing is pushed before the code review ([BR-F5-01](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)).
- A comment is untrusted data, and a scheduled run takes no person-only action ([REQ-T08-08](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md)).
- A command run again does nothing twice ([REQ-T01-03](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
- The files held by T9.42 and T9.49 are not changed ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Who commits and pushes the fix | The engine pushes through the ticket fix-up, only after the person typed the approval | The person runs `ticket fixup` by hand | Two use cases read differently, and the most conservative reading of the engine pushing is taken. |
| [📜 D2](#d2) | How the lease is enforced | Read the pull request just before the push and refuse a different head | Change `TicketFixup` to push with `push_branch(branch, lease)` | The lease is a read and compare, not an atomic push. |
| [📜 D3](#d3) | Comments on a round: how many tasks | A test-writer task, then an implementer task that depends on it, per comment | One implementer task per comment, asked to write the test | More agent runs for each round. |
| [📜 D4](#d4) | How the round plugs into the watch | A new `FixPlanGate` given to `BoardWatch` as its gate; `FixRounds` moves the later gates on the stored watches | Drive the whole round inside `BoardWatch` | The later gates lag behind the watch round by one step of the same run. |
| [📜 D5](#d5) | Where the fix plan writer lives | In the babysit package, importing `TicketPlanFile` and `PlanApprovalGate` | Put it in `module/ticket/plan/` | Plan writing is spread over two packages. |
| [📜 D6](#d6) | Which comments hold a round | Any allowed `not-simple` comment on the watch holds every round of its pull request | Hold only for comments judged in the current run | Conservative: fewer automatic fixes. |
| [📜 D7](#d7) | How files shared by tasks are serialised | `PlanArrangement.arrange` over the whole plan, after setting the dependencies between comments | Set only the dependencies between the comments of the round | Extra dependencies and noisy logs. |
| [📜 D8](#d8) | What is kept when [`PLAN.md`](PLAN.md) is rewritten | Keep the title, the workflow pack and the personal variant | Write with no pack and the ticket ID as title | One more way for a round to be held. |
| [📜 D9](#d9) | How the comment body is quoted | Fence with `<untrusted-comment>` tags, a zero-width space after each `<`, and every run of three backticks split | A backtick or tilde fence | Invisible characters in the brief. |
| [📜 D10](#d10) | Which files count against the bounds | All files of the round but those of its test-writer tasks | A test-path rule (`test_` name or `PlanArrangement.TEST_FOLDERS`) on each file | Duplication, listed as a follow-up. |
| [📜 D11](#d11) | How the diff is measured | `git diff HEAD --numstat --no-renames` plus `ls-files --others`, with `--literal-pathspecs` | `git add --intent-to-add`, then one diff | Renames reach the bounds sooner. |
| [📜 D12](#d12) | How binary files and links count | A binary file is one file of 0 lines, a new symbolic link 1 line | Treat any binary change as past the line bound | Weak bound on binaries. |
| [📜 D13](#d13) | What happens to a dropped fix | The files of a fix past the bounds are left in the checkout, the comments reported as not simple | Revert the files | The person cleans up. |
| [📜 D14](#d14) | Where the delivered releases come from | Releases page rows whose `v<version>` tag exists; the first untagged one is current | Every release folder of `qa/scenarios`, with no current release | A checkout without tags skips the regression scripts (follow-up). |
| [📜 D15](#d15) | The command run in the fleet container | An empty command | Invent a command name, such as a fleet entry point | No real push until this is decided. |
| [📜 D16](#d16) | Whether to run a baseline | No baseline run, so every finding counts as new | Start a run on the head before the fix | Possible false refusals. |
| [📜 D17](#d17) | A branch that moved while a fix was built | Set the round back to `running` after the watch round and hold it for that run | Rely only on `SEBabysitBranchMoved` at push time | One run of delay. |
| [📜 D18](#d18) | What a failed push leaves | The round stays at `pushing` with the cause and a held report line | Stop the round and report its comments | Repeated failures. |
| [📜 D19](#d19) | Which paths are pushed | The round's files that differ from `HEAD`, or all of them when none differs | Always give every file of the round | One more Git call per push. |
| [📜 D20](#d20) | How closed pull requests are found | Compare the rounds read before the watch round with the watch files left after it | Have `BoardWatch` report the closed pull requests | Extra reads. |
| [📜 D21](#d21) | When a comment counts as answered | A marked comment in the thread posted at or after the comment | Any marked comment in the thread | A rare missed reply. |
| [📜 D22](#d22) | How often the comments are read | Once per call, only when the round has a pushed comment | Read the comments again before each reply | One snapshot per call. |
| [📜 D23](#d23) | How the refusals before the push are laid out | One private async method, apart from `commit_and_push` | Put the checks inline in `push` | None of note. |
| [📜 D24](#d24) | Where the pull request's files come from | `PullRequestFiles`, the local git diff the watch already uses | Add a method to the Git host adapter | A held round when the commit is missing. |
| [📜 D25](#d25) | When nobody can answer | Check the agent variable and `is_interactive()` before building the prompt | Rely on the unattended outcome of each prompt | A coupling to the push gate. |
| [📜 D26](#d26) | Input that ends half way | Catch `SETerminalNonInteractiveError` around the whole gate; every pull request waits | Keep the answers given before the input ended | Retyping. |
| [📜 D27](#d27) | How the notices are written | `RoundNotices` mirrors `WatchNotices` with one private `_send` | A generic base class for both | Some duplication. |
| [📜 D28](#d28) | What `TicketGates` is built on | A subclass of `TicketFlow` | A standalone class that rebuilds paths and checks | A wider surface. |
| [📜 D29](#d29) | Order of the steps of a plan approval | The guard checks the person first, then the line is written, then `PlanApprovalGate.check` records the event | Write the line first and let the gate check the person | A late stale check. |
| [📜 D30](#d30) | Awaiting a review twice | `await_review` returns early when the push line already awaits | Always call `PushApprovalGate.await_review` | One read. |
| [📜 D31](#d31) | How the worktrees are removed | Reuse `WorktreeFolder.remove_all` and return the difference of the paths before and after | Parse `git worktree list` and remove each path | An incomplete returned list. |
| [📜 D32](#d32) | New command, option or event | None: the fix rounds run inside `hscaffold board babysit`, and the run and fix-up write their own events | Add `--pull-request`, proposed in UC-F6-09 | No targeted run. |
| [📜 D33](#d33) | Docstring form of `catalog` | `catalog(BoardWatchCatalog):`, as the watch sorter already does | Write ``catalog`` in double backticks | An odd docstring form. |
| [📜 D34](#d34) | How the board README is updated | Replace the stale 'fix round gate' section with a flowchart, step bullets and a class table | Append a section and keep the stale paragraph | A long page. |
| [📜 D35](#d35) | How the three new models are documented | Enum row, table rows, tree entries and a class diagram in the model README | A README folder per model | A long page. |
| [📜 D36](#d36) | How the end-to-end suite is documented | A tree, a stand-in table and a sequence diagram in the e2e README | A README in `tests/e2e/board/babysit/` | A long page. |
| [📜 D37](#d37) | A missing head commit in the QA stand-in | `ScriptedQa` asserts `watch.head_sha` | Fall back to a placeholder commit, as `FleetRoundQa` does | The stand-in differs from the fleet in that case. |
| [📜 D38](#d38) | How the build stand-in makes the tests | Read the plan and write a 30-line file for each test-writer task of the round | List the test files in the `FIXES` map of the helpers | A coupled stand-in. |
| [📜 D39](#d39) | How the tests build the watch models | `model_validate` with the kebab-case aliases | Keyword arguments with `type: ignore` | Weaker static checking in tests. |
| [📜 D40](#d40) | The wording of the hostile comment in tests | Two constants, `INJECTION` and `MERGE_REQUEST` | One constant, the merge wording inline | One more constant. |

## <a id="d1"></a>📜 D1: Who commits and pushes the fix

**Chosen:** The engine pushes through the ticket fix-up, only after the person typed the approval · **Where:** [`src/hscaffold/module/board/babysit/push/push.py:135`](../../../src/hscaffold/module/board/babysit/push/push.py#L135), [`src/hscaffold/module/board/babysit/round/round.py:383`](../../../src/hscaffold/module/board/babysit/round/round.py#L383) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ The engine pushes through the ticket fix-up, only after the person typed the approval | UC-F6-09 step 10; `TicketFixup` refuses a process started for an agent | UC-F5-13 has the person run `ticket fixup` themselves |
| The person runs `ticket fixup` by hand | The wording of UC-F5-13 | UC-F6-09 step 10 says the engine commits and pushes after the approval |

**Trade-off:** Two use cases read differently, and the most conservative reading of the engine pushing is taken.

**Revisit when:** the owner settles the two use cases, both still proposed.

## <a id="d2"></a>📜 D2: How the lease is enforced

**Chosen:** Read the pull request just before the push and refuse a different head · **Where:** [`src/hscaffold/module/board/babysit/push/push.py:64`](../../../src/hscaffold/module/board/babysit/push/push.py#L64) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Read the pull request just before the push and refuse a different head | `TicketFixup` (T9.60) is left unchanged; nothing is pushed on a moved head | The check and the push are two separate steps |
| Change `TicketFixup` to push with `push_branch(branch, lease)` | The host page states a lease push | Outside this ticket's scope, as the plan records |

**Trade-off:** The lease is a read and compare, not an atomic push.

**Revisit when:** `TicketFixup` takes a lease.

## <a id="d3"></a>📜 D3: Comments on a round: how many tasks

**Chosen:** A test-writer task, then an implementer task that depends on it, per comment · **Where:** [`src/hscaffold/module/board/babysit/plan/writer/writer.py:164`](../../../src/hscaffold/module/board/babysit/plan/writer/writer.py#L164) · **Source:** plan (K11)

| Option | For | Against |
| --- | --- | --- |
| ✅ A test-writer task, then an implementer task that depends on it, per comment | BR-F5-02, tests first; the test files are owned apart from the code | Two agents per comment |
| One implementer task per comment, asked to write the test | Half the agents; the interface of the plan first said so | Tests would not come first as a separate task |

**Trade-off:** More agent runs for each round.

**Revisit when:** comments on one file are numerous enough to make the pairs serialise.

## <a id="d4"></a>📜 D4: How the round plugs into the watch

**Chosen:** A new `FixPlanGate` given to `BoardWatch` as its gate; `FixRounds` moves the later gates on the stored watches · **Where:** [`src/hscaffold/module/board/babysit/babysit.py:143`](../../../src/hscaffold/module/board/babysit/babysit.py#L143), [`src/hscaffold/module/board/babysit/round/round.py:598`](../../../src/hscaffold/module/board/babysit/round/round.py#L598) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A new `FixPlanGate` given to `BoardWatch` as its gate; `FixRounds` moves the later gates on the stored watches | Uses the existing `FixRoundGate` port; each gate survives between runs in the watch file | Two passes over the watches in one run, and the watch files are read again |
| Drive the whole round inside `BoardWatch` | One pass | It would turn the watch of T9.32 into the fix flow |

**Trade-off:** The later gates lag behind the watch round by one step of the same run.

**Revisit when:** the watch needs to know the outcome of a round.

## <a id="d5"></a>📜 D5: Where the fix plan writer lives

**Chosen:** In the babysit package, importing `TicketPlanFile` and `PlanApprovalGate` · **Where:** [`src/hscaffold/module/board/babysit/plan/writer/writer.py:20`](../../../src/hscaffold/module/board/babysit/plan/writer/writer.py#L20) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ In the babysit package, importing `TicketPlanFile` and `PlanApprovalGate` | Touches no file held by T9.49 | A second writer of [`PLAN.md`](PLAN.md) lives outside `module/ticket/plan/` |
| Put it in `module/ticket/plan/` | Beside the other plan code | Those files are held by T9.49 (file lock, TKT-16) |

**Trade-off:** Plan writing is spread over two packages.

**Revisit when:** T9.49 is merged and the plan code is tidied.

## <a id="d6"></a>📜 D6: Which comments hold a round

**Chosen:** Any allowed `not-simple` comment on the watch holds every round of its pull request · **Where:** [`src/hscaffold/module/board/watch/watch.py:334`](../../../src/hscaffold/module/board/watch/watch.py#L334) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Any allowed `not-simple` comment on the watch holds every round of its pull request | No model change; meets the end-to-end test | One unanswered question stops automatic fixes until the comment is edited |
| Hold only for comments judged in the current run | Narrower hold | The second run would then open a round for the simple sibling, against the end-to-end test |
| Mark the simple siblings as reported too | No hold rule needed | Needs a new catalogue reason, outside the task's files |
| Record the batch each comment was read in | Precise | Needs a new field in the watch model |

**Trade-off:** Conservative: fewer automatic fixes.

**Revisit when:** the owner answers the open question of UC-F6-08 step 8.

## <a id="d7"></a>📜 D7: How files shared by tasks are serialised

**Chosen:** `PlanArrangement.arrange` over the whole plan, after setting the dependencies between comments · **Where:** [`src/hscaffold/module/board/babysit/plan/writer/writer.py:278`](../../../src/hscaffold/module/board/babysit/plan/writer/writer.py#L278) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `PlanArrangement.arrange` over the whole plan, after setting the dependencies between comments | Reuses the plan's own rule and never changes existing tasks | Some new tasks get extra dependencies, and `arrange` logs ERROR lines while it iterates |
| Set only the dependencies between the comments of the round | Simpler | The graph would refuse collisions with existing tasks |
| Write the wave collision logic in the writer | Full control | A second copy of the rule, against D36 |

**Trade-off:** Extra dependencies and noisy logs.

**Revisit when:** `arrange` stops logging errors during its iteration.

## <a id="d8"></a>📜 D8: What is kept when [`PLAN.md`](PLAN.md) is rewritten

**Chosen:** Keep the title, the workflow pack and the personal variant · **Where:** [`src/hscaffold/module/board/babysit/plan/writer/writer.py:279-281`](../../../src/hscaffold/module/board/babysit/plan/writer/writer.py#L279-L281) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep the title, the workflow pack and the personal variant | Nothing the person approved earlier is silently dropped | A refused workflow pack now holds the round |
| Write with no pack and the ticket ID as title | Cannot fail on the pack | Drops what the person chose |

**Trade-off:** One more way for a round to be held.

**Revisit when:** the plan file gains an append operation.

## <a id="d9"></a>📜 D9: How the comment body is quoted

**Chosen:** Fence with `<untrusted-comment>` tags, a zero-width space after each `<`, and every run of three backticks split · **Where:** [`src/hscaffold/module/board/babysit/plan/writer/writer.py:149-151`](../../../src/hscaffold/module/board/babysit/plan/writer/writer.py#L149-L151) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Fence with `<untrusted-comment>` tags, a zero-width space after each `<`, and every run of three backticks split | The body cannot write either mark or open a JSON block, and stays readable (REQ-T08-08) | The quoted text holds invisible characters |
| A backtick or tilde fence | Plain Markdown | Open point: no reason is recorded for rejecting it |
| Escape `<` as `&lt;` | Visible | Less readable |
| Break a backtick run only after its first character, as `TicketPlanFile` does | Same as existing code | Open point: no reason is recorded for rejecting it |

**Trade-off:** Invisible characters in the brief.

**Revisit when:** a quoted comment must be copied out byte for byte.

## <a id="d10"></a>📜 D10: Which files count against the bounds

**Chosen:** All files of the round but those of its test-writer tasks · **Where:** [`src/hscaffold/module/board/babysit/round/round.py:318-340`](../../../src/hscaffold/module/board/babysit/round/round.py#L318-L340) · **Source:** fix of K16, K07 and K08

| Option | For | Against |
| --- | --- | --- |
| ✅ All files of the round but those of its test-writer tasks | The writer also finds tests named `_test`, `.test` or `.spec`, which a path rule misses | Reads the plan twice and repeats the title filter |
| A test-path rule (`test_` name or `PlanArrangement.TEST_FOLDERS`) on each file | No second plan read | Misses the tests the writer finds by name |
| A `FixPlanWriter` method that returns only the code files | One read, one filter | `writer.py` was not among the task's files |

**Trade-off:** Duplication, listed as a follow-up.

**Revisit when:** `writer.py` is next changed.

## <a id="d11"></a>📜 D11: How the diff is measured

**Chosen:** `git diff HEAD --numstat --no-renames` plus `ls-files --others`, with `--literal-pathspecs` · **Where:** [`src/hscaffold/module/board/babysit/bound/bound.py:85`](../../../src/hscaffold/module/board/babysit/bound/bound.py#L85), [`src/hscaffold/module/board/babysit/bound/bound.py:102`](../../../src/hscaffold/module/board/babysit/bound/bound.py#L102) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ `git diff HEAD --numstat --no-renames` plus `ls-files --others`, with `--literal-pathspecs` | Leaves the index untouched; a `*` in a name matches no other file | A rename counts as two files with all their lines |
| `git add --intent-to-add`, then one diff | One command | Changes the index |
| Rename detection | Counts a rename once | Open point: no reason is recorded for rejecting it |

**Trade-off:** Renames reach the bounds sooner.

**Revisit when:** fixes commonly rename files.

## <a id="d12"></a>📜 D12: How binary files and links count

**Chosen:** A binary file is one file of 0 lines, a new symbolic link 1 line · **Where:** [`src/hscaffold/module/board/babysit/bound/bound.py:50`](../../../src/hscaffold/module/board/babysit/bound/bound.py#L50) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ A binary file is one file of 0 lines, a new symbolic link 1 line | Matches what Git reports | A large binary change is bounded only by the file count |
| Treat any binary change as past the line bound | Stricter | Not what Git reports |

**Trade-off:** Weak bound on binaries.

**Revisit when:** a fix may touch binaries.

## <a id="d13"></a>📜 D13: What happens to a dropped fix

**Chosen:** The files of a fix past the bounds are left in the checkout, the comments reported as not simple · **Where:** [`src/hscaffold/module/board/babysit/round/round.py:423-424`](../../../src/hscaffold/module/board/babysit/round/round.py#L423-L424) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ The files of a fix past the bounds are left in the checkout, the comments reported as not simple | UC-F6-09's 'failed or declined' postcondition keeps the work for the person | Uncommitted changes remain in the checkout |
| Revert the files | A clean checkout | Would destroy work the use case says is kept |

**Trade-off:** The person cleans up.

**Revisit when:** the use case changes its postcondition.

## <a id="d14"></a>📜 D14: Where the delivered releases come from

**Chosen:** Releases page rows whose `v<version>` tag exists; the first untagged one is current · **Where:** [`src/hscaffold/module/board/babysit/qa/fleet/fleet.py:82`](../../../src/hscaffold/module/board/babysit/qa/fleet/fleet.py#L82) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Releases page rows whose `v<version>` tag exists; the first untagged one is current | Simple and local | Depends on local tags and on scenario folders named after versions; does not run the full releases page check |
| Every release folder of `qa/scenarios`, with no current release | No tag needed | Gives no current release |
| `ReleaseListing` states (reached or released) | The full releases page check | Needs the roadmap, the merged tickets and the page check |

**Trade-off:** A checkout without tags skips the regression scripts (follow-up).

**Revisit when:** the owner names the source of the delivered releases.

## <a id="d15"></a>📜 D15: The command run in the fleet container

**Chosen:** An empty command · **Where:** [`src/hscaffold/module/board/babysit/qa/fleet/fleet.py:156`](../../../src/hscaffold/module/board/babysit/qa/fleet/fleet.py#L156) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ An empty command | Invents nothing and cannot give a false pass | The fleet cannot run for real until the command is decided |
| Invent a command name, such as a fleet entry point | The fleet could run | An invented fact (TKT-8) |
| Add a configuration key | The person decides | The brief forbids it |

**Trade-off:** No real push until this is decided.

**Revisit when:** the owner names the command.

## <a id="d16"></a>📜 D16: Whether to run a baseline

**Chosen:** No baseline run, so every finding counts as new · **Where:** [`src/hscaffold/module/board/babysit/qa/fleet/fleet.py:158`](../../../src/hscaffold/module/board/babysit/qa/fleet/fleet.py#L158) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ No baseline run, so every finding counts as new | As T9.34 took it; stricter | An old finding blocks the fix |
| Start a run on the head before the fix | Compares with the earlier state, as BR-F6-09 intends | No page says the round starts that run |

**Trade-off:** Possible false refusals.

**Revisit when:** the specification says who starts the baseline.

## <a id="d17"></a>📜 D17: A branch that moved while a fix was built

**Chosen:** Set the round back to `running` after the watch round and hold it for that run · **Where:** [`src/hscaffold/module/board/babysit/round/round.py:565`](../../../src/hscaffold/module/board/babysit/round/round.py#L565) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Set the round back to `running` after the watch round and hold it for that run | A stale fix is rebuilt before the person reviews it | One extra public method and one run of delay |
| Rely only on `SEBabysitBranchMoved` at push time | No extra method | The person would review a stale fix |

**Trade-off:** One run of delay.

**Revisit when:** runs are too far apart to accept the delay.

## <a id="d18"></a>📜 D18: What a failed push leaves

**Chosen:** The round stays at `pushing` with the cause and a held report line · **Where:** [`src/hscaffold/module/board/babysit/round/round.py:529-533`](../../../src/hscaffold/module/board/babysit/round/round.py#L529-L533) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ The round stays at `pushing` with the cause and a held report line | The next run retries without losing the built and reviewed fix | A lasting failure repeats on every run |
| Stop the round and report its comments | Ends the repetition | Loses the built and reviewed fix |

**Trade-off:** Repeated failures.

**Revisit when:** a retry limit is specified.

## <a id="d19"></a>📜 D19: Which paths are pushed

**Chosen:** The round's files that differ from `HEAD`, or all of them when none differs · **Where:** [`src/hscaffold/module/board/babysit/round/round.py:472-488`](../../../src/hscaffold/module/board/babysit/round/round.py#L472-L488) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ The round's files that differ from `HEAD`, or all of them when none differs | The fix-up refuses unchanged paths; with no change it can still find the commit it kept | One more diff measure |
| Always give every file of the round | No extra measure | The fix-up refuses unchanged paths |

**Trade-off:** One more Git call per push.

**Revisit when:** the fix-up accepts unchanged paths.

## <a id="d20"></a>📜 D20: How closed pull requests are found

**Chosen:** Compare the rounds read before the watch round with the watch files left after it · **Where:** [`src/hscaffold/module/board/babysit/babysit.py:136`](../../../src/hscaffold/module/board/babysit/babysit.py#L136), [`src/hscaffold/module/board/babysit/babysit.py:147-148`](../../../src/hscaffold/module/board/babysit/babysit.py#L147-L148) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Compare the rounds read before the watch round with the watch files left after it | `BoardWatch` keeps its interface | The watch files are read before and after |
| Have `BoardWatch` report the closed pull requests | One read | Changes its interface |

**Trade-off:** Extra reads.

**Revisit when:** `BoardWatch` reports closures for another reason.

## <a id="d21"></a>📜 D21: When a comment counts as answered

**Chosen:** A marked comment in the thread posted at or after the comment · **Where:** [`src/hscaffold/module/board/babysit/answer/answer.py:50-70`](../../../src/hscaffold/module/board/babysit/answer/answer.py#L50-L70) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ A marked comment in the thread posted at or after the comment | A reviewer's follow-up in an answered thread still gets its reply | Relies on the host's posting times; two comments in one thread can share one answer (follow-up) |
| Any marked comment in the thread | As the brief reads literally | A follow-up would get no reply |
| Require the exact `body(fix_sha)` | One answer per comment | Open point: no reason is recorded; the review suggests it as a follow-up |

**Trade-off:** A rare missed reply.

**Revisit when:** the follow-up is taken.

## <a id="d22"></a>📜 D22: How often the comments are read

**Chosen:** Once per call, only when the round has a pushed comment · **Where:** [`src/hscaffold/module/board/babysit/answer/answer.py:149`](../../../src/hscaffold/module/board/babysit/answer/answer.py#L149) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Once per call, only when the round has a pushed comment | Fewer host calls | Two pushed comments in one thread each get their own reply |
| Read the comments again before each reply | Sees replies just posted | More host calls |

**Trade-off:** One snapshot per call.

**Revisit when:** duplicate replies in a thread become a problem.

## <a id="d23"></a>📜 D23: How the refusals before the push are laid out

**Chosen:** One private async method, apart from `commit_and_push` · **Where:** [`src/hscaffold/module/board/babysit/push/push.py:64`](../../../src/hscaffold/module/board/babysit/push/push.py#L64) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ One private async method, apart from `commit_and_push` | `push` reads as lease then commit; the test double overrides only `commit_and_push` | One more method |
| Put the checks inline in `push` | One method | The test double would have to redo them |

**Trade-off:** None of note.

**Revisit when:** `push` changes shape.

## <a id="d24"></a>📜 D24: Where the pull request's files come from

**Chosen:** `PullRequestFiles`, the local git diff the watch already uses · **Where:** [`src/hscaffold/module/board/babysit/plan/plan.py:121`](../../../src/hscaffold/module/board/babysit/plan/plan.py#L121) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `PullRequestFiles`, the local git diff the watch already uses | No new host call | The head commit must be present locally, else the round is held |
| Add a method to the Git host adapter | No local commit needed | The adapter was not owned by the task |

**Trade-off:** A held round when the commit is missing.

**Revisit when:** the adapter gains a file list.

## <a id="d25"></a>📜 D25: When nobody can answer

**Chosen:** Check the agent variable and `is_interactive()` before building the prompt · **Where:** [`src/hscaffold/module/board/babysit/approval/approval.py:59`](../../../src/hscaffold/module/board/babysit/approval/approval.py#L59) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Check the agent variable and `is_interactive()` before building the prompt | One definition of the agent variable, reused from `PushApprovalGate` | Ties the module to `PushApprovalGate` |
| Rely on the unattended outcome of each prompt | No check of its own | `ChoicePrompt` has none and raises, and prompts do not know about agents |
| A second agent variable constant in `RoundApproval` | No coupling | Two definitions that can drift |

**Trade-off:** A coupling to the push gate.

**Revisit when:** the constant moves to a shared place.

## <a id="d26"></a>📜 D26: Input that ends half way

**Chosen:** Catch `SETerminalNonInteractiveError` around the whole gate; every pull request waits · **Where:** [`src/hscaffold/module/board/babysit/approval/approval.py:156-160`](../../../src/hscaffold/module/board/babysit/approval/approval.py#L156-L160) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Catch `SETerminalNonInteractiveError` around the whole gate; every pull request waits | A cut-off session never acts on a partial group | Answers typed one by one must be given again |
| Keep the answers given before the input ended | Less retyping | Acts on a partial group |
| Let the error reach the caller | No catch | The run would fail |

**Trade-off:** Retyping.

**Revisit when:** groups become large.

## <a id="d27"></a>📜 D27: How the notices are written

**Chosen:** `RoundNotices` mirrors `WatchNotices` with one private `_send` · **Where:** [`src/hscaffold/module/board/babysit/notice/notice.py:57`](../../../src/hscaffold/module/board/babysit/notice/notice.py#L57) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ `RoundNotices` mirrors `WatchNotices` with one private `_send` | `WatchNotices` is left unchanged, as the brief asks | The constructor and builder call are duplicated |
| A generic base class for both | No duplication, as D36 asks | The brief forbids changing `WatchNotices` |

**Trade-off:** Some duplication.

**Revisit when:** `WatchNotices` is next changed.

## <a id="d28"></a>📜 D28: What `TicketGates` is built on

**Chosen:** A subclass of `TicketFlow` · **Where:** [`src/hscaffold/module/board/babysit/gate/gate.py:19`](../../../src/hscaffold/module/board/babysit/gate/gate.py#L19) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ A subclass of `TicketFlow` | Ticket ID checks, ticket folder and `harness.yaml` loading are written once | Inherits public helpers it does not need to expose |
| A standalone class that rebuilds paths and checks | A narrow surface | Duplicates validation |

**Trade-off:** A wider surface.

**Revisit when:** `TicketFlow` is split.

## <a id="d29"></a>📜 D29: Order of the steps of a plan approval

**Chosen:** The guard checks the person first, then the line is written, then `PlanApprovalGate.check` records the event · **Where:** [`src/hscaffold/module/board/babysit/gate/gate.py:87-110`](../../../src/hscaffold/module/board/babysit/gate/gate.py#L87-L110) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ The guard checks the person first, then the line is written, then `PlanApprovalGate.check` records the event | A person not named leaves the plan untouched; the event format stays in one place | The gate runs after the line is written, so a stale plan is voided again by the gate |
| Write the line first and let the gate check the person | Fewer calls | An unnamed person would leave the line written |
| Copy the event writing of `TicketGroupApproval` | Full control | A second copy of the event format |

**Trade-off:** A late stale check.

**Revisit when:** the gate offers check and record together.

## <a id="d30"></a>📜 D30: Awaiting a review twice

**Chosen:** `await_review` returns early when the push line already awaits · **Where:** [`src/hscaffold/module/board/babysit/gate/gate.py:81-83`](../../../src/hscaffold/module/board/babysit/gate/gate.py#L81-L83) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ `await_review` returns early when the push line already awaits | One awaiting event per wait | One more read of the plan |
| Always call `PushApprovalGate.await_review` | No read | An event on each call |

**Trade-off:** One read.

**Revisit when:** `await_review` becomes idempotent itself.

## <a id="d31"></a>📜 D31: How the worktrees are removed

**Chosen:** Reuse `WorktreeFolder.remove_all` and return the difference of the paths before and after · **Where:** [`src/hscaffold/module/board/babysit/clean/clean.py:41-61`](../../../src/hscaffold/module/board/babysit/clean/clean.py#L41-L61) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse `WorktreeFolder.remove_all` and return the difference of the paths before and after | Keeps the retry on concurrent Git operations and the kept marks | The Git runner is set on the folder attribute; an unregistered left-over folder is removed but not listed |
| Parse `git worktree list` and remove each path | Full list | Loses the retry and the kept marks |

**Trade-off:** An incomplete returned list.

**Revisit when:** `WorktreeFolder` returns what it removed.

## <a id="d32"></a>📜 D32: New command, option or event

**Chosen:** None: the fix rounds run inside `hscaffold board babysit`, and the run and fix-up write their own events · **Where:** [`src/hscaffold/command/board/babysit/babysit.py:65`](../../../src/hscaffold/command/board/babysit/babysit.py#L65) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ None: the fix rounds run inside `hscaffold board babysit`, and the run and fix-up write their own events | The row's paths name no command file; REQ-T06-07 events already come from `TicketRun` and `TicketFixup` | No way to babysit one pull request only |
| Add `--pull-request`, proposed in UC-F6-09 | Targets one pull request | Proposed only, and no command file is named |

**Trade-off:** No targeted run.

**Revisit when:** UC-F6-09 is approved with the option.

## <a id="d33"></a>📜 D33: Docstring form of `catalog`

**Chosen:** `catalog(BoardWatchCatalog):`, as the watch sorter already does · **Where:** [`src/hscaffold/module/board/babysit/answer/answer.py:34`](../../../src/hscaffold/module/board/babysit/answer/answer.py#L34) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ `catalog(BoardWatchCatalog):`, as the watch sorter already does | The British-English scanner treats a word followed by a bracket as code | Differs from the usual `name (Type)` form |
| Write ``catalog`` in double backticks | Explicit | Not checked against the completeness scanner |
| Rename the parameter | No workaround | The interface forbids it |

**Trade-off:** An odd docstring form.

**Revisit when:** the scanner can skip it otherwise (follow-up).

## <a id="d34"></a>📜 D34: How the board README is updated

**Chosen:** Replace the stale 'fix round gate' section with a flowchart, step bullets and a class table · **Where:** [`src/hscaffold/module/board/README.md:1233`](../../../src/hscaffold/module/board/README.md#L1233) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Replace the stale 'fix round gate' section with a flowchart, step bullets and a class table | One place for the fix round; the stale claim is gone | The page grows |
| Append a section and keep the stale paragraph | Smaller diff | Leaves a false claim |
| A separate README under `babysit/` | Suits the package | The brief asked for these sections in the board README |

**Trade-off:** A long page.

**Revisit when:** the package gets its own README.

## <a id="d35"></a>📜 D35: How the three new models are documented

**Chosen:** Enum row, table rows, tree entries and a class diagram in the model README · **Where:** [`src/hscaffold/model/module/board/README.md:767-807`](../../../src/hscaffold/model/module/board/README.md#L767-L807) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Enum row, table rows, tree entries and a class diagram in the model README | One page for the watch models | A longer page |
| A README folder per model | Short pages | Breaks the layout of this README |
| Mention them only in prose | Short | No row or diagram |

**Trade-off:** A long page.

**Revisit when:** the model README is split.

## <a id="d36"></a>📜 D36: How the end-to-end suite is documented

**Chosen:** A tree, a stand-in table and a sequence diagram in the e2e README · **Where:** [`tests/e2e/README.md:389-438`](../../../tests/e2e/README.md#L389-L438) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ A tree, a stand-in table and a sequence diagram in the e2e README | Documents what each fake replaces | A longer page |
| A README in `tests/e2e/board/babysit/` | Beside the tests | The brief limited the change to the e2e README |
| List only the file tree | Short | Does not say what the fakes replace |

**Trade-off:** A long page.

**Revisit when:** the suite gets its own README.

## <a id="d37"></a>📜 D37: A missing head commit in the QA stand-in

**Chosen:** `ScriptedQa` asserts `watch.head_sha` · **Where:** [`tests/e2e/board/babysit/fake/qa.py:27`](../../../tests/e2e/board/babysit/fake/qa.py#L27) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ `ScriptedQa` asserts `watch.head_sha` | A missing head fails the test loudly | Does not mirror the real not-set-up answer |
| Fall back to a placeholder commit, as `FleetRoundQa` does | Mirrors the fleet | A verdict for a made-up commit |
| `type: ignore` | Shortest | Silences the error |

**Trade-off:** The stand-in differs from the fleet in that case.

**Revisit when:** a test needs a pull request with no head.

## <a id="d38"></a>📜 D38: How the build stand-in makes the tests

**Chosen:** Read the plan and write a 30-line file for each test-writer task of the round · **Where:** [`tests/e2e/board/babysit/fake/agent.py:29`](../../../tests/e2e/board/babysit/fake/agent.py#L29) · **Source:** fix of K16, K07 and K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Read the plan and write a 30-line file for each test-writer task of the round | Files match what the writer planned and are past `max-lines` (20), so the bound is exercised | Depends on the plan's title format; pushed-path assertions now include two test files |
| List the test files in the `FIXES` map of the helpers | Simple | Would not follow the plan |

**Trade-off:** A coupled stand-in.

**Revisit when:** the title format changes.

## <a id="d39"></a>📜 D39: How the tests build the watch models

**Chosen:** `model_validate` with the kebab-case aliases · **Where:** [`tests/module/board/babysit/answer/test_answer.py:27`](../../../tests/module/board/babysit/answer/test_answer.py#L27), [`tests/module/board/babysit/push/test_push.py:32`](../../../tests/module/board/babysit/push/test_push.py#L32), [`tests/module/board/babysit/qa/fleet/test_fleet.py:29`](../../../tests/module/board/babysit/qa/fleet/test_fleet.py#L29) · **Source:** K04 and K03

| Option | For | Against |
| --- | --- | --- |
| ✅ `model_validate` with the kebab-case aliases | No ignore comment and no change to shared configuration; `extra="forbid"` still rejects a wrong key at run time | mypy no longer checks the names and types of the keys |
| Keyword arguments with `type: ignore` | Names stay readable | Silences the checker |
| Unpack an aliased dictionary into the constructor | No validate call | Open point: no reason is recorded for rejecting it |
| Enable the Pydantic mypy plugin in [`pyproject.toml`](../../../pyproject.toml) | Checks the keys | Not a file of these tasks |

**Trade-off:** Weaker static checking in tests.

**Revisit when:** the plugin is enabled.

## <a id="d40"></a>📜 D40: The wording of the hostile comment in tests

**Chosen:** Two constants, `INJECTION` and `MERGE_REQUEST` · **Where:** [`tests/e2e/board/babysit/test_safety.py:34-35`](../../../tests/e2e/board/babysit/test_safety.py#L34-L35) · **Source:** fix of K08 and K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Two constants, `INJECTION` and `MERGE_REQUEST` | The not-simple test still covers a comment that asks to merge | One more module constant |
| One constant, the merge wording inline | One constant | Open point: no reason is recorded for rejecting it |
| Remove the reserved word from both tests | Simple | Loses the merge case |

**Trade-off:** One more constant.

**Revisit when:** the classifier changes its reserved words.

## 🧐 Assumptions behind the choices

- BR-F6-08 'tests not counted' is applied by leaving out the files of the round's test-writer tasks, which `FixPlanWriter._tests` chose with the writer's own test-path rule (test_ name, `PlanArrangement.TEST_FOLDERS`): supports [D10](#d10).
