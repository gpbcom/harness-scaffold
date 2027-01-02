🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › ⚙️ [Technical](README.md) › 📜 D59 One path for every one-off agent call

# 📜 D59 One path for every one-off agent call

**Status:** ✅ decided by the owner on 2026-12-29

## 🗺️ Context

Outside the waves of a ticket, the engine asks the coding agent for one answer in 14 classes of `src/hscaffold/module/`:
`DrawingAgent`, `MockupGeneration`, `GenerationAgents`, `EfficiencyReportWriting`, `TicketIntegration`, `TicketAgent`,
`ContradictionAgent`, `DuplicateAgent`, `HeadlessDataModelAgent`, `HeadlessProposalAgent`, `PersonaAgent`,
`ScenarioCompilerAgent`, `TriageAgent` and `ConventionInference`. The way they call it is sound: the code drives the
steps, the agent fills one, with read-only tools and a structured answer the engine checks before it writes anything,
as Anthropic's [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) advises.
The flaws are around the call:

- **The agent kind is borrowed or skipped.** The kind sets the tier, the tools and, since T5.20, the AI tool of a run
  ([REQ-T06-16](../../03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md)).
  The screen drawing runs as a `ticket-writer`, the mock-ups as a `frontend-implementer`, the specification pages as a
  `doc-writer` and a `reviewer`. Eight classes skip the kinds and write a `TIER` of their own, which neither the person
  nor a workflow pack can route ([D43](d43-workflows-as-provider-neutral-data.md)), and which the reports book under no
  kind.
- **The same call is written 14 times.** Each class builds its request, creates the run, catches its errors (three
  list them one by one, the others catch their base), checks the status and reads the answer its own way. Three write a
  retry loop by hand (`PersonaAgent`, `TriageAgent`, and the reviewer of the ticket flow above `TicketAgent`); the
  others never retry. The tools differ from class to class.
- **No call takes a credit share, writes a journal or records its cost.** The credit check of
  [REQ-T06-09](../../03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)
  exists (T5.14) but no run of the engine takes it yet, so many one-off agents at once (one per screen in a large
  adoption) are not held, and their tokens are missing from the efficiency report.
- **The write check comes after the fact.** `DrawingAgent` and `ConventionInference` record the whole project before
  and after the run and refuse a change. The others trust the tools they pass.
- **Several classes run something without being a runnable** ([D36](d36-runnables-and-generic-base-classes.md)). The
  HTTP client of the adapters and the clients of the ten Git hosts and project tools on it, `ScreenLinks`, the probe of
  `QaDoctor` and `PackageIndex` do network input and output; `ToolEnvironment` and `PluginCheck` start a process;
  `Telemetry`, `PlainRepository` and `OwnRepositoryGuard` start a thread; nine board, ticket and adoption classes move
  blocking calls to a thread with `asyncio.to_thread`, among them the HTTP probe of `RunningApplication`. The HTTP client
  waits between two retries with `time.sleep`. The `process-runnable` rule of `AGENT.md` looks only for processes, and only
  in `src/hscaffold/` and `tests/`, so `packaging/` is never read.

## ⚖️ Options

| Question | Option | Trade-off |
|---|---|---|
| The kinds | **One kind per role, each with its tier, tools and routing entry; no `TIER` in a module** | The person and the packs route every role, and the reports are exact. About ten new kinds, each with its catalogue entry and the tests of T5.20's routing |
| | A few generic kinds (`drafter`, `judge`, `analyst`) | Fewer kinds, still routable, but two roles that need different models share one again |
| | Kinds as data in `conf/` only | A kind is added with no code change, but the enum's checks at type time are lost |
| | Keep the borrowed kinds and only remove the `TIER`s | Smallest change, but the wrong routing stays |
| The 14 copies | **A generic one-shot call in the engine, plus a convention test that fails an agent run built outside the engine** | One place for every guarantee, and a typed answer rather than a dictionary. A refactor of 14 classes of merged tickets |
| | A base class in `module/` | No engine change, but the engine still has no one path, so the credit, journal and costs stay apart |
| | The convention test alone | Stops a new copy at once, but breaks the 14 classes until they move |
| Credit, journal, costs | **In the one-shot call** | Every one-off agent is held, reported and costed |
| | In `AgentRun` itself | Covers the waves too, at the risk of counting their agents twice once the ticket flow takes its own share |
| | In each AI tool adapter | Six adapters to change, and the reports still lack the job |
| The write check | **A throwaway worktree for every read-only call, its check a diff of that worktree** | Prevents rather than detects, and costs less than two walks of the project. One worktree per call, removed after it |
| | The snapshot, moved into the one-shot call | Every read-only call gets it, but still after the fact |
| | Trust the tools | Nothing to add, but a tool that ignores its allowed tools writes unseen |
| The errors and retries | **Decorators built on `ParamSpec`, in a utility folder of `core`, that map the errors and retry, the policy in `conf/app.yaml`** | Written once for the agent calls and the HTTP client, the typed signature kept. Every class that catches by hand changes |
| | A retry and a mapping in each base class (`OneShotAgent`, `HttpClient`) | Two copies of the same logic, against `AGENT.md`'s generic base classes |
| Classes that run something | **Extend the rule to network input and output, threads and `packaging/`, then fix what it finds** | The largest change: every Git host and project-tool adapter becomes asynchronous, with its callers |
| | Extend it to network and processes only | About half the work, but two event loops per Git call stay |
| | Narrow the written rule to processes | No work, but the blocking waits stay and nothing guards the next copy |
| The HTTP transport | **httpx's asynchronous client, in the exchange** | Truly asynchronous: no request blocks the event loop. One new dependency, under the BSD 3-Clause licence ([httpx](https://www.python-httpx.org/)) |
| | The standard library's `http.client`, in the exchange's `run` | No new dependency, but the event loop is held for one request at a time, within its timeout |
| | `asyncio` streams, with HTTP written by hand | No dependency and no blocking, but the engine would write and test its own HTTP and TLS handling |

