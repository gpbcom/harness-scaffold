# 🎫 T5.29: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Storage is asked once the personas and the entities are confirmed, and the person who asks earlier is never refused ([BR-F11-09](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md)).
- A draft page exists only after the person approves it, and the agent changes no persona and no entity ([UC-F11-09](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md)).
- The data model check asks and never changes the exit code ([BR-F4-12](../../specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md), [BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)), and a project without entity pages sees no change ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- A language is added by a pack, never by changing the engine ([REQ-T02-01](../../specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md)).
- The layers, one class per file, five files per folder, async after sync and the logging rules, each held by a convention test ([`AGENT.md`](../../../AGENT.md)).
- Other tickets held the command line, the specification check, `conf/` and some READMEs, so the plan changes none of them ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the confirmation and the lift are kept | TT-35 answers | A place of their own | The gate depends on a TT-35 topic |
| [📜 D2](#d2) | Order of the gate states | Lift checked first | The brief's order | Departs from the brief |
| [📜 D3](#d3) | How a gate answer is added | Build it in the gate and the record | Shared helper or `AnswerRecorder` | Copied code |
| [📜 D4](#d4) | How a pack reads models | Optional `code_models` | An operation of `OPERATIONS` | Other packs read nothing |
| [📜 D5](#d5) | What the flow is, as a class | `AsyncRunnable` | `run(given)` returning an exit code | Empty `initialize` and `close` |
| [📜 D6](#d6) | Order of record and pages | Record, then pages, put back on refusal | Pages first | The record is written twice |
| [📜 D7](#d7) | What a change verdict does | One redraft of the changed entities | Ask again about everything | Settled entities ignore changes |
| [📜 D8](#d8) | Default for an unknown entity | Reject first | Approve first | One more key to add it |
| [📜 D9](#d9) | How pages are made | P3 creation, then fill | Extend or bypass the creation | Placeholders can be left |
| [📜 D10](#d10) | How a section is replaced | Up to the next heading | Match placeholder sentences | Other text is dropped |
| [📜 D11](#d11) | How states are written | One `States:` line | Bullets | Long lines |
| [📜 D12](#d12) | How `known` is decided | Whole-word match on FT-11 | `\b` or tokens | Plurals do not match |
| [📜 D13](#d13) | How `known` is set | `model_copy` | Revalidate or trust the agent | No validation on the copy |
| [📜 D14](#d14) | Which answers are entities | Exact question match | Any text with a separator | Rewording hides old answers |
| [📜 D15](#d15) | How the output is parsed | Last object with `entities` | One object only | Wrapped objects are missed |
| [📜 D16](#d16) | Where the brief lives | `ClassVar` sentences | Markdown template | Text in Python |
| [📜 D17](#d17) | What is wired | Nothing | Command and default checks | Not usable from the terminal yet |
| [📜 D18](#d18) | How names are matched and fields conflict | Simplest reading | Not named | Possible false or missed questions |
| [📜 D19](#d19) | Which conflicts are reported | One per type pair | Every pair of pages | Fewer pages named |
| [📜 D20](#d20) | How the fields table is read | Structural lines, two rows dropped | Masked text or separator detection | Assumes the template |
| [📜 D21](#d21) | Packs that cannot be built | Notice and warning | Raise | Code unchecked |
| [📜 D22](#d22) | How the code is walked | `os.walk` with pruning | `rglob` | Vendored code is read |
| [📜 D23](#d23) | Reader helpers and order | Own helpers, sorted by line | Shared base, body order | Duplication |
| [📜 D24](#d24) | Small forms in the code | `casefold`, list-only validators, `attrgetter` | `lower`, item checks, lambdas | Small inconsistencies |
| [📜 D25](#d25) | Base operation and helper logging | Log at `DEBUG` | Silent or exempt | Extra lines |
| [📜 D26](#d26) | Waiting message on resume | Separate helper | Inside `_show_next` | One more method |
| [📜 D27](#d27) | Model tests | Round trip by alias, frozen, hierarchy | Only the six tests | More tests |
| [📜 D28](#d28) | Enum test annotation | `Type[StrEnum]` | A narrower union | Less precise |
| [📜 D29](#d29) | Gate and resume test data | One builder, reused | Fixed samples | A test imports across folders |
| [📜 D30](#d30) | Gate test parametrisation | Explicit lists | Cross-product with skips | Longer list |
| [📜 D31](#d31) | Stand-in agents | Real classes | Scripted adapter or mock | Order only partly proven |
| [📜 D32](#d32) | Headless agent test | Stand-in adapter scripts | Fake adapter | Scripts print JSON |
| [📜 D33](#d33) | Shape of test helpers | One class per file | Module functions or more files | A nested class |
| [📜 D34](#d34) | Console in tests | In-memory streams | Shared helper or monkeypatch | Keys given up front |
| [📜 D35](#d35) | Test projects | Builders, explicit per test | Fixtures per variant | Slower, longer tests |
| [📜 D36](#d36) | Running the flow in tests | `execute()` | Three calls | Result read from an attribute |
| [📜 D37](#d37) | Proving nothing changed | Byte snapshot of the project | Two files only | Stricter than the brief |
| [📜 D38](#d38) | `known` test sentence | "reorders" only | Drop or flip the case | Depends on the wording |
| [📜 D39](#d39) | Code check tests | Stand-in pack, loose warning check | Real pack, exact message | Reader not exercised there |
| [📜 D40](#d40) | Pack and reader tests | Folders per reader, identity check | One file, result only | More files |
| [📜 D41](#d41) | Where the docs go | Sections beside their topic | A table row or a new README | Longer pages |
| [📜 D42](#d42) | README diagrams and tables | Flowchart, class diagram, one table | Other diagrams | Less detail |

## <a id="d1"></a>📜 D1: Where the confirmation and the lift are kept

**Chosen:** answered TT-35 answers with the option `complete` or `ask-storage-now` · **Where:** [`src/hscaffold/module/spec/data/model/gate/gate.py:94`](../../../src/hscaffold/module/spec/data/model/gate/gate.py#L94) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ TT-35 answers | Leaves FT-06 and FT-11 untouched, which UC-F11-09 requires; needs no new record field | A record with no TT-35 cannot be lifted |
| A field or file of its own | Works for any record | The specifications name no such place |

**Trade-off:** the gate depends on a topic that may be missing, which is a follow-up in [EXPLAIN.md](EXPLAIN.md).

**Revisit when:** the specifications say where the confirmation is kept.

## <a id="d2"></a>📜 D2: Order of the gate states

**Chosen:** the lift is checked before the not-applicable case · **Where:** [`src/hscaffold/module/spec/data/model/gate/gate.py:134`](../../../src/hscaffold/module/spec/data/model/gate/gate.py#L134) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Lift first | Passes the tests; a record without FT-06 or FT-11 can still be lifted | Departs from the brief's order |
| The brief's order | Follows the brief to the letter | Fails a test |

**Trade-off:** the behaviour follows the tests rather than the brief's order.

**Revisit when:** BR-F11-09 states an order.

## <a id="d3"></a>📜 D3: How a gate or entity answer is added to TT-35

**Chosen:** the gate and the record each build the answer, number it and rebuild the topic · **Where:** [`src/hscaffold/module/spec/data/model/gate/gate.py:94`](../../../src/hscaffold/module/spec/data/model/gate/gate.py#L94), [`src/hscaffold/module/spec/data/model/record/record.py:48`](../../../src/hscaffold/module/spec/data/model/record/record.py#L48) · **Source:** K10, K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Own code in each class | Stays inside each task's files; the gate keeps the topic state | Copied logic |
| `AnswerRecorder.choose` | Existing code | Needs an `InterviewQuestion` and would change the topic state |
| A shared helper | One copy | Needed a file outside both tasks |

**Trade-off:** duplication, listed as a follow-up.

**Revisit when:** a third writer appears, or the follow-up is taken.

## <a id="d4"></a>📜 D4: How a language pack reads the code's models

**Chosen:** an optional `code_models` that returns an empty list, overridden by the Python pack only · **Where:** [`src/hscaffold/extension/pack/pack.py:107`](../../../src/hscaffold/extension/pack/pack.py#L107) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Optional operation | The generic and TypeScript packs stay unchanged (D47); the engine names no language | Only Python code is checked |
| A twelfth abstract operation | Every pack must answer | Forces a change on every pack |
| A scanner in the engine | No pack change | Against REQ-T02-01 |

**Trade-off:** other languages raise no question.

**Revisit when:** a ticket gives another pack a reader.

## <a id="d5"></a>📜 D5: What the flow is, as a class

**Chosen:** `DataModelFlow` subclasses `AsyncRunnable`; inputs go to the constructor, the result is `exit_code` · **Where:** [`src/hscaffold/module/spec/data/model/model.py:29`](../../../src/hscaffold/module/spec/data/model/model.py#L29) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ `AsyncRunnable` | Passes the lifecycle convention and matches the tests | Departs from the brief's signature; `initialize` and `close` are empty |
| A plain `async run(given)` | What the brief states | Breaks the lifecycle rule |

**Trade-off:** two empty methods.

**Revisit when:** not expected while the convention holds. No factory builds the flow yet, as nothing in `src/` creates it.

## <a id="d6"></a>📜 D6: Order of the record and the pages

**Chosen:** write the record, create the pages, put the record back if refused · **Where:** [`src/hscaffold/module/spec/data/model/model.py:139`](../../../src/hscaffold/module/spec/data/model/model.py#L139) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Record then pages, with a restore | A refusal leaves no entity recorded without its page | `INTERVIEW.md` is written twice on that path; only a page refusal restores |
| Pages first | One record write | A failed record write would leave pages the record does not name |
| Keep the record | Simpler | Entities recorded with no page |

**Trade-off:** an extra write on a rare path.

**Revisit when:** an unwritable page, not only a refused one, must also restore the record.

## <a id="d7"></a>📜 D7: What a change verdict does

**Chosen:** redraft only the changed entities, once, and drop settled ones the redraft returns · **Where:** [`src/hscaffold/module/spec/data/model/model.py:162`](../../../src/hscaffold/module/spec/data/model/model.py#L162) · **Source:** K13, plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Redraft through `DataModelDrafting` | Keeps the gate check and the `known` marking; no entity is asked twice | A change the agent makes to a settled entity is ignored |
| Call `agent.draft` directly | Shorter | Skips both checks |
| Ask again about every entity | Sees every change | The person repeats decisions |

**Trade-off:** no change text is collected and the redraft brief asks the agent to keep the entities, so a change cannot take effect yet (follow-up).

**Revisit when:** the person approves the plan change of that follow-up.

## <a id="d8"></a>📜 D8: The default answer for an unknown entity

**Chosen:** reject is offered first · **Where:** [`src/hscaffold/module/spec/data/model/review/review.py:97`](../../../src/hscaffold/module/spec/data/model/review/review.py#L97) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Reject first | An empty line never adds an entity (UC-F11-09 error flow 3) | The person types `a` to add it |
| Approve first | Same default for every entity | An empty line adds a proposal |

**Trade-off:** one more key.

**Revisit when:** not expected under BR-F11-03.

## <a id="d9"></a>📜 D9: How entity pages are made

**Chosen:** create with `SpecPageCreation` (kind `E`, owner given by the caller), then fill and write with `TextFile.replace_all` · **Where:** [`src/hscaffold/module/spec/data/model/page/page.py:185`](../../../src/hscaffold/module/spec/data/model/page/page.py#L185) · **Source:** K12, plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Create, then fill | Reuses IDs, navigation and contents with no change to P3 code | A failure between the two leaves placeholders |
| Extend the creation to take section bodies | One write | Changes P3 code |
| Write pages directly | Full control | Redoes IDs and navigation |

**Trade-off:** not atomic.

**Revisit when:** the page creation accepts bodies.

## <a id="d10"></a>📜 D10: How a page section is replaced

**Chosen:** from its heading to the next level-2 heading or the footer rule · **Where:** [`src/hscaffold/module/spec/data/model/page/page.py:105`](../../../src/hscaffold/module/spec/data/model/page/page.py#L105) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ By headings | Works with a project's own placeholder | Drops other text in the section |
| Match the template's sentences | Keeps other text | Breaks when the template changes |

**Trade-off:** acceptable on a page just created from its template.

**Revisit when:** existing pages are updated.

## <a id="d11"></a>📜 D11: How states and invariants are written

**Chosen:** one `States:` line, then invariant bullets · **Where:** [`src/hscaffold/module/spec/data/model/page/page.py:162`](../../../src/hscaffold/module/spec/data/model/page/page.py#L162) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ A line, then bullets | The two stay distinct | Many states make a long line |
| Both as bullets | Short lines | The two mix |

**Trade-off:** line length.

**Revisit when:** entities have long state lists.

## <a id="d12"></a>📜 D12: How an entity name is found in the record

**Chosen:** whole words with `(?<!\w)` and `(?!\w)`, ignoring case, on answered FT-11 answers · **Where:** [`src/hscaffold/module/spec/data/model/draft/draft.py:63`](../../../src/hscaffold/module/spec/data/model/draft/draft.py#L63) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Lookarounds | Handles names of several words or ending in a symbol | "Customers" does not match "Customer" |
| `\b` boundaries | Shorter | Fails on such names |
| Token comparison | Explicit | More code for names of several words |

**Trade-off:** a plural makes a known entity look new, and the person then approves it by hand.

**Revisit when:** plurals prove common.

## <a id="d13"></a>📜 D13: How `known` is set on a draft

**Chosen:** `model_copy` overwrites the agent's flag · **Where:** [`src/hscaffold/module/spec/data/model/draft/draft.py:93`](../../../src/hscaffold/module/spec/data/model/draft/draft.py#L93) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Copy and overwrite | The record decides; the draft is untouched | No revalidation, safe for a computed bool |
| Rebuild each entity | Revalidates | More work for no gain |
| Trust the agent | No code | The agent would decide what the record holds |

**Trade-off:** none of weight.

**Revisit when:** the copied field needs validation.

## <a id="d14"></a>📜 D14: Which TT-35 answers count as entities

**Chosen:** the question must equal `QUESTION` with the name read from the text · **Where:** [`src/hscaffold/module/spec/data/model/record/record.py:152`](../../../src/hscaffold/module/spec/data/model/record/record.py#L152) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Exact question | Gate and typed answers are never taken | Rewording `QUESTION` hides older answers |
| Any text holding `: ` | Survives rewording | Takes typed answers |
| Question prefix | Looser | Can take similar questions |

**Trade-off:** the sentence is now part of the record format.

**Revisit when:** the wording must change.

## <a id="d15"></a>📜 D15: How the agent's output is parsed

**Chosen:** the last top-level object holding `entities`, scanned with `raw_decode` · **Where:** [`src/hscaffold/module/spec/data/model/agent/headless/headless.py:129`](../../../src/hscaffold/module/spec/data/model/agent/headless/headless.py#L129) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Scan for objects | Tolerates prose around the answer | An object inside a wrapper is missed |
| A regular expression | Short | Cannot follow nesting |
| Require one object | Strict | Fails on any added sentence |

**Trade-off:** a wrapped answer is refused as holding no entities.

**Revisit when:** a tool returns wrapped answers.

## <a id="d16"></a>📜 D16: Where the agent's brief and constants live

**Chosen:** `ClassVar` sentences, topic ids and a 600 second timeout in Python · **Where:** [`src/hscaffold/module/spec/data/model/agent/headless/headless.py:50`](../../../src/hscaffold/module/spec/data/model/agent/headless/headless.py#L50) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `ClassVar`s | Needs no file held by T5.31 or T5.09 | Data in Python, against D38's preference for `conf/` |
| A Markdown template and `app.yaml` | Follows D38 | Those files were held by other tickets |

**Trade-off:** the timeout is a placeholder no page fixes.

**Revisit when:** `conf/app.yaml` is free.

## <a id="d17"></a>📜 D17: What is wired to the rest of the engine

**Chosen:** no command, no default check, no done gate, no `specs.checks` switch · **Where:** [`src/hscaffold/module/spec/data/model/selection/selection.py:55`](../../../src/hscaffold/module/spec/data/model/selection/selection.py#L55) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Module code only | The roadmap row names `module/spec/data/model/` only; no held file is touched | The person cannot run it yet |
| Wire command and checks | Usable end to end | `command/` and the specification check were held by T3.11 and T6.09; `hscaffold interview --topic TT-35` is only Proposed |

**Trade-off:** acceptance criteria 6 and 8 are proven by passing the check to `SpecCheck` in tests.

**Revisit when:** those tickets are merged and a ticket asks for the wiring.

## <a id="d18"></a>📜 D18: How code names match pages and when fields conflict

**Chosen:** letters and digits in lower case, with or without the code name's trailing s; one field name with two types anywhere is a conflict · **Where:** [`src/hscaffold/module/spec/data/model/check/check.py:146`](../../../src/hscaffold/module/spec/data/model/check/check.py#L146) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Simplest reading of BR-F4-12's examples | Little code; it only asks | Two entities may rightly type `status` differently; irregular plurals are missed |
| An explicit link from page to model | Exact | No specification defines one |

**Trade-off:** some questions may be unwanted, and none blocks.

**Revisit when:** BR-F4-12 is confirmed, or the questions prove noisy.

## <a id="d19"></a>📜 D19: Which conflicts are reported

**Chosen:** one question per field name and type pair, on the later page · **Where:** [`src/hscaffold/module/spec/data/model/check/check.py:103`](../../../src/hscaffold/module/spec/data/model/check/check.py#L103) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Once per pair | Three pages with two types give one question | Not every page is named |
| Every pair of pages | Complete | Repeated questions |
| Every later page | Names them all | Repeats the same choice |

**Trade-off:** the person may need a second run to see further pages.

**Revisit when:** reports miss pages in practice.

## <a id="d20"></a>📜 D20: How the fields table is read

**Chosen:** structural lines under the Fields heading, first two rows dropped · **Where:** [`src/hscaffold/module/spec/data/model/table/table.py:75`](../../../src/hscaffold/module/spec/data/model/table/table.py#L75) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Structural lines | Keeps backticked names | Assumes header and separator, as the template has them |
| Masked text | Ignores inline code | Blanks the backticked names |
| Detect the separator | No assumption on count | More code |

**Trade-off:** a table without a header loses rows.

**Revisit when:** hand-written tables differ from the template.

## <a id="d21"></a>📜 D21: When the language packs cannot be built

**Chosen:** a notice and a warning, and the code part is skipped · **Where:** [`src/hscaffold/module/spec/data/model/check/check.py:189`](../../../src/hscaffold/module/spec/data/model/check/check.py#L189) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Notice | The check never raises (BR-F4-08) | The person only sees a notice |
| Let the error rise | Loud | Breaks the clarification run |

**Trade-off:** code goes unchecked until the configuration is fixed.

**Revisit when:** a caller needs to know the check was partial.

## <a id="d22"></a>📜 D22: How the code is walked

**Chosen:** `os.walk` pruning `.git`, `.venv`, `node_modules` and hidden folders, only when a pack is given · **Where:** [`src/hscaffold/module/spec/data/model/code/code.py:44`](../../../src/hscaffold/module/spec/data/model/code/code.py#L44) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Pruned walk | Cheap and ordered | Reads vendored and built code |
| `rglob` then filter | Short | Enters the skipped folders |
| Walk once per pack | Simple filter | Repeats the walk |

**Trade-off:** false questions are possible, and each file is read once per pack (follow-up).

**Revisit when:** that follow-up is taken.

## <a id="d23"></a>📜 D23: Helpers and order of the Python readers

**Chosen:** each reader has its own name and string helpers, and sorts results by line · **Where:** [`src/hscaffold/extension/pack/python/code/model/model.py:44`](../../../src/hscaffold/extension/pack/python/code/model/model.py#L44), [`src/hscaffold/extension/pack/python/code/migration/migration.py:42`](../../../src/hscaffold/extension/pack/python/code/migration/migration.py#L42) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Own helpers, sort after `ast.walk` | No extra file or coupling; nested classes are found in source order | A little duplication with the item scanner |
| A shared base class | One copy, as AGENT.md asks for similar logic | A file outside the task's list |
| Visit bodies in order | No sort | More traversal code |

**Trade-off:** duplication.

**Revisit when:** a third reader appears.

## <a id="d24"></a>📜 D24: Small forms in the models and sorting

**Chosen:** names compared with `casefold`; list validators check the list only; `attrgetter` for sort keys · **Where:** [`src/hscaffold/model/module/spec/data/model/entity/entity.py:76`](../../../src/hscaffold/model/module/spec/data/model/entity/entity.py#L76), [`src/hscaffold/module/spec/data/model/code/code.py:61`](../../../src/hscaffold/module/spec/data/model/code/code.py#L61) · **Source:** K08, K14

| Option | For | Against |
| --- | --- | --- |
| ✅ These forms | Non-ASCII case handled; items are validated by Pydantic as in `InterviewRecord.topics`; no nested function | Item errors are Pydantic's; the check uses `lower`, not `casefold`; one reader sort uses a lambda |
| `lower`, per-item checks, lambdas | Familiar, own exceptions per item | Duplicated validation; a possible scanner risk |

**Trade-off:** slight inconsistency between files.

**Revisit when:** callers need the model's own exception for a bad item.

## <a id="d25"></a>📜 D25: Logging in the base operation and small helpers

**Chosen:** log at `DEBUG` · **Where:** [`src/hscaffold/extension/pack/pack.py:120`](../../../src/hscaffold/extension/pack/pack.py#L120), [`src/hscaffold/module/spec/data/model/gate/gate.py:57`](../../../src/hscaffold/module/spec/data/model/gate/gate.py#L57) · **Source:** K09, K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Debug lines | Traceable; the silent-function test passes | A few extra lines |
| A silent one-line return | Allowed for one statement | No trace in the base |
| An exemption | No lines | TKT-19 and the design rule forbid working round a check |

**Trade-off:** noise at `DEBUG`.

**Revisit when:** not expected.

## <a id="d26"></a>📜 D26: Printing what the storage topics wait for

**Chosen:** a helper `_show_waiting`, called after `_show_next` · **Where:** [`src/hscaffold/module/setup/interview/mode/resume/resume.py:140`](../../../src/hscaffold/module/setup/interview/mode/resume/resume.py#L140) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate helper | `_show_next` unchanged; easier to test | One more method |
| Inside `_show_next` | One place | Changes existing behaviour code |

**Trade-off:** none of weight.

**Revisit when:** the resume report is reworked.

## <a id="d27"></a>📜 D27: What the model tests cover

**Chosen:** round trip dumping by alias as dict and JSON, plus frozen and exception hierarchy tests · **Where:** [`tests/model/module/spec/data/model/entity/test_entity.py:158-164`](../../../tests/model/module/spec/data/model/entity/test_entity.py#L158-L164), [`tests/model/extension/pack/code/model/test_model.py:105`](../../../tests/model/extension/pack/code/model/test_model.py#L105) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ By alias, with extra tests | Exercises the alias generator; pins `frozen` and the hierarchy | More tests |
| Dump by field name, six tests only | Shorter | Misses those |

**Trade-off:** a few more tests.

**Revisit when:** not expected.

## <a id="d28"></a>📜 D28: Annotation of the parametrised enum test

**Chosen:** `Type[StrEnum]` · **Where:** [`tests/model/module/spec/data/model/test_enums.py:26`](../../../tests/model/module/spec/data/model/test_enums.py#L26) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ `Type[StrEnum]` | Iterable for mypy, matches the other enum tests, no upkeep | Less precise |
| `Type[Enum]` | Wider | Wider than needed |
| A union of the two enums | Exact | Needs editing for each new enum |

**Trade-off:** precision.

**Revisit when:** not expected.

## <a id="d29"></a>📜 D29: Test data of the gate and resume

**Chosen:** one parametrised `a_record` builder of real models, also used by the resume tests · **Where:** [`tests/module/spec/data/model/gate/helpers.py:42`](../../../tests/module/spec/data/model/gate/helpers.py#L42), [`tests/module/setup/interview/mode/resume/test_resume.py`](../../../tests/module/setup/interview/mode/resume/test_resume.py) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ One builder | Covers every row of BR-F11-09's table; existing tests untouched | The resume tests import from another folder |
| A fixed sample per state | Readable | Many near copies |
| Extend `SampleQuestionSource` | Stays local | Changes existing tests, which lack these topics |

**Trade-off:** a cross-folder import.

**Revisit when:** the gate helper changes for reasons of its own.

## <a id="d30"></a>📜 D30: Parametrising confirm and lift

**Chosen:** explicit lists of method and state · **Where:** [`tests/module/spec/data/model/gate/test_gate.py:149-158`](../../../tests/module/spec/data/model/gate/test_gate.py#L149-L158) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Explicit lists | No test returns without asserting | Longer |
| Cross-product skipping invalid pairs | Compact | Early returns |

**Trade-off:** length.

**Revisit when:** not expected.

## <a id="d31"></a>📜 D31: Stand-in agents

**Chosen:** real `DataModelAgent` subclasses with set drafts, a failure flag and records of calls, the flow one with an `observe` callback · **Where:** [`tests/module/spec/data/model/draft/stand_in_agent.py:14`](../../../tests/module/spec/data/model/draft/stand_in_agent.py#L14), [`tests/module/spec/data/model/stand_in_agent.py:14`](../../../tests/module/spec/data/model/stand_in_agent.py#L14) · **Source:** K03, K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Real subclasses | No mock; shows no page exists when the agent is called | Cannot prove the order of approval and writing |
| A scripted tool adapter | Runs the real agent | Mixes two units |
| Console output only, or a mock | Simple | Weak proof; mocks are not used |

**Trade-off:** the order is shown only by page counts afterwards.

**Revisit when:** keys can be fed one at a time.

## <a id="d32"></a>📜 D32: Testing the headless agent

**Chosen:** `StandInAiToolAdapter` scripts that print JSON · **Where:** [`tests/module/spec/data/model/agent/headless/test_headless.py:82`](../../../tests/module/spec/data/model/agent/headless/test_headless.py#L82) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Existing stand-in | `draft` runs end to end with no AI tool | Answers are written as scripts |
| A hand-written fake adapter | Direct | A second fake to keep |

**Trade-off:** none of weight.

**Revisit when:** the stand-in changes.

## <a id="d33"></a>📜 D33: Shape of the test helpers

**Chosen:** one helper class per file, with the stand-in pack nested inside it · **Where:** [`tests/module/spec/data/model/draft/helpers.py:20`](../../../tests/module/spec/data/model/draft/helpers.py#L20), [`tests/module/spec/data/model/check/helpers.py:36`](../../../tests/module/spec/data/model/check/helpers.py#L36) · **Source:** K03, K07

| Option | For | Against |
| --- | --- | --- |
| ✅ One class, nested stand-in | Passes the module-level and one-class rules without a file the brief does not list | A slightly unusual layout |
| Module functions or two top-level classes | Plain | Break the convention tests |
| A `stand_in_pack.py` | Usual layout | Not in the brief's files |

**Trade-off:** nesting.

**Revisit when:** another folder needs the stand-in pack.

## <a id="d34"></a>📜 D34: Driving the console in tests

**Chosen:** real console and probes over in-memory streams, keys given up front · **Where:** [`tests/module/spec/data/model/review/test_review.py:21`](../../../tests/module/spec/data/model/review/test_review.py#L21), [`tests/module/spec/data/model/helpers.py:81`](../../../tests/module/spec/data/model/helpers.py#L81) · **Source:** K04, K05

| Option | For | Against |
| --- | --- | --- |
| ✅ In-memory probes | No mock; `TtyProbe` already exists | Keys cannot be interrupted midway; a little repetition |
| A shared helper class | Less repetition | An extra file |
| Patching `isatty`, or a stand-in prompt | Used elsewhere | Patching or faking |

**Trade-off:** the two test folders set the console up differently.

**Revisit when:** a third folder needs it.

## <a id="d35"></a>📜 D35: Building test projects

**Chosen:** builder classes that each test calls with options; the page fixture in `conftest.py`; fixtures import no unwritten code; the check builder subclasses `CheckProject` with a conflict flag · **Where:** [`tests/module/spec/data/model/conftest.py:11`](../../../tests/module/spec/data/model/conftest.py#L11), [`tests/module/spec/data/model/page/conftest.py:14`](../../../tests/module/spec/data/model/page/conftest.py#L14), [`tests/module/spec/data/model/check/helpers.py:19`](../../../tests/module/spec/data/model/check/helpers.py#L19) · **Source:** K04, K05, K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Builders | A collection error stays a real one; reuses the clean project | Every test builds the whole tree; some branching in the helper |
| A fixture per variant | Short tests | An import of unwritten code would break collection |
| Hand-written pages or a copied builder | Local | Not structurally clean, or duplicated |

**Trade-off:** longer and slower tests.

**Revisit when:** the folder's tests become slow.

## <a id="d36"></a>📜 D36: Running the flow in tests

**Chosen:** `asyncio.run(flow.execute())`, then read `exit_code` · **Where:** [`tests/module/spec/data/model/helpers.py:238`](../../../tests/module/spec/data/model/helpers.py#L238) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ `execute()` | Runs the whole lifecycle and always closes | The helper must assert the result is set |
| Three separate calls | Explicit | Repeats `execute` |
| Await a returning `run` | Direct | Breaks the lifecycle rule |

**Trade-off:** none of weight.

**Revisit when:** not expected.

## <a id="d37"></a>📜 D37: Proving that nothing changed

**Chosen:** compare a byte snapshot of the whole project · **Where:** [`tests/module/spec/data/model/helpers.py:290`](../../../tests/module/spec/data/model/helpers.py#L290) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Whole project | Catches stray files | Stricter than the brief |
| `INTERVIEW.md` and the specifications only | As the brief asks | Misses strays |

**Trade-off:** a new harmless file would fail the test.

**Revisit when:** the flow gains a log or cache file in the project.

## <a id="d38"></a>📜 D38: The sentence behind the whole-word cases

**Chosen:** "reorder" appears only inside "reorders", and the cases are one parametrised test · **Where:** [`tests/module/spec/data/model/draft/helpers.py:29`](../../../tests/module/spec/data/model/draft/helpers.py#L29), [`tests/module/spec/data/model/draft/test_draft.py:88-100`](../../../tests/module/spec/data/model/draft/test_draft.py#L88-L100) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Change the sentence | Still tests that the start of a longer word is not known | Relies on the sample wording |
| Drop the case or expect `True` | No change to the sample | Loses or inverts the check |
| One test per case | Explicit names | More tests for one behaviour |

**Trade-off:** the sample and the case must change together.

**Revisit when:** the sample record changes.

## <a id="d39"></a>📜 D39: Testing the code part of the check

**Chosen:** a stand-in pack that records its calls; the warning is checked by level and file name; one test keeps the real Python pack for the default · **Where:** [`tests/module/spec/data/model/check/helpers.py:36`](../../../tests/module/spec/data/model/check/helpers.py#L36), [`tests/module/spec/data/model/code/test_code.py:40-51`](../../../tests/module/spec/data/model/code/test_code.py#L40-L51) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Stand-in pack | No dependence on another task's reader; proves no scan without entity pages | The readers are not exercised there |
| The real pack throughout | End to end | Couples two tasks |
| A mock, or the exact message | Precise | Mocks are not used; the brief pins only "with a warning" |

**Trade-off:** reader and check are joined by few tests.

**Revisit when:** a mismatch between them appears.

## <a id="d40"></a>📜 D40: Testing the pack operation and readers

**Chosen:** a folder per reader and a `test_models.py`; an identity check that two packs do not override the base · **Where:** [`tests/extension/pack/python/code/test_models.py`](../../../tests/extension/pack/python/code/test_models.py), [`tests/extension/pack/test_optional_operation.py:112-114`](../../../tests/extension/pack/test_optional_operation.py#L112-L114) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Mirrored folders and identity | Mirrors the source; pins the interface | More files; a deliberate override fails the test |
| One file, result check only | Fewer files | Weaker |

**Trade-off:** a pack that gains a reader updates that test.

**Revisit when:** another pack reads models.

## <a id="d41"></a>📜 D41: Where the documentation goes

**Chosen:** each fact beside its topic · **Where:** [`src/hscaffold/extension/pack/README.md:165`](../../../src/hscaffold/extension/pack/README.md#L165), [`src/hscaffold/extension/pack/python/README.md:324`](../../../src/hscaffold/extension/pack/python/README.md#L324), [`src/hscaffold/module/setup/README.md:760`](../../../src/hscaffold/module/setup/README.md#L760), [`src/hscaffold/model/README.md:771`](../../../src/hscaffold/model/README.md#L771), [`docs/technical/interfaces/language-pack.md:36`](../../../docs/technical/interfaces/language-pack.md#L36) · **Source:** K16, K13

| Option | For | Against |
| --- | --- | --- |
| ✅ A paragraph for the optional operation, own sections for the readers and models, the gate in the interview section, three edits to the interface page | Does not suggest the operation is abstract; matches where the code lives | Longer pages; a reader of the setup resume flow may miss the gate |
| A row in the operations table, or only the signature line | Short | Wrong impression, or incomplete page |
| The gate in the setup resume section, or new READMEs | Seen by that reader | The gate lives in interview resume; READMEs the brief did not list |

**Trade-off:** page length.

**Revisit when:** the setup README is split.

## <a id="d42"></a>📜 D42: Diagrams and tables of the two new READMEs

**Chosen:** a flowchart of the flow, a class diagram of the models, one table of fields, and the gate conditions stated in full · **Where:** [`src/hscaffold/module/spec/data/model/README.md:65`](../../../src/hscaffold/module/spec/data/model/README.md#L65), [`src/hscaffold/model/module/spec/data/model/README.md:58`](../../../src/hscaffold/model/module/spec/data/model/README.md#L58), [`src/hscaffold/model/module/spec/data/model/README.md:94`](../../../src/hscaffold/model/module/spec/data/model/README.md#L94) · **Source:** K15, review

| Option | For | Against |
| --- | --- | --- |
| ✅ These forms | The flowchart shows the gate and the redraft; the class diagram shows containment; one table compares | Validators are omitted from the diagram; model names repeat in the table |
| Sequence or class diagram of the steps | Shows the terminal exchanges | Wider |
| A table only, or one per model | Simpler | No picture, or scattered facts |
| A short gate sentence | Keeps the list shape | Round 1 of the review found it wrong |

**Trade-off:** one extra wrapped line in a numbered list.

**Revisit when:** the flow gains a step.

## 🧐 Assumptions behind the choices

None. The reviewer's note lists no accepted assumption. The choices marked "plan" rest on the assumptions written in [PLAN.md](PLAN.md).
