# <a id="tkt-29"></a>TKT-29: Every README explains its folder like the root one, its graph drawn per milestone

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
- Code graph shows the folder's **graphify** graph, `.graphify/graph.svg`, drawn from its code without its tests with a
  pinned graphify, and stamped with the digest of its sources and its node count, then a paragraph that names its most
  connected nodes. **It is the only file drawn**: graphify's own report, `GRAPH_REPORT.md`, is never kept, since no
  Markdown file but `README.md` sits beside the code, and the command prints the most connected nodes for the README
  instead. When the graph is empty (no code, or only Terraform) or not drawn yet, the line `> No code graph: <why>`
  replaces the image. That line passes even beside a graph already drawn: no ticket touches the Code graph
  paragraph, so a README a ticket rewrote keeps it until the phase ends and `graph --all` writes the paragraph again
  (L-198).
- **The graphs are drawn only when a milestone ends** (a phase `P<n>`: every ticket of it merged, its milestone
  closed, TKT-30), once, for the whole repository: `python3 .claude/scripts/docs/readmes.py graph --all`
  (`MilestoneGraphs`) draws every missing or stale graph of a README folder, or of a folder that already shows one
  beside its README (`tests/e2e`), removes the `.graphify/` of a folder that has no README or no code any more, and
  prints the most connected nodes of each graph it drew; it exits 1 when one could not be drawn. **It ends about
  when its largest graph is drawn**: it draws the graphs several at once (half the processors, 4 at most), the
  largest first, and stops each graphify run past a time that grows with its graph (the layout's time grows with the
  square of its nodes), naming the folder whose graph it could not draw while it draws the others; so its caller runs
  it in the background and gives it no limit of its own (L-189). Step 7 of the
  `issue-run` skill runs it when its group finishes a phase (the `harness-efficiency` skill names it too), in a
  worktree of `origin/develop` on `feature/harness-graphs-P<n>`, writes the Code graph paragraph of each README drawn
  again from those nodes, checks that `readmes.py check` prints nothing, and publishes it with automerge (TKT-28).
  `readmes.py graph` draws nothing without `--all` or `--folder`. The start rule does not wait for the graphs: they
  hold no ticket of the next phase.
- **No ticket draws, commits or requires a graph.** A ticket that adds a package writes its README, and a ticket that
  changes a folder's code updates its README's prose; the planner gives that work to a `doc-writer` task, the reviewer
  reads the READMEs against the code, and `check_plan.py` wants a task owning each README above the plan's files (a
  container's excepted). But a `.graphify/` file is a derived file (`DerivedFiles.is_derived`, TKT-16): no plan needs
  to own one, `ticket_tree.py integrate` never applies one from a hand-off, `adopt` gives a README alone, `finish` and
  `fixup` leave every graph out of the commit (`ReadmeSources.GRAPH_PATHSPEC`), even one under a folder the ticket
  owns, and the changes table of `EXPLAIN.md` leaves it out too (TKT-14). `refresh`, `checks.py`, the pre-commit step
  (`tidy_staged.py`, TKT-13) and every other ticket command draw no graph. `readmes.py check` checks the shape only,
  never a graph's freshness, and the doc-writers leave the Code graph paragraph as it is. A stray graph edit in a
  ticket home stays uncommitted, and `develop`'s version wins when it changes (TKT-25). The tracked `.gitattributes`
  marks every `.graphify/` file `merge=binary -diff`, so git never merges nor diffs a graph's lines: a replay that
  meets a graph both sides changed conflicts on it at once and keeps `develop`'s copy, in seconds where the
  line-by-line merge of a graph of some 700,000 lines took more than 5 minutes (L-145).
- **The drawing is deterministic on every x86-64 machine**: the tools are pinned, NumPy included, and so are the maths
  (`GraphDrawer.environment`): NumPy runs its baseline kernels, OpenBLAS its `Nehalem` kernel on one thread. A GitHub
  runner had drawn `backend` as another picture (2026-12-03), since a layout of 500 nodes or more turns the last bit of
  a CPU's or a thread count's rounding into another picture. A fresh graph is never drawn again.
  `backend/models/importers.yaml`, generated and no code, never makes a graph stale.
