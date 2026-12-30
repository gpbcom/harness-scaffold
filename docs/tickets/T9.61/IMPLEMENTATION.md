# 🎫 T9.61: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Every Git call goes through one class of `core`, with no shell, no standard input, no prompt and untranslated messages ([REQ-T03-09](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md), criteria 1 to 6 of [TICKET.md](TICKET.md)).
- No credential is logged ([REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- The main and development branches are never rebased, reset or force-pushed, and a work branch with commits of its own is not moved ([BR-F5-16](../../specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md)).
- The session hook returns at once ([REQ-T13-01](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)).
- A second run changes nothing and creates no second item ([NFR-REL-01](../../specs/05-non-functional/reliability-and-repeatability.md#measure)).
- A folder holds at most five Python files, and a command class holds no logic ([`AGENT.md`](../../../AGENT.md)).
- The labels and assignees a person added to a board item are kept ([UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md), alternative flow 3a).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Refresh: a second run of the creation, or a flow of its own | `BoardCreation` for both | A separate flow | `create` also updates |
| [📜 D2](#d2) | How a changed page is detected | Compare with the register | Read each item | Edits on the tool stay |
| [📜 D3](#d3) | Which links a refresh changes | Add blocked-by links only | Re-link and unlink | Stale links |
| [📜 D4](#d4) | How the labels and assignees are kept | Send `[]` | Read then write back | Relies on every adapter |
| [📜 D5](#d5) | How the register takes the new record | Replace in place | Remove and append | A write per item |
| [📜 D6](#d6) | Where the `refresh` command lives | `CreateCommand` | A new class | Shared help text |
| [📜 D7](#d7) | Where the fast-forward is done and how | `merge --ff-only` | Autostash | Dirty branches stay behind |
| [📜 D8](#d8) | Which branch is the shared work branch | Checked-out branch | Named branch or main worktree | Worktree branches move too |
| [📜 D9](#d9) | When the fast-forward runs | With `--rebase-live` | Every prune | Dry run is silent on it |
| [📜 D10](#d10) | What the `sync-branches` hook runs by default | Console script on the `PATH` | No default | Depends on the `PATH` |
| [📜 D11](#d11) | How the setup and the backlog start Git | Command in setup, process in backlog | `GitProcess` everywhere | Two entry points |
| [📜 D12](#d12) | How the listing of the backlog is decoded | Strict UTF-8 | `surrogateescape` | Fallback for one bad name |
| [📜 D13](#d13) | Where a missing credential is recognised | Match in `GitProcess` | In `GitCommand` | A list of Git texts |
| [📜 D14](#d14) | How the rule that only `core/git/` starts Git is checked | Scanner on `git` literals | Ban all process starts | Heuristic |
| [📜 D15](#d15) | Where `refresh` is documented in the manual | Inside the create section | New section | Longer section |

## <a id="d1"></a>📜 D1: Refresh: a second run of the creation, or a flow of its own

**Chosen:** `refresh` and `create` both run `BoardCreation` · **Where:** [`src/hscaffold/command/board/create.py:93`](../../../src/hscaffold/command/board/create.py#L93) and [`src/hscaffold/module/board/board/creation/creation.py:353-362`](../../../src/hscaffold/module/board/board/creation/creation.py#L353-L362) · **Source:** plan (K15, K16)

| Option | For | Against |
| --- | --- | --- |
| ✅ `BoardCreation` updates changed items after creating the missing ones | [UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md) calls `refresh` "the same command run again"; one place reads the roadmap and writes the register. | `board create` now also updates changed items, and its name does not say so. |
| A separate refresh flow | `create` would keep doing only what its name says. | It would repeat the access check, the reading of the roadmap and the creation of new items, which AGENT.md asks to write once. |

**Trade-off:** `create` run again can rewrite the title and body of items.

**Revisit when:** The specification gives `create` and `refresh` different behaviour.

## <a id="d2"></a>📜 D2: How a changed page is detected

**Chosen:** compare title, parent and prerequisites with the register · **Where:** [`src/hscaffold/module/board/board/creation/creation.py:167-174`](../../../src/hscaffold/module/board/board/creation/creation.py#L167-L174) · **Source:** plan (K15)

| Option | For | Against |
| --- | --- | --- |
| ✅ Compare with the register | No call to the tool per item, and these fields make up the title and body the engine writes. A second run finds nothing. | An item edited on the tool is not restored. The milestone is not compared (read from the diff). |
| Read each item from the tool and compare its title and body | Would also see an edit made on the tool. | One read per item on every run, and each tool may return the text in its own form. |

**Trade-off:** Only changes of the roadmap reach the board.

**Revisit when:** Edits on the tool must be overwritten, or a milestone must follow a moved ticket.

## <a id="d3"></a>📜 D3: Which links a refresh changes

**Chosen:** add the new blocked-by links only · **Where:** [`src/hscaffold/module/board/board/creation/creation.py:287-290`](../../../src/hscaffold/module/board/board/creation/creation.py#L287-L290) · **Source:** plan (K15), read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Add new blocked-by links, remove and re-link nothing | Conservative: nothing on the board is taken away (TICKET assumption, TKT-8). | A removed prerequisite keeps its link, and a moved ticket keeps its old parent link (follow-up K13). |
| Re-link the parent and remove stale links | The board would match the roadmap. | The plan did not ask for it, and no unlink operation is declared in the adapter's base class. |

**Trade-off:** Links can fall behind the roadmap, and the register no longer shows that they did.

**Revisit when:** A ticket is moved to another epic, or the follow-up is taken.

## <a id="d4"></a>📜 D4: How the labels and assignees are kept

**Chosen:** send `[]` as labels and never call `assign` · **Where:** [`src/hscaffold/module/board/board/creation/creation.py:283`](../../../src/hscaffold/module/board/board/creation/creation.py#L283) · **Source:** plan (K15)

| Option | For | Against |
| --- | --- | --- |
| ✅ Pass no labels and rely on each adapter keeping what is there | The GitHub adapter's `update_item` documents that it keeps added labels and assignees, in [`src/hscaffold/extension/adapter/pm/github/github.py:813-814`](../../../src/hscaffold/extension/adapter/pm/github/github.py#L813-L814); the review found the adapters keep them. | The guarantee lives in each adapter, not in the flow. |
| Read the item first and send its labels back | The flow would hold the guarantee itself. | One more call per changed item, and a label added between the read and the write could be lost. |

**Trade-off:** Each new adapter must keep labels on update.

**Revisit when:** An adapter replaces labels with the ones given.

## <a id="d5"></a>📜 D5: How the register takes the new record

**Chosen:** `BoardRegister.replaced`, written after each update · **Where:** [`src/hscaffold/model/module/board/register/register.py:130-140`](../../../src/hscaffold/model/module/board/register/register.py#L130-L140) and [`src/hscaffold/module/board/board/creation/creation.py:293-294`](../../../src/hscaffold/module/board/board/creation/creation.py#L293-L294) · **Source:** plan (K14, K15)

| Option | For | Against |
| --- | --- | --- |
| ✅ Replace in place | The tracked board file keeps the roadmap order, and a run that stops half way keeps its updates. | One more method on the model and one file write per item. |
| Remove the record and add it at the end | Uses the existing `added`. | The file's order would change on each refresh, giving noisy diffs. |

**Trade-off:** A file write per changed item.

**Revisit when:** A board is large enough that the writes are slow.

## <a id="d6"></a>📜 D6: Where the `refresh` command lives

**Chosen:** in `CreateCommand`, beside `create` · **Where:** [`src/hscaffold/command/board/create.py:62-63`](../../../src/hscaffold/command/board/create.py#L62-L63) · **Source:** plan (K16)

| Option | For | Against |
| --- | --- | --- |
| ✅ Register it in `CreateCommand` | The command folder already holds five Python files, and another command class there already registers two commands. | A class named for `create` also serves `refresh`, and reuses its `--dry-run` help, which names creations only (follow-up). |
| A new command class in a sub-folder | One command, one class, with its own help. | Needs a new folder and moved files under the five-file limit of AGENT.md. |

**Trade-off:** A slightly misleading class name.

**Revisit when:** The board commands are split into sub-folders.

## <a id="d7"></a>📜 D7: Where the fast-forward is done and how

**Chosen:** a `BranchForward` class running `merge --ff-only` with autostash off, after the rebase · **Where:** [`src/hscaffold/module/board/branch/forward/forward.py:83-96`](../../../src/hscaffold/module/board/branch/forward/forward.py#L83-L96) and [`src/hscaffold/module/board/branch/prune/prune.py:227-230`](../../../src/hscaffold/module/board/branch/prune/prune.py#L227-L230) · **Source:** plan (K12)

| Option | For | Against |
| --- | --- | --- |
| ✅ `merge --ff-only` with `merge.autoStash=false` | Git itself refuses to overwrite uncommitted work, whatever the person's settings; the branch can only move forward. | A dirty branch that would be touched stays behind, and is only reported as skipped. |
| Autostash, fast-forward, then restore | The branch would follow develop even with uncommitted work. | A restore can conflict, and no page allows it: the ticket takes the conservative option. |
| Do it inside `BranchRebase` | No new class. | That flow works in worktrees and never touches the main checkout, while this one moves the checked-out branch. |

**Trade-off:** A branch with conflicting uncommitted work is not synchronised.

**Revisit when:** A specification says what to do with a dirty, behind branch.

## <a id="d8"></a>📜 D8: Which branch is the shared work branch

**Chosen:** whatever non-protected branch is checked out in the prune's folder · **Where:** [`src/hscaffold/module/board/branch/forward/forward.py:84-87`](../../../src/hscaffold/module/board/branch/forward/forward.py#L84-L87) · **Source:** plan (K12), reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ The checked-out branch | Matches the parity row, "a fast-forward of the checked-out branch", and needs no new setting. | A linked worktree's feature branch moves too, and no lock is taken against a ticket's work (follow-up K12). |
| Name the shared branch, or resolve the main worktree | Only the intended branch would move. | The plan took the checked-out branch; the review leaves this to a follow-up. |

**Trade-off:** The fast-forward can apply to a branch other than the shared one.

**Revisit when:** The engine's ticket locks exist, or a linked worktree is moved unwanted.

## <a id="d9"></a>📜 D9: When the fast-forward runs

**Chosen:** with `--rebase-live` only, never in a dry run · **Where:** [`src/hscaffold/module/board/branch/prune/prune.py:223-230`](../../../src/hscaffold/module/board/branch/prune/prune.py#L223-L230) · **Source:** plan (K12)

| Option | For | Against |
| --- | --- | --- |
| ✅ Part of `--rebase-live` | The hook's synchronisation uses that option, so one command prunes, rebases and fast-forwards, and a plain prune moves no branch. | The option now does more than its name says. |
| On every prune | No option to remember. | A plain prune would move the checked-out branch without being asked. |

**Trade-off:** A dry run does not say that the branch would be fast-forwarded (read from the diff).

**Revisit when:** A separate synchronisation command is specified.

## <a id="d10"></a>📜 D10: What the `sync-branches` hook runs by default

**Chosen:** `hscaffold board prune --rebase-live`, found on the `PATH` · **Where:** [`src/hscaffold/module/rule/hook/guard/branch/branch.py:40`](../../../src/hscaffold/module/rule/hook/guard/branch/branch.py#L40) and [`src/hscaffold/module/rule/hook/guard/branch/branch.py:52`](../../../src/hscaffold/module/rule/hook/guard/branch/branch.py#L52) · **Source:** plan (K13)

| Option | For | Against |
| --- | --- | --- |
| ✅ The console script name | [REQ-T13-01](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) asks for this synchronisation, the command stays injectable, and the job already runs it in the background. | It needs `hscaffold` on the `PATH` where the hook runs. No page names the program. |
| No default, as before | Nothing starts unasked. | The parity row and criterion 9 would stay unmet. |

**Trade-off:** A session in which `hscaffold` is not on the `PATH` does not synchronise.

**Revisit when:** The hooks are given the path of the installed program.

## <a id="d11"></a>📜 D11: How the setup and the backlog start Git

**Chosen:** `GitCommand` directly in the setup, `GitProcess` in the backlog · **Where:** [`src/hscaffold/module/setup/check/machine/machine.py:115`](../../../src/hscaffold/module/setup/check/machine/machine.py#L115), [`src/hscaffold/module/setup/generation/repository/init.py:72`](../../../src/hscaffold/module/setup/generation/repository/init.py#L72) and [`src/hscaffold/module/rule/pack/backlog/backlog.py:211`](../../../src/hscaffold/module/rule/pack/backlog/backlog.py#L211) · **Source:** plan (K10, K11), read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ `GitCommand` for `git --version` and `git init` | Keeps their own time limits (ten and sixty seconds) and their own messages and exit code handling. | Two call sites handle the exit code themselves. `MachineProbe` is left unused (follow-up). |
| `GitProcess` everywhere | One error path, with the credential action. | Its limit is 120 seconds and it raises on a non-zero exit, so the setup would have to change its limits and messages. |

**Trade-off:** Two entry points to Git remain, both ending in `GitCommand`.

**Revisit when:** The setup needs the same error handling as the orchestrator.

## <a id="d12"></a>📜 D12: How the listing of the backlog is decoded

**Chosen:** raw bytes, decoded as strict UTF-8 · **Where:** [`src/hscaffold/module/rule/pack/backlog/backlog.py:210-220`](../../../src/hscaffold/module/rule/pack/backlog/backlog.py#L210-L220) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ `call_bytes` and a strict decode | A name that is not UTF-8 is detected, and the folders are walked instead, as when the output could not be trusted before. | One more `except` branch. |
| `call`, which decodes with `surrogateescape` | Shorter. | A name that is not UTF-8 would enter the list with surrogate characters instead of triggering the fallback. |

**Trade-off:** A single such name makes the whole project be listed by walking.

**Revisit when:** Projects with names that are not UTF-8 must be listed by Git.

## <a id="d13"></a>📜 D13: Where a missing credential is recognised

**Chosen:** in `GitProcess`, from four English texts of the failure line · **Where:** [`src/hscaffold/core/git/process/process.py:39-44`](../../../src/hscaffold/core/git/process/process.py#L39-L44) and [`src/hscaffold/core/git/process/process.py:94-96`](../../../src/hscaffold/core/git/process/process.py#L94-L96) · **Source:** plan (K09)

| Option | For | Against |
| --- | --- | --- |
| ✅ Match the failure line in `GitProcess` | `LC_ALL=C` makes the texts stable ([REQ-T03-09](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md)); only a boolean is logged, so no URL reaches the log. | No page lists the texts, so a new Git wording gets the usual action. `probe` does not classify. |
| Classify in `GitCommand` | Every caller would get it. | The command raises nothing on a non-zero exit, so it has no action to choose there. |
| Leave Git's message alone | Nothing to maintain. | Criterion 5 asks the engine to name the credential to set. |

**Trade-off:** A list of texts to keep in step with Git.

**Revisit when:** A failure that needs a credential is reported with the usual action.

## <a id="d14"></a>📜 D14: How the rule that only `core/git/` starts Git is checked

**Chosen:** a static convention scanner · **Where:** [`tests/convention/scanner/git/call.py:62-72`](../../../tests/convention/scanner/git/call.py#L62-L72) · **Source:** plan (K01)

| Option | For | Against |
| --- | --- | --- |
| ✅ Flag a process start in a file holding `"git"`, or a list starting with it | Runs with the other convention tests, with a broken fixture, as the Tests section of [REQ-T03-09](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md) asks. | A path resolved at run time or a name built from parts is not seen, as with `MachineProbe`. |
| Flag every process start outside `core/git/` | Nothing could slip through. | It would refuse the legitimate processes the engine starts, which the existing `process-runnable` rule allows. |

**Trade-off:** The guard is a heuristic.

**Revisit when:** A module starts Git in a way the scanner cannot read.

## <a id="d15"></a>📜 D15: Where `refresh` is documented in the manual

**Chosen:** a paragraph and a console block inside 'Create the board from the roadmap' · **Where:** [`docs/manual/f06-board-gitflow-and-release.md:73-85`](../../../docs/manual/f06-board-gitflow-and-release.md#L73-L85) · **Source:** K21

| Option | For | Against |
| --- | --- | --- |
| ✅ Inside the section on creating the board | Keeps the board commands under one heading, and the help transcript follows the other sections' pattern. | A longer section. |
| A new top-level section | Easier to find from the contents. | Separates two commands that run the same flow. |
| A paragraph with no transcript | Shorter. | Would not follow the other sections' pattern. |

**Trade-off:** A longer section.

**Revisit when:** `refresh` gains options of its own.

## 🧐 Assumptions behind the choices

- The hook, the board command, the parity tests and the parity page are part of the ticket although outside the graph area: supports [D6](#d6) and [D10](#d10).
- Modules outside the area that start `git` are converted too: supports [D11](#d11) and [D14](#d14).
- A behind branch with uncommitted work is never discarded or overwritten: supports [D7](#d7).
- A refresh never deletes or closes the item of a page that left the roadmap: supports [D3](#d3).
- The shared work branch is the branch checked out in the main checkout, other than main or develop: supports [D8](#d8).
- The K21 transcript and its UC-F6-01 link match the code and the specification: supports [D15](#d15).
