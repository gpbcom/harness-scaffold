# 🎫 T6.03: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- No tracked file is written, and no card move changes one ([BR-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), acceptance criterion 6 of [TICKET.md](TICKET.md)).
- Without `--sync` the screen prints in under 1 second on 500 tickets ([NFR-PERF-06, Proposed](../../specs/05-non-functional/performance.md#measure)).
- Plain output holds no colour code or cursor control, and colour is never the only signal ([REQ-T09-03](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), [accessibility](../../specs/05-non-functional/accessibility.md#measure)).
- With no tool, the states come from the files ([BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)).
- A command class holds no logic, a folder holds at most five Python files, and JSON keys are kebab-case ([AGENT.md](../../../AGENT.md), D38).
- The start rule and the project-tool interface were held by another open ticket (T6.10), so they are imported and not changed ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the advice applies the start rule | A start rule with no team condition | The full start rule, team included | The advice can name a ticket a teammate's work would hold |
| [📜 D2](#d2) | How often the repository and the machine are read | Once per run, through three subclasses shared by the state reader and the advice | Read again for each ticket with the base classes | A change made during a run is not seen |
| [📜 D3](#d3) | What the state and link readers return | The Pydantic models BoardStates and LinkReading | Return dictionaries, as the first plan did | Sixteen more source files and a linear lookup |
| [📜 D4](#d4) | Where the columns come from | The cache when a tool is configured, else the files; the tool only with `--sync` | Read the tool on every run | The screen may be as old as the last sync |
| [📜 D5](#d5) | How `hscaffold board` with no subcommand runs | A Typer group callback that calls `BoardView.entry` | A `show` subcommand | The entry method takes the command's context values |
| [📜 D6](#d6) | Where the command file lives | [`src/hscaffold/command/board/show/show.py`](../../../src/hscaffold/command/board/show/show.py) | Directly in the board command folder, as the roadmap row writes it | One folder level more than the roadmap row |
| [📜 D7](#d7) | How pull requests are looked up | One branch after another, stopping at the first failure | All at once with `asyncio.gather` | The wait is the sum of the round trips |
| [📜 D8](#d8) | How a ticket's state, link and claim are found | A linear scan of each list | An index built once | The builder is quadratic in the number of tickets |
| [📜 D9](#d9) | How the age of the cached data is found | The modification time of the cache file | A time stored inside the cache | A copy or touch of the file changes the age |
| [📜 D10](#d10) | What an unreadable pull request cell says | The words `PR unknown` | The `?` of the screen mock-up | A difference from the mock-up of S-F6-01 |
| [📜 D11](#d11) | What an unknown `--phase` does | A refusal line and the usage exit code 2 | An empty screen with success | A script must handle the code |
| [📜 D12](#d12) | Annotation of the test helper's ticket graph | `Dict[str, Dict[str, Dict[str, List[str]]]]` | Pass the literal to `json.dumps` with no variable, or a JSON value alias | A verbose line |

## <a id="d1"></a>📜 D1: How the advice applies the start rule

**Chosen:** A start rule with no team condition · **Where:** [`src/hscaffold/module/board/view/advice/advice.py:69-79`](../../../src/hscaffold/module/board/view/advice/advice.py#L69-L79) · **Source:** reviewer (blocking finding, round 1), fix

| Option | For | Against |
| --- | --- | --- |
| ✅ Copy of the configuration with no team section | The advice only reads: the team condition reads the project-management tool and may comment on a card, which UC-F6-03 and NFR-PERF-06 rule out without `--sync` | The team judgement is missing from the advice. A rule injected by a caller is used as given, team included |
| The full start rule | One judgement, the same as the start command gives | Lost: a plain `hscaffold board` could call the tool and write a comment; the test at [`tests/module/board/view/advice/test_advice.py:254`](../../../tests/module/board/view/advice/test_advice.py#L254) now forbids it |

**Trade-off:** the advice is a hint, and the full team judgement stays with the start command.

**Revisit when:** the start rule offers a read-only team check that neither calls the tool nor comments.

## <a id="d2"></a>📜 D2: How often the repository and the machine are read

**Chosen:** Once per run, through three subclasses shared by the state reader and the advice · **Where:** [`src/hscaffold/module/board/view/state/done/done.py:49-69`](../../../src/hscaffold/module/board/view/state/done/done.py#L49-L69), [`src/hscaffold/module/board/view/state/record/record.py:40-56`](../../../src/hscaffold/module/board/view/state/record/record.py#L40-L56), [`src/hscaffold/module/board/view/advice/limit/limit.py:42-51`](../../../src/hscaffold/module/board/view/advice/limit/limit.py#L42-L51) and [`src/hscaffold/module/board/view/view.py:270-272`](../../../src/hscaffold/module/board/view/view.py#L270-L272) · **Source:** reviewer (blocking finding, round 1), fix

| Option | For | Against |
| --- | --- | --- |
| ✅ Caching subclasses in the board's own folders | The Git process count is the same for 2 and 500 tickets ([`tests/module/board/view/view/test_show.py:183`](../../../tests/module/board/view/view/test_show.py#L183)); the start rule files held by T6.10 are not changed | Three more classes, with no unit tests of their own yet (follow-up) |
| The base classes, asked for each ticket | No new class, always the current state | Lost: the review counted about 1,000 Git processes in sequence on a 500-ticket roadmap, against the 1 second of NFR-PERF-06 |
| Cache inside the base classes of the start rule | Every caller would gain | Changes files another ticket holds, and the start command may need the current state (read from the diff) |

**Trade-off:** a run of the board is one snapshot.

**Revisit when:** another caller needs the same reuse, or the board becomes a screen that stays open.

## <a id="d3"></a>📜 D3: What the state and link readers return

**Chosen:** The Pydantic models BoardStates and LinkReading · **Where:** [`src/hscaffold/model/module/board/view/state/state.py:18`](../../../src/hscaffold/model/module/board/view/state/state.py#L18) and [`src/hscaffold/model/module/board/view/link/reading/reading.py:19`](../../../src/hscaffold/model/module/board/view/link/reading/reading.py#L19) · **Source:** the person's plan change (tasks K20 to K24), recorded in [PROGRESS.md](PROGRESS.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Result models | Validated, frozen, duplicates refused, no public method hands back a dictionary; asked for by the person | More models, exceptions and tests to keep; `state_of` and `link_of` scan a list |
| Dictionaries | Constant-time lookup and no new file | Lost: the person asked for models |

**Trade-off:** more code for checked data between the readers and the builder.

**Revisit when:** the roadmap grows far past 500 tickets (see D8).

## <a id="d4"></a>📜 D4: Where the columns come from

**Chosen:** The cache when a tool is configured, else the files; the tool only with `--sync` · **Where:** [`src/hscaffold/module/board/view/view.py:260-269`](../../../src/hscaffold/module/board/view/view.py#L260-L269) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Cache, then files, tool on request | Meets NFR-PERF-06 (no tool call without `--sync`); the header gives the age; with no tool the cache is ignored (BR-F6-06) | A column moved on the tool is not seen until a sync |
| Read the tool on every run | Always current | Lost: the screen would wait for the network, against NFR-PERF-06, and UC-F6-03 makes the read an option |

**Trade-off:** freshness for speed, with the age shown.

**Revisit when:** the tool can be read within the time budget.

## <a id="d5"></a>📜 D5: How `hscaffold board` with no subcommand runs

**Chosen:** A Typer group callback that calls `BoardView.entry` · **Where:** [`src/hscaffold/command/board/board.py:69-70`](../../../src/hscaffold/command/board/board.py#L69-L70) and [`src/hscaffold/module/board/view/view.py:204-226`](../../../src/hscaffold/module/board/view/view.py#L204-L226) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Group callback | The command typed is the one of UC-F6-03; the branch on the subcommand sits in the module, since a command class holds no logic ([`src/hscaffold/module/board/view/view.py:221-223`](../../../src/hscaffold/module/board/view/view.py#L221-L223)) | The group no longer shows its help when called alone |
| `hscaffold board show` | No branch at all, the group unchanged | Lost: the use case types `hscaffold board` |

**Trade-off:** one method shaped for its caller, to follow the specification and AGENT.md.

**Revisit when:** the use case changes the command's name.

## <a id="d6"></a>📜 D6: Where the command file lives

**Chosen:** [`src/hscaffold/command/board/show/show.py`](../../../src/hscaffold/command/board/show/show.py) · **Where:** [`src/hscaffold/command/board/show/show.py:15`](../../../src/hscaffold/command/board/show/show.py#L15) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Sub-folder `show` | The board command folder already holds five Python files, the limit of AGENT.md | The path differs from the roadmap row |
| Beside the other commands | Matches the roadmap row word for word | Lost: a sixth file fails the `files-per-folder` convention test |

**Trade-off:** the rule over the row's exact path.

**Revisit when:** the board commands are split into sub-folders.

## <a id="d7"></a>📜 D7: How pull requests are looked up

**Chosen:** One branch after another, stopping at the first failure · **Where:** [`src/hscaffold/module/board/view/link/link.py:178-198`](../../../src/hscaffold/module/board/view/link/link.py#L178-L198) · **Source:** read from the diff; alternative named in review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ In sequence | One flag is enough to stop calling a host that is down; only tickets with a local branch are looked up ([`src/hscaffold/module/board/view/link/link.py:179-182`](../../../src/hscaffold/module/board/view/link/link.py#L179-L182)) | Slow with many live branches; no measurement was made |
| `asyncio.gather` | The wait is close to the slowest lookup | Needs a shared failure flag, and calls already started cannot be skipped. Why it was not taken up is not recorded: an open point |

**Trade-off:** speed with many branches for a simple stop rule.

**Revisit when:** the screen waits noticeably on a real project.

## <a id="d8"></a>📜 D8: How a ticket's state, link and claim are found

**Chosen:** A linear scan of each list · **Where:** [`src/hscaffold/model/module/board/view/state/state.py:78`](../../../src/hscaffold/model/module/board/view/state/state.py#L78), [`src/hscaffold/model/module/board/view/link/reading/reading.py:102`](../../../src/hscaffold/model/module/board/view/link/reading/reading.py#L102) and [`src/hscaffold/module/board/view/screen/screen.py:54-61`](../../../src/hscaffold/module/board/view/screen/screen.py#L54-L61) · **Source:** read from the diff; alternative named in review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Scan | The models hold one list and nothing to keep in step | Quadratic; the review judged it acceptable at 500 tickets, with no timing measured |
| A private index (cached property or a dictionary in the builder) | Removes the quadratic cost | More code for a cost not shown to matter |

**Trade-off:** simplicity over speed at large sizes.

**Revisit when:** a measurement shows the builder near the budget of NFR-PERF-06.

## <a id="d9"></a>📜 D9: How the age of the cached data is found

**Chosen:** The modification time of the cache file · **Where:** [`src/hscaffold/module/board/view/view.py:123-140`](../../../src/hscaffold/module/board/view/view.py#L123-L140) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ File modification time | No change to the cache model or to what writes it | Tied to the file system |
| A field in the board cache | The age travels with the data | Changes the cache model shared with the card moves. Note that any write of the file, not only a sync, renews the age (read from the diff) |

**Trade-off:** exactness of the age for no format change.

**Revisit when:** a write other than a sync makes the age misleading.

## <a id="d10"></a>📜 D10: What an unreadable pull request cell says

**Chosen:** The words `PR unknown` · **Where:** [`src/hscaffold/core/terminal/output/view/board/board.py:88`](../../../src/hscaffold/core/terminal/output/view/board/board.py#L88) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Words | UC-F6-03 says "unknown", and the plain form says it in words | Longer than one character |
| `?` | As S-F6-01 draws it | Less clear in plain output |

**Trade-off:** the use case over the mock-up.

**Revisit when:** the two pages are made to agree on `?`.

## <a id="d11"></a>📜 D11: What an unknown `--phase` does

**Chosen:** A refusal line and the usage exit code 2 · **Where:** [`src/hscaffold/module/board/view/view.py:277-280`](../../../src/hscaffold/module/board/view/view.py#L277-L280) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse | A mistyped phase is noticed | The specifications do not say what it does |
| Empty screen, exit 0 | Never fails a script | A typing mistake looks like an empty roadmap |

**Trade-off:** strictness, as the most conservative reading.

**Revisit when:** a specification states the behaviour.

## <a id="d12"></a>📜 D12: Annotation of the test helper's ticket graph

**Chosen:** `Dict[str, Dict[str, Dict[str, List[str]]]]` · **Where:** [`tests/module/board/view/view/helpers.py:99`](../../../tests/module/board/view/view/helpers.py#L99) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Nested annotation | Precise, no `Any` or `object`, no change of behaviour; mypy asked for an annotation | Verbose |
| No local variable | Shorter | The line that writes the file becomes denser |
| A JSON value type alias | Short annotation | Less precise than the shape the helper builds |

**Trade-off:** length for precision.

**Revisit when:** the graph shape is needed in several helpers.

## 🧐 Assumptions behind the choices

- The board's advice judges Ready tickets without the team condition of the start rule. This is the conservative reading of UC-F6-03 (nothing is changed anywhere) and NFR-PERF-06 (no tool call without `--sync`). The full team judgement stays with the start command: supports [D1](#d1).
- One run of the board reads the merged and finished tickets, the Git common folder and the machine figures once, and does not see changes made during that run. A board run is a single snapshot, so this is acceptable: supports [D2](#d2).
