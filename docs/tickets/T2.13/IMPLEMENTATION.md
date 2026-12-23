# 🎫 T2.13: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Nothing is written before the summary is confirmed, and a refusal leaves the folder as it was (acceptance criteria 1 and 2 of [TICKET.md](TICKET.md)).
- A pending setup is resumed before any question (criterion 3).
- One class and one file per entity, no logic in command classes, match/case on enums, no mocks in tests, at most five Python files per folder ([AGENT.md](../../../AGENT.md)).
- The folder must exist before the confirmation, because the summary and `harness.yaml` need it (the brief pins this).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Clean up the folder when the summary is not confirmed | try/except/finally in `InitFlow.init` | Create the folder only after YES | Folder created early, removed in `finally` |
| [📜 D2](#d2) | Record the folders created | `_create_folder` records the missing paths | `mkdir(parents=True)` with no record | A few more lines |
| [📜 D3](#d3) | Done screen shared by generation and resume | Public `SetupGeneration.finish` | Duplicate it, or a `DoneScreen` class | Larger `SetupGeneration` |
| [📜 D4](#d4) | End of the resume with verification problems | One try block in `SetupInterruption.resume` | A helper for the problems list | Problems computed in two places |
| [📜 D5](#d5) | Branch on the summary answer | match/case on `SummaryChoice` | if/elif | None noted |
| [📜 D6](#d6) | Build `HarnessConfig` from answers | `model_validate` on a kebab-case dict | Snake-case keywords, or `LanguageConfig` objects | Untyped dict |
| [📜 D7](#d7) | Pick the adapter of an AI tool | List comprehension, first match | `next()` with a default, or a loop with break | Builds the whole list |
| [📜 D8](#d8) | Drive the real command in the end-to-end tests | `TerminalSession` on `os.openpty` and `Popen` | `pty.fork`, a pipe | More code than `pty.fork` |
| [📜 D9](#d9) | Wait for the kill moment | Poll `setup.json` every 10 ms | A fixed delay, or waiting for the header | Can miss a very fast step |
| [📜 D10](#d10) | Answer the wizard in the end-to-end tests | Loop over a table of prompts and replies | A fixed sequence of expect/send | An unknown prompt times out |
| [📜 D11](#d11) | Interrupted state in unit tests | Real `SetupPlan` and `SetupSequence.begin` | Hand-written `setup.json`, or a killing runner | More setup code |
| [📜 D12](#d12) | Fake an interrupted stdin | `InterruptedInput` over `io.StringIO` | A console subclass that raises, or `unittest.mock` | Probe's `stdin` replaced after construction |
| [📜 D13](#d13) | Documentation scope | New full-flow section and rewrites of stale text | Only add a section | Larger diff |

## <a id="d1"></a>📜 D1: Clean up the folder when the summary is not confirmed

**Chosen:** try/except KeyboardInterrupt/finally · **Where:** [`src/hscaffold/modules/setup/init_flows/init_flow.py:194-200`](../../../src/hscaffold/modules/setup/init_flows/init_flow.py#L194-L200) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Create early, remove in `finally` | Also covers exceptions from the confirmation | Folder exists during the summary |
| Remove by hand in every exit path | No `finally` | Easy to miss a path |
| Create after YES | Nothing to remove | The summary and `harness.yaml` need the folder (brief) |

**Trade-off:** the folder exists for a while, but BR-F1-01 is kept at the end.

**Revisit when:** the summary no longer needs the folder.

## <a id="d2"></a>📜 D2: Record the folders created

**Chosen:** walk up to the first existing ancestor, outermost first · **Where:** [`src/hscaffold/modules/setup/init_flows/init_flow.py:110`](../../../src/hscaffold/modules/setup/init_flows/init_flow.py#L110) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Record missing paths | Cleanup removes deepest first and only when empty | A few more lines |
| `mkdir(parents=True)` only | Shortest | Nothing says what to remove |

**Trade-off:** a few lines for an exact cleanup.

**Revisit when:** a folder helper exists elsewhere in the engine.

## <a id="d3"></a>📜 D3: Done screen shared by generation and resume

**Chosen:** public `finish` · **Where:** [`src/hscaffold/modules/setup/generations/generation.py:124-156`](../../../src/hscaffold/modules/setup/generations/generation.py#L124-L156) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Public `finish` | Written once, as AGENT.md asks | `SetupGeneration` grows |
| Duplicate in `SetupInterruption` | No change to `SetupGeneration` | Two copies to keep in step |
| A `DoneScreen` class | Single purpose | Named by a worker, with no reason recorded against it (open point) |

**Trade-off:** a larger class for one done screen.

**Revisit when:** the review follow-up on the repeated problems computation is taken.

## <a id="d4"></a>📜 D4: End of the resume with verification problems

**Chosen:** one try block around `SetupResume.resume()` and the match · **Where:** [`src/hscaffold/modules/setup/interruptions/interruption.py:131-153`](../../../src/hscaffold/modules/setup/interruptions/interruption.py#L131-L153) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ One try block | No extra method | The problems list is computed twice |
| A helper for the problems | One computation | One more method |
| A second try around the match | Separates concerns | More nesting |

**Trade-off:** a few duplicated lines. The review lists this as a follow-up.

**Revisit when:** the follow-up is taken, with `finish` computing the problems itself.

## <a id="d5"></a>📜 D5: Branch on the summary answer

**Chosen:** match/case · **Where:** [`src/hscaffold/modules/setup/init_flows/init_flow.py:154`](../../../src/hscaffold/modules/setup/init_flows/init_flow.py#L154) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ match/case | AGENT.md asks for it on enums | None found |
| if/elif | Familiar | Against the rule |

**Trade-off:** none.

**Revisit when:** the rule changes.

## <a id="d6"></a>📜 D6: Build `HarnessConfig` from answers

**Chosen:** `model_validate` on a kebab-case dict · **Where:** [`src/hscaffold/modules/setup/configurations/configuration.py:82`](../../../src/hscaffold/modules/setup/configurations/configuration.py#L82) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ kebab-case dict | `HarnessConfig` accepts it, and `entry()` reuses the model's own validation | Untyped dict |
| Snake-case keywords | Typed | `HarnessConfig` rejects them (`SEHarnessConfigUnknownKey`) |
| `LanguageConfig` objects | Typed | Gives up the model's own str/mapping validation |

**Trade-off:** an untyped dict, kebab-case as D38 asks of data.

**Revisit when:** `HarnessConfig` accepts field names.

## <a id="d7"></a>📜 D7: Pick the adapter of an AI tool

**Chosen:** list comprehension, first match, WARNING and no group when none · **Where:** [`src/hscaffold/modules/setup/previews/preview.py:75`](../../../src/hscaffold/modules/setup/previews/preview.py#L75) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Comprehension | Readable, empty case explicit | Builds the whole list |
| `next()` with a default | No list | Less explicit empty case |
| Loop with break | Stops early | Longer |

**Trade-off:** a small list built for readability.

**Revisit when:** the adapter set is large.

## <a id="d8"></a>📜 D8: Drive the real command in the end-to-end tests

**Chosen:** `os.openpty` and `Popen` with `start_new_session` and a controlling terminal · **Where:** [`tests/e2e/inits/terminal_session.py:18`](../../../tests/e2e/inits/terminal_session.py#L18) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ openpty and Popen | A real SIGINT from Ctrl+C, and `kill()` reaches the process group | A little more code |
| `pty.fork` | Shorter | Terminal and group less explicit |
| `pexpect` | Ready made | Excluded by the brief |
| A pipe | Simple | The wizard refuses it (`SESetupNoTerminalError`) |

**Trade-off:** Linux only (the tests skip elsewhere).

**Revisit when:** the engine supports another platform.

## <a id="d9"></a>📜 D9: Wait for the kill moment

**Chosen:** poll `setup.json` every 10 ms for a step above 1 running · **Where:** [`tests/e2e/inits/test_init_resume.py:12`](../../../tests/e2e/inits/test_init_resume.py#L12) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Poll the state | Tied to the recorded state, no timing guess | A very fast step can be missed |
| A fixed delay | Simple | A guess |
| Wait for the "Generating" header | Simple | Too early to prove a later step |

**Trade-off:** the slow verify step makes it reliable here. The review lists flakiness on fast machines as a follow-up.

**Revisit when:** the test is seen to fail on a fast machine.

## <a id="d10"></a>📜 D10: Answer the wizard in the end-to-end tests

**Chosen:** loop over a table of prompt and reply · **Where:** [`tests/e2e/inits/conftest.py:70`](../../../tests/e2e/inits/conftest.py#L70) · **Source:** K06, with `expect_any` at [`terminal_session.py:104`](../../../tests/e2e/inits/terminal_session.py#L104)

| Option | For | Against |
| --- | --- | --- |
| ✅ Table loop | Tolerates asked or skipped prompts and a changed pack order | An unknown new prompt times out, with the output shown |
| Fixed expect/send pairs | Explicit | Breaks on optional prompts |
| Hard-coded choice numbers | Simple | Breaks when pack order changes |

**Trade-off:** one method beyond the brief's list.

**Revisit when:** the prompts stop varying.

## <a id="d11"></a>📜 D11: Interrupted state in unit tests

**Chosen:** real `SetupPlan` and `SetupSequence.begin` · **Where:** [`tests/setup/launches/test_launch.py`](../../../tests/setup/launches/test_launch.py) · **Source:** K05, K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Real begin | State is what the model writes | More setup code |
| Hand-written `setup.json` | Short | Could drift from the model |
| A runner that is killed | Closer to a kill | K03 chose a deterministic fixture, which exercises no real kill |

**Trade-off:** a real kill is left to the end-to-end suite.

**Revisit when:** the state format changes.

## <a id="d12"></a>📜 D12: Fake an interrupted stdin

**Chosen:** `InterruptedInput(io.StringIO)` · **Where:** [`tests/setup/init_flows/init_flow/conftest.py:21`](../../../tests/setup/init_flows/init_flow/conftest.py#L21) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ A StringIO subclass | Fails at the summary question exactly, nothing mocked | `stdin` replaced after construction, and a `type: ignore[override]` on `readline` |
| A console subclass that raises | Pattern of the wizard tests | Less exact |
| `unittest.mock` | Quick | AGENT.md forbids it |

**Trade-off:** one `type: ignore`, as typeshed gives `readline` bytes.

**Revisit when:** a shared interruption helper exists.

## <a id="d13"></a>📜 D13: Documentation scope

**Chosen:** a full-flow section, rewritten stale text, an `inits/` table and the new folders in the tree · **Where:** [`src/hscaffold/modules/setup/README.md`](../../../src/hscaffold/modules/setup/README.md), [`src/hscaffold/commands/README.md`](../../../src/hscaffold/commands/README.md), [`tests/e2e/README.md`](../../../tests/e2e/README.md) · **Source:** K12, review round 2

| Option | For | Against |
| --- | --- | --- |
| ✅ Rewrite what is stale | The README no longer contradicts the code, and exit codes follow the code (declined resume 0, refused resume 1) | Longer review, flow repeated in two READMEs |
| Add a section only | Small diff | Stale sentences remain |

**Trade-off:** the two READMEs must be kept in step.

**Revisit when:** the flow changes.

## 🧐 Assumptions behind the choices

- A refused summary exits 0 with nothing written: supports [D1](#d1).
- [`src/hscaffold/commands/README.md`](../../../src/hscaffold/commands/README.md) is now K12's file, an ownership fix: supports [D13](#d13).
