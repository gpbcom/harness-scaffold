<p align="center">
  <h1 align="center">🔌 <code>adapter/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Standard library HTTP" src="https://img.shields.io/badge/HTTP-standard%20library-555555">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The adapters</b> are what <code>hscaffold</code> uses to reach the <b>outside tools</b> of a project: its
  <b>Git host</b>, its <b>project-management tool</b> and its <b>AI coding tools</b>. Each kind has <b>one interface</b>, the
  adapters implement it, and the engine never names a tool.
</p>

> [!NOTE]
> **Status:** the three adapter kinds and the screen capture kind are built. Four Git host adapters, seven project-management
> adapters (the "no tool" one included) and five AI tool adapters are registered, the GitLab project-management adapter among
> them ([`pm/gitlab/`](pm/gitlab/README.md), T4.11). The capture interface has one driver, `playwright`
> ([`capture/`](capture/README.md)).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`adapter/` is one of the four folders of [`extension/`](../README.md), the layer of what can be plugged in. It uses only
[`core/`](../../core/README.md) and [`model/`](../../model/README.md): no adapter imports the engine, a module or the
command line, and, by the rule of the layout, no adapter imports another adapter. A third-party package subclasses the same
interfaces and registers its class in the same entry-point groups ([D54](../../../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md),
[REQ-T01-05](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).

| Folder | Talks to | Interface | Entry-point group | Registered | Specification |
| --- | --- | --- | --- | --- | --- |
| [`git/`](git/README.md) | A Git host | `GitHostAdapter` in [`git/host.py`](git/host.py), 29 operations | `hscaffold.git_hosts` | `github`, `gitlab`, `bitbucket`, `plain` | [T3](../../../../docs/specs/03-technical/t03-git-host-adapters/README.md) |
| [`pm/`](pm/README.md) | A project-management tool | `ProjectToolAdapter` in [`pm/tool.py`](pm/tool.py), 21 operations | `hscaffold.pm_tools` | `none`, `jira`, `linear`, `shortcut`, `notion`, `github-projects`, `trello`, `gitlab` | [T4](../../../../docs/specs/03-technical/t04-project-management-adapters/README.md) |
| [`ai/`](ai/README.md) | An AI coding tool, through its command line | `AiToolAdapter` in [`ai/tool.py`](ai/tool.py) | `hscaffold.ai_tools` | `claude-code`, `codex`, `gemini`, `cursor`, `antigravity` | [T5](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/README.md) |
| [`capture/`](capture/README.md) | A browser, to photograph the screens of a project | `Capture` in [`capture/capture.py`](capture/capture.py), version 1.1 | `hscaffold.captures` | `playwright` | [T12](../../../../docs/specs/03-technical/t12-rendering-and-capture/README.md), [I-T12-01](../../../../docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) |
| `http/` | The HTTP services of the first two | `HttpClient`, `GitHostClient`, `ProjectToolClient` | none | none | [T3](../../../../docs/specs/03-technical/t03-git-host-adapters/README.md), [T4](../../../../docs/specs/03-technical/t04-project-management-adapters/README.md) |
| `lookup/` | The configuration | `AdapterLookup` | none | none | [I-T01-03](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md) |

This README describes `http/` and `lookup/`, whose files it owns. The three adapter kinds each have a README of their own,
[`git/`](git/README.md), [`pm/`](pm/README.md) and [`ai/`](ai/README.md), the capture kind has [`capture/`](capture/README.md),
and each adapter a README under them.

### The three interfaces in one view

| Aspect | Git host | Project-management tool | AI coding tool |
| --- | --- | --- | --- |
| Failure | Raises an `SEGitHostError` of one family | Raises an `SEProjectToolError` of one family | Raises an `SEAdapter...` error, such as `SEAdapterKindUnsupported` |
| What a tool cannot do | Returns a `Degradation` | Returns a `Degradation` | Names it in `lacks()` with its replacement |
| Reserved to a person | `merge_pull_request`, `set_branch_protection`, `start_workflow`, `create_release`, refused in the base class | `remove_label` of the approval label, by the specification only: the interface class has no guard for it yet | `forbidden_actions()`, the actions an agent never takes, listed by each adapter |
| Registry kind | `git-host` | `pm-tool` | `ai-tool` |
| Built by | `AdapterLookup.git_host(config, caller)` | `AdapterLookup.project_tool(config, mapping)` | `AdapterLookup.ai_tools(config, scope, chosen)` |
| Talks over | HTTPS, and `git` for a push | HTTPS | A child process, in headless mode |

### `http/`

| Class | File | What it is |
| --- | --- | --- |
| `HttpClient[ErrorT]` | [`client.py`](http/client.py) | The base of every HTTP client of an adapter, generic over the error family it raises |
| `GitHostClient` | [`git.py`](http/git.py) | `HttpClient` for the Git hosts: JSON calls, their errors and the account of the token |
| `ProjectToolClient` | [`pm.py`](http/pm.py) | `HttpClient` for the project-management tools: it only names the error family |
| `AdapterCallGuard` | [`guard.py`](http/guard.py) | The `AsyncCallGuard` of `_send_async`: it maps an `SEHttpError` to the adapter's error and retries under the policy of the client |

**`HttpClient`** has no public method. A subclass sets `ADAPTER_ID`, `SERVICE` and `CREDENTIAL` (a `CredentialName`), the
four error classes `RATE_LIMITED`, `REFUSED`, `UNAUTHORIZED` and `UNREACHABLE`, and calls `_send_async`, which it awaits.

| Setting | Default | Meaning |
| --- | --- | --- |
| `TIMEOUT_S` | 30.0 | The timeout of one request, in seconds, passed to the `HttpExchange` that sends it |
| `RETRIES_MAX` | 3 | How many times a request is sent again after a wait: the policy of `http.<adapter id>` gets `RETRIES_MAX + 1` attempts when it is given |
| `RETRY_WAIT_S` | 1.0 | The wait before a retry when the service names none |
| `RETRY_WAIT_S_MAX` | 60.0 | The longest wait a service may ask for: the wait is clamped between 0 and this |
| The five text pairs | | A cause and an action for a missing token, an unreachable service, a rate limit that outlasts the retries, and an answer that is not JSON. They are templates filled with `{service}`, `{operation}`, `{address}`, `{credential}` and `{variable}` |

What the base class does, in the order a request runs:

1. **The constructor** takes the address, an optional `CredentialStore`, and optional timeout, retries and wait. It makes
   no call and reads no credential, and it strips a trailing `/` from the address.
2. **`_token(operation)`** reads the token from the store the first time and keeps it in memory. A missing credential or
   a failing keyring raises the `UNAUTHORIZED` error, whose action is `hscaffold credentials set <credential>` or the
   environment variable.
3. **`_exchange`** is a coroutine that runs one `HttpExchange` (with `trust_env` on) and returns its status, its headers
   (with lower-case names) and its body. An error status is not an error here. A network failure, a DNS failure, a
   timeout or a cut answer raises `UNREACHABLE`, through `_unreachable`.
4. **`_send_async`** is guarded by an `AdapterCallGuard` ([`http/guard.py`](http/guard.py)), which reads the
   `http.<adapter id>` entry of [`call-retry`](../../conf/README.md#the-call-retry-section) and makes `retries_max + 1`
   attempts when the constructor gives `retries_max`. Each attempt is `_attempt`: it calls `_exchange`, asks `_wait_s`
   whether the answer is a rate limit, and raises `RATE_LIMITED` with its `wait_s` so that the guard waits with
   `asyncio.sleep` and sends again. The base asks to wait only on status 429, for the `Retry-After` header or
   `RETRY_WAIT_S`. A subclass overrides `_wait_s` for its own signs of a rate limit. After the last attempt, `_attempt`
   raises the error `_exhausted` gives, a `RATE_LIMITED` with no `wait_s`.
   There is no synchronous `_send` (D59): every request runs its `HttpExchange` through `_send_async`, which a caller awaits
   with no thread.
5. **`_loaded` and `_decoded`** parse the body: an error body that is not JSON is `None`, and a success body that is not
   JSON raises `REFUSED`.

Every failure is built by `_unsupported`, which logs at `ERROR` and returns the error to raise. **The token, the headers and
the address of a request are never logged or put in an error**, since an address may hold a token.

**`GitHostClient`** is awaited by the Git host adapters: its `request`, `upload` and `user` are coroutines, and the adapter
awaits each call. The AI and project tools have no synchronous `_send` either: their request methods are coroutines that
await `_send_async`. It adds the REST conventions of the Git hosts. Its constructor takes `address` (named in errors) and
`api_address`. It sends `Accept: application/json`, `Authorization: Bearer <token>` and `User-Agent: hscaffold`.

| Method | Does |
| --- | --- |
| `request(operation, method, path, query=None, body=None)` | Sends one JSON request to `api_address + path` and returns the parsed answer, `None` for an empty one. A scheme other than `http` or `https` raises `SEGitHostUnreachableError`. A status outside 200 to 299 raises through `_failure` |
| `user(operation)` | `GET /user`. Returns the account body and the scopes listed in the `x-oauth-scopes` header, split on commas, none when the host lists none |

`_failure` maps a status: a status of `DENIED_STATUSES` (401, and 403 as well for Bitbucket) raises `SEGitHostUnauthorizedError`, 404
raises `SEGitHostNotFoundError`, 500 and above raises `SEGitHostUnreachableError`, and any other status raises
`SEGitHostRefusedError` with the host's detail when a subclass's `_detail` gives one. `_next_url` refuses a next page that is
not under the API address, so the token is never sent to another host.

**`ProjectToolClient`** sets the four error classes to the `SEProjectToolError` family and nothing else. Each tool's client
(`JiraClient`, `LinearGraphqlClient`, `NotionClient`, `ShortcutRestClient`, `TrelloApi` and `GitHubApiClient`) writes its own
request method, a coroutine that awaits `_send_async`.

### `lookup/`

`AdapterLookup` turns a validated `harness.yaml` into adapters. It names one tool: the configured `agents-md` is the common
layer, built here and never registered, since it serves the tools that have no adapter. Every other configured value is the
registry name. Its constructor takes a `Registry`, and builds one with the contracts of the Git hosts and of the project tools when none is
given.

| Method | Takes | Returns | Notes |
| --- | --- | --- | --- |
| `scopes(config, chosen)` | The configuration and the scope a person chose | The list of `AiToolScope` to work on | The chosen scope alone, else the distinct scopes the tools use, project first and global second |
| `ai_tools(config, scope, chosen)` | The configuration, the scope worked on, the chosen scope | One `AiToolAdapter` per tool, in configuration order | Every tool when `chosen` is set, else the tools of `scope`. `agents-md` is built as the common layer, with no argument. Each other tool is loaded by `RegistryKind.AI_TOOL` and built with no argument. When the common layer is among them, the paths of the full adapters of the scope are left to them (`_leave_to_full`) |
| `templates_folder(adapter)` | An AI adapter | The folder of `conf/templates/adapter/ai/<tool>/` for a shipped adapter, the `templates` folder beside the module of a third-party one | Found where the module is installed, so a third-party adapter needs no change here |
| `git_host_class(config)` | The configuration | The adapter class of `git.host` | Raises `SERegistryContractError` when the registered class is no `GitHostAdapter` subclass |
| `git_host(config, caller)` | The configuration and a `GitCaller` | The adapter, built as `cls(config.git, caller)` | The caller defaults to `GitCaller.AGENT` |
| `project_tool(config, mapping)` | The configuration and an optional `ColumnMapping` | The adapter, built with `project=config.project_management` and the mapping | Raises `SERegistryUnknownNameError`, `SERegistryImportError` or `SERegistryContractError` through the registry |

The errors are [`SELookupError`](lookup/exception/lookup_errors.py), the base of the lookup's family (a subclass of
`SEError`), and `SELookupAdapterInvalidError`, raised when the class the registry gives for an AI tool is no
`AiToolAdapter`, with the exit code `USAGE` (2).

## 💼 Business logic

- **The engine never names a tool.** A new Git host, tracker or AI tool is a package that subclasses an interface, so a
  company adds its own without a change to the engine
  ([REQ-T01-05](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).
- **What a tool cannot do is said.** A degradation or a lack names the operation and what a person does instead, and the
  features adapt.
- **Actions reserved to a person stay with a person.** An agent is refused the merge, the branch protection, the workflow
  start and the release, whatever the host
  ([REQ-T08-04](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
- **A secret never leaves the client that holds it.** The token is read from the credential store, kept in memory, and
  never logged, quoted in an error or sent to another host
  ([D19](../../../../docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md)).
- **A service that says "wait" is waited for, once and politely.** A rate limit is retried a few times and never makes the
  engine hammer a host.
- **One HTTP client, not eight.** The retry and error logic is written once in `HttpClient`, so a fix holds for every
  adapter ([D54](../../../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md)).

## ⚙️ How it works

```mermaid
flowchart TD
    cfg[harness.yaml: git.host, project-management.tool, ai-tools] --> look[AdapterLookup]
    look --> reg[Registry: entry points of the three groups]
    reg --> git[git/ GitHostAdapter subclasses]
    reg --> pm[pm/ ProjectToolAdapter subclasses]
    reg --> ai[ai/ AiToolAdapter subclasses]
    reg --> cap[capture/ Capture subclasses]
    cap --> browser[(headless Chromium)]
    git --> gc[GitHostClient]
    pm --> pc[ProjectToolClient]
    gc -- awaits _send_async --> hc[HttpClient]
    pc -- awaits _send_async --> hc
    hc --> store[CredentialStore in core/credential]
    hc --> net[(HTTPS)]
    git -. push .-> gitbin[(git)]
    ai -. builds the command, probes the version .-> cli[(AI tool process)]
```

1. **The configuration names the tools.** `git.host`, `project-management.tool` and each entry of `ai-tools` are the
   registry names, `agents-md` aside.
2. **`AdapterLookup` asks the registry** for the class of each name, checks it, and builds it. The one exception is
   `agents-md`, which it builds itself as the common layer.
3. **The common layer leaves the full adapters' paths.** When `agents-md` is among the tools of a scope, `_leave_to_full`
   gives it the paths the full adapters of that scope write, so it never writes a file they own.
4. **The module awaits the interface.** The Git host operations are coroutines that it awaits, and it never imports an
   adapter.
5. **The adapter reaches its service.** Over HTTPS through a client on `HttpClient`, with Git for a push, through the
   tool's own process for an AI adapter, which uses none of `http/`, or through a browser for a capture driver, which uses
   none of `http/` either.

## 🕸️ Code graph

![graphify graph of adapter](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder and its sub-folders,
its tests left out: each node is a module, a class, a function or a method, each colour a community of code that works
together, and a dashed edge a link graphify inferred rather than read. The graphs of the three kinds are in their own
READMEs.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter
```

## 📁 Structure

```text
adapter/
├── .graphify/         # The code graph of this folder, drawn by readmes.py
├── README.md          # This page
├── __init__.py        # Makes the package importable
├── ai/                # AiToolAdapter and the adapters of claude-code, codex, gemini, cursor and antigravity
├── capture/           # Capture, its ContentScreen, and the playwright driver of the screen captures
├── git/               # GitHostAdapter and the adapters of github, gitlab, bitbucket and plain Git
├── http/
│   ├── client.py      # HttpClient: the token, the sending, the retries and the waits
│   ├── git.py         # GitHostClient: the JSON calls, the errors and the account of the token
│   └── pm.py          # ProjectToolClient: the error family of the project-management tools
├── lookup/
│   ├── lookup.py      # AdapterLookup: from harness.yaml to the adapters
│   └── exception/     # SELookupError and SELookupAdapterInvalidError
└── pm/                # ProjectToolAdapter and the adapters of eight tools
```

## ✅ Testing

The tests are in [`tests/extension/adapter/`](../../../../tests/extension/adapter), with the same folders, and
[`tests/contract/`](../../../../tests/contract/README.md) runs the same suite on every Git host and project-management
adapter, against a recorded API.

```bash
uv run pytest tests/extension/adapter tests/contract -n 2
```

## 📖 Related documentation

- [T3 Git host adapters](../../../../docs/specs/03-technical/t03-git-host-adapters/README.md),
  [T4 Project-management adapters](../../../../docs/specs/03-technical/t04-project-management-adapters/README.md) and
  [T5 AI coding tool adapters](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/README.md).
- [I-T01-03, the registry of packs and adapters](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md).
- [The extension layer](../README.md) and [the registry](../registry/README.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
