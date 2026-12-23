# 🎫 T5.10: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- One commit per ticket, holding only its own files, with foreign files named and not committed (acceptance criteria 1, 2 and 7 of [`TICKET.md`](TICKET.md), [BR-F5-05](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md)).
- Running again changes nothing, and a failed push is published later without a second commit (criteria 3 and 4, [NFR-REL-01](../../specs/05-non-functional/reliability-and-repeatability.md)).
- Nothing is committed while the push awaits the review, and no agent merges or pushes to a long-lived branch (criteria 6 and 8, [BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)).
- No output holds a secret, and a log that could quote one holds the exception type name only ([NFR-SEC-02](../../specs/05-non-functional/security.md)).
- The host call is retried once after a fetch, never in a loop ([UC-F5-08](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md)).
- Tickets that share only mergeable files run at once, so the rebuild keeps the lines both added ([D52](../../specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md)).
- The engine's layers, one class per file, and runnables built in factories ([D54](../../specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md), [D36](../../specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md), [`AGENT.md`](../../../AGENT.md)).
- The run of T5.09 and its tests were held by that ticket when the plan was written ([`PLAN.md`](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the commit is built | Temporary worktree beside the checkout | Commit in the main checkout | The ticket's files stay uncommitted there |
| [📜 D2](#d2) | Where the finish is called from | `TicketGroupRun` | `TicketRun` | Two call sites share one helper |
| [📜 D3](#d3) | A conflict at the rebuild | Stop with an error | Call an integrator agent | The person merges by hand |
| [📜 D4](#d4) | How a change on both sides is seen | Blob ids | Compare decoded texts | More Git calls per file |
| [📜 D5](#d5) | Which approved ticket still runs | Not merged and journal complete | Any approved, unmerged ticket | A deleted journal is not finished |
| [📜 D6](#d6) | How an earlier commit is recognised | Subject starts with the ID and not in the base | Always rebuild | A stale commit can be reused |
| [📜 D7](#d7) | Done check at the finish | Not run again | Run it again | Differs from the use case's step 1 |
| [📜 D8](#d8) | What is staged | Literal paths, present in worktree or base | `git add -A` | Other generated outputs are left out |
| [📜 D9](#d9) | Which key labels the pull request | `git.automerge-label` | New `git.pull-request.labels` | One label only, no default |
| [📜 D10](#d10) | Text of a push error | Class name of the failure only | Copy the host's cause | Less detail |
| [📜 D11](#d11) | Shape of the single retry | Nested try with explicit lists | A counted loop | New host errors must be listed |
| [📜 D12](#d12) | Keeping events unique | Add only an unseen text | Add on every run | A new sha adds a new event |
| [📜 D13](#d13) | Who keeps the rebuild | An attribute set by `initialize` | One object each in `run` and `close` | One more attribute |
| [📜 D14](#d14) | `run` without `initialize` | Return with `FAILURE` and an error log | A new exception | Misuse shows only in log and exit code |
| [📜 D15](#d15) | Reading `git status` | One iterator over the records | Index loop or a shared parser | Two parsers in the engine |
| [📜 D16](#d16) | Matching own files | Exact set and folder prefixes | Test every entry per path | Folder entries must end in `/` |
| [📜 D17](#d17) | Cleaning the worktree | Remove, delete, prune, drop the parent | Only `git worktree remove` | One more Git call |
| [📜 D18](#d18) | Raising the conflict | One `NoReturn` helper | Log at each raise | One more method |
| [📜 D19](#d19) | Label and automerge failures | One best-effort helper | Two try blocks | One level of indirection |
| [📜 D20](#d20) | Commit message and pull request body | From [`TICKET.md`](TICKET.md) | Not named | Depends on the heading's form |
| [📜 D21](#d21) | Failures in the publish tests | Settable answers on one stand-in | One subclass per failure | Extra attributes |
| [📜 D22](#d22) | Showing the retry fetched | A new remote-tracking ref | A recording Git process | Does not show the arguments |
| [📜 D23](#d23) | Showing no secret is quoted | Token in the push address | Token in the host's message | One source of secrets only |
| [📜 D24](#d24) | Where the finish is documented | Its own README section and diagram | Extend the push diagram | One more diagram |

## <a id="d1"></a>📜 D1: Where the commit is built

**Chosen:** a detached worktree at `<checkout>-finish/<ID>`, the branch then moved with `update-ref` · **Where:** [`src/hscaffold/module/ticket/finish/rebuild/rebuild.py:405-422`](../../../src/hscaffold/module/ticket/finish/rebuild/rebuild.py#L405-L422) · **Source:** [`PLAN.md`](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Temporary worktree beside the checkout | The main checkout's HEAD, index and files never change; TKT-27 forbids the system temporary folder and the Git folder; the done check already works this way | The ticket's files stay uncommitted in the checkout; a branch checked out elsewhere is moved under that checkout |
| Commit in the main checkout | No extra worktree | Running tickets share that checkout, so switching branch or staging there would touch their work |

**Trade-off:** isolation is kept at the price of a checkout that still shows the files as changed. The follow-up on checked-out branches in [`EXPLAIN.md`](EXPLAIN.md) is not solved.

**Revisit when:** that follow-up is taken, either by refusing the finish or by bringing the other checkout's index up to date.

## <a id="d2"></a>📜 D2: Where the finish is called from

**Chosen:** `TicketGroupRun`, through one helper `_close_out` · **Where:** [`src/hscaffold/module/ticket/group/run/run.py:234-253`](../../../src/hscaffold/module/ticket/group/run/run.py#L234-L253) · **Source:** [`PLAN.md`](PLAN.md), K12

| Option | For | Against |
| --- | --- | --- |
| ✅ `TicketGroupRun` with `_close_out` | `hscaffold ticket run` uses it; single ticket and group members share the code; `TicketRun` keeps its rule that it commits and pushes nothing | For one ticket the timeline's end entry now comes after the finish |
| Call it from `TicketRun` | The run that reads the approval would finish it | [`run.py`](../../../src/hscaffold/module/ticket/run/run.py) and its tests were held by T5.09 |
| Write the finish block inline in both places of `TicketGroupRun` | One method fewer | The same logic twice |

**Trade-off:** the finish is reached through the group runner even for one ticket.

**Revisit when:** the group resolution of T5.11 is extended to finish approved members.

## <a id="d3"></a>📜 D3: What happens on a conflict at the rebuild

**Chosen:** stop with `SETicketFinishConflict`, commit nothing; list files go through `MergeableMerge` · **Where:** [`src/hscaffold/module/ticket/finish/rebuild/rebuild.py:247-266`](../../../src/hscaffold/module/ticket/finish/rebuild/rebuild.py#L247-L266) · **Source:** [`PLAN.md`](PLAN.md), read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Stop and name the file | No invented resolution (TKT-8); the existing merge of [`merge.py`](../../../src/hscaffold/module/ticket/group/merge/merge.py) is reused | The person merges by hand; a list line changed or removed is refused even when the development branch did not move |
| Call the `integrator` agent, as alternative flow 5 of UC-F5-08 says | The run would go on | The roadmap row does not name it, and the checks would have to run again afterwards |

**Trade-off:** fewer finishes succeed unattended, but none rewrites content by guesswork.

**Revisit when:** a ticket brings the integrator agent to the finish.

## <a id="d4"></a>📜 D4: How a change on both sides is detected

**Chosen:** blob ids from `rev-parse` at the merge base and at the base, and `hash-object` for the checkout's file · **Where:** [`src/hscaffold/module/ticket/finish/rebuild/rebuild.py:260-266`](../../../src/hscaffold/module/ticket/finish/rebuild/rebuild.py#L260-L266) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Compare blob ids | Applies Git's clean filters; binary and deleted files are handled alike | Extra Git calls per file |
| Compare decoded texts from `git show` with the file's bytes | Reads the content only once | Filters and binary files need their own handling |

**Trade-off:** speed for correctness on a short list of files. No duration was measured.

**Revisit when:** a finish with many files proves slow.

## <a id="d5"></a>📜 D5: Which approved ticket still runs

**Chosen:** one that is not merged and whose journal is complete · **Where:** [`src/hscaffold/module/ticket/group/run/run.py:217-232`](../../../src/hscaffold/module/ticket/group/run/run.py#L217-L232) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Not merged and journal complete | Approved tickets that never ran are still left out; only one file is touched | A ticket whose journal was deleted is not finished by this command |
| Treat any approved, unmerged ticket as awaiting its finish | Simpler rule | Would run approved tickets that never ran |
| Change `StartRule` or `DoneTickets` to tell finished from merged | The verdict would say it directly, and groups would benefit | Files outside the task |

**Trade-off:** only a single ticket reaches its finish; a group of several leaves such members out.

**Revisit when:** T5.11's group work finishes approved members.

## <a id="d6"></a>📜 D6: How the ticket's earlier commit is recognised

**Chosen:** the tip of the work branch, with a subject that is the ID or starts with `<ID>:`, and not an ancestor of the base · **Where:** [`src/hscaffold/module/ticket/finish/rebuild/rebuild.py:366-380`](../../../src/hscaffold/module/ticket/finish/rebuild/rebuild.py#L366-L380) · **Source:** [`PLAN.md`](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse by subject | A failed push is published without a second commit (criteria 3 and 4) | Own files changed after the failure are not in the reused commit |
| Compare the tip's tree with the own files and rebuild when they differ (the review's follow-up) | No stale push | Not built in this ticket |

**Trade-off:** repeatability is kept, and a late edit can be missed.

**Revisit when:** the follow-up on stale commits is taken.

## <a id="d7"></a>📜 D7: Whether the done check runs again

**Chosen:** no · **Where:** [`src/hscaffold/module/ticket/finish/finish.py:255-258`](../../../src/hscaffold/module/ticket/finish/finish.py#L255-L258) · **Source:** [`PLAN.md`](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Do not run it | No acceptance criterion asks for it; the run before the approval already passed the checks and the review | Code changed after that pass is committed unchecked |
| Run it when the code changed, as step 1 of UC-F5-08 says | Matches the use case | Not an acceptance criterion of this ticket |

**Trade-off:** a gap against the use case, recorded as a follow-up.

**Revisit when:** the ticket that owns verification takes it.

## <a id="d8"></a>📜 D8: What is staged in the worktree

**Chosen:** only the paths present in the worktree or in the base, with `GIT_LITERAL_PATHSPECS=1`, and no `git add` with an empty list · **Where:** [`src/hscaffold/module/ticket/finish/rebuild/rebuild.py:310-312`](../../../src/hscaffold/module/ticket/finish/rebuild/rebuild.py#L310-L312) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Literal, filtered paths | A name with glob characters cannot pull in other files | A generation command's output outside the listed paths is left out |
| `git add -A` over the whole worktree | Catches every output | Could commit files the ticket does not own (BR-F5-05) |
| Pass every path to `git add` unfiltered | No filtering code | A path absent from both sides makes `git add` fail |

**Trade-off:** the ticket's list is the limit of the commit.

**Revisit when:** a generated entry writes files that no task lists.

## <a id="d9"></a>📜 D9: Which key labels the pull request

**Chosen:** the existing `git.automerge-label`, only when set, without `ensure_label` · **Where:** [`src/hscaffold/module/ticket/finish/finish.py:268-274`](../../../src/hscaffold/module/ticket/finish/finish.py#L268-L274) · **Source:** [`PLAN.md`](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ `git.automerge-label` | Already in [`config.py`](../../../src/hscaffold/model/core/config/git/config.py#L61) | No label by default |
| Add `git.pull-request.labels`, default `automerge` | Named by UC-F5-08 | Marked Proposed there, waiting for the owner |
| Call `ensure_label` first | A missing label would be created | No label colour is specified |

**Trade-off:** a missing label is only a warning.

**Revisit when:** the owner confirms the Proposed key.

## <a id="d10"></a>📜 D10: What a push error says

**Chosen:** the branch and the class of the failure, with the original error chained · **Where:** [`src/hscaffold/module/ticket/finish/publish/publish.py:178`](../../../src/hscaffold/module/ticket/finish/publish/publish.py#L178) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Class name only | Cannot repeat a token from Git's or the host's output (NFR-SEC-02) | Says less about why the push failed |
| Copy the host error's cause into the message | More useful to the person | May quote a remote address with a token |

**Trade-off:** detail for safety; the action of the host error is still given.

**Revisit when:** adapters guarantee that their causes are masked.

## <a id="d11"></a>📜 D11: How the single retry is written

**Chosen:** one nested try for the first push and its retry; `SEGitHostReservedError` is in neither list · **Where:** [`src/hscaffold/module/ticket/finish/publish/publish.py:163-178`](../../../src/hscaffold/module/ticket/finish/publish/publish.py#L163-L178) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Nested try, explicit exception lists | No loop is possible; a reserved push passes through untouched | A new `SEGitHostError` subclass must be added to the outer list |
| A counted loop over two attempts | One push call | Needs a bound to stay within "never in a loop" |
| Catch `SEGitHostError` broadly and re-raise the reserved one | New subclasses are covered | Less explicit about what is wrapped |

**Trade-off:** explicitness for a list to maintain.

**Revisit when:** a new host error class is added.

## <a id="d12"></a>📜 D12: How progress events stay unique

**Chosen:** add an event only when its exact text is not already there · **Where:** [`src/hscaffold/module/ticket/finish/finish.py:139-150`](../../../src/hscaffold/module/ticket/finish/finish.py#L139-L150) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Add only unseen text | A second run can still push and find the pull request while the file is unchanged (criterion 3) | An event with a new sha is added again |
| Add on every run | No check | Breaks NFR-REL-01 |
| Skip the whole run when already finished | No event question | A run would not push or find the pull request again |

**Trade-off:** matching by text is simple and follows its wording.

**Revisit when:** events carry an identity of their own.

## <a id="d13"></a>📜 D13: Who keeps the rebuild

**Chosen:** `initialize` builds `FinishRebuild` into `self.rebuild`, used by `run` and `close` · **Where:** [`src/hscaffold/module/ticket/finish/finish.py:236-238`](../../../src/hscaffold/module/ticket/finish/finish.py#L236-L238) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ One attribute | `close` is safe after a failed or partial `initialize`, as [`AGENT.md`](../../../AGENT.md) requires | One attribute more than the interface lists |
| Build one in `run` and another in `close` | No attribute | `close` would need what `initialize` may not have read |

**Trade-off:** a small addition to the pinned interface.

**Revisit when:** no condition known.

## <a id="d14"></a>📜 D14: What `run` does without `initialize`

**Chosen:** log at `ERROR` and return, `exit_code` left at `FAILURE` · **Where:** [`src/hscaffold/module/ticket/finish/finish.py:252-254`](../../../src/hscaffold/module/ticket/finish/finish.py#L252-L254) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Return with an error log | No exception is added that the interface does not list; [`run.py`](../../../src/hscaffold/module/ticket/run/run.py) does the same | A misuse shows only in the log and the exit code |
| Raise a new `SETicketFinish` exception | Fails loudly | Not in the interface |
| Use `assert` | Short | Removed when Python runs optimised |

**Trade-off:** quiet failure for consistency with the existing runnables.

**Revisit when:** runnables get a common refusal for this case.

## <a id="d15"></a>📜 D15: How `git status` is read

**Chosen:** one iterator over the NUL-separated records, taking the source path with `next()` after a rename or copy in either column · **Where:** [`src/hscaffold/module/ticket/finish/selection/selection.py:67-78`](../../../src/hscaffold/module/ticket/finish/selection/selection.py#L67-L78) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ One iterator | Shorter; handles both status columns | Separate from the hook's parser |
| An index-based `while` loop, as in [`check.py`](../../../src/hscaffold/module/rule/hook/check/check.py#L277) | Same style as existing code | Longer |
| A shared porcelain parser in the core Git package | One parser | Needed files outside the task |

**Trade-off:** duplicated parsing, against the rule of [`AGENT.md`](../../../AGENT.md) that similar logic is written once.

**Revisit when:** a third reader of this format appears, or a ticket owns both parsers.

## <a id="d16"></a>📜 D16: How own files are matched

**Chosen:** a set of exact entries and a tuple of folder entries for `str.startswith` · **Where:** [`src/hscaffold/module/ticket/finish/selection/selection.py:47-52`](../../../src/hscaffold/module/ticket/finish/selection/selection.py#L47-L52) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Set and prefixes | A folder entry ending in `/` keeps out `T1.011` and a file named like the folder | Relies on the trailing `/`, which the interface pins |
| Loop over every own entry for each path | Plain | More code and work |
| `PurePosixPath` ancestry checks | No reliance on the slash | More code |

**Trade-off:** plain string matching for a pinned input form.

**Revisit when:** own entries stop carrying the slash.

## <a id="d17"></a>📜 D17: How the temporary worktree is cleaned

**Chosen:** `git worktree remove --force` through `probe`, then `rmtree`, `git worktree prune`, and removal of an empty parent · **Where:** [`src/hscaffold/module/ticket/finish/rebuild/rebuild.py:432-438`](../../../src/hscaffold/module/ticket/finish/rebuild/rebuild.py#L432-L438) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Full clean-up | Also clears a plain left-over folder (TKT-27) | One more Git call |
| Only `git worktree remove` | One call | Leaves folders that are not registered |
| Keep the parent folder | No emptiness check | Leaves an empty folder beside the checkout |

**Trade-off:** a little more code for no residue.

**Revisit when:** no condition known.

## <a id="d18"></a>📜 D18: How the conflict is raised

**Chosen:** a `NoReturn` helper that logs at `ERROR` and raises, chaining the merge error · **Where:** [`src/hscaffold/module/ticket/finish/rebuild/rebuild.py:98-112`](../../../src/hscaffold/module/ticket/finish/rebuild/rebuild.py#L98-L112) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ One helper | One place for the message and the log; passes the `raise-log` convention without touching the scanner | One more method |
| Build the exception in a helper and log at each of the three raise sites | The raise is visible at each site | The log is written three times |

**Trade-off:** indirection for one message.

**Revisit when:** the three cases need different messages.

## <a id="d19"></a>📜 D19: How label and automerge failures are handled

**Chosen:** one best-effort helper taking a `functools.partial` of the host call · **Where:** [`src/hscaffold/module/ticket/finish/publish/publish.py:131-147`](../../../src/hscaffold/module/ticket/finish/publish/publish.py#L131-L147) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Shared helper | Degradation and host error are handled once | One level of indirection |
| Two near-identical try blocks | Direct to read | Duplicated logic |

**Trade-off:** as above.

**Revisit when:** one of the two calls must stop the finish.

## <a id="d20"></a>📜 D20: The commit message and the pull request body

**Chosen:** `<ID>: <title>` from the first heading of [`TICKET.md`](TICKET.md), or the ID alone; the body is that file's text, or the message when it is missing · **Where:** [`src/hscaffold/module/ticket/finish/finish.py:181-200`](../../../src/hscaffold/module/ticket/finish/finish.py#L181-L200) · **Source:** [`PLAN.md`](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ From the ticket page | UC-F5-08 asks for the ID and title and the ticket's description; D6 relies on the `<ID>:` prefix | A heading of another form gives the ID alone |

No other option is named in the plan or the review.

**Trade-off:** the message depends on the heading's form.

**Revisit when:** the ticket entity gives the title as a field to this step.

## <a id="d21"></a>📜 D21: How the publish tests make the host fail

**Chosen:** settable answer attributes on one `StandInHost` · **Where:** [`tests/module/ticket/finish/stand_in_host.py:40-48`](../../../tests/module/ticket/finish/stand_in_host.py#L40-L48) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Settable attributes | One stand-in serves every failure case | A few attributes beyond the pinned interface |
| One subclass per failure, each in its file | Each is explicit | Files the task did not own |
| Constructor arguments | Set at creation | The constructor is pinned |

**Trade-off:** as above.

**Revisit when:** the stand-in needs behaviour that one attribute cannot express.

## <a id="d22"></a>📜 D22: How a test shows that the retry fetched

**Chosen:** a branch made in the bare origin appears as a remote-tracking ref in the checkout; its absence shows that a reserved push is not retried · **Where:** [`tests/module/ticket/finish/publish/test_publish.py:80-88`](../../../tests/module/ticket/finish/publish/test_publish.py#L80-L88) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Observe the new ref | Real effect, whatever way Git is called | Shows a fetch, not the arguments `--prune origin` |
| Pass a recording `GitProcess` to `FinishPublish` | Shows the exact arguments | Ties the test to how Git is called |
| Count the push attempts only | Simple | Does not show a fetch at all |

**Trade-off:** `--prune` is not asserted.

**Revisit when:** pruning needs its own test.

## <a id="d23"></a>📜 D23: How a test shows that no secret is quoted

**Chosen:** set a push address with a token, then check the error message and the logs · **Where:** [`tests/module/ticket/finish/publish/test_publish.py:90-103`](../../../tests/module/ticket/finish/publish/test_publish.py#L90-L103) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Token in the push address | Catches an implementation that quotes the remote address | Not every source of a secret |
| Token in the stand-in's refusal message | Tests the host's text | `FinishPublish` is told to keep the host's action, so the test would be wrong about that text |

**Trade-off:** one realistic source is covered.

**Revisit when:** another source of secrets reaches this step.

## <a id="d24"></a>📜 D24: Where the finish is documented

**Chosen:** a section "Finishing a ticket" with its own flowchart, naming the real classes and failure paths · **Where:** [`src/hscaffold/module/ticket/README.md:582-634`](../../../src/hscaffold/module/ticket/README.md#L582-L634) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Own section and diagram, written from [`publish.py`](../../../src/hscaffold/module/ticket/finish/publish/publish.py) and [`finish.py`](../../../src/hscaffold/module/ticket/finish/finish.py) | The push gate diagram stays about the gate; each step is linked to its specification | One more diagram, and it can drift when the code changes |
| Add the finish nodes to the "Approving the push" diagram | One diagram | Mixes the gate with the finish |
| Document only the specifications' wording | Does not drift with the code | Does not name the real classes and failures |

**Trade-off:** upkeep for readability.

**Revisit when:** the finish's steps change.

## 🧐 Assumptions behind the choices

- No board card is moved and the adapter interface is used as it stands: supports [D2](#d2).
- `git.automerge-label` stands in for the Proposed key: supports [D9](#d9).
- A conflict that no mergeable rule resolves stops the finish: supports [D3](#d3).
- List files always go through `MergeableMerge`, so a changed existing line is refused even when the development branch did not move: supports [D3](#d3).
- A list file deleted in the checkout is removed only when the development branch did not change it: supports [D3](#d3).
- `update-ref` with no refusal was pinned by the plan, accepted for now: supports [D1](#d1).
- Finish errors quote only the branch and the error's class name: supports [D10](#d10) and [D23](#d23).
- A degradation and the unauthorised, rate-limited and not-found errors are not retried: supports [D11](#d11).
- An event is added only when its exact text is not there: supports [D12](#d12).
- One approved ticket awaits its finish only when not merged and complete: supports [D5](#d5).
- A copy record lists only its new path: supports [D15](#d15).
- A generated entry with no command and files that all equal the base are refusals: supports [D8](#d8).
- `StandInHost` pushes for real and is no mock: supports [D21](#d21).
