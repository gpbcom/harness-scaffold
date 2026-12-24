# 🎫 T6.12: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The screen changes no tracked file and claims, moves or approves nothing (acceptance criterion 12, [BR-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md)).
- A command class holds no logic, layers only import downwards, models are Pydantic and never log, and a folder holds at most five Python files ([`AGENT.md`](../../../AGENT.md)).
- Plain output has no colour or box drawing and says every state in words ([REQ-T09-03](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)).
- A board screen without `--sync` prints in under 1 second on 500 tickets ([performance](../../specs/05-non-functional/performance.md#measure)). Nothing measures this on the team path yet.
- The existing board and its tests had to keep their behaviour ([`src/hscaffold/module/board/view/view.py`](../../../src/hscaffold/module/board/view/view.py)).
- Tests use real things and no `unittest.mock` ([`AGENT.md`](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Reading the board once | Public `BoardView.screen()` | Rebuild the board data in the team flow | A change outside the ticket's area |
| [📜 D2](#d2) | Where the team options live | Own flow `TeamActivityView` behind `ShowCommand` | Add the options to `BoardView` | A second flow that delegates |
| [📜 D3](#d3) | A roadmap with no phase page | One path for every screen | Special case printing text | `--json` output changes |
| [📜 D4](#d4) | Keeping the screen read-only | Start rule without the team condition | The full rule | Cross-person part approximated |
| [📜 D5](#d5) | Sharing the acceptance check | Copied in `UnclaimedTickets` | Shared class | Two copies can drift |
| [📜 D6](#d6) | Idle time | `TicketClaim.IDLE_DAYS` | A new configuration key | Not configurable |
| [📜 D7](#d7) | Where approvals come from | Each ticket's plan file | Approval records | Only what this clone sees |
| [📜 D8](#d8) | Command printed to claim | `hscaffold claim take` | The mock-up's `ticket claim` | Differs from S-F9-01 |
| [📜 D9](#d9) | Folders | `activity/` | `work/in/progress/` | Ticket text differs |
| [📜 D10](#d10) | Reading claims | Private reader in the flow | Carry claims in `BoardScreen` | File read twice |
| [📜 D11](#d11) | Missing required fields | `validate_required` | Pydantic's own error | Repeated lines |
| [📜 D12](#d12) | Two list fields of approval lines | One validator each | A shared helper | Near-identical bodies |
| [📜 D13](#d13) | Cross-field validator names | `validate_*_unique` | Merge into field validator | Differs from the interface |
| [📜 D14](#d14) | Skipping tickets before judging | Loop with `DEBUG` lines | Filter first | Longer loop |
| [📜 D15](#d15) | Idle rule computation | Private `match` helper | `IdleClaim.is_idle` | Rule repeated |
| [📜 D16](#d16) | Indexing claims | Dictionary by ticket | Search per ticket | Duplicate keeps the last |
| [📜 D17](#d17) | `--person` filtering | Build all, then filter | Filter first | Some unused work |
| [📜 D18](#d18) | Default clock | `partial` | Lambda or method | Explicit annotation |
| [📜 D19](#d19) | Skipped plan warning | Exception type only | Name the ticket | Harder to find |
| [📜 D20](#d20) | Finding the author | `ClaimRegister.of` | A prebuilt map | Scan per ticket |
| [📜 D21](#d21) | Package file of the approval folder | Empty | Future import only | None of note |
| [📜 D22](#d22) | Header of the view | Written by the view | `TerminalConsole.header` | Rule width logic repeated |
| [📜 D23](#d23) | Age wording | Reuse `BoardScreenView` | Copy or move to a base | Depends on the board view |
| [📜 D24](#d24) | Printing lines | One `_put` | Separate plain and rich methods | Colour located by text |
| [📜 D25](#d25) | Claim line layout | One `_claim` | Two methods | Role passed through |
| [📜 D26](#d26) | Tests of models with only required fields | Keep the six names | Drop one test | Odd name |
| [📜 D27](#d27) | Claim count test | Parametrised | One fixed screen | A small generator |
| [📜 D28](#d28) | Fixtures of the `screen()` tests | Methods of the class | Shared fixture file | Repeated fixtures |
| [📜 D29](#d29) | No tracked file in `screen()` tests | Checked in every case | One test | An extra Git process |
| [📜 D30](#d30) | Extra `screen()` cases | Phase and pull request | Listed cases only | More Git projects |
| [📜 D31](#d31) | Idle input in builder tests | Real `IdleClaim` | Stand-in | Depends on `last_activity` |
| [📜 D32](#d32) | Idle test values | 6 days | 7 days | Default not exercised |
| [📜 D33](#d33) | Claim builder helper | One `claim()` | Own record or drop a case | Silent raise of activity |
| [📜 D34](#d34) | Approval test team | One rich team | Minimal team | Less obvious lists |
| [📜 D35](#d35) | Plan files in tests | Real status lines | Typed lines or full plans | Not full plans |
| [📜 D36](#d36) | Approval read-only check | Bytes before and after | Times or read-only tree | Misses identical rewrite |
| [📜 D37](#d37) | Start rule stand-in | New raising stand-in | Reuse advice stand-in | A few repeated lines |
| [📜 D38](#d38) | Testing the default rule | Read its attributes | Behaviour only | Tied to field names |
| [📜 D39](#d39) | Expected screens | Literal lines | Build from models or data file | Slices need upkeep |
| [📜 D40](#d40) | Colour test | Role rendered by the console | Hard-coded codes | Style must start at the icon |
| [📜 D41](#d41) | No-team badge | From the theme | Hard-coded | Words not pinned here |
| [📜 D42](#d42) | Flow test project | Subclass `BoardViewProject` | Standalone class | Coupled to board test helper |
| [📜 D43](#d43) | Start rule in flow tests | Advice `StandInRule` | New or real rule | Real rule tested elsewhere |
| [📜 D44](#d44) | Read-only check in flow tests | Every run | One test | Entry tests check once |
| [📜 D45](#d45) | No-team output | Compared with `BoardView.show` | Assert a few lines | Needs stable output |
| [📜 D46](#d46) | Command test data | Real cache and claims | Tool none or stand-in | `--sync` left to flow tests |
| [📜 D47](#d47) | Unknown person assertion | Code and id | Code only or full text | Wording not pinned |
| [📜 D48](#d48) | Command read-only check | Commit, then `git status` | Compare before and after | A commit per test |

## <a id="d1"></a>📜 D1: Reading the board once for two screens

**Chosen:** a public `BoardView.screen()` that `show()` calls · **Where:** [`src/hscaffold/module/board/view/view.py:228`](../../../src/hscaffold/module/board/view/view.py#L228) · **Source:** plan, K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `screen()` on `BoardView` | Both screens agree on every column, and the logic is written once, as [`AGENT.md`](../../../AGENT.md) asks | Changes a file outside the ticket's area |
| Rebuild the board data in the team flow | Leaves the board untouched | Duplicates the reading, and the screens could disagree |

**Trade-off:** a change to a shared class, with its existing tests kept.

**Revisit when:** a third screen needs only part of the board data.

## <a id="d2"></a>📜 D2: Where the team options live

**Chosen:** a separate `TeamActivityView` that hands the plain board to `BoardView.entry` · **Where:** [`src/hscaffold/module/board/activity/activity.py:155-158`](../../../src/hscaffold/module/board/activity/activity.py#L155-L158) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Own flow behind `ShowCommand` | The command holds no logic, the group file held by T6.14 is not touched, and the plain board is unchanged | One more level of delegation |
| Put `--team` into `BoardView.entry` | One entry point | The board view would also carry people, approvals and the start rule |

**Trade-off:** an extra call for the plain board.

**Revisit when:** more options of `hscaffold board` need their own flows.

## <a id="d3"></a>📜 D3: A roadmap with no phase page

**Chosen:** `show()` treats every screen from `screen()` alike · **Where:** [`src/hscaffold/module/board/view/view.py:298`](../../../src/hscaffold/module/board/view/view.py#L298) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ No special case | Follows S-F6-01 and the approved interface, so `--json` gives JSON | The `--json` output changes for a project with no phase page |
| Keep printing text for an empty board | Old behaviour kept | A special case in `show()`, and `--json` prints no JSON |

**Trade-off:** a behaviour change the reviewer accepted as a fix.

**Revisit when:** a script is found that relies on the old text.

## <a id="d4"></a>📜 D4: Keeping the unclaimed list read-only

**Chosen:** a start rule built from a copy of the configuration with no team · **Where:** [`src/hscaffold/module/board/activity/start/start.py:62`](../../../src/hscaffold/module/board/activity/start/start.py#L62) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Drop the team condition and check there is no claim | The condition may publish a record or comment on a card, which the screen must never do | The cross-person part of BR-F9-04 is only approximated |
| Judge with the full rule | Applies the whole of BR-F9-04 | May write, breaking BR-F6-02 |

**Trade-off:** an overlap with another person's running ticket is to be confirmed with the owner (follow-up).

**Revisit when:** the start rule offers a judgement that writes nothing.

## <a id="d5"></a>📜 D5: Sharing the judgement with the board advice

**Chosen:** `UnclaimedTickets` repeats the acceptance check · **Where:** [`src/hscaffold/module/board/activity/start/start.py:74-90`](../../../src/hscaffold/module/board/activity/start/start.py#L74-L90) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Its own copy | [`src/hscaffold/module/board/view/advice/advice.py`](../../../src/hscaffold/module/board/view/advice/advice.py) was outside the task, and the brief says to judge as `BoardAdvice` does | The copies can drift, and each Ready ticket is judged twice |
| A shared base or helper | Written once, as [`AGENT.md`](../../../AGENT.md) asks | Changes a file outside the task |
| Call the private `_accepted` of `BoardAdvice` | No copy | Uses another class's private method |

**Trade-off:** duplication accepted and listed as a follow-up.

**Revisit when:** the follow-up is worked, or the time budget is measured and missed.

## <a id="d6"></a>📜 D6: The idle time of a claim

**Chosen:** `TicketClaim.IDLE_DAYS`, shown from half of it · **Where:** [`src/hscaffold/module/board/activity/activity.py:86`](../../../src/hscaffold/module/board/activity/activity.py#L86) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ The constant of T6.09 | Same value as the release itself | A project cannot change it |
| A `team.claim-idle-days` key, as the acceptance criterion names | Configurable | No such key exists in the team configuration, and adding one is outside this ticket |

**Trade-off:** 7 days for every project.

**Revisit when:** a ticket adds the key.

## <a id="d7"></a>📜 D7: Where the waiting approvals come from

**Chosen:** read each ticket's plan file · **Where:** [`src/hscaffold/module/board/activity/approval/approval.py:62-73`](../../../src/hscaffold/module/board/activity/approval/approval.py#L62-L73) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Plan files of this clone | They carry the plan and push lines, and reading changes nothing | Another person's unpushed plan is not seen, and release approvals are not shown |
| Read approval records | The E-F9-04 entity names them | Open point: why records were not used is not recorded beyond the plan's statement that approvals are read from the plan |

**Trade-off:** only what this clone sees.

**Revisit when:** approvals must be visible across machines.

## <a id="d8"></a>📜 D8: The claim command printed

**Chosen:** `hscaffold claim take <ID>` · **Where:** [`src/hscaffold/core/terminal/output/view/activity/activity.py:53`](../../../src/hscaffold/core/terminal/output/view/activity/activity.py#L53) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ The command T6.09 built | The printed command works | Differs from the S-F9-01 mock-up |
| `hscaffold ticket claim` as in the mock-up | Matches the screen page | Would print a command that does not exist |

**Trade-off:** the screen page and the output differ.

**Revisit when:** the specification or the command changes.

## <a id="d9"></a>📜 D9: The folders

**Chosen:** `activity/` · **Where:** [`src/hscaffold/module/board/activity/activity.py`](../../../src/hscaffold/module/board/activity/activity.py) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `activity/` | The area the start rule locks in the ticket graph, and one singular word | [TICKET.md](TICKET.md) still says otherwise |
| `work/in/progress/` | The wording of the roadmap row | Not the area of the graph |

**Trade-off:** a document to align (follow-up).

**Revisit when:** the roadmap row is rewritten.

## <a id="d10"></a>📜 D10: Reading the claims

**Chosen:** a private reader calling the injected `ClaimFile`, with an empty register and a warning on failure · **Where:** [`src/hscaffold/module/board/activity/activity.py:109-121`](../../../src/hscaffold/module/board/activity/activity.py#L109-L121) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Own reader | Honours the injected file, changes no other file | The claims are read twice per run |
| Reuse `BoardView._claims` | No repeated fallback | Private method of another class, which builds its own `ClaimFile` |
| Carry the claims in `BoardScreen` | One read | Changes a model outside the task |

**Trade-off:** a second read and a small repeated fallback.

**Revisit when:** `BoardView` takes the injected file (follow-up).

## <a id="d11"></a>📜 D11: A missing required field

**Chosen:** a `validate_required` model validator sets it to `None` so that its field validator refuses it · **Where:** [`src/hscaffold/model/module/board/activity/person/person.py:49-62`](../../../src/hscaffold/model/module/board/activity/person/person.py#L49-L62) · **Source:** K09, K10

| Option | For | Against |
| --- | --- | --- |
| ✅ `validate_required` | The same `SE` exceptions as the existing board models | A few repeated lines in each model |
| Pydantic's `ValidationError` | No code | A different error from every other bad value |
| A sentinel default | No model validator | Required fields would look optional |

**Trade-off:** repetition for one consistent error family.

**Revisit when:** the logic moves to a base class.

## <a id="d12"></a>📜 D12: The roles and people validators

**Chosen:** one validator each, the check inline · **Where:** [`src/hscaffold/model/module/board/activity/approval/approval.py:131`](../../../src/hscaffold/model/module/board/activity/approval/approval.py#L131) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Two validators | Each field raises its own exception from its `validate_<field>` method | Two near-identical bodies |
| One validator for both | Written once | Loses the per-field exception |
| A shared helper or generic base | Written once, per [`AGENT.md`](../../../AGENT.md) | More structure than the interface asks |

**Trade-off:** duplication of a few lines.

**Revisit when:** a third list of strings appears.

## <a id="d13"></a>📜 D13: The names of the uniqueness validators

**Chosen:** `validate_tickets_unique` and `validate_people_unique` · **Where:** [`src/hscaffold/model/module/board/activity/person/person.py:147-162`](../../../src/hscaffold/model/module/board/activity/person/person.py#L147-L162) and [`src/hscaffold/model/module/board/activity/screen/screen.py:335`](../../../src/hscaffold/model/module/board/activity/screen/screen.py#L335) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ New names, `mode="after"` | One `validate_<field>` per field, the check after validation as briefed | Differs from the interface's method names, which no test calls |
| Merge the check into the field validator | Keeps the names | Mixes two checks |
| Rename the field validators | Keeps the interface's names | Breaks the field naming rule |

**Trade-off:** two names differ from the plan.

**Revisit when:** the interface is reused elsewhere.

## <a id="d14"></a>📜 D14: Skipping tickets before judging

**Chosen:** held tickets and tickets with no roadmap row are skipped in the loop · **Where:** [`src/hscaffold/module/board/activity/start/start.py:107-115`](../../../src/hscaffold/module/board/activity/start/start.py#L107-L115) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Loop with `DEBUG` lines | Every decision is logged, and the rule is never asked about a ticket that cannot be listed | A longer loop |
| A comprehension filter first | Shorter | Skips are not logged |
| Judge all, then filter | Simple | Judges tickets that cannot be listed |

**Trade-off:** length for logging.

**Revisit when:** the loop grows further.

## <a id="d15"></a>📜 D15: Computing the idle time

**Chosen:** a private helper with `match` on the state · **Where:** [`src/hscaffold/module/board/activity/screen/screen.py:79-92`](../../../src/hscaffold/module/board/activity/screen/screen.py#L79-L92) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Own helper | The screen needs the half-way threshold and time left, from a `BoardTicketLine` | Repeats the exemption of [`src/hscaffold/module/board/claim/idle/idle.py:63`](../../../src/hscaffold/module/board/claim/idle/idle.py#L63) |
| Call `IdleClaim.is_idle` | One source of the rule | Takes a `BoardItem` and only answers yes or no |
| A single `if` | Shorter | Less clear on the enum, which [`AGENT.md`](../../../AGENT.md) asks to branch with `match` |

**Trade-off:** the exemption rule exists twice.

**Revisit when:** the idle rule changes.

## <a id="d16"></a>📜 D16: Indexing the live claims

**Chosen:** a dictionary by ticket, then one walk of the board · **Where:** [`src/hscaffold/module/board/activity/screen/screen.py:140`](../../../src/hscaffold/module/board/activity/screen/screen.py#L140) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Index once | One pass over each collection | A duplicate live claim is silently overridden by the later one |
| Search the register per ticket | Could detect duplicates | Repeated scans |

**Trade-off:** duplicates, which BR-F9-01 forbids, are not reported.

**Revisit when:** duplicates can actually occur.

## <a id="d17"></a>📜 D17: Filtering for one person

**Chosen:** build every block, then filter · **Where:** [`src/hscaffold/module/board/activity/screen/screen.py:158-161`](../../../src/hscaffold/module/board/activity/screen/screen.py#L158-L161) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Filter after | Simpler control flow | Some unused work |
| Filter team and claims first | Less work | More branches |

**Trade-off:** a little wasted work.

**Revisit when:** building shows up in the time budget.

## <a id="d18"></a>📜 D18: The default clock

**Chosen:** `partial(datetime.now, UTC)` · **Where:** [`src/hscaffold/module/board/activity/screen/screen.py:59`](../../../src/hscaffold/module/board/activity/screen/screen.py#L59) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ `partial` | No nested function and no extra method | The attribute needs an explicit annotation |
| A lambda | Short | A nested function |
| A private method | Plain | One more method |

**Trade-off:** an annotation.

**Revisit when:** a clock object is shared across the engine.

## <a id="d19"></a>📜 D19: The warning for a skipped plan

**Chosen:** the exception type only · **Where:** [`src/hscaffold/module/board/activity/approval/approval.py:70`](../../../src/hscaffold/module/board/activity/approval/approval.py#L70) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Type only | Follows the brief and logs no record value | Does not say which plan was skipped |
| Name the ticket or path | Actionable | Not asked by the brief |

**Trade-off:** harder diagnosis, listed as a follow-up.

**Revisit when:** the follow-up is worked.

## <a id="d20"></a>📜 D20: Finding the author

**Chosen:** `ClaimRegister.of(ticket)`, kept only when the claim is live · **Where:** [`src/hscaffold/module/board/activity/approval/approval.py:85-87`](../../../src/hscaffold/module/board/activity/approval/approval.py#L85-L87) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ The model's method | Simple, reuses the register | Scans the claims once per waiting ticket |
| A ticket-to-person map | One pass | Extra code for few tickets |

**Trade-off:** a scan per waiting ticket.

**Revisit when:** many approvals wait at once.

## <a id="d21"></a>📜 D21: The approval package file

**Chosen:** empty, as the sibling start package · **Where:** [`src/hscaffold/module/board/activity/approval/__init__.py`](../../../src/hscaffold/module/board/activity/approval/__init__.py) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Empty | Matches the sibling, and an empty file needs no future import | None of note |
| Only the future import | Uniform header | Not needed |

**Trade-off:** none of weight.

**Revisit when:** the package exports something.

## <a id="d22"></a>📜 D22: The header of the view

**Chosen:** the view writes the title and rule itself · **Where:** [`src/hscaffold/core/terminal/output/view/activity/activity.py:122-138`](../../../src/hscaffold/core/terminal/output/view/activity/activity.py#L122-L138) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ `_put` with the plain rule | Matches the brief and tests | A few lines repeat the rule-width logic |
| `TerminalConsole.header` | Shared | Prefixes a command name, draws a box rule in rich mode and wraps the title |

**Trade-off:** small duplication.

**Revisit when:** the console header can drop the command name and box rule.

## <a id="d23"></a>📜 D23: Writing ages

**Chosen:** one `BoardScreenView` built in the constructor · **Where:** [`src/hscaffold/core/terminal/output/view/activity/activity.py:67`](../../../src/hscaffold/core/terminal/output/view/activity/activity.py#L67) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse the board view | Same wording, no file outside the task | The activity view depends on the board view |
| Build one per call | No attribute | Needless objects |
| Copy or move `age_text` to a base | Cleaner dependency | Duplicates it, or changes another file |

**Trade-off:** a dependency for a formatting helper.

**Revisit when:** a third view needs ages.

## <a id="d24"></a>📜 D24: Printing lines

**Chosen:** one `_put` for plain and rich · **Where:** [`src/hscaffold/core/terminal/output/view/activity/activity.py:102-120`](../../../src/hscaffold/core/terminal/output/view/activity/activity.py#L102-L120) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ One helper | Both modes share one layout and cannot drift apart | The coloured part is found by its text |
| Separate methods per block | Explicit | Two layouts to keep in step |
| The private `_put` of the board view | No new code | Private, and styles from the start of the line |

**Trade-off:** a text search for the coloured span.

**Revisit when:** a line needs two coloured parts.

## <a id="d25"></a>📜 D25: Claim lines of people and unknown accounts

**Chosen:** one `_claim` taking the lead text · **Where:** [`src/hscaffold/core/terminal/output/view/activity/activity.py:184-202`](../../../src/hscaffold/core/terminal/output/view/activity/activity.py#L184-L202) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ One method | The cell and narrow-terminal rules are written once | The colour role and word are passed through |
| Two methods | Simpler signatures | The rules repeated |

**Trade-off:** more parameters.

**Revisit when:** the two layouts diverge.

## <a id="d26"></a>📜 D26: The six tests of a model with only required fields

**Chosen:** `test_none_becomes_the_default` asserts that `None` is refused · **Where:** [`tests/model/module/board/activity/unknown/test_unknown.py:42`](../../../tests/model/module/board/activity/unknown/test_unknown.py#L42) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep the name | Keeps the six names [`AGENT.md`](../../../AGENT.md) requires | The name reads oddly |
| Leave it out | Honest naming | Breaks the six-test set |
| Assert an undefined default | Name fits | The interface defines none |

**Trade-off:** an odd name.

**Revisit when:** the rule on the six tests changes.

## <a id="d27"></a>📜 D27: Testing the claim count

**Chosen:** parametrised over lines per person and unknown lines, from mappings · **Where:** [`tests/model/module/board/activity/screen/test_screen.py:153`](../../../tests/model/module/board/activity/screen/test_screen.py#L153) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Parametrised | Covers empty, per-person sum and unknown-only cases | A small generator in the test |
| One fixed screen | Simple | One case only |

**Trade-off:** test code for coverage.

**Revisit when:** the count gains another source.

## <a id="d28"></a>📜 D28: Fixtures of the `screen()` tests

**Chosen:** methods of the test class · **Where:** [`tests/module/board/view/view/screen/test_screen.py:23`](../../../tests/module/board/view/view/screen/test_screen.py#L23) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Methods | The one file is self-contained | Repeats three fixtures of the parent folder |
| Module-level functions | Simple | Module-level code, against [`AGENT.md`](../../../AGENT.md) |
| A fixture file in the sub-folder | Shared | Not in the brief's file list |

**Trade-off:** repeated fixtures.

**Revisit when:** another test file joins the sub-folder.

## <a id="d29"></a>📜 D29: Checking that `screen()` writes nothing

**Chosen:** a `_read` helper asserts an empty Git status after every case · **Where:** [`tests/module/board/view/view/screen/test_screen.py:36`](../../../tests/module/board/view/view/screen/test_screen.py#L36) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Every case | BR-F6-02 is checked everywhere | One more Git process per test |
| Reuse `BoardViewProject.run` | No new helper | Its annotation is a coroutine of an exit code, not of the pair |
| One separate test | Cheaper | Covers one path |

**Trade-off:** slower tests.

**Revisit when:** the test time grows.

## <a id="d30"></a>📜 D30: Extra cases for `screen()`

**Chosen:** add the phase filter and the pull request through the host · **Where:** [`tests/module/board/view/view/screen/test_screen.py:60`](../../../tests/module/board/view/view/screen/test_screen.py#L60) and [`tests/module/board/view/view/screen/test_screen.py:70`](../../../tests/module/board/view/view/screen/test_screen.py#L70) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Two extra cases | Covers more of the rewritten read path with real stand-ins | Two more Git projects per run |
| Only the listed cases | Faster | Less coverage |

**Trade-off:** run time.

**Revisit when:** the suite is too slow.

## <a id="d31"></a>📜 D31: The idle input of the builder tests

**Chosen:** the real `IdleClaim`, with a real progress file whose time is set · **Where:** [`tests/module/board/activity/screen/test_screen.py:244`](../../../tests/module/board/activity/screen/test_screen.py#L244) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Real object | Follows the rule of real things | Also depends on `IdleClaim.last_activity` |
| Inject a stand-in | Isolated | A stand-in where a real thing works |

**Trade-off:** coupling.

**Revisit when:** `IdleClaim` becomes costly to set up.

## <a id="d32"></a>📜 D32: The idle time in the tests

**Chosen:** 6 days, with a case one second under half · **Where:** [`tests/module/board/activity/screen/test_screen.py:27`](../../../tests/module/board/activity/screen/test_screen.py#L27) and [`tests/module/board/activity/screen/test_screen.py:204`](../../../tests/module/board/activity/screen/test_screen.py#L204) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ 6 days | Half is a whole number of days | The default is not exercised |
| 7 days | The proposed default | Half is 3.5 days |

**Trade-off:** the default is untested here.

**Revisit when:** the idle time becomes configurable.

## <a id="d33"></a>📜 D33: The claim helper

**Chosen:** `claim()` sets the last activity to the later of the claim time and the requested idle moment · **Where:** [`tests/module/board/activity/screen/test_screen.py:55`](../../../tests/module/board/activity/screen/test_screen.py#L55) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ One helper | Serves every case, the future claim included | Raises the last activity without saying so |
| Own record for the future case | Explicit | A second construction |
| Drop the future case | Simpler | Loses the clamp-to-zero case |

**Trade-off:** a hidden adjustment.

**Revisit when:** a case needs activity before the claim.

## <a id="d34"></a>📜 D34: The team of the approval tests

**Chosen:** one team out of alphabetical order, with an inactive holder and a person of two roles · **Where:** [`tests/module/board/activity/approval/test_approval.py:27-44`](../../../tests/module/board/activity/approval/test_approval.py#L27-L44) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ One rich team | Checks role order, team order, exclusion and de-duplication | Expected lists less obvious |
| One person per role | Readable | Misses those checks |

**Trade-off:** readability.

**Revisit when:** a failure is hard to read.

## <a id="d35"></a>📜 D35: Plan files in the tests

**Chosen:** written from the status and push lines of `TicketPlanFile` · **Where:** [`tests/module/board/activity/approval/test_approval.py:46-55`](../../../tests/module/board/activity/approval/test_approval.py#L46-L55) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Real lines | No hand-typed icons and no task graph | Not full rendered plans |
| Hand-typed lines | Simple | Can drift from the format |
| `TicketPlanFile.write` with a graph | Full plans | Much more setup |

**Trade-off:** partial files.

**Revisit when:** the reader looks beyond the status lines.

## <a id="d36"></a>📜 D36: The read-only check of the approval tests

**Chosen:** compare every path and its bytes before and after · **Where:** [`tests/module/board/activity/approval/test_approval.py:80-82`](../../../tests/module/board/activity/approval/test_approval.py#L80-L82) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Bytes | Catches created, removed and changed files | Misses a rewrite with identical content |
| Modification times | Catches rewrites | Timing sensitive |
| A read-only tree | Fails on any write | Behaves differently per system |

**Trade-off:** identical rewrites go unseen.

**Revisit when:** a rewrite matters.

## <a id="d37"></a>📜 D37: The stand-in start rule of the start tests

**Chosen:** a new `StandInRule` that can return or raise · **Where:** [`tests/module/board/activity/start/stand_in_rule.py:14`](../../../tests/module/board/activity/start/stand_in_rule.py#L14) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ New stand-in | Raises plainly and records the row judged | Repeats a few lines |
| Import the advice stand-in | No copy | It only returns verdicts |
| Give it a mapping that raises on lookup | No new class | Obscure |

**Trade-off:** duplication in tests.

**Revisit when:** a third test needs a raising stand-in.

## <a id="d38"></a>📜 D38: Testing the default rule

**Chosen:** read its attributes, plus one run with a team against a stand-in board tool · **Where:** [`tests/module/board/activity/start/test_start.py:176-195`](../../../tests/module/board/activity/start/test_start.py#L176-L195) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Attributes and one run | Pins the read-only construction the interface gives word for word | Tied to the field names of `StartRule` |
| Behaviour only | Robust to renames | Does not pin the construction |
| Untested | No coupling | A read-only promise left unchecked |

**Trade-off:** coupling to field names.

**Revisit when:** `StartRule` is refactored.

## <a id="d39"></a>📜 D39: The expected screens of the view tests

**Chosen:** literal lists of lines, with slices for identical parts · **Where:** [`tests/core/terminal/output/view/activity/activity/helpers.py:30`](../../../tests/core/terminal/output/view/activity/activity/helpers.py#L30) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Literal lines | Byte for byte, and cannot share a bug with the code | Slices by index need updating if the sample changes |
| Build them from the sample models | Less upkeep | Could share a bug with the code |
| A data file | Separate data | Ruled out by the data-placement rule and the brief |

**Trade-off:** upkeep.

**Revisit when:** the sample changes often.

## <a id="d40"></a>📜 D40: Checking colour

**Chosen:** render the icon with its role through the console and look for that escape before it · **Where:** [`tests/core/terminal/output/view/activity/activity/test_rich.py:26`](../../../tests/core/terminal/output/view/activity/activity/test_rich.py#L26) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Render the role | No theme codes copied | The style must start at the icon |
| Assert any escape | Loose and stable | Says nothing about the role |
| Hard-code codes | Exact | Breaks with the theme |

**Trade-off:** a layout assumption.

**Revisit when:** the icon is no longer the start of the colour.

## <a id="d41"></a>📜 D41: The no-team badge

**Chosen:** built from the theme's badge · **Where:** [`tests/core/terminal/output/view/activity/activity/test_plain.py:130`](../../../tests/core/terminal/output/view/activity/activity/test_plain.py#L130) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ From the theme | Survives a change of the theme's words | Does not pin the badge text |
| Hard-code it | Pins the text | Breaks with the theme, whose own tests cover the text |

**Trade-off:** the text is pinned elsewhere.

**Revisit when:** the theme tests drop it.

## <a id="d42"></a>📜 D42: The project of the flow tests

**Chosen:** `TeamProject` subclasses `BoardViewProject` and appends the team section · **Where:** [`tests/module/board/activity/activity/helpers.py:27`](../../../tests/module/board/activity/activity/helpers.py#L27) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Subclass | Reuses the Git, cache, worktree and porcelain helpers | Coupled to the board view's test helper |
| A standalone class | Independent | Copies the Git setup |
| Override the configuration constant | Little code | Replaces the whole configuration |

**Trade-off:** coupling.

**Revisit when:** the board helper changes shape.

## <a id="d43"></a>📜 D43: The start rule in the flow tests

**Chosen:** the advice tests' `StandInRule`, one ticket ready and one held · **Where:** [`tests/module/board/activity/activity/helpers.py:119-125`](../../../tests/module/board/activity/activity/helpers.py#L119-L125) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse it | Deterministic, and shows a held ticket left out | The real rule is exercised only in the start tests |
| A new stand-in here | Local | A copy |
| The real rule | End to end | Less predictable |

**Trade-off:** no end-to-end run of the real rule here.

**Revisit when:** a defect appears between flow and rule.

## <a id="d44"></a>📜 D44: The read-only check of the flow tests

**Chosen:** `run` asserts clean Git status and unchanged claims bytes after every show · **Where:** [`tests/module/board/activity/activity/helpers.py:135-139`](../../../tests/module/board/activity/activity/helpers.py#L135-L139) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Every run | BR-F6-02 checked in every scenario | The entry tests run their own coroutine, so only one asserts it |
| One dedicated test | Cheaper | Covers one path |

**Trade-off:** partial coverage of entry tests.

**Revisit when:** entry tests gain write paths.

## <a id="d45"></a>📜 D45: The no-team output

**Chosen:** compared with the output of `BoardView.show` from the same project · **Where:** [`tests/module/board/activity/activity/test_degraded.py:64`](../../../tests/module/board/activity/activity/test_degraded.py#L64) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Compare | Holds the output to exactly the board | Needs the same output on two runs |
| Assert a few lines | Stable | Misses differences |

**Trade-off:** reliance on determinism.

**Revisit when:** the board prints something time dependent.

## <a id="d46"></a>📜 D46: The data of the command tests

**Chosen:** a real board cache and real claims, tool github-projects, no `--sync` · **Where:** [`tests/command/board/show/test_team.py:62-78`](../../../tests/command/board/show/test_team.py#L62-L78) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Real files | No network and no mock | The live `--sync` path is left to the flow tests |
| Tool none | Simpler | The flow refuses it as unreadable |
| A stand-in tool adapter | Exercises sync | The command line cannot inject it |

**Trade-off:** no live path at command level.

**Revisit when:** a command test can inject an adapter.

## <a id="d47"></a>📜 D47: The unknown-person assertion

**Chosen:** exit code 2 and the id in the output · **Where:** [`tests/command/board/show/test_team.py:144`](../../../tests/command/board/show/test_team.py#L144) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Code and id | Fails for the right reason without pinning wording | The message is not pinned |
| Code only | Simple | Already passed before, since Typer refuses an unknown option with 2 |
| The full line | Exact | Breaks with rewording |

**Trade-off:** wording untested here.

**Revisit when:** the message becomes a contract.

## <a id="d48"></a>📜 D48: The read-only check of the command tests

**Chosen:** commit the project, then assert an empty Git status · **Where:** [`tests/command/board/show/test_team.py:55-60`](../../../tests/command/board/show/test_team.py#L55-L60) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Commit, then status | Matches the brief and also catches a new file | One commit per test |
| Compare status before and after | No commit | Differs from the brief's wording |

**Trade-off:** run time.

**Revisit when:** the suite is too slow.

## 🧐 Assumptions behind the choices

- "No cache and no tool" includes a project with tool none: supports [D46](#d46).
- No `team.claim-idle-days` key exists and the idle time is 7 days: supports [D6](#d6), [D15](#d15) and [D32](#d32).
- The claim command printed is `hscaffold claim take <ID>`: supports [D8](#d8).
- The folders are `activity/` instead of `work/in/progress/`: supports [D9](#d9).
- `BoardView.show` with `--json` and no phase page prints JSON: supports [D3](#d3).
- A missing required field raises its own `SE` exception, and the cross-field validators are named `validate_*_unique`: supports [D11](#d11) and [D13](#d13).
- Several live claims on one ticket keep the last one: supports [D16](#d16).
- A missing plan file is skipped silently, an unreadable one with a warning: supports [D19](#d19).
- An unknown assignee is a live claim of no active member, since the cache holds no assignee: supports [D4](#d4).
