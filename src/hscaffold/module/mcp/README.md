<p align="center">
  <h1 align="center">🔌 <code>mcp/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="MCP" src="https://img.shields.io/badge/protocol-MCP-6B4FBB">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-blue">
</p>

<p align="center">
  <strong>The read-only <b>MCP server</b> of the engine</strong>: <code>hscaffold mcp serve</code> lets an AI coding tool
  read the <b>board</b>, a <b>ticket's status</b>, its <b>progress</b>, the <b>open pull requests</b> and the <b>diagnosis</b>
  of the installation, over standard input and output, and changes nothing.
</p>

> [!NOTE]
> **Status: the server exists and ships in the engine.** It serves five read-only tools, `board-show`,
> `ticket-status`, `progress-report`, `pull-request-watch` and `doctor`, from the catalogue of
> [`conf/app.yaml`](../../conf/README.md). It
> needs the optional library `harness-scaffold[mcp]`, and without it the server stops with one message. Writing tools
> are not part of it, and the plugin bundle of T9.36 declares the server to the AI coding tools.

## 📑 Table of contents

- [Overview](#-overview)
- [Business logic](#-business-logic)
- [How it works](#️-how-it-works)
- [Code graph](#️-code-graph)
- [Structure](#-structure)
- [Usage](#-usage)
- [Related documentation](#-related-documentation)

## 🔭 Overview

`mcp/` is the module behind `hscaffold mcp serve`, the Model Context Protocol server of Harness-Scaffold. An AI coding
tool, such as Claude Code, Codex or Cursor, starts the command as a child process and talks to it over standard input
and output: no network port is opened, and standard output carries the protocol only.

The server is the read side of the engine for an AI tool. It answers the questions a person or an agent asks while
working: what is on the board, where a ticket stands, what its progress is, which pull requests are open and how far
each is from its merge, and whether the installation is healthy. Every answer is built by a read-only module of the
engine that already exists, the same one the matching command uses.

It delivers the requirement [REQ-T06-24](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md),
and it follows the MCP decision D411, which has no specification page yet.
The desktop AI tools it serves are described in [D60](../../../../docs/specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md).

## 💼 Business logic

- **Read only, always.** Every tool is declared read-only, not destructive and idempotent, and it reads an existing
  module without writing a file, a board card or a ticket. A tool that would change something is not in the catalogue
  ([REQ-T06-24](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md)).
- **Pull request watches are read, not judged.** `pull-request-watch` returns the watches of
  [E-F6-04](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-04-pull-request-watch.md) as they
  were last written. It reads the Git host only when the argument `refresh` is set, through read operations alone, and
  it classifies nothing and starts no babysitting round. A watch's comments come back without their text, and the
  title of a pull request is marked untrusted.
- **An agent never takes a person's action.** Because the server cannot write, no AI tool reaching it through MCP can
  take an action reserved to a person ([REQ-T08-04](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
- **Text from outside is data.** A title, an assignee or a check's detail comes from the board or the Git host, and
  the people who wrote them are not the person using the tool. Such text is set apart in the answer's `untrusted`
  list, so that it never reads as an instruction ([REQ-T08-08](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md)).
- **Secrets are masked in the answer, with a limit.** Every answer passes through the secret mask of its answer builder
  before it is sent. The server does not yet share the mask of the logging kit, so a value registered as a secret
  through the logging kit is not masked in a served answer: the tools read only the board, the ticket and the progress
  files, which must not hold a secret.
- **Asks, never guesses.** A tool asked about a ticket that does not exist, or with an argument it does not know, is
  refused with a named error, as [D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) requires.
- **Optional, and said so.** The MCP library is an extra, so a plain install stays small. Without it the server stops
  with one message, and `doctor` names the missing extra.

## ⚙️ How it works

The server is an `AsyncRunnable` built by `McpServerFactory`, the same way every runnable of the engine is built. Its
dispatch holds the tools of the catalogue, and each tool calls one read-only module. The answer builder moves the
untrusted text aside and masks the secrets of its own mask before the result leaves the process.

```mermaid
flowchart TD
    CMD["command/mcp: hscaffold mcp serve"] --> FAC["McpServerFactory builds the runnable"]
    FAC --> SRV["McpServer: AsyncRunnable on stdio"]
    SRV --> DISP["McpDispatch: lists and calls the tools"]
    CAT["conf/app.yaml, section mcp"] --> CATMOD["McpCatalog: the entries, checked"]
    CATMOD --> DISP
    DISP --> TOOLS["McpTool: board-show, ticket-status, progress-report, pull-request-watch, doctor"]
    TOOLS --> MODS["read-only modules: board, ticket, progress, watch, lifecycle doctor"]
    DISP --> ANS["McpAnswerBuilder: untrusted text set apart, own secret mask"]
    LIB["McpLibrary: loads the mcp library"] --> SRV
```

The steps, in the order they run:

1. **The command starts the server.** [`McpCommand`](../../command/mcp/mcp.py) holds no logic: its `serve` method
   builds the server through [`McpServerFactory`](server/factory/factory.py) and runs it.
2. **The library is probed.** [`McpLibrary`](library/library.py) loads the protocol modules of the optional
   `harness-scaffold[mcp]` extra. When it is missing, `SEMcpLibraryMissing` is raised, and the server stops with the
   one message that names the extra.
3. **The catalogue is read.** [`McpCatalog`](catalog/catalog.py) reads the `mcp` section of `app.yaml` and gives one
   description per tool. An entry with an unknown operation, or a duplicate name, is refused before the server starts.
4. **The tools are listed.** [`McpServer`](server/server.py) answers `tools/list` with each description, marked read-only
   and idempotent, and with the output schema of `McpAnswer` in its metadata, the same for every tool.
5. **A call is dispatched.** [`McpDispatch`](dispatch/dispatch.py) checks the arguments against the shared
   [`McpToolArguments`](../../model/module/mcp/argument/argument.py) model only, not against the input schema of the
   tool, so an argument that a tool does not use is accepted. It then calls the matching [`McpTool`](tool/tool.py): [`BoardShowTool`](tool/board/board.py),
   [`TicketStatusTool`](tool/ticket/ticket.py), [`ProgressReportTool`](tool/progress/progress.py),
   `PullRequestWatchTool`, which reads the watches as last written and reads the host only when `refresh` is set, or
   [`DoctorTool`](tool/doctor/doctor.py).
6. **The answer is built.** [`McpAnswerBuilder`](answer/answer.py) walks the result, moves each field listed in `untrusted`
   into the answer's untrusted list, and masks the secrets of its own mask in every text.
7. **The answer is sent.** The server returns the answer as a tool result, with its structured content. It logs the call
   without the arguments a client sent, as its notes state.

The sequence of one `tools/call` is:

```mermaid
sequenceDiagram
    participant Tool as AI coding tool
    participant Server as McpServer
    participant Dispatch as McpDispatch
    participant Catalog as McpCatalog
    participant Module as read-only module
    participant Answer as McpAnswerBuilder
    Tool->>Server: tools/call (name, arguments)
    Server->>Dispatch: call(name, arguments)
    Dispatch->>Catalog: the entry of name
    Catalog-->>Dispatch: the description and its output model
    Dispatch->>Module: the read-only operation, with the checked arguments
    Module-->>Dispatch: the result, read from disk or the board
    Dispatch->>Answer: build the answer, untrusted paths and secret mask
    Answer-->>Dispatch: the answer, text from outside set apart
    Dispatch-->>Server: McpAnswer
    Server-->>Tool: the tool result, read-only
```

The classes of the layer:

| Class | Role |
| --- | --- |
| [`McpServer`](server/server.py) | The `AsyncRunnable` that serves the protocol on standard input and output |
| [`McpServerFactory`](server/factory/factory.py) | Builds the server, as every runnable is built in its layer's factory |
| [`McpDispatch`](dispatch/dispatch.py) | Lists the tools and calls one, with the arguments checked |
| [`McpCatalog`](catalog/catalog.py) | Reads and checks the `mcp` section of `app.yaml` |
| [`McpTool`](tool/tool.py) | The base class of the five tools, each one a read-only module |
| [`McpAnswerBuilder`](answer/answer.py) | Builds the answer, with the untrusted text set apart and the secrets masked |
| [`McpLibrary`](library/library.py) | Probes and loads the optional MCP library |

The errors are the `SEMcp...` exceptions of [`exception/`](exception/mcp_errors.py), all under `SEMcpError`. Their
models, the catalogue entries, the answers and the untrusted texts, are in
[`model/module/mcp/`](../../model/module/mcp/README.md).

## 🕸️ Code graph

> No code graph: drawn when its phase ends (TKT-29).

## 📁 Structure

```text
mcp/
├── __init__.py
├── server/                  the runnable that serves the protocol, and its factory
│   ├── server.py            McpServer: serves tools/list and tools/call on stdio
│   └── factory/             McpServerFactory, the only place a server is built
├── dispatch/dispatch.py     McpDispatch: lists the tools and calls one, arguments checked
├── catalog/catalog.py       McpCatalog: the mcp section of app.yaml, checked
├── tool/                    the five read-only tools, one folder each
│   ├── tool.py              McpTool: the base class of every tool
│   ├── board/               board-show, the board of the project
│   ├── ticket/              ticket-status, the board line of one ticket
│   ├── progress/            progress-report, the progress of one ticket
│   ├── pull-request-watch/  pull-request-watch, the open pull requests as last written, refresh on request
│   └── doctor/              doctor, the diagnosis of the installation
├── answer/answer.py         McpAnswerBuilder: untrusted text aside, secrets masked
├── library/library.py       McpLibrary: probes and loads the optional library
└── exception/mcp_errors.py  the SEMcp... errors, under SEMcpError
```

## 🚀 Usage

The server is started by the AI coding tool, not by a person. To check it by hand, install the extra and run the
command, which waits on standard input until its input closes:

```bash
uv sync --extra mcp
uv run hscaffold mcp serve
```

Without the extra, the command stops at once with the message that names `harness-scaffold[mcp]`.

## 📖 Related documentation

- [REQ-T06-24, the read-only hscaffold MCP server](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md)
- [The `mcp` catalogue in `conf/`](../../conf/README.md)
- [The models of the module](../../model/module/mcp/README.md)
- [The lifecycle module, whose doctor reports the missing library](../lifecycle/README.md)

<div align="center">

Part of [Harness-Scaffold](../../../../README.md), the engine that sets up and keeps up to date the harness of a project.

</div>
