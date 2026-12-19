# <a id="tkt-29"></a>TKT-29: Every README explains its folder like the root one

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-29).

**Rule:**

- Every `README.md` of a folder (a service, a shared library, a front end, a package, an infra module, a pack,
  `plugins/`, `sdk/`, and every folder above them) is as professional as the root `README.md`: its header, its status
  callout, its table of contents, and the sections 🔭 Overview, 💼 Business logic, ⚙️ How it works, 🕸️ Code graph and
  📁 Structure, in this order, from the template of the `readme` skill (`.claude/skills/readme/`). The root README and
  those of `docs/`, `.claude/` and `.github/` are left out.
- Its prose explains how the folder works: the **technical** mechanism step by step, each step linked to its file; the
  **business logic**, the rules it enforces and why a company needs them, with the specification IDs; the
  **tree** of the folder. How it works holds at least one **Mermaid** diagram.
- Code graph shows the folder's **graphify** graph, `.graphify/graph.svg`, drawn from its code without its tests by
  `python3 .claude/scripts/docs/readmes.py graph --folder <folder>` with a pinned graphify, and stamped with the digest
  of its sources and its node count. **It is the only file drawn**: graphify's own report, `GRAPH_REPORT.md`, is never
  kept, since no Markdown file but `README.md` sits beside the code, and the command prints the most connected nodes
  for the README instead. When the graph is empty (no code yet, or only Terraform), the line
  `> No code graph: <why>` replaces the image.
- A ticket that adds a package writes its README; a ticket that changes a folder's code updates its README and
  redraws its graph. The planner gives that work to a `doc-writer` task, the reviewer reads the READMEs against the
  code, and the verifier's `checks.py` checks every README above a changed file (`readmes`).
- **A container folder's graph is redrawn at integration, not by the ticket's tasks** (TKT-16, D576). A container
  folder is a README folder above other README folders that holds no project of its own (`backend`, `backend/shared`,
  `frontend`, `frontend/packages`, `infra`, `packs`...). Its `.graphify/` belongs to no ticket: `checks.py` redraws
  it in its clean tree, and `finish` commits it redrawn from the ticket's own files. A ticket still updates a
  container's README text when its prose changes. **The same refresh redraws the stale graph of every README folder
  above the ticket's changes**, a leaf's too, and the git pre-commit hook does it for a commit made by hand (TKT-13),
  so a stale graph never costs a review round. **`ticket_tree.py integrate`, `prepare` and `follow-develop` redraw no
  graph** (L-130): they format the files and write `importers.yaml` again, since a graph drawn at a wave is made stale by the next wave of any
  running ticket, and a large package's graph takes minutes to draw.
- **The task that owns a project's README owns its graph too**, in the plan (`check_plan.py`) and at run time:
  `ticket_tree.py adopt`, which gives a blocked task a README no task owns, gives it the `.graphify/graph.svg` of the
  same folder, and refuses the README when another task or another open ticket holds one of them (L-92). A container's README is given alone, since its graph is derived.
- **CI checks every graph outside the harness** (job `graphs` of `ci.yml`, on every run whatever changed):
  `readmes.py check` on every README, then `readmes.py verify --changed`, which redraws each graph the change reaches
  with the pinned graphify and compares it byte for byte with the committed one (`GraphVerifier`), and writes the
  committed one back. The stamp only proves a graph was drawn from the code as it is; the redraw also refuses a graph
  edited by hand or drawn by another graphify. The drawing is deterministic on every x86-64 machine: the tools are
  pinned, NumPy included, and so are the maths (`GraphDrawer.environment`): NumPy runs its baseline kernels, OpenBLAS
  its `Nehalem` kernel on one thread. A GitHub runner had drawn `backend` as another picture (2026-12-03), since a
  layout of 500 nodes or more turns the last bit of a CPU's or a thread count's rounding into another picture. A graph file reaches only its own folder, never the containers above it.
  `backend/models/importers.yaml`, generated and no code, never makes a graph stale.
- **A dependency bump never makes a graph stale.** graphify reads a `package.json` and labels each dependency with
  its range (`vue@3.5.46`), so a Dependabot pull request, which changes only ranges and locks and cannot redraw a
  graph, failed CI on every front-end graph. The graph is drawn from, and its digest made of, each manifest with every
  range of its dependency blocks masked as `*` (`ReadmeSources.content`): a new or removed dependency still makes the
  graph stale, a new range does not. Lock files are never drawn.
- **A README deleted or moved by a ticket's uncommitted work is not reported missing.** The ticket's work is
  uncommitted (TKT-5), so git's index still lists the old path: the check reads the files on disk, skips a listed
  path that is no longer one, and finds a moved README at its new path as an untracked file.
- Nothing is invented (TKT-8): what the code does not do yet is said to come, with the phase or the ticket that brings
  it.

**Why:** the person asked on 2026-11-28 that every README added be as professional as the root one, with a graphify
graph, a Mermaid graph and prose explaining how it works, technical and business logic and tree. The READMEs of P0 were
from 7 to 126 lines, some a single sentence: a new developer, an operator or a reviewer opening a folder on GitHub
could not tell what it did, nor why. A graph drawn by hand goes stale; one stamped with the digest of its sources tells
when it has. A container's graph is drawn from the code of every package below it, so every ticket that changes code
made it stale: owned by each ticket's `doc-writer`, it put the tickets of the shared checkout behind one file lock,
and redrawn in the shared checkout it carried the other tickets' uncommitted code. The push runs of T2.13 and T5.16
stopped at their gate, after the person's review, because a review fix had been given a README without its graph. On 2026-12-01 the Dependabot pull
requests #994 (`@types/node`) and #995 (TypeScript) failed the repository tests on the front-end graphs, made stale
by a version range alone.

**Check:** `tests/harness/docs/verify/` (a graph edited by hand or missing fails with the command, the committed one
is written back, a change reaches only the folders above it), `tests/harness/docs/drawer/` (NumPy and OpenBLAS draw
with their baseline kernels on one thread, and a drawing leaves the SVG and no report) and `tests/ci/workflows/test_ci_workflow.py` (the
`graphs` job checks then verifies on every run) pass; `python3 .claude/scripts/docs/readmes.py check` prints nothing;
the tests of
`tests/harness/docs/test_readmes.py` (the shape, the diagram, a missing, stale or empty graph, and every README of the
repository), `tests/harness/docs/test_readme_sources.py` (a deleted or moved README is not reported missing),
`tests/harness/docs/test_readme_manifests.py` (a dependency bump leaves a graph fresh, a new dependency makes it stale)
and of `tests/harness/checks/gaps/test_checks_readmes.py` (the READMEs above a changed file are checked),
`tests/harness/layout/test_derived_files.py` (the container folders, their graphs derived and redrawn when stale),
`tests/harness/checks/derived/test_checks_derived.py` (`checks.py` writes them again in its clean tree)
`tests/harness/ticket_tree/fixer_files/test_ticket_tree_adopt_graphs.py` (a README is given to a task with its graph)
and `tests/harness/ticket_tree/derived/test_ticket_tree_derived.py` (`integrate` and `finish` write the derived
files) pass; `grep -n 'tkt-29' .claude/rules/tickets.md docs/harness/rules/tkt-29.md` finds the index entry and the heading.
