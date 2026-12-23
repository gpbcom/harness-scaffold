# 🎫 T8.02: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A re-run on unchanged specifications leaves the same ids and byte-identical files (AC5 of [TICKET.md](TICKET.md)).
- A refused record names the persona and the ID and the valid ones are still written (AC2, AC3).
- The agent reads the specifications only, and no prompt or answer is logged or quoted (BR-F8-01, AC6).
- The layers, one class per file, the logging and the async-test conventions of [AGENT.md](../../../AGENT.md).
- A command holds no logic and calls a module ([AGENT.md](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the agent is kept off the rest of the project | a temporary export of the specifications outside the project, and a request with the read and search tools only | Run the agent in the project and trust the prompt | A denied read is only what the agent reports in `denied`. |
| [📜 D2](#d2) | Where the adapter is chosen | a private `_adapter_for` in `PersonaFlow` | Reuse `TicketAgent.adapter_for` | A few repeated lines. |
| [📜 D3](#d3) | Sync `personas()` with `asyncio.run` in `_draw` | `asyncio.run` inside the private `_draw`, with `TemporaryDirectory` | Async `personas()` | No async entry for the flow. |
| [📜 D4](#d4) | The retry of an invalid answer | a `for` over `ATTEMPTS_MAX` where a run that does not end done counts as an invalid answer | Two explicit attempts | None beyond the loop shape. |
| [📜 D5](#d5) | What the parse error carries | the YAML error class name only, raised `from None` | Quote the YAML message, chain `from error` | Debugging precision for confidentiality. |
| [📜 D6](#d6) | Where the ERROR log of each refusal sits | an inline ERROR log just before each `raise`, with `_invalid` only building the exception | Log inside `_invalid` | Repetition. |
| [📜 D7](#d7) | Matching and merging with the written personas | dicts of the previous personas by folded spec-name and by id, rebuilt with `model_copy(update=...)` | Nested loops over the previous list | The silent drop in the collision case, left as a follow-up. |
| [📜 D8](#d8) | What a refusal says | the cause of `SEQaContractInvalid`, with a sentence of its own for non-mapping and duplicate-id records, naming the persona | Re-wrap every error | Wording tied to T8.01. |
| [📜 D9](#d9) | Writing the files | skip a file whose bytes are unchanged | Always rewrite | One read per file. |
| [📜 D10](#d10) | Reading `index.yaml` | `yaml.safe_load` plus `PersonaInventory.model_validate`, errors without record values | A second `FleetContract` for the inventory | Less detail in the message. |
| [📜 D11](#d11) | Checking the personas of the inventory | `validate_personas` reuses `QaModel._texts` and `SLUG_PATTERN` and sorts | A local loop | Coupling to the base class. |
| [📜 D12](#d12) | Listing the specification files and copying them | `os.walk` pruning hidden folders; `shutil.copyfile` | `Path.rglob` then filter | Symlinks leaving the folder are copied. |
| [📜 D13](#d13) | The table rendering | widths from all rows with `ljust` then `rstrip`, a private `_row` | `str.format` width specs | Hand-written padding. |
| [📜 D14](#d14) | The command and its group | `QaCommand` builds the `qa` group; `QaPersonasCommand` subclasses `LifecycleCommand` and calls the flow in one statement | Register on the root app directly | A group with one command. |
| [📜 D15](#d15) | Documentation placement | a section on the draw in the module README, a qa section in the command README, the seven citations in each | Only the classes table row | Repetition. For the Code graph paragraph, develop's text was kept word for word so the file merges cleanly, so its node counts describe develop's graph (follow-up). |
| [📜 D16](#d16) | Test stand-in and test layout | a real child process whose state is kept in files of the folder, run with `-c` from a ClassVar string; builders as fixtures in `conftest.py`; a `SnapshotAdapter` that lists the worktree before the run | A pipe or socket to the parent | Long fixtures and tests. |
| [📜 D17](#d17) | Style of the unit tests | parametrised tests for repeated behaviour, `asyncio.run` rather than async tests, real files in `tmp_path`, and the typed helpers (`JsonValue`, `Tuple` ClassVar, `typer.testing.Result`) | One test per case | Failure names are less specific. |
| [📜 D18](#d18) | What the tests assert | a seeded project with `PersonaStore.write` and `SpecBundle.checksum`, a byte snapshot, a fixed old mtime, `registered_groups` and `ErrorReport().guard` checks | Hand-written YAML and checksum | Some test code repeats part of the algorithm (the table alignment test). |

## <a id="d1"></a>📜 D1: How the agent is kept off the rest of the project

**Chosen:** a temporary export of the specifications outside the project, and a request with the read and search tools only · **Where:** [`src/hscaffold/module/qa/persona/flow.py:112-125`](../../../src/hscaffold/module/qa/persona/flow.py#L112-L125), [`src/hscaffold/module/qa/persona/agent/agent.py:92-113`](../../../src/hscaffold/module/qa/persona/agent/agent.py#L92-L113) · **Source:** K18, plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Temporary copy plus `tools=[READ, SEARCH]` | BR-F8-01 asks for isolation; the folder is removed even on failure by `TemporaryDirectory`; tested to lie outside the project | The Claude adapter turns the tools into `--allowedTools`, which does not stop an absolute-path read (follow-up) |
| Run the agent in the project and trust the prompt | No copy | Nothing limits what it reads; AC6 could not hold |
| Enforce the denial in the tool (T8.04 isolated runner) | Real enforcement | Not built yet; named by the reviewer as T8.04's scope |

**Trade-off:** A denied read is only what the agent reports in `denied`.

**Revisit when:** real runs on projects begin, or T8.04 lands.

## <a id="d2"></a>📜 D2: Where the adapter is chosen

**Chosen:** a private `_adapter_for` in `PersonaFlow` · **Where:** [`src/hscaffold/module/qa/persona/flow.py:87-110`](../../../src/hscaffold/module/qa/persona/flow.py#L87-L110) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ `_adapter_for` in the flow | The qa module does not import the ticket module; raises `SEPersonaToolMissing` | Duplicates a few lines |
| Reuse `TicketAgent.adapter_for` | No duplication | Couples two modules and raises `SETicketToolMissing` |

**Trade-off:** A few repeated lines.

**Revisit when:** a shared adapter lookup exists below both modules.

## <a id="d3"></a>📜 D3: Sync `personas()` with `asyncio.run` in `_draw`

**Chosen:** `asyncio.run` inside the private `_draw`, with `TemporaryDirectory` · **Where:** [`src/hscaffold/module/qa/persona/flow.py:112-125`](../../../src/hscaffold/module/qa/persona/flow.py#L112-L125) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Sync method, `asyncio.run` inside | The command stays sync and holds no logic; the folder is removed on failure | The flow cannot be awaited by a caller |
| Async `personas()` | Natural for an async agent | The command would need to run the loop |
| Manual `mkdtemp` and `rmtree` | None named | More code, and cleanup on failure by hand |

**Trade-off:** No async entry for the flow.

**Revisit when:** a caller already in an event loop needs it.

## <a id="d4"></a>📜 D4: The retry of an invalid answer

**Chosen:** a `for` over `ATTEMPTS_MAX` where a run that does not end done counts as an invalid answer · **Where:** [`src/hscaffold/module/qa/persona/agent/agent.py:149-178`](../../../src/hscaffold/module/qa/persona/agent/agent.py#L149-L178) · **Source:** K17, UC-F8-01

| Option | For | Against |
| --- | --- | --- |
| ✅ Loop over `ATTEMPTS_MAX` | One path for both kinds of invalid answer; the count is a constant | Needs the `continue` in an `except` |
| Two explicit attempts | Easy to read | Repeats code; ignores `ATTEMPTS_MAX` |
| A recursive retry | None named | Harder to bound |

**Trade-off:** None beyond the loop shape.

**Revisit when:** the number of attempts must differ by cause.

## <a id="d5"></a>📜 D5: What the parse error carries

**Chosen:** the YAML error class name only, raised `from None` · **Where:** [`src/hscaffold/module/qa/persona/agent/agent.py:115-131`](../../../src/hscaffold/module/qa/persona/agent/agent.py#L115-L131) · **Source:** K17, BR-F8-01

| Option | For | Against |
| --- | --- | --- |
| ✅ Class name, `from None` | The YAML error text quotes the answer, which BR-F8-01 and the test forbid; no answer text reaches logs or the retry prompt | Less precise to debug |
| Quote the YAML message, chain `from error` | Precise | Leaks the answer |

**Trade-off:** Debugging precision for confidentiality.

**Revisit when:** the spec allows a bounded excerpt.

## <a id="d6"></a>📜 D6: Where the ERROR log of each refusal sits

**Chosen:** an inline ERROR log just before each `raise`, with `_invalid` only building the exception · **Where:** [`src/hscaffold/module/qa/persona/agent/agent.py:80-90`](../../../src/hscaffold/module/qa/persona/agent/agent.py#L80-L90) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Inline log before each raise | The `raise-log` convention scanner wants the log just before the raise | One log line repeated |
| Log inside `_invalid` | One line | Fails the scanner |

**Trade-off:** Repetition.

**Revisit when:** the scanner accepts a logging builder.

## <a id="d7"></a>📜 D7: Matching and merging with the written personas

**Chosen:** dicts of the previous personas by folded spec-name and by id, rebuilt with `model_copy(update=...)` · **Where:** [`src/hscaffold/module/qa/persona/roster/roster.py:132-170`](../../../src/hscaffold/module/qa/persona/roster/roster.py#L132-L170) · **Source:** K15, UC-F8-01 alt 3

| Option | For | Against |
| --- | --- | --- |
| ✅ Indexes plus `model_copy` | O(1) lookup; inputs unchanged; ids stay stable; approved status kept | Two drawn personas that map to one previous overwrite each other (follow-up); a duplicate previous name keeps the first |
| Nested loops over the previous list | Simple | Quadratic |
| Mutate the drawn personas | Less copying | Changes the inputs |

**Trade-off:** The silent drop in the collision case, left as a follow-up.

**Revisit when:** a collision is reported or the id rule changes.

## <a id="d8"></a>📜 D8: What a refusal says

**Chosen:** the cause of `SEQaContractInvalid`, with a sentence of its own for non-mapping and duplicate-id records, naming the persona · **Where:** [`src/hscaffold/module/qa/persona/roster/roster.py:98-130`](../../../src/hscaffold/module/qa/persona/roster/roster.py#L98-L130) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse the cause | It already names the persona and the ID; nothing is duplicated and no record value is logged | Messages depend on the contract's wording |
| Re-wrap every error | Uniform text | Duplicates information |
| Raise on the first refusal | Simple | Valid records would not be written (AC2) |

**Trade-off:** Wording tied to T8.01.

**Revisit when:** the contract's messages change.

## <a id="d9"></a>📜 D9: Writing the files

**Chosen:** skip a file whose bytes are unchanged · **Where:** [`src/hscaffold/module/qa/persona/store/store.py:149-183`](../../../src/hscaffold/module/qa/persona/store/store.py#L149-L183) · **Source:** K14, AC5

| Option | For | Against |
| --- | --- | --- |
| ✅ Compare then write | A second run leaves modification times untouched | One extra read per file |
| Always rewrite | Simplest | Changes mtimes and breaks AC5 |

**Trade-off:** One read per file.

**Revisit when:** the folder grows very large.

## <a id="d10"></a>📜 D10: Reading `index.yaml`

**Chosen:** `yaml.safe_load` plus `PersonaInventory.model_validate`, errors without record values · **Where:** [`src/hscaffold/module/qa/persona/store/store.py:120-147`](../../../src/hscaffold/module/qa/persona/store/store.py#L120-L147) · **Source:** K14, K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Direct read | The contract has no inventory entry; no record value in the message | It has its own error wrapping |
| A second `FleetContract` for the inventory | Reuses the contract | Not needed for one small file |

**Trade-off:** Less detail in the message.

**Revisit when:** the contract grows an inventory entry.

## <a id="d11"></a>📜 D11: Checking the personas of the inventory

**Chosen:** `validate_personas` reuses `QaModel._texts` and `SLUG_PATTERN` and sorts · **Where:** [`src/hscaffold/model/module/qa/persona/inventory/inventory.py:58-82`](../../../src/hscaffold/model/module/qa/persona/inventory/inventory.py#L58-L82) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse the helpers | Shares list and strip handling; bool items refused | Depends on a private helper of the base |
| A local loop | Self-contained | Repeats the logic |

**Trade-off:** Coupling to the base class.

**Revisit when:** the base helper changes.

## <a id="d12"></a>📜 D12: Listing the specification files and copying them

**Chosen:** `os.walk` pruning hidden folders; `shutil.copyfile` · **Where:** [`src/hscaffold/module/qa/persona/bundle/bundle.py:56-78`](../../../src/hscaffold/module/qa/persona/bundle/bundle.py#L56-L78), [`src/hscaffold/module/qa/persona/bundle/bundle.py:122-140`](../../../src/hscaffold/module/qa/persona/bundle/bundle.py#L122-L140) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ `os.walk` and `copyfile` | Pruning avoids hidden folders, as `SpecTree.paths` does; bytes only, no metadata | `is_file()` follows symlinks (follow-up) |
| `Path.rglob` then filter | Short | Descends into hidden folders |
| `shutil.copy2` | Keeps metadata | Metadata would leave with the copy |

**Trade-off:** Symlinks leaving the folder are copied.

**Revisit when:** the symlink follow-up is done.

## <a id="d13"></a>📜 D13: The table rendering

**Chosen:** widths from all rows with `ljust` then `rstrip`, a private `_row` · **Where:** [`src/hscaffold/module/qa/persona/table/table.py:35-66`](../../../src/hscaffold/module/qa/persona/table/table.py#L35-L66) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Stdlib `ljust` | No dependency; matches the interface | A little more code |
| `str.format` width specs | Compact | Less readable |
| A table library | Ready made | A new dependency |

**Trade-off:** Hand-written padding.

**Revisit when:** the table gains many more columns.

## <a id="d14"></a>📜 D14: The command and its group

**Chosen:** `QaCommand` builds the `qa` group; `QaPersonasCommand` subclasses `LifecycleCommand` and calls the flow in one statement · **Where:** [`src/hscaffold/command/qa/qa.py:41`](../../../src/hscaffold/command/qa/qa.py#L41), [`src/hscaffold/command/qa/personas.py:50-67`](../../../src/hscaffold/command/qa/personas.py#L50-L67) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Group plus lifecycle command | T8.04 and T8.07 can add commands to the group; shared roots and exit codes; no logic in the command | A group for one command today |
| Register on the root app directly | Fewer files | Later commands would need a group anyway |
| A plain class with its own exit handling | No base | Duplicates the shared handling |

**Trade-off:** A group with one command.

**Revisit when:** never, unless the QA commands are cut.

## <a id="d15"></a>📜 D15: Documentation placement

**Chosen:** a section on the draw in the module README, a qa section in the command README, the seven citations in each · **Where:** [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md), [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ Dedicated sections | Each page stands alone; the command README stays the one place for each group | Longer pages; repeated exit codes |
| Only the classes table row | Short | Hides the mechanism |

**Trade-off:** Repetition. For the Code graph paragraph, develop's text was kept word for word so the file merges cleanly, so its node counts describe develop's graph (follow-up).

**Revisit when:** the graph paragraph is recounted.

## <a id="d16"></a>📜 D16: Test stand-in and test layout

**Chosen:** a real child process whose state is kept in files of the folder, run with `-c` from a ClassVar string; builders as fixtures in `conftest.py`; a `SnapshotAdapter` that lists the worktree before the run · **Where:** [`tests/module/qa/persona/fake/adapter.py:28-45`](../../../tests/module/qa/persona/fake/adapter.py#L28-L45), [`tests/module/qa/persona/flow/helpers.py:15`](../../../tests/module/qa/persona/flow/helpers.py#L15), [`tests/module/qa/persona/flow/conftest.py`](../../../tests/module/qa/persona/flow/conftest.py) · **Source:** K04, K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Child process with JSON-lines files | Multi-line prompts stay intact; standard library only; the working folder is the one `AgentRun` used; no mocks (AGENT.md) | Concurrent runs would race on the counter; sequential here |
| A pipe or socket to the parent | None named | More machinery |
| A separate script file | None named | Breaks one class per file |
| A builder class in `helpers.py` | Fewer fixture parameters | Two classes in one file |

**Trade-off:** Long fixtures and tests.

**Revisit when:** personas run in parallel.

## <a id="d17"></a>📜 D17: Style of the unit tests

**Chosen:** parametrised tests for repeated behaviour, `asyncio.run` rather than async tests, real files in `tmp_path`, and the typed helpers (`JsonValue`, `Tuple` ClassVar, `typer.testing.Result`) · **Where:** [`tests/module/qa/persona/roster/test_roster.py:15-50`](../../../tests/module/qa/persona/roster/test_roster.py#L15-L50), [`tests/module/qa/persona/agent/test_agent.py`](../../../tests/module/qa/persona/agent/test_agent.py) · **Source:** K01, K03, K06, K08, K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Parametrise, `asyncio.run`, typed helpers | Matches the sibling tests and the async-test convention; mypy passes with no `type: ignore` on helpers | A little more boilerplate |
| One test per case | Clearer failure names | Longer files |
| `pytest-asyncio` tests | Less boilerplate | Forbidden by the async-test convention |

**Trade-off:** Failure names are less specific.

**Revisit when:** the convention changes.

## <a id="d18"></a>📜 D18: What the tests assert

**Chosen:** a seeded project with `PersonaStore.write` and `SpecBundle.checksum`, a byte snapshot, a fixed old mtime, `registered_groups` and `ErrorReport().guard` checks · **Where:** [`tests/command/qa/test_personas.py`](../../../tests/command/qa/test_personas.py), [`tests/module/qa/persona/store/test_store.py:80`](../../../tests/module/qa/persona/store/test_store.py#L80) · **Source:** K05, K07, K09, K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Real seed, byte snapshot, fixed old mtime | Faithful to the on-disk format; the mtime check cannot pass by accident; the printed text and exit code are what a user sees | Depends on the store and bundle interfaces |
| Hand-written YAML and checksum | Independent | Drifts from the real format |
| Compare mtimes directly | Simpler | Passes by accident on a coarse clock |

**Trade-off:** Some test code repeats part of the algorithm (the table alignment test).

**Revisit when:** the store format changes.

## 🧐 Assumptions behind the choices

- The adapter is chosen in `PersonaFlow`, not through `TicketAgent`: supports [D2](#d2).
- The parse error is passed as its class name only: supports [D5](#d5).
- Records whose id matches but whose name differs are the same persona: supports [D7](#d7).
- `index.yaml` is read directly with `yaml.safe_load`: supports [D10](#d10).
- The stand-in adapter runs a real child process through `AgentRun`: supports [D16](#d16).
- The temporary export is outside the project and removed after the run: supports [D1](#d1).
- The Code graph paragraph keeps develop's text: supports [D15](#d15).
