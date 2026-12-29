# 🎫 T9.60: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The fix-up is one commit of the named paths on the same pull request, the first commit unchanged, never force-pushed: criteria 1 and 7 of [TICKET.md](TICKET.md).
- Nothing is committed when the check fails, and the checks run again before the finish's commit: criteria 3 and 10 of [TICKET.md](TICKET.md).
- A second run does nothing twice (NFR-REL-01, [reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)).
- The same behaviour on Windows, macOS and Linux (NFR-PLAT-01, [platforms](../../specs/05-non-functional/platforms.md#measure)).
- A person, not an agent, pushes ([BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)), and no path held by another open ticket is committed ([BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)).
- The command is taken as the proposed [UC-F5-13](../../specs/02-functional/f05-tickets/use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md) writes it, still waiting for the owner's confirmation.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the fix-up commit reaches the branch | One new commit; a merge commit when the branch conflicts | Rebase or rebuild the branch | The branch may hold a merge commit |
| [📜 D2](#d2) | Where the commit is made | A temporary worktree, or the ticket's own one | Commit in the main checkout | Extra Git work and a refusal when the main checkout is on the branch |
| [📜 D3](#d3) | How often the done check runs in the finish | Each time the commit is still to be made | Reuse the verdict of the last pass | A check runs again even when no code changed |
| [📜 D4](#d4) | What the finish lock covers | The commit and the push; the check runs before it | Hold the lock during the check too | Code can change between the check and the commit |
| [📜 D5](#d5) | Detecting a conflict with the development branch | `git merge-tree --write-tree` | Ask the Git host | Judged on the last fetch |
| [📜 D6](#d6) | A host with no pull requests | Warn and go on | Refuse the fix-up | No check that a pull request is open |
| [📜 D7](#d7) | Refusing agents | Refuse when `HSCAFFOLD_AGENT` is set | No guard in the command | Relies on the variable being set |
| [📜 D8](#d8) | How `ticket diff` prints | `TerminalConsole.write` | `console.text` | The terminal wraps long lines visually |
| [📜 D9](#d9) | How the terminal case is tested | A real console on a `StringIO` posing as a terminal | A stub console or a pseudo-terminal | Patches `isatty` |
| [📜 D10](#d10) | Order of the manual sections | Fix-up and diff after Run, before the group | Append them at the end | The group section moves down |

## <a id="d1"></a>📜 D1: How the fix-up commit reaches the branch

**Chosen:** a new commit above the pushed ones, with a merge of the development branch first when it conflicts · **Where:** [`src/hscaffold/module/ticket/finish/fixup/commit/commit.py:472`](../../../src/hscaffold/module/ticket/finish/fixup/commit/commit.py#L472) · **Source:** plan and [BR-F5-05](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ New commit, merge when conflicting | Acceptance criteria 1 and 7: the first commit is unchanged and nothing is force-pushed | The ticket can hold a second commit and a merge commit |
| Rebase or rebuild the branch, as the finish rebuilds its commit | Keeps one commit per ticket | Needs a force push of an open pull request, which criterion 7 forbids |

**Trade-off:** the one-commit shape of a ticket is given up for a history that is never rewritten.

**Revisit when:** a rule or decision allows rewriting a ticket branch.

## <a id="d2"></a>📜 D2: Where the commit is made

**Chosen:** the ticket's own worktree when it holds the branch, else a temporary worktree and `update-ref` · **Where:** [`src/hscaffold/module/ticket/finish/fixup/commit/commit.py:509`](../../../src/hscaffold/module/ticket/finish/fixup/commit/commit.py#L509) · **Source:** read from the diff and the plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Own or temporary worktree | The main checkout's HEAD, index and files never change, which matters while several tickets share it ([TKT-16](../../harness/rules/tkt-16.md)) | Files are copied into the worktree; a main checkout on the ticket's branch is refused ([`src/hscaffold/module/ticket/finish/fixup/commit/commit.py:244`](../../../src/hscaffold/module/ticket/finish/fixup/commit/commit.py#L244)) |
| Switch the main checkout to the branch and commit there | No copy | Changes the checkout other running tickets use |

**Trade-off:** some copying and one more refusal, to leave the shared checkout untouched.

**Revisit when:** tickets no longer share a checkout.

## <a id="d3"></a>📜 D3: How often the done check runs in the finish

**Chosen:** run it whenever no commit of the ticket exists and an own file changed, never once the commit exists · **Where:** [`src/hscaffold/module/ticket/finish/finish.py:315-317`](../../../src/hscaffold/module/ticket/finish/finish.py#L315-L317) · **Source:** plan assumption on criterion 10

| Option | For | Against |
| --- | --- | --- |
| ✅ Always before the commit | The most conservative reading of criterion 10 ([TKT-8](../../harness/rules/tkt-8.md)); no record says which code a verdict passed | Repeats a check that may already have passed |
| Reuse the passed verdict and void it on a change | Saves a full check | Belongs to T9.59, out of scope in [TICKET.md](TICKET.md) |

**Trade-off:** time, in exchange for never committing unchecked code. With no changed own file the check is skipped, since it would write evidence that the commit would then hold.

**Revisit when:** T9.59 records which code each verdict passed.

## <a id="d4"></a>📜 D4: What the finish lock covers

**Chosen:** a `FileLock` at `hscaffold/finish.lock` in the common Git directory, waited for 60 s, taken after the check, with the commit looked for again under it · **Where:** [`src/hscaffold/module/ticket/finish/finish.py:315-319`](../../../src/hscaffold/module/ticket/finish/finish.py#L315-L319) · **Source:** plan (no finish lock existed) and read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Lock after the check | The lock is held only for the commit and the push, so a second finish does not wait out a long check with a 60 s limit | The files read by the check are not frozen until the commit |
| Take the lock before the check | The checked code and the committed code are closer together | A check can far exceed `LOCK_TIMEOUT_S` ([`src/hscaffold/module/ticket/finish/finish.py:97`](../../../src/hscaffold/module/ticket/finish/finish.py#L97)), so the other run would fail |

**Trade-off:** a small window between check and commit. Nothing in the diff measures it.

**Revisit when:** a finish is found to commit code other than the code it checked.

## <a id="d5"></a>📜 D5: Detecting a conflict with the development branch

**Chosen:** merge the branch and `origin/<development>` in memory with `git merge-tree` · **Where:** [`src/hscaffold/module/ticket/finish/fixup/commit/commit.py:451`](../../../src/hscaffold/module/ticket/finish/fixup/commit/commit.py#L451) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Local merge-tree | Changes no file and works with any host | Sees only what was fetched |
| Read a mergeable state from the host | What the host shows the person | The `PullRequest` model has no mergeable state |

**Trade-off:** the answer is as fresh as the fetch of `verify`.

**Revisit when:** the Git host interface gives a mergeable state.

## <a id="d6"></a>📜 D6: A host with no pull requests

**Chosen:** log a warning and push after the branch checks · **Where:** [`src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py:209-211`](../../../src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py#L209-L211) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Go on | The finish does the same when the host opens no pull request; the pushed and unmerged checks still hold | An open pull request is not verified |
| Refuse | Criterion 4 would be enforced by a pull request in every case | Such a project could never fix up a ticket |

**Trade-off:** one check is lost on such a host.

**Revisit when:** every supported host has pull requests.

## <a id="d7"></a>📜 D7: Refusing agents

**Chosen:** reuse `PushApprovalGate.AGENT_VARIABLE` · **Where:** [`src/hscaffold/module/ticket/finish/fixup/fixup.py:163-168`](../../../src/hscaffold/module/ticket/finish/fixup/fixup.py#L163-L168) · **Source:** plan assumption, [BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse on the variable | The same signal the push approval uses | A process started without it is not detected |
| No guard, only the instruction that a person runs it | Less code | BR-F5-07 would have no enforcement in the command |

**Trade-off:** the guard is only as strong as the variable. The verified assignee of BR-F5-11 is not checked, since no criterion asks for it.

**Revisit when:** the engine gains a stronger way to tell a person from an agent.

## <a id="d8"></a>📜 D8: How `ticket diff` prints

**Chosen:** write the diff verbatim · **Where:** [`src/hscaffold/module/ticket/push/diff/diff.py:92`](../../../src/hscaffold/module/ticket/push/diff/diff.py#L92) · **Source:** fix task of the review (FIX-K14+K06)

| Option | For | Against |
| --- | --- | --- |
| ✅ `write` | Indentation, context-line spaces and long lines stay intact, as criterion 11 and UC-F5-07 need | Plain mode still removes ESC and CR, and characters the encoding cannot hold are replaced |
| `console.text`, as the plan pinned | Matches the plan's interface | Wraps at the terminal width, which broke the diff on an interactive terminal |
| A new verbatim method on `TerminalConsole` | Would name the intent | Outside the files of the fix task |

**Trade-off:** long lines are wrapped by the terminal, not by the program.

**Revisit when:** other commands need verbatim output with its own name.

## <a id="d9"></a>📜 D9: How the terminal case is tested

**Chosen:** a real `TerminalConsole` and `ModeProbe`, `isatty` patched, `COLUMNS=80`, the whole output compared · **Where:** [`tests/module/ticket/push/diff/test_diff.py:83`](../../../tests/module/ticket/push/diff/test_diff.py#L83) · **Source:** fix task of the review (FIX-K14+K06)

| Option | For | Against |
| --- | --- | --- |
| ✅ Patched `StringIO` | Goes through the wrapping path, needs no pty so it is portable, as the console tests already do | Relies on patching `isatty` |
| A stub console recording which method was called | Simple | Would not show that the output is unchanged |
| A real pseudo-terminal | The truest terminal | Not portable to Windows, which the platforms measure covers |

**Trade-off:** a patched method in a test.

**Revisit when:** the console changes how it detects a terminal.

## <a id="d10"></a>📜 D10: Order of the manual sections

**Chosen:** put them in the command order of the group's help · **Where:** [`docs/manual/f05-tickets.md:138-204`](../../../docs/manual/f05-tickets.md#L138-L204) · **Source:** task K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Help order | Keeps the per-command sections in the order of the help and the introduction | Moves the group section further down |
| Append after the group section | Smaller diff | The page no longer follows the help order |

**Trade-off:** a longer scroll to the group section.

**Revisit when:** the group's help order changes.

## 🧐 Assumptions behind the choices

None. The reviewer reported no accepted assumption; the assumptions named as sources above are those written in [PLAN.md](PLAN.md).
