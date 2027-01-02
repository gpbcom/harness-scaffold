# 🎫 T9.58: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The plan is built from the phase pages and the ticket graph alone, a second run changes nothing, and a missing or mistyped input writes nothing ([TICKET.md](TICKET.md), [REQ-T04-12](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-12-the-roadmap-s-parallel-plan-calibrated-from-the-time-measured.md), [REQ-T01-03](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
- The engine does what the bootstrap does before replacing it ([REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), [D63](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md)).
- A command class holds no logic, layers only use those below, at most five Python files per folder, one class per file, models are Pydantic and never log ([AGENT.md](../../../AGENT.md)).
- Invalid input exits 2 ([I-T01-01](../../specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)).
- The roadmap's graph and pages sit under the read-only specifications, in the form the bootstrap writes them ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | What makes a ticket merged | A commit subject names it | A committed explanation file | Relies on commit subjects |
| [📜 D2](#d2) | Case of the graph's keys | As the roadmap writes them | Kebab-case (D38) | Departs from D38 |
| [📜 D3](#d3) | Where kinds of area live | A catalogue in the engine's configuration | Constants in Python | Defaults are the source project's paths |
| [📜 D4](#d4) | Shape of the outputs | The bootstrap's | A new format | Inherits its layout |
| [📜 D5](#d5) | Merged tickets in the outputs | Drawn as done | Left out | A larger chart |
| [📜 D6](#d6) | Exit code of bad input | 2 | The bootstrap's 1 | Differs from the bootstrap |
| [📜 D7](#d7) | Calibration option | `--calibrate` | The test's `--from-phase` | The parity test changed |
| [📜 D8](#d8) | Where the command class goes | A sub-folder | An exemption to the limit | One more folder |
| [📜 D9](#d9) | Writing the calibration | Edit the raw JSON | Dump the model | One cast, data held twice |
| [📜 D10](#d10) | Writing the graph file | Atomic replace | Write in place | CRLF or BOM counts as changed |
| [📜 D11](#d11) | Writing the two outputs | Both or neither | One write each | Creates no folder |
| [📜 D12](#d12) | Comparing for staleness | One helper for write and check | Separate logic | `--check` builds everything |
| [📜 D13](#d13) | Reading outputs to compare | Bytes for the chart | Read both as text | Corruption is not reported |
| [📜 D14](#d14) | When Git and facts readers are built | On first need | In the constructor | Lazy helpers |
| [📜 D15](#d15) | Cycles of prerequisites | Order first, iteratively | The bootstrap's recursion | One more pass |
| [📜 D16](#d16) | The lane simulation | One event loop | Fixed time steps | Rescans pending tickets |
| [📜 D17](#d17) | Critical path tie break | The priority order | Compare ranks and IDs again | Index lookup per candidate |
| [📜 D18](#d18) | Area overlap | Whole path segments | Plain string prefix | Needs normalised paths |
| [📜 D19](#d19) | Dates past the calendar | Clamp to the last day | Grow the calendar | Long plans would be flattened |
| [📜 D20](#d20) | Matching commits to tickets | One subject at a time | One call, then date lookup | One debug line per commit |
| [📜 D21](#d21) | Finding the Git reference | A copy in the history reader | A shared base class | Duplicated lines |
| [📜 D22](#d22) | Pilot depths | `graphlib.TopologicalSorter` | Memoised recursion | Depths of all members |
| [📜 D23](#d23) | Phase check in two classes | Kept separate | A shared base class | Duplicated lines |
| [📜 D24](#d24) | Order of calibration checks | Graph first, then facts | Leave it to the facts reader | An error is re-wrapped |
| [📜 D25](#d25) | Nothing to calibrate from | Refuse on zero estimated hours | Test for no measured ticket | Same message for both |
| [📜 D26](#d26) | Heading icons | The document icon list | The theme's command icon | Not injectable |
| [📜 D27](#d27) | Figures shared by page and chart | Public methods of the chart | Duplicate them | Page depends on chart |
| [📜 D28](#d28) | A ticket's phase in the chart | From its ID | From its phase title | Assumes phase number order |
| [📜 D29](#d29) | Phase colours | Computed with `hsl()` | A list in the CSS | Not hand-picked |
| [📜 D30](#d30) | Graph text in the page script | Escaped | Left as the bootstrap | One helper |
| [📜 D31](#d31) | Order of token replacement | Figures, then data | One pass | Order matters |
| [📜 D32](#d32) | Validators of the models | One per field, grouped where a rule is shared | One shared validator everywhere | Mixed style |
| [📜 D33](#d33) | Range of hour values | One chained comparison | `math.isfinite` | Less obvious |
| [📜 D34](#d34) | Nested model inputs | Shape check only | Build inside the validator | Two kinds of error |
| [📜 D35](#d35) | Lane triples | Named in the graph's validator | A triple model | Dumps as mappings |
| [📜 D36](#d36) | Cross-field graph checks | One model validator | One per rule | First fault only |
| [📜 D37](#d37) | Checking dates | Pattern and `fromisoformat` | `fromisoformat` alone | An extra check |
| [📜 D38](#d38) | Date and ID rules in two models | Repeated | A shared helper | Duplication |
| [📜 D39](#d39) | Named feature in the parity row | The flow's class | The prose description | A path to keep current |
| [📜 D40](#d40) | Documenting the module | A section in the module README | A README of its own | A long README |
| [📜 D41](#d41) | Source of the README's exit codes | The code | The brief's list | Misses the write failure |
| [📜 D42](#d42) | README wording against code | Reword the README | Change code or keys | Longer step |
| [📜 D43](#d43) | An older broken link | Left alone | Repoint or remove | Still broken |
| [📜 D44](#d44) | The manual's chapter | Its own section, help only | A sample run | Reader sees no output |
| [📜 D45](#d45) | Settings built in tests | `model_validate` | Constructor with a `type: ignore` | Keyword form untested |
| [📜 D46](#d46) | Typed calls in model tests | Real typed values | Raw dictionaries | Coercion tested elsewhere |
| [📜 D47](#d47) | Narrowing JSON in tests | Checked narrowing | `cast` | A few helpers |
| [📜 D48](#d48) | Typing mixed test data | Explicit annotations | Ignore comments or casts | Long annotations |
| [📜 D49](#d49) | The plan tests' sample graph | A `GraphScenario` | The triple with a mapping | Triples tested elsewhere |
| [📜 D50](#d50) | Plan fixture of the calendar test | Smallest valid models | `model_construct` | A longer fixture |

## <a id="d1"></a>📜 D1: What makes a ticket merged

**Chosen:** a commit subject of the development branch names it · **Where:** [`src/hscaffold/module/ticket/schedule/history/history.py:89`](../../../src/hscaffold/module/ticket/schedule/history/history.py#L89) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Commit subject | The same definition as `DoneTickets.merged` (TKT-23) | Depends on how commits are titled |
| A committed explanation file, as the bootstrap | What the replaced script does | A second definition of done |

**Trade-off:** one definition of done over the bootstrap's exact behaviour. The start day is the newest naming commit's date, else the newest commit's, else today.

**Revisit when:** the engine's definition of done changes.

## <a id="d2"></a>📜 D2: Case of the graph's keys

**Chosen:** read and keep `per_day`, `external_items`, `estimate_h` and lane triples · **Where:** [`src/hscaffold/model/module/ticket/schedule/graph/graph.py:125`](../../../src/hscaffold/model/module/ticket/schedule/graph/graph.py#L125) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ As written | The file is in the read-only specifications and the bootstrap writes this form | D38 asks for kebab-case keys |
| Kebab-case | Follows D38 | Would not read the existing graph |

**Trade-off:** compatibility over the naming rule.

**Revisit when:** the bootstrap is removed and the graph may be rewritten.

## <a id="d3"></a>📜 D3: Where the kinds of area live

**Chosen:** `board-gantt.area-kinds` in the engine's configuration · **Where:** [`src/hscaffold/conf/app.yaml:8053`](../../../src/hscaffold/conf/app.yaml#L8053) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Catalogue with kebab-case ids | AGENT.md puts data in YAML | The patterns are the source project's paths, see the follow-up |
| Constants in Python, as the bootstrap | A direct port | Breaks the data rule |
| Per project, in the harness configuration | Fits adopting projects (named in the follow-up) | The specifications define no such key |

**Trade-off:** The source project's kinds are kept, without its service-image pattern, which depends on its back-end layout.

**Revisit when:** the open question on the default kinds is answered.

## <a id="d4"></a>📜 D4: Shape of the outputs

**Chosen:** the sections, tables, Mermaid charts and HTML chart of the bootstrap, with the graph's own scenario names, ISO dates and the phases chart on the scenario with most lanes · **Where:** [`src/hscaffold/module/ticket/schedule/page/page.py:189`](../../../src/hscaffold/module/ticket/schedule/page/page.py#L189) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ The bootstrap's shape | The specifications name no format, so this is the most conservative reading (TKT-8) | Carries its layout |
| Keep the bootstrap's fixed scenario names too | An exact port | They are the source project's own names |

**Trade-off:** three deliberate differences from the bootstrap.

**Revisit when:** the specifications name a format.

## <a id="d5"></a>📜 D5: Merged tickets in the outputs

**Chosen:** a Done list on the page and a `done` row in the chart data · **Where:** [`src/hscaffold/module/ticket/schedule/chart/chart.py:124`](../../../src/hscaffold/module/ticket/schedule/chart/chart.py#L124) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Drawn as done | Acceptance criterion 3 asks for it | More rows in the chart |
| Left out of the chart, as the bootstrap | Smaller chart | Fails criterion 3 |

**Trade-off:** none worth noting.

**Revisit when:** the requirement changes.

## <a id="d6"></a>📜 D6: Exit code of bad input

**Chosen:** 2 for bad options, roadmap, phase or calibration · **Where:** [`src/hscaffold/module/ticket/schedule/exception/ticket_schedule_errors.py:21`](../../../src/hscaffold/module/ticket/schedule/exception/ticket_schedule_errors.py#L21) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ 2 | I-T01-01 says invalid input exits 2 | A caller of the bootstrap sees another code |
| 1, as the bootstrap | Parity of codes | Against the interface |

**Trade-off:** the specification wins over parity.

**Revisit when:** the interface changes.

## <a id="d7"></a>📜 D7: Calibration option

**Chosen:** `--calibrate P<n>`, and the parity test changed to check it · **Where:** [`tests/e2e/parity/progress/test_efficiency.py:125`](../../../tests/e2e/parity/progress/test_efficiency.py#L125) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `--calibrate` | REQ-T04-12 and I-T01-01 name it | The test's expectation changes |
| `--from-phase` | The test stays as written | Against the specifications |

**Trade-off:** a test is edited to match the specification.

**Revisit when:** the requirement, still proposed, changes the name.

## <a id="d8"></a>📜 D8: Where the command class goes

**Chosen:** `command/board/gantt/`, with its test in a matching sub-folder · **Where:** [`src/hscaffold/command/board/gantt/gantt.py:16`](../../../src/hscaffold/command/board/gantt/gantt.py#L16) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A sub-folder | The board command folder already holds five Python files | One more folder and README |
| A sixth file with an exemption | Shorter path | Breaks `files-per-folder` |

**Trade-off:** a deeper path.

**Revisit when:** the board commands are regrouped.

## <a id="d9"></a>📜 D9: Writing the calibration

**Chosen:** edit the raw JSON object · **Where:** [`src/hscaffold/module/ticket/schedule/graph/graph.py:141`](../../../src/hscaffold/module/ticket/schedule/graph/graph.py#L141) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Edit the raw object | Keeps key order and omitted defaults | The file is held as a dictionary and a model, with one cast |
| Dump the validated model | One representation | Rewrites order and writes out defaults |

**Trade-off:** a small diff in the graph over a single representation.

**Revisit when:** the engine owns the graph's format.

## <a id="d10"></a>📜 D10: Writing the graph file

**Chosen:** `TextFile.replace` with the encoded bytes · **Where:** [`src/hscaffold/module/ticket/schedule/graph/graph.py:147`](../../../src/hscaffold/module/ticket/schedule/graph/graph.py#L147) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Atomic replace | Temporary file then rename, and no write when the bytes match | A CRLF or byte order mark copy is rewritten |
| `TextFile.write` or `Path.write_text` | Simpler | A stopped run can leave a partial file |

**Trade-off:** line ends of the graph are normalised on write.

**Revisit when:** a project must keep CRLF in the graph.

## <a id="d11"></a>📜 D11: Writing the two outputs

**Chosen:** one `TextFile.replace_all` call · **Where:** [`src/hscaffold/module/ticket/schedule/gantt/gantt.py:276`](../../../src/hscaffold/module/ticket/schedule/gantt/gantt.py#L276) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ `replace_all` | Both written or neither | Creates no folder |
| One write per output | Simpler per file | Page and chart could disagree |

**Trade-off:** none in practice, since both folders exist once the pages and the graph were read.

**Revisit when:** an output moves to a folder that may not exist.

## <a id="d12"></a>📜 D12: Comparing for staleness

**Chosen:** one `_stale` helper used by the write and by `--check` · **Where:** [`src/hscaffold/module/ticket/schedule/gantt/gantt.py:197`](../../../src/hscaffold/module/ticket/schedule/gantt/gantt.py#L197) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ One helper | The two modes cannot disagree | `--check` builds the whole plan |
| Separate logic | Each could be tuned | Two rules to keep equal |

**Trade-off:** building the plan is needed to compare anyway.

**Revisit when:** `--check` becomes too slow on a large roadmap; no timing was measured.

## <a id="d13"></a>📜 D13: Reading outputs to compare

**Chosen:** the chart is compared as bytes with CRLF folded to LF, only the plan page is decoded · **Where:** [`src/hscaffold/module/ticket/schedule/gantt/gantt.py:171`](../../../src/hscaffold/module/ticket/schedule/gantt/gantt.py#L171) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Bytes | A corrupted chart is repaired | It is reported as out of date, not as corrupt |
| Read both with `TextFile.read` | One way to read | A corrupted chart would be refused |

**Trade-off:** the chart is wholly generated, so rewriting it loses nothing of a person's.

**Revisit when:** the chart gains hand-written parts.

## <a id="d14"></a>📜 D14: When the Git and facts readers are built

**Chosen:** on first need, from the project's harness configuration · **Where:** [`src/hscaffold/module/ticket/schedule/gantt/gantt.py:116`](../../../src/hscaffold/module/ticket/schedule/gantt/gantt.py#L116) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Lazily | A broken roadmap is reported first, and the constructor reads no project file | Two helpers |
| In the constructor | Simpler | A configuration error would hide a roadmap error |

**Trade-off:** a little indirection. The flow still needs the board module on to read the development branch.

**Revisit when:** the flow no longer needs that configuration.

## <a id="d15"></a>📜 D15: Cycles of prerequisites

**Chosen:** order the tickets iteratively before ranking, refusing a cycle · **Where:** [`src/hscaffold/module/ticket/schedule/plan/plan.py:90`](../../../src/hscaffold/module/ticket/schedule/plan/plan.py#L90) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Order first | No recursion limit, clear error | One more pass |
| The bootstrap's memoised recursion | A direct port | A recursion limit |
| Trust the graph | Least code | A cycle would give a wrong or failing run |

**Trade-off:** one pass for a clear refusal.

**Revisit when:** not expected.

## <a id="d16"></a>📜 D16: The lane simulation

**Chosen:** one event-driven loop over open, working, waiting and review states · **Where:** [`src/hscaffold/module/ticket/schedule/lane/lane.py:35`](../../../src/hscaffold/module/ticket/schedule/lane/lane.py#L35) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Event loop | Exact hours, deterministic | Rescans the pending list at each event |
| Fixed time steps | Simple to follow | Inexact hours |
| A priority queue of events | Fewer scans | More structure |

**Trade-off:** acceptable at a roadmap's size; no timing was measured.

**Revisit when:** graphs grow large enough for the scans to matter.

## <a id="d17"></a>📜 D17: Critical path tie break

**Chosen:** follow the dependant that comes first in the priority order · **Where:** [`src/hscaffold/module/ticket/schedule/plan/plan.py:138`](../../../src/hscaffold/module/ticket/schedule/plan/plan.py#L138) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse the priority order | One tie break rule | A list index lookup per candidate |
| Compare ranks and ID keys again | No lookup | The rule written twice |

**Trade-off:** speed for one rule.

**Revisit when:** graphs grow large.

## <a id="d18"></a>📜 D18: Area overlap

**Chosen:** equal paths, or one a whole-segment prefix of the other · **Where:** [`src/hscaffold/module/ticket/schedule/area/area.py:34`](../../../src/hscaffold/module/ticket/schedule/area/area.py#L34) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Segment prefix on strings | No path objects | Relies on `areas()` normalising paths |
| `PurePosixPath.is_relative_to` | Standard library rule | Path objects for each comparison |
| Plain string prefix | Shortest | `src/a` would hold `src/ab` |

**Trade-off:** normalisation is a precondition.

**Revisit when:** areas may hold patterns.

## <a id="d19"></a>📜 D19: Dates past the calendar

**Chosen:** the calendar holds `calendar-days` working days (400), and a later hour gives its last day · **Where:** [`src/hscaffold/module/ticket/schedule/day/day.py:60`](../../../src/hscaffold/module/ticket/schedule/day/day.py#L60) · **Source:** plan (the bootstrap's 400 as a setting), clamp read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ A fixed, configurable length | The bootstrap's constant, now a setting | A longer plan is flattened onto the last day without a warning |
| Size the calendar from the schedule | No clamp | The chart data and the model would depend on the simulation |

**Trade-off:** a plan longer than 400 working days shows wrong end dates until the setting is raised.

**Revisit when:** a scenario approaches the limit.

## <a id="d20"></a>📜 D20: Matching commits to tickets

**Chosen:** `BranchTicket.done` on one subject at a time · **Where:** [`src/hscaffold/module/ticket/schedule/history/history.py:104`](../../../src/hscaffold/module/ticket/schedule/history/history.py#L104) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Per subject | One pass gives tickets and their days | One debug line per commit |
| One call on all subjects, then date lookup | Fewer calls | Two passes |

**Trade-off:** log volume.

**Revisit when:** the debug log grows too noisy.

## <a id="d21"></a>📜 D21: Finding the Git reference

**Chosen:** `MergeHistory` has its own `_ref` · **Where:** [`src/hscaffold/module/ticket/schedule/history/history.py:50`](../../../src/hscaffold/module/ticket/schedule/history/history.py#L50) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Own copy | Stays inside the task's files | Duplicates `DoneTickets`, and `merged` shares a name without a base class, against AGENT.md |
| A shared base class | Follows AGENT.md | Changes a file outside the task |
| Call the private helper of `DoneTickets` | No copy | Uses a private method |

**Trade-off:** recorded as a follow-up.

**Revisit when:** either reader is next changed.

## <a id="d22"></a>📜 D22: Pilot depths

**Chosen:** `graphlib.TopologicalSorter` · **Where:** [`src/hscaffold/module/ticket/schedule/pilot/pilot.py:114`](../../../src/hscaffold/module/ticket/schedule/pilot/pilot.py#L114) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Standard sorter | Iterative, and a cycle is a schedule error | Computes depths of members that hold no new area |
| The bootstrap's memoised recursion | Only what is needed | Ends in `RecursionError` on a cycle |

**Trade-off:** some unused depths.

**Revisit when:** not expected.

## <a id="d23"></a>📜 D23: The phase check in two classes

**Chosen:** `SizeCalibrator` and `PilotFinder` each check the phase · **Where:** [`src/hscaffold/module/ticket/schedule/calibration/calibration.py:59`](../../../src/hscaffold/module/ticket/schedule/calibration/calibration.py#L59) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Two copies | No shared folder, no shared public method | AGENT.md asks for similar logic to be written once |
| A shared base class or helper | One copy | A new folder, or one entity folder importing another |

**Trade-off:** a few duplicated lines.

**Revisit when:** a third caller needs the check.

## <a id="d24"></a>📜 D24: Order of the calibration checks

**Chosen:** check the phase against the graph, then read the facts and wrap their error · **Where:** [`src/hscaffold/module/ticket/schedule/calibration/calibration.py:105`](../../../src/hscaffold/module/ticket/schedule/calibration/calibration.py#L105) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Graph first | An absent phase is refused without reading any file | The roadmap is checked by two readers |
| Let the facts reader validate | One check | Another error type and exit code |

**Trade-off:** a re-wrapped error, keeping its cause and action.

**Revisit when:** the facts reader raises schedule errors itself.

## <a id="d25"></a>📜 D25: Nothing to calibrate from

**Chosen:** refuse when the estimated hours of the measured tickets are zero · **Where:** [`src/hscaffold/module/ticket/schedule/calibration/calibration.py:170`](../../../src/hscaffold/module/ticket/schedule/calibration/calibration.py#L170) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Zero estimated hours | Also avoids a division by zero if an estimate is 0 | The message speaks only of measurement |
| No measured ticket | Plainer to read | Leaves the division by zero |

**Trade-off:** one message for two causes.

**Revisit when:** an estimate of zero becomes a real case.

## <a id="d26"></a>📜 D26: Heading icons

**Chosen:** each class stores its own `DocumentIcons` and asks for `rule` or `template` · **Where:** [`src/hscaffold/module/ticket/schedule/calibration/calibration.py:135`](../../../src/hscaffold/module/ticket/schedule/calibration/calibration.py#L135), [`src/hscaffold/module/ticket/schedule/pilot/pilot.py:51`](../../../src/hscaffold/module/ticket/schedule/pilot/pilot.py#L51) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Document icon list | Constructors stay as the approved interface pins them | Read from the configuration on first call, not injectable in tests |
| The theme's command icon | A terminal icon source | Uses a command's key for something that is not a command |
| A template file for the heading | Data outside Python | The source test forbids icons there |
| An optional constructor parameter | Testable | Changes the approved interface |

**Trade-off:** testability for a stable interface.

**Revisit when:** the interface is next revised.

## <a id="d27"></a>📜 D27: Figures shared by the page and the chart

**Chosen:** `PlanPage` uses `GanttChart` for `ordered`, `end_h` and `busy` · **Where:** [`src/hscaffold/module/ticket/schedule/chart/chart.py:168`](../../../src/hscaffold/module/ticket/schedule/chart/chart.py#L168) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Public methods of the chart | Computed once | Beyond the plan's interface |
| Duplicate in both classes | No dependency | Two copies of each figure |
| A base class in a new file | Clean sharing | Outside the task's folders |

**Trade-off:** recorded as a follow-up.

**Revisit when:** the plan is next revised.

## <a id="d28"></a>📜 D28: A ticket's phase in the chart

**Chosen:** the phase number of its ID among the sorted numbers of the rows · **Where:** [`src/hscaffold/module/ticket/schedule/chart/chart.py:146-148`](../../../src/hscaffold/module/ticket/schedule/chart/chart.py#L146-L148) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ From the ID | Independent of title formatting | Assumes `plan.phases` is in phase order, which the builder gives |
| Match the phase title | No ordering assumption | Depends on removing the colon as the builder does |

**Trade-off:** the page's phase chart still matches by title, so the two ways coexist.

**Revisit when:** phases carry an explicit number.

## <a id="d29"></a>📜 D29: Phase colours

**Chosen:** computed in the page's script with `hsl()` · **Where:** [`src/hscaffold/conf/templates/ticket/schedule/chart.html:158`](../../../src/hscaffold/conf/templates/ticket/schedule/chart.html#L158) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Computed | Any number of phases | Not hand-picked, the same in light and dark themes |
| A list in the CSS | Chosen colours | A fixed count |
| A colour token filled from Python | Configurable | A token outside the interface |

**Trade-off:** looks for generality.

**Revisit when:** contrast proves poor.

## <a id="d30"></a>📜 D30: Graph text in the page script

**Chosen:** titles, areas and other text are escaped before `innerHTML` · **Where:** [`src/hscaffold/conf/templates/ticket/schedule/chart.html:159`](../../../src/hscaffold/conf/templates/ticket/schedule/chart.html#L159) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Escape | Markup in a title shows as text | One helper |
| The bootstrap's unescaped strings | Exact port | Markup in a title is interpreted |
| Build DOM nodes | No escaping needed | A rewrite of the script |

**Trade-off:** small. The follow-up on `<!--` in the embedded JSON remains.

**Revisit when:** the script is rewritten.

## <a id="d31"></a>📜 D31: Order of token replacement

**Chosen:** figure tokens first, `__DATA__` last · **Where:** [`src/hscaffold/module/ticket/schedule/chart/chart.py:230-234`](../../../src/hscaffold/module/ticket/schedule/chart/chart.py#L230-L234) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Data last | A token name in a title is never rewritten | The order matters |
| One pass with the data among the tokens | One loop | Titles could be rewritten |

**Trade-off:** an ordering to keep.

**Revisit when:** a template engine is used.

## <a id="d32"></a>📜 D32: Validators of the models

**Chosen:** mostly one `validate_<field>` each, with one shared validator for `starts_h` and `ends_h` and one for the four ticket lists · **Where:** [`src/hscaffold/model/module/ticket/schedule/calibration/calibration.py:100`](../../../src/hscaffold/model/module/ticket/schedule/calibration/calibration.py#L100), [`src/hscaffold/model/module/ticket/schedule/timeline/timeline.py:123`](../../../src/hscaffold/model/module/ticket/schedule/timeline/timeline.py#L123), [`src/hscaffold/model/module/ticket/schedule/plan/plan.py:175`](../../../src/hscaffold/model/module/ticket/schedule/plan/plan.py#L175) · **Source:** K09, K11

| Option | For | Against |
| --- | --- | --- |
| ✅ One per field, shared where one body serves | AGENT.md allows sharing, and each field's exception reads directly in the calibration | Repeated code, and `validate_hours` and `validate_tickets` are not named after each field |
| One shared validator mapping fields to exceptions | Less code | Messages are harder to read |
| A validator per field everywhere | One style | Identical bodies |

**Trade-off:** mixed style, as each task chose.

**Revisit when:** a convention test asks for one way.

## <a id="d33"></a>📜 D33: Range of hour values

**Chosen:** `0 <= value <= float_info.max` · **Where:** [`src/hscaffold/model/module/ticket/schedule/size/size.py:63`](../../../src/hscaffold/model/module/ticket/schedule/size/size.py#L63) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Chained comparison | Refuses NaN, infinity and huge integers at once | Less obvious to read |
| `value < 0` only | Simplest | Lets NaN and infinity through |
| `math.isfinite` | Explicit | Can raise `OverflowError` on a huge integer |

**Trade-off:** readability for one safe expression.

**Revisit when:** not expected.

## <a id="d34"></a>📜 D34: Nested model inputs

**Chosen:** check only the shape (mapping, list or model) and let Pydantic validate the content · **Where:** [`src/hscaffold/model/module/ticket/schedule/graph/graph.py:79`](../../../src/hscaffold/model/module/ticket/schedule/graph/graph.py#L79), [`src/hscaffold/model/module/ticket/schedule/plan/plan.py:113`](../../../src/hscaffold/model/module/ticket/schedule/plan/plan.py#L113), [`src/hscaffold/model/module/ticket/schedule/setting/setting.py:126`](../../../src/hscaffold/model/module/ticket/schedule/setting/setting.py#L126) · **Source:** K09, K10, K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Shape only | A bad value raises the nested model's exception, which names the field | A parent can surface a nested exception or a `ValidationError` |
| Build or wrap inside the parent | One parent exception | More code and a less precise error |
| Leave even the type to Pydantic | Least code | A wrong type gives a `ValidationError` |

**Trade-off:** the graph reader handles both kinds of error.

**Revisit when:** a caller needs one exception per model.

## <a id="d35"></a>📜 D35: Lane triples

**Chosen:** the graph's `lanes` validator turns each triple into a named mapping · **Where:** [`src/hscaffold/model/module/ticket/schedule/graph/graph.py:99`](../../../src/hscaffold/model/module/ticket/schedule/graph/graph.py#L99) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ In the graph | The graph's way of writing stays in `TicketGraph` | `model_dump` writes mappings, which still load |
| A `before` model validator on `GraphScenario` | Any caller could pass triples | The scenario model learns the file format |
| A separate triple model | Explicit | One more model |

**Trade-off:** dumps do not reproduce the file's form, which D9 avoids needing.

**Revisit when:** the graph is written from the model.

## <a id="d36"></a>📜 D36: Cross-field checks of the graph

**Chosen:** one `after` model validator for sizes, prerequisites and scenario names · **Where:** [`src/hscaffold/model/module/ticket/schedule/graph/graph.py:190`](../../../src/hscaffold/model/module/ticket/schedule/graph/graph.py#L190) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ One validator | One pass, rules checked where AGENT.md puts cross-field rules | Only the first fault is reported |
| One validator per rule | Smaller methods | More passes |
| Checks in the reader module | Keeps the model plain | A model could be invalid |

**Trade-off:** a person may need several runs to fix several faults.

**Revisit when:** all faults should be listed at once.

## <a id="d37"></a>📜 D37: Checking dates

**Chosen:** a `YYYY-MM-DD` pattern together with `date.fromisoformat` · **Where:** [`src/hscaffold/model/module/ticket/schedule/wait/wait.py:65`](../../../src/hscaffold/model/module/ticket/schedule/wait/wait.py#L65), [`src/hscaffold/model/module/ticket/schedule/merge/merge.py:67`](../../../src/hscaffold/model/module/ticket/schedule/merge/merge.py#L67) · **Source:** K10, K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Both checks | Strict | Refusal written twice in the wait model |
| `fromisoformat` alone | One call | Also reads basic and week forms |
| `strptime` with `%Y-%m-%d` | One call | Accepts unpadded months |

**Trade-off:** a little more code. The wait model parses first, the other models match first.

**Revisit when:** a shared date type exists.

## <a id="d38"></a>📜 D38: Date and ID rules in two models

**Chosen:** repeated in `MergedTickets` and `RoadmapPlan` · **Where:** [`src/hscaffold/model/module/ticket/schedule/plan/plan.py:84`](../../../src/hscaffold/model/module/ticket/schedule/plan/plan.py#L84) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Repeat | No file outside the task's list | Duplication |
| A shared base class or helper | Written once | A file outside the task |

**Trade-off:** duplication for a contained task.

**Revisit when:** a third model needs the same rule.

## <a id="d39"></a>📜 D39: Named feature in the parity row

**Chosen:** `RoadmapGantt`, behind `hscaffold board gantt` · **Where:** [`docs/technical/parity.md:125`](../../../docs/technical/parity.md#L125) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Name the class | Matches other carried rows and can be checked | A dotted path to keep current |
| Keep the failing rows' prose | No upkeep | Says nothing about the engine |

**Trade-off:** upkeep on a rename.

**Revisit when:** the class moves.

## <a id="d40"></a>📜 D40: Documenting the schedule package

**Chosen:** one section, with a flow list and a tree, in the ticket module README · **Where:** [`src/hscaffold/module/ticket/README.md:1093`](../../../src/hscaffold/module/ticket/README.md#L1093) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ A section | One page to read | A long README grows longer |
| A README in the package | Shorter pages | A file outside the brief |

**Trade-off:** length.

**Revisit when:** the README is split.

## <a id="d41"></a>📜 D41: Source of the README's exit codes

**Chosen:** write them from the command and the flow · **Where:** [`src/hscaffold/command/board/gantt/README.md`](../../../src/hscaffold/command/board/gantt/README.md) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ From the code | States the rule on combined options, which the brief did not spell out | The review found the failed-write exit 1 missing |
| Copy the brief's list | No reading of code | Incomplete on options |

**Trade-off:** the gap is a follow-up.

**Revisit when:** the follow-up is done.

## <a id="d42"></a>📜 D42: README wording against the code

**Chosen:** reword the three settings rows and step 7 to match the code · **Where:** [`src/hscaffold/conf/README.md:283`](../../../src/hscaffold/conf/README.md#L283), [`src/hscaffold/module/ticket/README.md:1093-1141`](../../../src/hscaffold/module/ticket/README.md#L1093-L1141) · **Source:** K20, after review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Reword | The code follows the specifications, and keys stay as named there | Step 7 is a longer paragraph |
| Change the code | README untouched | Behaviour would leave the requirement |
| Add a note only | Smaller edit | The wrong phrase would stay |

**Trade-off:** length for accuracy.

**Revisit when:** the calibration rule changes.

## <a id="d43"></a>📜 D43: An older broken link

**Chosen:** left unchanged in the configuration README and reported · **Where:** [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ Leave and report | The right target is not clear, so no fact is invented (TKT-8) | The link stays broken |
| Repoint or remove it | No broken link | Guesses the intent |

**Trade-off:** the link in the workflow-pack row waits for someone who knows its target.

**Revisit when:** that README is next changed.

## <a id="d44"></a>📜 D44: The manual's chapter

**Chosen:** its own section with `--help` and the options, plus a line in the board help sample · **Where:** [`docs/manual/f06-board-gitflow-and-release.md:90-120`](../../../docs/manual/f06-board-gitflow-and-release.md#L90-L120) · **Source:** K09 (documentation task)

| Option | For | Against |
| --- | --- | --- |
| ✅ Help only | As the chapter does for other commands, and no output to keep current | No view of the plan or table |
| A sample run | Shows the result | Output to maintain |
| Under the card-moving section | Fewer headings | Unrelated subject |

**Trade-off:** less illustration.

**Revisit when:** readers need examples.

## <a id="d45"></a>📜 D45: Settings built in tests

**Chosen:** `GanttSettings.model_validate` on a dictionary · **Where:** [`tests/model/module/ticket/schedule/setting/test_setting.py:58`](../../../tests/model/module/ticket/schedule/setting/test_setting.py#L58), [`tests/module/ticket/schedule/plan/test_plan.py:169`](../../../tests/module/ticket/schedule/plan/test_plan.py#L169) · **Source:** K02, K04

| Option | For | Against |
| --- | --- | --- |
| ✅ `model_validate` | mypy passes with no ignore, with field names and data keys both covered | The keyword constructor form is not exercised, and names are not type checked |
| The Pydantic mypy plugin | Typed constructor | Changes the project file, outside the task |
| `type: ignore` | Keeps the constructor | Suppresses a check |

**Trade-off:** `extra="forbid"` still refuses a wrong name at run time.

**Revisit when:** the mypy plugin is adopted.

## <a id="d46"></a>📜 D46: Typed calls in model tests

**Chosen:** pass `CalibrationRule.RATIO` and a real `SizeCalibration` · **Where:** [`tests/model/module/ticket/schedule/calibration/test_calibration.py:55`](../../../tests/model/module/ticket/schedule/calibration/test_calibration.py#L55), [`tests/model/module/ticket/schedule/size/test_size.py:36`](../../../tests/model/module/ticket/schedule/size/test_size.py#L36) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Typed values | Type correct | Raw coercion is not tested by these calls |
| `model_validate` on dictionaries or `type: ignore` | Tests raw input | Untyped or suppressed |

**Trade-off:** raw coercion stays covered by the `model_validate` tests.

**Revisit when:** not expected.

## <a id="d47"></a>📜 D47: Narrowing JSON in tests

**Chosen:** narrow `JsonValue` with `isinstance` assertions or a `TypeAdapter` · **Where:** [`tests/module/ticket/schedule/gantt/test_gantt.py:57`](../../../tests/module/ticket/schedule/gantt/test_gantt.py#L57), [`tests/module/ticket/schedule/chart/test_chart.py:118`](../../../tests/module/ticket/schedule/chart/test_chart.py#L118), [`tests/module/ticket/schedule/graph/test_graph.py:60`](../../../tests/module/ticket/schedule/graph/test_graph.py#L60) · **Source:** K05, K07, K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Checked narrowing | The shape is checked at run time | A few helpers, two styles across files |
| `typing.cast` | Short | Checks nothing |
| `Any` | Short | Forbidden by D577 |
| Test-only models | Typed | More names and files |

**Trade-off:** more lines for a real check.

**Revisit when:** the chart data gets a model.

## <a id="d48"></a>📜 D48: Typing mixed test data

**Chosen:** explicit annotations (`Dict[str, JsonValue]`, a `Union` for plan data) and `pytest.param` with ids for nested cases · **Where:** [`tests/model/module/ticket/schedule/graph/test_graph.py:146`](../../../tests/model/module/ticket/schedule/graph/test_graph.py#L146), [`tests/model/module/ticket/schedule/plan/test_plan.py:72`](../../../tests/model/module/ticket/schedule/plan/test_plan.py#L72), [`tests/module/ticket/schedule/plan/test_plan.py:101`](../../../tests/module/ticket/schedule/plan/test_plan.py#L101) · **Source:** K01, K03, K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Annotate | No error suppressed, real model instances still passed | A long `Union` |
| Dump models to JSON | Simple type | Stops testing that the plan accepts instances |
| `cast`, ignore comments or wider helper parameters | Short | Hides or loosens types |

**Trade-off:** verbosity.

**Revisit when:** not expected.

## <a id="d49"></a>📜 D49: The plan tests' sample graph

**Chosen:** build the lane as a `GraphScenario` · **Where:** [`tests/model/module/ticket/schedule/plan/test_plan.py:41`](../../../tests/model/module/ticket/schedule/plan/test_plan.py#L41) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ The model | Fully type checked | The triple form is not exercised here |
| A triple with `type: ignore` or a mapping through `model_validate` | Exercises the triple | Untyped or suppressed |

**Trade-off:** triples are covered by the graph model's own tests.

**Revisit when:** not expected.

## <a id="d50"></a>📜 D50: Plan fixture of the calendar test

**Chosen:** the smallest valid models · **Where:** [`tests/module/ticket/schedule/day/test_day.py:17`](../../../tests/module/ticket/schedule/day/test_day.py#L17) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Valid models | A plan the models really accept | Longer than what the calendar reads |
| `model_construct` | Short | Skips validation |

**Trade-off:** fixture length.

**Revisit when:** a shared plan fixture exists.

## 🧐 Assumptions behind the choices

None.
