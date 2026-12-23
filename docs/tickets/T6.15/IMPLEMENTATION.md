# 🎫 T6.15: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Every figure of a report comes from the collected facts, and nothing is guessed ([BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), AC 1 to 5 of [TICKET.md](TICKET.md)).
- The phase report is unchanged and may cite epic reports (AC 8, [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- A missing epic report holds no later ticket (AC 7).
- The rules of [`AGENT.md`](../../../AGENT.md): one class per file, at most five Python files per folder, models in `model/` (D37), kebab-case keys (D38), no mocks.
- The code goes beside the phase report of T5.12, in `module/rule/efficiency/`.
- Other open tickets held the command files and the configuration templates list, so the ticket touches neither ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where epics come from | Roadmap ticket rows | A board milestone | An epic with no ticket row is not listed |
| [📜 D2](#d2) | Epic facts model | A copy of the shape of `PhaseFacts` | A generic base | Repeated validators |
| [📜 D3](#d3) | Facts reader | Subclass `PhaseFactsReader` | A separate reader | Coupled to the phase reader |
| [📜 D4](#d4) | Sharing the report checks | Delegate to `report_findings` | Copy the phase checks | Coupled to the checker's interface |
| [📜 D5](#d5) | Follow-up of previous levers | ID cited anywhere | Cited in table rows only | Lenient |
| [📜 D6](#d6) | Writing flow | Compose the phase writing | Subclass it | The analyst run becomes public |
| [📜 D7](#d7) | Ticket line | Compose the phase collection | Subclass or shared base | An unused phase-end object |
| [📜 D8](#d8) | Public analyst method | `analyse` | Private with a wrapper | A wider public surface |
| [📜 D9](#d9) | Template | Reuse the phase template | A new template | Placeholder `{phase}` holds an epic |
| [📜 D10](#d10) | Command wiring | Flows called from code | Wire `--epic` commands | No person can run it yet |
| [📜 D11](#d11) | Order of epic IDs | Tuple of integers | String sort | One helper method |
| [📜 D12](#d12) | `_epic_of` | One expression | `if`/`else` | Denser line |
| [📜 D13](#d13) | Order of exceptions | Sorted by name | Order of `PhaseFacts` | Differs from the phase file |
| [📜 D14](#d14) | Phase `findings` | One return statement | Keep the conditional | Relies on the reader |
| [📜 D15](#d15) | `__all__` test | Derived from `EXIT_CODES` | Hard-code the names | Coupled to that dictionary |
| [📜 D16](#d16) | Roadmap fixture | A dedicated helper | Extend `a_roadmap` | Duplicated page layout |
| [📜 D17](#d17) | Timing fixtures | Import the phase helpers | Copy them | Depends on their stability |
| [📜 D18](#d18) | Reader stand-in of the check tests | Skip `super().__init__` | Real reader over a fixture | Depends on the base's state |
| [📜 D19](#d19) | Check test setup | A `run()` helper | A fixture | Helper in the test file |
| [📜 D20](#d20) | Two wrong lever IDs | One parametrised test | Two tests | None of note |
| [📜 D21](#d21) | Phase equivalence test | Parametrised | Two tests | Three faults in one text |
| [📜 D22](#d22) | Order of `STRIPPED` | Compare pattern strings | Compare compiled patterns | Breaks on any pattern change |
| [📜 D23](#d23) | Spy on `analyse` | A recording subclass | A mock | A nested class |
| [📜 D24](#d24) | Prompt test | Exact whole prompt | Fragments | Breaks on wording |
| [📜 D25](#d25) | Reader stand-in of the writing tests | Nested in `a_reader` | Module-level class | Nesting |
| [📜 D26](#d26) | Writing stand-in of the collection tests | Nested in `EpicProject` | A separate file | Nesting |
| [📜 D27](#d27) | Done set in tests | A real Git repository | A stand-in list | Git files excluded from the comparison |
| [📜 D28](#d28) | README chart | One flow chart | One per class | Simplified collaborators |
| [📜 D29](#d29) | Model in the README | Beside `PhaseFacts` in the diagram | Prose only | A longer diagram |

## <a id="d1"></a>📜 D1: Where the epics come from

**Chosen:** the first word of the epic field of each roadmap ticket row · **Where:** [`src/hscaffold/module/rule/efficiency/epic/fact/fact.py:57-66`](../../../src/hscaffold/module/rule/efficiency/epic/fact/fact.py#L57-L66) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Roadmap rows, through `Roadmap.rows()` | Uses the existing roadmap reader, needs no host | An epic with no ticket row does not exist for the engine |
| A board milestone | [PLAN.md](PLAN.md) names it as the other source | No Git host is read by the efficiency code |

**Trade-off:** [UC-F7-10](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-10-write-the-efficiency-report-of-an-epic.md) does not say where epic data comes from, so the roadmap was taken.

**Revisit when:** a use case names the board as the source of epics.

## <a id="d2"></a>📜 D2: The model of the epic facts

**Chosen:** a model with the shape of `PhaseFacts` · **Where:** [`src/hscaffold/model/module/rule/efficiency/epic/epic.py:32`](../../../src/hscaffold/model/module/rule/efficiency/epic/epic.py#L32) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ A second model, `EpicFacts` | One class per entity, leaves [`src/hscaffold/model/module/rule/efficiency/phase/phase.py`](../../../src/hscaffold/model/module/rule/efficiency/phase/phase.py) untouched | Repeats its validators |
| A generic base shared with `PhaseFacts` | [`AGENT.md`](../../../AGENT.md) asks for similar logic to be written once | Changes the phase model, which AC 8 keeps stable |
| A compiled pattern with `fullmatch` | No slicing of the anchors | The chosen code follows the brief with a string pattern |

**Trade-off:** duplication for an untouched phase model. The review lists a shared base as a follow-up.

**Revisit when:** a third scope needs the same facts, or the follow-up is taken.

## <a id="d3"></a>📜 D3: How the facts are read

**Chosen:** `EpicFactsReader` subclasses `PhaseFactsReader` · **Where:** [`src/hscaffold/module/rule/efficiency/epic/fact/fact.py:20-51`](../../../src/hscaffold/module/rule/efficiency/epic/fact/fact.py#L20-L51) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Subclass | Reuses `ticket()` and the done check, and fits where a phase reader is expected | Depends on the inherited methods |
| A separate reader | No coupling to the phase reader | Would copy the reading of each ticket |

**Trade-off:** coupling for one implementation of the ticket figures.

**Revisit when:** the two readers need different figures per ticket.

## <a id="d4"></a>📜 D4: Sharing the checks of a report

**Chosen:** `EpicReportCheck` delegates to `report_findings` and adds the follow-up check · **Where:** [`src/hscaffold/module/rule/efficiency/epic/check/check.py:89-111`](../../../src/hscaffold/module/rule/efficiency/epic/check/check.py#L89-L111) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Delegate, with the lever pattern and scope as arguments | One implementation of the checks | The phase checker gains two public methods |
| Duplicate the phase checks in the epic class | No change to the phase checker | Two copies of the checks |

**Trade-off:** coupling to the checker's interface. The same change strips `LV-E` IDs before figures are read ([`src/hscaffold/module/rule/efficiency/check/check.py:55`](../../../src/hscaffold/module/rule/efficiency/check/check.py#L55)), so that a phase report may cite them.

**Revisit when:** the epic report gets sections of its own.

## <a id="d5"></a>📜 D5: When a previous lever counts as followed up

**Chosen:** its ID appears anywhere in the new text · **Where:** [`src/hscaffold/module/rule/efficiency/epic/check/check.py:101-108`](../../../src/hscaffold/module/rule/efficiency/epic/check/check.py#L101-L108) · **Source:** K12, [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Cited anywhere | Follows the brief, a mechanical test of AC 6 | Lenient, and it does not judge what the report says about the lever |
| Only in table rows | Stricter | The brief does not ask for a table |

**Trade-off:** a citation is taken as the follow-up. The IDs to follow up are read from any table row of the previous report ([`src/hscaffold/module/rule/efficiency/epic/check/check.py:70-87`](../../../src/hscaffold/module/rule/efficiency/epic/check/check.py#L70-L87)), which the review asks to limit to its Levers section and scope.

**Revisit when:** that follow-up is taken, or a citation with no explanation is seen in a report.

## <a id="d6"></a>📜 D6: How the writing flow reuses the phase flow

**Chosen:** composition with an `EfficiencyReportWriting` · **Where:** [`src/hscaffold/module/rule/efficiency/epic/writing/writing.py:58`](../../../src/hscaffold/module/rule/efficiency/epic/writing/writing.py#L58) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Compose, reuse `template()` and `analyse()` | One analyst run and one template, follows the brief's interface | The analyst run must be public |
| Subclass `EfficiencyReportWriting` | Inherits the run | The review and brief give the epic flow its own `prompt` and `write` |
| Copy the analyst run | No change to the phase flow | Two copies of the agent run and its errors |

**Trade-off:** `write` itself still repeats the not-done guard and the printing of findings, listed as a follow-up.

**Revisit when:** a shared write, check and keep step is extracted.

## <a id="d7"></a>📜 D7: How the epic collection gets the ticket line

**Chosen:** hold an `EfficiencyCollection` and call `ticket_line` · **Where:** [`src/hscaffold/module/rule/efficiency/epic/collect/collect.py:59`](../../../src/hscaffold/module/rule/efficiency/epic/collect/collect.py#L59) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Composition | Follows the approved interface, avoids overriding methods with other types | Builds one extra object with an unused default `PhaseEnd` |
| Subclass `EfficiencyCollection` | Inherits the line | `lines` and `collect` do not share a signature |
| A shared base of both collections | One home for the line | Restructures the phase collection |

**Trade-off:** one unused object per epic collection.

**Revisit when:** a third collection needs the ticket line.

## <a id="d8"></a>📜 D8: Making the analyst run public

**Chosen:** `_analyst` renamed `analyse`, body unchanged · **Where:** [`src/hscaffold/module/rule/efficiency/writing/writing.py:153`](../../../src/hscaffold/module/rule/efficiency/writing/writing.py#L153) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Public method | What the epic flow and its tests call | A wider public surface |
| Keep it private behind a wrapper | The old name stays | Adds a method that only forwards |

**Trade-off:** a public method for reuse.

**Revisit when:** the analyst run moves to a class of its own.

## <a id="d9"></a>📜 D9: The template of an epic report

**Chosen:** the phase template, with `{phase}` replaced by the epic ID · **Where:** [`src/hscaffold/module/rule/efficiency/epic/writing/writing.py:104`](../../../src/hscaffold/module/rule/efficiency/epic/writing/writing.py#L104) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse [`src/hscaffold/conf/templates/rule/efficiency-report.md`](../../../src/hscaffold/conf/templates/rule/efficiency-report.md) | Same sections and checks, no new configuration | The placeholder name says phase |
| A new epic template | Wording of its own | [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) and [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) were held by T5.31 |

**Trade-off:** phase wording in the template for no conflict with an open ticket.

**Revisit when:** the epic report needs other sections.

## <a id="d10"></a>📜 D10: No command line yet

**Chosen:** the flows are called from code · **Where:** [`src/hscaffold/module/rule/README.md:729-731`](../../../src/hscaffold/module/rule/README.md#L729-L731) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ No wiring | The phase commands do not exist either, and no open ticket's file is touched | No person can run the report |
| Wire `collect --epic` and `check --epic` | The names are Proposed in UC-F7-10 | [`src/hscaffold/command/hscaffold.py`](../../../src/hscaffold/command/hscaffold.py) and [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) were held by T3.11 and T6.09 |

**Trade-off:** usable only from code.

**Revisit when:** a ticket wires the `rule efficiency` commands.

## <a id="d11"></a>📜 D11: Sorting epic and ticket IDs

**Chosen:** a tuple of integers through `_key` · **Where:** [`src/hscaffold/module/rule/efficiency/epic/fact/fact.py:68-77`](../../../src/hscaffold/module/rule/efficiency/epic/fact/fact.py#L68-L77) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Integers of the dotted parts | `E1.10` sorts after `E1.2`, flat code with no nested function | Needs a helper method |
| Regex extraction | Also numeric | More code for the same order |
| String sort | No helper | Puts `E1.10` before `E1.2` |

**Trade-off:** one small method.

**Revisit when:** the ID format changes.

## <a id="d12"></a>📜 D12: The shape of `_epic_of`

**Chosen:** a one-statement expression · **Where:** [`src/hscaffold/module/rule/efficiency/epic/fact/fact.py:57-66`](../../../src/hscaffold/module/rule/efficiency/epic/fact/fact.py#L57-L66) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ One expression | Exempt from the silent-function convention, no noise log | Denser |
| A two-line `if`/`else` | Easier to read | Would need a log call |

**Trade-off:** density for no useless log.

**Revisit when:** the function needs a second step.

## <a id="d13"></a>📜 D13: The order of the model exceptions

**Chosen:** sorted by name after the base · **Where:** [`src/hscaffold/model/module/rule/efficiency/epic/exception/epic_facts_exceptions.py:6-23`](../../../src/hscaffold/model/module/rule/efficiency/epic/exception/epic_facts_exceptions.py#L6-L23) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Sorted by name | The exception convention test requires it | Differs from the phase file, as `Epic` sorts before `HostAvailable` |
| The order copied from `PhaseFacts` | Parallel files | Fails the convention |

**Trade-off:** none beyond the lost parallel.

**Revisit when:** the convention changes.

## <a id="d14"></a>📜 D14: The phase `findings` after the split

**Chosen:** one return statement with `facts.phase[1:]` · **Where:** [`src/hscaffold/module/rule/efficiency/check/check.py:375-385`](../../../src/hscaffold/module/rule/efficiency/check/check.py#L375-L385) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Single statement | Exempt from the silent-function convention | Behaves differently for a phase not starting with `P`, which the reader refuses |
| Keep the conditional in a local variable | Same behaviour for any input | A two-statement body that logs nothing fails the convention |

**Trade-off:** relies on the phase reader's guarantee.

**Revisit when:** `PhaseFacts` is built from another source.

## <a id="d15"></a>📜 D15: Testing the exported errors

**Chosen:** one test reading `__all__`, with names derived from `EXIT_CODES` · **Where:** [`tests/module/rule/efficiency/exception/test_efficiency_errors.py:58`](../../../tests/module/rule/efficiency/exception/test_efficiency_errors.py#L58) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Derive from `EXIT_CODES` | No second list | Coupled to that dictionary |
| Hard-code the nine names | Independent check | A second list to keep |

**Trade-off:** coupling for one list.

**Revisit when:** `EXIT_CODES` stops listing every error.

## <a id="d16"></a>📜 D16: The roadmap fixture of the reader tests

**Chosen:** a helper `a_roadmap_of_epics` with default epics (a range, `E1.2`, `E1.10`, `E2.1`) · **Where:** [`tests/module/rule/efficiency/epic/fact/helpers.py:17`](../../../tests/module/rule/efficiency/epic/fact/helpers.py#L17) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ A dedicated helper | One shared fixture covers order and ranges, leaves the other task's helper untouched | Duplicates the page layout |
| Extend `a_roadmap` of the phase helpers | One layout | Edits a file outside the task |
| Build roadmaps in each test | Self-contained tests | Repetition |

**Trade-off:** duplicated layout.

**Revisit when:** the phase page format changes.

## <a id="d17"></a>📜 D17: Timing and done fixtures

**Chosen:** import `with_timings`, `a_call` and `a_done` by full path · **Where:** [`tests/module/rule/efficiency/epic/fact/test_fact.py:17`](../../../tests/module/rule/efficiency/epic/fact/test_fact.py#L17) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Import | No duplication | Depends on the phase helpers staying stable |
| Copy locally | Independent | Two copies |

**Trade-off:** a cross-folder test dependency.

**Revisit when:** the phase helpers change shape.

## <a id="d18"></a>📜 D18: The reader stand-in of the check tests

**Chosen:** subclass `EpicFactsReader` and skip `super().__init__` · **Where:** [`tests/module/rule/efficiency/epic/check/helpers.py:10`](../../../tests/module/rule/efficiency/epic/check/helpers.py#L10) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Skip the base constructor | Simple, no file access | Depends on the base having no state that `read_epic` or `previous` needs |
| Call `super().__init__(root)` | Full base state | Named by the worker, no reason given against it beyond simplicity |
| A real reader over a fixture repository | Closer to production | More setup |

**Trade-off:** simplicity over fidelity. The review asks for one full-flow test with a real reader.

**Revisit when:** that test is added, or the base gains state these methods read.

## <a id="d19"></a>📜 D19: The setup of the check tests

**Chosen:** a `run()` helper that writes the files and runs `check()` with `asyncio.run` · **Where:** [`tests/module/rule/efficiency/epic/check/test_check.py:32`](../../../tests/module/rule/efficiency/epic/check/test_check.py#L32) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ A helper function | Short tests, no extra file within the two allowed | Lives in the test file |
| Repeat the setup in each test | Self-contained | Repetition |
| A fixture in a `conftest` | Standard pytest | Needs a third file |

**Trade-off:** a local helper.

**Revisit when:** a second test class needs the same setup.

## <a id="d20"></a>📜 D20: The two wrong lever IDs

**Chosen:** one parametrised test for another epic and for a phase · **Where:** [`tests/module/rule/efficiency/epic/check/test_check.py:82`](../../../tests/module/rule/efficiency/epic/check/test_check.py#L82) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Parametrised | Same message, so one behaviour | None of note |
| One test per case | Names each case | Repetition |

**Trade-off:** none of note.

**Revisit when:** the two cases get different messages.

## <a id="d21"></a>📜 D21: Testing that the phase check is unchanged

**Chosen:** one test parametrised over a valid and a broken report · **Where:** [`tests/module/rule/efficiency/check/test_check.py:157`](../../../tests/module/rule/efficiency/check/test_check.py#L157) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Parametrised | The convention for cases of one behaviour | The broken case combines an unknown figure, a placeholder and a wrong lever ID |
| Two separate tests | Each named | Repetition |

**Trade-off:** a failure of the broken case needs reading to locate.

**Revisit when:** the case becomes hard to diagnose.

## <a id="d22"></a>📜 D22: Pinning the order of `STRIPPED`

**Chosen:** compare the pattern strings of the whole list · **Where:** [`tests/module/rule/efficiency/check/test_check.py:186`](../../../tests/module/rule/efficiency/check/test_check.py#L186) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Compare strings | Readable diff, pins the whole list | Breaks if any pattern changes |
| Compare compiled patterns with `==` | Compares flags too | Less readable diff |
| Test only the relative position of two patterns | Survives other changes | Pins less |

**Trade-off:** a brittle but complete check.

**Revisit when:** the list changes often, for example with the plain-prose report name follow-up.

## <a id="d23"></a>📜 D23: Seeing the calls to `analyse`

**Chosen:** a real subclass of `EfficiencyReportWriting` defined inside `a_flow` · **Where:** [`tests/module/rule/efficiency/epic/writing/helpers.py:138-150`](../../../tests/module/rule/efficiency/epic/writing/helpers.py#L138-L150) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Recording subclass | Proves `write()` goes through the public `analyse`, once | A nested class in the helpers |
| A `unittest.mock` spy | Short | Forbidden by [`AGENT.md`](../../../AGENT.md) |
| Count prompts in the stand-in tool only | No subclass | Does not show which method was used |

**Trade-off:** nesting for proof of the call path.

**Revisit when:** the analyst run moves to a class of its own.

## <a id="d24"></a>📜 D24: Testing the prompt

**Chosen:** compare the whole prompt with the exact expected string · **Where:** [`tests/module/rule/efficiency/epic/writing/test_writing.py:24`](../../../tests/module/rule/efficiency/epic/writing/test_writing.py#L24) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Exact string | Strict on order and wording | Breaks on any wording change |
| Assert fragments and their order | Tolerates wording | Misses changes |

**Trade-off:** maintenance for strictness.

**Revisit when:** the wording is revised often.

## <a id="d25"></a>📜 D25: The reader stand-in of the writing tests

**Chosen:** a class nested in `a_reader`, with fixed `read_epic` and `previous` · **Where:** [`tests/module/rule/efficiency/epic/writing/helpers.py:123-126`](../../../tests/module/rule/efficiency/epic/writing/helpers.py#L123-L126) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Nested | Follows the phase helpers, no second class per file | Nesting |
| A module-level class in the helpers | Flatter | A second top-level class beside others |

**Trade-off:** nesting for the file-shape rule.

**Revisit when:** another test file needs the same stand-in.

## <a id="d26"></a>📜 D26: The writing stand-in of the collection tests

**Chosen:** nested in `EpicProject` · **Where:** [`tests/module/rule/efficiency/epic/collect/helpers.py:40`](../../../tests/module/rule/efficiency/epic/collect/helpers.py#L40) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Nested, as `SampleProject` nests `StandInDone` | Meets the two-file limit of the brief and one class per file | Nesting |
| A separate stand-in file | Flatter | The brief allowed two files only |

**Trade-off:** nesting.

**Revisit when:** the stand-in is shared.

## <a id="d27"></a>📜 D27: The done set in the collection tests

**Chosen:** a real Git repository built by `a_done`, with Git's own folder left out of the tree comparison · **Where:** [`tests/module/rule/efficiency/epic/collect/helpers.py:112`](../../../tests/module/rule/efficiency/epic/collect/helpers.py#L112) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Real repository | Closer to production, no mocks | Git's own files must be excluded from the "no file written" comparison |
| A `DoneTickets` stand-in listing fixed tickets | Faster to set up | Further from production |

**Trade-off:** a filter in the comparison.

**Revisit when:** the tests become too slow.

## <a id="d28"></a>📜 D28: The chart of the epic report in the README

**Chosen:** one Mermaid flow chart with the names the brief lists · **Where:** [`src/hscaffold/module/rule/README.md:712-723`](../../../src/hscaffold/module/rule/README.md#L712-L723) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ One chart | Shows the whole flow in the README's style | Simplifies the internal collaborators |
| Draw from the class names of the code only | Matches the code exactly | Loses the steps between classes |
| One diagram per class | More detail | Longer README |

**Trade-off:** less detail.

**Revisit when:** the flow gains steps.

## <a id="d29"></a>📜 D29: The model in the model README

**Chosen:** `EpicFacts` in the class diagram beside `PhaseFacts`, with its own exception row · **Where:** [`src/hscaffold/model/module/rule/README.md:601`](../../../src/hscaffold/model/module/rule/README.md#L601) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ In the diagram | Shows the parallel with `PhaseFacts` | A slightly longer diagram |
| Prose only | Shorter | Hides the parallel |
| A separate model subsection | Room for detail | Splits related models |

**Trade-off:** diagram length.

**Revisit when:** a shared base of the two models is introduced.

## 🧐 Assumptions behind the choices

- The Proposed names of UC-F7-10 (the `--epic` commands, the report path and the lever IDs) are followed: supports [D9](#d9) and [D10](#d10).
- AC 6 is checked as "every lever ID of the previous report is cited", the plan the person approved: supports [D5](#d5).
- The phase reader refuses any phase not written `P<n>`: supports [D14](#d14).
- An epic with no ticket row is not listed, matching UC-F7-10 alternative flow 3: supports [D1](#d1).
- `analyse` is public so that the epic flow and a recording subclass can call it: supports [D8](#d8) and [D23](#d23).
- The test stand-ins built as subclasses and the real Git done set are accepted: supports [D18](#d18) and [D27](#d27).
