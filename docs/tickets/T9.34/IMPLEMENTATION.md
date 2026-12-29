# 🎫 T9.34: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The nine acceptance criteria, among them the verdict rule of BR-F6-09 and every isolation control of a release run ([TICKET.md](TICKET.md)).
- A fleet that is not set up gives no passing verdict ([BR-F6-09](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md), [D60](../../specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md)).
- A run cannot start with fewer isolation controls ([BR-F8-04](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md)), and verdicts come from deterministic scripts ([BR-F8-02](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md)).
- The same behaviour on Windows, macOS and Linux ([platforms](../../specs/05-non-functional/platforms.md#statement)), with no difference between two runs of the same input and no call without a time limit ([reliability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)).
- A runnable is an `AsyncRunnable` built by a factory, models never log, no public method returns a dictionary, five Python files per folder at most, and one class reads and writes each entity ([`AGENT.md`](../../../AGENT.md)).
- The existing runner, scenario store, bug ledger and verdict store had to be reused ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the fleet plays a commit | The existing `IsolatedRun` | A lighter runner for commits | The cost of a full isolated run for each fix |
| [📜 D2](#d2) | Who calls the run | An operation, no command | A new command line | Nothing a person can start yet |
| [📜 D3](#d3) | Shape of the setting | List of arguments, no shell | A shell string | No pipes or variables in the value |
| [📜 D4](#d4) | How the command talks back | One JSON line, commit as argument and variable | A file or separate lines | The command must write that line |
| [📜 D5](#d5) | Life and time limits of the environment | Process lives until `close`, 600 s and 30 s | A separate stop command | Grandchildren are not stopped |
| [📜 D6](#d6) | Release name of a commit run | `commit-` and 12 characters | A new run key field | A release field that names no release |
| [📜 D7](#d7) | Which scenarios play | Delivered ones plus those citing the ticket's IDs | Every current scenario | A scenario that cites none is left out |
| [📜 D8](#d8) | What counts as a new finding | Bug ledger by run ID, no baseline means all new | Compare verdict files | Every finding is new with no baseline |
| [📜 D9](#d9) | Degraded runs | Never pass | Treat like any run | A fix waits for a clean run |
| [📜 D10](#d10) | Failures of set up and environment | Verdicts that never pass | Exceptions | The cause is only in the logs |
| [📜 D11](#d11) | How scenarios reach the fleet | Trailing container arguments | A file in the run folder | The container command must accept them |
| [📜 D12](#d12) | When the verdict file is read | Only for a completed run | Whatever the status | One rule the brief did not pin |
| [📜 D13](#d13) | Error boundary of the isolated run | Construction inside the guard | Guard only `execute` | `isolated` stays `None` on refusal |
| [📜 D14](#d14) | Shape of `run` | Two private helpers | One long method | Two more methods |
| [📜 D15](#d15) | Where the reason is chosen | Private `_reason`, one constructor | A model per branch | One more method |
| [📜 D16](#d16) | How the model checks status | `match` helper | A `ClassVar` mapping | The not-set-up rule is split |
| [📜 D17](#d17) | Fingerprints of a run | Set over `read_all`, errors not caught | Read the files itself | Every file read each call |
| [📜 D18](#d18) | Noticing the command's exit | Poll `returncode` every 0.1 s | `process.wait` | Small periodic wake-up |
| [📜 D19](#d19) | A line that is not the environment | Noise, counted, never logged | Fail at first invalid object | A malformed line is hard to diagnose |
| [📜 D20](#d20) | Stopping the command | Terminate, wait, kill | Kill at once, or process group | Started processes survive |
| [📜 D21](#d21) | Missing verdict file | Catch `FileNotFoundError` | Test before reading | A directory is reported as unreadable |
| [📜 D22](#d22) | How the verdict is read | `read_text` then validate | Text file class, or bytes | Uses `Path` directly |
| [📜 D23](#d23) | Deduplicating scenarios | Private dictionary by ID | List and set | None of note |
| [📜 D24](#d24) | Reading link labels | Regular expression, no nesting | Markdown parser | Nested brackets skipped |
| [📜 D25](#d25) | ID pattern | Reuse `SPEC_ID_PATTERN` plus hyphen | A stricter own pattern | One extra condition |
| [📜 D26](#d26) | Validating the command | One comprehension, one raise | Loop raising at the bad item | The item is not named |
| [📜 D27](#d27) | Example in the error message | `[make, environment]` | A Python example | Differs from the docs' example |
| [📜 D28](#d28) | READMEs: commit run | Flowchart and table | Sequence diagram | No call order |
| [📜 D29](#d29) | READMEs: models | Table and field bullets | One sub-section each | Validator detail left to code |
| [📜 D30](#d30) | READMEs: configuration | A subsection | New top-level section | A longer page part |
| [📜 D31](#d31) | Existing field-order test | Append `qa` | Loosen the assertion | Goes beyond the brief |
| [📜 D32](#d32) | Test of `qa: null` | Added | Only the four cases | One more test |
| [📜 D33](#d33) | Verdict test data | One `VALID` table | Full literals | Reader looks up the table |
| [📜 D34](#d34) | Refused pairs | Listed explicitly | Computed from a table | Longer test |
| [📜 D35](#d35) | Type of a test argument | `Optional[List[JsonValue]]` | Cast or ignore | Slightly broad |
| [📜 D36](#d36) | Bug report test data | Changed contract example | Full dictionary | Depends on the example |
| [📜 D37](#d37) | Unreadable ledger test | Added | Only listed cases | One more test |
| [📜 D38](#d38) | Detecting a running stand-in | Heartbeat file | `os.kill` probe | 0.5 s per check |
| [📜 D39](#d39) | Stand-in lifetime (process tests) | 60 s | Until terminated | Bound above any test |
| [📜 D40](#d40) | Extra process cases | Added four | Only listed cases | More child processes |
| [📜 D41](#d41) | Time limit case | 3.0 s | Sub-second | Slower test |
| [📜 D42](#d42) | Scenario test data | Contract example, written to disk | Hand-written YAML | Depends on the example |
| [📜 D43](#d43) | Testing `known_ids` | Refusal expected | Stand-in store | None of note |
| [📜 D44](#d44) | Container stand-in | Reuse the end-to-end one | A new one | Coupled to its variables |
| [📜 D45](#d45) | Checking the environment stopped | `exit_code` | `os.kill` or marker | Trusts the process object |
| [📜 D46](#d46) | Commit stand-in shape | Arguments, 120 s | Variables, no limit | Long runs would end early |
| [📜 D47](#d47) | Isolation error test | Failing network creation | Leave untested | One error subclass only |
| [📜 D48](#d48) | Verdict store refusals | One change each from a real dump | Only an empty object | More cases |
| [📜 D49](#d49) | Non-JSON cases | Empty and non UTF-8 too | Plain text only | Beyond the brief |
| [📜 D50](#d50) | Scenario error test | Full class list | Export list only | Three additions |
| [📜 D51](#d51) | Runner error test | Also `PLAIN_SUBCLASSES` | Export list only | Two extra lines |

## <a id="d1"></a>📜 D1: How the fleet plays a commit

**Chosen:** the existing `IsolatedRun` with the same runner settings · **Where:** [`src/hscaffold/module/qa/runner/commit/commit.py:172`](../../../src/hscaffold/module/qa/runner/commit/commit.py#L172) · **Source:** plan (K14)

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse `IsolatedRun` through `IsolatedRunFactory` | Every isolation control of a release run applies (BR-F8-04, criterion 9), and no second runner to maintain | A fix costs a full isolated run |
| A lighter run for commits | Faster | Would drop controls, which BR-F8-04 forbids |

**Trade-off:** run time for isolation, as the rule requires.

**Revisit when:** BR-F8-04 changes.

## <a id="d2"></a>📜 D2: Who calls the run

**Chosen:** `CommitRun` and its factory as an operation, with no command class · **Where:** [`src/hscaffold/module/qa/runner/commit/factory/factory.py:14`](../../../src/hscaffold/module/qa/runner/commit/factory/factory.py#L14) · **Source:** plan and [TICKET.md](TICKET.md) assumptions

| Option | For | Against |
| --- | --- | --- |
| ✅ Operation the comment fixer (T9.33) calls | The roadmap row names no command class, and nothing invented (TKT-8) | A person cannot start it from a terminal |
| A new command | Could be run by hand | Not asked by the ticket, and outside its paths |

**Trade-off:** no manual entry point for now.

**Revisit when:** T9.33 or a later ticket states a command.

## <a id="d3"></a>📜 D3: Shape of `qa.build-environment`

**Chosen:** a list of arguments run with no shell, a bare string refused · **Where:** [`src/hscaffold/model/core/config/module/qa/config.py:30`](../../../src/hscaffold/model/core/config/module/qa/config.py#L30) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ List of arguments | Behaves the same on the three systems, no quoting | No pipes or variable expansion |
| Shell string | Shorter to write | Behaviour differs between shells, against the platforms page |

**Trade-off:** shell features are left to a script the project writes.

**Revisit when:** the specifications fix a string form.

## <a id="d4"></a>📜 D4: How the command talks back

**Chosen:** one JSON line with `address`, `build` and optional `contract`; the commit is the last argument and `HSCAFFOLD_COMMIT` · **Where:** [`src/hscaffold/module/qa/runner/environment/environment.py:187-194`](../../../src/hscaffold/module/qa/runner/environment/environment.py#L187-L194) · **Source:** plan (proposed, the specifications give no format)

| Option | For | Against |
| --- | --- | --- |
| ✅ One JSON line on standard output | Validated by a Pydantic model, ignores other output | The command must print exactly that shape |
| Open point: a file or another format | Not specified anywhere | No reason recorded for or against |

**Trade-off:** a protocol proposed by this plan, not by the specifications.

**Revisit when:** UC-F6-09 or I-T01-02 pins a format.

## <a id="d5"></a>📜 D5: Life and time limits of the environment

**Chosen:** the environment lives as long as the process; 600 s to print the line, 30 s to stop · **Where:** [`src/hscaffold/module/qa/runner/environment/environment.py:43-45`](../../../src/hscaffold/module/qa/runner/environment/environment.py#L43-L45) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Long-running process, stopped by `close` | One setting, and every wait is bounded (reliability measure) | A command that starts other processes must stop them itself |
| A second command to stop the environment | Would fit environments that outlive their command | No key is specified for it |

**Trade-off:** the specifications give no time limit or stop, so these values are proposals.

**Revisit when:** real builds need more than 600 s, or a project needs a stop command.

## <a id="d6"></a>📜 D6: Release name of a commit run

**Chosen:** `commit-` and the first 12 characters of the commit · **Where:** [`src/hscaffold/module/qa/runner/commit/commit.py:165`](../../../src/hscaffold/module/qa/runner/commit/commit.py#L165) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A derived release name | The run key and run ID of a release run are unchanged | The field names no release |
| A new field in the run key | Would say a commit run plainly | Changes the run key of E-F8-03 for release runs too |

**Trade-off:** a naming convention rather than a data change.

**Revisit when:** E-F8-03 gains a commit field.

## <a id="d7"></a>📜 D7: Which scenarios play

**Chosen:** every scenario of the delivered releases, plus current scenarios citing an ID linked in the ticket's [TICKET.md](TICKET.md) · **Where:** [`src/hscaffold/module/qa/scenario/commit/commit.py:59-73`](../../../src/hscaffold/module/qa/scenario/commit/commit.py#L59-L73) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Match ticket IDs against `spec-refs` | Follows "the scenarios of the items the ticket delivers" (criterion 2) | A scenario that cites none of them is not played |
| Every scenario of the current release | Nothing is missed | Plays items the ticket does not deliver |

**Trade-off:** coverage limited to what the ticket links, with both release lists given by the caller.

**Revisit when:** the specifications say how a ticket's items select scenarios.

## <a id="d8"></a>📜 D8: What counts as a new finding

**Chosen:** fingerprints of bug ledger occurrences whose run is the run ID; with no baseline run, every finding is new · **Where:** [`src/hscaffold/module/qa/runner/commit/rule/rule.py:104`](../../../src/hscaffold/module/qa/runner/commit/rule/rule.py#L104) · **Source:** plan and [TICKET.md](TICKET.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Ledger by run ID | The ledger already records fingerprint and run | The caller must keep the baseline run ID |
| Treat a missing baseline as nothing new | Fewer refusals | Would pass findings never compared, against criterion 5 |

**Trade-off:** a first fix with findings is refused.

**Revisit when:** BR-F6-09 says what happens with no earlier run.

## <a id="d9"></a>📜 D9: Degraded runs

**Chosen:** a degraded run never passes, reason `degraded` · **Where:** [`src/hscaffold/module/qa/runner/commit/rule/rule.py:56-57`](../../../src/hscaffold/module/qa/runner/commit/rule/rule.py#L56-L57) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse | UC-F8-03 says a degraded run can never pass | BR-F6-09 does not mention it |
| Judge by findings only | Reads BR-F6-09 literally | Contradicts UC-F8-03 |

**Trade-off:** the stricter reading of two specifications.

**Revisit when:** BR-F6-09 addresses degraded runs.

## <a id="d10"></a>📜 D10: Failures of set up and environment

**Chosen:** `not-set-up` and `aborted` verdicts, never exceptions · **Where:** [`src/hscaffold/module/qa/runner/commit/commit.py:219-231`](../../../src/hscaffold/module/qa/runner/commit/commit.py#L219-L231) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A failing verdict | The caller reads one value, and it never passes | The cause of an abort is only in the logs |
| Raise to the caller | Carries the message of the failure | Each caller would have to turn it into a refusal |

**Trade-off:** detail for a simple contract.

**Revisit when:** T9.33's report must quote the cause.

## <a id="d11"></a>📜 D11: How the scenarios reach the fleet

**Chosen:** the selected IDs, in ID order, as trailing arguments of the container command · **Where:** [`src/hscaffold/module/qa/runner/commit/commit.py:181`](../../../src/hscaffold/module/qa/runner/commit/commit.py#L181) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Trailing arguments | No change to `IsolatedRun` | The container command must accept them |
| Open point: a file in the run folder | Not discussed in the plan | No reason recorded |

**Trade-off:** reuse of the command parameter.

**Revisit when:** the number of scenarios approaches a command line limit.

## <a id="d12"></a>📜 D12: When the verdict file is read

**Chosen:** only when the isolated run's record is completed · **Where:** [`src/hscaffold/module/qa/runner/commit/commit.py:195`](../../../src/hscaffold/module/qa/runner/commit/commit.py#L195) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Completed runs only | A failed container that had already written a passing verdict cannot let a fix be pushed | A rule the brief did not pin |
| Read whatever the status, as the brief reads literally | Follows the brief's steps | A partial run could pass |

**Trade-off:** the safer reading.

**Revisit when:** a failed run's verdict is defined as trustworthy.

## <a id="d13"></a>📜 D13: Error boundary of the isolated run

**Chosen:** building the run, with its specification checksum, is inside the same `SEQaRunnerError` guard as `execute` · **Where:** [`src/hscaffold/module/qa/runner/commit/commit.py:240-247`](../../../src/hscaffold/module/qa/runner/commit/commit.py#L240-L247) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Guard both | A refused specification export gives `aborted` | `isolated` stays `None` in that case |
| Guard only `execute` | Smaller block | The same refusal would raise out of `run` |

**Trade-off:** one missing attribute for one verdict path.

**Revisit when:** the caller needs the run object after a refusal.

## <a id="d14"></a>📜 D14: Shape of `run`

**Chosen:** two private helpers, one builds the run, one reads its verdict · **Where:** [`src/hscaffold/module/qa/runner/commit/commit.py:153-202`](../../../src/hscaffold/module/qa/runner/commit/commit.py#L153-L202) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Two helpers | Shorter `run` with a clear error boundary | Two more methods |
| One long `run` | Everything in one place | Harder to read |

**Trade-off:** more methods for readability.

**Revisit when:** not expected.

## <a id="d15"></a>📜 D15: Where the reason is chosen

**Chosen:** `_reason` picks it with `match`, `judge` builds the one verdict and derives `passed` · **Where:** [`src/hscaffold/module/qa/runner/commit/rule/rule.py:36`](../../../src/hscaffold/module/qa/runner/commit/rule/rule.py#L36) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ One constructor | `passed` cannot drift from the reason | One more method |
| A verdict returned from each branch | Each case is self-contained | Repeats the fields, and `passed` could drift |

**Trade-off:** one method for one construction point.

**Revisit when:** not expected.

## <a id="d16"></a>📜 D16: How the model checks the release status

**Chosen:** a private `_statuses` helper with `match` · **Where:** [`src/hscaffold/model/module/qa/commit/verdict/verdict.py:58-74`](../../../src/hscaffold/model/module/qa/commit/verdict/verdict.py#L58-L74) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ `match` helper | One table from reason to status, and follows the `match` rule for enums | The not-set-up rule is split with [`check_verdict`](../../../src/hscaffold/model/module/qa/commit/verdict/verdict.py#L239) |
| One `if` per rule | All checks in one validator | Longer and less tabular |
| A `ClassVar` mapping | Data rather than code | Bypasses `match` |

**Trade-off:** a split rule for a readable table.

**Revisit when:** a new reason needs rules beyond the status.

## <a id="d17"></a>📜 D17: Fingerprints of a run

**Chosen:** filter `BugLedger.read_all()` with a set and sort, without catching `SEBugLedgerUnreadable` · **Where:** [`src/hscaffold/module/qa/runner/commit/fingerprint/fingerprint.py:45-51`](../../../src/hscaffold/module/qa/runner/commit/fingerprint/fingerprint.py#L45-L51) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Use the ledger | The format stays in one class, and an unreadable ledger never looks like no findings | Every file is read on each call |
| Read the files itself | Could skip files | A second reader of one entity |
| Catch and return an empty list | Never raises | Would hide findings |

**Trade-off:** read cost for safety.

**Revisit when:** the ledger is large enough for the reads to matter. No measurement was made.

## <a id="d18"></a>📜 D18: Noticing that the command exited

**Chosen:** poll `returncode` every 0.1 s, each `readline` bounded by that interval · **Where:** [`src/hscaffold/module/qa/runner/environment/environment.py:117-121`](../../../src/hscaffold/module/qa/runner/environment/environment.py#L117-L121) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Polling | Notices an exit even when a grandchild keeps the pipe open | A periodic wake-up |
| `process.wait` beside the read | Event driven | Not chosen, the worker gave no further reason |
| End of output only | Simplest | Hangs while a grandchild holds the pipe |

**Trade-off:** small wake-ups for robustness.

**Revisit when:** not expected.

## <a id="d19"></a>📜 D19: A line that is not the environment

**Chosen:** noise, counted and never logged · **Where:** [`src/hscaffold/module/qa/runner/environment/environment.py:81-96`](../../../src/hscaffold/module/qa/runner/environment/environment.py#L81-L96) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Count as noise | Nothing the command prints reaches the logs | A malformed address line shows only as no accepted line |
| Fail at the first invalid object | Early and specific | A command that prints other JSON would fail |
| Log the rejected line at `DEBUG` | Easier diagnosis | The line could hold a secret |

**Trade-off:** diagnosis for safety of logs.

**Revisit when:** projects struggle to debug their command.

## <a id="d20"></a>📜 D20: Stopping the command

**Chosen:** terminate, wait 30 s, then kill and wait again, warning if it still runs · **Where:** [`src/hscaffold/module/qa/runner/environment/environment.py:156-173`](../../../src/hscaffold/module/qa/runner/environment/environment.py#L156-L173) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Terminate then kill | Portable and bounded | Does not reach processes the command starts |
| Kill at once | Fast | No chance to tear the environment down |
| Signal the process group | Reaches children | Differs between systems |

**Trade-off:** portability over completeness.

**Revisit when:** orphaned environments are seen.

## <a id="d21"></a>📜 D21: A missing verdict file

**Chosen:** catch `FileNotFoundError` around the read · **Where:** [`src/hscaffold/module/qa/verdict/store/store.py:68`](../../../src/hscaffold/module/qa/verdict/store/store.py#L68) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Catch | No window between check and read | A directory named as the file is reported as a warning, not as missing |
| Test `is_file` first | Clearer cases | Check then read race |

**Trade-off:** one odd case is warned.

**Revisit when:** not expected.

## <a id="d22"></a>📜 D22: How the verdict is read

**Chosen:** `read_text` with UTF-8, then `model_validate_json` · **Where:** [`src/hscaffold/module/qa/verdict/store/store.py:67`](../../../src/hscaffold/module/qa/verdict/store/store.py#L67) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ `Path` then validate | Matches `write`, and separates decode errors from refusals | Not the engine's text file class |
| The engine's text file class | Shared reading | Not chosen, `write` uses `Path` directly |
| Bytes straight to the validator | One step less | Decode failure mixed with refusal |

**Trade-off:** symmetry with `write`.

**Revisit when:** verdict files gain a byte-order mark or other encoding.

## <a id="d23"></a>📜 D23: Deduplicating scenarios

**Chosen:** a private dictionary by ID with `setdefault`, returned as a sorted list · **Where:** [`src/hscaffold/module/qa/scenario/commit/commit.py:63`](../../../src/hscaffold/module/qa/scenario/commit/commit.py#L63) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Dictionary | One structure for both, and it never leaves the method | None of note |
| List and seen set | Explicit | Two structures |
| Comprehension over reversed input | Short | Harder to read |

**Trade-off:** the first scenario met wins.

**Revisit when:** not expected.

## <a id="d24"></a>📜 D24: Reading link labels

**Chosen:** a regular expression that forbids nested brackets · **Where:** [`src/hscaffold/module/qa/scenario/commit/item/item.py:27`](../../../src/hscaffold/module/qa/scenario/commit/item/item.py#L27) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Simple expression | No new dependency | A label with nested brackets is skipped |
| Markdown parser | Exact | A new dependency |
| One level of nesting | Catches more | Harder to read |

**Trade-off:** a rare label shape is missed.

**Revisit when:** a ticket's item is missed this way.

## <a id="d25"></a>📜 D25: ID pattern

**Chosen:** reuse `QaModel.SPEC_ID_PATTERN` and require a hyphen · **Where:** [`src/hscaffold/module/qa/scenario/commit/item/item.py:69`](../../../src/hscaffold/module/qa/scenario/commit/item/item.py#L69) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse | The format is defined once, and ticket, phase and decision IDs are left out | One extra condition |
| A stricter own pattern | Self-contained | A second definition |

**Trade-off:** one condition for one source of truth.

**Revisit when:** IDs without a hyphen must be matched.

## <a id="d26"></a>📜 D26: Validating the command

**Chosen:** one comprehension, compare lengths, one raise · **Where:** [`src/hscaffold/model/core/config/module/qa/config.py:46`](../../../src/hscaffold/model/core/config/module/qa/config.py#L46) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Comprehension | Shorter, one message | Does not name the bad item |
| Loop raising at the first bad item | Precise message | Longer |

**Trade-off:** the message quotes the whole value.

**Revisit when:** commands grow long enough to make the item hard to find.

## <a id="d27"></a>📜 D27: Example in the error message

**Chosen:** a language-neutral example, `[make, environment]` · **Where:** [`src/hscaffold/model/core/config/module/qa/config.py:51`](../../../src/hscaffold/model/core/config/module/qa/config.py#L51) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Neutral example | The engine code names no language pack, and the list shape is shown | Differs from the Python example of tests and README |
| Drop the example | Shorter | The user gets no shape |
| Keep a Python example, exempted or disguised | Matches the docs | Refused by TKT-19 |

**Trade-off:** less consistency with the examples.

**Revisit when:** not expected.

## <a id="d28"></a>📜 D28: Documenting the commit run

**Chosen:** a new section with a flowchart and a verdict table · **Where:** [`src/hscaffold/module/qa/README.md:725`](../../../src/hscaffold/module/qa/README.md#L725) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Flowchart and table | Shows the branches that decide the verdict | Not the order of calls |
| Sequence diagram | Shows calls | Weaker on branches |
| Prose only | Shorter | Branches harder to see |

**Trade-off:** call order left to the code.

**Revisit when:** not expected.

## <a id="d29"></a>📜 D29: Documenting the commit models

**Chosen:** a table and per-field bullets · **Where:** [`src/hscaffold/model/module/qa/README.md:305`](../../../src/hscaffold/model/module/qa/README.md#L305) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Table and bullets | Compares at a glance | Validator details left to the code |
| One sub-section per model | Complete | Long |
| Links only | Shortest | No meaning given |

**Trade-off:** brevity.

**Revisit when:** not expected.

## <a id="d30"></a>📜 D30: Documenting the `qa` section

**Chosen:** a subsection of How it works · **Where:** [`src/hscaffold/model/core/config/README.md:704`](../../../src/hscaffold/model/core/config/README.md#L704) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Subsection | Keeps section order and code graph | That part of the page is longer |
| New top-level section | Easier to find | Changes the README shape |
| A mention in the overview | Smallest | Too little |

**Trade-off:** page length.

**Revisit when:** not expected.

## <a id="d31"></a>📜 D31: The existing field-order test

**Chosen:** append `qa` to the expected list · **Where:** [`tests/model/core/config/harness/config/test_config.py:338`](../../../tests/model/core/config/harness/config/test_config.py#L338) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Append | Keeps the order test exact | Departs from "change nothing else" and fixes `qa` last |
| Leave unchanged | Follows the brief | Fails as soon as the field lands, blocking K08 |
| Loosen the assertion | Survives new fields | Weaker test |

**Trade-off:** a brief departure for an exact test.

**Revisit when:** not expected.

## <a id="d32"></a>📜 D32: Testing `qa: null`

**Chosen:** an extra test that it stays `None` · **Where:** [`tests/model/core/config/harness/config/test_config.py:642`](../../../tests/model/core/config/harness/config/test_config.py#L642) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Add it | Covers the pinned `None` behaviour of `validate_qa`, as for other sections | One more test |
| Only the four listed cases | Follows the brief | Leaves that path untested |

**Trade-off:** none of note.

**Revisit when:** not expected.

## <a id="d33"></a>📜 D33: Verdict test data

**Chosen:** one `VALID` table with a builder, mismatches parametrised over it · **Where:** [`tests/model/module/qa/commit/verdict/test_verdict.py:34-50`](../../../tests/model/module/qa/commit/verdict/test_verdict.py#L34-L50) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Table | Short and covers every reason | The reader looks up the table |
| Full literals in each test | Self-contained | Long and repetitive |

**Trade-off:** indirection for coverage.

**Revisit when:** not expected.

## <a id="d34"></a>📜 D34: Refused reason and status pairs

**Chosen:** listed explicitly in one parametrised test · **Where:** [`tests/model/module/qa/commit/verdict/test_verdict.py:225`](../../../tests/model/module/qa/commit/verdict/test_verdict.py#L225) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Explicit list | Does not repeat the implementation, each case named | Longer |
| Computed from an allowed-status table | Short | Mirrors the code it tests |

**Trade-off:** length for independence.

**Revisit when:** reasons multiply.

## <a id="d35"></a>📜 D35: Type of a test argument

**Chosen:** `Optional[List[JsonValue]]` to clear a mypy error · **Where:** [`tests/model/module/qa/commit/verdict/test_verdict.py:169`](../../../tests/model/module/qa/commit/verdict/test_verdict.py#L169) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Annotate broadly | No cast or ignore | Wider than the two values passed |
| Widen the dictionary passed | Keeps a narrow argument | Changes the helper's types |
| Cast or `type: ignore` | Local | Hides the type check |

**Trade-off:** a slightly broad annotation.

**Revisit when:** not expected.

## <a id="d36"></a>📜 D36: Bug report test data

**Chosen:** change the contract's example and validate again · **Where:** [`tests/module/qa/runner/commit/fingerprint/test_fingerprint.py:19-24`](../../../tests/module/qa/runner/commit/fingerprint/test_fingerprint.py#L19-L24) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Changed example | Short and still validated | Depends on the shipped example |
| Full dictionary | Independent | Long |
| `model_copy` with update | Short | Skips validation |

**Trade-off:** a tie to the example.

**Revisit when:** the example changes shape.

## <a id="d37"></a>📜 D37: Unreadable ledger test

**Chosen:** add a test that `of_run` raises · **Where:** [`tests/module/qa/runner/commit/fingerprint/test_fingerprint.py:61`](../../../tests/module/qa/runner/commit/fingerprint/test_fingerprint.py#L61) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Add it | Guards that the error is not caught | One more test |
| Only the listed cases | Follows the brief | Unguarded |

**Trade-off:** none of note.

**Revisit when:** not expected.

## <a id="d38"></a>📜 D38: Telling whether the stand-in runs

**Chosen:** a heartbeat file appended every 50 ms · **Where:** [`tests/module/qa/runner/environment/test_environment.py:221-224`](../../../tests/module/qa/runner/environment/test_environment.py#L221-L224) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Heartbeat | Works on the three systems | 0.5 s wait in each stop check |
| `os.kill(pid, 0)` | Immediate | Terminates the process on Windows |
| Marker from a SIGTERM handler | Precise | Windows terminate runs no handler |
| Read only `exit_code` | Simple | Trusts the object under test |

**Trade-off:** slower tests for portability.

**Revisit when:** not expected.

## <a id="d39"></a>📜 D39: Stand-in lifetime in the process tests

**Chosen:** 60 s · **Where:** [`tests/module/qa/runner/environment/stand_in_environment.py:38`](../../../tests/module/qa/runner/environment/stand_in_environment.py#L38) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Bounded | A failing test leaves no process for long | A bound to keep above the tests' needs |
| Run until terminated | Simple | Orphans on failure |

**Trade-off:** none of note.

**Revisit when:** a test needs more than 60 s.

## <a id="d40"></a>📜 D40: Extra process cases

**Chosen:** add draining, noise never logged, `run` keeps serving, `execute` stops · **Where:** [`tests/module/qa/runner/environment/test_environment.py`](../../../tests/module/qa/runner/environment/test_environment.py) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Add them | Covers more of the interface | A few more seconds of child processes |
| Only the four listed | Faster | Pinned behaviour untested |

**Trade-off:** test time for coverage.

**Revisit when:** the suite's time matters more.

## <a id="d41"></a>📜 D41: The time limit case

**Chosen:** 3.0 s, asserting the command had started · **Where:** [`tests/module/qa/runner/environment/test_environment.py:181-189`](../../../tests/module/qa/runner/environment/test_environment.py#L181-L189) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ 3.0 s | The stop check is not vacuous on a slow runner | Slower |
| Sub-second | Fast | May expire before the command starts |

**Trade-off:** seconds for reliability.

**Revisit when:** not expected.

## <a id="d42"></a>📜 D42: Scenario test data

**Chosen:** the contract's example, changed and written to disk · **Where:** [`tests/module/qa/scenario/commit/test_commit.py:19-29`](../../../tests/module/qa/scenario/commit/test_commit.py#L19-L29) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Changed example | Short, real files | Depends on the example staying valid |
| Hand-written YAML | Visible data | Long |
| Full literal model | Independent | Long |

**Trade-off:** a tie to the example.

**Revisit when:** the example changes.

## <a id="d43"></a>📜 D43: Testing `known_ids`

**Chosen:** pass IDs that refuse a stored scenario and expect `SEQaContractInvalid` · **Where:** [`tests/module/qa/scenario/commit/test_commit.py:121`](../../../tests/module/qa/scenario/commit/test_commit.py#L121) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Real refusal | Checks the pass-through and that the error is not caught, with no mock | None of note |
| Capture with a stand-in store | Direct | A stand-in to maintain |
| Leave untested | Shorter | A silent gap |

**Trade-off:** none of note.

**Revisit when:** not expected.

## <a id="d44"></a>📜 D44: The container stand-in of the commit tests

**Chosen:** reuse the end-to-end stand-in and plant the verdict through its variable · **Where:** [`tests/module/qa/runner/commit/commit/helpers.py:108-168`](../../../tests/module/qa/runner/commit/commit/helpers.py#L108-L168) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse | No duplicated protocol | Depends on the end-to-end stand-in's variables |
| Copy into a new stand-in | Independent | Two copies of one protocol |

**Trade-off:** coupling over duplication.

**Revisit when:** the end-to-end stand-in changes its variables.

## <a id="d45"></a>📜 D45: Checking the environment stopped

**Chosen:** read `BuildEnvironmentProcess.exit_code` · **Where:** [`tests/module/qa/runner/commit/commit/test_run.py:114-120`](../../../tests/module/qa/runner/commit/commit/test_run.py#L114-L120) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ `exit_code` | Works everywhere | Trusts the process object |
| `os.kill(pid, 0)` | Independent | Unsafe on Windows |
| SIGTERM marker | Independent | No handler runs on Windows |

**Trade-off:** trust for portability.

**Revisit when:** not expected.

## <a id="d46"></a>📜 D46: Shape of the commit stand-in

**Chosen:** behaviour as positional arguments, exit after 120 s · **Where:** [`tests/module/qa/runner/commit/stand_in_environment.py:23`](../../../tests/module/qa/runner/commit/stand_in_environment.py#L23) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Arguments and limit | No lasting orphan | A run over 120 s would see it end early |
| Environment variables | Flexible | Not chosen, no further reason given |
| No limit | Never ends early | Orphans on failure |

**Trade-off:** a bound above any test's need.

**Revisit when:** a test needs more than 120 s.

## <a id="d47"></a>📜 D47: The isolation error test

**Chosen:** make the stand-in's network creation fail, expecting `aborted` with the build · **Where:** [`tests/module/qa/runner/commit/commit/test_run.py:180-192`](../../../tests/module/qa/runner/commit/commit/test_run.py#L180-L192) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Failing network | Covers the pinned error path | One error subclass only |
| Break the specification export | Another path | Not chosen, no further reason given |
| Leave untested | Shorter | A pinned behaviour unguarded |

**Trade-off:** partial coverage of the error family.

**Revisit when:** other errors need their own path.

## <a id="d48"></a>📜 D48: Refused verdict documents

**Chosen:** one change each from a real dumped verdict, plus an empty object · **Where:** [`tests/module/qa/verdict/store/test_store.py:94-108`](../../../tests/module/qa/verdict/store/test_store.py#L94-L108) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Changed dump | Covers a field validator and a cross-field rule | A few more cases |
| Empty object only | Minimal | Misses cross-field refusals |
| Hand-written JSON | Visible | Long |

**Trade-off:** more cases for coverage.

**Revisit when:** not expected.

## <a id="d49"></a>📜 D49: Files that are not JSON

**Chosen:** also an empty file and invalid UTF-8 · **Where:** [`tests/module/qa/verdict/store/test_store.py:85-92`](../../../tests/module/qa/verdict/store/test_store.py#L85-L92) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Three kinds | Exercises the decode error path the interface names | Beyond the brief |
| Plain text only | Minimum | Path untested |

**Trade-off:** none of note.

**Revisit when:** not expected.

## <a id="d50"></a>📜 D50: The scenario error test

**Chosen:** add the new error to the export list and the class list · **Where:** [`tests/module/qa/scenario/exception/test_scenario_errors.py`](../../../tests/module/qa/scenario/exception/test_scenario_errors.py) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Both lists | Family, exit code and cause tests cover it | Three additions |
| Export list only | One line | Less coverage |

**Trade-off:** none of note.

**Revisit when:** not expected.

## <a id="d51"></a>📜 D51: The runner error test

**Chosen:** add the new error to `PLAIN_SUBCLASSES` as well · **Where:** [`tests/e2e/qa/runner/exception/test_runner_errors.py`](../../../tests/e2e/qa/runner/exception/test_runner_errors.py) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Both lists | Family, exit code and cause checks apply | Two extra lines |
| Export list only | Minimal | Less coverage |

**Trade-off:** none of note.

**Revisit when:** not expected.

## 🧐 Assumptions behind the choices

None.
