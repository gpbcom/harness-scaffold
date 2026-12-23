# 🎫 T1.09: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The adapter implements I-T05-01, keeps its templates in its own folder and imports no other adapter (REQ-T05-05, criterion 6 of [TICKET.md](TICKET.md)).
- Q9 (Cursor headless runs) is open, so no argument of the command line may be written (REQ-T05-05 criterion 5), yet a command is still built when the tool is installed.
- Q14 (Cursor, Grok Build, or both) is open, and the REQ-T13-09 paths are Proposed.
- What a tool lacks is reported, never dropped silently (REQ-T05-07).
- [`AGENT.md`](../../../AGENT.md) shape rules: one class per file, no module-level code, Pydantic models, `FileKind` fixed by the interface.
- Registration under `hscaffold.ai_tools` is T1.11's, not this ticket's.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Headless command while Q9 is open | Executable alone, prompt on stdin | Write the options the tool is believed to take | No model or tool list reaches the tool |
| [📜 D2](#d2) | Which folders to write while Q14 is open | Both `.cursor/` and `.grok/` | One of the two | Grok runs each hook twice |
| [📜 D3](#d3) | Kind of the MCP and config files | `PERMISSIONS` | A new MCP kind | The kind is less exact |
| [📜 D4](#d4) | Capabilities Cursor cannot honour | Three declared lacks, every tier on `default` | Pretend to support them | Lacks hold the tool back |
| [📜 D5](#d5) | Where the paths come from | `TEMPLATES` rows, then a per-kind fallback | Fallback only | Two sources to keep equal |
| [📜 D6](#d6) | Typing of parsed `templates.yaml` in tests | `Dict[str, str]` | `cast` or `isinstance` at each use | Trusts the file's shape |
| [📜 D7](#d7) | How the README shows the files and lacks | Tree and table | Flat table, sequence diagram | The lacks table can drift |

## <a id="d1"></a>📜 D1: Headless command while Q9 is open

**Chosen:** the executable alone with the prompt on stdin, and no version read · **Where:** [`cursor_adapter.py:217-234`](../../../src/hscaffold/adapters/ai/cursor/cursor_adapter.py#L217-L234) · **Source:** Planner

| Option | For | Against |
| --- | --- | --- |
| ✅ Executable alone, prompt on stdin | REQ-T05-05 criterion 5 requires no argument while Q9 is open, and criterion 3 and 4 still get a command | The model and the tool list are not sent |
| Write the arguments of the tool | Would honour tiers and tool limits | Invents a fact the specifications do not state (TKT-8) |

**Trade-off:** tiers and tool limits become lacks (D4).

**Revisit when:** Q9 is answered.

## <a id="d2"></a>📜 D2: Folders written while Q14 is open

**Chosen:** both `.cursor/` and `.grok/` · **Where:** [`cursor_adapter.py:78-92`](../../../src/hscaffold/adapters/ai/cursor/cursor_adapter.py#L78-L92) · **Source:** Planner

| Option | For | Against |
| --- | --- | --- |
| ✅ Both | The roadmap row says so | Grok reads both, so each hook runs twice (follow-up) |
| One of them | No duplicate | Picks an answer to Q14 nobody gave |

**Trade-off:** hook commands must be idempotent (REQ-T13-09 criterion 5).

**Revisit when:** Q14 is answered.

## <a id="d3"></a>📜 D3: Kind of the MCP and config files

**Chosen:** `PERMISSIONS` for `.cursor/mcp.json` and `.grok/config.toml` · **Where:** [`cursor_adapter.py:90-91`](../../../src/hscaffold/adapters/ai/cursor/cursor_adapter.py#L90-L91) · **Source:** Planner

| Option | For | Against |
| --- | --- | --- |
| ✅ `PERMISSIONS` | The conservative choice, with no change to the interface | Not exact for an MCP file |
| A new MCP kind | Exact | Changing the interface's enum is outside this ticket |

**Trade-off:** a loose kind for a smaller change.

**Revisit when:** the interface gains an MCP kind.

## <a id="d4"></a>📜 D4: Capabilities Cursor cannot honour

**Chosen:** structured output, tiers and tool limits reported as lacks, every tier on `default` · **Where:** [`cursor_adapter.py:93-124`](../../../src/hscaffold/adapters/ai/cursor/cursor_adapter.py#L93-L124) · **Source:** Planner

| Option | For | Against |
| --- | --- | --- |
| ✅ Declare the lacks | REQ-T05-07, and REQ-T05-07's one-model rule maps every tier to it | Reduced function |
| Claim the capabilities | Looks complete | Silent gap, against REQ-T05-07 |

**Trade-off:** each lack has a replacement (guard hooks, the deny list, parsing a JSON answer).

**Revisit when:** Q9 and the model names are settled.

## <a id="d5"></a>📜 D5: Where the paths come from

**Chosen:** `TEMPLATES` rows first, then a per-kind fallback · **Where:** [`cursor_adapter.py:154-181`](../../../src/hscaffold/adapters/ai/cursor/cursor_adapter.py#L154-L181) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Rows, then fallback | Files with the same kind and name in two folders are told apart, and any name of a kind gets a path | Two sources to keep equal |
| Fallback only | One source | Cannot place the `.grok/` variants |

**Trade-off:** the base `target_path` refuses CI and SKELETON first.

**Revisit when:** a kind is added to the interface.

## <a id="d6"></a>📜 D6: Typing of `templates.yaml` in tests

**Chosen:** `Dict[str, str]` · **Where:** [`test_templates_generation.py:26`](../../../tests/adapters/ai/cursor/templates/test_templates_generation.py#L26) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ `Dict[str, str]` | Shorter, and mypy accepts it | Trusts the shape; `test_templates_catalog` checks it separately |
| `typing.cast` at each use | Explicit | Repeated at each use |
| `isinstance` asserts | Checks the shape | Repeated at each use |

**Trade-off:** typing differs between the three test files.

**Revisit when:** a shared loader is written (follow-up).

## <a id="d7"></a>📜 D7: How the README shows the files and lacks

**Chosen:** a tree of the 13 files and a table of lacks · **Where:** [`README.md`](../../../src/hscaffold/adapters/ai/cursor/README.md) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Tree, and a table of lack against replacement | The tree mirrors the folder a reader opens, the table is easy to scan | The table duplicates `LACKS` and can drift |
| A flat table of files | Easy to compare | Repeats `templates.yaml` |
| A sequence diagram of the headless run | Shows the flow | Nothing to show while no argument is written |
| Prose bullets for the lacks | No duplication of structure | Harder to scan |

**Trade-off:** a README that can drift from the constant.

**Revisit when:** the lacks change.

## 🧐 Assumptions behind the choices

- Q9 open: supports [D1](#d1) and [D4](#d4).
- Q14 open: supports [D2](#d2).
- `FileKind` has no MCP kind: supports [D3](#d3).
- `grok` is the command line, from REQ-T05-05: supports [D1](#d1) and [D7](#d7).
- Typed test-only entries are accepted: supports [D6](#d6).
