# 🎫 T3.20: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The constants and tiers are provider-neutral data in [`.claude/harness.json`](../../../.claude/harness.json) (AC 1, D43, BR-F5-13), and each kind's tier is the model it ran on before (AC 4, BR-F5-10, D47) ([TICKET.md](TICKET.md)).
- Each agent's instructions end with its turn limit and a test fails when they differ (AC 2, REQ-T06-18).
- A run recorded before is shown as before, and the existing harness tests pass unchanged (AC 5, AC 6).
- The gate keeps one runner step (TKT-7, [`tkt-7.md`](../../../docs/harness/rules/tkt-7.md)), and at most 8 agents run at once (TKT-4).
- AGENT.md: no module-level constants, and at most five Python files per folder.

## 🔑 Choices at a glance


| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How each step is recorded | Reassign the `agent` binding to one recording wrapper | Rename every call site to a new `agentStep(...)` | The change stays small and invisible to the call sites, at the price of trusting the tool's behaviour. |
| [📜 D2](#d2) | When calls made before the settings are logged | Hold them in `pendingSteps`, log them in `applySettings` after the gate | Log them with `not known` | Module state for a correct first record. |
| [📜 D3](#d3) | Where the settings are read from at run time | A `settings` step in the gate, `cat .claude/harness.json` | Open point: no other source was named by a worker or the plan | A simple command now, a fragile copy-back accepted. |
| [📜 D4](#d4) | How the constants are held in the workflow | `let` variables set once after the gate, from `DEFAULT_WORKFLOW` | Wrap them in functions | A mutable name that is assigned once. |
| [📜 D5](#d5) | Keeping the agents' model and effort in the frontmatter | Keep them, and map the tiers through the catalogue | Drop `model` and `effort` from the frontmatter | Duplication guarded by tests. |
| [📜 D6](#d6) | How the 14 harness.json additions and turn-limit lines were produced | One throwaway script reading `maxTurns` from each frontmatter | Hand-edit 14 files | A one-off generation, checked afterwards by the tests. |
| [📜 D7](#d7) | How the turn limit is reported | One problem string for a missing line or a mismatch, naming the file and the three numbers | One problem per failing comparison | Coarser messages for simpler tests. |
| [📜 D8](#d8) | How the real-file tests fail on a missing entry | Assert the entry is present before reading it (here and in the tier tests) | Let a `KeyError` surface | A few extra assertions. |
| [📜 D9](#d9) | How a model name is searched in the workflows and agents | An iterative walk with an explicit stack, one problem per forbidden word, with its path | A recursive helper | A longer method for a precise report. |
| [📜 D10](#d10) | Where the tier test's data lives | `ClassVar` constants, the 13 kinds as the parametrise table | A module-level constant | Duplicate data in the test for the rule's file shape. |
| [📜 D11](#d11) | How the fix-round bound is tested | Compare the reviewer call counts of two runs (default 2 versus `max_fix_rounds` 1), with `repo_root()` for the source test | Assert 3 and 2 reviewer calls directly | Two runs for a robust test. |
| [📜 D12](#d12) | How the step-record tests share their settings | One module-level `SETTINGS` and a `with_settings` method | A pytest fixture | A shared constant for short tests. |
| [📜 D13](#d13) | How the no-change claim (AC 5) is tested | Run the workflow twice in two sub-folders of `tmp_path` and compare `(agentType, label, prompt)` tuples | Compare labels only | A guard instead of a first-failing test. |
| [📜 D14](#d14) | How the TKT-7 page describes the data | New bullets after the table, and the four tests in Check | Add columns to the table | Duplication on the page for a stable table. |

## <a id="d1"></a>📜 D1: How each step is recorded

**Chosen:** Reassign the `agent` binding to one recording wrapper · **Where:** [`.claude/workflows/ticket-run.js:47`](../../../.claude/workflows/ticket-run.js#L47) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Wrapper replaces `agent` | Call sites and the `runSteps` source stay as they are, which the existing test that both workflows share the same runner helpers requires; no prompt, label or schema changes (AC 5, AC 6). | Relies on `agent` being assignable in the real Workflow tool. A failed assignment in sloppy mode is silent. A try/catch logs a fallback line only when it throws. |
| Rename every call site to `agentStep(...)` | Explicit, does not depend on reassignment. | Touches every call site and breaks the shared-helpers test. |
| Record inside `runSteps` only | Single place. | Covers only the steps `runSteps` runs, not every agent call. |

**Trade-off:** The change stays small and invisible to the call sites, at the price of trusting the tool's behaviour.

**Revisit when:** the first real run shows no `Step ...` lines; the follow-up then switches to an explicit wrapper.

## <a id="d2"></a>📜 D2: When calls made before the settings are logged

**Chosen:** Hold them in `pendingSteps`, log them in `applySettings` after the gate · **Where:** [`.claude/workflows/ticket-run.js:26`](../../../.claude/workflows/ticket-run.js#L26) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Pending list | The gate's runner is logged with its right model, and the gate keeps one runner call (TKT-7). | A small piece of module state. |
| Log with `not known` | No state. | The gate's runner would read `not known` although it is a known kind. |
| A separate runner call before the gate | Settings known first. | A second runner call at the gate, against TKT-7's one runner step per gate. |

**Trade-off:** Module state for a correct first record.

**Revisit when:** the gate grows a second runner call for another reason.

## <a id="d3"></a>📜 D3: Where the settings are read from at run time

**Chosen:** A `settings` step in the gate, `cat .claude/harness.json` · **Where:** [`.claude/workflows/ticket-run.js:903`](../../../.claude/workflows/ticket-run.js#L903) · **Source:** read from the diff, review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ `cat` in the gate's one runner step | Needs no new runner call (TKT-7). | The haiku runner copies back about 105 lines of pretty JSON. If it drops its marks the gate is retried then stops; if it drops body lines the run falls back quietly (review follow-up). |
| Compact one-line print (review follow-up) | Short output for the runner. | Not done in this ticket; it needs a command and a test. |

**Trade-off:** A simple command now, a fragile copy-back accepted.

**Revisit when:** the compact-line follow-up is done.

## <a id="d4"></a>📜 D4: How the constants are held in the workflow

**Chosen:** `let` variables set once after the gate, from `DEFAULT_WORKFLOW` · **Where:** [`.claude/workflows/ticket-run.js:19`](../../../.claude/workflows/ticket-run.js#L19) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ `let` variables | Every existing use of `MAX_PARALLEL`, `MAX_FIX_ROUNDS` and `OUTLINE_PARTS` stays as it is. | They are not constants any more. |
| Functions | Read-only at the call. | Every use changes. |
| Pass settings down | No shared state. | Every use changes and the signatures grow. |

**Trade-off:** A mutable name that is assigned once.

**Revisit when:** the workflow is split in files that need the settings by argument.

## <a id="d5"></a>📜 D5: Keeping the agents' model and effort in the frontmatter

**Chosen:** Keep them, and map the tiers through the catalogue · **Where:** [`.claude/harness.json:92`](../../../.claude/harness.json#L92) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep and map | Behaviour is unchanged (D47, AC 4). | Two sources to keep in step; the tier tests do it. |
| Drop them from the frontmatter | One source. | Changes what each agent runs on, against BR-F5-10. |

**Trade-off:** Duplication guarded by tests.

**Revisit when:** the harness reads the model from harness.json alone.

## <a id="d6"></a>📜 D6: How the 14 harness.json additions and turn-limit lines were produced

**Chosen:** One throwaway script reading `maxTurns` from each frontmatter · **Where:** [`.claude/harness.json:25`](../../../.claude/harness.json#L25) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Script, not kept | Guarantees `max_turns` equals the frontmatter `maxTurns`. | The script is not in the repository, so the step cannot be repeated. |
| Hand edit | No script. | Easy to mistype a number; the turn-limit test would catch it. |

**Trade-off:** A one-off generation, checked afterwards by the tests.

**Revisit when:** a new agent is added, when the test names the number to write.

## <a id="d7"></a>📜 D7: How the turn limit is reported

**Chosen:** One problem string for a missing line or a mismatch, naming the file and the three numbers · **Where:** [`tests/harness/wiring/turns/test_agent_turn_limits.py:20`](../../../tests/harness/wiring/turns/test_agent_turn_limits.py#L20) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ One problem | The brief asks for one problem naming the file and the numbers; the tests assert `len == 1`. | One message carries several facts. |
| One per comparison | Finer messages. | Tests would assert several lengths. |

**Trade-off:** Coarser messages for simpler tests.

**Revisit when:** a failure needs the cause told apart.

## <a id="d8"></a>📜 D8: How the real-file tests fail on a missing entry

**Chosen:** Assert the entry is present before reading it (here and in the tier tests) · **Where:** [`tests/harness/wiring/turns/test_agent_turn_limits.py:46`](../../../tests/harness/wiring/turns/test_agent_turn_limits.py#L46) · **Source:** K02, K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Asserts with a message | A missing key names the cause. | A few lines more. |
| Bare `KeyError` | No extra line. | Harder to read. |

**Trade-off:** A few extra assertions.

**Revisit when:** never, unless the tests are generated.

## <a id="d9"></a>📜 D9: How a model name is searched in the workflows and agents

**Chosen:** An iterative walk with an explicit stack, one problem per forbidden word, with its path · **Where:** [`tests/harness/wiring/tiers/test_agent_tiers.py:59`](../../../tests/harness/wiring/tiers/test_agent_tiers.py#L59) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Stack walk | One method, and it reports where the word is. | Longer than a regex. |
| Recursive helper | Natural for nested data. | A second method. |
| Regex over `json.dumps` | Shortest. | Cannot tell keys from values or give a path. |

**Trade-off:** A longer method for a precise report.

**Revisit when:** the data shape gets so deep that a stack is hard to read.

## <a id="d10"></a>📜 D10: Where the tier test's data lives

**Chosen:** `ClassVar` constants, the 13 kinds as the parametrise table · **Where:** [`tests/harness/wiring/tiers/test_agent_tiers.py:14`](../../../tests/harness/wiring/tiers/test_agent_tiers.py#L14) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ `ClassVar` | AGENT.md allows no module-level constants; the brief pins the tier table. | The table is repeated in the test. |
| Module-level constant | Simple. | Against AGENT.md. |
| Parse `tkt-7.md` | One source. | The brief pins the table, so it is data in the test. |

**Trade-off:** Duplicate data in the test for the rule's file shape.

**Revisit when:** the rule page holds the tiers in a form a test can parse.

## <a id="d11"></a>📜 D11: How the fix-round bound is tested

**Chosen:** Compare the reviewer call counts of two runs (default 2 versus `max_fix_rounds` 1), with `repo_root()` for the source test · **Where:** [`tests/harness/wiring/settings/test_workflow_settings.py:73`](../../../tests/harness/wiring/settings/test_workflow_settings.py#L73) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Relative counts | Matches the brief's "exactly one fewer" and survives a change of the default. | Two node runs. |
| Absolute counts | One run each. | Breaks when the default changes. |
| Path from `__file__` | No helper. | A fragile `parents[n]` index; the helper is already pinned. |

**Trade-off:** Two runs for a robust test.

**Revisit when:** the default is fixed for good.

## <a id="d12"></a>📜 D12: How the step-record tests share their settings

**Chosen:** One module-level `SETTINGS` and a `with_settings` method · **Where:** [`tests/harness/wiring/steps/test_step_records.py:11`](../../../tests/harness/wiring/steps/test_step_records.py#L11) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Constant and helper | Each test stays short; no `conftest`, so the folder keeps within its file limit. | A module-level constant, unlike the tier tests; the reason was not given. Its explainer tier differs from the real file (follow-up). |
| Fixture | Idiomatic. | Needs a `conftest`. |
| Inline settings | Self-contained. | Long tests. |

**Trade-off:** A shared constant for short tests.

**Revisit when:** the folder needs a `conftest` for other reasons.

## <a id="d13"></a>📜 D13: How the no-change claim (AC 5) is tested

**Chosen:** Run the workflow twice in two sub-folders of `tmp_path` and compare `(agentType, label, prompt)` tuples · **Where:** [`tests/harness/wiring/steps/test_step_records.py:85`](../../../tests/harness/wiring/steps/test_step_records.py#L85) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Two runs, full tuples | Proves a record changes nothing a run shows; no snapshot file. | Passes before the feature exists, so it is a regression guard, not a test written first. |
| Labels only | Simpler. | Would miss a prompt change. |
| Snapshot | Fixed reference. | A file to keep. |

**Trade-off:** A guard instead of a first-failing test.

**Revisit when:** the prompts change on purpose.

## <a id="d14"></a>📜 D14: How the TKT-7 page describes the data

**Chosen:** New bullets after the table, and the four tests in Check · **Where:** [`docs/harness/rules/tkt-7.md:14`](../../../docs/harness/rules/tkt-7.md#L14) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Bullets and Check | The table stays as `test_agent_definitions.py` parses it; each test is tied to its requirement. | The page says the same facts twice; the Check line is long, and a bullet wrongly says [`PROGRESS.md`](PROGRESS.md) shows the record (follow-up). |
| Columns or prose | One place. | Break the parse of the table. |
| Test folders only | Shorter. | Less tied to the requirement. |

**Trade-off:** Duplication on the page for a stable table.

**Revisit when:** the table's test is changed to read the data file.

## 🧐 Assumptions behind the choices

- K06, the Workflow tool lets `agent` be reassigned, with a logged fallback: supports [D1](#d1).
- K06, a gate silent twice still applies empty settings and logs the D47 fallback; the settings step has no `when` guard: supports [D2](#d2) and [D3](#d3).
- K05, every agent keeps its model and effort, and the turn-limit line is appended after one blank line: supports [D5](#d5) and [D6](#d6).
- K04, the reasoning catalogue maps each level to itself: supports [D5](#d5).
- K02, `max_turns` is read from [`.claude/harness.json`](../../../.claude/harness.json) and compared with the frontmatter: supports [D7](#d7).
- K01, forbidden words are case-insensitive substrings and the catalogue is left out: supports [D9](#d9).
- K03, two simulations in two sub-folders of `tmp_path`: supports [D11](#d11).
- K04, the step-line check matches a `Step <label>: ` prefix: supports [D12](#d12) and [D13](#d13).
- K07, the TKT-7 table is kept byte for byte: supports [D14](#d14).