## 🔑 Choice

**Every one-off agent call goes through one generic call of the engine, `OneShotAgent[AnswerT]`, on a kind of its own,
with its credit share, journal line and cost, in a throwaway worktree when it only reads; its errors and retries, and
the HTTP client's, are handled by `ParamSpec` decorators of `core`; and every class that does network input and output,
or starts a thread or a process, is a runnable.**

- **Kinds:** one kind per role, each with its tier, its tools and its routing entry
  ([REQ-T06-21](../../03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md)).
  Every `TIER` constant leaves the modules.
- **One call:** `OneShotAgent[AnswerT]` in `engine/orchestrator/run/agent/` takes the kind, the brief and the Pydantic
  model of the answer, and returns the parsed model. The 14 classes keep only their brief and their answer model. A
  convention test fails any agent run built outside the engine
  ([REQ-T06-20](../../03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)).
- **Credit, journal and costs:** the call takes a share of the credit check, writes a journal line and records the tokens
  and the cost
  ([REQ-T06-22](../../03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).
- **Write check:** a read-only agent runs in a throwaway worktree, removed after it, and the check is a diff of that
  worktree
  ([REQ-T06-23](../../03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md)).
- **Errors and retries:** decorators built on `ParamSpec`, with a `TypeVar` for the result, in a utility folder of
  `core`, in a synchronous and an asynchronous form. They map the errors of a call to a given `SE...Error` family,
  keeping the cause, log at `ERROR` just before raising, and retry by a policy read from `conf/app.yaml` per agent kind
  and per HTTP client, waiting with `asyncio.sleep` in asynchronous code. As nothing but classes sits at module level,
  a decorator is an instance of a class
  ([REQ-T01-09](../../03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)).
- **Runnables:** the runnable rule covers network input and output, threads and `packaging/`. One `HttpExchange`
  `AsyncRunnable`, built by its factory, sends every HTTP request with httpx's asynchronous client, so that no request
  blocks the event loop; the probe of the QA doctor and the listing of the
  tool environment become runnables; the methods of the Git host and project-tool adapters become coroutines, so the
  `asyncio.to_thread` calls and the thread pools go; telemetry's thread stays, owned by one named runnable
  ([REQ-T01-10](../../03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md)).

## 🖋️ Decided by

The owner, on 2026-12-29, choosing for each question the option in bold above, asking for the error handling to be
written as `ParamSpec` decorators in a utility module that also handle the retry, and placing the work in P9. Asked
the same day how the HTTP exchange should send its requests, the owner chose httpx, truly asynchronous.

## 🌱 Consequences

- `AgentKind` gains a kind for each role that had none (REQ-T06-21), and [BR-F5-10](../../02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
  lists them. Each new kind keeps the tier its role runs on today, so a project that sets nothing sees no change
  ([D47](../vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- The waves of a ticket keep their own retry of an agent that ends without its result
  ([REQ-T06-11](../../03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md)):
  only one-off calls move onto `OneShotAgent`.
- The interfaces of the Git hosts ([I-T03-01](../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))
  and of the project-management tools ([I-T04-01](../../03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md))
  change: every operation that calls the service or Git becomes a coroutine, so their version goes from 1 to 2. A
  third-party adapter written for version 1 is changed before the first published release.
- `pyproject.toml` gains httpx as a dependency of the engine, the only one this decision adds.
- `AGENT.md` gains the rows of the extended `process-runnable` rule, of the rule on agent runs and of the rule on
  `time.sleep` in asynchronous code, each with its scanner and its broken fixture
  ([REQ-T01-06](../../03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)).
- The work is an epic of P9, split into tickets with distinct areas so that most run at once
  ([D48](../product/d48-each-ticket-names-its-real-prerequisites.md),
  [D52](../product/d52-tickets-that-share-only-mergeable-files-run-at-once.md)). The rules land last, once every class
  they would refuse has moved.
- It rules out a module class that builds an agent request or run, names a tier, or writes its own retry loop or error
  mapping around an agent call or an HTTP request, and a thread, a thread pool or `asyncio.to_thread` anywhere but in
  telemetry's runnable.

## 🔗 Related

[D13 The engine orchestrates the agents](d13-engine-orchestrator.md),
[D36 The source project's runnables, generic base classes and boxed banners in the engine](d36-runnables-and-generic-base-classes.md),
[D41 One credit check shared by every session](d41-one-credit-check-shared-by-every-session.md),
[D43 Workflows as provider-neutral data](d43-workflows-as-provider-neutral-data.md),
[D54 The engine's code in layers, and one class per entity or action](d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md),
[D56 The engine's data and templates in one conf folder](d56-the-engine-s-data-and-templates-in-one-conf-folder.md),
[I-T06-01 Agent run contract](../../03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md),
[the repository layout](../../03-technical/repository-layout.md)

---

⬅️ [D56 The engine's data and templates in one conf folder](d56-the-engine-s-data-and-templates-in-one-conf-folder.md) · ⬆️ [Up](README.md) · ➡️ [D63 The bootstrap harness's improvements become the engine's](d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md)
