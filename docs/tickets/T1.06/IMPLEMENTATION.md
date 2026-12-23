# 🎫 T1.06: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The adapter extends the interface of T1.05 and passes the contract suite unchanged, found by id through an entry point ([TICKET.md](TICKET.md), [PLAN.md](PLAN.md)).
- Data names are kebab-case and Python names snake_case (D38, [AGENT.md](../../../AGENT.md)).
- The global scope never holds what belongs to one repository (BR-F3-05).
- Nothing at module level and no `@classmethod` in `src/` ([AGENT.md](../../../AGENT.md)).
- The engine has no catalogue base class yet, so the adapter's data cannot live in YAML ([PLAN.md](PLAN.md)).
- Q10 (the form of the hooks) is open and T1.11 owns the settings merge.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Build backend and group name | hatchling, group `hscaffold.ai-tools` | Rename the group to suit uv_build | A new build tool |
| [📜 D2](#d2) | How the adapter is found | Entry point  | Register at runtime | Reinstall to see a new adapter |
| [📜 D3](#d3) | What the global scope writes | Agents and skills only | Also the instructions and settings | Less is installed globally |
| [📜 D4](#d4) | Hooks and permissions file | One settings file, listed once as permissions | Two manifest entries | Hooks sit under the permissions kind |
| [📜 D5](#d5) | Where the adapter's data lives | ClassVars of the class | A YAML catalogue | Data in Python for now |
| [📜 D6](#d6) | Where `file_in_force` and `scope_folder` live | Public on the adapter only | Lift them to the base class | Copies in the next adapters unless lifted |
| [📜 D7](#d7) | Missing `claude` | Base class report and refusal | A list from `lacks()` | No install command given |
| [📜 D8](#d8) | Creating the global root | `_missing_folders` goes up to any existing folder | Create `~/.claude` in the adapter | Changes a shared step |
| [📜 D9](#d9) | README drawing | Class diagram plus four numbered steps | A flowchart or a sequence diagram | Some repetition |
| [📜 D10](#d10) | Forbidden actions | Declared only | Enforce them here | Nothing stops an action yet |

## <a id="d1"></a>📜 D1: Build backend and group name

**Chosen:** hatchling, keeping `hscaffold.ai-tools` · **Where:** [`pyproject.toml:14-25`](../../../pyproject.toml#L14-L25) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ hatchling | Keeps the hyphen as D38 and I-T05-01 write it. The wheel contents are unchanged. | Changes the build backend of the project |
| Rename to `hscaffold.ai_tools` | Keeps uv_build | Breaks D38 and the group written in I-T05-01 |

**Trade-off:** a different build tool for the specified name.

**Revisit when:** uv_build accepts a hyphen in an entry-point group (open point: the reason uv_build refused it is not recorded).

## <a id="d2"></a>📜 D2: How the adapter is found

**Chosen:** an entry point, [`pyproject.toml:14-15`](../../../pyproject.toml#L14-L15) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Entry point | The registry finds it by id, as I-T05-01 requires | The package must be reinstalled to see a new adapter |
| Register at runtime in the registry code | No reinstall | Not what I-T05-01 requires |

**Trade-off:** a reinstall per new adapter.

**Revisit when:** the specification changes how adapters are found.

## <a id="d3"></a>📜 D3: What the global scope writes

**Chosen:** agents and skills only, [`_files`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L179) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Agents and skills | TICKET.md criterion 3 and BR-F3-05. The generic global instructions are Proposed. | Global kinds `instructions` and `command` are declared but write nothing |
| Also the instructions and settings | A fuller global install | Repository-only content would reach the global scope. Settings merge key by key is T1.11's. |

**Trade-off:** conservative global install.

**Revisit when:** the global instructions are decided, or T1.11 lands.

## <a id="d4"></a>📜 D4: Hooks and permissions file

**Chosen:** one settings file, listed once as permissions, [`claude_code_adapter.py:170-171`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L170-L171) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ One entry | Claude Code keeps both in one file, and a duplicate path raises SEManifestDuplicatePath | The hooks kind has no entry of its own |
| Two entries | One per kind | Duplicate manifest path |

**Trade-off:** the `permissions` object stays empty until T1.11. The hooks stay at project scope until Q10 is decided.

**Revisit when:** T1.11 or Q10.

## <a id="d5"></a>📜 D5: Where the adapter's data lives

**Chosen:** ClassVars, [`claude_code_adapter.py:59-136`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L59-L136) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ ClassVars | The engine has no `YamlCatalog` base yet. Nothing at module level. | AGENT.md prefers YAML catalogues for data |
| YAML catalogue | Follows AGENT.md | No loader exists yet |

**Trade-off:** data in Python.

**Revisit when:** a catalogue base class exists.

## <a id="d6"></a>📜 D6: Where `file_in_force` and `scope_folder` live

**Chosen:** public on the adapter, [`claude_code_adapter.py:447-485`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L447-L485) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ On the adapter | [`ai_tool_adapter.py`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py) is outside this ticket's areas | The next four adapters would copy them |
| Base class | One definition (AGENT.md: similar logic written once) | Changes T1.05's file |

**Trade-off:** a temporary duplication risk, listed as a follow-up.

**Revisit when:** T1.07 starts.

## <a id="d7"></a>📜 D7: Missing `claude`

**Chosen:** `check_available` reports not installed, and `headless_command` raises `SEAdapterHeadlessUnavailable` · **Source:** PLAN.md, K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Base class behaviour | Matches the code. `lacks()` returns nothing ([`claude_code_adapter.py:392-398`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L392-L398)). | No list of what is missing |
| A list from `lacks()` | A richer report | Nothing to put in it, and no install command is specified |

**Trade-off:** the action text is only "Install Claude Code and sign in."

**Revisit when:** a specification names an install command.

## <a id="d8"></a>📜 D8: Creating the global root

**Chosen:** drop the stop at the scope root, [`generation.py:128`](../../../src/hscaffold/managed/generations/generation.py#L128) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Create any missing parent | A first global install writes `~/.claude` at once | Edits a shared step. Only the adapter's installation tests cover it. |
| Create it in the adapter | The change stays in this ticket | The adapter writes nothing itself. Open point: no worker recorded this alternative. |

**Trade-off:** a managed step changed outside the adapter folder.

**Revisit when:** the follow-up tests on `Generation` are written.

## <a id="d9"></a>📜 D9: README drawing

**Chosen:** a class diagram plus four numbered steps · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Class diagram and steps | Shows what the adapter extends and uses, and keeps the order of the code | Some repetition with Business logic |
| A flowchart of the steps | Simpler | Hides the classes |
| A sequence diagram of a headless run | Shows the run | Hides the files and scopes |

**Trade-off:** one diagram error is left (`Path` for `Optional[Path]`), in the follow-ups.

**Revisit when:** more adapters share the diagram.

## <a id="d10"></a>📜 D10: Forbidden actions

**Chosen:** declared only, [`forbidden_actions`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L439) · **Source:** reviewer assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Declare | REQ-T08-04 is not this ticket's. The README claims nothing more (TKT-8). | Nothing stops an action |
| Enforce here | Safer | Out of scope, no specification of how |

**Trade-off:** the list is data until a guard reads it.

**Revisit when:** T1.11, REQ-T08-04 or P5.

## 🧐 Assumptions behind the choices

- Enforcement of the forbidden actions is deferred: supports [D10](#d10).
- The hook commands are Proposed while Q10 is open: supports [D3](#d3) and [D4](#d4).
