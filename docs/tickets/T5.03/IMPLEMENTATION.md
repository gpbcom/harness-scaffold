# 🎫 T5.03: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Workers hand off uncommitted patches from their own worktrees, and no agent commits, merges, rebases, stashes, resets or pushes ([TKT-5](../../harness/rules/tkt-5.md), [BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
- A file is owned by one task per wave ([BR-F5-03](../../specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md)).
- Worktree folder and patch location as stated in [REQ-T06-04](../../specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md) and [E-F5-04](../../specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md).
- Paths with spaces work on Windows, macOS and Linux ([Platforms](../../specs/05-non-functional/platforms.md#measure)).
- Pydantic models live in `src/hscaffold/models/`, with no logging, and an entity has one class and one file (AGENT.md, D37).
- A failed or killed run leaves no worktree ([TKT-27](../../harness/rules/tkt-27.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How a patch is applied to the checkout | Plain `git apply`, check first, no staging | `--3way` or a commit per task | A conflict stops the wave instead of being merged |
| [📜 D2](#d2) | What a worktree starts from | Detached at HEAD plus a copy of the checkout's uncommitted work, base tree recorded | A clean worktree at HEAD | A more involved copy step |
| [📜 D3](#d3) | How the reserved Git actions are refused | An engine word check plus a HEAD check at hand-off | Adapter permissions and guards only | The word check can be bypassed |
| [📜 D4](#d4) | A refused or conflicting hand-off | A foreign file refuses that task only, a conflict stops the wave | Stop the wave on any problem | Later tasks are left pending after a conflict |
| [📜 D5](#d5) | New files a task may add | A new file in the exact folder of an owned file | Any folder below an owned file's folder | A new sub-folder is refused |
| [📜 D6](#d6) | What removal does after a failure | Remove every worktree of the ticket | Keep the last worktree of an unintegrated task | The last worktree is lost until T5.24 |
| [📜 D7](#d7) | Where the record of a refusal lives | A `GitRefusal` held in memory, without the command line | Persist it in the journal now | Lost on exit until T5.04 |

## <a id="d1"></a>📜 D1: How a patch is applied to the checkout

**Chosen:** plain `git apply --check` then `git apply` in task order · **Where:** [`src/hscaffold/orchestrator/handoffs/integrations/handoff_integration.py:157`](../../../src/hscaffold/orchestrator/handoffs/integrations/handoff_integration.py#L157) · **Source:** PLAN.md, read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ `git apply`, no commit, no staging | Leaves the work uncommitted, as BR-F5-04 and TKT-5 require; HEAD never moves | A patch that does not apply stops the wave |
| `--3way` | Could resolve more overlaps | Needs the index and blob ids, and hides a conflict that BR-F5-03 says should go to the owner |
| A commit per task | Easy to revert | Forbidden: one commit per ticket (TKT-5) |

**Trade-off:** a conflict is reported, not resolved.

**Revisit when:** the integrator agent exists (T5.02).

## <a id="d2"></a>📜 D2: What a worktree starts from

**Chosen:** a detached worktree with the checkout's uncommitted work copied and staged, its tree saved as the base tree · **Where:** [`src/hscaffold/orchestrator/worktrees/worktree.py:208`](../../../src/hscaffold/orchestrator/worktrees/worktree.py#L208) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ HEAD plus copied work | The patch is the diff between the base tree and the worker's tree, so it holds only the worker's changes and applies on the checkout | A copy step for tracked changes and untracked files ([`worktree.py:152`](../../../src/hscaffold/orchestrator/worktrees/worktree.py#L152)) |
| Clean worktree at HEAD | Simpler | Tasks that depend on earlier uncommitted work would not see it; reason not recorded beyond the plan |

**Trade-off:** more code to keep the checkout's HEAD and index untouched; the reviewer asked to check that.

**Revisit when:** the checkout can be assumed clean at the start of every wave.

## <a id="d3"></a>📜 D3: How the reserved Git actions are refused

**Chosen:** `GitGuard` on the command line, plus the HEAD check in `HandoffFile.save` · **Where:** [`src/hscaffold/orchestrator/worktrees/guards/worktree_guard.py:210`](../../../src/hscaffold/orchestrator/worktrees/guards/worktree_guard.py#L210), [`src/hscaffold/orchestrator/handoffs/handoff.py:146`](../../../src/hscaffold/orchestrator/handoffs/handoff.py#L146) · **Source:** PLAN.md, review

| Option | For | Against |
| --- | --- | --- |
| ✅ Engine check plus HEAD check | The roadmap row names the engine's refusal; the HEAD check is a backstop for commit, merge, rebase and reset | The guard reads words, so it misses `-c alias.*`, `eval` and backticks; the HEAD check cannot see stash or push |
| Adapter permissions and hooks (REQ-T08-04 AC5, AC6) | Enforced by the AI tool | Not criteria of this ticket |

**Trade-off:** a partial guard now, with the gaps listed as a follow-up.

**Revisit when:** T5.07 wires the guard, or the adapters generate their own.

## <a id="d4"></a>📜 D4: A refused or conflicting hand-off

**Chosen:** a foreign file refuses that task and the wave goes on; the first patch that fails `--check` stops it and lists the pending tasks · **Where:** [`src/hscaffold/orchestrator/handoffs/integrations/handoff_integration.py:176-203`](../../../src/hscaffold/orchestrator/handoffs/integrations/handoff_integration.py#L176-L203) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse one, stop at a conflict | REQ-T06-04 AC4 asks the wave to stop for the integrator; a refused task goes back to its owner | Tasks after a conflict wait |
| Stop on any refusal | Simpler | Not stated by the specifications; reason not recorded |

**Trade-off:** the result type carries refused, pending and conflict owners.

**Revisit when:** T5.02 brings the integrator.

## <a id="d5"></a>📜 D5: New files a task may add

**Chosen:** a file absent from HEAD and the working tree, in the same folder as an owned file, owned by no other task · **Where:** [`src/hscaffold/orchestrator/handoffs/integrations/handoff_integration.py:103`](../../../src/hscaffold/orchestrator/handoffs/integrations/handoff_integration.py#L103) · **Source:** PLAN.md assumption (most conservative reading, TKT-8)

| Option | For | Against |
| --- | --- | --- |
| ✅ Exact folder | The most conservative reading of "under its own folders" | Refuses a new file in a new sub-folder |
| Any folder below an owned folder | Matches the specification's words | Wider than the plan's conservative reading |

**Trade-off:** stricter than the specification.

**Revisit when:** the follow-up on this rule is taken.

## <a id="d6"></a>📜 D6: What removal does after a failure

**Chosen:** `remove_all` removes every worktree of the ticket · **Where:** [`src/hscaffold/orchestrator/worktrees/worktree.py:260`](../../../src/hscaffold/orchestrator/worktrees/worktree.py#L260) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Remove all | Criterion 7: `git worktree list` shows only the main one | Loses the last worktree of an unintegrated task |
| Keep the last one | The REQ-T06-04 exception | Belongs to REQ-T06-11 (T5.24), out of scope |

**Trade-off:** the exception waits for T5.24.

**Revisit when:** T5.24 starts.

## <a id="d7"></a>📜 D7: Where the record of a refusal lives

**Chosen:** `GitRefusal` in `GitGuard.refusals`, with the task, action and UTC time, never the command line · **Where:** [`src/hscaffold/orchestrator/worktrees/guards/worktree_guard.py:221`](../../../src/hscaffold/orchestrator/worktrees/guards/worktree_guard.py#L221) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ In memory | The journal is out of scope (T5.04); the command line may hold a credential (REQ-T08-03) | Not persisted |
| Persist now | Survives the run | Needs T5.04 |

**Trade-off:** the record is lost when the process ends.

**Revisit when:** T5.04 lands.

## 🧐 Assumptions behind the choices

- Worktree folder and patch location as Proposed in the specifications: supports [D2](#d2).
- A conflict stops the wave and the integrator waits for T5.02: supports [D1](#d1) and [D4](#d4).
- The refusal is an engine check, adapter guards are out of scope: supports [D3](#d3).
- Keeping the last worktree belongs to T5.24: supports [D6](#d6).
- A kept `GitRefusal` is the recorded event until T5.04: supports [D7](#d7).
