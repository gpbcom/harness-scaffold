# 🎫 T9.83: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Every rule read from a settings or hook file cites its file and line ([BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), acceptance criterion 2 of [TICKET.md](TICKET.md)).
- A settings or hook file gives one instruction per denied action and one per hook, the hook's command being its enforcer ([UC-F2-02](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md)).
- No secret reaches a rule, report or log, and an unreadable file does not stop the run (acceptance criteria 4 and 5 of [TICKET.md](TICKET.md)).
- A hook file is read as text and never executed ([security measures](../../specs/05-non-functional/security.md#measure), NFR-SEC-06).
- A pack or adapter never imports another one, and each layer uses only the ones below it ([`AGENT.md`](../../../AGENT.md)).
- Only what each tool's documented format states is read, and nothing is invented (TKT-8, assumption of [TICKET.md](TICKET.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How each tool's settings are read | One core base class driven by key paths | Each adapter parses its own files | Formats must fit key paths |
| [📜 D2](#d2) | How adapters expose it | `InstructionReader.setting_reader()` | A new method on each adapter | Settings hang off the instruction reader |
| [📜 D3](#d3) | Where the line of a value comes from | Search the text for the written value | A position-aware parser | Some lines can be wrong |
| [📜 D4](#d4) | How an enforcers file is linked | A core `EnforcerIndex` matching IDs as whole tokens | An adapter subclass of the index | One file name, one linking rule |
| [📜 D5](#d5) | Source of rules from settings | Kind `ai-instruction`, no key path | Carry the key path and the `hook` kind | The review cannot show the key |
| [📜 D6](#d6) | Enforcers and wording of the rules | Only hooks have an enforcer | Name an enforcer for a denial | Denials show as unenforced |
| [📜 D7](#d7) | A file that does not parse | A new `unparsable` gap | Reuse `unreadable` | One more enum value |
| [📜 D8](#d8) | Secrets in enforcers and `sk-` keys | Same remover, plus a key prefix | Leave enforcers as they are | A narrow heuristic |
| [📜 D9](#d9) | Readers of Antigravity CLI and OpenCode | An `instruction/` package per adapter | Leave them to T9.85 | Two files outside the roadmap row's folders |
| [📜 D10](#d10) | Folders of the write approval | Every supported tool's folder | Only the chosen tools' folders | A wider accepted list |
| [📜 D11](#d11) | Settings files in the scan | Listed with the instruction files | Read only by the extraction | A file can be counted twice |
| [📜 D12](#d12) | Test literal typing | Annotate `content` as `JsonValue` | Widen the helpers' types | Repeated annotation |
| [📜 D13](#d13) | The index edge in the core diagram | Drawn from the instruction document | Keep an adapter edge | Redraw if an adapter subclasses it |
| [📜 D14](#d14) | The adapter list in the core README | Name all six | A count with no list | A longer note |
| [📜 D15](#d15) | A diagram of the instruction step | A new flowchart | No diagram | One more block |
| [📜 D16](#d16) | Linking the enforcer index in the adoption README | Link the core index module | Prose without a link | The owner of the description stays the adoption README |
| [📜 D17](#d17) | Settings in the step list | A numbered step of its own | Fold into the includes step | Later steps renumbered |

## <a id="d1"></a>📜 D1: How each tool's settings are read

**Chosen:** a `SettingReader` base class, subclassed once per tool · **Where:** [`src/hscaffold/core/instruction/setting/setting.py:19`](../../../src/hscaffold/core/instruction/setting/setting.py#L19) · **Source:** plan (task K10)

| Option | For | Against |
| --- | --- | --- |
| ✅ One base class, key paths as `ClassVar` | Parsing, gaps and line citing are written once, as [`AGENT.md`](../../../AGENT.md) asks for similar logic. A subclass such as [`src/hscaffold/extension/adapter/ai/claude/instruction/setting.py:22-25`](../../../src/hscaffold/extension/adapter/ai/claude/instruction/setting.py#L22-L25) only declares data | A format that key paths cannot express, such as Codex's Starlark rules, is not read |
| Each adapter parses its own files | Free to handle any format | Six copies of the same parsing and citing code |

**Trade-off:** the key-path language (`*`, `[]`) is a small interpreter to maintain. The key paths are class constants, although [`AGENT.md`](../../../AGENT.md) keeps data in YAML catalogues. Why they stay in Python is not recorded, so it is an open point.

**Revisit when:** a tool's settings need logic that a key path cannot state.

## <a id="d2"></a>📜 D2: How adapters expose the setting reader

**Chosen:** `InstructionReader.setting_reader()`, returning nothing by default · **Where:** [`src/hscaffold/core/instruction/reader.py:322`](../../../src/hscaffold/core/instruction/reader.py#L322) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Method on the instruction reader | No adapter class changes except Antigravity CLI and OpenCode, which had no reader | A tool with settings but no instruction reader would need one |
| A method on the adapter | Settings would not depend on instruction reading | Every adapter class changes |

**Trade-off:** the settings are tied to the instruction reader, which all six supported tools now have.

**Revisit when:** a tool has settings to read and no instruction files.

## <a id="d3"></a>📜 D3: Where the line of a value comes from

**Chosen:** search the text for the written form of each value · **Where:** [`src/hscaffold/core/instruction/setting/setting.py:146-208`](../../../src/hscaffold/core/instruction/setting/setting.py#L146-L208) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Parse with `json` and `tomllib`, then search the text | Standard library only, and one path for both formats | A value written earlier in the file, or with unusual escapes, can be cited on the wrong line, as the review's follow-ups say |
| A parser that keeps positions | Exact lines | A new dependency or a hand-written parser |

**Trade-off:** simplicity against exact citation in edge cases. Why a positional parser was not used is not recorded, so it is an open point.

**Revisit when:** a wrong line is met, or the follow-up on the search position is done.

## <a id="d4"></a>📜 D4: How an enforcers file is linked to rules

**Chosen:** a core `EnforcerIndex`, built by `InstructionDocument`, that links each entry to the first rule whose text names its key as a whole token · **Where:** [`src/hscaffold/core/instruction/index/index.py:79-137`](../../../src/hscaffold/core/instruction/index/index.py#L79-L137) · **Source:** plan, confirmed by the review

| Option | For | Against |
| --- | --- | --- |
| ✅ One core class, used for every tool | Every adapter's rules are linked the same way | The file name is fixed in `ENFORCER_INDEX_NAMES` |
| An adapter subclass per index format | Room for other formats | No second format is known, so it would be unused code |

**Trade-off:** an entry that no rule names adds nothing and is only logged as a warning.

**Revisit when:** a tool or project uses another index file or format.

## <a id="d5"></a>📜 D5: The source of rules read from settings

**Chosen:** kind `ai-instruction`, no `setting` key path · **Where:** [`src/hscaffold/core/instruction/setting/setting.py:191-201`](../../../src/hscaffold/core/instruction/setting/setting.py#L191-L201) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep the existing instruction model | `ToolInstruction` carries no kind or key path, the ticket's folders hold neither model, and the `hook` kind documents a Git hook. The key path and event appear in the statement | A source cannot name where a denial comes from |
| Carry the key path and the `hook` kind | E-F2-02 allows it | Changes models outside the ticket's folders, and no acceptance criterion asks for it |

**Trade-off:** less precise provenance, listed as a follow-up.

**Revisit when:** the review stage needs to show where a denial comes from.

## <a id="d6"></a>📜 D6: Enforcers and wording of settings rules

**Chosen:** a hook's command is its enforcer, a denied action has none, with the texts `Deny {action}.` and `Run {command} on {event}.` · **Where:** [`src/hscaffold/core/instruction/setting/setting.py:49-50`](../../../src/hscaffold/core/instruction/setting/setting.py#L49-L50) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ No enforcer for a denial | The specifications name none, so nothing is claimed as enforced without being stated (TKT-8) | A denial that the tool itself applies is listed as unenforced ([BR-F2-04](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md)) |
| Name the settings file as enforcer | The tool does apply the denial | No specification says so |

**Trade-off:** the conservative reading. The wording is a `ClassVar` that can be changed.

**Revisit when:** the owner confirms the "(Proposed)" points of UC-F2-02.

## <a id="d7"></a>📜 D7: A file that does not parse

**Chosen:** a new `unparsable` gap reason · **Where:** [`src/hscaffold/model/module/adoption/instruction/gap/enums.py:29`](../../../src/hscaffold/model/module/adoption/instruction/gap/enums.py#L29) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A new reason | Tells the person the file was read but not understood, for settings, hook and enforcers files | One more member to document and test |
| Reuse `unreadable` | No model change | That member means a permission or other OS error |

**Trade-off:** the enum grows by one value.

**Revisit when:** a wrong shape with a valid table should also give a gap, as a follow-up proposes.

## <a id="d8"></a>📜 D8: Secrets in enforcers and `sk-` keys

**Chosen:** enforcers pass through the same remover as statements, and `SecretText` treats a long `sk-` word with a digit as a secret · **Where:** [`src/hscaffold/module/adoption/instruction/rule/rule.py:122-125`](../../../src/hscaffold/module/adoption/instruction/rule/rule.py#L122-L125), [`src/hscaffold/model/module/adoption/rule/secret/secret.py:53-55`](../../../src/hscaffold/model/module/adoption/rule/secret/secret.py#L53-L55) · **Source:** plan for the enforcers, read from the diff for the prefix

| Option | For | Against |
| --- | --- | --- |
| ✅ Remove from enforcers, add the prefix | Hook commands are new text that can hold a key (criterion 4). The hyphens of such keys cut them into runs too short for the existing check | Only the `sk-` prefix is covered |
| Leave enforcers as they are | No change | A key in a hook command would reach a rule |

**Trade-off:** a narrow heuristic. The prefix branch has no unit test of its own, listed as a follow-up.

**Revisit when:** another provider's key format passes the check.

## <a id="d9"></a>📜 D9: Readers of Antigravity CLI and OpenCode

**Chosen:** a new `instruction/` package in each adapter, with one `instruction_reader()` method · **Where:** [`src/hscaffold/extension/adapter/ai/opencode/opencode.py:247`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py#L247), [`src/hscaffold/extension/adapter/ai/antigravity/antigravity.py:236`](../../../src/hscaffold/extension/adapter/ai/antigravity/antigravity.py#L236) · **Source:** plan and ticket assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Same layout as the four other adapters | The smallest change that gives both readers, and no open ticket held the files | Both adapter files are outside the roadmap row's folders |
| Wait for T9.85, which holds those folders | Keeps to the row's folders | The row asks for the readers in this ticket |

**Trade-off:** a small step outside the row's folders.

**Revisit when:** T9.85 reshapes these adapters.

## <a id="d10"></a>📜 D10: Folders of the write approval

**Chosen:** every tool folder of REQ-T13-08, no root file such as `opencode.json` · **Where:** [`src/hscaffold/model/module/lifecycle/approval/change/change.py:37-49`](../../../src/hscaffold/model/module/lifecycle/approval/change/change.py#L37-L49) · **Source:** plan and ticket assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ All supported tools' folders | `RequiredChange` does not know which tools a project chose, and the person still approves each file | Accepts folders of tools the project did not choose |
| Only the chosen tools' folders | Narrower | The model would have to learn the project's choice |

**Trade-off:** a wider list behind the same approval.

**Revisit when:** the change model knows the chosen tools.

## <a id="d11"></a>📜 D11: Settings files in the scan

**Chosen:** `ToolFinder` adds the setting files after the instruction files, without parsing them · **Where:** [`src/hscaffold/module/adoption/scan/tool/tool.py:95-99`](../../../src/hscaffold/module/adoption/scan/tool/tool.py#L95-L99) · **Source:** plan (task K16)

| Option | For | Against |
| --- | --- | --- |
| ✅ List them in the scan | Acceptance criterion 1 asks for it, and reading names only fits the scan's budget ([performance](../../specs/05-non-functional/performance.md#measure)) | A settings file inside a reported folder appears twice, as a follow-up says |
| Read them only in the extraction | No double count | Fails acceptance criterion 1 |

**Trade-off:** the double listing is accepted for now.

**Revisit when:** the follow-up on the file counts is done.

## <a id="d12"></a>📜 D12: Typing of the literals in the index tests

**Chosen:** annotate each local `content` as `JsonValue` · **Where:** [`tests/core/instruction/index/test_index.py:37-50`](../../../tests/core/instruction/index/test_index.py#L37-L50) · **Source:** task K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Annotate | mypy checks each literal and no check is silenced | The annotation is repeated in each test |
| Widen the types of the `_link` and `_enforcers` helpers | One change | Weaker helper signatures |
| Cast or ignore at each call | Short | Silences the checker |

**Trade-off:** repetition for a full type check.

**Revisit when:** the helpers change shape.

## <a id="d13"></a>📜 D13: The enforcer index edge in the core diagram

**Chosen:** draw it from the instruction document, as "builds and uses" · **Where:** [`src/hscaffold/core/instruction/README.md:94`](../../../src/hscaffold/core/instruction/README.md#L94) · **Source:** task K17, review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Edge from the document | Matches the code | Needs redrawing if an adapter subclasses the index |
| Keep an adapter edge and say adapters may subclass later | No redraw then | Describes code that does not exist |
| Remove the node | Simpler | The index disappears from the diagram |

**Trade-off:** the diagram follows today's code.

**Revisit when:** an adapter subclasses `EnforcerIndex`.

## <a id="d14"></a>📜 D14: The adapter list in the core README

**Chosen:** name all six adapters and say which classes they subclass · **Where:** [`src/hscaffold/core/instruction/README.md:19`](../../../src/hscaffold/core/instruction/README.md#L19) · **Source:** task K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Six links | Each one can be checked | A longer note |
| Keep four and add two names | Shorter change | Incomplete links |
| A count without a list | Shortest | Nothing to check |

**Trade-off:** length for checkability.

**Revisit when:** an adapter is added or removed.

## <a id="d15"></a>📜 D15: A diagram for the instruction step

**Chosen:** a new left-to-right Mermaid flowchart · **Where:** [`src/hscaffold/module/adoption/README.md:522-533`](../../../src/hscaffold/module/adoption/README.md#L522-L533) · **Source:** task K19

| Option | For | Against |
| --- | --- | --- |
| ✅ New flowchart | Shows the flow from scan to extraction with the gap paths, and meets the readme skill's diagram requirement | One more block |
| No diagram | Shorter README | The gap paths are only in prose |
| A sequence diagram of the readers | Shows call order | The step is a data flow |

**Trade-off:** length for a readable flow.

**Revisit when:** the step changes.

## <a id="d16"></a>📜 D16: Where the enforcers file is described

**Chosen:** the adoption README describes the linking and links the core index module · **Where:** [`src/hscaffold/module/adoption/README.md:545`](../../../src/hscaffold/module/adoption/README.md#L545) · **Source:** task K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Describe here and link the module | A reader can follow the mechanism, and the adoption README owns the step | A link to maintain |
| Prose with no link | No link to maintain | The mechanism is harder to find |
| Describe the index in the core README instead | Beside the code | The step's description would be split |

**Trade-off:** one more link.

**Revisit when:** the index moves.

## <a id="d17"></a>📜 D17: Settings as a numbered step

**Chosen:** settings and hook reading is step 4, apart from the includes · **Where:** [`src/hscaffold/module/adoption/README.md:552`](../../../src/hscaffold/module/adoption/README.md#L552) · **Source:** task K19

| Option | For | Against |
| --- | --- | --- |
| ✅ A step of its own | Matches `SettingDocument` as its own class and the order of the steps | Later steps renumbered |
| Fold into the includes step | No renumbering | Mixes two classes in one step |
| Describe settings only under the scan table | Short | The extraction would not be explained |

**Trade-off:** renumbering for a step per class.

**Revisit when:** the two readings are merged.

## 🧐 Assumptions behind the choices

None.
