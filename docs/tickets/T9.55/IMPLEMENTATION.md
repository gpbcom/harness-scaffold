# 🎫 T9.55: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Only a material change of an approved task runs it again, and every integrated task with such a change does ([REQ-T06-30](../../specs/03-technical/t06-orchestrator/requirements/req-t06-30-only-a-material-change-of-an-approved-task-runs-it-again.md), still proposed).
- A plan changed after its approval needs a new one ([BR-F5-01](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)).
- The engine must do what the bootstrap does before replacing it ([REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md)).
- The same result on Windows, macOS and Linux, and a second run does nothing twice ([platforms](../../specs/05-non-functional/platforms.md#measure), [reliability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)).
- The fix engine belongs to another ticket, T9.56, and no fact beyond the specifications is invented (TKT-8, [PLAN.md](PLAN.md)).
- One class per file, five files per folder, one entity per folder ([AGENT.md](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How to tell a material change from a wording one | A second digest, `definition`, of the material fields only | Compare the whole-task digest | Two digests per journal task |
| [📜 D2](#d2) | What counts as the code a brief quotes | Fenced blocks and inline code spans, in order | Fenced blocks only | Rewording a backticked name runs the task again |
| [📜 D3](#d3) | How the adoption treats each earlier entry | Definition for integrated tasks, whole digest for the others | The definition for every task | Two rules in one method |
| [📜 D4](#d4) | Where the journal says why a task runs again | One progress event per task | A new field of the run journal | The reason is not in the journal file |
| [📜 D5](#d5) | Where the interface rule lives | In `PlanArrangement.waves` | In the engine's `TaskGraph` | A graph built without the arrangement is not checked |
| [📜 D6](#d6) | Where a ticket's documents are guarded | One guard class, called by the gate and by the integration | Only at the gate | Two call sites, one of them late |
| [📜 D7](#d7) | How far the path reading follows the bootstrap | The three readings of the approved addendum | Every reading of [`.claude/skills/ticket/scripts/check_plan_paths.py`](../../../.claude/skills/ticket/scripts/check_plan_paths.py) | Some paths the bootstrap accepts are still refused |
| [📜 D8](#d8) | How the new path rules are written | Two private helpers, `_builds` and `_trails`, called by `_owned` | All matches inside `_owned`, or precomputed sets | Task files are scanned again for each path |
| [📜 D9](#d9) | Where the fixture reading applies | Filter cited paths before they join the links, leaving out link targets | Tag each target as link or cited | The fixture test runs even for paths that exist |
| [📜 D10](#d10) | Where git-ignored paths are dropped | In `check`, with one `git check-ignore` per missing path | Inside an async `missing_paths`, or one call for all paths | One process per missing path |
| [📜 D11](#d11) | What makes a ticket front-end, and what counts as a screen | The text holds `frontend` followed by a slash, and any non-blank line under the heading counts | Require a link to a screen page | A weak line passes the check |
| [📜 D12](#d12) | How the ignored paths are tested | A real repository made in `tmp_path` | A sample repository with a commit, or a stand-in for `GitProcess` | The tests need git on the machine |
| [📜 D13](#d13) | How far the path rules are tested | Each exclusion is paired with a case just outside its limit | Positive cases only | More tests |
| [📜 D14](#d14) | Whether the guard reports every claimed document | The run stops at the first task and names the first claimed document | Collect every claim of every task | Several wrong tasks are found one run at a time |
| [📜 D15](#d15) | Where the README documents `ignored` | A row after `missing_paths` in the public methods table, extending that row in place | A separate subsection on ignored paths | A longer table cell |

## <a id="d1"></a>📜 D1: How to tell a material change from a wording one

**Chosen:** A second digest, `definition`, of the material fields only · **Where:** [`src/hscaffold/engine/orchestrator/run/journal/resume/resume.py:260-273`](../../../src/hscaffold/engine/orchestrator/run/journal/resume/resume.py#L260-L273) · **Source:** plan, [E-F5-03](../../specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ A second digest, `definition` | E-F5-03 names the field; REQ-T06-30 asks for material fields only; the whole digest still detects a plan that needs a new approval (BR-F5-01) | A journal task holds two digests, and the material field list is a constant to keep true to E-F5-02 |
| Compare the whole-task digest, as before | No new field or model change | A new title runs the task again, which acceptance criterion 3 forbids and the parity test of `TKT-11` fails on |

**Trade-off:** a slightly larger journal, for wording fixes that cost no agent run.

**Revisit when:** E-F5-02 gains a task field that changes what gets built: add it to `MATERIAL_FIELDS`.

## <a id="d2"></a>📜 D2: What counts as the code a brief quotes

**Chosen:** Fenced blocks and inline code spans, in order · **Where:** [`src/hscaffold/engine/orchestrator/run/journal/resume/resume.py:239-258`](../../../src/hscaffold/engine/orchestrator/run/journal/resume/resume.py#L239-L258) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Fenced blocks and inline spans | A signature or a path pinned in a span is part of what is built | An edit to any backticked word counts as material |
| Fenced blocks only | Fewer re-runs on prose edits | A changed signature or path quoted inline would keep the old work integrated |

**Trade-off:** some extra runs, to avoid keeping work built against a changed contract. The order of `files` also counts, as the plan states.

**Revisit when:** re-runs caused by span edits show up in practice, or REQ-T06-30 defines quoted code.

## <a id="d3"></a>📜 D3: How the adoption treats each earlier entry

**Chosen:** Definition for integrated tasks, whole digest for the others · **Where:** [`src/hscaffold/engine/orchestrator/run/journal/journal.py:276-309`](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L276-L309) · **Source:** plan, task K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Definition when integrated, digest otherwise | Only finished work is worth keeping across a wording change; a task not integrated keeps the earlier behaviour | The rule has two branches, and a reworded pending task loses its hand-off |
| Definition for every task | One rule | A failed or handed-off task would keep its state although its brief prose, which the agent reads, changed |

**Trade-off:** a journal without definitions is resumed as it is on an unchanged plan (criterion 7), and runs its integrated tasks again only when a changed plan is adopted (criterion 4). A task that depends on a re-run one is not run again, as REQ-T06-30 asks.

**Revisit when:** the owner confirms or changes the proposed items of REQ-T06-30.

## <a id="d4"></a>📜 D4: Where the journal says why a task runs again

**Chosen:** One progress event per task · **Where:** [`src/hscaffold/module/ticket/run/run.py:161-184`](../../../src/hscaffold/module/ticket/run/run.py#L161-L184) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Events in the progress file | E-F5-03 defines the journal's `events` as that table; no model change | Written before the adoption, so a failed adoption would write them again on the next run |
| A new field of `RunJournal` | The reason would sit with the state | E-F5-03 names no such field (TKT-8) |

**Trade-off:** a reader looks in [PROGRESS.md](PROGRESS.md) for the reason.

**Revisit when:** a machine reader of the journal needs the reason.

## <a id="d5"></a>📜 D5: Where the interface rule lives

**Chosen:** In `PlanArrangement.waves` · **Where:** [`src/hscaffold/module/ticket/plan/arrangement/arrangement.py:134-159`](../../../src/hscaffold/module/ticket/plan/arrangement/arrangement.py#L134-L159) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ In the arrangement | The ticket module's plans are checked, and the engine's graph and its tests stay as they are | An already approved plan whose tests task pins nothing is now refused when run |
| In `TaskGraph` | Every caller of the graph is covered | The rule rests on the ticket module's agent roles, and the engine graph tests would all need interfaces |

**Trade-off:** coverage limited to ticket plans, which is where UC-F5-02 states the rule. A code task with no interface is not refused, since the ticket names only the tests task.

**Revisit when:** another module builds task graphs that need the same rule.

## <a id="d6"></a>📜 D6: Where a ticket's documents are guarded

**Chosen:** One guard class, called by the gate and by the integration · **Where:** [`src/hscaffold/module/ticket/run/document/document.py:87-121`](../../../src/hscaffold/module/ticket/run/document/document.py#L87-L121) · **Source:** plan, tasks K13 to K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Gate and integration | The gate covers task files before any agent runs; the integration covers adopted hand-off files, a fixer's included | In the integration the guard runs after the patch is applied, so a refused file stays in the tree |
| Gate only | One call site, nothing to roll back | Criterion 6 also names a fix and an adoption, which happen after the gate |

**Trade-off:** `ReviewFixRound` is left unchanged, since it already gives a fixer only the files its task lists exactly.

**Revisit when:** the guard can run before the engine records the task, which was raised as a follow-up in [PROGRESS.md](PROGRESS.md).

## <a id="d7"></a>📜 D7: How far the path reading follows the bootstrap

**Chosen:** The three readings of the approved addendum · **Where:** [`src/hscaffold/module/ticket/run/gate/gate.py:109-189`](../../../src/hscaffold/module/ticket/run/gate/gate.py#L109-L189) · **Source:** plan addendum approved by the person, review

| Option | For | Against |
| --- | --- | --- |
| ✅ The addendum's three readings | Ends the blocking case under REQ-T06-19 with rules that each have a test just outside their limit | Trailing parts come from task files only, and other bootstrap readings are missing |
| All of the bootstrap's readings | Full parity on the row | More rules than the blocking finding named, and several read harness areas this engine has no settled equivalent for |

**Trade-off:** a plan may be refused for a path the bootstrap would accept, which the person can fix in the brief.

**Revisit when:** the bootstrap harness is about to be removed (REQ-T06-19): the follow-ups list the gaps.

## <a id="d8"></a>📜 D8: How the new path rules are written

**Chosen:** Two private helpers, `_builds` and `_trails`, called by `_owned` · **Where:** [`src/hscaffold/module/ticket/run/gate/gate.py:109-147`](../../../src/hscaffold/module/ticket/run/gate/gate.py#L109-L147) · **Source:** task K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Two helpers | Small methods, and `_builds` is reused by the fixture reading | Repeated scans |
| All inside `_owned` | One method | The folder match could not be reused |
| Precomputed sets per call | No repeated scan | More state for a plan of a few dozen files |

**Trade-off:** speed that does not matter at the size of a plan.

**Revisit when:** plans grow large enough for the scans to show.

## <a id="d9"></a>📜 D9: Where the fixture reading applies

**Chosen:** Filter cited paths before they join the links, leaving out link targets · **Where:** [`src/hscaffold/module/ticket/run/gate/gate.py:227-232`](../../../src/hscaffold/module/ticket/run/gate/gate.py#L227-L232) · **Source:** task K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Filter before joining | A linked path is always judged as a link, and the loop is unchanged | Extra work for cited paths already in the tree |
| Tag each target | The test runs only when needed | A second value carried through the loop |

**Trade-off:** a little wasted work for a simpler loop.

**Revisit when:** the gate needs to report whether a missing path was linked or cited.

## <a id="d10"></a>📜 D10: Where git-ignored paths are dropped

**Chosen:** In `check`, with one `git check-ignore` per missing path · **Where:** [`src/hscaffold/module/ticket/run/gate/gate.py:244-266`](../../../src/hscaffold/module/ticket/run/gate/gate.py#L244-L266) · **Source:** task K14

| Option | For | Against |
| --- | --- | --- |
| ✅ In `check`, one call each | `missing_paths` keeps its signature and runs no process; each exit code is unambiguous | Several processes when many paths are missing |
| Async `missing_paths` | The method would return the final list | Its signature changes and it starts processes |
| One call for all paths | One process | Its output has to be parsed |

**Trade-off:** processes only on the failing path.

**Revisit when:** a follow-up batches them with `--stdin`.

## <a id="d11"></a>📜 D11: What makes a ticket front-end, and what counts as a screen

**Chosen:** The text holds `frontend` followed by a slash, and any non-blank line under the heading counts · **Where:** [`src/hscaffold/module/ticket/opening/check/check.py:134-158`](../../../src/hscaffold/module/ticket/opening/check/check.py#L134-L158) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Text match and any line | A link and a written reason both pass, and a caller can replace `FRONT_ENDS` | A mention in the out of scope section also makes the ticket front-end |
| Require a screen page link | Stricter | Acceptance criterion 9 accepts a reason instead of a screen |

**Trade-off:** the check catches the empty section, not a poor entry.

**Revisit when:** false positives appear: read only the delivery and technical sections.

## <a id="d12"></a>📜 D12: How the ignored paths are tested

**Chosen:** A real repository made in `tmp_path` · **Where:** [`tests/module/ticket/run/gate/test_cited.py:25`](../../../tests/module/ticket/run/gate/test_cited.py#L25) · **Source:** task K05

| Option | For | Against |
| --- | --- | --- |
| ✅ A bare `git init` and ignore file | `check-ignore` needs no commit, and [AGENT.md](../../../AGENT.md) prefers real things to mocks | Depends on git, which the other run tests already need |
| A sample repository with a first commit | Reuses a helper | More setup than the command needs |
| A stand-in | No git needed | Would not show what git really ignores |

**Trade-off:** a dependency the suite already has.

**Revisit when:** never, unless the run tests stop needing git.

## <a id="d13"></a>📜 D13: How far the path rules are tested

**Chosen:** Each exclusion is paired with a case just outside its limit · **Where:** [`tests/module/ticket/run/gate/test_cited.py:80-145`](../../../tests/module/ticket/run/gate/test_cited.py#L80-L145) · **Source:** task K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Paired cases | An implementation that leaves out too many paths fails | A longer test file |
| Positive cases only | Covers what the brief lists | A gate that accepts everything would pass |

**Trade-off:** test length for a gate that cannot be loosened by mistake.

**Revisit when:** a rule is removed, with its pair.

## <a id="d14"></a>📜 D14: Whether the guard reports every claimed document

**Chosen:** The run stops at the first task and names the first claimed document · **Where:** [`src/hscaffold/module/ticket/run/document/document.py:104-120`](../../../src/hscaffold/module/ticket/run/document/document.py#L104-L120) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Stop at the first | A short message naming one file and one problem, as criterion 6 words it | The person may need several passes |
| Collect all claims | One correction fixes the plan | A longer message and a method over all tasks |

**Trade-off:** a rare mistake costs one more run per extra task.

**Revisit when:** plans are often refused for more than one task.

## <a id="d15"></a>📜 D15: Where the README documents `ignored`

**Chosen:** A row after `missing_paths` in the public methods table, extending that row in place · **Where:** [`src/hscaffold/module/ticket/README.md:1427-1428`](../../../src/hscaffold/module/ticket/README.md#L1427-L1428) · **Source:** task K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Rows of the table | The table stays the single reference for each method | A longer cell, still opening with links only |
| A subsection | Room to explain | Splits the reference for one class |

**Trade-off:** a dense cell.

**Revisit when:** the follow-up on its wording is taken up.

## 🧐 Assumptions behind the choices

- The approved plan addendum narrows the bootstrap's readings: rule (b) reads the trailing parts of task files only, and rule (c) keeps link targets checked but not attributed paths. The person approved this scope: supports [D7](#d7).
- Any exit code of `git check-ignore` other than 0 means not ignored, outside a repository too, so a path is refused unless git positively ignores it: supports [D10](#d10).
