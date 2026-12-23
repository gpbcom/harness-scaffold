# 🎫 T2.11: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Pydantic models live in `src/hscaffold/models/` and never log (D37, [`AGENT.md`](../../../AGENT.md)).
- A command class holds no logic, and `commands/` holds at most five Python files ([`AGENT.md`](../../../AGENT.md), [`commands/interviews/interview.py`](../../../src/hscaffold/commands/interviews/interview.py)).
- The skill is rendered through the P1 adapters and listed in the manifest (AC1, [TICKET.md](TICKET.md), REQ-T07-01).
- Without a terminal the command exits with code 2 and asks nothing (AC7, REQ-T09-02).
- A topic left open or not applicable without a reason is refused (AC4, BR-F11-01).
- A proposal stays a proposal until the person chooses it (AC3, BR-F11-03).
- T2.10's catalogue is not built, so the tests use a sample catalogue ([TICKET.md](TICKET.md) assumptions).
- A ticket states nothing the specifications do not state (TKT-8).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the catalogue reaches the interview | A `QuestionSource` protocol, no source wired | Wait for T2.10's interface | The command writes an empty record until T2.10 and T2.12 |
| [📜 D2](#d2) | What `hscaffold interview` does about the AI tool's session | Install the skill, write the record, print the next step | Start the tool's session | UC-F11-01's start sequence is not met yet |
| [📜 D3](#d3) | Reason missing on an open topic | Refuse it (AC4) | Record "to be decided" (BR-F11-01 example) | The spec pages disagree, the owner decides |
| [📜 D4](#d4) | Which skill files are written | Only the missing ones | Rewrite every one | An out-of-date skill waits for `upgrade` |
| [📜 D5](#d5) | The scan | Existence of marker files only | A content scan | Few proposals |
| [📜 D6](#d6) | The command's place | New `commands/interviews/` folder | Add a sixth file to `commands/` | One more folder |
| [📜 D7](#d7) | Finding the adapters' templates | `ScopeRender._known` reads `templates.yaml` | Name each template as its file | Raw YAML parsing in a lifecycle module |
| [📜 D8](#d8) | README flow and the unwired parts | A section of their own | Numbered steps, or leave them out | The README lists code not yet called |

## <a id="d1"></a>📜 D1: How the catalogue reaches the interview

**Chosen:** a `QuestionSource` protocol · **Where:** [`interview_source.py:11`](../../../src/hscaffold/modules/setup/interviews/sources/interview_source.py#L11) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Protocol, tests use a sample source | The roadmap row says to test with a sample catalogue; this ticket does not wait for T2.10 | The command passes no source, so the record lists no topic ([`interview.py:134`](../../../src/hscaffold/modules/setup/interviews/interview.py#L134)) |
| Wait for T2.10's interface | No later rewiring | T2.10's interface is not known, so nothing could be built or tested |

**Trade-off:** the flow is complete only once the later of T2.10 and T2.12 wires a source.

**Revisit when:** T2.10 lands.

## <a id="d2"></a>📜 D2: What the command does about the tool's session

**Chosen:** install the skill, create the record, print the next step · **Where:** [`interview.py:193`](../../../src/hscaffold/modules/setup/interviews/interview.py#L193) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Prepare, then say which skill to start | I-T05-01 defines no adapter method that starts a session, and none exists | UC-F11-01's step where hscaffold starts the session is left out |
| Start the session | Matches UC-F11-01 | Needs an interface the specifications do not define (TKT-8) |

**Trade-off:** the person starts the skill in the tool.

**Revisit when:** an adapter gets a session method.

## <a id="d3"></a>📜 D3: A topic left open with no reason

**Chosen:** refuse a blank reason · **Where:** [`interview_answer_recorder.py:72`](../../../src/hscaffold/modules/setup/interviews/answers/interview_answer_recorder.py#L72) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse (`SEInterviewReasonMissing`) | AC4 says so, and the model also requires a reason ([`answer.py:303`](../../../src/hscaffold/models/interviews/answers/answer.py#L303)) | BR-F11-01's examples accept "later" |
| Record "to be decided" | The BR-F11-01 example | Contradicts AC4 |

**Trade-off:** the ticket's criterion wins. The conflict is an open point, listed in the follow-ups of [EXPLAIN.md](EXPLAIN.md); the owner decides.

**Revisit when:** the owner answers.

## <a id="d4"></a>📜 D4: Which skill files are written

**Chosen:** only missing files · **Where:** [`interview_skill_install.py:90`](../../../src/hscaffold/modules/setup/interviews/skills/interview_skill_install.py#L90) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Missing only | UC-F11-01 alternative 5a leaves out-of-date or edited skills to `hscaffold upgrade`; no hand edit is lost | A stale skill stays until `upgrade` |
| Rewrite all | Always current | Overwrites edits, and duplicates `upgrade` |

**Trade-off:** none for a new project. **Revisit when:** `upgrade` stops covering skills.

## <a id="d5"></a>📜 D5: The scan

**Chosen:** check that marker files exist · **Where:** [`interview_proposal_scan.py:95`](../../../src/hscaffold/modules/setup/interviews/proposals/interview_proposal_scan.py#L95) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Existence only | AC6: the scan changes no file; the full adoption scan is P7's; only [`pyproject.toml`](../../../pyproject.toml) gives `python` in UC-F11-07 | Few proposals |
| Read file contents | Richer | Invents a mapping the specifications do not give (TKT-8) |

**Revisit when:** P7 builds the adoption scan.

## <a id="d6"></a>📜 D6: The command's place

**Chosen:** [`commands/interviews/interview.py`](../../../src/hscaffold/commands/interviews/interview.py) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ New entity folder | `commands/` already holds five files | One more folder |
| A sixth file | Simpler | Breaks the five-file rule of [`AGENT.md`](../../../AGENT.md) |

**Revisit when:** `commands/` is reorganised.

## <a id="d7"></a>📜 D7: Finding the adapters' templates

**Chosen:** `_known` reads each adapter's `templates.yaml` · **Where:** [`upgrade_scope_render.py:65`](../../../src/hscaffold/modules/lifecycle/upgrades/upgrade_scope_render.py#L65) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Read the catalogue | Gemini and Cursor name templates (`gemini-skill-interview`) apart from their files | Duck typing, raw YAML, a bare `KeyError` on a bad entry, and one read per file spec |
| Name templates as their files | No change to `ScopeRender` | Not possible for the new Cursor and Gemini entries, whose id differs from the file |

The reason the alternative was rejected is inferred from the diff, not reported by a worker.

**Trade-off:** accepted for now; the review lists the clean-up as a follow-up.

**Revisit when:** the adapters get a shared template catalogue method.

## <a id="d8"></a>📜 D8: README flow and the unwired parts

**Chosen:** a separate section "The parts ready for the catalogue" · **Where:** [`modules/setup/README.md:119`](../../../src/hscaffold/modules/setup/README.md#L119) · **Source:** K24

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate section | The flow list matches `Interview.interview()` exactly; the README still documents what T2.10 will wire in | A reader meets code the flow never calls |
| Numbered steps with a note | One list | Wrong about what runs |
| Drop them until T2.10 | Shorter | Hides built and tested code |

**Trade-off:** the flow order in the README still puts the skill install before the scan, the reverse of the code ([`interview.py:193-232`](../../../src/hscaffold/modules/setup/interviews/interview.py#L193-L232)); a follow-up.

**Revisit when:** T2.10 wires the screen and the recorder.

## 🧐 Assumptions behind the choices

None accepted by the reviewer. The planner's assumptions in [PLAN.md](PLAN.md) back [D1](#d1), [D2](#d2) and [D5](#d5).
