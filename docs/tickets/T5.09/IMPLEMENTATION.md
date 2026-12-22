# 🎫 T5.09: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The first review is the only full one. Later rounds and a re-run after a stop only confirm the fixes ([TICKET.md](TICKET.md) criteria 1, 3 and 4, TKT-12).
- The run commits and pushes nothing, and ends on `**Push:** 🟡 Awaiting code review` (criterion 2, TKT-18).
- An approval written by an agent is refused and logged (criterion 7). Who may approve belongs to P6, so only the agent case is covered here ([TICKET.md](TICKET.md), Assumptions).
- `tickets.fix-rounds-max` and `review-findings.json` are Proposed in the specifications and not built, so the limit and the file name are settled in the plan ([TICKET.md](TICKET.md), Assumptions).
- Classes follow [`AGENT.md`](../../../AGENT.md): one class per file, a logger stored by each class that logs, models that never log.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How follow-ups of a first review survive a confirm-only re-run | Seed them from the saved record in `review()` | Write them to [`PROGRESS.md`](PROGRESS.md) at the first stop | They reach [`PROGRESS.md`](PROGRESS.md) only once the review is approved |
| [📜 D2](#d2) | The fix-round limit | A `ClassVar` of 2 | The Proposed key `tickets.fix-rounds-max` | Not configurable until the key is built |
| [📜 D3](#d3) | How the gate tells an agent's approval | The `HSCAFFOLD_AGENT` variable, and an approved line found at `await_review` | A stronger signal | The variable is set by no adapter yet |
| [📜 D4](#d4) | What a confirm review is shown | The whole current diff of the own files | The diff scoped by the saved `tree` | A larger prompt, and new findings are accepted |

## <a id="d1"></a>📜 D1: How follow-ups of a first review survive a confirm-only re-run

**Chosen:** seed `follow_ups` from the saved record · **Where:** [`src/hscaffold/module/ticket/review/review.py:143`](../../../src/hscaffold/module/ticket/review/review.py#L143) · **Source:** task FIX-K13+K05, review round 2

| Option | For | Against |
| --- | --- | --- |
| ✅ Seed from the saved record, merged without duplicates by [`_merged`](../../../src/hscaffold/module/ticket/review/review.py#L85-L98) | One line. The follow-ups reach the record, [`REVIEW.md`](REVIEW.md) and [`PROGRESS.md`](PROGRESS.md) on approval, so none from the first review is lost (UC-F5-06) | They reach [`PROGRESS.md`](PROGRESS.md) only once the review is approved |
| Write follow-ups to [`PROGRESS.md`](PROGRESS.md) at the first stop | They would be listed even if the review never ends | A second place that writes them. The record already stores them, so [`REVIEW.md`](REVIEW.md) would still need them |

**Trade-off:** a ticket that never gets approved lists its follow-ups only in the saved record, which is kept in `review-findings.json`.

**Revisit when:** a person needs the follow-ups before the approval, for instance in the board.

## <a id="d2"></a>📜 D2: The fix-round limit

**Chosen:** a `ClassVar` of 2 · **Where:** [`src/hscaffold/module/ticket/review/review.py:44`](../../../src/hscaffold/module/ticket/review/review.py#L44) · **Source:** the plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `FIX_ROUNDS_MAX = 2` | The key is Proposed and not built, as [TICKET.md](TICKET.md) assumes | Not configurable |
| Read `tickets.fix-rounds-max` | Matches the Proposed specification | Reads a key no specification has settled |

**Trade-off:** the number is fixed in code, the conservative option of TKT-8.

**Revisit when:** the key is built and settled.

## <a id="d3"></a>📜 D3: How the gate tells an agent's approval

**Chosen:** a non-empty `HSCAFFOLD_AGENT` in the environment, plus an approved line found when `await_review` runs · **Where:** [`src/hscaffold/module/ticket/push/approval/gate.py:66-72`](../../../src/hscaffold/module/ticket/push/approval/gate.py#L66-L72) and [`gate.py:185-186`](../../../src/hscaffold/module/ticket/push/approval/gate.py#L185-L186) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Variable and late check | Needs no new mechanism, and the late check works without the variable | No adapter sets the variable yet, so only the late check works today |
| A stronger signal | Would not rest on a convention | Nobody has named one. Open point |

**Trade-off:** the refusal is partial until an adapter sets the variable (the first follow-up of [EXPLAIN.md](EXPLAIN.md)).

**Revisit when:** an adapter ticket starts agent processes with the variable, or a stronger signal is chosen.

## <a id="d4"></a>📜 D4: What a confirm review is shown

**Chosen:** the whole current diff of the own files · **Where:** [`src/hscaffold/module/ticket/review/diff/diff.py:80-98`](../../../src/hscaffold/module/ticket/review/diff/diff.py#L80-L98) · **Source:** read from the diff, review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ Whole diff | Simple, and the reviewer sees the fixes in context | The `tree` fingerprint ([`review.py:165`](../../../src/hscaffold/module/ticket/review/review.py#L165)) is written but unused, and a new blocking finding is accepted though the prompt forbids it |
| Scope the diff by the saved `tree` | Shows only what the fixes changed | Needs the planned work of T5.24 |

**Trade-off:** more tokens per confirm review, kept for a simpler first version.

**Revisit when:** T5.24 builds the fix routing.

## 🧐 Assumptions behind the choices

- The Proposed names (`tickets.fix-rounds-max`, `review-findings.json`) are treated as conservative extras: supports [D2](#d2).
- Who may approve belongs to P6, so the gate refuses only an agent: supports [D3](#d3).
