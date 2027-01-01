# 🎫 T9.28: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A class that does network input and output or starts a process is an `AsyncRunnable`, and only the telemetry runnable starts a thread, in `src/` and `packaging/` ([REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), [D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)).
- No `time.sleep` inside an `async def` ([REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md), criterion 8).
- Only the engine runs an agent, and a module names no tier and no tool ([REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md), [REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md)).
- Each broken fixture fails its rule exactly once and names the file, each form has one, and the development branch passes every rule ([TICKET.md](TICKET.md), criteria 1 to 7).
- Five Python files per folder at most, one class per file, and similar logic written once ([`AGENT.md`](../../../AGENT.md)).
- The wheel installer runs before the engine is installed ([`packaging/marketplaces/wheel.py`](../../../packaging/marketplaces/wheel.py)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the blocking work of the removed threads goes | Run it on the event loop | Threads inside a runnable | A long digest stalls every coroutine of the orchestrator |
| [📜 D2](#d2) | Which calls the thread allowance covers | Only `TelemetryWorker`, by path and name | Threads in any `AsyncRunnable` | The path is written in the scanner |
| [📜 D3](#d3) | How the installer gets runnables before the engine exists | Carry the needed engine files in the plugin bundle | Runnables written in `packaging/` | A new import in one of the carried files must be added to the list, which [`tests/packaging/marketplace/wheel/test_wheel.py:334`](../../../tests/packaging/marketplace/wheel/test_wheel.py#L334) guards |
| [📜 D4](#d4) | How the installer downloads the wheel | `PackageDownload` on `urllib`, with direct blocking calls | `HttpExchange` | A server that sends very slowly is not cut off by an overall limit |
| [📜 D5](#d5) | How the webhook sink sends | Through `HttpExchange` | `urlopen` in a thread | A webhook address that answers a redirect now fails, and the sink says so with its status |
| [📜 D6](#d6) | Where the child-process logic lives | A base class `PackagingProcess`, with `RegistryListing` on it | A second copy | The log lines no longer say "registry listing" |
| [📜 D7](#d7) | How to wait for the finish lock without a thread | A coroutine `FileLock.wait` | `acquire` in a thread | A polling loop on the event loop, with the same 0.05 s interval as `acquire` |
| [📜 D8](#d8) | How `TicketStatus` finds the common Git folder | Await Git, and make the two public methods coroutines | `asyncio.run` | A public API change whose only caller in `src/` is `status()` |
| [📜 D9](#d9) | How a rule with several forms is proved | One fixture folder per form, listed in the catalogue | One rule per form | More catalogue text and fixture files |
| [📜 D10](#d10) | How scanners know what a call names | A shared `CallTarget` that follows imports, for network, thread and sleep calls | Name matching | Two ways of matching now live in the process scanner: process starts keep the name matching they had |
| [📜 D11](#d11) | Which judgement unit and method names the process rule uses | Top-level class for runnable status, method name for `run_in_executor` | Resolve through imports | A possible false positive on an unrelated method of that name |
| [📜 D12](#d12) | What counts as a breach of `agent-run-path` | Simple names for calls, exact names for tier and tool, class-level `TIER` | Resolve with `CallTarget` | An import under another name is not caught by the call check |
| [📜 D13](#d13) | Which function a `time.sleep` belongs to | The nearest enclosing function | Judge the whole `async def` | One way to hide a blocking sleep is left open |
| [📜 D14](#d14) | How `_kind_breaches` reads a line number safely | Narrow each node to `ast.expr` or `ast.stmt` | `getattr` or a type ignore | One guard line |
| [📜 D15](#d15) | Where the new scanner files go | New topic folders, `ProcessScanner` extended in place | Split an existing folder | More small folders |
| [📜 D16](#d16) | How the README describes the form folders | List each rule's form sub-folders by name in the rules table | A per-file list | The files are not named one by one |
| [📜 D17](#d17) | Where the README documents `CallTarget` | In How it works and in the Structure tree | A dedicated subsection | No section of its own |

## <a id="d1"></a>📜 D1: Where the blocking work of the removed threads goes

**Chosen:** Run it on the event loop · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py:47-58`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py#L47-L58), [`src/hscaffold/module/ticket/assignee/assignee.py:392-394`](../../../src/hscaffold/module/ticket/assignee/assignee.py#L392-L394), [`src/hscaffold/module/board/release/publish/index/folder/folder.py:101-104`](../../../src/hscaffold/module/board/release/publish/index/folder/folder.py#L101-L104) · **Source:** plan (the person's approval), K21, K22, K23, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Call it directly on the event loop | No thread, so REQ-T01-10 criterion 2 holds with no exemption. Little code. Other `ConfirmPrompt` calls of the modules already block the loop. | The loop is blocked while it runs, including the digest of a whole project outside Git. |
| Keep `asyncio.to_thread` inside an `AsyncRunnable` | The loop stays free. | Criterion 2 and D59 refuse a thread even inside a runnable. |
| Move the work into a child-process runnable | The loop stays free and no thread is started. | New runnables and a way to return results, for work that is small except the digest (a follow-up). |

**Trade-off:** A long digest stalls every coroutine of the orchestrator. It only happens outside Git (REQ-T06-23).

**Revisit when:** runs outside Git become common, or a project is large enough for the stall to matter.

## <a id="d2"></a>📜 D2: Which calls the thread allowance covers

**Chosen:** Only `TelemetryWorker`, by path and name · **Where:** [`tests/convention/scanner/lifecycle/process.py:48`](../../../tests/convention/scanner/lifecycle/process.py#L48), [`tests/convention/scanner/lifecycle/process.py:101`](../../../tests/convention/scanner/lifecycle/process.py#L101) · **Source:** plan, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Match the class name and its file | A class of the same name elsewhere is refused. It is the one class REQ-T01-10 allows. | Moving or renaming the worker needs a change to the scanner. |
| Allow threads in any `AsyncRunnable` | Matches the rule for processes and network calls. | REQ-T01-10 criterion 2 allows one class only. |
| Keep a list of exempt files | Would have let the 14 calls stay. | The person decided on no exemption. |

**Trade-off:** The path is written in the scanner.

**Revisit when:** a decision allows a second thread owner.

## <a id="d3"></a>📜 D3: How the installer gets runnables before the engine exists

**Chosen:** Carry the needed engine files in the plugin bundle · **Where:** [`packaging/marketplaces/plugin.py:89-108`](../../../packaging/marketplaces/plugin.py#L89-L108), [`packaging/marketplaces/plugin.py:223-241`](../../../packaging/marketplaces/plugin.py#L223-L241), [`packaging/marketplaces/wheel.py:17-18`](../../../packaging/marketplaces/wheel.py#L17-L18) · **Source:** plan, K26, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Copy the standard-library engine files beside the installer | The installer uses the same runnables as the engine, so the rule holds in `packaging/`. A test with `python -S` proves it. | The list in `ENGINE_FILES` is kept by hand and those files must stay standard-library only. The bundle tree grows. |
| Write runnable classes inside `packaging/` | No file list to keep. | The lifecycle and the process logic would be written twice, against D36. |
| Exempt the installer from the rule | Leaves the installer as it was. | The person decided on no exemption. |

**Trade-off:** A new import in one of the carried files must be added to the list, which [`tests/packaging/marketplace/wheel/test_wheel.py:334`](../../../tests/packaging/marketplace/wheel/test_wheel.py#L334) guards.

**Revisit when:** the engine can be assumed installed before the installer runs.

## <a id="d4"></a>📜 D4: How the installer downloads the wheel

**Chosen:** `PackageDownload` on `urllib`, with direct blocking calls · **Where:** [`src/hscaffold/core/packaging/download/download.py:87-101`](../../../src/hscaffold/core/packaging/download/download.py#L87-L101), [`src/hscaffold/core/packaging/download/download.py:103`](../../../src/hscaffold/core/packaging/download/download.py#L103) · **Source:** plan, K25 and K30

| Option | For | Against |
| --- | --- | --- |
| ✅ `urllib` called directly in the runnable | Standard library only. No thread. Each socket operation is bounded by `timeout_s`. | The calls block the loop, and nothing bounds the whole download, only each operation. |
| `HttpExchange` | The engine's one HTTP class. | It needs httpx, absent when the installer runs. |
| Run the copy in a thread under `asyncio.wait_for` | Bounds the whole download, and was the first version of the plan. | A thread is refused by the extended rule (K30). |

**Trade-off:** A server that sends very slowly is not cut off by an overall limit. The installer runs one download and nothing else at that time.

**Revisit when:** an overall limit on the download is wanted.

## <a id="d5"></a>📜 D5: How the webhook sink sends

**Chosen:** Through `HttpExchange` · **Where:** [`src/hscaffold/engine/orchestrator/notify/sink/webhook/webhook.py:78-100`](../../../src/hscaffold/engine/orchestrator/notify/sink/webhook/webhook.py#L78-L100) · **Source:** plan, K20, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ `HttpExchange` with `trust_env=True` | Already a runnable, so no new class. It keeps the environment proxy behaviour of `urlopen` (D47) and never logs the address. | A redirect is now a failed delivery, where `urlopen` followed it. |
| Keep `urlopen` in a new runnable run in a thread | Keeps the redirect behaviour. | A thread is refused, and it would duplicate `HttpExchange`. |

**Trade-off:** A webhook address that answers a redirect now fails, and the sink says so with its status.

**Revisit when:** an operator needs a redirecting webhook address.

## <a id="d6"></a>📜 D6: Where the child-process logic lives

**Chosen:** A base class `PackagingProcess`, with `RegistryListing` on it · **Where:** [`src/hscaffold/core/packaging/process/process.py:57-80`](../../../src/hscaffold/core/packaging/process/process.py#L57-L80), [`src/hscaffold/core/packaging/listing/listing.py:12`](../../../src/hscaffold/core/packaging/listing/listing.py#L12) · **Source:** plan, K25

| Option | For | Against |
| --- | --- | --- |
| ✅ Pull the lifecycle out of `RegistryListing` | Written once (D36). `RegistryListing`'s API is unchanged. | An existing class changes, and its log messages are now generic. |
| A second copy for the installer | Leaves `RegistryListing` untouched. | Duplicated start, capture and kill code. |

**Trade-off:** The log lines no longer say "registry listing".

**Revisit when:** the two need different lifecycles.

## <a id="d7"></a>📜 D7: How to wait for the finish lock without a thread

**Chosen:** A coroutine `FileLock.wait` · **Where:** [`src/hscaffold/core/file/lock/lock.py:190-205`](../../../src/hscaffold/core/file/lock/lock.py#L190-L205) · **Source:** plan, K19

| Option | For | Against |
| --- | --- | --- |
| ✅ A coroutine on the lock class | Uses `asyncio.sleep`. One class per entity, in the lowest layer that needs it. The deadline check is shared with `acquire` ([`src/hscaffold/core/file/lock/lock.py:112-127`](../../../src/hscaffold/core/file/lock/lock.py#L112-L127)). | Two waiting methods to keep in step. |
| A lock runnable | Would follow the runnable lifecycle. | The wait starts no process and no network call, so no rule asks for one. |
| Keep `acquire` in `to_thread` | No new method. | A thread is refused. |
| Call `acquire` directly in the coroutine | No new method. | `time.sleep` would block the loop for up to the lock timeout. |

**Trade-off:** A polling loop on the event loop, with the same 0.05 s interval as `acquire`.

**Revisit when:** the other callers of `acquire` become coroutines.

## <a id="d8"></a>📜 D8: How `TicketStatus` finds the common Git folder

**Chosen:** Await Git, and make the two public methods coroutines · **Where:** [`src/hscaffold/module/ticket/progress/status/status.py:172-183`](../../../src/hscaffold/module/ticket/progress/status/status.py#L172-L183), [`src/hscaffold/module/ticket/progress/status/status.py:189`](../../../src/hscaffold/module/ticket/progress/status/status.py#L189), [`src/hscaffold/module/ticket/progress/status/status.py:212`](../../../src/hscaffold/module/ticket/progress/status/status.py#L212) · **Source:** plan, K23

| Option | For | Against |
| --- | --- | --- |
| ✅ Await `GitProcess` | No thread pool and no nested event loop. | `record_stop` and `sources` change their signature. |
| Keep them synchronous with `asyncio.run` | Same public API. | `asyncio.run` fails inside a running loop, which `status()` is, and that is why the pool existed. |

**Trade-off:** A public API change whose only caller in `src/` is `status()`.

**Revisit when:** a synchronous caller appears.

## <a id="d9"></a>📜 D9: How a rule with several forms is proved

**Chosen:** One fixture folder per form, listed in the catalogue · **Where:** [`tests/convention/catalog/form/form.py:6-11`](../../../tests/convention/catalog/form/form.py#L6-L11), [`tests/convention/catalog/rule.py:27-30`](../../../tests/convention/catalog/rule.py#L27-L30), [`tests/convention/test_broken_fixtures.py:16-37`](../../../tests/convention/test_broken_fixtures.py#L16-L37) · **Source:** plan, K07

| Option | For | Against |
| --- | --- | --- |
| ✅ `RuleForm` and `fixtures/<rule>/<form>/` | Each form fails on its own with its own culprit, and a test keeps folders and forms in step. | A new class, a longer catalogue and many small fixture files (16 forms for one rule). |
| One fixture tree for all forms | Fewer files. | A fixture must fail its rule exactly once, so one tree cannot prove each form. |
| One rule per form | No change to the model. | Many rows in the rules table of [`AGENT.md`](../../../AGENT.md) for one requirement. |

**Trade-off:** More catalogue text and fixture files.

**Revisit when:** never expected: a rule with one form keeps the old shape.

## <a id="d10"></a>📜 D10: How scanners know what a call names

**Chosen:** A shared `CallTarget` that follows imports, for network, thread and sleep calls · **Where:** [`tests/convention/scanner/call/target.py:7-29`](../../../tests/convention/scanner/call/target.py#L7-L29), [`tests/convention/scanner/lifecycle/process.py:58-75`](../../../tests/convention/scanner/lifecycle/process.py#L58-L75) · **Source:** plan; process calls kept: read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Resolve through the module's imports | Catches every import form and alias. Written once for two scanners. | Only imports bind a name: an object passed around or a relative import resolves to nothing. |
| Match attribute names only | Simpler. | Misses `from time import sleep` and aliases. |

**Trade-off:** Two ways of matching now live in the process scanner: process starts keep the name matching they had. Why they were not moved to `CallTarget` is not recorded: an open point.

**Revisit when:** a call is found to escape through an indirection.

## <a id="d11"></a>📜 D11: Which judgement unit and method names the process rule uses

**Chosen:** Top-level class for runnable status, method name for `run_in_executor` · **Where:** [`tests/convention/scanner/lifecycle/process.py:71-75`](../../../tests/convention/scanner/lifecycle/process.py#L71-L75), [`tests/convention/scanner/lifecycle/process.py:98-101`](../../../tests/convention/scanner/lifecycle/process.py#L98-L101) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Per top-level statement, `run_in_executor` on any receiver | Same unit as the process check already used. An event loop is rarely an imported name, so the method name is the reliable signal. | A method of the same name on another object is also refused. |
| Resolve `run_in_executor` through imports | No false positive. | It is called on a loop object that no import binds, so it would be missed. |

**Trade-off:** A possible false positive on an unrelated method of that name.

**Revisit when:** such a method appears.

## <a id="d12"></a>📜 D12: What counts as a breach of `agent-run-path`

**Chosen:** Simple names for calls, exact names for tier and tool, class-level `TIER` · **Where:** [`tests/convention/scanner/agent/run_path.py:22-31`](../../../tests/convention/scanner/agent/run_path.py#L22-L31), [`tests/convention/scanner/agent/run_path.py:42-71`](../../../tests/convention/scanner/agent/run_path.py#L42-L71) · **Source:** plan, K09, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Match simple names | Attribute reads such as `AgentRun.STATUS_KEY` and annotations are not calls. Reported once per file and name. | An alias of an imported class escapes the call check. |
| Resolve calls with `CallTarget` | Would catch aliases. | Not chosen in the plan. The reason is not recorded: an open point. |

**Trade-off:** An import under another name is not caught by the call check.

**Revisit when:** an alias of one of these classes appears.

## <a id="d13"></a>📜 D13: Which function a `time.sleep` belongs to

**Chosen:** The nearest enclosing function · **Where:** [`tests/convention/scanner/coroutine/sleep.py:19-26`](../../../tests/convention/scanner/coroutine/sleep.py#L19-L26) · **Source:** plan, K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Do not enter nested functions | A sync function or lambda nested in a coroutine may be what a thread runs, so it is not judged. | A nested sync function called directly on the loop escapes. |
| Judge everything inside the `async def` | No escape. | Refuses code that does not run on the loop. |

**Trade-off:** One way to hide a blocking sleep is left open.

**Revisit when:** such a case is found in the code.

## <a id="d14"></a>📜 D14: How `_kind_breaches` reads a line number safely

**Chosen:** Narrow each node to `ast.expr` or `ast.stmt` · **Where:** [`tests/convention/scanner/agent/run_path.py:44-47`](../../../tests/convention/scanner/agent/run_path.py#L44-L47) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ One `isinstance` guard | Typed with no suppression, and every node that names a kind is an expression or a statement. | One extra line. |
| `getattr(node, "lineno")` | Shorter. | Loses the type check. |
| A `type: ignore[attr-defined]` comment | No extra branch. | A suppression. |
| `_named` returns name and line pairs | No guard at the call site. | Changes the helper's shape for one line. |

**Trade-off:** One guard line.

**Revisit when:** the helper is reshaped for another reason.

## <a id="d15"></a>📜 D15: Where the new scanner files go

**Chosen:** New topic folders, `ProcessScanner` extended in place · **Where:** [`tests/convention/scanner/agent/run_path.py`](../../../tests/convention/scanner/agent/run_path.py), [`tests/convention/scanner/coroutine/sleep.py`](../../../tests/convention/scanner/coroutine/sleep.py), [`tests/convention/scanner/call/target.py`](../../../tests/convention/scanner/call/target.py) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `scanner/agent/`, `scanner/coroutine/`, `scanner/call/` | The lifecycle folder and the base folder were at or near five files. No rename, no importer change. | Three folders with one scanner or helper each. |
| Split the lifecycle folder and put the scanners there | Fewer folders. | Renames and importer changes. |
| Put `CallTarget` in `base/` | Beside the scanner base. | `base/` would reach six files. |

**Trade-off:** More small folders.

**Revisit when:** the folders gain more scanners.

## <a id="d16"></a>📜 D16: How the README describes the form folders

**Chosen:** List each rule's form sub-folders by name in the rules table · **Where:** [`tests/convention/README.md:194-196`](../../../tests/convention/README.md#L194-L196) · **Source:** K12, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Name the sub-folders | A shorter row. | Not every file is named. |
| A per-file list, as other rows have | Names every file. | A very long row for 16 forms. |

**Trade-off:** The files are not named one by one.

**Revisit when:** the README is generated.

## <a id="d17"></a>📜 D17: Where the README documents `CallTarget`

**Chosen:** In How it works and in the Structure tree · **Where:** [`tests/convention/README.md:119-122`](../../../tests/convention/README.md#L119-L122) · **Source:** K12, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ A paragraph and a tree line | Keeps the shape of the readme skill. | Less visible than a section. |
| A dedicated subsection | Easy to find. | Departs from the shape for one paragraph. |
| The Structure tree only | Shortest. | Does not say how it works. |

**Trade-off:** No section of its own.

**Revisit when:** the helper grows.

## 🧐 Assumptions behind the choices

- Threads are removed, not wrapped, with no exemption beyond `TelemetryWorker`, as the person decided in the approved plan: supports [D1](#d1) and [D2](#d2).
- The bundle carries the standard-library engine files: supports [D3](#d3).
- `PackageDownload` uses `urllib` because httpx is absent before the install: supports [D4](#d4).
- A status of 300 or more fails the webhook, with `trust_env=True`: supports [D5](#d5).
- `TicketStatus.record_stop` and `sources` have no caller in `src/` but `status()`: supports [D8](#d8).
- A `TIER` constant is a class-level assignment, and names are matched exactly: supports [D12](#d12).
- The rule names come from the proposed requirements: supports [D12](#d12) and [D13](#d13).
