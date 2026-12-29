# 🎫 T9.35: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Every tool only reads: no file change, no writing call to an adapter, no action reserved to a person ([criteria 2 and 3](TICKET.md), [REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
- Outside text is marked untrusted, and an answer holds no credential, token or comment body ([criterion 5](TICKET.md), [REQ-T08-08](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md)).
- Standard input and output only, no network port ([criterion 6](TICKET.md), [REQ-T06-24](../../specs/03-technical/t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md)).
- Without the library the command names the extra, and `doctor` reports the lack ([criterion 7](TICKET.md)).
- An `AsyncRunnable` built by its factory, in layers, with tools that hold no logic ([criterion 8](TICKET.md), [D54](../../specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md)).
- A project that does not use the server sees no change ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- Data lives in the configuration, imports sit at the top of files, and only a command class touches Typer ([AGENT.md](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How to depend on MCP | Official SDK as an optional extra, loaded by `importlib` | A base dependency | No static types for the library |
| [📜 D2](#d2) | What a tool returns | One `McpAnswer` with outside text moved aside | Return the output model | Clients must read two places |
| [📜 D3](#d3) | How secrets are masked | The builder's own mask | The mask of the log handlers | A registered secret is not masked |
| [📜 D4](#d4) | What a tool may call | A closed set of read operations | A module path in the catalogue | A new tool needs code |
| [📜 D5](#d5) | Where the catalogue lives | The `mcp` section of the configuration | Declarations in Python | The catalogue and code can disagree until checked |
| [📜 D6](#d6) | Which modules answer | Existing read paths | New commands and sources | No live run report |
| [📜 D7](#d7) | Which server API | The SDK's low-level server | The SDK's `FastMCP` | More wiring by hand |
| [📜 D8](#d8) | How arguments are checked | One shared model | Each entry's input schema | Unused arguments are accepted |
| [📜 D9](#d9) | How a refusal reaches the client | A result with `isError` | Let the exception reach the library | Only MCP errors are handled |
| [📜 D10](#d10) | How `doctor` reports the lack | One `info` line | A warning | Easy to overlook |
| [📜 D11](#d11) | How the stand-in host records a push | Override the public method | Override the protected helpers | A refused push is recorded too |

## <a id="d1"></a>📜 D1: How to depend on MCP

**Chosen:** the official SDK `mcp>=1.10,<2` as the extra `mcp` and in the development group, never named in an import statement · **Where:** [`src/hscaffold/module/mcp/library/library.py:78-97`](../../../src/hscaffold/module/mcp/library/library.py#L78-L97) and [`pyproject.toml:20-22`](../../../pyproject.toml#L20-L22) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Optional extra, `importlib` | A plain install is unchanged; `hscaffold` runs without the library; the import placement rule holds | The library's objects are typed only as `ModuleType` and `BaseModel` |
| Base dependency | No probe and no missing case | Every project installs it, including those that never serve; criterion 7 asks for the missing case |
| Import inside a function | Simple to write | [AGENT.md](../../../AGENT.md) forbids imports inside functions |

**Trade-off:** static checking of the calls into the library is given up for an install that stays as it was. The specifications name no library or version, so the person approved this with the plan. Open point: the reason for the lower bound 1.10 is not recorded.

**Revisit when:** version 2 of the library is wanted, or most projects use the server.

## <a id="d2"></a>📜 D2: What a tool returns

**Chosen:** one `McpAnswer` for every tool, whose `result` has `null` where outside text was, with that text and its path in `untrusted`; its schema is the advertised output schema and the output model's name travels in `_meta` · **Where:** [`src/hscaffold/module/mcp/answer/answer.py:187-204`](../../../src/hscaffold/module/mcp/answer/answer.py#L187-L204), [`src/hscaffold/module/mcp/dispatch/dispatch.py:95`](../../../src/hscaffold/module/mcp/dispatch/dispatch.py#L95), [`src/hscaffold/module/mcp/server/server.py:90-112`](../../../src/hscaffold/module/mcp/server/server.py#L90-L112) · **Source:** [PLAN.md](PLAN.md), K10, K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Move outside text aside | Outside text is in one field marked untrusted (criterion 5); the paths are data in the catalogue ([`src/hscaffold/conf/app.yaml:8383`](../../../src/hscaffold/conf/app.yaml#L8383)) | A client reads two places; a new text field must be added to `untrusted` by hand |
| Return the output model itself | Its own schema could be advertised | Nothing marks which strings are untrusted |

**Trade-off:** the per-tool output schema is given up, since a `null` would break it. `restore` ([`src/hscaffold/module/mcp/answer/answer.py:206-228`](../../../src/hscaffold/module/mcp/answer/answer.py#L206-L228)) puts the texts back to prove the result still fits its model, and today only tests call it.

**Revisit when:** a client needs the schema of each result, or a field is found that should be listed (see the round 1 follow-up in [PROGRESS.md](PROGRESS.md) on `link.branch` and `warnings`).

## <a id="d3"></a>📜 D3: How secrets are masked

**Chosen:** `McpAnswerBuilder` makes its own `SecretMask` when given none, and the dispatch gives none · **Where:** [`src/hscaffold/module/mcp/answer/answer.py:40`](../../../src/hscaffold/module/mcp/answer/answer.py#L40), [`src/hscaffold/module/mcp/dispatch/dispatch.py:52`](../../../src/hscaffold/module/mcp/dispatch/dispatch.py#L52) · **Source:** reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ The builder's own mask | No wiring; every string still passes through a mask; no current answer field carries a token | It is empty of registered values, so a secret registered through the logging kit is not masked |
| The mask of the `hscaffold` log handlers, as [`src/hscaffold/core/credential/store.py:96-108`](../../../src/hscaffold/core/credential/store.py#L96-L108) finds it | Registered secrets would be masked in answers | It changes the factory, which needed a plan change at review time (TKT-11) |

**Trade-off:** the gap is documented ([`src/hscaffold/module/mcp/README.md:59-62`](../../../src/hscaffold/module/mcp/README.md#L59-L62)) rather than closed.

**Revisit when:** now, as the first follow-up: before an answer can carry any text a secret could reach.

## <a id="d4"></a>📜 D4: What a tool may call

**Chosen:** an `McpOperation` enum of four read operations, matched with the output model name to a tool class · **Where:** [`src/hscaffold/model/module/mcp/catalog/entry/enums.py:7-21`](../../../src/hscaffold/model/module/mcp/catalog/entry/enums.py#L7-L21), [`src/hscaffold/module/mcp/dispatch/dispatch.py:59-79`](../../../src/hscaffold/module/mcp/dispatch/dispatch.py#L59-L79) · **Source:** [PLAN.md](PLAN.md), K01, K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Closed enum | A writing operation cannot be loaded at all ([`src/hscaffold/model/module/mcp/catalog/entry/entry.py:99-117`](../../../src/hscaffold/model/module/mcp/catalog/entry/entry.py#L99-L117)); the contract names an added writing tool | Each new tool needs an enum member and a class |
| A module or method path in the catalogue | A tool could be added as data | Any write could be named in configuration, against criterion 3 |

**Trade-off:** extending by configuration alone is given up for a guarantee that holds at load time.

**Revisit when:** tools come from packs or plugins and need a registry.

## <a id="d5"></a>📜 D5: Where the catalogue lives

**Chosen:** the `mcp.tools` list of the shipped configuration, validated by `McpCatalog` · **Where:** [`src/hscaffold/conf/app.yaml:8367-8430`](../../../src/hscaffold/conf/app.yaml#L8367-L8430), [`src/hscaffold/module/mcp/catalog/catalog.py:43-68`](../../../src/hscaffold/module/mcp/catalog/catalog.py#L43-L68) · **Source:** [PLAN.md](PLAN.md), [TICKET.md](TICKET.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ YAML catalogue | Data goes in YAML ([AGENT.md](../../../AGENT.md)); the requirement proposes the key; descriptions change without code | An entry can name a model or a path that does not exist, which [`tests/contract/mcp/catalog/contract.py`](../../../tests/contract/mcp/catalog/contract.py) and [`src/hscaffold/module/mcp/dispatch/dispatch.py:59-79`](../../../src/hscaffold/module/mcp/dispatch/dispatch.py#L59-L79) catch |
| Declarations in the tool classes | Schema and code sit together | Data hard-coded in Python |

**Trade-off:** a check at run time and in tests replaces a guarantee by construction.

**Revisit when:** the owner settles the proposed names of REQ-T06-24.

## <a id="d6"></a>📜 D6: Which modules answer the tools

**Chosen:** `BoardView.screen` without sync for `board-show` and `ticket-status`, `TicketProgressFile` for `progress-report`, `Doctor.diagnose` for `doctor` · **Where:** [`src/hscaffold/module/mcp/tool/board/board.py:68`](../../../src/hscaffold/module/mcp/tool/board/board.py#L68), [`src/hscaffold/module/mcp/tool/ticket/ticket.py:66`](../../../src/hscaffold/module/mcp/tool/ticket/ticket.py#L66), [`src/hscaffold/module/mcp/tool/progress/progress.py:73-81`](../../../src/hscaffold/module/mcp/tool/progress/progress.py#L73-L81), [`src/hscaffold/module/mcp/tool/doctor/doctor.py:72-80`](../../../src/hscaffold/module/mcp/tool/doctor/doctor.py#L72-L80) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Existing read paths | No new logic in a tool; `diagnose` records nobody, unlike `doctor`, which records `team.me` | `ticket-status` reads the whole screen for one line; the live report of a running workflow is not served |
| A new `ticket status` command and a concrete progress source | The mapping would match the requirement's wording | Neither exists, and building them is outside this ticket |

**Trade-off:** the mapping is an assumption the specifications do not settle. It is left as a round 1 follow-up in [PROGRESS.md](PROGRESS.md).

**Revisit when:** a ticket adds `hscaffold ticket status` or a progress source.

## <a id="d7"></a>📜 D7: Which server API of the SDK

**Chosen:** `mcp.server.lowlevel.Server` with its own `tools/list` and `tools/call` handlers, and `validate_input=False` · **Where:** [`src/hscaffold/module/mcp/server/server.py:171-188`](../../../src/hscaffold/module/mcp/server/server.py#L171-L188) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Low-level server | The schemas of the catalogue are sent as they are; the refusal of an argument is the engine's, which quotes none | The server builds each `Tool` and result by hand |
| The SDK's `FastMCP` | Less wiring | It is built around Python function signatures, while the schemas here are data |

**Trade-off:** more code in the server for control of what is listed and quoted. Open point: the code records why the library's argument validation is off, not why the low-level server was preferred.

**Revisit when:** the library offers a way to register a tool from a given schema.

## <a id="d8"></a>📜 D8: How arguments are checked

**Chosen:** one `McpToolArguments` model for every tool, with patterns for ticket and phase · **Where:** [`src/hscaffold/module/mcp/dispatch/dispatch.py:131-138`](../../../src/hscaffold/module/mcp/dispatch/dispatch.py#L131-L138), [`src/hscaffold/model/module/mcp/argument/argument.py:33-34`](../../../src/hscaffold/model/module/mcp/argument/argument.py#L33-L34) · **Source:** [PLAN.md](PLAN.md); gap found by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ One shared model | One place; no client can pass a path; no extra dependency | `doctor` accepts a `ticket`, although its schema says `additionalProperties: false` |
| Check each entry's input schema | The advertised promise would hold | Needs a change to the dispatch and its tests |

**Trade-off:** strictness per tool is given up. An unused argument is ignored by the tool, so it changes no answer.

**Revisit when:** the follow-up is taken up, or a tool gets an argument whose meaning differs from another's.

## <a id="d9"></a>📜 D9: How a refusal reaches the client

**Chosen:** `SEMcpError` becomes a `CallToolResult` with `isError` holding the cause and action · **Where:** [`src/hscaffold/module/mcp/server/server.py:141-149`](../../../src/hscaffold/module/mcp/server/server.py#L141-L149) · **Source:** K05, K15, read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Error result | The client reads what to do next; the server goes on; only the error's class is logged | An exception outside the MCP family is not caught here |
| Let the exception reach the library | Nothing to write | What the client is told would be the library's choice, not the engine's |

**Trade-off:** only the module's own errors have a controlled message. No test in this ticket was read that shows what a client gets for any other exception.

**Revisit when:** a called module is seen to raise outside `SEMcpError`.

## <a id="d10"></a>📜 D10: How `doctor` reports a missing library

**Chosen:** one `info` line in the project section, none when installed or in a drift-only run · **Where:** [`src/hscaffold/module/lifecycle/doctor/doctor.py:382-404`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L382-L404), [`src/hscaffold/module/lifecycle/doctor/doctor.py:582-583`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L582-L583) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ `info` line | No change of exit code or counts, so a project that does not serve is not disturbed (D47) | Easy to overlook |
| A warning | More visible | The extra is optional, and every plain install would warn |

**Trade-off:** visibility. The method still logs at `WARNING`, which a round 1 follow-up in [PROGRESS.md](PROGRESS.md) asks to lower.

**Revisit when:** the plugin bundle of T9.36 declares the server, so that a missing library breaks a declared feature.

## <a id="d11"></a>📜 D11: How the stand-in host records a push

**Chosen:** `RecordingGitHost.push_branch` takes the superclass's optional `lease` and passes it on · **Where:** [`tests/contract/mcp/server/fake/host.py:26-28`](../../../tests/contract/mcp/server/fake/host.py#L26-L28) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Override the public method | Every push call is recorded, one refused for a long-lived branch included; it matches the other writing methods | It follows the public signature, which already changed once on `origin/develop` |
| Override the protected `_push_branch` and `_push_branch_with_lease` | Records only what reaches the push | A refused call would go unrecorded; ties the test to private methods |

**Trade-off:** the stand-in follows the public signature.

**Revisit when:** `FakeGitHost.push_branch` changes its signature again.

## 🧐 Assumptions behind the choices

- The fix for finding 2 documents the masking gap and does not change the code, since changing the factory needs a plan change and no current answer field carries a token: supports [D3](#d3).
- The hunks of other work in the shared files come from `origin/develop` moving, and the stand-in host now takes `lease` as `FakeGitHost` does there: supports [D11](#d11).
