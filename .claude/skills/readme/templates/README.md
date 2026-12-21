<p align="center">
  <h1 align="center">🧩 <Name of the folder></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence AGPL-3.0" src="https://img.shields.io/badge/licence-AGPL--3.0-663399">
</p>

<p align="center">
  <b><Name></b> is <one sentence: what it is, for whom, with the <b>key words</b> in bold>. <One or two sentences:
  what it guarantees, and why SimpleERP needs it.>
</p>

> [!NOTE]
> **Status:** <what exists today, built by which ticket (`T0.07`)>. <What comes next, in which phase or ticket.>

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

<What the folder is and who uses it: the services, the front ends, the operators. Where it sits in the layout of
[D438](../../docs/specs/06-decisions/technical/d438-repository-layout.md), what it imports and what imports it.>

| Delivers | Specification |
| --- | --- |
| <capability> | [REQ-T01-01](<relative link to the page>) |

## 💼 Business logic

<The rules it enforces, in the words of the business: what a company gets, what it is protected from. One bullet or
one table row per rule, each with the ID of the rule or decision it applies.>

## ⚙️ How it works

```mermaid
flowchart LR
    caller[Caller] --> entry[Entry point]
    entry --> rule[Rule]
    rule --> store[(Storage)]
```

1. **<Step>.** <What happens, in the order it runs>, in [`<file>`](src/<package>/<file>.py).
2. **<Step>.** <...>

## 🕸️ Code graph

![graphify graph of <folder>](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected nodes are <the god nodes
that the command below printed when the phase ended>. The graphs are drawn when each phase ends, never by a ticket
(TKT-29), so this one shows the code as the last phase left it.

```bash
python3 .claude/scripts/docs/readmes.py graph --all
```

<!-- Until the folder's first phase ends, the image and the paragraph above are one line instead:
> No code graph: drawn when its phase ends (TKT-29). -->

## 📁 Structure

```text
<folder>/
├── pyproject.toml          # The uv package
├── src/<package>/
│   ├── models/             # <what>
│   └── service/            # <what>
└── tests/                  # Mirrors src/<package>/
```

## 🚀 Usage

<How a service, a developer or an operator uses it, with a short, real example.>

## ✅ Testing

```bash
uv run --package <package> pytest <folder>/tests -n 2
```

## 📖 Related documentation

- <Specification pages, design pages of `docs/technical/`, decisions.>

<p align="center"><sub>Part of <a href="<relative link to the root README>">SimpleERP</a>, the open-source, self-hosted, AI-native ERP · AGPL-3.0</sub></p>
