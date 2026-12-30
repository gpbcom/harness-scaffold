# 🎫 T9.51: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md)
## ⛓️ Constraints

- A project that sets none of the new keys behaves as today, and earlier tests pass unchanged ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), criterion 9 of [TICKET.md](TICKET.md)).
- CI runs stand-in agents only, and paid runs are the maintainer's ([D42](../../specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md)).
- The suite holds three to five tickets and compares with the spread of the runs ([REQ-T11-07](../../specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md)).
- YAML lives only in the engine's `conf/` folder, names are kebab-case, and a folder holds five Python files at most ([`AGENT.md`](../../../AGENT.md)).
- A fact the specifications do not give is a proposal, not a statement ([TKT-8](../../harness/rules/tkt-8.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the suite and its settings live | Test-side code, `replay` section of `app.yaml` | Engine module | Engine data read only by tests |
| [📜 D2](#d2) | Which tickets are frozen | Three, from the samples | Four or five | Narrow coverage |
| [📜 D3](#d3) | What a paid run compares with | A fresh run of the current engine | The stored baseline | Stored file is a record only |
| [📜 D4](#d4) | Format of the baseline | Small JSON file, shipped `pending` | No file until the first run | A proposed format |
| [📜 D5](#d5) | What counts as worse | Changed median outside current range | Compare bounds | Few runs give a rough range |
| [📜 D6](#d6) | Which measures flag | Done check and findings | Every measure | Cost regressions not flagged |
| [📜 D7](#d7) | The plain session | One `opus` call per step | Read the tier from the catalogue | Model named twice |
| [📜 D8](#d8) | When an addition pays | Cost ceiling per extra finding | None named | Ceiling is a proposal |
| [📜 D9](#d9) | Source of rounds, findings and verdict | The engine's records | A format of the suite's own | Tied to the engine's models |
| [📜 D10](#d10) | How a start is pinned | Git tree id | Commit hash | History not pinned |
| [📜 D11](#d11) | Commits of a start | Two commits | One or an amend | Longer history |
| [📜 D12](#d12) | Committing the frozen files | Own `_commit` | Call the sample's private one | Duplicated lines |
| [📜 D13](#d13) | Where step kinds are checked | In `check()` | In `steps()` | Accessor is lenient |
| [📜 D14](#d14) | Roadmap files of a ticket | Beside the ticket | Under `start/` | Outside the start tree |
| [📜 D15](#d15) | Running `init` on the new sample | Move all aside, copy back | Move one file, or `upgrade` | More steps |
| [📜 D16](#d16) | The `find` placeholder | Doubled braces | A shell command | Less readable |
| [📜 D17](#d17) | How many `ticket run` steps | One | Three | Coarser measures |
| [📜 D18](#d18) | The done check command | `env -C` with pytest | A Python wrapper | Needs GNU `env` |
| [📜 D19](#d19) | Making the frozen plans | The engine's `TicketPlanFile` | By hand | Regenerate if format changes |
| [📜 D20](#d20) | Hidden tests | Copies of the samples' | Add a limit test | Limit unchecked |
| [📜 D21](#d21) | No review record | Zero and zero | A stand-in record | Missing looks clean |
| [📜 D22](#d22) | Step runner | One per ticket | A second for the check | Two lists to keep apart |
| [📜 D23](#d23) | A repeated pair | Refuse | Keep one | Caller filters first |
| [📜 D24](#d24) | Direction type | `str` | A `StrEnum` | Late refusal |
| [📜 D25](#d25) | What keeps a smaller tier | No worse measure | Flag measures only | Strict |
| [📜 D26](#d26) | How additions read medians | Own helper | Use `compare()` | No duplicate check in `gain` |
| [📜 D27](#d27) | Validating the baseline | `TypeAdapter` | Key check only | Lax coercion |
| [📜 D28](#d28) | Writing the replay page | Delegate `write`, repeat the row helper | A shared base | Duplicated helper |
| [📜 D29](#d29) | Number format | Four decimals | `str` or `:g` | Trailing zeros |
| [📜 D30](#d30) | The plain-session section | Only with verdicts | Second heading tuple | Depends on `## Gaps` |
| [📜 D31](#d31) | Unknown direction with missing values | Refuse first | Return `None` first | Repeated check |
| [📜 D32](#d32) | Layout of the plain-session plan | Written in full | YAML anchors | Repetitive |
| [📜 D33](#d33) | Checking measure names | One helper | Repeat it | Message names the key |
| [📜 D34](#d34) | Accessor table test | `methodcaller` | `getattr` or lambdas | Unchecked names |
| [📜 D35](#d35) | Bad catalogue values | Written `app.yaml` | Stand-in object | Keys kept in step |
| [📜 D36](#d36) | Frozen folders in tests | Written in `tmp_path` | Copy a shipped one | A small writer |
| [📜 D37](#d37) | Suite refusal cases | Copy the reading ticket | A second writer | Depends on it |
| [📜 D38](#d38) | Testing the `GIT_*` exclusion | `GIT_DIR` only | A real outer repository | One variable |
| [📜 D39](#d39) | Stand-in engine | Standard-library script | Import the models | Drift checked by a test |
| [📜 D40](#d40) | Missing record case | Steps without a run | A skip flag | Not an engine run |
| [📜 D41](#d41) | Time excludes the check | A 1 s check | A `true` check | One second |
| [📜 D42](#d42) | Fixtures of the run tests | Built on `new` | Shipped tickets | Shipped ones elsewhere |
| [📜 D43](#d43) | Typing inline literals | Annotate | Widen or ignore | Repeat for new cases |
| [📜 D44](#d44) | Testing `flagged()` | Hand-built deltas | Through `compare()` | Link tested apart |
| [📜 D45](#d45) | Edge spreads | Wide bounds | Same bounds | Less realistic |
| [📜 D46](#d46) | Directions in trial tests | Written per class | Catalogue or helper | Written twice |
| [📜 D47](#d47) | Spread values in addition tests | Exact binary | `approx` | Less realistic |
| [📜 D48](#d48) | Unpinned error messages | Any non-empty | Match words | Weak assertion |
| [📜 D49](#d49) | Testing page cells | Parse floats | Exact strings | Format not pinned |
| [📜 D50](#d50) | Testing the JSON layout | Dump again | Literal document | Assumes defaults |
| [📜 D51](#d51) | Proving no install | Plan commands and output | Inspect copied files | Relies on stand-in output |
| [📜 D52](#d52) | Stand-in fixture set-up | Repeated | Import or share | Duplication |
| [📜 D53](#d53) | Mechanics fixture | One per class | One per variant | One failure errors all |
| [📜 D54](#d54) | Equal trial case | Same spreads twice | Second run | No variation |
| [📜 D55](#d55) | Cost of the paid run | Usage log | Sum the measures | May exceed them |
| [📜 D56](#d56) | Replay README acceptance | File level | Test names | Less detail |
| [📜 D57](#d57) | Proposed items | Labelled as proposals | Stated as facts | Longer text |
| [📜 D58](#d58) | Claim check on a README | Reword | Exempt | Less punchy |
| [📜 D59](#d59) | Replay diagram | Show real flow | Keep or drop the edge | No baseline input |
| [📜 D60](#d60) | Names in the README | Real class names | Generic wording | Rename makes it stale |
| [📜 D61](#d61) | Benchmark acceptance rows | Reuse tests | A second table | Shared tests |
| [📜 D62](#d62) | Where the verdict is described | A paragraph | A sub-heading | Short |
| [📜 D63](#d63) | Text on the kept baseline | Describe real behaviour | Change the code | Original claim dropped |
| [📜 D64](#d64) | The `conf` README | One table row | A paragraph | Dense cell |
| [📜 D65](#d65) | Other mentions there | Overview and tree too | Table only | Two more lines |

## <a id="d1"></a>📜 D1: Where the suite and its settings live

**Chosen:** test-side code with its data in `app.yaml` · **Where:** [`src/hscaffold/conf/app.yaml:8298`](../../../src/hscaffold/conf/app.yaml#L8298) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Tests plus a `replay` section | No engine module changes, as D47 wants; data stays in `conf/` | The engine ships data only tests read |
| An engine module | Could run without the test tree | Changes the engine, which the ticket does not ask for |

**Trade-off:** shipped configuration carries test settings, so that data stays where the data rules allow it.

**Revisit when:** a command of the engine must run the suite.

## <a id="d2"></a>📜 D2: Which reference tickets are frozen

**Chosen:** `reading`, `archive`, `monthly` · **Where:** [`src/hscaffold/conf/app.yaml:8299`](../../../src/hscaffold/conf/app.yaml#L8299) · **Source:** plan (approved)

| Option | For | Against |
| --- | --- | --- |
| ✅ Three tickets from the two samples | The lowest count REQ-T11-07 allows; both a new and an existing sample | Little variety |
| Four or five tickets | More evidence per change | Each adds paid runs and frozen files |

**Trade-off:** breadth for cost.

**Revisit when:** the maintainer confirms the Proposed items of REQ-T11-07, or a change slips past the three.

## <a id="d3"></a>📜 D3: What a paid run compares the changed engine with

**Chosen:** a fresh run of the current engine · **Where:** [`tests/e2e/replay/test_paid.py:71-89`](../../../tests/e2e/replay/test_paid.py#L71-L89) · **Source:** read from the diff, review

| Option | For | Against |
| --- | --- | --- |
| ✅ Fresh current run | Both sides run with the same tool and models at the same time | Pays for the current engine each run; the stored file is never read |
| Read `baseline.json` | Meets "compared with the last recorded baseline" directly | The shipped file is `pending`, with no spread |

**Trade-off:** the recorded baseline is only a record. This is the first follow-up in [EXPLAIN.md](EXPLAIN.md).

**Revisit when:** a `full` baseline exists.

## <a id="d4"></a>📜 D4: The format of the baseline file

**Chosen:** JSON with `release`, `mode`, `cost-usd`, `spreads`, shipped as `pending` · **Where:** [`tests/e2e/replay/baseline/baseline.py:31-32`](../../../tests/e2e/replay/baseline/baseline.py#L31-L32), [`docs/head-to-head/baseline.json`](../../../docs/head-to-head/baseline.json) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ JSON with a `pending` file | Kebab-case keys as D38 wants; its mode says nothing was measured | The specifications state no format |
| No file until the first paid run | Nothing placeholder is committed | A reader of the release cannot see that none exists |

**Trade-off:** a proposed format that the maintainer may change.

**Revisit when:** the specifications state a format.

## <a id="d5"></a>📜 D5: What counts as worse beyond the spread

**Chosen:** the changed median outside the current low to high range · **Where:** [`tests/e2e/replay/comparison/comparison.py:59`](../../../tests/e2e/replay/comparison/comparison.py#L59) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Median against the current range, head-to-head's spread | Reuses `RunSummary`, the most conservative reading | With `runs: 2` the range rests on two values |
| Compare the changed low or high | Stricter or looser at will | Not how the plan reads the spread |

**Trade-off:** a simple rule over a statistical test.

**Revisit when:** flags prove noisy in paid runs, or the number of runs rises.

## <a id="d6"></a>📜 D6: Which measures flag a change

**Chosen:** `done-passed` and `review-findings` · **Where:** [`src/hscaffold/conf/app.yaml:8304`](../../../src/hscaffold/conf/app.yaml#L8304) · **Source:** plan, from criterion 3

| Option | For | Against |
| --- | --- | --- |
| ✅ Done check and findings | What criterion 3 names | A dearer or slower change passes unflagged |
| Every measure | Catches cost and time | `time-s` varies between runs, and the criterion does not ask it |

**Trade-off:** cost, time and tokens are shown on the page but do not flag.

**Revisit when:** the requirement adds a measure.

## <a id="d7"></a>📜 D7: How the plain session runs

**Chosen:** one `claude` call per step, `--model opus`, no set-up · **Where:** [`tests/e2e/benchmark/contender/plain-session.yaml:35`](../../../tests/e2e/benchmark/contender/plain-session.yaml#L35) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Model fixed in the contender file | Reads like the other contender files; `opus` is the catalogue's strong tier | The model is named apart from the catalogue |
| Resolve the tier from the catalogue | One source for the tier | Contender files hold literal commands |

**Trade-off:** a catalogue change to the strong tier needs this file edited. The step instructions await the maintainer.

**Revisit when:** the strong tier of the catalogue changes.

## <a id="d8"></a>📜 D8: When a lens or a higher `max-agents` finds more than it costs

**Chosen:** more findings, no done check worse, extra cost at most extra findings times 1.0 USD · **Where:** [`tests/e2e/replay/trial/addition.py:95-112`](../../../tests/e2e/replay/trial/addition.py#L95-L112) · **Source:** plan (proposal)

| Option | For | Against |
| --- | --- | --- |
| ✅ A ceiling per extra finding | A rule a test can apply; the ceiling is data | 1.0 USD is not measured |
| No rule, the maintainer reads the page | Nothing invented | Criterion 6 asks that it enter only when it pays |

**Trade-off:** all findings count alike, blocking or follow-up.

**Revisit when:** paid runs give real costs per finding.

## <a id="d9"></a>📜 D9: Where rounds, findings and the verdict come from

**Chosen:** the engine's review and verdict records · **Where:** [`tests/e2e/replay/run/run.py:83-136`](../../../tests/e2e/replay/run/run.py#L83-L136) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `ReviewRecordFile` and `VerdictFile` | One verdict file, as REQ-T06-12 wants | The suite breaks if the models change |
| A format of the suite's own | Independent of the engine | A second definition of the same facts |

**Trade-off:** coupling to the engine's models.

**Revisit when:** the suite must judge an engine with another record format.

## <a id="d10"></a>📜 D10: How the start of a ticket is pinned

**Chosen:** the Git tree id, `start-tree` · **Where:** [`tests/e2e/replay/reference/ticket.py:231`](../../../tests/e2e/replay/reference/ticket.py#L231) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Tree id | Depends only on the files | Says nothing of the history |
| Commit hash | Pins the history too | It holds the time of the copy, so it cannot be frozen |

**Trade-off:** history is not pinned.

**Revisit when:** a ticket depends on history.

## <a id="d11"></a>📜 D11: The commits of a starting project

**Chosen:** the sample's commit, then a second for the frozen files · **Where:** [`tests/e2e/replay/reference/ticket.py:326`](../../../tests/e2e/replay/reference/ticket.py#L326) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Two commits | `SampleProject.copy` is unchanged | Two commits of history |
| One commit | Simpler history | Means rewriting `copy` |
| Amend the sample's commit | One commit | Rewrites what `copy` made |

**Trade-off:** a longer history, with the same head tree.

**Revisit when:** the history of the start matters to a run.

## <a id="d12"></a>📜 D12: Committing the frozen files

**Chosen:** `FrozenTicket`'s own `_commit` · **Where:** [`tests/e2e/replay/reference/ticket.py:179`](../../../tests/e2e/replay/reference/ticket.py#L179) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Own helper, same stripping and identity | No use of another class's private method | A few duplicated lines |
| Call `SampleProject._commit` | No duplication | Runs `git init` again with the sample's message |

**Trade-off:** duplication, against the rule that similar logic is written once.

**Revisit when:** a third class commits this way.

## <a id="d13"></a>📜 D13: Where step kinds and counts are checked

**Chosen:** `steps()` checks types, `check()` the values · **Where:** [`tests/e2e/replay/reference/ticket.py:286`](../../../tests/e2e/replay/reference/ticket.py#L286) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ In `check()` | The accessor stays a plain reader | `steps()` can return a command `check()` would refuse |
| In `steps()` | Never returns a bad command | Mixes reading and judging |

**Trade-off:** a lenient accessor. Every replay calls `check()` first.

**Revisit when:** a caller uses `steps()` without `check()`.

## <a id="d14"></a>📜 D14: Where a ticket's roadmap files sit

**Chosen:** `roadmap.md` and `ticket-graph.json` beside the ticket, installed by set-up steps · **Where:** [`tests/e2e/replay/reference/reading/ticket.yaml:13-14`](../../../tests/e2e/replay/reference/reading/ticket.yaml#L13-L14) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Beside the ticket | Passes the folder-name rules; `ticket run` finds its roadmap | `start-tree` does not cover them |
| Under `start/docs/` | Covered by the tree | The folder names would likely fail the folder-name test |
| Leave them out | Fewer files | The real run stops with `SETicketRoadmapUnreadable` |

**Trade-off:** two files are not pinned by the tree.

**Revisit when:** the roadmap files must be pinned.

## <a id="d15"></a>📜 D15: Running `init` on the new sample

**Chosen:** move everything but the Git folder aside, run `init`, copy it back · **Where:** [`tests/e2e/replay/reference/reading/ticket.yaml:7-12`](../../../tests/e2e/replay/reference/reading/ticket.yaml#L7-L12) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Move all aside | `init` runs as the contender runs it; frozen files win | More steps |
| Move only the brief | Mirrors the benchmark | `init` refuses a folder holding `docs/` or `src/` |
| Use `upgrade` | Fewer steps | Not how a new project is set up |

**Trade-off:** longer set-up.

**Revisit when:** `init` accepts a folder with documents.

## <a id="d16"></a>📜 D16: The `find` placeholder

**Chosen:** an empty pair of braces, written doubled · **Where:** [`tests/e2e/replay/reference/reading/ticket.yaml:8`](../../../tests/e2e/replay/reference/reading/ticket.yaml#L8) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Doubled braces | No shell; `format_map` would raise on a bare pair | Less readable |
| `sh -c` | Familiar | Adds a shell |
| One `mv` per entry | Explicit | Must list every entry |

**Trade-off:** readability.

**Revisit when:** `StepRunner` stops using `format_map`.

## <a id="d17"></a>📜 D17: The `ticket run` steps of a frozen ticket

**Chosen:** one step with one intervention · **Where:** [`tests/e2e/replay/reference/reading/ticket.yaml:15`](../../../tests/e2e/replay/reference/reading/ticket.yaml#L15) · **Source:** read from the diff (the interface's example)

| Option | For | Against |
| --- | --- | --- |
| ✅ One step | What the shipped descriptors hold | Build, review and merge are not measured apart |
| Three steps (build, review, merge) | Mirrors the benchmark plan | Up to three paid calls per ticket |

**Trade-off:** K11 first reported three steps, but the shipped files hold one. The reason for the change was not reported: open point.

**Revisit when:** the maintainer confirms the real-run commands.

## <a id="d18"></a>📜 D18: The done check command

**Chosen:** `env -C {acceptance}` with `PYTHONPATH` and `python3 -m pytest` · **Where:** [`tests/e2e/replay/reference/reading/ticket.yaml:17`](../../../tests/e2e/replay/reference/reading/ticket.yaml#L17) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `env -C` | Same working folder and path as `DefectCount`, no new module | Needs GNU `env`, `:` separator and the `python3` on `PATH` |
| `--rootdir` from the project | No `-C` | Working folder differs from `DefectCount`'s |
| A Python wrapper | Uses `sys.executable` | A new module |

**Trade-off:** tied to Linux tools.

**Revisit when:** the suite must run off Linux.

## <a id="d19"></a>📜 D19: How the frozen plans were written

**Chosen:** `TicketPlanFile.write()` then `approve()`, `quick` pack · **Where:** [`tests/e2e/replay/reference/reading/PLAN.md:1-5`](../../../tests/e2e/replay/reference/reading/PLAN.md#L1-L5) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ The engine's writer | Fingerprint and view match, so the approval gate accepts them | A rendering change makes them stale |
| By hand | No dependence on the writer | May not pass the gate |
| `default` pack with a reviewer | Covers review in the plan | Not chosen; no reason reported: open point |

**Trade-off:** regeneration when the plan format changes.

**Revisit when:** the plan format changes.

## <a id="d20"></a>📜 D20: The hidden tests

**Chosen:** verbatim copies of the samples' tests · **Where:** [`tests/e2e/replay/reference/reading/acceptance/test-reading.py.txt:1`](../../../tests/e2e/replay/reference/reading/acceptance/test-reading.py.txt#L1) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Copies | No behaviour invented | The 50-title limit is not checked |
| Add a limit test | Checks the limit | The 51st title's behaviour is not stated |

**Trade-off:** a weaker check for no invented rule.

**Revisit when:** the maintainer states the limit's behaviour.

## <a id="d21"></a>📜 D21: A missing or unusable review record

**Chosen:** no round and no finding · **Where:** [`tests/e2e/replay/run/run.py:127-128`](../../../tests/e2e/replay/run/run.py#L127-L128) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ `(0, 0)` | One line, no invented record | A broken run looks like a clean review |
| An empty stand-in record | One code path | Invents a review mode |

**Trade-off:** fewer findings could hide a lost record; `done-passed` still judges the run.

**Revisit when:** a run without a record must be told apart.

## <a id="d22"></a>📜 D22: Running the done check

**Chosen:** one `StepRunner` for steps and check · **Where:** [`tests/e2e/replay/run/run.py:155-157`](../../../tests/e2e/replay/run/run.py#L155-L157) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ One runner | Same placeholder values | The check stays out of the sums only because lists are separate |
| A second runner | Clear separation | Builds the same values twice |

**Trade-off:** a test guards the separation.

**Revisit when:** the runner keeps its own totals.

## <a id="d23"></a>📜 D23: A repeated sample and measure

**Chosen:** refuse · **Where:** [`tests/e2e/replay/comparison/comparison.py:38`](../../../tests/e2e/replay/comparison/comparison.py#L38) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse | No spread is dropped silently | A caller with several contenders must filter first |
| Keep the last | What a dictionary does | Drops data silently |
| Keep the first | Predictable | Also drops data |

**Trade-off:** more work for callers.

**Revisit when:** contenders must be compared together.

## <a id="d24"></a>📜 D24: The type of a direction

**Chosen:** `str`, matched in `worse` · **Where:** [`tests/e2e/replay/comparison/comparison.py:59`](../../../tests/e2e/replay/comparison/comparison.py#L59) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ `str` | Matches the pinned interface | Refused only when compared; [`AGENT.md`](../../../AGENT.md) asks for enums |
| A `StrEnum` | Refused when built | Changes the interface |
| Inline comparisons | Less code | `worse` would be a second copy |

**Trade-off:** late refusal. The catalogue also checks directions.

**Revisit when:** the interface is reopened.

## <a id="d25"></a>📜 D25: What keeps a smaller tier

**Chosen:** no delta is worse on any measure · **Where:** [`tests/e2e/replay/trial/tier.py:88`](../../../tests/e2e/replay/trial/tier.py#L88) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Every delta | "Within the spread of that baseline" | A noisy time can reject a good tier |
| `flagged()` | Ignores noise | Would keep a tier worse on tokens or time |

**Trade-off:** strictness.

**Revisit when:** paid trials are rejected on `time-s` alone.

## <a id="d26"></a>📜 D26: How `AdditionTrial` reads medians

**Chosen:** its own `_medians` helper · **Where:** [`tests/e2e/replay/trial/addition.py:47`](../../../tests/e2e/replay/trial/addition.py#L47) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Own helper | `gain()` needs only findings and cost | No duplicate-pair check there |
| Sum from `compare()` | Reuses checks | Depends on the measure list |
| Reuse `_indexed` | Reuses checks | Calls a private method |

**Trade-off:** `enters()` still calls `compare()`, which checks.

**Revisit when:** `gain()` gets a caller of its own.

## <a id="d27"></a>📜 D27: Validating the baseline file

**Chosen:** check four keys, then `TypeAdapter(BaselineRecord)` · **Where:** [`tests/e2e/replay/baseline/baseline.py:74-86`](../../../tests/e2e/replay/baseline/baseline.py#L74-L86) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ `TypeAdapter` | Refuses wrong types | Accepts `"3"` as a number |
| Keys only, then build spreads | Simple | Wrong values pass |
| A Pydantic model | Strict fields | The interface pins a `NamedTuple` |

**Trade-off:** lax coercion.

**Revisit when:** the file is written by hand or by another tool.

## <a id="d28"></a>📜 D28: Writing the replay page

**Chosen:** delegate `write` to `ResultPage`, repeat the row helper · **Where:** [`tests/e2e/replay/result/page.py:44`](../../../tests/e2e/replay/result/page.py#L44) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Delegate | No change to another task's file | The row helper exists twice |
| Subclass `ResultPage` | Inherits helpers | Other `render` signature and modes |
| A shared base | As [`AGENT.md`](../../../AGENT.md) asks for shared method names | Changes a file K15 did not own |

**Trade-off:** two classes share method names with no base.

**Revisit when:** a third page class appears.

## <a id="d29"></a>📜 D29: The number format

**Chosen:** four decimals · **Where:** [`tests/e2e/replay/result/page.py:64`](../../../tests/e2e/replay/result/page.py#L64) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ `.4f` | No scientific notation; matches cost | Token counts carry zeros |
| `str` or `:g` | Shorter | May switch notation |

**Trade-off:** noisier cells.

**Revisit when:** readers find the page hard to read.

## <a id="d30"></a>📜 D30: Adding the plain-session section

**Chosen:** insert it after Gaps only when verdicts are given · **Where:** [`tests/e2e/benchmark/page/page.py:215-219`](../../../tests/e2e/benchmark/page/page.py#L215-L219) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Insert | Page without verdicts is unchanged; one heading list | Position depends on the `## Gaps` name |
| A second tuple | Explicit order | Two lists to keep |
| Append inside Gaps | No new heading | Hides the verdicts |

**Trade-off:** a name dependency.

**Revisit when:** the headings are renamed.

## <a id="d31"></a>📜 D31: An unknown direction with missing values

**Chosen:** refuse before looking at values · **Where:** [`tests/e2e/benchmark/session/comparison.py:33`](../../../tests/e2e/benchmark/session/comparison.py#L33) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ `match` first | A bad catalogue is always reported | `None` check repeated in two branches |
| Missing values first | One check | Hides the bad direction |
| Operator mapping | Compact | [`AGENT.md`](../../../AGENT.md) asks `match` for enums, not here |

**Trade-off:** two repeated lines.

**Revisit when:** directions become an enum.

## <a id="d32"></a>📜 D32: The layout of the plain-session plan

**Chosen:** written in full for both samples · **Where:** [`tests/e2e/benchmark/contender/plain-session.yaml:1`](../../../tests/e2e/benchmark/contender/plain-session.yaml#L1) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ In full | Reads like the BMAD plan; samples change apart | Repetitive |
| Anchors and aliases | Shorter | Unlike the other plans |

**Trade-off:** length.

**Revisit when:** all plans move to shared commands.

## <a id="d33"></a>📜 D33: Checking measure names

**Chosen:** one `_measure_names` helper · **Where:** [`tests/e2e/replay/catalog/catalog.py:67`](../../../tests/e2e/replay/catalog/catalog.py#L67) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ One helper | Written once | Error names the YAML key |
| Repeat per method | Tailored wording | Duplicated |

**Trade-off:** wording.

**Revisit when:** the two lists need different rules.

## <a id="d34"></a>📜 D34: Calling accessors in a parametrised test

**Chosen:** `operator.methodcaller` · **Where:** [`tests/e2e/replay/catalog/test_catalog.py:54`](../../../tests/e2e/replay/catalog/test_catalog.py#L54) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ `methodcaller` | Compact, no `Any` | Method names are unchecked strings |
| `getattr` | Familiar | Same, and typing |
| Lambdas or one test each | Type-checked | Longer |

**Trade-off:** a typo shows only when the test runs.

**Revisit when:** accessors are renamed often.

## <a id="d35"></a>📜 D35: Feeding bad catalogue values

**Chosen:** a written `app.yaml` with a small section unlike the shipped one · **Where:** [`tests/e2e/replay/catalog/test_catalog.py:45`](../../../tests/e2e/replay/catalog/test_catalog.py#L45) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Written file | A reader returning constants fails | Keys must be kept in step |
| Copy the shipped one | Stays in step | Weaker against constants |
| Stand-in object | No files | Real things are preferred |

**Trade-off:** upkeep of key names.

**Revisit when:** the section gains many keys.

## <a id="d36"></a>📜 D36: Frozen folders in the ticket tests

**Chosen:** a complete folder written under `tmp_path` · **Where:** [`tests/e2e/replay/reference/test_ticket.py:38`](../../../tests/e2e/replay/reference/test_ticket.py#L38) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Written | Each missing piece is controlled | A small writer in the test |
| Copy a shipped ticket | No writer | Tied to frozen data |

**Trade-off:** writer upkeep.

**Revisit when:** the folder shape grows.

## <a id="d37"></a>📜 D37: Suite refusal cases

**Chosen:** copy the shipped reading ticket and rewrite its id · **Where:** [`tests/e2e/replay/reference/test_suite.py:18`](../../../tests/e2e/replay/reference/test_suite.py#L18) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Copy | No second writer, no extra file | Depends on the reading ticket |
| A second writer or a shared helper | Independent | Duplication or another file |

**Trade-off:** the dependency.

**Revisit when:** the reading ticket is replaced.

## <a id="d38"></a>📜 D38: Testing that `GIT_*` is left out

**Chosen:** set `GIT_DIR` to a folder that must stay absent · **Where:** [`tests/e2e/replay/reference/test_ticket.py:204`](../../../tests/e2e/replay/reference/test_ticket.py#L204) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ `GIT_DIR` | Cheap and direct | One variable only |
| A real outer repository | Closer to a hook | More set-up |
| Untested | No work | A caller's repository could be written |

**Trade-off:** partial coverage.

**Revisit when:** a hook failure involves another variable.

## <a id="d39"></a>📜 D39: The stand-in engine

**Chosen:** a generated standard-library script writing plain JSON · **Where:** [`tests/e2e/replay/run/stand_in_engine.py:66`](../../../tests/e2e/replay/run/stand_in_engine.py#L66) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Plain script | No dependency, like the stand-in agent | Could drift from the model; a test reads it back |
| Import `ReviewRecord` | No drift | The script needs the package |
| Environment variables | One fixed script | Hidden inputs |

**Trade-off:** a second writer of the format.

**Revisit when:** the record changes often.

## <a id="d40"></a>📜 D40: The missing record test

**Chosen:** a ticket with set-up steps only · **Where:** [`tests/e2e/replay/run/test_run.py:133`](../../../tests/e2e/replay/run/test_run.py#L133) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Set-up only | The stand-in keeps its pinned signature | Does not cover a run that writes no record |
| A flag to skip the record | Covers it | Changes the signature |
| A step deleting it | Covers absence | More frozen steps |

**Trade-off:** that case is uncovered.

**Revisit when:** the stand-in's signature is reopened.

## <a id="d41"></a>📜 D41: Testing that time leaves out the check

**Chosen:** a done check that sleeps 1 s · **Where:** [`tests/e2e/replay/run/test_run.py:154`](../../../tests/e2e/replay/run/test_run.py#L154) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Sleeping check | A sum that counts it fails clearly | One second of test time |
| A `true` check | Fast | May not tell them apart |

**Trade-off:** one second.

**Revisit when:** test time matters more.

## <a id="d42"></a>📜 D42: Data of the run tests

**Chosen:** frozen tickets built on the `new` sample · **Where:** [`tests/e2e/replay/run/test_run.py:53`](../../../tests/e2e/replay/run/test_run.py#L53) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Built in `tmp_path` | Independent of K11's data | Shipped tickets not replayed here |
| Run the shipped ones | Tests them | Waits on K11 |

**Trade-off:** narrower cases.

**Revisit when:** a shipped ticket breaks unnoticed.

## <a id="d43"></a>📜 D43: Typing inline literals

**Chosen:** annotate them as `JsonValue` dictionaries · **Where:** [`tests/e2e/replay/run/test_run.py:184`](../../../tests/e2e/replay/run/test_run.py#L184) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Annotate | No check suppressed, helper unchanged | New literals need it too |
| Widen with `Mapping` | No annotations | Changes the helper |
| `cast` or ignore | Quick | Hides checks |

**Trade-off:** a little noise.

**Revisit when:** many more cases are added.

## <a id="d44"></a>📜 D44: Testing `flagged()`

**Chosen:** hand-built deltas · **Where:** [`tests/e2e/replay/comparison/test_comparison.py:44`](../../../tests/e2e/replay/comparison/test_comparison.py#L44) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Hand-built | A fault in `compare()` cannot hide the rule | The link needs its own test |
| Through `compare()` | End to end | Two faults can cancel |

**Trade-off:** one extra test.

**Revisit when:** `flagged()` uses more than the delta.

## <a id="d45"></a>📜 D45: Edge spreads of `worse()`

**Chosen:** a changed spread from 0 to 30 · **Where:** [`tests/e2e/replay/comparison/test_comparison.py:174`](../../../tests/e2e/replay/comparison/test_comparison.py#L174) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Wide bounds | Code comparing low or high fails | Unrealistic values |
| Same bounds as current | Realistic | Misses that fault |

**Trade-off:** realism.

**Revisit when:** the rule changes.

## <a id="d46"></a>📜 D46: Directions in the trial tests

**Chosen:** a `ClassVar` in each test class · **Where:** [`tests/e2e/replay/trial/test_tier.py:15`](../../../tests/e2e/replay/trial/test_tier.py#L15) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Per class | Independent of the catalogue task | Written twice |
| Read `ReplayCatalog` | One source | Depends on another task |
| A shared helper | Once | A third file |

**Trade-off:** duplication.

**Revisit when:** a third trial test appears.

## <a id="d47"></a>📜 D47: Values of addition tests

**Chosen:** values exact in binary floating point · **Where:** [`tests/e2e/replay/trial/test_addition.py:26`](../../../tests/e2e/replay/trial/test_addition.py#L26) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Exact values | The edge at the ceiling is exact | Less realistic |
| `pytest.approx` | Any values | Blurs the edge |

**Trade-off:** realism.

**Revisit when:** costs are rounded in code.

## <a id="d48"></a>📜 D48: Refusals with unpinned messages

**Chosen:** `match=r"\S"` · **Where:** [`tests/e2e/replay/trial/test_tier.py:70`](../../../tests/e2e/replay/trial/test_tier.py#L70), [`tests/e2e/replay/baseline/test_baseline.py:112`](../../../tests/e2e/replay/baseline/test_baseline.py#L112) · **Source:** K05, K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Any non-empty | No invented wording; follows the benchmark tests | Cannot tell one `ValueError` from another |
| Match words | Precise | Pins unstated text |
| `noqa: PT011` | No pattern | Suppresses the lint rule |

**Trade-off:** a weak assertion.

**Revisit when:** these become named exceptions.

## <a id="d49"></a>📜 D49: Testing spread cells

**Chosen:** parse them into floats · **Where:** [`tests/e2e/replay/result/test_page.py:55`](../../../tests/e2e/replay/result/test_page.py#L55) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Parse | Checks median, low and high without pinning a format | An odd but parseable format passes |
| Exact strings | Strict | Pins what the interface left open |
| Median present | Simple | Checks little |

**Trade-off:** format unchecked.

**Revisit when:** the format is specified.

## <a id="d50"></a>📜 D50: Testing the JSON layout

**Chosen:** dump the loaded data again and compare text · **Where:** [`tests/e2e/replay/baseline/test_baseline.py:66`](../../../tests/e2e/replay/baseline/test_baseline.py#L66) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Dump again | Short, independent of key order | Assumes standard `json` defaults |
| Literal document | Explicit | Longer, pins order |

**Trade-off:** the assumption, which the brief asks for.

**Revisit when:** the writer changes library.

## <a id="d51"></a>📜 D51: Showing the plain session installs no engine

**Chosen:** its steps equal its plan's commands and install prints the stand-in's answer · **Where:** [`tests/e2e/benchmark/session/test_stand_in.py:114`](../../../tests/e2e/benchmark/session/test_stand_in.py#L114) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Commands and output | Plan arguments checked in [`tests/e2e/benchmark/contender/test_plain.py`](../../../tests/e2e/benchmark/contender/test_plain.py) | Relies on fixed output |
| Arguments for `{engine}` only | Simple | Says nothing of the run |
| Check copied files | Looks at the project | The stand-in writes none |

**Trade-off:** reliance on the stand-in.

**Revisit when:** the stand-in writes files.

## <a id="d52"></a>📜 D52: The stand-in fixture

**Chosen:** repeat the run test's set-up · **Where:** [`tests/e2e/benchmark/session/test_stand_in.py:57`](../../../tests/e2e/benchmark/session/test_stand_in.py#L57) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Repeat | No change outside the brief | Duplication |
| Import the test class | Reuse | pytest would collect it twice |
| A helpers module | Once | Changes an existing test |

**Trade-off:** duplication.

**Revisit when:** a third copy is needed.

## <a id="d53"></a>📜 D53: The mechanics fixture

**Chosen:** one class fixture runs all variants once · **Where:** [`tests/e2e/replay/test_mechanics.py:63`](../../../tests/e2e/replay/test_mechanics.py#L63) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ One fixture | Replays run only once | One failure errors every test |
| Fixture per variant | Isolated failures | More fixtures |
| Run in each test | Fully isolated | Repeats the replays |

**Trade-off:** coarse failures.

**Revisit when:** failures are hard to locate.

## <a id="d54"></a>📜 D54: A trial equal to the baseline

**Chosen:** pass the same current spreads twice · **Where:** [`tests/e2e/replay/test_mechanics.py:162`](../../../tests/e2e/replay/test_mechanics.py#L162) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Same spreads | Deterministic | No run-to-run variation here |
| The second current run | Realistic | `time-s` varies and `kept()` judges every measure |

**Trade-off:** variation is covered only by the flag test.

**Revisit when:** `kept()` ignores time.

## <a id="d55"></a>📜 D55: The cost of the paid run

**Chosen:** each run's usage log, both variants · **Where:** [`tests/e2e/replay/test_paid.py:81-84`](../../../tests/e2e/replay/test_paid.py#L81-L84) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Usage log | What the maintainer spent | May exceed the `cost-usd` sum |
| Current variant only | Simple | Under-reports |
| Sum the measures | Matches the table | Misses other spending |

**Trade-off:** two figures may differ.

**Revisit when:** the page must break cost down.

## <a id="d56"></a>📜 D56: The replay README's acceptance table

**Chosen:** criteria mapped to test files · **Where:** [`tests/e2e/replay/README.md:155`](../../../tests/e2e/replay/README.md#L155) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ File level | Less to go stale | Less detail |
| Every test name | Precise, as the benchmark README does | Goes stale |

**Trade-off:** detail.

**Revisit when:** readers need the test names.

## <a id="d57"></a>📜 D57: Proposed items in the README

**Chosen:** labelled as proposals awaiting confirmation · **Where:** [`tests/e2e/replay/README.md:93`](../../../tests/e2e/replay/README.md#L93) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Labelled | Respects TKT-8 and the requirement's status | Longer |
| Settled facts | Shorter | Would state what nobody confirmed |

**Trade-off:** length.

**Revisit when:** the owner confirms REQ-T11-07.

## <a id="d58"></a>📜 D58: A sentence the claim check refused

**Chosen:** "which of the two scores higher" · **Where:** [`tests/e2e/replay/README.md:83-85`](../../../tests/e2e/replay/README.md#L83-L85) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Reword | The check stays strict | Less punchy |
| Exempt the README | Keeps wording | Weakens the check |
| Change the check | Keeps wording | Changes tests |

**Trade-off:** style.

**Revisit when:** the claim check's rule changes.

## <a id="d59"></a>📜 D59: The replay diagram

**Chosen:** `test_paid.py` writes the baseline on its own · **Where:** [`tests/e2e/replay/README.md:107`](../../../tests/e2e/replay/README.md#L107) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Real data flow | True to the code | Baseline feeds no comparison |
| Keep a reworded edge | Shows intent | Shows a flow that does not exist |
| Remove the node | Simpler | Hides the file |

**Trade-off:** none beyond D3.

**Revisit when:** D3 changes.

## <a id="d60"></a>📜 D60: Naming classes in the README

**Chosen:** the classes the code uses · **Where:** [`tests/e2e/replay/README.md:129`](../../../tests/e2e/replay/README.md#L129) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Class names | Checkable against the code | A rename makes it stale |
| Generic wording | Stable | Hard to check |

**Trade-off:** upkeep.

**Revisit when:** the classes are renamed.

## <a id="d61"></a>📜 D61: The benchmark README's new criteria

**Chosen:** rows 11 and 12 point at existing new tests, in one table · **Where:** [`tests/e2e/benchmark/README.md:153`](../../../tests/e2e/benchmark/README.md#L153) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ One table | Matches the ten-row layout | Rows share tests |
| Fold criterion 8 into one row | Shorter | Mixes criteria |
| A separate table | Splits the two requirements | A second layout |

**Trade-off:** shared tests.

**Revisit when:** the table grows unwieldy.

## <a id="d62"></a>📜 D62: Describing the verdict against a plain session

**Chosen:** a paragraph and a diagram edge · **Where:** [`tests/e2e/benchmark/README.md:92`](../../../tests/e2e/benchmark/README.md#L92) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Paragraph | Fits the one-diagram shape | Brief |
| Sub-heading with a diagram | More detail | A second diagram |
| Business logic only | Short | Mechanism unexplained |

**Trade-off:** depth.

**Revisit when:** the comparison gains rules.

## <a id="d63"></a>📜 D63: What the kept baseline is said to do

**Chosen:** its own section describing the real behaviour · **Where:** [`docs/head-to-head/README.md:154-164`](../../../docs/head-to-head/README.md#L154-L164) · **Source:** K18, review

| Option | For | Against |
| --- | --- | --- |
| ✅ Describe the code | A documentation fix inside the owned file | Drops "compared with" |
| Make [`tests/e2e/replay/test_paid.py`](../../../tests/e2e/replay/test_paid.py) read the baseline | Makes the first claim true | Another task's code, and a new test |
| Only a line in Structure | Short | The file's meaning is unstated |

**Trade-off:** the gap with criterion 8's purpose stays a follow-up.

**Revisit when:** D3 changes.

## <a id="d64"></a>📜 D64: Documenting the `replay` section

**Chosen:** one table row, reworded in place · **Where:** [`src/hscaffold/conf/README.md:125`](../../../src/hscaffold/conf/README.md#L125) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ One row | Table stays complete | A dense cell |
| A paragraph or sub-section | Readable | Splits the tables that follow |
| Drop `baseline-tier` | Shorter | A key undocumented |

**Trade-off:** readability.

**Revisit when:** the section gains keys.

## <a id="d65"></a>📜 D65: Other mentions of the section

**Chosen:** Overview bullet and Structure comment too · **Where:** [`src/hscaffold/conf/README.md:39`](../../../src/hscaffold/conf/README.md#L39), [`src/hscaffold/conf/README.md:542`](../../../src/hscaffold/conf/README.md#L542) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ All three places | Consistent for the reader | Two more edited lines |
| Table only | Smaller change | Overview and tree out of date |

**Trade-off:** two lines.

**Revisit when:** the README stops listing consumers.

## 🧐 Assumptions behind the choices

None.
