# 🎫 T3.22: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A ticket behind `origin/develop` is rebuilt on it as one commit, with only its own files and regenerated generated files (acceptance criteria 1 and 2 of [TICKET.md](TICKET.md), BR-F5-05, UC-F5-08).
- A ticket not behind finishes as before and the existing tests pass unchanged (criterion 4, D47).
- A conflict changes nothing (UC-F5-08 alternative flow 4, read conservatively).
- Several tickets share the main checkout, so their uncommitted work must survive (TKT-16), and temporary worktrees are removed (TKT-27).
- A folder holds at most five Python files, so new code goes in a new folder ([`AGENT.md`](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the refresh lives | New `refresh` sub-command | Extend `follow-develop` | One more command |
| [📜 D2](#d2) | How commits are rebuilt | Replay in a temporary worktree | (not recorded) | Worktree to clean up |
| [📜 D3](#d3) | When finish rebuilds | Before the state and documents checks | After them | A refused finish may have moved the branch |
| [📜 D4](#d4) | Lock files in `move_to` | Target's version wins | Three-way merge or refusal | Quiet replacement of local lock edits |
| [📜 D5](#d5) | Who builds `BranchRebuild` | One in the command, shared | A second one inside the finisher | One more attribute on the command |
| [📜 D6](#d6) | Option of `refresh` | Reuse `--resolved` | A separate option | None found |
| [📜 D7](#d7) | uv finish test setup | Write state paths directly | Hand-off and integrate | Test skips `integrate` |

## <a id="d1"></a>📜 D1: Where the refresh lives

**Chosen:** a new `ticket_tree.py refresh` · **Where:** [`.claude/scripts/bootstrap_harness/tickets/tree/commands/ticket_tree_command.py:336`](../../../.claude/scripts/bootstrap_harness/tickets/tree/commands/ticket_tree_command.py#L336) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ New sub-command | `follow-develop` keeps refusing a branch with commits of its own, so its existing test passes unchanged (D47) | One more command to document |
| Change `follow-develop` | No new name | Breaks the existing test `test_a_shared_branch_with_its_own_commits_is_left_alone`, against criterion 4 |

**Trade-off:** the specifications name no command, so the name `refresh` is an assumption.

**Revisit when:** the specifications name the command.

## <a id="d2"></a>📜 D2: How commits are rebuilt

**Chosen:** replay each own commit by cherry-pick in a temporary worktree, then `move_to` · **Where:** [`.claude/scripts/bootstrap_harness/tickets/tree/rebuild/branch_rebuild.py:112`](../../../.claude/scripts/bootstrap_harness/tickets/tree/rebuild/branch_rebuild.py#L112) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Worktree replay | The main checkout is untouched until the whole replay succeeded, so a conflict changes nothing; message and author are kept | A folder beside the checkout, which a killed run leaves behind (follow-up, TKT-27) |

**Trade-off:** no alternative was named by a worker or the plan; none is invented here. This is an open point.

**Revisit when:** the engine's own finish replaces the bootstrap harness (P5).

## <a id="d3"></a>📜 D3: When finish rebuilds

**Chosen:** first in `_finish_locked` · **Where:** [`.claude/scripts/bootstrap_harness/tickets/tree/finish/ticket_finisher.py:300`](../../../.claude/scripts/bootstrap_harness/tickets/tree/finish/ticket_finisher.py#L300) · **Source:** read from the diff, review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ Before state and documents checks | The ticket's commit is then made on the new base in one pass | A finish refused later (documents, wrong ticket, lock) has already moved the branch. No work is lost |
| After those checks, before `rebuilt_locks` | A refusal leaves HEAD alone | Not chosen; the reason is not recorded |

**Trade-off:** a refusal is not side-effect free.

**Revisit when:** the follow-up is taken; the review recommends it.

## <a id="d4"></a>📜 D4: Lock files in `move_to`

**Chosen:** the target's [`uv.lock`](../../../uv.lock) or `pnpm-lock.yaml` wins · **Where:** [`.claude/scripts/bootstrap_harness/tickets/tree/work/shared_branch.py:304`](../../../.claude/scripts/bootstrap_harness/tickets/tree/work/shared_branch.py#L304) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Target wins, regenerated later by `LockRebuilder` | A lock never conflicts, so the rebuild never stops on one | A running ticket's uncommitted lock edit is replaced quietly, and the checkout's [`uv.lock`](../../../uv.lock) differs from the rebuilt commit until the next `uv lock` |
| Merge three ways or refuse (as before) | Keeps local edits | A generated file would block the rebuild |

**Trade-off:** also changes `follow-develop`, since it goes through `move_to`.

**Revisit when:** the follow-up on writing the regenerated lock back is taken.

## <a id="d5"></a>📜 D5: Who builds `BranchRebuild`

**Chosen:** one in the command, shared with `TicketFinisher` · **Where:** [`.claude/scripts/bootstrap_harness/tickets/tree/commands/ticket_tree_command.py:209`](../../../.claude/scripts/bootstrap_harness/tickets/tree/commands/ticket_tree_command.py#L209) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ One shared | One instance and one notes list | One more attribute on the command |
| The finisher keeps its own and the command builds a second | No change to the command's wiring | Two instances and two sets of notes |

**Trade-off:** as K06 reported. **Revisit when:** a third caller needs a different configuration.

## <a id="d6"></a>📜 D6: Option of `refresh`

**Chosen:** reuse `--resolved` of `follow-develop` · **Where:** [`.claude/scripts/bootstrap_harness/tickets/tree/commands/ticket_tree_command.py:249`](../../../.claude/scripts/bootstrap_harness/tickets/tree/commands/ticket_tree_command.py#L249) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse | Same behaviour and wording, and the tests use it | None reported |
| A separate option name | None reported | Two names for one thing |

**Trade-off:** none found. **Revisit when:** refresh needs an option follow-develop lacks.

## <a id="d7"></a>📜 D7: uv finish test setup

**Chosen:** `uv_workspace_ready` writes the ticket's state paths directly · **Where:** [`tests/harness/ticket_tree/finish_rebuild/helpers.py:101`](../../../tests/harness/ticket_tree/finish_rebuild/helpers.py#L101) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Record `pkgs/b` and [`uv.lock`](../../../uv.lock) in the state file | Follows the `finish_locks` tests and is more direct | Skips `integrate` |
| Hand-off and integrate | Goes through the real route | It left `pkgs/b` and [`uv.lock`](../../../uv.lock) out of the commit, so the lock never held `b` |

**Trade-off:** test setup only; the real finish path still runs end to end. **Revisit when:** `integrate` carries those files.

## 🧐 Assumptions behind the choices

- A conflict refuses and changes nothing: supports [D2](#d2).
- `refresh` is a new sub-command and `follow-develop` keeps its refusal: supports [D1](#d1) and [D6](#d6).
- One `BranchRebuild` is shared: supports [D5](#d5).
- K03's state-path setup is test only: supports [D7](#d7).
