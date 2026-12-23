# 🎫 T3.25: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Nothing is written before the person has approved the preview, and an agent never confirms for them (UC-F7-08, BR-F3-08, REQ-T08-07, [`addition.py:432`](../../../src/hscaffold/module/rule/draft/addition.py#L432)).
- A rule is saved only if it proves itself on a broken and a clean example (BR-F7-06), and a failed save leaves the project as it was (UC-F7-08 postcondition "Failed: nothing is written").
- A new rule on code that exists starts as a warning (BR-F7-08).
- The engine supports Python 3.11, and works on Windows, macOS and Linux (UC-F7-08), so no `PurePath.full_match` and a stage that can fall back to copies.
- Existing tests pass as they are (acceptance criterion 6 of [TICKET.md](TICKET.md)).
- AGENT.md: a command class holds no logic, one class per file, models never log, layers `command` to `model`.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the proof runs | A temporary stage that links to the project | Write the examples in the project, prove, then remove | A backlog scan still runs in the real project (follow-up) |
| [📜 D2](#d2) | How the files are saved | Write all, check, undo byte for byte on failure | Check first, write once | The byte budget is not checked before the save (follow-up) |
| [📜 D3](#d3) | How an agent is recognised | Environment variable `HSCAFFOLD_AGENT` | A hook only | Nothing sets the variable yet |
| [📜 D4](#d4) | Who passes `--yes` | The skill never does | The chat approval counts as the person's | One more command for the person to type |
| [📜 D5](#d5) | When a rule starts as a warning | Whenever its scope covers an existing file | Only when a file breaks it | A clean project's rule may be a warning |
| [📜 D6](#d6) | Where the backlog is kept | An optional `backlog` field of the rule file | A separate file | The rule file format grows |
| [📜 D7](#d7) | How a scope picks files | Path globs only, matched by segment | Also filter by language | `languages` does not choose files |
| [📜 D8](#d8) | How the rule reaches the command | One YAML draft file | Flags, as `rule new` has | The agent writes a file outside the project |
| [📜 D9](#d9) | Existing tests that pin file counts | Their counts and lists were raised | Leave them failing | AC6 is met in spirit, not byte for byte |

## <a id="d1"></a>📜 D1: Where the proof runs

**Chosen:** a [`RuleDraftStage`](../../../src/hscaffold/module/rule/draft/stage/stage.py#L146), a temporary folder outside the project whose entries link to the project's, holding the examples at their final paths · **Source:** plan (K05, K16)

| Option | For | Against |
| --- | --- | --- |
| ✅ Stage of links | Nothing is written in the project, as UC-F7-08 asks. `_link` falls back to a copy when links fail ([`stage.py:50`](../../../src/hscaffold/module/rule/draft/stage/stage.py#L50)), which suits Windows | A command enforcer can still write through the links, as it already can under `hscaffold rule check` (plan assumption). `discard` must unlink before removing ([`stage.py:129`](../../../src/hscaffold/module/rule/draft/stage/stage.py#L129)) so no project file goes |
| Write the examples in the project, prove, remove | Simpler | Breaks "nothing is written before" the approval |

**Trade-off:** a few more lines of code, tested for byte-identical projects, in return for a proof that leaves the project alone. The backlog scan does not use the stage yet, so it can touch real files (follow-up 1).

**Revisit when:** the backlog scan moves into the stage, or enforcers can no longer be trusted not to write.

## <a id="d2"></a>📜 D2: How the files are saved

**Chosen:** [`RuleDraftWrite.apply`](../../../src/hscaffold/module/rule/draft/write/write.py#L63) writes the six files, [`_verify`](../../../src/hscaffold/module/rule/draft/addition.py#L386) checks and proves the saved rule, and [`undo`](../../../src/hscaffold/module/rule/draft/write/write.py#L87) gives the exact bytes back on a failed write or finding · **Source:** plan (K06, K19)

| Option | For | Against |
| --- | --- | --- |
| ✅ Write, verify, undo | The saved rule is the one `rule check` reads, with real files | Undo must restore CRLF bytes and only the folders it created |
| Check on the rendered texts, then write once | No undo | `rule check` and the proof read files, so a check before writing would not be the real one (reason inferred; the plan does not state it, open point) |

**Trade-off:** the budget step of `rule check` is not run before the save, so a rule can push the index over its byte budget and be saved (follow-up 2).

**Revisit when:** the byte budget (T3.04) is checked on the rendered index before the preview.

## <a id="d3"></a>📜 D3: How an agent is recognised

**Chosen:** the environment variable `HSCAFFOLD_AGENT`, read by [`_by_agent`](../../../src/hscaffold/module/rule/draft/addition.py#L114) · **Source:** plan decision, accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Environment marker | REQ-T08-07 AC4 names an environment marker; it works before T3.30 exists | The spec leaves the name open (Proposed), and nothing sets it yet |
| A guard-confirm hook only | Catches the agent's own command line | Owned by T3.30, not delivered here |

**Trade-off:** `--yes` is refused only where the variable is set until T3.30 sets it on agent processes.

**Revisit when:** T3.30 lands. It must reuse this name.

## <a id="d4"></a>📜 D4: Who passes `--yes`

**Chosen:** the skill never passes `--yes` and gives the person the command to type ([line 23](../../../src/hscaffold/conf/templates/adapter/ai/claude/skills/rule-add.md#L23)) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ The person runs `--yes` | The conservative reading of BR-F3-08 and REQ-T08-07 | A step more for the person |
| An approval given in the chat counts | BR-F3-08 and REQ-T08-07 propose it | Both are Proposed; an agent could then confirm for the person |

**Trade-off:** one more command, for a gate that does not depend on the agent's honesty. A declined or unattended preview exits 1, as acceptance criterion 3 asks, although BR-F3-07 gives 0 for a declined upgrade.

**Revisit when:** the owner confirms that a chat approval is the person's.

## <a id="d5"></a>📜 D5: When a rule starts as a warning

**Chosen:** whenever the scope covers a file the project has, harness files left out ([`addition.py:458`](../../../src/hscaffold/module/rule/draft/addition.py#L458)) · **Source:** plan decision, accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Any covered file | BR-F7-08 says "a project that already has code"; its only exception is no code yet | A rule nobody breaks starts as a warning too (the README "Why" bullet says less, follow-up 4) |
| Only when a file breaks it | Rules that fit start strict | Reads BR-F7-08 more narrowly |

**Trade-off:** the person raises the severity later. **Revisit when:** T3.26 shrinks the backlog and handles new breaks.

## <a id="d6"></a>📜 D6: Where the backlog is kept

**Chosen:** an optional [`backlog`](../../../src/hscaffold/model/module/rule/definition/definition.py#L46) field of the rule file · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ In the rule file | One file per rule; a file without it reads as before | The format grows |
| Another file | Open point: no alternative was named by the plan | |

**Trade-off:** shrinking it and failing on new breaks belong to T3.26. **Revisit when:** T3.26 is planned.

## <a id="d7"></a>📜 D7: How a scope picks files

**Chosen:** [`RuleScope.covers`](../../../src/hscaffold/model/module/rule/scope/scope.py#L123) matches the path globs by segment with `fnmatch`; `languages` is not read · **Source:** plan (K13)

| Option | For | Against |
| --- | --- | --- |
| ✅ Globs by segment | Python 3.11 has no `full_match`; no shared language to extension data exists in the engine | The skill must tell the agent to write globs with their extension |
| Filter by language too | Matches the draft's `languages` | No data maps a language to its extensions |

**Trade-off:** a draft with `languages` but a bare `**` path covers every file. **Revisit when:** the engine gets a language to extension table.

## <a id="d8"></a>📜 D8: How the rule reaches the command

**Chosen:** one YAML draft file, read by [`RuleDraftFile`](../../../src/hscaffold/module/rule/draft/file.py#L20), written by the agent in the system's temporary folder · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ A YAML draft | Examples hold whole files; UC-F7-08 gives no input format | The keys are this plan's choice |
| Flags, as `rule new` has | Same style | Two example texts do not fit flags (inference, open point) |

**Trade-off:** the agent writes a file outside the project; three redraft attempts are counted by the skill, not the engine. **Revisit when:** the owner fixes the format.

## <a id="d9"></a>📜 D9: Existing tests that pin file counts

**Chosen:** 13 existing adapter and contract test files had their pinned counts and lists raised (15 to 17, 10 to 11 and so on) · **Source:** plan K11 and K25, review note

| Option | For | Against |
| --- | --- | --- |
| ✅ Raise the counts, change no other assertion | The skill is added to every tool, so the counts must rise | AC6 says the tests pass "as they are" |
| Leave them | Literal AC6 | They fail |

**Trade-off:** [`tests/contract/ai/headless/test_unavailable.py`](../../../tests/contract/ai/headless/test_unavailable.py) was added to the plan after a first failed round (`CURSOR_FILES` 15 to 17). **Revisit when:** those tests count the catalogue rather than pin a number.

## 🧐 Assumptions behind the choices

- `HSCAFFOLD_AGENT` as the marker: supports [D3](#d3).
- Warning as soon as the scope covers an existing file: supports [D5](#d5).
- The name `hscaffold rule add`, the rule file format and the example folders are Proposed: supports [D6](#d6) and [D8](#d8).
- Three redraft attempts, counted by the skill: supports [D8](#d8).
