# 🎫 T9.44: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Each agent kind and skill is held once and rendered for every tool, and a field or setting a tool cannot hold is a reported lack ([TICKET.md](TICKET.md), criteria 1 to 4 and 11).
- Overrides made before this ticket apply unchanged at the same paths ([TICKET.md](TICKET.md), criterion 6; [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- The agent pack's data is in `conf/app.yaml` and its bodies under `conf/templates/` ([D56](../../specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)).
- The neutral packs name no provider, tool or model ([REQ-T05-09](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md)).
- Layers go from `command` down to `model`, and similar logic is written once ([`AGENT.md`](../../../AGENT.md)).
- The preview and generation of the shipped templates stay under 5 seconds ([performance](../../specs/05-non-functional/performance.md#measure)). No timing of this change is recorded in the ticket.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where agents and skills come from | One neutral pack, rendered by code | Per-tool templates | Tool formats live in Python |
| [📜 D2](#d2) | One place to render a file | `AdapterFileRender` | Each call site renders | One more engine class |
| [📜 D3](#d3) | How neutral overrides fit | Applied first, hidden from tool targets | Ordinary override targets | A neutral override nobody reads stays silent |
| [📜 D4](#d4) | What a pinned pack does | Replaces kinds of `default` | Replace or extend | No extension yet |
| [📜 D5](#d5) | Which kinds the pack holds | Seven | The thirteen of the old templates | Six kinds are no longer rendered |
| [📜 D6](#d6) | How side effects are stated and enforced | A flag, a new capability, a derived lack | Setting written in each template | Claim commands read as side-effect free |
| [📜 D7](#d7) | Codex's person-only setting | One policy file per skill | Front matter key | Extra files in the project |
| [📜 D8](#d8) | Naming Claude Code's question tool | `finish_file` override | Name it in the neutral body | Tied to one template id |
| [📜 D9](#d9) | Where the note goes | A separate section | A bullet under "How to ask" | The rule sits apart |
| [📜 D10](#d10) | Echo adapter in tests | Override `agent_files` only | Also override `skill_files` | None of note |
| [📜 D11](#d11) | Which skill files the safety scan reads | `skill/*/SKILL.md` | Every file of the skill folder | Other files would be missed |
| [📜 D12](#d12) | Check that skills are scanned | File named `SKILL.md` | Keep the `skills` path check | An assertion line is edited |
| [📜 D13](#d13) | Invocation lack in the sample adapter | A row of `LACKS` | Derive it in the base | The row is explicit |
| [📜 D14](#d14) | Optional agent in tests | `assert agent is not None` | `typing.cast` | A repeated line |
| [📜 D15](#d15) | Mixed test values for a skill | `Dict[str, JsonValue]` | Keywords, or `type: ignore` | A few more lines |
| [📜 D16](#d16) | Building the side-effect stub command | `model_validate` with the alias | Unpacked keyword | mypy no longer checks field names there |
| [📜 D17](#d17) | Signatures on the interface page | Source order | Alphabetical | Cosmetic |
| [📜 D18](#d18) | Where the README prose goes | End of "How it works" | A new heading | Less discoverable |
| [📜 D19](#d19) | What the README prose describes | The adapter's code | Vendor practice from memory | Less vendor detail |
| [📜 D20](#d20) | One shared README block or one each | One each | Shared table | Repeated sentences |
| [📜 D21](#d21) | Lacks paragraph in each section | Kept | Dropped or moved | A line repeated six times |
| [📜 D22](#d22) | README diagrams | Match each adapter | One copied diagram | Diagrams differ |
| [📜 D23](#d23) | Wrong OpenCode bullet | Deleted | Rewritten | Less text on commands |
| [📜 D24](#d24) | The folder README of the adapters | No duplicate paragraphs | Duplicate them | Detail is one level down |

## <a id="d1"></a>📜 D1: Where agents and skills come from

**Chosen:** one neutral definition per kind and skill, rendered by each adapter in code · **Where:** [`src/hscaffold/extension/adapter/ai/tool.py:993`](../../../src/hscaffold/extension/adapter/ai/tool.py#L993) · **Source:** plan, K14, K15, K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Neutral pack, `render_agent()` with per-adapter overrides | Meets criteria 1, 2 and 5; a new adapter inherits the base format | Each special format is Python, for example [`src/hscaffold/extension/adapter/ai/codex/codex.py:352`](../../../src/hscaffold/extension/adapter/ai/codex/codex.py#L352) |
| Keep the per-tool templates | Each format readable as a file | A change to an agent is made once per tool, and one override cannot reach every tool |

**Trade-off:** the tool formats moved from template files into code, which is the price of one source.

**Revisit when:** a tool needs a format that a short method cannot write.

## <a id="d2"></a>📜 D2: One place to render an adapter file

**Chosen:** `AdapterFileRender`, used by upgrade and init · **Where:** [`src/hscaffold/engine/managed/render/render.py:131`](../../../src/hscaffold/engine/managed/render/render.py#L131) · **Source:** plan, K19 and K27

| Option | For | Against |
| --- | --- | --- |
| ✅ One engine class | Upgrade and init give the same bytes; D36 asks similar logic once | One more class and folder |
| Each call site renders, as before with `TemplateRenderer` | No new class | Agents, overrides and shaping written twice |

**Trade-off:** an extra indirection for a single answer to "what does this file hold". The listing uses the shipped pack ([`src/hscaffold/extension/adapter/ai/tool.py:867`](../../../src/hscaffold/extension/adapter/ai/tool.py#L867)) while the render uses the resolved one. This agrees because a pinned pack adds no kind.

**Revisit when:** a pinned pack may add kinds (see [D4](#d4)): the listing must then use the resolved pack.

## <a id="d3"></a>📜 D3: How the neutral overrides fit the override folder

**Chosen:** apply them to the neutral source, and keep `agent` and `skill` paths out of the tool targets · **Where:** [`src/hscaffold/engine/managed/override/override.py:623`](../../../src/hscaffold/engine/managed/override/override.py#L623) · **Source:** plan, K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Neutral paths hidden from targets and merge | Per-tool overrides apply unchanged, after the neutral ones | An agent override changes the instructions only, see [`src/hscaffold/engine/managed/override/neutral/neutral.py:97`](../../../src/hscaffold/engine/managed/override/neutral/neutral.py#L97) |
| Treat them as ordinary targets | No special case | They would name no file of a tool |

**Trade-off:** open point: `neutral_targets()` and `applied()` ([`src/hscaffold/engine/managed/override/neutral/neutral.py:132`](../../../src/hscaffold/engine/managed/override/neutral/neutral.py#L132)) have no caller under `src/` in this diff, so a neutral override whose name matches no kind or skill is not reported.

**Revisit when:** the doctor or the preview should list unused neutral overrides.

## <a id="d4"></a>📜 D4: What a pinned agent pack does

**Chosen:** it replaces the definitions of the kinds that `default` holds, in lock order · **Where:** [`src/hscaffold/model/core/agent/pack/pack.py:115`](../../../src/hscaffold/model/core/agent/pack/pack.py#L115) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Replacement only | Criterion 8 asks it; the file list stays fixed | A kind only the pinned pack holds is left out |
| Extension, merged three ways | REQ-T05-15 criterion 8 mentions it | It is REQ-T06-26, which T9.45 builds |

**Trade-off:** extension waits for T9.45.

**Revisit when:** T9.45 is built.

## <a id="d5"></a>📜 D5: Which kinds the pack holds

**Chosen:** planner, reviewer, explainer, implementer, test-writer, frontend-implementer and doc-writer · **Where:** [`src/hscaffold/conf/app.yaml:7401`](../../../src/hscaffold/conf/app.yaml#L7401) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Kinds a shipped workflow pack runs or a plan gives a task | Criterion 7 | efficiency-analyst, integrator, ticket-writer, scribe, verifier and runner are no longer rendered |
| Every kind of the old templates | No file disappears on upgrade | Renders kinds nothing can call |

**Trade-off:** projects lose six agent files at their next upgrade, which the preview shows.

**Revisit when:** a shipped pack or plan calls one of the six.

## <a id="d6"></a>📜 D6: How side effects are stated and enforced

**Chosen:** `side-effects` in each command and skill, the capability `skill-invocation`, and a lack derived by the base · **Where:** [`src/hscaffold/extension/adapter/ai/tool.py:1044`](../../../src/hscaffold/extension/adapter/ai/tool.py#L1044) · **Source:** plan, K13, K15, K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Neutral flag turned into each tool's setting | One statement per skill, lack reported without a row in each adapter | The neutral line must be stripped from the rendered file |
| Write the tool's setting in each template | No stripping | There are no per-tool skill templates any more |

**Trade-off:** the flag is true for `board-release`, `board-publish`, `tickets-approve`, `board-create` and `board-prune`, and false for the claim commands, although they change the assignee on the host. This reading is a follow-up in [EXPLAIN.md](EXPLAIN.md).

**Revisit when:** the owner says whether claims count.

## <a id="d7"></a>📜 D7: Codex's person-only setting

**Chosen:** one extra policy file per side-effect skill or command · **Where:** [`src/hscaffold/extension/adapter/ai/codex/codex.py:291`](../../../src/hscaffold/extension/adapter/ai/codex/codex.py#L291) · **Source:** plan assumption, K21

| Option | For | Against |
| --- | --- | --- |
| ✅ Policy file from [`src/hscaffold/conf/templates/adapter/ai/codex/policy.yaml`](../../../src/hscaffold/conf/templates/adapter/ai/codex/policy.yaml) | It is where the plan says Codex reads the setting; a policy is not a skill template | One more file per skill, listed as kind skill |
| The base front-matter setting | No extra file | The plan names no such key for Codex |

**Trade-off:** more managed files in a Codex project.

**Revisit when:** Codex accepts the setting in the skill's front matter.

## <a id="d8"></a>📜 D8: Naming Claude Code's question tool

**Chosen:** `ClaudeCodeAdapter.finish_file` calls the base, then appends the note to the interview skill · **Where:** [`src/hscaffold/extension/adapter/ai/claude/claude.py:393`](../../../src/hscaffold/extension/adapter/ai/claude/claude.py#L393) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ Adapter override | The neutral pack stays free of tool names; the base is unchanged | Tied to the template id `skill/interview` |
| Name the tool in the neutral body | Simplest | Breaks REQ-T05-09 |
| A generic per-adapter question-tool hook | Other tools could use it | Only one adapter needs it in this ticket |

**Trade-off:** one hard-coded template id.

**Revisit when:** a second adapter needs a tool named in a skill.

## <a id="d9"></a>📜 D9: Where the Claude Code note goes

**Chosen:** a separate `## Claude Code` section at the end · **Where:** [`src/hscaffold/extension/adapter/ai/claude/claude.py:95`](../../../src/hscaffold/extension/adapter/ai/claude/claude.py#L95) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate section | Does not depend on the body's headings, so an overridden body still gets it | Sits apart from the other asking rules |
| A bullet under "How to ask" | Reads with the other rules | Fails if an override renames or removes the heading |

**Trade-off:** placement for robustness.

**Revisit when:** skills get fixed, guaranteed headings.

## <a id="d10"></a>📜 D10: The echo adapter of the lifecycle tests

**Chosen:** override only `agent_files` to return nothing · **Where:** [`tests/module/lifecycle/echo.py:85`](../../../tests/module/lifecycle/echo.py#L85) · **Source:** K32

| Option | For | Against |
| --- | --- | --- |
| ✅ Override `agent_files` only | It has no skills capability, so `skill_files` already returns nothing | None of note |
| Also override `skill_files` | Symmetry | Dead code |
| Remove the agents capability | No override | Changes what the doctor and lifecycle tests see |

**Trade-off:** none of weight.

**Revisit when:** the echo adapter gains the skills capability.

## <a id="d11"></a>📜 D11: Which skill files the safety scan reads

**Chosen:** add the glob of `SKILL.md` files to the adapter files, and fail if it finds none · **Where:** [`tests/engine/managed/generation/scan/test_shipped.py:39`](../../../tests/engine/managed/generation/scan/test_shipped.py#L39) · **Source:** K32

| Option | For | Against |
| --- | --- | --- |
| ✅ `SKILL.md` only | What the brief asked; the adapter glob stays for hooks and settings | Another file added to a skill folder is not scanned |
| Every file under the skill templates | Covers later files | Beyond the brief |
| Replace the adapter glob | One glob | Loses the hook and settings files |

**Trade-off:** narrower cover for the brief's scope.

**Revisit when:** a skill folder holds a second file.

## <a id="d12"></a>📜 D12: How the test knows skills are scanned

**Chosen:** look for a file named `SKILL.md` · **Where:** [`tests/engine/managed/generation/scan/test_shipped.py:55`](../../../tests/engine/managed/generation/scan/test_shipped.py#L55) · **Source:** K32

| Option | For | Against |
| --- | --- | --- |
| ✅ File name | Same expectation, nothing exempted | An assertion line is edited, which a reviewer should confirm |
| Keep the `skills` path part | No edit | No shipped file matches since the skills moved |

**Trade-off:** an edited assertion.

**Revisit when:** skills stop being named `SKILL.md`.

## <a id="d13"></a>📜 D13: The invocation lack in the sample adapter of the guide

**Chosen:** a row of the sample's `LACKS`, with the counts of the prose updated · **Where:** [`docs/technical/guides/adapter.md:276`](../../../docs/technical/guides/adapter.md#L276) · **Source:** K32

| Option | For | Against |
| --- | --- | --- |
| ✅ Explicit row | The base derives it only for adapters that run skills or commands; the change stays in the guide | One more row |
| Give the sample the setting and capability | No lack | A larger sample |
| Derive it in the base for adapters with no command form | No row | Changes the base class |

**Trade-off:** explicit over derived.

**Revisit when:** the base rule for the derived lack changes.

## <a id="d14"></a>📜 D14: The optional agent in the Claude Code tests

**Chosen:** `assert agent is not None` before `render_agent` · **Where:** [`tests/extension/adapter/ai/claude/claude/settings/conftest.py:81`](../../../tests/extension/adapter/ai/claude/claude/settings/conftest.py#L81), [`tests/extension/adapter/ai/claude/claude/test_files.py:142`](../../../tests/extension/adapter/ai/claude/claude/test_files.py#L142), [`tests/extension/adapter/ai/claude/claude/test_installation.py:33`](../../../tests/extension/adapter/ai/claude/claude/test_installation.py#L33) · **Source:** K20 and its fix

| Option | For | Against |
| --- | --- | --- |
| ✅ Assert | Fails clearly if a kind is missing; the pinned interface is unchanged | The line is repeated three times |
| `typing.cast` | One expression | Fails later and less clearly |
| Make `AgentPack.agent()` non-optional | No narrowing | Changes a pinned interface outside the task |

**Trade-off:** repetition for a clear failure.

**Revisit when:** a source caller needs a non-optional lookup.

## <a id="d15"></a>📜 D15: Mixed values for a test skill

**Chosen:** a variable typed `Dict[str, JsonValue]`, then unpacked into `a_skill` · **Where:** [`tests/model/core/skill/definition/test_definition.py:43`](../../../tests/model/core/skill/definition/test_definition.py#L43) · **Source:** K02 and its fix

| Option | For | Against |
| --- | --- | --- |
| ✅ Typed dictionary | The helper keeps its signature, no error is suppressed | A few more lines |
| Keywords and an unpacked literal for `side-effects` | Shorter | Mixes two forms |
| `type: ignore` | Shortest | Suppresses the check |

**Trade-off:** length for type safety.

**Revisit when:** not expected.

## <a id="d16"></a>📜 D16: Building the stub command with side effects

**Chosen:** `HarnessCommand.model_validate` with the key `side-effects` · **Where:** [`tests/extension/adapter/ai/tool/agent/pack_ai_tool.py:71`](../../../tests/extension/adapter/ai/tool/agent/pack_ai_tool.py#L71) · **Source:** K06 and its fix

| Option | For | Against |
| --- | --- | --- |
| ✅ `model_validate` | As the catalogue file is read | mypy no longer checks the field names here; unknown keys are still refused at run time |
| Unpack the key into the constructor, or `type: ignore` | Constructor call | mypy checks the unpacked value against every parameter, or is silenced |
| Change the model's alias setup | `side_effects=` passes mypy | Outside the task and the pinned interface |

**Trade-off:** run-time checking in one test helper.

**Revisit when:** the model's alias setup changes.

## <a id="d17"></a>📜 D17: Order of the signatures on the interface page

**Chosen:** the order of the source, before `templates()` · **Where:** [`docs/technical/interfaces/ai-tool.md:78`](../../../docs/technical/interfaces/ai-tool.md#L78) · **Source:** K28

| Option | For | Against |
| --- | --- | --- |
| ✅ Source order | Reads like the class; the test compares sets | Not searchable by alphabet |
| Alphabetical, or a second code block | Easier lookup | Splits or reorders what the class keeps together |

**Trade-off:** cosmetic.

**Revisit when:** the test starts to compare order.

## <a id="d18"></a>📜 D18: Where the adapter README prose goes

**Chosen:** a paragraph at the end of each "How it works" section · **Where:** [`src/hscaffold/extension/adapter/ai/claude/README.md:191`](../../../src/hscaffold/extension/adapter/ai/claude/README.md#L191) · **Source:** K28

| Option | For | Against |
| --- | --- | --- |
| ✅ Inside the section | No table of contents change, small diff | Less discoverable |
| A new heading, or a README rewrite | Easier to find | A larger diff |

**Trade-off:** discoverability for a small diff. The final pages show the block under the heading "Agents and skills from the neutral packs".

**Revisit when:** the READMEs are reshaped.

## <a id="d19"></a>📜 D19: What the adapter READMEs describe

**Chosen:** each tool's rendering as its code writes it · **Where:** [`src/hscaffold/extension/adapter/ai/codex/README.md:119`](../../../src/hscaffold/extension/adapter/ai/codex/README.md#L119) · **Source:** K28

| Option | For | Against |
| --- | --- | --- |
| ✅ From the code | Grounded, checkable | Less detail about vendor formats |
| From memory of the vendors' practice | Richer | Not verifiable here (TKT-8) |

**Trade-off:** less vendor detail.

**Revisit when:** vendor formats are recorded in the specifications.

## <a id="d20"></a>📜 D20: One shared block or one block per adapter

**Chosen:** one block and diagram per adapter · **Where:** [`src/hscaffold/extension/adapter/ai/cursor/README.md:154`](../../../src/hscaffold/extension/adapter/ai/cursor/README.md#L154) · **Source:** K28, after review

| Option | For | Against |
| --- | --- | --- |
| ✅ Per adapter | Each claim matches that adapter's code, as the reviewer asked | Some sentences repeat |
| A shared table | Written once | A reader of one folder must look elsewhere |
| Delete the blocks and link to the code | Nothing to drift | The README no longer explains its folder |

**Trade-off:** repetition for accuracy.

**Revisit when:** the copies drift apart.

## <a id="d21"></a>📜 D21: The lacks paragraph in each section

**Chosen:** keep it, after the diagram · **Where:** [`src/hscaffold/extension/adapter/ai/codex/README.md:140`](../../../src/hscaffold/extension/adapter/ai/codex/README.md#L140) · **Source:** K28

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep it | Keeps the requirement links for the reader | The same line in several files |
| Drop it, or move it into the closing paragraph | Less repetition | Loses or buries the links |

**Trade-off:** one repeated line.

**Revisit when:** the requirement links move to the folder README.

## <a id="d22"></a>📜 D22: The README diagrams

**Chosen:** remove policy files and skill files from the diagrams of adapters that write none · **Where:** [`src/hscaffold/extension/adapter/ai/opencode/README.md:91`](../../../src/hscaffold/extension/adapter/ai/opencode/README.md#L91), [`src/hscaffold/extension/adapter/ai/common/README.md:111`](../../../src/hscaffold/extension/adapter/ai/common/README.md#L111) · **Source:** K28, after review

| Option | For | Against |
| --- | --- | --- |
| ✅ A diagram per adapter | Matches its code | Diagrams differ from folder to folder |
| Keep the copy and add a note | Same shape everywhere | The diagram stays wrong |
| One shared diagram | Written once | Cannot show the differences |

**Trade-off:** uniformity for accuracy.

**Revisit when:** a capability of an adapter changes, which must change its diagram.

## <a id="d23"></a>📜 D23: The OpenCode bullet about command skills

**Chosen:** delete the bullet saying `skill_files()` lists the command skills · **Where:** [`src/hscaffold/extension/adapter/ai/opencode/README.md:84`](../../../src/hscaffold/extension/adapter/ai/opencode/README.md#L84) · **Source:** K28

| Option | For | Against |
| --- | --- | --- |
| ✅ Delete it | Matches the capabilities, which have no skills | The section says less about commands |
| Rewrite it about the custom commands | More information | Longer |

**Trade-off:** brevity.

**Revisit when:** OpenCode gains skills.

## <a id="d24"></a>📜 D24: The folder README of the adapters

**Chosen:** the per-adapter paragraphs are not copied into it; it keeps its own short account · **Where:** [`src/hscaffold/extension/adapter/ai/README.md:41`](../../../src/hscaffold/extension/adapter/ai/README.md#L41) · **Source:** K28

| Option | For | Against |
| --- | --- | --- |
| ✅ No duplicates | The page already explains the neutral pack and the invocation setting, and passes its check | Tool detail is one level down |
| Duplicate the paragraphs | All in one page | Two places to keep true |

**Trade-off:** one click for the detail.

**Revisit when:** a reader needs a comparison of the tools on one page.

## 🧐 Assumptions behind the choices

None.