- **A dependency bump never makes a graph stale.** graphify reads a `package.json` and labels each dependency with
  its range (`vue@3.5.46`), so a Dependabot pull request, which changes only ranges and locks, would make every
  front-end graph stale. The graph is drawn from, and its digest made of, each manifest with every range of its
  dependency blocks masked as `*` (`ReadmeSources.content`): a new or removed dependency still makes the graph stale,
  a new range does not. Lock files are never drawn.
- **A README deleted or moved by a ticket's uncommitted work is not reported missing.** The ticket's work is
  uncommitted (TKT-5), so git's index still lists the old path: the check reads the files on disk, skips a listed
  path that is no longer one, and finds a moved README at its new path as an untracked file.
- Nothing is invented (TKT-8): what the code does not do yet is said to come, with the phase or the ticket that brings
  it.

**Why:** the person asked on 2026-11-28 that every README added be as professional as the root one, with a graphify
graph, a Mermaid graph and prose explaining how it works, technical and business logic and tree. The READMEs of P0 were
from 7 to 126 lines, some a single sentence: a new developer, an operator or a reviewer opening a folder on GitHub
could not tell what it did, nor why. A graph drawn by hand goes stale; one stamped with the digest of its sources tells
when it has. Drawn by every ticket whose code it covered, the graphs cost more than they gave (L-144): each ticket home
held stray `.graphify/graph.svg` edits, the paragraph naming a graph's most connected nodes conflicted between the
tickets running at once in the shared checkout (L-126, L-139), a container's graph put those tickets behind one file
lock, a README given without its graph stopped the push runs of T2.13 and T5.16 at their gate (L-92), and T3.10's
refresh held `finish.lock` more than 100 minutes drawing graphs (L-142). On 2026-12-21 the person asked that the
graphify graphs be generated only at the end of each milestone `P<n>`, the product decision
[D57](../../specs/06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md), which the bootstrap
harness follows.

**Check:** the tests of `tests/harness/ticket_tree/graph/test_no_graph_in_a_ticket.py` (`integrate` applies no graph a
worker drew; a finish, on its head or behind `develop`, and a refresh run no graphify and commit no graph, a stray one
under a folder the ticket owns included), `tests/harness/ticket_tree/graph/test_graph_binary_merge.py` (every
`.graphify/` file is binary to git, and a replay keeps `develop`'s graph without merging its lines),
`tests/harness/docs/milestone/test_milestone_graphs.py` (`graph --all` draws every missing or stale graph with its most
connected nodes, never a fresh one, removes those no README shows, and
fails without `uvx`), `tests/harness/docs/milestone/test_milestone_graph_time.py` (the graphs are drawn at once, the
largest first, a hung graphify is stopped and named while the others are drawn, and its time grows with its graph), `tests/harness/docs/test_readmes_arguments.py` (`graph` draws nothing without `--all` or
`--folder`), `tests/harness/docs/test_readmes.py` (the shape, the diagram, a graph not drawn yet or stale that is no
problem of the check, and the root README left to its own shape, never judged by the folder one, L-199), `tests/harness/docs/drawer/` (NumPy and OpenBLAS draw with their baseline kernels on one thread,
and a drawing leaves the SVG and no report), `tests/harness/docs/test_readme_sources.py` (a deleted or moved README is
not reported missing), `tests/harness/docs/test_readme_manifests.py` (a dependency bump leaves a graph fresh, a new
dependency makes it stale), `tests/harness/tidy_staged/` (the pre-commit step draws no graph),
`tests/harness/layout/test_derived_files.py` (every `.graphify/` file is derived, and `refresh` draws none),
`tests/harness/check_plan/test_check_plan_shared_files.py` (a README needs an owner, its graph none) and
`tests/harness/ticket_tree/fixer_files/test_ticket_tree_adopt_readmes.py` (a README is given alone, a graph asked for
is derived) pass; `grep -n 'tkt-29' .claude/rules/tickets.md docs/harness/rules/tkt-29.md` finds the index entry and
the heading.
