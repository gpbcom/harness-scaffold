# 🎫 T1.11 plan

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📜 D33](../../specs/06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md)
- [📌 REQ-T13-03](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md)
- [📌 REQ-T13-04](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md)
- [📌 REQ-T13-05](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md)
- [📌 REQ-T13-07](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-07-settings-and-hooks-are-checked.md)
- [📌 REQ-T13-08](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md)
- [📌 REQ-T13-09](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)
- [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)
- [📜 D35 AI tool settings and hooks are managed files, specified as T13](../../specs/06-decisions/technical/d35-ai-tool-settings-and-hooks-are-managed-files.md)
- [📌 REQ-T07-02](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)
- [📌 REQ-T07-03](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md)
- [📌 REQ-T07-04](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md)
- [📌 REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📌 REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- [📏 BR-F3-03](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)
- [📏 BR-F3-05](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)
- [📏 BR-F3-06](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md)
- [📝 UC-F3-04](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md)
- [⚙️ T13 AI tool settings and hooks](../../specs/03-technical/t13-ai-tool-settings-and-hooks/README.md)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
- [🔌 I-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
<!-- /ticket:specs -->

## 📑 Summary

T1.11 is planned as 22 tasks in four layers.

1. **Wave 1, eight test-writer tasks.** They write the tests for:
   - the key-by-key settings merge
   - the settings file with its error family
   - the .gitignore file
   - the check of a tool's whole folder
   - the three new defaults of the adapter base class
   - the Claude Code settings, CI settings, MCP file, settings check and lifecycle (acceptance criteria 1 to 6)
   - the surfaces and folder declarations of Codex, Gemini CLI, Cursor and Antigravity CLI (acceptance criterion 6)
   - the registration of gemini, cursor and antigravity (acceptance criterion 7)
2. **The generic implementations.** They sit in src/hscaffold/managed/ (SettingsMerge, SettingsFile with SESettingsFileError, GitIgnoreFile, ToolFolder) and in src/hscaffold/adapters/ai/ai_tool_adapter.py (tool_folders, folder_exceptions, key_managed_paths). One more task adds the three entry points to pyproject.toml and refreshes uv.lock in the same task.
3. **One implementer per adapter.** Claude Code gets its full settings.json, .claude/ci/settings.json, .mcp.json and settings_problems. Codex, Gemini, Cursor and Antigravity get their folder declarations and add any surface they are missing.
4. **Three doc-writer tasks.** They update the READMEs and .graphify folders of managed/, adapters/ai/ (which now names the Gemini CLI and Cursor adapters), claude_code/, codex/, gemini/, cursor/ and antigravity/.

Folder limits:
- The full adapter test folders get a new sub-folder each (surfaces/ or settings/).
- Registration tests go in the new tests/adapters/ai/registrations/.
- managed/exceptions/ grows to exactly 5 files.
- No model file under src/hscaffold/models/ changes.

## 🧐 Assumptions

- TICKET.md and PROGRESS.md already existed and were complete, so they were kept unchanged.
- The roadmap row lists five tools in its done condition while E1.2 lists four adapters plus T1.12; the adapters of the five tools are taken as available, and a missing one is reported by the plan as a blocker.
- Several requirement pages are still Proposed, and the paths of the REQ-T13-09 table are Proposed; they are followed as written.
- docs/technical/ holds no design page for this ticket, so only the specification pages of T13 are linked.
- The acceptance criteria are drawn from the roadmap's Done-when cell and the requirements' own criteria; UC-F3-04 and BR-F3-03, BR-F3-05 and BR-F3-06 are the nearest functional pages, as the roadmap names none for T1.11.
- The roadmap row has no anchor of its own, so the ticket links the sprint anchor s05, and the epic links the epics anchor.
- PROGRESS.md records that the owner moved the adapter registration here from T1.08, T1.09 and T1.12 on 2026-12-06, so the plan is to be redone once they merge.
- The upgrade, uninstall and doctor commands belong to T1.10 and are out of scope. So 'when hscaffold upgrade runs' in acceptance criteria 1, 3 and 6, and 'when hscaffold uninstall runs' in acceptance criterion 5, are tested by calling SettingsFile, GitIgnoreFile, Generation and ToolFolder the way those commands will. Wiring them into the commands is left to T1.10.
- A file planted by hand in a tool's folder is reported as a DriftFinding with state DRIFTED and the detail 'neither managed nor an exception'. No new DriftState value is added, so no model under src/hscaffold/models/ changes. The printer's existing fix, 'Move the change to .hscaffold/overrides/', is the one REQ-T13-08 acceptance criterion 3 asks for.
- The drift check names a hand-changed harness key as the dotted key path, with the JSON of a missing list item in brackets, e.g. permissions.deny["Bash(git push:*)"]. No specification fixes this format.
- The manifest's own list of a settings file's harness keys (REQ-T13-03 acceptance criterion 2) is not part of the ticket's acceptance criteria and would change the ManifestEntry model. The manifest entry of a key-managed file holds the hash of the harness part (SettingsFile.digest), and adding the key list to the manifest is left to a later ticket.
- Only JSON settings files are managed key by key: Claude Code's .claude/settings.json and .mcp.json, and Gemini CLI's .gemini/settings.json. The TOML files (Codex .codex/config.toml, Grok .grok/config.toml) and the hooks JSON files stay whole managed files, since the standard library writes no TOML and no specification asks for a TOML merge.
- The read-only allow list holds 'Bash(hscaffold doctor)' only. hscaffold doctor is the one read-only engine command the specifications name. The source project's board, open tickets and start rule have no hscaffold command named yet.
- The worktree base is written as env HSCAFFOLD_WORKTREE_BASE = '.claude/worktrees', and the status line as statusLine {type: command, command: 'hscaffold status-line'}. The shell time limit is BASH_DEFAULT_TIMEOUT_MS and BASH_MAX_TIMEOUT_MS = 7200000 (two hours, as REQ-T13-03 says). These names are Proposed, since no specification fixes them.
- The CI deny list follows REQ-T13-05's twelve actions. Spelling them out gives thirteen strings, because merging a pull request (gh pr merge) and merging a branch (git merge) are written apart. K15 keeps the class constant CI_DENY and the template equal and records the count kept, and the test asserts that equality, not a literal count.
- 'A forbidden push by that tool's agent is refused' (acceptance criterion 6) is checked on the generated configuration: the tool's permissions deny git push, or its hooks run an 'hscaffold hook guard' command on the shell tool, as REQ-T08-04 acceptance criterion 5 describes. Running the guard and the Git pre-push hook needs the hook catalogue of T13 (REQ-T13-01), which is out of scope.
- The whole-folder check (REQ-T13-08) applies at project scope. At global scope, tool_folders returns [], since the user's ~/.claude and the like hold the person's own files. Codex declares .codex only: .agents/ is shared with Antigravity CLI, which declares it.
- Status lines of tools other than Claude Code, and CI settings files of tools other than Claude Code, are left out of the surface tests. The ticket puts the status line out of scope outside the requirements, and REQ-T13-05 names a CI settings file only for Claude Code. Antigravity's CI lack is already reported by ci_lacks().
- Global-scope key-by-key management of the user's settings (REQ-T13-04 acceptance criterion 2) is not among the ticket's acceptance criteria. The Claude Code adapter declares no settings kind at global scope today, so key_managed_paths(GLOBAL) is [] for every adapter.
- The settings check of REQ-T13-07 is delivered as two parts. SettingsFile.key_report names a missing hook or deny entry. ClaudeCodeAdapter.settings_problems names an allow entry wider than the read-only list, and a hook command not in the catalogue (the five hooks of HOOK_EVENTS plus guard-role). The 'module' of a hook comes with the hook catalogue, so the report names the hook only.
- Tests of src/hscaffold/managed/ go in tests/managed/, which mirrors it. The ticket names tests/adapters/ai/ as its test area, and tests/managed/ is the mirror the Tests section of AGENT.md requires. No open ticket holds it.
- Cursor lacks the editor rules surface .cursor/rules/*.mdc of the REQ-T13-09 table, so K18 adds one rule template, cursor/rules/hscaffold.mdc, mirroring the Grok rule. If the adapter already writes it, K18 changes only the folder methods.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) | 5 of 5 |
| 3 | [K10](#k10), [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19) | 5 of 5 |
| 4 | [K15](#k15), [K20](#k20), [K22](#k22), [K23](#k23) | 4 of 4 |
| 5 | [K21](#k21) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of SettingsMerge, the key-by-key merge of a settings document | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests of SettingsFile and its error family | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests of GitIgnoreFile, the .gitignore entries the engine ensures | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K04](#k04) Tests of ToolFolder, the check that every file of a tool's folder is managed or an exception | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K05](#k05) Tests of the three new defaults of AiToolAdapter | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests of the Claude Code settings, CI settings, MCP file, settings check and lifecycle | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K07](#k07) Tests of the surfaces and folder declarations of Codex, Gemini CLI, Cursor and Antigravity CLI | 🧪 test-writer | none | [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19) |
| 1 | [K08](#k08) Tests of the registration of the gemini, cursor and antigravity adapters | 🧪 test-writer | none | [K14](#k14) |
| 2 | [K09](#k09) Implement SettingsMerge | 🐍 implementer | [K01](#k01) | [K10](#k10), [K20](#k20) |
| 2 | [K11](#k11) Implement GitIgnoreFile | 🐍 implementer | [K03](#k03) | [K15](#k15), [K20](#k20) |
| 2 | [K12](#k12) Implement ToolFolder | 🐍 implementer | [K04](#k04) | [K15](#k15), [K20](#k20) |
| 2 | [K13](#k13) Add tool_folders, folder_exceptions and key_managed_paths to AiToolAdapter | 🐍 implementer | [K05](#k05) | [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19), [K15](#k15), [K21](#k21) |
| 2 | [K14](#k14) Register the gemini, cursor and antigravity adapters and refresh uv.lock | 🐍 implementer | [K08](#k08) | [K22](#k22), [K21](#k21) |
| 3 | [K10](#k10) Implement SettingsFile and the SESettingsFileError family | 🐍 implementer | [K02](#k02), [K09](#k09) | [K15](#k15), [K20](#k20), [K23](#k23) |
| 3 | [K16](#k16) Declare the Codex adapter's folder, exceptions and key-managed files | 🐍 implementer | [K07](#k07), [K13](#k13) | [K22](#k22) |
| 3 | [K17](#k17) Declare the Gemini CLI adapter's folder, exceptions and key-managed settings | 🐍 implementer | [K07](#k07), [K13](#k13) | [K22](#k22) |
| 3 | [K18](#k18) Declare the Cursor adapter's folders | 🐍 implementer | [K07](#k07), [K13](#k13) | [K22](#k22) |
| 3 | [K19](#k19) Declare the Antigravity CLI adapter's folder, exceptions and key-managed files | 🐍 implementer | [K07](#k07), [K13](#k13) | [K22](#k22) |
| 4 | [K15](#k15) Implement the Claude Code settings, CI settings, MCP file, folder declarations and settings check | 🐍 implementer | [K06](#k06), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | [K21](#k21) |
| 4 | [K20](#k20) Update the README of src/hscaffold/managed/ | 📝 doc-writer | [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12) | none |
| 4 | [K22](#k22) Update the READMEs of the codex, gemini, cursor and antigravity adapters | 📝 doc-writer | [K14](#k14), [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19) | none |
| 5 | [K21](#k21) Update the READMEs of src/hscaffold/adapters/ai/ and claude_code/ | 📝 doc-writer | [K13](#k13), [K14](#k14), [K15](#k15) | none |
| 4 | [K23](#k23) Tests and descriptions of DriftReport's one-state-per-path rule | 🐍 implementer | [K10](#k10) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of SettingsMerge, the key-by-key merge of a settings document"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of SettingsFile and its error family"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of GitIgnoreFile, the .gitignore entries the engine ensures"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of ToolFolder, the check that every file of a tool's folder is managed or an exception"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the three new defaults of AiToolAdapter"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the Claude Code settings, CI settings, MCP file, settings check and lifecycle"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the surfaces and folder declarations of Codex, Gemini CLI, Cursor and Antigravity CLI"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the registration of the gemini, cursor and antigravity adapters"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Implement SettingsMerge"]:::implementer
    K11["K11 · 🐍 implementer<br/>Implement GitIgnoreFile"]:::implementer
    K12["K12 · 🐍 implementer<br/>Implement ToolFolder"]:::implementer
    K13["K13 · 🐍 implementer<br/>Add tool_folders, folder_exceptions and key_managed_paths to AiToolAdapter"]:::implementer
    K14["K14 · 🐍 implementer<br/>Register the gemini, cursor and antigravity adapters and refresh uv.lock"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K10["K10 · 🐍 implementer<br/>Implement SettingsFile and the SESettingsFileError family"]:::implementer
    K16["K16 · 🐍 implementer<br/>Declare the Codex adapter's folder, exceptions and key-managed files"]:::implementer
    K17["K17 · 🐍 implementer<br/>Declare the Gemini CLI adapter's folder, exceptions and key-managed settings"]:::implementer
    K18["K18 · 🐍 implementer<br/>Declare the Cursor adapter's folders"]:::implementer
    K19["K19 · 🐍 implementer<br/>Declare the Antigravity CLI adapter's folder, exceptions and key-managed files"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K15["K15 · 🐍 implementer<br/>Implement the Claude Code settings, CI settings, MCP file, folder declarations and settings check"]:::implementer
    K20["K20 · 📝 doc-writer<br/>Update the README of src/hscaffold/managed/"]:::doc_writer
    K22["K22 · 📝 doc-writer<br/>Update the READMEs of the codex, gemini, cursor and antigravity adapters"]:::doc_writer
    K23["K23 · 🐍 implementer<br/>Tests and descriptions of DriftReport's one-state-per-path rule"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K21["K21 · 📝 doc-writer<br/>Update the READMEs of src/hscaffold/adapters/ai/ and claude_code/"]:::doc_writer
  end
  K01 --> K09
  K03 --> K11
  K04 --> K12
  K05 --> K13
  K08 --> K14
  K02 --> K10
  K09 --> K10
  K07 --> K16
  K13 --> K16
  K07 --> K17
  K13 --> K17
  K07 --> K18
  K13 --> K18
  K07 --> K19
  K13 --> K19
  K06 --> K15
  K10 --> K15
  K11 --> K15
  K12 --> K15
  K13 --> K15
  K09 --> K20
  K10 --> K20
  K11 --> K20
  K12 --> K20
  K14 --> K22
  K16 --> K22
  K17 --> K22
  K18 --> K22
  K19 --> K22
  K13 --> K21
  K14 --> K21
  K15 --> K21
  K10 --> K23
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of SettingsMerge, the key-by-key merge of a settings document

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/managed/settings/merges/test_settings_merge.py`

**Done when:** `uv run pytest tests/conventions -n 2` passes, and `uv run pytest tests/managed/settings/merges -n 2` collects the tests and fails only because `hscaffold.managed.settings.merges.settings_merge` does not exist yet.

**Brief:**

~~~~text
Write the tests of the pure key-by-key merge of the harness's part of a settings document with the team's own keys (REQ-T13-03, D15 via D35). The class has not been written yet: pin your tests on the interface below only.

Specifications:
- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md
- D35: docs/specs/06-decisions/technical/d35-ai-tool-settings-and-hooks-are-managed-files.md
- BR-F3-06: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md
- BR-F3-03: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md

One class, `TestSettingsMerge`, in `tests/managed/settings/merges/test_settings_merge.py`. Name each test as a sentence and use `pytest.mark.parametrize` for cases of the same behaviour. Cover these behaviours:
- **merge:**
  - a team's own allow entry and a team's own hook item (another dict in `hooks.PreToolUse`) are kept, and the harness's items are added once;
  - merging the result again with the same harness part gives an equal dict (idempotent);
  - the team's own top-level keys keep their order, and the harness's new keys come after them;
  - a harness scalar wins over a team change to it;
  - nested dicts merge recursively;
  - the inputs are not mutated.
- **remove:**
  - only the harness's list items and keys go, and the team's items and keys stay;
  - a dict or list emptied by the removal is dropped, while a container that still holds team entries stays;
  - removing a harness part from a dict that never held it gives an equal dict.
- **differences:**
  - it returns [] for a merged document;
  - a removed deny entry is named exactly as `permissions.deny["Bash(git push:*)"]`;
  - a hook item pointed elsewhere is named by its JSON item;
  - a changed scalar or a missing key is named by its dotted path (`env.BASH_MAX_TIMEOUT_MS`);
  - the result is sorted.

Follow the Tests section of AGENT.md: no `__init__.py`, no `unittest.mock`, and assert exact values.

Interface (the tests and the code meet on it): Module `hscaffold.managed.settings.merges.settings_merge` (file `src/hscaffold/managed/settings/merges/settings_merge.py`, with `__init__.py` in `settings/` and `settings/merges/`).

```python
class SettingsMerge:  # no base class
    def __init__(self, logger: Optional[Logger] = None) -> None
    def merge(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> Dict[str, JsonValue]
    def remove(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> Dict[str, JsonValue]
    def differences(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> List[str]
```

`JsonValue` is `pydantic.JsonValue`. No method mutates its arguments: each returns new objects. Nothing raises.

**merge:** returns a new dict.
- The keys of `current` come first, in their order, then the keys of `harness` that `current` lacks, in harness order.
- For a key in both: if both values are dicts, they merge recursively. If both are lists, the result is the current list followed by each harness item not already in it (compared with `==`), order kept. Otherwise the harness value replaces the current one.
- `merge(merge(c, h), h) == merge(c, h)`.

**remove:** returns a new dict without the harness's part.
- For each key of `harness` present in `current`: if both values are dicts, the removal recurses, and the key is dropped when the result is empty. If both are lists, the items equal to a harness item are removed, and the key is dropped when the list becomes empty. Otherwise the key is dropped.
- Keys absent from `harness` are kept unchanged.

**differences:** names each part of `harness` that `current` lacks or holds differently. Returns a sorted list of key names.
- The name is the dotted path of keys from the top (`env.BASH_MAX_TIMEOUT_MS`).
- A list item that is missing is named by the path followed by `[` + `json.dumps(item, sort_keys=True, ensure_ascii=False)` + `]`, so a removed deny entry is `permissions.deny["Bash(git push:*)"]`.
- A dict of `harness` facing a non-dict in `current` is named by its path. A scalar that differs or is absent is named by its path.
- Returns [] when `current` holds the whole harness part.
~~~~

### <a id="k02"></a>K02: Tests of SettingsFile and its error family

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/managed/settings/settings_file/conftest.py`
- `tests/managed/settings/settings_file/test_settings_file_upgrade.py`
- `tests/managed/settings/settings_file/test_settings_file_report.py`
- `tests/managed/exceptions/test_settings_file_errors.py`

**Done when:** `uv run pytest tests/conventions -n 2` passes, and `uv run pytest tests/managed/settings/settings_file tests/managed/exceptions/test_settings_file_errors.py -n 2` collects the tests and fails only because `hscaffold.managed.settings.settings_file` and `hscaffold.managed.exceptions.settings_file_errors` do not exist yet.

**Brief:**

~~~~text
Write the tests of `SettingsFile`, the one class that reads, upgrades, uninstalls, hashes and checks one JSON settings file managed key by key. Also test its error family `SESettingsFileError`. Pin them on the interface below only: the code does not exist yet.

Specifications:
- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md
- REQ-T13-04: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md
- REQ-T07-04: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md
- REQ-T07-02: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md
- BR-F3-03: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md
- BR-F3-06: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md
- UC-F3-04: docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md
- NFR-REL-01 and NFR-REL-07: docs/specs/05-non-functional/reliability-and-repeatability.md

Files:
- `test_settings_file_upgrade.py`: one class, `TestSettingsFileUpgrade`, covering `read`, `to_text`, `digest`, `upgrade` and `uninstall`.
- `test_settings_file_report.py`: one class, `TestSettingsFileReport`, covering `key_report`.
- `conftest.py`: the shared fixtures, a harness part and a team settings dict.
- `tests/managed/exceptions/test_settings_file_errors.py`: one class, `TestSettingsFileErrors`. Check the bases, that `hscaffold.managed.exceptions` re-exports the four errors, and that `__all__` stays sorted.

Behaviours:
- **read:**
  - an absent file gives {};
  - a file that is not JSON, or JSON that is no object, raises `SESettingsFileUnparsable`;
  - a folder in place of the file raises `SESettingsFileUnreadable`.
- **upgrade:**
  - a file with a team allow entry and a team hook, upgraded twice, keeps both, holds the harness's keys once, and the second call returns False and leaves the bytes (and mtime) unchanged;
  - an absent file and its missing parent folders are created;
  - an unparsable file is refused and its bytes are unchanged (a refusal writes nothing).
- **uninstall:**
  - only the harness's keys are removed and the team's keys stay;
  - the file is deleted when nothing remains;
  - an absent file returns False.
- **digest:** the same value for the same harness part whatever the key order, a `sha256:` prefix, and a different value for a different part.
- **to_text:** two-space indented JSON ending with exactly one `\n`.
- **key_report:**
  - a clean file gives a clean `DriftReport`;
  - a removed deny entry gives one `DRIFTED` finding whose detail is `permissions.deny["Bash(git push:*)"]` and whose path is the relative path given;
  - an absent file gives one `MISSING` finding;
  - an unparsable file gives one `UNREADABLE` finding;
  - the team's own extra keys give no finding.

Use real files under `tmp_path`, and no mocks.

Interface (the tests and the code meet on it): **Errors.** Module `hscaffold.managed.exceptions.settings_file_errors` (file `src/hscaffold/managed/exceptions/settings_file_errors.py`), re-exported by `hscaffold.managed.exceptions` in its sorted `__all__`:

```python
class SESettingsFileError(SEError)  # SEError from hscaffold.exceptions.base_exceptions; constructor (cause: str, action: str)
class SESettingsFileUnparsable(SESettingsFileError)  # the file is not JSON, or its JSON is not an object
class SESettingsFileUnreadable(SESettingsFileError)  # the file cannot be read
class SESettingsFileUnwritable(SESettingsFileError)  # the file or its folders cannot be written or removed
```

**Used, not changed:**
- `hscaffold.managed.settings.merges.settings_merge.SettingsMerge`:
  - `merge(current, harness) -> Dict[str, JsonValue]`;
  - `remove(current, harness) -> Dict[str, JsonValue]`;
  - `differences(current, harness) -> List[str]`, where a missing list item is named `path[<json.dumps(item, sort_keys=True, ensure_ascii=False)>]`, e.g. `permissions.deny["Bash(git push:*)"]`, and a scalar or key by its dotted path.
- `hscaffold.managed.digests.digest.ContentDigest.of(content: bytes) -> str`.
- `hscaffold.managed.texts.text_file.TextFile`.
- `hscaffold.models.managed.drift.findings.drift_finding.DriftFinding(path: str, state: DriftState, detail: Optional[str])`.
- `hscaffold.models.managed.drift.findings.enums.DriftState` (`DRIFTED`, `MISSING`, `UNREADABLE`).
- `hscaffold.models.managed.drift.reports.drift_report.DriftReport(findings: List[DriftFinding])`, with `is_clean` and `exit_code`.

**Class.** Module `hscaffold.managed.settings.settings_file` (file `src/hscaffold/managed/settings/settings_file.py`):

```python
class SettingsFile:  # no base class
    INDENT: ClassVar[int] = 2
    def __init__(self, merge: Optional[SettingsMerge] = None, text_file: Optional[TextFile] = None, digest: Optional[ContentDigest] = None, logger: Optional[Logger] = None) -> None
    def read(self, path: Path) -> Dict[str, JsonValue]
    def to_text(self, data: Dict[str, JsonValue]) -> str
    def digest(self, harness: Dict[str, JsonValue]) -> str
    def upgrade(self, path: Path, harness: Dict[str, JsonValue]) -> bool
    def uninstall(self, path: Path, harness: Dict[str, JsonValue]) -> bool
    def key_report(self, root: Path, path: str, harness: Dict[str, JsonValue]) -> DriftReport
```

- **read:** returns {} when the file is absent. Raises `SESettingsFileUnreadable` (the file cannot be read: a folder, a permission error, not UTF-8) and `SESettingsFileUnparsable` (not JSON, or not a JSON object).
- **to_text:** `json.dumps(data, indent=2, ensure_ascii=False) + "\n"`, with keys in their order.
- **digest:** `ContentDigest.of` of the UTF-8 bytes of `json.dumps(harness, sort_keys=True, separators=(",", ":"), ensure_ascii=False)`. This is the hash a manifest entry of a key-managed file holds.
- **upgrade:** reads the file, merges the harness part into it with `SettingsMerge.merge`, and writes `to_text(merged)` only when the bytes change, creating missing parent folders. Returns True when it wrote. Raises `SESettingsFileUnreadable` or `SESettingsFileUnparsable` before writing anything, and `SESettingsFileUnwritable` when the write fails.
- **uninstall:** returns False for an absent file. Otherwise it removes the harness part with `SettingsMerge.remove`, deletes the file when the result is {}, else writes `to_text(result)` only when the bytes change, and returns True when it changed the disk. Raises as `upgrade`.
- **key_report:** `root` is the scope root and `path` the file's path relative to it, with `/`. It never writes. The findings are, in order:
  - an absent file: one `DriftFinding(path=path, state=DriftState.MISSING)`;
  - an unreadable or unparsable file: one `DriftFinding(path=path, state=DriftState.UNREADABLE, detail=<the problem>)`;
  - otherwise one `DriftFinding(path=path, state=DriftState.DRIFTED, detail=<key name>)` per name of `SettingsMerge.differences(read, harness)`, sorted by detail.

  It returns `DriftReport(findings=...)`.
~~~~

### <a id="k03"></a>K03: Tests of GitIgnoreFile, the .gitignore entries the engine ensures

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/managed/git_ignores/test_git_ignore_file.py`

**Done when:** `uv run pytest tests/conventions -n 2` passes, and `uv run pytest tests/managed/git_ignores -n 2` collects the tests and fails only because `hscaffold.managed.git_ignores.git_ignore_file` does not exist yet.

**Brief:**

~~~~text
Write the tests of `GitIgnoreFile`, which makes sure that `.gitignore` lists the exceptions of a tool's folder (the person's local settings and the worktrees) without touching the team's own lines (REQ-T13-04, REQ-T13-08). Pin them on the interface below only.

Specifications:
- REQ-T13-04: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md
- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md
- BR-F3-05: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md
- NFR-REL-01: docs/specs/05-non-functional/reliability-and-repeatability.md

One class, `TestGitIgnoreFile`, in `tests/managed/git_ignores/test_git_ignore_file.py`. Behaviours:
- `ensure` on a project with no `.gitignore` creates it with the entries, one per line, ending with `\n`, and returns True;
- the team's own lines are kept in their order, and the missing entries are appended after them;
- a file not ending with a newline gets one before the appended entries;
- a second `ensure` with the same entries returns False and leaves the bytes unchanged;
- an entry already listed as `/entry`, or with surrounding spaces, counts as listed;
- `lists` answers True and False accordingly and writes nothing;
- `.gitignore` being a folder raises `SETextFileUnreadable`.

Use real files under `tmp_path`.

Interface (the tests and the code meet on it): Module `hscaffold.managed.git_ignores.git_ignore_file` (file `src/hscaffold/managed/git_ignores/git_ignore_file.py`, with `__init__.py`).

```python
class GitIgnoreFile:  # no base class
    FILE_NAME: ClassVar[str] = ".gitignore"
    def __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
    def lists(self, root: Path, entry: str) -> bool
    def ensure(self, root: Path, entries: Sequence[str]) -> bool
```

`TextFile` is `hscaffold.managed.texts.text_file.TextFile`, with `read(path) -> str` and `write(path, text) -> None`.

- **lists:** True when `root/.gitignore` has a line which, once stripped, equals `entry` or `"/" + entry`. False when the file is absent or holds no such line. Never writes.
- **ensure:** appends each entry of `entries` that is not listed, in the given order, one per line, after the existing text, adding a `\n` first when the text does not end with one. It creates the file when it is absent. It never removes, reorders or changes an existing line, and writes only when an entry is missing. Returns True when it wrote, False otherwise.
- **Raises:** `SETextFileUnreadable` when the existing file cannot be read, and `SETextFileUnwritable` when it cannot be written. Both come from `hscaffold.managed.exceptions` and are raised by `TextFile`, which the class uses for every read and write.
~~~~

### <a id="k04"></a>K04: Tests of ToolFolder, the check that every file of a tool's folder is managed or an exception

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/managed/tool_folders/test_tool_folder.py`

**Done when:** `uv run pytest tests/conventions -n 2` passes, and `uv run pytest tests/managed/tool_folders -n 2` collects the tests and fails only because `hscaffold.managed.tool_folders.tool_folder` does not exist yet.

**Brief:**

~~~~text
Write the tests of `ToolFolder`. It lists every file under the folders of an AI coding tool (`.claude/`, `.codex/`...) that is neither a managed file of the manifest nor one of the tool's exceptions, and reports each one as a drift finding naming the file (REQ-T13-08, acceptance criterion 4 of the ticket). Pin them on the interface below only.

Specifications:
- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md
- REQ-T07-04: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md
- REQ-T07-03: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md
- BR-F3-03: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md
- UC-F3-04: docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md

One class, `TestToolFolder`, in `tests/managed/tool_folders/test_tool_folder.py`. Behaviours:
- a file planted by hand in `.claude/` is named by `unmanaged()` and gives one `DRIFTED` finding with that path and the detail `ToolFolder.UNMANAGED_DETAIL`;
- the managed files and the exceptions give no finding: an exact file (`.claude/settings.local.json`) and every file below a folder exception ending with `/` (`.claude/worktrees/`, nested files included);
- the files outside the listed folders are ignored (`src/main.py`, `.hscaffold/overrides/...`);
- an absent folder gives no finding;
- the paths use `/` and come out sorted;
- the check creates, changes and deletes no file (compare the tree before and after);
- a clean folder gives a clean `DriftReport` whose `exit_code` is the clean one.

Interface (the tests and the code meet on it): Module `hscaffold.managed.tool_folders.tool_folder` (file `src/hscaffold/managed/tool_folders/tool_folder.py`, with `__init__.py`).

```python
class ToolFolder:  # no base class
    UNMANAGED_DETAIL: ClassVar[str] = "neither managed nor an exception"
    def __init__(self, root: Path, folders: Sequence[str], managed: Iterable[str], exceptions: Sequence[str], logger: Optional[Logger] = None) -> None
    def unmanaged(self) -> List[str]
    def report(self) -> DriftReport
```

**Arguments:**
- `root` is the scope root.
- `folders` are the tool's folders relative to it, with `/` (`.claude`).
- `managed` are the manifest's paths relative to `root`, with `/`.
- `exceptions` are paths relative to `root`. One ending with `/` covers every file below that folder; any other covers that exact file.

**Methods:**
- **unmanaged:** walks every regular file below each folder of `folders` that exists, without following symbolic links. It returns, sorted, the paths relative to `root` with `/` that are neither in `managed` nor covered by an exception. Never writes.
- **report:** returns `DriftReport(findings=[DriftFinding(path=p, state=DriftState.DRIFTED, detail=ToolFolder.UNMANAGED_DETAIL) for p in unmanaged()])`. `DriftReport` is from `hscaffold.models.managed.drift.reports.drift_report`, `DriftFinding` from `hscaffold.models.managed.drift.findings.drift_finding` and `DriftState` from `hscaffold.models.managed.drift.findings.enums`.

Nothing raises: a folder that cannot be listed is logged at `WARNING` and skipped.
~~~~

### <a id="k05"></a>K05: Tests of the three new defaults of AiToolAdapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/adapters/ai/ai_tool_adapter/test_ai_tool_adapter_folders.py`

**Done when:** `uv run pytest tests/conventions -n 2` passes, and `uv run pytest tests/adapters/ai/ai_tool_adapter -n 2` collects the tests and fails only because `AiToolAdapter` has no `tool_folders`, `folder_exceptions` or `key_managed_paths` yet.

**Brief:**

~~~~text
Write the tests of three new public methods of the adapter base class `AiToolAdapter` (I-T05-01). They say which folders a tool owns, which paths in them are exceptions never written and ignored by Git, and which settings files are managed key by key (REQ-T13-03, REQ-T13-04, REQ-T13-08). Pin them on the interface below only.

Specifications:
- I-T05-01: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md
- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md
- REQ-T13-04: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md
- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md

Use the existing stand-in adapters of `tests/adapters/ai/` (`stub_ai_tool_adapter.py`, `no_headless_ai_tool_adapter.py`), read-only. One class, `TestAiToolAdapterFolders`, in the new folder `tests/adapters/ai/ai_tool_adapter/` (tests/adapters/ai already holds 4 of 5 files, so do not add a file there). Behaviours:
- each of the three methods returns [] by default at every declared scope;
- each returns a new list on each call (changing it does not change the next answer);
- each raises `SEAdapterScopeUnsupported` for a scope the adapter does not declare (use a stand-in that declares only the project scope, if one exists, else the contract fakes under `tests/contracts/ai_adapters/fakes/`).

Interface (the tests and the code meet on it): Class `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter(ABC)` (file `src/hscaffold/adapters/ai/ai_tool_adapter.py`) gains three public, non-abstract methods, under "Publicly Exposed Methods". The rest of its interface is unchanged.

```python
def tool_folders(self, scope: AiToolScope) -> List[str]
def folder_exceptions(self, scope: AiToolScope) -> List[str]
def key_managed_paths(self, scope: AiToolScope) -> List[str]
```

- `AiToolScope` is `hscaffold.models.config.ai_tools.enums.AiToolScope` (`PROJECT`, `GLOBAL`).
- Each method first calls `self.scope(scope)`, which raises `SEAdapterScopeUnsupported` (from `hscaffold.models.ai_adapters.exceptions`) for an undeclared scope. In the base class each then returns a new empty list.
- **tool_folders:** the folders, relative to the scope root with `/`, that the tool owns entirely and whose every file must be managed or an exception (`[".claude"]` for Claude Code at project scope).
- **folder_exceptions:** the paths, relative to the scope root, that the engine never writes and that `.gitignore` lists at project scope. A path ending with `/` is a whole folder (`.claude/worktrees/`); any other is one file (`.claude/settings.local.json`).
- **key_managed_paths:** the paths, among those of `files(config, scope)`, of the JSON settings files whose harness part is merged key by key with the team's keys, instead of being written whole.
- An adapter overrides the methods that apply to it, calling `self.scope(scope)` first.
~~~~

### <a id="k06"></a>K06: Tests of the Claude Code settings, CI settings, MCP file, settings check and lifecycle

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/adapters/ai/claude_code/claude_code_adapter/settings/test_claude_code_adapter_settings.py`
- `tests/adapters/ai/claude_code/claude_code_adapter/settings/test_claude_code_adapter_lifecycle.py`
- `tests/adapters/ai/claude_code/claude_code_adapter/settings/test_claude_code_adapter_surfaces.py`
- `tests/adapters/ai/claude_code/claude_code_adapter/settings/conftest.py`
- `tests/adapters/ai/claude_code/claude_code_adapter/test_claude_code_adapter_files.py`
- `tests/adapters/ai/claude_code/claude_code_adapter/test_claude_code_adapter_scopes.py`

**Done when:** `uv run pytest tests/conventions -n 2` passes, and `uv run pytest tests/adapters/ai/claude_code -n 2` collects the tests. The new and updated ones fail only for the missing interface (new methods, templates or managed classes); the tests not touched still pass.

**Brief:**

Write the tests that prove the Claude Code part of T1.11, acceptance criteria 1 to 6 of `docs/tickets/T1.11/TICKET.md`. Pin them on the interface below only.

`tests/adapters/ai/claude_code/claude_code_adapter/` already holds 5 of 5 files, so put the new tests in its new sub-folder `settings/`.

Specifications:
- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md
- REQ-T13-04: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md
- REQ-T13-05: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md
- REQ-T13-07: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-07-settings-and-hooks-are-checked.md
- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md
- REQ-T13-09: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md
- REQ-T08-04: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md
- REQ-T07-02: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md
- REQ-T07-04: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md
- BR-F3-03: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md
- BR-F3-05: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md
- BR-F3-06: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md
- UC-F3-04: docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md

The `upgrade`, `uninstall` and `doctor` commands are T1.10's. Here an upgrade means rendering the harness part from the adapter's template (`TemplateRenderer(ClaudeCodeAdapter().templates()).render("claude-code/settings", config)`, parsed with `json.loads`) and calling `SettingsFile().upgrade` and `GitIgnoreFile().ensure(project, adapter.folder_exceptions(AiToolScope.PROJECT))`. Write shared fixtures in `settings/conftest.py`: a `HarnessConfig` validated as in `tests/adapters/ai/codex/codex_adapter/test_codex_adapter_registration.py`, with `ai-tools: [{id: claude-code, scope: project}]`.

**test_claude_code_adapter_settings.py**, class `TestClaudeCodeAdapterSettings`:
- the rendered settings hold `permissions.allow == ["Bash(hscaffold doctor)"]`;
- `permissions.deny` holds exactly the six entries of the interface;
- the five hooks of `HOOK_EVENTS` sit under their event as `hscaffold hook <name>`;
- `env` holds the three keys of the interface;
- `statusLine` is as in the interface;
- the CI settings template holds the `guard-role` hook and exactly the twelve CI deny entries;
- `.mcp.json` renders to `{"mcpServers": {}}`;
- `tool_folders`, `folder_exceptions` and `key_managed_paths` give the pinned values at both scopes;
- `settings_problems` returns [] for the rendered settings, plus the rendered settings merged with a team allow entry (`Bash(npm test)`) and a team hook (`./scripts/lint.sh`);
- `settings_problems` names `allow entry wider than the read-only list: Bash(git push:*)`, `allow entry wider than the read-only list: Bash`, and `hook command not in the catalogue: hscaffold hook unknown`.

**test_claude_code_adapter_lifecycle.py**, class `TestClaudeCodeAdapterLifecycle`:
- **AC1:** a project settings file with a team allow entry and a team hook, upgraded twice: both stay, the harness keys are added once, and the second run changes no byte.
- **AC2:** after the upgrade, removing `Bash(git push:*)` from `permissions.deny` makes `SettingsFile().key_report(project, ".claude/settings.json", harness)` fail, naming `permissions.deny["Bash(git push:*)"]`.
- **AC3:** `.claude/settings.local.json` written beforehand keeps its `ContentDigest().of_file` hash through the upgrade, and `.gitignore` lists it and `.claude/worktrees/`.
- **AC4:** generate the Claude Code project files with `Generation` (the content of the key-managed paths through `SettingsFile`, the others rendered), then plant `.claude/notes.md`. `ToolFolder(project, adapter.tool_folders(PROJECT), manifest paths, adapter.folder_exceptions(PROJECT)).report()` fails and names `.claude/notes.md`, and it is clean before the planting.
- **AC5:** with the harness keys and the team's own, delete the manifest's other files (as uninstall would), then call `SettingsFile().uninstall`. `.claude/` then holds only `settings.local.json` and `settings.json` with the team's keys only.

**test_claude_code_adapter_surfaces.py**, class `TestClaudeCodeAdapterSurfaces` (**AC6**):
- `files(config, PROJECT)` covers every Claude Code surface of the REQ-T13-09 table: `CLAUDE.md`, a file under `.claude/rules/`, files under `.claude/agents/` and `.claude/skills/`, `.claude/settings.json`, `.mcp.json` and `.claude/ci/settings.json`;
- after a `Generation` in a temporary project, the manifest lists each of those paths;
- a forbidden push is refused: the rendered `permissions.deny` holds `Bash(git push:*)`, and `hooks.PreToolUse` runs `hscaffold hook guard-git` on the `Bash` matcher;
- no CI or settings file is listed at the global scope.

**Existing files:** update `test_claude_code_adapter_files.py` and `test_claude_code_adapter_scopes.py` only where they assert the old file list, kinds or templates: the project scope now also lists `.claude/ci/settings.json` (kind `CI`) and `.mcp.json` (kind `PERMISSIONS`), and `FileKind.CI` is a project kind.

Interface (the tests and the code meet on it): **Used from the managed layer (written by other tasks of this ticket):**
- `hscaffold.managed.settings.settings_file.SettingsFile()`, with:
  - `read(path: Path) -> Dict[str, JsonValue]` ({} when absent);
  - `upgrade(path: Path, harness: Dict[str, JsonValue]) -> bool` (merges key by key, writes only on change, True when written);
  - `uninstall(path: Path, harness: Dict[str, JsonValue]) -> bool` (removes the harness keys, deletes an emptied file);
  - `digest(harness) -> str`;
  - `to_text(data) -> str`;
  - `key_report(root: Path, path: str, harness) -> DriftReport`: one `DRIFTED` `DriftFinding` per missing or changed harness key, whose detail is the key name, e.g. `permissions.deny["Bash(git push:*)"]`; one `MISSING` for an absent file; one `UNREADABLE` for an unparsable file.
- `hscaffold.managed.git_ignores.git_ignore_file.GitIgnoreFile()`, with `lists(root: Path, entry: str) -> bool` and `ensure(root: Path, entries: Sequence[str]) -> bool`.
- `hscaffold.managed.tool_folders.tool_folder.ToolFolder(root: Path, folders: Sequence[str], managed: Iterable[str], exceptions: Sequence[str])`, with `unmanaged() -> List[str]` and `report() -> DriftReport`. Its findings are `DRIFTED`, with detail `ToolFolder.UNMANAGED_DETAIL == "neither managed nor an exception"`.
- Existing: `hscaffold.managed.generations.generation.Generation(scope_root, scope, engine_version).generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`; `hscaffold.managed.templates.template_renderer.TemplateRenderer(templates).render(template_id, config) -> RenderedFile`; `hscaffold.managed.digests.digest.ContentDigest().of_file(path)`; `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path, tool, kind, template, override)`.

**Base class** `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter` gains `tool_folders(scope: AiToolScope) -> List[str]`, `folder_exceptions(scope: AiToolScope) -> List[str]` and `key_managed_paths(scope: AiToolScope) -> List[str]`. Each calls `self.scope(scope)` first, so it raises `SEAdapterScopeUnsupported` for an undeclared scope, and returns [] by default.

**Class** `hscaffold.adapters.ai.claude_code.claude_code_adapter.ClaudeCodeAdapter(AiToolAdapter)` (file `src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py`).

New or changed class constants:
- `PROJECT_KINDS` now also holds `FileKind.CI`.
- `CI_SETTINGS_PATH: ClassVar[str] = ".claude/ci/settings.json"`.
- `MCP_PATH: ClassVar[str] = ".mcp.json"`.
- `LOCAL_SETTINGS_PATH: ClassVar[str] = ".claude/settings.local.json"`.
- `WORKTREES_FOLDER: ClassVar[str] = ".claude/worktrees/"`.
- `READ_ONLY_ALLOW: ClassVar[Tuple[str, ...]] = ("Bash(hscaffold doctor)",)`.
- `WIDE_ALLOW_PATTERNS: ClassVar[Tuple[str, ...]]`: the allow entries refused as wider than the read-only list. They are `Bash`, `Bash(*)` and any entry starting with `Bash(git commit`, `Bash(git merge`, `Bash(git rebase`, `Bash(git stash`, `Bash(git reset`, `Bash(git push`, `Bash(gh pr merge`, `Bash(git:` or `Bash(gh:`.

New public methods:
- `tool_folders(scope)`: `[".claude"]` at `PROJECT`, `[]` at `GLOBAL`.
- `folder_exceptions(scope)`: `[".claude/settings.local.json", ".claude/worktrees/"]` at `PROJECT`, `[]` at `GLOBAL`.
- `key_managed_paths(scope)`: `[".claude/settings.json", ".mcp.json"]` at `PROJECT`, `[]` at `GLOBAL`.
- `settings_problems(self, settings: Dict[str, JsonValue]) -> List[str]`: pure, never opens a file, returns the problems sorted:
  - `allow entry wider than the read-only list: <entry>` for each entry of `permissions.allow` that matches `WIDE_ALLOW_PATTERNS`;
  - `hook command not in the catalogue: <command>` for each hook command starting with `HOOK_COMMAND_PREFIX` (`hscaffold hook `) whose name is neither a key of `HOOK_EVENTS` nor `guard-role`.

  The team's own hooks (commands not starting with the prefix) and allow entries that are not wide are no problem.

`files(config, AiToolScope.PROJECT)` also lists, after the existing files:
- `FileSpec(kind=FileKind.CI, path=".claude/ci/settings.json", template="claude-code/ci-settings", template_version="1", repository_only=True)`;
- `FileSpec(kind=FileKind.PERMISSIONS, path=".mcp.json", template="claude-code/mcp", template_version="1", repository_only=True)`.

`templates()` also gives `claude-code/ci-settings` (file `templates/ci/settings.json`) and `claude-code/mcp` (file `templates/mcp.json`).

**Template `claude-code/settings`** (`templates/settings.json`), a JSON object:
- `permissions.allow`: `["Bash(hscaffold doctor)"]`.
- `permissions.deny`: `["Bash(git commit:*)", "Bash(git merge:*)", "Bash(git rebase:*)", "Bash(git stash:*)", "Bash(git reset:*)", "Bash(git push:*)"]`.
- `hooks`: the existing five hooks, unchanged (`PreToolUse` Bash → `hscaffold hook guard-git`, `PreToolUse` `Write|Edit` → `hscaffold hook guard-ownership`, `PostToolUse` `Write|Edit` → `hscaffold hook format-edited`, `SubagentStop` → `hscaffold hook check-touched`, `SessionStart` → `hscaffold hook sync-branches`).
- `env`: `{"BASH_DEFAULT_TIMEOUT_MS": "7200000", "BASH_MAX_TIMEOUT_MS": "7200000", "HSCAFFOLD_WORKTREE_BASE": ".claude/worktrees"}`.
- `statusLine`: `{"type": "command", "command": "hscaffold status-line"}`.

**Template `claude-code/ci-settings`** (`templates/ci/settings.json`):
- `hooks.PreToolUse`: `[{"matcher": "*", "hooks": [{"type": "command", "command": "hscaffold hook guard-role"}]}]`.
- `permissions.deny`, exactly these twelve: `Bash(gh pr merge:*)`, `Bash(git merge:*)`, `Bash(gh pr ready:*)`, `Bash(gh project item-edit:*)`, `Bash(gh label delete:*)`, `Bash(gh workflow run:*)`, `Bash(gh release create:*)`, `Bash(kubectl apply:*)`, `Bash(kubectl delete:*)`, `Bash(helm upgrade:*)`, `Bash(helm uninstall:*)`, `Bash(terraform apply:*)`, `Bash(terraform destroy:*)`.

  That list counts 13 entries. **The implementer keeps the twelve that REQ-T13-05 lists, merging a pull request and merging a branch counted once each, so the test asserts the exact tuple of the class constant `CI_DENY: ClassVar[Tuple[str, ...]]`, which equals `permissions.deny` of the CI template.**

**Template `claude-code/mcp`** (`templates/mcp.json`): `{"mcpServers": {}}`.

### <a id="k07"></a>K07: Tests of the surfaces and folder declarations of Codex, Gemini CLI, Cursor and Antigravity CLI

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/adapters/ai/codex/codex_adapter/surfaces/test_codex_adapter_surfaces.py`
- `tests/adapters/ai/gemini/gemini_adapter/surfaces/test_gemini_adapter_surfaces.py`
- `tests/adapters/ai/cursor/cursor_adapter/surfaces/test_cursor_adapter_surfaces.py`
- `tests/adapters/ai/antigravity/antigravity_adapter/surfaces/test_antigravity_adapter_surfaces.py`
- `tests/adapters/ai/cursor/cursor_adapter/test_cursor_adapter_files.py`
- `tests/adapters/ai/cursor/templates/test_templates_catalog.py`
- `tests/adapters/ai/cursor/templates/test_templates_generation.py`
- `tests/adapters/ai/cursor/templates/test_templates_rendering.py`

**Done when:** `uv run pytest tests/conventions -n 2` passes, and `uv run pytest tests/adapters/ai/codex tests/adapters/ai/gemini tests/adapters/ai/cursor tests/adapters/ai/antigravity -n 2` collects the tests. The new ones fail only for the missing methods or the missing Cursor rules template; the tests not touched still pass.

**Brief:**

~~~~text
Write, for each of the four other AI coding tools, the test of acceptance criterion 6 of `docs/tickets/T1.11/TICKET.md`. It checks that every surface of the REQ-T13-09 table that the tool has at project scope is written and listed in the manifest, and that a forbidden push by that tool's agent is refused. It also checks the folder declarations the engine needs for REQ-T13-08 and REQ-T13-04. Pin the tests on the interface below only.

Each adapter's test folder already holds 5 of 5 files, so put each new test in a new sub-folder `surfaces/` of it.

Specifications:
- REQ-T13-09: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md
- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md
- REQ-T13-04: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md
- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md
- REQ-T08-04: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md
- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md
- REQ-T07-02: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md
- BR-F3-05: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md

For each adapter, one class: `TestCodexAdapterSurfaces`, `TestGeminiAdapterSurfaces`, `TestCursorAdapterSurfaces` and `TestAntigravityAdapterSurfaces`. Each covers:
1. `files(config, AiToolScope.PROJECT)` (a `HarnessConfig` with that tool chosen at project scope, built as in `tests/adapters/ai/codex/codex_adapter/test_codex_adapter_registration.py`) holds a path for each surface of the interface's table for that tool.
2. `Generation(project, AiToolScope.PROJECT, "0.0.0").generate(...)`, given each spec as a `ManagedFile` with its template's bytes (read the template file the adapter points to), writes a manifest whose `is_managed` is True for each of those paths.
3. A forbidden push is refused, as the interface defines it for that tool.
4. `tool_folders`, `folder_exceptions` and `key_managed_paths` give the pinned values at project scope; they give `[]` at global scope where the adapter declares it, or raise `SEAdapterScopeUnsupported` where it does not.
5. Every path of `folder_exceptions(PROJECT)` and `key_managed_paths(PROJECT)` is consistent: no exception is a path of `files()`, and every key-managed path is one.

**Existing Cursor tests:** leave them as they are. The editor rules file `.cursor/rules/hscaffold.mdc` is the existing template `cursor-rule-hscaffold` of T1.09, so Cursor's list and count of templates do not change (owner, 2026-12-06).

Interface (the tests and the code meet on it): **Base class** `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter` gains three public methods:

```python
def tool_folders(self, scope: AiToolScope) -> List[str]
def folder_exceptions(self, scope: AiToolScope) -> List[str]
def key_managed_paths(self, scope: AiToolScope) -> List[str]
```

Each calls `self.scope(scope)` first, which raises `SEAdapterScopeUnsupported` (from `hscaffold.models.ai_adapters.exceptions`) for an undeclared scope, and returns a new `[]` by default. An adapter overrides them, calling `self.scope(scope)` first.

**Overrides, with values at `AiToolScope.PROJECT` and `[]` at `GLOBAL`** where the adapter declares that scope:
- `hscaffold.adapters.ai.codex.codex_adapter.CodexAdapter`: `tool_folders` → `[".codex"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`. Its TOML `config.toml` stays a whole managed file.
- `hscaffold.adapters.ai.gemini.gemini_adapter.GeminiAdapter`: `tool_folders` → `[".gemini"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[".gemini/settings.json"]`.
- `hscaffold.adapters.ai.cursor.cursor_adapter.CursorAdapter`: `tool_folders` → `[".cursor", ".grok"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.
- `hscaffold.adapters.ai.antigravity.antigravity_adapter.AntigravityAdapter`: `tool_folders` → `[".agents"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.

**Surfaces at project scope that `files(config, PROJECT)` must cover** (REQ-T13-09 table; status lines and CI files left out, see the assumptions). A folder entry means at least one path under it.
- **Codex:** `AGENTS.md`; `.codex/agents/` (`.toml`); `.agents/skills/`; `.codex/config.toml` (settings and MCP servers); `.codex/rules/` (`.rules`); `.codex/hooks.json`.
- **Gemini CLI:** `GEMINI.md`; `.gemini/agents/`; `.gemini/skills/`; `.gemini/commands/` (`.toml`); `.gemini/settings.json` (settings, hooks and MCP servers).
- **Cursor / Grok Build:**
  - `AGENTS.md`;
  - `.cursor/rules/` (`.mdc`), given by the existing template `cursor-rule-hscaffold` that T1.09 delivered (keep its id and add no other template for this file), kind `rule`, file `cursor/rules/hscaffold.mdc`, target `.cursor/rules/hscaffold.mdc`, project scope, repository-only;
  - `.grok/rules/`; `.cursor/agents/`; `.cursor/skills/`; `.cursor/commands/`; `.grok/skills/`; `.grok/config.toml`; `.cursor/hooks.json`; `.grok/hooks/`; `.cursor/mcp.json`.
- **Antigravity CLI:** `AGENTS.md`; `.agents/rules/` and `.agents/rules.json`; `.agents/agents/`; `.agents/skills/`; `.agents/hooks.json`; the MCP file under `.agents/` that the adapter targets for its `mcp-config` template.

**A forbidden push is refused** when the template text of the tool's permissions file denies `git push`, or the tool's hooks file runs a command starting with `hscaffold hook guard` on its shell tool:
- **Codex:** `.codex/rules/hscaffold.rules` forbids `git push`, or `.codex/hooks.json` runs `hscaffold hook guard`.
- **Gemini CLI:** `tools.exclude` of `.gemini/settings.json` holds `run_shell_command(git push)`.
- **Cursor:** `.cursor/hooks.json` runs a `hscaffold hook guard` command.
- **Antigravity CLI:** `.agents/hooks.json` runs a `hscaffold hook guard` command.

**Used, unchanged:**
- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str).generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`.
- `Manifest.is_managed(path: str) -> bool`.
- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path, tool, kind: ManagedFileKind, template, override=None)`.
- `FileSpec(kind, path, template, template_version, repository_only)`.
~~~~

### <a id="k08"></a>K08: Tests of the registration of the gemini, cursor and antigravity adapters

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/adapters/ai/registrations/test_ai_tool_registrations.py`

**Done when:** `uv run pytest tests/conventions -n 2` passes, and `uv run pytest tests/adapters/ai/registrations -n 2` fails only on the three missing entry points (the contract checks run on the classes imported directly pass).

**Brief:**

~~~~text
Write the tests of acceptance criterion 7 of `docs/tickets/T1.11/TICKET.md`. The registry of the entry-point group `hscaffold.ai_tools` must find the Gemini CLI, Cursor and Antigravity CLI adapters, and the contract suite of `tests/contracts/ai_adapters/` must run on each class (I-T01-03, I-T05-01).

Put it in the new folder `tests/adapters/ai/registrations/`, since `tests/adapters/ai/` holds 4 of 5 files and each adapter's test folder 5 of 5.

Specifications:
- I-T01-03: docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md
- I-T05-01: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md

One class, `TestAiToolRegistrations`, parametrised over `("gemini", GeminiAdapter)`, `("cursor", CursorAdapter)` and `("antigravity", AntigravityAdapter)`. Model it on `tests/adapters/ai/codex/codex_adapter/test_codex_adapter_registration.py`, which you read but do not change. Behaviours:
- each name is in `Registry().names(RegistryKind.AI_TOOL)`;
- `Registry().get(RegistryKind.AI_TOOL, name)` is the class;
- the class given by the registry passes, through `AiAdapterContract()`, the checks `check_scopes`, `check_target_paths`, `check_undeclared_scope`, `check_global_scope` (for an adapter that declares the global scope; skip it otherwise, as the contract allows), `check_capabilities`, `check_headless_commands`, `check_missing_executable`, `check_instruction_files`, `check_forbidden_actions` and `check_interface_version`;
- `claude-code` and `codex` are still listed.

The config of each case names the tool's id under `ai-tools`, at project scope.

Interface (the tests and the code meet on it): `pyproject.toml`, `[project.entry-points."hscaffold.ai_tools"]`, holds after the existing `claude-code` and `codex`:

```toml
gemini = "hscaffold.adapters.ai.gemini.gemini_adapter:GeminiAdapter"
cursor = "hscaffold.adapters.ai.cursor.cursor_adapter:CursorAdapter"
antigravity = "hscaffold.adapters.ai.antigravity.antigravity_adapter:AntigravityAdapter"
```

`uv.lock` is refreshed (`uv lock`) and the environment synced (`uv sync`), so that the installed metadata carries them.

**Used, unchanged:**
- `hscaffold.registry.registry.Registry()`, with `names(kind: RegistryKind) -> List[str]` and `get(kind: RegistryKind, name: str) -> type`.
- `hscaffold.models.registry.enums.RegistryKind.AI_TOOL`.
- `tests.contracts.ai_adapters.ai_adapter_contract.AiAdapterContract`, with the checks of `test_codex_adapter_registration.py`.
- The classes `GeminiAdapter`, `CursorAdapter` and `AntigravityAdapter` of `hscaffold.adapters.ai.<tool>.<tool>_adapter`.
~~~~

### <a id="k09"></a>K09: Implement SettingsMerge

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K10](#k10), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/managed/settings/__init__.py`
- `src/hscaffold/managed/settings/merges/__init__.py`
- `src/hscaffold/managed/settings/merges/settings_merge.py`

**Done when:** `uv run pytest tests/managed/settings/merges -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

~~~~text
Implement `SettingsMerge`, the pure key-by-key merge of the harness's part of a settings document with the team's own keys, exactly as the interface pins it, so that the tests of K01 (`tests/managed/settings/merges/test_settings_merge.py`) pass. Do not change the tests.

Specifications:
- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md
- D35: docs/specs/06-decisions/technical/d35-ai-tool-settings-and-hooks-are-managed-files.md
- BR-F3-06: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md

The class mirrors `src/hscaffold/managed/overrides/merges/override_merge.py` in shape. Follow AGENT.md:
- Google docstrings on the class and every method, private ones included;
- the two banners, and logging through the logger argument at `DEBUG` for decisions and `INFO` for what was done;
- no module-level code, `typing` generics, no `|` unions, no `Any`/`object`;
- `from __future__ import annotations` first, and the import group comments;
- British English.

**No content of a settings value is logged**, only key counts and names.

Interface (the tests and the code meet on it): Module `hscaffold.managed.settings.merges.settings_merge` (file `src/hscaffold/managed/settings/merges/settings_merge.py`, with `__init__.py` in `settings/` and `settings/merges/`).

```python
class SettingsMerge:  # no base class
    def __init__(self, logger: Optional[Logger] = None) -> None
    def merge(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> Dict[str, JsonValue]
    def remove(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> Dict[str, JsonValue]
    def differences(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> List[str]
```

`JsonValue` is `pydantic.JsonValue`. No method mutates its arguments: each returns new objects. Nothing raises.

**merge:** returns a new dict.
- The keys of `current` come first, in their order, then the keys of `harness` that `current` lacks, in harness order.
- For a key in both: if both values are dicts, they merge recursively. If both are lists, the result is the current list followed by each harness item not already in it (compared with `==`), order kept. Otherwise the harness value replaces the current one.
- `merge(merge(c, h), h) == merge(c, h)`.

**remove:** returns a new dict without the harness's part.
- For each key of `harness` present in `current`: if both values are dicts, the removal recurses, and the key is dropped when the result is empty. If both are lists, the items equal to a harness item are removed, and the key is dropped when the list becomes empty. Otherwise the key is dropped.
- Keys absent from `harness` are kept unchanged.

**differences:** names each part of `harness` that `current` lacks or holds differently. Returns a sorted list of key names.
- The name is the dotted path of keys from the top (`env.BASH_MAX_TIMEOUT_MS`).
- A list item that is missing is named by the path followed by `[` + `json.dumps(item, sort_keys=True, ensure_ascii=False)` + `]`, so a removed deny entry is `permissions.deny["Bash(git push:*)"]`.
- A dict of `harness` facing a non-dict in `current` is named by its path. A scalar that differs or is absent is named by its path.
- Returns [] when `current` holds the whole harness part.
~~~~

### <a id="k11"></a>K11: Implement GitIgnoreFile

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K15](#k15), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/managed/git_ignores/__init__.py`
- `src/hscaffold/managed/git_ignores/git_ignore_file.py`

**Done when:** `uv run pytest tests/managed/git_ignores -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

~~~~text
Implement `GitIgnoreFile` exactly as the interface pins it, so that the tests of K03 (`tests/managed/git_ignores/test_git_ignore_file.py`) pass. Do not change the tests. The class makes sure `.gitignore` lists the exceptions of a tool's folder (the person's local settings and the worktrees) and never touches the team's own lines.

Specifications:
- REQ-T13-04: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md
- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md
- NFR-REL-01: docs/specs/05-non-functional/reliability-and-repeatability.md

Read and write through `TextFile`. Follow AGENT.md:
- docstrings, banners, imports and typing as the other classes of `src/hscaffold/managed/`;
- logging at `DEBUG` and `INFO`, with the entries counted and never the file's content;
- run again, it writes nothing.

Interface (the tests and the code meet on it): Module `hscaffold.managed.git_ignores.git_ignore_file` (file `src/hscaffold/managed/git_ignores/git_ignore_file.py`, with `__init__.py`).

```python
class GitIgnoreFile:  # no base class
    FILE_NAME: ClassVar[str] = ".gitignore"
    def __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
    def lists(self, root: Path, entry: str) -> bool
    def ensure(self, root: Path, entries: Sequence[str]) -> bool
```

`TextFile` is `hscaffold.managed.texts.text_file.TextFile`, with `read(path) -> str` and `write(path, text) -> None`.

- **lists:** True when `root/.gitignore` has a line which, once stripped, equals `entry` or `"/" + entry`. False when the file is absent or holds no such line. Never writes.
- **ensure:** appends each entry of `entries` that is not listed, in the given order, one per line, after the existing text, adding a `\n` first when the text does not end with one. It creates the file when it is absent. It never removes, reorders or changes an existing line, and writes only when an entry is missing. Returns True when it wrote, False otherwise.
- **Raises:** `SETextFileUnreadable` when the existing file cannot be read, and `SETextFileUnwritable` when it cannot be written. Both come from `hscaffold.managed.exceptions` and are raised by `TextFile`, which the class uses for every read and write.
~~~~

### <a id="k12"></a>K12: Implement ToolFolder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K15](#k15), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/managed/tool_folders/__init__.py`
- `src/hscaffold/managed/tool_folders/tool_folder.py`

**Done when:** `uv run pytest tests/managed/tool_folders -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

~~~~text
Implement `ToolFolder` exactly as the interface pins it, so that the tests of K04 (`tests/managed/tool_folders/test_tool_folder.py`) pass. Do not change the tests. It names every file of an AI coding tool's folder that is neither a managed file of the manifest nor an exception, as a drift finding whose fix is the overrides folder.

Specifications:
- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md
- REQ-T07-04: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md
- BR-F3-03: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md
- UC-F3-04: docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md

**The check writes nothing** and does not follow symbolic links. It logs at `INFO` the counts checked and found, and at `WARNING` a folder it cannot list. Follow AGENT.md like `src/hscaffold/managed/drift/drift_check.py`.

Interface (the tests and the code meet on it): Module `hscaffold.managed.tool_folders.tool_folder` (file `src/hscaffold/managed/tool_folders/tool_folder.py`, with `__init__.py`).

```python
class ToolFolder:  # no base class
    UNMANAGED_DETAIL: ClassVar[str] = "neither managed nor an exception"
    def __init__(self, root: Path, folders: Sequence[str], managed: Iterable[str], exceptions: Sequence[str], logger: Optional[Logger] = None) -> None
    def unmanaged(self) -> List[str]
    def report(self) -> DriftReport
```

**Arguments:**
- `root` is the scope root.
- `folders` are the tool's folders relative to it, with `/` (`.claude`).
- `managed` are the manifest's paths relative to `root`, with `/`.
- `exceptions` are paths relative to `root`. One ending with `/` covers every file below that folder; any other covers that exact file.

**Methods:**
- **unmanaged:** walks every regular file below each folder of `folders` that exists, without following symbolic links. It returns, sorted, the paths relative to `root` with `/` that are neither in `managed` nor covered by an exception. Never writes.
- **report:** returns `DriftReport(findings=[DriftFinding(path=p, state=DriftState.DRIFTED, detail=ToolFolder.UNMANAGED_DETAIL) for p in unmanaged()])`. `DriftReport` is from `hscaffold.models.managed.drift.reports.drift_report`, `DriftFinding` from `hscaffold.models.managed.drift.findings.drift_finding` and `DriftState` from `hscaffold.models.managed.drift.findings.enums`.

Nothing raises: a folder that cannot be listed is logged at `WARNING` and skipped.
~~~~

### <a id="k13"></a>K13: Add tool_folders, folder_exceptions and key_managed_paths to AiToolAdapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19), [K15](#k15), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/adapters/ai/ai_tool_adapter.py`

**Done when:** `uv run pytest tests/adapters/ai tests/contracts/ai_adapters -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

~~~~text
Add the three public, non-abstract methods pinned below to the base class `AiToolAdapter`, so that the tests of K05 (`tests/adapters/ai/ai_tool_adapter/test_ai_tool_adapter_folders.py`) pass. All the existing tests of `tests/adapters/ai/` and `tests/contracts/ai_adapters/` must still pass. Do not change the tests.

Specifications:
- I-T05-01: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md
- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md
- REQ-T13-04: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md
- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md

Put them under "Publicly Exposed Methods", each with a Google docstring (`Args:`, `Returns:`, `Raises:`) and a `DEBUG` log. Keep the class's note that the adapter never writes or opens a file. Change nothing else of the class.

Interface (the tests and the code meet on it): Class `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter(ABC)` (file `src/hscaffold/adapters/ai/ai_tool_adapter.py`) gains three public, non-abstract methods, under "Publicly Exposed Methods". The rest of its interface is unchanged.

```python
def tool_folders(self, scope: AiToolScope) -> List[str]
def folder_exceptions(self, scope: AiToolScope) -> List[str]
def key_managed_paths(self, scope: AiToolScope) -> List[str]
```

- `AiToolScope` is `hscaffold.models.config.ai_tools.enums.AiToolScope` (`PROJECT`, `GLOBAL`).
- Each method first calls `self.scope(scope)`, which raises `SEAdapterScopeUnsupported` (from `hscaffold.models.ai_adapters.exceptions`) for an undeclared scope. In the base class each then returns a new empty list.
- **tool_folders:** the folders, relative to the scope root with `/`, that the tool owns entirely and whose every file must be managed or an exception (`[".claude"]` for Claude Code at project scope).
- **folder_exceptions:** the paths, relative to the scope root, that the engine never writes and that `.gitignore` lists at project scope. A path ending with `/` is a whole folder (`.claude/worktrees/`); any other is one file (`.claude/settings.local.json`).
- **key_managed_paths:** the paths, among those of `files(config, scope)`, of the JSON settings files whose harness part is merged key by key with the team's keys, instead of being written whole.
- An adapter overrides the methods that apply to it, calling `self.scope(scope)` first.
~~~~

### <a id="k14"></a>K14: Register the gemini, cursor and antigravity adapters and refresh uv.lock

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K08](#k08) | [K22](#k22), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `pyproject.toml`
- `uv.lock`

**Done when:** `uv lock --check` passes after `uv lock`, and after `uv sync`, `uv run pytest tests/adapters/ai/registrations tests/registry -n 2` passes.

**Brief:**

~~~~text
Add the three entry points pinned below to `[project.entry-points."hscaffold.ai_tools"]` of `pyproject.toml`, after `claude-code` and `codex`, in the order gemini, cursor, antigravity. Then refresh `uv.lock` with `uv lock` and run `uv sync`, so that the registry finds them (I-T01-03). Change nothing else of either file.

Specifications:
- I-T01-03: docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md
- I-T05-01: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md

The tests of K08 (`tests/adapters/ai/registrations/test_ai_tool_registrations.py`) must pass. This work was moved here from T1.08, T1.09 and T1.12 by the owner on 2026-12-06.

Interface (the tests and the code meet on it): `pyproject.toml`, `[project.entry-points."hscaffold.ai_tools"]`, holds after the existing `claude-code` and `codex`:

```toml
gemini = "hscaffold.adapters.ai.gemini.gemini_adapter:GeminiAdapter"
cursor = "hscaffold.adapters.ai.cursor.cursor_adapter:CursorAdapter"
antigravity = "hscaffold.adapters.ai.antigravity.antigravity_adapter:AntigravityAdapter"
```

`uv.lock` is refreshed (`uv lock`) and the environment synced (`uv sync`), so that the installed metadata carries them.

**Used, unchanged:**
- `hscaffold.registry.registry.Registry()`, with `names(kind: RegistryKind) -> List[str]` and `get(kind: RegistryKind, name: str) -> type`.
- `hscaffold.models.registry.enums.RegistryKind.AI_TOOL`.
- `tests.contracts.ai_adapters.ai_adapter_contract.AiAdapterContract`, with the checks of `test_codex_adapter_registration.py`.
- The classes `GeminiAdapter`, `CursorAdapter` and `AntigravityAdapter` of `hscaffold.adapters.ai.<tool>.<tool>_adapter`.
~~~~

### <a id="k10"></a>K10: Implement SettingsFile and the SESettingsFileError family

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K09](#k09) | [K15](#k15), [K20](#k20), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/managed/settings/settings_file.py`
- `src/hscaffold/managed/exceptions/settings_file_errors.py`
- `src/hscaffold/managed/exceptions/__init__.py`
- `src/hscaffold/models/managed/drift/reports/drift_report.py`

**Done when:** `uv run pytest tests/managed -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

~~~~text
Implement `SettingsFile` and its error family, exactly as the interface pins them, so that the tests of K02 pass. Those tests are `tests/managed/settings/settings_file/` and `tests/managed/exceptions/test_settings_file_errors.py`; do not change them.

Specifications:
- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md
- REQ-T13-04: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md
- REQ-T07-04: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md
- BR-F3-03: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md
- BR-F3-06: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md
- NFR-REL-01 and NFR-REL-07: docs/specs/05-non-functional/reliability-and-repeatability.md

**Errors:**
- Write `settings_file_errors.py` as the other families of `src/hscaffold/managed/exceptions/` (`manifest_file_errors.py`): base first, then the others sorted by name, each with its docstring.
- Add the four to `exceptions/__init__.py` in its sorted `__all__`. The folder then holds 5 of 5 Python files, which is allowed.

**SettingsFile:**
- Read and write through `TextFile`, so that the line ends and the encoding are the same everywhere, and turn its `SETextFileUnreadable`/`SETextFileUnwritable` into the pinned `SESettingsFile*` errors with `from error`.
- Log at `ERROR` just before each raise. A message of two sentences puts one per line, the first line ending with `# noqa: E501`.
- **Never log the content of a settings file**, only paths and counts.
- A refusal writes nothing.

Interface (the tests and the code meet on it): **Errors.** Module `hscaffold.managed.exceptions.settings_file_errors` (file `src/hscaffold/managed/exceptions/settings_file_errors.py`), re-exported by `hscaffold.managed.exceptions` in its sorted `__all__`:

```python
class SESettingsFileError(SEError)  # SEError from hscaffold.exceptions.base_exceptions; constructor (cause: str, action: str)
class SESettingsFileUnparsable(SESettingsFileError)  # the file is not JSON, or its JSON is not an object
class SESettingsFileUnreadable(SESettingsFileError)  # the file cannot be read
class SESettingsFileUnwritable(SESettingsFileError)  # the file or its folders cannot be written or removed
```

**Used, not changed:**
- `hscaffold.managed.settings.merges.settings_merge.SettingsMerge`:
  - `merge(current, harness) -> Dict[str, JsonValue]`;
  - `remove(current, harness) -> Dict[str, JsonValue]`;
  - `differences(current, harness) -> List[str]`, where a missing list item is named `path[<json.dumps(item, sort_keys=True, ensure_ascii=False)>]`, e.g. `permissions.deny["Bash(git push:*)"]`, and a scalar or key by its dotted path.
- `hscaffold.managed.digests.digest.ContentDigest.of(content: bytes) -> str`.
- `hscaffold.managed.texts.text_file.TextFile`.
- `hscaffold.models.managed.drift.findings.drift_finding.DriftFinding(path: str, state: DriftState, detail: Optional[str])`.
- `hscaffold.models.managed.drift.findings.enums.DriftState` (`DRIFTED`, `MISSING`, `UNREADABLE`).
- `hscaffold.models.managed.drift.reports.drift_report.DriftReport(findings: List[DriftFinding])`, with `is_clean` and `exit_code`.

**Class.** Module `hscaffold.managed.settings.settings_file` (file `src/hscaffold/managed/settings/settings_file.py`):

```python
class SettingsFile:  # no base class
    INDENT: ClassVar[int] = 2
    def __init__(self, merge: Optional[SettingsMerge] = None, text_file: Optional[TextFile] = None, digest: Optional[ContentDigest] = None, logger: Optional[Logger] = None) -> None
    def read(self, path: Path) -> Dict[str, JsonValue]
    def to_text(self, data: Dict[str, JsonValue]) -> str
    def digest(self, harness: Dict[str, JsonValue]) -> str
    def upgrade(self, path: Path, harness: Dict[str, JsonValue]) -> bool
    def uninstall(self, path: Path, harness: Dict[str, JsonValue]) -> bool
    def key_report(self, root: Path, path: str, harness: Dict[str, JsonValue]) -> DriftReport
```

- **read:** returns {} when the file is absent. Raises `SESettingsFileUnreadable` (the file cannot be read: a folder, a permission error, not UTF-8) and `SESettingsFileUnparsable` (not JSON, or not a JSON object).
- **to_text:** `json.dumps(data, indent=2, ensure_ascii=False) + "\n"`, with keys in their order.
- **digest:** `ContentDigest.of` of the UTF-8 bytes of `json.dumps(harness, sort_keys=True, separators=(",", ":"), ensure_ascii=False)`. This is the hash a manifest entry of a key-managed file holds.
- **upgrade:** reads the file, merges the harness part into it with `SettingsMerge.merge`, and writes `to_text(merged)` only when the bytes change, creating missing parent folders. Returns True when it wrote. Raises `SESettingsFileUnreadable` or `SESettingsFileUnparsable` before writing anything, and `SESettingsFileUnwritable` when the write fails.
- **uninstall:** returns False for an absent file. Otherwise it removes the harness part with `SettingsMerge.remove`, deletes the file when the result is {}, else writes `to_text(result)` only when the bytes change, and returns True when it changed the disk. Raises as `upgrade`.
- **key_report:** `root` is the scope root and `path` the file's path relative to it, with `/`. It never writes. The findings are, in order:
  - an absent file: one `DriftFinding(path=path, state=DriftState.MISSING)`;
  - an unreadable or unparsable file: one `DriftFinding(path=path, state=DriftState.UNREADABLE, detail=<the problem>)`;
  - otherwise one `DriftFinding(path=path, state=DriftState.DRIFTED, detail=<key name>)` per name of `SettingsMerge.differences(read, harness)`, sorted by detail.

  It returns `DriftReport(findings=...)`.
~~~~

### <a id="k16"></a>K16: Declare the Codex adapter's folder, exceptions and key-managed files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K07](#k07), [K13](#k13) | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/adapters/ai/codex/codex_adapter.py`
- `src/hscaffold/adapters/ai/codex/templates/rules/hscaffold.rules`
- `src/hscaffold/adapters/ai/codex/templates/hooks.json`

**Done when:** `uv run pytest tests/adapters/ai/codex tests/contracts/ai_adapters -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

~~~~text
Override the three folder methods of the base class in `CodexAdapter` with the values pinned below, so that `tests/adapters/ai/codex/codex_adapter/surfaces/test_codex_adapter_surfaces.py` (K07) passes. The existing Codex tests and the contract suite must still pass.

Where that test shows a Codex surface of the REQ-T13-09 table missing, or no refusal of `git push`, add it to the Codex templates:
- `templates/rules/hscaffold.rules` must forbid `git push`;
- or `templates/hooks.json` must run `hscaffold hook guard` on the shell tool.

Change the template that already exists, and add no other file.

Specifications:
- REQ-T13-09: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md
- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md
- REQ-T13-04: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md
- REQ-T08-04: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md

Follow AGENT.md: docstrings, the public banner, a `DEBUG` log, and `match`/`case` on the scope. Do not change the tests.

Interface (the tests and the code meet on it): **Base class** `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter` gains three public methods:

```python
def tool_folders(self, scope: AiToolScope) -> List[str]
def folder_exceptions(self, scope: AiToolScope) -> List[str]
def key_managed_paths(self, scope: AiToolScope) -> List[str]
```

Each calls `self.scope(scope)` first, which raises `SEAdapterScopeUnsupported` (from `hscaffold.models.ai_adapters.exceptions`) for an undeclared scope, and returns a new `[]` by default. An adapter overrides them, calling `self.scope(scope)` first.

**Overrides, with values at `AiToolScope.PROJECT` and `[]` at `GLOBAL`** where the adapter declares that scope:
- `hscaffold.adapters.ai.codex.codex_adapter.CodexAdapter`: `tool_folders` → `[".codex"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`. Its TOML `config.toml` stays a whole managed file.
- `hscaffold.adapters.ai.gemini.gemini_adapter.GeminiAdapter`: `tool_folders` → `[".gemini"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[".gemini/settings.json"]`.
- `hscaffold.adapters.ai.cursor.cursor_adapter.CursorAdapter`: `tool_folders` → `[".cursor", ".grok"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.
- `hscaffold.adapters.ai.antigravity.antigravity_adapter.AntigravityAdapter`: `tool_folders` → `[".agents"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.

**Surfaces at project scope that `files(config, PROJECT)` must cover** (REQ-T13-09 table; status lines and CI files left out, see the assumptions). A folder entry means at least one path under it.
- **Codex:** `AGENTS.md`; `.codex/agents/` (`.toml`); `.agents/skills/`; `.codex/config.toml` (settings and MCP servers); `.codex/rules/` (`.rules`); `.codex/hooks.json`.
- **Gemini CLI:** `GEMINI.md`; `.gemini/agents/`; `.gemini/skills/`; `.gemini/commands/` (`.toml`); `.gemini/settings.json` (settings, hooks and MCP servers).
- **Cursor / Grok Build:**
  - `AGENTS.md`;
  - `.cursor/rules/` (`.mdc`), given by the existing template `cursor-rule-hscaffold` that T1.09 delivered (keep its id and add no other template for this file), kind `rule`, file `cursor/rules/hscaffold.mdc`, target `.cursor/rules/hscaffold.mdc`, project scope, repository-only;
  - `.grok/rules/`; `.cursor/agents/`; `.cursor/skills/`; `.cursor/commands/`; `.grok/skills/`; `.grok/config.toml`; `.cursor/hooks.json`; `.grok/hooks/`; `.cursor/mcp.json`.
- **Antigravity CLI:** `AGENTS.md`; `.agents/rules/` and `.agents/rules.json`; `.agents/agents/`; `.agents/skills/`; `.agents/hooks.json`; the MCP file under `.agents/` that the adapter targets for its `mcp-config` template.

**A forbidden push is refused** when the template text of the tool's permissions file denies `git push`, or the tool's hooks file runs a command starting with `hscaffold hook guard` on its shell tool:
- **Codex:** `.codex/rules/hscaffold.rules` forbids `git push`, or `.codex/hooks.json` runs `hscaffold hook guard`.
- **Gemini CLI:** `tools.exclude` of `.gemini/settings.json` holds `run_shell_command(git push)`.
- **Cursor:** `.cursor/hooks.json` runs a `hscaffold hook guard` command.
- **Antigravity CLI:** `.agents/hooks.json` runs a `hscaffold hook guard` command.

**Used, unchanged:**
- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str).generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`.
- `Manifest.is_managed(path: str) -> bool`.
- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path, tool, kind: ManagedFileKind, template, override=None)`.
- `FileSpec(kind, path, template, template_version, repository_only)`.
~~~~

### <a id="k17"></a>K17: Declare the Gemini CLI adapter's folder, exceptions and key-managed settings

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K07](#k07), [K13](#k13) | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/adapters/ai/gemini/gemini_adapter.py`
- `src/hscaffold/adapters/ai/gemini/templates/settings.json`

**Done when:** `uv run pytest tests/adapters/ai/gemini tests/contracts/ai_adapters -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

~~~~text
Override the three folder methods of the base class in `GeminiAdapter` with the values pinned below, so that `tests/adapters/ai/gemini/gemini_adapter/surfaces/test_gemini_adapter_surfaces.py` (K07) passes. The existing Gemini tests and the contract suite must still pass. `.gemini/settings.json` becomes a settings file managed key by key (REQ-T13-03).

Where that test shows the refusal of `git push` missing from `templates/settings.json` (`tools.exclude` must hold `run_shell_command(git push)`), fix that template. Add no other file.

Specifications:
- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md
- REQ-T13-09: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md
- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md
- REQ-T08-04: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md

Follow AGENT.md: docstrings, the public banner, a `DEBUG` log, and `match`/`case` on the scope. Do not change the tests.

Interface (the tests and the code meet on it): **Base class** `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter` gains three public methods:

```python
def tool_folders(self, scope: AiToolScope) -> List[str]
def folder_exceptions(self, scope: AiToolScope) -> List[str]
def key_managed_paths(self, scope: AiToolScope) -> List[str]
```

Each calls `self.scope(scope)` first, which raises `SEAdapterScopeUnsupported` (from `hscaffold.models.ai_adapters.exceptions`) for an undeclared scope, and returns a new `[]` by default. An adapter overrides them, calling `self.scope(scope)` first.

**Overrides, with values at `AiToolScope.PROJECT` and `[]` at `GLOBAL`** where the adapter declares that scope:
- `hscaffold.adapters.ai.codex.codex_adapter.CodexAdapter`: `tool_folders` → `[".codex"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`. Its TOML `config.toml` stays a whole managed file.
- `hscaffold.adapters.ai.gemini.gemini_adapter.GeminiAdapter`: `tool_folders` → `[".gemini"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[".gemini/settings.json"]`.
- `hscaffold.adapters.ai.cursor.cursor_adapter.CursorAdapter`: `tool_folders` → `[".cursor", ".grok"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.
- `hscaffold.adapters.ai.antigravity.antigravity_adapter.AntigravityAdapter`: `tool_folders` → `[".agents"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.

**Surfaces at project scope that `files(config, PROJECT)` must cover** (REQ-T13-09 table; status lines and CI files left out, see the assumptions). A folder entry means at least one path under it.
- **Codex:** `AGENTS.md`; `.codex/agents/` (`.toml`); `.agents/skills/`; `.codex/config.toml` (settings and MCP servers); `.codex/rules/` (`.rules`); `.codex/hooks.json`.
- **Gemini CLI:** `GEMINI.md`; `.gemini/agents/`; `.gemini/skills/`; `.gemini/commands/` (`.toml`); `.gemini/settings.json` (settings, hooks and MCP servers).
- **Cursor / Grok Build:**
  - `AGENTS.md`;
  - `.cursor/rules/` (`.mdc`), given by the existing template `cursor-rule-hscaffold` that T1.09 delivered (keep its id and add no other template for this file), kind `rule`, file `cursor/rules/hscaffold.mdc`, target `.cursor/rules/hscaffold.mdc`, project scope, repository-only;
  - `.grok/rules/`; `.cursor/agents/`; `.cursor/skills/`; `.cursor/commands/`; `.grok/skills/`; `.grok/config.toml`; `.cursor/hooks.json`; `.grok/hooks/`; `.cursor/mcp.json`.
- **Antigravity CLI:** `AGENTS.md`; `.agents/rules/` and `.agents/rules.json`; `.agents/agents/`; `.agents/skills/`; `.agents/hooks.json`; the MCP file under `.agents/` that the adapter targets for its `mcp-config` template.

**A forbidden push is refused** when the template text of the tool's permissions file denies `git push`, or the tool's hooks file runs a command starting with `hscaffold hook guard` on its shell tool:
- **Codex:** `.codex/rules/hscaffold.rules` forbids `git push`, or `.codex/hooks.json` runs `hscaffold hook guard`.
- **Gemini CLI:** `tools.exclude` of `.gemini/settings.json` holds `run_shell_command(git push)`.
- **Cursor:** `.cursor/hooks.json` runs a `hscaffold hook guard` command.
- **Antigravity CLI:** `.agents/hooks.json` runs a `hscaffold hook guard` command.

**Used, unchanged:**
- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str).generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`.
- `Manifest.is_managed(path: str) -> bool`.
- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path, tool, kind: ManagedFileKind, template, override=None)`.
- `FileSpec(kind, path, template, template_version, repository_only)`.
~~~~

### <a id="k18"></a>K18: Declare the Cursor adapter's folders

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K07](#k07), [K13](#k13) | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/adapters/ai/cursor/cursor_adapter.py`
- `src/hscaffold/adapters/ai/cursor/templates/templates.yaml`
- `src/hscaffold/adapters/ai/cursor/templates/cursor/rules/hscaffold.mdc`
- `src/hscaffold/adapters/ai/cursor/templates/cursor/hooks.json`

**Done when:** `uv run pytest tests/adapters/ai/cursor tests/contracts/ai_adapters -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

~~~~text
Do two things in `CursorAdapter`, so that `tests/adapters/ai/cursor/cursor_adapter/surfaces/test_cursor_adapter_surfaces.py` and the Cursor tests K07 updated pass:
1. Override the three folder methods of the base class with the values pinned below.
2. The editor's rules surface of the REQ-T13-09 table, `.cursor/rules/hscaffold.mdc`, already exists: it is the template `cursor-rule-hscaffold` that T1.09 delivered. Keep its id, and add no other template for that file (owner, 2026-12-06).

The rule's text points the editor's agent to `AGENTS.md` and the harness's rules, as `templates/grok/rules/hscaffold.md` does for the Grok command line. Mirror its wording; invent no new rule.

The existing Cursor tests and the contract suite must still pass. If the test shows the `hscaffold hook guard` refusal missing from `templates/cursor/hooks.json`, fix it there.

Specifications:
- REQ-T13-09: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md
- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md
- REQ-T08-04: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md
- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md

Follow AGENT.md, and D38 for the kebab-case data names. Do not change the tests.

Interface (the tests and the code meet on it): **Base class** `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter` gains three public methods:

```python
def tool_folders(self, scope: AiToolScope) -> List[str]
def folder_exceptions(self, scope: AiToolScope) -> List[str]
def key_managed_paths(self, scope: AiToolScope) -> List[str]
```

Each calls `self.scope(scope)` first, which raises `SEAdapterScopeUnsupported` (from `hscaffold.models.ai_adapters.exceptions`) for an undeclared scope, and returns a new `[]` by default. An adapter overrides them, calling `self.scope(scope)` first.

**Overrides, with values at `AiToolScope.PROJECT` and `[]` at `GLOBAL`** where the adapter declares that scope:
- `hscaffold.adapters.ai.codex.codex_adapter.CodexAdapter`: `tool_folders` → `[".codex"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`. Its TOML `config.toml` stays a whole managed file.
- `hscaffold.adapters.ai.gemini.gemini_adapter.GeminiAdapter`: `tool_folders` → `[".gemini"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[".gemini/settings.json"]`.
- `hscaffold.adapters.ai.cursor.cursor_adapter.CursorAdapter`: `tool_folders` → `[".cursor", ".grok"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.
- `hscaffold.adapters.ai.antigravity.antigravity_adapter.AntigravityAdapter`: `tool_folders` → `[".agents"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.

**Surfaces at project scope that `files(config, PROJECT)` must cover** (REQ-T13-09 table; status lines and CI files left out, see the assumptions). A folder entry means at least one path under it.
- **Codex:** `AGENTS.md`; `.codex/agents/` (`.toml`); `.agents/skills/`; `.codex/config.toml` (settings and MCP servers); `.codex/rules/` (`.rules`); `.codex/hooks.json`.
- **Gemini CLI:** `GEMINI.md`; `.gemini/agents/`; `.gemini/skills/`; `.gemini/commands/` (`.toml`); `.gemini/settings.json` (settings, hooks and MCP servers).
- **Cursor / Grok Build:**
  - `AGENTS.md`;
  - `.cursor/rules/` (`.mdc`), given by the existing template `cursor-rule-hscaffold` that T1.09 delivered (keep its id and add no other template for this file), kind `rule`, file `cursor/rules/hscaffold.mdc`, target `.cursor/rules/hscaffold.mdc`, project scope, repository-only;
  - `.grok/rules/`; `.cursor/agents/`; `.cursor/skills/`; `.cursor/commands/`; `.grok/skills/`; `.grok/config.toml`; `.cursor/hooks.json`; `.grok/hooks/`; `.cursor/mcp.json`.
- **Antigravity CLI:** `AGENTS.md`; `.agents/rules/` and `.agents/rules.json`; `.agents/agents/`; `.agents/skills/`; `.agents/hooks.json`; the MCP file under `.agents/` that the adapter targets for its `mcp-config` template.

**A forbidden push is refused** when the template text of the tool's permissions file denies `git push`, or the tool's hooks file runs a command starting with `hscaffold hook guard` on its shell tool:
- **Codex:** `.codex/rules/hscaffold.rules` forbids `git push`, or `.codex/hooks.json` runs `hscaffold hook guard`.
- **Gemini CLI:** `tools.exclude` of `.gemini/settings.json` holds `run_shell_command(git push)`.
- **Cursor:** `.cursor/hooks.json` runs a `hscaffold hook guard` command.
- **Antigravity CLI:** `.agents/hooks.json` runs a `hscaffold hook guard` command.

**Used, unchanged:**
- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str).generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`.
- `Manifest.is_managed(path: str) -> bool`.
- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path, tool, kind: ManagedFileKind, template, override=None)`.
- `FileSpec(kind, path, template, template_version, repository_only)`.
~~~~

### <a id="k19"></a>K19: Declare the Antigravity CLI adapter's folder, exceptions and key-managed files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K07](#k07), [K13](#k13) | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/adapters/ai/antigravity/antigravity_adapter.py`
- `src/hscaffold/adapters/ai/antigravity/templates/hooks.json`

**Done when:** `uv run pytest tests/adapters/ai/antigravity tests/contracts/ai_adapters -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

~~~~text
Override the three folder methods of the base class in `AntigravityAdapter` with the values pinned below, so that `tests/adapters/ai/antigravity/antigravity_adapter/surfaces/test_antigravity_adapter_surfaces.py` (K07) passes. The existing Antigravity tests and the contract suite must still pass.

Antigravity CLI has no project settings file (only the user's settings), so its permissions stay a reported lack (REQ-T05-07), already given by `lacks()` and `ci_lacks()`. The refusal of a push is the `hscaffold hook guard` command of `templates/hooks.json`; fix that template only if the test shows the refusal missing. Add no other file.

Specifications:
- REQ-T13-09: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md
- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md
- REQ-T08-04: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md
- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md

Follow AGENT.md: docstrings, the public banner, a `DEBUG` log, and `match`/`case` on the scope. Do not change the tests.

Interface (the tests and the code meet on it): **Base class** `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter` gains three public methods:

```python
def tool_folders(self, scope: AiToolScope) -> List[str]
def folder_exceptions(self, scope: AiToolScope) -> List[str]
def key_managed_paths(self, scope: AiToolScope) -> List[str]
```

Each calls `self.scope(scope)` first, which raises `SEAdapterScopeUnsupported` (from `hscaffold.models.ai_adapters.exceptions`) for an undeclared scope, and returns a new `[]` by default. An adapter overrides them, calling `self.scope(scope)` first.

**Overrides, with values at `AiToolScope.PROJECT` and `[]` at `GLOBAL`** where the adapter declares that scope:
- `hscaffold.adapters.ai.codex.codex_adapter.CodexAdapter`: `tool_folders` → `[".codex"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`. Its TOML `config.toml` stays a whole managed file.
- `hscaffold.adapters.ai.gemini.gemini_adapter.GeminiAdapter`: `tool_folders` → `[".gemini"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[".gemini/settings.json"]`.
- `hscaffold.adapters.ai.cursor.cursor_adapter.CursorAdapter`: `tool_folders` → `[".cursor", ".grok"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.
- `hscaffold.adapters.ai.antigravity.antigravity_adapter.AntigravityAdapter`: `tool_folders` → `[".agents"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.

**Surfaces at project scope that `files(config, PROJECT)` must cover** (REQ-T13-09 table; status lines and CI files left out, see the assumptions). A folder entry means at least one path under it.
- **Codex:** `AGENTS.md`; `.codex/agents/` (`.toml`); `.agents/skills/`; `.codex/config.toml` (settings and MCP servers); `.codex/rules/` (`.rules`); `.codex/hooks.json`.
- **Gemini CLI:** `GEMINI.md`; `.gemini/agents/`; `.gemini/skills/`; `.gemini/commands/` (`.toml`); `.gemini/settings.json` (settings, hooks and MCP servers).
- **Cursor / Grok Build:**
  - `AGENTS.md`;
  - `.cursor/rules/` (`.mdc`), given by the existing template `cursor-rule-hscaffold` that T1.09 delivered (keep its id and add no other template for this file), kind `rule`, file `cursor/rules/hscaffold.mdc`, target `.cursor/rules/hscaffold.mdc`, project scope, repository-only;
  - `.grok/rules/`; `.cursor/agents/`; `.cursor/skills/`; `.cursor/commands/`; `.grok/skills/`; `.grok/config.toml`; `.cursor/hooks.json`; `.grok/hooks/`; `.cursor/mcp.json`.
- **Antigravity CLI:** `AGENTS.md`; `.agents/rules/` and `.agents/rules.json`; `.agents/agents/`; `.agents/skills/`; `.agents/hooks.json`; the MCP file under `.agents/` that the adapter targets for its `mcp-config` template.

**A forbidden push is refused** when the template text of the tool's permissions file denies `git push`, or the tool's hooks file runs a command starting with `hscaffold hook guard` on its shell tool:
- **Codex:** `.codex/rules/hscaffold.rules` forbids `git push`, or `.codex/hooks.json` runs `hscaffold hook guard`.
- **Gemini CLI:** `tools.exclude` of `.gemini/settings.json` holds `run_shell_command(git push)`.
- **Cursor:** `.cursor/hooks.json` runs a `hscaffold hook guard` command.
- **Antigravity CLI:** `.agents/hooks.json` runs a `hscaffold hook guard` command.

**Used, unchanged:**
- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str).generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`.
- `Manifest.is_managed(path: str) -> bool`.
- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path, tool, kind: ManagedFileKind, template, override=None)`.
- `FileSpec(kind, path, template, template_version, repository_only)`.
~~~~

### <a id="k15"></a>K15: Implement the Claude Code settings, CI settings, MCP file, folder declarations and settings check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py`
- `src/hscaffold/adapters/ai/claude_code/templates/settings.json`
- `src/hscaffold/adapters/ai/claude_code/templates/ci/settings.json`
- `src/hscaffold/adapters/ai/claude_code/templates/mcp.json`

**Done when:** `uv run pytest tests/adapters/ai/claude_code tests/adapters/ai tests/contracts/ai_adapters tests/managed -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Make the Claude Code adapter give the harness's full part of `.claude/settings.json`: hooks, the allow and deny lists, the environment with the shell time limit and the worktree base, and the status line (REQ-T13-03). It also writes:
- the CI settings `.claude/ci/settings.json`, with the `guard-role` hook and the CI deny list (REQ-T13-05);
- `.mcp.json` (REQ-T13-09).

The adapter also declares:
- its folder `.claude`, its exceptions `settings.local.json` and `worktrees/`, and its key-managed files (REQ-T13-04, REQ-T13-08);
- the pure settings check `settings_problems` (REQ-T13-07).

The tests of K06 must pass: `tests/adapters/ai/claude_code/claude_code_adapter/settings/` and the updated `test_claude_code_adapter_files.py` and `test_claude_code_adapter_scopes.py`. So must the existing Claude Code tests and the contract suite. Do not change the tests.

Specifications:
- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md
- REQ-T13-04: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md
- REQ-T13-05: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md
- REQ-T13-07: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-07-settings-and-hooks-are-checked.md
- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md
- REQ-T13-09: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md
- REQ-T08-04: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md
- BR-F3-05: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md
- D35: docs/specs/06-decisions/technical/d35-ai-tool-settings-and-hooks-are-managed-files.md

Rules:
- **The adapter still never opens a file**: `settings_problems` works on the dict it is given.
- Write each new constant under `Attributes:`.
- Use `match`/`case` where it branches on `AiToolScope`.
- Nothing is hard-coded but the class constants, which mirror the templates.
- The CI deny list holds the twelve commands REQ-T13-05 names: merging a pull request, merging a branch, marking a pull request ready, moving a board card, deleting a label, starting a workflow, creating a release, and applying or destroying with Kubernetes, Helm or Terraform. As the interface notes, apply with Kubernetes is `kubectl apply`, destroy is `kubectl delete`, Helm's are `helm upgrade` and `helm uninstall`, and Terraform's `terraform apply` and `terraform destroy`. That gives thirteen strings for twelve actions, because two pull-request merge forms are counted apart. **Keep exactly the tuple `CI_DENY` and the template equal, and record in your hand-off which count you kept.**

Interface (the tests and the code meet on it): **Used from the managed layer (written by other tasks of this ticket):**
- `hscaffold.managed.settings.settings_file.SettingsFile()`, with:
  - `read(path: Path) -> Dict[str, JsonValue]` ({} when absent);
  - `upgrade(path: Path, harness: Dict[str, JsonValue]) -> bool` (merges key by key, writes only on change, True when written);
  - `uninstall(path: Path, harness: Dict[str, JsonValue]) -> bool` (removes the harness keys, deletes an emptied file);
  - `digest(harness) -> str`;
  - `to_text(data) -> str`;
  - `key_report(root: Path, path: str, harness) -> DriftReport`: one `DRIFTED` `DriftFinding` per missing or changed harness key, whose detail is the key name, e.g. `permissions.deny["Bash(git push:*)"]`; one `MISSING` for an absent file; one `UNREADABLE` for an unparsable file.
- `hscaffold.managed.git_ignores.git_ignore_file.GitIgnoreFile()`, with `lists(root: Path, entry: str) -> bool` and `ensure(root: Path, entries: Sequence[str]) -> bool`.
- `hscaffold.managed.tool_folders.tool_folder.ToolFolder(root: Path, folders: Sequence[str], managed: Iterable[str], exceptions: Sequence[str])`, with `unmanaged() -> List[str]` and `report() -> DriftReport`. Its findings are `DRIFTED`, with detail `ToolFolder.UNMANAGED_DETAIL == "neither managed nor an exception"`.
- Existing: `hscaffold.managed.generations.generation.Generation(scope_root, scope, engine_version).generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`; `hscaffold.managed.templates.template_renderer.TemplateRenderer(templates).render(template_id, config) -> RenderedFile`; `hscaffold.managed.digests.digest.ContentDigest().of_file(path)`; `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path, tool, kind, template, override)`.

**Base class** `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter` gains `tool_folders(scope: AiToolScope) -> List[str]`, `folder_exceptions(scope: AiToolScope) -> List[str]` and `key_managed_paths(scope: AiToolScope) -> List[str]`. Each calls `self.scope(scope)` first, so it raises `SEAdapterScopeUnsupported` for an undeclared scope, and returns [] by default.

**Class** `hscaffold.adapters.ai.claude_code.claude_code_adapter.ClaudeCodeAdapter(AiToolAdapter)` (file `src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py`).

New or changed class constants:
- `PROJECT_KINDS` now also holds `FileKind.CI`.
- `CI_SETTINGS_PATH: ClassVar[str] = ".claude/ci/settings.json"`.
- `MCP_PATH: ClassVar[str] = ".mcp.json"`.
- `LOCAL_SETTINGS_PATH: ClassVar[str] = ".claude/settings.local.json"`.
- `WORKTREES_FOLDER: ClassVar[str] = ".claude/worktrees/"`.
- `READ_ONLY_ALLOW: ClassVar[Tuple[str, ...]] = ("Bash(hscaffold doctor)",)`.
- `WIDE_ALLOW_PATTERNS: ClassVar[Tuple[str, ...]]`: the allow entries refused as wider than the read-only list. They are `Bash`, `Bash(*)` and any entry starting with `Bash(git commit`, `Bash(git merge`, `Bash(git rebase`, `Bash(git stash`, `Bash(git reset`, `Bash(git push`, `Bash(gh pr merge`, `Bash(git:` or `Bash(gh:`.

New public methods:
- `tool_folders(scope)`: `[".claude"]` at `PROJECT`, `[]` at `GLOBAL`.
- `folder_exceptions(scope)`: `[".claude/settings.local.json", ".claude/worktrees/"]` at `PROJECT`, `[]` at `GLOBAL`.
- `key_managed_paths(scope)`: `[".claude/settings.json", ".mcp.json"]` at `PROJECT`, `[]` at `GLOBAL`.
- `settings_problems(self, settings: Dict[str, JsonValue]) -> List[str]`: pure, never opens a file, returns the problems sorted:
  - `allow entry wider than the read-only list: <entry>` for each entry of `permissions.allow` that matches `WIDE_ALLOW_PATTERNS`;
  - `hook command not in the catalogue: <command>` for each hook command starting with `HOOK_COMMAND_PREFIX` (`hscaffold hook `) whose name is neither a key of `HOOK_EVENTS` nor `guard-role`.

  The team's own hooks (commands not starting with the prefix) and allow entries that are not wide are no problem.

`files(config, AiToolScope.PROJECT)` also lists, after the existing files:
- `FileSpec(kind=FileKind.CI, path=".claude/ci/settings.json", template="claude-code/ci-settings", template_version="1", repository_only=True)`;
- `FileSpec(kind=FileKind.PERMISSIONS, path=".mcp.json", template="claude-code/mcp", template_version="1", repository_only=True)`.

`templates()` also gives `claude-code/ci-settings` (file `templates/ci/settings.json`) and `claude-code/mcp` (file `templates/mcp.json`).

**Template `claude-code/settings`** (`templates/settings.json`), a JSON object:
- `permissions.allow`: `["Bash(hscaffold doctor)"]`.
- `permissions.deny`: `["Bash(git commit:*)", "Bash(git merge:*)", "Bash(git rebase:*)", "Bash(git stash:*)", "Bash(git reset:*)", "Bash(git push:*)"]`.
- `hooks`: the existing five hooks, unchanged (`PreToolUse` Bash → `hscaffold hook guard-git`, `PreToolUse` `Write|Edit` → `hscaffold hook guard-ownership`, `PostToolUse` `Write|Edit` → `hscaffold hook format-edited`, `SubagentStop` → `hscaffold hook check-touched`, `SessionStart` → `hscaffold hook sync-branches`).
- `env`: `{"BASH_DEFAULT_TIMEOUT_MS": "7200000", "BASH_MAX_TIMEOUT_MS": "7200000", "HSCAFFOLD_WORKTREE_BASE": ".claude/worktrees"}`.
- `statusLine`: `{"type": "command", "command": "hscaffold status-line"}`.

**Template `claude-code/ci-settings`** (`templates/ci/settings.json`):
- `hooks.PreToolUse`: `[{"matcher": "*", "hooks": [{"type": "command", "command": "hscaffold hook guard-role"}]}]`.
- `permissions.deny`, exactly these twelve: `Bash(gh pr merge:*)`, `Bash(git merge:*)`, `Bash(gh pr ready:*)`, `Bash(gh project item-edit:*)`, `Bash(gh label delete:*)`, `Bash(gh workflow run:*)`, `Bash(gh release create:*)`, `Bash(kubectl apply:*)`, `Bash(kubectl delete:*)`, `Bash(helm upgrade:*)`, `Bash(helm uninstall:*)`, `Bash(terraform apply:*)`, `Bash(terraform destroy:*)`.

  That list counts 13 entries. **The implementer keeps the twelve that REQ-T13-05 lists, merging a pull request and merging a branch counted once each, so the test asserts the exact tuple of the class constant `CI_DENY: ClassVar[Tuple[str, ...]]`, which equals `permissions.deny` of the CI template.**

**Template `claude-code/mcp`** (`templates/mcp.json`): `{"mcpServers": {}}`.

### <a id="k20"></a>K20: Update the README of src/hscaffold/managed/

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/managed/README.md`
- `src/hscaffold/managed/.graphify/graph.svg`
- `src/hscaffold/managed/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/managed` prints nothing.

**Brief:**

Update `src/hscaffold/managed/README.md` for what T1.11 adds to the folder, keeping the shape of the `readme` skill (`.claude/skills/readme/`), and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/managed` (TKT-29). T1.11 adds:
- `settings/` with `SettingsFile`, which reads, upgrades key by key, uninstalls, hashes the harness part and reports the drifted keys;
- `settings/merges/` with `SettingsMerge`;
- `git_ignores/` with `GitIgnoreFile`;
- `tool_folders/` with `ToolFolder`;
- the `SESettingsFileError` family in `exceptions/`.

Update these sections:
- the Status note;
- the Overview table, and the table of specifications delivered (REQ-T13-03, REQ-T13-04, REQ-T13-07, REQ-T13-08), linked as relative paths;
- Business logic: the team's keys survive every upgrade, a second upgrade writes nothing, a removed harness key is named by the drift report, local settings are never written and are listed in `.gitignore`, a planted file is named, and uninstall keeps the team's keys;
- How it works, with a Mermaid diagram of the key-by-key upgrade and the folder check;
- Errors, Structure, Code graph prose and Testing.

Write the facts of the code as it is: read the new classes. Use plain British English and no em dash.

Specifications:
- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md
- REQ-T13-04: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md
- REQ-T13-07: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-07-settings-and-hooks-are-checked.md
- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md
- D35: docs/specs/06-decisions/technical/d35-ai-tool-settings-and-hooks-are-managed-files.md
- T13: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/README.md

`src/hscaffold/README.md` is a container README and belongs to no task: leave it.

### <a id="k22"></a>K22: Update the READMEs of the codex, gemini, cursor and antigravity adapters

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K14](#k14), [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/adapters/ai/codex/README.md`
- `src/hscaffold/adapters/ai/codex/.graphify/graph.svg`
- `src/hscaffold/adapters/ai/codex/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/adapters/ai/gemini/README.md`
- `src/hscaffold/adapters/ai/gemini/.graphify/graph.svg`
- `src/hscaffold/adapters/ai/gemini/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/adapters/ai/cursor/README.md`
- `src/hscaffold/adapters/ai/cursor/.graphify/graph.svg`
- `src/hscaffold/adapters/ai/cursor/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/adapters/ai/antigravity/README.md`
- `src/hscaffold/adapters/ai/antigravity/.graphify/graph.svg`
- `src/hscaffold/adapters/ai/antigravity/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder <folder>` prints nothing for each of `src/hscaffold/adapters/ai/codex`, `src/hscaffold/adapters/ai/gemini`, `src/hscaffold/adapters/ai/cursor` and `src/hscaffold/adapters/ai/antigravity`.

**Brief:**

Update the READMEs of `src/hscaffold/adapters/ai/codex/`, `gemini/`, `cursor/` and `antigravity/` in the shape of the `readme` skill (`.claude/skills/readme/`), and redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>` (TKT-29).

For each adapter, document:
- the folders it owns (`tool_folders`), its exceptions and its key-managed settings files: `.gemini/settings.json` for Gemini CLI, and none for the others, whose settings stay whole managed files;
- which surface of the REQ-T13-09 table it writes, and how a forbidden push is refused;
- for Cursor, the editor rules file `.cursor/rules/hscaffold.mdc` (template `cursor-rule-hscaffold`);
- the registration under the `hscaffold.ai_tools` entry point (`codex`, `gemini`, `cursor`, `antigravity`), from I-T01-03.

Read the code for the facts. Use relative links and plain British English with no em dash.

Specifications:
- REQ-T13-09: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md
- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md
- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md
- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md
- I-T01-03: docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md

### <a id="k21"></a>K21: Update the READMEs of src/hscaffold/adapters/ai/ and claude_code/

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K13](#k13), [K14](#k14), [K15](#k15) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/adapters/ai/README.md`
- `src/hscaffold/adapters/ai/.graphify/graph.svg`
- `src/hscaffold/adapters/ai/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/adapters/ai/claude_code/README.md`
- `src/hscaffold/adapters/ai/claude_code/.graphify/graph.svg`
- `src/hscaffold/adapters/ai/claude_code/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/adapters/ai` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/adapters/ai/claude_code` print nothing.

**Brief:**

Update two READMEs in the shape of the `readme` skill (`.claude/skills/readme/`), and redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>` (TKT-29).

**`src/hscaffold/adapters/ai/README.md`:**
- In the Status note, name the Gemini CLI adapter ([`gemini/`](gemini/README.md)) and the Cursor adapter ([`cursor/`](cursor/README.md)) as delivered by T1.08 and T1.09, in place of "placeholders". Acceptance criterion 7 of the ticket asks for this, moved from T1.08, T1.09 and T1.12 by the owner on 2026-12-06.
- Say that `gemini`, `cursor` and `antigravity` are registered under the `hscaffold.ai_tools` entry point beside `claude-code` and `codex` (I-T01-03).
- Document the three new methods of `AiToolAdapter`: `tool_folders`, `folder_exceptions` and `key_managed_paths`.

**`src/hscaffold/adapters/ai/claude_code/README.md`:** document:
- the full `settings.json` part (allow, deny, hooks, env with the shell time limit and the worktree base, status line);
- `.claude/ci/settings.json`, with `guard-role` and the CI deny list;
- `.mcp.json`;
- the folder `.claude` with its exceptions `settings.local.json` and `worktrees/`;
- the key-managed files;
- `settings_problems`.

Read the code for the facts. Use relative links and plain British English with no em dash.

Specifications:
- I-T01-03: docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md
- I-T05-01: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md
- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md
- REQ-T13-04: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md
- REQ-T13-05: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md
- REQ-T13-07: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-07-settings-and-hooks-are-checked.md
- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md
- REQ-T13-09: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md

`src/hscaffold/adapters/README.md` and `src/hscaffold/README.md` are container READMEs and belong to no task: leave them.

### <a id="k23"></a>K23: Tests and descriptions of DriftReport's one-state-per-path rule

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K10](#k10) | none |

**Files** (only this task may change them in its wave):

- `tests/models/managed/drift/reports/test_drift_report.py`
- `src/hscaffold/models/managed/drift/reports/drift_report.py`
- `src/hscaffold/models/managed/drift/findings/drift_finding.py`
- `src/hscaffold/models/managed/README.md`
- `src/hscaffold/models/managed/.graphify/graph.svg`
- `src/hscaffold/models/managed/.graphify/GRAPH_REPORT.md`

**Done when:** `uv run pytest tests/models/managed/drift -n 2` passes with the new tests, `uv run pytest tests/conventions -n 2` passes, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/models/managed` prints nothing, and neither `drift_report.py` nor `drift_finding.py` says "one per path" or "distinct paths".

**Brief:**

Bring the drift models' tests and documents in line with the rule K10 gave `DriftReport` (owner, 2026-12-06). K10 let one settings file carry one drifted finding per key (REQ-T13-03), so `DriftReport` now accepts several findings of one path when they share one state and have distinct details. Change no behaviour: the code of `validate_findings` stays as it is.

Specifications:
- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md
- BR-F3-03: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md

1. In `tests/models/managed/drift/reports/test_drift_report.py`, class `TestDriftReport`, add tests named as sentences (use `pytest.mark.parametrize` for cases of one behaviour):
   - two drifted findings of one path with distinct details are accepted, and both come back;
   - two findings of one path with the same detail (both `None`, or both the same string) raise `SEDriftReportInvalidFindings`;
   - two findings of one path with different states still raise `SEDriftReportInvalidFindings` (keep the existing case);
   - findings of several paths, some with several keys, come back sorted by path.
   Keep the six model tests and every existing test passing.
2. In `src/hscaffold/models/managed/drift/reports/drift_report.py`, change only the `findings` Field description and the class docstring's `Attributes:` line so they state the rule: one state per path, no repeated detail, sorted by path. Remove "one per path".
3. In `src/hscaffold/models/managed/drift/findings/drift_finding.py`, change only the `detail` Field description and its `Attributes:` line: the system's reason for an unreadable file, or the name of one drifted key of a settings file.
4. In `src/hscaffold/models/managed/README.md`, update the `findings` row of the `DriftReport` table (it says "with distinct paths") and the `detail` row of the `DriftFinding` table to the same rules. Change nothing else in that README, then redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models/managed`.

Interface (the tests and the code meet on it): Module `hscaffold.models.managed.drift.reports.drift_report`, unchanged in behaviour: `DriftReport.findings` accepts a list or tuple of `DriftFinding` (or their dictionaries) where every finding of one path has the same `state`, and no two findings share both `path` and `detail`; otherwise it raises `SEDriftReportInvalidFindings`. The findings come back sorted by path. `DriftFinding.detail` is `None` or a non-empty string: the system's reason for an unreadable file, or, for a drifted settings file, the name of one drifted key (`permissions.deny["Bash(git push:*)"]`), as `SettingsFile.key_report` writes it.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of SettingsMerge, the key-by-key merge of a settings document",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/managed/settings/merges/test_settings_merge.py"
    ],
    "brief": "Write the tests of the pure key-by-key merge of the harness's part of a settings document with the team's own keys (REQ-T13-03, D15 via D35). The class has not been written yet: pin your tests on the interface below only.\n\nSpecifications:\n- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md\n- D35: docs/specs/06-decisions/technical/d35-ai-tool-settings-and-hooks-are-managed-files.md\n- BR-F3-06: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md\n- BR-F3-03: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md\n\nOne class, `TestSettingsMerge`, in `tests/managed/settings/merges/test_settings_merge.py`. Name each test as a sentence and use `pytest.mark.parametrize` for cases of the same behaviour. Cover these behaviours:\n- **merge:**\n  - a team's own allow entry and a team's own hook item (another dict in `hooks.PreToolUse`) are kept, and the harness's items are added once;\n  - merging the result again with the same harness part gives an equal dict (idempotent);\n  - the team's own top-level keys keep their order, and the harness's new keys come after them;\n  - a harness scalar wins over a team change to it;\n  - nested dicts merge recursively;\n  - the inputs are not mutated.\n- **remove:**\n  - only the harness's list items and keys go, and the team's items and keys stay;\n  - a dict or list emptied by the removal is dropped, while a container that still holds team entries stays;\n  - removing a harness part from a dict that never held it gives an equal dict.\n- **differences:**\n  - it returns [] for a merged document;\n  - a removed deny entry is named exactly as `permissions.deny[\"Bash(git push:*)\"]`;\n  - a hook item pointed elsewhere is named by its JSON item;\n  - a changed scalar or a missing key is named by its dotted path (`env.BASH_MAX_TIMEOUT_MS`);\n  - the result is sorted.\n\nFollow the Tests section of AGENT.md: no `__init__.py`, no `unittest.mock`, and assert exact values.\n\nInterface (the tests and the code meet on it): Module `hscaffold.managed.settings.merges.settings_merge` (file `src/hscaffold/managed/settings/merges/settings_merge.py`, with `__init__.py` in `settings/` and `settings/merges/`).\n\n```python\nclass SettingsMerge:  # no base class\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def merge(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> Dict[str, JsonValue]\n    def remove(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> Dict[str, JsonValue]\n    def differences(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> List[str]\n```\n\n`JsonValue` is `pydantic.JsonValue`. No method mutates its arguments: each returns new objects. Nothing raises.\n\n**merge:** returns a new dict.\n- The keys of `current` come first, in their order, then the keys of `harness` that `current` lacks, in harness order.\n- For a key in both: if both values are dicts, they merge recursively. If both are lists, the result is the current list followed by each harness item not already in it (compared with `==`), order kept. Otherwise the harness value replaces the current one.\n- `merge(merge(c, h), h) == merge(c, h)`.\n\n**remove:** returns a new dict without the harness's part.\n- For each key of `harness` present in `current`: if both values are dicts, the removal recurses, and the key is dropped when the result is empty. If both are lists, the items equal to a harness item are removed, and the key is dropped when the list becomes empty. Otherwise the key is dropped.\n- Keys absent from `harness` are kept unchanged.\n\n**differences:** names each part of `harness` that `current` lacks or holds differently. Returns a sorted list of key names.\n- The name is the dotted path of keys from the top (`env.BASH_MAX_TIMEOUT_MS`).\n- A list item that is missing is named by the path followed by `[` + `json.dumps(item, sort_keys=True, ensure_ascii=False)` + `]`, so a removed deny entry is `permissions.deny[\"Bash(git push:*)\"]`.\n- A dict of `harness` facing a non-dict in `current` is named by its path. A scalar that differs or is absent is named by its path.\n- Returns [] when `current` holds the whole harness part.",
    "done_when": "`uv run pytest tests/conventions -n 2` passes, and `uv run pytest tests/managed/settings/merges -n 2` collects the tests and fails only because `hscaffold.managed.settings.merges.settings_merge` does not exist yet.",
    "interface": "Module `hscaffold.managed.settings.merges.settings_merge` (file `src/hscaffold/managed/settings/merges/settings_merge.py`, with `__init__.py` in `settings/` and `settings/merges/`).\n\n```python\nclass SettingsMerge:  # no base class\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def merge(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> Dict[str, JsonValue]\n    def remove(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> Dict[str, JsonValue]\n    def differences(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> List[str]\n```\n\n`JsonValue` is `pydantic.JsonValue`. No method mutates its arguments: each returns new objects. Nothing raises.\n\n**merge:** returns a new dict.\n- The keys of `current` come first, in their order, then the keys of `harness` that `current` lacks, in harness order.\n- For a key in both: if both values are dicts, they merge recursively. If both are lists, the result is the current list followed by each harness item not already in it (compared with `==`), order kept. Otherwise the harness value replaces the current one.\n- `merge(merge(c, h), h) == merge(c, h)`.\n\n**remove:** returns a new dict without the harness's part.\n- For each key of `harness` present in `current`: if both values are dicts, the removal recurses, and the key is dropped when the result is empty. If both are lists, the items equal to a harness item are removed, and the key is dropped when the list becomes empty. Otherwise the key is dropped.\n- Keys absent from `harness` are kept unchanged.\n\n**differences:** names each part of `harness` that `current` lacks or holds differently. Returns a sorted list of key names.\n- The name is the dotted path of keys from the top (`env.BASH_MAX_TIMEOUT_MS`).\n- A list item that is missing is named by the path followed by `[` + `json.dumps(item, sort_keys=True, ensure_ascii=False)` + `]`, so a removed deny entry is `permissions.deny[\"Bash(git push:*)\"]`.\n- A dict of `harness` facing a non-dict in `current` is named by its path. A scalar that differs or is absent is named by its path.\n- Returns [] when `current` holds the whole harness part.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of SettingsFile and its error family",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/managed/settings/settings_file/conftest.py",
      "tests/managed/settings/settings_file/test_settings_file_upgrade.py",
      "tests/managed/settings/settings_file/test_settings_file_report.py",
      "tests/managed/exceptions/test_settings_file_errors.py"
    ],
    "brief": "Write the tests of `SettingsFile`, the one class that reads, upgrades, uninstalls, hashes and checks one JSON settings file managed key by key. Also test its error family `SESettingsFileError`. Pin them on the interface below only: the code does not exist yet.\n\nSpecifications:\n- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md\n- REQ-T13-04: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md\n- REQ-T07-04: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md\n- REQ-T07-02: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md\n- BR-F3-03: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md\n- BR-F3-06: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md\n- UC-F3-04: docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md\n- NFR-REL-01 and NFR-REL-07: docs/specs/05-non-functional/reliability-and-repeatability.md\n\nFiles:\n- `test_settings_file_upgrade.py`: one class, `TestSettingsFileUpgrade`, covering `read`, `to_text`, `digest`, `upgrade` and `uninstall`.\n- `test_settings_file_report.py`: one class, `TestSettingsFileReport`, covering `key_report`.\n- `conftest.py`: the shared fixtures, a harness part and a team settings dict.\n- `tests/managed/exceptions/test_settings_file_errors.py`: one class, `TestSettingsFileErrors`. Check the bases, that `hscaffold.managed.exceptions` re-exports the four errors, and that `__all__` stays sorted.\n\nBehaviours:\n- **read:**\n  - an absent file gives {};\n  - a file that is not JSON, or JSON that is no object, raises `SESettingsFileUnparsable`;\n  - a folder in place of the file raises `SESettingsFileUnreadable`.\n- **upgrade:**\n  - a file with a team allow entry and a team hook, upgraded twice, keeps both, holds the harness's keys once, and the second call returns False and leaves the bytes (and mtime) unchanged;\n  - an absent file and its missing parent folders are created;\n  - an unparsable file is refused and its bytes are unchanged (a refusal writes nothing).\n- **uninstall:**\n  - only the harness's keys are removed and the team's keys stay;\n  - the file is deleted when nothing remains;\n  - an absent file returns False.\n- **digest:** the same value for the same harness part whatever the key order, a `sha256:` prefix, and a different value for a different part.\n- **to_text:** two-space indented JSON ending with exactly one `\\n`.\n- **key_report:**\n  - a clean file gives a clean `DriftReport`;\n  - a removed deny entry gives one `DRIFTED` finding whose detail is `permissions.deny[\"Bash(git push:*)\"]` and whose path is the relative path given;\n  - an absent file gives one `MISSING` finding;\n  - an unparsable file gives one `UNREADABLE` finding;\n  - the team's own extra keys give no finding.\n\nUse real files under `tmp_path`, and no mocks.\n\nInterface (the tests and the code meet on it): **Errors.** Module `hscaffold.managed.exceptions.settings_file_errors` (file `src/hscaffold/managed/exceptions/settings_file_errors.py`), re-exported by `hscaffold.managed.exceptions` in its sorted `__all__`:\n\n```python\nclass SESettingsFileError(SEError)  # SEError from hscaffold.exceptions.base_exceptions; constructor (cause: str, action: str)\nclass SESettingsFileUnparsable(SESettingsFileError)  # the file is not JSON, or its JSON is not an object\nclass SESettingsFileUnreadable(SESettingsFileError)  # the file cannot be read\nclass SESettingsFileUnwritable(SESettingsFileError)  # the file or its folders cannot be written or removed\n```\n\n**Used, not changed:**\n- `hscaffold.managed.settings.merges.settings_merge.SettingsMerge`:\n  - `merge(current, harness) -> Dict[str, JsonValue]`;\n  - `remove(current, harness) -> Dict[str, JsonValue]`;\n  - `differences(current, harness) -> List[str]`, where a missing list item is named `path[<json.dumps(item, sort_keys=True, ensure_ascii=False)>]`, e.g. `permissions.deny[\"Bash(git push:*)\"]`, and a scalar or key by its dotted path.\n- `hscaffold.managed.digests.digest.ContentDigest.of(content: bytes) -> str`.\n- `hscaffold.managed.texts.text_file.TextFile`.\n- `hscaffold.models.managed.drift.findings.drift_finding.DriftFinding(path: str, state: DriftState, detail: Optional[str])`.\n- `hscaffold.models.managed.drift.findings.enums.DriftState` (`DRIFTED`, `MISSING`, `UNREADABLE`).\n- `hscaffold.models.managed.drift.reports.drift_report.DriftReport(findings: List[DriftFinding])`, with `is_clean` and `exit_code`.\n\n**Class.** Module `hscaffold.managed.settings.settings_file` (file `src/hscaffold/managed/settings/settings_file.py`):\n\n```python\nclass SettingsFile:  # no base class\n    INDENT: ClassVar[int] = 2\n    def __init__(self, merge: Optional[SettingsMerge] = None, text_file: Optional[TextFile] = None, digest: Optional[ContentDigest] = None, logger: Optional[Logger] = None) -> None\n    def read(self, path: Path) -> Dict[str, JsonValue]\n    def to_text(self, data: Dict[str, JsonValue]) -> str\n    def digest(self, harness: Dict[str, JsonValue]) -> str\n    def upgrade(self, path: Path, harness: Dict[str, JsonValue]) -> bool\n    def uninstall(self, path: Path, harness: Dict[str, JsonValue]) -> bool\n    def key_report(self, root: Path, path: str, harness: Dict[str, JsonValue]) -> DriftReport\n```\n\n- **read:** returns {} when the file is absent. Raises `SESettingsFileUnreadable` (the file cannot be read: a folder, a permission error, not UTF-8) and `SESettingsFileUnparsable` (not JSON, or not a JSON object).\n- **to_text:** `json.dumps(data, indent=2, ensure_ascii=False) + \"\\n\"`, with keys in their order.\n- **digest:** `ContentDigest.of` of the UTF-8 bytes of `json.dumps(harness, sort_keys=True, separators=(\",\", \":\"), ensure_ascii=False)`. This is the hash a manifest entry of a key-managed file holds.\n- **upgrade:** reads the file, merges the harness part into it with `SettingsMerge.merge`, and writes `to_text(merged)` only when the bytes change, creating missing parent folders. Returns True when it wrote. Raises `SESettingsFileUnreadable` or `SESettingsFileUnparsable` before writing anything, and `SESettingsFileUnwritable` when the write fails.\n- **uninstall:** returns False for an absent file. Otherwise it removes the harness part with `SettingsMerge.remove`, deletes the file when the result is {}, else writes `to_text(result)` only when the bytes change, and returns True when it changed the disk. Raises as `upgrade`.\n- **key_report:** `root` is the scope root and `path` the file's path relative to it, with `/`. It never writes. The findings are, in order:\n  - an absent file: one `DriftFinding(path=path, state=DriftState.MISSING)`;\n  - an unreadable or unparsable file: one `DriftFinding(path=path, state=DriftState.UNREADABLE, detail=<the problem>)`;\n  - otherwise one `DriftFinding(path=path, state=DriftState.DRIFTED, detail=<key name>)` per name of `SettingsMerge.differences(read, harness)`, sorted by detail.\n\n  It returns `DriftReport(findings=...)`.",
    "done_when": "`uv run pytest tests/conventions -n 2` passes, and `uv run pytest tests/managed/settings/settings_file tests/managed/exceptions/test_settings_file_errors.py -n 2` collects the tests and fails only because `hscaffold.managed.settings.settings_file` and `hscaffold.managed.exceptions.settings_file_errors` do not exist yet.",
    "interface": "**Errors.** Module `hscaffold.managed.exceptions.settings_file_errors` (file `src/hscaffold/managed/exceptions/settings_file_errors.py`), re-exported by `hscaffold.managed.exceptions` in its sorted `__all__`:\n\n```python\nclass SESettingsFileError(SEError)  # SEError from hscaffold.exceptions.base_exceptions; constructor (cause: str, action: str)\nclass SESettingsFileUnparsable(SESettingsFileError)  # the file is not JSON, or its JSON is not an object\nclass SESettingsFileUnreadable(SESettingsFileError)  # the file cannot be read\nclass SESettingsFileUnwritable(SESettingsFileError)  # the file or its folders cannot be written or removed\n```\n\n**Used, not changed:**\n- `hscaffold.managed.settings.merges.settings_merge.SettingsMerge`:\n  - `merge(current, harness) -> Dict[str, JsonValue]`;\n  - `remove(current, harness) -> Dict[str, JsonValue]`;\n  - `differences(current, harness) -> List[str]`, where a missing list item is named `path[<json.dumps(item, sort_keys=True, ensure_ascii=False)>]`, e.g. `permissions.deny[\"Bash(git push:*)\"]`, and a scalar or key by its dotted path.\n- `hscaffold.managed.digests.digest.ContentDigest.of(content: bytes) -> str`.\n- `hscaffold.managed.texts.text_file.TextFile`.\n- `hscaffold.models.managed.drift.findings.drift_finding.DriftFinding(path: str, state: DriftState, detail: Optional[str])`.\n- `hscaffold.models.managed.drift.findings.enums.DriftState` (`DRIFTED`, `MISSING`, `UNREADABLE`).\n- `hscaffold.models.managed.drift.reports.drift_report.DriftReport(findings: List[DriftFinding])`, with `is_clean` and `exit_code`.\n\n**Class.** Module `hscaffold.managed.settings.settings_file` (file `src/hscaffold/managed/settings/settings_file.py`):\n\n```python\nclass SettingsFile:  # no base class\n    INDENT: ClassVar[int] = 2\n    def __init__(self, merge: Optional[SettingsMerge] = None, text_file: Optional[TextFile] = None, digest: Optional[ContentDigest] = None, logger: Optional[Logger] = None) -> None\n    def read(self, path: Path) -> Dict[str, JsonValue]\n    def to_text(self, data: Dict[str, JsonValue]) -> str\n    def digest(self, harness: Dict[str, JsonValue]) -> str\n    def upgrade(self, path: Path, harness: Dict[str, JsonValue]) -> bool\n    def uninstall(self, path: Path, harness: Dict[str, JsonValue]) -> bool\n    def key_report(self, root: Path, path: str, harness: Dict[str, JsonValue]) -> DriftReport\n```\n\n- **read:** returns {} when the file is absent. Raises `SESettingsFileUnreadable` (the file cannot be read: a folder, a permission error, not UTF-8) and `SESettingsFileUnparsable` (not JSON, or not a JSON object).\n- **to_text:** `json.dumps(data, indent=2, ensure_ascii=False) + \"\\n\"`, with keys in their order.\n- **digest:** `ContentDigest.of` of the UTF-8 bytes of `json.dumps(harness, sort_keys=True, separators=(\",\", \":\"), ensure_ascii=False)`. This is the hash a manifest entry of a key-managed file holds.\n- **upgrade:** reads the file, merges the harness part into it with `SettingsMerge.merge`, and writes `to_text(merged)` only when the bytes change, creating missing parent folders. Returns True when it wrote. Raises `SESettingsFileUnreadable` or `SESettingsFileUnparsable` before writing anything, and `SESettingsFileUnwritable` when the write fails.\n- **uninstall:** returns False for an absent file. Otherwise it removes the harness part with `SettingsMerge.remove`, deletes the file when the result is {}, else writes `to_text(result)` only when the bytes change, and returns True when it changed the disk. Raises as `upgrade`.\n- **key_report:** `root` is the scope root and `path` the file's path relative to it, with `/`. It never writes. The findings are, in order:\n  - an absent file: one `DriftFinding(path=path, state=DriftState.MISSING)`;\n  - an unreadable or unparsable file: one `DriftFinding(path=path, state=DriftState.UNREADABLE, detail=<the problem>)`;\n  - otherwise one `DriftFinding(path=path, state=DriftState.DRIFTED, detail=<key name>)` per name of `SettingsMerge.differences(read, harness)`, sorted by detail.\n\n  It returns `DriftReport(findings=...)`.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of GitIgnoreFile, the .gitignore entries the engine ensures",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/managed/git_ignores/test_git_ignore_file.py"
    ],
    "brief": "Write the tests of `GitIgnoreFile`, which makes sure that `.gitignore` lists the exceptions of a tool's folder (the person's local settings and the worktrees) without touching the team's own lines (REQ-T13-04, REQ-T13-08). Pin them on the interface below only.\n\nSpecifications:\n- REQ-T13-04: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md\n- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md\n- BR-F3-05: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md\n- NFR-REL-01: docs/specs/05-non-functional/reliability-and-repeatability.md\n\nOne class, `TestGitIgnoreFile`, in `tests/managed/git_ignores/test_git_ignore_file.py`. Behaviours:\n- `ensure` on a project with no `.gitignore` creates it with the entries, one per line, ending with `\\n`, and returns True;\n- the team's own lines are kept in their order, and the missing entries are appended after them;\n- a file not ending with a newline gets one before the appended entries;\n- a second `ensure` with the same entries returns False and leaves the bytes unchanged;\n- an entry already listed as `/entry`, or with surrounding spaces, counts as listed;\n- `lists` answers True and False accordingly and writes nothing;\n- `.gitignore` being a folder raises `SETextFileUnreadable`.\n\nUse real files under `tmp_path`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.managed.git_ignores.git_ignore_file` (file `src/hscaffold/managed/git_ignores/git_ignore_file.py`, with `__init__.py`).\n\n```python\nclass GitIgnoreFile:  # no base class\n    FILE_NAME: ClassVar[str] = \".gitignore\"\n    def __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def lists(self, root: Path, entry: str) -> bool\n    def ensure(self, root: Path, entries: Sequence[str]) -> bool\n```\n\n`TextFile` is `hscaffold.managed.texts.text_file.TextFile`, with `read(path) -> str` and `write(path, text) -> None`.\n\n- **lists:** True when `root/.gitignore` has a line which, once stripped, equals `entry` or `\"/\" + entry`. False when the file is absent or holds no such line. Never writes.\n- **ensure:** appends each entry of `entries` that is not listed, in the given order, one per line, after the existing text, adding a `\\n` first when the text does not end with one. It creates the file when it is absent. It never removes, reorders or changes an existing line, and writes only when an entry is missing. Returns True when it wrote, False otherwise.\n- **Raises:** `SETextFileUnreadable` when the existing file cannot be read, and `SETextFileUnwritable` when it cannot be written. Both come from `hscaffold.managed.exceptions` and are raised by `TextFile`, which the class uses for every read and write.",
    "done_when": "`uv run pytest tests/conventions -n 2` passes, and `uv run pytest tests/managed/git_ignores -n 2` collects the tests and fails only because `hscaffold.managed.git_ignores.git_ignore_file` does not exist yet.",
    "interface": "Module `hscaffold.managed.git_ignores.git_ignore_file` (file `src/hscaffold/managed/git_ignores/git_ignore_file.py`, with `__init__.py`).\n\n```python\nclass GitIgnoreFile:  # no base class\n    FILE_NAME: ClassVar[str] = \".gitignore\"\n    def __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def lists(self, root: Path, entry: str) -> bool\n    def ensure(self, root: Path, entries: Sequence[str]) -> bool\n```\n\n`TextFile` is `hscaffold.managed.texts.text_file.TextFile`, with `read(path) -> str` and `write(path, text) -> None`.\n\n- **lists:** True when `root/.gitignore` has a line which, once stripped, equals `entry` or `\"/\" + entry`. False when the file is absent or holds no such line. Never writes.\n- **ensure:** appends each entry of `entries` that is not listed, in the given order, one per line, after the existing text, adding a `\\n` first when the text does not end with one. It creates the file when it is absent. It never removes, reorders or changes an existing line, and writes only when an entry is missing. Returns True when it wrote, False otherwise.\n- **Raises:** `SETextFileUnreadable` when the existing file cannot be read, and `SETextFileUnwritable` when it cannot be written. Both come from `hscaffold.managed.exceptions` and are raised by `TextFile`, which the class uses for every read and write.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of ToolFolder, the check that every file of a tool's folder is managed or an exception",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/managed/tool_folders/test_tool_folder.py"
    ],
    "brief": "Write the tests of `ToolFolder`. It lists every file under the folders of an AI coding tool (`.claude/`, `.codex/`...) that is neither a managed file of the manifest nor one of the tool's exceptions, and reports each one as a drift finding naming the file (REQ-T13-08, acceptance criterion 4 of the ticket). Pin them on the interface below only.\n\nSpecifications:\n- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md\n- REQ-T07-04: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md\n- REQ-T07-03: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md\n- BR-F3-03: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md\n- UC-F3-04: docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md\n\nOne class, `TestToolFolder`, in `tests/managed/tool_folders/test_tool_folder.py`. Behaviours:\n- a file planted by hand in `.claude/` is named by `unmanaged()` and gives one `DRIFTED` finding with that path and the detail `ToolFolder.UNMANAGED_DETAIL`;\n- the managed files and the exceptions give no finding: an exact file (`.claude/settings.local.json`) and every file below a folder exception ending with `/` (`.claude/worktrees/`, nested files included);\n- the files outside the listed folders are ignored (`src/main.py`, `.hscaffold/overrides/...`);\n- an absent folder gives no finding;\n- the paths use `/` and come out sorted;\n- the check creates, changes and deletes no file (compare the tree before and after);\n- a clean folder gives a clean `DriftReport` whose `exit_code` is the clean one.\n\nInterface (the tests and the code meet on it): Module `hscaffold.managed.tool_folders.tool_folder` (file `src/hscaffold/managed/tool_folders/tool_folder.py`, with `__init__.py`).\n\n```python\nclass ToolFolder:  # no base class\n    UNMANAGED_DETAIL: ClassVar[str] = \"neither managed nor an exception\"\n    def __init__(self, root: Path, folders: Sequence[str], managed: Iterable[str], exceptions: Sequence[str], logger: Optional[Logger] = None) -> None\n    def unmanaged(self) -> List[str]\n    def report(self) -> DriftReport\n```\n\n**Arguments:**\n- `root` is the scope root.\n- `folders` are the tool's folders relative to it, with `/` (`.claude`).\n- `managed` are the manifest's paths relative to `root`, with `/`.\n- `exceptions` are paths relative to `root`. One ending with `/` covers every file below that folder; any other covers that exact file.\n\n**Methods:**\n- **unmanaged:** walks every regular file below each folder of `folders` that exists, without following symbolic links. It returns, sorted, the paths relative to `root` with `/` that are neither in `managed` nor covered by an exception. Never writes.\n- **report:** returns `DriftReport(findings=[DriftFinding(path=p, state=DriftState.DRIFTED, detail=ToolFolder.UNMANAGED_DETAIL) for p in unmanaged()])`. `DriftReport` is from `hscaffold.models.managed.drift.reports.drift_report`, `DriftFinding` from `hscaffold.models.managed.drift.findings.drift_finding` and `DriftState` from `hscaffold.models.managed.drift.findings.enums`.\n\nNothing raises: a folder that cannot be listed is logged at `WARNING` and skipped.",
    "done_when": "`uv run pytest tests/conventions -n 2` passes, and `uv run pytest tests/managed/tool_folders -n 2` collects the tests and fails only because `hscaffold.managed.tool_folders.tool_folder` does not exist yet.",
    "interface": "Module `hscaffold.managed.tool_folders.tool_folder` (file `src/hscaffold/managed/tool_folders/tool_folder.py`, with `__init__.py`).\n\n```python\nclass ToolFolder:  # no base class\n    UNMANAGED_DETAIL: ClassVar[str] = \"neither managed nor an exception\"\n    def __init__(self, root: Path, folders: Sequence[str], managed: Iterable[str], exceptions: Sequence[str], logger: Optional[Logger] = None) -> None\n    def unmanaged(self) -> List[str]\n    def report(self) -> DriftReport\n```\n\n**Arguments:**\n- `root` is the scope root.\n- `folders` are the tool's folders relative to it, with `/` (`.claude`).\n- `managed` are the manifest's paths relative to `root`, with `/`.\n- `exceptions` are paths relative to `root`. One ending with `/` covers every file below that folder; any other covers that exact file.\n\n**Methods:**\n- **unmanaged:** walks every regular file below each folder of `folders` that exists, without following symbolic links. It returns, sorted, the paths relative to `root` with `/` that are neither in `managed` nor covered by an exception. Never writes.\n- **report:** returns `DriftReport(findings=[DriftFinding(path=p, state=DriftState.DRIFTED, detail=ToolFolder.UNMANAGED_DETAIL) for p in unmanaged()])`. `DriftReport` is from `hscaffold.models.managed.drift.reports.drift_report`, `DriftFinding` from `hscaffold.models.managed.drift.findings.drift_finding` and `DriftState` from `hscaffold.models.managed.drift.findings.enums`.\n\nNothing raises: a folder that cannot be listed is logged at `WARNING` and skipped.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the three new defaults of AiToolAdapter",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/adapters/ai/ai_tool_adapter/test_ai_tool_adapter_folders.py"
    ],
    "brief": "Write the tests of three new public methods of the adapter base class `AiToolAdapter` (I-T05-01). They say which folders a tool owns, which paths in them are exceptions never written and ignored by Git, and which settings files are managed key by key (REQ-T13-03, REQ-T13-04, REQ-T13-08). Pin them on the interface below only.\n\nSpecifications:\n- I-T05-01: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md\n- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md\n- REQ-T13-04: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md\n- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md\n\nUse the existing stand-in adapters of `tests/adapters/ai/` (`stub_ai_tool_adapter.py`, `no_headless_ai_tool_adapter.py`), read-only. One class, `TestAiToolAdapterFolders`, in the new folder `tests/adapters/ai/ai_tool_adapter/` (tests/adapters/ai already holds 4 of 5 files, so do not add a file there). Behaviours:\n- each of the three methods returns [] by default at every declared scope;\n- each returns a new list on each call (changing it does not change the next answer);\n- each raises `SEAdapterScopeUnsupported` for a scope the adapter does not declare (use a stand-in that declares only the project scope, if one exists, else the contract fakes under `tests/contracts/ai_adapters/fakes/`).\n\nInterface (the tests and the code meet on it): Class `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter(ABC)` (file `src/hscaffold/adapters/ai/ai_tool_adapter.py`) gains three public, non-abstract methods, under \"Publicly Exposed Methods\". The rest of its interface is unchanged.\n\n```python\ndef tool_folders(self, scope: AiToolScope) -> List[str]\ndef folder_exceptions(self, scope: AiToolScope) -> List[str]\ndef key_managed_paths(self, scope: AiToolScope) -> List[str]\n```\n\n- `AiToolScope` is `hscaffold.models.config.ai_tools.enums.AiToolScope` (`PROJECT`, `GLOBAL`).\n- Each method first calls `self.scope(scope)`, which raises `SEAdapterScopeUnsupported` (from `hscaffold.models.ai_adapters.exceptions`) for an undeclared scope. In the base class each then returns a new empty list.\n- **tool_folders:** the folders, relative to the scope root with `/`, that the tool owns entirely and whose every file must be managed or an exception (`[\".claude\"]` for Claude Code at project scope).\n- **folder_exceptions:** the paths, relative to the scope root, that the engine never writes and that `.gitignore` lists at project scope. A path ending with `/` is a whole folder (`.claude/worktrees/`); any other is one file (`.claude/settings.local.json`).\n- **key_managed_paths:** the paths, among those of `files(config, scope)`, of the JSON settings files whose harness part is merged key by key with the team's keys, instead of being written whole.\n- An adapter overrides the methods that apply to it, calling `self.scope(scope)` first.",
    "done_when": "`uv run pytest tests/conventions -n 2` passes, and `uv run pytest tests/adapters/ai/ai_tool_adapter -n 2` collects the tests and fails only because `AiToolAdapter` has no `tool_folders`, `folder_exceptions` or `key_managed_paths` yet.",
    "interface": "Class `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter(ABC)` (file `src/hscaffold/adapters/ai/ai_tool_adapter.py`) gains three public, non-abstract methods, under \"Publicly Exposed Methods\". The rest of its interface is unchanged.\n\n```python\ndef tool_folders(self, scope: AiToolScope) -> List[str]\ndef folder_exceptions(self, scope: AiToolScope) -> List[str]\ndef key_managed_paths(self, scope: AiToolScope) -> List[str]\n```\n\n- `AiToolScope` is `hscaffold.models.config.ai_tools.enums.AiToolScope` (`PROJECT`, `GLOBAL`).\n- Each method first calls `self.scope(scope)`, which raises `SEAdapterScopeUnsupported` (from `hscaffold.models.ai_adapters.exceptions`) for an undeclared scope. In the base class each then returns a new empty list.\n- **tool_folders:** the folders, relative to the scope root with `/`, that the tool owns entirely and whose every file must be managed or an exception (`[\".claude\"]` for Claude Code at project scope).\n- **folder_exceptions:** the paths, relative to the scope root, that the engine never writes and that `.gitignore` lists at project scope. A path ending with `/` is a whole folder (`.claude/worktrees/`); any other is one file (`.claude/settings.local.json`).\n- **key_managed_paths:** the paths, among those of `files(config, scope)`, of the JSON settings files whose harness part is merged key by key with the team's keys, instead of being written whole.\n- An adapter overrides the methods that apply to it, calling `self.scope(scope)` first.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the Claude Code settings, CI settings, MCP file, settings check and lifecycle",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/adapters/ai/claude_code/claude_code_adapter/settings/test_claude_code_adapter_settings.py",
      "tests/adapters/ai/claude_code/claude_code_adapter/settings/test_claude_code_adapter_lifecycle.py",
      "tests/adapters/ai/claude_code/claude_code_adapter/settings/test_claude_code_adapter_surfaces.py",
      "tests/adapters/ai/claude_code/claude_code_adapter/settings/conftest.py",
      "tests/adapters/ai/claude_code/claude_code_adapter/test_claude_code_adapter_files.py",
      "tests/adapters/ai/claude_code/claude_code_adapter/test_claude_code_adapter_scopes.py"
    ],
    "brief": "Write the tests that prove the Claude Code part of T1.11, acceptance criteria 1 to 6 of `docs/tickets/T1.11/TICKET.md`. Pin them on the interface below only.\n\n`tests/adapters/ai/claude_code/claude_code_adapter/` already holds 5 of 5 files, so put the new tests in its new sub-folder `settings/`.\n\nSpecifications:\n- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md\n- REQ-T13-04: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md\n- REQ-T13-05: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md\n- REQ-T13-07: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-07-settings-and-hooks-are-checked.md\n- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md\n- REQ-T13-09: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md\n- REQ-T08-04: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md\n- REQ-T07-02: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md\n- REQ-T07-04: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md\n- BR-F3-03: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md\n- BR-F3-05: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md\n- BR-F3-06: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md\n- UC-F3-04: docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md\n\nThe `upgrade`, `uninstall` and `doctor` commands are T1.10's. Here an upgrade means rendering the harness part from the adapter's template (`TemplateRenderer(ClaudeCodeAdapter().templates()).render(\"claude-code/settings\", config)`, parsed with `json.loads`) and calling `SettingsFile().upgrade` and `GitIgnoreFile().ensure(project, adapter.folder_exceptions(AiToolScope.PROJECT))`. Write shared fixtures in `settings/conftest.py`: a `HarnessConfig` validated as in `tests/adapters/ai/codex/codex_adapter/test_codex_adapter_registration.py`, with `ai-tools: [{id: claude-code, scope: project}]`.\n\n**test_claude_code_adapter_settings.py**, class `TestClaudeCodeAdapterSettings`:\n- the rendered settings hold `permissions.allow == [\"Bash(hscaffold doctor)\"]`;\n- `permissions.deny` holds exactly the six entries of the interface;\n- the five hooks of `HOOK_EVENTS` sit under their event as `hscaffold hook <name>`;\n- `env` holds the three keys of the interface;\n- `statusLine` is as in the interface;\n- the CI settings template holds the `guard-role` hook and exactly the twelve CI deny entries;\n- `.mcp.json` renders to `{\"mcpServers\": {}}`;\n- `tool_folders`, `folder_exceptions` and `key_managed_paths` give the pinned values at both scopes;\n- `settings_problems` returns [] for the rendered settings, plus the rendered settings merged with a team allow entry (`Bash(npm test)`) and a team hook (`./scripts/lint.sh`);\n- `settings_problems` names `allow entry wider than the read-only list: Bash(git push:*)`, `allow entry wider than the read-only list: Bash`, and `hook command not in the catalogue: hscaffold hook unknown`.\n\n**test_claude_code_adapter_lifecycle.py**, class `TestClaudeCodeAdapterLifecycle`:\n- **AC1:** a project settings file with a team allow entry and a team hook, upgraded twice: both stay, the harness keys are added once, and the second run changes no byte.\n- **AC2:** after the upgrade, removing `Bash(git push:*)` from `permissions.deny` makes `SettingsFile().key_report(project, \".claude/settings.json\", harness)` fail, naming `permissions.deny[\"Bash(git push:*)\"]`.\n- **AC3:** `.claude/settings.local.json` written beforehand keeps its `ContentDigest().of_file` hash through the upgrade, and `.gitignore` lists it and `.claude/worktrees/`.\n- **AC4:** generate the Claude Code project files with `Generation` (the content of the key-managed paths through `SettingsFile`, the others rendered), then plant `.claude/notes.md`. `ToolFolder(project, adapter.tool_folders(PROJECT), manifest paths, adapter.folder_exceptions(PROJECT)).report()` fails and names `.claude/notes.md`, and it is clean before the planting.\n- **AC5:** with the harness keys and the team's own, delete the manifest's other files (as uninstall would), then call `SettingsFile().uninstall`. `.claude/` then holds only `settings.local.json` and `settings.json` with the team's keys only.\n\n**test_claude_code_adapter_surfaces.py**, class `TestClaudeCodeAdapterSurfaces` (**AC6**):\n- `files(config, PROJECT)` covers every Claude Code surface of the REQ-T13-09 table: `CLAUDE.md`, a file under `.claude/rules/`, files under `.claude/agents/` and `.claude/skills/`, `.claude/settings.json`, `.mcp.json` and `.claude/ci/settings.json`;\n- after a `Generation` in a temporary project, the manifest lists each of those paths;\n- a forbidden push is refused: the rendered `permissions.deny` holds `Bash(git push:*)`, and `hooks.PreToolUse` runs `hscaffold hook guard-git` on the `Bash` matcher;\n- no CI or settings file is listed at the global scope.\n\n**Existing files:** update `test_claude_code_adapter_files.py` and `test_claude_code_adapter_scopes.py` only where they assert the old file list, kinds or templates: the project scope now also lists `.claude/ci/settings.json` (kind `CI`) and `.mcp.json` (kind `PERMISSIONS`), and `FileKind.CI` is a project kind.\n\nInterface (the tests and the code meet on it): **Used from the managed layer (written by other tasks of this ticket):**\n- `hscaffold.managed.settings.settings_file.SettingsFile()`, with:\n  - `read(path: Path) -> Dict[str, JsonValue]` ({} when absent);\n  - `upgrade(path: Path, harness: Dict[str, JsonValue]) -> bool` (merges key by key, writes only on change, True when written);\n  - `uninstall(path: Path, harness: Dict[str, JsonValue]) -> bool` (removes the harness keys, deletes an emptied file);\n  - `digest(harness) -> str`;\n  - `to_text(data) -> str`;\n  - `key_report(root: Path, path: str, harness) -> DriftReport`: one `DRIFTED` `DriftFinding` per missing or changed harness key, whose detail is the key name, e.g. `permissions.deny[\"Bash(git push:*)\"]`; one `MISSING` for an absent file; one `UNREADABLE` for an unparsable file.\n- `hscaffold.managed.git_ignores.git_ignore_file.GitIgnoreFile()`, with `lists(root: Path, entry: str) -> bool` and `ensure(root: Path, entries: Sequence[str]) -> bool`.\n- `hscaffold.managed.tool_folders.tool_folder.ToolFolder(root: Path, folders: Sequence[str], managed: Iterable[str], exceptions: Sequence[str])`, with `unmanaged() -> List[str]` and `report() -> DriftReport`. Its findings are `DRIFTED`, with detail `ToolFolder.UNMANAGED_DETAIL == \"neither managed nor an exception\"`.\n- Existing: `hscaffold.managed.generations.generation.Generation(scope_root, scope, engine_version).generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`; `hscaffold.managed.templates.template_renderer.TemplateRenderer(templates).render(template_id, config) -> RenderedFile`; `hscaffold.managed.digests.digest.ContentDigest().of_file(path)`; `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path, tool, kind, template, override)`.\n\n**Base class** `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter` gains `tool_folders(scope: AiToolScope) -> List[str]`, `folder_exceptions(scope: AiToolScope) -> List[str]` and `key_managed_paths(scope: AiToolScope) -> List[str]`. Each calls `self.scope(scope)` first, so it raises `SEAdapterScopeUnsupported` for an undeclared scope, and returns [] by default.\n\n**Class** `hscaffold.adapters.ai.claude_code.claude_code_adapter.ClaudeCodeAdapter(AiToolAdapter)` (file `src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py`).\n\nNew or changed class constants:\n- `PROJECT_KINDS` now also holds `FileKind.CI`.\n- `CI_SETTINGS_PATH: ClassVar[str] = \".claude/ci/settings.json\"`.\n- `MCP_PATH: ClassVar[str] = \".mcp.json\"`.\n- `LOCAL_SETTINGS_PATH: ClassVar[str] = \".claude/settings.local.json\"`.\n- `WORKTREES_FOLDER: ClassVar[str] = \".claude/worktrees/\"`.\n- `READ_ONLY_ALLOW: ClassVar[Tuple[str, ...]] = (\"Bash(hscaffold doctor)\",)`.\n- `WIDE_ALLOW_PATTERNS: ClassVar[Tuple[str, ...]]`: the allow entries refused as wider than the read-only list. They are `Bash`, `Bash(*)` and any entry starting with `Bash(git commit`, `Bash(git merge`, `Bash(git rebase`, `Bash(git stash`, `Bash(git reset`, `Bash(git push`, `Bash(gh pr merge`, `Bash(git:` or `Bash(gh:`.\n\nNew public methods:\n- `tool_folders(scope)`: `[\".claude\"]` at `PROJECT`, `[]` at `GLOBAL`.\n- `folder_exceptions(scope)`: `[\".claude/settings.local.json\", \".claude/worktrees/\"]` at `PROJECT`, `[]` at `GLOBAL`.\n- `key_managed_paths(scope)`: `[\".claude/settings.json\", \".mcp.json\"]` at `PROJECT`, `[]` at `GLOBAL`.\n- `settings_problems(self, settings: Dict[str, JsonValue]) -> List[str]`: pure, never opens a file, returns the problems sorted:\n  - `allow entry wider than the read-only list: <entry>` for each entry of `permissions.allow` that matches `WIDE_ALLOW_PATTERNS`;\n  - `hook command not in the catalogue: <command>` for each hook command starting with `HOOK_COMMAND_PREFIX` (`hscaffold hook `) whose name is neither a key of `HOOK_EVENTS` nor `guard-role`.\n\n  The team's own hooks (commands not starting with the prefix) and allow entries that are not wide are no problem.\n\n`files(config, AiToolScope.PROJECT)` also lists, after the existing files:\n- `FileSpec(kind=FileKind.CI, path=\".claude/ci/settings.json\", template=\"claude-code/ci-settings\", template_version=\"1\", repository_only=True)`;\n- `FileSpec(kind=FileKind.PERMISSIONS, path=\".mcp.json\", template=\"claude-code/mcp\", template_version=\"1\", repository_only=True)`.\n\n`templates()` also gives `claude-code/ci-settings` (file `templates/ci/settings.json`) and `claude-code/mcp` (file `templates/mcp.json`).\n\n**Template `claude-code/settings`** (`templates/settings.json`), a JSON object:\n- `permissions.allow`: `[\"Bash(hscaffold doctor)\"]`.\n- `permissions.deny`: `[\"Bash(git commit:*)\", \"Bash(git merge:*)\", \"Bash(git rebase:*)\", \"Bash(git stash:*)\", \"Bash(git reset:*)\", \"Bash(git push:*)\"]`.\n- `hooks`: the existing five hooks, unchanged (`PreToolUse` Bash → `hscaffold hook guard-git`, `PreToolUse` `Write|Edit` → `hscaffold hook guard-ownership`, `PostToolUse` `Write|Edit` → `hscaffold hook format-edited`, `SubagentStop` → `hscaffold hook check-touched`, `SessionStart` → `hscaffold hook sync-branches`).\n- `env`: `{\"BASH_DEFAULT_TIMEOUT_MS\": \"7200000\", \"BASH_MAX_TIMEOUT_MS\": \"7200000\", \"HSCAFFOLD_WORKTREE_BASE\": \".claude/worktrees\"}`.\n- `statusLine`: `{\"type\": \"command\", \"command\": \"hscaffold status-line\"}`.\n\n**Template `claude-code/ci-settings`** (`templates/ci/settings.json`):\n- `hooks.PreToolUse`: `[{\"matcher\": \"*\", \"hooks\": [{\"type\": \"command\", \"command\": \"hscaffold hook guard-role\"}]}]`.\n- `permissions.deny`, exactly these twelve: `Bash(gh pr merge:*)`, `Bash(git merge:*)`, `Bash(gh pr ready:*)`, `Bash(gh project item-edit:*)`, `Bash(gh label delete:*)`, `Bash(gh workflow run:*)`, `Bash(gh release create:*)`, `Bash(kubectl apply:*)`, `Bash(kubectl delete:*)`, `Bash(helm upgrade:*)`, `Bash(helm uninstall:*)`, `Bash(terraform apply:*)`, `Bash(terraform destroy:*)`.\n\n  That list counts 13 entries. **The implementer keeps the twelve that REQ-T13-05 lists, merging a pull request and merging a branch counted once each, so the test asserts the exact tuple of the class constant `CI_DENY: ClassVar[Tuple[str, ...]]`, which equals `permissions.deny` of the CI template.**\n\n**Template `claude-code/mcp`** (`templates/mcp.json`): `{\"mcpServers\": {}}`.",
    "done_when": "`uv run pytest tests/conventions -n 2` passes, and `uv run pytest tests/adapters/ai/claude_code -n 2` collects the tests. The new and updated ones fail only for the missing interface (new methods, templates or managed classes); the tests not touched still pass.",
    "interface": "**Used from the managed layer (written by other tasks of this ticket):**\n- `hscaffold.managed.settings.settings_file.SettingsFile()`, with:\n  - `read(path: Path) -> Dict[str, JsonValue]` ({} when absent);\n  - `upgrade(path: Path, harness: Dict[str, JsonValue]) -> bool` (merges key by key, writes only on change, True when written);\n  - `uninstall(path: Path, harness: Dict[str, JsonValue]) -> bool` (removes the harness keys, deletes an emptied file);\n  - `digest(harness) -> str`;\n  - `to_text(data) -> str`;\n  - `key_report(root: Path, path: str, harness) -> DriftReport`: one `DRIFTED` `DriftFinding` per missing or changed harness key, whose detail is the key name, e.g. `permissions.deny[\"Bash(git push:*)\"]`; one `MISSING` for an absent file; one `UNREADABLE` for an unparsable file.\n- `hscaffold.managed.git_ignores.git_ignore_file.GitIgnoreFile()`, with `lists(root: Path, entry: str) -> bool` and `ensure(root: Path, entries: Sequence[str]) -> bool`.\n- `hscaffold.managed.tool_folders.tool_folder.ToolFolder(root: Path, folders: Sequence[str], managed: Iterable[str], exceptions: Sequence[str])`, with `unmanaged() -> List[str]` and `report() -> DriftReport`. Its findings are `DRIFTED`, with detail `ToolFolder.UNMANAGED_DETAIL == \"neither managed nor an exception\"`.\n- Existing: `hscaffold.managed.generations.generation.Generation(scope_root, scope, engine_version).generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`; `hscaffold.managed.templates.template_renderer.TemplateRenderer(templates).render(template_id, config) -> RenderedFile`; `hscaffold.managed.digests.digest.ContentDigest().of_file(path)`; `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path, tool, kind, template, override)`.\n\n**Base class** `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter` gains `tool_folders(scope: AiToolScope) -> List[str]`, `folder_exceptions(scope: AiToolScope) -> List[str]` and `key_managed_paths(scope: AiToolScope) -> List[str]`. Each calls `self.scope(scope)` first, so it raises `SEAdapterScopeUnsupported` for an undeclared scope, and returns [] by default.\n\n**Class** `hscaffold.adapters.ai.claude_code.claude_code_adapter.ClaudeCodeAdapter(AiToolAdapter)` (file `src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py`).\n\nNew or changed class constants:\n- `PROJECT_KINDS` now also holds `FileKind.CI`.\n- `CI_SETTINGS_PATH: ClassVar[str] = \".claude/ci/settings.json\"`.\n- `MCP_PATH: ClassVar[str] = \".mcp.json\"`.\n- `LOCAL_SETTINGS_PATH: ClassVar[str] = \".claude/settings.local.json\"`.\n- `WORKTREES_FOLDER: ClassVar[str] = \".claude/worktrees/\"`.\n- `READ_ONLY_ALLOW: ClassVar[Tuple[str, ...]] = (\"Bash(hscaffold doctor)\",)`.\n- `WIDE_ALLOW_PATTERNS: ClassVar[Tuple[str, ...]]`: the allow entries refused as wider than the read-only list. They are `Bash`, `Bash(*)` and any entry starting with `Bash(git commit`, `Bash(git merge`, `Bash(git rebase`, `Bash(git stash`, `Bash(git reset`, `Bash(git push`, `Bash(gh pr merge`, `Bash(git:` or `Bash(gh:`.\n\nNew public methods:\n- `tool_folders(scope)`: `[\".claude\"]` at `PROJECT`, `[]` at `GLOBAL`.\n- `folder_exceptions(scope)`: `[\".claude/settings.local.json\", \".claude/worktrees/\"]` at `PROJECT`, `[]` at `GLOBAL`.\n- `key_managed_paths(scope)`: `[\".claude/settings.json\", \".mcp.json\"]` at `PROJECT`, `[]` at `GLOBAL`.\n- `settings_problems(self, settings: Dict[str, JsonValue]) -> List[str]`: pure, never opens a file, returns the problems sorted:\n  - `allow entry wider than the read-only list: <entry>` for each entry of `permissions.allow` that matches `WIDE_ALLOW_PATTERNS`;\n  - `hook command not in the catalogue: <command>` for each hook command starting with `HOOK_COMMAND_PREFIX` (`hscaffold hook `) whose name is neither a key of `HOOK_EVENTS` nor `guard-role`.\n\n  The team's own hooks (commands not starting with the prefix) and allow entries that are not wide are no problem.\n\n`files(config, AiToolScope.PROJECT)` also lists, after the existing files:\n- `FileSpec(kind=FileKind.CI, path=\".claude/ci/settings.json\", template=\"claude-code/ci-settings\", template_version=\"1\", repository_only=True)`;\n- `FileSpec(kind=FileKind.PERMISSIONS, path=\".mcp.json\", template=\"claude-code/mcp\", template_version=\"1\", repository_only=True)`.\n\n`templates()` also gives `claude-code/ci-settings` (file `templates/ci/settings.json`) and `claude-code/mcp` (file `templates/mcp.json`).\n\n**Template `claude-code/settings`** (`templates/settings.json`), a JSON object:\n- `permissions.allow`: `[\"Bash(hscaffold doctor)\"]`.\n- `permissions.deny`: `[\"Bash(git commit:*)\", \"Bash(git merge:*)\", \"Bash(git rebase:*)\", \"Bash(git stash:*)\", \"Bash(git reset:*)\", \"Bash(git push:*)\"]`.\n- `hooks`: the existing five hooks, unchanged (`PreToolUse` Bash → `hscaffold hook guard-git`, `PreToolUse` `Write|Edit` → `hscaffold hook guard-ownership`, `PostToolUse` `Write|Edit` → `hscaffold hook format-edited`, `SubagentStop` → `hscaffold hook check-touched`, `SessionStart` → `hscaffold hook sync-branches`).\n- `env`: `{\"BASH_DEFAULT_TIMEOUT_MS\": \"7200000\", \"BASH_MAX_TIMEOUT_MS\": \"7200000\", \"HSCAFFOLD_WORKTREE_BASE\": \".claude/worktrees\"}`.\n- `statusLine`: `{\"type\": \"command\", \"command\": \"hscaffold status-line\"}`.\n\n**Template `claude-code/ci-settings`** (`templates/ci/settings.json`):\n- `hooks.PreToolUse`: `[{\"matcher\": \"*\", \"hooks\": [{\"type\": \"command\", \"command\": \"hscaffold hook guard-role\"}]}]`.\n- `permissions.deny`, exactly these twelve: `Bash(gh pr merge:*)`, `Bash(git merge:*)`, `Bash(gh pr ready:*)`, `Bash(gh project item-edit:*)`, `Bash(gh label delete:*)`, `Bash(gh workflow run:*)`, `Bash(gh release create:*)`, `Bash(kubectl apply:*)`, `Bash(kubectl delete:*)`, `Bash(helm upgrade:*)`, `Bash(helm uninstall:*)`, `Bash(terraform apply:*)`, `Bash(terraform destroy:*)`.\n\n  That list counts 13 entries. **The implementer keeps the twelve that REQ-T13-05 lists, merging a pull request and merging a branch counted once each, so the test asserts the exact tuple of the class constant `CI_DENY: ClassVar[Tuple[str, ...]]`, which equals `permissions.deny` of the CI template.**\n\n**Template `claude-code/mcp`** (`templates/mcp.json`): `{\"mcpServers\": {}}`.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the surfaces and folder declarations of Codex, Gemini CLI, Cursor and Antigravity CLI",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/adapters/ai/codex/codex_adapter/surfaces/test_codex_adapter_surfaces.py",
      "tests/adapters/ai/gemini/gemini_adapter/surfaces/test_gemini_adapter_surfaces.py",
      "tests/adapters/ai/cursor/cursor_adapter/surfaces/test_cursor_adapter_surfaces.py",
      "tests/adapters/ai/antigravity/antigravity_adapter/surfaces/test_antigravity_adapter_surfaces.py",
      "tests/adapters/ai/cursor/cursor_adapter/test_cursor_adapter_files.py",
      "tests/adapters/ai/cursor/templates/test_templates_catalog.py",
      "tests/adapters/ai/cursor/templates/test_templates_generation.py",
      "tests/adapters/ai/cursor/templates/test_templates_rendering.py"
    ],
    "brief": "Write, for each of the four other AI coding tools, the test of acceptance criterion 6 of `docs/tickets/T1.11/TICKET.md`. It checks that every surface of the REQ-T13-09 table that the tool has at project scope is written and listed in the manifest, and that a forbidden push by that tool's agent is refused. It also checks the folder declarations the engine needs for REQ-T13-08 and REQ-T13-04. Pin the tests on the interface below only.\n\nEach adapter's test folder already holds 5 of 5 files, so put each new test in a new sub-folder `surfaces/` of it.\n\nSpecifications:\n- REQ-T13-09: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md\n- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md\n- REQ-T13-04: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md\n- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md\n- REQ-T08-04: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md\n- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md\n- REQ-T07-02: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md\n- BR-F3-05: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md\n\nFor each adapter, one class: `TestCodexAdapterSurfaces`, `TestGeminiAdapterSurfaces`, `TestCursorAdapterSurfaces` and `TestAntigravityAdapterSurfaces`. Each covers:\n1. `files(config, AiToolScope.PROJECT)` (a `HarnessConfig` with that tool chosen at project scope, built as in `tests/adapters/ai/codex/codex_adapter/test_codex_adapter_registration.py`) holds a path for each surface of the interface's table for that tool.\n2. `Generation(project, AiToolScope.PROJECT, \"0.0.0\").generate(...)`, given each spec as a `ManagedFile` with its template's bytes (read the template file the adapter points to), writes a manifest whose `is_managed` is True for each of those paths.\n3. A forbidden push is refused, as the interface defines it for that tool.\n4. `tool_folders`, `folder_exceptions` and `key_managed_paths` give the pinned values at project scope; they give `[]` at global scope where the adapter declares it, or raise `SEAdapterScopeUnsupported` where it does not.\n5. Every path of `folder_exceptions(PROJECT)` and `key_managed_paths(PROJECT)` is consistent: no exception is a path of `files()`, and every key-managed path is one.\n\n**Existing Cursor tests:** leave them as they are. The editor rules file `.cursor/rules/hscaffold.mdc` is the existing template `cursor-rule-hscaffold` of T1.09, so Cursor's list and count of templates do not change (owner, 2026-12-06).\n\nInterface (the tests and the code meet on it): **Base class** `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter` gains three public methods:\n\n```python\ndef tool_folders(self, scope: AiToolScope) -> List[str]\ndef folder_exceptions(self, scope: AiToolScope) -> List[str]\ndef key_managed_paths(self, scope: AiToolScope) -> List[str]\n```\n\nEach calls `self.scope(scope)` first, which raises `SEAdapterScopeUnsupported` (from `hscaffold.models.ai_adapters.exceptions`) for an undeclared scope, and returns a new `[]` by default. An adapter overrides them, calling `self.scope(scope)` first.\n\n**Overrides, with values at `AiToolScope.PROJECT` and `[]` at `GLOBAL`** where the adapter declares that scope:\n- `hscaffold.adapters.ai.codex.codex_adapter.CodexAdapter`: `tool_folders` → `[\".codex\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`. Its TOML `config.toml` stays a whole managed file.\n- `hscaffold.adapters.ai.gemini.gemini_adapter.GeminiAdapter`: `tool_folders` → `[\".gemini\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[\".gemini/settings.json\"]`.\n- `hscaffold.adapters.ai.cursor.cursor_adapter.CursorAdapter`: `tool_folders` → `[\".cursor\", \".grok\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.\n- `hscaffold.adapters.ai.antigravity.antigravity_adapter.AntigravityAdapter`: `tool_folders` → `[\".agents\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.\n\n**Surfaces at project scope that `files(config, PROJECT)` must cover** (REQ-T13-09 table; status lines and CI files left out, see the assumptions). A folder entry means at least one path under it.\n- **Codex:** `AGENTS.md`; `.codex/agents/` (`.toml`); `.agents/skills/`; `.codex/config.toml` (settings and MCP servers); `.codex/rules/` (`.rules`); `.codex/hooks.json`.\n- **Gemini CLI:** `GEMINI.md`; `.gemini/agents/`; `.gemini/skills/`; `.gemini/commands/` (`.toml`); `.gemini/settings.json` (settings, hooks and MCP servers).\n- **Cursor / Grok Build:**\n  - `AGENTS.md`;\n  - `.cursor/rules/` (`.mdc`), given by the existing template `cursor-rule-hscaffold` that T1.09 delivered (keep its id and add no other template for this file), kind `rule`, file `cursor/rules/hscaffold.mdc`, target `.cursor/rules/hscaffold.mdc`, project scope, repository-only;\n  - `.grok/rules/`; `.cursor/agents/`; `.cursor/skills/`; `.cursor/commands/`; `.grok/skills/`; `.grok/config.toml`; `.cursor/hooks.json`; `.grok/hooks/`; `.cursor/mcp.json`.\n- **Antigravity CLI:** `AGENTS.md`; `.agents/rules/` and `.agents/rules.json`; `.agents/agents/`; `.agents/skills/`; `.agents/hooks.json`; the MCP file under `.agents/` that the adapter targets for its `mcp-config` template.\n\n**A forbidden push is refused** when the template text of the tool's permissions file denies `git push`, or the tool's hooks file runs a command starting with `hscaffold hook guard` on its shell tool:\n- **Codex:** `.codex/rules/hscaffold.rules` forbids `git push`, or `.codex/hooks.json` runs `hscaffold hook guard`.\n- **Gemini CLI:** `tools.exclude` of `.gemini/settings.json` holds `run_shell_command(git push)`.\n- **Cursor:** `.cursor/hooks.json` runs a `hscaffold hook guard` command.\n- **Antigravity CLI:** `.agents/hooks.json` runs a `hscaffold hook guard` command.\n\n**Used, unchanged:**\n- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str).generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`.\n- `Manifest.is_managed(path: str) -> bool`.\n- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path, tool, kind: ManagedFileKind, template, override=None)`.\n- `FileSpec(kind, path, template, template_version, repository_only)`.",
    "done_when": "`uv run pytest tests/conventions -n 2` passes, and `uv run pytest tests/adapters/ai/codex tests/adapters/ai/gemini tests/adapters/ai/cursor tests/adapters/ai/antigravity -n 2` collects the tests. The new ones fail only for the missing methods or the missing Cursor rules template; the tests not touched still pass.",
    "interface": "**Base class** `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter` gains three public methods:\n\n```python\ndef tool_folders(self, scope: AiToolScope) -> List[str]\ndef folder_exceptions(self, scope: AiToolScope) -> List[str]\ndef key_managed_paths(self, scope: AiToolScope) -> List[str]\n```\n\nEach calls `self.scope(scope)` first, which raises `SEAdapterScopeUnsupported` (from `hscaffold.models.ai_adapters.exceptions`) for an undeclared scope, and returns a new `[]` by default. An adapter overrides them, calling `self.scope(scope)` first.\n\n**Overrides, with values at `AiToolScope.PROJECT` and `[]` at `GLOBAL`** where the adapter declares that scope:\n- `hscaffold.adapters.ai.codex.codex_adapter.CodexAdapter`: `tool_folders` → `[\".codex\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`. Its TOML `config.toml` stays a whole managed file.\n- `hscaffold.adapters.ai.gemini.gemini_adapter.GeminiAdapter`: `tool_folders` → `[\".gemini\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[\".gemini/settings.json\"]`.\n- `hscaffold.adapters.ai.cursor.cursor_adapter.CursorAdapter`: `tool_folders` → `[\".cursor\", \".grok\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.\n- `hscaffold.adapters.ai.antigravity.antigravity_adapter.AntigravityAdapter`: `tool_folders` → `[\".agents\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.\n\n**Surfaces at project scope that `files(config, PROJECT)` must cover** (REQ-T13-09 table; status lines and CI files left out, see the assumptions). A folder entry means at least one path under it.\n- **Codex:** `AGENTS.md`; `.codex/agents/` (`.toml`); `.agents/skills/`; `.codex/config.toml` (settings and MCP servers); `.codex/rules/` (`.rules`); `.codex/hooks.json`.\n- **Gemini CLI:** `GEMINI.md`; `.gemini/agents/`; `.gemini/skills/`; `.gemini/commands/` (`.toml`); `.gemini/settings.json` (settings, hooks and MCP servers).\n- **Cursor / Grok Build:**\n  - `AGENTS.md`;\n  - `.cursor/rules/` (`.mdc`), given by the existing template `cursor-rule-hscaffold` that T1.09 delivered (keep its id and add no other template for this file), kind `rule`, file `cursor/rules/hscaffold.mdc`, target `.cursor/rules/hscaffold.mdc`, project scope, repository-only;\n  - `.grok/rules/`; `.cursor/agents/`; `.cursor/skills/`; `.cursor/commands/`; `.grok/skills/`; `.grok/config.toml`; `.cursor/hooks.json`; `.grok/hooks/`; `.cursor/mcp.json`.\n- **Antigravity CLI:** `AGENTS.md`; `.agents/rules/` and `.agents/rules.json`; `.agents/agents/`; `.agents/skills/`; `.agents/hooks.json`; the MCP file under `.agents/` that the adapter targets for its `mcp-config` template.\n\n**A forbidden push is refused** when the template text of the tool's permissions file denies `git push`, or the tool's hooks file runs a command starting with `hscaffold hook guard` on its shell tool:\n- **Codex:** `.codex/rules/hscaffold.rules` forbids `git push`, or `.codex/hooks.json` runs `hscaffold hook guard`.\n- **Gemini CLI:** `tools.exclude` of `.gemini/settings.json` holds `run_shell_command(git push)`.\n- **Cursor:** `.cursor/hooks.json` runs a `hscaffold hook guard` command.\n- **Antigravity CLI:** `.agents/hooks.json` runs a `hscaffold hook guard` command.\n\n**Used, unchanged:**\n- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str).generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`.\n- `Manifest.is_managed(path: str) -> bool`.\n- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path, tool, kind: ManagedFileKind, template, override=None)`.\n- `FileSpec(kind, path, template, template_version, repository_only)`.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the registration of the gemini, cursor and antigravity adapters",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/adapters/ai/registrations/test_ai_tool_registrations.py"
    ],
    "brief": "Write the tests of acceptance criterion 7 of `docs/tickets/T1.11/TICKET.md`. The registry of the entry-point group `hscaffold.ai_tools` must find the Gemini CLI, Cursor and Antigravity CLI adapters, and the contract suite of `tests/contracts/ai_adapters/` must run on each class (I-T01-03, I-T05-01).\n\nPut it in the new folder `tests/adapters/ai/registrations/`, since `tests/adapters/ai/` holds 4 of 5 files and each adapter's test folder 5 of 5.\n\nSpecifications:\n- I-T01-03: docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md\n- I-T05-01: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md\n\nOne class, `TestAiToolRegistrations`, parametrised over `(\"gemini\", GeminiAdapter)`, `(\"cursor\", CursorAdapter)` and `(\"antigravity\", AntigravityAdapter)`. Model it on `tests/adapters/ai/codex/codex_adapter/test_codex_adapter_registration.py`, which you read but do not change. Behaviours:\n- each name is in `Registry().names(RegistryKind.AI_TOOL)`;\n- `Registry().get(RegistryKind.AI_TOOL, name)` is the class;\n- the class given by the registry passes, through `AiAdapterContract()`, the checks `check_scopes`, `check_target_paths`, `check_undeclared_scope`, `check_global_scope` (for an adapter that declares the global scope; skip it otherwise, as the contract allows), `check_capabilities`, `check_headless_commands`, `check_missing_executable`, `check_instruction_files`, `check_forbidden_actions` and `check_interface_version`;\n- `claude-code` and `codex` are still listed.\n\nThe config of each case names the tool's id under `ai-tools`, at project scope.\n\nInterface (the tests and the code meet on it): `pyproject.toml`, `[project.entry-points.\"hscaffold.ai_tools\"]`, holds after the existing `claude-code` and `codex`:\n\n```toml\ngemini = \"hscaffold.adapters.ai.gemini.gemini_adapter:GeminiAdapter\"\ncursor = \"hscaffold.adapters.ai.cursor.cursor_adapter:CursorAdapter\"\nantigravity = \"hscaffold.adapters.ai.antigravity.antigravity_adapter:AntigravityAdapter\"\n```\n\n`uv.lock` is refreshed (`uv lock`) and the environment synced (`uv sync`), so that the installed metadata carries them.\n\n**Used, unchanged:**\n- `hscaffold.registry.registry.Registry()`, with `names(kind: RegistryKind) -> List[str]` and `get(kind: RegistryKind, name: str) -> type`.\n- `hscaffold.models.registry.enums.RegistryKind.AI_TOOL`.\n- `tests.contracts.ai_adapters.ai_adapter_contract.AiAdapterContract`, with the checks of `test_codex_adapter_registration.py`.\n- The classes `GeminiAdapter`, `CursorAdapter` and `AntigravityAdapter` of `hscaffold.adapters.ai.<tool>.<tool>_adapter`.",
    "done_when": "`uv run pytest tests/conventions -n 2` passes, and `uv run pytest tests/adapters/ai/registrations -n 2` fails only on the three missing entry points (the contract checks run on the classes imported directly pass).",
    "interface": "`pyproject.toml`, `[project.entry-points.\"hscaffold.ai_tools\"]`, holds after the existing `claude-code` and `codex`:\n\n```toml\ngemini = \"hscaffold.adapters.ai.gemini.gemini_adapter:GeminiAdapter\"\ncursor = \"hscaffold.adapters.ai.cursor.cursor_adapter:CursorAdapter\"\nantigravity = \"hscaffold.adapters.ai.antigravity.antigravity_adapter:AntigravityAdapter\"\n```\n\n`uv.lock` is refreshed (`uv lock`) and the environment synced (`uv sync`), so that the installed metadata carries them.\n\n**Used, unchanged:**\n- `hscaffold.registry.registry.Registry()`, with `names(kind: RegistryKind) -> List[str]` and `get(kind: RegistryKind, name: str) -> type`.\n- `hscaffold.models.registry.enums.RegistryKind.AI_TOOL`.\n- `tests.contracts.ai_adapters.ai_adapter_contract.AiAdapterContract`, with the checks of `test_codex_adapter_registration.py`.\n- The classes `GeminiAdapter`, `CursorAdapter` and `AntigravityAdapter` of `hscaffold.adapters.ai.<tool>.<tool>_adapter`.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Implement SettingsMerge",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/managed/settings/__init__.py",
      "src/hscaffold/managed/settings/merges/__init__.py",
      "src/hscaffold/managed/settings/merges/settings_merge.py"
    ],
    "brief": "Implement `SettingsMerge`, the pure key-by-key merge of the harness's part of a settings document with the team's own keys, exactly as the interface pins it, so that the tests of K01 (`tests/managed/settings/merges/test_settings_merge.py`) pass. Do not change the tests.\n\nSpecifications:\n- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md\n- D35: docs/specs/06-decisions/technical/d35-ai-tool-settings-and-hooks-are-managed-files.md\n- BR-F3-06: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md\n\nThe class mirrors `src/hscaffold/managed/overrides/merges/override_merge.py` in shape. Follow AGENT.md:\n- Google docstrings on the class and every method, private ones included;\n- the two banners, and logging through the logger argument at `DEBUG` for decisions and `INFO` for what was done;\n- no module-level code, `typing` generics, no `|` unions, no `Any`/`object`;\n- `from __future__ import annotations` first, and the import group comments;\n- British English.\n\n**No content of a settings value is logged**, only key counts and names.\n\nInterface (the tests and the code meet on it): Module `hscaffold.managed.settings.merges.settings_merge` (file `src/hscaffold/managed/settings/merges/settings_merge.py`, with `__init__.py` in `settings/` and `settings/merges/`).\n\n```python\nclass SettingsMerge:  # no base class\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def merge(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> Dict[str, JsonValue]\n    def remove(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> Dict[str, JsonValue]\n    def differences(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> List[str]\n```\n\n`JsonValue` is `pydantic.JsonValue`. No method mutates its arguments: each returns new objects. Nothing raises.\n\n**merge:** returns a new dict.\n- The keys of `current` come first, in their order, then the keys of `harness` that `current` lacks, in harness order.\n- For a key in both: if both values are dicts, they merge recursively. If both are lists, the result is the current list followed by each harness item not already in it (compared with `==`), order kept. Otherwise the harness value replaces the current one.\n- `merge(merge(c, h), h) == merge(c, h)`.\n\n**remove:** returns a new dict without the harness's part.\n- For each key of `harness` present in `current`: if both values are dicts, the removal recurses, and the key is dropped when the result is empty. If both are lists, the items equal to a harness item are removed, and the key is dropped when the list becomes empty. Otherwise the key is dropped.\n- Keys absent from `harness` are kept unchanged.\n\n**differences:** names each part of `harness` that `current` lacks or holds differently. Returns a sorted list of key names.\n- The name is the dotted path of keys from the top (`env.BASH_MAX_TIMEOUT_MS`).\n- A list item that is missing is named by the path followed by `[` + `json.dumps(item, sort_keys=True, ensure_ascii=False)` + `]`, so a removed deny entry is `permissions.deny[\"Bash(git push:*)\"]`.\n- A dict of `harness` facing a non-dict in `current` is named by its path. A scalar that differs or is absent is named by its path.\n- Returns [] when `current` holds the whole harness part.",
    "done_when": "`uv run pytest tests/managed/settings/merges -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Module `hscaffold.managed.settings.merges.settings_merge` (file `src/hscaffold/managed/settings/merges/settings_merge.py`, with `__init__.py` in `settings/` and `settings/merges/`).\n\n```python\nclass SettingsMerge:  # no base class\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def merge(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> Dict[str, JsonValue]\n    def remove(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> Dict[str, JsonValue]\n    def differences(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> List[str]\n```\n\n`JsonValue` is `pydantic.JsonValue`. No method mutates its arguments: each returns new objects. Nothing raises.\n\n**merge:** returns a new dict.\n- The keys of `current` come first, in their order, then the keys of `harness` that `current` lacks, in harness order.\n- For a key in both: if both values are dicts, they merge recursively. If both are lists, the result is the current list followed by each harness item not already in it (compared with `==`), order kept. Otherwise the harness value replaces the current one.\n- `merge(merge(c, h), h) == merge(c, h)`.\n\n**remove:** returns a new dict without the harness's part.\n- For each key of `harness` present in `current`: if both values are dicts, the removal recurses, and the key is dropped when the result is empty. If both are lists, the items equal to a harness item are removed, and the key is dropped when the list becomes empty. Otherwise the key is dropped.\n- Keys absent from `harness` are kept unchanged.\n\n**differences:** names each part of `harness` that `current` lacks or holds differently. Returns a sorted list of key names.\n- The name is the dotted path of keys from the top (`env.BASH_MAX_TIMEOUT_MS`).\n- A list item that is missing is named by the path followed by `[` + `json.dumps(item, sort_keys=True, ensure_ascii=False)` + `]`, so a removed deny entry is `permissions.deny[\"Bash(git push:*)\"]`.\n- A dict of `harness` facing a non-dict in `current` is named by its path. A scalar that differs or is absent is named by its path.\n- Returns [] when `current` holds the whole harness part.",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "Implement GitIgnoreFile",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/managed/git_ignores/__init__.py",
      "src/hscaffold/managed/git_ignores/git_ignore_file.py"
    ],
    "brief": "Implement `GitIgnoreFile` exactly as the interface pins it, so that the tests of K03 (`tests/managed/git_ignores/test_git_ignore_file.py`) pass. Do not change the tests. The class makes sure `.gitignore` lists the exceptions of a tool's folder (the person's local settings and the worktrees) and never touches the team's own lines.\n\nSpecifications:\n- REQ-T13-04: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md\n- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md\n- NFR-REL-01: docs/specs/05-non-functional/reliability-and-repeatability.md\n\nRead and write through `TextFile`. Follow AGENT.md:\n- docstrings, banners, imports and typing as the other classes of `src/hscaffold/managed/`;\n- logging at `DEBUG` and `INFO`, with the entries counted and never the file's content;\n- run again, it writes nothing.\n\nInterface (the tests and the code meet on it): Module `hscaffold.managed.git_ignores.git_ignore_file` (file `src/hscaffold/managed/git_ignores/git_ignore_file.py`, with `__init__.py`).\n\n```python\nclass GitIgnoreFile:  # no base class\n    FILE_NAME: ClassVar[str] = \".gitignore\"\n    def __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def lists(self, root: Path, entry: str) -> bool\n    def ensure(self, root: Path, entries: Sequence[str]) -> bool\n```\n\n`TextFile` is `hscaffold.managed.texts.text_file.TextFile`, with `read(path) -> str` and `write(path, text) -> None`.\n\n- **lists:** True when `root/.gitignore` has a line which, once stripped, equals `entry` or `\"/\" + entry`. False when the file is absent or holds no such line. Never writes.\n- **ensure:** appends each entry of `entries` that is not listed, in the given order, one per line, after the existing text, adding a `\\n` first when the text does not end with one. It creates the file when it is absent. It never removes, reorders or changes an existing line, and writes only when an entry is missing. Returns True when it wrote, False otherwise.\n- **Raises:** `SETextFileUnreadable` when the existing file cannot be read, and `SETextFileUnwritable` when it cannot be written. Both come from `hscaffold.managed.exceptions` and are raised by `TextFile`, which the class uses for every read and write.",
    "done_when": "`uv run pytest tests/managed/git_ignores -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Module `hscaffold.managed.git_ignores.git_ignore_file` (file `src/hscaffold/managed/git_ignores/git_ignore_file.py`, with `__init__.py`).\n\n```python\nclass GitIgnoreFile:  # no base class\n    FILE_NAME: ClassVar[str] = \".gitignore\"\n    def __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def lists(self, root: Path, entry: str) -> bool\n    def ensure(self, root: Path, entries: Sequence[str]) -> bool\n```\n\n`TextFile` is `hscaffold.managed.texts.text_file.TextFile`, with `read(path) -> str` and `write(path, text) -> None`.\n\n- **lists:** True when `root/.gitignore` has a line which, once stripped, equals `entry` or `\"/\" + entry`. False when the file is absent or holds no such line. Never writes.\n- **ensure:** appends each entry of `entries` that is not listed, in the given order, one per line, after the existing text, adding a `\\n` first when the text does not end with one. It creates the file when it is absent. It never removes, reorders or changes an existing line, and writes only when an entry is missing. Returns True when it wrote, False otherwise.\n- **Raises:** `SETextFileUnreadable` when the existing file cannot be read, and `SETextFileUnwritable` when it cannot be written. Both come from `hscaffold.managed.exceptions` and are raised by `TextFile`, which the class uses for every read and write.",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "Implement ToolFolder",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "src/hscaffold/managed/tool_folders/__init__.py",
      "src/hscaffold/managed/tool_folders/tool_folder.py"
    ],
    "brief": "Implement `ToolFolder` exactly as the interface pins it, so that the tests of K04 (`tests/managed/tool_folders/test_tool_folder.py`) pass. Do not change the tests. It names every file of an AI coding tool's folder that is neither a managed file of the manifest nor an exception, as a drift finding whose fix is the overrides folder.\n\nSpecifications:\n- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md\n- REQ-T07-04: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md\n- BR-F3-03: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md\n- UC-F3-04: docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md\n\n**The check writes nothing** and does not follow symbolic links. It logs at `INFO` the counts checked and found, and at `WARNING` a folder it cannot list. Follow AGENT.md like `src/hscaffold/managed/drift/drift_check.py`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.managed.tool_folders.tool_folder` (file `src/hscaffold/managed/tool_folders/tool_folder.py`, with `__init__.py`).\n\n```python\nclass ToolFolder:  # no base class\n    UNMANAGED_DETAIL: ClassVar[str] = \"neither managed nor an exception\"\n    def __init__(self, root: Path, folders: Sequence[str], managed: Iterable[str], exceptions: Sequence[str], logger: Optional[Logger] = None) -> None\n    def unmanaged(self) -> List[str]\n    def report(self) -> DriftReport\n```\n\n**Arguments:**\n- `root` is the scope root.\n- `folders` are the tool's folders relative to it, with `/` (`.claude`).\n- `managed` are the manifest's paths relative to `root`, with `/`.\n- `exceptions` are paths relative to `root`. One ending with `/` covers every file below that folder; any other covers that exact file.\n\n**Methods:**\n- **unmanaged:** walks every regular file below each folder of `folders` that exists, without following symbolic links. It returns, sorted, the paths relative to `root` with `/` that are neither in `managed` nor covered by an exception. Never writes.\n- **report:** returns `DriftReport(findings=[DriftFinding(path=p, state=DriftState.DRIFTED, detail=ToolFolder.UNMANAGED_DETAIL) for p in unmanaged()])`. `DriftReport` is from `hscaffold.models.managed.drift.reports.drift_report`, `DriftFinding` from `hscaffold.models.managed.drift.findings.drift_finding` and `DriftState` from `hscaffold.models.managed.drift.findings.enums`.\n\nNothing raises: a folder that cannot be listed is logged at `WARNING` and skipped.",
    "done_when": "`uv run pytest tests/managed/tool_folders -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Module `hscaffold.managed.tool_folders.tool_folder` (file `src/hscaffold/managed/tool_folders/tool_folder.py`, with `__init__.py`).\n\n```python\nclass ToolFolder:  # no base class\n    UNMANAGED_DETAIL: ClassVar[str] = \"neither managed nor an exception\"\n    def __init__(self, root: Path, folders: Sequence[str], managed: Iterable[str], exceptions: Sequence[str], logger: Optional[Logger] = None) -> None\n    def unmanaged(self) -> List[str]\n    def report(self) -> DriftReport\n```\n\n**Arguments:**\n- `root` is the scope root.\n- `folders` are the tool's folders relative to it, with `/` (`.claude`).\n- `managed` are the manifest's paths relative to `root`, with `/`.\n- `exceptions` are paths relative to `root`. One ending with `/` covers every file below that folder; any other covers that exact file.\n\n**Methods:**\n- **unmanaged:** walks every regular file below each folder of `folders` that exists, without following symbolic links. It returns, sorted, the paths relative to `root` with `/` that are neither in `managed` nor covered by an exception. Never writes.\n- **report:** returns `DriftReport(findings=[DriftFinding(path=p, state=DriftState.DRIFTED, detail=ToolFolder.UNMANAGED_DETAIL) for p in unmanaged()])`. `DriftReport` is from `hscaffold.models.managed.drift.reports.drift_report`, `DriftFinding` from `hscaffold.models.managed.drift.findings.drift_finding` and `DriftState` from `hscaffold.models.managed.drift.findings.enums`.\n\nNothing raises: a folder that cannot be listed is logged at `WARNING` and skipped.",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "Add tool_folders, folder_exceptions and key_managed_paths to AiToolAdapter",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/adapters/ai/ai_tool_adapter.py"
    ],
    "brief": "Add the three public, non-abstract methods pinned below to the base class `AiToolAdapter`, so that the tests of K05 (`tests/adapters/ai/ai_tool_adapter/test_ai_tool_adapter_folders.py`) pass. All the existing tests of `tests/adapters/ai/` and `tests/contracts/ai_adapters/` must still pass. Do not change the tests.\n\nSpecifications:\n- I-T05-01: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md\n- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md\n- REQ-T13-04: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md\n- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md\n\nPut them under \"Publicly Exposed Methods\", each with a Google docstring (`Args:`, `Returns:`, `Raises:`) and a `DEBUG` log. Keep the class's note that the adapter never writes or opens a file. Change nothing else of the class.\n\nInterface (the tests and the code meet on it): Class `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter(ABC)` (file `src/hscaffold/adapters/ai/ai_tool_adapter.py`) gains three public, non-abstract methods, under \"Publicly Exposed Methods\". The rest of its interface is unchanged.\n\n```python\ndef tool_folders(self, scope: AiToolScope) -> List[str]\ndef folder_exceptions(self, scope: AiToolScope) -> List[str]\ndef key_managed_paths(self, scope: AiToolScope) -> List[str]\n```\n\n- `AiToolScope` is `hscaffold.models.config.ai_tools.enums.AiToolScope` (`PROJECT`, `GLOBAL`).\n- Each method first calls `self.scope(scope)`, which raises `SEAdapterScopeUnsupported` (from `hscaffold.models.ai_adapters.exceptions`) for an undeclared scope. In the base class each then returns a new empty list.\n- **tool_folders:** the folders, relative to the scope root with `/`, that the tool owns entirely and whose every file must be managed or an exception (`[\".claude\"]` for Claude Code at project scope).\n- **folder_exceptions:** the paths, relative to the scope root, that the engine never writes and that `.gitignore` lists at project scope. A path ending with `/` is a whole folder (`.claude/worktrees/`); any other is one file (`.claude/settings.local.json`).\n- **key_managed_paths:** the paths, among those of `files(config, scope)`, of the JSON settings files whose harness part is merged key by key with the team's keys, instead of being written whole.\n- An adapter overrides the methods that apply to it, calling `self.scope(scope)` first.",
    "done_when": "`uv run pytest tests/adapters/ai tests/contracts/ai_adapters -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Class `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter(ABC)` (file `src/hscaffold/adapters/ai/ai_tool_adapter.py`) gains three public, non-abstract methods, under \"Publicly Exposed Methods\". The rest of its interface is unchanged.\n\n```python\ndef tool_folders(self, scope: AiToolScope) -> List[str]\ndef folder_exceptions(self, scope: AiToolScope) -> List[str]\ndef key_managed_paths(self, scope: AiToolScope) -> List[str]\n```\n\n- `AiToolScope` is `hscaffold.models.config.ai_tools.enums.AiToolScope` (`PROJECT`, `GLOBAL`).\n- Each method first calls `self.scope(scope)`, which raises `SEAdapterScopeUnsupported` (from `hscaffold.models.ai_adapters.exceptions`) for an undeclared scope. In the base class each then returns a new empty list.\n- **tool_folders:** the folders, relative to the scope root with `/`, that the tool owns entirely and whose every file must be managed or an exception (`[\".claude\"]` for Claude Code at project scope).\n- **folder_exceptions:** the paths, relative to the scope root, that the engine never writes and that `.gitignore` lists at project scope. A path ending with `/` is a whole folder (`.claude/worktrees/`); any other is one file (`.claude/settings.local.json`).\n- **key_managed_paths:** the paths, among those of `files(config, scope)`, of the JSON settings files whose harness part is merged key by key with the team's keys, instead of being written whole.\n- An adapter overrides the methods that apply to it, calling `self.scope(scope)` first.",
    "wave": 2
  },
  {
    "id": "K14",
    "title": "Register the gemini, cursor and antigravity adapters and refresh uv.lock",
    "agent": "implementer",
    "depends_on": [
      "K08"
    ],
    "files": [
      "pyproject.toml",
      "uv.lock"
    ],
    "brief": "Add the three entry points pinned below to `[project.entry-points.\"hscaffold.ai_tools\"]` of `pyproject.toml`, after `claude-code` and `codex`, in the order gemini, cursor, antigravity. Then refresh `uv.lock` with `uv lock` and run `uv sync`, so that the registry finds them (I-T01-03). Change nothing else of either file.\n\nSpecifications:\n- I-T01-03: docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md\n- I-T05-01: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md\n\nThe tests of K08 (`tests/adapters/ai/registrations/test_ai_tool_registrations.py`) must pass. This work was moved here from T1.08, T1.09 and T1.12 by the owner on 2026-12-06.\n\nInterface (the tests and the code meet on it): `pyproject.toml`, `[project.entry-points.\"hscaffold.ai_tools\"]`, holds after the existing `claude-code` and `codex`:\n\n```toml\ngemini = \"hscaffold.adapters.ai.gemini.gemini_adapter:GeminiAdapter\"\ncursor = \"hscaffold.adapters.ai.cursor.cursor_adapter:CursorAdapter\"\nantigravity = \"hscaffold.adapters.ai.antigravity.antigravity_adapter:AntigravityAdapter\"\n```\n\n`uv.lock` is refreshed (`uv lock`) and the environment synced (`uv sync`), so that the installed metadata carries them.\n\n**Used, unchanged:**\n- `hscaffold.registry.registry.Registry()`, with `names(kind: RegistryKind) -> List[str]` and `get(kind: RegistryKind, name: str) -> type`.\n- `hscaffold.models.registry.enums.RegistryKind.AI_TOOL`.\n- `tests.contracts.ai_adapters.ai_adapter_contract.AiAdapterContract`, with the checks of `test_codex_adapter_registration.py`.\n- The classes `GeminiAdapter`, `CursorAdapter` and `AntigravityAdapter` of `hscaffold.adapters.ai.<tool>.<tool>_adapter`.",
    "done_when": "`uv lock --check` passes after `uv lock`, and after `uv sync`, `uv run pytest tests/adapters/ai/registrations tests/registry -n 2` passes.",
    "interface": "`pyproject.toml`, `[project.entry-points.\"hscaffold.ai_tools\"]`, holds after the existing `claude-code` and `codex`:\n\n```toml\ngemini = \"hscaffold.adapters.ai.gemini.gemini_adapter:GeminiAdapter\"\ncursor = \"hscaffold.adapters.ai.cursor.cursor_adapter:CursorAdapter\"\nantigravity = \"hscaffold.adapters.ai.antigravity.antigravity_adapter:AntigravityAdapter\"\n```\n\n`uv.lock` is refreshed (`uv lock`) and the environment synced (`uv sync`), so that the installed metadata carries them.\n\n**Used, unchanged:**\n- `hscaffold.registry.registry.Registry()`, with `names(kind: RegistryKind) -> List[str]` and `get(kind: RegistryKind, name: str) -> type`.\n- `hscaffold.models.registry.enums.RegistryKind.AI_TOOL`.\n- `tests.contracts.ai_adapters.ai_adapter_contract.AiAdapterContract`, with the checks of `test_codex_adapter_registration.py`.\n- The classes `GeminiAdapter`, `CursorAdapter` and `AntigravityAdapter` of `hscaffold.adapters.ai.<tool>.<tool>_adapter`.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Implement SettingsFile and the SESettingsFileError family",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K09"
    ],
    "files": [
      "src/hscaffold/managed/settings/settings_file.py",
      "src/hscaffold/managed/exceptions/settings_file_errors.py",
      "src/hscaffold/managed/exceptions/__init__.py",
      "src/hscaffold/models/managed/drift/reports/drift_report.py"
    ],
    "brief": "Implement `SettingsFile` and its error family, exactly as the interface pins them, so that the tests of K02 pass. Those tests are `tests/managed/settings/settings_file/` and `tests/managed/exceptions/test_settings_file_errors.py`; do not change them.\n\nSpecifications:\n- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md\n- REQ-T13-04: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md\n- REQ-T07-04: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md\n- BR-F3-03: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md\n- BR-F3-06: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md\n- NFR-REL-01 and NFR-REL-07: docs/specs/05-non-functional/reliability-and-repeatability.md\n\n**Errors:**\n- Write `settings_file_errors.py` as the other families of `src/hscaffold/managed/exceptions/` (`manifest_file_errors.py`): base first, then the others sorted by name, each with its docstring.\n- Add the four to `exceptions/__init__.py` in its sorted `__all__`. The folder then holds 5 of 5 Python files, which is allowed.\n\n**SettingsFile:**\n- Read and write through `TextFile`, so that the line ends and the encoding are the same everywhere, and turn its `SETextFileUnreadable`/`SETextFileUnwritable` into the pinned `SESettingsFile*` errors with `from error`.\n- Log at `ERROR` just before each raise. A message of two sentences puts one per line, the first line ending with `# noqa: E501`.\n- **Never log the content of a settings file**, only paths and counts.\n- A refusal writes nothing.\n\nInterface (the tests and the code meet on it): **Errors.** Module `hscaffold.managed.exceptions.settings_file_errors` (file `src/hscaffold/managed/exceptions/settings_file_errors.py`), re-exported by `hscaffold.managed.exceptions` in its sorted `__all__`:\n\n```python\nclass SESettingsFileError(SEError)  # SEError from hscaffold.exceptions.base_exceptions; constructor (cause: str, action: str)\nclass SESettingsFileUnparsable(SESettingsFileError)  # the file is not JSON, or its JSON is not an object\nclass SESettingsFileUnreadable(SESettingsFileError)  # the file cannot be read\nclass SESettingsFileUnwritable(SESettingsFileError)  # the file or its folders cannot be written or removed\n```\n\n**Used, not changed:**\n- `hscaffold.managed.settings.merges.settings_merge.SettingsMerge`:\n  - `merge(current, harness) -> Dict[str, JsonValue]`;\n  - `remove(current, harness) -> Dict[str, JsonValue]`;\n  - `differences(current, harness) -> List[str]`, where a missing list item is named `path[<json.dumps(item, sort_keys=True, ensure_ascii=False)>]`, e.g. `permissions.deny[\"Bash(git push:*)\"]`, and a scalar or key by its dotted path.\n- `hscaffold.managed.digests.digest.ContentDigest.of(content: bytes) -> str`.\n- `hscaffold.managed.texts.text_file.TextFile`.\n- `hscaffold.models.managed.drift.findings.drift_finding.DriftFinding(path: str, state: DriftState, detail: Optional[str])`.\n- `hscaffold.models.managed.drift.findings.enums.DriftState` (`DRIFTED`, `MISSING`, `UNREADABLE`).\n- `hscaffold.models.managed.drift.reports.drift_report.DriftReport(findings: List[DriftFinding])`, with `is_clean` and `exit_code`.\n\n**Class.** Module `hscaffold.managed.settings.settings_file` (file `src/hscaffold/managed/settings/settings_file.py`):\n\n```python\nclass SettingsFile:  # no base class\n    INDENT: ClassVar[int] = 2\n    def __init__(self, merge: Optional[SettingsMerge] = None, text_file: Optional[TextFile] = None, digest: Optional[ContentDigest] = None, logger: Optional[Logger] = None) -> None\n    def read(self, path: Path) -> Dict[str, JsonValue]\n    def to_text(self, data: Dict[str, JsonValue]) -> str\n    def digest(self, harness: Dict[str, JsonValue]) -> str\n    def upgrade(self, path: Path, harness: Dict[str, JsonValue]) -> bool\n    def uninstall(self, path: Path, harness: Dict[str, JsonValue]) -> bool\n    def key_report(self, root: Path, path: str, harness: Dict[str, JsonValue]) -> DriftReport\n```\n\n- **read:** returns {} when the file is absent. Raises `SESettingsFileUnreadable` (the file cannot be read: a folder, a permission error, not UTF-8) and `SESettingsFileUnparsable` (not JSON, or not a JSON object).\n- **to_text:** `json.dumps(data, indent=2, ensure_ascii=False) + \"\\n\"`, with keys in their order.\n- **digest:** `ContentDigest.of` of the UTF-8 bytes of `json.dumps(harness, sort_keys=True, separators=(\",\", \":\"), ensure_ascii=False)`. This is the hash a manifest entry of a key-managed file holds.\n- **upgrade:** reads the file, merges the harness part into it with `SettingsMerge.merge`, and writes `to_text(merged)` only when the bytes change, creating missing parent folders. Returns True when it wrote. Raises `SESettingsFileUnreadable` or `SESettingsFileUnparsable` before writing anything, and `SESettingsFileUnwritable` when the write fails.\n- **uninstall:** returns False for an absent file. Otherwise it removes the harness part with `SettingsMerge.remove`, deletes the file when the result is {}, else writes `to_text(result)` only when the bytes change, and returns True when it changed the disk. Raises as `upgrade`.\n- **key_report:** `root` is the scope root and `path` the file's path relative to it, with `/`. It never writes. The findings are, in order:\n  - an absent file: one `DriftFinding(path=path, state=DriftState.MISSING)`;\n  - an unreadable or unparsable file: one `DriftFinding(path=path, state=DriftState.UNREADABLE, detail=<the problem>)`;\n  - otherwise one `DriftFinding(path=path, state=DriftState.DRIFTED, detail=<key name>)` per name of `SettingsMerge.differences(read, harness)`, sorted by detail.\n\n  It returns `DriftReport(findings=...)`.",
    "done_when": "`uv run pytest tests/managed -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "**Errors.** Module `hscaffold.managed.exceptions.settings_file_errors` (file `src/hscaffold/managed/exceptions/settings_file_errors.py`), re-exported by `hscaffold.managed.exceptions` in its sorted `__all__`:\n\n```python\nclass SESettingsFileError(SEError)  # SEError from hscaffold.exceptions.base_exceptions; constructor (cause: str, action: str)\nclass SESettingsFileUnparsable(SESettingsFileError)  # the file is not JSON, or its JSON is not an object\nclass SESettingsFileUnreadable(SESettingsFileError)  # the file cannot be read\nclass SESettingsFileUnwritable(SESettingsFileError)  # the file or its folders cannot be written or removed\n```\n\n**Used, not changed:**\n- `hscaffold.managed.settings.merges.settings_merge.SettingsMerge`:\n  - `merge(current, harness) -> Dict[str, JsonValue]`;\n  - `remove(current, harness) -> Dict[str, JsonValue]`;\n  - `differences(current, harness) -> List[str]`, where a missing list item is named `path[<json.dumps(item, sort_keys=True, ensure_ascii=False)>]`, e.g. `permissions.deny[\"Bash(git push:*)\"]`, and a scalar or key by its dotted path.\n- `hscaffold.managed.digests.digest.ContentDigest.of(content: bytes) -> str`.\n- `hscaffold.managed.texts.text_file.TextFile`.\n- `hscaffold.models.managed.drift.findings.drift_finding.DriftFinding(path: str, state: DriftState, detail: Optional[str])`.\n- `hscaffold.models.managed.drift.findings.enums.DriftState` (`DRIFTED`, `MISSING`, `UNREADABLE`).\n- `hscaffold.models.managed.drift.reports.drift_report.DriftReport(findings: List[DriftFinding])`, with `is_clean` and `exit_code`.\n\n**Class.** Module `hscaffold.managed.settings.settings_file` (file `src/hscaffold/managed/settings/settings_file.py`):\n\n```python\nclass SettingsFile:  # no base class\n    INDENT: ClassVar[int] = 2\n    def __init__(self, merge: Optional[SettingsMerge] = None, text_file: Optional[TextFile] = None, digest: Optional[ContentDigest] = None, logger: Optional[Logger] = None) -> None\n    def read(self, path: Path) -> Dict[str, JsonValue]\n    def to_text(self, data: Dict[str, JsonValue]) -> str\n    def digest(self, harness: Dict[str, JsonValue]) -> str\n    def upgrade(self, path: Path, harness: Dict[str, JsonValue]) -> bool\n    def uninstall(self, path: Path, harness: Dict[str, JsonValue]) -> bool\n    def key_report(self, root: Path, path: str, harness: Dict[str, JsonValue]) -> DriftReport\n```\n\n- **read:** returns {} when the file is absent. Raises `SESettingsFileUnreadable` (the file cannot be read: a folder, a permission error, not UTF-8) and `SESettingsFileUnparsable` (not JSON, or not a JSON object).\n- **to_text:** `json.dumps(data, indent=2, ensure_ascii=False) + \"\\n\"`, with keys in their order.\n- **digest:** `ContentDigest.of` of the UTF-8 bytes of `json.dumps(harness, sort_keys=True, separators=(\",\", \":\"), ensure_ascii=False)`. This is the hash a manifest entry of a key-managed file holds.\n- **upgrade:** reads the file, merges the harness part into it with `SettingsMerge.merge`, and writes `to_text(merged)` only when the bytes change, creating missing parent folders. Returns True when it wrote. Raises `SESettingsFileUnreadable` or `SESettingsFileUnparsable` before writing anything, and `SESettingsFileUnwritable` when the write fails.\n- **uninstall:** returns False for an absent file. Otherwise it removes the harness part with `SettingsMerge.remove`, deletes the file when the result is {}, else writes `to_text(result)` only when the bytes change, and returns True when it changed the disk. Raises as `upgrade`.\n- **key_report:** `root` is the scope root and `path` the file's path relative to it, with `/`. It never writes. The findings are, in order:\n  - an absent file: one `DriftFinding(path=path, state=DriftState.MISSING)`;\n  - an unreadable or unparsable file: one `DriftFinding(path=path, state=DriftState.UNREADABLE, detail=<the problem>)`;\n  - otherwise one `DriftFinding(path=path, state=DriftState.DRIFTED, detail=<key name>)` per name of `SettingsMerge.differences(read, harness)`, sorted by detail.\n\n  It returns `DriftReport(findings=...)`.",
    "wave": 3
  },
  {
    "id": "K16",
    "title": "Declare the Codex adapter's folder, exceptions and key-managed files",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K13"
    ],
    "files": [
      "src/hscaffold/adapters/ai/codex/codex_adapter.py",
      "src/hscaffold/adapters/ai/codex/templates/rules/hscaffold.rules",
      "src/hscaffold/adapters/ai/codex/templates/hooks.json"
    ],
    "brief": "Override the three folder methods of the base class in `CodexAdapter` with the values pinned below, so that `tests/adapters/ai/codex/codex_adapter/surfaces/test_codex_adapter_surfaces.py` (K07) passes. The existing Codex tests and the contract suite must still pass.\n\nWhere that test shows a Codex surface of the REQ-T13-09 table missing, or no refusal of `git push`, add it to the Codex templates:\n- `templates/rules/hscaffold.rules` must forbid `git push`;\n- or `templates/hooks.json` must run `hscaffold hook guard` on the shell tool.\n\nChange the template that already exists, and add no other file.\n\nSpecifications:\n- REQ-T13-09: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md\n- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md\n- REQ-T13-04: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md\n- REQ-T08-04: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md\n\nFollow AGENT.md: docstrings, the public banner, a `DEBUG` log, and `match`/`case` on the scope. Do not change the tests.\n\nInterface (the tests and the code meet on it): **Base class** `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter` gains three public methods:\n\n```python\ndef tool_folders(self, scope: AiToolScope) -> List[str]\ndef folder_exceptions(self, scope: AiToolScope) -> List[str]\ndef key_managed_paths(self, scope: AiToolScope) -> List[str]\n```\n\nEach calls `self.scope(scope)` first, which raises `SEAdapterScopeUnsupported` (from `hscaffold.models.ai_adapters.exceptions`) for an undeclared scope, and returns a new `[]` by default. An adapter overrides them, calling `self.scope(scope)` first.\n\n**Overrides, with values at `AiToolScope.PROJECT` and `[]` at `GLOBAL`** where the adapter declares that scope:\n- `hscaffold.adapters.ai.codex.codex_adapter.CodexAdapter`: `tool_folders` → `[\".codex\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`. Its TOML `config.toml` stays a whole managed file.\n- `hscaffold.adapters.ai.gemini.gemini_adapter.GeminiAdapter`: `tool_folders` → `[\".gemini\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[\".gemini/settings.json\"]`.\n- `hscaffold.adapters.ai.cursor.cursor_adapter.CursorAdapter`: `tool_folders` → `[\".cursor\", \".grok\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.\n- `hscaffold.adapters.ai.antigravity.antigravity_adapter.AntigravityAdapter`: `tool_folders` → `[\".agents\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.\n\n**Surfaces at project scope that `files(config, PROJECT)` must cover** (REQ-T13-09 table; status lines and CI files left out, see the assumptions). A folder entry means at least one path under it.\n- **Codex:** `AGENTS.md`; `.codex/agents/` (`.toml`); `.agents/skills/`; `.codex/config.toml` (settings and MCP servers); `.codex/rules/` (`.rules`); `.codex/hooks.json`.\n- **Gemini CLI:** `GEMINI.md`; `.gemini/agents/`; `.gemini/skills/`; `.gemini/commands/` (`.toml`); `.gemini/settings.json` (settings, hooks and MCP servers).\n- **Cursor / Grok Build:**\n  - `AGENTS.md`;\n  - `.cursor/rules/` (`.mdc`), given by the existing template `cursor-rule-hscaffold` that T1.09 delivered (keep its id and add no other template for this file), kind `rule`, file `cursor/rules/hscaffold.mdc`, target `.cursor/rules/hscaffold.mdc`, project scope, repository-only;\n  - `.grok/rules/`; `.cursor/agents/`; `.cursor/skills/`; `.cursor/commands/`; `.grok/skills/`; `.grok/config.toml`; `.cursor/hooks.json`; `.grok/hooks/`; `.cursor/mcp.json`.\n- **Antigravity CLI:** `AGENTS.md`; `.agents/rules/` and `.agents/rules.json`; `.agents/agents/`; `.agents/skills/`; `.agents/hooks.json`; the MCP file under `.agents/` that the adapter targets for its `mcp-config` template.\n\n**A forbidden push is refused** when the template text of the tool's permissions file denies `git push`, or the tool's hooks file runs a command starting with `hscaffold hook guard` on its shell tool:\n- **Codex:** `.codex/rules/hscaffold.rules` forbids `git push`, or `.codex/hooks.json` runs `hscaffold hook guard`.\n- **Gemini CLI:** `tools.exclude` of `.gemini/settings.json` holds `run_shell_command(git push)`.\n- **Cursor:** `.cursor/hooks.json` runs a `hscaffold hook guard` command.\n- **Antigravity CLI:** `.agents/hooks.json` runs a `hscaffold hook guard` command.\n\n**Used, unchanged:**\n- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str).generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`.\n- `Manifest.is_managed(path: str) -> bool`.\n- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path, tool, kind: ManagedFileKind, template, override=None)`.\n- `FileSpec(kind, path, template, template_version, repository_only)`.",
    "done_when": "`uv run pytest tests/adapters/ai/codex tests/contracts/ai_adapters -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "**Base class** `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter` gains three public methods:\n\n```python\ndef tool_folders(self, scope: AiToolScope) -> List[str]\ndef folder_exceptions(self, scope: AiToolScope) -> List[str]\ndef key_managed_paths(self, scope: AiToolScope) -> List[str]\n```\n\nEach calls `self.scope(scope)` first, which raises `SEAdapterScopeUnsupported` (from `hscaffold.models.ai_adapters.exceptions`) for an undeclared scope, and returns a new `[]` by default. An adapter overrides them, calling `self.scope(scope)` first.\n\n**Overrides, with values at `AiToolScope.PROJECT` and `[]` at `GLOBAL`** where the adapter declares that scope:\n- `hscaffold.adapters.ai.codex.codex_adapter.CodexAdapter`: `tool_folders` → `[\".codex\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`. Its TOML `config.toml` stays a whole managed file.\n- `hscaffold.adapters.ai.gemini.gemini_adapter.GeminiAdapter`: `tool_folders` → `[\".gemini\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[\".gemini/settings.json\"]`.\n- `hscaffold.adapters.ai.cursor.cursor_adapter.CursorAdapter`: `tool_folders` → `[\".cursor\", \".grok\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.\n- `hscaffold.adapters.ai.antigravity.antigravity_adapter.AntigravityAdapter`: `tool_folders` → `[\".agents\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.\n\n**Surfaces at project scope that `files(config, PROJECT)` must cover** (REQ-T13-09 table; status lines and CI files left out, see the assumptions). A folder entry means at least one path under it.\n- **Codex:** `AGENTS.md`; `.codex/agents/` (`.toml`); `.agents/skills/`; `.codex/config.toml` (settings and MCP servers); `.codex/rules/` (`.rules`); `.codex/hooks.json`.\n- **Gemini CLI:** `GEMINI.md`; `.gemini/agents/`; `.gemini/skills/`; `.gemini/commands/` (`.toml`); `.gemini/settings.json` (settings, hooks and MCP servers).\n- **Cursor / Grok Build:**\n  - `AGENTS.md`;\n  - `.cursor/rules/` (`.mdc`), given by the existing template `cursor-rule-hscaffold` that T1.09 delivered (keep its id and add no other template for this file), kind `rule`, file `cursor/rules/hscaffold.mdc`, target `.cursor/rules/hscaffold.mdc`, project scope, repository-only;\n  - `.grok/rules/`; `.cursor/agents/`; `.cursor/skills/`; `.cursor/commands/`; `.grok/skills/`; `.grok/config.toml`; `.cursor/hooks.json`; `.grok/hooks/`; `.cursor/mcp.json`.\n- **Antigravity CLI:** `AGENTS.md`; `.agents/rules/` and `.agents/rules.json`; `.agents/agents/`; `.agents/skills/`; `.agents/hooks.json`; the MCP file under `.agents/` that the adapter targets for its `mcp-config` template.\n\n**A forbidden push is refused** when the template text of the tool's permissions file denies `git push`, or the tool's hooks file runs a command starting with `hscaffold hook guard` on its shell tool:\n- **Codex:** `.codex/rules/hscaffold.rules` forbids `git push`, or `.codex/hooks.json` runs `hscaffold hook guard`.\n- **Gemini CLI:** `tools.exclude` of `.gemini/settings.json` holds `run_shell_command(git push)`.\n- **Cursor:** `.cursor/hooks.json` runs a `hscaffold hook guard` command.\n- **Antigravity CLI:** `.agents/hooks.json` runs a `hscaffold hook guard` command.\n\n**Used, unchanged:**\n- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str).generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`.\n- `Manifest.is_managed(path: str) -> bool`.\n- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path, tool, kind: ManagedFileKind, template, override=None)`.\n- `FileSpec(kind, path, template, template_version, repository_only)`.",
    "wave": 3
  },
  {
    "id": "K17",
    "title": "Declare the Gemini CLI adapter's folder, exceptions and key-managed settings",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K13"
    ],
    "files": [
      "src/hscaffold/adapters/ai/gemini/gemini_adapter.py",
      "src/hscaffold/adapters/ai/gemini/templates/settings.json"
    ],
    "brief": "Override the three folder methods of the base class in `GeminiAdapter` with the values pinned below, so that `tests/adapters/ai/gemini/gemini_adapter/surfaces/test_gemini_adapter_surfaces.py` (K07) passes. The existing Gemini tests and the contract suite must still pass. `.gemini/settings.json` becomes a settings file managed key by key (REQ-T13-03).\n\nWhere that test shows the refusal of `git push` missing from `templates/settings.json` (`tools.exclude` must hold `run_shell_command(git push)`), fix that template. Add no other file.\n\nSpecifications:\n- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md\n- REQ-T13-09: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md\n- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md\n- REQ-T08-04: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md\n\nFollow AGENT.md: docstrings, the public banner, a `DEBUG` log, and `match`/`case` on the scope. Do not change the tests.\n\nInterface (the tests and the code meet on it): **Base class** `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter` gains three public methods:\n\n```python\ndef tool_folders(self, scope: AiToolScope) -> List[str]\ndef folder_exceptions(self, scope: AiToolScope) -> List[str]\ndef key_managed_paths(self, scope: AiToolScope) -> List[str]\n```\n\nEach calls `self.scope(scope)` first, which raises `SEAdapterScopeUnsupported` (from `hscaffold.models.ai_adapters.exceptions`) for an undeclared scope, and returns a new `[]` by default. An adapter overrides them, calling `self.scope(scope)` first.\n\n**Overrides, with values at `AiToolScope.PROJECT` and `[]` at `GLOBAL`** where the adapter declares that scope:\n- `hscaffold.adapters.ai.codex.codex_adapter.CodexAdapter`: `tool_folders` → `[\".codex\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`. Its TOML `config.toml` stays a whole managed file.\n- `hscaffold.adapters.ai.gemini.gemini_adapter.GeminiAdapter`: `tool_folders` → `[\".gemini\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[\".gemini/settings.json\"]`.\n- `hscaffold.adapters.ai.cursor.cursor_adapter.CursorAdapter`: `tool_folders` → `[\".cursor\", \".grok\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.\n- `hscaffold.adapters.ai.antigravity.antigravity_adapter.AntigravityAdapter`: `tool_folders` → `[\".agents\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.\n\n**Surfaces at project scope that `files(config, PROJECT)` must cover** (REQ-T13-09 table; status lines and CI files left out, see the assumptions). A folder entry means at least one path under it.\n- **Codex:** `AGENTS.md`; `.codex/agents/` (`.toml`); `.agents/skills/`; `.codex/config.toml` (settings and MCP servers); `.codex/rules/` (`.rules`); `.codex/hooks.json`.\n- **Gemini CLI:** `GEMINI.md`; `.gemini/agents/`; `.gemini/skills/`; `.gemini/commands/` (`.toml`); `.gemini/settings.json` (settings, hooks and MCP servers).\n- **Cursor / Grok Build:**\n  - `AGENTS.md`;\n  - `.cursor/rules/` (`.mdc`), given by the existing template `cursor-rule-hscaffold` that T1.09 delivered (keep its id and add no other template for this file), kind `rule`, file `cursor/rules/hscaffold.mdc`, target `.cursor/rules/hscaffold.mdc`, project scope, repository-only;\n  - `.grok/rules/`; `.cursor/agents/`; `.cursor/skills/`; `.cursor/commands/`; `.grok/skills/`; `.grok/config.toml`; `.cursor/hooks.json`; `.grok/hooks/`; `.cursor/mcp.json`.\n- **Antigravity CLI:** `AGENTS.md`; `.agents/rules/` and `.agents/rules.json`; `.agents/agents/`; `.agents/skills/`; `.agents/hooks.json`; the MCP file under `.agents/` that the adapter targets for its `mcp-config` template.\n\n**A forbidden push is refused** when the template text of the tool's permissions file denies `git push`, or the tool's hooks file runs a command starting with `hscaffold hook guard` on its shell tool:\n- **Codex:** `.codex/rules/hscaffold.rules` forbids `git push`, or `.codex/hooks.json` runs `hscaffold hook guard`.\n- **Gemini CLI:** `tools.exclude` of `.gemini/settings.json` holds `run_shell_command(git push)`.\n- **Cursor:** `.cursor/hooks.json` runs a `hscaffold hook guard` command.\n- **Antigravity CLI:** `.agents/hooks.json` runs a `hscaffold hook guard` command.\n\n**Used, unchanged:**\n- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str).generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`.\n- `Manifest.is_managed(path: str) -> bool`.\n- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path, tool, kind: ManagedFileKind, template, override=None)`.\n- `FileSpec(kind, path, template, template_version, repository_only)`.",
    "done_when": "`uv run pytest tests/adapters/ai/gemini tests/contracts/ai_adapters -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "**Base class** `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter` gains three public methods:\n\n```python\ndef tool_folders(self, scope: AiToolScope) -> List[str]\ndef folder_exceptions(self, scope: AiToolScope) -> List[str]\ndef key_managed_paths(self, scope: AiToolScope) -> List[str]\n```\n\nEach calls `self.scope(scope)` first, which raises `SEAdapterScopeUnsupported` (from `hscaffold.models.ai_adapters.exceptions`) for an undeclared scope, and returns a new `[]` by default. An adapter overrides them, calling `self.scope(scope)` first.\n\n**Overrides, with values at `AiToolScope.PROJECT` and `[]` at `GLOBAL`** where the adapter declares that scope:\n- `hscaffold.adapters.ai.codex.codex_adapter.CodexAdapter`: `tool_folders` → `[\".codex\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`. Its TOML `config.toml` stays a whole managed file.\n- `hscaffold.adapters.ai.gemini.gemini_adapter.GeminiAdapter`: `tool_folders` → `[\".gemini\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[\".gemini/settings.json\"]`.\n- `hscaffold.adapters.ai.cursor.cursor_adapter.CursorAdapter`: `tool_folders` → `[\".cursor\", \".grok\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.\n- `hscaffold.adapters.ai.antigravity.antigravity_adapter.AntigravityAdapter`: `tool_folders` → `[\".agents\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.\n\n**Surfaces at project scope that `files(config, PROJECT)` must cover** (REQ-T13-09 table; status lines and CI files left out, see the assumptions). A folder entry means at least one path under it.\n- **Codex:** `AGENTS.md`; `.codex/agents/` (`.toml`); `.agents/skills/`; `.codex/config.toml` (settings and MCP servers); `.codex/rules/` (`.rules`); `.codex/hooks.json`.\n- **Gemini CLI:** `GEMINI.md`; `.gemini/agents/`; `.gemini/skills/`; `.gemini/commands/` (`.toml`); `.gemini/settings.json` (settings, hooks and MCP servers).\n- **Cursor / Grok Build:**\n  - `AGENTS.md`;\n  - `.cursor/rules/` (`.mdc`), given by the existing template `cursor-rule-hscaffold` that T1.09 delivered (keep its id and add no other template for this file), kind `rule`, file `cursor/rules/hscaffold.mdc`, target `.cursor/rules/hscaffold.mdc`, project scope, repository-only;\n  - `.grok/rules/`; `.cursor/agents/`; `.cursor/skills/`; `.cursor/commands/`; `.grok/skills/`; `.grok/config.toml`; `.cursor/hooks.json`; `.grok/hooks/`; `.cursor/mcp.json`.\n- **Antigravity CLI:** `AGENTS.md`; `.agents/rules/` and `.agents/rules.json`; `.agents/agents/`; `.agents/skills/`; `.agents/hooks.json`; the MCP file under `.agents/` that the adapter targets for its `mcp-config` template.\n\n**A forbidden push is refused** when the template text of the tool's permissions file denies `git push`, or the tool's hooks file runs a command starting with `hscaffold hook guard` on its shell tool:\n- **Codex:** `.codex/rules/hscaffold.rules` forbids `git push`, or `.codex/hooks.json` runs `hscaffold hook guard`.\n- **Gemini CLI:** `tools.exclude` of `.gemini/settings.json` holds `run_shell_command(git push)`.\n- **Cursor:** `.cursor/hooks.json` runs a `hscaffold hook guard` command.\n- **Antigravity CLI:** `.agents/hooks.json` runs a `hscaffold hook guard` command.\n\n**Used, unchanged:**\n- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str).generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`.\n- `Manifest.is_managed(path: str) -> bool`.\n- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path, tool, kind: ManagedFileKind, template, override=None)`.\n- `FileSpec(kind, path, template, template_version, repository_only)`.",
    "wave": 3
  },
  {
    "id": "K18",
    "title": "Declare the Cursor adapter's folders",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K13"
    ],
    "files": [
      "src/hscaffold/adapters/ai/cursor/cursor_adapter.py",
      "src/hscaffold/adapters/ai/cursor/templates/templates.yaml",
      "src/hscaffold/adapters/ai/cursor/templates/cursor/rules/hscaffold.mdc",
      "src/hscaffold/adapters/ai/cursor/templates/cursor/hooks.json"
    ],
    "brief": "Do two things in `CursorAdapter`, so that `tests/adapters/ai/cursor/cursor_adapter/surfaces/test_cursor_adapter_surfaces.py` and the Cursor tests K07 updated pass:\n1. Override the three folder methods of the base class with the values pinned below.\n2. The editor's rules surface of the REQ-T13-09 table, `.cursor/rules/hscaffold.mdc`, already exists: it is the template `cursor-rule-hscaffold` that T1.09 delivered. Keep its id, and add no other template for that file (owner, 2026-12-06).\n\nThe rule's text points the editor's agent to `AGENTS.md` and the harness's rules, as `templates/grok/rules/hscaffold.md` does for the Grok command line. Mirror its wording; invent no new rule.\n\nThe existing Cursor tests and the contract suite must still pass. If the test shows the `hscaffold hook guard` refusal missing from `templates/cursor/hooks.json`, fix it there.\n\nSpecifications:\n- REQ-T13-09: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md\n- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md\n- REQ-T08-04: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md\n- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md\n\nFollow AGENT.md, and D38 for the kebab-case data names. Do not change the tests.\n\nInterface (the tests and the code meet on it): **Base class** `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter` gains three public methods:\n\n```python\ndef tool_folders(self, scope: AiToolScope) -> List[str]\ndef folder_exceptions(self, scope: AiToolScope) -> List[str]\ndef key_managed_paths(self, scope: AiToolScope) -> List[str]\n```\n\nEach calls `self.scope(scope)` first, which raises `SEAdapterScopeUnsupported` (from `hscaffold.models.ai_adapters.exceptions`) for an undeclared scope, and returns a new `[]` by default. An adapter overrides them, calling `self.scope(scope)` first.\n\n**Overrides, with values at `AiToolScope.PROJECT` and `[]` at `GLOBAL`** where the adapter declares that scope:\n- `hscaffold.adapters.ai.codex.codex_adapter.CodexAdapter`: `tool_folders` → `[\".codex\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`. Its TOML `config.toml` stays a whole managed file.\n- `hscaffold.adapters.ai.gemini.gemini_adapter.GeminiAdapter`: `tool_folders` → `[\".gemini\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[\".gemini/settings.json\"]`.\n- `hscaffold.adapters.ai.cursor.cursor_adapter.CursorAdapter`: `tool_folders` → `[\".cursor\", \".grok\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.\n- `hscaffold.adapters.ai.antigravity.antigravity_adapter.AntigravityAdapter`: `tool_folders` → `[\".agents\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.\n\n**Surfaces at project scope that `files(config, PROJECT)` must cover** (REQ-T13-09 table; status lines and CI files left out, see the assumptions). A folder entry means at least one path under it.\n- **Codex:** `AGENTS.md`; `.codex/agents/` (`.toml`); `.agents/skills/`; `.codex/config.toml` (settings and MCP servers); `.codex/rules/` (`.rules`); `.codex/hooks.json`.\n- **Gemini CLI:** `GEMINI.md`; `.gemini/agents/`; `.gemini/skills/`; `.gemini/commands/` (`.toml`); `.gemini/settings.json` (settings, hooks and MCP servers).\n- **Cursor / Grok Build:**\n  - `AGENTS.md`;\n  - `.cursor/rules/` (`.mdc`), given by the existing template `cursor-rule-hscaffold` that T1.09 delivered (keep its id and add no other template for this file), kind `rule`, file `cursor/rules/hscaffold.mdc`, target `.cursor/rules/hscaffold.mdc`, project scope, repository-only;\n  - `.grok/rules/`; `.cursor/agents/`; `.cursor/skills/`; `.cursor/commands/`; `.grok/skills/`; `.grok/config.toml`; `.cursor/hooks.json`; `.grok/hooks/`; `.cursor/mcp.json`.\n- **Antigravity CLI:** `AGENTS.md`; `.agents/rules/` and `.agents/rules.json`; `.agents/agents/`; `.agents/skills/`; `.agents/hooks.json`; the MCP file under `.agents/` that the adapter targets for its `mcp-config` template.\n\n**A forbidden push is refused** when the template text of the tool's permissions file denies `git push`, or the tool's hooks file runs a command starting with `hscaffold hook guard` on its shell tool:\n- **Codex:** `.codex/rules/hscaffold.rules` forbids `git push`, or `.codex/hooks.json` runs `hscaffold hook guard`.\n- **Gemini CLI:** `tools.exclude` of `.gemini/settings.json` holds `run_shell_command(git push)`.\n- **Cursor:** `.cursor/hooks.json` runs a `hscaffold hook guard` command.\n- **Antigravity CLI:** `.agents/hooks.json` runs a `hscaffold hook guard` command.\n\n**Used, unchanged:**\n- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str).generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`.\n- `Manifest.is_managed(path: str) -> bool`.\n- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path, tool, kind: ManagedFileKind, template, override=None)`.\n- `FileSpec(kind, path, template, template_version, repository_only)`.",
    "done_when": "`uv run pytest tests/adapters/ai/cursor tests/contracts/ai_adapters -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "**Base class** `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter` gains three public methods:\n\n```python\ndef tool_folders(self, scope: AiToolScope) -> List[str]\ndef folder_exceptions(self, scope: AiToolScope) -> List[str]\ndef key_managed_paths(self, scope: AiToolScope) -> List[str]\n```\n\nEach calls `self.scope(scope)` first, which raises `SEAdapterScopeUnsupported` (from `hscaffold.models.ai_adapters.exceptions`) for an undeclared scope, and returns a new `[]` by default. An adapter overrides them, calling `self.scope(scope)` first.\n\n**Overrides, with values at `AiToolScope.PROJECT` and `[]` at `GLOBAL`** where the adapter declares that scope:\n- `hscaffold.adapters.ai.codex.codex_adapter.CodexAdapter`: `tool_folders` → `[\".codex\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`. Its TOML `config.toml` stays a whole managed file.\n- `hscaffold.adapters.ai.gemini.gemini_adapter.GeminiAdapter`: `tool_folders` → `[\".gemini\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[\".gemini/settings.json\"]`.\n- `hscaffold.adapters.ai.cursor.cursor_adapter.CursorAdapter`: `tool_folders` → `[\".cursor\", \".grok\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.\n- `hscaffold.adapters.ai.antigravity.antigravity_adapter.AntigravityAdapter`: `tool_folders` → `[\".agents\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.\n\n**Surfaces at project scope that `files(config, PROJECT)` must cover** (REQ-T13-09 table; status lines and CI files left out, see the assumptions). A folder entry means at least one path under it.\n- **Codex:** `AGENTS.md`; `.codex/agents/` (`.toml`); `.agents/skills/`; `.codex/config.toml` (settings and MCP servers); `.codex/rules/` (`.rules`); `.codex/hooks.json`.\n- **Gemini CLI:** `GEMINI.md`; `.gemini/agents/`; `.gemini/skills/`; `.gemini/commands/` (`.toml`); `.gemini/settings.json` (settings, hooks and MCP servers).\n- **Cursor / Grok Build:**\n  - `AGENTS.md`;\n  - `.cursor/rules/` (`.mdc`), given by the existing template `cursor-rule-hscaffold` that T1.09 delivered (keep its id and add no other template for this file), kind `rule`, file `cursor/rules/hscaffold.mdc`, target `.cursor/rules/hscaffold.mdc`, project scope, repository-only;\n  - `.grok/rules/`; `.cursor/agents/`; `.cursor/skills/`; `.cursor/commands/`; `.grok/skills/`; `.grok/config.toml`; `.cursor/hooks.json`; `.grok/hooks/`; `.cursor/mcp.json`.\n- **Antigravity CLI:** `AGENTS.md`; `.agents/rules/` and `.agents/rules.json`; `.agents/agents/`; `.agents/skills/`; `.agents/hooks.json`; the MCP file under `.agents/` that the adapter targets for its `mcp-config` template.\n\n**A forbidden push is refused** when the template text of the tool's permissions file denies `git push`, or the tool's hooks file runs a command starting with `hscaffold hook guard` on its shell tool:\n- **Codex:** `.codex/rules/hscaffold.rules` forbids `git push`, or `.codex/hooks.json` runs `hscaffold hook guard`.\n- **Gemini CLI:** `tools.exclude` of `.gemini/settings.json` holds `run_shell_command(git push)`.\n- **Cursor:** `.cursor/hooks.json` runs a `hscaffold hook guard` command.\n- **Antigravity CLI:** `.agents/hooks.json` runs a `hscaffold hook guard` command.\n\n**Used, unchanged:**\n- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str).generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`.\n- `Manifest.is_managed(path: str) -> bool`.\n- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path, tool, kind: ManagedFileKind, template, override=None)`.\n- `FileSpec(kind, path, template, template_version, repository_only)`.",
    "wave": 3
  },
  {
    "id": "K19",
    "title": "Declare the Antigravity CLI adapter's folder, exceptions and key-managed files",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K13"
    ],
    "files": [
      "src/hscaffold/adapters/ai/antigravity/antigravity_adapter.py",
      "src/hscaffold/adapters/ai/antigravity/templates/hooks.json"
    ],
    "brief": "Override the three folder methods of the base class in `AntigravityAdapter` with the values pinned below, so that `tests/adapters/ai/antigravity/antigravity_adapter/surfaces/test_antigravity_adapter_surfaces.py` (K07) passes. The existing Antigravity tests and the contract suite must still pass.\n\nAntigravity CLI has no project settings file (only the user's settings), so its permissions stay a reported lack (REQ-T05-07), already given by `lacks()` and `ci_lacks()`. The refusal of a push is the `hscaffold hook guard` command of `templates/hooks.json`; fix that template only if the test shows the refusal missing. Add no other file.\n\nSpecifications:\n- REQ-T13-09: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md\n- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md\n- REQ-T08-04: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md\n- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md\n\nFollow AGENT.md: docstrings, the public banner, a `DEBUG` log, and `match`/`case` on the scope. Do not change the tests.\n\nInterface (the tests and the code meet on it): **Base class** `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter` gains three public methods:\n\n```python\ndef tool_folders(self, scope: AiToolScope) -> List[str]\ndef folder_exceptions(self, scope: AiToolScope) -> List[str]\ndef key_managed_paths(self, scope: AiToolScope) -> List[str]\n```\n\nEach calls `self.scope(scope)` first, which raises `SEAdapterScopeUnsupported` (from `hscaffold.models.ai_adapters.exceptions`) for an undeclared scope, and returns a new `[]` by default. An adapter overrides them, calling `self.scope(scope)` first.\n\n**Overrides, with values at `AiToolScope.PROJECT` and `[]` at `GLOBAL`** where the adapter declares that scope:\n- `hscaffold.adapters.ai.codex.codex_adapter.CodexAdapter`: `tool_folders` → `[\".codex\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`. Its TOML `config.toml` stays a whole managed file.\n- `hscaffold.adapters.ai.gemini.gemini_adapter.GeminiAdapter`: `tool_folders` → `[\".gemini\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[\".gemini/settings.json\"]`.\n- `hscaffold.adapters.ai.cursor.cursor_adapter.CursorAdapter`: `tool_folders` → `[\".cursor\", \".grok\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.\n- `hscaffold.adapters.ai.antigravity.antigravity_adapter.AntigravityAdapter`: `tool_folders` → `[\".agents\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.\n\n**Surfaces at project scope that `files(config, PROJECT)` must cover** (REQ-T13-09 table; status lines and CI files left out, see the assumptions). A folder entry means at least one path under it.\n- **Codex:** `AGENTS.md`; `.codex/agents/` (`.toml`); `.agents/skills/`; `.codex/config.toml` (settings and MCP servers); `.codex/rules/` (`.rules`); `.codex/hooks.json`.\n- **Gemini CLI:** `GEMINI.md`; `.gemini/agents/`; `.gemini/skills/`; `.gemini/commands/` (`.toml`); `.gemini/settings.json` (settings, hooks and MCP servers).\n- **Cursor / Grok Build:**\n  - `AGENTS.md`;\n  - `.cursor/rules/` (`.mdc`), given by the existing template `cursor-rule-hscaffold` that T1.09 delivered (keep its id and add no other template for this file), kind `rule`, file `cursor/rules/hscaffold.mdc`, target `.cursor/rules/hscaffold.mdc`, project scope, repository-only;\n  - `.grok/rules/`; `.cursor/agents/`; `.cursor/skills/`; `.cursor/commands/`; `.grok/skills/`; `.grok/config.toml`; `.cursor/hooks.json`; `.grok/hooks/`; `.cursor/mcp.json`.\n- **Antigravity CLI:** `AGENTS.md`; `.agents/rules/` and `.agents/rules.json`; `.agents/agents/`; `.agents/skills/`; `.agents/hooks.json`; the MCP file under `.agents/` that the adapter targets for its `mcp-config` template.\n\n**A forbidden push is refused** when the template text of the tool's permissions file denies `git push`, or the tool's hooks file runs a command starting with `hscaffold hook guard` on its shell tool:\n- **Codex:** `.codex/rules/hscaffold.rules` forbids `git push`, or `.codex/hooks.json` runs `hscaffold hook guard`.\n- **Gemini CLI:** `tools.exclude` of `.gemini/settings.json` holds `run_shell_command(git push)`.\n- **Cursor:** `.cursor/hooks.json` runs a `hscaffold hook guard` command.\n- **Antigravity CLI:** `.agents/hooks.json` runs a `hscaffold hook guard` command.\n\n**Used, unchanged:**\n- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str).generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`.\n- `Manifest.is_managed(path: str) -> bool`.\n- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path, tool, kind: ManagedFileKind, template, override=None)`.\n- `FileSpec(kind, path, template, template_version, repository_only)`.",
    "done_when": "`uv run pytest tests/adapters/ai/antigravity tests/contracts/ai_adapters -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "**Base class** `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter` gains three public methods:\n\n```python\ndef tool_folders(self, scope: AiToolScope) -> List[str]\ndef folder_exceptions(self, scope: AiToolScope) -> List[str]\ndef key_managed_paths(self, scope: AiToolScope) -> List[str]\n```\n\nEach calls `self.scope(scope)` first, which raises `SEAdapterScopeUnsupported` (from `hscaffold.models.ai_adapters.exceptions`) for an undeclared scope, and returns a new `[]` by default. An adapter overrides them, calling `self.scope(scope)` first.\n\n**Overrides, with values at `AiToolScope.PROJECT` and `[]` at `GLOBAL`** where the adapter declares that scope:\n- `hscaffold.adapters.ai.codex.codex_adapter.CodexAdapter`: `tool_folders` → `[\".codex\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`. Its TOML `config.toml` stays a whole managed file.\n- `hscaffold.adapters.ai.gemini.gemini_adapter.GeminiAdapter`: `tool_folders` → `[\".gemini\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[\".gemini/settings.json\"]`.\n- `hscaffold.adapters.ai.cursor.cursor_adapter.CursorAdapter`: `tool_folders` → `[\".cursor\", \".grok\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.\n- `hscaffold.adapters.ai.antigravity.antigravity_adapter.AntigravityAdapter`: `tool_folders` → `[\".agents\"]`, `folder_exceptions` → `[]`, `key_managed_paths` → `[]`.\n\n**Surfaces at project scope that `files(config, PROJECT)` must cover** (REQ-T13-09 table; status lines and CI files left out, see the assumptions). A folder entry means at least one path under it.\n- **Codex:** `AGENTS.md`; `.codex/agents/` (`.toml`); `.agents/skills/`; `.codex/config.toml` (settings and MCP servers); `.codex/rules/` (`.rules`); `.codex/hooks.json`.\n- **Gemini CLI:** `GEMINI.md`; `.gemini/agents/`; `.gemini/skills/`; `.gemini/commands/` (`.toml`); `.gemini/settings.json` (settings, hooks and MCP servers).\n- **Cursor / Grok Build:**\n  - `AGENTS.md`;\n  - `.cursor/rules/` (`.mdc`), given by the existing template `cursor-rule-hscaffold` that T1.09 delivered (keep its id and add no other template for this file), kind `rule`, file `cursor/rules/hscaffold.mdc`, target `.cursor/rules/hscaffold.mdc`, project scope, repository-only;\n  - `.grok/rules/`; `.cursor/agents/`; `.cursor/skills/`; `.cursor/commands/`; `.grok/skills/`; `.grok/config.toml`; `.cursor/hooks.json`; `.grok/hooks/`; `.cursor/mcp.json`.\n- **Antigravity CLI:** `AGENTS.md`; `.agents/rules/` and `.agents/rules.json`; `.agents/agents/`; `.agents/skills/`; `.agents/hooks.json`; the MCP file under `.agents/` that the adapter targets for its `mcp-config` template.\n\n**A forbidden push is refused** when the template text of the tool's permissions file denies `git push`, or the tool's hooks file runs a command starting with `hscaffold hook guard` on its shell tool:\n- **Codex:** `.codex/rules/hscaffold.rules` forbids `git push`, or `.codex/hooks.json` runs `hscaffold hook guard`.\n- **Gemini CLI:** `tools.exclude` of `.gemini/settings.json` holds `run_shell_command(git push)`.\n- **Cursor:** `.cursor/hooks.json` runs a `hscaffold hook guard` command.\n- **Antigravity CLI:** `.agents/hooks.json` runs a `hscaffold hook guard` command.\n\n**Used, unchanged:**\n- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str).generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`.\n- `Manifest.is_managed(path: str) -> bool`.\n- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path, tool, kind: ManagedFileKind, template, override=None)`.\n- `FileSpec(kind, path, template, template_version, repository_only)`.",
    "wave": 3
  },
  {
    "id": "K15",
    "title": "Implement the Claude Code settings, CI settings, MCP file, folder declarations and settings check",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K10",
      "K11",
      "K12",
      "K13"
    ],
    "files": [
      "src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py",
      "src/hscaffold/adapters/ai/claude_code/templates/settings.json",
      "src/hscaffold/adapters/ai/claude_code/templates/ci/settings.json",
      "src/hscaffold/adapters/ai/claude_code/templates/mcp.json"
    ],
    "brief": "Make the Claude Code adapter give the harness's full part of `.claude/settings.json`: hooks, the allow and deny lists, the environment with the shell time limit and the worktree base, and the status line (REQ-T13-03). It also writes:\n- the CI settings `.claude/ci/settings.json`, with the `guard-role` hook and the CI deny list (REQ-T13-05);\n- `.mcp.json` (REQ-T13-09).\n\nThe adapter also declares:\n- its folder `.claude`, its exceptions `settings.local.json` and `worktrees/`, and its key-managed files (REQ-T13-04, REQ-T13-08);\n- the pure settings check `settings_problems` (REQ-T13-07).\n\nThe tests of K06 must pass: `tests/adapters/ai/claude_code/claude_code_adapter/settings/` and the updated `test_claude_code_adapter_files.py` and `test_claude_code_adapter_scopes.py`. So must the existing Claude Code tests and the contract suite. Do not change the tests.\n\nSpecifications:\n- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md\n- REQ-T13-04: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md\n- REQ-T13-05: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md\n- REQ-T13-07: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-07-settings-and-hooks-are-checked.md\n- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md\n- REQ-T13-09: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md\n- REQ-T08-04: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md\n- BR-F3-05: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md\n- D35: docs/specs/06-decisions/technical/d35-ai-tool-settings-and-hooks-are-managed-files.md\n\nRules:\n- **The adapter still never opens a file**: `settings_problems` works on the dict it is given.\n- Write each new constant under `Attributes:`.\n- Use `match`/`case` where it branches on `AiToolScope`.\n- Nothing is hard-coded but the class constants, which mirror the templates.\n- The CI deny list holds the twelve commands REQ-T13-05 names: merging a pull request, merging a branch, marking a pull request ready, moving a board card, deleting a label, starting a workflow, creating a release, and applying or destroying with Kubernetes, Helm or Terraform. As the interface notes, apply with Kubernetes is `kubectl apply`, destroy is `kubectl delete`, Helm's are `helm upgrade` and `helm uninstall`, and Terraform's `terraform apply` and `terraform destroy`. That gives thirteen strings for twelve actions, because two pull-request merge forms are counted apart. **Keep exactly the tuple `CI_DENY` and the template equal, and record in your hand-off which count you kept.**\n\nInterface (the tests and the code meet on it): **Used from the managed layer (written by other tasks of this ticket):**\n- `hscaffold.managed.settings.settings_file.SettingsFile()`, with:\n  - `read(path: Path) -> Dict[str, JsonValue]` ({} when absent);\n  - `upgrade(path: Path, harness: Dict[str, JsonValue]) -> bool` (merges key by key, writes only on change, True when written);\n  - `uninstall(path: Path, harness: Dict[str, JsonValue]) -> bool` (removes the harness keys, deletes an emptied file);\n  - `digest(harness) -> str`;\n  - `to_text(data) -> str`;\n  - `key_report(root: Path, path: str, harness) -> DriftReport`: one `DRIFTED` `DriftFinding` per missing or changed harness key, whose detail is the key name, e.g. `permissions.deny[\"Bash(git push:*)\"]`; one `MISSING` for an absent file; one `UNREADABLE` for an unparsable file.\n- `hscaffold.managed.git_ignores.git_ignore_file.GitIgnoreFile()`, with `lists(root: Path, entry: str) -> bool` and `ensure(root: Path, entries: Sequence[str]) -> bool`.\n- `hscaffold.managed.tool_folders.tool_folder.ToolFolder(root: Path, folders: Sequence[str], managed: Iterable[str], exceptions: Sequence[str])`, with `unmanaged() -> List[str]` and `report() -> DriftReport`. Its findings are `DRIFTED`, with detail `ToolFolder.UNMANAGED_DETAIL == \"neither managed nor an exception\"`.\n- Existing: `hscaffold.managed.generations.generation.Generation(scope_root, scope, engine_version).generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`; `hscaffold.managed.templates.template_renderer.TemplateRenderer(templates).render(template_id, config) -> RenderedFile`; `hscaffold.managed.digests.digest.ContentDigest().of_file(path)`; `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path, tool, kind, template, override)`.\n\n**Base class** `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter` gains `tool_folders(scope: AiToolScope) -> List[str]`, `folder_exceptions(scope: AiToolScope) -> List[str]` and `key_managed_paths(scope: AiToolScope) -> List[str]`. Each calls `self.scope(scope)` first, so it raises `SEAdapterScopeUnsupported` for an undeclared scope, and returns [] by default.\n\n**Class** `hscaffold.adapters.ai.claude_code.claude_code_adapter.ClaudeCodeAdapter(AiToolAdapter)` (file `src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py`).\n\nNew or changed class constants:\n- `PROJECT_KINDS` now also holds `FileKind.CI`.\n- `CI_SETTINGS_PATH: ClassVar[str] = \".claude/ci/settings.json\"`.\n- `MCP_PATH: ClassVar[str] = \".mcp.json\"`.\n- `LOCAL_SETTINGS_PATH: ClassVar[str] = \".claude/settings.local.json\"`.\n- `WORKTREES_FOLDER: ClassVar[str] = \".claude/worktrees/\"`.\n- `READ_ONLY_ALLOW: ClassVar[Tuple[str, ...]] = (\"Bash(hscaffold doctor)\",)`.\n- `WIDE_ALLOW_PATTERNS: ClassVar[Tuple[str, ...]]`: the allow entries refused as wider than the read-only list. They are `Bash`, `Bash(*)` and any entry starting with `Bash(git commit`, `Bash(git merge`, `Bash(git rebase`, `Bash(git stash`, `Bash(git reset`, `Bash(git push`, `Bash(gh pr merge`, `Bash(git:` or `Bash(gh:`.\n\nNew public methods:\n- `tool_folders(scope)`: `[\".claude\"]` at `PROJECT`, `[]` at `GLOBAL`.\n- `folder_exceptions(scope)`: `[\".claude/settings.local.json\", \".claude/worktrees/\"]` at `PROJECT`, `[]` at `GLOBAL`.\n- `key_managed_paths(scope)`: `[\".claude/settings.json\", \".mcp.json\"]` at `PROJECT`, `[]` at `GLOBAL`.\n- `settings_problems(self, settings: Dict[str, JsonValue]) -> List[str]`: pure, never opens a file, returns the problems sorted:\n  - `allow entry wider than the read-only list: <entry>` for each entry of `permissions.allow` that matches `WIDE_ALLOW_PATTERNS`;\n  - `hook command not in the catalogue: <command>` for each hook command starting with `HOOK_COMMAND_PREFIX` (`hscaffold hook `) whose name is neither a key of `HOOK_EVENTS` nor `guard-role`.\n\n  The team's own hooks (commands not starting with the prefix) and allow entries that are not wide are no problem.\n\n`files(config, AiToolScope.PROJECT)` also lists, after the existing files:\n- `FileSpec(kind=FileKind.CI, path=\".claude/ci/settings.json\", template=\"claude-code/ci-settings\", template_version=\"1\", repository_only=True)`;\n- `FileSpec(kind=FileKind.PERMISSIONS, path=\".mcp.json\", template=\"claude-code/mcp\", template_version=\"1\", repository_only=True)`.\n\n`templates()` also gives `claude-code/ci-settings` (file `templates/ci/settings.json`) and `claude-code/mcp` (file `templates/mcp.json`).\n\n**Template `claude-code/settings`** (`templates/settings.json`), a JSON object:\n- `permissions.allow`: `[\"Bash(hscaffold doctor)\"]`.\n- `permissions.deny`: `[\"Bash(git commit:*)\", \"Bash(git merge:*)\", \"Bash(git rebase:*)\", \"Bash(git stash:*)\", \"Bash(git reset:*)\", \"Bash(git push:*)\"]`.\n- `hooks`: the existing five hooks, unchanged (`PreToolUse` Bash → `hscaffold hook guard-git`, `PreToolUse` `Write|Edit` → `hscaffold hook guard-ownership`, `PostToolUse` `Write|Edit` → `hscaffold hook format-edited`, `SubagentStop` → `hscaffold hook check-touched`, `SessionStart` → `hscaffold hook sync-branches`).\n- `env`: `{\"BASH_DEFAULT_TIMEOUT_MS\": \"7200000\", \"BASH_MAX_TIMEOUT_MS\": \"7200000\", \"HSCAFFOLD_WORKTREE_BASE\": \".claude/worktrees\"}`.\n- `statusLine`: `{\"type\": \"command\", \"command\": \"hscaffold status-line\"}`.\n\n**Template `claude-code/ci-settings`** (`templates/ci/settings.json`):\n- `hooks.PreToolUse`: `[{\"matcher\": \"*\", \"hooks\": [{\"type\": \"command\", \"command\": \"hscaffold hook guard-role\"}]}]`.\n- `permissions.deny`, exactly these twelve: `Bash(gh pr merge:*)`, `Bash(git merge:*)`, `Bash(gh pr ready:*)`, `Bash(gh project item-edit:*)`, `Bash(gh label delete:*)`, `Bash(gh workflow run:*)`, `Bash(gh release create:*)`, `Bash(kubectl apply:*)`, `Bash(kubectl delete:*)`, `Bash(helm upgrade:*)`, `Bash(helm uninstall:*)`, `Bash(terraform apply:*)`, `Bash(terraform destroy:*)`.\n\n  That list counts 13 entries. **The implementer keeps the twelve that REQ-T13-05 lists, merging a pull request and merging a branch counted once each, so the test asserts the exact tuple of the class constant `CI_DENY: ClassVar[Tuple[str, ...]]`, which equals `permissions.deny` of the CI template.**\n\n**Template `claude-code/mcp`** (`templates/mcp.json`): `{\"mcpServers\": {}}`.",
    "done_when": "`uv run pytest tests/adapters/ai/claude_code tests/adapters/ai tests/contracts/ai_adapters tests/managed -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "**Used from the managed layer (written by other tasks of this ticket):**\n- `hscaffold.managed.settings.settings_file.SettingsFile()`, with:\n  - `read(path: Path) -> Dict[str, JsonValue]` ({} when absent);\n  - `upgrade(path: Path, harness: Dict[str, JsonValue]) -> bool` (merges key by key, writes only on change, True when written);\n  - `uninstall(path: Path, harness: Dict[str, JsonValue]) -> bool` (removes the harness keys, deletes an emptied file);\n  - `digest(harness) -> str`;\n  - `to_text(data) -> str`;\n  - `key_report(root: Path, path: str, harness) -> DriftReport`: one `DRIFTED` `DriftFinding` per missing or changed harness key, whose detail is the key name, e.g. `permissions.deny[\"Bash(git push:*)\"]`; one `MISSING` for an absent file; one `UNREADABLE` for an unparsable file.\n- `hscaffold.managed.git_ignores.git_ignore_file.GitIgnoreFile()`, with `lists(root: Path, entry: str) -> bool` and `ensure(root: Path, entries: Sequence[str]) -> bool`.\n- `hscaffold.managed.tool_folders.tool_folder.ToolFolder(root: Path, folders: Sequence[str], managed: Iterable[str], exceptions: Sequence[str])`, with `unmanaged() -> List[str]` and `report() -> DriftReport`. Its findings are `DRIFTED`, with detail `ToolFolder.UNMANAGED_DETAIL == \"neither managed nor an exception\"`.\n- Existing: `hscaffold.managed.generations.generation.Generation(scope_root, scope, engine_version).generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`; `hscaffold.managed.templates.template_renderer.TemplateRenderer(templates).render(template_id, config) -> RenderedFile`; `hscaffold.managed.digests.digest.ContentDigest().of_file(path)`; `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path, tool, kind, template, override)`.\n\n**Base class** `hscaffold.adapters.ai.ai_tool_adapter.AiToolAdapter` gains `tool_folders(scope: AiToolScope) -> List[str]`, `folder_exceptions(scope: AiToolScope) -> List[str]` and `key_managed_paths(scope: AiToolScope) -> List[str]`. Each calls `self.scope(scope)` first, so it raises `SEAdapterScopeUnsupported` for an undeclared scope, and returns [] by default.\n\n**Class** `hscaffold.adapters.ai.claude_code.claude_code_adapter.ClaudeCodeAdapter(AiToolAdapter)` (file `src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py`).\n\nNew or changed class constants:\n- `PROJECT_KINDS` now also holds `FileKind.CI`.\n- `CI_SETTINGS_PATH: ClassVar[str] = \".claude/ci/settings.json\"`.\n- `MCP_PATH: ClassVar[str] = \".mcp.json\"`.\n- `LOCAL_SETTINGS_PATH: ClassVar[str] = \".claude/settings.local.json\"`.\n- `WORKTREES_FOLDER: ClassVar[str] = \".claude/worktrees/\"`.\n- `READ_ONLY_ALLOW: ClassVar[Tuple[str, ...]] = (\"Bash(hscaffold doctor)\",)`.\n- `WIDE_ALLOW_PATTERNS: ClassVar[Tuple[str, ...]]`: the allow entries refused as wider than the read-only list. They are `Bash`, `Bash(*)` and any entry starting with `Bash(git commit`, `Bash(git merge`, `Bash(git rebase`, `Bash(git stash`, `Bash(git reset`, `Bash(git push`, `Bash(gh pr merge`, `Bash(git:` or `Bash(gh:`.\n\nNew public methods:\n- `tool_folders(scope)`: `[\".claude\"]` at `PROJECT`, `[]` at `GLOBAL`.\n- `folder_exceptions(scope)`: `[\".claude/settings.local.json\", \".claude/worktrees/\"]` at `PROJECT`, `[]` at `GLOBAL`.\n- `key_managed_paths(scope)`: `[\".claude/settings.json\", \".mcp.json\"]` at `PROJECT`, `[]` at `GLOBAL`.\n- `settings_problems(self, settings: Dict[str, JsonValue]) -> List[str]`: pure, never opens a file, returns the problems sorted:\n  - `allow entry wider than the read-only list: <entry>` for each entry of `permissions.allow` that matches `WIDE_ALLOW_PATTERNS`;\n  - `hook command not in the catalogue: <command>` for each hook command starting with `HOOK_COMMAND_PREFIX` (`hscaffold hook `) whose name is neither a key of `HOOK_EVENTS` nor `guard-role`.\n\n  The team's own hooks (commands not starting with the prefix) and allow entries that are not wide are no problem.\n\n`files(config, AiToolScope.PROJECT)` also lists, after the existing files:\n- `FileSpec(kind=FileKind.CI, path=\".claude/ci/settings.json\", template=\"claude-code/ci-settings\", template_version=\"1\", repository_only=True)`;\n- `FileSpec(kind=FileKind.PERMISSIONS, path=\".mcp.json\", template=\"claude-code/mcp\", template_version=\"1\", repository_only=True)`.\n\n`templates()` also gives `claude-code/ci-settings` (file `templates/ci/settings.json`) and `claude-code/mcp` (file `templates/mcp.json`).\n\n**Template `claude-code/settings`** (`templates/settings.json`), a JSON object:\n- `permissions.allow`: `[\"Bash(hscaffold doctor)\"]`.\n- `permissions.deny`: `[\"Bash(git commit:*)\", \"Bash(git merge:*)\", \"Bash(git rebase:*)\", \"Bash(git stash:*)\", \"Bash(git reset:*)\", \"Bash(git push:*)\"]`.\n- `hooks`: the existing five hooks, unchanged (`PreToolUse` Bash → `hscaffold hook guard-git`, `PreToolUse` `Write|Edit` → `hscaffold hook guard-ownership`, `PostToolUse` `Write|Edit` → `hscaffold hook format-edited`, `SubagentStop` → `hscaffold hook check-touched`, `SessionStart` → `hscaffold hook sync-branches`).\n- `env`: `{\"BASH_DEFAULT_TIMEOUT_MS\": \"7200000\", \"BASH_MAX_TIMEOUT_MS\": \"7200000\", \"HSCAFFOLD_WORKTREE_BASE\": \".claude/worktrees\"}`.\n- `statusLine`: `{\"type\": \"command\", \"command\": \"hscaffold status-line\"}`.\n\n**Template `claude-code/ci-settings`** (`templates/ci/settings.json`):\n- `hooks.PreToolUse`: `[{\"matcher\": \"*\", \"hooks\": [{\"type\": \"command\", \"command\": \"hscaffold hook guard-role\"}]}]`.\n- `permissions.deny`, exactly these twelve: `Bash(gh pr merge:*)`, `Bash(git merge:*)`, `Bash(gh pr ready:*)`, `Bash(gh project item-edit:*)`, `Bash(gh label delete:*)`, `Bash(gh workflow run:*)`, `Bash(gh release create:*)`, `Bash(kubectl apply:*)`, `Bash(kubectl delete:*)`, `Bash(helm upgrade:*)`, `Bash(helm uninstall:*)`, `Bash(terraform apply:*)`, `Bash(terraform destroy:*)`.\n\n  That list counts 13 entries. **The implementer keeps the twelve that REQ-T13-05 lists, merging a pull request and merging a branch counted once each, so the test asserts the exact tuple of the class constant `CI_DENY: ClassVar[Tuple[str, ...]]`, which equals `permissions.deny` of the CI template.**\n\n**Template `claude-code/mcp`** (`templates/mcp.json`): `{\"mcpServers\": {}}`.",
    "wave": 4
  },
  {
    "id": "K20",
    "title": "Update the README of src/hscaffold/managed/",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K10",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/managed/README.md",
      "src/hscaffold/managed/.graphify/graph.svg",
      "src/hscaffold/managed/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update `src/hscaffold/managed/README.md` for what T1.11 adds to the folder, keeping the shape of the `readme` skill (`.claude/skills/readme/`), and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/managed` (TKT-29). T1.11 adds:\n- `settings/` with `SettingsFile`, which reads, upgrades key by key, uninstalls, hashes the harness part and reports the drifted keys;\n- `settings/merges/` with `SettingsMerge`;\n- `git_ignores/` with `GitIgnoreFile`;\n- `tool_folders/` with `ToolFolder`;\n- the `SESettingsFileError` family in `exceptions/`.\n\nUpdate these sections:\n- the Status note;\n- the Overview table, and the table of specifications delivered (REQ-T13-03, REQ-T13-04, REQ-T13-07, REQ-T13-08), linked as relative paths;\n- Business logic: the team's keys survive every upgrade, a second upgrade writes nothing, a removed harness key is named by the drift report, local settings are never written and are listed in `.gitignore`, a planted file is named, and uninstall keeps the team's keys;\n- How it works, with a Mermaid diagram of the key-by-key upgrade and the folder check;\n- Errors, Structure, Code graph prose and Testing.\n\nWrite the facts of the code as it is: read the new classes. Use plain British English and no em dash.\n\nSpecifications:\n- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md\n- REQ-T13-04: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md\n- REQ-T13-07: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-07-settings-and-hooks-are-checked.md\n- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md\n- D35: docs/specs/06-decisions/technical/d35-ai-tool-settings-and-hooks-are-managed-files.md\n- T13: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/README.md\n\n`src/hscaffold/README.md` is a container README and belongs to no task: leave it.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/managed` prints nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K22",
    "title": "Update the READMEs of the codex, gemini, cursor and antigravity adapters",
    "agent": "doc-writer",
    "depends_on": [
      "K14",
      "K16",
      "K17",
      "K18",
      "K19"
    ],
    "files": [
      "src/hscaffold/adapters/ai/codex/README.md",
      "src/hscaffold/adapters/ai/codex/.graphify/graph.svg",
      "src/hscaffold/adapters/ai/codex/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/adapters/ai/gemini/README.md",
      "src/hscaffold/adapters/ai/gemini/.graphify/graph.svg",
      "src/hscaffold/adapters/ai/gemini/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/adapters/ai/cursor/README.md",
      "src/hscaffold/adapters/ai/cursor/.graphify/graph.svg",
      "src/hscaffold/adapters/ai/cursor/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/adapters/ai/antigravity/README.md",
      "src/hscaffold/adapters/ai/antigravity/.graphify/graph.svg",
      "src/hscaffold/adapters/ai/antigravity/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update the READMEs of `src/hscaffold/adapters/ai/codex/`, `gemini/`, `cursor/` and `antigravity/` in the shape of the `readme` skill (`.claude/skills/readme/`), and redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>` (TKT-29).\n\nFor each adapter, document:\n- the folders it owns (`tool_folders`), its exceptions and its key-managed settings files: `.gemini/settings.json` for Gemini CLI, and none for the others, whose settings stay whole managed files;\n- which surface of the REQ-T13-09 table it writes, and how a forbidden push is refused;\n- for Cursor, the editor rules file `.cursor/rules/hscaffold.mdc` (template `cursor-rule-hscaffold`);\n- the registration under the `hscaffold.ai_tools` entry point (`codex`, `gemini`, `cursor`, `antigravity`), from I-T01-03.\n\nRead the code for the facts. Use relative links and plain British English with no em dash.\n\nSpecifications:\n- REQ-T13-09: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md\n- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md\n- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md\n- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md\n- I-T01-03: docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder <folder>` prints nothing for each of `src/hscaffold/adapters/ai/codex`, `src/hscaffold/adapters/ai/gemini`, `src/hscaffold/adapters/ai/cursor` and `src/hscaffold/adapters/ai/antigravity`.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K21",
    "title": "Update the READMEs of src/hscaffold/adapters/ai/ and claude_code/",
    "agent": "doc-writer",
    "depends_on": [
      "K13",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/adapters/ai/README.md",
      "src/hscaffold/adapters/ai/.graphify/graph.svg",
      "src/hscaffold/adapters/ai/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/adapters/ai/claude_code/README.md",
      "src/hscaffold/adapters/ai/claude_code/.graphify/graph.svg",
      "src/hscaffold/adapters/ai/claude_code/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update two READMEs in the shape of the `readme` skill (`.claude/skills/readme/`), and redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>` (TKT-29).\n\n**`src/hscaffold/adapters/ai/README.md`:**\n- In the Status note, name the Gemini CLI adapter ([`gemini/`](gemini/README.md)) and the Cursor adapter ([`cursor/`](cursor/README.md)) as delivered by T1.08 and T1.09, in place of \"placeholders\". Acceptance criterion 7 of the ticket asks for this, moved from T1.08, T1.09 and T1.12 by the owner on 2026-12-06.\n- Say that `gemini`, `cursor` and `antigravity` are registered under the `hscaffold.ai_tools` entry point beside `claude-code` and `codex` (I-T01-03).\n- Document the three new methods of `AiToolAdapter`: `tool_folders`, `folder_exceptions` and `key_managed_paths`.\n\n**`src/hscaffold/adapters/ai/claude_code/README.md`:** document:\n- the full `settings.json` part (allow, deny, hooks, env with the shell time limit and the worktree base, status line);\n- `.claude/ci/settings.json`, with `guard-role` and the CI deny list;\n- `.mcp.json`;\n- the folder `.claude` with its exceptions `settings.local.json` and `worktrees/`;\n- the key-managed files;\n- `settings_problems`.\n\nRead the code for the facts. Use relative links and plain British English with no em dash.\n\nSpecifications:\n- I-T01-03: docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md\n- I-T05-01: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md\n- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md\n- REQ-T13-04: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md\n- REQ-T13-05: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md\n- REQ-T13-07: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-07-settings-and-hooks-are-checked.md\n- REQ-T13-08: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md\n- REQ-T13-09: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md\n\n`src/hscaffold/adapters/README.md` and `src/hscaffold/README.md` are container READMEs and belong to no task: leave them.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/adapters/ai` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/adapters/ai/claude_code` print nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K23",
    "title": "Tests and descriptions of DriftReport's one-state-per-path rule",
    "agent": "implementer",
    "depends_on": [
      "K10"
    ],
    "files": [
      "tests/models/managed/drift/reports/test_drift_report.py",
      "src/hscaffold/models/managed/drift/reports/drift_report.py",
      "src/hscaffold/models/managed/drift/findings/drift_finding.py",
      "src/hscaffold/models/managed/README.md",
      "src/hscaffold/models/managed/.graphify/graph.svg",
      "src/hscaffold/models/managed/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Bring the drift models' tests and documents in line with the rule K10 gave `DriftReport` (owner, 2026-12-06). K10 let one settings file carry one drifted finding per key (REQ-T13-03), so `DriftReport` now accepts several findings of one path when they share one state and have distinct details. Change no behaviour: the code of `validate_findings` stays as it is.\n\nSpecifications:\n- REQ-T13-03: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md\n- BR-F3-03: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md\n\n1. In `tests/models/managed/drift/reports/test_drift_report.py`, class `TestDriftReport`, add tests named as sentences (use `pytest.mark.parametrize` for cases of one behaviour):\n   - two drifted findings of one path with distinct details are accepted, and both come back;\n   - two findings of one path with the same detail (both `None`, or both the same string) raise `SEDriftReportInvalidFindings`;\n   - two findings of one path with different states still raise `SEDriftReportInvalidFindings` (keep the existing case);\n   - findings of several paths, some with several keys, come back sorted by path.\n   Keep the six model tests and every existing test passing.\n2. In `src/hscaffold/models/managed/drift/reports/drift_report.py`, change only the `findings` Field description and the class docstring's `Attributes:` line so they state the rule: one state per path, no repeated detail, sorted by path. Remove \"one per path\".\n3. In `src/hscaffold/models/managed/drift/findings/drift_finding.py`, change only the `detail` Field description and its `Attributes:` line: the system's reason for an unreadable file, or the name of one drifted key of a settings file.\n4. In `src/hscaffold/models/managed/README.md`, update the `findings` row of the `DriftReport` table (it says \"with distinct paths\") and the `detail` row of the `DriftFinding` table to the same rules. Change nothing else in that README, then redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models/managed`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.models.managed.drift.reports.drift_report`, unchanged in behaviour: `DriftReport.findings` accepts a list or tuple of `DriftFinding` (or their dictionaries) where every finding of one path has the same `state`, and no two findings share both `path` and `detail`; otherwise it raises `SEDriftReportInvalidFindings`. The findings come back sorted by path. `DriftFinding.detail` is `None` or a non-empty string: the system's reason for an unreadable file, or, for a drifted settings file, the name of one drifted key (`permissions.deny[\"Bash(git push:*)\"]`), as `SettingsFile.key_report` writes it.",
    "done_when": "`uv run pytest tests/models/managed/drift -n 2` passes with the new tests, `uv run pytest tests/conventions -n 2` passes, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/models/managed` prints nothing, and neither `drift_report.py` nor `drift_finding.py` says \"one per path\" or \"distinct paths\".",
    "interface": "Module `hscaffold.models.managed.drift.reports.drift_report`, unchanged in behaviour: `DriftReport.findings` accepts a list or tuple of `DriftFinding` (or their dictionaries) where every finding of one path has the same `state`, and no two findings share both `path` and `detail`; otherwise it raises `SEDriftReportInvalidFindings`. The findings come back sorted by path. `DriftFinding.detail` is `None` or a non-empty string: the system's reason for an unreadable file, or, for a drifted settings file, the name of one drifted key (`permissions.deny[\"Bash(git push:*)\"]`), as `SettingsFile.key_report` writes it.",
    "wave": 4
  }
]
```

</details>
