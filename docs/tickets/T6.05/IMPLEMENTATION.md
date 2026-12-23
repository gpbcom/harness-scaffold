# 🎫 T6.05: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A branch is deleted only after a verified backup bundle exists, and nothing is deleted when the bundle fails ([BR-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md), acceptance criteria 2 and 6 of [TICKET.md](TICKET.md)).
- The main and development branches are never rewritten or deleted, even with `--force` ([BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)).
- One verdict per branch, from the four of [E-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md); the verdicts read Git only ([UC-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md)).
- On plain Git, branches are listed and deleted through Git alone ([REQ-T03-05](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md)).
- Identical verdicts on Windows, macOS and Linux ([Platforms](../../specs/05-non-functional/platforms.md#measure)).
- A command class holds no logic and calls a module; layers `command` to `model`; one class per file and per entity ([AGENT.md](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How "integrated" is detected | `git cherry` patch equivalence, plus own merge commits | Compare subjects | A squash of several commits is live, never deleted |
| [📜 D2](#d2) | What `--force` does | Widens nothing, prints the refusal, exits 1 | Refuse before any write | Merged branches are still deleted before the exit 1 |
| [📜 D3](#d3) | How uncommitted work is saved | A commit on a temporary index (`GIT_INDEX_FILE`), in the bundle | Leave it out of the backup | `GitProcess` gains an `environment` argument |
| [📜 D4](#d4) | What "done ticket" means | A commit of the base starts with its ID | Closed issue on the host | A ticket with a branch but no such commit stays open |
| [📜 D5](#d5) | Order of deletion for one branch | Host copy, worktree, local branch, tracking reference | Local first | A host refusal keeps the whole branch |
| [📜 D6](#d6) | `--rebase-live` | Local copies only, nothing pushed | Rebase then force-push | A live branch only on the host is skipped |
| [📜 D7](#d7) | Local and host copies that differ | One verdict, the one that keeps most | Two verdicts for one name | A branch with a stale copy is kept |
| [📜 D8](#d8) | Shallow clone | Not deepened; not comparable is live | Deepen the clone | A branch in a shallow clone is never pruned |
| [📜 D9](#d9) | Where the shared board code lives | `BoardFlow` base class, `module/board/flow.py` | Each command loads the config | Later board tickets extend one class |
| [📜 D10](#d10) | How the README describes "integrated" | No own commit marked `+` by `git cherry`, no own merge commit | Same subjects; full patch-id account | A slightly longer sentence |

## <a id="d1"></a>📜 D1: How "integrated" is detected

**Chosen:** patch equivalence through `git cherry` · **Where:** [`src/hscaffold/module/board/branch/repository/repository.py:235`](../../../src/hscaffold/module/board/branch/repository/repository.py#L235) and [`src/hscaffold/module/board/branch/judge/judge.py:144`](../../../src/hscaffold/module/board/branch/judge/judge.py#L144) · **Source:** PLAN.md assumption, UC-F6-05 non-functional note

| Option | For | Against |
| --- | --- | --- |
| ✅ `git cherry`, with the branch's own merge commits read apart | The non-functional note of UC-F6-05 asks for patch equivalence; a cherry-picked commit is found whatever its subject | `git cherry` leaves merge commits out and cannot match several commits squashed into one |
| Compare subjects | Simple | Two commits with one subject would be taken as the same; this is not what UC-F6-05 states |

**Trade-off:** a branch with merge commits of its own, or several commits squashed into one on the base, is live and never deleted: a branch is never lost on a false match.

**Revisit when:** squash merges become the norm and live branches pile up, so that a squash detection is worth its cost.

## <a id="d2"></a>📜 D2: What `--force` does

**Chosen:** widens nothing: it prints the refusal and exits 1 · **Where:** [`src/hscaffold/module/board/branch/prune/prune.py:200-203`](../../../src/hscaffold/module/board/branch/prune/prune.py#L200-L203) · **Source:** PLAN.md assumption (the person is to confirm)

| Option | For | Against |
| --- | --- | --- |
| ✅ Delete what the verdicts allow, print the refusal, exit 1 | BR-F6-04 and UC-F6-05 name `--force` but no page says what it widens, so the most conservative reading is that it widens nothing; the long-lived branches stay safe (acceptance criterion 3) | The command "refuses" yet still writes the bundle and deletes the merged branches first |
| Refuse before the bundle and any deletion | Matches a strict reading of "the command refuses" in 7b | Not built; the review lists it as a follow-up |

**Trade-off:** the protected branches are safe either way; the cost is a surprise for a person who expects `--force` to stop everything.

**Revisit when:** the person confirms the reading of 7b, or a page says what `--force` widens.

## <a id="d3"></a>📜 D3: How uncommitted work is saved

**Chosen:** a commit built on an index file of its own, kept under `refs/hscaffold-backup/` and put in the bundle · **Where:** [`src/hscaffold/module/board/branch/backup/backup.py:92`](../../../src/hscaffold/module/board/branch/backup/backup.py#L92), [`src/hscaffold/core/git/command/command.py:84`](../../../src/hscaffold/core/git/command/command.py#L84) · **Source:** PLAN.md (K01, K12, K18)

| Option | For | Against |
| --- | --- | --- |
| ✅ `GIT_INDEX_FILE` and `commit-tree` | The plan states that a worktree can be saved without touching its own index only this way; the status and index of the worktree stay as they were; works with no `user.name` | `GitCommand`, its factory and `GitProcess` gain an `environment` argument |
| Leave the uncommitted work out | No change to `core/git` | UC-F6-05 (step 6, 6b) wants the removed worktree's work in the backup |

**Trade-off:** files ignored by Git (a `.env`) are not in the bundle and are lost with the worktree; the README states it and a follow-up lists it.

**Revisit when:** a person loses ignored files to a prune.

## <a id="d4"></a>📜 D4: What "done ticket" means

**Chosen:** a commit of the base starts with the ticket ID · **Where:** [`src/hscaffold/module/board/branch/ticket/ticket.py:62`](../../../src/hscaffold/module/board/branch/ticket/ticket.py#L62) · **Source:** PLAN.md assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Subjects of the base | UC-F6-05 says the verdicts read Git only; UC-F5-08 makes the ticket ID the start of the commit message | A done ticket whose commit does not start with its ID is open |
| Closed issue (E-F5-01's other definition) | Matches the board | Needs the host, against "read Git only" |

**Trade-off:** a branch of an open ticket is kept (reason open) even when the ticket has no folder here; this is the conservative reading of A2 and A6.

**Revisit when:** T6.09 (the claim of another person) is merged.

## <a id="d5"></a>📜 D5: Order of deletion for one branch

**Chosen:** the host's copy, then the worktree, the local branch and the tracking reference · **Where:** [`src/hscaffold/module/board/branch/prune/prune.py:142`](../../../src/hscaffold/module/board/branch/prune/prune.py#L142) · **Source:** PLAN.md summary

| Option | For | Against |
| --- | --- | --- |
| ✅ Host first | A host refusal keeps the local branch and its worktree too, and the branch stays whole | A local failure after the host's deletion leaves the host without it (the bundle holds it) |
| Local first | A local problem stops before any remote change | A refusal by the host would leave a host branch with no local copy |

**Trade-off:** the bundle is the safety net after the host deletion.

**Revisit when:** a host cannot undo a deletion and the bundle is not enough.

## <a id="d6"></a>📜 D6: `--rebase-live`

**Chosen:** local copies only, nothing pushed, a conflict aborts and exits 1 · **Where:** [`src/hscaffold/module/board/branch/rebase/rebase.py:76`](../../../src/hscaffold/module/board/branch/rebase/rebase.py#L76) · **Source:** PLAN.md assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Rebase locally, no push | No page allows a force-push of a live branch | The host copy stays behind |
| Rebase and force-push | The host copy follows | Not allowed by any page |

**Trade-off:** a live branch only on the host, or one whose worktree holds uncommitted work, is reported and skipped.

**Revisit when:** a page allows a force-push of live branches.

## <a id="d7"></a>📜 D7: Local and host copies that differ

**Chosen:** one verdict, the one that keeps most (live, then abandoned, then merged) · **Where:** [`src/hscaffold/module/board/branch/judge/judge.py:205-207`](../../../src/hscaffold/module/board/branch/judge/judge.py#L205-L207) · **Source:** PLAN.md assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ The most conservative verdict | E-F6-02 gives one verdict per branch; no work is deleted | A branch with one stale copy is kept |
| One verdict per copy | Each copy judged on its own | Two rows for one name, against E-F6-02 |

**Trade-off:** keeping too much rather than deleting work.

**Revisit when:** persons complain of branches that never leave the table.

## <a id="d8"></a>📜 D8: Shallow clone

**Chosen:** nothing is deepened; a branch that cannot be compared is live with reason `not-comparable` and no action · **Where:** [`src/hscaffold/module/board/branch/judge/judge.py:158-159`](../../../src/hscaffold/module/board/branch/judge/judge.py#L158-L159) · **Source:** PLAN.md assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Do not deepen | UC-F6-05 A4 allows either; the command changes no history | Branches of a shallow clone cannot be pruned |
| Deepen the clone | More verdicts | A command that reads would write the clone |

**Revisit when:** shallow clones are the usual setting of CI runs that prune.

## <a id="d9"></a>📜 D9: Where the shared board code lives

**Chosen:** `BoardFlow`, a base of `BranchListing` and `BranchPrune` · **Where:** [`src/hscaffold/module/board/flow.py:17`](../../../src/hscaffold/module/board/flow.py#L17) · **Source:** read from the diff, PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ A shared flow | The board group does not exist yet (T6.01, T6.03, T6.04 are not built); the pattern is that of `module/ticket/flow.py`; classes sharing a method name share a base (AGENT.md) | A base that later tickets must keep generic |
| Each command loads `harness.yaml` | No shared class | Duplicated refusals for a missing file or a module that is off |

**Revisit when:** T6.01 to T6.04 add commands with other needs.

## <a id="d10"></a>📜 D10: How the README describes "integrated"

**Chosen:** "no own commit marked `+` by `git cherry`, plus no own merge commit" · **Where:** [`src/hscaffold/module/board/README.md`](../../../src/hscaffold/module/board/README.md) (the verdict list) · **Source:** K23

| Option | For | Against |
| --- | --- | --- |
| ✅ The code's rule | Matches [`repository.py:235-257`](../../../src/hscaffold/module/board/branch/repository/repository.py#L235-L257) exactly | A slightly longer sentence |
| Keep "same subjects" | Shorter | Wrong: the subjects are not compared |
| Describe patch-id matching in full | Complete | Too long for a README |

**Revisit when:** D1 changes.

## 🧐 Assumptions behind the choices

None were reported by the reviewer. The assumptions of PLAN.md (the person to confirm the reading of `--force`) support [D2](#d2).
