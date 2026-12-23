# 🎫 T5.04: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A write killed between the temporary file and the rename leaves the previous journal (AC 5 of [TICKET.md](TICKET.md), NFR-REL-03).
- A second run does nothing twice, and a resumed run skips wave 1 (AC 2 and 3, NFR-REL-01).
- A changed plan is refused with the changed task named (AC 4, BR-F5-01).
- No logging in models, `SE` exceptions with a cause and an action, one class per file, no `@classmethod` (AGENT.md).
- T5.01 and T5.03 are not committed, so the code cannot import them (PLAN.md).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Writing state.json | Temporary file and rename | Write in place | Windows and folder fsync left open |
| [📜 D2](#d2) | Finding the changed task | Digest per task and per plan | Plan digest only | A `digest` key beyond E-F5-03 |
| [📜 D3](#d3) | Input of the journal | Plain dictionaries and id lists | Import T5.01 and T5.03 types | A conversion in T5.07 |
| [📜 D4](#d4) | Recorder transitions | Explicit state machine | Accept any transition | Restart of a handed-off task is open |
| [📜 D5](#d5) | Unchanged journal | Skip the write | Always write | One read per save |
| [📜 D6](#d6) | README on pending hand-offs | Describe the code as it is | Describe the intent | Shorter picture until T5.07 |
| [📜 D7](#d7) | README Status note | Restore the task graph | Leave it | None named |
| [📜 D8](#d8) | README on `graphs/` and `handoffs/` | Prose, no link | Cross-reference | No navigation links |

## <a id="d1"></a>📜 D1: How to write state.json without a half-written file

**Chosen:** a temporary file in the same folder, fsync, then `os.replace` · **Where:** [`src/hscaffold/orchestrator/journals/journal_state_file.py:151`](../../../src/hscaffold/orchestrator/journals/journal_state_file.py#L151) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Temporary file, fsync, rename | Meets AC 5 and NFR-REL-03: a killed write leaves the previous content. Same folder keeps the rename on one filesystem. A killed run's leftovers are removed by the next save ([`src/hscaffold/orchestrator/journals/journal_state_file.py:130`](../../../src/hscaffold/orchestrator/journals/journal_state_file.py#L130)). | Costs an fsync per save. The folder is not fsynced, and on Windows `os.replace` fails while a reader holds the file (follow-up). |
| Write `state.json` in place | One step, no leftovers. | A kill during the write leaves a half-written file, which AC 5 forbids. |

**Trade-off:** Durability of the folder entry and Windows behaviour are left open, in return for a simple write that Linux tests cover.

**Revisit when:** the engine's CI gains Windows and macOS (REQ-T06-05 asks for the atomic write on all three).

## <a id="d2"></a>📜 D2: How the changed task of an approved plan is found

**Chosen:** a `sha256:` digest of each task's canonical JSON, stored in a `digest` key of each journal task, plus a digest of the whole plan · **Where:** [`src/hscaffold/orchestrator/journals/journal_plan_digest.py:87`](../../../src/hscaffold/orchestrator/journals/journal_plan_digest.py#L87) · **Source:** read from the diff, follow-up of the review

| Option | For | Against |
| --- | --- | --- |
| ✅ One digest per task and one for the plan | AC 4 asks the refusal to name the changed task; per-task digests give that name ([`src/hscaffold/orchestrator/journals/journal_resume_planner.py:69`](../../../src/hscaffold/orchestrator/journals/journal_resume_planner.py#L69)), and the plan digest also catches a change of order. | The `digest` key is not in E-F5-03, and `extra="forbid"` will refuse the spec's `tokens` and `events` until T5.05 and T5.12. |
| A digest of the whole plan only | Matches E-F5-03 as written. | It could say that the plan changed but not which task, so it fails AC 4. |

**Trade-off:** The journal holds one more key than the spec lists, so the model and the spec differ until the spec is amended.

**Revisit when:** the owner confirms E-F5-03, which is Proposed, or T5.05 and T5.12 add their keys.

## <a id="d3"></a>📜 D3: What the journal takes as the plan

**Chosen:** plain task objects (`Sequence[Dict[str, JsonValue]]`) and lists of wave ids · **Where:** [`src/hscaffold/orchestrator/journals/journal_plan_digest.py:100`](../../../src/hscaffold/orchestrator/journals/journal_plan_digest.py#L100) · **Source:** PLAN.md interface

| Option | For | Against |
| --- | --- | --- |
| ✅ Plain dictionaries and id lists | T5.01 (graphs) and T5.03 (hand-offs) are not committed, so nothing of them can be imported. `journals/` stays independent of both. | The call site (T5.07) must convert its task graph to dictionaries. |
| Import the T5.01 graph and T5.03 hand-off classes | One type end to end. | Neither exists on `develop` yet, so the ticket could not build or be tested alone. |

**Trade-off:** A thin conversion at the call site, in return for a ticket that runs alone.

**Revisit when:** T5.07 wires the run command and wants one type shared with `graphs/`.

## <a id="d4"></a>📜 D4: What a recorder transition may do

**Chosen:** an explicit state machine: only pending, blocked or failed tasks start, only a running task ends, only a handed-off task is integrated, and integrating twice writes nothing · **Where:** [`src/hscaffold/orchestrator/journals/journal_recorder.py:348`](../../../src/hscaffold/orchestrator/journals/journal_recorder.py#L348) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse every other transition | AC 3 and NFR-REL-01: a second run does nothing twice. Each refusal is its own `SEJournal*` error, so a run command can tell them apart ([`src/hscaffold/orchestrator/journals/exceptions/journal_errors.py:41`](../../../src/hscaffold/orchestrator/journals/exceptions/journal_errors.py#L41)). | `task_started()` on a handed-off task drops its hand-off silently (follow-up). |
| Accept any transition and keep the last state | Fewer errors. | A run could overwrite an integrated task and redo work, against AC 2 and AC 3. |

**Trade-off:** Strictness, in return for one open case, the restart of a handed-off task.

**Revisit when:** T5.07 decides how a saved patch is integrated before its wave runs again.

## <a id="d5"></a>📜 D5: Whether an unchanged journal is written again

**Chosen:** compare the new bytes with the file and skip the write · **Where:** [`src/hscaffold/orchestrator/journals/journal_state_file.py:296-298`](../../../src/hscaffold/orchestrator/journals/journal_state_file.py#L296-L298) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Skip an identical write | NFR-REL-01: running again does nothing twice, and no temporary file or rename happens for nothing. | One read of the file before each save. |
| Always write | No comparison. | Each repeated call renames a file for no change. |

**Trade-off:** A small read per save, in return for an idempotent save.

**Revisit when:** the journal becomes large enough for the read to matter. No measurement was made.

## <a id="d6"></a>📜 D6: What the README says of pending hand-offs

**Chosen:** say that the planner only lists the saved patches and integration is left to T5.07 · **Where:** [`src/hscaffold/orchestrator/README.md:131-135`](../../../src/hscaffold/orchestrator/README.md#L131-L135) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Describe the code as it is | The README now matches [`src/hscaffold/orchestrator/journals/journal_resume_planner.py:160`](../../../src/hscaffold/orchestrator/journals/journal_resume_planner.py#L160) and [`src/hscaffold/orchestrator/journals/journal_recorder.py:325`](../../../src/hscaffold/orchestrator/journals/journal_recorder.py#L325). | A less complete picture of the intended resume. |
| Say the hand-offs are integrated before the wave runs again, as before | Describes the intent. | No code does it yet, so it was false. |

**Trade-off:** The picture of the resume is shorter until T5.07.

**Revisit when:** T5.07 integrates the saved patches.

## <a id="d7"></a>📜 D7: What the Status note of the orchestrator README lists

**Chosen:** restore the task graph (T5.01) and list `graphs/` among the existing parts · **Where:** [`src/hscaffold/orchestrator/README.md:20-24`](../../../src/hscaffold/orchestrator/README.md#L20-L24) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Restore the graph | The note matches the merged T5.01 work and the Structure section. | None named. |
| Keep the note as it was | No edit. | It left the graph out of the status. |

**Trade-off:** One more line in the note.

**Revisit when:** a later ticket adds another part.

## <a id="d8"></a>📜 D8: How the README states the link of `journals/` with `graphs/` and `handoffs/`

**Chosen:** state in prose that `journals/` imports neither and takes plain task objects and wave id lists · **Where:** [`src/hscaffold/orchestrator/README.md:147-149`](../../../src/hscaffold/orchestrator/README.md#L147-L149) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Prose, no link | Matches the import graph, and agrees with D3. | The dependency is stated only in prose. |
| Keep a cross-reference to `graphs/` and `handoffs/` | Points the reader to the other parts. | It said that `journals/` uses them, which is false. |

**Trade-off:** No navigation links between the parts.

**Revisit when:** `journals/` starts to import `graphs/` or `handoffs/`.

## 🧐 Assumptions behind the choices

None.
