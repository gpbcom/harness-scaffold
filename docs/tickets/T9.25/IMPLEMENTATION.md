# 🎫 T9.25: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Every operation that calls the host or Git is a coroutine, and the adapters declare version 2 ([REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) criteria 7 and 8, [I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)).
- No thread, thread pool or `asyncio.run` is left for a Git host operation ([D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), acceptance criteria 2 and 3).
- A project that sets nothing sees the same output, messages and exit codes ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), acceptance criterion 6).
- No async tests: a coroutine runs through `asyncio.run` ([`AGENT.md`](../../../AGENT.md)).
- The project-management adapters and the synchronous HTTP path belong to T9.26, and the general convention rule to T9.28 ([TICKET.md](TICKET.md)).
- At most five Python files in a folder ([`AGENT.md`](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How version 1 adapters are treated | Version 2 only | Support both versions | Version 1 adapters stop loading |
| [📜 D2](#d2) | How callers reach the coroutines | Coroutines up to the command | `asyncio.run` in each caller | Wide diff; Ctrl+C gap |
| [📜 D3](#d3) | Which methods stay synchronous | Sync where no I/O | Everything async | Two shapes in one interface |
| [📜 D4](#d4) | Where the synchronous HTTP path goes | Keep `_send` for PM adapters | Remove it now | Two send paths for a while |
| [📜 D5](#d5) | How claims call a project tool that is not asynchronous | One helper on a thread | Async project tools | Writes and output on the thread |
| [📜 D6](#d6) | Where the version 1 refusal is made | Contract in the adapter | Default in the registry | Plain registry refuses shipped hosts |
| [📜 D7](#d7) | Which default registry `init` and its replay build | Git host contract only | Add the language pack contract | Setup differs from adoption |
| [📜 D8](#d8) | How the doctor sections mix sync and async | Union return type | Async base method | Caller cannot know whether to await |
| [📜 D9](#d9) | How the thread-safety of claims is tested | NetworkTool everywhere | Real adapter and local server | No real HTTP exercised |
| [📜 D10](#d10) | How the absence of threads and loops is checked | Source scan | Convention rule | Indirect calls slip through |
| [📜 D11](#d11) | Where the setup README states the default registry | Both places | One place | Repeated sentence |

## <a id="d1"></a>📜 D1: How version 1 adapters are treated

**Chosen:** Version 2 only: the operations become coroutines in place · **Where:** [`src/hscaffold/extension/adapter/git/host.py:79`](../../../src/hscaffold/extension/adapter/git/host.py#L79) · **Source:** plan, REQ-T01-10 criterion 8

| Option | For | Against |
| --- | --- | --- |
| ✅ Version 2 only | [REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) asks for it (still marked as proposed, taken as written); one code path; nothing is published before this change ([D65](../../specs/06-decisions/distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md)) | Any version 1 adapter stops loading |
| Speak versions 1 and 2, running a version 1 adapter's methods on a thread | Older adapters would keep working | Keeps the thread calls that [D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md) removes, and every caller would need two paths |

**Trade-off:** Compatibility with version 1 is given up for a single awaited path.

**Revisit when:** an external version 1 adapter exists after 1.0.0 and must keep working.

## <a id="d2"></a>📜 D2: How callers reach the coroutines

**Chosen:** Callers become coroutines up to the command, which runs `asyncio.run` once · **Where:** [`src/hscaffold/command/claim.py:86`](../../../src/hscaffold/command/claim.py#L86) · **Source:** plan, D59

| Option | For | Against |
| --- | --- | --- |
| ✅ Coroutines all the way up | [D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md) and acceptance criterion 2 ask for no `asyncio.run` or `to_thread` left for a host operation; the other commands already call `asyncio.run` | The change spreads to about fifty source files and their tests; Ctrl+C at a question behaves differently (see the follow-ups) |
| `asyncio.run` inside each caller | Callers above it would not change | Fails when a loop already runs, and criterion 2 forbids it |

**Trade-off:** A wide diff and a signal-handling gap, in return for one event loop per command.

**Revisit when:** the follow-up on Ctrl+C is done; the choice itself is fixed by the decision.

## <a id="d3"></a>📜 D3: Which methods stay synchronous

**Chosen:** `describe`, the capability and branch checks, the degradations, `pipeline_files` and `issue_form_files` · **Where:** [`tests/contract/git/host/test_interface.py:24-37`](../../../tests/contract/git/host/test_interface.py#L24-L37) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Only methods that call the host or Git are coroutines | Matches acceptance criterion 1; the two file methods only build file descriptions, so their callers do not change | A later adapter that needs the network to build a pipeline cannot await there |
| Make every operation a coroutine | One uniform shape for adapters | Goes beyond REQ-T01-10 and forces callers such as pipeline rendering to change for no I/O |

**Trade-off:** Two shapes in one interface.

**Revisit when:** an adapter must call its host to build pipeline or issue-form files.

## <a id="d4"></a>📜 D4: Where the synchronous HTTP path goes

**Chosen:** The Git host client awaits `_send_async`; the synchronous `_send` stays for the project-management adapters · **Where:** [`src/hscaffold/extension/adapter/http/git.py:267`](../../../src/hscaffold/extension/adapter/http/git.py#L267) · **Source:** plan, TICKET.md assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Leave the shared HTTP client unchanged | The project-management adapters keep working; the roadmap gives the removal to T9.26 | Criterion 7 is met for the Git hosts only |
| Remove the synchronous path now | One HTTP path in the engine | Would pull every project-management adapter into this ticket, which TICKET.md puts out of scope |

**Trade-off:** Two send paths live side by side until T9.26.

**Revisit when:** T9.26 is planned.

## <a id="d5"></a>📜 D5: How claims call a project tool that is not asynchronous

**Chosen:** Await the verification only, then run one synchronous helper per operation with `asyncio.to_thread` · **Where:** [`src/hscaffold/module/board/claim/claim.py:483-531`](../../../src/hscaffold/module/board/claim/claim.py#L483-L531) · **Source:** review fix (FIX-K17+K06+K20)

| Option | For | Against |
| --- | --- | --- |
| ✅ One helper per operation on a thread | One thread hop per operation; the same pattern as the ticket assignee ([`src/hscaffold/module/ticket/assignee/assignee.py:459`](../../../src/hscaffold/module/ticket/assignee/assignee.py#L459)); the tool adapter can run its own `asyncio.run` | The claims file writes and console output run in that thread too |
| One `to_thread` per tool call in the claim item | Keeps console output on the main thread | More hops and more code; not tried |
| Make the project-tool adapters and `ClaimItem` asynchronous | No thread at all | Reaches far outside this task; it is the work of T9.26 |

**Trade-off:** File writes and printing share the worker thread.

**Revisit when:** T9.26 makes the project tools coroutines, then the helpers can be awaited directly.

## <a id="d6"></a>📜 D6: Where the version 1 refusal is made

**Chosen:** In the adapter's contract: set the versions and `INTERFACE_VERSION` to 2, leave the registry unchanged · **Where:** [`src/hscaffold/extension/adapter/git/host.py:137-139`](../../../src/hscaffold/extension/adapter/git/host.py#L137-L139) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Change the Git host contract | The existing registry check ([`src/hscaffold/extension/registry/registry.py:175`](../../../src/hscaffold/extension/registry/registry.py#L175)) already refuses and names the versions; other interfaces are untouched | A plain `Registry()` keeps the default `["1"]` for Git hosts (see the follow-ups) |
| Change the default contract in the registry model | A plain `Registry()` would load the shipped adapters | Outside the ticket's areas; the person's plan change kept the registry unchanged |

**Trade-off:** A trap for new callers that build a registry with no contract.

**Revisit when:** a new caller builds a registry without the Git host contract.

## <a id="d7"></a>📜 D7: Which default registry `init` and its replay build

**Chosen:** `Registry([GitHostAdapter.CONTRACT])` · **Where:** [`src/hscaffold/module/setup/init/init.py:99`](../../../src/hscaffold/module/setup/init/init.py#L99) · **Source:** K21, plan change approved by the person

| Option | For | Against |
| --- | --- | --- |
| ✅ The Git host contract only | Smallest change; the other kinds keep their default contract; also in [`src/hscaffold/module/setup/init/replay/replay.py:95`](../../../src/hscaffold/module/setup/init/replay/replay.py#L95) | Narrower than the adoption default, which also checks language packs against their own contract |
| Also list `LanguagePack.CONTRACT`, as adoption does | Same default as [`src/hscaffold/module/adoption/scan/scan.py:53`](../../../src/hscaffold/module/adoption/scan/scan.py#L53) | Changes the language pack checks of setup, which this ticket does not need |
| Change the default Git host contract inside `Registry` | Fixes every caller at once | Excluded by the task brief |

**Trade-off:** Setup and adoption keep different defaults.

**Revisit when:** the registry default is fixed (follow-up).

## <a id="d8"></a>📜 D8: How the doctor sections mix sync and async

**Chosen:** `DoctorSection.checks` returns a list or an awaitable list · **Where:** [`src/hscaffold/module/lifecycle/doctor/section/section.py:19`](../../../src/hscaffold/module/lifecycle/doctor/section/section.py#L19) · **Source:** read from the diff, after K14 was given the file

| Option | For | Against |
| --- | --- | --- |
| ✅ Union return type | Only the sections that reach the network change | A caller of the base class cannot know whether to await |
| Make the base method `async` | One shape for every section | Every section, `CaptureCheck` included, would have to change |
| Two base classes | Typed precisely | Two hierarchies for one report |

**Trade-off:** A weaker type on the base class.

**Revisit when:** the follow-up is taken, or a third kind of section appears.

## <a id="d9"></a>📜 D9: How the thread-safety of claims is tested

**Chosen:** Override the `stand_in_tool` fixture with `NetworkTool` for every claim test, and add one named test per operation · **Where:** [`tests/module/board/claim/claim/conftest.py:24-27`](../../../tests/module/board/claim/claim/conftest.py#L24-L27) · **Source:** review fix (FIX-K17+K06+K20)

| Option | For | Against |
| --- | --- | --- |
| ✅ Fixture override for all claim tests | Every claim test fails if a tool call returns to the event loop; no network needed | It does not exercise a real HTTP adapter, and the fixture's name does not say what it does |
| `NetworkTool` only in the three new tests | The other tests stay as they were | Covers far fewer paths |
| A real project-management adapter against a local server | Tests the real HTTP client | More set-up; not tried |

**Trade-off:** A simulated network call in place of a real one.

**Revisit when:** a project adapter gets its own end-to-end claim test.

## <a id="d10"></a>📜 D10: How the absence of threads and loops is checked

**Chosen:** A source scan in the contract test · **Where:** [`tests/contract/git/host/test_interface.py:90`](../../../tests/contract/git/host/test_interface.py#L90) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Regex scan in the Git host tests | Guards the files of this ticket now, on three systems in CI | Reads text, so an indirect call would pass; covers only the listed files and `module/` threading of host operations |
| A convention rule with broken fixtures | Covers all of the engine | That is T9.28, out of scope here |

**Trade-off:** A narrower guard than a convention rule.

**Revisit when:** T9.28 lands; the scan can then go.

## <a id="d11"></a>📜 D11: Where the setup README states the default registry

**Chosen:** One sentence in each of the two replay descriptions · **Where:** [`src/hscaffold/module/setup/README.md:70`](../../../src/hscaffold/module/setup/README.md#L70) · **Source:** K23

| Option | For | Against |
| --- | --- | --- |
| ✅ A sentence in both places | Both descriptions stay accurate, see also [`src/hscaffold/module/setup/README.md:371`](../../../src/hscaffold/module/setup/README.md#L371) | The sentence is repeated |
| Only the overview paragraph | No repetition | The replay section would be silent on it |
| Only the replay section | No repetition | The overview would be silent on it |

**Trade-off:** One repeated sentence.

**Revisit when:** the README is restructured.

## 🧐 Assumptions behind the choices

- The `asyncio.to_thread` in `TicketClaim` serves the project-management tool, not a Git host operation, so acceptance criterion 2 still holds: supports [D5](#d5).
