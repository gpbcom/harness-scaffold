<h1 align="center">📚 Documentation</h1>

<p align="center">
  <strong>Everything written about Harness-Scaffold, apart from the code: what to build, how to use it and how it was built.</strong>
</p>

This folder holds the documentation of **Harness-Scaffold**. It is not a code folder: it holds Markdown pages and no
source file, so its README has no badges and no code graph. Four kinds of document live here, and each is written and
checked in its own way. The rest of this page lists what each folder holds, so that a person can find a page without
opening them all.

> [!NOTE]
> **Status:** the specifications are written (their README holds the status board) and `tickets/` holds the folders of
> the tickets run so far, T0.05 to T5.16. The [user manual](manual/README.md) is written, and its
> tests run its commands. The [technical documentation](technical/README.md) holds three adapter pages.

## 📑 Table of contents

- [Overview](#-overview)
- [Business logic](#-business-logic)
- [How it works](#️-how-it-works)
- [Code graph](#️-code-graph)
- [Structure](#-structure)
- [Everything the folder holds](#-everything-the-folder-holds)

## 🔭 Overview

| Kind | Folder | Written by | For |
| --- | --- | --- | --- |
| Specifications | [`specs/`](specs/README.md) | The owner and Claude, to the templates of [`specs/_templates/`](specs/_templates/README.md) | The source of truth: a ticket states nothing the specifications or the roadmap do not state (TKT-8) |
| Ticket documents | [`tickets/`](tickets/README.md) | The ticket harness, one folder per roadmap ticket | The record of what each ticket planned, did and decided |
| User manual | [`manual/`](manual/README.md) | A person, in P9 | The people who install and use `hscaffold` |
| Technical documentation | [`technical/`](technical/README.md) | A person, from P9 (adapter pages already) | The people who extend the engine or run it |
| Harness design | [`harness/`](harness/rules/README.md) | The harness's owner | The person and the agents that run the tickets |
| Founding documents | [`INTERVIEW.md`](INTERVIEW.md), [`PAID-QUOTAS.md`](PAID-QUOTAS.md) | The owner and Claude | Why the project is shaped as it is, and what it costs to run |

The home page of the documentation site is [`index.md`](index.md), which names the version of the engine and points to
the manual and the technical documentation. The site also holds a Head-to-head section, built from
[`head-to-head/result.md`](head-to-head/result.md); the method page [`head-to-head/README.md`](head-to-head/README.md)
stays out of the site.

## 💼 Business logic

- **The specifications come first.** A feature is a use case, a business rule or a requirement, each with an ID
  (`UC-F1-07`, `BR-F11-04`, `REQ-T03-02`, `D21`). A ticket cites those IDs and states nothing else (TKT-8). The tickets
  and the code link back to them.
- **A ticket leaves a record.** Each roadmap ticket has its folder under [`tickets/`](tickets/README.md), so a reviewer,
  or a developer a year later, can see the plan, the choices and the evidence without asking.
- **The site only holds what a user reads.** The manual and the technical documentation are built into a site. The
  specifications, the tickets, the harness pages and the two founding documents are left out of it (see below), so they are
  linked from the site by absolute GitHub URLs.
- **A page is checked by a machine where it can be.** The next section says by what.

## ⚙️ How it works

```mermaid
flowchart LR
    Specs[specs/] -->|IDs cited by| Tickets[tickets/]
    Specs -->|checked by| SpecCheck[hscaffold spec check]
    Tickets -->|checked by| TicketChecks[ticket_refs, check_ticket, check_plan, ticket_tree docs, lessons, efficiency]
    Manual[manual/ and technical/] -->|built by| Mkdocs[mkdocs build --strict]
    Mkdocs --> Site[(site/, not committed)]
    Layout[tests/layout] -->|runs the build and reads the nav| Mkdocs
    Readmes[every README.md] -->|checked by| ReadmeCheck[readmes.py check]
```

1. **The specifications** are one page per item. A page has the sections of its template, in order, none blank.
   `hscaffold spec check` (the engine's own command, see [`src/hscaffold/module/spec/`](../src/hscaffold/module/spec/README.md))
   judges a specifications folder. The bootstrap harness's `check_ticket.py` resolves every ID that a ticket cites to its
   page, and `spec_ids.py` lists the IDs.
2. **The ticket documents** are written by agents and checked by scripts, file by file (see the
   [tickets README](tickets/README.md)): `ticket_refs.py check` and `check_ticket.py` for `TICKET.md`, `check_plan.py`
   for `PLAN.md`, `ticket_tree.py docs` for `EXPLAIN.md` and `IMPLEMENTATION.md`, `lessons.py check` for
   `LESSONS.md` and `efficiency.py check` for the `HARNESS-EFFICIENCY-P<n>.md` pages.
3. **The site** is built by `uv run mkdocs build --strict` from [`mkdocs.yml`](../mkdocs.yml) at the repository root
   (theme `material`, plugin `search`, its logo from [`assets/`](../assets/)). `docs_dir` is `docs`. `exclude_docs` leaves
   out every `README.md`, `/specs/`, `/tickets/`, `/harness/`, `/INTERVIEW.md`, `/BENCHMARK.md` (not written yet) and
   `/PAID-QUOTAS.md`. The navigation lists `index.md`, the thirteen manual pages and the technical index with its three
   adapter pages. No workflow publishes it yet: the pipeline is P9. [`tests/layout/`](../tests/layout/README.md)
   builds it in CI and fails on any warning, on a navigation that differs from the one planned, on a page that does not
   start with a title, and on a site that holds `specs/` or `tickets/`.
4. **The READMEs** of every folder are checked by `python3 .claude/scripts/docs/readmes.py check` (TKT-29). The four index
   READMEs of this folder (this page, [`manual/`](manual/README.md), [`technical/`](technical/README.md) and
   [`tickets/`](tickets/README.md)) keep the sections of the shape but have no badges and no graph, since they hold no
   code.

## 🕸️ Code graph

> No code graph: this folder holds documentation pages and no code, so graphify has nothing to draw.

## 📁 Structure

```text
docs/
├── README.md              # This page
├── index.md               # Home page of the documentation site
├── INTERVIEW.md           # The decisions of the founding interview (2026-12-03), not in the site
├── PAID-QUOTAS.md         # Every paying tool the project depends on and its limits (2026-12-06), not in the site
├── harness/               # How the ticket harness works, not in the site
│   ├── check-load.md      # The machine-wide queue of the heavy checks
│   ├── progress-report.md # The 2-minute progress report
│   └── rules/             # One page per TKT rule, tkt-1.md to tkt-36.md, and the index README.md
├── manual/                # The user manual: the chapters of the documentation site
├── demo/                  # The screencast's site page, its captions and its poster; the film is rendered by packaging/demo/
├── specs/                 # The specifications
│   ├── 00-vision/         # Vision, glossary and the roadmap with one page per phase
│   ├── 01-users/          # The personas
│   ├── 02-functional/     # F1 to F11: use cases, screens, business rules, data, flows
│   ├── 03-technical/      # T1 to T13: requirements and interfaces, and the repository layout
│   ├── 05-non-functional/ # Platforms, performance, reliability, security, privacy, accessibility, maintainability, licences
│   ├── 06-decisions/      # One page per decision, D1 onwards
│   ├── 07-questions/      # One page per open or answered question
│   └── _templates/        # One template per kind of page
├── technical/             # The technical documentation: the adapters so far
└── tickets/               # One folder per ticket, the lessons and the efficiency reports
```

## 🧾 Everything the folder holds

| Path | What it is |
| --- | --- |
| [`index.md`](index.md) | The site's home: "This site will hold the user manual and the technical documentation", with links to both and to the P9 phase page |
| [`INTERVIEW.md`](INTERVIEW.md) | The founding interview of 2026-12-03: the shape of the tool (an engine library plus generated configuration, Python with Rich and Typer, the `hscaffold` command, Apache-2.0), what it adapts to (language packs, Git hosts, project-management tools, AI coding tools) and how it works. The specifications' decisions D1 to D26 come from it |
| [`PAID-QUOTAS.md`](PAID-QUOTAS.md) | A study of 2026-12-06 of every tool that bills or limits the project: AI coding tools, GitHub Actions, other Git hosts, project-management tools, distribution and signing, the documentation site, QA containers. It reads the project's own GitHub runs and Claude Code calls, and says "not found" where a vendor gave no figure |
| [`harness/rules/`](harness/rules/README.md) | The full text of the TKT rules, one page each (Rule, Why, Check). The index every session loads is [`.claude/rules/tickets.md`](../.claude/rules/tickets.md); its README says how rules change and what they work on |
| [`harness/check-load.md`](harness/check-load.md) | Why the checks are queued (`HS_HEAVY_SLOTS`), after a day on which the machine's load reached 100 to 150 |
| [`harness/progress-report.md`](harness/progress-report.md) | The one template and two watches of the 2-minute report (TKT-9) |
| [`specs/`](specs/README.md) | The specifications. Its README holds the vision, the status board and the table of sections |
| [`demo/`](demo/index.md) | The site page of the screencast (REQ-T11-09): its scenes in order, each linked to its chapter of the manual, its video and its captions. The film and its GIF are rendered by [`packaging/demo/`](../packaging/demo/README.md) |
| [`manual/`](manual/README.md), [`technical/`](technical/README.md), [`tickets/`](tickets/README.md) | Described in their own READMEs |

<p align="center"><sub>Part of <a href="../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
