# 🎫 T1.07: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The adapter implements the AI coding tool interface and passes its contract suite ([TICKET.md](TICKET.md), criteria 1 to 7).
- Only the project scope is declared, because REQ-T05-06 and E-F3-03 leave the global scope Proposed ([TICKET.md](TICKET.md), Assumptions).
- AGENT.md: one class per file, banners with sync before async, a docstring and logs on every method, no `@classmethod`, `ERROR` log just before each `raise`, no module-level code.
- What Codex lacks is reported with its replacement and never dropped silently (criterion 4).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the file list lives | One `_entries()` helper feeds files and templates | Two duplicated lists | A tuple of four strings is less self-describing than a model |
| [📜 D2](#d2) | Sandbox of a headless run | Writing tools (EDIT, WRITE) pick `workspace-write`, else `read-only` | Always `workspace-write` | SHELL does not count as writing |
| [📜 D3](#d3) | Version reading | First non-empty line of stdout, then stderr | Stdout only | Slightly more code |
| [📜 D4](#d4) | Failure events in the output | Refused while parsing, any `error` or `turn.failed` | Check after collecting events | A non-fatal `error` event also refuses the run |
| [📜 D5](#d5) | Invalid `AgentOutput` | Turned into `SEAdapterOutputUnreadable` | Let the model exception propagate | The original is kept as the cause only |
| [📜 D6](#d6) | Shape of the output reader | Small private helpers, each logging before its raise | One long `read` | More methods to read |
| [📜 D7](#d7) | Scopes | Project only, global refused | List `~/.codex/` as a second scope | Global users wait until the specification settles |
| [📜 D8](#d8) | The lacks | Three, written from `lacks()` exactly | Paraphrase the specification | README needs an edit when `lacks()` changes |
| [📜 D9](#d9) | Template files | 20 files generated once by a script outside the repository | Write each by hand | The script is not kept |
| [📜 D10](#d10) | Tests of refusals and scopes | Parametrized tests with ids | One test per case | A failure is named through its id |
| [📜 D11](#d11) | Test helpers | Module helpers and a private config builder in the test files | A `helpers.py` or the shared fixture | Some duplication; AGENT.md prefers `helpers.py` |
| [📜 D12](#d12) | Where `_version`, `_tier_models` and `forbidden_actions` live | The base class, with Codex's version reading | An abstract method per adapter, or a mixin | Claude Code's version reading becomes stricter |
| [📜 D13](#d13) | Data the base needs from each adapter | `TIER_MODELS` and `FORBIDDEN_ACTIONS` declared without a value | Empty defaults in the base | A forgotten value fails with an `AttributeError` |
| [📜 D14](#d14) | How `CodexAdapter` gets its logger | Logger passed last to `super().__init__` | Assign `self.logger` in the subclass | None noted |
| [📜 D15](#d15) | Version tests | Real stand-in scripts from `a_version_script` | Extend the `stand_in_executable` fixture, or mock `subprocess` | A helper function sits in the test file |
| [📜 D16](#d16) | Tests that no adapter writes the helpers again | Parametrised over adapter class and method name | One test per adapter that loops over the names | Six cases instead of two |
| [📜 D17](#d17) | Shared documentation | The ai README describes the base logic, the adapter READMEs link to it | Repeat the explanation in each README | A reader follows a link |

## <a id="d1"></a>📜 D1: Where the file list lives

**Chosen:** one helper returning (kind, name, template id, template file) · **Where:** [`codex_adapter.py:189-207`](../../../src/hscaffold/adapters/ai/codex/codex_adapter.py#L189-L207) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ One `_entries()` helper | `_files` and `templates` share order and ids, so they cannot drift | A tuple of four strings is less self-describing |
| Duplicate the lists | Each method reads alone | The two lists can drift |
| A class-level constant table | Visible at the top | Needs a model or a nested structure; a model would need its own file and layer |

**Trade-off:** readability of the tuple for one source of truth.

**Revisit when:** the entries gain more fields than four.

## <a id="d2"></a>📜 D2: Sandbox of a headless run

**Chosen:** set intersection with the writing tools · **Where:** [`codex_adapter.py:240-241`](../../../src/hscaffold/adapters/ai/codex/codex_adapter.py#L240-L241) · **Source:** K09, K04

| Option | For | Against |
| --- | --- | --- |
| ✅ EDIT or WRITE gives `workspace-write`, else `read-only` | Conservative default for a request that does not edit | SHELL is not counted, since the brief names only EDIT and WRITE |
| Always `workspace-write` | Simple | Gives write access to read-only requests |
| Also treat SHELL as writing | A shell can write | Not in the brief |

**Trade-off:** a request that writes only through the shell runs read-only.

**Revisit when:** P5 runs real agents and shows a shell write that needs the write sandbox.

## <a id="d3"></a>📜 D3: Version reading

**Chosen:** stdout then stderr, `None` on a non-zero exit · **Where:** [`ai_tool_adapter.py:119-145`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L119-L145) · **Source:** K09, then moved to the base class by K13 (D12)

| Option | For | Against |
| --- | --- | --- |
| ✅ Stdout then stderr | Follows the brief, tolerates a tool that prints the version on stderr | A little more code |
| Stdout only, as the Claude Code adapter did | Simpler | Misses a version on stderr |

**Trade-off:** a few lines for tolerance.

**Revisit when:** a tool needs another way to give its version.

## <a id="d4"></a>📜 D4: Failure events in the output

**Chosen:** refuse while parsing · **Where:** [`output_reader.py:95-97`](../../../src/hscaffold/adapters/ai/codex/outputs/output_reader.py#L95-L97), [`output_reader.py:29`](../../../src/hscaffold/adapters/ai/codex/outputs/output_reader.py#L29) · **Source:** K07, review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse at parse | Fails fast and the cause holds the line number | Any `error` event refuses the run, even with a later turn that completes |
| Check after collecting | Could allow a later success | Reads text before knowing the run failed |

**Trade-off:** a possible non-fatal `error` (a stream reconnect, for instance) is refused. Whether Codex emits such events is not established here.

**Revisit when:** before P5 runs real agents (follow-up in [EXPLAIN.md](EXPLAIN.md)).

## <a id="d5"></a>📜 D5: Invalid `AgentOutput`

**Chosen:** raise `SEAdapterOutputUnreadable` from the model's error · **Where:** [`output_reader.py:205-209`](../../../src/hscaffold/adapters/ai/codex/outputs/output_reader.py#L205-L209) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Convert | Callers see one refusal type, as the brief says | Callers lose the model exception type |
| Let `SEInvalidAgentOutputException` propagate | No conversion | Two refusal types for one reader |

**Trade-off:** one type for callers, the original kept as the cause.

**Revisit when:** a caller needs to tell the two apart.

## <a id="d6"></a>📜 D6: Shape of the output reader

**Chosen:** private helpers `_events`, `_text`, `_count`, `_tokens`, `_result`, `_unreadable` · **Where:** [`output_reader.py:59-180`](../../../src/hscaffold/adapters/ai/codex/outputs/output_reader.py#L59-L180) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Small helpers, the log just before each raise | Easier to test and follow; satisfies the raise-log rule in plain sight | More methods |
| One long `read` | One place | Harder to test |
| A helper that logs and returns the error | Less repetition | Hides the log from the raise-log scanner's sight and the reader's |

**Trade-off:** some repeated `logger.error` lines.

**Revisit when:** the reader grows to handle more event types.

## <a id="d7"></a>📜 D7: Scopes

**Chosen:** declare the project scope only · **Where:** [`codex_adapter.py:263-269`](../../../src/hscaffold/adapters/ai/codex/codex_adapter.py#L263-L269) · **Source:** K11, TICKET.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Project only | REQ-T05-06 and E-F3-03 keep the global scope Proposed | No global install |
| Also `~/.codex/` | Would match a possible future | Not stated by an accepted specification |

**Trade-off:** a global request is refused with the scope named.

**Revisit when:** REQ-T05-03 and E-F3-03 are accepted with a global scope.

## <a id="d8"></a>📜 D8: The lacks

**Chosen:** commands, structured output and tool limits, copied from `lacks()` into the README · **Where:** [`codex_adapter.py:298-320`](../../../src/hscaffold/adapters/ai/codex/codex_adapter.py#L298-L320) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Write the README from `lacks()` | README matches the code | A change in `lacks()` needs a README edit |
| Paraphrase the specification | Reads more freely | Can drift from the code |

**Trade-off:** the wording of structured output is open: Codex has an output-schema option, so the message may be too strong (follow-up).

**Revisit when:** the lack is checked against Codex's documentation.

## <a id="d9"></a>📜 D9: Template files

**Chosen:** the 20 files generated by a throwaway script · **Where:** [`templates/`](../../../src/hscaffold/adapters/ai/codex/templates/) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Script | Uniform content and tiers across the 13 agents | The script is not in the repository |
| By hand | No tool | Content and tiers could differ |

**Trade-off:** the files are regenerable only by rewriting the script.

**Revisit when:** P3 brings the real content of the agents.

## <a id="d10"></a>📜 D10: Tests of refusals and scopes

**Chosen:** parametrized tests with ids, no mocks · **Where:** [`test_output_reader.py:84`](../../../tests/adapters/ai/codex/outputs/test_output_reader.py#L84), [`test_codex_adapter_scopes.py:50`](../../../tests/adapters/ai/codex/codex_adapter/test_codex_adapter_scopes.py#L50), [`test_codex_adapter_headless.py:33`](../../../tests/adapters/ai/codex/codex_adapter/test_codex_adapter_headless.py#L33) · **Source:** K01, K02, K04, K05

| Option | For | Against |
| --- | --- | --- |
| ✅ One parametrized test per behaviour | AGENT.md asks for `parametrize` on one behaviour; an id names the failing case | Less obvious than a named test |
| One test per case | Names in the report | Repetition |

The reader's refusals carry a distinctive secret token and assert it is absent from the error. The sandbox values are written as literals so a constant changed by mistake is caught. The empty environment is asserted inside the command and sandbox tests, not in a separate one. The lacks are plain tests because the cases are distinct behaviours.

**Trade-off:** compact tests over one name per case.

**Revisit when:** a case needs its own setup.

## <a id="d11"></a>📜 D11: Test helpers

**Chosen:** module helpers (`_lines`, `_message`, `_turn`, a config builder, a typed `_install` tuple), and a private `_config` in the files test · **Where:** [`test_output_reader.py:14`](../../../tests/adapters/ai/codex/outputs/test_output_reader.py#L14) · **Source:** K01, K03, K06

| Option | For | Against |
| --- | --- | --- |
| ✅ In the test file | The conventions suite passes; the shared fixture lists `claude-code` and a `conftest.py` was outside the task's files | AGENT.md allows such helpers only in `helpers.py`; some duplication of the contract conftest |
| `helpers.py` / shared fixture | Closer to AGENT.md | Out of the task's files; the fixture does not fit `codex` |

**Trade-off:** duplication for ownership of files.

**Revisit when:** a later pass moves them to a `helpers.py` in each folder (follow-up).

## <a id="d12"></a>📜 D12: Where `_version`, `_tier_models` and `forbidden_actions` live

**Chosen:** concrete in `AiToolAdapter`, taking Codex's `_version` as it was · **Where:** [`ai_tool_adapter.py:111-145`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L111-L145), [`ai_tool_adapter.py:389-395`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L389-L395) · **Source:** K13, a decision added at the owner's code review

| Option | For | Against |
| --- | --- | --- |
| ✅ Concrete in the base, from Codex's version | AGENT.md says similar logic is written once in a base class and that classes sharing a public method name share a base class. Codex's version handles the exit code, stderr and UTF-8, so it is the more robust of the two. | Claude Code's behaviour changes: a non-zero exit gives no version, and stderr is read when stdout is empty. `check_available` still reports `installed=True`, so the change only makes the version stricter |
| Keep them abstract and share a mixin | Each adapter keeps its own reading | A mixin is more structure for three small methods, and the base class already holds shared logic |
| Move Claude Code's simpler `_version` instead | No change for Claude Code | Drops the exit code, stderr and encoding handling that Codex has |

**Trade-off:** one slightly stricter behaviour for Claude Code, accepted by the approved brief of K13, against two copies the next adapters (T1.08, T1.09, T1.12) would otherwise have made.

**Revisit when:** a tool needs a version reading that the shared one cannot give: it overrides `_version` for itself.

## <a id="d13"></a>📜 D13: Data the base needs from each adapter

**Chosen:** `TIER_MODELS` and `FORBIDDEN_ACTIONS` declared without a value, like `ID`; `VERSION_OPTION` and `VERSION_TIMEOUT_S` with defaults, Codex overriding the timeout to 10 seconds · **Where:** [`ai_tool_adapter.py:59-62`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L59-L62), [`codex_adapter.py:133`](../../../src/hscaffold/adapters/ai/codex/codex_adapter.py#L133) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ No value for the two data, defaults for the two version settings | An adapter that forgets its data fails with an `AttributeError`, not with an empty list that looks valid. The defaults are the values Claude Code already used (`--version`, 30 seconds) | The failure comes at use, not at class creation |
| Empty defaults in the base | The base alone would work | A forgotten `TIER_MODELS` would make every tier unknown, a forgotten `FORBIDDEN_ACTIONS` would forbid nothing, silently |

**Trade-off:** a loud failure for an adapter that forgets its data.

**Revisit when:** a check at class creation is wanted instead of an `AttributeError` at use.

## <a id="d14"></a>📜 D14: How `CodexAdapter` gets its logger

**Chosen:** `super().__init__(executable, logger)` · **Where:** [`codex_adapter.py:142`](../../../src/hscaffold/adapters/ai/codex/codex_adapter.py#L142) · **Source:** FIX-K09+K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Pass the logger last to the base | Reuses the base's assignment with no duplicate code, and satisfies the `logger-argument` scanner as `ClaudeCodeAdapter` does | None noted |
| Assign `self.logger` in the subclass | Explicit | Duplicates the base, which now owns the logger |

**Trade-off:** none noted.

**Revisit when:** the base class stops owning the logger.

## <a id="d15"></a>📜 D15: Version tests

**Chosen:** `a_version_script` writes a real executable script with a `sys.executable` shebang, from stdout, stderr and an exit code · **Where:** [`test_ai_tool_adapter.py:43-54`](../../../tests/adapters/ai/test_ai_tool_adapter.py#L43-L54) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ A helper in the test file | A real process, as AGENT.md asks (no `unittest.mock`); keeps the new tests short; like the existing `a_file` | A module-level helper function beside the class |
| Extend the `stand_in_executable` fixture of `conftest.py` | One shared fixture | That file was not among the task's files |
| Mock `subprocess` | Fast | Forbidden by AGENT.md |

**Trade-off:** a helper in the test file for a task limited to its own files.

**Revisit when:** a later pass moves it to a `helpers.py` (as in D11).

## <a id="d16"></a>📜 D16: Tests that no adapter writes the helpers again

**Chosen:** one test parametrised over the adapter class and the method name, 6 cases · **Where:** [`test_ai_tool_adapter.py:280-282`](../../../tests/adapters/ai/test_ai_tool_adapter.py#L280-L282) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Parametrised | Each failure names its adapter and method | More cases |
| One test per adapter that loops over the names | Fewer cases | A failure does not say which name failed |

The copy test calls the private `_tier_models()` directly ([`test_ai_tool_adapter.py:234`](../../../tests/adapters/ai/test_ai_tool_adapter.py#L234)), because it is the only way to see that the dictionary returned is a copy; the brief pins it. Testing only through `model_for_tier` was the alternative.

**Trade-off:** a private method is tested.

**Revisit when:** the shared methods become public, or the copy is no longer worth a test.

## <a id="d17"></a>📜 D17: Shared documentation

**Chosen:** the shared logic is described in [`src/hscaffold/adapters/ai/README.md`](../../../src/hscaffold/adapters/ai/README.md); the [`claude_code`](../../../src/hscaffold/adapters/ai/claude_code/README.md) and [`codex`](../../../src/hscaffold/adapters/ai/codex/README.md) READMEs point to it for the version. The Claude Code class diagram shows `_version`, `_tier_models` and `forbidden_actions` in the `AiToolAdapter` box, and `FORBIDDEN_ACTIONS` in its own · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Describe once, link from each adapter | Less duplication; `readmes.py check` requires the root shape, and the ai README was a stub | A reader of one adapter README follows a link to learn where `_version` lives |
| Repeat the explanation in each README | Each reads alone | Three copies to keep equal |
| Leave the diagram as it was, since the methods are not the adapter's own | Shorter box | Hides where each method comes from |

**Trade-off:** a longer diagram box and a link to follow.

**Revisit when:** the follow-up on the ai README (private marks, forbidden-actions wording) is done.

## 🧐 Assumptions behind the choices

- The version is stripped of surrounding whitespace, as the existing adapters do: supports [D3](#d3) and [D12](#d12).
- The stand-in version executables are scripts with a `sys.executable` shebang, so no mock is used: supports [D15](#d15).
- `ClaudeCodeAdapter` now uses the base's stricter `_version`, as the approved brief of K13 asks: supports [D12](#d12).
- The Claude Code timeout stays at the base default of 30 seconds, the value it had: supports [D13](#d13).
- The ai README is rewritten in the root shape because `readmes.py check` requires it: supports [D17](#d17).
