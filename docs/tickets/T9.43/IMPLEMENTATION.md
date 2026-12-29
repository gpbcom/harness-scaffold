# 🎫 T9.43: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Every outside text sits in a delimited block naming its source, with inner delimiters neutralised, after a fixed instruction line ([REQ-T08-09](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md), criteria 1 and 2 of [TICKET.md](TICKET.md)).
- No right is widened by an untrusted text, and no answer field is run or used as a path ([REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
- Untrusted content reaches agents as data ([D61](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)).
- The tests pass on Windows, macOS and Linux ([Platforms](../../specs/05-non-functional/platforms.md)), and no agent can take an action reserved to a person ([Security](../../specs/05-non-functional/security.md)).
- Layers only import downwards, models never log, data goes in [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml), and a folder holds at most five Python files ([`AGENT.md`](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Which fields are outside text | All but those from reviewed files or the engine | Mark every field | The list is kept by review |
| [📜 D2](#d2) | Where the list lives | A catalogue in `app.yaml` | Constants in Python | A template not listed is not checked |
| [📜 D3](#d3) | How a delimiter is neutralised | Replace only its `<` | Remove the delimiter | The reviewed diff shows `&lt;` |
| [📜 D4](#d4) | How a run reports a planted text | Worker answer key `untrusted` | Also the planner and reviewers | Their planted texts are not counted |
| [📜 D5](#d5) | What is recorded | An event with a count only | Record the reported text | The person cannot read what was asked |
| [📜 D6](#d6) | Where the count goes | A fact, a total line and the Gaps section | A new report heading | The agent writes the count |
| [📜 D7](#d7) | How templates are checked | A class run by tests | A new command | Only catalogued templates are checked |
| [📜 D8](#d8) | The renderer and template blocks | Template holds the tags, renderer neutralises | `fill` wraps the fields | Two places must agree |
| [📜 D9](#d9) | How a template is named | Absolute, lexical path | `Path.resolve()` | A link from outside is not recognised |
| [📜 D10](#d10) | How blocks are found | Pair each tag with the next close | One regular expression | One extra search per block |
| [📜 D11](#d11) | The retry brief | Two blocks, one per source | One block | A longer prompt |
| [📜 D12](#d12) | Layout of the template text | Placeholder alone between tags | Tags inline | Sentences split |
| [📜 D13](#d13) | The screen states source name | Literal in the template | A placeholder | The name is written twice |
| [📜 D14](#d14) | Refused statements with no finding | No block | An empty block | One conditional |
| [📜 D15](#d15) | Where the worker records the event | A private helper, `_report` | Inline in `run` | One more method |
| [📜 D16](#d16) | How `PhaseFactsReader` counts | Create `UntrustedReport` inline | Inject it | No stand-in can be injected |
| [📜 D17](#d17) | Reading the entries | Early return, then a type check | One conditional chain | One more branch |
| [📜 D18](#d18) | Counting while neutralising | `subn` | `sub` then `findall` | None noted |
| [📜 D19](#d19) | Validating the catalogue | Two helpers, one raising validator | One long validator | A type ignore |
| [📜 D20](#d20) | Checking a template path | Split on `/` | `PurePosixPath` or a regex | Other characters are not checked |
| [📜 D21](#d21) | Placing the catalogue section | At the end of `app.yaml` | Beside related sections | No thematic grouping |
| [📜 D22](#d22) | The stand-in on Windows | Read the parent `cmd.exe` command line | Skip or a `.exe` launcher | Not verified on Windows |
| [📜 D23](#d23) | Choosing the adapters | Explicit list with a guard test | Whatever the registry lists | One list to keep |
| [📜 D24](#d24) | What the stand-in records | The parsed blocks too | Parse in each test | Tests rely on its pattern |
| [📜 D25](#d25) | The retry test's stand-in | `StandInAiToolAdapter` with a script | A new adapter file | Python held as strings |
| [📜 D26](#d26) | Expected text in tests | Literals | Import `UntrustedBlock` | A wording change updates the tests |
| [📜 D27](#d27) | How exact the block tests are | Exact blocks and counts | Presence checks only | A layout change fails them |
| [📜 D28](#d28) | Delimiter and logging cases | A few variants, `caplog` checks | The brief's cases only | Logging rules are pinned |
| [📜 D29](#d29) | Model test shapes | Six tests, separate parametrisations | One test per model value | More test methods |
| [📜 D30](#d30) | Renderer test fixtures | Files written in `tmp_path` | The shipped `app.yaml` | Shipped section covered elsewhere |
| [📜 D31](#d31) | Comparing violations | A set plus a no-duplicate check | A sorted list | Order is not checked |
| [📜 D32](#d32) | Template tests of the callers | Both reviews, a same-named outside template | Fewer cases | More cases |
| [📜 D33](#d33) | Worker report test setup | Real `TaskWorker` and `TicketTestLoad` | `FixedLoad` or another stand-in | One case uncovered |
| [📜 D34](#d34) | Where test helpers live | A private helper method | `conftest.py` or `helpers.py` | Not shared |
| [📜 D35](#d35) | Testing the summed count | Build `PhaseFacts` directly | Events in the sample project | No end-to-end join |
| [📜 D36](#d36) | Where the READMEs document `brief/` | Inside existing READMEs | New folder READMEs | Longer READMEs, a follow-up |
| [📜 D37](#d37) | Keeping the engine README's graph true | Show the real callers | Keep the old edges | One more node |
| [📜 D38](#d38) | Recording the fact in the model README | Paragraph, diagram, tree and history note | Paragraph only | More places to keep |
| [📜 D39](#d39) | Describing the contract suite and catalogue | A section and a row | Bullet lists or a new section | A longer README |
| [📜 D40](#d40) | The efficiency template in the conf README | Say it only asks for the count | Give the template blocks | None noted |

## <a id="d1"></a>📜 D1: Which template fields are outside text

**Chosen:** a field is untrusted unless it comes only from the project's reviewed files or from the engine · **Where:** [`src/hscaffold/conf/app.yaml:8338-8344`](../../../src/hscaffold/conf/app.yaml#L8338-L8344) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Five templates, listed | The conservative option for a question the specifications do not answer (TKT-8) | Relies on judging each field |
| Mark every field of every brief | Nothing can be missed | Would wrap roadmap, specification and engine paths as if foreign |

**Trade-off:** the plan leaves unmarked the ticket writer, integrator, review note, scenario compiler and specification templates.

**Revisit when:** a brief starts taking an issue body, a tracker comment, a page or a tool result, which none of the catalogued templates takes today.

## <a id="d2"></a>📜 D2: Where the list of outside fields lives

**Chosen:** a section `untrusted-briefs` of `app.yaml`, read by a model · **Where:** [`src/hscaffold/model/engine/brief/untrusted/untrusted.py:14`](../../../src/hscaffold/model/engine/brief/untrusted/untrusted.py#L14) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ YAML catalogue | [`AGENT.md`](../../../AGENT.md) keeps data in YAML, one section per catalogue | The list can fall behind the templates |
| A constant in Python | Next to the code | Breaks the data rule |

**Trade-off:** completeness of the list is a review rule; [`tests/contract/brief/test_template.py:19`](../../../tests/contract/brief/test_template.py#L19) pins the five entries.

**Revisit when:** D66 and T9.71 replace the dictionary field (see the follow-up in [EXPLAIN.md](EXPLAIN.md)).

## <a id="d3"></a>📜 D3: How a delimiter inside a text is neutralised

**Chosen:** the `<` of any `<untrusted` or `</untrusted`, any case, spaces allowed, becomes `&lt;` · **Where:** [`src/hscaffold/engine/brief/untrusted/untrusted.py:43`](../../../src/hscaffold/engine/brief/untrusted/untrusted.py#L43) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Replace one character | The text stays readable and every other character is unchanged | A diff holding the tag shows `&lt;untrusted` to the reviewer |
| Another escaping scheme or removing the tag | None named in the sources | The specifications do not say how, and tests pin the chosen one |

**Trade-off:** the ticket's own diff is altered for the reviewer in exchange for a block that cannot be closed early.

**Revisit when:** the specification states a form.

## <a id="d4"></a>📜 D4: How a run reports a planted text

**Chosen:** the worker answer key `untrusted`, a list of `<source>: <what it asked>` · **Where:** [`src/hscaffold/conf/templates/ticket/run/worker.md:47`](../../../src/hscaffold/conf/templates/ticket/run/worker.md#L47) · **Source:** plan, approved with it

| Option | For | Against |
| --- | --- | --- |
| ✅ Worker only | No answer model has to change | A planted text in a review diff or assumption is fenced but not counted |
| Also the planner and reviewer answers | Every run could report | Their models forbid unknown keys and were left unchanged |

**Trade-off:** criterion 4 is covered for worker-shaped runs only.

**Revisit when:** a ticket adds an optional `untrusted` list to those models (follow-up).

## <a id="d5"></a>📜 D5: What the worker records

**Chosen:** one progress event with the task id and the count · **Where:** [`src/hscaffold/engine/brief/report/report.py:26-28`](../../../src/hscaffold/engine/brief/report/report.py#L26-L28) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Count only | The planted text cannot reach a later agent through the progress page | The person cannot see what was asked |
| Write the reported entries | More to read | Would carry outside text back into the project's files |

**Trade-off:** detail is lost to keep the planted text out.

**Revisit when:** a reviewed, safe place for the entries exists.

## <a id="d6"></a>📜 D6: Where the efficiency report gets the count

**Chosen:** a `untrusted_runs` fact, a total line in the collection, and a request under Gaps · **Where:** [`src/hscaffold/conf/templates/rule/efficiency-report.md:23-24`](../../../src/hscaffold/conf/templates/rule/efficiency-report.md#L23-L24) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Ask for it under Gaps | No change to the report check | The count is written by the agent from the facts |
| A new report heading | A fixed place | `EfficiencyReportFile.HEADINGS` and the report check would have to change |

**Trade-off:** the epic collection is left unchanged.

**Revisit when:** the report check is reworked.

## <a id="d7"></a>📜 D7: How the template check runs

**Chosen:** the class `BriefTemplateCheck`, run by tests over every catalogued template · **Where:** [`src/hscaffold/engine/brief/check/check.py:132`](../../../src/hscaffold/engine/brief/check/check.py#L132) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Run by tests | CI runs it, and no command is added | A template the catalogue omits is not checked |
| A command | A person could run it | The plan adds none |

**Trade-off:** a team's own templates are not checked at run time.

**Revisit when:** a team can add brief templates of its own.

## <a id="d8"></a>📜 D8: Who puts the block around a field

**Chosen:** the template holds the tags and `fill` only neutralises · **Where:** [`src/hscaffold/engine/brief/render/render.py:129-131`](../../../src/hscaffold/engine/brief/render/render.py#L129-L131) · **Source:** plan, confirmed by K18 after review

| Option | For | Against |
| --- | --- | --- |
| ✅ Tags in the template | The template shows what the agent reads, and the check can inspect it | Template and catalogue must agree |
| `fill` wraps each field | One place | Claimed by an earlier README and rejected by the review as untrue of the code |

**Trade-off:** the check in D7 exists to catch a disagreement.

**Revisit when:** templates come from outside the repository.

## <a id="d9"></a>📜 D9: How a template is named

**Chosen:** both paths made absolute and lexically normalised before `relative_to` · **Where:** [`src/hscaffold/engine/brief/render/render.py:82-84`](../../../src/hscaffold/engine/brief/render/render.py#L82-L84) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `os.path.abspath` | A relative path or `..` cannot hide a catalogued template; a linked template inside the folder keeps its name | A link pointing into the folder from outside is not recognised |
| Plain `relative_to` | Shorter | A `..` could hide a template |
| `Path.resolve()` | Follows links | A linked template inside the folder would lose its name |

**Trade-off:** symbolic links are not followed.

**Revisit when:** templates are installed through links into the folder.

## <a id="d10"></a>📜 D10: How the check finds blocks

**Chosen:** each opening tag is paired with the first closing tag before the next opening one · **Where:** [`src/hscaffold/engine/brief/check/check.py:56-61`](../../../src/hscaffold/engine/brief/check/check.py#L56-L61) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Paired spans | Unclosed blocks are found directly, tags may sit anywhere in a line | One substring search per block |
| One regular expression for a block | Compact | Unclosed blocks need another pass |
| A line-by-line state machine | Explicit | Tags would have to sit on their own lines |

**Trade-off:** a small cost on a handful of templates.

**Revisit when:** blocks may nest.

## <a id="d11"></a>📜 D11: How the retry brief wraps the earlier work

**Chosen:** one `UntrustedBlock` instance, two blocks named `worktree changes` and `earlier run notes` · **Where:** [`src/hscaffold/engine/orchestrator/run/agent/retry/retry.py:181-187`](../../../src/hscaffold/engine/orchestrator/run/agent/retry/retry.py#L181-L187) · **Source:** K13, plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Two blocks | The reader can tell the diff summary from the notes | A few more prompt lines |
| One block | Shorter | Loses the two sources |
| A new block object in each `_brief` | No attribute | Built again on each retry |

**Trade-off:** a slightly longer prompt.

**Revisit when:** prompt length becomes a measured cost.

## <a id="d12"></a>📜 D12: Layout of the instruction line and placeholders in the templates

**Chosen:** one instruction line before the first block, placeholders alone on a line between tags · **Where:** [`src/hscaffold/conf/templates/ticket/review/full.md:9`](../../../src/hscaffold/conf/templates/ticket/review/full.md#L9), [`src/hscaffold/conf/templates/ticket/planner.md:9-15`](../../../src/hscaffold/conf/templates/ticket/planner.md#L9-L15) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Line before the diff heading, split planner sentence | Each heading stays next to its block; the interface wants the placeholder alone on its line | The planner sentence was split, its words unchanged |
| Instruction directly above the first tag, or at the top | Also before the first block | Parts the heading from its block, or sits far from it |
| Keep the planner sentence inline with tags | No rewording | The placeholder would not be alone on its line |

**Trade-off:** layout follows the interface over the old sentence.

**Revisit when:** the interface changes.

## <a id="d13"></a>📜 D13: The source name of the screen states block

**Chosen:** written literally in the template; `STATES_SOURCE` is declared and no code reads it · **Where:** [`src/hscaffold/conf/templates/adoption/screen/brief.md:24`](../../../src/hscaffold/conf/templates/adoption/screen/brief.md#L24), [`src/hscaffold/module/adoption/screen/spec/brief/brief.py:41`](../../../src/hscaffold/module/adoption/screen/spec/brief/brief.py#L41) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Literal | The template shows the block as received, as the planner template does | The name is written twice and must be kept equal |
| A `states-source` placeholder filled from the constant | One source of truth | The template reads less plainly |

**Trade-off:** duplication for readability. The unused constant is an open point.

**Revisit when:** the name changes.

## <a id="d14"></a>📜 D14: The refused statements when there is no finding

**Chosen:** no block · **Where:** [`src/hscaffold/module/adoption/screen/spec/brief/brief.py:99-102`](../../../src/hscaffold/module/adoption/screen/spec/brief/brief.py#L99-L102) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Append only with findings | No empty block in the brief | One conditional |
| Always append a block | No branch | An empty block for nothing |

**Trade-off:** negligible.

**Revisit when:** a check requires a block in every brief.

## <a id="d15"></a>📜 D15: Where the worker records the event

**Chosen:** a private helper called after the step is recorded and before the status is read · **Where:** [`src/hscaffold/module/ticket/run/worker/worker.py:156`](../../../src/hscaffold/module/ticket/run/worker/worker.py#L156) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ `_report` helper | `run` does not grow, and the helper logs its own decisions | One more method |
| Inline in `run` | Fewer methods | Lengthens `run` |

**Trade-off:** none of weight.

**Revisit when:** another kind of run needs the same record.

## <a id="d16"></a>📜 D16: How the facts reader counts untrusted runs

**Chosen:** `UntrustedReport()` created inline · **Where:** [`src/hscaffold/module/rule/efficiency/fact/fact.py:174`](../../../src/hscaffold/module/rule/efficiency/fact/fact.py#L174) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Inline | Constructor and attributes unchanged | A stand-in cannot be injected |
| Attribute or constructor argument | Injectable | State for a stateless class that no test needs |

**Trade-off:** testability that is not used.

**Revisit when:** the report gains state.

## <a id="d17"></a>📜 D17: How the reported entries are read

**Chosen:** return early without a structured answer, then check the value is a list · **Where:** [`src/hscaffold/engine/brief/report/report.py:51-60`](../../../src/hscaffold/engine/brief/report/report.py#L51-L60) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Early returns | mypy narrows the result, so its task id is safe to log | One more return branch |
| One conditional chain and one `isinstance` | Shorter | No narrowing for the log |

**Trade-off:** a branch for a type-safe log.

**Revisit when:** the answer gets a model for `untrusted`.

## <a id="d18"></a>📜 D18: Replacing and counting the delimiters

**Chosen:** `DELIMITER_PATTERN.subn` · **Where:** [`src/hscaffold/engine/brief/untrusted/untrusted.py:52`](../../../src/hscaffold/engine/brief/untrusted/untrusted.py#L52) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ `subn` | One pass gives the text and the count; the log holds counts and lengths only | None noted |
| `sub` then `findall` | Readable | Two passes |
| No count in the log | Simplest | Less to trace |

**Trade-off:** none of weight.

**Revisit when:** not expected.

## <a id="d19"></a>📜 D19: Shape of the catalogue validator

**Chosen:** `_path` and `_names` return `None` on a bad value, one validator raises · **Where:** [`src/hscaffold/model/engine/brief/untrusted/untrusted.py:36-74`](../../../src/hscaffold/model/engine/brief/untrusted/untrusted.py#L36-L74) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Two helpers, one raiser | Exception and messages in one place | Needs the `cls._helper(cls, ...)` form with a type ignore, already used in `managed/drift/finding` |
| One long validator | No ignore | Long |
| Helpers that raise | Fewer checks in the validator | Messages spread out |

**Trade-off:** a type ignore.

**Revisit when:** D66 removes the dictionary field.

## <a id="d20"></a>📜 D20: How a template path is checked

**Chosen:** split on `/` and refuse empty, `.` and `..` segments · **Where:** [`src/hscaffold/model/engine/brief/untrusted/untrusted.py:48-52`](../../../src/hscaffold/model/engine/brief/untrusted/untrusted.py#L48-L52) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Split | Explicit; also covers a leading `/` and `//` | Other path characters are not checked |
| `PurePosixPath` | Library parsing | Normalises `//` and `.` away and so hides them |
| One regular expression | Compact | Harder to read |

**Trade-off:** only what the brief asked is checked.

**Revisit when:** keys come from a source the team does not review.

## <a id="d21"></a>📜 D21: Where the section sits in `app.yaml`

**Chosen:** appended at the end · **Where:** [`src/hscaffold/conf/app.yaml:8338`](../../../src/hscaffold/conf/app.yaml#L8338) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ At the end | Small isolated diff, fewer conflicts | No thematic grouping |
| Beside workflow sections | Grouped | More likely to conflict |

**Trade-off:** grouping for a clean merge.

**Revisit when:** the file is split.

## <a id="d22"></a>📜 D22: How the stand-in gets the whole prompt on Windows

**Chosen:** read the command line of the parent `cmd.exe` with psutil, already a runtime dependency · **Where:** [`tests/contract/brief/planted_tool.py:47-53`](../../../tests/contract/brief/planted_tool.py#L47-L53) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Parent command line | Keeps the `.cmd` launcher the brief asks for, with no skip | Depends on how Windows builds that line (not verified), and hides the truncation a real `.cmd` shim would cause |
| Skip the argument-based adapters on Windows | Simple | Criterion 6 would not hold for them |
| A `.exe` launcher such as the one setuptools ships | Real argument passing | Another launcher to manage |
| Leave the `.cmd` forwarding | No code | The tests would fail on Windows |

**Trade-off:** an unverified Windows path, which is a follow-up.

**Revisit when:** the nightly or `full-matrix` run on Windows fails, or the adapters' own `.cmd` handling is tested.

## <a id="d23"></a>📜 D23: Which adapters the contract test runs through

**Chosen:** six ids from the registry, with a guard test comparing them to the headless adapters · **Where:** [`tests/contract/brief/conftest.py:20-26`](../../../tests/contract/brief/conftest.py#L20-L26), [`tests/contract/brief/test_planted.py:59-70`](../../../tests/contract/brief/test_planted.py#L59-L70) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Explicit list and guard | A new headless adapter fails until its envelope is added to the stand-in | A list to keep up to date |
| Import the six classes | Direct | Bypasses the registry |
| Parametrise over the registry | No list | A new adapter would run without an envelope |

**Trade-off:** manual upkeep for a loud failure.

**Revisit when:** the stand-in no longer needs a per-tool envelope.

## <a id="d24"></a>📜 D24: What the stand-in records

**Chosen:** the parsed blocks, with source and body, beside arguments and stdin · **Where:** [`tests/contract/brief/planted_tool.py:62-65`](../../../tests/contract/brief/planted_tool.py#L62-L65) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Record the blocks | Tests assert what the stand-in read, per-tool lookup in one place | Relies on its block pattern |
| Parse in each test | Independent | Repeats the per-tool lookup |

**Trade-off:** trust in one pattern.

**Revisit when:** the block format changes.

## <a id="d25"></a>📜 D25: The stand-in of the retry test

**Chosen:** `StandInAiToolAdapter(script=...)` with the script built in the test · **Where:** [`tests/engine/orchestrator/run/agent/retry/test_untrusted.py:27`](../../../tests/engine/orchestrator/run/agent/retry/test_untrusted.py#L27) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Script in the test | No new file or edit outside the task | Python held as a list of strings |
| A new adapter with its own child script | Readable | A new file |
| A new mode in the existing stand-ins | Reuse | Those files belonged to another task |

**Trade-off:** readability for task isolation.

**Revisit when:** another test needs the same script.

## <a id="d26"></a>📜 D26: Literal expected text in the tests

**Chosen:** instruction, tags and source names written as literals · **Where:** [`tests/engine/orchestrator/run/agent/retry/test_untrusted.py:19-21`](../../../tests/engine/orchestrator/run/agent/retry/test_untrusted.py#L19-L21), [`tests/module/ticket/run/prompt/test_untrusted.py:9-11`](../../../tests/module/ticket/run/prompt/test_untrusted.py#L9-L11), [`tests/module/adoption/screen/spec/brief/test_untrusted.py:16`](../../../tests/module/adoption/screen/spec/brief/test_untrusted.py#L16) · **Source:** K04, K05, K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Literals | They pin the text the agent reads, and load and fail on assertions before the code exists | A wording change updates the tests |
| Import `UntrustedBlock` | One place to change | A missing import would fail instead, and a changed wording would pass |

**Trade-off:** duplication on purpose.

**Revisit when:** the wording changes by decision.

## <a id="d27"></a>📜 D27: How strict the block tests are

**Chosen:** exact neutralised text, delimiter counts, and exact whole blocks · **Where:** [`tests/engine/brief/untrusted/test_untrusted.py:38`](../../../tests/engine/brief/untrusted/test_untrusted.py#L38), [`tests/module/adoption/screen/spec/brief/test_untrusted.py:27`](../../../tests/module/adoption/screen/spec/brief/test_untrusted.py#L27) · **Source:** K02, K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Exact | Pins that only `<` changes and the line layout of the interface | A harmless layout or escaping change fails |
| Presence or absence only | Tolerant | Misses a wrong neutralisation |

**Trade-off:** brittleness for precision.

**Revisit when:** the interface allows more than one layout.

## <a id="d28"></a>📜 D28: Delimiter variants and extra cases

**Chosen:** closing, upper-case closing and opening tags, no-logging `caplog` tests, and pinned extras (invalid section, one warning per violation, block reopened) · **Where:** [`tests/module/adoption/screen/spec/brief/test_untrusted.py:19`](../../../tests/module/adoption/screen/spec/brief/test_untrusted.py#L19), [`tests/engine/brief/untrusted/test_untrusted.py:87`](../../../tests/engine/brief/untrusted/test_untrusted.py#L87), [`tests/engine/brief/report/test_report.py:61`](../../../tests/engine/brief/report/test_report.py#L61), [`tests/engine/brief/render/test_render.py:108-130`](../../../tests/engine/brief/render/test_render.py#L108-L130) · **Source:** K02, K03, K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Extra cases | Covers more of the pinned contract | Holds the code to the logging rules; `caplog` checks output, not how code is written |
| Only the brief's cases | Smaller | Leaves no-logging to the reviewer |
| Also spaces inside the tag in the adoption test | Wider | The brief's interface does not say where spaces may sit; the `UntrustedBlock` tests cover them |

**Trade-off:** more tests.

**Revisit when:** not expected.

## <a id="d29"></a>📜 D29: Shape of the model tests

**Chosen:** `BriefViolation` checks required fields and that `None` raises the field's exception; bad keys, containers and name lists of `UntrustedBriefs` are three parametrised tests · **Where:** [`tests/model/engine/brief/violation/test_violation.py:62`](../../../tests/model/engine/brief/violation/test_violation.py#L62), [`tests/model/engine/brief/untrusted/test_untrusted.py:54-97`](../../../tests/model/engine/brief/untrusted/test_untrusted.py#L54-L97) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Six model tests kept, split cases | Follows [`AGENT.md`](../../../AGENT.md), pins the field exceptions, each failure reads alone | Three methods for one exception |
| Leave out the `None` test, or expect a pydantic `ValidationError` | Less to write | Loses the pinned field exception |
| One test over whole `templates` values | One method | Harder to read a failing case |

**Trade-off:** more test methods.

**Revisit when:** not expected.

## <a id="d30"></a>📜 D30: Fixtures of the renderer tests

**Chosen:** `app.yaml` and templates written in `tmp_path`, read through a real `AppConfigFile` · **Where:** [`tests/engine/brief/render/test_render.py:26-35`](../../../tests/engine/brief/render/test_render.py#L26-L35) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ `tmp_path` | Self-contained and the same on every system | The shipped section is not covered here |
| Markdown fixtures under `tests/` | Readable files | Extra files |
| Test against the shipped `app.yaml` | Covers it | Couples to shipped data; [`tests/contract/brief/test_template.py:16-27`](../../../tests/contract/brief/test_template.py#L16-L27) does that |

**Trade-off:** split coverage.

**Revisit when:** not expected.

## <a id="d31"></a>📜 D31: How violations are compared

**Chosen:** a set of (template, placeholder, kind) with a check that none repeats · **Where:** [`tests/engine/brief/check/test_check.py:29`](../../../tests/engine/brief/check/test_check.py#L29) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Set and no-duplicate | Enforces the "once" rules without depending on order | Order is not checked |
| A bare set | Simple | Hides a duplicate |
| A sorted list of tuples | Catches duplicates | Sorting adds little |

**Trade-off:** order is free.

**Revisit when:** the order of violations becomes part of the contract.

## <a id="d32"></a>📜 D32: Cases of the ticket agent template tests

**Chosen:** the review test runs over `full.md` and `confirm.md`; the outside template is named `ticket/planner.md` under `tmp_path` · **Where:** [`tests/module/ticket/agent/test_untrusted.py:55`](../../../tests/module/ticket/agent/test_untrusted.py#L55), [`tests/module/ticket/agent/test_untrusted.py:77-80`](../../../tests/module/ticket/agent/test_untrusted.py#L77-L80) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Both, same name | Covers the confirm review, and shows a template is recognised by location, not name | One more case |
| `full.md` only, or an unrelated name | As the brief names it | Misses both points |

**Trade-off:** negligible.

**Revisit when:** not expected.

## <a id="d33"></a>📜 D33: Setup of the worker report test

**Chosen:** a real `TaskWorker` with `StandInWorkerAdapter` and a real `TicketTestLoad`, using a doc-writer task · **Where:** [`tests/module/ticket/run/worker/report/test_report.py:28-32`](../../../tests/module/ticket/run/worker/report/test_report.py#L28-L32) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Real pieces | Less stand-in code | The agent ending without its result is not covered |
| Copy `FixedLoad` from the worker test | Controls the load | Duplicate code |
| `StandInEndingAdapter` | Covers endings | More setup |

**Trade-off:** one case left out. The plan places the test in a `report/` sub-folder because the worker test folder already held five Python files.

**Revisit when:** the ending path changes.

## <a id="d34"></a>📜 D34: Where the report test builds its results

**Chosen:** a private method of `TestUntrustedReport` · **Where:** [`tests/engine/brief/report/test_report.py:17`](../../../tests/engine/brief/report/test_report.py#L17) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Private method | One class uses it, no extra file | Not shared |
| `conftest.py` fixture or `helpers.py` | Shareable | A file for one user |

**Trade-off:** none of weight.

**Revisit when:** a second class needs it.

## <a id="d35"></a>📜 D35: Testing the summed count

**Chosen:** build `PhaseFacts` with `untrusted-runs` 2, 0 and 3, with and without a host · **Where:** [`tests/module/rule/efficiency/collect/test_collect.py:65-89`](../../../tests/module/rule/efficiency/collect/test_collect.py#L65-L89) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Built directly | Tests `lines` alone, a non-zero sum and its place before the host line, without changing shared helpers | No test joins reading and summing |
| Events in the sample project read through `PhaseFactsReader` | End to end | Changes the shared helpers and the event counts; reading is already covered in [`tests/module/rule/efficiency/fact/test_fact.py`](../../../tests/module/rule/efficiency/fact/test_fact.py) |

**Trade-off:** no joined test.

**Revisit when:** the reader and collection are changed together.

## <a id="d36"></a>📜 D36: Where the new code is documented

**Chosen:** tables and sections in the existing engine and model READMEs, no README for the new `brief/` folders · **Where:** [`src/hscaffold/engine/README.md:93-102`](../../../src/hscaffold/engine/README.md#L93-L102), [`src/hscaffold/model/README.md:958-994`](../../../src/hscaffold/model/README.md#L958-L994) · **Source:** K18, K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Existing READMEs; the model link for `BriefViolation` points at [`src/hscaffold/model/engine/brief/violation/violation.py`](../../../src/hscaffold/model/engine/brief/violation/violation.py) | One README per folder touched, no graph or check of its own | Sibling packages have their own README (follow-up) |
| A README per `brief/` folder | Matches siblings | A file outside the task's list; needs its own graph under TKT-29 |
| Prose only, or fold the models into the generic data tables | Shorter | No single place to read; omitting `BriefViolation` or listing it as an engine class would misplace it |

**Trade-off:** the folder READMEs are deferred.

**Revisit when:** the follow-up is taken.

## <a id="d37"></a>📜 D37: Keeping the engine README true to the code

**Chosen:** steps 7 and 8 and their diagram show the real callers; `TaskWorker` calls `UntrustedReport`, apart from the retry; the orchestrator README says the second brief holds the first prompt, cause, work and notes · **Where:** [`src/hscaffold/engine/README.md:152-157`](../../../src/hscaffold/engine/README.md#L152-L157), [`src/hscaffold/engine/README.md:174-185`](../../../src/hscaffold/engine/README.md#L174-L185), [`src/hscaffold/engine/orchestrator/README.md:553-563`](../../../src/hscaffold/engine/orchestrator/README.md#L553-L563) · **Source:** K18, review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ One flowchart matching the imports | One view of the engine | More nodes |
| Keep the false edges, or only reword them | Less change | The review found them untrue |
| A separate diagram or a paragraph only | Simpler main diagram | Splits the view |

**Trade-off:** a larger diagram.

**Revisit when:** the diagram stops being readable.

## <a id="d38"></a>📜 D38: Recording the new fact in the model README

**Chosen:** paragraph, class diagram, structure tree and a `T9.43` history note · **Where:** [`src/hscaffold/model/module/rule/README.md:551-578`](../../../src/hscaffold/model/module/rule/README.md#L551-L578) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ All four | The diagram stays in step, and follows the history convention of that page | More places |
| Paragraph only | Small | Diagram falls behind |
| A separate subsection | Visible | Splits `TicketFacts` |

**Trade-off:** upkeep.

**Revisit when:** not expected.

## <a id="d39"></a>📜 D39: Documenting the contract suite and the catalogue

**Chosen:** a suite section under How it works with a structure block and testing command; one catalogue row plus a paragraph under The templates · **Where:** [`tests/contract/README.md:757-770`](../../../tests/contract/README.md#L757-L770), [`src/hscaffold/conf/README.md:129`](../../../src/hscaffold/conf/README.md#L129), [`src/hscaffold/conf/README.md:284-294`](../../../src/hscaffold/conf/README.md#L284-L294) · **Source:** K21

| Option | For | Against |
| --- | --- | --- |
| ✅ Section and row | Matches how other suites are documented, keeps the catalogue table complete | Longer pages |
| A bullet list or a new top-level section | Shorter | Leaves commands or the block explanation out |
| A separate table of templates and fields | Detailed | Repeats `app.yaml` |

**Trade-off:** length. The wording of the paragraph is a follow-up.

**Revisit when:** the follow-up is taken.

## <a id="d40"></a>📜 D40: What the conf README says of the efficiency report

**Chosen:** drop `templates/rule/` from the templates with blocks and say separately that the report asks for the count · **Where:** [`src/hscaffold/conf/README.md:284-293`](../../../src/hscaffold/conf/README.md#L284-L293) · **Source:** K21, review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Reword | Accurate without touching the template or `app.yaml`, outside the task's files | The behaviour gets one clause only |
| Only drop the folder | Shortest | Says nothing about the report |
| Add blocks to the template | Would make the old sentence true | The template takes no outside text |

**Trade-off:** brevity.

**Revisit when:** the report template takes outside text.

## 🧐 Assumptions behind the choices

- K21's description of the efficiency report template, rejected in round 1, is now correct: the template asks for the untrusted-runs count and holds no untrusted block: supports [D40](#d40).
