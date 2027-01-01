<p align="center">
  <h1 align="center">🧩 <code>model/module/mcp/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-blue">
</p>

<p align="center">
  <strong>The <b>Pydantic models</b> of the MCP server</strong>: the catalogue entries read from <code>app.yaml</code>, the
  description and the arguments of each tool, the answers with their <b>untrusted text</b> set apart, the ticket
  progress and the <b>pull request watches</b> they report, with their own errors.
</p>

> [!NOTE]
> **Status: the models exist and ship with the server.** They only load and validate data, and they never log. The
> behaviour that uses them is in [`module/mcp/`](../../../module/mcp/README.md), which is the only layer above them.

## 📑 Table of contents

- [Overview](#-overview)
- [Business logic](#-business-logic)
- [How it works](#️-how-it-works)
- [Code graph](#️-code-graph)
- [Structure](#-structure)
- [Testing](#-testing)
- [Related documentation](#-related-documentation)

## 🔭 Overview

This folder holds the models of the [MCP server](../../../module/mcp/README.md), `hscaffold mcp serve`
([REQ-T06-24](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md)).
They sit in the model layer, the bottom of the engine's layers (D54), so every layer above can read them. Their
Pydantic rules are the engine's ([D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) is the
decision for models; see the [model layer](../../README.md)). They import only the model layer and the exceptions of
the core, and they never log.

## 💼 Business logic

- **A tool is described before it is served.** Each catalogue entry names the tool, says what it reads, gives the
  operation it calls and the schema of its arguments, so that an AI tool knows what it may ask
  ([REQ-T06-24](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md)).
- **Arguments are refused when they are wrong.** A phase must look like `P9`, a ticket like `T9.35`, and an unknown
  argument is refused by name, so that a mistyped request never reads the wrong board line.
- **Text from outside is always set apart.** An answer holds its data and, next to it, every piece of text written by
  someone else, each with its path, so that the AI tool treats it as data and never as an instruction
  ([REQ-T08-08](../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md)).
- **Read only.** The models have no field that holds a change: an answer is a report, and no model describes a write
  ([REQ-T08-04](../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
- **A watch carries no comment text.** The answer of `pull-request-watch` holds the watches of
  [E-F6-04](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-04-pull-request-watch.md) as
  last written: the hashes, ids and verdicts of each comment, never its body, and the title of a pull request is an
  untrusted text with its path, as the other text from outside.

## ⚙️ How it works

The models are read in two ways. The catalogue entries come from the `mcp` section of `app.yaml`, and each one is
checked when it is loaded. The arguments and the answers are built while a tool is called, and each is checked
before it leaves the server.

```mermaid
classDiagram
    class McpCatalog {
        tools: List of McpToolEntry
    }
    class McpToolEntry {
        name
        description
        operation: McpOperation
        input_schema
        output_model
        untrusted
    }
    class McpToolDescription {
        name
        description
        input_schema
        output_schema
        output_model
    }
    class McpToolArguments {
        ticket
        phase
        scope
    }
    class McpAnswer {
        tool
        result
        untrusted: List of McpUntrustedText
    }
    class McpUntrustedText {
        path
        text
    }
    class TicketProgress {
        ticket
        assumptions
        events
        follow_ups
    }
    McpCatalog "1" --> "*" McpToolEntry
    McpToolEntry --> McpToolDescription : described as
    McpToolArguments ..> McpToolEntry : one model for every entry
    McpAnswer "1" --> "*" McpUntrustedText
    class PullRequestWatch {
        number
        url
        title: untrusted
        checks
        review
        merge
        comments: no body
        read_at
    }
    McpAnswer ..> TicketProgress : carries
    McpAnswer ..> PullRequestWatch : carries, as last written
```

The mechanism, step by step:

1. **The catalogue is loaded.** [`McpCatalog`](catalog/catalog.py) holds the entries of the `mcp` section, and refuses a
   duplicate tool name with `SEMcpCatalogDuplicateTool`.
2. **Each entry is checked.** [`McpToolEntry`](catalog/entry/entry.py) checks its name, its description, its input schema,
   its output model and its untrusted paths, and its operation is one of the [`McpOperation`](catalog/entry/enums.py)
   values. A bad field raises its own `SEMcpToolEntryInvalid...` error.
3. **A tool is described for the client.** [`McpToolDescription`](description/description.py) is the form sent on
   `tools/list`, with the output schema of `McpAnswer`, the same for every tool. That schema is the [`McpJsonSchema`](schema/schema.py)
   model, with one field per JSON Schema keyword, so that no schema is a dictionary.
4. **The arguments are checked.** [`McpToolArguments`](argument/argument.py) holds the optional ticket, phase and scope
   of a call, and a value it refuses raises `SEMcpToolArgumentsInvalidTicket`, `...InvalidPhase` or `...InvalidScope`.
5. **The answer is built.** [`McpAnswer`](answer/answer.py) holds the result and its list of untrusted texts, and
   [`McpUntrustedText`](answer/text/text.py) holds one text with the path it came from, and a malformed path is refused
   with `SEMcpUntrustedTextInvalidPath`.
6. **The progress of a ticket is modelled.** [`TicketProgress`](progress/progress.py) holds the assumptions, the events
   and the follow-ups of one ticket, which the `progress-report` tool returns.
7. **The pull request watches are carried.** The `pull-request-watch` tool returns the watches of the board module
   ([`model/module/board/watch/`](../board/watch/)) as last written, each with its comments reduced to their
   verdict, outcome and hash. The `refresh` argument, which reads the host, is checked with the arguments of the call.

The errors of each model are in its `exception/` folder, one grouped file per model, and each one's base class is the
`SEInvalid...Exception` of that model.

## 🕸️ Code graph

> No code graph: drawn when its phase ends (TKT-29).

## 📁 Structure

```text
model/module/mcp/
├── answer/                  McpAnswer and its untrusted texts
│   ├── answer.py            McpAnswer: the result and the untrusted texts
│   ├── exception/           the answer's errors
│   └── text/                McpUntrustedText: one text, with its path
├── argument/argument.py     McpToolArguments: the checked arguments of a call
├── catalog/                 the catalogue of the tools
│   ├── catalog.py           McpCatalog: the entries of the mcp section
│   ├── entry/               McpToolEntry and McpOperation, one entry per tool
│   └── exception/           the catalogue's errors
├── description/description.py  McpToolDescription: the tool as a client sees it
├── progress/progress.py     TicketProgress: the assumptions, events and follow-ups of a ticket
└── __init__.py                (the watches are the board's, in model/module/board/watch/)
```

## 🧪 Testing

The models are tested with the rest of the module, under `tests/model/module/mcp/`. Each model has its six tests of
defaults, valid construction, `None` becoming the default, bad values, unknown keys and the round trip, and each error
family is raised by the model that owns it.

## 📖 Related documentation

- [The MCP module, which uses these models](../../../module/mcp/README.md)
- [REQ-T06-24, the read-only hscaffold MCP server](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md)
- [The model layer](../../README.md)

<div align="center">

Part of [Harness-Scaffold](../../../../../README.md), the engine that sets up and keeps up to date the harness of a project.

</div>
