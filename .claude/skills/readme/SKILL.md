---
name: readme
description: Write or update the README.md of a folder of SimpleERP (a service, a shared library, a front end, a package, an infra module, a pack, the plugins or the SDK) in the shape of the root README, with its Mermaid diagram and the prose of how it works (technical, business logic, tree), then check it (TKT-29); its graphify code graph is drawn only when the phase ends. Use whenever a ticket or a task adds or changes a folder that has a README, or adds a package.
---

# Write the README of a folder (TKT-29)

Every `README.md` of the repository, but the root one and those of `docs/`, `.claude/` and `.github/`, is written for
the people who open the folder on GitHub: a new developer, an operator, a reviewer, a curious user. It is as
professional as the root `README.md`, which is its model, and follows `templates/README.md` of this skill.

1. **Read before writing.** The folder's code (`src/`, `conf/`, `package.json`, `Chart.yaml`, `*.tf`), its tests, its
   `pyproject.toml`, the current README, the specification pages it delivers (`docs/specs/`, by their IDs), the design
   pages of `docs/technical/` and the decisions it applies (`Dnnn`). Nothing is invented: what the code does not do
   yet is said to come, with the phase or ticket that brings it, as the root README does (TKT-8).
2. **Never draw the graph during a ticket** (TKT-29). The graphs of every README folder are drawn only when a phase
   (milestone `P<n>`) ends, for the whole repository at once, by the step 7 of the `issue-run` skill:

   ```bash
   python3 .claude/scripts/docs/readmes.py graph --all
   ```

   It draws every missing or stale `<folder>/.graphify/graph.svg` with the pinned graphify (stamped with the digest
   of its sources and its node count), removes the graphs no README shows, and prints the most connected nodes (the
   god nodes) of each graph it drew, for the README. No report is kept: no Markdown file but `README.md` sits beside
   the code. It draws several graphs at once, the largest first, and stops a graphify run past a time that grows
   with its graph: run it in the background, with no `timeout` of your own. **During a ticket, leave every
   `.graphify/` folder and the Code graph paragraph that names the god nodes as they are**: `finish` commits no graph,
   and a paragraph changed by two tickets at once conflicts. A new folder's Code graph section says
   `> No code graph: drawn when its phase ends (TKT-29).` until then.
3. **Write the README** from `templates/README.md`, every section in its order:

   | Section | Holds |
   | --- | --- |
   | Header | Centred title with an emoji, badges for what the folder really uses, a one-paragraph pitch with the key words in bold, then a `> [!NOTE]` status callout: what exists, what comes next and when |
   | 📑 Table of contents | One link per section |
   | 🔭 Overview | What the folder is, who uses it, where it sits in SimpleERP (D438), and the specification IDs it delivers, each a link |
   | 💼 Business logic | The rules it enforces in business terms, with their IDs (`BR-F6-01`, `REQ-T01-01`, `Dnnn`): why a company needs them |
   | ⚙️ How it works | At least one Mermaid diagram (flowchart, sequence or class), then the mechanism step by step in the order it runs, each step linked to its file |
   | 🕸️ Code graph | `![...](.graphify/graph.svg)`, how to read it (node, colour, dashed edge), its god nodes as `readmes.py graph --all` printed them when the phase ended, and that it is drawn again when each phase ends. When the graph is empty or not drawn yet, a line `> No code graph: <why>` instead of the image |
   | 📁 Structure | The tree of the folder in a ```` ```text ```` block, one comment per entry |
   | Then, as they apply | 🚀 Usage, 🔧 Configuration, ✅ Testing, 📖 Related documentation, and a centred footer |

4. **Write it well:** plain British English (`initialise`, `behaviour`, `catalogue`), no em dashes, short sentences,
   tables where a reader compares, every file a relative link, every specification ID a link to its page. Keep what
   the current README says that is still true (commands, configuration tables).
5. **Check it:** `python3 .claude/scripts/docs/readmes.py check --folder <folder>` prints nothing when the sections,
   the diagram and the graph image, or the reason for none, are right. It never asks for a fresh graph: a ticket
   leaves the graphs stale until its phase ends. `tests/harness/docs/test_readmes.py` tests the check on sample trees.
