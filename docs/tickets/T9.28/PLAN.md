# 🎫 T9.28: The rules of the agent calls and the runnables

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md)
- [📌 REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)
- [📌 REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md)
- [📌 REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)
- [📜 D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)
- [📌 REQ-T01-06: The engine's code follows the source project's AGENT.md](../../specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)
- [Coding rules](../../technical/coding-rules.md#the-convention-tests)
- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.28 adds the convention rules of the agent calls and the runnables. Its rules are in `tests/convention/` and `AGENT.md`. It also removes the 14 calls of `src/` and `packaging/` that the extended rule refuses on the development branch, so the rule lands green with no exemption.

- **Extended `process-runnable` rule.** It now covers network calls, threads, pools, `to_thread` and `run_in_executor`, and reads `packaging/` as well as `src/hscaffold/`. Only `TelemetryWorker`, in `src/hscaffold/module/telemetry/worker/worker.py`, may start a thread.
- **New `agent-run-path` rule.** It covers REQ-T06-20 criterion 8 and REQ-T06-21 criterion 7.
- **New `async-sleep` rule.** It covers REQ-T01-09 criterion 8.

**One broken fixture per form.** "Each form has its broken fixture", so a `ConventionRule` gains `forms`, a tuple of `RuleForm` (a new class in `catalog/form.py`). Each form's broken files go in `fixtures/<rule>/<form>/`, and `test_broken_fixtures.py` checks that each form fails exactly once with its own culprit.

**Where the new files go.**
- `tests/convention/scanner/lifecycle` already holds 5 of 5 files, so `ProcessScanner` stays where it is and is extended in place. That means no renames and no importer changes.
- The new scanners go in new topic folders: `scanner/agent/run_path.py` and `scanner/coroutine/sleep.py`.
- The resolver they share, `CallTarget`, goes in `scanner/call/` with its test. `base/` would otherwise reach 6 files.

**Order of work.**
- Wave 1: eleven test-writer tasks (the `CallTarget` test, the forms test, the fixtures of the three rules, and the tests of the conversions: the lock wait, the steps that must hand no work to a thread, the webhook sink, the status, the packaging runnables and the wheel installer).
- Wave 2: `CallTarget`, the catalog model, the `agent-run-path` scanner, `FileLock.wait`, the packaging runnables, and the conversions of the webhook sink, the scratch areas, the release files, the assignee and the status.
- Wave 3: the `async-sleep` scanner, the finish lock and the wheel installer.
- Wave 4: the extended process scanner, once every breach is gone, and the READMEs of the changed folders.
- Wave 5: the catalog entries with the `AGENT.md` rows.
- Wave 6: the `tests/convention/README.md` update.

**The extended rule fails the current tree on 14 calls, and this ticket removes them (your decision).** Threads are removed, not wrapped, since REQ-T01-10 criterion 2 and D59 refuse a thread even inside an `AsyncRunnable`: blocking file work and the assignee's questions run on the event loop, the finish lock is awaited with a new `FileLock.wait`, and `TicketStatus` awaits Git with no pool. The network and process calls get runnables: the webhook sends through `HttpExchange`, and the wheel installer downloads and runs through `PackageDownload` and `PackagingProcess` of `core/packaging/`. Every site and its task is under Assumptions. T9.28 also owns the READMEs of `engine/orchestrator`, `module/board` and `module/ticket`, so it starts once T9.37 and T9.49 are merged.

The `agent-run-path` and `async-sleep` rules find nothing on the current tree.

## 🧐 Assumptions

- REQ-T01-09, REQ-T01-10, REQ-T06-20 and REQ-T06-21 are "proposed, waiting for the owner's confirmation of its (Proposed) items": the rule names `agent-run-path` and `async-sleep` are taken as written there.
- The ticket graph makes T9.26 a prerequisite, and it has no ticket folder yet: the rules land once it is merged.
- The roadmap asks that the development branch pass every rule with no breach, but the ticket's areas hold no file of `src/` or `packaging/`. A text search of the current tree finds calls the rules as worded would refuse, some outside the areas of T9.26 (among them `asyncio.to_thread` in `module/ticket/` and `engine/orchestrator/`, `ThreadPoolExecutor` in `module/ticket/progress/status/`, `urlopen` in `packaging/marketplaces/wheel.py`, in the webhook sink and in the telemetry delivery). The specifications do not say which ticket fixes them or whether any is allowed: the most conservative option is that the rules add no exemption beyond the telemetry runnable, and the plan lists each breach for the person to decide.
- Criterion 2 of REQ-T01-10 allows only the class of criterion 9 to start a thread: the rule names that class as the code has it.
- REQ-T06-21 criterion 7 says the `TIER` constants are held by the rule of REQ-T06-20: the `agent-run-path` rule is taken to fail a `TIER` constant in `module/` too.
- The extended process-runnable rule refuses 14 calls on the development branch (paths below src/hscaffold/ unless they start with packaging/); T9.26 already removed the others. The person decided that T9.28 fixes them, with no exemption:
- engine/orchestrator/notify/sink/webhook/webhook.py: urlopen and asyncio.to_thread (K20);
- engine/orchestrator/worktree/scratch/empty/empty.py and unisolated/unisolated.py: asyncio.to_thread (K21);
- module/board/release/publish/index/folder/folder.py (2) and module/board/release/release.py: asyncio.to_thread (K22);
- module/ticket/assignee/assignee.py (2): asyncio.to_thread, and module/ticket/progress/status/status.py: ThreadPoolExecutor (K23);
- module/ticket/finish/finish.py and module/ticket/finish/fixup/fixup.py: asyncio.to_thread (K24);
- packaging/marketplaces/wheel.py: subprocess.run and urllib.request.urlopen (K26).
- Threads are removed, not wrapped: REQ-T01-10 criterion 2 and D59 refuse a thread form anywhere but in TelemetryWorker, even inside an AsyncRunnable. Only the network and process calls get a runnable.
- Blocking file work runs directly on the event loop (K21, K22): the empty-folder listing, the project digest, one published file's checksum and the release documents. UnisolatedFolder then digests the whole project on the loop, which happens only outside Git (REQ-T06-23).
- The assignee's questions are asked on the event loop (K23), as every other ConfirmPrompt of module/ and engine/ already is.
- The lock wait is a new coroutine FileLock.wait in core (K19), not a runnable. The other blocking acquire calls stay, since their time.sleep sits in a sync method that neither rule refuses.
- The webhook keeps urlopen's proxy behaviour with trust_env=True (D47). A status of 300 or more now fails the sink, because HttpExchange follows no redirect.
- The wheel installer must run before the engine is installed and import only the standard library, so the bundle carries the engine files its runnables need (hscaffold/core/runnable/ and the two new runnables of core/packaging/, all standard library only) beside wheel.py. The bundle tree of test_build.py (REQ-T10-09) changes, and the standard-library test becomes "the standard library plus the carried files", proven with python -S.
- PackageDownload uses urllib, not HttpExchange, because httpx is absent when the installer runs; REQ-T01-10 criterion 4 is read as not covering this pre-install download.
- The runnables go in core/packaging/, and PackagingProcess is pulled out of RegistryListing so the child-process logic is written once (D36); RegistryListing's API is unchanged.
- The only public names that change are TicketStatus.record_stop and TicketStatus.sources, which become coroutines; their only importer outside the file is the status test, owned by K16.
- check_plan.py wants an owner for the README of each project folder above a changed file, so K28 owns the READMEs of engine/orchestrator and module/ticket (held by T9.49) and module/board (held by T9.37): T9.28 waits for both. The container READMEs are left to the run (TKT-29).
- Wave 1 holds 11 test-writers and a run starts at most 8 agents at once (TKT-4), so 3 wait for a slot.
- Network calls inside an AsyncRunnable stay allowed (REQ-T01-10 criterion 1): HttpExchange, ProxyProbe, EgressProxy and TelemetryDelivery give no breach.
- "Each form has its broken fixture" is met with one sub-folder per form, fixtures/<rule>/<form>/. ConventionRule gains forms: Tuple[RuleForm, ...] and cases(), and test_broken_fixtures.py checks each form. For a rule with forms, the rule's culprit is a text that every form's breach also holds.
- The form folders below tests/convention/fixtures/<rule>/ are named in kebab case, as the rule folders already are. The folder-names rule leaves the fixtures out.
- Placement of new files: tests/convention/scanner/lifecycle holds 5 of 5 files, so ProcessScanner is extended in place, which means no rename and no importer change. The new scanners go in new topic folders (scanner/agent/run_path.py and scanner/coroutine/sleep.py). The shared resolver CallTarget goes in scanner/call/target.py with its test beside it, because tests/convention/base/ would otherwise reach 6 files.
- ProcessPoolExecutor is judged with the threads under the one TelemetryWorker allowance, as REQ-T01-10 criterion 2 lists it with them.
- run_in_executor is recognised by its method name on any receiver.
- The thread allowance is the class TelemetryWorker at src/hscaffold/module/telemetry/worker/worker.py, by path and name. A class of the same name elsewhere is refused.
- Process and network calls are judged per top-level class, as the process check is today. Threads are refused anywhere in a file, even in an AsyncRunnable.
- agent-run-path: a "call" is an ast.Call whose called name is AgentRunFactory, AgentRun or AgentRequest; attribute reads (AgentRun.STATUS_KEY) and annotations are not calls. "Naming" uses exact names, so AgentToolSet is not AgentTool, and it is reported once per file and name, at the first line. A TIER constant is a class-level assignment named exactly TIER in module/, as the ticket assumes from REQ-T06-21 criterion 7. On the current tree the rule finds nothing.
- async-sleep: a call is refused when it resolves to time.sleep (through `import time` or `from time import sleep`) and its nearest enclosing function is an async def. A sync def nested in an async def is not judged. On the current tree the rule finds nothing.
- The AGENT.md rows are written by K11, the implementer that adds the catalog entries, because test_agent_md.py ties the two and no doc-writer scope covers AGENT.md. Only the Harness-Scaffold section above the first --- changes.
- tests/README.md is taken to be a container README and is left to the run (TKT-29). Only tests/convention/README.md is updated, and no .graphify/ folder is touched.
- No relayed user request was given to the planner; nothing was changed beyond this plan.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18) | 8 of 11 |
| 2 | [K06](#k06), [K07](#k07), [K09](#k09), [K19](#k19), [K20](#k20), [K21](#k21), [K22](#k22), [K23](#k23), [K25](#k25) | 8 of 9 |
| 3 | [K10](#k10), [K24](#k24), [K26](#k26) | 3 of 3 |
| 4 | [K27](#k27), [K28](#k28) | 2 of 2 |
| 5 | [K30](#k30) | 1 of 1 |
| 6 | [K08](#k08) | 1 of 1 |
| 7 | [K11](#k11) | 1 of 1 |
| 8 | [K29](#k29) | 1 of 1 |
| 9 | [K12](#k12) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of CallTarget, the call resolver the scanners share | 🧪 test-writer | none | [K06](#k06) |
| 1 | [K02](#k02) Broken-fixture test for rules with several forms | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K03](#k03) Broken fixtures of the extended process-runnable rule, one per form | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K04](#k04) Broken fixtures of the agent-run-path rule, one per form | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K05](#k05) Broken fixtures of the async-sleep rule, one per form | 🧪 test-writer | none | [K10](#k10) |
| 2 | [K06](#k06) CallTarget and the packaging files of RuleScanner | 🐍 implementer | [K01](#k01) | [K08](#k08), [K10](#k10) |
| 2 | [K07](#k07) RuleForm and the forms of ConventionRule | 🐍 implementer | [K02](#k02) | [K11](#k11) |
| 2 | [K09](#k09) AgentRunPathScanner, the agent-run-path rule | 🐍 implementer | [K04](#k04) | [K11](#k11) |
| 6 | [K08](#k08) Extend ProcessScanner to network calls, threads and packaging/ | 🐍 implementer | [K03](#k03), [K06](#k06), [K20](#k20), [K21](#k21), [K22](#k22), [K23](#k23), [K24](#k24), [K26](#k26), [K30](#k30) | [K11](#k11) |
| 3 | [K10](#k10) AsyncSleepScanner, the async-sleep rule | 🐍 implementer | [K05](#k05), [K06](#k06) | [K11](#k11) |
| 7 | [K11](#k11) Catalog entries of the three rules and their rows in AGENT.md | 🐍 implementer | [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10) | [K12](#k12), [K29](#k29) |
| 9 | [K12](#k12) Update the README of tests/convention | 📝 doc-writer | [K11](#k11), [K29](#k29) | none |
| 1 | [K13](#k13) Tests of FileLock.wait, the lock wait that holds no thread | 🧪 test-writer | none | [K19](#k19), [K24](#k24) |
| 1 | [K14](#k14) Tests that pin the steps that must hand no work to a thread, and their stand-in executor | 🧪 test-writer | none | [K21](#k21), [K22](#k22), [K23](#k23) |
| 1 | [K15](#k15) Tests of the webhook sink sending through HttpExchange | 🧪 test-writer | none | [K20](#k20) |
| 1 | [K16](#k16) Tests of TicketStatus finding the common Git folder as a coroutine | 🧪 test-writer | none | [K23](#k23) |
| 1 | [K17](#k17) Tests of PackagingProcess and PackageDownload, the runnables of core/packaging the installer runs | 🧪 test-writer | none | [K25](#k25), [K30](#k30) |
| 1 | [K18](#k18) Tests of the wheel installer carrying the engine files it runs, and of the bundle | 🧪 test-writer | none | [K26](#k26) |
| 2 | [K19](#k19) FileLock.wait, the lock wait of core that holds no thread | 🐍 implementer | [K13](#k13) | [K24](#k24) |
| 2 | [K20](#k20) WebhookSink sends through HttpExchange, with no urlopen and no thread | 🐍 implementer | [K15](#k15) | [K08](#k08), [K28](#k28) |
| 2 | [K21](#k21) EmptyFolder and UnisolatedFolder read their folders on the event loop, with no thread | 🐍 implementer | [K14](#k14) | [K08](#k08), [K28](#k28) |
| 2 | [K22](#k22) FolderIndex and ReleaseFlow read and write their files on the event loop, with no thread | 🐍 implementer | [K14](#k14) | [K08](#k08), [K28](#k28) |
| 2 | [K23](#k23) TicketAssignee asks on the event loop, and TicketStatus awaits Git with no thread pool | 🐍 implementer | [K14](#k14), [K16](#k16) | [K08](#k08), [K28](#k28) |
| 3 | [K24](#k24) TicketFinish and TicketFixup await the finish lock with FileLock.wait | 🐍 implementer | [K13](#k13), [K19](#k19) | [K08](#k08), [K28](#k28) |
| 2 | [K25](#k25) PackagingProcess, PackageDownload and their factories in core/packaging; RegistryListing on PackagingProcess | 🐍 implementer | [K17](#k17) | [K26](#k26), [K27](#k27), [K30](#k30) |
| 3 | [K26](#k26) WheelInstall runs its download and its command as runnables, and the bundle carries the engine files they need | 🐍 implementer | [K18](#k18), [K25](#k25) | [K08](#k08), [K27](#k27) |
| 4 | [K27](#k27) Update the READMEs of packaging/marketplaces and core/packaging | 📝 doc-writer | [K25](#k25), [K26](#k26) | [K30](#k30) |
| 4 | [K28](#k28) Update the READMEs of engine/orchestrator, module/board and module/ticket | 📝 doc-writer | [K20](#k20), [K21](#k21), [K22](#k22), [K23](#k23), [K24](#k24) | none |
| 8 | [K29](#k29) AGENT.md rows of the process-runnable, agent-run-path and async-sleep rules | 📝 doc-writer | [K11](#k11) | [K12](#k12) |
| 5 | [K30](#k30) PackageDownload makes its network calls directly, with no thread | 🐍 implementer | [K25](#k25), [K17](#k17), [K27](#k27) | [K08](#k08) |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of CallTarget, the call resolver the scanners share"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Broken-fixture test for rules with several forms"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Broken fixtures of the extended process-runnable rule, one per form"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Broken fixtures of the agent-run-path rule, one per form"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Broken fixtures of the async-sleep rule, one per form"]:::test_writer
    K13["K13 · 🧪 test-writer<br/>Tests of FileLock.wait, the lock wait that holds no thread"]:::test_writer
    K14["K14 · 🧪 test-writer<br/>Tests that pin the steps that must hand no work to a thread, and their stand-in executor"]:::test_writer
    K15["K15 · 🧪 test-writer<br/>Tests of the webhook sink sending through HttpExchange"]:::test_writer
    K16["K16 · 🧪 test-writer<br/>Tests of TicketStatus finding the common Git folder as a coroutine"]:::test_writer
    K17["K17 · 🧪 test-writer<br/>Tests of PackagingProcess and PackageDownload, the runnables of core/packaging the installer runs"]:::test_writer
    K18["K18 · 🧪 test-writer<br/>Tests of the wheel installer carrying the engine files it runs, and of the bundle"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K06["K06 · 🐍 implementer<br/>CallTarget and the packaging files of RuleScanner"]:::implementer
    K07["K07 · 🐍 implementer<br/>RuleForm and the forms of ConventionRule"]:::implementer
    K09["K09 · 🐍 implementer<br/>AgentRunPathScanner, the agent-run-path rule"]:::implementer
    K19["K19 · 🐍 implementer<br/>FileLock.wait, the lock wait of core that holds no thread"]:::implementer
    K20["K20 · 🐍 implementer<br/>WebhookSink sends through HttpExchange, with no urlopen and no thread"]:::implementer
    K21["K21 · 🐍 implementer<br/>EmptyFolder and UnisolatedFolder read their folders on the event loop, with no thread"]:::implementer
    K22["K22 · 🐍 implementer<br/>FolderIndex and ReleaseFlow read and write their files on the event loop, with no thread"]:::implementer
    K23["K23 · 🐍 implementer<br/>TicketAssignee asks on the event loop, and TicketStatus awaits Git with no thread pool"]:::implementer
    K25["K25 · 🐍 implementer<br/>PackagingProcess, PackageDownload and their factories in core/packaging; RegistryListing on PackagingProcess"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K10["K10 · 🐍 implementer<br/>AsyncSleepScanner, the async-sleep rule"]:::implementer
    K24["K24 · 🐍 implementer<br/>TicketFinish and TicketFixup await the finish lock with FileLock.wait"]:::implementer
    K26["K26 · 🐍 implementer<br/>WheelInstall runs its download and its command as runnables, and the bundle carries the engine files they need"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K27["K27 · 📝 doc-writer<br/>Update the READMEs of packaging/marketplaces and core/packaging"]:::doc_writer
    K28["K28 · 📝 doc-writer<br/>Update the READMEs of engine/orchestrator, module/board and module/ticket"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K30["K30 · 🐍 implementer<br/>PackageDownload makes its network calls directly, with no thread"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K08["K08 · 🐍 implementer<br/>Extend ProcessScanner to network calls, threads and packaging/"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Catalog entries of the three rules and their rows in AGENT.md"]:::implementer
  end
  subgraph W8["Wave 8"]
    direction TB
    K29["K29 · 📝 doc-writer<br/>AGENT.md rows of the process-runnable, agent-run-path and async-sleep rules"]:::doc_writer
  end
  subgraph W9["Wave 9"]
    direction TB
    K12["K12 · 📝 doc-writer<br/>Update the README of tests/convention"]:::doc_writer
  end
  K01 --> K06
  K02 --> K07
  K04 --> K09
  K03 --> K08
  K06 --> K08
  K20 --> K08
  K21 --> K08
  K22 --> K08
  K23 --> K08
  K24 --> K08
  K26 --> K08
  K30 --> K08
  K05 --> K10
  K06 --> K10
  K07 --> K11
  K08 --> K11
  K09 --> K11
  K10 --> K11
  K11 --> K12
  K29 --> K12
  K13 --> K19
  K15 --> K20
  K14 --> K21
  K14 --> K22
  K14 --> K23
  K16 --> K23
  K13 --> K24
  K19 --> K24
  K17 --> K25
  K18 --> K26
  K25 --> K26
  K25 --> K27
  K26 --> K27
  K20 --> K28
  K21 --> K28
  K22 --> K28
  K23 --> K28
  K24 --> K28
  K11 --> K29
  K25 --> K30
  K17 --> K30
  K27 --> K30
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of CallTarget, the call resolver the scanners share

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K06](#k06) |

**Files** (only this task may change them in its wave):

- `tests/convention/scanner/call/test_target.py`

**Done when:** `uv run pytest --collect-only -q tests/convention/scanner/call/test_target.py` fails only on the import of `tests.convention.scanner.call.target`, which is not written yet, and `uv run ruff check tests/convention/scanner/call/test_target.py` passes.

**Brief:**

~~~~text
Write `TestCallTarget` in `tests/convention/scanner/call/test_target.py`: the tests of `CallTarget`, the class that resolves a call of a parsed module to the dotted name its imports give it. The extended `process-runnable` rule and the `async-sleep` rule rely on it to recognise `urllib.request.urlopen`, `http.client.HTTPConnection`, `httpx.AsyncClient`, `socket.socket`, `threading.Thread`, `concurrent.futures.ThreadPoolExecutor`, `asyncio.to_thread`, `time.sleep` and the rest, whatever way they are imported.

Specifications:
- REQ-T01-10, criteria 1 and 2: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md
- REQ-T01-09, criterion 8: docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md
- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md

How to write the tests:
- Build each case from a small source string with `ast.parse`. Take the call with `next(node for node in ast.walk(tree) if isinstance(node, ast.Call))`, or pick it out by its line, then assert `CallTarget(tree).dotted(call)`.
- Cover every import form the interface lists, using `pytest.mark.parametrize` for the cases of one behaviour. These include `import a.b`, `import a.b as x`, `from a.b import c`, `from a.b import c as d` and `from a import b`, then `b.c()`.
- Cover the `None` cases: an unbound root, a relative import, `self.x.y()`, and the outer call of `asyncio.get_running_loop().run_in_executor(...)`.
- Name tests as sentences, for example `test_a_name_imported_from_a_module_resolves_to_its_full_path`.
- Follow AGENT.md's Tests section: one `Test<Subject>` class, no `__init__.py`, no mocks.

The module `tests.convention.scanner.call.target` does not exist yet, so the only collection error you may report is its import.

Interface (the tests and the code meet on it): Module `tests/convention/scanner/call/target.py`, imported as `from tests.convention.scanner.call.target import CallTarget`.

```python
class CallTarget:  # no base class
    """The dotted name each call of one module resolves to, through the module's imports."""

    def __init__(self, tree: ast.Module) -> None: ...
    def dotted(self, call: ast.Call) -> Optional[str]: ...
```

`dotted(call)` reads every `ast.Import` and `ast.ImportFrom` of the tree, wherever it sits, and resolves the called expression. The expression must be a chain of `ast.Attribute` ending on an `ast.Name`.
- `import a.b` binds `a`: `a.b.c(...)` gives `"a.b.c"`, and `a.c(...)` gives `"a.c"`. For example, `import socket` then `socket.socket(...)` gives `"socket.socket"`, and `import http.client` then `http.client.HTTPConnection(...)` gives `"http.client.HTTPConnection"`.
- `import a.b as x` binds `x` to `a.b`: `x.c(...)` gives `"a.b.c"`.
- `from a.b import c` gives `c(...)` as `"a.b.c"`, and `from a.b import c as d` gives `d(...)` as `"a.b.c"`. For example, `from urllib.request import urlopen` then `urlopen(...)` gives `"urllib.request.urlopen"`, and `from time import sleep` then `sleep(1)` gives `"time.sleep"`.
- `from a import b` then `b.c(...)` gives `"a.b.c"`. For example, `from concurrent import futures` then `futures.ThreadPoolExecutor()` gives `"concurrent.futures.ThreadPoolExecutor"`.
- These give `None`:
  - a call whose root name no import binds (`print()`, `run()`, `self.client.get()`);
  - a name bound only by a relative import (`from . import x`);
  - a call whose chain does not end on a name: for `asyncio.get_running_loop().run_in_executor(None, f)` the outer call gives `None`, while the inner `asyncio.get_running_loop()` gives `"asyncio.get_running_loop"`.
- It raises nothing.

Beside it, used by the scanners but not tested here:
- `tests/convention/helpers.py` gains `PACKAGING_FOLDER = "packaging"`.
- `tests/convention/base/rule.py`: `RuleScanner.packaging_files(self) -> List[Path]` returns the Python files below `<root>/packaging/`, sorted, skipping `SKIPPED_FOLDERS`, or `[]` when the folder is missing.
~~~~

### <a id="k02"></a>K02: Broken-fixture test for rules with several forms

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/convention/test_broken_fixtures.py`

**Done when:** `uv run pytest --collect-only -q tests/convention/test_broken_fixtures.py` collects with no error, and `uv run ruff check tests/convention/test_broken_fixtures.py` passes. The new and changed tests fail only because `ConventionRule.cases()` and `ConventionRule.forms` are not written yet.

**Brief:**

~~~~text
Change `TestBrokenFixtures` in `tests/convention/test_broken_fixtures.py` so that a rule can have several forms, each with its own broken fixture in `tests/convention/fixtures/<rule_id>/<form>/`. Each form must fail its rule exactly once and name the file.

Specifications:
- REQ-T01-10, "each form has its broken fixture": docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md
- REQ-T01-06: docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md
- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md
- docs/technical/coding-rules.md: a broken fixture "that the scanner must fail exactly once, naming the file".

What to change:
- Keep the parametrisation per rule (`RULES = RuleCatalog().rules()`, `ids=lambda rule: rule.rule_id`), so that the file collects before `ConventionRule.cases()` exists.
- Rewrite `test_a_broken_fixture_fails_its_rule_once_and_names_the_file` to loop over `rule.cases()`, as the interface says.
- Add `test_a_rule_with_forms_keeps_its_broken_files_in_its_form_folders`.
- Keep `test_a_clean_fixture_breaks_no_rule` and `test_every_fixture_folder_belongs_to_a_rule` unchanged.
- Import only `FixtureTree`, `ConventionRule` and `RuleCatalog`. Do not import `RuleForm`: read `rule.forms` and each form's `.name` and `.culprit`.
- Follow AGENT.md's Tests section.

Interface (the tests and the code meet on it): New module `tests/convention/catalog/form.py`:

```python
@dataclass(frozen=True)
class RuleForm:
    """One form of a rule: the sub-folder of the rule's fixture folder that holds its broken files, and the text its one breach holds."""

    name: str     # a kebab-case folder name below tests/convention/fixtures/<rule_id>/
    culprit: str  # the text the one breach of that folder holds: its path, its line and its form
```

Changed `tests/convention/catalog/rule.py`:

```python
@dataclass(frozen=True)
class ConventionRule:
    rule_id: str
    scanner: Type[RuleScanner]
    culprit: str                       # without forms: the text the fixture's one breach holds; with forms: a text every form's breach holds as well
    forms: Tuple[RuleForm, ...] = ()

    @property
    def scanner_path(self) -> str: ...    # unchanged

    @property
    def fixture_folder(self) -> str: ...  # unchanged: "tests/convention/fixtures/<rule_id>"

    def cases(self) -> List[Tuple[str, str]]: ...
```

`cases()` returns `[(rule_id, culprit)]` without forms. With forms it returns `[(f"{rule_id}/{form.name}", form.culprit) for form in forms]`, in the order of `forms`. Each first item is a name `FixtureTree().materialise(name, target)` accepts, a path below `tests/convention/fixtures/`.

The tests of `TestBrokenFixtures`:
- `test_a_broken_fixture_fails_its_rule_once_and_names_the_file(self, rule, tmp_path)`. For each `(fixture, culprit)` of `rule.cases()`:
  - `root = FixtureTree().materialise(fixture, tmp_path / fixture)` and `breaches = rule.scanner(root).breaches()`;
  - assert `len(breaches) == 1`, `culprit in breaches[0]` and `rule.culprit in breaches[0]`, each with `(fixture, breaches)` as the message.
- `test_a_rule_with_forms_keeps_its_broken_files_in_its_form_folders(self, rule)`. When `rule.forms` is not empty:
  - the form names are unique;
  - the sub-folders of `FixtureTree.FOLDER / rule.rule_id` are exactly `{form.name for form in rule.forms}`;
  - every `*.txt` below `FixtureTree.FOLDER / rule.rule_id` lies inside one of those sub-folders.
  A rule without forms passes it unchanged.
- `test_a_clean_fixture_breaks_no_rule` and `test_every_fixture_folder_belongs_to_a_rule` stay as they are.
~~~~

### <a id="k03"></a>K03: Broken fixtures of the extended process-runnable rule, one per form

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/convention/fixtures/process-runnable/src/hscaffold/pkg/probe.py.txt`
- `tests/convention/fixtures/process-runnable/subprocess/src/hscaffold/pkg/probe.py.txt`
- `tests/convention/fixtures/process-runnable/packaging-process/packaging/release/tool.py.txt`
- `tests/convention/fixtures/process-runnable/urlopen/src/hscaffold/pkg/fetch.py.txt`
- `tests/convention/fixtures/process-runnable/urlopen/src/hscaffold/pkg/exchange.py.txt`
- `tests/convention/fixtures/process-runnable/http-connection/src/hscaffold/pkg/fetch.py.txt`
- `tests/convention/fixtures/process-runnable/https-connection/src/hscaffold/pkg/fetch.py.txt`
- `tests/convention/fixtures/process-runnable/httpx-async-client/src/hscaffold/pkg/fetch.py.txt`
- `tests/convention/fixtures/process-runnable/httpx-client/src/hscaffold/pkg/fetch.py.txt`
- `tests/convention/fixtures/process-runnable/open-connection/src/hscaffold/pkg/fetch.py.txt`
- `tests/convention/fixtures/process-runnable/start-server/src/hscaffold/pkg/fetch.py.txt`
- `tests/convention/fixtures/process-runnable/socket/src/hscaffold/pkg/fetch.py.txt`
- `tests/convention/fixtures/process-runnable/create-connection/src/hscaffold/pkg/fetch.py.txt`
- `tests/convention/fixtures/process-runnable/thread/src/hscaffold/pkg/background.py.txt`
- `tests/convention/fixtures/process-runnable/thread/src/hscaffold/module/telemetry/worker/worker.py.txt`
- `tests/convention/fixtures/process-runnable/thread-pool/src/hscaffold/pkg/telemetry.py.txt`
- `tests/convention/fixtures/process-runnable/process-pool/src/hscaffold/pkg/pool.py.txt`
- `tests/convention/fixtures/process-runnable/to-thread/src/hscaffold/pkg/exchange.py.txt`
- `tests/convention/fixtures/process-runnable/run-in-executor/src/hscaffold/pkg/loop.py.txt`

**Done when:** Every file of the list exists (the old `fixtures/process-runnable/src/` is gone), and each breaching call is on line 12 of the file its culprit names. `uv run pytest tests/convention/test_broken_fixtures.py -n 2 -k clean` still passes.

**Brief:**

~~~~text
Write the broken fixtures of the extended `process-runnable` rule: one sub-folder of `tests/convention/fixtures/process-runnable/` per form. Each folder gives exactly one breach, the culprit the interface pins for it.

Specifications:
- REQ-T01-10, criteria 1 to 3 (each form of a network call, a thread, a pool, `to_thread` and `run_in_executor` has its broken fixture, `packaging/` is read, and only the telemetry runnable may start a thread): docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md
- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md
- docs/technical/coding-rules.md#the-convention-tests

What to do:
- **Move** the existing `tests/convention/fixtures/process-runnable/src/hscaffold/pkg/probe.py.txt` to `tests/convention/fixtures/process-runnable/subprocess/src/hscaffold/pkg/probe.py.txt`, unchanged, and delete the old file. No `.txt` may stay outside a form folder.
- Write every other file of your list on the same template as `probe.py.txt`:
  - line 1: `from __future__ import annotations`;
  - line 3: the import group comment;
  - line 4: the one import;
  - line 7: the class;
  - line 8: its docstring;
  - line 10: the method (`def` or `async def`);
  - line 11: its docstring;
  - **line 12: the one breaching call**, the line each culprit names.
- Write the import exactly as the interface gives it for each form, so that the fixtures also prove each import form resolves.
- The extra files of `urlopen/` and `thread/` are allowed cases. They must give no breach, and they prove the allowances: a network call inside an `AsyncRunnable`, and a thread in `TelemetryWorker` at its own path.
- The scanner runs on each folder as a tree root (`FixtureTree().materialise("process-runnable/<form>", tmp)`), so each folder holds its own `src/hscaffold/` or `packaging/`.

The new form sub-folders are named in kebab case, like the rule folders already are. The `process-runnable` cases of `test_broken_fixtures.py` stay red until the catalog entry of a later task lands; that is expected.

Interface (the tests and the code meet on it): The scanner the fixtures are for: `tests/convention/scanner/lifecycle/process.py`, `class ProcessScanner(RuleScanner)`, rule `process-runnable`.

```python
ROOTS: ClassVar[FrozenSet[str]] = frozenset({"AsyncRunnable"})
STARTERS: ClassVar[Dict[str, FrozenSet[str]]]   # unchanged: subprocess, asyncio subprocess and os starters
OS_PREFIXES: ClassVar[FrozenSet[str]]           # unchanged: "spawn", "exec"
NETWORK_CALLS: ClassVar[FrozenSet[str]] = frozenset({
    "urllib.request.urlopen", "http.client.HTTPConnection", "http.client.HTTPSConnection",
    "httpx.AsyncClient", "httpx.Client", "asyncio.open_connection", "asyncio.start_server",
    "socket.socket", "socket.create_connection",
})
THREAD_CALLS: ClassVar[FrozenSet[str]] = frozenset({
    "threading.Thread", "concurrent.futures.ThreadPoolExecutor",
    "concurrent.futures.ProcessPoolExecutor", "asyncio.to_thread",
})
EXECUTOR_METHOD: ClassVar[str] = "run_in_executor"
THREAD_OWNER: ClassVar[Tuple[str, str]] = ("src/hscaffold/module/telemetry/worker/worker.py", "TelemetryWorker")

def breaches(self) -> List[str]: ...
```

What it reads: `source_files()` plus `packaging_files()`, the latter a new `RuleScanner` method reading `<root>/packaging/` (`PACKAGING_FOLDER = "packaging"` in `tests/convention/helpers.py`). Each call is resolved with `tests.convention.scanner.call.target.CallTarget(tree).dotted(call)`; `run_in_executor` is matched as an `ast.Attribute` of that name on any receiver.

The rules it applies:
- **Process** (the `STARTERS` and `os` prefixes, as today) and **network** (`NETWORK_CALLS`): allowed only inside a top-level class that `self.derived(classes of src and packaging, ROOTS)` lists.
- **Thread** (`THREAD_CALLS` or `run_in_executor`): allowed only inside the top-level class whose relative posix path and name equal `THREAD_OWNER`. Anywhere else it is refused, even in an `AsyncRunnable`.

Breach messages, with `where = self.where(path, call.lineno)` and the list sorted:
- `f"{where} starts a process with {form} outside an AsyncRunnable"`
- `f"{where} does network input and output with {form} outside an AsyncRunnable"`
- `f"{where} starts a thread or a pool with {form} outside TelemetryWorker"`

`{form}` is the dotted name, or `run_in_executor`.

The catalog entry is `ConventionRule("process-runnable", ProcessScanner, "outside", forms=(...))`. Each form below gives its folder, its breaching file, the import on line 4 and the culprit of the call on line 12:
- `subprocess`: `src/hscaffold/pkg/probe.py`, `import subprocess`; culprit `"src/hscaffold/pkg/probe.py:12 starts a process with subprocess.run"`.
- `packaging-process`: `packaging/release/tool.py`, `import subprocess`, class `ReleaseTool`; culprit `"packaging/release/tool.py:12 starts a process with subprocess.run"`.
- `urlopen`: `src/hscaffold/pkg/fetch.py`, `from urllib.request import urlopen`, class `Fetcher`; culprit `"src/hscaffold/pkg/fetch.py:12 does network input and output with urllib.request.urlopen"`. Also `src/hscaffold/pkg/exchange.py`: `class Exchange(AsyncRunnable)` calling `urlopen` (allowed, no breach).
- `http-connection`: `src/hscaffold/pkg/fetch.py`, `import http.client`, `http.client.HTTPConnection("localhost")`; culprit `"src/hscaffold/pkg/fetch.py:12 does network input and output with http.client.HTTPConnection"`.
- `https-connection`: `src/hscaffold/pkg/fetch.py`, `from http.client import HTTPSConnection`; culprit `"src/hscaffold/pkg/fetch.py:12 does network input and output with http.client.HTTPSConnection"`.
- `httpx-async-client`: `src/hscaffold/pkg/fetch.py`, `import httpx`, `httpx.AsyncClient()`; culprit `"src/hscaffold/pkg/fetch.py:12 does network input and output with httpx.AsyncClient"`.
- `httpx-client`: `src/hscaffold/pkg/fetch.py`, `from httpx import Client`; culprit `"src/hscaffold/pkg/fetch.py:12 does network input and output with httpx.Client"`.
- `open-connection`: `src/hscaffold/pkg/fetch.py`, `import asyncio`, an `async def` awaiting `asyncio.open_connection("localhost", 80)`; culprit `"src/hscaffold/pkg/fetch.py:12 does network input and output with asyncio.open_connection"`.
- `start-server`: `src/hscaffold/pkg/fetch.py`, `import asyncio`, an `async def` awaiting `asyncio.start_server(...)`; culprit `"src/hscaffold/pkg/fetch.py:12 does network input and output with asyncio.start_server"`.
- `socket`: `src/hscaffold/pkg/fetch.py`, `import socket`, `socket.socket()`; culprit `"src/hscaffold/pkg/fetch.py:12 does network input and output with socket.socket"`.
- `create-connection`: `src/hscaffold/pkg/fetch.py`, `from socket import create_connection`; culprit `"src/hscaffold/pkg/fetch.py:12 does network input and output with socket.create_connection"`.
- `thread`: `src/hscaffold/pkg/background.py`, `from threading import Thread`; culprit `"src/hscaffold/pkg/background.py:12 starts a thread or a pool with threading.Thread"`. Also `src/hscaffold/module/telemetry/worker/worker.py`: `class TelemetryWorker(Runnable)` calling `Thread(target=..., daemon=True)` (allowed, no breach).
- `thread-pool`: `src/hscaffold/pkg/telemetry.py`, `from concurrent.futures import ThreadPoolExecutor`, a class named `TelemetryWorker` at this other path (refused: the allowance is by path and name); culprit `"src/hscaffold/pkg/telemetry.py:12 starts a thread or a pool with concurrent.futures.ThreadPoolExecutor"`.
- `process-pool`: `src/hscaffold/pkg/pool.py`, `import concurrent.futures`, `concurrent.futures.ProcessPoolExecutor()`; culprit `"src/hscaffold/pkg/pool.py:12 starts a thread or a pool with concurrent.futures.ProcessPoolExecutor"`.
- `to-thread`: `src/hscaffold/pkg/exchange.py`, `import asyncio`, `class Exchange(AsyncRunnable)` whose `async def` awaits `asyncio.to_thread(...)` (refused even in a runnable); culprit `"src/hscaffold/pkg/exchange.py:12 starts a thread or a pool with asyncio.to_thread"`.
- `run-in-executor`: `src/hscaffold/pkg/loop.py`, `import asyncio`, an `async def` awaiting `asyncio.get_running_loop().run_in_executor(None, ...)`; culprit `"src/hscaffold/pkg/loop.py:12 starts a thread or a pool with run_in_executor"`.
~~~~

### <a id="k04"></a>K04: Broken fixtures of the agent-run-path rule, one per form

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/convention/fixtures/agent-run-path/run-factory/src/hscaffold/module/pkg/drafter.py.txt`
- `tests/convention/fixtures/agent-run-path/run-factory/src/hscaffold/engine/orchestrator/run/call.py.txt`
- `tests/convention/fixtures/agent-run-path/run/src/hscaffold/extension/pkg/runner.py.txt`
- `tests/convention/fixtures/agent-run-path/run/src/hscaffold/module/pkg/status.py.txt`
- `tests/convention/fixtures/agent-run-path/request/src/hscaffold/core/pkg/asker.py.txt`
- `tests/convention/fixtures/agent-run-path/request/src/hscaffold/engine/orchestrator/run/request.py.txt`
- `tests/convention/fixtures/agent-run-path/tier/src/hscaffold/module/pkg/drafter.py.txt`
- `tests/convention/fixtures/agent-run-path/tier/src/hscaffold/extension/adapter/ai/tool.py.txt`
- `tests/convention/fixtures/agent-run-path/tool/src/hscaffold/module/pkg/drafter.py.txt`
- `tests/convention/fixtures/agent-run-path/tool/src/hscaffold/module/pkg/request.py.txt`
- `tests/convention/fixtures/agent-run-path/tier-constant/src/hscaffold/module/pkg/drafter.py.txt`
- `tests/convention/fixtures/agent-run-path/tier-constant/src/hscaffold/extension/pkg/adapter.py.txt`

**Done when:** Every file of the list exists, and each breach is on the line its culprit names. `uv run pytest tests/convention/test_broken_fixtures.py -n 2 -k clean` still passes.

**Brief:**

~~~~text
Write the broken fixtures of the new `agent-run-path` rule: one sub-folder of `tests/convention/fixtures/agent-run-path/` per form. Each folder gives exactly one breach, the culprit the interface pins, and also holds an allowed case that gives none.

Specifications:
- REQ-T06-20, criterion 8: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md
- REQ-T06-21, criterion 7: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md
- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md
- docs/technical/coding-rules.md#the-convention-tests

What to do:
- Write every file of your list as a `.py.txt` fixture (see `tests/convention/fixtures/process-runnable/` for the shape).
- Put each breach on the exact line its culprit names. The templates:
  - **Call forms:** line 1 `from __future__ import annotations`, line 3 `# First-party imports`, line 4 the import, line 7 the class, line 8 its docstring, line 10 the method, line 11 its docstring, line 12 the call.
  - **Name forms:** the import naming the enum on line 4.
  - **`tier-constant`:** line 4 `from typing import ClassVar` under `# Standard library imports`, line 7 `class Drafter:`, line 8 its docstring, line 10 `TIER: ClassVar[str] = "strong"`.
- The scanner runs on each folder as a tree root (`FixtureTree().materialise("agent-run-path/<form>", tmp)`).

The new form folders are in kebab case, like the rule folders. `test_every_fixture_folder_belongs_to_a_rule` stays red until the catalog entry lands in a later task; that is expected.

Interface (the tests and the code meet on it): The scanner the fixtures are for: `tests/convention/scanner/agent/run_path.py`, `class AgentRunPathScanner(RuleScanner)`, rule `agent-run-path`.

```python
ENGINE_FOLDER: ClassVar[str] = "src/hscaffold/engine"
MODULE_FOLDER: ClassVar[str] = "src/hscaffold/module"
RUN_NAMES: ClassVar[FrozenSet[str]] = frozenset({"AgentRunFactory", "AgentRun", "AgentRequest"})
KIND_NAMES: ClassVar[FrozenSet[str]] = frozenset({"AgentTier", "AgentTool"})
TIER_CONSTANT: ClassVar[str] = "TIER"

def breaches(self) -> List[str]: ...
```

It reads `source_files()` only. It finds three kinds of breach:
1. **A call outside `engine/`.** In a file of `src/hscaffold/` that is not below `ENGINE_FOLDER`, every `ast.Call` whose `self.name_of(call.func)` is in `RUN_NAMES` is refused. An attribute read such as `AgentRun.STATUS_KEY` or an annotation is no call.
   - Message: `f"{where} calls {name} outside engine/, against the one agent path"`.
2. **A kind name in `module/`.** In a file below `MODULE_FOLDER`, each name of `KIND_NAMES` that the file names is refused: as an `ast.Name` id, an `ast.Attribute` attr or an `ast.ImportFrom` alias name. It is reported once per file and name, at the first line naming it. Only exact names count: `AgentToolSet` is not `AgentTool`.
   - Message: `f"{where} names {name} in module/, against the one agent path"`.
3. **A `TIER` constant in `module/`.** In a file below `MODULE_FOLDER`, every class (top-level or nested) whose body assigns, by `ast.Assign` or `ast.AnnAssign`, a target named exactly `TIER` is refused. `TIER_LACK` and the like are not.
   - Message: `f"{where} {class_name}.TIER is a tier constant in module/, against the one agent path"`.

`where = self.where(path, lineno)`, and the list is sorted.

The catalog entry is `ConventionRule("agent-run-path", AgentRunPathScanner, "against the one agent path", forms=(...))`. The forms:
- `run-factory`: `src/hscaffold/module/pkg/drafter.py` with `from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory` on line 4 and `AgentRunFactory(adapter, request).create()` on line 12; culprit `"src/hscaffold/module/pkg/drafter.py:12 calls AgentRunFactory"`. Allowed: `src/hscaffold/engine/orchestrator/run/call.py` calling `AgentRunFactory(...)`.
- `run`: `src/hscaffold/extension/pkg/runner.py` with `AgentRun(adapter, request)` on line 12; culprit `"src/hscaffold/extension/pkg/runner.py:12 calls AgentRun"`. Allowed: `src/hscaffold/module/pkg/status.py` reading `AgentRun.STATUS_KEY`, which is no call.
- `request`: `src/hscaffold/core/pkg/asker.py` with `AgentRequest(...)` on line 12; culprit `"src/hscaffold/core/pkg/asker.py:12 calls AgentRequest"`. Allowed: `src/hscaffold/engine/orchestrator/run/request.py` calling `AgentRequest(...)`.
- `tier`: `src/hscaffold/module/pkg/drafter.py` with `from hscaffold.model.extension.adapter.ai.run.enums import AgentTier` on line 4. It may use `AgentTier` again further down, which is still one breach. Culprit `"src/hscaffold/module/pkg/drafter.py:4 names AgentTier"`. Allowed: `src/hscaffold/extension/adapter/ai/tool.py` naming `AgentTier` (outside `module/`).
- `tool`: `src/hscaffold/module/pkg/drafter.py` with `from hscaffold.model.extension.adapter.ai.run.enums import AgentTool` on line 4; culprit `"src/hscaffold/module/pkg/drafter.py:4 names AgentTool"`. Allowed: `src/hscaffold/module/pkg/request.py` naming only `AgentToolSet`.
- `tier-constant`: `src/hscaffold/module/pkg/drafter.py`, `class Drafter:` with `TIER: ClassVar[str] = "strong"` on line 10 (it may also hold a `TIER_LACK` constant after it); culprit `"src/hscaffold/module/pkg/drafter.py:10 Drafter.TIER is a tier constant"`. Allowed: `src/hscaffold/extension/pkg/adapter.py` with a class holding `TIER` (outside `module/`).
~~~~

### <a id="k05"></a>K05: Broken fixtures of the async-sleep rule, one per form

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/convention/fixtures/async-sleep/time-sleep/src/hscaffold/pkg/waiter.py.txt`
- `tests/convention/fixtures/async-sleep/time-sleep/src/hscaffold/pkg/poller.py.txt`
- `tests/convention/fixtures/async-sleep/imported-sleep/packaging/release/waiter.py.txt`

**Done when:** The three files exist, and each blocking call is on line 12 of the file its culprit names. `uv run pytest tests/convention/test_broken_fixtures.py -n 2 -k clean` still passes.

**Brief:**

~~~~text
Write the broken fixtures of the new `async-sleep` rule: one sub-folder of `tests/convention/fixtures/async-sleep/` per form. Each folder gives exactly one breach, the culprit the interface pins.

Specifications:
- REQ-T01-09, criterion 8 ("A convention test fails any `time.sleep` inside an `async def` of `src/hscaffold/` or `packaging/`"): docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md
- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md
- docs/technical/coding-rules.md#the-convention-tests

What to do:
- Write the three `.py.txt` files on the template of `tests/convention/fixtures/process-runnable/` (moved to its `subprocess/` form by another task of this wave):
  - line 1: `from __future__ import annotations`;
  - line 3: the group comment;
  - line 4: the import;
  - line 7: the class;
  - line 8: its docstring;
  - line 10: `async def wait(self) -> None:`;
  - line 11: its docstring;
  - **line 12: the blocking call**.
- `poller.py` holds only allowed cases and must give no breach:
  - a sync method calling `time.sleep`;
  - an `async def` awaiting `asyncio.sleep`;
  - an `async def` with a nested sync `def` that calls `time.sleep`, since the nearest function decides.
- The scanner runs on each folder as a tree root (`FixtureTree().materialise("async-sleep/<form>", tmp)`).

`test_every_fixture_folder_belongs_to_a_rule` stays red until the catalog entry lands in a later task; that is expected.

Interface (the tests and the code meet on it): The scanner the fixtures are for: `tests/convention/scanner/coroutine/sleep.py`, `class AsyncSleepScanner(RuleScanner)`, rule `async-sleep`.

```python
BLOCKING: ClassVar[str] = "time.sleep"

def breaches(self) -> List[str]: ...
```

It reads `source_files()` plus `packaging_files()`, a new `RuleScanner` method reading `<root>/packaging/` (`PACKAGING_FOLDER = "packaging"` in `tests/convention/helpers.py`).

A call is refused when both hold:
- `tests.convention.scanner.call.target.CallTarget(tree).dotted(call) == BLOCKING`, which catches `import time` then `time.sleep(...)` as well as `from time import sleep` then `sleep(...)`;
- its nearest enclosing function is an `ast.AsyncFunctionDef`. A sync `def` nested in an `async def` is not.

Message: `f"{where} {function.name} blocks the event loop with time.sleep"`, where `where = self.where(path, call.lineno)` and `function` is that nearest `async def`. The list is sorted.

The catalog entry is `ConventionRule("async-sleep", AsyncSleepScanner, "blocks the event loop", forms=(...))`. The forms:
- `time-sleep`: `src/hscaffold/pkg/waiter.py` with `import time` on line 4, `class Waiter:`, `async def wait(self) -> None:` on line 10 and `time.sleep(1)` on line 12; culprit `"src/hscaffold/pkg/waiter.py:12 wait blocks the event loop with time.sleep"`. Allowed in the same folder: `src/hscaffold/pkg/poller.py`.
- `imported-sleep`: `packaging/release/waiter.py` with `from time import sleep` on line 4, `class ReleaseWaiter:`, `async def wait(self) -> None:` on line 10 and `sleep(1)` on line 12; culprit `"packaging/release/waiter.py:12 wait blocks the event loop with time.sleep"`.
~~~~

### <a id="k06"></a>K06: CallTarget and the packaging files of RuleScanner

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K08](#k08), [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/convention/scanner/call/target.py`
- `tests/convention/base/rule.py`
- `tests/convention/helpers.py`

**Done when:** `uv run pytest tests/convention/scanner/call/test_target.py tests/convention/test_new_package.py tests/convention/test_repository_conventions.py -n 2 -k "not process-runnable"` passes, and `uv run ruff check tests/convention/scanner/call tests/convention/base/rule.py tests/convention/helpers.py` passes.

**Brief:**

~~~~text
Write the shared pieces the extended `process-runnable` rule and the `async-sleep` rule need:
- `CallTarget` in `tests/convention/scanner/call/target.py`, which resolves a call of a parsed module to its dotted name through the module's imports;
- `PACKAGING_FOLDER = "packaging"` in `tests/convention/helpers.py`;
- `RuleScanner.packaging_files()` in `tests/convention/base/rule.py`, so that a scanner reads `packaging/` as it reads `src/hscaffold/` and covers a new folder of either with no change to the tests.

Specifications:
- REQ-T01-10, criteria 1 to 3: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md
- REQ-T01-09, criterion 8: docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md
- REQ-T01-06: docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md
- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md

How to write it:
- Follow the shape of the other scanner files of `tests/convention/` (`base/class_index.py`): one class per file, `from __future__ import annotations` first, `typing` generics, no `|` unions, no `Any` or `object`, and a docstring on the class.
- `tests/convention/base/` keeps its 4 Python files. `tests/convention/scanner/call/` holds `target.py` and the test `test_target.py` that K01 wrote.
- Leave `PublicRawDictScanner` as it is.
- Make `uv run pytest tests/convention/scanner/call/test_target.py -n 2` pass without changing the test. If the test contradicts the interface, report it in `blocked_by`.

Interface (the tests and the code meet on it): Module `tests/convention/scanner/call/target.py`, imported as `from tests.convention.scanner.call.target import CallTarget`.

```python
class CallTarget:  # no base class
    """The dotted name each call of one module resolves to, through the module's imports."""

    def __init__(self, tree: ast.Module) -> None: ...
    def dotted(self, call: ast.Call) -> Optional[str]: ...
```

`dotted(call)` reads every `ast.Import` and `ast.ImportFrom` of the tree, wherever it sits, and resolves the called expression. The expression must be a chain of `ast.Attribute` ending on an `ast.Name`.
- `import a.b` binds `a`: `a.b.c(...)` gives `"a.b.c"`, and `a.c(...)` gives `"a.c"`. For example, `import socket` then `socket.socket(...)` gives `"socket.socket"`, and `import http.client` then `http.client.HTTPConnection(...)` gives `"http.client.HTTPConnection"`.
- `import a.b as x` binds `x` to `a.b`: `x.c(...)` gives `"a.b.c"`.
- `from a.b import c` gives `c(...)` as `"a.b.c"`, and `from a.b import c as d` gives `d(...)` as `"a.b.c"`. For example, `from urllib.request import urlopen` then `urlopen(...)` gives `"urllib.request.urlopen"`, and `from time import sleep` then `sleep(1)` gives `"time.sleep"`.
- `from a import b` then `b.c(...)` gives `"a.b.c"`. For example, `from concurrent import futures` then `futures.ThreadPoolExecutor()` gives `"concurrent.futures.ThreadPoolExecutor"`.
- These give `None`:
  - a call whose root name no import binds (`print()`, `run()`, `self.client.get()`);
  - a name bound only by a relative import (`from . import x`);
  - a call whose chain does not end on a name: for `asyncio.get_running_loop().run_in_executor(None, f)` the outer call gives `None`, while the inner `asyncio.get_running_loop()` gives `"asyncio.get_running_loop"`.
- It raises nothing.

Beside it, used by the scanners but not tested here:
- `tests/convention/helpers.py` gains `PACKAGING_FOLDER = "packaging"`.
- `tests/convention/base/rule.py`: `RuleScanner.packaging_files(self) -> List[Path]` returns the Python files below `<root>/packaging/`, sorted, skipping `SKIPPED_FOLDERS`, or `[]` when the folder is missing.
~~~~

### <a id="k07"></a>K07: RuleForm and the forms of ConventionRule

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/convention/catalog/form.py`
- `tests/convention/catalog/rule.py`
- `tests/convention/catalog/form/form.py`

**Done when:** `uv run pytest tests/convention/test_broken_fixtures.py -n 2 -k "not process-runnable and not test_every_fixture_folder_belongs_to_a_rule"` passes, and `uv run ruff check tests/convention/catalog` passes.

**Brief:**

~~~~text
Let a convention rule have several forms, each with its own broken fixture in `tests/convention/fixtures/<rule_id>/<form>/`, so that each form of the extended `process-runnable`, `agent-run-path` and `async-sleep` rules has its broken fixture.

What to write:
- `RuleForm`, a frozen dataclass, in the new `tests/convention/catalog/form.py`.
- In `tests/convention/catalog/rule.py`, add `forms` (default `()`) and `cases()` to `ConventionRule`.
- Every existing `ConventionRule(...)` of `rule_catalog.py` keeps working unchanged: `forms` defaults to empty.

Specifications:
- REQ-T01-10: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md
- REQ-T01-06: docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md
- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md

Follow the shape of `catalog/rule.py` today: a frozen dataclass, `typing` generics, a class docstring. `tests/convention/catalog/` then holds 3 Python files. Do not change `tests/convention/test_broken_fixtures.py`, which K02 rewrote; if it contradicts the interface, report it in `blocked_by`.

By now the fixtures of the three rules are in the tree but their catalog entries are not (a later task adds them), so the `process-runnable` cases and `test_every_fixture_folder_belongs_to_a_rule` are expected to stay red.

Interface (the tests and the code meet on it): New module `tests/convention/catalog/form.py`:

```python
@dataclass(frozen=True)
class RuleForm:
    """One form of a rule: the sub-folder of the rule's fixture folder that holds its broken files, and the text its one breach holds."""

    name: str     # a kebab-case folder name below tests/convention/fixtures/<rule_id>/
    culprit: str  # the text the one breach of that folder holds: its path, its line and its form
```

Changed `tests/convention/catalog/rule.py`:

```python
@dataclass(frozen=True)
class ConventionRule:
    rule_id: str
    scanner: Type[RuleScanner]
    culprit: str                       # without forms: the text the fixture's one breach holds; with forms: a text every form's breach holds as well
    forms: Tuple[RuleForm, ...] = ()

    @property
    def scanner_path(self) -> str: ...    # unchanged

    @property
    def fixture_folder(self) -> str: ...  # unchanged: "tests/convention/fixtures/<rule_id>"

    def cases(self) -> List[Tuple[str, str]]: ...
```

`cases()` returns `[(rule_id, culprit)]` without forms. With forms it returns `[(f"{rule_id}/{form.name}", form.culprit) for form in forms]`, in the order of `forms`. Each first item is a name `FixtureTree().materialise(name, target)` accepts, a path below `tests/convention/fixtures/`.

The tests of `TestBrokenFixtures`:
- `test_a_broken_fixture_fails_its_rule_once_and_names_the_file(self, rule, tmp_path)`. For each `(fixture, culprit)` of `rule.cases()`:
  - `root = FixtureTree().materialise(fixture, tmp_path / fixture)` and `breaches = rule.scanner(root).breaches()`;
  - assert `len(breaches) == 1`, `culprit in breaches[0]` and `rule.culprit in breaches[0]`, each with `(fixture, breaches)` as the message.
- `test_a_rule_with_forms_keeps_its_broken_files_in_its_form_folders(self, rule)`. When `rule.forms` is not empty:
  - the form names are unique;
  - the sub-folders of `FixtureTree.FOLDER / rule.rule_id` are exactly `{form.name for form in rule.forms}`;
  - every `*.txt` below `FixtureTree.FOLDER / rule.rule_id` lies inside one of those sub-folders.
  A rule without forms passes it unchanged.
- `test_a_clean_fixture_breaks_no_rule` and `test_every_fixture_folder_belongs_to_a_rule` stay as they are.
~~~~

### <a id="k09"></a>K09: AgentRunPathScanner, the agent-run-path rule

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/convention/scanner/agent/run_path.py`

**Done when:** For each of the 6 forms of the interface, the scanner on `FixtureTree().materialise("agent-run-path/<form>", tmp)` returns exactly one breach holding its culprit and `against the one agent path`. It returns `[]` on the repository root, on `FixtureTree().materialise("clean", tmp)` and on an empty tree, and `uv run ruff check tests/convention/scanner/agent` passes.

**Brief:**

~~~~text
Write `AgentRunPathScanner` in the new topic folder `tests/convention/scanner/agent/`. It is the `agent-run-path` rule:
- no class of `src/hscaffold/` outside `engine/` calls `AgentRunFactory`, `AgentRun` or `AgentRequest`;
- no file of `src/hscaffold/module/` names `AgentTier` or `AgentTool`;
- no class of `src/hscaffold/module/` holds a `TIER` constant.
Each breach names the file and the line.

Specifications:
- REQ-T06-20, criterion 8: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md
- REQ-T06-21, criterion 7: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md
- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md
- REQ-T01-06: docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md

How to write it:
- Build it on `RuleScanner` (`tests/convention/base/rule.py`), using its `source_files`, `parse`, `relative`, `where` and `name_of`.
- Follow the shape of the other scanners (`scanner/lifecycle/process.py`): a docstring that starts with the rule id, `ClassVar` constants, `typing` generics, the list sorted.
- The fixtures are in `tests/convention/fixtures/agent-run-path/<form>/` (K04). The catalog entry that makes `test_broken_fixtures.py` run them comes in K11. Until then, check each form with a throwaway `uv run python -c` that materialises `FixtureTree().materialise("agent-run-path/<form>", tmp)` and prints the breaches.

On the repository today the rule must find nothing: `AgentRun.STATUS_KEY` in `module/ticket/run/worker/worker.py` is no call, and `AgentToolSet` in `module/ticket/agent/request/request.py` is not `AgentTool`.

Interface (the tests and the code meet on it): The scanner the fixtures are for: `tests/convention/scanner/agent/run_path.py`, `class AgentRunPathScanner(RuleScanner)`, rule `agent-run-path`.

```python
ENGINE_FOLDER: ClassVar[str] = "src/hscaffold/engine"
MODULE_FOLDER: ClassVar[str] = "src/hscaffold/module"
RUN_NAMES: ClassVar[FrozenSet[str]] = frozenset({"AgentRunFactory", "AgentRun", "AgentRequest"})
KIND_NAMES: ClassVar[FrozenSet[str]] = frozenset({"AgentTier", "AgentTool"})
TIER_CONSTANT: ClassVar[str] = "TIER"

def breaches(self) -> List[str]: ...
```

It reads `source_files()` only. It finds three kinds of breach:
1. **A call outside `engine/`.** In a file of `src/hscaffold/` that is not below `ENGINE_FOLDER`, every `ast.Call` whose `self.name_of(call.func)` is in `RUN_NAMES` is refused. An attribute read such as `AgentRun.STATUS_KEY` or an annotation is no call.
   - Message: `f"{where} calls {name} outside engine/, against the one agent path"`.
2. **A kind name in `module/`.** In a file below `MODULE_FOLDER`, each name of `KIND_NAMES` that the file names is refused: as an `ast.Name` id, an `ast.Attribute` attr or an `ast.ImportFrom` alias name. It is reported once per file and name, at the first line naming it. Only exact names count: `AgentToolSet` is not `AgentTool`.
   - Message: `f"{where} names {name} in module/, against the one agent path"`.
3. **A `TIER` constant in `module/`.** In a file below `MODULE_FOLDER`, every class (top-level or nested) whose body assigns, by `ast.Assign` or `ast.AnnAssign`, a target named exactly `TIER` is refused. `TIER_LACK` and the like are not.
   - Message: `f"{where} {class_name}.TIER is a tier constant in module/, against the one agent path"`.

`where = self.where(path, lineno)`, and the list is sorted.

The catalog entry is `ConventionRule("agent-run-path", AgentRunPathScanner, "against the one agent path", forms=(...))`. The forms:
- `run-factory`: `src/hscaffold/module/pkg/drafter.py` with `from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory` on line 4 and `AgentRunFactory(adapter, request).create()` on line 12; culprit `"src/hscaffold/module/pkg/drafter.py:12 calls AgentRunFactory"`. Allowed: `src/hscaffold/engine/orchestrator/run/call.py` calling `AgentRunFactory(...)`.
- `run`: `src/hscaffold/extension/pkg/runner.py` with `AgentRun(adapter, request)` on line 12; culprit `"src/hscaffold/extension/pkg/runner.py:12 calls AgentRun"`. Allowed: `src/hscaffold/module/pkg/status.py` reading `AgentRun.STATUS_KEY`, which is no call.
- `request`: `src/hscaffold/core/pkg/asker.py` with `AgentRequest(...)` on line 12; culprit `"src/hscaffold/core/pkg/asker.py:12 calls AgentRequest"`. Allowed: `src/hscaffold/engine/orchestrator/run/request.py` calling `AgentRequest(...)`.
- `tier`: `src/hscaffold/module/pkg/drafter.py` with `from hscaffold.model.extension.adapter.ai.run.enums import AgentTier` on line 4. It may use `AgentTier` again further down, which is still one breach. Culprit `"src/hscaffold/module/pkg/drafter.py:4 names AgentTier"`. Allowed: `src/hscaffold/extension/adapter/ai/tool.py` naming `AgentTier` (outside `module/`).
- `tool`: `src/hscaffold/module/pkg/drafter.py` with `from hscaffold.model.extension.adapter.ai.run.enums import AgentTool` on line 4; culprit `"src/hscaffold/module/pkg/drafter.py:4 names AgentTool"`. Allowed: `src/hscaffold/module/pkg/request.py` naming only `AgentToolSet`.
- `tier-constant`: `src/hscaffold/module/pkg/drafter.py`, `class Drafter:` with `TIER: ClassVar[str] = "strong"` on line 10 (it may also hold a `TIER_LACK` constant after it); culprit `"src/hscaffold/module/pkg/drafter.py:10 Drafter.TIER is a tier constant"`. Allowed: `src/hscaffold/extension/pkg/adapter.py` with a class holding `TIER` (outside `module/`).
~~~~

### <a id="k08"></a>K08: Extend ProcessScanner to network calls, threads and packaging/

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K03](#k03), [K06](#k06), [K20](#k20), [K21](#k21), [K22](#k22), [K23](#k23), [K24](#k24), [K26](#k26), [K30](#k30) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/convention/scanner/lifecycle/process.py`

**Done when:** For each of the 16 forms of the interface, `ProcessScanner` on `FixtureTree().materialise("process-runnable/<form>", tmp)` returns exactly one breach holding its culprit and `outside`. `uv run pytest tests/convention/test_new_package.py -n 2 -k process-runnable`, `uv run pytest tests/convention/test_broken_fixtures.py -n 2 -k "clean and process-runnable"` and `uv run pytest tests/convention/test_repository_conventions.py -n 2 -k process-runnable` pass, so the repository breaks the extended rule nowhere. `uv run ruff check tests/convention/scanner/lifecycle/process.py` passes.

**Brief:**

~~~~text
Extend `ProcessScanner` in `tests/convention/scanner/lifecycle/process.py`, in place, so that `process-runnable` becomes the rule REQ-T01-10 criteria 1 to 3 state:
- a process or a network call only inside an `AsyncRunnable`;
- a thread, a pool, `asyncio.to_thread` or `run_in_executor` only in `TelemetryWorker` of `src/hscaffold/module/telemetry/worker/worker.py`, named by path and class;
- `packaging/` read as `src/hscaffold/` is.

Specifications:
- REQ-T01-10: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md
- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md
- REQ-T01-06: docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md

Constraints:
- The file keeps its path and its class name: `tests/convention/scanner/lifecycle/` holds 5 of 5 Python files, so add none there.
- Use `CallTarget` (`tests/convention/scanner/call/target.py`) and `RuleScanner.packaging_files()`, both written by K06. You may rebase the process starters on `CallTarget`, but they must keep recognising exactly today's forms, the `os.spawn*` and `os.exec*` prefixes included.
- Keep the breach message of a process start word for word.
- Add no allowance beyond `THREAD_OWNER` (TKT-8).

The fixtures are in `tests/convention/fixtures/process-runnable/<form>/` (K03). The catalog entry that makes `test_broken_fixtures.py` run them comes in K11. Until then, check each form yourself with a throwaway `uv run python -c` that materialises `FixtureTree().materialise("process-runnable/<form>", tmp)` and prints `ProcessScanner(tmp).breaches()`.

**Expected on the repository: no breach.** The 14 calls the extended rule refuses on the development branch were removed before this task, by the tasks it depends on: K20 (the webhook sink), K21 (the scratch areas), K22 (the release folder index and flow), K23 (the assignee and the status), K24 (the finish lock) and K26 (the wheel install). `ProcessScanner(<repo root>).breaches()` returns `[]`. If it returns a breach, report it as blocked, naming the file and the line. Change no file outside your list, and add no allowance beyond `THREAD_OWNER` (TKT-8).

Interface (the tests and the code meet on it): The scanner the fixtures are for: `tests/convention/scanner/lifecycle/process.py`, `class ProcessScanner(RuleScanner)`, rule `process-runnable`.

```python
ROOTS: ClassVar[FrozenSet[str]] = frozenset({"AsyncRunnable"})
STARTERS: ClassVar[Dict[str, FrozenSet[str]]]   # unchanged: subprocess, asyncio subprocess and os starters
OS_PREFIXES: ClassVar[FrozenSet[str]]           # unchanged: "spawn", "exec"
NETWORK_CALLS: ClassVar[FrozenSet[str]] = frozenset({
    "urllib.request.urlopen", "http.client.HTTPConnection", "http.client.HTTPSConnection",
    "httpx.AsyncClient", "httpx.Client", "asyncio.open_connection", "asyncio.start_server",
    "socket.socket", "socket.create_connection",
})
THREAD_CALLS: ClassVar[FrozenSet[str]] = frozenset({
    "threading.Thread", "concurrent.futures.ThreadPoolExecutor",
    "concurrent.futures.ProcessPoolExecutor", "asyncio.to_thread",
})
EXECUTOR_METHOD: ClassVar[str] = "run_in_executor"
THREAD_OWNER: ClassVar[Tuple[str, str]] = ("src/hscaffold/module/telemetry/worker/worker.py", "TelemetryWorker")

def breaches(self) -> List[str]: ...
```

What it reads: `source_files()` plus `packaging_files()`, the latter a new `RuleScanner` method reading `<root>/packaging/` (`PACKAGING_FOLDER = "packaging"` in `tests/convention/helpers.py`). Each call is resolved with `tests.convention.scanner.call.target.CallTarget(tree).dotted(call)`; `run_in_executor` is matched as an `ast.Attribute` of that name on any receiver.

The rules it applies:
- **Process** (the `STARTERS` and `os` prefixes, as today) and **network** (`NETWORK_CALLS`): allowed only inside a top-level class that `self.derived(classes of src and packaging, ROOTS)` lists.
- **Thread** (`THREAD_CALLS` or `run_in_executor`): allowed only inside the top-level class whose relative posix path and name equal `THREAD_OWNER`. Anywhere else it is refused, even in an `AsyncRunnable`.

Breach messages, with `where = self.where(path, call.lineno)` and the list sorted:
- `f"{where} starts a process with {form} outside an AsyncRunnable"`
- `f"{where} does network input and output with {form} outside an AsyncRunnable"`
- `f"{where} starts a thread or a pool with {form} outside TelemetryWorker"`

`{form}` is the dotted name, or `run_in_executor`.

The catalog entry is `ConventionRule("process-runnable", ProcessScanner, "outside", forms=(...))`. Each form below gives its folder, its breaching file, the import on line 4 and the culprit of the call on line 12:
- `subprocess`: `src/hscaffold/pkg/probe.py`, `import subprocess`; culprit `"src/hscaffold/pkg/probe.py:12 starts a process with subprocess.run"`.
- `packaging-process`: `packaging/release/tool.py`, `import subprocess`, class `ReleaseTool`; culprit `"packaging/release/tool.py:12 starts a process with subprocess.run"`.
- `urlopen`: `src/hscaffold/pkg/fetch.py`, `from urllib.request import urlopen`, class `Fetcher`; culprit `"src/hscaffold/pkg/fetch.py:12 does network input and output with urllib.request.urlopen"`. Also `src/hscaffold/pkg/exchange.py`: `class Exchange(AsyncRunnable)` calling `urlopen` (allowed, no breach).
- `http-connection`: `src/hscaffold/pkg/fetch.py`, `import http.client`, `http.client.HTTPConnection("localhost")`; culprit `"src/hscaffold/pkg/fetch.py:12 does network input and output with http.client.HTTPConnection"`.
- `https-connection`: `src/hscaffold/pkg/fetch.py`, `from http.client import HTTPSConnection`; culprit `"src/hscaffold/pkg/fetch.py:12 does network input and output with http.client.HTTPSConnection"`.
- `httpx-async-client`: `src/hscaffold/pkg/fetch.py`, `import httpx`, `httpx.AsyncClient()`; culprit `"src/hscaffold/pkg/fetch.py:12 does network input and output with httpx.AsyncClient"`.
- `httpx-client`: `src/hscaffold/pkg/fetch.py`, `from httpx import Client`; culprit `"src/hscaffold/pkg/fetch.py:12 does network input and output with httpx.Client"`.
- `open-connection`: `src/hscaffold/pkg/fetch.py`, `import asyncio`, an `async def` awaiting `asyncio.open_connection("localhost", 80)`; culprit `"src/hscaffold/pkg/fetch.py:12 does network input and output with asyncio.open_connection"`.
- `start-server`: `src/hscaffold/pkg/fetch.py`, `import asyncio`, an `async def` awaiting `asyncio.start_server(...)`; culprit `"src/hscaffold/pkg/fetch.py:12 does network input and output with asyncio.start_server"`.
- `socket`: `src/hscaffold/pkg/fetch.py`, `import socket`, `socket.socket()`; culprit `"src/hscaffold/pkg/fetch.py:12 does network input and output with socket.socket"`.
- `create-connection`: `src/hscaffold/pkg/fetch.py`, `from socket import create_connection`; culprit `"src/hscaffold/pkg/fetch.py:12 does network input and output with socket.create_connection"`.
- `thread`: `src/hscaffold/pkg/background.py`, `from threading import Thread`; culprit `"src/hscaffold/pkg/background.py:12 starts a thread or a pool with threading.Thread"`. Also `src/hscaffold/module/telemetry/worker/worker.py`: `class TelemetryWorker(Runnable)` calling `Thread(target=..., daemon=True)` (allowed, no breach).
- `thread-pool`: `src/hscaffold/pkg/telemetry.py`, `from concurrent.futures import ThreadPoolExecutor`, a class named `TelemetryWorker` at this other path (refused: the allowance is by path and name); culprit `"src/hscaffold/pkg/telemetry.py:12 starts a thread or a pool with concurrent.futures.ThreadPoolExecutor"`.
- `process-pool`: `src/hscaffold/pkg/pool.py`, `import concurrent.futures`, `concurrent.futures.ProcessPoolExecutor()`; culprit `"src/hscaffold/pkg/pool.py:12 starts a thread or a pool with concurrent.futures.ProcessPoolExecutor"`.
- `to-thread`: `src/hscaffold/pkg/exchange.py`, `import asyncio`, `class Exchange(AsyncRunnable)` whose `async def` awaits `asyncio.to_thread(...)` (refused even in a runnable); culprit `"src/hscaffold/pkg/exchange.py:12 starts a thread or a pool with asyncio.to_thread"`.
- `run-in-executor`: `src/hscaffold/pkg/loop.py`, `import asyncio`, an `async def` awaiting `asyncio.get_running_loop().run_in_executor(None, ...)`; culprit `"src/hscaffold/pkg/loop.py:12 starts a thread or a pool with run_in_executor"`.
~~~~

### <a id="k10"></a>K10: AsyncSleepScanner, the async-sleep rule

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K06](#k06) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/convention/scanner/coroutine/sleep.py`

**Done when:** For each of the 2 forms of the interface, the scanner on `FixtureTree().materialise("async-sleep/<form>", tmp)` returns exactly one breach holding its culprit and `blocks the event loop`. It returns `[]` on the repository root, on `FixtureTree().materialise("clean", tmp)` and on an empty tree, and `uv run ruff check tests/convention/scanner/coroutine` passes.

**Brief:**

~~~~text
Write `AsyncSleepScanner` in the new topic folder `tests/convention/scanner/coroutine/`. It is the `async-sleep` rule: no `time.sleep` inside an `async def` of `src/hscaffold/` or `packaging/`, each breach naming the file and the line.

Specifications:
- REQ-T01-09, criterion 8: docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md
- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md
- REQ-T01-06: docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md

How to write it:
- Build it on `RuleScanner`, with `CallTarget` (`tests/convention/scanner/call/target.py`) and `RuleScanner.packaging_files()`, both written by K06.
- To find the nearest enclosing function, walk each function's own body without entering nested functions, or keep a stack.
- Follow the shape of the other scanners.
- The fixtures are in `tests/convention/fixtures/async-sleep/<form>/` (K05). The catalog entry comes in K11. Until then, check each form with a throwaway `uv run python -c` that materialises `FixtureTree().materialise("async-sleep/<form>", tmp)`.

On the repository today the rule must find nothing: every `time.sleep` of `src/` (`core/call/guard/blocking/guard.py`, `core/file/lock/`, `module/board/move/pace/pace.py`, `module/qa/bug/sink/tool/tool.py`, `module/telemetry/queue/queue.py`) is in a sync function.

Interface (the tests and the code meet on it): The scanner the fixtures are for: `tests/convention/scanner/coroutine/sleep.py`, `class AsyncSleepScanner(RuleScanner)`, rule `async-sleep`.

```python
BLOCKING: ClassVar[str] = "time.sleep"

def breaches(self) -> List[str]: ...
```

It reads `source_files()` plus `packaging_files()`, a new `RuleScanner` method reading `<root>/packaging/` (`PACKAGING_FOLDER = "packaging"` in `tests/convention/helpers.py`).

A call is refused when both hold:
- `tests.convention.scanner.call.target.CallTarget(tree).dotted(call) == BLOCKING`, which catches `import time` then `time.sleep(...)` as well as `from time import sleep` then `sleep(...)`;
- its nearest enclosing function is an `ast.AsyncFunctionDef`. A sync `def` nested in an `async def` is not.

Message: `f"{where} {function.name} blocks the event loop with time.sleep"`, where `where = self.where(path, call.lineno)` and `function` is that nearest `async def`. The list is sorted.

The catalog entry is `ConventionRule("async-sleep", AsyncSleepScanner, "blocks the event loop", forms=(...))`. The forms:
- `time-sleep`: `src/hscaffold/pkg/waiter.py` with `import time` on line 4, `class Waiter:`, `async def wait(self) -> None:` on line 10 and `time.sleep(1)` on line 12; culprit `"src/hscaffold/pkg/waiter.py:12 wait blocks the event loop with time.sleep"`. Allowed in the same folder: `src/hscaffold/pkg/poller.py`.
- `imported-sleep`: `packaging/release/waiter.py` with `from time import sleep` on line 4, `class ReleaseWaiter:`, `async def wait(self) -> None:` on line 10 and `sleep(1)` on line 12; culprit `"packaging/release/waiter.py:12 wait blocks the event loop with time.sleep"`.
~~~~

### <a id="k11"></a>K11: Catalog entries of the three rules and their rows in AGENT.md

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10) | [K12](#k12), [K29](#k29) |

**Files** (only this task may change them in its wave):

- `tests/convention/catalog/rule_catalog.py`

**Done when:** `uv run pytest tests/convention -n 2 --ignore=tests/convention/test_agent_md.py` passes, with no deselect, and `uv run ruff check tests/convention/catalog/rule_catalog.py` passes. `test_agent_md.py` is K29's, once the rows are written.

**Brief:**

~~~~text
Register the three rules in the catalog, the last code step of adding a rule (scanner, fixture, catalog line); K29 then writes their AGENT.md rows.

Specifications:
- REQ-T01-10: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md
- REQ-T06-20: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md
- REQ-T06-21: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md
- REQ-T01-09: docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md
- REQ-T01-06, `AGENT.md` "names every rule a test enforces and each test that enforces it": docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md
- D59, "`AGENT.md` gains the rows of the extended `process-runnable` rule, of the rule on agent runs and of the rule on `time.sleep` in asynchronous code": docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md

1. In `tests/convention/catalog/rule_catalog.py`:
   - import `RuleForm` (`tests.convention.catalog.form`), `AgentRunPathScanner` (`tests.convention.scanner.agent.run_path`) and `AsyncSleepScanner` (`tests.convention.scanner.coroutine.sleep`), keeping the first-party group sorted;
   - replace the `process-runnable` entry, and add the `agent-run-path` and `async-sleep` entries after it, exactly as the interface pins them.
2. The `AGENT.md` rows of the three rules are written by K29, which runs after this task: leave `AGENT.md` alone. Until K29 lands, `tests/convention/test_agent_md.py` fails on the new rules, so run the suite without that one file.

**No breach expected.** `test_repository_conventions.py::TestRepositoryConventions::test_the_repository_breaks_no_rule[process-runnable]` passes, because K20 to K26 removed every breach of `src/` and `packaging/` before K08 extended the rule. Exempt nothing.

Interface (the tests and the code meet on it): These are the catalog entries in `tests/convention/catalog/rule_catalog.py`. They use `RuleForm(name: str, culprit: str)` of `tests/convention/catalog/form.py` and `ConventionRule(rule_id, scanner, culprit, forms: Tuple[RuleForm, ...] = ())`, whose `cases()` returns `(f"{rule_id}/{form.name}", form.culprit)` for each form.

```python
ConventionRule("process-runnable", ProcessScanner, "outside", forms=(
    RuleForm("subprocess", "src/hscaffold/pkg/probe.py:12 starts a process with subprocess.run"),
    RuleForm("packaging-process", "packaging/release/tool.py:12 starts a process with subprocess.run"),
    RuleForm("urlopen", "src/hscaffold/pkg/fetch.py:12 does network input and output with urllib.request.urlopen"),
    RuleForm("http-connection", "src/hscaffold/pkg/fetch.py:12 does network input and output with http.client.HTTPConnection"),
    RuleForm("https-connection", "src/hscaffold/pkg/fetch.py:12 does network input and output with http.client.HTTPSConnection"),
    RuleForm("httpx-async-client", "src/hscaffold/pkg/fetch.py:12 does network input and output with httpx.AsyncClient"),
    RuleForm("httpx-client", "src/hscaffold/pkg/fetch.py:12 does network input and output with httpx.Client"),
    RuleForm("open-connection", "src/hscaffold/pkg/fetch.py:12 does network input and output with asyncio.open_connection"),
    RuleForm("start-server", "src/hscaffold/pkg/fetch.py:12 does network input and output with asyncio.start_server"),
    RuleForm("socket", "src/hscaffold/pkg/fetch.py:12 does network input and output with socket.socket"),
    RuleForm("create-connection", "src/hscaffold/pkg/fetch.py:12 does network input and output with socket.create_connection"),
    RuleForm("thread", "src/hscaffold/pkg/background.py:12 starts a thread or a pool with threading.Thread"),
    RuleForm("thread-pool", "src/hscaffold/pkg/telemetry.py:12 starts a thread or a pool with concurrent.futures.ThreadPoolExecutor"),
    RuleForm("process-pool", "src/hscaffold/pkg/pool.py:12 starts a thread or a pool with concurrent.futures.ProcessPoolExecutor"),
    RuleForm("to-thread", "src/hscaffold/pkg/exchange.py:12 starts a thread or a pool with asyncio.to_thread"),
    RuleForm("run-in-executor", "src/hscaffold/pkg/loop.py:12 starts a thread or a pool with run_in_executor"),
)),
ConventionRule("agent-run-path", AgentRunPathScanner, "against the one agent path", forms=(
    RuleForm("run-factory", "src/hscaffold/module/pkg/drafter.py:12 calls AgentRunFactory"),
    RuleForm("run", "src/hscaffold/extension/pkg/runner.py:12 calls AgentRun"),
    RuleForm("request", "src/hscaffold/core/pkg/asker.py:12 calls AgentRequest"),
    RuleForm("tier", "src/hscaffold/module/pkg/drafter.py:4 names AgentTier"),
    RuleForm("tool", "src/hscaffold/module/pkg/drafter.py:4 names AgentTool"),
    RuleForm("tier-constant", "src/hscaffold/module/pkg/drafter.py:10 Drafter.TIER is a tier constant"),
)),
ConventionRule("async-sleep", AsyncSleepScanner, "blocks the event loop", forms=(
    RuleForm("time-sleep", "src/hscaffold/pkg/waiter.py:12 wait blocks the event loop with time.sleep"),
    RuleForm("imported-sleep", "packaging/release/waiter.py:12 wait blocks the event loop with time.sleep"),
)),
```

The scanners, already written:
- `tests.convention.scanner.lifecycle.process.ProcessScanner(RuleScanner)`
- `tests.convention.scanner.agent.run_path.AgentRunPathScanner(RuleScanner)`
- `tests.convention.scanner.coroutine.sleep.AsyncSleepScanner(RuleScanner)`
Each has `breaches(self) -> List[str]`.


~~~~

### <a id="k12"></a>K12: Update the README of tests/convention

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 9 | [K11](#k11), [K29](#k29) | none |

**Files** (only this task may change them in its wave):

- `tests/convention/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder tests/convention` prints nothing.

**Brief:**

Update `tests/convention/README.md` for the rules this ticket adds and the forms of a rule, keeping its shape (the `readme` skill, `.claude/skills/readme/`, TKT-29).

Specifications:
- REQ-T01-06: docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md
- REQ-T01-10: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md
- REQ-T06-20: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md
- REQ-T06-21: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md
- REQ-T01-09: docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md
- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md

What to update:
- **The rule count:** 60 becomes 62, in the status note, the Mermaid label and the catalog paragraph.
- **How it works:**
  - `ConventionRule` gains `forms` (`RuleForm` of `catalog/form.py`: a form's sub-folder `fixtures/<rule>/<form>/` and its culprit) and `cases()`;
  - `RuleScanner.packaging_files()` and `PACKAGING_FOLDER`;
  - `CallTarget` of `scanner/call/target.py`, which resolves a call to its dotted name through the imports.
- **The four test files table:**
  - `test_broken_fixtures.py` runs every form and checks that a rule with forms keeps its broken files in its form folders;
  - `scanner/call/test_target.py` sits beside its scanner, as `test_layer_import.py` does.
- **The rules table:**
  - the `process-runnable` row: network calls, threads and pools, `to_thread`, `run_in_executor`, `packaging/`, `TelemetryWorker` allowed by path and name, and its 16 form folders;
  - new rows for `agent-run-path` (`scanner/agent/run_path.py`, `AgentRunPathScanner`, its 6 forms) and `async-sleep` (`scanner/coroutine/sleep.py`, `AsyncSleepScanner`, its 2 forms).
  Read the fixture files from `tests/convention/fixtures/<rule>/`.
- **The Structure tree:** `catalog/` now holds `RuleForm` (`form.py`), and the topic folders gain `agent/` (agent-run-path), `call/` (`CallTarget` and its test) and `coroutine/` (async-sleep).

Do not draw or change `.graphify/`, and leave the Code graph section's text alone (TKT-29). Write British English, with no em dash.

### <a id="k13"></a>K13: Tests of FileLock.wait, the lock wait that holds no thread

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `tests/core/file/lock/test_lock.py`

**Done when:** `uv run pytest --collect-only -q tests/core/file/lock/test_lock.py` collects with no error, and `uv run ruff check tests/core/file/lock/test_lock.py` passes. `uv run pytest tests/core/file/lock/test_lock.py -n 2 -k wait` fails only because `FileLock.wait` is not written yet.

**Brief:**

~~~~text
Extend `TestFileLock` in `tests/core/file/lock/test_lock.py` with the tests of `FileLock.wait`. This coroutine waits for a lock without a thread. `TicketFinish` and `TicketFixup` will await it instead of `asyncio.to_thread(lock.acquire, ...)` (K24), which the extended `process-runnable` rule refuses.

Specifications:
- REQ-T01-10, criterion 2 (no `asyncio.to_thread` anywhere but in the telemetry runnable): docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md
- REQ-T01-09, criterion 8 (asynchronous code waits with `asyncio.sleep`, never `time.sleep`): docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md
- D59, "the `asyncio.to_thread` calls and the thread pools go": docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md

Tests to add. Run each coroutine through `asyncio.run` (the `async-test` rule):
- `test_wait_takes_a_free_lock`: the instance holds the lock afterwards.
- `test_wait_returns_at_once_when_the_instance_already_holds_the_lock`.
- `test_wait_times_out_on_a_path_held_by_another_instance`: `pytest.raises(SELockTimeoutError)` with a timeout of 0.3 s, and the waiter holds nothing afterwards.
- `test_wait_lets_another_coroutine_free_the_lock`: `asyncio.gather` of `waiter.wait(5.0)` and a coroutine that sleeps 0.2 s, then releases the holder. The waiter ends holding the lock, well within the 5 s. A wait that blocks the event loop would time out instead.
- `test_a_path_below_a_regular_file_is_refused_by_wait`, with `SELockUnavailableError`.

Release every lock you take, in a `try`/`finally` as the existing tests do. Keep the existing tests unchanged. Follow AGENT.md's Tests section: one `Test<Subject>` class, no `__init__.py`, no mocks.

`FileLock.wait` is not written yet (K19), so the new tests fail with `AttributeError`. Collection must pass.

Interface (the tests and the code meet on it): Module `src/hscaffold/core/file/lock/lock.py`, class `FileLock`, unchanged but for one new coroutine, placed after `release` (async methods come after the sync ones):

```python
async def wait(self, timeout_s: float, poll_interval_s: float = 0.05) -> None: ...
```

`wait` takes the lock as `acquire` does, but sleeps with `asyncio.sleep(poll_interval_s)` between two tries of `try_acquire`, so that other coroutines run while it waits. It returns at once when this instance already holds the lock. It raises `SELockTimeoutError` (`hscaffold.core.file.lock.exception`) when the lock is not taken within `timeout_s` seconds, and `SELockUnavailableError` when the lock file cannot be created or opened. `acquire(timeout_s, poll_interval_s)` is unchanged.
~~~~

### <a id="k14"></a>K14: Tests that pin the steps that must hand no work to a thread, and their stand-in executor

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K21](#k21), [K22](#k22), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `tests/core/runnable/executor/stand_in_executor.py`
- `tests/engine/orchestrator/worktree/scratch/empty/test_empty.py`
- `tests/engine/orchestrator/worktree/scratch/unisolated/test_unisolated.py`
- `tests/module/board/release/publish/index/folder/test_folder.py`
- `tests/module/board/release/release/test_plain.py`
- `tests/module/ticket/assignee/assignee/test_claim.py`
- `tests/module/ticket/assignee/assignee/test_other.py`

**Done when:** `uv run pytest --collect-only -q` on the seven files of the list collects with no error, and `uv run ruff check` on them passes. `uv run pytest tests/engine/orchestrator/worktree/scratch tests/module/board/release tests/module/ticket/assignee -n 2 -k with_no_thread` fails only on the six new tests, each because `refused` names the step handed to `asyncio.to_thread`.

**Brief:**

~~~~text
Write the tests that pin that six coroutines hand no work to a thread, and the stand-in executor they share. Today each one moves a blocking step to a thread with `asyncio.to_thread`. The extended `process-runnable` rule refuses that even inside a runnable. K21, K22 and K23 will call those steps directly on the event loop.

Specifications:
- REQ-T01-10, criterion 2: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md
- D59, "the `asyncio.to_thread` calls and the thread pools go": docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md
- D47, today's behaviour kept: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md
- REQ-T06-23 (the scratch areas): docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md
- BR-F5-11 (the assignee's questions): docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md

What to write:
1. `StandInExecutor` in `tests/core/runnable/executor/stand_in_executor.py`, exactly as the interface pins it (a helper class gets its own file). Call `super().__init__(max_workers=1)`: a `ThreadPoolExecutor` starts no thread until a task is submitted, and this `submit` submits none.
2. One test in each file below, named as given. Each test runs one coroutine through `asyncio.run`. That coroutine first calls `executor.install()`, then drives the code with the file's own fixtures and helpers. The test asserts `executor.refused == []`, plus the result the file's other tests already assert. Assert on `refused`, not on an exception, since the code may catch it.
   - `tests/engine/orchestrator/worktree/scratch/empty/test_empty.py`: `test_the_empty_folder_is_verified_with_no_thread` (prepare, verify, dispose).
   - `tests/engine/orchestrator/worktree/scratch/unisolated/test_unisolated.py`: `test_the_project_is_digested_with_no_thread` (prepare, verify, dispose).
   - `tests/module/board/release/publish/index/folder/test_folder.py`: `test_the_published_file_is_read_with_no_thread` (`sha256` of a published file).
   - `tests/module/board/release/release/test_plain.py`: `test_the_documents_are_written_with_no_thread` (the file's main release case).
   - `tests/module/ticket/assignee/assignee/test_claim.py`: `test_the_claim_is_confirmed_with_no_thread` (the confirmation answered yes).
   - `tests/module/ticket/assignee/assignee/test_other.py`: `test_a_ticket_of_someone_else_is_left_with_no_thread` (the question about the holder).
   Add no other file, and change no existing test.
3. If a step other than the one the callers move hands work to the default executor (`loop.getaddrinfo` does for a host name), report it as blocked rather than widening the pin.

Today each new test fails because `refused` names the step that `asyncio.to_thread` handed over. Nothing else may fail. Follow AGENT.md's Tests section: no `__init__.py`, no mocks, coroutines through `asyncio.run`.

Interface (the tests and the code meet on it): Test helper `tests/core/runnable/executor/stand_in_executor.py`, imported as `from tests.core.runnable.executor.stand_in_executor import StandInExecutor`:

```python
ParamsT = ParamSpec("ParamsT")
ResultT = TypeVar("ResultT")


class StandInExecutor(ThreadPoolExecutor):  # an executor that runs nothing
    def __init__(self) -> None: ...  # refused: List[str], empty
    def install(self) -> None: ...
    def submit(self, fn: Callable[ParamsT, ResultT], /, *args: ParamsT.args, **kwargs: ParamsT.kwargs) -> Future[ResultT]: ...
```

`install()` makes it the default executor of the running event loop (`asyncio.get_running_loop().set_default_executor(self)`), which `asyncio.to_thread` and `run_in_executor(None, ...)` use. `submit` appends the `__qualname__` of the call (its `repr` when it has none) to `refused`, then raises `RuntimeError`. It never starts a thread.

The code under test keeps its public interface: `EmptyFolder(project)` and `UnisolatedFolder(project)` with `prepare()`, `verify()` and `dispose()`; `FolderIndex.sha256(record, version)`; `ReleaseFlow.release()` as `test_plain.py` drives it; `TicketAssignee.ensure(ticket_ids)`.
~~~~

### <a id="k15"></a>K15: Tests of the webhook sink sending through HttpExchange

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/notify/sink/webhook/test_webhook.py`

**Done when:** `uv run pytest --collect-only -q tests/engine/orchestrator/notify/sink/webhook/test_webhook.py` collects with no error, `uv run ruff check tests/engine/orchestrator/notify/sink/webhook/test_webhook.py` passes, and `uv run pytest tests/engine/orchestrator/notify/sink/webhook/test_webhook.py -n 2` passes on the current code.

**Brief:**

~~~~text
Extend `TestWebhookSink` in `tests/engine/orchestrator/notify/sink/webhook/test_webhook.py` for the sink that sends through the engine's one HTTP exchange instead of `urlopen` in a thread (K20).

Specifications:
- REQ-T01-10, criteria 1, 2 and 4 (one `HttpExchange` sends every HTTP request of the engine): docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md
- REQ-T06-25, criterion 2 (the webhook sink): docs/specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md
- REQ-T08-03 (no credential in a log or an error): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

Tests to add, with the file's `StandInServer` and helpers:
- `test_a_redirect_is_not_followed_and_is_a_failed_sink`, parametrized over 301, 302, 307 and 308 (the stand-in sends no `Location`): `SENotifySinkFailedError`, `len(server.posted) == 1`, and `_assert_nothing_holds_the_address` at `DEBUG`.
- `test_an_address_with_no_host_is_a_failed_sink` with `f"http:///hook?token={TOKEN}"`: `SENotifySinkFailedError`, and nothing holds the address.

Keep every existing test unchanged: they pin the behaviour the change keeps, the `DEBUG` log test included. All of the file's tests pass today and must still pass after K20: they are the regression net of the change.

Interface (the tests and the code meet on it): Module `src/hscaffold/engine/orchestrator/notify/sink/webhook/webhook.py`, class `WebhookSink(NotifySink)`, its constructor `(config, store=None, timeout_s=OrchestratorNotifyConfig.TIMEOUT_S, logger=None)` and `ALLOWED_SCHEMES` unchanged:

```python
async def deliver(self, notification: Notification) -> None: ...
```

`deliver` posts `notification.to_json()`, encoded in UTF-8, with the header `Content-Type: application/json`, through one `HttpExchange` (`hscaffold.core.http.exchange.exchange`). The exchange is built by `HttpExchangeFactory("post", address, {"Content-Type": "application/json"}, body, self.timeout_s, trust_env=True)` (`hscaffold.core.http.exchange.factory.factory`) and awaited with `execute()`. A redirect is not followed. `deliver` raises `SENotifySinkFailedError` (`hscaffold.engine.orchestrator.notify.exception`) when the keyring gives no address, the scheme is neither `http` nor `https`, the request is refused (`SEInvalidHttpRequestException`), the exchange gets no answer (`SEHttpUnreachable`: nothing listens, or the server is slower than `timeout_s`), or the answer's status is 300 or more. The error's cause names no address, and no cause that may quote it is kept. It logs neither the address nor its token, at any level.
~~~~

### <a id="k16"></a>K16: Tests of TicketStatus finding the common Git folder as a coroutine

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K23](#k23) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/progress/status/test_status.py`

**Done when:** `uv run pytest --collect-only -q tests/module/ticket/progress/status/test_status.py` collects with no error, and `uv run ruff check tests/module/ticket/progress/status/test_status.py` passes. `uv run pytest tests/module/ticket/progress/status/test_status.py -n 2` fails only on the tests that await `record_stop` or `sources`.

**Brief:**

~~~~text
Update `TestTicketStatus` in `tests/module/ticket/progress/status/test_status.py`. `TicketStatus` will stop running Git in a `ThreadPoolExecutor` with an event loop of its own: it will await Git, so `record_stop` and `sources` become coroutines (K23).

Specifications:
- REQ-T01-10, criterion 2 (no thread pool but the telemetry runnable's thread): docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md
- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md
- UC-F5-10 (the report and the hand stop): docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md

What to change:
- Every direct call of `flow.record_stop(...)` becomes `asyncio.run(flow.record_stop(...))`, and every direct call of `flow.sources(...)` becomes `asyncio.run(flow.sources(...))`, inside `pytest.raises` too. Assert the same results.
- Add `test_record_stop_and_sources_are_coroutines` (`inspect.iscoroutinefunction`).
- Leave the tests that go through `status()` unchanged.

Today the changed tests fail, because `asyncio.run` refuses what the synchronous methods return. Collection must pass.

Interface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/progress/status/status.py`, class `TicketStatus(TicketFlow)`, its constructor and `status(...)` unchanged. Two public methods become coroutines:

```python
async def record_stop(self, ticket_id: str, reason: Optional[str]) -> None: ...
async def sources(self, refs: Optional[List[str]]) -> List[JournalProgressSource]: ...
```

Both find the common Git folder by awaiting `GitProcess().call(["rev-parse", "--git-common-dir"], root)`, with no thread and no event loop of their own. Their results, refusals and exceptions are those of today (`SETicketIdInvalid`, `SETicketProgressNoJournal`, `SEJournalError`, `SEGitError`, `SETicketConfigRefused`, `SETicketModuleOff`).
~~~~

### <a id="k17"></a>K17: Tests of PackagingProcess and PackageDownload, the runnables of core/packaging the installer runs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K25](#k25), [K30](#k30) |

**Files** (only this task may change them in its wave):

- `tests/core/packaging/process/test_process.py`
- `tests/core/packaging/process/factory/test_factory.py`
- `tests/core/packaging/download/test_download.py`
- `tests/core/packaging/download/factory/test_factory.py`

**Done when:** `uv run pytest --collect-only -q tests/core/packaging/process tests/core/packaging/download` fails only on the imports of `hscaffold.core.packaging.process` and `hscaffold.core.packaging.download`, which are not written yet, and `uv run ruff check tests/core/packaging/process tests/core/packaging/download` passes.

**Brief:**

~~~~text
Write the tests of the two runnables of `src/hscaffold/core/packaging/` that the engine's wheel installer will run (K25, K26), and of their factories:
- `PackagingProcess` is the child process of a packaging step, with its two outputs kept apart. `RegistryListing` is rebased on it, so the logic is written once (AGENT.md, generic base classes).
- `PackageDownload` downloads one file.

Specifications:
- REQ-T01-10, criteria 1, 2, 3 and 11 (a process or a network call only inside an `AsyncRunnable` built by its factory; the programs of `packaging/` started by a runnable): docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md
- D36 (runnables and generic base classes): docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md
- REQ-T13-11, criterion 2 (the install downloads the wheel, then installs it): docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md

Files and cases:
- `tests/core/packaging/process/test_process.py` (`TestPackagingProcess`). The arguments are kept as given. The two outputs of a `sys.executable -c ...` that prints to each stream are kept apart. A non-zero exit code is kept and raises nothing. Output that is not UTF-8 is decoded with replacement characters. A program that does not exist makes `execute()` raise `OSError`. A process bounded by `asyncio.wait_for(process.execute(), 0.5)` that sleeps longer ends in `TimeoutError` and is killed (its `process.returncode` is set). `close()` before `initialize()` is safe. A process that has not run holds `output == ""`, `error_output == ""` and `exit_code is None`.
- `tests/core/packaging/process/factory/test_factory.py` (`TestPackagingProcessFactory`): `create()` returns a `PackagingProcess` with the arguments, not run, and a new instance on each call.
- `tests/core/packaging/download/test_download.py` (`TestPackageDownload`), with `StandInServer` of `tests/packaging/marketplace/wheel/stand_in_server.py`. The file is written whole to the path, and `written_b` is its size. An address the server does not serve raises `urllib.error.HTTPError`. An address where nothing listens raises `urllib.error.URLError`. `close()` before `initialize()` is safe. Nothing is written before `run()`.
- `tests/core/packaging/download/factory/test_factory.py` (`TestPackageDownloadFactory`): `create()` returns a new `PackageDownload` holding the four values.

Use `sys.executable` for every program, so the tests run on Windows, macOS and Linux. Run coroutines through `asyncio.run`. One `Test<Subject>` class per file, no `__init__.py`, no mocks. The tests of `tests/core/packaging/listing/` stay as they are, and must still pass after K25.

The modules do not exist yet: the only collection errors you may report are the imports of `hscaffold.core.packaging.process` and `hscaffold.core.packaging.download`.

Interface (the tests and the code meet on it): Modules of `src/hscaffold/core/packaging/`. Each imports only the standard library and `hscaffold.core.runnable`, since the bundle carries them beside the installer, which runs before the engine is installed.

`process/process.py` and `process/factory/factory.py`:

```python
class PackagingProcess(AsyncRunnable):  # the child process of a packaging step, its two outputs kept apart
    def __init__(self, arguments: List[str], logger: Optional[Logger] = None) -> None: ...
    # arguments (List[str]), output (str, ""), error_output (str, ""), exit_code (Optional[int], None),
    # process (Optional[asyncio.subprocess.Process], None)
    async def initialize(self) -> None: ...  # acquires nothing
    async def run(self) -> None: ...         # starts the program on the argument list, no shell; OSError when it cannot start
    async def close(self) -> None: ...       # kills a process still running and waits for it; safe before initialize


class PackagingProcessFactory(RunnableFactory[PackagingProcess]):
    def __init__(self, arguments: List[str], logger: Optional[Logger] = None) -> None: ...
    def create(self) -> PackagingProcess: ...
```

`listing/listing.py`: `class RegistryListing(PackagingProcess)`. Its constructor `(interpreter: Path, script: Path, logger: Optional[Logger] = None)` and its attributes `interpreter`, `script`, `arguments`, `output`, `error_output`, `exit_code` and `process` are unchanged, and so is `RegistryListingFactory`.

`download/download.py` and `download/factory/factory.py`:

```python
class PackageDownload(AsyncRunnable):  # the one download of a file from a web address into a path
    def __init__(self, url: str, path: Path, timeout_s: float, chunk_size_b: int, logger: Optional[Logger] = None) -> None: ...
    # url, path, timeout_s, chunk_size_b, written_b (int, 0 until run ends), response (None until initialize opens it)
    async def initialize(self) -> None: ...  # opens the answer: urllib.request.urlopen(url, timeout=timeout_s)
    async def run(self) -> None: ...         # writes the answer to path in chunks of chunk_size_b
    async def close(self) -> None: ...       # closes the answer if open; safe before initialize


class PackageDownloadFactory(RunnableFactory[PackageDownload]):
    def __init__(self, url: str, path: Path, timeout_s: float, chunk_size_b: int, logger: Optional[Logger] = None) -> None: ...
    def create(self) -> PackageDownload: ...
```

`PackagingProcess.run` keeps a non-zero exit code and raises nothing for it. Its outputs are decoded in UTF-8 with errors replaced, and never logged. `PackageDownload` raises `OSError` when the address cannot be reached (`urllib.error.URLError`), answers a status of 400 or more (`urllib.error.HTTPError`), is too slow, or the file cannot be written. An `http.client.HTTPException` is raised as `OSError(f"The download of {url} failed.")` from it. A caller bounds either runnable with `asyncio.wait_for(runnable.execute(), timeout_s)`. Each factory builds a new runnable, not initialised, on every `create()`.
~~~~

### <a id="k18"></a>K18: Tests of the wheel installer carrying the engine files it runs, and of the bundle

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K26](#k26) |

**Files** (only this task may change them in its wave):

- `tests/packaging/marketplace/wheel/conftest.py`
- `tests/packaging/marketplace/wheel/test_wheel.py`
- `tests/packaging/marketplace/test_build.py`

**Done when:** `uv run pytest --collect-only -q tests/packaging/marketplace/wheel tests/packaging/marketplace/test_build.py` collects with no error, and `uv run ruff check tests/packaging/marketplace/wheel tests/packaging/marketplace/test_build.py` passes. The new and changed tests fail only because `MarketplacePlugin.ENGINE_FILES` and the carried files are not written yet.

**Brief:**

~~~~text
Update the tests of the wheel installer and of the marketplace bundle. The installer will run its download and its install command as runnables of `core/packaging/` (K25). The bundle will carry the few engine files they need beside the script (K26), since the script runs before the engine is installed.

Specifications:
- REQ-T01-10, criteria 1, 3, 11 and 12 (`packaging/` read as `src/` is; its programs started by a runnable; outputs, messages and exit codes as today): docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md
- REQ-T10-09 (the bundle): docs/specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md
- REQ-T13-11, criterion 2 (download, SHA-256 check, then `uv tool install` or `pipx install`): docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

What to change:
- `tests/packaging/marketplace/wheel/conftest.py`: the `script` fixture copies `wheel.py` and, as the bundle builder does, each file of `MarketplacePlugin.ENGINE_FILES` from `src/hscaffold/<file>` to `<copy folder>/hscaffold/<file>`. Read the constant by loading `packaging/marketplaces/plugin.py` by path, as `tests/packaging/marketplace/test_plugin.py` does. Every other fixture stays.
- `tests/packaging/marketplace/wheel/test_wheel.py`:
  - replace `test_the_script_imports_only_the_standard_library` with `test_the_script_and_the_engine_files_it_carries_import_only_the_standard_library_and_one_another`. For `wheel.py` and each carried file, every import is of the standard library, of `__future__`, or of a module `hscaffold....` whose file is among the carried ones;
  - add `test_the_script_installs_with_no_engine_installed`, marked `NOT_WINDOWS`. It runs `[sys.executable, "-S", str(script)]` (no site packages, so only the carried copies are found) with `uv` among the stand-in installers, and expects exit code 0 and the stdout of the existing program test;
  - keep every other test as it is: the exit codes, the lines written and the errors (`URLError`, `OSError`, `FileNotFoundError`) do not change.
- `tests/packaging/marketplace/test_build.py`:
  - `TREE` gains `hscaffold/skills/hscaffold-install/scripts/hscaffold/<file>` for each file of `ENGINE_FILES` as the interface lists them;
  - add `test_the_bundle_carries_the_engine_files_of_the_repository_unchanged`: each copied file has the bytes of `src/hscaffold/<file>`.

The carried files and `ENGINE_FILES` do not exist yet. Collection must pass, and the new and changed tests fail only on them. Coroutines run through `asyncio.run`; no mocks.

Interface (the tests and the code meet on it): `packaging/marketplaces/plugin.py`, class `MarketplacePlugin`: two new constants, the rest unchanged.

```python
ENGINE_FOLDER: ClassVar[str] = "hscaffold"
ENGINE_FILES: ClassVar[Tuple[str, ...]] = (
    "__init__.py",
    "core/__init__.py",
    "core/packaging/__init__.py",
    "core/packaging/download/__init__.py",
    "core/packaging/download/download.py",
    "core/packaging/download/factory/__init__.py",
    "core/packaging/download/factory/factory.py",
    "core/packaging/process/__init__.py",
    "core/packaging/process/factory/__init__.py",
    "core/packaging/process/factory/factory.py",
    "core/packaging/process/process.py",
    "core/runnable/__init__.py",
    "core/runnable/asynchronous.py",
    "core/runnable/base.py",
    "core/runnable/factory/__init__.py",
    "core/runnable/factory/factory.py",
    "core/runnable/synchronous.py",
)
```

`write()` copies each file of `ENGINE_FILES`, byte for byte, from the folder of the imported `hscaffold` package (`src/hscaffold/` in the repository) to `skills/hscaffold-install/scripts/hscaffold/<file>`, beside `wheel.py` and `wheel.json`. A missing one raises `FileNotFoundError` before the earlier build is removed, as a missing script does.

`packaging/marketplaces/wheel.py`, class `WheelInstall`: its constants, its constructor, `installer()`, `digest(path)`, `download(folder)`, `install()` and `main()`, its exit codes (0, 1, 2, 3) and every line it writes are unchanged. `download` runs one `PackageDownload` built by `PackageDownloadFactory(settings["url"], path, self.TIMEOUT_S, self.CHUNK_SIZE_B)` through `asyncio.run`, and raises what it raises. The install command runs as one `PackagingProcess` built by `PackagingProcessFactory(command)`, bounded by `asyncio.wait_for(..., self.TIMEOUT_S)`. Its exit code is -1 when it cannot start or runs past that bound. Its `output`, then its `error_output`, are written to the standard output as they are, line ends as `subprocess.run(text=True)` gave them. The script imports only the standard library and the modules of `ENGINE_FILES`, so it runs from the bundle with no engine installed (`python -S`).
~~~~

### <a id="k19"></a>K19: FileLock.wait, the lock wait of core that holds no thread

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K13](#k13) | [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/core/file/lock/lock.py`

**Done when:** `uv run pytest tests/core/file/lock -n 2` passes. `uv run ruff check src/hscaffold/core/file/lock/lock.py` and `uv run ruff format --check src/hscaffold/core/file/lock/lock.py` pass. `uv run pytest tests/convention/test_repository_conventions.py -n 2 -k "not process-runnable"` passes.

**Brief:**

~~~~text
Add `FileLock.wait` to `src/hscaffold/core/file/lock/lock.py`: the asynchronous form of `acquire`. The finish flows (K24) await it instead of moving `acquire` to a thread. It lives in `core`, the lowest layer that needs it, as a method of the lock's one class (AGENT.md, one class per entity).

Specifications:
- REQ-T01-10, criterion 2: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md
- REQ-T01-09, criterion 8 (no `time.sleep` in an `async def`: the new `async-sleep` rule of K10): docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md
- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md

Constraints:
- Write the deadline check and the timeout error once, in a private helper that `acquire` and `wait` share (similar logic written once). It logs at `ERROR` before raising, with the message `acquire` raises today.
- Use `asyncio.sleep`, never `time.sleep`, in `wait`. Leave `acquire` behaving exactly as today.
- Write a Google docstring with `Args:` and `Raises:`. Log at `DEBUG` and `INFO` as `acquire` and `try_acquire` do. Keep the banners, and put async methods after the sync ones.

The tests are in `tests/core/file/lock/test_lock.py` (K13).

Interface (the tests and the code meet on it): Module `src/hscaffold/core/file/lock/lock.py`, class `FileLock`, unchanged but for one new coroutine, placed after `release` (async methods come after the sync ones):

```python
async def wait(self, timeout_s: float, poll_interval_s: float = 0.05) -> None: ...
```

`wait` takes the lock as `acquire` does, but sleeps with `asyncio.sleep(poll_interval_s)` between two tries of `try_acquire`, so that other coroutines run while it waits. It returns at once when this instance already holds the lock. It raises `SELockTimeoutError` (`hscaffold.core.file.lock.exception`) when the lock is not taken within `timeout_s` seconds, and `SELockUnavailableError` when the lock file cannot be created or opened. `acquire(timeout_s, poll_interval_s)` is unchanged.
~~~~

### <a id="k20"></a>K20: WebhookSink sends through HttpExchange, with no urlopen and no thread

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K15](#k15) | [K08](#k08), [K28](#k28) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/notify/sink/webhook/webhook.py`

**Done when:** `uv run pytest tests/engine/orchestrator/notify -n 2` passes. `git grep -nE "to_thread|urlopen" -- src/hscaffold/engine/orchestrator/notify/sink/webhook/webhook.py` prints nothing. `uv run ruff check src/hscaffold/engine/orchestrator/notify/sink/webhook/webhook.py` and `uv run pytest tests/convention/test_repository_conventions.py -n 2 -k "not process-runnable"` pass.

**Brief:**

~~~~text
Move `WebhookSink` in `src/hscaffold/engine/orchestrator/notify/sink/webhook/webhook.py` off `urllib.request.urlopen` run through `asyncio.to_thread`, onto the engine's one HTTP exchange. This removes two breaches of the extended rule: webhook.py:90 (urlopen outside an `AsyncRunnable`) and webhook.py:116 (`asyncio.to_thread`). `HttpExchange` is already an `AsyncRunnable` of `core`, built by its factory, so no new runnable is written.

Specifications:
- REQ-T01-10, criteria 1, 2 and 4: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md
- REQ-T06-25, criterion 2: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md
- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md
- D59 and D47: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

What to do:
- `_post` becomes `async def _post(self, address: str, body: bytes) -> None`, after `_failure` under the Internal banner. It builds the exchange with the factory, awaits `execute()`, logs the status at `DEBUG` (never the address), and raises `self._failure(...)` for a status of 300 or more, logged at `ERROR` first.
- `deliver` awaits `_post`. It maps `SEHttpUnreachable` and `SEInvalidHttpRequestException` to `self._failure(type(error).__name__)` `from None`, as it maps `OSError` today. `trust_env=True` keeps the proxy settings of the environment that `urlopen` read (D47).
- Remove the imports of `asyncio`, `HTTPException`, `Request` and `urlopen`, and update the docstrings (`Raises:`, and `Notes:` on the redirect).

The tests are in `tests/engine/orchestrator/notify/sink/webhook/test_webhook.py` (K15).

Interface (the tests and the code meet on it): Module `src/hscaffold/engine/orchestrator/notify/sink/webhook/webhook.py`, class `WebhookSink(NotifySink)`, its constructor `(config, store=None, timeout_s=OrchestratorNotifyConfig.TIMEOUT_S, logger=None)` and `ALLOWED_SCHEMES` unchanged:

```python
async def deliver(self, notification: Notification) -> None: ...
```

`deliver` posts `notification.to_json()`, encoded in UTF-8, with the header `Content-Type: application/json`, through one `HttpExchange` (`hscaffold.core.http.exchange.exchange`). The exchange is built by `HttpExchangeFactory("post", address, {"Content-Type": "application/json"}, body, self.timeout_s, trust_env=True)` (`hscaffold.core.http.exchange.factory.factory`) and awaited with `execute()`. A redirect is not followed. `deliver` raises `SENotifySinkFailedError` (`hscaffold.engine.orchestrator.notify.exception`) when the keyring gives no address, the scheme is neither `http` nor `https`, the request is refused (`SEInvalidHttpRequestException`), the exchange gets no answer (`SEHttpUnreachable`: nothing listens, or the server is slower than `timeout_s`), or the answer's status is 300 or more. The error's cause names no address, and no cause that may quote it is kept. It logs neither the address nor its token, at any level.
~~~~

### <a id="k21"></a>K21: EmptyFolder and UnisolatedFolder read their folders on the event loop, with no thread

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K14](#k14) | [K08](#k08), [K28](#k28) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py`
- `src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py`

**Done when:** `uv run pytest tests/engine/orchestrator/worktree/scratch -n 2` passes, the two pins of K14 included. `git grep -n "to_thread" -- src/hscaffold/engine/orchestrator/worktree/scratch` prints nothing. `uv run ruff check` on the two files and `uv run pytest tests/convention/test_repository_conventions.py -n 2 -k "not process-runnable"` pass.

**Brief:**

~~~~text
Remove the two `asyncio.to_thread` calls of the scratch areas, which the extended `process-runnable` rule refuses everywhere but in `TelemetryWorker`, even in a runnable: empty.py:153 and unisolated.py:58.

Specifications:
- REQ-T01-10, criterion 2: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md
- D59, "the `asyncio.to_thread` calls and the thread pools go": docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md
- REQ-T06-23 (the areas of a read-only call): docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

What to do. These are reads of the local disk, not network, process or thread work, so no runnable is needed. The step runs directly on the event loop:
- `src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py`: `verify` calls `self._written(self.area.root)` directly. Remove `import asyncio`, now unused.
- `src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py`: `_snapshot` becomes a sync helper, `def _snapshot(self) -> List[FileDigest]`, calling `self.digest.snapshot()`. `prepare` and `verify` call it without `await`. Remove `import asyncio`. Its docstring says the project is digested on the event loop, no longer off it.
- Keep every result, refusal, exception and log message as it is. Keep the banners and the order (sync helpers before async ones).

The pins are `test_the_empty_folder_is_verified_with_no_thread` and `test_the_project_is_digested_with_no_thread` (K14). The rest of `tests/engine/orchestrator/worktree/scratch/` must still pass.

**Interface.** Module `src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py`, class `EmptyFolder(ScratchSpace)`, its constructor `(project, folder=None, logger=None)` and its public coroutines unchanged:

```python
async def prepare(self) -> ScratchArea: ...
async def verify(self) -> None: ...
async def dispose(self) -> None: ...
```

`verify` calls the sync helper `self._written(self.area.root) -> List[str]` directly, with no thread. Module `src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py`, class `UnisolatedFolder(ScratchSpace)`, its constructor `(project, folder=None, logger=None)`, `prepare`, `verify` and `dispose` unchanged; its helper becomes sync, `def _snapshot(self) -> List[FileDigest]`, under the sync helpers. No exception is added or removed.
~~~~

### <a id="k22"></a>K22: FolderIndex and ReleaseFlow read and write their files on the event loop, with no thread

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K14](#k14) | [K08](#k08), [K28](#k28) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/release/publish/index/folder/folder.py`
- `src/hscaffold/module/board/release/release.py`

**Done when:** `uv run pytest tests/module/board/release -n 2` passes, the two pins of K14 included. `git grep -n "to_thread" -- src/hscaffold/module/board/release` prints nothing. `uv run ruff check` on the two files and `uv run pytest tests/convention/test_repository_conventions.py -n 2 -k "not process-runnable"` pass.

**Brief:**

~~~~text
Remove the three `asyncio.to_thread` calls of the release flow, which the extended `process-runnable` rule refuses: folder.py:102 and :105, and release.py:514.

Specifications:
- REQ-T01-10, criterion 2: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md
- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

What to do. These are local file reads and writes, so no runnable is needed. They run directly on the event loop:
- `src/hscaffold/module/board/release/publish/index/folder/folder.py`: in `FolderIndex.sha256`, call `published.is_file()` and `ArtefactChecksums().record(record.name, [published], folder)` directly. Remove `import asyncio` if nothing else uses it. Replace the `Notes:` bullet "The file is read off the event loop." with one saying the one published file is read on the event loop.
- `src/hscaffold/module/board/release/release.py`: `written = documents.write(record, folder, definition, tickets)`, called directly. `asyncio` stays imported, for `get_running_loop` and `sleep`.
- Keep every result, line written, exception and log message as it is.

The pins are `test_the_published_file_is_read_with_no_thread` and `test_the_documents_are_written_with_no_thread` (K14). The rest of `tests/module/board/release/` must still pass. `src/hscaffold/module/board/` is not held by another ticket below `release/`. Its README is held by T9.37, and K28 updates it.

**Interface.** Module `src/hscaffold/module/board/release/publish/index/folder/folder.py`, class `FolderIndex(ArtefactIndex)`, its constructor `(root, logger=None)`, `handles(publish_to) -> bool` and this coroutine unchanged:

```python
async def sha256(self, record: ReleaseArtefactRecord, version: str) -> Optional[str]: ...
```

It reads the one published file on the event loop, with no thread. Module `src/hscaffold/module/board/release/release.py`, class `ReleaseFlow(BoardFlow)`: its public methods and `async def _write(self, config, adapter, version, last_tag, head, definition) -> List[str]` keep their signatures, and `_write` calls `documents.write(record, folder, definition, tickets)` directly. No exception is added or removed.
~~~~

### <a id="k23"></a>K23: TicketAssignee asks on the event loop, and TicketStatus awaits Git with no thread pool

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K14](#k14), [K16](#k16) | [K08](#k08), [K28](#k28) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/assignee/assignee.py`
- `src/hscaffold/module/ticket/progress/status/status.py`

**Changes for its callers:** `hscaffold.module.ticket.progress.status.status.TicketStatus.record_stop`, `hscaffold.module.ticket.progress.status.status.TicketStatus.sources`

**Done when:** `uv run pytest tests/module/ticket/assignee tests/module/ticket/progress tests/module/ticket/group tests/command/ticket -n 2` passes. `git grep -nE "to_thread|ThreadPoolExecutor" -- src/hscaffold/module/ticket/assignee src/hscaffold/module/ticket/progress` prints nothing. `uv run ruff check` on the two files and `uv run pytest tests/convention/test_repository_conventions.py -n 2 -k "not process-runnable"` pass.

**Brief:**

~~~~text
Remove the thread work of two ticket flows, which the extended `process-runnable` rule refuses: assignee.py:392 and :394 (`asyncio.to_thread` around the two questions asked to the person), and status.py:123 (a `ThreadPoolExecutor` that runs Git in an event loop of its own).

Specifications:
- REQ-T01-10, criterion 2: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md
- D59, "the `asyncio.to_thread` calls and the thread pools go": docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md
- BR-F5-11 and D44 (the assignee): docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md
- UC-F5-10 (the status): docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

What to do:
- `src/hscaffold/module/ticket/assignee/assignee.py`: `_settle` calls `self._leave(held)` and, when there are free tickets, `self._confirm(list(free), me, team)` directly. The questions are asked on the event loop, as every other `ConfirmPrompt` of `module/` and `engine/` is (`ReleaseFlow`, `Upgrade`, `Uninstall`...). `ensure` runs before the work it guards starts (group run, group planning, plan), so nothing waits on the answer. Update the class `Notes:` ("the questions are asked in a thread") and the `_settle` `Notes:` bullet to say so. Remove `import asyncio` if only `Lock` is left (it is imported from `asyncio` by name).
- `src/hscaffold/module/ticket/progress/status/status.py`: `_common_folder` becomes `async def _common_folder(self) -> Path`, awaiting `GitProcess().call(["rev-parse", "--git-common-dir"], self.root)`. `record_stop` and `sources` become coroutines that await it, and `status()` awaits them. Remove the `ThreadPoolExecutor` import and its `Notes:` bullet. Place the async methods after the sync ones of each banner.
- Keep every line written, exit code, exception and log message as it is.

The only importers of `record_stop` and `sources` are this file and `tests/module/ticket/progress/status/test_status.py` (K16). `command/ticket/ticket.py` calls `status()` only. The pins are `test_the_claim_is_confirmed_with_no_thread` and `test_a_ticket_of_someone_else_is_left_with_no_thread` (K14). K28 updates `src/hscaffold/module/ticket/README.md`.

Interface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/progress/status/status.py`, class `TicketStatus(TicketFlow)`, its constructor and `status(...)` unchanged. Two public methods become coroutines:

```python
async def record_stop(self, ticket_id: str, reason: Optional[str]) -> None: ...
async def sources(self, refs: Optional[List[str]]) -> List[JournalProgressSource]: ...
```

Both find the common Git folder by awaiting `GitProcess().call(["rev-parse", "--git-common-dir"], root)`, with no thread and no event loop of their own. Their results, refusals and exceptions are those of today (`SETicketIdInvalid`, `SETicketProgressNoJournal`, `SEJournalError`, `SEGitError`, `SETicketConfigRefused`, `SETicketModuleOff`).
~~~~

### <a id="k24"></a>K24: TicketFinish and TicketFixup await the finish lock with FileLock.wait

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K13](#k13), [K19](#k19) | [K08](#k08), [K28](#k28) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/finish/finish.py`
- `src/hscaffold/module/ticket/finish/fixup/fixup.py`

**Done when:** `uv run pytest tests/module/ticket/finish tests/core/file/lock -n 2` passes. `git grep -n "to_thread" -- src/hscaffold/module/ticket/finish` prints nothing. `uv run ruff check` on the two files and `uv run pytest tests/convention/test_repository_conventions.py -n 2 -k "not process-runnable"` pass.

**Brief:**

Replace the two waits for the finish lock that run in a thread, which the extended `process-runnable` rule refuses even in these `AsyncRunnable`s: finish.py:205 and fixup.py:287.

Specifications:
- REQ-T01-10, criterion 2: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md
- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md
- UC-F5-13 (the fix-up of a finished ticket): docs/specs/02-functional/f05-tickets/use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

What to do:
- `src/hscaffold/module/ticket/finish/finish.py`: in `_take_lock`, replace `await asyncio.to_thread(self.lock.acquire, self.LOCK_TIMEOUT_S)` with `await self.lock.wait(self.LOCK_TIMEOUT_S)`.
- `src/hscaffold/module/ticket/finish/fixup/fixup.py`: in `_take_lock`, `await self.lock.wait(TicketFinish.LOCK_TIMEOUT_S)`.
- `FileLock.wait(timeout_s, poll_interval_s=0.05)` is written by K19 in `src/hscaffold/core/file/lock/lock.py`. It raises `SELockTimeoutError` and `SELockUnavailableError` as `acquire` does, so the `Raises:` sections stay.
- The docstrings say "in a thread": write "without blocking the event loop". Remove `import asyncio` from each file if nothing else uses it.

The tests of `tests/module/ticket/finish/` must still pass, and the lock's own tests are K13's.

**Interface.** Module `src/hscaffold/module/ticket/finish/finish.py`, class `TicketFinish(AsyncRunnable)`, and module `src/hscaffold/module/ticket/finish/fixup/fixup.py`, class `TicketFixup(AsyncRunnable)`: their constructors, `initialize`, `run`, `close` and results unchanged. Each keeps `async def _take_lock(self) -> None`, which now awaits `self.lock.wait(timeout_s)` (K19's `FileLock.wait(self, timeout_s: float, poll_interval_s: float = 0.05) -> None`, raising `SELockTimeoutError` and `SELockUnavailableError` as `acquire` does) with `TicketFinish.LOCK_TIMEOUT_S`, and no thread.

### <a id="k25"></a>K25: PackagingProcess, PackageDownload and their factories in core/packaging; RegistryListing on PackagingProcess

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K17](#k17) | [K26](#k26), [K27](#k27), [K30](#k30) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/core/packaging/process/__init__.py`
- `src/hscaffold/core/packaging/process/process.py`
- `src/hscaffold/core/packaging/process/factory/__init__.py`
- `src/hscaffold/core/packaging/process/factory/factory.py`
- `src/hscaffold/core/packaging/download/__init__.py`
- `src/hscaffold/core/packaging/download/download.py`
- `src/hscaffold/core/packaging/download/factory/__init__.py`
- `src/hscaffold/core/packaging/download/factory/factory.py`
- `src/hscaffold/core/packaging/listing/listing.py`

**Done when:** `uv run pytest tests/core/packaging tests/packaging/pypi -n 2` passes. `uv run ruff check src/hscaffold/core/packaging` and `uv run pytest tests/convention/test_repository_conventions.py -n 2 -k "not process-runnable"` pass.

**Brief:**

~~~~text
Write the two runnables that the wheel installer of `packaging/marketplaces/` will run (K26), in `src/hscaffold/core/packaging/`. That folder's README already says "the other packaging runnables come with the tickets that need them", beside `RegistryListing`.

Specifications:
- REQ-T01-10, criteria 1, 2, 3 and 11: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md
- D36 (runnables, factories, generic base classes): docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md
- REQ-T13-11, criterion 2: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

What to do:
1. Write `PackagingProcess` from the lifecycle of today's `RegistryListing` (`create_subprocess_exec` on the argument list with two pipes, `communicate`, decode with `errors="replace"`, keep the exit code, kill in `close`), generalised to any argument list. Then rebase `RegistryListing` (`src/hscaffold/core/packaging/listing/listing.py`) on it, so the logic is written once (AGENT.md, "Similar logic is written once, in a generic base class"). `RegistryListing` keeps its constructor, its attributes, its docstring's `Notes:` and its own logger (stored by itself, never handed to `super().__init__`). `RegistryListingFactory` and `packaging/pypi/environment.py` do not change.
2. Write `PackageDownload`. `initialize` opens the answer with `urllib.request.urlopen(self.url, timeout=self.timeout_s)`, `run` copies it to `path` in chunks of `chunk_size_b` (`shutil.copyfileobj`), and `close` closes the answer. `urllib` is used, not `HttpExchange`, because the installer runs before the engine and httpx are installed: say so in its `Notes:`.
3. Write the two factories, `RunnableFactory[...]` subclasses in `factory/`. `create()` builds a new runnable and passes no logger.
4. Write the `__init__.py` files empty. Every module imports only the standard library and `hscaffold.core.runnable`: the bundle carries them (K26), and `tests/packaging/marketplace/wheel/test_wheel.py` checks it (K18).
5. Follow AGENT.md: Google docstrings on every class and method, the two banners, async after sync, a logger stored by each class, lazy log arguments, `ERROR` before each `raise`, no `Any`, `List`/`Optional` from `typing`.

The tests are in `tests/core/packaging/process/` and `tests/core/packaging/download/` (K17). `tests/core/packaging/listing/` and `tests/packaging/pypi/` must still pass. Every new folder of `src/` has its mirror in `tests/core/packaging/`.

Interface (the tests and the code meet on it): Modules of `src/hscaffold/core/packaging/`. Each imports only the standard library and `hscaffold.core.runnable`, since the bundle carries them beside the installer, which runs before the engine is installed.

`process/process.py` and `process/factory/factory.py`:

```python
class PackagingProcess(AsyncRunnable):  # the child process of a packaging step, its two outputs kept apart
    def __init__(self, arguments: List[str], logger: Optional[Logger] = None) -> None: ...
    # arguments (List[str]), output (str, ""), error_output (str, ""), exit_code (Optional[int], None),
    # process (Optional[asyncio.subprocess.Process], None)
    async def initialize(self) -> None: ...  # acquires nothing
    async def run(self) -> None: ...         # starts the program on the argument list, no shell; OSError when it cannot start
    async def close(self) -> None: ...       # kills a process still running and waits for it; safe before initialize


class PackagingProcessFactory(RunnableFactory[PackagingProcess]):
    def __init__(self, arguments: List[str], logger: Optional[Logger] = None) -> None: ...
    def create(self) -> PackagingProcess: ...
```

`listing/listing.py`: `class RegistryListing(PackagingProcess)`. Its constructor `(interpreter: Path, script: Path, logger: Optional[Logger] = None)` and its attributes `interpreter`, `script`, `arguments`, `output`, `error_output`, `exit_code` and `process` are unchanged, and so is `RegistryListingFactory`.

`download/download.py` and `download/factory/factory.py`:

```python
class PackageDownload(AsyncRunnable):  # the one download of a file from a web address into a path
    def __init__(self, url: str, path: Path, timeout_s: float, chunk_size_b: int, logger: Optional[Logger] = None) -> None: ...
    # url, path, timeout_s, chunk_size_b, written_b (int, 0 until run ends), response (None until initialize opens it)
    async def initialize(self) -> None: ...  # opens the answer: urllib.request.urlopen(url, timeout=timeout_s)
    async def run(self) -> None: ...         # writes the answer to path in chunks of chunk_size_b
    async def close(self) -> None: ...       # closes the answer if open; safe before initialize


class PackageDownloadFactory(RunnableFactory[PackageDownload]):
    def __init__(self, url: str, path: Path, timeout_s: float, chunk_size_b: int, logger: Optional[Logger] = None) -> None: ...
    def create(self) -> PackageDownload: ...
```

`PackagingProcess.run` keeps a non-zero exit code and raises nothing for it. Its outputs are decoded in UTF-8 with errors replaced, and never logged. `PackageDownload` raises `OSError` when the address cannot be reached (`urllib.error.URLError`), answers a status of 400 or more (`urllib.error.HTTPError`), is too slow, or the file cannot be written. An `http.client.HTTPException` is raised as `OSError(f"The download of {url} failed.")` from it. A caller bounds either runnable with `asyncio.wait_for(runnable.execute(), timeout_s)`. Each factory builds a new runnable, not initialised, on every `create()`.
~~~~

### <a id="k26"></a>K26: WheelInstall runs its download and its command as runnables, and the bundle carries the engine files they need

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K18](#k18), [K25](#k25) | [K08](#k08), [K27](#k27) |

**Files** (only this task may change them in its wave):

- `packaging/marketplaces/wheel.py`
- `packaging/marketplaces/plugin.py`
- `tests/packaging/marketplace/test_plugin.py`

**Done when:** `uv run pytest tests/packaging/marketplace -n 2` passes. `git grep -nE "subprocess\.|urlopen" -- packaging/marketplaces/wheel.py` prints nothing. `uv run ruff check packaging/marketplaces/wheel.py packaging/marketplaces/plugin.py` passes.

**Brief:**

~~~~text
Remove the two breaches of `packaging/marketplaces/wheel.py` that the extended rule finds once it reads `packaging/`: wheel.py:107 (`subprocess.run`) and wheel.py:185 (`urllib.request.urlopen`), both in `WheelInstall`, which is no `AsyncRunnable`. Make the bundle carry what the script then imports.

Specifications:
- REQ-T01-10, criteria 1, 3, 11 and 12: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md
- REQ-T10-09 (the bundle): docs/specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md
- REQ-T13-11, criterion 2: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md
- D36 and D47: docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

What to do:
- `packaging/marketplaces/wheel.py`:
  - import `asyncio`, `PackageDownloadFactory` (`hscaffold.core.packaging.download.factory.factory`) and `PackagingProcessFactory` (`hscaffold.core.packaging.process.factory.factory`), written by K25, under the first-party comment. Remove `subprocess`, `urllib.request` and `HTTPException`;
  - `download` runs the download through `asyncio.run(...execute())`, keeping its log lines and its errors;
  - `_run_installer` runs `asyncio.run(asyncio.wait_for(process.execute(), self.TIMEOUT_S))`, catching `OSError` and `TimeoutError` as -1 with today's `WARNING`. It writes `output`, then `error_output`, with `\r\n` and `\r` turned into `\n` as `text=True` did, and returns the exit code;
  - update the class `Notes:`: the script runs on a machine without the engine, importing only the standard library and the engine files the bundle carries beside it in `hscaffold/`. Keep `if __name__ == "__main__"` and `main()`.
- `packaging/marketplaces/plugin.py`: add `ENGINE_FOLDER` and `ENGINE_FILES` exactly as the interface pins them. In `write()`, read each file from the folder of the imported `hscaffold` package before the earlier build is removed, and add it to `files` at `scripts / ENGINE_FOLDER / <file>`. List both constants under `Attributes:`.
- Do not change `install.md.template`: the skill still runs `scripts/wheel.py`, and the script's folder is first on `sys.path`, so the carried copies are found.

The tests are `tests/packaging/marketplace/wheel/` and `tests/packaging/marketplace/test_build.py` (K18). Every other test of `tests/packaging/marketplace/` must still pass.

Interface (the tests and the code meet on it): `packaging/marketplaces/plugin.py`, class `MarketplacePlugin`: two new constants, the rest unchanged.

```python
ENGINE_FOLDER: ClassVar[str] = "hscaffold"
ENGINE_FILES: ClassVar[Tuple[str, ...]] = (
    "__init__.py",
    "core/__init__.py",
    "core/packaging/__init__.py",
    "core/packaging/download/__init__.py",
    "core/packaging/download/download.py",
    "core/packaging/download/factory/__init__.py",
    "core/packaging/download/factory/factory.py",
    "core/packaging/process/__init__.py",
    "core/packaging/process/factory/__init__.py",
    "core/packaging/process/factory/factory.py",
    "core/packaging/process/process.py",
    "core/runnable/__init__.py",
    "core/runnable/asynchronous.py",
    "core/runnable/base.py",
    "core/runnable/factory/__init__.py",
    "core/runnable/factory/factory.py",
    "core/runnable/synchronous.py",
)
```

`write()` copies each file of `ENGINE_FILES`, byte for byte, from the folder of the imported `hscaffold` package (`src/hscaffold/` in the repository) to `skills/hscaffold-install/scripts/hscaffold/<file>`, beside `wheel.py` and `wheel.json`. A missing one raises `FileNotFoundError` before the earlier build is removed, as a missing script does.

`packaging/marketplaces/wheel.py`, class `WheelInstall`: its constants, its constructor, `installer()`, `digest(path)`, `download(folder)`, `install()` and `main()`, its exit codes (0, 1, 2, 3) and every line it writes are unchanged. `download` runs one `PackageDownload` built by `PackageDownloadFactory(settings["url"], path, self.TIMEOUT_S, self.CHUNK_SIZE_B)` through `asyncio.run`, and raises what it raises. The install command runs as one `PackagingProcess` built by `PackagingProcessFactory(command)`, bounded by `asyncio.wait_for(..., self.TIMEOUT_S)`. Its exit code is -1 when it cannot start or runs past that bound. Its `output`, then its `error_output`, are written to the standard output as they are, line ends as `subprocess.run(text=True)` gave them. The script imports only the standard library and the modules of `ENGINE_FILES`, so it runs from the bundle with no engine installed (`python -S`).
~~~~

### <a id="k27"></a>K27: Update the READMEs of packaging/marketplaces and core/packaging

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K25](#k25), [K26](#k26) | [K30](#k30) |

**Files** (only this task may change them in its wave):

- `packaging/marketplaces/README.md`
- `src/hscaffold/core/packaging/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder packaging/marketplaces` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/core/packaging` print nothing.

**Brief:**

Update two READMEs for the code K25 and K26 change, keeping their shape (the `readme` skill, `.claude/skills/readme/`, TKT-29).

Specifications:
- REQ-T01-10: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md
- REQ-T10-09: docs/specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md
- REQ-T13-11: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md

What to update:
- `packaging/marketplaces/README.md`:
  - step 4 ("The installer is copied"): `wheel.py` goes into `skills/hscaffold-install/scripts/` with `wheel.json` and the engine files of `MarketplacePlugin.ENGINE_FILES`, copied unchanged into `scripts/hscaffold/`;
  - step 8: the download runs as one `PackageDownload` and the install command as one `PackagingProcess`, each built by its factory;
  - the line "`wheel.py` ... needs no environment": it still needs no installed engine, since it imports only the standard library and the carried files;
  - the Mermaid diagram and the Structure tree.
- `src/hscaffold/core/packaging/README.md`:
  - the header, the status note and the sections: the folder now holds `PackagingProcess` (the generic child process with its two outputs kept apart, which `RegistryListing` extends), `PackageDownload` and their factories;
  - these modules import only the standard library and `hscaffold.core.runnable`, because the bundle carries them to a machine with no engine;
  - the Structure tree and the Testing section.

Do not draw or change `.graphify/`, and leave the Code graph section's text alone (TKT-29). Write British English, with no em dash. The container READMEs `packaging/README.md`, `src/hscaffold/core/README.md` and `src/hscaffold/README.md` are left to the run (TKT-29).

### <a id="k28"></a>K28: Update the READMEs of engine/orchestrator, module/board and module/ticket

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K20](#k20), [K21](#k21), [K22](#k22), [K23](#k23), [K24](#k24) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/README.md`
- `src/hscaffold/module/board/README.md`
- `src/hscaffold/module/ticket/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` print nothing.

**Brief:**

Update the three READMEs above the files that K20 to K24 change. Each states a fact those tasks make false (TKT-29). `check_plan.py` needs a task that owns them (PlanSharedFiles). `src/hscaffold/module/board/README.md` is also changed by T9.37, which is still open. Edit only the passages below, so that the files merge with its changes.

Specifications:
- REQ-T01-10, criterion 2: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md
- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md
- REQ-T06-25: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md

What to update:
- `src/hscaffold/engine/orchestrator/README.md`:
  - the webhook sink posts through one `HttpExchange`, a redirect not followed, and a status of 300 or more is a failed sink;
  - `EmptyFolder` and `UnisolatedFolder` (around lines 516 to 563) read and digest on the event loop, with no thread.
- `src/hscaffold/module/board/README.md`: `FolderIndex` reads the published file, and `ReleaseFlow` writes its documents, on the event loop, with no thread (around lines 760 and 892).
- `src/hscaffold/module/ticket/README.md`:
  - line 373 ("the questions run in one thread") and line 1587 ("Only two steps run in a thread, `asyncio.to_thread`: `_leave` and `_confirm`"): the questions are asked on the event loop, before the work they guard starts;
  - line 1265 ("the finish lock, taken in a thread"): it is awaited with `FileLock.wait`;
  - the `TicketStatus` section (around line 1436): `record_stop` and `sources` are coroutines that await Git.

Do not draw or change `.graphify/`, and leave the Code graph sections alone (TKT-29). Write British English, with no em dash. Skipped on purpose: `src/hscaffold/module/lifecycle/README.md` (above no file this plan changes) and the container READMEs.

### <a id="k29"></a>K29: AGENT.md rows of the process-runnable, agent-run-path and async-sleep rules

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K11](#k11) | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `AGENT.md`

**Changes for its callers:** `P`, `l`, `a`, `n`, ` `, `c`, `h`, `a`, `n`, `g`, `e`, ` `, `6`, `:`, ` `, `t`, `h`, `e`, ` `, `s`, `e`, `n`, `t`, `e`, `n`, `c`, `e`, ` `, `n`, `a`, `m`, `e`, `s`, ` `, `n`, `o`, ` `, `p`, `l`, `a`, `c`, `e`, `h`, `o`, `l`, `d`, `e`, `r`, ` `, `f`, `i`, `x`, `t`, `u`, `r`, `e`, ` `, `p`, `a`, `t`, `h`, `,`, ` `, `w`, `h`, `i`, `c`, `h`, ` `, `t`, `h`, `e`, ` `, `A`, `G`, `E`, `N`, `T`, `.`, `m`, `d`, ` `, `p`, `a`, `t`, `h`, ` `, `t`, `e`, `s`, `t`, ` `, `w`, `o`, `u`, `l`, `d`, ` `, `r`, `e`, `a`, `d`, ` `, `a`, `s`, ` `, `a`, ` `, `r`, `e`, `a`, `l`, ` `, `f`, `o`, `l`, `d`, `e`, `r`, `.`

**Done when:** `uv run pytest tests/convention -n 2` passes, with no deselect, `tests/convention/test_agent_md.py` included.

**Brief:**

Write the `AGENT.md` rows of the three convention rules that K11 registers in `tests/convention/catalog/rule_catalog.py`: the extended `process-runnable` rule, `agent-run-path` and `async-sleep` (REQ-T01-06: docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md).

In `AGENT.md`, edit only the Harness-Scaffold section above the first `---`:
   - replace the `process-runnable` row of the convention table;
   - add the `agent-run-path` and `async-sleep` rows after it;
   - in the paragraph above the table, add after "Each broken fixture (`*.txt`, copied without it) fails its rule exactly once and names the file." the sentence "A rule with several forms has one fixture folder per form, inside its own fixture folder, each failing the rule once." (Name no placeholder path in backticks there: `tests/convention/test_agent_md.py` checks that every backticked `fixtures/...` path exists.)
   - Write British English, with no em dash.

The `AGENT.md` rows, word for word:

| `process-runnable` | Lifecycle (REQ-T01-10): a process or a network call (`urlopen`, `http.client`, `httpx`, `asyncio` streams, `socket`) only in an `AsyncRunnable`; a thread, a pool, `to_thread` or `run_in_executor` only in `TelemetryWorker`; in `src/hscaffold/` and `packaging/` | `scanner/lifecycle/process.py` | `fixtures/process-runnable/` |
| `agent-run-path` | Agent calls (REQ-T06-20, REQ-T06-21): `AgentRunFactory`, `AgentRun` and `AgentRequest` are called only in `engine/`; `module/` names no `AgentTier` or `AgentTool` and holds no `TIER` | `scanner/agent/run_path.py` | `fixtures/agent-run-path/` |
| `async-sleep` | Lifecycle (REQ-T01-09): no `time.sleep` inside an `async def` of `src/hscaffold/` or `packaging/` | `scanner/coroutine/sleep.py` | `fixtures/async-sleep/` |

`test_agent_md.py` checks that each rule has one row naming its scanner and fixture.

### <a id="k30"></a>K30: PackageDownload makes its network calls directly, with no thread

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K25](#k25), [K17](#k17), [K27](#k27) | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/core/packaging/download/download.py`
- `src/hscaffold/core/packaging/README.md`

**Changes for its callers:** `P`, `l`, `a`, `n`, ` `, `c`, `h`, `a`, `n`, `g`, `e`, ` `, `5`, ` `, `(`, `p`, `e`, `r`, `s`, `o`, `n`, `'`, `s`, ` `, `s`, `t`, `a`, `n`, `d`, `i`, `n`, `g`, ` `, `a`, `p`, `p`, `r`, `o`, `v`, `a`, `l`, ` `, `o`, `f`, ` `, `p`, `l`, `a`, `n`, ` `, `c`, `h`, `a`, `n`, `g`, `e`, `s`, `)`, `:`, ` `, `a`, `d`, `d`, `e`, `d`, ` `, `s`, `o`, ` `, `t`, `h`, `a`, `t`, ` `, `K`, `0`, `8`, `'`, `s`, ` `, `r`, `u`, `l`, `e`, ` `, `p`, `a`, `s`, `s`, `e`, `s`, ` `, `o`, `n`, ` `, `t`, `h`, `e`, ` `, `t`, `i`, `c`, `k`, `e`, `t`, `'`, `s`, ` `, `o`, `w`, `n`, ` `, `d`, `o`, `w`, `n`, `l`, `o`, `a`, `d`, ` `, `c`, `l`, `a`, `s`, `s`, `.`

**Done when:** `uv run pytest tests/core/packaging/download tests/packaging/marketplace -n 2` passes, `grep -n 'to_thread\|run_in_executor\|Thread' src/hscaffold/core/packaging/download/download.py` prints nothing, and the process-runnable scanner reports no breach in `src/hscaffold/core/packaging/download/download.py`.

**Brief:**

The ticket's process-runnable rule (REQ-T01-10, as K08 extends it) allows a network call only inside an AsyncRunnable, and a thread, `asyncio.to_thread` or `run_in_executor` only in `TelemetryWorker`. K25's `PackageDownload` (`src/hscaffold/core/packaging/download/download.py`) is an AsyncRunnable but still runs its two blocking calls in a thread: `asyncio.to_thread(urllib.request.urlopen, ...)` in `initialize` and `asyncio.to_thread(self._copy, self.response)` in `run`. K08 reported both as breaches, so the convention test fails on the ticket's own code.

Change:
- In `initialize`, call `urllib.request.urlopen(self.url, timeout=self.timeout_s)` directly; in `run`, call `self._copy(self.response)` directly. The network call stays inside the AsyncRunnable, which the rule allows.
- Remove the `asyncio` import if nothing else uses it.
- In the class docstring's `Notes:`, drop the bullet that says the blocking calls run in a thread so that `asyncio.wait_for` bounds it. Say instead that each blocking socket operation is bounded by `timeout_s`. Keep the bullet that says urllib is used rather than httpx, because the installer runs before the engine and httpx are installed.
- In `src/hscaffold/core/packaging/README.md`, step 5 of how it works says the copy runs "in a thread, so that the caller's timeout bounds it": say instead that each read is bounded by the download's timeout. Change nothing else in that README.
- Keep every log line, the `HTTPException` to `OSError` mapping, the Content-Length check and the partial-file behaviour unchanged.

Interface:
`PackageDownload` of `src/hscaffold/core/packaging/download/download.py` keeps its constructor, its attributes (`url`, `path`, `timeout_s`, `chunk_size_bytes`, `response`, `written_b`) and its `OSError` contract. `initialize()` calls `urllib.request.urlopen(self.url, timeout=self.timeout_s)` directly and `run()` calls `self._copy(self.response)` directly: no `asyncio.to_thread`, no `run_in_executor`, no thread.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of CallTarget, the call resolver the scanners share",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/convention/scanner/call/test_target.py"
    ],
    "brief": "Write `TestCallTarget` in `tests/convention/scanner/call/test_target.py`: the tests of `CallTarget`, the class that resolves a call of a parsed module to the dotted name its imports give it. The extended `process-runnable` rule and the `async-sleep` rule rely on it to recognise `urllib.request.urlopen`, `http.client.HTTPConnection`, `httpx.AsyncClient`, `socket.socket`, `threading.Thread`, `concurrent.futures.ThreadPoolExecutor`, `asyncio.to_thread`, `time.sleep` and the rest, whatever way they are imported.\n\nSpecifications:\n- REQ-T01-10, criteria 1 and 2: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md\n- REQ-T01-09, criterion 8: docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md\n- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md\n\nHow to write the tests:\n- Build each case from a small source string with `ast.parse`. Take the call with `next(node for node in ast.walk(tree) if isinstance(node, ast.Call))`, or pick it out by its line, then assert `CallTarget(tree).dotted(call)`.\n- Cover every import form the interface lists, using `pytest.mark.parametrize` for the cases of one behaviour. These include `import a.b`, `import a.b as x`, `from a.b import c`, `from a.b import c as d` and `from a import b`, then `b.c()`.\n- Cover the `None` cases: an unbound root, a relative import, `self.x.y()`, and the outer call of `asyncio.get_running_loop().run_in_executor(...)`.\n- Name tests as sentences, for example `test_a_name_imported_from_a_module_resolves_to_its_full_path`.\n- Follow AGENT.md's Tests section: one `Test<Subject>` class, no `__init__.py`, no mocks.\n\nThe module `tests.convention.scanner.call.target` does not exist yet, so the only collection error you may report is its import.\n\nInterface (the tests and the code meet on it): Module `tests/convention/scanner/call/target.py`, imported as `from tests.convention.scanner.call.target import CallTarget`.\n\n```python\nclass CallTarget:  # no base class\n    \"\"\"The dotted name each call of one module resolves to, through the module's imports.\"\"\"\n\n    def __init__(self, tree: ast.Module) -> None: ...\n    def dotted(self, call: ast.Call) -> Optional[str]: ...\n```\n\n`dotted(call)` reads every `ast.Import` and `ast.ImportFrom` of the tree, wherever it sits, and resolves the called expression. The expression must be a chain of `ast.Attribute` ending on an `ast.Name`.\n- `import a.b` binds `a`: `a.b.c(...)` gives `\"a.b.c\"`, and `a.c(...)` gives `\"a.c\"`. For example, `import socket` then `socket.socket(...)` gives `\"socket.socket\"`, and `import http.client` then `http.client.HTTPConnection(...)` gives `\"http.client.HTTPConnection\"`.\n- `import a.b as x` binds `x` to `a.b`: `x.c(...)` gives `\"a.b.c\"`.\n- `from a.b import c` gives `c(...)` as `\"a.b.c\"`, and `from a.b import c as d` gives `d(...)` as `\"a.b.c\"`. For example, `from urllib.request import urlopen` then `urlopen(...)` gives `\"urllib.request.urlopen\"`, and `from time import sleep` then `sleep(1)` gives `\"time.sleep\"`.\n- `from a import b` then `b.c(...)` gives `\"a.b.c\"`. For example, `from concurrent import futures` then `futures.ThreadPoolExecutor()` gives `\"concurrent.futures.ThreadPoolExecutor\"`.\n- These give `None`:\n  - a call whose root name no import binds (`print()`, `run()`, `self.client.get()`);\n  - a name bound only by a relative import (`from . import x`);\n  - a call whose chain does not end on a name: for `asyncio.get_running_loop().run_in_executor(None, f)` the outer call gives `None`, while the inner `asyncio.get_running_loop()` gives `\"asyncio.get_running_loop\"`.\n- It raises nothing.\n\nBeside it, used by the scanners but not tested here:\n- `tests/convention/helpers.py` gains `PACKAGING_FOLDER = \"packaging\"`.\n- `tests/convention/base/rule.py`: `RuleScanner.packaging_files(self) -> List[Path]` returns the Python files below `<root>/packaging/`, sorted, skipping `SKIPPED_FOLDERS`, or `[]` when the folder is missing.",
    "done_when": "`uv run pytest --collect-only -q tests/convention/scanner/call/test_target.py` fails only on the import of `tests.convention.scanner.call.target`, which is not written yet, and `uv run ruff check tests/convention/scanner/call/test_target.py` passes.",
    "interface": "Module `tests/convention/scanner/call/target.py`, imported as `from tests.convention.scanner.call.target import CallTarget`.\n\n```python\nclass CallTarget:  # no base class\n    \"\"\"The dotted name each call of one module resolves to, through the module's imports.\"\"\"\n\n    def __init__(self, tree: ast.Module) -> None: ...\n    def dotted(self, call: ast.Call) -> Optional[str]: ...\n```\n\n`dotted(call)` reads every `ast.Import` and `ast.ImportFrom` of the tree, wherever it sits, and resolves the called expression. The expression must be a chain of `ast.Attribute` ending on an `ast.Name`.\n- `import a.b` binds `a`: `a.b.c(...)` gives `\"a.b.c\"`, and `a.c(...)` gives `\"a.c\"`. For example, `import socket` then `socket.socket(...)` gives `\"socket.socket\"`, and `import http.client` then `http.client.HTTPConnection(...)` gives `\"http.client.HTTPConnection\"`.\n- `import a.b as x` binds `x` to `a.b`: `x.c(...)` gives `\"a.b.c\"`.\n- `from a.b import c` gives `c(...)` as `\"a.b.c\"`, and `from a.b import c as d` gives `d(...)` as `\"a.b.c\"`. For example, `from urllib.request import urlopen` then `urlopen(...)` gives `\"urllib.request.urlopen\"`, and `from time import sleep` then `sleep(1)` gives `\"time.sleep\"`.\n- `from a import b` then `b.c(...)` gives `\"a.b.c\"`. For example, `from concurrent import futures` then `futures.ThreadPoolExecutor()` gives `\"concurrent.futures.ThreadPoolExecutor\"`.\n- These give `None`:\n  - a call whose root name no import binds (`print()`, `run()`, `self.client.get()`);\n  - a name bound only by a relative import (`from . import x`);\n  - a call whose chain does not end on a name: for `asyncio.get_running_loop().run_in_executor(None, f)` the outer call gives `None`, while the inner `asyncio.get_running_loop()` gives `\"asyncio.get_running_loop\"`.\n- It raises nothing.\n\nBeside it, used by the scanners but not tested here:\n- `tests/convention/helpers.py` gains `PACKAGING_FOLDER = \"packaging\"`.\n- `tests/convention/base/rule.py`: `RuleScanner.packaging_files(self) -> List[Path]` returns the Python files below `<root>/packaging/`, sorted, skipping `SKIPPED_FOLDERS`, or `[]` when the folder is missing.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Broken-fixture test for rules with several forms",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/convention/test_broken_fixtures.py"
    ],
    "brief": "Change `TestBrokenFixtures` in `tests/convention/test_broken_fixtures.py` so that a rule can have several forms, each with its own broken fixture in `tests/convention/fixtures/<rule_id>/<form>/`. Each form must fail its rule exactly once and name the file.\n\nSpecifications:\n- REQ-T01-10, \"each form has its broken fixture\": docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md\n- REQ-T01-06: docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md\n- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md\n- docs/technical/coding-rules.md: a broken fixture \"that the scanner must fail exactly once, naming the file\".\n\nWhat to change:\n- Keep the parametrisation per rule (`RULES = RuleCatalog().rules()`, `ids=lambda rule: rule.rule_id`), so that the file collects before `ConventionRule.cases()` exists.\n- Rewrite `test_a_broken_fixture_fails_its_rule_once_and_names_the_file` to loop over `rule.cases()`, as the interface says.\n- Add `test_a_rule_with_forms_keeps_its_broken_files_in_its_form_folders`.\n- Keep `test_a_clean_fixture_breaks_no_rule` and `test_every_fixture_folder_belongs_to_a_rule` unchanged.\n- Import only `FixtureTree`, `ConventionRule` and `RuleCatalog`. Do not import `RuleForm`: read `rule.forms` and each form's `.name` and `.culprit`.\n- Follow AGENT.md's Tests section.\n\nInterface (the tests and the code meet on it): New module `tests/convention/catalog/form.py`:\n\n```python\n@dataclass(frozen=True)\nclass RuleForm:\n    \"\"\"One form of a rule: the sub-folder of the rule's fixture folder that holds its broken files, and the text its one breach holds.\"\"\"\n\n    name: str     # a kebab-case folder name below tests/convention/fixtures/<rule_id>/\n    culprit: str  # the text the one breach of that folder holds: its path, its line and its form\n```\n\nChanged `tests/convention/catalog/rule.py`:\n\n```python\n@dataclass(frozen=True)\nclass ConventionRule:\n    rule_id: str\n    scanner: Type[RuleScanner]\n    culprit: str                       # without forms: the text the fixture's one breach holds; with forms: a text every form's breach holds as well\n    forms: Tuple[RuleForm, ...] = ()\n\n    @property\n    def scanner_path(self) -> str: ...    # unchanged\n\n    @property\n    def fixture_folder(self) -> str: ...  # unchanged: \"tests/convention/fixtures/<rule_id>\"\n\n    def cases(self) -> List[Tuple[str, str]]: ...\n```\n\n`cases()` returns `[(rule_id, culprit)]` without forms. With forms it returns `[(f\"{rule_id}/{form.name}\", form.culprit) for form in forms]`, in the order of `forms`. Each first item is a name `FixtureTree().materialise(name, target)` accepts, a path below `tests/convention/fixtures/`.\n\nThe tests of `TestBrokenFixtures`:\n- `test_a_broken_fixture_fails_its_rule_once_and_names_the_file(self, rule, tmp_path)`. For each `(fixture, culprit)` of `rule.cases()`:\n  - `root = FixtureTree().materialise(fixture, tmp_path / fixture)` and `breaches = rule.scanner(root).breaches()`;\n  - assert `len(breaches) == 1`, `culprit in breaches[0]` and `rule.culprit in breaches[0]`, each with `(fixture, breaches)` as the message.\n- `test_a_rule_with_forms_keeps_its_broken_files_in_its_form_folders(self, rule)`. When `rule.forms` is not empty:\n  - the form names are unique;\n  - the sub-folders of `FixtureTree.FOLDER / rule.rule_id` are exactly `{form.name for form in rule.forms}`;\n  - every `*.txt` below `FixtureTree.FOLDER / rule.rule_id` lies inside one of those sub-folders.\n  A rule without forms passes it unchanged.\n- `test_a_clean_fixture_breaks_no_rule` and `test_every_fixture_folder_belongs_to_a_rule` stay as they are.",
    "done_when": "`uv run pytest --collect-only -q tests/convention/test_broken_fixtures.py` collects with no error, and `uv run ruff check tests/convention/test_broken_fixtures.py` passes. The new and changed tests fail only because `ConventionRule.cases()` and `ConventionRule.forms` are not written yet.",
    "interface": "New module `tests/convention/catalog/form.py`:\n\n```python\n@dataclass(frozen=True)\nclass RuleForm:\n    \"\"\"One form of a rule: the sub-folder of the rule's fixture folder that holds its broken files, and the text its one breach holds.\"\"\"\n\n    name: str     # a kebab-case folder name below tests/convention/fixtures/<rule_id>/\n    culprit: str  # the text the one breach of that folder holds: its path, its line and its form\n```\n\nChanged `tests/convention/catalog/rule.py`:\n\n```python\n@dataclass(frozen=True)\nclass ConventionRule:\n    rule_id: str\n    scanner: Type[RuleScanner]\n    culprit: str                       # without forms: the text the fixture's one breach holds; with forms: a text every form's breach holds as well\n    forms: Tuple[RuleForm, ...] = ()\n\n    @property\n    def scanner_path(self) -> str: ...    # unchanged\n\n    @property\n    def fixture_folder(self) -> str: ...  # unchanged: \"tests/convention/fixtures/<rule_id>\"\n\n    def cases(self) -> List[Tuple[str, str]]: ...\n```\n\n`cases()` returns `[(rule_id, culprit)]` without forms. With forms it returns `[(f\"{rule_id}/{form.name}\", form.culprit) for form in forms]`, in the order of `forms`. Each first item is a name `FixtureTree().materialise(name, target)` accepts, a path below `tests/convention/fixtures/`.\n\nThe tests of `TestBrokenFixtures`:\n- `test_a_broken_fixture_fails_its_rule_once_and_names_the_file(self, rule, tmp_path)`. For each `(fixture, culprit)` of `rule.cases()`:\n  - `root = FixtureTree().materialise(fixture, tmp_path / fixture)` and `breaches = rule.scanner(root).breaches()`;\n  - assert `len(breaches) == 1`, `culprit in breaches[0]` and `rule.culprit in breaches[0]`, each with `(fixture, breaches)` as the message.\n- `test_a_rule_with_forms_keeps_its_broken_files_in_its_form_folders(self, rule)`. When `rule.forms` is not empty:\n  - the form names are unique;\n  - the sub-folders of `FixtureTree.FOLDER / rule.rule_id` are exactly `{form.name for form in rule.forms}`;\n  - every `*.txt` below `FixtureTree.FOLDER / rule.rule_id` lies inside one of those sub-folders.\n  A rule without forms passes it unchanged.\n- `test_a_clean_fixture_breaks_no_rule` and `test_every_fixture_folder_belongs_to_a_rule` stay as they are.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Broken fixtures of the extended process-runnable rule, one per form",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/convention/fixtures/process-runnable/src/hscaffold/pkg/probe.py.txt",
      "tests/convention/fixtures/process-runnable/subprocess/src/hscaffold/pkg/probe.py.txt",
      "tests/convention/fixtures/process-runnable/packaging-process/packaging/release/tool.py.txt",
      "tests/convention/fixtures/process-runnable/urlopen/src/hscaffold/pkg/fetch.py.txt",
      "tests/convention/fixtures/process-runnable/urlopen/src/hscaffold/pkg/exchange.py.txt",
      "tests/convention/fixtures/process-runnable/http-connection/src/hscaffold/pkg/fetch.py.txt",
      "tests/convention/fixtures/process-runnable/https-connection/src/hscaffold/pkg/fetch.py.txt",
      "tests/convention/fixtures/process-runnable/httpx-async-client/src/hscaffold/pkg/fetch.py.txt",
      "tests/convention/fixtures/process-runnable/httpx-client/src/hscaffold/pkg/fetch.py.txt",
      "tests/convention/fixtures/process-runnable/open-connection/src/hscaffold/pkg/fetch.py.txt",
      "tests/convention/fixtures/process-runnable/start-server/src/hscaffold/pkg/fetch.py.txt",
      "tests/convention/fixtures/process-runnable/socket/src/hscaffold/pkg/fetch.py.txt",
      "tests/convention/fixtures/process-runnable/create-connection/src/hscaffold/pkg/fetch.py.txt",
      "tests/convention/fixtures/process-runnable/thread/src/hscaffold/pkg/background.py.txt",
      "tests/convention/fixtures/process-runnable/thread/src/hscaffold/module/telemetry/worker/worker.py.txt",
      "tests/convention/fixtures/process-runnable/thread-pool/src/hscaffold/pkg/telemetry.py.txt",
      "tests/convention/fixtures/process-runnable/process-pool/src/hscaffold/pkg/pool.py.txt",
      "tests/convention/fixtures/process-runnable/to-thread/src/hscaffold/pkg/exchange.py.txt",
      "tests/convention/fixtures/process-runnable/run-in-executor/src/hscaffold/pkg/loop.py.txt"
    ],
    "brief": "Write the broken fixtures of the extended `process-runnable` rule: one sub-folder of `tests/convention/fixtures/process-runnable/` per form. Each folder gives exactly one breach, the culprit the interface pins for it.\n\nSpecifications:\n- REQ-T01-10, criteria 1 to 3 (each form of a network call, a thread, a pool, `to_thread` and `run_in_executor` has its broken fixture, `packaging/` is read, and only the telemetry runnable may start a thread): docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md\n- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md\n- docs/technical/coding-rules.md#the-convention-tests\n\nWhat to do:\n- **Move** the existing `tests/convention/fixtures/process-runnable/src/hscaffold/pkg/probe.py.txt` to `tests/convention/fixtures/process-runnable/subprocess/src/hscaffold/pkg/probe.py.txt`, unchanged, and delete the old file. No `.txt` may stay outside a form folder.\n- Write every other file of your list on the same template as `probe.py.txt`:\n  - line 1: `from __future__ import annotations`;\n  - line 3: the import group comment;\n  - line 4: the one import;\n  - line 7: the class;\n  - line 8: its docstring;\n  - line 10: the method (`def` or `async def`);\n  - line 11: its docstring;\n  - **line 12: the one breaching call**, the line each culprit names.\n- Write the import exactly as the interface gives it for each form, so that the fixtures also prove each import form resolves.\n- The extra files of `urlopen/` and `thread/` are allowed cases. They must give no breach, and they prove the allowances: a network call inside an `AsyncRunnable`, and a thread in `TelemetryWorker` at its own path.\n- The scanner runs on each folder as a tree root (`FixtureTree().materialise(\"process-runnable/<form>\", tmp)`), so each folder holds its own `src/hscaffold/` or `packaging/`.\n\nThe new form sub-folders are named in kebab case, like the rule folders already are. The `process-runnable` cases of `test_broken_fixtures.py` stay red until the catalog entry of a later task lands; that is expected.\n\nInterface (the tests and the code meet on it): The scanner the fixtures are for: `tests/convention/scanner/lifecycle/process.py`, `class ProcessScanner(RuleScanner)`, rule `process-runnable`.\n\n```python\nROOTS: ClassVar[FrozenSet[str]] = frozenset({\"AsyncRunnable\"})\nSTARTERS: ClassVar[Dict[str, FrozenSet[str]]]   # unchanged: subprocess, asyncio subprocess and os starters\nOS_PREFIXES: ClassVar[FrozenSet[str]]           # unchanged: \"spawn\", \"exec\"\nNETWORK_CALLS: ClassVar[FrozenSet[str]] = frozenset({\n    \"urllib.request.urlopen\", \"http.client.HTTPConnection\", \"http.client.HTTPSConnection\",\n    \"httpx.AsyncClient\", \"httpx.Client\", \"asyncio.open_connection\", \"asyncio.start_server\",\n    \"socket.socket\", \"socket.create_connection\",\n})\nTHREAD_CALLS: ClassVar[FrozenSet[str]] = frozenset({\n    \"threading.Thread\", \"concurrent.futures.ThreadPoolExecutor\",\n    \"concurrent.futures.ProcessPoolExecutor\", \"asyncio.to_thread\",\n})\nEXECUTOR_METHOD: ClassVar[str] = \"run_in_executor\"\nTHREAD_OWNER: ClassVar[Tuple[str, str]] = (\"src/hscaffold/module/telemetry/worker/worker.py\", \"TelemetryWorker\")\n\ndef breaches(self) -> List[str]: ...\n```\n\nWhat it reads: `source_files()` plus `packaging_files()`, the latter a new `RuleScanner` method reading `<root>/packaging/` (`PACKAGING_FOLDER = \"packaging\"` in `tests/convention/helpers.py`). Each call is resolved with `tests.convention.scanner.call.target.CallTarget(tree).dotted(call)`; `run_in_executor` is matched as an `ast.Attribute` of that name on any receiver.\n\nThe rules it applies:\n- **Process** (the `STARTERS` and `os` prefixes, as today) and **network** (`NETWORK_CALLS`): allowed only inside a top-level class that `self.derived(classes of src and packaging, ROOTS)` lists.\n- **Thread** (`THREAD_CALLS` or `run_in_executor`): allowed only inside the top-level class whose relative posix path and name equal `THREAD_OWNER`. Anywhere else it is refused, even in an `AsyncRunnable`.\n\nBreach messages, with `where = self.where(path, call.lineno)` and the list sorted:\n- `f\"{where} starts a process with {form} outside an AsyncRunnable\"`\n- `f\"{where} does network input and output with {form} outside an AsyncRunnable\"`\n- `f\"{where} starts a thread or a pool with {form} outside TelemetryWorker\"`\n\n`{form}` is the dotted name, or `run_in_executor`.\n\nThe catalog entry is `ConventionRule(\"process-runnable\", ProcessScanner, \"outside\", forms=(...))`. Each form below gives its folder, its breaching file, the import on line 4 and the culprit of the call on line 12:\n- `subprocess`: `src/hscaffold/pkg/probe.py`, `import subprocess`; culprit `\"src/hscaffold/pkg/probe.py:12 starts a process with subprocess.run\"`.\n- `packaging-process`: `packaging/release/tool.py`, `import subprocess`, class `ReleaseTool`; culprit `\"packaging/release/tool.py:12 starts a process with subprocess.run\"`.\n- `urlopen`: `src/hscaffold/pkg/fetch.py`, `from urllib.request import urlopen`, class `Fetcher`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with urllib.request.urlopen\"`. Also `src/hscaffold/pkg/exchange.py`: `class Exchange(AsyncRunnable)` calling `urlopen` (allowed, no breach).\n- `http-connection`: `src/hscaffold/pkg/fetch.py`, `import http.client`, `http.client.HTTPConnection(\"localhost\")`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with http.client.HTTPConnection\"`.\n- `https-connection`: `src/hscaffold/pkg/fetch.py`, `from http.client import HTTPSConnection`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with http.client.HTTPSConnection\"`.\n- `httpx-async-client`: `src/hscaffold/pkg/fetch.py`, `import httpx`, `httpx.AsyncClient()`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with httpx.AsyncClient\"`.\n- `httpx-client`: `src/hscaffold/pkg/fetch.py`, `from httpx import Client`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with httpx.Client\"`.\n- `open-connection`: `src/hscaffold/pkg/fetch.py`, `import asyncio`, an `async def` awaiting `asyncio.open_connection(\"localhost\", 80)`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with asyncio.open_connection\"`.\n- `start-server`: `src/hscaffold/pkg/fetch.py`, `import asyncio`, an `async def` awaiting `asyncio.start_server(...)`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with asyncio.start_server\"`.\n- `socket`: `src/hscaffold/pkg/fetch.py`, `import socket`, `socket.socket()`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with socket.socket\"`.\n- `create-connection`: `src/hscaffold/pkg/fetch.py`, `from socket import create_connection`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with socket.create_connection\"`.\n- `thread`: `src/hscaffold/pkg/background.py`, `from threading import Thread`; culprit `\"src/hscaffold/pkg/background.py:12 starts a thread or a pool with threading.Thread\"`. Also `src/hscaffold/module/telemetry/worker/worker.py`: `class TelemetryWorker(Runnable)` calling `Thread(target=..., daemon=True)` (allowed, no breach).\n- `thread-pool`: `src/hscaffold/pkg/telemetry.py`, `from concurrent.futures import ThreadPoolExecutor`, a class named `TelemetryWorker` at this other path (refused: the allowance is by path and name); culprit `\"src/hscaffold/pkg/telemetry.py:12 starts a thread or a pool with concurrent.futures.ThreadPoolExecutor\"`.\n- `process-pool`: `src/hscaffold/pkg/pool.py`, `import concurrent.futures`, `concurrent.futures.ProcessPoolExecutor()`; culprit `\"src/hscaffold/pkg/pool.py:12 starts a thread or a pool with concurrent.futures.ProcessPoolExecutor\"`.\n- `to-thread`: `src/hscaffold/pkg/exchange.py`, `import asyncio`, `class Exchange(AsyncRunnable)` whose `async def` awaits `asyncio.to_thread(...)` (refused even in a runnable); culprit `\"src/hscaffold/pkg/exchange.py:12 starts a thread or a pool with asyncio.to_thread\"`.\n- `run-in-executor`: `src/hscaffold/pkg/loop.py`, `import asyncio`, an `async def` awaiting `asyncio.get_running_loop().run_in_executor(None, ...)`; culprit `\"src/hscaffold/pkg/loop.py:12 starts a thread or a pool with run_in_executor\"`.",
    "done_when": "Every file of the list exists (the old `fixtures/process-runnable/src/` is gone), and each breaching call is on line 12 of the file its culprit names. `uv run pytest tests/convention/test_broken_fixtures.py -n 2 -k clean` still passes.",
    "interface": "The scanner the fixtures are for: `tests/convention/scanner/lifecycle/process.py`, `class ProcessScanner(RuleScanner)`, rule `process-runnable`.\n\n```python\nROOTS: ClassVar[FrozenSet[str]] = frozenset({\"AsyncRunnable\"})\nSTARTERS: ClassVar[Dict[str, FrozenSet[str]]]   # unchanged: subprocess, asyncio subprocess and os starters\nOS_PREFIXES: ClassVar[FrozenSet[str]]           # unchanged: \"spawn\", \"exec\"\nNETWORK_CALLS: ClassVar[FrozenSet[str]] = frozenset({\n    \"urllib.request.urlopen\", \"http.client.HTTPConnection\", \"http.client.HTTPSConnection\",\n    \"httpx.AsyncClient\", \"httpx.Client\", \"asyncio.open_connection\", \"asyncio.start_server\",\n    \"socket.socket\", \"socket.create_connection\",\n})\nTHREAD_CALLS: ClassVar[FrozenSet[str]] = frozenset({\n    \"threading.Thread\", \"concurrent.futures.ThreadPoolExecutor\",\n    \"concurrent.futures.ProcessPoolExecutor\", \"asyncio.to_thread\",\n})\nEXECUTOR_METHOD: ClassVar[str] = \"run_in_executor\"\nTHREAD_OWNER: ClassVar[Tuple[str, str]] = (\"src/hscaffold/module/telemetry/worker/worker.py\", \"TelemetryWorker\")\n\ndef breaches(self) -> List[str]: ...\n```\n\nWhat it reads: `source_files()` plus `packaging_files()`, the latter a new `RuleScanner` method reading `<root>/packaging/` (`PACKAGING_FOLDER = \"packaging\"` in `tests/convention/helpers.py`). Each call is resolved with `tests.convention.scanner.call.target.CallTarget(tree).dotted(call)`; `run_in_executor` is matched as an `ast.Attribute` of that name on any receiver.\n\nThe rules it applies:\n- **Process** (the `STARTERS` and `os` prefixes, as today) and **network** (`NETWORK_CALLS`): allowed only inside a top-level class that `self.derived(classes of src and packaging, ROOTS)` lists.\n- **Thread** (`THREAD_CALLS` or `run_in_executor`): allowed only inside the top-level class whose relative posix path and name equal `THREAD_OWNER`. Anywhere else it is refused, even in an `AsyncRunnable`.\n\nBreach messages, with `where = self.where(path, call.lineno)` and the list sorted:\n- `f\"{where} starts a process with {form} outside an AsyncRunnable\"`\n- `f\"{where} does network input and output with {form} outside an AsyncRunnable\"`\n- `f\"{where} starts a thread or a pool with {form} outside TelemetryWorker\"`\n\n`{form}` is the dotted name, or `run_in_executor`.\n\nThe catalog entry is `ConventionRule(\"process-runnable\", ProcessScanner, \"outside\", forms=(...))`. Each form below gives its folder, its breaching file, the import on line 4 and the culprit of the call on line 12:\n- `subprocess`: `src/hscaffold/pkg/probe.py`, `import subprocess`; culprit `\"src/hscaffold/pkg/probe.py:12 starts a process with subprocess.run\"`.\n- `packaging-process`: `packaging/release/tool.py`, `import subprocess`, class `ReleaseTool`; culprit `\"packaging/release/tool.py:12 starts a process with subprocess.run\"`.\n- `urlopen`: `src/hscaffold/pkg/fetch.py`, `from urllib.request import urlopen`, class `Fetcher`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with urllib.request.urlopen\"`. Also `src/hscaffold/pkg/exchange.py`: `class Exchange(AsyncRunnable)` calling `urlopen` (allowed, no breach).\n- `http-connection`: `src/hscaffold/pkg/fetch.py`, `import http.client`, `http.client.HTTPConnection(\"localhost\")`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with http.client.HTTPConnection\"`.\n- `https-connection`: `src/hscaffold/pkg/fetch.py`, `from http.client import HTTPSConnection`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with http.client.HTTPSConnection\"`.\n- `httpx-async-client`: `src/hscaffold/pkg/fetch.py`, `import httpx`, `httpx.AsyncClient()`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with httpx.AsyncClient\"`.\n- `httpx-client`: `src/hscaffold/pkg/fetch.py`, `from httpx import Client`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with httpx.Client\"`.\n- `open-connection`: `src/hscaffold/pkg/fetch.py`, `import asyncio`, an `async def` awaiting `asyncio.open_connection(\"localhost\", 80)`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with asyncio.open_connection\"`.\n- `start-server`: `src/hscaffold/pkg/fetch.py`, `import asyncio`, an `async def` awaiting `asyncio.start_server(...)`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with asyncio.start_server\"`.\n- `socket`: `src/hscaffold/pkg/fetch.py`, `import socket`, `socket.socket()`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with socket.socket\"`.\n- `create-connection`: `src/hscaffold/pkg/fetch.py`, `from socket import create_connection`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with socket.create_connection\"`.\n- `thread`: `src/hscaffold/pkg/background.py`, `from threading import Thread`; culprit `\"src/hscaffold/pkg/background.py:12 starts a thread or a pool with threading.Thread\"`. Also `src/hscaffold/module/telemetry/worker/worker.py`: `class TelemetryWorker(Runnable)` calling `Thread(target=..., daemon=True)` (allowed, no breach).\n- `thread-pool`: `src/hscaffold/pkg/telemetry.py`, `from concurrent.futures import ThreadPoolExecutor`, a class named `TelemetryWorker` at this other path (refused: the allowance is by path and name); culprit `\"src/hscaffold/pkg/telemetry.py:12 starts a thread or a pool with concurrent.futures.ThreadPoolExecutor\"`.\n- `process-pool`: `src/hscaffold/pkg/pool.py`, `import concurrent.futures`, `concurrent.futures.ProcessPoolExecutor()`; culprit `\"src/hscaffold/pkg/pool.py:12 starts a thread or a pool with concurrent.futures.ProcessPoolExecutor\"`.\n- `to-thread`: `src/hscaffold/pkg/exchange.py`, `import asyncio`, `class Exchange(AsyncRunnable)` whose `async def` awaits `asyncio.to_thread(...)` (refused even in a runnable); culprit `\"src/hscaffold/pkg/exchange.py:12 starts a thread or a pool with asyncio.to_thread\"`.\n- `run-in-executor`: `src/hscaffold/pkg/loop.py`, `import asyncio`, an `async def` awaiting `asyncio.get_running_loop().run_in_executor(None, ...)`; culprit `\"src/hscaffold/pkg/loop.py:12 starts a thread or a pool with run_in_executor\"`.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Broken fixtures of the agent-run-path rule, one per form",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/convention/fixtures/agent-run-path/run-factory/src/hscaffold/module/pkg/drafter.py.txt",
      "tests/convention/fixtures/agent-run-path/run-factory/src/hscaffold/engine/orchestrator/run/call.py.txt",
      "tests/convention/fixtures/agent-run-path/run/src/hscaffold/extension/pkg/runner.py.txt",
      "tests/convention/fixtures/agent-run-path/run/src/hscaffold/module/pkg/status.py.txt",
      "tests/convention/fixtures/agent-run-path/request/src/hscaffold/core/pkg/asker.py.txt",
      "tests/convention/fixtures/agent-run-path/request/src/hscaffold/engine/orchestrator/run/request.py.txt",
      "tests/convention/fixtures/agent-run-path/tier/src/hscaffold/module/pkg/drafter.py.txt",
      "tests/convention/fixtures/agent-run-path/tier/src/hscaffold/extension/adapter/ai/tool.py.txt",
      "tests/convention/fixtures/agent-run-path/tool/src/hscaffold/module/pkg/drafter.py.txt",
      "tests/convention/fixtures/agent-run-path/tool/src/hscaffold/module/pkg/request.py.txt",
      "tests/convention/fixtures/agent-run-path/tier-constant/src/hscaffold/module/pkg/drafter.py.txt",
      "tests/convention/fixtures/agent-run-path/tier-constant/src/hscaffold/extension/pkg/adapter.py.txt"
    ],
    "brief": "Write the broken fixtures of the new `agent-run-path` rule: one sub-folder of `tests/convention/fixtures/agent-run-path/` per form. Each folder gives exactly one breach, the culprit the interface pins, and also holds an allowed case that gives none.\n\nSpecifications:\n- REQ-T06-20, criterion 8: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md\n- REQ-T06-21, criterion 7: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md\n- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md\n- docs/technical/coding-rules.md#the-convention-tests\n\nWhat to do:\n- Write every file of your list as a `.py.txt` fixture (see `tests/convention/fixtures/process-runnable/` for the shape).\n- Put each breach on the exact line its culprit names. The templates:\n  - **Call forms:** line 1 `from __future__ import annotations`, line 3 `# First-party imports`, line 4 the import, line 7 the class, line 8 its docstring, line 10 the method, line 11 its docstring, line 12 the call.\n  - **Name forms:** the import naming the enum on line 4.\n  - **`tier-constant`:** line 4 `from typing import ClassVar` under `# Standard library imports`, line 7 `class Drafter:`, line 8 its docstring, line 10 `TIER: ClassVar[str] = \"strong\"`.\n- The scanner runs on each folder as a tree root (`FixtureTree().materialise(\"agent-run-path/<form>\", tmp)`).\n\nThe new form folders are in kebab case, like the rule folders. `test_every_fixture_folder_belongs_to_a_rule` stays red until the catalog entry lands in a later task; that is expected.\n\nInterface (the tests and the code meet on it): The scanner the fixtures are for: `tests/convention/scanner/agent/run_path.py`, `class AgentRunPathScanner(RuleScanner)`, rule `agent-run-path`.\n\n```python\nENGINE_FOLDER: ClassVar[str] = \"src/hscaffold/engine\"\nMODULE_FOLDER: ClassVar[str] = \"src/hscaffold/module\"\nRUN_NAMES: ClassVar[FrozenSet[str]] = frozenset({\"AgentRunFactory\", \"AgentRun\", \"AgentRequest\"})\nKIND_NAMES: ClassVar[FrozenSet[str]] = frozenset({\"AgentTier\", \"AgentTool\"})\nTIER_CONSTANT: ClassVar[str] = \"TIER\"\n\ndef breaches(self) -> List[str]: ...\n```\n\nIt reads `source_files()` only. It finds three kinds of breach:\n1. **A call outside `engine/`.** In a file of `src/hscaffold/` that is not below `ENGINE_FOLDER`, every `ast.Call` whose `self.name_of(call.func)` is in `RUN_NAMES` is refused. An attribute read such as `AgentRun.STATUS_KEY` or an annotation is no call.\n   - Message: `f\"{where} calls {name} outside engine/, against the one agent path\"`.\n2. **A kind name in `module/`.** In a file below `MODULE_FOLDER`, each name of `KIND_NAMES` that the file names is refused: as an `ast.Name` id, an `ast.Attribute` attr or an `ast.ImportFrom` alias name. It is reported once per file and name, at the first line naming it. Only exact names count: `AgentToolSet` is not `AgentTool`.\n   - Message: `f\"{where} names {name} in module/, against the one agent path\"`.\n3. **A `TIER` constant in `module/`.** In a file below `MODULE_FOLDER`, every class (top-level or nested) whose body assigns, by `ast.Assign` or `ast.AnnAssign`, a target named exactly `TIER` is refused. `TIER_LACK` and the like are not.\n   - Message: `f\"{where} {class_name}.TIER is a tier constant in module/, against the one agent path\"`.\n\n`where = self.where(path, lineno)`, and the list is sorted.\n\nThe catalog entry is `ConventionRule(\"agent-run-path\", AgentRunPathScanner, \"against the one agent path\", forms=(...))`. The forms:\n- `run-factory`: `src/hscaffold/module/pkg/drafter.py` with `from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory` on line 4 and `AgentRunFactory(adapter, request).create()` on line 12; culprit `\"src/hscaffold/module/pkg/drafter.py:12 calls AgentRunFactory\"`. Allowed: `src/hscaffold/engine/orchestrator/run/call.py` calling `AgentRunFactory(...)`.\n- `run`: `src/hscaffold/extension/pkg/runner.py` with `AgentRun(adapter, request)` on line 12; culprit `\"src/hscaffold/extension/pkg/runner.py:12 calls AgentRun\"`. Allowed: `src/hscaffold/module/pkg/status.py` reading `AgentRun.STATUS_KEY`, which is no call.\n- `request`: `src/hscaffold/core/pkg/asker.py` with `AgentRequest(...)` on line 12; culprit `\"src/hscaffold/core/pkg/asker.py:12 calls AgentRequest\"`. Allowed: `src/hscaffold/engine/orchestrator/run/request.py` calling `AgentRequest(...)`.\n- `tier`: `src/hscaffold/module/pkg/drafter.py` with `from hscaffold.model.extension.adapter.ai.run.enums import AgentTier` on line 4. It may use `AgentTier` again further down, which is still one breach. Culprit `\"src/hscaffold/module/pkg/drafter.py:4 names AgentTier\"`. Allowed: `src/hscaffold/extension/adapter/ai/tool.py` naming `AgentTier` (outside `module/`).\n- `tool`: `src/hscaffold/module/pkg/drafter.py` with `from hscaffold.model.extension.adapter.ai.run.enums import AgentTool` on line 4; culprit `\"src/hscaffold/module/pkg/drafter.py:4 names AgentTool\"`. Allowed: `src/hscaffold/module/pkg/request.py` naming only `AgentToolSet`.\n- `tier-constant`: `src/hscaffold/module/pkg/drafter.py`, `class Drafter:` with `TIER: ClassVar[str] = \"strong\"` on line 10 (it may also hold a `TIER_LACK` constant after it); culprit `\"src/hscaffold/module/pkg/drafter.py:10 Drafter.TIER is a tier constant\"`. Allowed: `src/hscaffold/extension/pkg/adapter.py` with a class holding `TIER` (outside `module/`).",
    "done_when": "Every file of the list exists, and each breach is on the line its culprit names. `uv run pytest tests/convention/test_broken_fixtures.py -n 2 -k clean` still passes.",
    "interface": "The scanner the fixtures are for: `tests/convention/scanner/agent/run_path.py`, `class AgentRunPathScanner(RuleScanner)`, rule `agent-run-path`.\n\n```python\nENGINE_FOLDER: ClassVar[str] = \"src/hscaffold/engine\"\nMODULE_FOLDER: ClassVar[str] = \"src/hscaffold/module\"\nRUN_NAMES: ClassVar[FrozenSet[str]] = frozenset({\"AgentRunFactory\", \"AgentRun\", \"AgentRequest\"})\nKIND_NAMES: ClassVar[FrozenSet[str]] = frozenset({\"AgentTier\", \"AgentTool\"})\nTIER_CONSTANT: ClassVar[str] = \"TIER\"\n\ndef breaches(self) -> List[str]: ...\n```\n\nIt reads `source_files()` only. It finds three kinds of breach:\n1. **A call outside `engine/`.** In a file of `src/hscaffold/` that is not below `ENGINE_FOLDER`, every `ast.Call` whose `self.name_of(call.func)` is in `RUN_NAMES` is refused. An attribute read such as `AgentRun.STATUS_KEY` or an annotation is no call.\n   - Message: `f\"{where} calls {name} outside engine/, against the one agent path\"`.\n2. **A kind name in `module/`.** In a file below `MODULE_FOLDER`, each name of `KIND_NAMES` that the file names is refused: as an `ast.Name` id, an `ast.Attribute` attr or an `ast.ImportFrom` alias name. It is reported once per file and name, at the first line naming it. Only exact names count: `AgentToolSet` is not `AgentTool`.\n   - Message: `f\"{where} names {name} in module/, against the one agent path\"`.\n3. **A `TIER` constant in `module/`.** In a file below `MODULE_FOLDER`, every class (top-level or nested) whose body assigns, by `ast.Assign` or `ast.AnnAssign`, a target named exactly `TIER` is refused. `TIER_LACK` and the like are not.\n   - Message: `f\"{where} {class_name}.TIER is a tier constant in module/, against the one agent path\"`.\n\n`where = self.where(path, lineno)`, and the list is sorted.\n\nThe catalog entry is `ConventionRule(\"agent-run-path\", AgentRunPathScanner, \"against the one agent path\", forms=(...))`. The forms:\n- `run-factory`: `src/hscaffold/module/pkg/drafter.py` with `from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory` on line 4 and `AgentRunFactory(adapter, request).create()` on line 12; culprit `\"src/hscaffold/module/pkg/drafter.py:12 calls AgentRunFactory\"`. Allowed: `src/hscaffold/engine/orchestrator/run/call.py` calling `AgentRunFactory(...)`.\n- `run`: `src/hscaffold/extension/pkg/runner.py` with `AgentRun(adapter, request)` on line 12; culprit `\"src/hscaffold/extension/pkg/runner.py:12 calls AgentRun\"`. Allowed: `src/hscaffold/module/pkg/status.py` reading `AgentRun.STATUS_KEY`, which is no call.\n- `request`: `src/hscaffold/core/pkg/asker.py` with `AgentRequest(...)` on line 12; culprit `\"src/hscaffold/core/pkg/asker.py:12 calls AgentRequest\"`. Allowed: `src/hscaffold/engine/orchestrator/run/request.py` calling `AgentRequest(...)`.\n- `tier`: `src/hscaffold/module/pkg/drafter.py` with `from hscaffold.model.extension.adapter.ai.run.enums import AgentTier` on line 4. It may use `AgentTier` again further down, which is still one breach. Culprit `\"src/hscaffold/module/pkg/drafter.py:4 names AgentTier\"`. Allowed: `src/hscaffold/extension/adapter/ai/tool.py` naming `AgentTier` (outside `module/`).\n- `tool`: `src/hscaffold/module/pkg/drafter.py` with `from hscaffold.model.extension.adapter.ai.run.enums import AgentTool` on line 4; culprit `\"src/hscaffold/module/pkg/drafter.py:4 names AgentTool\"`. Allowed: `src/hscaffold/module/pkg/request.py` naming only `AgentToolSet`.\n- `tier-constant`: `src/hscaffold/module/pkg/drafter.py`, `class Drafter:` with `TIER: ClassVar[str] = \"strong\"` on line 10 (it may also hold a `TIER_LACK` constant after it); culprit `\"src/hscaffold/module/pkg/drafter.py:10 Drafter.TIER is a tier constant\"`. Allowed: `src/hscaffold/extension/pkg/adapter.py` with a class holding `TIER` (outside `module/`).",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Broken fixtures of the async-sleep rule, one per form",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/convention/fixtures/async-sleep/time-sleep/src/hscaffold/pkg/waiter.py.txt",
      "tests/convention/fixtures/async-sleep/time-sleep/src/hscaffold/pkg/poller.py.txt",
      "tests/convention/fixtures/async-sleep/imported-sleep/packaging/release/waiter.py.txt"
    ],
    "brief": "Write the broken fixtures of the new `async-sleep` rule: one sub-folder of `tests/convention/fixtures/async-sleep/` per form. Each folder gives exactly one breach, the culprit the interface pins.\n\nSpecifications:\n- REQ-T01-09, criterion 8 (\"A convention test fails any `time.sleep` inside an `async def` of `src/hscaffold/` or `packaging/`\"): docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md\n- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md\n- docs/technical/coding-rules.md#the-convention-tests\n\nWhat to do:\n- Write the three `.py.txt` files on the template of `tests/convention/fixtures/process-runnable/` (moved to its `subprocess/` form by another task of this wave):\n  - line 1: `from __future__ import annotations`;\n  - line 3: the group comment;\n  - line 4: the import;\n  - line 7: the class;\n  - line 8: its docstring;\n  - line 10: `async def wait(self) -> None:`;\n  - line 11: its docstring;\n  - **line 12: the blocking call**.\n- `poller.py` holds only allowed cases and must give no breach:\n  - a sync method calling `time.sleep`;\n  - an `async def` awaiting `asyncio.sleep`;\n  - an `async def` with a nested sync `def` that calls `time.sleep`, since the nearest function decides.\n- The scanner runs on each folder as a tree root (`FixtureTree().materialise(\"async-sleep/<form>\", tmp)`).\n\n`test_every_fixture_folder_belongs_to_a_rule` stays red until the catalog entry lands in a later task; that is expected.\n\nInterface (the tests and the code meet on it): The scanner the fixtures are for: `tests/convention/scanner/coroutine/sleep.py`, `class AsyncSleepScanner(RuleScanner)`, rule `async-sleep`.\n\n```python\nBLOCKING: ClassVar[str] = \"time.sleep\"\n\ndef breaches(self) -> List[str]: ...\n```\n\nIt reads `source_files()` plus `packaging_files()`, a new `RuleScanner` method reading `<root>/packaging/` (`PACKAGING_FOLDER = \"packaging\"` in `tests/convention/helpers.py`).\n\nA call is refused when both hold:\n- `tests.convention.scanner.call.target.CallTarget(tree).dotted(call) == BLOCKING`, which catches `import time` then `time.sleep(...)` as well as `from time import sleep` then `sleep(...)`;\n- its nearest enclosing function is an `ast.AsyncFunctionDef`. A sync `def` nested in an `async def` is not.\n\nMessage: `f\"{where} {function.name} blocks the event loop with time.sleep\"`, where `where = self.where(path, call.lineno)` and `function` is that nearest `async def`. The list is sorted.\n\nThe catalog entry is `ConventionRule(\"async-sleep\", AsyncSleepScanner, \"blocks the event loop\", forms=(...))`. The forms:\n- `time-sleep`: `src/hscaffold/pkg/waiter.py` with `import time` on line 4, `class Waiter:`, `async def wait(self) -> None:` on line 10 and `time.sleep(1)` on line 12; culprit `\"src/hscaffold/pkg/waiter.py:12 wait blocks the event loop with time.sleep\"`. Allowed in the same folder: `src/hscaffold/pkg/poller.py`.\n- `imported-sleep`: `packaging/release/waiter.py` with `from time import sleep` on line 4, `class ReleaseWaiter:`, `async def wait(self) -> None:` on line 10 and `sleep(1)` on line 12; culprit `\"packaging/release/waiter.py:12 wait blocks the event loop with time.sleep\"`.",
    "done_when": "The three files exist, and each blocking call is on line 12 of the file its culprit names. `uv run pytest tests/convention/test_broken_fixtures.py -n 2 -k clean` still passes.",
    "interface": "The scanner the fixtures are for: `tests/convention/scanner/coroutine/sleep.py`, `class AsyncSleepScanner(RuleScanner)`, rule `async-sleep`.\n\n```python\nBLOCKING: ClassVar[str] = \"time.sleep\"\n\ndef breaches(self) -> List[str]: ...\n```\n\nIt reads `source_files()` plus `packaging_files()`, a new `RuleScanner` method reading `<root>/packaging/` (`PACKAGING_FOLDER = \"packaging\"` in `tests/convention/helpers.py`).\n\nA call is refused when both hold:\n- `tests.convention.scanner.call.target.CallTarget(tree).dotted(call) == BLOCKING`, which catches `import time` then `time.sleep(...)` as well as `from time import sleep` then `sleep(...)`;\n- its nearest enclosing function is an `ast.AsyncFunctionDef`. A sync `def` nested in an `async def` is not.\n\nMessage: `f\"{where} {function.name} blocks the event loop with time.sleep\"`, where `where = self.where(path, call.lineno)` and `function` is that nearest `async def`. The list is sorted.\n\nThe catalog entry is `ConventionRule(\"async-sleep\", AsyncSleepScanner, \"blocks the event loop\", forms=(...))`. The forms:\n- `time-sleep`: `src/hscaffold/pkg/waiter.py` with `import time` on line 4, `class Waiter:`, `async def wait(self) -> None:` on line 10 and `time.sleep(1)` on line 12; culprit `\"src/hscaffold/pkg/waiter.py:12 wait blocks the event loop with time.sleep\"`. Allowed in the same folder: `src/hscaffold/pkg/poller.py`.\n- `imported-sleep`: `packaging/release/waiter.py` with `from time import sleep` on line 4, `class ReleaseWaiter:`, `async def wait(self) -> None:` on line 10 and `sleep(1)` on line 12; culprit `\"packaging/release/waiter.py:12 wait blocks the event loop with time.sleep\"`.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K06",
    "title": "CallTarget and the packaging files of RuleScanner",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "tests/convention/scanner/call/target.py",
      "tests/convention/base/rule.py",
      "tests/convention/helpers.py"
    ],
    "brief": "Write the shared pieces the extended `process-runnable` rule and the `async-sleep` rule need:\n- `CallTarget` in `tests/convention/scanner/call/target.py`, which resolves a call of a parsed module to its dotted name through the module's imports;\n- `PACKAGING_FOLDER = \"packaging\"` in `tests/convention/helpers.py`;\n- `RuleScanner.packaging_files()` in `tests/convention/base/rule.py`, so that a scanner reads `packaging/` as it reads `src/hscaffold/` and covers a new folder of either with no change to the tests.\n\nSpecifications:\n- REQ-T01-10, criteria 1 to 3: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md\n- REQ-T01-09, criterion 8: docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md\n- REQ-T01-06: docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md\n- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md\n\nHow to write it:\n- Follow the shape of the other scanner files of `tests/convention/` (`base/class_index.py`): one class per file, `from __future__ import annotations` first, `typing` generics, no `|` unions, no `Any` or `object`, and a docstring on the class.\n- `tests/convention/base/` keeps its 4 Python files. `tests/convention/scanner/call/` holds `target.py` and the test `test_target.py` that K01 wrote.\n- Leave `PublicRawDictScanner` as it is.\n- Make `uv run pytest tests/convention/scanner/call/test_target.py -n 2` pass without changing the test. If the test contradicts the interface, report it in `blocked_by`.\n\nInterface (the tests and the code meet on it): Module `tests/convention/scanner/call/target.py`, imported as `from tests.convention.scanner.call.target import CallTarget`.\n\n```python\nclass CallTarget:  # no base class\n    \"\"\"The dotted name each call of one module resolves to, through the module's imports.\"\"\"\n\n    def __init__(self, tree: ast.Module) -> None: ...\n    def dotted(self, call: ast.Call) -> Optional[str]: ...\n```\n\n`dotted(call)` reads every `ast.Import` and `ast.ImportFrom` of the tree, wherever it sits, and resolves the called expression. The expression must be a chain of `ast.Attribute` ending on an `ast.Name`.\n- `import a.b` binds `a`: `a.b.c(...)` gives `\"a.b.c\"`, and `a.c(...)` gives `\"a.c\"`. For example, `import socket` then `socket.socket(...)` gives `\"socket.socket\"`, and `import http.client` then `http.client.HTTPConnection(...)` gives `\"http.client.HTTPConnection\"`.\n- `import a.b as x` binds `x` to `a.b`: `x.c(...)` gives `\"a.b.c\"`.\n- `from a.b import c` gives `c(...)` as `\"a.b.c\"`, and `from a.b import c as d` gives `d(...)` as `\"a.b.c\"`. For example, `from urllib.request import urlopen` then `urlopen(...)` gives `\"urllib.request.urlopen\"`, and `from time import sleep` then `sleep(1)` gives `\"time.sleep\"`.\n- `from a import b` then `b.c(...)` gives `\"a.b.c\"`. For example, `from concurrent import futures` then `futures.ThreadPoolExecutor()` gives `\"concurrent.futures.ThreadPoolExecutor\"`.\n- These give `None`:\n  - a call whose root name no import binds (`print()`, `run()`, `self.client.get()`);\n  - a name bound only by a relative import (`from . import x`);\n  - a call whose chain does not end on a name: for `asyncio.get_running_loop().run_in_executor(None, f)` the outer call gives `None`, while the inner `asyncio.get_running_loop()` gives `\"asyncio.get_running_loop\"`.\n- It raises nothing.\n\nBeside it, used by the scanners but not tested here:\n- `tests/convention/helpers.py` gains `PACKAGING_FOLDER = \"packaging\"`.\n- `tests/convention/base/rule.py`: `RuleScanner.packaging_files(self) -> List[Path]` returns the Python files below `<root>/packaging/`, sorted, skipping `SKIPPED_FOLDERS`, or `[]` when the folder is missing.",
    "done_when": "`uv run pytest tests/convention/scanner/call/test_target.py tests/convention/test_new_package.py tests/convention/test_repository_conventions.py -n 2 -k \"not process-runnable\"` passes, and `uv run ruff check tests/convention/scanner/call tests/convention/base/rule.py tests/convention/helpers.py` passes.",
    "interface": "Module `tests/convention/scanner/call/target.py`, imported as `from tests.convention.scanner.call.target import CallTarget`.\n\n```python\nclass CallTarget:  # no base class\n    \"\"\"The dotted name each call of one module resolves to, through the module's imports.\"\"\"\n\n    def __init__(self, tree: ast.Module) -> None: ...\n    def dotted(self, call: ast.Call) -> Optional[str]: ...\n```\n\n`dotted(call)` reads every `ast.Import` and `ast.ImportFrom` of the tree, wherever it sits, and resolves the called expression. The expression must be a chain of `ast.Attribute` ending on an `ast.Name`.\n- `import a.b` binds `a`: `a.b.c(...)` gives `\"a.b.c\"`, and `a.c(...)` gives `\"a.c\"`. For example, `import socket` then `socket.socket(...)` gives `\"socket.socket\"`, and `import http.client` then `http.client.HTTPConnection(...)` gives `\"http.client.HTTPConnection\"`.\n- `import a.b as x` binds `x` to `a.b`: `x.c(...)` gives `\"a.b.c\"`.\n- `from a.b import c` gives `c(...)` as `\"a.b.c\"`, and `from a.b import c as d` gives `d(...)` as `\"a.b.c\"`. For example, `from urllib.request import urlopen` then `urlopen(...)` gives `\"urllib.request.urlopen\"`, and `from time import sleep` then `sleep(1)` gives `\"time.sleep\"`.\n- `from a import b` then `b.c(...)` gives `\"a.b.c\"`. For example, `from concurrent import futures` then `futures.ThreadPoolExecutor()` gives `\"concurrent.futures.ThreadPoolExecutor\"`.\n- These give `None`:\n  - a call whose root name no import binds (`print()`, `run()`, `self.client.get()`);\n  - a name bound only by a relative import (`from . import x`);\n  - a call whose chain does not end on a name: for `asyncio.get_running_loop().run_in_executor(None, f)` the outer call gives `None`, while the inner `asyncio.get_running_loop()` gives `\"asyncio.get_running_loop\"`.\n- It raises nothing.\n\nBeside it, used by the scanners but not tested here:\n- `tests/convention/helpers.py` gains `PACKAGING_FOLDER = \"packaging\"`.\n- `tests/convention/base/rule.py`: `RuleScanner.packaging_files(self) -> List[Path]` returns the Python files below `<root>/packaging/`, sorted, skipping `SKIPPED_FOLDERS`, or `[]` when the folder is missing.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K07",
    "title": "RuleForm and the forms of ConventionRule",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "tests/convention/catalog/form.py",
      "tests/convention/catalog/rule.py",
      "tests/convention/catalog/form/form.py"
    ],
    "brief": "Let a convention rule have several forms, each with its own broken fixture in `tests/convention/fixtures/<rule_id>/<form>/`, so that each form of the extended `process-runnable`, `agent-run-path` and `async-sleep` rules has its broken fixture.\n\nWhat to write:\n- `RuleForm`, a frozen dataclass, in the new `tests/convention/catalog/form.py`.\n- In `tests/convention/catalog/rule.py`, add `forms` (default `()`) and `cases()` to `ConventionRule`.\n- Every existing `ConventionRule(...)` of `rule_catalog.py` keeps working unchanged: `forms` defaults to empty.\n\nSpecifications:\n- REQ-T01-10: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md\n- REQ-T01-06: docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md\n- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md\n\nFollow the shape of `catalog/rule.py` today: a frozen dataclass, `typing` generics, a class docstring. `tests/convention/catalog/` then holds 3 Python files. Do not change `tests/convention/test_broken_fixtures.py`, which K02 rewrote; if it contradicts the interface, report it in `blocked_by`.\n\nBy now the fixtures of the three rules are in the tree but their catalog entries are not (a later task adds them), so the `process-runnable` cases and `test_every_fixture_folder_belongs_to_a_rule` are expected to stay red.\n\nInterface (the tests and the code meet on it): New module `tests/convention/catalog/form.py`:\n\n```python\n@dataclass(frozen=True)\nclass RuleForm:\n    \"\"\"One form of a rule: the sub-folder of the rule's fixture folder that holds its broken files, and the text its one breach holds.\"\"\"\n\n    name: str     # a kebab-case folder name below tests/convention/fixtures/<rule_id>/\n    culprit: str  # the text the one breach of that folder holds: its path, its line and its form\n```\n\nChanged `tests/convention/catalog/rule.py`:\n\n```python\n@dataclass(frozen=True)\nclass ConventionRule:\n    rule_id: str\n    scanner: Type[RuleScanner]\n    culprit: str                       # without forms: the text the fixture's one breach holds; with forms: a text every form's breach holds as well\n    forms: Tuple[RuleForm, ...] = ()\n\n    @property\n    def scanner_path(self) -> str: ...    # unchanged\n\n    @property\n    def fixture_folder(self) -> str: ...  # unchanged: \"tests/convention/fixtures/<rule_id>\"\n\n    def cases(self) -> List[Tuple[str, str]]: ...\n```\n\n`cases()` returns `[(rule_id, culprit)]` without forms. With forms it returns `[(f\"{rule_id}/{form.name}\", form.culprit) for form in forms]`, in the order of `forms`. Each first item is a name `FixtureTree().materialise(name, target)` accepts, a path below `tests/convention/fixtures/`.\n\nThe tests of `TestBrokenFixtures`:\n- `test_a_broken_fixture_fails_its_rule_once_and_names_the_file(self, rule, tmp_path)`. For each `(fixture, culprit)` of `rule.cases()`:\n  - `root = FixtureTree().materialise(fixture, tmp_path / fixture)` and `breaches = rule.scanner(root).breaches()`;\n  - assert `len(breaches) == 1`, `culprit in breaches[0]` and `rule.culprit in breaches[0]`, each with `(fixture, breaches)` as the message.\n- `test_a_rule_with_forms_keeps_its_broken_files_in_its_form_folders(self, rule)`. When `rule.forms` is not empty:\n  - the form names are unique;\n  - the sub-folders of `FixtureTree.FOLDER / rule.rule_id` are exactly `{form.name for form in rule.forms}`;\n  - every `*.txt` below `FixtureTree.FOLDER / rule.rule_id` lies inside one of those sub-folders.\n  A rule without forms passes it unchanged.\n- `test_a_clean_fixture_breaks_no_rule` and `test_every_fixture_folder_belongs_to_a_rule` stay as they are.",
    "done_when": "`uv run pytest tests/convention/test_broken_fixtures.py -n 2 -k \"not process-runnable and not test_every_fixture_folder_belongs_to_a_rule\"` passes, and `uv run ruff check tests/convention/catalog` passes.",
    "interface": "New module `tests/convention/catalog/form.py`:\n\n```python\n@dataclass(frozen=True)\nclass RuleForm:\n    \"\"\"One form of a rule: the sub-folder of the rule's fixture folder that holds its broken files, and the text its one breach holds.\"\"\"\n\n    name: str     # a kebab-case folder name below tests/convention/fixtures/<rule_id>/\n    culprit: str  # the text the one breach of that folder holds: its path, its line and its form\n```\n\nChanged `tests/convention/catalog/rule.py`:\n\n```python\n@dataclass(frozen=True)\nclass ConventionRule:\n    rule_id: str\n    scanner: Type[RuleScanner]\n    culprit: str                       # without forms: the text the fixture's one breach holds; with forms: a text every form's breach holds as well\n    forms: Tuple[RuleForm, ...] = ()\n\n    @property\n    def scanner_path(self) -> str: ...    # unchanged\n\n    @property\n    def fixture_folder(self) -> str: ...  # unchanged: \"tests/convention/fixtures/<rule_id>\"\n\n    def cases(self) -> List[Tuple[str, str]]: ...\n```\n\n`cases()` returns `[(rule_id, culprit)]` without forms. With forms it returns `[(f\"{rule_id}/{form.name}\", form.culprit) for form in forms]`, in the order of `forms`. Each first item is a name `FixtureTree().materialise(name, target)` accepts, a path below `tests/convention/fixtures/`.\n\nThe tests of `TestBrokenFixtures`:\n- `test_a_broken_fixture_fails_its_rule_once_and_names_the_file(self, rule, tmp_path)`. For each `(fixture, culprit)` of `rule.cases()`:\n  - `root = FixtureTree().materialise(fixture, tmp_path / fixture)` and `breaches = rule.scanner(root).breaches()`;\n  - assert `len(breaches) == 1`, `culprit in breaches[0]` and `rule.culprit in breaches[0]`, each with `(fixture, breaches)` as the message.\n- `test_a_rule_with_forms_keeps_its_broken_files_in_its_form_folders(self, rule)`. When `rule.forms` is not empty:\n  - the form names are unique;\n  - the sub-folders of `FixtureTree.FOLDER / rule.rule_id` are exactly `{form.name for form in rule.forms}`;\n  - every `*.txt` below `FixtureTree.FOLDER / rule.rule_id` lies inside one of those sub-folders.\n  A rule without forms passes it unchanged.\n- `test_a_clean_fixture_breaks_no_rule` and `test_every_fixture_folder_belongs_to_a_rule` stay as they are.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K09",
    "title": "AgentRunPathScanner, the agent-run-path rule",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "tests/convention/scanner/agent/run_path.py"
    ],
    "brief": "Write `AgentRunPathScanner` in the new topic folder `tests/convention/scanner/agent/`. It is the `agent-run-path` rule:\n- no class of `src/hscaffold/` outside `engine/` calls `AgentRunFactory`, `AgentRun` or `AgentRequest`;\n- no file of `src/hscaffold/module/` names `AgentTier` or `AgentTool`;\n- no class of `src/hscaffold/module/` holds a `TIER` constant.\nEach breach names the file and the line.\n\nSpecifications:\n- REQ-T06-20, criterion 8: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md\n- REQ-T06-21, criterion 7: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md\n- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md\n- REQ-T01-06: docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md\n\nHow to write it:\n- Build it on `RuleScanner` (`tests/convention/base/rule.py`), using its `source_files`, `parse`, `relative`, `where` and `name_of`.\n- Follow the shape of the other scanners (`scanner/lifecycle/process.py`): a docstring that starts with the rule id, `ClassVar` constants, `typing` generics, the list sorted.\n- The fixtures are in `tests/convention/fixtures/agent-run-path/<form>/` (K04). The catalog entry that makes `test_broken_fixtures.py` run them comes in K11. Until then, check each form with a throwaway `uv run python -c` that materialises `FixtureTree().materialise(\"agent-run-path/<form>\", tmp)` and prints the breaches.\n\nOn the repository today the rule must find nothing: `AgentRun.STATUS_KEY` in `module/ticket/run/worker/worker.py` is no call, and `AgentToolSet` in `module/ticket/agent/request/request.py` is not `AgentTool`.\n\nInterface (the tests and the code meet on it): The scanner the fixtures are for: `tests/convention/scanner/agent/run_path.py`, `class AgentRunPathScanner(RuleScanner)`, rule `agent-run-path`.\n\n```python\nENGINE_FOLDER: ClassVar[str] = \"src/hscaffold/engine\"\nMODULE_FOLDER: ClassVar[str] = \"src/hscaffold/module\"\nRUN_NAMES: ClassVar[FrozenSet[str]] = frozenset({\"AgentRunFactory\", \"AgentRun\", \"AgentRequest\"})\nKIND_NAMES: ClassVar[FrozenSet[str]] = frozenset({\"AgentTier\", \"AgentTool\"})\nTIER_CONSTANT: ClassVar[str] = \"TIER\"\n\ndef breaches(self) -> List[str]: ...\n```\n\nIt reads `source_files()` only. It finds three kinds of breach:\n1. **A call outside `engine/`.** In a file of `src/hscaffold/` that is not below `ENGINE_FOLDER`, every `ast.Call` whose `self.name_of(call.func)` is in `RUN_NAMES` is refused. An attribute read such as `AgentRun.STATUS_KEY` or an annotation is no call.\n   - Message: `f\"{where} calls {name} outside engine/, against the one agent path\"`.\n2. **A kind name in `module/`.** In a file below `MODULE_FOLDER`, each name of `KIND_NAMES` that the file names is refused: as an `ast.Name` id, an `ast.Attribute` attr or an `ast.ImportFrom` alias name. It is reported once per file and name, at the first line naming it. Only exact names count: `AgentToolSet` is not `AgentTool`.\n   - Message: `f\"{where} names {name} in module/, against the one agent path\"`.\n3. **A `TIER` constant in `module/`.** In a file below `MODULE_FOLDER`, every class (top-level or nested) whose body assigns, by `ast.Assign` or `ast.AnnAssign`, a target named exactly `TIER` is refused. `TIER_LACK` and the like are not.\n   - Message: `f\"{where} {class_name}.TIER is a tier constant in module/, against the one agent path\"`.\n\n`where = self.where(path, lineno)`, and the list is sorted.\n\nThe catalog entry is `ConventionRule(\"agent-run-path\", AgentRunPathScanner, \"against the one agent path\", forms=(...))`. The forms:\n- `run-factory`: `src/hscaffold/module/pkg/drafter.py` with `from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory` on line 4 and `AgentRunFactory(adapter, request).create()` on line 12; culprit `\"src/hscaffold/module/pkg/drafter.py:12 calls AgentRunFactory\"`. Allowed: `src/hscaffold/engine/orchestrator/run/call.py` calling `AgentRunFactory(...)`.\n- `run`: `src/hscaffold/extension/pkg/runner.py` with `AgentRun(adapter, request)` on line 12; culprit `\"src/hscaffold/extension/pkg/runner.py:12 calls AgentRun\"`. Allowed: `src/hscaffold/module/pkg/status.py` reading `AgentRun.STATUS_KEY`, which is no call.\n- `request`: `src/hscaffold/core/pkg/asker.py` with `AgentRequest(...)` on line 12; culprit `\"src/hscaffold/core/pkg/asker.py:12 calls AgentRequest\"`. Allowed: `src/hscaffold/engine/orchestrator/run/request.py` calling `AgentRequest(...)`.\n- `tier`: `src/hscaffold/module/pkg/drafter.py` with `from hscaffold.model.extension.adapter.ai.run.enums import AgentTier` on line 4. It may use `AgentTier` again further down, which is still one breach. Culprit `\"src/hscaffold/module/pkg/drafter.py:4 names AgentTier\"`. Allowed: `src/hscaffold/extension/adapter/ai/tool.py` naming `AgentTier` (outside `module/`).\n- `tool`: `src/hscaffold/module/pkg/drafter.py` with `from hscaffold.model.extension.adapter.ai.run.enums import AgentTool` on line 4; culprit `\"src/hscaffold/module/pkg/drafter.py:4 names AgentTool\"`. Allowed: `src/hscaffold/module/pkg/request.py` naming only `AgentToolSet`.\n- `tier-constant`: `src/hscaffold/module/pkg/drafter.py`, `class Drafter:` with `TIER: ClassVar[str] = \"strong\"` on line 10 (it may also hold a `TIER_LACK` constant after it); culprit `\"src/hscaffold/module/pkg/drafter.py:10 Drafter.TIER is a tier constant\"`. Allowed: `src/hscaffold/extension/pkg/adapter.py` with a class holding `TIER` (outside `module/`).",
    "done_when": "For each of the 6 forms of the interface, the scanner on `FixtureTree().materialise(\"agent-run-path/<form>\", tmp)` returns exactly one breach holding its culprit and `against the one agent path`. It returns `[]` on the repository root, on `FixtureTree().materialise(\"clean\", tmp)` and on an empty tree, and `uv run ruff check tests/convention/scanner/agent` passes.",
    "interface": "The scanner the fixtures are for: `tests/convention/scanner/agent/run_path.py`, `class AgentRunPathScanner(RuleScanner)`, rule `agent-run-path`.\n\n```python\nENGINE_FOLDER: ClassVar[str] = \"src/hscaffold/engine\"\nMODULE_FOLDER: ClassVar[str] = \"src/hscaffold/module\"\nRUN_NAMES: ClassVar[FrozenSet[str]] = frozenset({\"AgentRunFactory\", \"AgentRun\", \"AgentRequest\"})\nKIND_NAMES: ClassVar[FrozenSet[str]] = frozenset({\"AgentTier\", \"AgentTool\"})\nTIER_CONSTANT: ClassVar[str] = \"TIER\"\n\ndef breaches(self) -> List[str]: ...\n```\n\nIt reads `source_files()` only. It finds three kinds of breach:\n1. **A call outside `engine/`.** In a file of `src/hscaffold/` that is not below `ENGINE_FOLDER`, every `ast.Call` whose `self.name_of(call.func)` is in `RUN_NAMES` is refused. An attribute read such as `AgentRun.STATUS_KEY` or an annotation is no call.\n   - Message: `f\"{where} calls {name} outside engine/, against the one agent path\"`.\n2. **A kind name in `module/`.** In a file below `MODULE_FOLDER`, each name of `KIND_NAMES` that the file names is refused: as an `ast.Name` id, an `ast.Attribute` attr or an `ast.ImportFrom` alias name. It is reported once per file and name, at the first line naming it. Only exact names count: `AgentToolSet` is not `AgentTool`.\n   - Message: `f\"{where} names {name} in module/, against the one agent path\"`.\n3. **A `TIER` constant in `module/`.** In a file below `MODULE_FOLDER`, every class (top-level or nested) whose body assigns, by `ast.Assign` or `ast.AnnAssign`, a target named exactly `TIER` is refused. `TIER_LACK` and the like are not.\n   - Message: `f\"{where} {class_name}.TIER is a tier constant in module/, against the one agent path\"`.\n\n`where = self.where(path, lineno)`, and the list is sorted.\n\nThe catalog entry is `ConventionRule(\"agent-run-path\", AgentRunPathScanner, \"against the one agent path\", forms=(...))`. The forms:\n- `run-factory`: `src/hscaffold/module/pkg/drafter.py` with `from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory` on line 4 and `AgentRunFactory(adapter, request).create()` on line 12; culprit `\"src/hscaffold/module/pkg/drafter.py:12 calls AgentRunFactory\"`. Allowed: `src/hscaffold/engine/orchestrator/run/call.py` calling `AgentRunFactory(...)`.\n- `run`: `src/hscaffold/extension/pkg/runner.py` with `AgentRun(adapter, request)` on line 12; culprit `\"src/hscaffold/extension/pkg/runner.py:12 calls AgentRun\"`. Allowed: `src/hscaffold/module/pkg/status.py` reading `AgentRun.STATUS_KEY`, which is no call.\n- `request`: `src/hscaffold/core/pkg/asker.py` with `AgentRequest(...)` on line 12; culprit `\"src/hscaffold/core/pkg/asker.py:12 calls AgentRequest\"`. Allowed: `src/hscaffold/engine/orchestrator/run/request.py` calling `AgentRequest(...)`.\n- `tier`: `src/hscaffold/module/pkg/drafter.py` with `from hscaffold.model.extension.adapter.ai.run.enums import AgentTier` on line 4. It may use `AgentTier` again further down, which is still one breach. Culprit `\"src/hscaffold/module/pkg/drafter.py:4 names AgentTier\"`. Allowed: `src/hscaffold/extension/adapter/ai/tool.py` naming `AgentTier` (outside `module/`).\n- `tool`: `src/hscaffold/module/pkg/drafter.py` with `from hscaffold.model.extension.adapter.ai.run.enums import AgentTool` on line 4; culprit `\"src/hscaffold/module/pkg/drafter.py:4 names AgentTool\"`. Allowed: `src/hscaffold/module/pkg/request.py` naming only `AgentToolSet`.\n- `tier-constant`: `src/hscaffold/module/pkg/drafter.py`, `class Drafter:` with `TIER: ClassVar[str] = \"strong\"` on line 10 (it may also hold a `TIER_LACK` constant after it); culprit `\"src/hscaffold/module/pkg/drafter.py:10 Drafter.TIER is a tier constant\"`. Allowed: `src/hscaffold/extension/pkg/adapter.py` with a class holding `TIER` (outside `module/`).",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K08",
    "title": "Extend ProcessScanner to network calls, threads and packaging/",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K06",
      "K20",
      "K21",
      "K22",
      "K23",
      "K24",
      "K26",
      "K30"
    ],
    "files": [
      "tests/convention/scanner/lifecycle/process.py"
    ],
    "brief": "Extend `ProcessScanner` in `tests/convention/scanner/lifecycle/process.py`, in place, so that `process-runnable` becomes the rule REQ-T01-10 criteria 1 to 3 state:\n- a process or a network call only inside an `AsyncRunnable`;\n- a thread, a pool, `asyncio.to_thread` or `run_in_executor` only in `TelemetryWorker` of `src/hscaffold/module/telemetry/worker/worker.py`, named by path and class;\n- `packaging/` read as `src/hscaffold/` is.\n\nSpecifications:\n- REQ-T01-10: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md\n- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md\n- REQ-T01-06: docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md\n\nConstraints:\n- The file keeps its path and its class name: `tests/convention/scanner/lifecycle/` holds 5 of 5 Python files, so add none there.\n- Use `CallTarget` (`tests/convention/scanner/call/target.py`) and `RuleScanner.packaging_files()`, both written by K06. You may rebase the process starters on `CallTarget`, but they must keep recognising exactly today's forms, the `os.spawn*` and `os.exec*` prefixes included.\n- Keep the breach message of a process start word for word.\n- Add no allowance beyond `THREAD_OWNER` (TKT-8).\n\nThe fixtures are in `tests/convention/fixtures/process-runnable/<form>/` (K03). The catalog entry that makes `test_broken_fixtures.py` run them comes in K11. Until then, check each form yourself with a throwaway `uv run python -c` that materialises `FixtureTree().materialise(\"process-runnable/<form>\", tmp)` and prints `ProcessScanner(tmp).breaches()`.\n\n**Expected on the repository: no breach.** The 14 calls the extended rule refuses on the development branch were removed before this task, by the tasks it depends on: K20 (the webhook sink), K21 (the scratch areas), K22 (the release folder index and flow), K23 (the assignee and the status), K24 (the finish lock) and K26 (the wheel install). `ProcessScanner(<repo root>).breaches()` returns `[]`. If it returns a breach, report it as blocked, naming the file and the line. Change no file outside your list, and add no allowance beyond `THREAD_OWNER` (TKT-8).\n\nInterface (the tests and the code meet on it): The scanner the fixtures are for: `tests/convention/scanner/lifecycle/process.py`, `class ProcessScanner(RuleScanner)`, rule `process-runnable`.\n\n```python\nROOTS: ClassVar[FrozenSet[str]] = frozenset({\"AsyncRunnable\"})\nSTARTERS: ClassVar[Dict[str, FrozenSet[str]]]   # unchanged: subprocess, asyncio subprocess and os starters\nOS_PREFIXES: ClassVar[FrozenSet[str]]           # unchanged: \"spawn\", \"exec\"\nNETWORK_CALLS: ClassVar[FrozenSet[str]] = frozenset({\n    \"urllib.request.urlopen\", \"http.client.HTTPConnection\", \"http.client.HTTPSConnection\",\n    \"httpx.AsyncClient\", \"httpx.Client\", \"asyncio.open_connection\", \"asyncio.start_server\",\n    \"socket.socket\", \"socket.create_connection\",\n})\nTHREAD_CALLS: ClassVar[FrozenSet[str]] = frozenset({\n    \"threading.Thread\", \"concurrent.futures.ThreadPoolExecutor\",\n    \"concurrent.futures.ProcessPoolExecutor\", \"asyncio.to_thread\",\n})\nEXECUTOR_METHOD: ClassVar[str] = \"run_in_executor\"\nTHREAD_OWNER: ClassVar[Tuple[str, str]] = (\"src/hscaffold/module/telemetry/worker/worker.py\", \"TelemetryWorker\")\n\ndef breaches(self) -> List[str]: ...\n```\n\nWhat it reads: `source_files()` plus `packaging_files()`, the latter a new `RuleScanner` method reading `<root>/packaging/` (`PACKAGING_FOLDER = \"packaging\"` in `tests/convention/helpers.py`). Each call is resolved with `tests.convention.scanner.call.target.CallTarget(tree).dotted(call)`; `run_in_executor` is matched as an `ast.Attribute` of that name on any receiver.\n\nThe rules it applies:\n- **Process** (the `STARTERS` and `os` prefixes, as today) and **network** (`NETWORK_CALLS`): allowed only inside a top-level class that `self.derived(classes of src and packaging, ROOTS)` lists.\n- **Thread** (`THREAD_CALLS` or `run_in_executor`): allowed only inside the top-level class whose relative posix path and name equal `THREAD_OWNER`. Anywhere else it is refused, even in an `AsyncRunnable`.\n\nBreach messages, with `where = self.where(path, call.lineno)` and the list sorted:\n- `f\"{where} starts a process with {form} outside an AsyncRunnable\"`\n- `f\"{where} does network input and output with {form} outside an AsyncRunnable\"`\n- `f\"{where} starts a thread or a pool with {form} outside TelemetryWorker\"`\n\n`{form}` is the dotted name, or `run_in_executor`.\n\nThe catalog entry is `ConventionRule(\"process-runnable\", ProcessScanner, \"outside\", forms=(...))`. Each form below gives its folder, its breaching file, the import on line 4 and the culprit of the call on line 12:\n- `subprocess`: `src/hscaffold/pkg/probe.py`, `import subprocess`; culprit `\"src/hscaffold/pkg/probe.py:12 starts a process with subprocess.run\"`.\n- `packaging-process`: `packaging/release/tool.py`, `import subprocess`, class `ReleaseTool`; culprit `\"packaging/release/tool.py:12 starts a process with subprocess.run\"`.\n- `urlopen`: `src/hscaffold/pkg/fetch.py`, `from urllib.request import urlopen`, class `Fetcher`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with urllib.request.urlopen\"`. Also `src/hscaffold/pkg/exchange.py`: `class Exchange(AsyncRunnable)` calling `urlopen` (allowed, no breach).\n- `http-connection`: `src/hscaffold/pkg/fetch.py`, `import http.client`, `http.client.HTTPConnection(\"localhost\")`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with http.client.HTTPConnection\"`.\n- `https-connection`: `src/hscaffold/pkg/fetch.py`, `from http.client import HTTPSConnection`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with http.client.HTTPSConnection\"`.\n- `httpx-async-client`: `src/hscaffold/pkg/fetch.py`, `import httpx`, `httpx.AsyncClient()`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with httpx.AsyncClient\"`.\n- `httpx-client`: `src/hscaffold/pkg/fetch.py`, `from httpx import Client`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with httpx.Client\"`.\n- `open-connection`: `src/hscaffold/pkg/fetch.py`, `import asyncio`, an `async def` awaiting `asyncio.open_connection(\"localhost\", 80)`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with asyncio.open_connection\"`.\n- `start-server`: `src/hscaffold/pkg/fetch.py`, `import asyncio`, an `async def` awaiting `asyncio.start_server(...)`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with asyncio.start_server\"`.\n- `socket`: `src/hscaffold/pkg/fetch.py`, `import socket`, `socket.socket()`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with socket.socket\"`.\n- `create-connection`: `src/hscaffold/pkg/fetch.py`, `from socket import create_connection`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with socket.create_connection\"`.\n- `thread`: `src/hscaffold/pkg/background.py`, `from threading import Thread`; culprit `\"src/hscaffold/pkg/background.py:12 starts a thread or a pool with threading.Thread\"`. Also `src/hscaffold/module/telemetry/worker/worker.py`: `class TelemetryWorker(Runnable)` calling `Thread(target=..., daemon=True)` (allowed, no breach).\n- `thread-pool`: `src/hscaffold/pkg/telemetry.py`, `from concurrent.futures import ThreadPoolExecutor`, a class named `TelemetryWorker` at this other path (refused: the allowance is by path and name); culprit `\"src/hscaffold/pkg/telemetry.py:12 starts a thread or a pool with concurrent.futures.ThreadPoolExecutor\"`.\n- `process-pool`: `src/hscaffold/pkg/pool.py`, `import concurrent.futures`, `concurrent.futures.ProcessPoolExecutor()`; culprit `\"src/hscaffold/pkg/pool.py:12 starts a thread or a pool with concurrent.futures.ProcessPoolExecutor\"`.\n- `to-thread`: `src/hscaffold/pkg/exchange.py`, `import asyncio`, `class Exchange(AsyncRunnable)` whose `async def` awaits `asyncio.to_thread(...)` (refused even in a runnable); culprit `\"src/hscaffold/pkg/exchange.py:12 starts a thread or a pool with asyncio.to_thread\"`.\n- `run-in-executor`: `src/hscaffold/pkg/loop.py`, `import asyncio`, an `async def` awaiting `asyncio.get_running_loop().run_in_executor(None, ...)`; culprit `\"src/hscaffold/pkg/loop.py:12 starts a thread or a pool with run_in_executor\"`.",
    "done_when": "For each of the 16 forms of the interface, `ProcessScanner` on `FixtureTree().materialise(\"process-runnable/<form>\", tmp)` returns exactly one breach holding its culprit and `outside`. `uv run pytest tests/convention/test_new_package.py -n 2 -k process-runnable`, `uv run pytest tests/convention/test_broken_fixtures.py -n 2 -k \"clean and process-runnable\"` and `uv run pytest tests/convention/test_repository_conventions.py -n 2 -k process-runnable` pass, so the repository breaks the extended rule nowhere. `uv run ruff check tests/convention/scanner/lifecycle/process.py` passes.",
    "interface": "The scanner the fixtures are for: `tests/convention/scanner/lifecycle/process.py`, `class ProcessScanner(RuleScanner)`, rule `process-runnable`.\n\n```python\nROOTS: ClassVar[FrozenSet[str]] = frozenset({\"AsyncRunnable\"})\nSTARTERS: ClassVar[Dict[str, FrozenSet[str]]]   # unchanged: subprocess, asyncio subprocess and os starters\nOS_PREFIXES: ClassVar[FrozenSet[str]]           # unchanged: \"spawn\", \"exec\"\nNETWORK_CALLS: ClassVar[FrozenSet[str]] = frozenset({\n    \"urllib.request.urlopen\", \"http.client.HTTPConnection\", \"http.client.HTTPSConnection\",\n    \"httpx.AsyncClient\", \"httpx.Client\", \"asyncio.open_connection\", \"asyncio.start_server\",\n    \"socket.socket\", \"socket.create_connection\",\n})\nTHREAD_CALLS: ClassVar[FrozenSet[str]] = frozenset({\n    \"threading.Thread\", \"concurrent.futures.ThreadPoolExecutor\",\n    \"concurrent.futures.ProcessPoolExecutor\", \"asyncio.to_thread\",\n})\nEXECUTOR_METHOD: ClassVar[str] = \"run_in_executor\"\nTHREAD_OWNER: ClassVar[Tuple[str, str]] = (\"src/hscaffold/module/telemetry/worker/worker.py\", \"TelemetryWorker\")\n\ndef breaches(self) -> List[str]: ...\n```\n\nWhat it reads: `source_files()` plus `packaging_files()`, the latter a new `RuleScanner` method reading `<root>/packaging/` (`PACKAGING_FOLDER = \"packaging\"` in `tests/convention/helpers.py`). Each call is resolved with `tests.convention.scanner.call.target.CallTarget(tree).dotted(call)`; `run_in_executor` is matched as an `ast.Attribute` of that name on any receiver.\n\nThe rules it applies:\n- **Process** (the `STARTERS` and `os` prefixes, as today) and **network** (`NETWORK_CALLS`): allowed only inside a top-level class that `self.derived(classes of src and packaging, ROOTS)` lists.\n- **Thread** (`THREAD_CALLS` or `run_in_executor`): allowed only inside the top-level class whose relative posix path and name equal `THREAD_OWNER`. Anywhere else it is refused, even in an `AsyncRunnable`.\n\nBreach messages, with `where = self.where(path, call.lineno)` and the list sorted:\n- `f\"{where} starts a process with {form} outside an AsyncRunnable\"`\n- `f\"{where} does network input and output with {form} outside an AsyncRunnable\"`\n- `f\"{where} starts a thread or a pool with {form} outside TelemetryWorker\"`\n\n`{form}` is the dotted name, or `run_in_executor`.\n\nThe catalog entry is `ConventionRule(\"process-runnable\", ProcessScanner, \"outside\", forms=(...))`. Each form below gives its folder, its breaching file, the import on line 4 and the culprit of the call on line 12:\n- `subprocess`: `src/hscaffold/pkg/probe.py`, `import subprocess`; culprit `\"src/hscaffold/pkg/probe.py:12 starts a process with subprocess.run\"`.\n- `packaging-process`: `packaging/release/tool.py`, `import subprocess`, class `ReleaseTool`; culprit `\"packaging/release/tool.py:12 starts a process with subprocess.run\"`.\n- `urlopen`: `src/hscaffold/pkg/fetch.py`, `from urllib.request import urlopen`, class `Fetcher`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with urllib.request.urlopen\"`. Also `src/hscaffold/pkg/exchange.py`: `class Exchange(AsyncRunnable)` calling `urlopen` (allowed, no breach).\n- `http-connection`: `src/hscaffold/pkg/fetch.py`, `import http.client`, `http.client.HTTPConnection(\"localhost\")`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with http.client.HTTPConnection\"`.\n- `https-connection`: `src/hscaffold/pkg/fetch.py`, `from http.client import HTTPSConnection`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with http.client.HTTPSConnection\"`.\n- `httpx-async-client`: `src/hscaffold/pkg/fetch.py`, `import httpx`, `httpx.AsyncClient()`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with httpx.AsyncClient\"`.\n- `httpx-client`: `src/hscaffold/pkg/fetch.py`, `from httpx import Client`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with httpx.Client\"`.\n- `open-connection`: `src/hscaffold/pkg/fetch.py`, `import asyncio`, an `async def` awaiting `asyncio.open_connection(\"localhost\", 80)`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with asyncio.open_connection\"`.\n- `start-server`: `src/hscaffold/pkg/fetch.py`, `import asyncio`, an `async def` awaiting `asyncio.start_server(...)`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with asyncio.start_server\"`.\n- `socket`: `src/hscaffold/pkg/fetch.py`, `import socket`, `socket.socket()`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with socket.socket\"`.\n- `create-connection`: `src/hscaffold/pkg/fetch.py`, `from socket import create_connection`; culprit `\"src/hscaffold/pkg/fetch.py:12 does network input and output with socket.create_connection\"`.\n- `thread`: `src/hscaffold/pkg/background.py`, `from threading import Thread`; culprit `\"src/hscaffold/pkg/background.py:12 starts a thread or a pool with threading.Thread\"`. Also `src/hscaffold/module/telemetry/worker/worker.py`: `class TelemetryWorker(Runnable)` calling `Thread(target=..., daemon=True)` (allowed, no breach).\n- `thread-pool`: `src/hscaffold/pkg/telemetry.py`, `from concurrent.futures import ThreadPoolExecutor`, a class named `TelemetryWorker` at this other path (refused: the allowance is by path and name); culprit `\"src/hscaffold/pkg/telemetry.py:12 starts a thread or a pool with concurrent.futures.ThreadPoolExecutor\"`.\n- `process-pool`: `src/hscaffold/pkg/pool.py`, `import concurrent.futures`, `concurrent.futures.ProcessPoolExecutor()`; culprit `\"src/hscaffold/pkg/pool.py:12 starts a thread or a pool with concurrent.futures.ProcessPoolExecutor\"`.\n- `to-thread`: `src/hscaffold/pkg/exchange.py`, `import asyncio`, `class Exchange(AsyncRunnable)` whose `async def` awaits `asyncio.to_thread(...)` (refused even in a runnable); culprit `\"src/hscaffold/pkg/exchange.py:12 starts a thread or a pool with asyncio.to_thread\"`.\n- `run-in-executor`: `src/hscaffold/pkg/loop.py`, `import asyncio`, an `async def` awaiting `asyncio.get_running_loop().run_in_executor(None, ...)`; culprit `\"src/hscaffold/pkg/loop.py:12 starts a thread or a pool with run_in_executor\"`.",
    "changes": [],
    "wave": 6
  },
  {
    "id": "K10",
    "title": "AsyncSleepScanner, the async-sleep rule",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K06"
    ],
    "files": [
      "tests/convention/scanner/coroutine/sleep.py"
    ],
    "brief": "Write `AsyncSleepScanner` in the new topic folder `tests/convention/scanner/coroutine/`. It is the `async-sleep` rule: no `time.sleep` inside an `async def` of `src/hscaffold/` or `packaging/`, each breach naming the file and the line.\n\nSpecifications:\n- REQ-T01-09, criterion 8: docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md\n- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md\n- REQ-T01-06: docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md\n\nHow to write it:\n- Build it on `RuleScanner`, with `CallTarget` (`tests/convention/scanner/call/target.py`) and `RuleScanner.packaging_files()`, both written by K06.\n- To find the nearest enclosing function, walk each function's own body without entering nested functions, or keep a stack.\n- Follow the shape of the other scanners.\n- The fixtures are in `tests/convention/fixtures/async-sleep/<form>/` (K05). The catalog entry comes in K11. Until then, check each form with a throwaway `uv run python -c` that materialises `FixtureTree().materialise(\"async-sleep/<form>\", tmp)`.\n\nOn the repository today the rule must find nothing: every `time.sleep` of `src/` (`core/call/guard/blocking/guard.py`, `core/file/lock/`, `module/board/move/pace/pace.py`, `module/qa/bug/sink/tool/tool.py`, `module/telemetry/queue/queue.py`) is in a sync function.\n\nInterface (the tests and the code meet on it): The scanner the fixtures are for: `tests/convention/scanner/coroutine/sleep.py`, `class AsyncSleepScanner(RuleScanner)`, rule `async-sleep`.\n\n```python\nBLOCKING: ClassVar[str] = \"time.sleep\"\n\ndef breaches(self) -> List[str]: ...\n```\n\nIt reads `source_files()` plus `packaging_files()`, a new `RuleScanner` method reading `<root>/packaging/` (`PACKAGING_FOLDER = \"packaging\"` in `tests/convention/helpers.py`).\n\nA call is refused when both hold:\n- `tests.convention.scanner.call.target.CallTarget(tree).dotted(call) == BLOCKING`, which catches `import time` then `time.sleep(...)` as well as `from time import sleep` then `sleep(...)`;\n- its nearest enclosing function is an `ast.AsyncFunctionDef`. A sync `def` nested in an `async def` is not.\n\nMessage: `f\"{where} {function.name} blocks the event loop with time.sleep\"`, where `where = self.where(path, call.lineno)` and `function` is that nearest `async def`. The list is sorted.\n\nThe catalog entry is `ConventionRule(\"async-sleep\", AsyncSleepScanner, \"blocks the event loop\", forms=(...))`. The forms:\n- `time-sleep`: `src/hscaffold/pkg/waiter.py` with `import time` on line 4, `class Waiter:`, `async def wait(self) -> None:` on line 10 and `time.sleep(1)` on line 12; culprit `\"src/hscaffold/pkg/waiter.py:12 wait blocks the event loop with time.sleep\"`. Allowed in the same folder: `src/hscaffold/pkg/poller.py`.\n- `imported-sleep`: `packaging/release/waiter.py` with `from time import sleep` on line 4, `class ReleaseWaiter:`, `async def wait(self) -> None:` on line 10 and `sleep(1)` on line 12; culprit `\"packaging/release/waiter.py:12 wait blocks the event loop with time.sleep\"`.",
    "done_when": "For each of the 2 forms of the interface, the scanner on `FixtureTree().materialise(\"async-sleep/<form>\", tmp)` returns exactly one breach holding its culprit and `blocks the event loop`. It returns `[]` on the repository root, on `FixtureTree().materialise(\"clean\", tmp)` and on an empty tree, and `uv run ruff check tests/convention/scanner/coroutine` passes.",
    "interface": "The scanner the fixtures are for: `tests/convention/scanner/coroutine/sleep.py`, `class AsyncSleepScanner(RuleScanner)`, rule `async-sleep`.\n\n```python\nBLOCKING: ClassVar[str] = \"time.sleep\"\n\ndef breaches(self) -> List[str]: ...\n```\n\nIt reads `source_files()` plus `packaging_files()`, a new `RuleScanner` method reading `<root>/packaging/` (`PACKAGING_FOLDER = \"packaging\"` in `tests/convention/helpers.py`).\n\nA call is refused when both hold:\n- `tests.convention.scanner.call.target.CallTarget(tree).dotted(call) == BLOCKING`, which catches `import time` then `time.sleep(...)` as well as `from time import sleep` then `sleep(...)`;\n- its nearest enclosing function is an `ast.AsyncFunctionDef`. A sync `def` nested in an `async def` is not.\n\nMessage: `f\"{where} {function.name} blocks the event loop with time.sleep\"`, where `where = self.where(path, call.lineno)` and `function` is that nearest `async def`. The list is sorted.\n\nThe catalog entry is `ConventionRule(\"async-sleep\", AsyncSleepScanner, \"blocks the event loop\", forms=(...))`. The forms:\n- `time-sleep`: `src/hscaffold/pkg/waiter.py` with `import time` on line 4, `class Waiter:`, `async def wait(self) -> None:` on line 10 and `time.sleep(1)` on line 12; culprit `\"src/hscaffold/pkg/waiter.py:12 wait blocks the event loop with time.sleep\"`. Allowed in the same folder: `src/hscaffold/pkg/poller.py`.\n- `imported-sleep`: `packaging/release/waiter.py` with `from time import sleep` on line 4, `class ReleaseWaiter:`, `async def wait(self) -> None:` on line 10 and `sleep(1)` on line 12; culprit `\"packaging/release/waiter.py:12 wait blocks the event loop with time.sleep\"`.",
    "changes": [],
    "wave": 3
  },
  {
    "id": "K11",
    "title": "Catalog entries of the three rules and their rows in AGENT.md",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K08",
      "K09",
      "K10"
    ],
    "files": [
      "tests/convention/catalog/rule_catalog.py"
    ],
    "brief": "Register the three rules in the catalog, the last code step of adding a rule (scanner, fixture, catalog line); K29 then writes their AGENT.md rows.\n\nSpecifications:\n- REQ-T01-10: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md\n- REQ-T06-20: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md\n- REQ-T06-21: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md\n- REQ-T01-09: docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md\n- REQ-T01-06, `AGENT.md` \"names every rule a test enforces and each test that enforces it\": docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md\n- D59, \"`AGENT.md` gains the rows of the extended `process-runnable` rule, of the rule on agent runs and of the rule on `time.sleep` in asynchronous code\": docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md\n\n1. In `tests/convention/catalog/rule_catalog.py`:\n   - import `RuleForm` (`tests.convention.catalog.form`), `AgentRunPathScanner` (`tests.convention.scanner.agent.run_path`) and `AsyncSleepScanner` (`tests.convention.scanner.coroutine.sleep`), keeping the first-party group sorted;\n   - replace the `process-runnable` entry, and add the `agent-run-path` and `async-sleep` entries after it, exactly as the interface pins them.\n2. The `AGENT.md` rows of the three rules are written by K29, which runs after this task: leave `AGENT.md` alone. Until K29 lands, `tests/convention/test_agent_md.py` fails on the new rules, so run the suite without that one file.\n\n**No breach expected.** `test_repository_conventions.py::TestRepositoryConventions::test_the_repository_breaks_no_rule[process-runnable]` passes, because K20 to K26 removed every breach of `src/` and `packaging/` before K08 extended the rule. Exempt nothing.\n\nInterface (the tests and the code meet on it): These are the catalog entries in `tests/convention/catalog/rule_catalog.py`. They use `RuleForm(name: str, culprit: str)` of `tests/convention/catalog/form.py` and `ConventionRule(rule_id, scanner, culprit, forms: Tuple[RuleForm, ...] = ())`, whose `cases()` returns `(f\"{rule_id}/{form.name}\", form.culprit)` for each form.\n\n```python\nConventionRule(\"process-runnable\", ProcessScanner, \"outside\", forms=(\n    RuleForm(\"subprocess\", \"src/hscaffold/pkg/probe.py:12 starts a process with subprocess.run\"),\n    RuleForm(\"packaging-process\", \"packaging/release/tool.py:12 starts a process with subprocess.run\"),\n    RuleForm(\"urlopen\", \"src/hscaffold/pkg/fetch.py:12 does network input and output with urllib.request.urlopen\"),\n    RuleForm(\"http-connection\", \"src/hscaffold/pkg/fetch.py:12 does network input and output with http.client.HTTPConnection\"),\n    RuleForm(\"https-connection\", \"src/hscaffold/pkg/fetch.py:12 does network input and output with http.client.HTTPSConnection\"),\n    RuleForm(\"httpx-async-client\", \"src/hscaffold/pkg/fetch.py:12 does network input and output with httpx.AsyncClient\"),\n    RuleForm(\"httpx-client\", \"src/hscaffold/pkg/fetch.py:12 does network input and output with httpx.Client\"),\n    RuleForm(\"open-connection\", \"src/hscaffold/pkg/fetch.py:12 does network input and output with asyncio.open_connection\"),\n    RuleForm(\"start-server\", \"src/hscaffold/pkg/fetch.py:12 does network input and output with asyncio.start_server\"),\n    RuleForm(\"socket\", \"src/hscaffold/pkg/fetch.py:12 does network input and output with socket.socket\"),\n    RuleForm(\"create-connection\", \"src/hscaffold/pkg/fetch.py:12 does network input and output with socket.create_connection\"),\n    RuleForm(\"thread\", \"src/hscaffold/pkg/background.py:12 starts a thread or a pool with threading.Thread\"),\n    RuleForm(\"thread-pool\", \"src/hscaffold/pkg/telemetry.py:12 starts a thread or a pool with concurrent.futures.ThreadPoolExecutor\"),\n    RuleForm(\"process-pool\", \"src/hscaffold/pkg/pool.py:12 starts a thread or a pool with concurrent.futures.ProcessPoolExecutor\"),\n    RuleForm(\"to-thread\", \"src/hscaffold/pkg/exchange.py:12 starts a thread or a pool with asyncio.to_thread\"),\n    RuleForm(\"run-in-executor\", \"src/hscaffold/pkg/loop.py:12 starts a thread or a pool with run_in_executor\"),\n)),\nConventionRule(\"agent-run-path\", AgentRunPathScanner, \"against the one agent path\", forms=(\n    RuleForm(\"run-factory\", \"src/hscaffold/module/pkg/drafter.py:12 calls AgentRunFactory\"),\n    RuleForm(\"run\", \"src/hscaffold/extension/pkg/runner.py:12 calls AgentRun\"),\n    RuleForm(\"request\", \"src/hscaffold/core/pkg/asker.py:12 calls AgentRequest\"),\n    RuleForm(\"tier\", \"src/hscaffold/module/pkg/drafter.py:4 names AgentTier\"),\n    RuleForm(\"tool\", \"src/hscaffold/module/pkg/drafter.py:4 names AgentTool\"),\n    RuleForm(\"tier-constant\", \"src/hscaffold/module/pkg/drafter.py:10 Drafter.TIER is a tier constant\"),\n)),\nConventionRule(\"async-sleep\", AsyncSleepScanner, \"blocks the event loop\", forms=(\n    RuleForm(\"time-sleep\", \"src/hscaffold/pkg/waiter.py:12 wait blocks the event loop with time.sleep\"),\n    RuleForm(\"imported-sleep\", \"packaging/release/waiter.py:12 wait blocks the event loop with time.sleep\"),\n)),\n```\n\nThe scanners, already written:\n- `tests.convention.scanner.lifecycle.process.ProcessScanner(RuleScanner)`\n- `tests.convention.scanner.agent.run_path.AgentRunPathScanner(RuleScanner)`\n- `tests.convention.scanner.coroutine.sleep.AsyncSleepScanner(RuleScanner)`\nEach has `breaches(self) -> List[str]`.\n\n",
    "done_when": "`uv run pytest tests/convention -n 2 --ignore=tests/convention/test_agent_md.py` passes, with no deselect, and `uv run ruff check tests/convention/catalog/rule_catalog.py` passes. `test_agent_md.py` is K29's, once the rows are written.",
    "interface": "These are the catalog entries in `tests/convention/catalog/rule_catalog.py`. They use `RuleForm(name: str, culprit: str)` of `tests/convention/catalog/form.py` and `ConventionRule(rule_id, scanner, culprit, forms: Tuple[RuleForm, ...] = ())`, whose `cases()` returns `(f\"{rule_id}/{form.name}\", form.culprit)` for each form.\n\n```python\nConventionRule(\"process-runnable\", ProcessScanner, \"outside\", forms=(\n    RuleForm(\"subprocess\", \"src/hscaffold/pkg/probe.py:12 starts a process with subprocess.run\"),\n    RuleForm(\"packaging-process\", \"packaging/release/tool.py:12 starts a process with subprocess.run\"),\n    RuleForm(\"urlopen\", \"src/hscaffold/pkg/fetch.py:12 does network input and output with urllib.request.urlopen\"),\n    RuleForm(\"http-connection\", \"src/hscaffold/pkg/fetch.py:12 does network input and output with http.client.HTTPConnection\"),\n    RuleForm(\"https-connection\", \"src/hscaffold/pkg/fetch.py:12 does network input and output with http.client.HTTPSConnection\"),\n    RuleForm(\"httpx-async-client\", \"src/hscaffold/pkg/fetch.py:12 does network input and output with httpx.AsyncClient\"),\n    RuleForm(\"httpx-client\", \"src/hscaffold/pkg/fetch.py:12 does network input and output with httpx.Client\"),\n    RuleForm(\"open-connection\", \"src/hscaffold/pkg/fetch.py:12 does network input and output with asyncio.open_connection\"),\n    RuleForm(\"start-server\", \"src/hscaffold/pkg/fetch.py:12 does network input and output with asyncio.start_server\"),\n    RuleForm(\"socket\", \"src/hscaffold/pkg/fetch.py:12 does network input and output with socket.socket\"),\n    RuleForm(\"create-connection\", \"src/hscaffold/pkg/fetch.py:12 does network input and output with socket.create_connection\"),\n    RuleForm(\"thread\", \"src/hscaffold/pkg/background.py:12 starts a thread or a pool with threading.Thread\"),\n    RuleForm(\"thread-pool\", \"src/hscaffold/pkg/telemetry.py:12 starts a thread or a pool with concurrent.futures.ThreadPoolExecutor\"),\n    RuleForm(\"process-pool\", \"src/hscaffold/pkg/pool.py:12 starts a thread or a pool with concurrent.futures.ProcessPoolExecutor\"),\n    RuleForm(\"to-thread\", \"src/hscaffold/pkg/exchange.py:12 starts a thread or a pool with asyncio.to_thread\"),\n    RuleForm(\"run-in-executor\", \"src/hscaffold/pkg/loop.py:12 starts a thread or a pool with run_in_executor\"),\n)),\nConventionRule(\"agent-run-path\", AgentRunPathScanner, \"against the one agent path\", forms=(\n    RuleForm(\"run-factory\", \"src/hscaffold/module/pkg/drafter.py:12 calls AgentRunFactory\"),\n    RuleForm(\"run\", \"src/hscaffold/extension/pkg/runner.py:12 calls AgentRun\"),\n    RuleForm(\"request\", \"src/hscaffold/core/pkg/asker.py:12 calls AgentRequest\"),\n    RuleForm(\"tier\", \"src/hscaffold/module/pkg/drafter.py:4 names AgentTier\"),\n    RuleForm(\"tool\", \"src/hscaffold/module/pkg/drafter.py:4 names AgentTool\"),\n    RuleForm(\"tier-constant\", \"src/hscaffold/module/pkg/drafter.py:10 Drafter.TIER is a tier constant\"),\n)),\nConventionRule(\"async-sleep\", AsyncSleepScanner, \"blocks the event loop\", forms=(\n    RuleForm(\"time-sleep\", \"src/hscaffold/pkg/waiter.py:12 wait blocks the event loop with time.sleep\"),\n    RuleForm(\"imported-sleep\", \"packaging/release/waiter.py:12 wait blocks the event loop with time.sleep\"),\n)),\n```\n\nThe scanners, already written:\n- `tests.convention.scanner.lifecycle.process.ProcessScanner(RuleScanner)`\n- `tests.convention.scanner.agent.run_path.AgentRunPathScanner(RuleScanner)`\n- `tests.convention.scanner.coroutine.sleep.AsyncSleepScanner(RuleScanner)`\nEach has `breaches(self) -> List[str]`.\n\nThe `AGENT.md` rows, word for word:\n\n| `process-runnable` | Lifecycle (REQ-T01-10): a process or a network call (`urlopen`, `http.client`, `httpx`, `asyncio` streams, `socket`) only in an `AsyncRunnable`; a thread, a pool, `to_thread` or `run_in_executor` only in `TelemetryWorker`; in `src/hscaffold/` and `packaging/` | `scanner/lifecycle/process.py` | `fixtures/process-runnable/` |\n| `agent-run-path` | Agent calls (REQ-T06-20, REQ-T06-21): `AgentRunFactory`, `AgentRun` and `AgentRequest` are called only in `engine/`; `module/` names no `AgentTier` or `AgentTool` and holds no `TIER` | `scanner/agent/run_path.py` | `fixtures/agent-run-path/` |\n| `async-sleep` | Lifecycle (REQ-T01-09): no `time.sleep` inside an `async def` of `src/hscaffold/` or `packaging/` | `scanner/coroutine/sleep.py` | `fixtures/async-sleep/` |",
    "changes": [],
    "wave": 7
  },
  {
    "id": "K12",
    "title": "Update the README of tests/convention",
    "agent": "doc-writer",
    "depends_on": [
      "K11",
      "K29"
    ],
    "files": [
      "tests/convention/README.md"
    ],
    "brief": "Update `tests/convention/README.md` for the rules this ticket adds and the forms of a rule, keeping its shape (the `readme` skill, `.claude/skills/readme/`, TKT-29).\n\nSpecifications:\n- REQ-T01-06: docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md\n- REQ-T01-10: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md\n- REQ-T06-20: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md\n- REQ-T06-21: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md\n- REQ-T01-09: docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md\n- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md\n\nWhat to update:\n- **The rule count:** 60 becomes 62, in the status note, the Mermaid label and the catalog paragraph.\n- **How it works:**\n  - `ConventionRule` gains `forms` (`RuleForm` of `catalog/form.py`: a form's sub-folder `fixtures/<rule>/<form>/` and its culprit) and `cases()`;\n  - `RuleScanner.packaging_files()` and `PACKAGING_FOLDER`;\n  - `CallTarget` of `scanner/call/target.py`, which resolves a call to its dotted name through the imports.\n- **The four test files table:**\n  - `test_broken_fixtures.py` runs every form and checks that a rule with forms keeps its broken files in its form folders;\n  - `scanner/call/test_target.py` sits beside its scanner, as `test_layer_import.py` does.\n- **The rules table:**\n  - the `process-runnable` row: network calls, threads and pools, `to_thread`, `run_in_executor`, `packaging/`, `TelemetryWorker` allowed by path and name, and its 16 form folders;\n  - new rows for `agent-run-path` (`scanner/agent/run_path.py`, `AgentRunPathScanner`, its 6 forms) and `async-sleep` (`scanner/coroutine/sleep.py`, `AsyncSleepScanner`, its 2 forms).\n  Read the fixture files from `tests/convention/fixtures/<rule>/`.\n- **The Structure tree:** `catalog/` now holds `RuleForm` (`form.py`), and the topic folders gain `agent/` (agent-run-path), `call/` (`CallTarget` and its test) and `coroutine/` (async-sleep).\n\nDo not draw or change `.graphify/`, and leave the Code graph section's text alone (TKT-29). Write British English, with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder tests/convention` prints nothing.",
    "interface": "",
    "changes": [],
    "wave": 9
  },
  {
    "id": "K13",
    "title": "Tests of FileLock.wait, the lock wait that holds no thread",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/core/file/lock/test_lock.py"
    ],
    "brief": "Extend `TestFileLock` in `tests/core/file/lock/test_lock.py` with the tests of `FileLock.wait`. This coroutine waits for a lock without a thread. `TicketFinish` and `TicketFixup` will await it instead of `asyncio.to_thread(lock.acquire, ...)` (K24), which the extended `process-runnable` rule refuses.\n\nSpecifications:\n- REQ-T01-10, criterion 2 (no `asyncio.to_thread` anywhere but in the telemetry runnable): docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md\n- REQ-T01-09, criterion 8 (asynchronous code waits with `asyncio.sleep`, never `time.sleep`): docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md\n- D59, \"the `asyncio.to_thread` calls and the thread pools go\": docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md\n\nTests to add. Run each coroutine through `asyncio.run` (the `async-test` rule):\n- `test_wait_takes_a_free_lock`: the instance holds the lock afterwards.\n- `test_wait_returns_at_once_when_the_instance_already_holds_the_lock`.\n- `test_wait_times_out_on_a_path_held_by_another_instance`: `pytest.raises(SELockTimeoutError)` with a timeout of 0.3 s, and the waiter holds nothing afterwards.\n- `test_wait_lets_another_coroutine_free_the_lock`: `asyncio.gather` of `waiter.wait(5.0)` and a coroutine that sleeps 0.2 s, then releases the holder. The waiter ends holding the lock, well within the 5 s. A wait that blocks the event loop would time out instead.\n- `test_a_path_below_a_regular_file_is_refused_by_wait`, with `SELockUnavailableError`.\n\nRelease every lock you take, in a `try`/`finally` as the existing tests do. Keep the existing tests unchanged. Follow AGENT.md's Tests section: one `Test<Subject>` class, no `__init__.py`, no mocks.\n\n`FileLock.wait` is not written yet (K19), so the new tests fail with `AttributeError`. Collection must pass.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/core/file/lock/lock.py`, class `FileLock`, unchanged but for one new coroutine, placed after `release` (async methods come after the sync ones):\n\n```python\nasync def wait(self, timeout_s: float, poll_interval_s: float = 0.05) -> None: ...\n```\n\n`wait` takes the lock as `acquire` does, but sleeps with `asyncio.sleep(poll_interval_s)` between two tries of `try_acquire`, so that other coroutines run while it waits. It returns at once when this instance already holds the lock. It raises `SELockTimeoutError` (`hscaffold.core.file.lock.exception`) when the lock is not taken within `timeout_s` seconds, and `SELockUnavailableError` when the lock file cannot be created or opened. `acquire(timeout_s, poll_interval_s)` is unchanged.",
    "done_when": "`uv run pytest --collect-only -q tests/core/file/lock/test_lock.py` collects with no error, and `uv run ruff check tests/core/file/lock/test_lock.py` passes. `uv run pytest tests/core/file/lock/test_lock.py -n 2 -k wait` fails only because `FileLock.wait` is not written yet.",
    "interface": "Module `src/hscaffold/core/file/lock/lock.py`, class `FileLock`, unchanged but for one new coroutine, placed after `release` (async methods come after the sync ones):\n\n```python\nasync def wait(self, timeout_s: float, poll_interval_s: float = 0.05) -> None: ...\n```\n\n`wait` takes the lock as `acquire` does, but sleeps with `asyncio.sleep(poll_interval_s)` between two tries of `try_acquire`, so that other coroutines run while it waits. It returns at once when this instance already holds the lock. It raises `SELockTimeoutError` (`hscaffold.core.file.lock.exception`) when the lock is not taken within `timeout_s` seconds, and `SELockUnavailableError` when the lock file cannot be created or opened. `acquire(timeout_s, poll_interval_s)` is unchanged.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K14",
    "title": "Tests that pin the steps that must hand no work to a thread, and their stand-in executor",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/core/runnable/executor/stand_in_executor.py",
      "tests/engine/orchestrator/worktree/scratch/empty/test_empty.py",
      "tests/engine/orchestrator/worktree/scratch/unisolated/test_unisolated.py",
      "tests/module/board/release/publish/index/folder/test_folder.py",
      "tests/module/board/release/release/test_plain.py",
      "tests/module/ticket/assignee/assignee/test_claim.py",
      "tests/module/ticket/assignee/assignee/test_other.py"
    ],
    "brief": "Write the tests that pin that six coroutines hand no work to a thread, and the stand-in executor they share. Today each one moves a blocking step to a thread with `asyncio.to_thread`. The extended `process-runnable` rule refuses that even inside a runnable. K21, K22 and K23 will call those steps directly on the event loop.\n\nSpecifications:\n- REQ-T01-10, criterion 2: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md\n- D59, \"the `asyncio.to_thread` calls and the thread pools go\": docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md\n- D47, today's behaviour kept: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n- REQ-T06-23 (the scratch areas): docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md\n- BR-F5-11 (the assignee's questions): docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md\n\nWhat to write:\n1. `StandInExecutor` in `tests/core/runnable/executor/stand_in_executor.py`, exactly as the interface pins it (a helper class gets its own file). Call `super().__init__(max_workers=1)`: a `ThreadPoolExecutor` starts no thread until a task is submitted, and this `submit` submits none.\n2. One test in each file below, named as given. Each test runs one coroutine through `asyncio.run`. That coroutine first calls `executor.install()`, then drives the code with the file's own fixtures and helpers. The test asserts `executor.refused == []`, plus the result the file's other tests already assert. Assert on `refused`, not on an exception, since the code may catch it.\n   - `tests/engine/orchestrator/worktree/scratch/empty/test_empty.py`: `test_the_empty_folder_is_verified_with_no_thread` (prepare, verify, dispose).\n   - `tests/engine/orchestrator/worktree/scratch/unisolated/test_unisolated.py`: `test_the_project_is_digested_with_no_thread` (prepare, verify, dispose).\n   - `tests/module/board/release/publish/index/folder/test_folder.py`: `test_the_published_file_is_read_with_no_thread` (`sha256` of a published file).\n   - `tests/module/board/release/release/test_plain.py`: `test_the_documents_are_written_with_no_thread` (the file's main release case).\n   - `tests/module/ticket/assignee/assignee/test_claim.py`: `test_the_claim_is_confirmed_with_no_thread` (the confirmation answered yes).\n   - `tests/module/ticket/assignee/assignee/test_other.py`: `test_a_ticket_of_someone_else_is_left_with_no_thread` (the question about the holder).\n   Add no other file, and change no existing test.\n3. If a step other than the one the callers move hands work to the default executor (`loop.getaddrinfo` does for a host name), report it as blocked rather than widening the pin.\n\nToday each new test fails because `refused` names the step that `asyncio.to_thread` handed over. Nothing else may fail. Follow AGENT.md's Tests section: no `__init__.py`, no mocks, coroutines through `asyncio.run`.\n\nInterface (the tests and the code meet on it): Test helper `tests/core/runnable/executor/stand_in_executor.py`, imported as `from tests.core.runnable.executor.stand_in_executor import StandInExecutor`:\n\n```python\nParamsT = ParamSpec(\"ParamsT\")\nResultT = TypeVar(\"ResultT\")\n\n\nclass StandInExecutor(ThreadPoolExecutor):  # an executor that runs nothing\n    def __init__(self) -> None: ...  # refused: List[str], empty\n    def install(self) -> None: ...\n    def submit(self, fn: Callable[ParamsT, ResultT], /, *args: ParamsT.args, **kwargs: ParamsT.kwargs) -> Future[ResultT]: ...\n```\n\n`install()` makes it the default executor of the running event loop (`asyncio.get_running_loop().set_default_executor(self)`), which `asyncio.to_thread` and `run_in_executor(None, ...)` use. `submit` appends the `__qualname__` of the call (its `repr` when it has none) to `refused`, then raises `RuntimeError`. It never starts a thread.\n\nThe code under test keeps its public interface: `EmptyFolder(project)` and `UnisolatedFolder(project)` with `prepare()`, `verify()` and `dispose()`; `FolderIndex.sha256(record, version)`; `ReleaseFlow.release()` as `test_plain.py` drives it; `TicketAssignee.ensure(ticket_ids)`.",
    "done_when": "`uv run pytest --collect-only -q` on the seven files of the list collects with no error, and `uv run ruff check` on them passes. `uv run pytest tests/engine/orchestrator/worktree/scratch tests/module/board/release tests/module/ticket/assignee -n 2 -k with_no_thread` fails only on the six new tests, each because `refused` names the step handed to `asyncio.to_thread`.",
    "interface": "Test helper `tests/core/runnable/executor/stand_in_executor.py`, imported as `from tests.core.runnable.executor.stand_in_executor import StandInExecutor`:\n\n```python\nParamsT = ParamSpec(\"ParamsT\")\nResultT = TypeVar(\"ResultT\")\n\n\nclass StandInExecutor(ThreadPoolExecutor):  # an executor that runs nothing\n    def __init__(self) -> None: ...  # refused: List[str], empty\n    def install(self) -> None: ...\n    def submit(self, fn: Callable[ParamsT, ResultT], /, *args: ParamsT.args, **kwargs: ParamsT.kwargs) -> Future[ResultT]: ...\n```\n\n`install()` makes it the default executor of the running event loop (`asyncio.get_running_loop().set_default_executor(self)`), which `asyncio.to_thread` and `run_in_executor(None, ...)` use. `submit` appends the `__qualname__` of the call (its `repr` when it has none) to `refused`, then raises `RuntimeError`. It never starts a thread.\n\nThe code under test keeps its public interface: `EmptyFolder(project)` and `UnisolatedFolder(project)` with `prepare()`, `verify()` and `dispose()`; `FolderIndex.sha256(record, version)`; `ReleaseFlow.release()` as `test_plain.py` drives it; `TicketAssignee.ensure(ticket_ids)`.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K15",
    "title": "Tests of the webhook sink sending through HttpExchange",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/notify/sink/webhook/test_webhook.py"
    ],
    "brief": "Extend `TestWebhookSink` in `tests/engine/orchestrator/notify/sink/webhook/test_webhook.py` for the sink that sends through the engine's one HTTP exchange instead of `urlopen` in a thread (K20).\n\nSpecifications:\n- REQ-T01-10, criteria 1, 2 and 4 (one `HttpExchange` sends every HTTP request of the engine): docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md\n- REQ-T06-25, criterion 2 (the webhook sink): docs/specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md\n- REQ-T08-03 (no credential in a log or an error): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nTests to add, with the file's `StandInServer` and helpers:\n- `test_a_redirect_is_not_followed_and_is_a_failed_sink`, parametrized over 301, 302, 307 and 308 (the stand-in sends no `Location`): `SENotifySinkFailedError`, `len(server.posted) == 1`, and `_assert_nothing_holds_the_address` at `DEBUG`.\n- `test_an_address_with_no_host_is_a_failed_sink` with `f\"http:///hook?token={TOKEN}\"`: `SENotifySinkFailedError`, and nothing holds the address.\n\nKeep every existing test unchanged: they pin the behaviour the change keeps, the `DEBUG` log test included. All of the file's tests pass today and must still pass after K20: they are the regression net of the change.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/engine/orchestrator/notify/sink/webhook/webhook.py`, class `WebhookSink(NotifySink)`, its constructor `(config, store=None, timeout_s=OrchestratorNotifyConfig.TIMEOUT_S, logger=None)` and `ALLOWED_SCHEMES` unchanged:\n\n```python\nasync def deliver(self, notification: Notification) -> None: ...\n```\n\n`deliver` posts `notification.to_json()`, encoded in UTF-8, with the header `Content-Type: application/json`, through one `HttpExchange` (`hscaffold.core.http.exchange.exchange`). The exchange is built by `HttpExchangeFactory(\"post\", address, {\"Content-Type\": \"application/json\"}, body, self.timeout_s, trust_env=True)` (`hscaffold.core.http.exchange.factory.factory`) and awaited with `execute()`. A redirect is not followed. `deliver` raises `SENotifySinkFailedError` (`hscaffold.engine.orchestrator.notify.exception`) when the keyring gives no address, the scheme is neither `http` nor `https`, the request is refused (`SEInvalidHttpRequestException`), the exchange gets no answer (`SEHttpUnreachable`: nothing listens, or the server is slower than `timeout_s`), or the answer's status is 300 or more. The error's cause names no address, and no cause that may quote it is kept. It logs neither the address nor its token, at any level.",
    "done_when": "`uv run pytest --collect-only -q tests/engine/orchestrator/notify/sink/webhook/test_webhook.py` collects with no error, `uv run ruff check tests/engine/orchestrator/notify/sink/webhook/test_webhook.py` passes, and `uv run pytest tests/engine/orchestrator/notify/sink/webhook/test_webhook.py -n 2` passes on the current code.",
    "interface": "Module `src/hscaffold/engine/orchestrator/notify/sink/webhook/webhook.py`, class `WebhookSink(NotifySink)`, its constructor `(config, store=None, timeout_s=OrchestratorNotifyConfig.TIMEOUT_S, logger=None)` and `ALLOWED_SCHEMES` unchanged:\n\n```python\nasync def deliver(self, notification: Notification) -> None: ...\n```\n\n`deliver` posts `notification.to_json()`, encoded in UTF-8, with the header `Content-Type: application/json`, through one `HttpExchange` (`hscaffold.core.http.exchange.exchange`). The exchange is built by `HttpExchangeFactory(\"post\", address, {\"Content-Type\": \"application/json\"}, body, self.timeout_s, trust_env=True)` (`hscaffold.core.http.exchange.factory.factory`) and awaited with `execute()`. A redirect is not followed. `deliver` raises `SENotifySinkFailedError` (`hscaffold.engine.orchestrator.notify.exception`) when the keyring gives no address, the scheme is neither `http` nor `https`, the request is refused (`SEInvalidHttpRequestException`), the exchange gets no answer (`SEHttpUnreachable`: nothing listens, or the server is slower than `timeout_s`), or the answer's status is 300 or more. The error's cause names no address, and no cause that may quote it is kept. It logs neither the address nor its token, at any level.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K16",
    "title": "Tests of TicketStatus finding the common Git folder as a coroutine",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/progress/status/test_status.py"
    ],
    "brief": "Update `TestTicketStatus` in `tests/module/ticket/progress/status/test_status.py`. `TicketStatus` will stop running Git in a `ThreadPoolExecutor` with an event loop of its own: it will await Git, so `record_stop` and `sources` become coroutines (K23).\n\nSpecifications:\n- REQ-T01-10, criterion 2 (no thread pool but the telemetry runnable's thread): docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md\n- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md\n- UC-F5-10 (the report and the hand stop): docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md\n\nWhat to change:\n- Every direct call of `flow.record_stop(...)` becomes `asyncio.run(flow.record_stop(...))`, and every direct call of `flow.sources(...)` becomes `asyncio.run(flow.sources(...))`, inside `pytest.raises` too. Assert the same results.\n- Add `test_record_stop_and_sources_are_coroutines` (`inspect.iscoroutinefunction`).\n- Leave the tests that go through `status()` unchanged.\n\nToday the changed tests fail, because `asyncio.run` refuses what the synchronous methods return. Collection must pass.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/progress/status/status.py`, class `TicketStatus(TicketFlow)`, its constructor and `status(...)` unchanged. Two public methods become coroutines:\n\n```python\nasync def record_stop(self, ticket_id: str, reason: Optional[str]) -> None: ...\nasync def sources(self, refs: Optional[List[str]]) -> List[JournalProgressSource]: ...\n```\n\nBoth find the common Git folder by awaiting `GitProcess().call([\"rev-parse\", \"--git-common-dir\"], root)`, with no thread and no event loop of their own. Their results, refusals and exceptions are those of today (`SETicketIdInvalid`, `SETicketProgressNoJournal`, `SEJournalError`, `SEGitError`, `SETicketConfigRefused`, `SETicketModuleOff`).",
    "done_when": "`uv run pytest --collect-only -q tests/module/ticket/progress/status/test_status.py` collects with no error, and `uv run ruff check tests/module/ticket/progress/status/test_status.py` passes. `uv run pytest tests/module/ticket/progress/status/test_status.py -n 2` fails only on the tests that await `record_stop` or `sources`.",
    "interface": "Module `src/hscaffold/module/ticket/progress/status/status.py`, class `TicketStatus(TicketFlow)`, its constructor and `status(...)` unchanged. Two public methods become coroutines:\n\n```python\nasync def record_stop(self, ticket_id: str, reason: Optional[str]) -> None: ...\nasync def sources(self, refs: Optional[List[str]]) -> List[JournalProgressSource]: ...\n```\n\nBoth find the common Git folder by awaiting `GitProcess().call([\"rev-parse\", \"--git-common-dir\"], root)`, with no thread and no event loop of their own. Their results, refusals and exceptions are those of today (`SETicketIdInvalid`, `SETicketProgressNoJournal`, `SEJournalError`, `SEGitError`, `SETicketConfigRefused`, `SETicketModuleOff`).",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K17",
    "title": "Tests of PackagingProcess and PackageDownload, the runnables of core/packaging the installer runs",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/core/packaging/process/test_process.py",
      "tests/core/packaging/process/factory/test_factory.py",
      "tests/core/packaging/download/test_download.py",
      "tests/core/packaging/download/factory/test_factory.py"
    ],
    "brief": "Write the tests of the two runnables of `src/hscaffold/core/packaging/` that the engine's wheel installer will run (K25, K26), and of their factories:\n- `PackagingProcess` is the child process of a packaging step, with its two outputs kept apart. `RegistryListing` is rebased on it, so the logic is written once (AGENT.md, generic base classes).\n- `PackageDownload` downloads one file.\n\nSpecifications:\n- REQ-T01-10, criteria 1, 2, 3 and 11 (a process or a network call only inside an `AsyncRunnable` built by its factory; the programs of `packaging/` started by a runnable): docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md\n- D36 (runnables and generic base classes): docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md\n- REQ-T13-11, criterion 2 (the install downloads the wheel, then installs it): docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md\n\nFiles and cases:\n- `tests/core/packaging/process/test_process.py` (`TestPackagingProcess`). The arguments are kept as given. The two outputs of a `sys.executable -c ...` that prints to each stream are kept apart. A non-zero exit code is kept and raises nothing. Output that is not UTF-8 is decoded with replacement characters. A program that does not exist makes `execute()` raise `OSError`. A process bounded by `asyncio.wait_for(process.execute(), 0.5)` that sleeps longer ends in `TimeoutError` and is killed (its `process.returncode` is set). `close()` before `initialize()` is safe. A process that has not run holds `output == \"\"`, `error_output == \"\"` and `exit_code is None`.\n- `tests/core/packaging/process/factory/test_factory.py` (`TestPackagingProcessFactory`): `create()` returns a `PackagingProcess` with the arguments, not run, and a new instance on each call.\n- `tests/core/packaging/download/test_download.py` (`TestPackageDownload`), with `StandInServer` of `tests/packaging/marketplace/wheel/stand_in_server.py`. The file is written whole to the path, and `written_b` is its size. An address the server does not serve raises `urllib.error.HTTPError`. An address where nothing listens raises `urllib.error.URLError`. `close()` before `initialize()` is safe. Nothing is written before `run()`.\n- `tests/core/packaging/download/factory/test_factory.py` (`TestPackageDownloadFactory`): `create()` returns a new `PackageDownload` holding the four values.\n\nUse `sys.executable` for every program, so the tests run on Windows, macOS and Linux. Run coroutines through `asyncio.run`. One `Test<Subject>` class per file, no `__init__.py`, no mocks. The tests of `tests/core/packaging/listing/` stay as they are, and must still pass after K25.\n\nThe modules do not exist yet: the only collection errors you may report are the imports of `hscaffold.core.packaging.process` and `hscaffold.core.packaging.download`.\n\nInterface (the tests and the code meet on it): Modules of `src/hscaffold/core/packaging/`. Each imports only the standard library and `hscaffold.core.runnable`, since the bundle carries them beside the installer, which runs before the engine is installed.\n\n`process/process.py` and `process/factory/factory.py`:\n\n```python\nclass PackagingProcess(AsyncRunnable):  # the child process of a packaging step, its two outputs kept apart\n    def __init__(self, arguments: List[str], logger: Optional[Logger] = None) -> None: ...\n    # arguments (List[str]), output (str, \"\"), error_output (str, \"\"), exit_code (Optional[int], None),\n    # process (Optional[asyncio.subprocess.Process], None)\n    async def initialize(self) -> None: ...  # acquires nothing\n    async def run(self) -> None: ...         # starts the program on the argument list, no shell; OSError when it cannot start\n    async def close(self) -> None: ...       # kills a process still running and waits for it; safe before initialize\n\n\nclass PackagingProcessFactory(RunnableFactory[PackagingProcess]):\n    def __init__(self, arguments: List[str], logger: Optional[Logger] = None) -> None: ...\n    def create(self) -> PackagingProcess: ...\n```\n\n`listing/listing.py`: `class RegistryListing(PackagingProcess)`. Its constructor `(interpreter: Path, script: Path, logger: Optional[Logger] = None)` and its attributes `interpreter`, `script`, `arguments`, `output`, `error_output`, `exit_code` and `process` are unchanged, and so is `RegistryListingFactory`.\n\n`download/download.py` and `download/factory/factory.py`:\n\n```python\nclass PackageDownload(AsyncRunnable):  # the one download of a file from a web address into a path\n    def __init__(self, url: str, path: Path, timeout_s: float, chunk_size_b: int, logger: Optional[Logger] = None) -> None: ...\n    # url, path, timeout_s, chunk_size_b, written_b (int, 0 until run ends), response (None until initialize opens it)\n    async def initialize(self) -> None: ...  # opens the answer: urllib.request.urlopen(url, timeout=timeout_s)\n    async def run(self) -> None: ...         # writes the answer to path in chunks of chunk_size_b\n    async def close(self) -> None: ...       # closes the answer if open; safe before initialize\n\n\nclass PackageDownloadFactory(RunnableFactory[PackageDownload]):\n    def __init__(self, url: str, path: Path, timeout_s: float, chunk_size_b: int, logger: Optional[Logger] = None) -> None: ...\n    def create(self) -> PackageDownload: ...\n```\n\n`PackagingProcess.run` keeps a non-zero exit code and raises nothing for it. Its outputs are decoded in UTF-8 with errors replaced, and never logged. `PackageDownload` raises `OSError` when the address cannot be reached (`urllib.error.URLError`), answers a status of 400 or more (`urllib.error.HTTPError`), is too slow, or the file cannot be written. An `http.client.HTTPException` is raised as `OSError(f\"The download of {url} failed.\")` from it. A caller bounds either runnable with `asyncio.wait_for(runnable.execute(), timeout_s)`. Each factory builds a new runnable, not initialised, on every `create()`.",
    "done_when": "`uv run pytest --collect-only -q tests/core/packaging/process tests/core/packaging/download` fails only on the imports of `hscaffold.core.packaging.process` and `hscaffold.core.packaging.download`, which are not written yet, and `uv run ruff check tests/core/packaging/process tests/core/packaging/download` passes.",
    "interface": "Modules of `src/hscaffold/core/packaging/`. Each imports only the standard library and `hscaffold.core.runnable`, since the bundle carries them beside the installer, which runs before the engine is installed.\n\n`process/process.py` and `process/factory/factory.py`:\n\n```python\nclass PackagingProcess(AsyncRunnable):  # the child process of a packaging step, its two outputs kept apart\n    def __init__(self, arguments: List[str], logger: Optional[Logger] = None) -> None: ...\n    # arguments (List[str]), output (str, \"\"), error_output (str, \"\"), exit_code (Optional[int], None),\n    # process (Optional[asyncio.subprocess.Process], None)\n    async def initialize(self) -> None: ...  # acquires nothing\n    async def run(self) -> None: ...         # starts the program on the argument list, no shell; OSError when it cannot start\n    async def close(self) -> None: ...       # kills a process still running and waits for it; safe before initialize\n\n\nclass PackagingProcessFactory(RunnableFactory[PackagingProcess]):\n    def __init__(self, arguments: List[str], logger: Optional[Logger] = None) -> None: ...\n    def create(self) -> PackagingProcess: ...\n```\n\n`listing/listing.py`: `class RegistryListing(PackagingProcess)`. Its constructor `(interpreter: Path, script: Path, logger: Optional[Logger] = None)` and its attributes `interpreter`, `script`, `arguments`, `output`, `error_output`, `exit_code` and `process` are unchanged, and so is `RegistryListingFactory`.\n\n`download/download.py` and `download/factory/factory.py`:\n\n```python\nclass PackageDownload(AsyncRunnable):  # the one download of a file from a web address into a path\n    def __init__(self, url: str, path: Path, timeout_s: float, chunk_size_b: int, logger: Optional[Logger] = None) -> None: ...\n    # url, path, timeout_s, chunk_size_b, written_b (int, 0 until run ends), response (None until initialize opens it)\n    async def initialize(self) -> None: ...  # opens the answer: urllib.request.urlopen(url, timeout=timeout_s)\n    async def run(self) -> None: ...         # writes the answer to path in chunks of chunk_size_b\n    async def close(self) -> None: ...       # closes the answer if open; safe before initialize\n\n\nclass PackageDownloadFactory(RunnableFactory[PackageDownload]):\n    def __init__(self, url: str, path: Path, timeout_s: float, chunk_size_b: int, logger: Optional[Logger] = None) -> None: ...\n    def create(self) -> PackageDownload: ...\n```\n\n`PackagingProcess.run` keeps a non-zero exit code and raises nothing for it. Its outputs are decoded in UTF-8 with errors replaced, and never logged. `PackageDownload` raises `OSError` when the address cannot be reached (`urllib.error.URLError`), answers a status of 400 or more (`urllib.error.HTTPError`), is too slow, or the file cannot be written. An `http.client.HTTPException` is raised as `OSError(f\"The download of {url} failed.\")` from it. A caller bounds either runnable with `asyncio.wait_for(runnable.execute(), timeout_s)`. Each factory builds a new runnable, not initialised, on every `create()`.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K18",
    "title": "Tests of the wheel installer carrying the engine files it runs, and of the bundle",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/marketplace/wheel/conftest.py",
      "tests/packaging/marketplace/wheel/test_wheel.py",
      "tests/packaging/marketplace/test_build.py"
    ],
    "brief": "Update the tests of the wheel installer and of the marketplace bundle. The installer will run its download and its install command as runnables of `core/packaging/` (K25). The bundle will carry the few engine files they need beside the script (K26), since the script runs before the engine is installed.\n\nSpecifications:\n- REQ-T01-10, criteria 1, 3, 11 and 12 (`packaging/` read as `src/` is; its programs started by a runnable; outputs, messages and exit codes as today): docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md\n- REQ-T10-09 (the bundle): docs/specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md\n- REQ-T13-11, criterion 2 (download, SHA-256 check, then `uv tool install` or `pipx install`): docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nWhat to change:\n- `tests/packaging/marketplace/wheel/conftest.py`: the `script` fixture copies `wheel.py` and, as the bundle builder does, each file of `MarketplacePlugin.ENGINE_FILES` from `src/hscaffold/<file>` to `<copy folder>/hscaffold/<file>`. Read the constant by loading `packaging/marketplaces/plugin.py` by path, as `tests/packaging/marketplace/test_plugin.py` does. Every other fixture stays.\n- `tests/packaging/marketplace/wheel/test_wheel.py`:\n  - replace `test_the_script_imports_only_the_standard_library` with `test_the_script_and_the_engine_files_it_carries_import_only_the_standard_library_and_one_another`. For `wheel.py` and each carried file, every import is of the standard library, of `__future__`, or of a module `hscaffold....` whose file is among the carried ones;\n  - add `test_the_script_installs_with_no_engine_installed`, marked `NOT_WINDOWS`. It runs `[sys.executable, \"-S\", str(script)]` (no site packages, so only the carried copies are found) with `uv` among the stand-in installers, and expects exit code 0 and the stdout of the existing program test;\n  - keep every other test as it is: the exit codes, the lines written and the errors (`URLError`, `OSError`, `FileNotFoundError`) do not change.\n- `tests/packaging/marketplace/test_build.py`:\n  - `TREE` gains `hscaffold/skills/hscaffold-install/scripts/hscaffold/<file>` for each file of `ENGINE_FILES` as the interface lists them;\n  - add `test_the_bundle_carries_the_engine_files_of_the_repository_unchanged`: each copied file has the bytes of `src/hscaffold/<file>`.\n\nThe carried files and `ENGINE_FILES` do not exist yet. Collection must pass, and the new and changed tests fail only on them. Coroutines run through `asyncio.run`; no mocks.\n\nInterface (the tests and the code meet on it): `packaging/marketplaces/plugin.py`, class `MarketplacePlugin`: two new constants, the rest unchanged.\n\n```python\nENGINE_FOLDER: ClassVar[str] = \"hscaffold\"\nENGINE_FILES: ClassVar[Tuple[str, ...]] = (\n    \"__init__.py\",\n    \"core/__init__.py\",\n    \"core/packaging/__init__.py\",\n    \"core/packaging/download/__init__.py\",\n    \"core/packaging/download/download.py\",\n    \"core/packaging/download/factory/__init__.py\",\n    \"core/packaging/download/factory/factory.py\",\n    \"core/packaging/process/__init__.py\",\n    \"core/packaging/process/factory/__init__.py\",\n    \"core/packaging/process/factory/factory.py\",\n    \"core/packaging/process/process.py\",\n    \"core/runnable/__init__.py\",\n    \"core/runnable/asynchronous.py\",\n    \"core/runnable/base.py\",\n    \"core/runnable/factory/__init__.py\",\n    \"core/runnable/factory/factory.py\",\n    \"core/runnable/synchronous.py\",\n)\n```\n\n`write()` copies each file of `ENGINE_FILES`, byte for byte, from the folder of the imported `hscaffold` package (`src/hscaffold/` in the repository) to `skills/hscaffold-install/scripts/hscaffold/<file>`, beside `wheel.py` and `wheel.json`. A missing one raises `FileNotFoundError` before the earlier build is removed, as a missing script does.\n\n`packaging/marketplaces/wheel.py`, class `WheelInstall`: its constants, its constructor, `installer()`, `digest(path)`, `download(folder)`, `install()` and `main()`, its exit codes (0, 1, 2, 3) and every line it writes are unchanged. `download` runs one `PackageDownload` built by `PackageDownloadFactory(settings[\"url\"], path, self.TIMEOUT_S, self.CHUNK_SIZE_B)` through `asyncio.run`, and raises what it raises. The install command runs as one `PackagingProcess` built by `PackagingProcessFactory(command)`, bounded by `asyncio.wait_for(..., self.TIMEOUT_S)`. Its exit code is -1 when it cannot start or runs past that bound. Its `output`, then its `error_output`, are written to the standard output as they are, line ends as `subprocess.run(text=True)` gave them. The script imports only the standard library and the modules of `ENGINE_FILES`, so it runs from the bundle with no engine installed (`python -S`).",
    "done_when": "`uv run pytest --collect-only -q tests/packaging/marketplace/wheel tests/packaging/marketplace/test_build.py` collects with no error, and `uv run ruff check tests/packaging/marketplace/wheel tests/packaging/marketplace/test_build.py` passes. The new and changed tests fail only because `MarketplacePlugin.ENGINE_FILES` and the carried files are not written yet.",
    "interface": "`packaging/marketplaces/plugin.py`, class `MarketplacePlugin`: two new constants, the rest unchanged.\n\n```python\nENGINE_FOLDER: ClassVar[str] = \"hscaffold\"\nENGINE_FILES: ClassVar[Tuple[str, ...]] = (\n    \"__init__.py\",\n    \"core/__init__.py\",\n    \"core/packaging/__init__.py\",\n    \"core/packaging/download/__init__.py\",\n    \"core/packaging/download/download.py\",\n    \"core/packaging/download/factory/__init__.py\",\n    \"core/packaging/download/factory/factory.py\",\n    \"core/packaging/process/__init__.py\",\n    \"core/packaging/process/factory/__init__.py\",\n    \"core/packaging/process/factory/factory.py\",\n    \"core/packaging/process/process.py\",\n    \"core/runnable/__init__.py\",\n    \"core/runnable/asynchronous.py\",\n    \"core/runnable/base.py\",\n    \"core/runnable/factory/__init__.py\",\n    \"core/runnable/factory/factory.py\",\n    \"core/runnable/synchronous.py\",\n)\n```\n\n`write()` copies each file of `ENGINE_FILES`, byte for byte, from the folder of the imported `hscaffold` package (`src/hscaffold/` in the repository) to `skills/hscaffold-install/scripts/hscaffold/<file>`, beside `wheel.py` and `wheel.json`. A missing one raises `FileNotFoundError` before the earlier build is removed, as a missing script does.\n\n`packaging/marketplaces/wheel.py`, class `WheelInstall`: its constants, its constructor, `installer()`, `digest(path)`, `download(folder)`, `install()` and `main()`, its exit codes (0, 1, 2, 3) and every line it writes are unchanged. `download` runs one `PackageDownload` built by `PackageDownloadFactory(settings[\"url\"], path, self.TIMEOUT_S, self.CHUNK_SIZE_B)` through `asyncio.run`, and raises what it raises. The install command runs as one `PackagingProcess` built by `PackagingProcessFactory(command)`, bounded by `asyncio.wait_for(..., self.TIMEOUT_S)`. Its exit code is -1 when it cannot start or runs past that bound. Its `output`, then its `error_output`, are written to the standard output as they are, line ends as `subprocess.run(text=True)` gave them. The script imports only the standard library and the modules of `ENGINE_FILES`, so it runs from the bundle with no engine installed (`python -S`).",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K19",
    "title": "FileLock.wait, the lock wait of core that holds no thread",
    "agent": "implementer",
    "depends_on": [
      "K13"
    ],
    "files": [
      "src/hscaffold/core/file/lock/lock.py"
    ],
    "brief": "Add `FileLock.wait` to `src/hscaffold/core/file/lock/lock.py`: the asynchronous form of `acquire`. The finish flows (K24) await it instead of moving `acquire` to a thread. It lives in `core`, the lowest layer that needs it, as a method of the lock's one class (AGENT.md, one class per entity).\n\nSpecifications:\n- REQ-T01-10, criterion 2: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md\n- REQ-T01-09, criterion 8 (no `time.sleep` in an `async def`: the new `async-sleep` rule of K10): docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md\n- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md\n\nConstraints:\n- Write the deadline check and the timeout error once, in a private helper that `acquire` and `wait` share (similar logic written once). It logs at `ERROR` before raising, with the message `acquire` raises today.\n- Use `asyncio.sleep`, never `time.sleep`, in `wait`. Leave `acquire` behaving exactly as today.\n- Write a Google docstring with `Args:` and `Raises:`. Log at `DEBUG` and `INFO` as `acquire` and `try_acquire` do. Keep the banners, and put async methods after the sync ones.\n\nThe tests are in `tests/core/file/lock/test_lock.py` (K13).\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/core/file/lock/lock.py`, class `FileLock`, unchanged but for one new coroutine, placed after `release` (async methods come after the sync ones):\n\n```python\nasync def wait(self, timeout_s: float, poll_interval_s: float = 0.05) -> None: ...\n```\n\n`wait` takes the lock as `acquire` does, but sleeps with `asyncio.sleep(poll_interval_s)` between two tries of `try_acquire`, so that other coroutines run while it waits. It returns at once when this instance already holds the lock. It raises `SELockTimeoutError` (`hscaffold.core.file.lock.exception`) when the lock is not taken within `timeout_s` seconds, and `SELockUnavailableError` when the lock file cannot be created or opened. `acquire(timeout_s, poll_interval_s)` is unchanged.",
    "done_when": "`uv run pytest tests/core/file/lock -n 2` passes. `uv run ruff check src/hscaffold/core/file/lock/lock.py` and `uv run ruff format --check src/hscaffold/core/file/lock/lock.py` pass. `uv run pytest tests/convention/test_repository_conventions.py -n 2 -k \"not process-runnable\"` passes.",
    "interface": "Module `src/hscaffold/core/file/lock/lock.py`, class `FileLock`, unchanged but for one new coroutine, placed after `release` (async methods come after the sync ones):\n\n```python\nasync def wait(self, timeout_s: float, poll_interval_s: float = 0.05) -> None: ...\n```\n\n`wait` takes the lock as `acquire` does, but sleeps with `asyncio.sleep(poll_interval_s)` between two tries of `try_acquire`, so that other coroutines run while it waits. It returns at once when this instance already holds the lock. It raises `SELockTimeoutError` (`hscaffold.core.file.lock.exception`) when the lock is not taken within `timeout_s` seconds, and `SELockUnavailableError` when the lock file cannot be created or opened. `acquire(timeout_s, poll_interval_s)` is unchanged.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K20",
    "title": "WebhookSink sends through HttpExchange, with no urlopen and no thread",
    "agent": "implementer",
    "depends_on": [
      "K15"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/notify/sink/webhook/webhook.py"
    ],
    "brief": "Move `WebhookSink` in `src/hscaffold/engine/orchestrator/notify/sink/webhook/webhook.py` off `urllib.request.urlopen` run through `asyncio.to_thread`, onto the engine's one HTTP exchange. This removes two breaches of the extended rule: webhook.py:90 (urlopen outside an `AsyncRunnable`) and webhook.py:116 (`asyncio.to_thread`). `HttpExchange` is already an `AsyncRunnable` of `core`, built by its factory, so no new runnable is written.\n\nSpecifications:\n- REQ-T01-10, criteria 1, 2 and 4: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md\n- REQ-T06-25, criterion 2: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md\n- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n- D59 and D47: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nWhat to do:\n- `_post` becomes `async def _post(self, address: str, body: bytes) -> None`, after `_failure` under the Internal banner. It builds the exchange with the factory, awaits `execute()`, logs the status at `DEBUG` (never the address), and raises `self._failure(...)` for a status of 300 or more, logged at `ERROR` first.\n- `deliver` awaits `_post`. It maps `SEHttpUnreachable` and `SEInvalidHttpRequestException` to `self._failure(type(error).__name__)` `from None`, as it maps `OSError` today. `trust_env=True` keeps the proxy settings of the environment that `urlopen` read (D47).\n- Remove the imports of `asyncio`, `HTTPException`, `Request` and `urlopen`, and update the docstrings (`Raises:`, and `Notes:` on the redirect).\n\nThe tests are in `tests/engine/orchestrator/notify/sink/webhook/test_webhook.py` (K15).\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/engine/orchestrator/notify/sink/webhook/webhook.py`, class `WebhookSink(NotifySink)`, its constructor `(config, store=None, timeout_s=OrchestratorNotifyConfig.TIMEOUT_S, logger=None)` and `ALLOWED_SCHEMES` unchanged:\n\n```python\nasync def deliver(self, notification: Notification) -> None: ...\n```\n\n`deliver` posts `notification.to_json()`, encoded in UTF-8, with the header `Content-Type: application/json`, through one `HttpExchange` (`hscaffold.core.http.exchange.exchange`). The exchange is built by `HttpExchangeFactory(\"post\", address, {\"Content-Type\": \"application/json\"}, body, self.timeout_s, trust_env=True)` (`hscaffold.core.http.exchange.factory.factory`) and awaited with `execute()`. A redirect is not followed. `deliver` raises `SENotifySinkFailedError` (`hscaffold.engine.orchestrator.notify.exception`) when the keyring gives no address, the scheme is neither `http` nor `https`, the request is refused (`SEInvalidHttpRequestException`), the exchange gets no answer (`SEHttpUnreachable`: nothing listens, or the server is slower than `timeout_s`), or the answer's status is 300 or more. The error's cause names no address, and no cause that may quote it is kept. It logs neither the address nor its token, at any level.",
    "done_when": "`uv run pytest tests/engine/orchestrator/notify -n 2` passes. `git grep -nE \"to_thread|urlopen\" -- src/hscaffold/engine/orchestrator/notify/sink/webhook/webhook.py` prints nothing. `uv run ruff check src/hscaffold/engine/orchestrator/notify/sink/webhook/webhook.py` and `uv run pytest tests/convention/test_repository_conventions.py -n 2 -k \"not process-runnable\"` pass.",
    "interface": "Module `src/hscaffold/engine/orchestrator/notify/sink/webhook/webhook.py`, class `WebhookSink(NotifySink)`, its constructor `(config, store=None, timeout_s=OrchestratorNotifyConfig.TIMEOUT_S, logger=None)` and `ALLOWED_SCHEMES` unchanged:\n\n```python\nasync def deliver(self, notification: Notification) -> None: ...\n```\n\n`deliver` posts `notification.to_json()`, encoded in UTF-8, with the header `Content-Type: application/json`, through one `HttpExchange` (`hscaffold.core.http.exchange.exchange`). The exchange is built by `HttpExchangeFactory(\"post\", address, {\"Content-Type\": \"application/json\"}, body, self.timeout_s, trust_env=True)` (`hscaffold.core.http.exchange.factory.factory`) and awaited with `execute()`. A redirect is not followed. `deliver` raises `SENotifySinkFailedError` (`hscaffold.engine.orchestrator.notify.exception`) when the keyring gives no address, the scheme is neither `http` nor `https`, the request is refused (`SEInvalidHttpRequestException`), the exchange gets no answer (`SEHttpUnreachable`: nothing listens, or the server is slower than `timeout_s`), or the answer's status is 300 or more. The error's cause names no address, and no cause that may quote it is kept. It logs neither the address nor its token, at any level.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K21",
    "title": "EmptyFolder and UnisolatedFolder read their folders on the event loop, with no thread",
    "agent": "implementer",
    "depends_on": [
      "K14"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py",
      "src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py"
    ],
    "brief": "Remove the two `asyncio.to_thread` calls of the scratch areas, which the extended `process-runnable` rule refuses everywhere but in `TelemetryWorker`, even in a runnable: empty.py:153 and unisolated.py:58.\n\nSpecifications:\n- REQ-T01-10, criterion 2: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md\n- D59, \"the `asyncio.to_thread` calls and the thread pools go\": docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md\n- REQ-T06-23 (the areas of a read-only call): docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nWhat to do. These are reads of the local disk, not network, process or thread work, so no runnable is needed. The step runs directly on the event loop:\n- `src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py`: `verify` calls `self._written(self.area.root)` directly. Remove `import asyncio`, now unused.\n- `src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py`: `_snapshot` becomes a sync helper, `def _snapshot(self) -> List[FileDigest]`, calling `self.digest.snapshot()`. `prepare` and `verify` call it without `await`. Remove `import asyncio`. Its docstring says the project is digested on the event loop, no longer off it.\n- Keep every result, refusal, exception and log message as it is. Keep the banners and the order (sync helpers before async ones).\n\nThe pins are `test_the_empty_folder_is_verified_with_no_thread` and `test_the_project_is_digested_with_no_thread` (K14). The rest of `tests/engine/orchestrator/worktree/scratch/` must still pass.\n\n**Interface.** Module `src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py`, class `EmptyFolder(ScratchSpace)`, its constructor `(project, folder=None, logger=None)` and its public coroutines unchanged:\n\n```python\nasync def prepare(self) -> ScratchArea: ...\nasync def verify(self) -> None: ...\nasync def dispose(self) -> None: ...\n```\n\n`verify` calls the sync helper `self._written(self.area.root) -> List[str]` directly, with no thread. Module `src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py`, class `UnisolatedFolder(ScratchSpace)`, its constructor `(project, folder=None, logger=None)`, `prepare`, `verify` and `dispose` unchanged; its helper becomes sync, `def _snapshot(self) -> List[FileDigest]`, under the sync helpers. No exception is added or removed.",
    "done_when": "`uv run pytest tests/engine/orchestrator/worktree/scratch -n 2` passes, the two pins of K14 included. `git grep -n \"to_thread\" -- src/hscaffold/engine/orchestrator/worktree/scratch` prints nothing. `uv run ruff check` on the two files and `uv run pytest tests/convention/test_repository_conventions.py -n 2 -k \"not process-runnable\"` pass.",
    "interface": "Module `src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py`, class `EmptyFolder(ScratchSpace)`, its constructor `(project, folder=None, logger=None)` and its public coroutines unchanged:\n\n```python\nasync def prepare(self) -> ScratchArea: ...\nasync def verify(self) -> None: ...\nasync def dispose(self) -> None: ...\n```\n\n`verify` calls the sync helper `self._written(self.area.root) -> List[str]` directly, with no thread. Module `src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py`, class `UnisolatedFolder(ScratchSpace)`, its constructor `(project, folder=None, logger=None)`, `prepare`, `verify` and `dispose` unchanged; its helper becomes sync, `def _snapshot(self) -> List[FileDigest]`, under the sync helpers. No exception is added or removed.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K22",
    "title": "FolderIndex and ReleaseFlow read and write their files on the event loop, with no thread",
    "agent": "implementer",
    "depends_on": [
      "K14"
    ],
    "files": [
      "src/hscaffold/module/board/release/publish/index/folder/folder.py",
      "src/hscaffold/module/board/release/release.py"
    ],
    "brief": "Remove the three `asyncio.to_thread` calls of the release flow, which the extended `process-runnable` rule refuses: folder.py:102 and :105, and release.py:514.\n\nSpecifications:\n- REQ-T01-10, criterion 2: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md\n- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nWhat to do. These are local file reads and writes, so no runnable is needed. They run directly on the event loop:\n- `src/hscaffold/module/board/release/publish/index/folder/folder.py`: in `FolderIndex.sha256`, call `published.is_file()` and `ArtefactChecksums().record(record.name, [published], folder)` directly. Remove `import asyncio` if nothing else uses it. Replace the `Notes:` bullet \"The file is read off the event loop.\" with one saying the one published file is read on the event loop.\n- `src/hscaffold/module/board/release/release.py`: `written = documents.write(record, folder, definition, tickets)`, called directly. `asyncio` stays imported, for `get_running_loop` and `sleep`.\n- Keep every result, line written, exception and log message as it is.\n\nThe pins are `test_the_published_file_is_read_with_no_thread` and `test_the_documents_are_written_with_no_thread` (K14). The rest of `tests/module/board/release/` must still pass. `src/hscaffold/module/board/` is not held by another ticket below `release/`. Its README is held by T9.37, and K28 updates it.\n\n**Interface.** Module `src/hscaffold/module/board/release/publish/index/folder/folder.py`, class `FolderIndex(ArtefactIndex)`, its constructor `(root, logger=None)`, `handles(publish_to) -> bool` and this coroutine unchanged:\n\n```python\nasync def sha256(self, record: ReleaseArtefactRecord, version: str) -> Optional[str]: ...\n```\n\nIt reads the one published file on the event loop, with no thread. Module `src/hscaffold/module/board/release/release.py`, class `ReleaseFlow(BoardFlow)`: its public methods and `async def _write(self, config, adapter, version, last_tag, head, definition) -> List[str]` keep their signatures, and `_write` calls `documents.write(record, folder, definition, tickets)` directly. No exception is added or removed.",
    "done_when": "`uv run pytest tests/module/board/release -n 2` passes, the two pins of K14 included. `git grep -n \"to_thread\" -- src/hscaffold/module/board/release` prints nothing. `uv run ruff check` on the two files and `uv run pytest tests/convention/test_repository_conventions.py -n 2 -k \"not process-runnable\"` pass.",
    "interface": "Module `src/hscaffold/module/board/release/publish/index/folder/folder.py`, class `FolderIndex(ArtefactIndex)`, its constructor `(root, logger=None)`, `handles(publish_to) -> bool` and this coroutine unchanged:\n\n```python\nasync def sha256(self, record: ReleaseArtefactRecord, version: str) -> Optional[str]: ...\n```\n\nIt reads the one published file on the event loop, with no thread. Module `src/hscaffold/module/board/release/release.py`, class `ReleaseFlow(BoardFlow)`: its public methods and `async def _write(self, config, adapter, version, last_tag, head, definition) -> List[str]` keep their signatures, and `_write` calls `documents.write(record, folder, definition, tickets)` directly. No exception is added or removed.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K23",
    "title": "TicketAssignee asks on the event loop, and TicketStatus awaits Git with no thread pool",
    "agent": "implementer",
    "depends_on": [
      "K14",
      "K16"
    ],
    "files": [
      "src/hscaffold/module/ticket/assignee/assignee.py",
      "src/hscaffold/module/ticket/progress/status/status.py"
    ],
    "brief": "Remove the thread work of two ticket flows, which the extended `process-runnable` rule refuses: assignee.py:392 and :394 (`asyncio.to_thread` around the two questions asked to the person), and status.py:123 (a `ThreadPoolExecutor` that runs Git in an event loop of its own).\n\nSpecifications:\n- REQ-T01-10, criterion 2: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md\n- D59, \"the `asyncio.to_thread` calls and the thread pools go\": docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md\n- BR-F5-11 and D44 (the assignee): docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md\n- UC-F5-10 (the status): docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nWhat to do:\n- `src/hscaffold/module/ticket/assignee/assignee.py`: `_settle` calls `self._leave(held)` and, when there are free tickets, `self._confirm(list(free), me, team)` directly. The questions are asked on the event loop, as every other `ConfirmPrompt` of `module/` and `engine/` is (`ReleaseFlow`, `Upgrade`, `Uninstall`...). `ensure` runs before the work it guards starts (group run, group planning, plan), so nothing waits on the answer. Update the class `Notes:` (\"the questions are asked in a thread\") and the `_settle` `Notes:` bullet to say so. Remove `import asyncio` if only `Lock` is left (it is imported from `asyncio` by name).\n- `src/hscaffold/module/ticket/progress/status/status.py`: `_common_folder` becomes `async def _common_folder(self) -> Path`, awaiting `GitProcess().call([\"rev-parse\", \"--git-common-dir\"], self.root)`. `record_stop` and `sources` become coroutines that await it, and `status()` awaits them. Remove the `ThreadPoolExecutor` import and its `Notes:` bullet. Place the async methods after the sync ones of each banner.\n- Keep every line written, exit code, exception and log message as it is.\n\nThe only importers of `record_stop` and `sources` are this file and `tests/module/ticket/progress/status/test_status.py` (K16). `command/ticket/ticket.py` calls `status()` only. The pins are `test_the_claim_is_confirmed_with_no_thread` and `test_a_ticket_of_someone_else_is_left_with_no_thread` (K14). K28 updates `src/hscaffold/module/ticket/README.md`.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/module/ticket/progress/status/status.py`, class `TicketStatus(TicketFlow)`, its constructor and `status(...)` unchanged. Two public methods become coroutines:\n\n```python\nasync def record_stop(self, ticket_id: str, reason: Optional[str]) -> None: ...\nasync def sources(self, refs: Optional[List[str]]) -> List[JournalProgressSource]: ...\n```\n\nBoth find the common Git folder by awaiting `GitProcess().call([\"rev-parse\", \"--git-common-dir\"], root)`, with no thread and no event loop of their own. Their results, refusals and exceptions are those of today (`SETicketIdInvalid`, `SETicketProgressNoJournal`, `SEJournalError`, `SEGitError`, `SETicketConfigRefused`, `SETicketModuleOff`).",
    "done_when": "`uv run pytest tests/module/ticket/assignee tests/module/ticket/progress tests/module/ticket/group tests/command/ticket -n 2` passes. `git grep -nE \"to_thread|ThreadPoolExecutor\" -- src/hscaffold/module/ticket/assignee src/hscaffold/module/ticket/progress` prints nothing. `uv run ruff check` on the two files and `uv run pytest tests/convention/test_repository_conventions.py -n 2 -k \"not process-runnable\"` pass.",
    "interface": "Module `src/hscaffold/module/ticket/progress/status/status.py`, class `TicketStatus(TicketFlow)`, its constructor and `status(...)` unchanged. Two public methods become coroutines:\n\n```python\nasync def record_stop(self, ticket_id: str, reason: Optional[str]) -> None: ...\nasync def sources(self, refs: Optional[List[str]]) -> List[JournalProgressSource]: ...\n```\n\nBoth find the common Git folder by awaiting `GitProcess().call([\"rev-parse\", \"--git-common-dir\"], root)`, with no thread and no event loop of their own. Their results, refusals and exceptions are those of today (`SETicketIdInvalid`, `SETicketProgressNoJournal`, `SEJournalError`, `SEGitError`, `SETicketConfigRefused`, `SETicketModuleOff`).",
    "changes": [
      "hscaffold.module.ticket.progress.status.status.TicketStatus.record_stop",
      "hscaffold.module.ticket.progress.status.status.TicketStatus.sources"
    ],
    "wave": 2
  },
  {
    "id": "K24",
    "title": "TicketFinish and TicketFixup await the finish lock with FileLock.wait",
    "agent": "implementer",
    "depends_on": [
      "K13",
      "K19"
    ],
    "files": [
      "src/hscaffold/module/ticket/finish/finish.py",
      "src/hscaffold/module/ticket/finish/fixup/fixup.py"
    ],
    "brief": "Replace the two waits for the finish lock that run in a thread, which the extended `process-runnable` rule refuses even in these `AsyncRunnable`s: finish.py:205 and fixup.py:287.\n\nSpecifications:\n- REQ-T01-10, criterion 2: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md\n- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md\n- UC-F5-13 (the fix-up of a finished ticket): docs/specs/02-functional/f05-tickets/use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nWhat to do:\n- `src/hscaffold/module/ticket/finish/finish.py`: in `_take_lock`, replace `await asyncio.to_thread(self.lock.acquire, self.LOCK_TIMEOUT_S)` with `await self.lock.wait(self.LOCK_TIMEOUT_S)`.\n- `src/hscaffold/module/ticket/finish/fixup/fixup.py`: in `_take_lock`, `await self.lock.wait(TicketFinish.LOCK_TIMEOUT_S)`.\n- `FileLock.wait(timeout_s, poll_interval_s=0.05)` is written by K19 in `src/hscaffold/core/file/lock/lock.py`. It raises `SELockTimeoutError` and `SELockUnavailableError` as `acquire` does, so the `Raises:` sections stay.\n- The docstrings say \"in a thread\": write \"without blocking the event loop\". Remove `import asyncio` from each file if nothing else uses it.\n\nThe tests of `tests/module/ticket/finish/` must still pass, and the lock's own tests are K13's.\n\n**Interface.** Module `src/hscaffold/module/ticket/finish/finish.py`, class `TicketFinish(AsyncRunnable)`, and module `src/hscaffold/module/ticket/finish/fixup/fixup.py`, class `TicketFixup(AsyncRunnable)`: their constructors, `initialize`, `run`, `close` and results unchanged. Each keeps `async def _take_lock(self) -> None`, which now awaits `self.lock.wait(timeout_s)` (K19's `FileLock.wait(self, timeout_s: float, poll_interval_s: float = 0.05) -> None`, raising `SELockTimeoutError` and `SELockUnavailableError` as `acquire` does) with `TicketFinish.LOCK_TIMEOUT_S`, and no thread.",
    "done_when": "`uv run pytest tests/module/ticket/finish tests/core/file/lock -n 2` passes. `git grep -n \"to_thread\" -- src/hscaffold/module/ticket/finish` prints nothing. `uv run ruff check` on the two files and `uv run pytest tests/convention/test_repository_conventions.py -n 2 -k \"not process-runnable\"` pass.",
    "interface": "Module `src/hscaffold/module/ticket/finish/finish.py`, class `TicketFinish(AsyncRunnable)`, and module `src/hscaffold/module/ticket/finish/fixup/fixup.py`, class `TicketFixup(AsyncRunnable)`: their constructors, `initialize`, `run`, `close` and results unchanged. Each keeps `async def _take_lock(self) -> None`, which now awaits `self.lock.wait(timeout_s)` (K19's `FileLock.wait(self, timeout_s: float, poll_interval_s: float = 0.05) -> None`, raising `SELockTimeoutError` and `SELockUnavailableError` as `acquire` does) with `TicketFinish.LOCK_TIMEOUT_S`, and no thread.",
    "changes": [],
    "wave": 3
  },
  {
    "id": "K25",
    "title": "PackagingProcess, PackageDownload and their factories in core/packaging; RegistryListing on PackagingProcess",
    "agent": "implementer",
    "depends_on": [
      "K17"
    ],
    "files": [
      "src/hscaffold/core/packaging/process/__init__.py",
      "src/hscaffold/core/packaging/process/process.py",
      "src/hscaffold/core/packaging/process/factory/__init__.py",
      "src/hscaffold/core/packaging/process/factory/factory.py",
      "src/hscaffold/core/packaging/download/__init__.py",
      "src/hscaffold/core/packaging/download/download.py",
      "src/hscaffold/core/packaging/download/factory/__init__.py",
      "src/hscaffold/core/packaging/download/factory/factory.py",
      "src/hscaffold/core/packaging/listing/listing.py"
    ],
    "brief": "Write the two runnables that the wheel installer of `packaging/marketplaces/` will run (K26), in `src/hscaffold/core/packaging/`. That folder's README already says \"the other packaging runnables come with the tickets that need them\", beside `RegistryListing`.\n\nSpecifications:\n- REQ-T01-10, criteria 1, 2, 3 and 11: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md\n- D36 (runnables, factories, generic base classes): docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md\n- REQ-T13-11, criterion 2: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nWhat to do:\n1. Write `PackagingProcess` from the lifecycle of today's `RegistryListing` (`create_subprocess_exec` on the argument list with two pipes, `communicate`, decode with `errors=\"replace\"`, keep the exit code, kill in `close`), generalised to any argument list. Then rebase `RegistryListing` (`src/hscaffold/core/packaging/listing/listing.py`) on it, so the logic is written once (AGENT.md, \"Similar logic is written once, in a generic base class\"). `RegistryListing` keeps its constructor, its attributes, its docstring's `Notes:` and its own logger (stored by itself, never handed to `super().__init__`). `RegistryListingFactory` and `packaging/pypi/environment.py` do not change.\n2. Write `PackageDownload`. `initialize` opens the answer with `urllib.request.urlopen(self.url, timeout=self.timeout_s)`, `run` copies it to `path` in chunks of `chunk_size_b` (`shutil.copyfileobj`), and `close` closes the answer. `urllib` is used, not `HttpExchange`, because the installer runs before the engine and httpx are installed: say so in its `Notes:`.\n3. Write the two factories, `RunnableFactory[...]` subclasses in `factory/`. `create()` builds a new runnable and passes no logger.\n4. Write the `__init__.py` files empty. Every module imports only the standard library and `hscaffold.core.runnable`: the bundle carries them (K26), and `tests/packaging/marketplace/wheel/test_wheel.py` checks it (K18).\n5. Follow AGENT.md: Google docstrings on every class and method, the two banners, async after sync, a logger stored by each class, lazy log arguments, `ERROR` before each `raise`, no `Any`, `List`/`Optional` from `typing`.\n\nThe tests are in `tests/core/packaging/process/` and `tests/core/packaging/download/` (K17). `tests/core/packaging/listing/` and `tests/packaging/pypi/` must still pass. Every new folder of `src/` has its mirror in `tests/core/packaging/`.\n\nInterface (the tests and the code meet on it): Modules of `src/hscaffold/core/packaging/`. Each imports only the standard library and `hscaffold.core.runnable`, since the bundle carries them beside the installer, which runs before the engine is installed.\n\n`process/process.py` and `process/factory/factory.py`:\n\n```python\nclass PackagingProcess(AsyncRunnable):  # the child process of a packaging step, its two outputs kept apart\n    def __init__(self, arguments: List[str], logger: Optional[Logger] = None) -> None: ...\n    # arguments (List[str]), output (str, \"\"), error_output (str, \"\"), exit_code (Optional[int], None),\n    # process (Optional[asyncio.subprocess.Process], None)\n    async def initialize(self) -> None: ...  # acquires nothing\n    async def run(self) -> None: ...         # starts the program on the argument list, no shell; OSError when it cannot start\n    async def close(self) -> None: ...       # kills a process still running and waits for it; safe before initialize\n\n\nclass PackagingProcessFactory(RunnableFactory[PackagingProcess]):\n    def __init__(self, arguments: List[str], logger: Optional[Logger] = None) -> None: ...\n    def create(self) -> PackagingProcess: ...\n```\n\n`listing/listing.py`: `class RegistryListing(PackagingProcess)`. Its constructor `(interpreter: Path, script: Path, logger: Optional[Logger] = None)` and its attributes `interpreter`, `script`, `arguments`, `output`, `error_output`, `exit_code` and `process` are unchanged, and so is `RegistryListingFactory`.\n\n`download/download.py` and `download/factory/factory.py`:\n\n```python\nclass PackageDownload(AsyncRunnable):  # the one download of a file from a web address into a path\n    def __init__(self, url: str, path: Path, timeout_s: float, chunk_size_b: int, logger: Optional[Logger] = None) -> None: ...\n    # url, path, timeout_s, chunk_size_b, written_b (int, 0 until run ends), response (None until initialize opens it)\n    async def initialize(self) -> None: ...  # opens the answer: urllib.request.urlopen(url, timeout=timeout_s)\n    async def run(self) -> None: ...         # writes the answer to path in chunks of chunk_size_b\n    async def close(self) -> None: ...       # closes the answer if open; safe before initialize\n\n\nclass PackageDownloadFactory(RunnableFactory[PackageDownload]):\n    def __init__(self, url: str, path: Path, timeout_s: float, chunk_size_b: int, logger: Optional[Logger] = None) -> None: ...\n    def create(self) -> PackageDownload: ...\n```\n\n`PackagingProcess.run` keeps a non-zero exit code and raises nothing for it. Its outputs are decoded in UTF-8 with errors replaced, and never logged. `PackageDownload` raises `OSError` when the address cannot be reached (`urllib.error.URLError`), answers a status of 400 or more (`urllib.error.HTTPError`), is too slow, or the file cannot be written. An `http.client.HTTPException` is raised as `OSError(f\"The download of {url} failed.\")` from it. A caller bounds either runnable with `asyncio.wait_for(runnable.execute(), timeout_s)`. Each factory builds a new runnable, not initialised, on every `create()`.",
    "done_when": "`uv run pytest tests/core/packaging tests/packaging/pypi -n 2` passes. `uv run ruff check src/hscaffold/core/packaging` and `uv run pytest tests/convention/test_repository_conventions.py -n 2 -k \"not process-runnable\"` pass.",
    "interface": "Modules of `src/hscaffold/core/packaging/`. Each imports only the standard library and `hscaffold.core.runnable`, since the bundle carries them beside the installer, which runs before the engine is installed.\n\n`process/process.py` and `process/factory/factory.py`:\n\n```python\nclass PackagingProcess(AsyncRunnable):  # the child process of a packaging step, its two outputs kept apart\n    def __init__(self, arguments: List[str], logger: Optional[Logger] = None) -> None: ...\n    # arguments (List[str]), output (str, \"\"), error_output (str, \"\"), exit_code (Optional[int], None),\n    # process (Optional[asyncio.subprocess.Process], None)\n    async def initialize(self) -> None: ...  # acquires nothing\n    async def run(self) -> None: ...         # starts the program on the argument list, no shell; OSError when it cannot start\n    async def close(self) -> None: ...       # kills a process still running and waits for it; safe before initialize\n\n\nclass PackagingProcessFactory(RunnableFactory[PackagingProcess]):\n    def __init__(self, arguments: List[str], logger: Optional[Logger] = None) -> None: ...\n    def create(self) -> PackagingProcess: ...\n```\n\n`listing/listing.py`: `class RegistryListing(PackagingProcess)`. Its constructor `(interpreter: Path, script: Path, logger: Optional[Logger] = None)` and its attributes `interpreter`, `script`, `arguments`, `output`, `error_output`, `exit_code` and `process` are unchanged, and so is `RegistryListingFactory`.\n\n`download/download.py` and `download/factory/factory.py`:\n\n```python\nclass PackageDownload(AsyncRunnable):  # the one download of a file from a web address into a path\n    def __init__(self, url: str, path: Path, timeout_s: float, chunk_size_b: int, logger: Optional[Logger] = None) -> None: ...\n    # url, path, timeout_s, chunk_size_b, written_b (int, 0 until run ends), response (None until initialize opens it)\n    async def initialize(self) -> None: ...  # opens the answer: urllib.request.urlopen(url, timeout=timeout_s)\n    async def run(self) -> None: ...         # writes the answer to path in chunks of chunk_size_b\n    async def close(self) -> None: ...       # closes the answer if open; safe before initialize\n\n\nclass PackageDownloadFactory(RunnableFactory[PackageDownload]):\n    def __init__(self, url: str, path: Path, timeout_s: float, chunk_size_b: int, logger: Optional[Logger] = None) -> None: ...\n    def create(self) -> PackageDownload: ...\n```\n\n`PackagingProcess.run` keeps a non-zero exit code and raises nothing for it. Its outputs are decoded in UTF-8 with errors replaced, and never logged. `PackageDownload` raises `OSError` when the address cannot be reached (`urllib.error.URLError`), answers a status of 400 or more (`urllib.error.HTTPError`), is too slow, or the file cannot be written. An `http.client.HTTPException` is raised as `OSError(f\"The download of {url} failed.\")` from it. A caller bounds either runnable with `asyncio.wait_for(runnable.execute(), timeout_s)`. Each factory builds a new runnable, not initialised, on every `create()`.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K26",
    "title": "WheelInstall runs its download and its command as runnables, and the bundle carries the engine files they need",
    "agent": "implementer",
    "depends_on": [
      "K18",
      "K25"
    ],
    "files": [
      "packaging/marketplaces/wheel.py",
      "packaging/marketplaces/plugin.py",
      "tests/packaging/marketplace/test_plugin.py"
    ],
    "brief": "Remove the two breaches of `packaging/marketplaces/wheel.py` that the extended rule finds once it reads `packaging/`: wheel.py:107 (`subprocess.run`) and wheel.py:185 (`urllib.request.urlopen`), both in `WheelInstall`, which is no `AsyncRunnable`. Make the bundle carry what the script then imports.\n\nSpecifications:\n- REQ-T01-10, criteria 1, 3, 11 and 12: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md\n- REQ-T10-09 (the bundle): docs/specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md\n- REQ-T13-11, criterion 2: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md\n- D36 and D47: docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nWhat to do:\n- `packaging/marketplaces/wheel.py`:\n  - import `asyncio`, `PackageDownloadFactory` (`hscaffold.core.packaging.download.factory.factory`) and `PackagingProcessFactory` (`hscaffold.core.packaging.process.factory.factory`), written by K25, under the first-party comment. Remove `subprocess`, `urllib.request` and `HTTPException`;\n  - `download` runs the download through `asyncio.run(...execute())`, keeping its log lines and its errors;\n  - `_run_installer` runs `asyncio.run(asyncio.wait_for(process.execute(), self.TIMEOUT_S))`, catching `OSError` and `TimeoutError` as -1 with today's `WARNING`. It writes `output`, then `error_output`, with `\\r\\n` and `\\r` turned into `\\n` as `text=True` did, and returns the exit code;\n  - update the class `Notes:`: the script runs on a machine without the engine, importing only the standard library and the engine files the bundle carries beside it in `hscaffold/`. Keep `if __name__ == \"__main__\"` and `main()`.\n- `packaging/marketplaces/plugin.py`: add `ENGINE_FOLDER` and `ENGINE_FILES` exactly as the interface pins them. In `write()`, read each file from the folder of the imported `hscaffold` package before the earlier build is removed, and add it to `files` at `scripts / ENGINE_FOLDER / <file>`. List both constants under `Attributes:`.\n- Do not change `install.md.template`: the skill still runs `scripts/wheel.py`, and the script's folder is first on `sys.path`, so the carried copies are found.\n\nThe tests are `tests/packaging/marketplace/wheel/` and `tests/packaging/marketplace/test_build.py` (K18). Every other test of `tests/packaging/marketplace/` must still pass.\n\nInterface (the tests and the code meet on it): `packaging/marketplaces/plugin.py`, class `MarketplacePlugin`: two new constants, the rest unchanged.\n\n```python\nENGINE_FOLDER: ClassVar[str] = \"hscaffold\"\nENGINE_FILES: ClassVar[Tuple[str, ...]] = (\n    \"__init__.py\",\n    \"core/__init__.py\",\n    \"core/packaging/__init__.py\",\n    \"core/packaging/download/__init__.py\",\n    \"core/packaging/download/download.py\",\n    \"core/packaging/download/factory/__init__.py\",\n    \"core/packaging/download/factory/factory.py\",\n    \"core/packaging/process/__init__.py\",\n    \"core/packaging/process/factory/__init__.py\",\n    \"core/packaging/process/factory/factory.py\",\n    \"core/packaging/process/process.py\",\n    \"core/runnable/__init__.py\",\n    \"core/runnable/asynchronous.py\",\n    \"core/runnable/base.py\",\n    \"core/runnable/factory/__init__.py\",\n    \"core/runnable/factory/factory.py\",\n    \"core/runnable/synchronous.py\",\n)\n```\n\n`write()` copies each file of `ENGINE_FILES`, byte for byte, from the folder of the imported `hscaffold` package (`src/hscaffold/` in the repository) to `skills/hscaffold-install/scripts/hscaffold/<file>`, beside `wheel.py` and `wheel.json`. A missing one raises `FileNotFoundError` before the earlier build is removed, as a missing script does.\n\n`packaging/marketplaces/wheel.py`, class `WheelInstall`: its constants, its constructor, `installer()`, `digest(path)`, `download(folder)`, `install()` and `main()`, its exit codes (0, 1, 2, 3) and every line it writes are unchanged. `download` runs one `PackageDownload` built by `PackageDownloadFactory(settings[\"url\"], path, self.TIMEOUT_S, self.CHUNK_SIZE_B)` through `asyncio.run`, and raises what it raises. The install command runs as one `PackagingProcess` built by `PackagingProcessFactory(command)`, bounded by `asyncio.wait_for(..., self.TIMEOUT_S)`. Its exit code is -1 when it cannot start or runs past that bound. Its `output`, then its `error_output`, are written to the standard output as they are, line ends as `subprocess.run(text=True)` gave them. The script imports only the standard library and the modules of `ENGINE_FILES`, so it runs from the bundle with no engine installed (`python -S`).",
    "done_when": "`uv run pytest tests/packaging/marketplace -n 2` passes. `git grep -nE \"subprocess\\.|urlopen\" -- packaging/marketplaces/wheel.py` prints nothing. `uv run ruff check packaging/marketplaces/wheel.py packaging/marketplaces/plugin.py` passes.",
    "interface": "`packaging/marketplaces/plugin.py`, class `MarketplacePlugin`: two new constants, the rest unchanged.\n\n```python\nENGINE_FOLDER: ClassVar[str] = \"hscaffold\"\nENGINE_FILES: ClassVar[Tuple[str, ...]] = (\n    \"__init__.py\",\n    \"core/__init__.py\",\n    \"core/packaging/__init__.py\",\n    \"core/packaging/download/__init__.py\",\n    \"core/packaging/download/download.py\",\n    \"core/packaging/download/factory/__init__.py\",\n    \"core/packaging/download/factory/factory.py\",\n    \"core/packaging/process/__init__.py\",\n    \"core/packaging/process/factory/__init__.py\",\n    \"core/packaging/process/factory/factory.py\",\n    \"core/packaging/process/process.py\",\n    \"core/runnable/__init__.py\",\n    \"core/runnable/asynchronous.py\",\n    \"core/runnable/base.py\",\n    \"core/runnable/factory/__init__.py\",\n    \"core/runnable/factory/factory.py\",\n    \"core/runnable/synchronous.py\",\n)\n```\n\n`write()` copies each file of `ENGINE_FILES`, byte for byte, from the folder of the imported `hscaffold` package (`src/hscaffold/` in the repository) to `skills/hscaffold-install/scripts/hscaffold/<file>`, beside `wheel.py` and `wheel.json`. A missing one raises `FileNotFoundError` before the earlier build is removed, as a missing script does.\n\n`packaging/marketplaces/wheel.py`, class `WheelInstall`: its constants, its constructor, `installer()`, `digest(path)`, `download(folder)`, `install()` and `main()`, its exit codes (0, 1, 2, 3) and every line it writes are unchanged. `download` runs one `PackageDownload` built by `PackageDownloadFactory(settings[\"url\"], path, self.TIMEOUT_S, self.CHUNK_SIZE_B)` through `asyncio.run`, and raises what it raises. The install command runs as one `PackagingProcess` built by `PackagingProcessFactory(command)`, bounded by `asyncio.wait_for(..., self.TIMEOUT_S)`. Its exit code is -1 when it cannot start or runs past that bound. Its `output`, then its `error_output`, are written to the standard output as they are, line ends as `subprocess.run(text=True)` gave them. The script imports only the standard library and the modules of `ENGINE_FILES`, so it runs from the bundle with no engine installed (`python -S`).",
    "changes": [],
    "wave": 3,
    "adopted": [
      "tests/packaging/marketplace/test_plugin.py"
    ]
  },
  {
    "id": "K27",
    "title": "Update the READMEs of packaging/marketplaces and core/packaging",
    "agent": "doc-writer",
    "depends_on": [
      "K25",
      "K26"
    ],
    "files": [
      "packaging/marketplaces/README.md",
      "src/hscaffold/core/packaging/README.md"
    ],
    "brief": "Update two READMEs for the code K25 and K26 change, keeping their shape (the `readme` skill, `.claude/skills/readme/`, TKT-29).\n\nSpecifications:\n- REQ-T01-10: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md\n- REQ-T10-09: docs/specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md\n- REQ-T13-11: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md\n\nWhat to update:\n- `packaging/marketplaces/README.md`:\n  - step 4 (\"The installer is copied\"): `wheel.py` goes into `skills/hscaffold-install/scripts/` with `wheel.json` and the engine files of `MarketplacePlugin.ENGINE_FILES`, copied unchanged into `scripts/hscaffold/`;\n  - step 8: the download runs as one `PackageDownload` and the install command as one `PackagingProcess`, each built by its factory;\n  - the line \"`wheel.py` ... needs no environment\": it still needs no installed engine, since it imports only the standard library and the carried files;\n  - the Mermaid diagram and the Structure tree.\n- `src/hscaffold/core/packaging/README.md`:\n  - the header, the status note and the sections: the folder now holds `PackagingProcess` (the generic child process with its two outputs kept apart, which `RegistryListing` extends), `PackageDownload` and their factories;\n  - these modules import only the standard library and `hscaffold.core.runnable`, because the bundle carries them to a machine with no engine;\n  - the Structure tree and the Testing section.\n\nDo not draw or change `.graphify/`, and leave the Code graph section's text alone (TKT-29). Write British English, with no em dash. The container READMEs `packaging/README.md`, `src/hscaffold/core/README.md` and `src/hscaffold/README.md` are left to the run (TKT-29).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder packaging/marketplaces` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/core/packaging` print nothing.",
    "interface": "",
    "changes": [],
    "wave": 4
  },
  {
    "id": "K28",
    "title": "Update the READMEs of engine/orchestrator, module/board and module/ticket",
    "agent": "doc-writer",
    "depends_on": [
      "K20",
      "K21",
      "K22",
      "K23",
      "K24"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/README.md",
      "src/hscaffold/module/board/README.md",
      "src/hscaffold/module/ticket/README.md"
    ],
    "brief": "Update the three READMEs above the files that K20 to K24 change. Each states a fact those tasks make false (TKT-29). `check_plan.py` needs a task that owns them (PlanSharedFiles). `src/hscaffold/module/board/README.md` is also changed by T9.37, which is still open. Edit only the passages below, so that the files merge with its changes.\n\nSpecifications:\n- REQ-T01-10, criterion 2: docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md\n- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md\n- REQ-T06-25: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md\n\nWhat to update:\n- `src/hscaffold/engine/orchestrator/README.md`:\n  - the webhook sink posts through one `HttpExchange`, a redirect not followed, and a status of 300 or more is a failed sink;\n  - `EmptyFolder` and `UnisolatedFolder` (around lines 516 to 563) read and digest on the event loop, with no thread.\n- `src/hscaffold/module/board/README.md`: `FolderIndex` reads the published file, and `ReleaseFlow` writes its documents, on the event loop, with no thread (around lines 760 and 892).\n- `src/hscaffold/module/ticket/README.md`:\n  - line 373 (\"the questions run in one thread\") and line 1587 (\"Only two steps run in a thread, `asyncio.to_thread`: `_leave` and `_confirm`\"): the questions are asked on the event loop, before the work they guard starts;\n  - line 1265 (\"the finish lock, taken in a thread\"): it is awaited with `FileLock.wait`;\n  - the `TicketStatus` section (around line 1436): `record_stop` and `sources` are coroutines that await Git.\n\nDo not draw or change `.graphify/`, and leave the Code graph sections alone (TKT-29). Write British English, with no em dash. Skipped on purpose: `src/hscaffold/module/lifecycle/README.md` (above no file this plan changes) and the container READMEs.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` print nothing.",
    "interface": "",
    "changes": [],
    "wave": 4
  },
  {
    "id": "K29",
    "title": "AGENT.md rows of the process-runnable, agent-run-path and async-sleep rules",
    "agent": "doc-writer",
    "depends_on": [
      "K11"
    ],
    "files": [
      "AGENT.md"
    ],
    "brief": "Write the `AGENT.md` rows of the three convention rules that K11 registers in `tests/convention/catalog/rule_catalog.py`: the extended `process-runnable` rule, `agent-run-path` and `async-sleep` (REQ-T01-06: docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md).\n\nIn `AGENT.md`, edit only the Harness-Scaffold section above the first `---`:\n   - replace the `process-runnable` row of the convention table;\n   - add the `agent-run-path` and `async-sleep` rows after it;\n   - in the paragraph above the table, add after \"Each broken fixture (`*.txt`, copied without it) fails its rule exactly once and names the file.\" the sentence \"A rule with several forms has one fixture folder per form, inside its own fixture folder, each failing the rule once.\" (Name no placeholder path in backticks there: `tests/convention/test_agent_md.py` checks that every backticked `fixtures/...` path exists.)\n   - Write British English, with no em dash.\n\nThe `AGENT.md` rows, word for word:\n\n| `process-runnable` | Lifecycle (REQ-T01-10): a process or a network call (`urlopen`, `http.client`, `httpx`, `asyncio` streams, `socket`) only in an `AsyncRunnable`; a thread, a pool, `to_thread` or `run_in_executor` only in `TelemetryWorker`; in `src/hscaffold/` and `packaging/` | `scanner/lifecycle/process.py` | `fixtures/process-runnable/` |\n| `agent-run-path` | Agent calls (REQ-T06-20, REQ-T06-21): `AgentRunFactory`, `AgentRun` and `AgentRequest` are called only in `engine/`; `module/` names no `AgentTier` or `AgentTool` and holds no `TIER` | `scanner/agent/run_path.py` | `fixtures/agent-run-path/` |\n| `async-sleep` | Lifecycle (REQ-T01-09): no `time.sleep` inside an `async def` of `src/hscaffold/` or `packaging/` | `scanner/coroutine/sleep.py` | `fixtures/async-sleep/` |\n\n`test_agent_md.py` checks that each rule has one row naming its scanner and fixture.",
    "done_when": "`uv run pytest tests/convention -n 2` passes, with no deselect, `tests/convention/test_agent_md.py` included.",
    "interface": "No code interface: three rows of the convention table of AGENT.md and one sentence above it, word for word as the brief gives them.",
    "wave": 8,
    "changes": "Plan change 6: the sentence names no placeholder fixture path, which the AGENT.md path test would read as a real folder."
  },
  {
    "id": "K30",
    "title": "PackageDownload makes its network calls directly, with no thread",
    "agent": "implementer",
    "depends_on": [
      "K25",
      "K17",
      "K27"
    ],
    "files": [
      "src/hscaffold/core/packaging/download/download.py",
      "src/hscaffold/core/packaging/README.md"
    ],
    "brief": "The ticket's process-runnable rule (REQ-T01-10, as K08 extends it) allows a network call only inside an AsyncRunnable, and a thread, `asyncio.to_thread` or `run_in_executor` only in `TelemetryWorker`. K25's `PackageDownload` (`src/hscaffold/core/packaging/download/download.py`) is an AsyncRunnable but still runs its two blocking calls in a thread: `asyncio.to_thread(urllib.request.urlopen, ...)` in `initialize` and `asyncio.to_thread(self._copy, self.response)` in `run`. K08 reported both as breaches, so the convention test fails on the ticket's own code.\n\nChange:\n- In `initialize`, call `urllib.request.urlopen(self.url, timeout=self.timeout_s)` directly; in `run`, call `self._copy(self.response)` directly. The network call stays inside the AsyncRunnable, which the rule allows.\n- Remove the `asyncio` import if nothing else uses it.\n- In the class docstring's `Notes:`, drop the bullet that says the blocking calls run in a thread so that `asyncio.wait_for` bounds it. Say instead that each blocking socket operation is bounded by `timeout_s`. Keep the bullet that says urllib is used rather than httpx, because the installer runs before the engine and httpx are installed.\n- In `src/hscaffold/core/packaging/README.md`, step 5 of how it works says the copy runs \"in a thread, so that the caller's timeout bounds it\": say instead that each read is bounded by the download's timeout. Change nothing else in that README.\n- Keep every log line, the `HTTPException` to `OSError` mapping, the Content-Length check and the partial-file behaviour unchanged.\n\nInterface:\n`PackageDownload` of `src/hscaffold/core/packaging/download/download.py` keeps its constructor, its attributes (`url`, `path`, `timeout_s`, `chunk_size_bytes`, `response`, `written_b`) and its `OSError` contract. `initialize()` calls `urllib.request.urlopen(self.url, timeout=self.timeout_s)` directly and `run()` calls `self._copy(self.response)` directly: no `asyncio.to_thread`, no `run_in_executor`, no thread.",
    "done_when": "`uv run pytest tests/core/packaging/download tests/packaging/marketplace -n 2` passes, `grep -n 'to_thread\\|run_in_executor\\|Thread' src/hscaffold/core/packaging/download/download.py` prints nothing, and the process-runnable scanner reports no breach in `src/hscaffold/core/packaging/download/download.py`.",
    "interface": "`PackageDownload` of `src/hscaffold/core/packaging/download/download.py` keeps its constructor, its attributes (`url`, `path`, `timeout_s`, `chunk_size_bytes`, `response`, `written_b`) and its `OSError` contract. `initialize()` calls `urllib.request.urlopen(self.url, timeout=self.timeout_s)` directly and `run()` calls `self._copy(self.response)` directly: no `asyncio.to_thread`, no `run_in_executor`, no thread.",
    "changes": "Plan change 5 (person's standing approval of plan changes): added so that K08's rule passes on the ticket's own download class.",
    "wave": 5
  }
]
```

</details>
