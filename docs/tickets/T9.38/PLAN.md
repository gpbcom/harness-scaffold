# 🎫 T9.38: Team-owned files and name clashes at adoption

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T07-10](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md)
- [📏 BR-F2-08](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md)
- [📏 BR-F2-07](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md)
- [📝 UC-F2-07: Install the harness on the adopted project](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md)
- [📝 UC-F3-01: Upgrade the engine and the managed files](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md)
- [📝 UC-F3-02: Customise a managed file through an override](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md)
- [📝 UC-F3-04: Check for hand-edited managed files](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md)
- [📝 UC-F3-06: Uninstall the harness from a scope](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md)
- [📏 BR-F3-06: Uninstall removes only the files of the manifest](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md)
- [📏 BR-F2-01: Adoption changes no existing file without a backup and a confirmation](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md)
- [🗃️ E-F3-01: Manifest of managed files](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)
- [🗃️ E-F3-02: Override](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md)
- [🗃️ E-F2-03: Adoption report](../../specs/02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md)
- [📌 REQ-T08-06: Skills and hooks scanned before they are written](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md)
- [📌 REQ-T13-04: Personal settings are never written into the project](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md)
- [📌 REQ-T13-08: The whole AI tool folder is set up by the engine](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md)
- [📜 D61: Extensible at every level](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)
- [🔌 I-T07-01: Template and override layout](../../specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md)
- [Architecture: managed files](../../technical/architecture.md#managed-files-and-the-orchestrator)
- [🖥️ S-F2-03: Adoption report](../../specs/02-functional/f02-project-adoption/screens/s-f2-03-adoption-report.md)
- [🖥️ S-F3-01: Upgrade preview](../../specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
- [📏 BR-F7-02](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)
<!-- /ticket:specs -->

## 📑 Summary

T9.38 adds team-owned files: a third kind of manifest entry, `owner: team` with `tool: team` and `template: none`. The engine never writes, removes or reports these files as drift, and it scans them again when they change. The ticket also adds `hscaffold own add` and `own remove`, has adoption mark the team's own files team-owned, and asks the person what to do about a name clash (rename to a `-team` name, keep as an override, or replace).

The plan has 33 tasks, built bottom-up through the layers:
- **Wave 1 (11 tasks):** eleven test-writer tasks, one per behaviour. The two new catalogue sections in conf/app.yaml (`team-file-kinds` and `adoption.rename-suffix`) follow in wave 2, after the tests that read them.
- **Models:** the owner enum, the manifest entry and the manifest; the new KEPT change kind and `ChangePreview.kept`; the NameClash model and the report's `clashes` and `team-owned` fields.
- **Engine:**
  - ManifestFile writes no `owner` key for engine entries, so old manifests stay byte-identical.
  - Generation never writes a team-owned path.
  - OverrideFolder refuses an override of a team-owned file.
  - ToolFolder's fix names both ways out (`hscaffold own add <path>` or the overrides folder).
  - A new OwnedFileReview scans changed team files again and records their new hash once the findings are answered.
- **Module `lifecycle/own`:** errors, OwnedEntry (path checks and kind), ToolFolderSet, NameClashResolver, OwnFlow, and the Typer group `hscaffold own add|remove`.
- **Lifecycle flows:** upgrade (diff, preview, flow), uninstall, doctor, and the byte budget each changed only as their criteria need.
- **Adoption:** finding the team files, offering to remove a rule file whose rules were all adopted, writing team entries in InstallWrite, the report file and view, then the AdoptionInstall orchestration and the end-to-end test: a sample adopted, upgraded twice and uninstalled.
- **Three doc-writer tasks** update the READMEs of every folder whose code changes.

Test folders already at the five-file limit get sub-folders: `install/install`, `upgrade/upgrade`, `uninstall` and `doctor`. No other ticket holds any of these files. No `.graphify/` folder or importers map is touched, and no front end, so no Playwright task is needed. The upgrade, uninstall, doctor, budget, generation and lifecycle-model files fall outside the roadmap's paths for this ticket; they are listed in the assumptions for the person's approval, as TICKET.md asks.

## 🧐 Assumptions

- [📌 REQ-T07-10](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md), [📏 BR-F2-07](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md) and [📏 BR-F2-08](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md) are proposed, waiting for the owner's confirmation of their "(Proposed)" items (`owner: team`, `own add`, `own remove`, the `-team` suffix, `adoption.rename-suffix`): they are built as written.
- The roadmap's paths name no upgrade, uninstall or doctor module, although the criteria on the upgrade preview, the upgrade's clash question and the findings asked by `upgrade` and `doctor` need them: the ticket changes only what those criteria need there, and the plan lists each such file for the person's approval.
- The roadmap's paths name no configuration model for `adoption.rename-suffix`: the key is added where the adoption settings are, with `-team` as its default.
- The byte budget of criterion 14 is in [📌 REQ-T07-10](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md), while the roadmap gives the session byte budget of the chosen tools to T9.42, which runs in the same sprint: this ticket only makes team-owned files that a tool loads at every start count in the existing check, and changes nothing else of the budget.
- No use case describes `hscaffold own add` or `own remove`: they are built from [📌 REQ-T07-10](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md) alone, and criteria 4 and 5 are tied to the drift check use case.
- REQ-T07-10, BR-F2-07 and BR-F2-08 are proposed, waiting for the owner's confirmation of their "(Proposed)" items (`owner: team`, `own add`, `own remove`, the `-team` suffix, `adoption.rename-suffix`): they are built as written.
- The roadmap's paths name no upgrade, uninstall or doctor module, although the criteria on the upgrade preview, the upgrade's clash question and the findings asked by `upgrade` and `doctor` need them: the ticket changes only what those criteria need there, and the plan lists each such file for the person's approval.
- The roadmap's paths name no configuration model for `adoption.rename-suffix`: the key is added where the adoption settings are, with `-team` as its default.
- The byte budget of criterion 14 is in REQ-T07-10, while the roadmap gives the session byte budget of the chosen tools to T9.42, which runs in the same sprint: this ticket only makes team-owned files that a tool loads at every start count in the existing check, and changes nothing else of the budget.
- No use case describes `hscaffold own add` or `own remove`: they are built from REQ-T07-10 alone, and criteria 4 and 5 are tied to the drift check use case.
- The manifest writes no `owner` key for an engine entry and `"owner": "team"` for a team-owned one, and `manifest-version` stays 1. A manifest written before this ticket is therefore read and saved byte for byte as it was (REQ-T07-10 criterion 9, D47, 0 files changed by a second run).
- A team-owned file's `kind` (E-F3-01 requires one) is taken from the first folder below the tool folder, through a new `team-file-kinds` section of src/hscaffold/conf/app.yaml: agents, commands, hooks, rules and skills map to their kind, and anything else is `skeleton`. No specification gives this mapping.
- `adoption.rename-suffix` (Proposed, BR-F2-07) is a new `adoption` section of src/hscaffold/conf/app.yaml with `-team` as its value. harness.yaml gets no new key until the owner confirms the Proposed items.
- A name clash is only a rendered file inside a chosen tool's folder (the adapter's TOOL_FOLDERS) whose existing bytes differ and that is no engine entry. Files outside those folders, such as CLAUDE.md, keep today's replace-after-backup of UC-F2-07. Key-managed settings files are rendered as today; their key-by-key merge is T9.39's.
- A rename gives the entity folder the suffix when the file sits in one (`.claude/skills/board/SKILL.md` -> `board-team/`, the whole folder moved). Otherwise the file stem takes it (`planner.md` -> `planner-team.md`). `-2`, `-3`... is added while the name is taken. The hidden command named for an override is the entity name of a skill or command file.
- A changed team-owned file whose scan has no finding gets its new hash recorded when `hscaffold upgrade` or `hscaffold doctor` (not `diagnose()`, not a dry run) next runs. A changed file with findings asks one confirmation per file, "Keep <path> team-owned with its new content?", defaulting to No. Yes records the hash, No asks again next time, and no terminal lists the findings as warnings and records nothing.
- The doctor reports a changed team file's findings as WARN in its Drift section, so the check never fails on them. An unlisted file of a tool folder is a FAIL whose fix names `hscaffold own add <path>` and `.hscaffold/overrides/`, also with drift_only. An override of a team-owned file is a FAIL.
- `hscaffold own add` and `own remove` act at project scope only and take no `--yes` option. Without a terminal they write nothing and exit with failure (D49). A path outside every chosen tool's folder is refused, since REQ-T07-10 defines a team-owned file as one of an AI tool's folder. A missing manifest is refused as "not installed".
- Uninstall deletes the manifest when no engine entry is left, and the team-owned files stay on disk. A team-owned file is shown as kept and never counts towards the uninstall's failure exit code.
- At upgrade, a team-owned file that is byte for byte the new render stays team-owned and is shown unchanged. Only a different file is asked about as a clash. With no terminal and no `--yes`, nothing is written for those paths, as for the rest of the upgrade.
- Generation itself refuses to write a team-owned path (logged at WARNING), as a safety net behind the upgrade and adoption checks.
- At adoption, the team files go through SafetyScan.review. A file the person chooses to leave out is kept on disk but not listed team-owned, so the drift check then names it. The retirement of a rule file whose rules were all adopted is a confirmation defaulting to keep, and `--yes` keeps it.
- Files outside the roadmap's paths for T9.38, listed here for the person's approval as TICKET.md asks:
- src/hscaffold/engine/managed/generation/generation.py
- src/hscaffold/model/module/lifecycle/change/enums.py
- src/hscaffold/model/module/lifecycle/preview/preview.py
- src/hscaffold/model/module/lifecycle/own/clash/
- src/hscaffold/model/module/adoption/report/report.py and its exceptions
- src/hscaffold/module/lifecycle/upgrade/diff/diff.py, preview/preview.py and upgrade.py
- src/hscaffold/module/lifecycle/uninstall/uninstall.py
- src/hscaffold/module/lifecycle/doctor/doctor.py
- src/hscaffold/module/rule/budget/budget.py
- src/hscaffold/command/hscaffold.py
- src/hscaffold/conf/app.yaml
- their tests and READMEs
- The shared name-clash logic sits in src/hscaffold/module/lifecycle/own/clash/ (inside the roadmap's `module/lifecycle/own/`), so that both the upgrade and the adoption use it. The `module` layer may import another module package.
- Test folders already at the five-file limit get sub-folders, and no file is moved: tests/module/adoption/install/install/{team,clash,journey}/, tests/module/lifecycle/upgrade/upgrade/{team,clash}/, tests/module/lifecycle/uninstall/team/ and tests/module/lifecycle/doctor/own/. Each reuses its parent's conftest.py and helpers.py.
- No front end changes, so no Playwright task is planned: the two screens touched, S-F2-03 and S-F3-01, are terminal screens tested by the module tests. TKT-21 has nothing to act on in this repository.
- No relayed user request accompanied this planning step, and nothing in the brief asked for work beyond the ticket.
- The app.yaml task (K12) creates no module and has no tests of its own: it depends on K06, whose tests of OwnedEntry.kind_of and NameClashResolver's suffix read the two sections it adds.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11) | 8 of 11 |
| 2 | [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) | 4 of 4 |
| 3 | [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19), [K21](#k21), [K29](#k29) | 6 of 6 |
| 4 | [K20](#k20), [K22](#k22), [K23](#k23), [K24](#k24), [K27](#k27), [K28](#k28), [K31](#k31) | 7 of 7 |
| 5 | [K25](#k25), [K26](#k26) | 2 of 2 |
| 6 | [K30](#k30), [K32](#k32) | 2 of 2 |
| 7 | [K33](#k33) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: the manifest's owner, team-owned entries and old manifests | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K02](#k02) Tests: the KEPT change kind and the preview's kept changes | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K03](#k03) Tests: the NameClash model and the adoption report's clashes and team-owned files | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K04](#k04) Tests: the manifest file, the generation and the overrides with team-owned files | 🧪 test-writer | none | [K16](#k16), [K17](#k17) |
| 1 | [K05](#k05) Tests: the tool folder's way out and the review of changed team-owned files | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K06](#k06) Tests: own errors, owned entries, tool folder sets and the name clash resolver | 🧪 test-writer | none | [K12](#k12), [K19](#k19), [K20](#k20) |
| 1 | [K07](#k07) Tests: hscaffold own add and own remove | 🧪 test-writer | none | [K24](#k24), [K25](#k25) |
| 1 | [K08](#k08) Tests: the upgrade keeps team-owned files and asks about a clash | 🧪 test-writer | none | [K21](#k21), [K26](#k26) |
| 1 | [K09](#k09) Tests: uninstall, doctor and the byte budget with team-owned files | 🧪 test-writer | none | [K22](#k22), [K23](#k23), [K27](#k27) |
| 1 | [K10](#k10) Tests: the adoption's team file search, rule file retirement, write, report and view | 🧪 test-writer | none | [K29](#k29), [K28](#k28) |
| 1 | [K11](#k11) Tests: adoption keeps team files, asks about clashes, and the full journey | 🧪 test-writer | none | [K30](#k30) |
| 2 | [K12](#k12) Configuration: the team file kinds and the rename suffix in app.yaml | 🐍 implementer | [K06](#k06) | [K19](#k19), [K20](#k20), [K33](#k33) |
| 2 | [K13](#k13) Models: the manifest's owner and team-owned entries | 🐍 implementer | [K01](#k01) | [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19), [K21](#k21), [K22](#k22), [K23](#k23), [K27](#k27), [K28](#k28), [K31](#k31) |
| 2 | [K14](#k14) Models: the KEPT change kind and ChangePreview.kept | 🐍 implementer | [K02](#k02) | [K21](#k21), [K22](#k22), [K28](#k28), [K32](#k32) |
| 2 | [K15](#k15) Models: NameClash, ClashChoice and the report's clashes and team-owned files | 🐍 implementer | [K03](#k03) | [K29](#k29), [K20](#k20), [K32](#k32), [K33](#k33) |
| 3 | [K16](#k16) Engine: the manifest file and the generation leave team-owned files alone | 🐍 implementer | [K04](#k04), [K13](#k13) | [K23](#k23), [K24](#k24), [K28](#k28), [K31](#k31), [K26](#k26) |
| 3 | [K17](#k17) Engine: an override of a team-owned file is refused | 🐍 implementer | [K04](#k04), [K13](#k13) | [K27](#k27), [K31](#k31), [K26](#k26) |
| 3 | [K18](#k18) Engine: the tool folder's ways out and the review of changed team-owned files | 🐍 implementer | [K05](#k05), [K13](#k13) | [K24](#k24), [K27](#k27), [K28](#k28), [K31](#k31), [K26](#k26) |
| 3 | [K19](#k19) Module own: its errors, the owned entry and the tool folder set | 🐍 implementer | [K06](#k06), [K12](#k12), [K13](#k13) | [K20](#k20), [K24](#k24), [K27](#k27), [K28](#k28), [K26](#k26), [K32](#k32) |
| 3 | [K21](#k21) Upgrade: the diff and the preview list team-owned files as kept | 🐍 implementer | [K08](#k08), [K13](#k13), [K14](#k14) | [K22](#k22), [K26](#k26), [K32](#k32) |
| 3 | [K29](#k29) Adoption: the report file and the screen list team-owned files and clashes | 🐍 implementer | [K10](#k10), [K15](#k15) | [K30](#k30), [K33](#k33) |
| 4 | [K20](#k20) Module own: the name clash resolver | 🐍 implementer | [K06](#k06), [K12](#k12), [K15](#k15), [K19](#k19) | [K26](#k26), [K30](#k30), [K32](#k32) |
| 4 | [K22](#k22) Uninstall leaves team-owned files in place | 🐍 implementer | [K09](#k09), [K13](#k13), [K14](#k14), [K21](#k21) | [K30](#k30), [K32](#k32) |
| 4 | [K23](#k23) Byte budget: team-owned files that every session loads count | 🐍 implementer | [K09](#k09), [K13](#k13), [K16](#k16) | [K32](#k32) |
| 4 | [K24](#k24) Module own: the flow of own add and own remove | 🐍 implementer | [K07](#k07), [K16](#k16), [K18](#k18), [K19](#k19) | [K25](#k25), [K32](#k32) |
| 4 | [K27](#k27) Doctor: unlisted files fail the drift check, team-owned files never do | 🐍 implementer | [K09](#k09), [K13](#k13), [K17](#k17), [K18](#k18), [K19](#k19) | [K30](#k30), [K32](#k32) |
| 4 | [K28](#k28) Adoption: find the team's files, offer to retire a rule file, write team entries | 🐍 implementer | [K10](#k10), [K13](#k13), [K14](#k14), [K16](#k16), [K18](#k18), [K19](#k19) | [K30](#k30), [K33](#k33) |
| 4 | [K31](#k31) READMEs: the engine's managed files and the manifest models | 📝 doc-writer | [K13](#k13), [K16](#k16), [K17](#k17), [K18](#k18) | none |
| 5 | [K25](#k25) Command: hscaffold own add and own remove | 🐍 implementer | [K07](#k07), [K24](#k24) | [K32](#k32) |
| 5 | [K26](#k26) Upgrade: re-scan changed team files and ask about a team-owned clash | 🐍 implementer | [K08](#k08), [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19), [K20](#k20), [K21](#k21) | [K30](#k30), [K32](#k32) |
| 6 | [K30](#k30) Adoption: mark the team's files team-owned and ask about name clashes | 🐍 implementer | [K11](#k11), [K20](#k20), [K22](#k22), [K26](#k26), [K27](#k27), [K28](#k28), [K29](#k29) | [K33](#k33) |
| 6 | [K32](#k32) READMEs: the lifecycle module and models, the command and the rule budget | 📝 doc-writer | [K14](#k14), [K15](#k15), [K19](#k19), [K20](#k20), [K21](#k21), [K22](#k22), [K23](#k23), [K24](#k24), [K25](#k25), [K26](#k26), [K27](#k27) | none |
| 7 | [K33](#k33) READMEs: the adoption module and models, and the configuration | 📝 doc-writer | [K12](#k12), [K15](#k15), [K28](#k28), [K29](#k29), [K30](#k30) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: the manifest's owner, team-owned entries and old manifests"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: the KEPT change kind and the preview's kept changes"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: the NameClash model and the adoption report's clashes and team-owned files"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: the manifest file, the generation and the overrides with team-owned files"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: the tool folder's way out and the review of changed team-owned files"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: own errors, owned entries, tool folder sets and the name clash resolver"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests: hscaffold own add and own remove"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests: the upgrade keeps team-owned files and asks about a clash"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests: uninstall, doctor and the byte budget with team-owned files"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Tests: the adoption's team file search, rule file retirement, write, report and view"]:::test_writer
    K11["K11 · 🧪 test-writer<br/>Tests: adoption keeps team files, asks about clashes, and the full journey"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K12["K12 · 🐍 implementer<br/>Configuration: the team file kinds and the rename suffix in app.yaml"]:::implementer
    K13["K13 · 🐍 implementer<br/>Models: the manifest's owner and team-owned entries"]:::implementer
    K14["K14 · 🐍 implementer<br/>Models: the KEPT change kind and ChangePreview.kept"]:::implementer
    K15["K15 · 🐍 implementer<br/>Models: NameClash, ClashChoice and the report's clashes and team-owned files"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K16["K16 · 🐍 implementer<br/>Engine: the manifest file and the generation leave team-owned files alone"]:::implementer
    K17["K17 · 🐍 implementer<br/>Engine: an override of a team-owned file is refused"]:::implementer
    K18["K18 · 🐍 implementer<br/>Engine: the tool folder's ways out and the review of changed team-owned files"]:::implementer
    K19["K19 · 🐍 implementer<br/>Module own: its errors, the owned entry and the tool folder set"]:::implementer
    K21["K21 · 🐍 implementer<br/>Upgrade: the diff and the preview list team-owned files as kept"]:::implementer
    K29["K29 · 🐍 implementer<br/>Adoption: the report file and the screen list team-owned files and clashes"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K20["K20 · 🐍 implementer<br/>Module own: the name clash resolver"]:::implementer
    K22["K22 · 🐍 implementer<br/>Uninstall leaves team-owned files in place"]:::implementer
    K23["K23 · 🐍 implementer<br/>Byte budget: team-owned files that every session loads count"]:::implementer
    K24["K24 · 🐍 implementer<br/>Module own: the flow of own add and own remove"]:::implementer
    K27["K27 · 🐍 implementer<br/>Doctor: unlisted files fail the drift check, team-owned files never do"]:::implementer
    K28["K28 · 🐍 implementer<br/>Adoption: find the team's files, offer to retire a rule file, write team entries"]:::implementer
    K31["K31 · 📝 doc-writer<br/>READMEs: the engine's managed files and the manifest models"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K25["K25 · 🐍 implementer<br/>Command: hscaffold own add and own remove"]:::implementer
    K26["K26 · 🐍 implementer<br/>Upgrade: re-scan changed team files and ask about a team-owned clash"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K30["K30 · 🐍 implementer<br/>Adoption: mark the team's files team-owned and ask about name clashes"]:::implementer
    K32["K32 · 📝 doc-writer<br/>READMEs: the lifecycle module and models, the command and the rule budget"]:::doc_writer
  end
  subgraph W7["Wave 7"]
    direction TB
    K33["K33 · 📝 doc-writer<br/>READMEs: the adoption module and models, and the configuration"]:::doc_writer
  end
  K06 --> K12
  K01 --> K13
  K02 --> K14
  K03 --> K15
  K04 --> K16
  K13 --> K16
  K04 --> K17
  K13 --> K17
  K05 --> K18
  K13 --> K18
  K06 --> K19
  K12 --> K19
  K13 --> K19
  K08 --> K21
  K13 --> K21
  K14 --> K21
  K10 --> K29
  K15 --> K29
  K06 --> K20
  K12 --> K20
  K15 --> K20
  K19 --> K20
  K09 --> K22
  K13 --> K22
  K14 --> K22
  K21 --> K22
  K09 --> K23
  K13 --> K23
  K16 --> K23
  K07 --> K24
  K16 --> K24
  K18 --> K24
  K19 --> K24
  K09 --> K27
  K13 --> K27
  K17 --> K27
  K18 --> K27
  K19 --> K27
  K10 --> K28
  K13 --> K28
  K14 --> K28
  K16 --> K28
  K18 --> K28
  K19 --> K28
  K13 --> K31
  K16 --> K31
  K17 --> K31
  K18 --> K31
  K07 --> K25
  K24 --> K25
  K08 --> K26
  K16 --> K26
  K17 --> K26
  K18 --> K26
  K19 --> K26
  K20 --> K26
  K21 --> K26
  K11 --> K30
  K20 --> K30
  K22 --> K30
  K26 --> K30
  K27 --> K30
  K28 --> K30
  K29 --> K30
  K14 --> K32
  K15 --> K32
  K19 --> K32
  K20 --> K32
  K21 --> K32
  K22 --> K32
  K23 --> K32
  K24 --> K32
  K25 --> K32
  K26 --> K32
  K27 --> K32
  K12 --> K33
  K15 --> K33
  K28 --> K33
  K29 --> K33
  K30 --> K33
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: the manifest's owner, team-owned entries and old manifests

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/model/engine/managed/manifest/entry/test_entry.py`
- `tests/model/engine/managed/manifest/entry/test_enums.py`
- `tests/model/engine/managed/manifest/test_manifest.py`

**Done when:** `uv run pytest tests/model/engine/managed/manifest --collect-only -q` exits 0. The new tests fail only because ManifestOwner, `owner` and the new properties do not exist yet.

**Brief:**

Write the failing tests of the manifest models' new owner (criteria 1 and 9 of REQ-T07-10: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md; E-F3-01: docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md; BR-F2-08: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md; UC-F2-07: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md; D61: docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). Extend tests/model/engine/managed/manifest/entry/test_entry.py and test_manifest.py, and add test_enums.py with one TestEnums class for ManifestOwner (the enum-tests convention). Cover the following:
- An entry without `owner` reads as engine, and None also becomes engine.
- `owner: team` with `tool: team` and `template: none` is valid and `is_team_owned`.
- A team entry with another tool or template, or with an override, raises SEManifestEntryInvalidTeamEntry.
- A bad owner (a number, `bot`, a bool) raises SEManifestEntryInvalidOwner.
- `Manifest.engine_files`, `team_files` and `is_team_owned(path)`.
- A manifest written before this ticket (no owner keys) validates unchanged.

Keep the six model tests of AGENT.md (Tests) in TestManifestEntry. Follow AGENT.md: one Test&lt;Subject> class per file, no `__init__.py`, tests named as sentences, specific exceptions, no mocks.

Interface (the tests and the code meet on it): Module src/hscaffold/model/engine/managed/manifest/entry/enums.py (new):
- @unique class ManifestOwner(StrEnum): ENGINE = "engine", TEAM = "team" (sorted by name, both under Attributes:).
Module src/hscaffold/model/engine/managed/manifest/entry/exception/manifest_entry_exceptions.py, re-exported by the package hscaffold.model.engine.managed.manifest.entry.exception in a sorted __all__:
- class SEInvalidManifestEntryException(SEInvalidManagedFileException), first, unchanged.
- class SEManifestEntryInvalidHash(SEInvalidManifestEntryException), unchanged.
- class SEManifestEntryInvalidOwner(SEInvalidManifestEntryException): raised for an owner that is neither a ManifestOwner nor one of its values.
- class SEManifestEntryInvalidTeamEntry(SEInvalidManifestEntryException): raised for a team-owned entry whose tool is not "team", whose template is not "none", or that has an override.
Module src/hscaffold/model/engine/managed/manifest/entry/entry.py:
- class ManifestEntry(ManagedFile): ClassVars HASH_PATTERN (unchanged), TEAM_TOOL: ClassVar[str] = "team", TEAM_TEMPLATE: ClassVar[str] = "none".
- Fields: hash: str (unchanged); owner: ManifestOwner = Field(default=ManifestOwner.ENGINE, description=...).
- @field_validator("owner", mode="before") def validate_owner(cls, value: JsonValue) -> ManifestOwner: None becomes ENGINE; a ManifestOwner, or its value once stripped, gives the member; anything else (bool and int included) raises SEManifestEntryInvalidOwner("Invalid owner: {value!r}.", "Must be one of engine, team.").
- @model_validator(mode="after") def validate_team_entry(self) -> ManifestEntry: raises SEManifestEntryInvalidTeamEntry when owner is TEAM and tool != TEAM_TOOL, template != TEAM_TEMPLATE or override is not None.
- @property def is_team_owned(self) -> bool: owner is TEAM.
- An entry read from a manifest without an "owner" key is ENGINE (D47: an old manifest behaves as before).
Module src/hscaffold/model/engine/managed/manifest/manifest.py:
- class Manifest(BaseModel): fields, SUPPORTED_VERSIONS (1,) and CURRENT_VERSION 1 unchanged. entry(path) and is_managed(path) are unchanged, and is_managed is True for a team-owned entry too.
- @property def engine_files(self) -> List[ManifestEntry]: the entries whose owner is ENGINE, in manifest order.
- @property def team_files(self) -> List[ManifestEntry]: the entries whose owner is TEAM, in manifest order.
- def is_team_owned(self, path: str) -> bool: True only when the entry whose path equals path exactly is team-owned.

### <a id="k02"></a>K02: Tests: the KEPT change kind and the preview's kept changes

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/model/module/lifecycle/change/test_enums.py`
- `tests/model/module/lifecycle/preview/test_preview.py`

**Done when:** `uv run pytest tests/model/module/lifecycle/change tests/model/module/lifecycle/preview --collect-only -q` exits 0. The new tests fail only because KEPT and `kept` do not exist yet.

**Brief:**

Write the failing tests of the new change kind KEPT, which the upgrade and uninstall previews show for a team-owned file (criterion 2 of REQ-T07-10: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md; S-F3-01: docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md; UC-F3-01: docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md). Extend TestEnums with KEPT and its sorted place. Extend TestChangePreview with three tests:
- `kept` lists the KEPT changes in order.
- A KEPT change is neither pending nor drifted.
- A preview of only KEPT and UNCHANGED changes is up to date.

Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Module src/hscaffold/model/module/lifecycle/change/enums.py: ChangeKind(StrEnum) gains KEPT = "kept". The members stay sorted by name: ADDED, CHANGED, DRIFTED, KEPT, ORPHAN, REMOVED, UNCHANGED. The Attributes: docstring lists KEPT as a file the engine leaves as it is because the team owns it.
Module src/hscaffold/model/module/lifecycle/preview/preview.py: ChangePreview gains @property def kept(self) -> List[FileChange]: the changes of kind KEPT, in order. pending (ADDED, CHANGED, REMOVED), drifted, orphans, unchanged_count and is_up_to_date are unchanged. A KEPT change is neither pending nor drifted, so a preview of only KEPT and UNCHANGED changes is up to date.

### <a id="k03"></a>K03: Tests: the NameClash model and the adoption report's clashes and team-owned files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/model/module/lifecycle/own/clash/test_clash.py`
- `tests/model/module/lifecycle/own/clash/test_enums.py`
- `tests/model/module/adoption/report/test_report.py`

**Done when:** `uv run pytest tests/model/module/lifecycle/own tests/model/module/adoption/report --collect-only -q` exits 0. The new tests fail only because the models and fields do not exist yet.

**Brief:**

Write the failing tests of the clash model and of the report fields that list each clash and its choice (BR-F2-07: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md; E-F2-03: docs/specs/02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md; BR-F2-08: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md; UC-F2-07: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md).
- TestNameClash gets the six model tests of AGENT.md: rename is the default; each bad path, renamed-to, choice and hidden-command raises its own exception; the same path twice raises SENameClashSamePath; the round trip goes through the kebab-case keys.
- TestEnums covers ClashChoice.
- TestAdoptionReport gets new tests: `clashes` and `team-owned` default to empty lists, round-trip, and are refused with their own exceptions.

Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Module src/hscaffold/model/module/lifecycle/own/clash/enums.py (new): @unique class ClashChoice(StrEnum): OVERRIDE = "override", RENAME = "rename", REPLACE = "replace" (sorted by name).
Module src/hscaffold/model/module/lifecycle/own/clash/exception/name_clash_exceptions.py (new), re-exported by the package hscaffold.model.module.lifecycle.own.clash.exception in a sorted __all__:
- class SEInvalidNameClashException(SEInvalidModelException, imported from the package hscaffold.core.exception), first.
- Then SENameClashInvalidChoice, SENameClashInvalidHiddenCommand, SENameClashInvalidPath, SENameClashInvalidRenamedTo and SENameClashSamePath, each subclassing SEInvalidNameClashException, sorted by name.
Module src/hscaffold/model/module/lifecycle/own/clash/clash.py (new):
- class NameClash(BaseModel): model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True).
- path: str: the path of the team's file, which is also the harness's, relative to the scope root with "/". validate_path(mode="before") strips it and raises SENameClashInvalidPath for a non-string or empty value, a backslash, an absolute or drive path, or an empty, "." or ".." segment.
- renamed_to: str (key "renamed-to"): the final path the team's file takes on a rename, shown in the preview. Same rules; SENameClashInvalidRenamedTo.
- choice: ClashChoice = ClashChoice.RENAME: None becomes RENAME; a member or its value gives the member; else SENameClashInvalidChoice.
- hidden_command: Optional[str] = None (key "hidden-command"): the harness command that a kept override hides. None stays None; a non-empty string is stripped; else SENameClashInvalidHiddenCommand.
- @model_validator(mode="after") def validate_distinct_paths(self) -> NameClash: raises SENameClashSamePath when renamed_to equals path.
Module src/hscaffold/model/module/adoption/report/report.py: AdoptionReport gains
- clashes: List[NameClash] = Field(default_factory=list): each name clash and its choice (E-F2-03). validate_clashes(mode="before") turns None into [] and raises SEAdoptionReportInvalidClashes when the value is no list.
- team_owned: List[str] = Field(default_factory=list) (key "team-owned"): the files listed team-owned, relative with "/". validate_team_owned(mode="before") turns None into [] and raises SEAdoptionReportInvalidTeamOwned for a non-list, or an item that is no non-empty string or that holds a backslash.
- SEAdoptionReportInvalidClashes and SEAdoptionReportInvalidTeamOwned subclass the report's base exception, the first class of src/hscaffold/model/module/adoption/report/exception/adoption_report_exceptions.py. They are sorted by name in that file and re-exported in the package's sorted __all__.

### <a id="k04"></a>K04: Tests: the manifest file, the generation and the overrides with team-owned files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/engine/managed/file/manifest/test_file.py`
- `tests/engine/managed/generation/test_generation.py`
- `tests/engine/managed/override/override/test_team.py`

**Done when:** `uv run pytest tests/engine/managed/file/manifest tests/engine/managed/generation/test_generation.py tests/engine/managed/override/override --collect-only -q` exits 0. The new tests fail only for the missing behaviour.

**Brief:**

Write the failing engine tests for REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md: criteria 1, 8 and 9, and the measure "Team-owned files changed or removed by an engine command: 0"). Also apply E-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md), UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md) and I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md: "An override of a team-owned file is refused").
- In test_file.py, ManifestFile.to_json:
  - leaves out `owner` for an engine entry, so an old manifest parsed and saved again is the same bytes and `save` returns False;
  - writes `"owner": "team"` for a team entry;
  - a team entry round-trips.
- In test_generation.py, Generation.generate:
  - leaves a team-owned file's bytes and entry unchanged when the batch holds its path;
  - keeps team-owned entries that are not in the batch.
- In the new tests/engine/managed/override/override/test_team.py (one TestTeamOwnedOverride class, reusing helpers.py and conftest.py of that folder):
  - `read()` of a team-owned target with an override file raises SEOverrideInvalid, and the cause and action match TEAM_OWNED_CAUSE and TEAM_OWNED_ACTION;
  - without an override file it returns None;
  - `refused()` lists the team-owned targets;
  - such a target is no orphan.

Use real files in tmp_path, no mocks.

Interface (the tests and the code meet on it): Module src/hscaffold/engine/managed/file/manifest/manifest.py, class ManifestFile, signatures unchanged:
- to_json(self, manifest: Manifest) -> str: an entry whose owner is ManifestOwner.ENGINE is written without the "owner" key, and a team-owned entry with "owner": "team". So a manifest with no team-owned entry is written byte for byte as before this ticket. Keys stay sorted and entries sorted by path.
- parse/read/save are unchanged. An entry without "owner" reads as engine.
Module src/hscaffold/engine/managed/generation/generation.py, class Generation, signatures unchanged:
- generate(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest: a file of the batch whose path is team-owned in the manifest on disk is never written, and its team-owned entry is kept unchanged. This is logged at WARNING and never raised. Team-owned entries not in the batch are kept as they are. Everything else is unchanged.
Module src/hscaffold/engine/managed/override/override.py, class OverrideFolder:
- __init__(self, root: Path, folder: Optional[str] = None, comment_styles: Optional[Mapping[str, CommentStyle]] = None, app_config: Optional[AppConfigFile] = None, team_owned: Optional[Iterable[str]] = None, logger: Optional[Logger] = None) -> None. New attribute team_owned (FrozenSet[str]): the team-owned paths of the scope, backslashes read as "/".
- TEAM_OWNED_CAUSE: ClassVar[str] = "The override of {path} targets a team-owned file."
- TEAM_OWNED_ACTION: ClassVar[str] = "The team edits its own file directly: move the change into {path} and remove the override."
- read(self, target: str) -> Optional[Override]: when the normalised target is team-owned and its override file exists, logs at ERROR and raises SEOverrideInvalid(TEAM_OWNED_CAUSE.format(path=target), TEAM_OWNED_ACTION.format(path=target)). Without an override file it returns None. Everything else is unchanged.
- refused(self) -> List[str]: the targets of targets() that are team-owned, sorted.
- orphans(self, generated: Iterable[str]) -> List[str]: unchanged, except that a team-owned target is never an orphan (refused() reports it).
- merge_all is unchanged: a team-owned rendered path whose override is refused lands in the report's skipped.

### <a id="k05"></a>K05: Tests: the tool folder's way out and the review of changed team-owned files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/engine/managed/drift/folder/test_folder.py`
- `tests/engine/managed/drift/owned/test_owned.py`

**Done when:** `uv run pytest tests/engine/managed/drift --collect-only -q` exits 0. The new tests fail only because `fix`, the new texts and OwnedFileReview do not exist yet.

**Brief:**

Write the failing drift tests of REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md: criteria 3 and 4). Also apply UC-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md), REQ-T13-08 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md) and REQ-T08-06 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md).
- In test_folder.py:
  - a team-owned path passed in `managed` is never reported;
  - an unlisted file is reported with UNMANAGED_DETAIL;
  - `fix(path)` names both `hscaffold own add <path>` and `.hscaffold/overrides/`.
- In the new tests/engine/managed/drift/owned/test_owned.py (one TestOwnedFileReview class):
  - `changed()` lists only team entries whose bytes differ, and skips missing and engine files;
  - `findings()` finds a network call planted in a team hook or skill file;
  - `record()` updates only the given team paths' hash;
  - `review()` records at once a changed file without findings;
  - with a terminal answering yes, it records a file with findings; answering no keeps the old hash;
  - with no terminal, it records nothing and prints each finding as a warning;
  - no method writes a file.

Use the console stand-ins of the existing tests (see tests/engine/managed/generation/scan/) and real files in tmp_path.

Interface (the tests and the code meet on it): Module src/hscaffold/engine/managed/drift/folder/folder.py, class ToolFolder (constructor unchanged: root: Path, folders: Sequence[str], managed: Iterable[str], exceptions: Sequence[str], logger: Optional[Logger] = None):
- UNMANAGED_DETAIL: ClassVar[str] = "neither managed, team-owned nor an exception"
- WAYS_OUT: ClassVar[str] = "Mark it team-owned with hscaffold own add {path}, or move it to .hscaffold/overrides/ when it changes a managed file."
- `managed` holds every path of the manifest, team-owned ones included, so a team-owned file is never reported.
- def fix(self, path: str) -> str: WAYS_OUT formatted with path.
- unmanaged() -> List[str] and report() -> DriftReport are unchanged in shape. report() gives one DriftState.DRIFTED finding per unmanaged path, with detail UNMANAGED_DETAIL.
Module src/hscaffold/engine/managed/drift/owned/owned.py (new):
- class OwnedFileReview: compares the team-owned files of a manifest with their recorded hash, scans the changed ones, and asks about their findings.
- RECORD_QUESTION: ClassVar[str] = "Keep {path} team-owned with its new content?"
- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, scan: Optional[SafetyScan] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
- def changed(self, manifest: Manifest) -> List[Tuple[ManifestEntry, bytes]]: the team-owned entries (manifest.team_files) whose file exists and whose TextFile digest differs from the entry's hash, each with its bytes, sorted by path. A missing or unreadable team file is skipped and logged at WARNING, never raised.
- def findings(self, manifest: Manifest) -> List[SafetyScanFinding]: SafetyScan.scan_batch of changed(manifest).
- def record(self, manifest: Manifest, paths: Sequence[str]) -> Manifest: a copy of the manifest whose team-owned entries of these paths carry the hash of the file now on disk. Other entries are unchanged.
- def review(self, manifest: Manifest) -> Manifest: a changed file with no finding is recorded. For each changed file with findings, its questions (SafetyScan.questions) are shown with SafetyScan.display, then ConfirmPrompt(console, RECORD_QUESTION.format(path=...), "--yes", default=False).ask() is asked:
  - YES records its hash;
  - NO keeps the old hash, so it is asked again next time;
  - UNATTENDED prints each of its questions with SafetyScan.display_warning and records nothing for it.
  Returns the manifest to save. It writes no file.
Imports: SafetyScan from hscaffold.engine.managed.generation.scan.scan, SafetyScanFinding from hscaffold.model.engine.managed.safety.scan.finding.finding, TextFile from hscaffold.core.file.text.text, ConfirmPrompt from hscaffold.core.terminal.prompt.confirm, ConfirmAnswer from hscaffold.core.terminal.prompt.enums.
DriftCheck in src/hscaffold/engine/managed/drift/drift.py is unchanged: its callers pass only the engine entries.

### <a id="k06"></a>K06: Tests: own errors, owned entries, tool folder sets and the name clash resolver

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12), [K19](#k19), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/module/lifecycle/own/exception/test_own_errors.py`
- `tests/module/lifecycle/own/entry/test_entry.py`
- `tests/module/lifecycle/own/folder/test_folder.py`
- `tests/module/lifecycle/own/clash/test_clash.py`

**Done when:** `uv run pytest tests/module/lifecycle/own --collect-only -q` exits 0. The new tests fail only because the modules do not exist yet.

**Brief:**

Write the failing tests of the building blocks of module/lifecycle/own/. They cover:
- REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md), criteria 1, 6 and 7;
- BR-F2-07 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md), every row of its Examples table;
- BR-F2-08 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md);
- REQ-T13-04 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md);
- UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md).

Tests by file:
- test_own_errors.py: every error subclasses SEOwnError and SELifecycleError, with its exit code.
- test_entry.py (OwnedEntry):
  - normalise turns backslashes into "/" and refuses absolute, drive or ".." paths;
  - check refuses an engine entry and an exception, with the override folder in the action, and a path outside every tool folder;
  - kind_of maps skills/agents/commands/hooks/rules from the `team-file-kinds` section of conf/app.yaml, falling back to its default;
  - build gives owner team, tool team, template none and the sha256 of the bytes.
- test_folder.py (ToolFolderSet): the folders and exceptions of the chosen tools at a scope, each once, and none for an adapter that does not declare the scope. Use the real adapters through AdapterLookup with a harness.yaml configuration choosing claude-code.
- test_clash.py (NameClashResolver):
  - find gives a clash for a team `.claude/skills/board/SKILL.md` with other bytes, none for identical bytes, none outside the tool folders, and none for an engine entry;
  - renamed gives `board-team`, then `board-team-2` when taken, and `planner-team.md` for a file with no entity folder;
  - hidden_command is set for a skill or command;
  - ask with --yes chooses rename without a question; with a terminal it asks rename first, then override, then replace; with no terminal and no --yes it returns None;
  - move renames the whole folder (rename), copies to `.hscaffold/overrides/<path>` (override), or moves nothing (replace);
  - batch gives an override clash the team's bytes and `override` set.

Use real files, no mocks.

Interface (the tests and the code meet on it): Module src/hscaffold/module/lifecycle/own/exception/own_errors.py (new), re-exported by the package hscaffold.module.lifecycle.own.exception in a sorted __all__, base class first:
- class SEOwnError(SELifecycleError of hscaffold.module.lifecycle.exception): base class for every error raised while marking or unmarking a team-owned file; EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.
- class SEOwnClashUnmovable(SEOwnError): a clashing file cannot be renamed or copied; EXIT_CODE = ExitCode.FAILURE.
- class SEOwnNotInstalled(SEOwnError): the scope has no manifest.
- class SEOwnPathGenerated(SEOwnError): the path is a managed file, an exception or a personal settings file. Its action names the overrides folder ".hscaffold/overrides/" as the way to change it.
- class SEOwnPathInvalid(SEOwnError): absolute, with a drive, or with an empty, "." or ".." segment.
- class SEOwnPathMissing(SEOwnError): no file at the path.
- class SEOwnPathNotInToolFolder(SEOwnError): the path is in no folder of a chosen tool.
- class SEOwnPathNotOwned(SEOwnError): the path is not a team-owned entry.
Module src/hscaffold/module/lifecycle/own/entry/entry.py (new):
- class OwnedEntry: SECTION: ClassVar[str] = "team-file-kinds"; FOLDERS_KEY: ClassVar[str] = "folders"; DEFAULT_KEY: ClassVar[str] = "default".
- def __init__(self, app_config: Optional[AppConfigFile] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
- def normalise(self, path: str) -> str: backslashes read as "/", and a leading "./" dropped. Raises SEOwnPathInvalid for an empty, absolute or drive path, or one with an empty, "." or ".." segment.
- def check(self, path: str, manifest: Optional[Manifest], folders: Sequence[str], exceptions: Sequence[str]) -> None: raises SEOwnPathGenerated when an engine entry of the manifest has the path, or when an exception covers it (an exact path, or a folder exception ending with "/" that the path is below). Raises SEOwnPathNotInToolFolder when no folder of folders holds the path.
- def kind_of(self, path: str, folders: Sequence[str]) -> ManagedFileKind: the first segment below the tool folder that holds the path, looked up in the "folders" mapping of the app.yaml section "team-file-kinds"; its "default" when it is not listed.
- def build(self, path: str, content: bytes, folders: Sequence[str]) -> ManifestEntry: ManifestEntry(path=path, tool="team", kind=kind_of(...), template="none", owner=ManifestOwner.TEAM, hash=TextFile().digest(content)).
Module src/hscaffold/module/lifecycle/own/folder/folder.py (new):
- class ToolFolderSet: def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None
- def folders(self, config: HarnessConfig, scope: AiToolScope) -> List[str]: the tool_folders(scope) of every adapter of lookup.ai_tools(config, scope, None), each once, in order. An adapter that does not declare the scope (its SEAdapterScopeUnsupported) gives none and is logged at DEBUG.
- def exceptions(self, config: HarnessConfig, scope: AiToolScope) -> List[str]: the folder_exceptions(scope) of those adapters, likewise.
Module src/hscaffold/module/lifecycle/own/clash/clash.py (new):
- class NameClashResolver: SECTION: ClassVar[str] = "adoption"; SUFFIX_KEY: ClassVar[str] = "rename-suffix"; DEFAULT_SUFFIX: ClassVar[str] = "-team"; OVERRIDES_FOLDER: ClassVar[str] = ".hscaffold/overrides"; QUESTION: ClassVar[str] = "{path} has the name of a harness file. Rename yours, keep it as an override, or replace it after its backup?"; OPTIONS: ClassVar[Tuple[ClashChoice, ...]] = (ClashChoice.RENAME, ClashChoice.OVERRIDE, ClashChoice.REPLACE); COMMAND_KINDS: ClassVar[Tuple[ManagedFileKind, ...]] = (ManagedFileKind.COMMAND, ManagedFileKind.SKILL).
- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None. Attribute suffix (str): adoption.rename-suffix of app.yaml, DEFAULT_SUFFIX when the section or key is absent.
- def find(self, files: Sequence[Tuple[ManagedFile, bytes]], manifest: Optional[Manifest], folders: Sequence[str]) -> List[NameClash]: a clash is a rendered file that meets all four conditions:
  - its path is inside one of folders;
  - a file exists at that path on disk;
  - its bytes differ from the render;
  - it is no engine entry of the manifest: a team-owned entry or no entry.
  A byte-for-byte identical file is no clash. Each clash gets renamed_to = renamed(path, rendered paths) and choice RENAME. hidden_command is the entity name when the file's kind is in COMMAND_KINDS, else None. Sorted by path. It only reads.
- def renamed(self, path: str, taken: Iterable[str]) -> str: when a folder sits between the tool's kind folder and the file (".claude/skills/board/SKILL.md"), that folder takes the suffix (".claude/skills/board-team/SKILL.md"). Otherwise the file stem takes it (".claude/agents/planner.md" -> ".claude/agents/planner-team.md"). "-2", "-3"... is appended after the suffix while the renamed entity exists on disk or a path of taken is inside it.
- def ask(self, clashes: Sequence[NameClash], assume_yes: bool) -> Optional[List[NameClash]]: with assume_yes, every clash is returned with choice RENAME and no question. Otherwise ChoicePrompt(console, QUESTION.format(path=...), "--yes", [choice values in OPTIONS order], default="rename") is asked per clash. Returns None when no terminal can answer, the way ChoicePrompt reports an unattended run (read src/hscaffold/core/terminal/prompt/choice/choice.py), so nothing is written.
- def move(self, clashes: Sequence[NameClash]) -> List[str]: by choice:
  - RENAME: the entity (folder or file) moves to its renamed place, and the new paths of every file moved are returned, sorted, with "/", to be listed team-owned;
  - OVERRIDE: the team's file is copied, not moved, to OVERRIDES_FOLDER/&lt;path>;
  - REPLACE: nothing is moved, since the caller backs the file up and the harness's file is written.
  An OSError raises SEOwnClashUnmovable, logged at ERROR.
- def batch(self, files: Sequence[Tuple[ManagedFile, bytes]], clashes: Sequence[NameClash]) -> List[Tuple[ManagedFile, bytes]]: the file of each OVERRIDE clash gets override="&lt;OVERRIDES_FOLDER>/&lt;path>" and the team's bytes read from the disk. Every other file is unchanged.

### <a id="k07"></a>K07: Tests: hscaffold own add and own remove

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K24](#k24), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `tests/module/lifecycle/own/test_own.py`
- `tests/command/lifecycle/test_own.py`

**Done when:** `uv run pytest tests/module/lifecycle/own/test_own.py tests/command/lifecycle/test_own.py --collect-only -q` exits 0. The tests fail only because OwnFlow and OwnCommand do not exist yet.

**Brief:**

Write the failing tests of the own flow and its command. They cover criteria 4, 5 and 6 of REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md), BR-F2-08 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md), UC-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md), UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md), REQ-T13-04 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md) and D49 (nothing written without approval).
- tests/module/lifecycle/own/test_own.py (TestOwnFlow), on a tmp project with harness.yaml choosing claude-code and a manifest:
  - add of a team skill shows its findings and the manifest line, and writes nothing until yes;
  - yes writes the team entry;
  - no writes nothing; no terminal writes nothing and returns FAILURE;
  - add of a managed path, an exception or `.claude/settings.local.json` raises SEOwnPathGenerated naming the override;
  - add of a missing file raises SEOwnPathMissing, and of a path outside `.claude/` raises SEOwnPathNotInToolFolder;
  - add with no manifest raises SEOwnNotInstalled;
  - add again of an unchanged team file writes nothing;
  - remove takes the entry out, leaves the file's bytes, and the file then fails ToolFolder;
  - remove of a non-team path raises SEOwnPathNotOwned.
- tests/command/lifecycle/test_own.py (TestOwnCommand), through Typer's CliRunner on a Typer app where OwnCommand registered itself: `own add <path>` and `own remove <path>` run the flow and leave with its exit code, and `own` alone prints its help.

No mocks: real files and the console stand-ins of the existing lifecycle tests.

Interface (the tests and the code meet on it): Module src/hscaffold/module/lifecycle/own/own.py (new):
- class OwnFlow(LifecycleFlow of hscaffold.module.lifecycle.flow): the flow behind hscaffold own add and own remove, at project scope only.
- COMMAND: ClassVar[str] = "own"; ADD_QUESTION: ClassVar[str] = "Mark {path} team-owned?"; REMOVE_QUESTION: ClassVar[str] = "Take {path} out of the manifest? The file stays."; ADD_LINE: ClassVar[str] = "+ team-owned  {path}  {kind}"; REMOVE_LINE: ClassVar[str] = "- team-owned  {path}"; UNCHANGED: ClassVar[str] = "{path} is already team-owned."
- def __init__(self, roots: ScopeRoots, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None: calls super().__init__(roots, AiToolScope.PROJECT, console).
- def add(self, path: str) -> ExitCode: the steps, in order:
  1. OwnRepositoryGuard().check(roots.project).
  2. Load harness.yaml (LifecycleFlow._load_config) and read the manifest (SEOwnNotInstalled when there is none).
  3. folders and exceptions = ToolFolderSet(lookup).folders/exceptions(config, AiToolScope.PROJECT).
  4. OwnedEntry().normalise then check (raising SEOwnPathGenerated, SEOwnPathNotInToolFolder); SEOwnPathMissing when no file is there.
  5. A team-owned entry with the same hash prints UNCHANGED and returns SUCCESS, writing nothing.
  6. Scan the bytes with SafetyScan(console).scan and show each question with SafetyScan.display, then print ADD_LINE.
  7. Ask WriteApproval(console, False).confirm(ADD_QUESTION):
     - YES saves the manifest with the OwnedEntry.build entry (replacing a stale team entry of that path) through ManifestFile().save and returns SUCCESS;
     - NO returns SUCCESS and writes nothing;
     - UNATTENDED returns FAILURE and writes nothing.
- def remove(self, path: str) -> ExitCode: guard, then manifest, then normalise. SEOwnPathNotOwned unless the entry is team-owned. Prints REMOVE_LINE, then asks WriteApproval.confirm(REMOVE_QUESTION): YES saves the manifest without the entry and leaves the file; NO and UNATTENDED behave as in add.
- Both raise SEOwnError subclasses (hscaffold.module.lifecycle.own.exception), SELifecycleConfigRefused and SELifecycleDogfoodingOff.
Module src/hscaffold/command/lifecycle/own.py (new):
- class OwnCommand(LifecycleCommand of hscaffold.command.lifecycle.lifecycle): NAME = "own"; HELP = "Mark a file of an AI tool's folder team-owned, or take it out of the manifest."; ADD_HELP; REMOVE_HELP; PATH_HELP (ClassVar[str] each).
- def __init__(self, logger: Optional[Logger] = None) -> None
- def callback(self) -> Callable[..., None]: the bound add.
- def register(self, app: typer.Typer) -> None: a typer.Typer group named "own" (no_args_is_help=True) with the commands "add" -> self.add and "remove" -> self.remove, added with app.add_typer, as command/rule/rule.py does.
- def add(self, ctx: typer.Context, path: Annotated[str, typer.Argument(help=OwnCommand.PATH_HELP)]) -> None: code = OwnFlow(self._roots()).add(path); self._leave(ctx, code).
- def remove(self, ctx: typer.Context, path: Annotated[str, typer.Argument(help=OwnCommand.PATH_HELP)]) -> None: the same with remove.
- The class holds no logic. src/hscaffold/command/hscaffold.py registers OwnCommand().register(app) beside UninstallCommand.

### <a id="k08"></a>K08: Tests: the upgrade keeps team-owned files and asks about a clash

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K21](#k21), [K26](#k26) |

**Files** (only this task may change them in its wave):

- `tests/module/lifecycle/upgrade/diff/test_diff.py`
- `tests/module/lifecycle/upgrade/preview/test_preview.py`
- `tests/module/lifecycle/upgrade/upgrade/team/test_team.py`
- `tests/module/lifecycle/upgrade/upgrade/clash/test_clash.py`
- `tests/module/lifecycle/upgrade/upgrade/clash/folder_echo.py`

**Done when:** `uv run pytest tests/module/lifecycle/upgrade --collect-only -q` exits 0. The new tests fail only for the missing behaviour.

**Brief:**

Write the failing upgrade tests of REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md: criteria 2, 3 and 7). Also apply UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), S-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md) and BR-F2-07 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md).
- test_diff.py:
  - a team entry no longer rendered is KEPT with TEAM_OWNED, never REMOVED or DRIFTED;
  - a rendered path that is team-owned with other bytes is KEPT with TEAM_CLASH;
  - with identical bytes it is UNCHANGED.
- test_preview.py: kept changes print a "kept" line with their path and reason, also when the preview is up to date.
- tests/module/lifecycle/upgrade/upgrade/team/test_team.py (TestUpgradeTeamOwned), reusing the conftest.py and helpers.py of tests/module/lifecycle/upgrade/upgrade/:
  - a team skill's bytes are unchanged after two upgrades, and the preview lists it as kept;
  - the manifest is the same bytes after the second run;
  - a team hook edited to call the network is asked about in a terminal (yes records the new hash), and with no terminal it is warned and not recorded.
- tests/module/lifecycle/upgrade/upgrade/clash/test_clash.py (TestUpgradeClash): a team-owned path that the render now generates:
  - with no terminal and no --yes, nothing is written for it;
  - --yes renames it to `-team`, lists the new path team-owned, and writes the harness's file;
  - override puts the team's file in `.hscaffold/overrides/` and drops its team entry;
  - replace backs it up in `.hscaffold/backups/`, then writes the harness's file.

If a test needs a template that starts to generate a path, stage it the way the existing upgrade tests stage renders. No mocks.

Interface (the tests and the code meet on it): Module src/hscaffold/module/lifecycle/upgrade/diff/diff.py, class UpgradeDiff (signatures unchanged):
- TEAM_OWNED: ClassVar[str] = "team-owned, kept"; TEAM_CLASH: ClassVar[str] = "team-owned, the harness now writes this path".
- compare(self, scope: AiToolScope, files: Sequence[Tuple[ManagedFile, bytes]], overrides: OverrideReport, manifest: Optional[Manifest], engine_to: str) -> ChangePreview:
  - a team-owned entry that is not rendered gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_OWNED), never REMOVED or DRIFTED;
  - a rendered path whose entry is team-owned gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_CLASH) when the disk differs from the render, and UNCHANGED when it is byte-identical;
  - everything else is unchanged.
Module src/hscaffold/module/lifecycle/upgrade/preview/preview.py, class UpgradePreview (signatures unchanged): its word and line-kind maps gain ChangeKind.KEPT -> "kept" and LineKind.INFORMATION. display(preview) prints one line per change of preview.kept (word, path, reason) after the pending changes, and after the up-to-date line when the preview is up to date.
Module src/hscaffold/module/lifecycle/upgrade/upgrade.py, class Upgrade (constructor and public signatures unchanged; upgrade() -> ExitCode):
- For each scope, after reading the manifest and unless dry_run: manifest = OwnedFileReview(root, console).review(manifest), saved with ManifestFile().save when it differs (REQ-T07-10 criterion 3, asked at the next upgrade).
- clashes = [c for c in NameClashResolver(root, console).find(files, manifest, folders) if manifest.is_team_owned(c.path)], with folders = ToolFolderSet(self.lookup).folders(config, scope). A clash path is left out of the batch unless it is resolved.
- When there are clashes and it is no dry run, resolver.ask(clashes, assume_yes) is asked before WRITE_QUESTION. None means no file is written for those paths. Otherwise, by choice:
  - RENAME: move(), the old team entry dropped, and an OwnedEntry().build entry saved for each moved path; the harness's file is written. A line "Renamed {path} to {renamed_to}." is printed.
  - OVERRIDE: move() copies the file into the overrides folder, the team entry is dropped, and the path is written from batch().
  - REPLACE: BackupFolder(root).save([path], stamp), the team entry is dropped, and the harness's file is written.
- Team-owned files are never removed or written otherwise. A second run on the same input changes no file and not the manifest.
Uses: OwnedFileReview (hscaffold.engine.managed.drift.owned.owned), NameClashResolver (hscaffold.module.lifecycle.own.clash.clash), ToolFolderSet (hscaffold.module.lifecycle.own.folder.folder), OwnedEntry (hscaffold.module.lifecycle.own.entry.entry), ClashChoice and NameClash (hscaffold.model.module.lifecycle.own.clash), and ManifestEntry.owner / Manifest.team_files / engine_files / is_team_owned (hscaffold.model.engine.managed.manifest).

### <a id="k09"></a>K09: Tests: uninstall, doctor and the byte budget with team-owned files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K22](#k22), [K23](#k23), [K27](#k27) |

**Files** (only this task may change them in its wave):

- `tests/module/lifecycle/uninstall/team/test_team.py`
- `tests/module/lifecycle/doctor/own/test_own.py`
- `tests/module/rule/budget/test_files.py`

**Done when:** `uv run pytest tests/module/lifecycle/uninstall tests/module/lifecycle/doctor tests/module/rule/budget --collect-only -q` exits 0. The new tests fail only for the missing behaviour.

**Brief:**

Write the failing tests of the uninstall, the doctor's drift section and the byte budget with team-owned files. They cover criteria 2, 3, 4, 8 and 10 of REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md), BR-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md), UC-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md), UC-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md), REQ-T13-08 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md) and BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md).
- tests/module/lifecycle/uninstall/team/test_team.py (TestUninstallTeamOwned), reusing that folder's parent helpers.py and conftest.py:
  - team files' bytes stay after uninstall;
  - the preview shows them kept;
  - they are never asked about;
  - the exit code is SUCCESS when every engine file was removed;
  - the manifest is removed when only team entries are left.
- tests/module/lifecycle/doctor/own/test_own.py (TestDoctorTeamOwned), reusing the doctor folder's helpers.py and conftest.py:
  - a changed team file is no failure, and its scan findings are WARN checks of the Drift section;
  - an unlisted file in `.claude/` is a FAIL whose fix names `hscaffold own add <path>` and `.hscaffold/overrides/`, also with drift_only;
  - a team-owned file is not reported;
  - an override targeting a team-owned file is a FAIL with the team-owned message;
  - diagnose() writes nothing;
  - doctor() in a terminal answering yes records the new hash.
- tests/module/rule/budget/test_files.py: session_files adds team-owned entries of kind rule or instructions from the project manifest, each once, and not team entries of other kinds.

Interface (the tests and the code meet on it): Module src/hscaffold/module/lifecycle/uninstall/uninstall.py, class Uninstall (signatures unchanged; uninstall() -> ExitCode):
- TEAM_OWNED: ClassVar[str] = "team-owned, left in place".
- The drift check and the removal cover only manifest.engine_files. Each team-owned entry gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_OWNED) in the preview shown by UpgradePreview. It is never removed, never asked about, never backed up, and not counted in "Kept: N" nor in the exit code.
- The manifest is deleted when no engine entry is left; team-owned entries go with it and their files stay. Otherwise it is saved with the engine entries kept and every team-owned entry.
Module src/hscaffold/module/lifecycle/doctor/doctor.py, class Doctor (signatures unchanged):
- The drift check of each scope uses only manifest.engine_files.
- For each installed scope with a loaded configuration, also with drift_only, each adapter of lookup.ai_tools(config, scope, self.scope) gets ToolFolder(root, adapter.tool_folders(scope), [every manifest path, team-owned ones included], adapter.folder_exceptions(scope)).unmanaged(). Each path gives DoctorCheck(section=CheckSection.DRIFT, status=CheckStatus.FAIL, subject=path, detail=ToolFolder.UNMANAGED_DETAIL, fix=&lt;ToolFolder>.fix(path)). An adapter that declares no such scope, or a registry error, is skipped with a WARNING.
- OwnedFileReview(root, console).findings(manifest) gives one DoctorCheck(section=CheckSection.DRIFT, status=CheckStatus.WARN, subject=finding.path, detail="team-owned file changed, line {line}: {what}", fix="Run hscaffold doctor or hscaffold upgrade in a terminal to answer it.") per finding; never FAIL.
- The overrides check builds OverrideFolder(root, team_owned=[entry.path for entry in manifest.team_files]). Orphans are computed against the engine entries. Each refused() target gives DoctorCheck(section=&lt;the scope's section>, status=CheckStatus.FAIL, subject=".hscaffold/overrides/&lt;target>", detail="override of a team-owned file", fix=OverrideFolder.TEAM_OWNED_ACTION.format(path=target)).
- diagnose() writes nothing. doctor(), after display, runs OwnedFileReview(root, console).review(manifest) for each installed scope and saves the manifest through ManifestFile().save when it differs.
Module src/hscaffold/module/rule/budget/budget.py, class RuleBudget (signatures unchanged):
- TEAM_KINDS: ClassVar[Tuple[ManagedFileKind, ...]] = (ManagedFileKind.INSTRUCTIONS, ManagedFileKind.RULE).
- session_files(self, config: HarnessConfig, settings: RulesConfig) -> List[str]: after the tool files, adds each team-owned entry of the project manifest (ManifestFile().read of the project root) whose kind is in TEAM_KINDS, in manifest order, each path once. With no manifest the result is unchanged.
Uses: ManifestEntry.owner, Manifest.engine_files / team_files (hscaffold.model.engine.managed.manifest), ChangeKind.KEPT (hscaffold.model.module.lifecycle.change.enums), ToolFolder.fix (hscaffold.engine.managed.drift.folder.folder), OwnedFileReview (hscaffold.engine.managed.drift.owned.owned), OverrideFolder(team_owned=...).refused() (hscaffold.engine.managed.override.override).

### <a id="k10"></a>K10: Tests: the adoption's team file search, rule file retirement, write, report and view

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K29](#k29), [K28](#k28) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/install/team/test_team.py`
- `tests/module/adoption/install/retire/test_retire.py`
- `tests/module/adoption/install/write/test_write.py`
- `tests/module/adoption/install/report/test_report.py`
- `tests/module/adoption/install/view/test_view.py`

**Done when:** `uv run pytest tests/module/adoption/install/team tests/module/adoption/install/retire tests/module/adoption/install/write tests/module/adoption/install/report tests/module/adoption/install/view --collect-only -q` exits 0. The new tests fail only for the missing behaviour.

**Brief:**

Write the failing tests of the adoption's parts for BR-F2-08 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md, every row of its Examples table). Also apply BR-F2-07 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md), UC-F2-07 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md, alternative flows 5 and 7), E-F2-03 (docs/specs/02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md), S-F2-03 (docs/specs/02-functional/f02-project-adoption/screens/s-f2-03-adoption-report.md) and BR-F2-01 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md).
- team/test_team.py (TestOwnedFileSearch):
  - files of `.claude/` that are not generated, not exceptions and not clashes are found;
  - `.claude/settings.local.json` is not;
  - a folder of a tool not chosen is not;
  - changes() gives KEPT "kept, team-owned".
- retire/test_retire.py (TestRuleFileRetirement):
  - candidates are the team paths from which every extracted rule was kept;
  - ask defaults to keep;
  - --yes or no terminal keeps all;
  - a yes removes.
- write/test_write.py: InstallWrite.write with `owned` entries lists them team-owned in the manifest and never writes their files.
- report/test_report.py: report.md lists the team-owned files and each clash with its choice, final name and hidden command.
- view/test_view.py: the screen prints a `Team-owned` line with the count and a `Clashes` block with each path, choice and final name, and the hidden command for an override.

Interface (the tests and the code meet on it): Module src/hscaffold/module/adoption/install/team/team.py (new):
- class OwnedFileSearch: TEAM_REASON: ClassVar[str] = "kept, team-owned".
- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
- def find(self, folders: Sequence[str], exceptions: Sequence[str], generated: Iterable[str], clashes: Iterable[str]) -> List[str]: ToolFolder(root, folders, [*generated, *clashes], exceptions).unmanaged(). These are the files of the chosen tools' project folders that the harness does not generate, that no exception covers (personal settings files included) and that do not clash; sorted, with "/". It only reads.
- def changes(self, paths: Sequence[str]) -> List[FileChange]: FileChange(path=path, kind=ChangeKind.KEPT, reason=TEAM_REASON) for each path, in order.
Module src/hscaffold/module/adoption/install/retire/retire.py (new):
- class RuleFileRetirement: QUESTION: ClassVar[str] = "Remove {path}? Every rule of it is now a harness rule, and a backup is saved first."
- def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None
- def candidates(self, team_paths: Sequence[str], rules: Sequence[ExtractedRule]) -> List[str]: the team paths that at least one extracted rule comes from (a RuleSource whose path equals it), and from which every such rule has a kept status (AdoptedRuleFiles.KEPT); sorted.
- def ask(self, candidates: Sequence[str], assume_yes: bool) -> List[str]: the paths to remove. ConfirmPrompt(console, QUESTION.format(path=...), "--yes", default=False) is asked per path, so keep comes first. assume_yes, NO and UNATTENDED keep the file.
Module src/hscaffold/module/adoption/install/write/write.py, class InstallWrite:
- write(self, files: Sequence[Tuple[ManagedFile, bytes]], config_text: str, backups: Sequence[ReportBackup], owned: Sequence[ManifestEntry] = ()) -> Manifest: as before, then the team-owned entries of owned are added to the manifest (replacing an entry of the same path) and saved through ManifestFile. Their files are never written. Returns the manifest saved.
Module src/hscaffold/module/adoption/install/report/report.py, class AdoptionReportFile: write(report) also writes:
- a "Team-owned" section listing report.team_owned;
- a "Clashes" section with one line per report.clashes item: path, choice value, renamed_to when the choice is rename, and "hides the harness command &lt;hidden_command>" when the choice is override and hidden_command is set.
Module src/hscaffold/module/adoption/install/view/view.py, class InstallView: display(report) also prints:
- a line labelled "Team-owned" with "{n} files kept, listed in the manifest" when report.team_owned is not empty;
- a block labelled "Clashes" with one line per clash: path, choice value, the final name for a rename, and the hidden command for an override.
Model fields used: AdoptionReport.clashes: List[NameClash] and AdoptionReport.team_owned: List[str] (hscaffold.model.module.adoption.report.report); NameClash(path, renamed_to, choice: ClashChoice, hidden_command) (hscaffold.model.module.lifecycle.own.clash.clash); ManifestEntry.owner (hscaffold.model.engine.managed.manifest.entry.entry); ChangeKind.KEPT.

### <a id="k11"></a>K11: Tests: adoption keeps team files, asks about clashes, and the full journey

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K30](#k30) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/install/install/team/test_team.py`
- `tests/module/adoption/install/install/clash/test_clash.py`
- `tests/module/adoption/install/install/journey/test_journey.py`

**Done when:** `uv run pytest tests/module/adoption/install/install --collect-only -q` exits 0. The new tests fail only for the missing behaviour.

**Brief:**

Write the failing integration tests of AdoptionInstall. Its folder tests/module/adoption/install/install/ is at 5 of 5 files, so add the three sub-folders and reuse its conftest.py and helpers.py by their full path. Cover criteria 9 to 13 and 15 of TICKET.md: BR-F2-08 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md), BR-F2-07 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md), UC-F2-07 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md), BR-F2-01 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), E-F2-03 (docs/specs/02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md) and REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md).
- team/test_team.py (TestAdoptionTeamFiles):
  - a team `.claude/skills/deploy/SKILL.md`, a team agent and `.claude/hooks/lint.py` are shown "kept, team-owned", and once confirmed are listed team-owned with their bytes unchanged;
  - `.claude/settings.local.json` and a folder of a tool not chosen are not listed;
  - a rule file whose rules were all adopted is kept by default and removed after its backup on yes;
  - a second run changes nothing and offers a new file.
- clash/test_clash.py (TestAdoptionClash), with a team `.claude/skills/board/SKILL.md` against the harness's board skill:
  - the question offers rename first;
  - rename moves it to `board-team`, or `board-team-2` when taken, lists it team-owned and writes the harness's skill;
  - override puts it in `.hscaffold/overrides/` and the report names the hidden command;
  - replace backs it up and checks the hash;
  - identical bytes are no clash;
  - with no terminal: --yes renames and the report lists each clash and its choice; without --yes nothing is written and the preview lists each clash.
- journey/test_journey.py (TestTeamOwnedJourney), criterion 15: a sample with a team skill, a team agent, a team hook script and a clashing `board` skill is adopted with --yes, upgraded twice (Upgrade with assume_yes) and uninstalled (Uninstall, project scope, assume_yes):
  - each team file's bytes are unchanged at every step;
  - the doctor's drift check passes while installed;
  - the files stay after uninstall.
  Paths use pathlib only, so it runs on Windows, macOS and Linux.

Interface (the tests and the code meet on it): Module src/hscaffold/module/adoption/install/install.py, class AdoptionInstall (constructor unchanged; install() -> ExitCode, async; render(config) and preview(files, config_text, backup) keep their signatures):
- CLASH_REASON: ClassVar[str] = "name clash: rename to {renamed_to}, keep as an override, or replace".
- After render(config): folders = ToolFolderSet(AdapterLookup(registry)).folders(config, AiToolScope.PROJECT) and exceptions = ...exceptions(config, AiToolScope.PROJECT).
- clashes = NameClashResolver(state.root, console).find(files, ManifestFile().read(state.root), folders).
- team = OwnedFileSearch(state.root).find(folders, exceptions, [the rendered paths and harness.yaml], [clash paths]). Global scope is never searched.
- The preview gains the KEPT changes of OwnedFileSearch.changes(team), and one FileChange(kind=ChangeKind.KEPT, reason=CLASH_REASON.format(renamed_to=...)) per clash. Then RuleFileRetirement(console).candidates(team, state.rules) is shown.
- "Nothing to change" is printed only when the preview is up to date and there is no clash and no team file that is not yet team-owned.
- After the preview and the dry-run stop, the clashes are asked: resolver.ask(clashes, options.assume_yes). None means nothing is written, the preview has listed each clash, and the result is ExitCode.FAILURE. Then WriteApproval asks QUESTION as today.
- On YES, in order:
  1. back up the CHANGED files and the REPLACE clashes (InstallBackup.copy, which checks the hash);
  2. the paths chosen by RuleFileRetirement.ask are backed up, deleted and not listed;
  3. renamed = resolver.move(clashes);
  4. batch = resolver.batch(files, clashes);
  5. team entries = OwnedEntry().build for each file of team and renamed, the ones left out by SafetyScan(console).review of those entries excluded;
  6. InstallWrite.write(batch, config_text, backups, owned=team entries).
- The AdoptionReport gets clashes=&lt;the chosen clashes> and team_owned=&lt;the paths listed team-owned, sorted>.
- Team files' bytes are never changed, except a rename (moved), an override (copied) or a replace (backed up) that the person chose.
Used downstream by the journey: Upgrade(roots, engine_version, scope=None, assume_yes=True).upgrade() -> ExitCode and Uninstall(roots, AiToolScope.PROJECT, assume_yes=True).uninstall() -> ExitCode both keep team-owned files. Doctor(...).diagnose() reports no drift for team-owned files, and fails only on unlisted files of the tool folders.
Uses: NameClashResolver, ToolFolderSet and OwnedEntry (hscaffold.module.lifecycle.own), OwnedFileSearch (hscaffold.module.adoption.install.team.team), RuleFileRetirement (hscaffold.module.adoption.install.retire.retire), and NameClash / ClashChoice (hscaffold.model.module.lifecycle.own.clash).

### <a id="k12"></a>K12: Configuration: the team file kinds and the rename suffix in app.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K06](#k06) | [K19](#k19), [K20](#k20), [K33](#k33) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/app.yaml`

**Done when:** `uv run python -c "import yaml;d=yaml.safe_load(open('src/hscaffold/conf/app.yaml',encoding='utf-8'));assert d['adoption']['rename-suffix']=='-team';assert d['team-file-kinds']['folders']['skills']=='skill'"` exits 0, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Add two sections to src/hscaffold/conf/app.yaml (AGENT.md, Data names: kebab-case keys, one section per catalogue).
- `team-file-kinds:` has `default: skeleton` and `folders:` mapping the first folder below a tool folder to a managed file kind value: agents: agent, commands: command, hooks: hook, rules: rule, skills: skill.
- `adoption:` has `rename-suffix: "-team"`. It is the Proposed key of BR-F2-07 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md, Configurable).

OwnedEntry.kind_of reads the first section to give a team-owned file its kind (REQ-T07-10: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, E-F3-01: docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md). NameClashResolver reads the second. K06's tests (tests/module/lifecycle/own/entry/test_entry.py for kind_of and tests/module/lifecycle/own/clash/test_clash.py for the `-team` suffix) read these two sections: read them first, so that the keys and values you write are the ones they expect. Write a one-line comment above each section, as the file's other sections have. Change nothing else.

### <a id="k13"></a>K13: Models: the manifest's owner and team-owned entries

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19), [K21](#k21), [K22](#k22), [K23](#k23), [K27](#k27), [K28](#k28), [K31](#k31) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/managed/manifest/entry/enums.py`
- `src/hscaffold/model/engine/managed/manifest/entry/entry.py`
- `src/hscaffold/model/engine/managed/manifest/entry/exception/manifest_entry_exceptions.py`
- `src/hscaffold/model/engine/managed/manifest/entry/exception/__init__.py`
- `src/hscaffold/model/engine/managed/manifest/manifest.py`

**Done when:** `uv run pytest tests/model/engine/managed/manifest -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/model/engine/managed/manifest` reports no error.

**Brief:**

Implement the third category of manifest entry, team-owned, as REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, criteria 1 and 9), E-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md, `files[].owner`) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md) state, so that K01's tests pass. Follow AGENT.md:
- Models: Pydantic, never logging, imports of hscaffold.model and hscaffold.core.exception only;
- Pydantic models: Field descriptions and validate_&lt;field> validators with mode="before";
- Exceptions: grouped in the existing file, sorted, re-exported in a sorted __all__;
- Data and enums: @unique StrEnum in the folder's enums.py.

The manifest version stays 1, and an old manifest without owner keys reads unchanged.

Interface (the tests and the code meet on it): Module src/hscaffold/model/engine/managed/manifest/entry/enums.py (new):
- @unique class ManifestOwner(StrEnum): ENGINE = "engine", TEAM = "team" (sorted by name, both under Attributes:).
Module src/hscaffold/model/engine/managed/manifest/entry/exception/manifest_entry_exceptions.py, re-exported by the package hscaffold.model.engine.managed.manifest.entry.exception in a sorted __all__:
- class SEInvalidManifestEntryException(SEInvalidManagedFileException), first, unchanged.
- class SEManifestEntryInvalidHash(SEInvalidManifestEntryException), unchanged.
- class SEManifestEntryInvalidOwner(SEInvalidManifestEntryException): raised for an owner that is neither a ManifestOwner nor one of its values.
- class SEManifestEntryInvalidTeamEntry(SEInvalidManifestEntryException): raised for a team-owned entry whose tool is not "team", whose template is not "none", or that has an override.
Module src/hscaffold/model/engine/managed/manifest/entry/entry.py:
- class ManifestEntry(ManagedFile): ClassVars HASH_PATTERN (unchanged), TEAM_TOOL: ClassVar[str] = "team", TEAM_TEMPLATE: ClassVar[str] = "none".
- Fields: hash: str (unchanged); owner: ManifestOwner = Field(default=ManifestOwner.ENGINE, description=...).
- @field_validator("owner", mode="before") def validate_owner(cls, value: JsonValue) -> ManifestOwner: None becomes ENGINE; a ManifestOwner, or its value once stripped, gives the member; anything else (bool and int included) raises SEManifestEntryInvalidOwner("Invalid owner: {value!r}.", "Must be one of engine, team.").
- @model_validator(mode="after") def validate_team_entry(self) -> ManifestEntry: raises SEManifestEntryInvalidTeamEntry when owner is TEAM and tool != TEAM_TOOL, template != TEAM_TEMPLATE or override is not None.
- @property def is_team_owned(self) -> bool: owner is TEAM.
- An entry read from a manifest without an "owner" key is ENGINE (D47: an old manifest behaves as before).
Module src/hscaffold/model/engine/managed/manifest/manifest.py:
- class Manifest(BaseModel): fields, SUPPORTED_VERSIONS (1,) and CURRENT_VERSION 1 unchanged. entry(path) and is_managed(path) are unchanged, and is_managed is True for a team-owned entry too.
- @property def engine_files(self) -> List[ManifestEntry]: the entries whose owner is ENGINE, in manifest order.
- @property def team_files(self) -> List[ManifestEntry]: the entries whose owner is TEAM, in manifest order.
- def is_team_owned(self, path: str) -> bool: True only when the entry whose path equals path exactly is team-owned.

### <a id="k14"></a>K14: Models: the KEPT change kind and ChangePreview.kept

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K21](#k21), [K22](#k22), [K28](#k28), [K32](#k32) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/lifecycle/change/enums.py`
- `src/hscaffold/model/module/lifecycle/preview/preview.py`

**Done when:** `uv run pytest tests/model/module/lifecycle -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/model/module/lifecycle src/hscaffold/module/lifecycle` reports no new error.

**Brief:**

Add the change kind KEPT and ChangePreview.kept so that the upgrade and uninstall previews can list a team-owned file as kept (REQ-T07-10: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, criterion 2; S-F3-01: docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md; UC-F3-01: docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md). K02's tests must pass. Keep the enum sorted and the property under the public banner (AGENT.md, File shape). Every existing use of ChangeKind keeps working, since `match` statements over ChangeKind that list members must still be exhaustive: check them with `uv run mypy`.

Interface (the tests and the code meet on it): Module src/hscaffold/model/module/lifecycle/change/enums.py: ChangeKind(StrEnum) gains KEPT = "kept". The members stay sorted by name: ADDED, CHANGED, DRIFTED, KEPT, ORPHAN, REMOVED, UNCHANGED. The Attributes: docstring lists KEPT as a file the engine leaves as it is because the team owns it.
Module src/hscaffold/model/module/lifecycle/preview/preview.py: ChangePreview gains @property def kept(self) -> List[FileChange]: the changes of kind KEPT, in order. pending (ADDED, CHANGED, REMOVED), drifted, orphans, unchanged_count and is_up_to_date are unchanged. A KEPT change is neither pending nor drifted, so a preview of only KEPT and UNCHANGED changes is up to date.

### <a id="k15"></a>K15: Models: NameClash, ClashChoice and the report's clashes and team-owned files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K29](#k29), [K20](#k20), [K32](#k32), [K33](#k33) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/lifecycle/own/__init__.py`
- `src/hscaffold/model/module/lifecycle/own/clash/__init__.py`
- `src/hscaffold/model/module/lifecycle/own/clash/enums.py`
- `src/hscaffold/model/module/lifecycle/own/clash/clash.py`
- `src/hscaffold/model/module/lifecycle/own/clash/exception/__init__.py`
- `src/hscaffold/model/module/lifecycle/own/clash/exception/name_clash_exceptions.py`
- `src/hscaffold/model/module/adoption/report/report.py`
- `src/hscaffold/model/module/adoption/report/exception/adoption_report_exceptions.py`
- `src/hscaffold/model/module/adoption/report/exception/__init__.py`

**Done when:** `uv run pytest tests/model/module/lifecycle/own tests/model/module/adoption/report -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/model/module` reports no new error.

**Brief:**

Create the NameClash model with its ClashChoice enum and exceptions, and add `clashes` and `team-owned` to AdoptionReport, so that the report lists each clash and its choice. This applies BR-F2-07 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md), E-F2-03 (docs/specs/02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md), BR-F2-08 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md) and UC-F2-07 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md). K03's tests must pass. Follow AGENT.md, Models, Pydantic models and Exceptions: messages read `Invalid <field>: {value!r}.` then `Must be ...`. The layout follows docs/specs/03-technical/repository-layout.md, with models in model/&lt;layer>/&lt;folder>/&lt;entity>/.

Interface (the tests and the code meet on it): Module src/hscaffold/model/module/lifecycle/own/clash/enums.py (new): @unique class ClashChoice(StrEnum): OVERRIDE = "override", RENAME = "rename", REPLACE = "replace" (sorted by name).
Module src/hscaffold/model/module/lifecycle/own/clash/exception/name_clash_exceptions.py (new), re-exported by the package hscaffold.model.module.lifecycle.own.clash.exception in a sorted __all__:
- class SEInvalidNameClashException(SEInvalidModelException, imported from the package hscaffold.core.exception), first.
- Then SENameClashInvalidChoice, SENameClashInvalidHiddenCommand, SENameClashInvalidPath, SENameClashInvalidRenamedTo and SENameClashSamePath, each subclassing SEInvalidNameClashException, sorted by name.
Module src/hscaffold/model/module/lifecycle/own/clash/clash.py (new):
- class NameClash(BaseModel): model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True).
- path: str: the path of the team's file, which is also the harness's, relative to the scope root with "/". validate_path(mode="before") strips it and raises SENameClashInvalidPath for a non-string or empty value, a backslash, an absolute or drive path, or an empty, "." or ".." segment.
- renamed_to: str (key "renamed-to"): the final path the team's file takes on a rename, shown in the preview. Same rules; SENameClashInvalidRenamedTo.
- choice: ClashChoice = ClashChoice.RENAME: None becomes RENAME; a member or its value gives the member; else SENameClashInvalidChoice.
- hidden_command: Optional[str] = None (key "hidden-command"): the harness command that a kept override hides. None stays None; a non-empty string is stripped; else SENameClashInvalidHiddenCommand.
- @model_validator(mode="after") def validate_distinct_paths(self) -> NameClash: raises SENameClashSamePath when renamed_to equals path.
Module src/hscaffold/model/module/adoption/report/report.py: AdoptionReport gains
- clashes: List[NameClash] = Field(default_factory=list): each name clash and its choice (E-F2-03). validate_clashes(mode="before") turns None into [] and raises SEAdoptionReportInvalidClashes when the value is no list.
- team_owned: List[str] = Field(default_factory=list) (key "team-owned"): the files listed team-owned, relative with "/". validate_team_owned(mode="before") turns None into [] and raises SEAdoptionReportInvalidTeamOwned for a non-list, or an item that is no non-empty string or that holds a backslash.
- SEAdoptionReportInvalidClashes and SEAdoptionReportInvalidTeamOwned subclass the report's base exception, the first class of src/hscaffold/model/module/adoption/report/exception/adoption_report_exceptions.py. They are sorted by name in that file and re-exported in the package's sorted __all__.

### <a id="k16"></a>K16: Engine: the manifest file and the generation leave team-owned files alone

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K13](#k13) | [K23](#k23), [K24](#k24), [K28](#k28), [K31](#k31), [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/managed/file/manifest/manifest.py`
- `src/hscaffold/engine/managed/generation/generation.py`

**Done when:** `uv run pytest tests/engine/managed/file/manifest tests/engine/managed/generation -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/engine/managed` reports no new error.

**Brief:**

Make ManifestFile.to_json leave out the `owner` key of engine entries, so that a manifest written before this ticket is saved byte for byte as it was. Make Generation.generate never write a team-owned path and keep its entry. This applies REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md: criteria 1 and 9, and its measure of 0 team-owned files changed), E-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md) and the reliability budget (docs/specs/05-non-functional/reliability-and-repeatability.md#measure: 0 files changed by a second run). K04's tests for test_file.py and test_generation.py must pass. Follow AGENT.md, Logging: WARNING for a skipped team-owned path, lazy arguments, no file content logged.

Interface (the tests and the code meet on it): Module src/hscaffold/engine/managed/file/manifest/manifest.py, class ManifestFile, signatures unchanged:
- to_json(self, manifest: Manifest) -> str: an entry whose owner is ManifestOwner.ENGINE is written without the "owner" key, and a team-owned entry with "owner": "team". So a manifest with no team-owned entry is written byte for byte as before this ticket. Keys stay sorted and entries sorted by path.
- parse/read/save are unchanged. An entry without "owner" reads as engine.
Module src/hscaffold/engine/managed/generation/generation.py, class Generation, signatures unchanged:
- generate(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest: a file of the batch whose path is team-owned in the manifest on disk is never written, and its team-owned entry is kept unchanged. This is logged at WARNING and never raised. Team-owned entries not in the batch are kept as they are. Everything else is unchanged.
Module src/hscaffold/engine/managed/override/override.py, class OverrideFolder:
- __init__(self, root: Path, folder: Optional[str] = None, comment_styles: Optional[Mapping[str, CommentStyle]] = None, app_config: Optional[AppConfigFile] = None, team_owned: Optional[Iterable[str]] = None, logger: Optional[Logger] = None) -> None. New attribute team_owned (FrozenSet[str]): the team-owned paths of the scope, backslashes read as "/".
- TEAM_OWNED_CAUSE: ClassVar[str] = "The override of {path} targets a team-owned file."
- TEAM_OWNED_ACTION: ClassVar[str] = "The team edits its own file directly: move the change into {path} and remove the override."
- read(self, target: str) -> Optional[Override]: when the normalised target is team-owned and its override file exists, logs at ERROR and raises SEOverrideInvalid(TEAM_OWNED_CAUSE.format(path=target), TEAM_OWNED_ACTION.format(path=target)). Without an override file it returns None. Everything else is unchanged.
- refused(self) -> List[str]: the targets of targets() that are team-owned, sorted.
- orphans(self, generated: Iterable[str]) -> List[str]: unchanged, except that a team-owned target is never an orphan (refused() reports it).
- merge_all is unchanged: a team-owned rendered path whose override is refused lands in the report's skipped.

### <a id="k17"></a>K17: Engine: an override of a team-owned file is refused

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K13](#k13) | [K27](#k27), [K31](#k31), [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/managed/override/override.py`

**Done when:** `uv run pytest tests/engine/managed/override -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/engine/managed/override` reports no new error.

**Brief:**

Make OverrideFolder take the scope's team-owned paths and refuse an override that targets one, with a message that the team edits its own file directly. This applies REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, criterion 8), E-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md), UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md) and I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md). K04's tests in tests/engine/managed/override/override/ must pass, and the existing override tests must stay green. Follow AGENT.md: Messages (one sentence per line, `# noqa: E501` on the first), log at ERROR before raising, and the logger stays the last constructor argument.

Interface (the tests and the code meet on it): Module src/hscaffold/engine/managed/file/manifest/manifest.py, class ManifestFile, signatures unchanged:
- to_json(self, manifest: Manifest) -> str: an entry whose owner is ManifestOwner.ENGINE is written without the "owner" key, and a team-owned entry with "owner": "team". So a manifest with no team-owned entry is written byte for byte as before this ticket. Keys stay sorted and entries sorted by path.
- parse/read/save are unchanged. An entry without "owner" reads as engine.
Module src/hscaffold/engine/managed/generation/generation.py, class Generation, signatures unchanged:
- generate(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest: a file of the batch whose path is team-owned in the manifest on disk is never written, and its team-owned entry is kept unchanged. This is logged at WARNING and never raised. Team-owned entries not in the batch are kept as they are. Everything else is unchanged.
Module src/hscaffold/engine/managed/override/override.py, class OverrideFolder:
- __init__(self, root: Path, folder: Optional[str] = None, comment_styles: Optional[Mapping[str, CommentStyle]] = None, app_config: Optional[AppConfigFile] = None, team_owned: Optional[Iterable[str]] = None, logger: Optional[Logger] = None) -> None. New attribute team_owned (FrozenSet[str]): the team-owned paths of the scope, backslashes read as "/".
- TEAM_OWNED_CAUSE: ClassVar[str] = "The override of {path} targets a team-owned file."
- TEAM_OWNED_ACTION: ClassVar[str] = "The team edits its own file directly: move the change into {path} and remove the override."
- read(self, target: str) -> Optional[Override]: when the normalised target is team-owned and its override file exists, logs at ERROR and raises SEOverrideInvalid(TEAM_OWNED_CAUSE.format(path=target), TEAM_OWNED_ACTION.format(path=target)). Without an override file it returns None. Everything else is unchanged.
- refused(self) -> List[str]: the targets of targets() that are team-owned, sorted.
- orphans(self, generated: Iterable[str]) -> List[str]: unchanged, except that a team-owned target is never an orphan (refused() reports it).
- merge_all is unchanged: a team-owned rendered path whose override is refused lands in the report's skipped.

### <a id="k18"></a>K18: Engine: the tool folder's ways out and the review of changed team-owned files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K13](#k13) | [K24](#k24), [K27](#k27), [K28](#k28), [K31](#k31), [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/managed/drift/folder/folder.py`
- `src/hscaffold/engine/managed/drift/owned/__init__.py`
- `src/hscaffold/engine/managed/drift/owned/owned.py`

**Done when:** `uv run pytest tests/engine/managed/drift -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/engine/managed/drift` reports no error.

**Brief:**

Give ToolFolder the fix that names both ways out of an unlisted file. Create OwnedFileReview, which finds the team-owned files changed since their last scan, scans them for commands, network and secrets with SafetyScan, asks about each finding in a terminal, and records the new hash only once its findings are answered. This applies REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, criteria 3 and 4), REQ-T08-06 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md), UC-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md) and REQ-T13-08 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md). K05's tests must pass. Follow AGENT.md:
- one class per file, the logger last and stored itself, docstrings with Attributes/Args/Returns/Raises;
- no file content logged (NFR-SEC-02);
- the class writes no file;
- it sits in engine/, so it imports only engine, extension, core and model (D54).

Interface (the tests and the code meet on it): Module src/hscaffold/engine/managed/drift/folder/folder.py, class ToolFolder (constructor unchanged: root: Path, folders: Sequence[str], managed: Iterable[str], exceptions: Sequence[str], logger: Optional[Logger] = None):
- UNMANAGED_DETAIL: ClassVar[str] = "neither managed, team-owned nor an exception"
- WAYS_OUT: ClassVar[str] = "Mark it team-owned with hscaffold own add {path}, or move it to .hscaffold/overrides/ when it changes a managed file."
- `managed` holds every path of the manifest, team-owned ones included, so a team-owned file is never reported.
- def fix(self, path: str) -> str: WAYS_OUT formatted with path.
- unmanaged() -> List[str] and report() -> DriftReport are unchanged in shape. report() gives one DriftState.DRIFTED finding per unmanaged path, with detail UNMANAGED_DETAIL.
Module src/hscaffold/engine/managed/drift/owned/owned.py (new):
- class OwnedFileReview: compares the team-owned files of a manifest with their recorded hash, scans the changed ones, and asks about their findings.
- RECORD_QUESTION: ClassVar[str] = "Keep {path} team-owned with its new content?"
- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, scan: Optional[SafetyScan] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
- def changed(self, manifest: Manifest) -> List[Tuple[ManifestEntry, bytes]]: the team-owned entries (manifest.team_files) whose file exists and whose TextFile digest differs from the entry's hash, each with its bytes, sorted by path. A missing or unreadable team file is skipped and logged at WARNING, never raised.
- def findings(self, manifest: Manifest) -> List[SafetyScanFinding]: SafetyScan.scan_batch of changed(manifest).
- def record(self, manifest: Manifest, paths: Sequence[str]) -> Manifest: a copy of the manifest whose team-owned entries of these paths carry the hash of the file now on disk. Other entries are unchanged.
- def review(self, manifest: Manifest) -> Manifest: a changed file with no finding is recorded. For each changed file with findings, its questions (SafetyScan.questions) are shown with SafetyScan.display, then ConfirmPrompt(console, RECORD_QUESTION.format(path=...), "--yes", default=False).ask() is asked:
  - YES records its hash;
  - NO keeps the old hash, so it is asked again next time;
  - UNATTENDED prints each of its questions with SafetyScan.display_warning and records nothing for it.
  Returns the manifest to save. It writes no file.
Imports: SafetyScan from hscaffold.engine.managed.generation.scan.scan, SafetyScanFinding from hscaffold.model.engine.managed.safety.scan.finding.finding, TextFile from hscaffold.core.file.text.text, ConfirmPrompt from hscaffold.core.terminal.prompt.confirm, ConfirmAnswer from hscaffold.core.terminal.prompt.enums.
DriftCheck in src/hscaffold/engine/managed/drift/drift.py is unchanged: its callers pass only the engine entries.

### <a id="k19"></a>K19: Module own: its errors, the owned entry and the tool folder set

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K12](#k12), [K13](#k13) | [K20](#k20), [K24](#k24), [K27](#k27), [K28](#k28), [K26](#k26), [K32](#k32) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/own/__init__.py`
- `src/hscaffold/module/lifecycle/own/exception/__init__.py`
- `src/hscaffold/module/lifecycle/own/exception/own_errors.py`
- `src/hscaffold/module/lifecycle/own/entry/__init__.py`
- `src/hscaffold/module/lifecycle/own/entry/entry.py`
- `src/hscaffold/module/lifecycle/own/folder/__init__.py`
- `src/hscaffold/module/lifecycle/own/folder/folder.py`

**Done when:** `uv run pytest tests/module/lifecycle/own/exception tests/module/lifecycle/own/entry tests/module/lifecycle/own/folder -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/lifecycle/own` reports no error.

**Brief:**

Create the base of module/lifecycle/own/: the SEOwnError family, OwnedEntry (path normalisation, the refusal of generated paths, the kind of a team file from the `team-file-kinds` catalogue K12 added, the team entry) and ToolFolderSet (the chosen tools' folders and exceptions through the adapters). This applies REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, criteria 1 and 6), BR-F2-08 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md), REQ-T13-04 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md), UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md) and E-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md). K06's tests of exception/, entry/ and folder/ must pass. Read the catalogue with AppConfigFile (hscaffold.core.config.app.file), as OverrideFolder does. Follow AGENT.md, Exceptions (`<domain>_errors.py`, base first) and Logging (ERROR before each raise).

Interface (the tests and the code meet on it): Module src/hscaffold/module/lifecycle/own/exception/own_errors.py (new), re-exported by the package hscaffold.module.lifecycle.own.exception in a sorted __all__, base class first:
- class SEOwnError(SELifecycleError of hscaffold.module.lifecycle.exception): base class for every error raised while marking or unmarking a team-owned file; EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.
- class SEOwnClashUnmovable(SEOwnError): a clashing file cannot be renamed or copied; EXIT_CODE = ExitCode.FAILURE.
- class SEOwnNotInstalled(SEOwnError): the scope has no manifest.
- class SEOwnPathGenerated(SEOwnError): the path is a managed file, an exception or a personal settings file. Its action names the overrides folder ".hscaffold/overrides/" as the way to change it.
- class SEOwnPathInvalid(SEOwnError): absolute, with a drive, or with an empty, "." or ".." segment.
- class SEOwnPathMissing(SEOwnError): no file at the path.
- class SEOwnPathNotInToolFolder(SEOwnError): the path is in no folder of a chosen tool.
- class SEOwnPathNotOwned(SEOwnError): the path is not a team-owned entry.
Module src/hscaffold/module/lifecycle/own/entry/entry.py (new):
- class OwnedEntry: SECTION: ClassVar[str] = "team-file-kinds"; FOLDERS_KEY: ClassVar[str] = "folders"; DEFAULT_KEY: ClassVar[str] = "default".
- def __init__(self, app_config: Optional[AppConfigFile] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
- def normalise(self, path: str) -> str: backslashes read as "/", and a leading "./" dropped. Raises SEOwnPathInvalid for an empty, absolute or drive path, or one with an empty, "." or ".." segment.
- def check(self, path: str, manifest: Optional[Manifest], folders: Sequence[str], exceptions: Sequence[str]) -> None: raises SEOwnPathGenerated when an engine entry of the manifest has the path, or when an exception covers it (an exact path, or a folder exception ending with "/" that the path is below). Raises SEOwnPathNotInToolFolder when no folder of folders holds the path.
- def kind_of(self, path: str, folders: Sequence[str]) -> ManagedFileKind: the first segment below the tool folder that holds the path, looked up in the "folders" mapping of the app.yaml section "team-file-kinds"; its "default" when it is not listed.
- def build(self, path: str, content: bytes, folders: Sequence[str]) -> ManifestEntry: ManifestEntry(path=path, tool="team", kind=kind_of(...), template="none", owner=ManifestOwner.TEAM, hash=TextFile().digest(content)).
Module src/hscaffold/module/lifecycle/own/folder/folder.py (new):
- class ToolFolderSet: def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None
- def folders(self, config: HarnessConfig, scope: AiToolScope) -> List[str]: the tool_folders(scope) of every adapter of lookup.ai_tools(config, scope, None), each once, in order. An adapter that does not declare the scope (its SEAdapterScopeUnsupported) gives none and is logged at DEBUG.
- def exceptions(self, config: HarnessConfig, scope: AiToolScope) -> List[str]: the folder_exceptions(scope) of those adapters, likewise.
Module src/hscaffold/module/lifecycle/own/clash/clash.py (new):
- class NameClashResolver: SECTION: ClassVar[str] = "adoption"; SUFFIX_KEY: ClassVar[str] = "rename-suffix"; DEFAULT_SUFFIX: ClassVar[str] = "-team"; OVERRIDES_FOLDER: ClassVar[str] = ".hscaffold/overrides"; QUESTION: ClassVar[str] = "{path} has the name of a harness file. Rename yours, keep it as an override, or replace it after its backup?"; OPTIONS: ClassVar[Tuple[ClashChoice, ...]] = (ClashChoice.RENAME, ClashChoice.OVERRIDE, ClashChoice.REPLACE); COMMAND_KINDS: ClassVar[Tuple[ManagedFileKind, ...]] = (ManagedFileKind.COMMAND, ManagedFileKind.SKILL).
- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None. Attribute suffix (str): adoption.rename-suffix of app.yaml, DEFAULT_SUFFIX when the section or key is absent.
- def find(self, files: Sequence[Tuple[ManagedFile, bytes]], manifest: Optional[Manifest], folders: Sequence[str]) -> List[NameClash]: a clash is a rendered file that meets all four conditions:
  - its path is inside one of folders;
  - a file exists at that path on disk;
  - its bytes differ from the render;
  - it is no engine entry of the manifest: a team-owned entry or no entry.
  A byte-for-byte identical file is no clash. Each clash gets renamed_to = renamed(path, rendered paths) and choice RENAME. hidden_command is the entity name when the file's kind is in COMMAND_KINDS, else None. Sorted by path. It only reads.
- def renamed(self, path: str, taken: Iterable[str]) -> str: when a folder sits between the tool's kind folder and the file (".claude/skills/board/SKILL.md"), that folder takes the suffix (".claude/skills/board-team/SKILL.md"). Otherwise the file stem takes it (".claude/agents/planner.md" -> ".claude/agents/planner-team.md"). "-2", "-3"... is appended after the suffix while the renamed entity exists on disk or a path of taken is inside it.
- def ask(self, clashes: Sequence[NameClash], assume_yes: bool) -> Optional[List[NameClash]]: with assume_yes, every clash is returned with choice RENAME and no question. Otherwise ChoicePrompt(console, QUESTION.format(path=...), "--yes", [choice values in OPTIONS order], default="rename") is asked per clash. Returns None when no terminal can answer, the way ChoicePrompt reports an unattended run (read src/hscaffold/core/terminal/prompt/choice/choice.py), so nothing is written.
- def move(self, clashes: Sequence[NameClash]) -> List[str]: by choice:
  - RENAME: the entity (folder or file) moves to its renamed place, and the new paths of every file moved are returned, sorted, with "/", to be listed team-owned;
  - OVERRIDE: the team's file is copied, not moved, to OVERRIDES_FOLDER/&lt;path>;
  - REPLACE: nothing is moved, since the caller backs the file up and the harness's file is written.
  An OSError raises SEOwnClashUnmovable, logged at ERROR.
- def batch(self, files: Sequence[Tuple[ManagedFile, bytes]], clashes: Sequence[NameClash]) -> List[Tuple[ManagedFile, bytes]]: the file of each OVERRIDE clash gets override="&lt;OVERRIDES_FOLDER>/&lt;path>" and the team's bytes read from the disk. Every other file is unchanged.

### <a id="k21"></a>K21: Upgrade: the diff and the preview list team-owned files as kept

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K08](#k08), [K13](#k13), [K14](#k14) | [K22](#k22), [K26](#k26), [K32](#k32) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/upgrade/diff/diff.py`
- `src/hscaffold/module/lifecycle/upgrade/preview/preview.py`

**Done when:** `uv run pytest tests/module/lifecycle/upgrade/diff tests/module/lifecycle/upgrade/preview -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/lifecycle/upgrade` reports no new error.

**Brief:**

Make UpgradeDiff never mark a team-owned file removed or drifted: it is KEPT, or KEPT with the clash reason when the harness now renders its path with other bytes. Make UpgradePreview print the kept changes. This applies REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, criteria 2 and 7), UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md) and S-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md, a word beside each marker). K08's tests in tests/module/lifecycle/upgrade/diff and tests/module/lifecycle/upgrade/preview must pass, and the other upgrade tests stay green. These two files lie outside the roadmap's paths for T9.38 and are changed only as the criteria need (TICKET.md, Assumptions).

Interface (the tests and the code meet on it): Module src/hscaffold/module/lifecycle/upgrade/diff/diff.py, class UpgradeDiff (signatures unchanged):
- TEAM_OWNED: ClassVar[str] = "team-owned, kept"; TEAM_CLASH: ClassVar[str] = "team-owned, the harness now writes this path".
- compare(self, scope: AiToolScope, files: Sequence[Tuple[ManagedFile, bytes]], overrides: OverrideReport, manifest: Optional[Manifest], engine_to: str) -> ChangePreview:
  - a team-owned entry that is not rendered gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_OWNED), never REMOVED or DRIFTED;
  - a rendered path whose entry is team-owned gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_CLASH) when the disk differs from the render, and UNCHANGED when it is byte-identical;
  - everything else is unchanged.
Module src/hscaffold/module/lifecycle/upgrade/preview/preview.py, class UpgradePreview (signatures unchanged): its word and line-kind maps gain ChangeKind.KEPT -> "kept" and LineKind.INFORMATION. display(preview) prints one line per change of preview.kept (word, path, reason) after the pending changes, and after the up-to-date line when the preview is up to date.
Module src/hscaffold/module/lifecycle/upgrade/upgrade.py, class Upgrade (constructor and public signatures unchanged; upgrade() -> ExitCode):
- For each scope, after reading the manifest and unless dry_run: manifest = OwnedFileReview(root, console).review(manifest), saved with ManifestFile().save when it differs (REQ-T07-10 criterion 3, asked at the next upgrade).
- clashes = [c for c in NameClashResolver(root, console).find(files, manifest, folders) if manifest.is_team_owned(c.path)], with folders = ToolFolderSet(self.lookup).folders(config, scope). A clash path is left out of the batch unless it is resolved.
- When there are clashes and it is no dry run, resolver.ask(clashes, assume_yes) is asked before WRITE_QUESTION. None means no file is written for those paths. Otherwise, by choice:
  - RENAME: move(), the old team entry dropped, and an OwnedEntry().build entry saved for each moved path; the harness's file is written. A line "Renamed {path} to {renamed_to}." is printed.
  - OVERRIDE: move() copies the file into the overrides folder, the team entry is dropped, and the path is written from batch().
  - REPLACE: BackupFolder(root).save([path], stamp), the team entry is dropped, and the harness's file is written.
- Team-owned files are never removed or written otherwise. A second run on the same input changes no file and not the manifest.
Uses: OwnedFileReview (hscaffold.engine.managed.drift.owned.owned), NameClashResolver (hscaffold.module.lifecycle.own.clash.clash), ToolFolderSet (hscaffold.module.lifecycle.own.folder.folder), OwnedEntry (hscaffold.module.lifecycle.own.entry.entry), ClashChoice and NameClash (hscaffold.model.module.lifecycle.own.clash), and ManifestEntry.owner / Manifest.team_files / engine_files / is_team_owned (hscaffold.model.engine.managed.manifest).

### <a id="k29"></a>K29: Adoption: the report file and the screen list team-owned files and clashes

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K10](#k10), [K15](#k15) | [K30](#k30), [K33](#k33) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/install/report/report.py`
- `src/hscaffold/module/adoption/install/view/view.py`

**Done when:** `uv run pytest tests/module/adoption/install/report tests/module/adoption/install/view -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/adoption/install` reports no new error.

**Brief:**

Make `.hscaffold/adoption/report.md` (AdoptionReportFile) and the adoption report screen (InstallView) list the files kept team-owned and each name clash with its choice, its final name and, for an override, the harness command it hides. This applies E-F2-03 (docs/specs/02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md), S-F2-03 (docs/specs/02-functional/f02-project-adoption/screens/s-f2-03-adoption-report.md: labels in the same column as the others, plain words, forward slashes), BR-F2-07 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md) and BR-F2-08 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md). K10's tests in tests/module/adoption/install/report and view must pass, and the existing ones stay green. If a template under src/hscaffold/conf/templates/ renders report.md, the change belongs there: name it in blocked_by, since this task does not own it.

Interface (the tests and the code meet on it): Module src/hscaffold/module/adoption/install/team/team.py (new):
- class OwnedFileSearch: TEAM_REASON: ClassVar[str] = "kept, team-owned".
- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
- def find(self, folders: Sequence[str], exceptions: Sequence[str], generated: Iterable[str], clashes: Iterable[str]) -> List[str]: ToolFolder(root, folders, [*generated, *clashes], exceptions).unmanaged(). These are the files of the chosen tools' project folders that the harness does not generate, that no exception covers (personal settings files included) and that do not clash; sorted, with "/". It only reads.
- def changes(self, paths: Sequence[str]) -> List[FileChange]: FileChange(path=path, kind=ChangeKind.KEPT, reason=TEAM_REASON) for each path, in order.
Module src/hscaffold/module/adoption/install/retire/retire.py (new):
- class RuleFileRetirement: QUESTION: ClassVar[str] = "Remove {path}? Every rule of it is now a harness rule, and a backup is saved first."
- def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None
- def candidates(self, team_paths: Sequence[str], rules: Sequence[ExtractedRule]) -> List[str]: the team paths that at least one extracted rule comes from (a RuleSource whose path equals it), and from which every such rule has a kept status (AdoptedRuleFiles.KEPT); sorted.
- def ask(self, candidates: Sequence[str], assume_yes: bool) -> List[str]: the paths to remove. ConfirmPrompt(console, QUESTION.format(path=...), "--yes", default=False) is asked per path, so keep comes first. assume_yes, NO and UNATTENDED keep the file.
Module src/hscaffold/module/adoption/install/write/write.py, class InstallWrite:
- write(self, files: Sequence[Tuple[ManagedFile, bytes]], config_text: str, backups: Sequence[ReportBackup], owned: Sequence[ManifestEntry] = ()) -> Manifest: as before, then the team-owned entries of owned are added to the manifest (replacing an entry of the same path) and saved through ManifestFile. Their files are never written. Returns the manifest saved.
Module src/hscaffold/module/adoption/install/report/report.py, class AdoptionReportFile: write(report) also writes:
- a "Team-owned" section listing report.team_owned;
- a "Clashes" section with one line per report.clashes item: path, choice value, renamed_to when the choice is rename, and "hides the harness command &lt;hidden_command>" when the choice is override and hidden_command is set.
Module src/hscaffold/module/adoption/install/view/view.py, class InstallView: display(report) also prints:
- a line labelled "Team-owned" with "{n} files kept, listed in the manifest" when report.team_owned is not empty;
- a block labelled "Clashes" with one line per clash: path, choice value, the final name for a rename, and the hidden command for an override.
Model fields used: AdoptionReport.clashes: List[NameClash] and AdoptionReport.team_owned: List[str] (hscaffold.model.module.adoption.report.report); NameClash(path, renamed_to, choice: ClashChoice, hidden_command) (hscaffold.model.module.lifecycle.own.clash.clash); ManifestEntry.owner (hscaffold.model.engine.managed.manifest.entry.entry); ChangeKind.KEPT.

### <a id="k20"></a>K20: Module own: the name clash resolver

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K12](#k12), [K15](#k15), [K19](#k19) | [K26](#k26), [K30](#k30), [K32](#k32) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/own/clash/__init__.py`
- `src/hscaffold/module/lifecycle/own/clash/clash.py`

**Done when:** `uv run pytest tests/module/lifecycle/own/clash -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/lifecycle/own` reports no error.

**Brief:**

Create NameClashResolver, which adoption and upgrade share. It finds the team files that carry the name of a harness file and differ from it, works out the suffixed name (`-team`, then `-team-2`...), asks rename (recommended, first), keep as override or replace, and applies the rename or the copy into the overrides folder. This applies BR-F2-07 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md, every row of its Examples), REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, criterion 7), UC-F2-07 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md, alternative flow 5), BR-F2-01 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md) and D49 (nothing written without approval). K06's tests in tests/module/lifecycle/own/clash/ must pass. Use pathlib only, so it behaves the same on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md#measure). Follow AGENT.md: Messages, Logging, `match` on ClashChoice.

Interface (the tests and the code meet on it): Module src/hscaffold/module/lifecycle/own/exception/own_errors.py (new), re-exported by the package hscaffold.module.lifecycle.own.exception in a sorted __all__, base class first:
- class SEOwnError(SELifecycleError of hscaffold.module.lifecycle.exception): base class for every error raised while marking or unmarking a team-owned file; EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.
- class SEOwnClashUnmovable(SEOwnError): a clashing file cannot be renamed or copied; EXIT_CODE = ExitCode.FAILURE.
- class SEOwnNotInstalled(SEOwnError): the scope has no manifest.
- class SEOwnPathGenerated(SEOwnError): the path is a managed file, an exception or a personal settings file. Its action names the overrides folder ".hscaffold/overrides/" as the way to change it.
- class SEOwnPathInvalid(SEOwnError): absolute, with a drive, or with an empty, "." or ".." segment.
- class SEOwnPathMissing(SEOwnError): no file at the path.
- class SEOwnPathNotInToolFolder(SEOwnError): the path is in no folder of a chosen tool.
- class SEOwnPathNotOwned(SEOwnError): the path is not a team-owned entry.
Module src/hscaffold/module/lifecycle/own/entry/entry.py (new):
- class OwnedEntry: SECTION: ClassVar[str] = "team-file-kinds"; FOLDERS_KEY: ClassVar[str] = "folders"; DEFAULT_KEY: ClassVar[str] = "default".
- def __init__(self, app_config: Optional[AppConfigFile] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
- def normalise(self, path: str) -> str: backslashes read as "/", and a leading "./" dropped. Raises SEOwnPathInvalid for an empty, absolute or drive path, or one with an empty, "." or ".." segment.
- def check(self, path: str, manifest: Optional[Manifest], folders: Sequence[str], exceptions: Sequence[str]) -> None: raises SEOwnPathGenerated when an engine entry of the manifest has the path, or when an exception covers it (an exact path, or a folder exception ending with "/" that the path is below). Raises SEOwnPathNotInToolFolder when no folder of folders holds the path.
- def kind_of(self, path: str, folders: Sequence[str]) -> ManagedFileKind: the first segment below the tool folder that holds the path, looked up in the "folders" mapping of the app.yaml section "team-file-kinds"; its "default" when it is not listed.
- def build(self, path: str, content: bytes, folders: Sequence[str]) -> ManifestEntry: ManifestEntry(path=path, tool="team", kind=kind_of(...), template="none", owner=ManifestOwner.TEAM, hash=TextFile().digest(content)).
Module src/hscaffold/module/lifecycle/own/folder/folder.py (new):
- class ToolFolderSet: def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None
- def folders(self, config: HarnessConfig, scope: AiToolScope) -> List[str]: the tool_folders(scope) of every adapter of lookup.ai_tools(config, scope, None), each once, in order. An adapter that does not declare the scope (its SEAdapterScopeUnsupported) gives none and is logged at DEBUG.
- def exceptions(self, config: HarnessConfig, scope: AiToolScope) -> List[str]: the folder_exceptions(scope) of those adapters, likewise.
Module src/hscaffold/module/lifecycle/own/clash/clash.py (new):
- class NameClashResolver: SECTION: ClassVar[str] = "adoption"; SUFFIX_KEY: ClassVar[str] = "rename-suffix"; DEFAULT_SUFFIX: ClassVar[str] = "-team"; OVERRIDES_FOLDER: ClassVar[str] = ".hscaffold/overrides"; QUESTION: ClassVar[str] = "{path} has the name of a harness file. Rename yours, keep it as an override, or replace it after its backup?"; OPTIONS: ClassVar[Tuple[ClashChoice, ...]] = (ClashChoice.RENAME, ClashChoice.OVERRIDE, ClashChoice.REPLACE); COMMAND_KINDS: ClassVar[Tuple[ManagedFileKind, ...]] = (ManagedFileKind.COMMAND, ManagedFileKind.SKILL).
- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None. Attribute suffix (str): adoption.rename-suffix of app.yaml, DEFAULT_SUFFIX when the section or key is absent.
- def find(self, files: Sequence[Tuple[ManagedFile, bytes]], manifest: Optional[Manifest], folders: Sequence[str]) -> List[NameClash]: a clash is a rendered file that meets all four conditions:
  - its path is inside one of folders;
  - a file exists at that path on disk;
  - its bytes differ from the render;
  - it is no engine entry of the manifest: a team-owned entry or no entry.
  A byte-for-byte identical file is no clash. Each clash gets renamed_to = renamed(path, rendered paths) and choice RENAME. hidden_command is the entity name when the file's kind is in COMMAND_KINDS, else None. Sorted by path. It only reads.
- def renamed(self, path: str, taken: Iterable[str]) -> str: when a folder sits between the tool's kind folder and the file (".claude/skills/board/SKILL.md"), that folder takes the suffix (".claude/skills/board-team/SKILL.md"). Otherwise the file stem takes it (".claude/agents/planner.md" -> ".claude/agents/planner-team.md"). "-2", "-3"... is appended after the suffix while the renamed entity exists on disk or a path of taken is inside it.
- def ask(self, clashes: Sequence[NameClash], assume_yes: bool) -> Optional[List[NameClash]]: with assume_yes, every clash is returned with choice RENAME and no question. Otherwise ChoicePrompt(console, QUESTION.format(path=...), "--yes", [choice values in OPTIONS order], default="rename") is asked per clash. Returns None when no terminal can answer, the way ChoicePrompt reports an unattended run (read src/hscaffold/core/terminal/prompt/choice/choice.py), so nothing is written.
- def move(self, clashes: Sequence[NameClash]) -> List[str]: by choice:
  - RENAME: the entity (folder or file) moves to its renamed place, and the new paths of every file moved are returned, sorted, with "/", to be listed team-owned;
  - OVERRIDE: the team's file is copied, not moved, to OVERRIDES_FOLDER/&lt;path>;
  - REPLACE: nothing is moved, since the caller backs the file up and the harness's file is written.
  An OSError raises SEOwnClashUnmovable, logged at ERROR.
- def batch(self, files: Sequence[Tuple[ManagedFile, bytes]], clashes: Sequence[NameClash]) -> List[Tuple[ManagedFile, bytes]]: the file of each OVERRIDE clash gets override="&lt;OVERRIDES_FOLDER>/&lt;path>" and the team's bytes read from the disk. Every other file is unchanged.

### <a id="k22"></a>K22: Uninstall leaves team-owned files in place

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K09](#k09), [K13](#k13), [K14](#k14), [K21](#k21) | [K30](#k30), [K32](#k32) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/uninstall/uninstall.py`

**Done when:** `uv run pytest tests/module/lifecycle/uninstall -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/lifecycle/uninstall` reports no new error.

**Brief:**

Make Uninstall remove only the engine entries' files. It shows each team-owned file as kept, never asks about it or removes it, and deletes the manifest when no engine entry is left. This applies REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, criterion 2), BR-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md) and UC-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md). K09's tests in tests/module/lifecycle/uninstall/team/ must pass, and every other test of tests/module/lifecycle/uninstall stays green. This file lies outside the roadmap's paths for T9.38 and is changed only as the criteria need.

Interface (the tests and the code meet on it): Module src/hscaffold/module/lifecycle/uninstall/uninstall.py, class Uninstall (signatures unchanged; uninstall() -> ExitCode):
- TEAM_OWNED: ClassVar[str] = "team-owned, left in place".
- The drift check and the removal cover only manifest.engine_files. Each team-owned entry gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_OWNED) in the preview shown by UpgradePreview. It is never removed, never asked about, never backed up, and not counted in "Kept: N" nor in the exit code.
- The manifest is deleted when no engine entry is left; team-owned entries go with it and their files stay. Otherwise it is saved with the engine entries kept and every team-owned entry.
Module src/hscaffold/module/lifecycle/doctor/doctor.py, class Doctor (signatures unchanged):
- The drift check of each scope uses only manifest.engine_files.
- For each installed scope with a loaded configuration, also with drift_only, each adapter of lookup.ai_tools(config, scope, self.scope) gets ToolFolder(root, adapter.tool_folders(scope), [every manifest path, team-owned ones included], adapter.folder_exceptions(scope)).unmanaged(). Each path gives DoctorCheck(section=CheckSection.DRIFT, status=CheckStatus.FAIL, subject=path, detail=ToolFolder.UNMANAGED_DETAIL, fix=&lt;ToolFolder>.fix(path)). An adapter that declares no such scope, or a registry error, is skipped with a WARNING.
- OwnedFileReview(root, console).findings(manifest) gives one DoctorCheck(section=CheckSection.DRIFT, status=CheckStatus.WARN, subject=finding.path, detail="team-owned file changed, line {line}: {what}", fix="Run hscaffold doctor or hscaffold upgrade in a terminal to answer it.") per finding; never FAIL.
- The overrides check builds OverrideFolder(root, team_owned=[entry.path for entry in manifest.team_files]). Orphans are computed against the engine entries. Each refused() target gives DoctorCheck(section=&lt;the scope's section>, status=CheckStatus.FAIL, subject=".hscaffold/overrides/&lt;target>", detail="override of a team-owned file", fix=OverrideFolder.TEAM_OWNED_ACTION.format(path=target)).
- diagnose() writes nothing. doctor(), after display, runs OwnedFileReview(root, console).review(manifest) for each installed scope and saves the manifest through ManifestFile().save when it differs.
Module src/hscaffold/module/rule/budget/budget.py, class RuleBudget (signatures unchanged):
- TEAM_KINDS: ClassVar[Tuple[ManagedFileKind, ...]] = (ManagedFileKind.INSTRUCTIONS, ManagedFileKind.RULE).
- session_files(self, config: HarnessConfig, settings: RulesConfig) -> List[str]: after the tool files, adds each team-owned entry of the project manifest (ManifestFile().read of the project root) whose kind is in TEAM_KINDS, in manifest order, each path once. With no manifest the result is unchanged.
Uses: ManifestEntry.owner, Manifest.engine_files / team_files (hscaffold.model.engine.managed.manifest), ChangeKind.KEPT (hscaffold.model.module.lifecycle.change.enums), ToolFolder.fix (hscaffold.engine.managed.drift.folder.folder), OwnedFileReview (hscaffold.engine.managed.drift.owned.owned), OverrideFolder(team_owned=...).refused() (hscaffold.engine.managed.override.override).

### <a id="k23"></a>K23: Byte budget: team-owned files that every session loads count

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K09](#k09), [K13](#k13), [K16](#k16) | [K32](#k32) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/budget/budget.py`

**Done when:** `uv run pytest tests/module/rule/budget -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/rule/budget` reports no new error.

**Brief:**

Make RuleBudget.session_files count the team-owned files of the project manifest whose kind a tool loads at every start (rule and instructions). Nothing else of the budget changes; the session budget of the generated files is T9.42's. This applies REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, criterion 10), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md) and UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md). K09's tests in tests/module/rule/budget/test_files.py must pass. This file lies outside the roadmap's paths for T9.38 and is changed only as criterion 14 needs.

Interface (the tests and the code meet on it): Module src/hscaffold/module/lifecycle/uninstall/uninstall.py, class Uninstall (signatures unchanged; uninstall() -> ExitCode):
- TEAM_OWNED: ClassVar[str] = "team-owned, left in place".
- The drift check and the removal cover only manifest.engine_files. Each team-owned entry gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_OWNED) in the preview shown by UpgradePreview. It is never removed, never asked about, never backed up, and not counted in "Kept: N" nor in the exit code.
- The manifest is deleted when no engine entry is left; team-owned entries go with it and their files stay. Otherwise it is saved with the engine entries kept and every team-owned entry.
Module src/hscaffold/module/lifecycle/doctor/doctor.py, class Doctor (signatures unchanged):
- The drift check of each scope uses only manifest.engine_files.
- For each installed scope with a loaded configuration, also with drift_only, each adapter of lookup.ai_tools(config, scope, self.scope) gets ToolFolder(root, adapter.tool_folders(scope), [every manifest path, team-owned ones included], adapter.folder_exceptions(scope)).unmanaged(). Each path gives DoctorCheck(section=CheckSection.DRIFT, status=CheckStatus.FAIL, subject=path, detail=ToolFolder.UNMANAGED_DETAIL, fix=&lt;ToolFolder>.fix(path)). An adapter that declares no such scope, or a registry error, is skipped with a WARNING.
- OwnedFileReview(root, console).findings(manifest) gives one DoctorCheck(section=CheckSection.DRIFT, status=CheckStatus.WARN, subject=finding.path, detail="team-owned file changed, line {line}: {what}", fix="Run hscaffold doctor or hscaffold upgrade in a terminal to answer it.") per finding; never FAIL.
- The overrides check builds OverrideFolder(root, team_owned=[entry.path for entry in manifest.team_files]). Orphans are computed against the engine entries. Each refused() target gives DoctorCheck(section=&lt;the scope's section>, status=CheckStatus.FAIL, subject=".hscaffold/overrides/&lt;target>", detail="override of a team-owned file", fix=OverrideFolder.TEAM_OWNED_ACTION.format(path=target)).
- diagnose() writes nothing. doctor(), after display, runs OwnedFileReview(root, console).review(manifest) for each installed scope and saves the manifest through ManifestFile().save when it differs.
Module src/hscaffold/module/rule/budget/budget.py, class RuleBudget (signatures unchanged):
- TEAM_KINDS: ClassVar[Tuple[ManagedFileKind, ...]] = (ManagedFileKind.INSTRUCTIONS, ManagedFileKind.RULE).
- session_files(self, config: HarnessConfig, settings: RulesConfig) -> List[str]: after the tool files, adds each team-owned entry of the project manifest (ManifestFile().read of the project root) whose kind is in TEAM_KINDS, in manifest order, each path once. With no manifest the result is unchanged.
Uses: ManifestEntry.owner, Manifest.engine_files / team_files (hscaffold.model.engine.managed.manifest), ChangeKind.KEPT (hscaffold.model.module.lifecycle.change.enums), ToolFolder.fix (hscaffold.engine.managed.drift.folder.folder), OwnedFileReview (hscaffold.engine.managed.drift.owned.owned), OverrideFolder(team_owned=...).refused() (hscaffold.engine.managed.override.override).

### <a id="k24"></a>K24: Module own: the flow of own add and own remove

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K16](#k16), [K18](#k18), [K19](#k19) | [K25](#k25), [K32](#k32) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/own/own.py`

**Done when:** `uv run pytest tests/module/lifecycle/own -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/lifecycle/own` reports no error.

**Brief:**

Create OwnFlow, the flow behind `hscaffold own add <path>` and `hscaffold own remove <path>` (Proposed names). add scans the file, shows its findings and the manifest change, and writes nothing until the person confirms. It refuses a generated path, an exception or a personal settings file, and names the override as the way to change it. remove takes the entry out and leaves the file. This applies REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, criteria 5 and 6), BR-F2-08 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md), UC-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md), UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md), REQ-T08-06 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md) and D49. Build it on LifecycleFlow (src/hscaffold/module/lifecycle/flow.py), as Uninstall is, with WriteApproval and OwnRepositoryGuard. K07's tests in tests/module/lifecycle/own/test_own.py must pass.

Interface (the tests and the code meet on it): Module src/hscaffold/module/lifecycle/own/own.py (new):
- class OwnFlow(LifecycleFlow of hscaffold.module.lifecycle.flow): the flow behind hscaffold own add and own remove, at project scope only.
- COMMAND: ClassVar[str] = "own"; ADD_QUESTION: ClassVar[str] = "Mark {path} team-owned?"; REMOVE_QUESTION: ClassVar[str] = "Take {path} out of the manifest? The file stays."; ADD_LINE: ClassVar[str] = "+ team-owned  {path}  {kind}"; REMOVE_LINE: ClassVar[str] = "- team-owned  {path}"; UNCHANGED: ClassVar[str] = "{path} is already team-owned."
- def __init__(self, roots: ScopeRoots, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None: calls super().__init__(roots, AiToolScope.PROJECT, console).
- def add(self, path: str) -> ExitCode: the steps, in order:
  1. OwnRepositoryGuard().check(roots.project).
  2. Load harness.yaml (LifecycleFlow._load_config) and read the manifest (SEOwnNotInstalled when there is none).
  3. folders and exceptions = ToolFolderSet(lookup).folders/exceptions(config, AiToolScope.PROJECT).
  4. OwnedEntry().normalise then check (raising SEOwnPathGenerated, SEOwnPathNotInToolFolder); SEOwnPathMissing when no file is there.
  5. A team-owned entry with the same hash prints UNCHANGED and returns SUCCESS, writing nothing.
  6. Scan the bytes with SafetyScan(console).scan and show each question with SafetyScan.display, then print ADD_LINE.
  7. Ask WriteApproval(console, False).confirm(ADD_QUESTION):
     - YES saves the manifest with the OwnedEntry.build entry (replacing a stale team entry of that path) through ManifestFile().save and returns SUCCESS;
     - NO returns SUCCESS and writes nothing;
     - UNATTENDED returns FAILURE and writes nothing.
- def remove(self, path: str) -> ExitCode: guard, then manifest, then normalise. SEOwnPathNotOwned unless the entry is team-owned. Prints REMOVE_LINE, then asks WriteApproval.confirm(REMOVE_QUESTION): YES saves the manifest without the entry and leaves the file; NO and UNATTENDED behave as in add.
- Both raise SEOwnError subclasses (hscaffold.module.lifecycle.own.exception), SELifecycleConfigRefused and SELifecycleDogfoodingOff.
Module src/hscaffold/command/lifecycle/own.py (new):
- class OwnCommand(LifecycleCommand of hscaffold.command.lifecycle.lifecycle): NAME = "own"; HELP = "Mark a file of an AI tool's folder team-owned, or take it out of the manifest."; ADD_HELP; REMOVE_HELP; PATH_HELP (ClassVar[str] each).
- def __init__(self, logger: Optional[Logger] = None) -> None
- def callback(self) -> Callable[..., None]: the bound add.
- def register(self, app: typer.Typer) -> None: a typer.Typer group named "own" (no_args_is_help=True) with the commands "add" -> self.add and "remove" -> self.remove, added with app.add_typer, as command/rule/rule.py does.
- def add(self, ctx: typer.Context, path: Annotated[str, typer.Argument(help=OwnCommand.PATH_HELP)]) -> None: code = OwnFlow(self._roots()).add(path); self._leave(ctx, code).
- def remove(self, ctx: typer.Context, path: Annotated[str, typer.Argument(help=OwnCommand.PATH_HELP)]) -> None: the same with remove.
- The class holds no logic. src/hscaffold/command/hscaffold.py registers OwnCommand().register(app) beside UninstallCommand.

### <a id="k27"></a>K27: Doctor: unlisted files fail the drift check, team-owned files never do

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K09](#k09), [K13](#k13), [K17](#k17), [K18](#k18), [K19](#k19) | [K30](#k30), [K32](#k32) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/doctor/doctor.py`

**Done when:** `uv run pytest tests/module/lifecycle/doctor tests/module/adoption/install/install/test_doctor.py -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/lifecycle/doctor` reports no new error.

**Brief:**

Change Doctor in four ways:
- The drift check covers only engine entries.
- Every file of a chosen tool's folder that is neither managed, team-owned nor an exception fails the Drift section, and its fix names `hscaffold own add <path>` or the overrides folder.
- A changed team-owned file's scan findings are listed as warnings, so it never fails, and they are asked about by `hscaffold doctor` in a terminal, the new hash recorded once they are answered.
- An override of a team-owned file is a failure.

This applies REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, criteria 3, 4 and 8), UC-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md), REQ-T13-08 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md) and REQ-T08-06 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md). diagnose() still writes nothing; only doctor() saves a reviewed manifest. K09's tests in tests/module/lifecycle/doctor/own/ must pass, and every other doctor test, and the adoption tests that run the doctor, stay green. This file lies outside the roadmap's paths for T9.38.

Interface (the tests and the code meet on it): Module src/hscaffold/module/lifecycle/uninstall/uninstall.py, class Uninstall (signatures unchanged; uninstall() -> ExitCode):
- TEAM_OWNED: ClassVar[str] = "team-owned, left in place".
- The drift check and the removal cover only manifest.engine_files. Each team-owned entry gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_OWNED) in the preview shown by UpgradePreview. It is never removed, never asked about, never backed up, and not counted in "Kept: N" nor in the exit code.
- The manifest is deleted when no engine entry is left; team-owned entries go with it and their files stay. Otherwise it is saved with the engine entries kept and every team-owned entry.
Module src/hscaffold/module/lifecycle/doctor/doctor.py, class Doctor (signatures unchanged):
- The drift check of each scope uses only manifest.engine_files.
- For each installed scope with a loaded configuration, also with drift_only, each adapter of lookup.ai_tools(config, scope, self.scope) gets ToolFolder(root, adapter.tool_folders(scope), [every manifest path, team-owned ones included], adapter.folder_exceptions(scope)).unmanaged(). Each path gives DoctorCheck(section=CheckSection.DRIFT, status=CheckStatus.FAIL, subject=path, detail=ToolFolder.UNMANAGED_DETAIL, fix=&lt;ToolFolder>.fix(path)). An adapter that declares no such scope, or a registry error, is skipped with a WARNING.
- OwnedFileReview(root, console).findings(manifest) gives one DoctorCheck(section=CheckSection.DRIFT, status=CheckStatus.WARN, subject=finding.path, detail="team-owned file changed, line {line}: {what}", fix="Run hscaffold doctor or hscaffold upgrade in a terminal to answer it.") per finding; never FAIL.
- The overrides check builds OverrideFolder(root, team_owned=[entry.path for entry in manifest.team_files]). Orphans are computed against the engine entries. Each refused() target gives DoctorCheck(section=&lt;the scope's section>, status=CheckStatus.FAIL, subject=".hscaffold/overrides/&lt;target>", detail="override of a team-owned file", fix=OverrideFolder.TEAM_OWNED_ACTION.format(path=target)).
- diagnose() writes nothing. doctor(), after display, runs OwnedFileReview(root, console).review(manifest) for each installed scope and saves the manifest through ManifestFile().save when it differs.
Module src/hscaffold/module/rule/budget/budget.py, class RuleBudget (signatures unchanged):
- TEAM_KINDS: ClassVar[Tuple[ManagedFileKind, ...]] = (ManagedFileKind.INSTRUCTIONS, ManagedFileKind.RULE).
- session_files(self, config: HarnessConfig, settings: RulesConfig) -> List[str]: after the tool files, adds each team-owned entry of the project manifest (ManifestFile().read of the project root) whose kind is in TEAM_KINDS, in manifest order, each path once. With no manifest the result is unchanged.
Uses: ManifestEntry.owner, Manifest.engine_files / team_files (hscaffold.model.engine.managed.manifest), ChangeKind.KEPT (hscaffold.model.module.lifecycle.change.enums), ToolFolder.fix (hscaffold.engine.managed.drift.folder.folder), OwnedFileReview (hscaffold.engine.managed.drift.owned.owned), OverrideFolder(team_owned=...).refused() (hscaffold.engine.managed.override.override).

### <a id="k28"></a>K28: Adoption: find the team's files, offer to retire a rule file, write team entries

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K10](#k10), [K13](#k13), [K14](#k14), [K16](#k16), [K18](#k18), [K19](#k19) | [K30](#k30), [K33](#k33) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/install/team/__init__.py`
- `src/hscaffold/module/adoption/install/team/team.py`
- `src/hscaffold/module/adoption/install/retire/__init__.py`
- `src/hscaffold/module/adoption/install/retire/retire.py`
- `src/hscaffold/module/adoption/install/write/write.py`

**Done when:** `uv run pytest tests/module/adoption/install/team tests/module/adoption/install/retire tests/module/adoption/install/write -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/adoption/install` reports no new error.

**Brief:**

Create three parts of the adoption:
- OwnedFileSearch finds the files of the chosen tools' project folders that the harness does not generate, that are no exception (personal settings files included) and that do not clash.
- RuleFileRetirement offers to remove, after its backup, a team rule file whose rules were all adopted; keep comes first.
- InstallWrite.write gains `owned`, the team-owned entries it lists in the manifest without writing their files.

This applies BR-F2-08 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md, every row of its Examples), UC-F2-07 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md, alternative flow 7), REQ-T13-04 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md) and BR-F2-01 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md). K10's tests in tests/module/adoption/install/team, retire and write must pass, and the other tests of tests/module/adoption/install/write stay green.

Interface (the tests and the code meet on it): Module src/hscaffold/module/adoption/install/team/team.py (new):
- class OwnedFileSearch: TEAM_REASON: ClassVar[str] = "kept, team-owned".
- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
- def find(self, folders: Sequence[str], exceptions: Sequence[str], generated: Iterable[str], clashes: Iterable[str]) -> List[str]: ToolFolder(root, folders, [*generated, *clashes], exceptions).unmanaged(). These are the files of the chosen tools' project folders that the harness does not generate, that no exception covers (personal settings files included) and that do not clash; sorted, with "/". It only reads.
- def changes(self, paths: Sequence[str]) -> List[FileChange]: FileChange(path=path, kind=ChangeKind.KEPT, reason=TEAM_REASON) for each path, in order.
Module src/hscaffold/module/adoption/install/retire/retire.py (new):
- class RuleFileRetirement: QUESTION: ClassVar[str] = "Remove {path}? Every rule of it is now a harness rule, and a backup is saved first."
- def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None
- def candidates(self, team_paths: Sequence[str], rules: Sequence[ExtractedRule]) -> List[str]: the team paths that at least one extracted rule comes from (a RuleSource whose path equals it), and from which every such rule has a kept status (AdoptedRuleFiles.KEPT); sorted.
- def ask(self, candidates: Sequence[str], assume_yes: bool) -> List[str]: the paths to remove. ConfirmPrompt(console, QUESTION.format(path=...), "--yes", default=False) is asked per path, so keep comes first. assume_yes, NO and UNATTENDED keep the file.
Module src/hscaffold/module/adoption/install/write/write.py, class InstallWrite:
- write(self, files: Sequence[Tuple[ManagedFile, bytes]], config_text: str, backups: Sequence[ReportBackup], owned: Sequence[ManifestEntry] = ()) -> Manifest: as before, then the team-owned entries of owned are added to the manifest (replacing an entry of the same path) and saved through ManifestFile. Their files are never written. Returns the manifest saved.
Module src/hscaffold/module/adoption/install/report/report.py, class AdoptionReportFile: write(report) also writes:
- a "Team-owned" section listing report.team_owned;
- a "Clashes" section with one line per report.clashes item: path, choice value, renamed_to when the choice is rename, and "hides the harness command &lt;hidden_command>" when the choice is override and hidden_command is set.
Module src/hscaffold/module/adoption/install/view/view.py, class InstallView: display(report) also prints:
- a line labelled "Team-owned" with "{n} files kept, listed in the manifest" when report.team_owned is not empty;
- a block labelled "Clashes" with one line per clash: path, choice value, the final name for a rename, and the hidden command for an override.
Model fields used: AdoptionReport.clashes: List[NameClash] and AdoptionReport.team_owned: List[str] (hscaffold.model.module.adoption.report.report); NameClash(path, renamed_to, choice: ClashChoice, hidden_command) (hscaffold.model.module.lifecycle.own.clash.clash); ManifestEntry.owner (hscaffold.model.engine.managed.manifest.entry.entry); ChangeKind.KEPT.

### <a id="k31"></a>K31: READMEs: the engine's managed files and the manifest models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K13](#k13), [K16](#k16), [K17](#k17), [K18](#k18) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/managed/README.md`
- `src/hscaffold/engine/README.md`
- `src/hscaffold/model/engine/managed/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/managed`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/engine/managed` print nothing.

**Brief:**

Update the READMEs of the folders whose code changed (TKT-29, the `readme` skill in .claude/skills/readme/), in the root README's shape, with their prose of how it works and their Mermaid diagram. Draw no graph and touch no `.graphify/` folder.
- src/hscaffold/engine/managed/README.md:
  - the manifest's owner and its byte-identical old manifests;
  - Generation never writing a team-owned path;
  - OverrideFolder's team_owned and refused();
  - ToolFolder's fix naming both ways out, and that it now has callers;
  - the new OwnedFileReview in drift/owned/.
- src/hscaffold/engine/README.md: the class table rows of ToolFolder and OwnedFileReview.
- src/hscaffold/model/engine/managed/README.md: ManifestOwner, ManifestEntry.owner and its team-entry rule, and Manifest.engine_files / team_files / is_team_owned.

Link REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md), E-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md), D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md) and I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md), as relative links from each README. Write British English with no em dash.

### <a id="k25"></a>K25: Command: hscaffold own add and own remove

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K07](#k07), [K24](#k24) | [K32](#k32) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/lifecycle/own.py`
- `src/hscaffold/command/hscaffold.py`

**Done when:** `uv run pytest tests/command -n 2` and `uv run pytest tests/convention -n 2` pass, `uv run mypy src/hscaffold/command` reports no new error, and `uv run hscaffold own --help` lists add and remove.

**Brief:**

Create OwnCommand, the Typer group `own` with `add <path>` and `remove <path>`, and register it in src/hscaffold/command/hscaffold.py beside UninstallCommand. This applies REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, criterion 5) and BR-F2-08 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md, Configurable). Follow AGENT.md's top section: Typer only in command/, a command class holds no logic (no branch, loop, try, with or comprehension) and calls the module. Copy the group pattern of src/hscaffold/command/rule/rule.py (register with add_typer). command/lifecycle/ then holds five Python files, which is the limit. K07's tests in tests/command/lifecycle/test_own.py must pass.

Interface (the tests and the code meet on it): Module src/hscaffold/module/lifecycle/own/own.py (new):
- class OwnFlow(LifecycleFlow of hscaffold.module.lifecycle.flow): the flow behind hscaffold own add and own remove, at project scope only.
- COMMAND: ClassVar[str] = "own"; ADD_QUESTION: ClassVar[str] = "Mark {path} team-owned?"; REMOVE_QUESTION: ClassVar[str] = "Take {path} out of the manifest? The file stays."; ADD_LINE: ClassVar[str] = "+ team-owned  {path}  {kind}"; REMOVE_LINE: ClassVar[str] = "- team-owned  {path}"; UNCHANGED: ClassVar[str] = "{path} is already team-owned."
- def __init__(self, roots: ScopeRoots, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None: calls super().__init__(roots, AiToolScope.PROJECT, console).
- def add(self, path: str) -> ExitCode: the steps, in order:
  1. OwnRepositoryGuard().check(roots.project).
  2. Load harness.yaml (LifecycleFlow._load_config) and read the manifest (SEOwnNotInstalled when there is none).
  3. folders and exceptions = ToolFolderSet(lookup).folders/exceptions(config, AiToolScope.PROJECT).
  4. OwnedEntry().normalise then check (raising SEOwnPathGenerated, SEOwnPathNotInToolFolder); SEOwnPathMissing when no file is there.
  5. A team-owned entry with the same hash prints UNCHANGED and returns SUCCESS, writing nothing.
  6. Scan the bytes with SafetyScan(console).scan and show each question with SafetyScan.display, then print ADD_LINE.
  7. Ask WriteApproval(console, False).confirm(ADD_QUESTION):
     - YES saves the manifest with the OwnedEntry.build entry (replacing a stale team entry of that path) through ManifestFile().save and returns SUCCESS;
     - NO returns SUCCESS and writes nothing;
     - UNATTENDED returns FAILURE and writes nothing.
- def remove(self, path: str) -> ExitCode: guard, then manifest, then normalise. SEOwnPathNotOwned unless the entry is team-owned. Prints REMOVE_LINE, then asks WriteApproval.confirm(REMOVE_QUESTION): YES saves the manifest without the entry and leaves the file; NO and UNATTENDED behave as in add.
- Both raise SEOwnError subclasses (hscaffold.module.lifecycle.own.exception), SELifecycleConfigRefused and SELifecycleDogfoodingOff.
Module src/hscaffold/command/lifecycle/own.py (new):
- class OwnCommand(LifecycleCommand of hscaffold.command.lifecycle.lifecycle): NAME = "own"; HELP = "Mark a file of an AI tool's folder team-owned, or take it out of the manifest."; ADD_HELP; REMOVE_HELP; PATH_HELP (ClassVar[str] each).
- def __init__(self, logger: Optional[Logger] = None) -> None
- def callback(self) -> Callable[..., None]: the bound add.
- def register(self, app: typer.Typer) -> None: a typer.Typer group named "own" (no_args_is_help=True) with the commands "add" -> self.add and "remove" -> self.remove, added with app.add_typer, as command/rule/rule.py does.
- def add(self, ctx: typer.Context, path: Annotated[str, typer.Argument(help=OwnCommand.PATH_HELP)]) -> None: code = OwnFlow(self._roots()).add(path); self._leave(ctx, code).
- def remove(self, ctx: typer.Context, path: Annotated[str, typer.Argument(help=OwnCommand.PATH_HELP)]) -> None: the same with remove.
- The class holds no logic. src/hscaffold/command/hscaffold.py registers OwnCommand().register(app) beside UninstallCommand.

### <a id="k26"></a>K26: Upgrade: re-scan changed team files and ask about a team-owned clash

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K08](#k08), [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19), [K20](#k20), [K21](#k21) | [K30](#k30), [K32](#k32) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/upgrade/upgrade.py`

**Done when:** `uv run pytest tests/module/lifecycle/upgrade -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/lifecycle/upgrade` reports no new error.

**Brief:**

Change Upgrade so that a team-owned file is never written or removed. A changed team file is scanned again and its findings asked about at the upgrade, in a terminal. A team-owned path that a newer template starts to generate is asked about with the same question as a name clash at adoption, through NameClashResolver: rename (recommended, the default with --yes), keep as override, or replace after a backup. With no terminal and no --yes, nothing is written. This applies REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, criteria 2, 3 and 7), BR-F2-07 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md), UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), S-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md) and the reliability budget (docs/specs/05-non-functional/reliability-and-repeatability.md#measure). K08's tests in tests/module/lifecycle/upgrade/upgrade/team and clash must pass, and every other upgrade test stays green. Keep the class's banners and its sync-before-async order. If the class would hold too much, move a helper into a new file only after the person approves the plan change: list it under blocked_by instead (TKT-19). This file lies outside the roadmap's paths for T9.38.

Interface (the tests and the code meet on it): Module src/hscaffold/module/lifecycle/upgrade/diff/diff.py, class UpgradeDiff (signatures unchanged):
- TEAM_OWNED: ClassVar[str] = "team-owned, kept"; TEAM_CLASH: ClassVar[str] = "team-owned, the harness now writes this path".
- compare(self, scope: AiToolScope, files: Sequence[Tuple[ManagedFile, bytes]], overrides: OverrideReport, manifest: Optional[Manifest], engine_to: str) -> ChangePreview:
  - a team-owned entry that is not rendered gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_OWNED), never REMOVED or DRIFTED;
  - a rendered path whose entry is team-owned gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_CLASH) when the disk differs from the render, and UNCHANGED when it is byte-identical;
  - everything else is unchanged.
Module src/hscaffold/module/lifecycle/upgrade/preview/preview.py, class UpgradePreview (signatures unchanged): its word and line-kind maps gain ChangeKind.KEPT -> "kept" and LineKind.INFORMATION. display(preview) prints one line per change of preview.kept (word, path, reason) after the pending changes, and after the up-to-date line when the preview is up to date.
Module src/hscaffold/module/lifecycle/upgrade/upgrade.py, class Upgrade (constructor and public signatures unchanged; upgrade() -> ExitCode):
- For each scope, after reading the manifest and unless dry_run: manifest = OwnedFileReview(root, console).review(manifest), saved with ManifestFile().save when it differs (REQ-T07-10 criterion 3, asked at the next upgrade).
- clashes = [c for c in NameClashResolver(root, console).find(files, manifest, folders) if manifest.is_team_owned(c.path)], with folders = ToolFolderSet(self.lookup).folders(config, scope). A clash path is left out of the batch unless it is resolved.
- When there are clashes and it is no dry run, resolver.ask(clashes, assume_yes) is asked before WRITE_QUESTION. None means no file is written for those paths. Otherwise, by choice:
  - RENAME: move(), the old team entry dropped, and an OwnedEntry().build entry saved for each moved path; the harness's file is written. A line "Renamed {path} to {renamed_to}." is printed.
  - OVERRIDE: move() copies the file into the overrides folder, the team entry is dropped, and the path is written from batch().
  - REPLACE: BackupFolder(root).save([path], stamp), the team entry is dropped, and the harness's file is written.
- Team-owned files are never removed or written otherwise. A second run on the same input changes no file and not the manifest.
Uses: OwnedFileReview (hscaffold.engine.managed.drift.owned.owned), NameClashResolver (hscaffold.module.lifecycle.own.clash.clash), ToolFolderSet (hscaffold.module.lifecycle.own.folder.folder), OwnedEntry (hscaffold.module.lifecycle.own.entry.entry), ClashChoice and NameClash (hscaffold.model.module.lifecycle.own.clash), and ManifestEntry.owner / Manifest.team_files / engine_files / is_team_owned (hscaffold.model.engine.managed.manifest).

### <a id="k30"></a>K30: Adoption: mark the team's files team-owned and ask about name clashes

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K11](#k11), [K20](#k20), [K22](#k22), [K26](#k26), [K27](#k27), [K28](#k28), [K29](#k29) | [K33](#k33) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/install/install.py`

**Done when:** `uv run pytest tests/module/adoption/install -n 2`, `uv run pytest tests/module/lifecycle -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/adoption` reports no new error.

**Brief:**

Wire the team-owned files and the name clashes into AdoptionInstall:
- The files of a chosen tool's folder that the harness does not generate, that are no exception and do not clash are scanned, shown "kept, team-owned" and, once confirmed, listed team-owned.
- A team rule file whose rules were all adopted is offered for removal after its backup, keep first.
- A file with the name of a harness file and other bytes is asked about: rename (recommended, first, applied with --yes), keep as override (the report names the hidden command) or replace (backup and hash check first).
- With no terminal and no --yes, nothing is written and the preview lists each clash.
- The report lists each clash, its choice and the team-owned files.

This applies BR-F2-07 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md), BR-F2-08 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md), UC-F2-07 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md, alternative flows 5 and 7), BR-F2-01 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), E-F2-03 (docs/specs/02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md), S-F2-03 (docs/specs/02-functional/f02-project-adoption/screens/s-f2-03-adoption-report.md), REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md) and the platforms budget (docs/specs/05-non-functional/platforms.md#measure). K11's tests must pass, the end-to-end journey included, and every other test of tests/module/adoption/install stays green. If install() grows past what one method should hold, split it into private helpers under the Internal banner, async after sync (CLAUDE.md, Class layout).

Interface (the tests and the code meet on it): Module src/hscaffold/module/adoption/install/install.py, class AdoptionInstall (constructor unchanged; install() -> ExitCode, async; render(config) and preview(files, config_text, backup) keep their signatures):
- CLASH_REASON: ClassVar[str] = "name clash: rename to {renamed_to}, keep as an override, or replace".
- After render(config): folders = ToolFolderSet(AdapterLookup(registry)).folders(config, AiToolScope.PROJECT) and exceptions = ...exceptions(config, AiToolScope.PROJECT).
- clashes = NameClashResolver(state.root, console).find(files, ManifestFile().read(state.root), folders).
- team = OwnedFileSearch(state.root).find(folders, exceptions, [the rendered paths and harness.yaml], [clash paths]). Global scope is never searched.
- The preview gains the KEPT changes of OwnedFileSearch.changes(team), and one FileChange(kind=ChangeKind.KEPT, reason=CLASH_REASON.format(renamed_to=...)) per clash. Then RuleFileRetirement(console).candidates(team, state.rules) is shown.
- "Nothing to change" is printed only when the preview is up to date and there is no clash and no team file that is not yet team-owned.
- After the preview and the dry-run stop, the clashes are asked: resolver.ask(clashes, options.assume_yes). None means nothing is written, the preview has listed each clash, and the result is ExitCode.FAILURE. Then WriteApproval asks QUESTION as today.
- On YES, in order:
  1. back up the CHANGED files and the REPLACE clashes (InstallBackup.copy, which checks the hash);
  2. the paths chosen by RuleFileRetirement.ask are backed up, deleted and not listed;
  3. renamed = resolver.move(clashes);
  4. batch = resolver.batch(files, clashes);
  5. team entries = OwnedEntry().build for each file of team and renamed, the ones left out by SafetyScan(console).review of those entries excluded;
  6. InstallWrite.write(batch, config_text, backups, owned=team entries).
- The AdoptionReport gets clashes=&lt;the chosen clashes> and team_owned=&lt;the paths listed team-owned, sorted>.
- Team files' bytes are never changed, except a rename (moved), an override (copied) or a replace (backed up) that the person chose.
Used downstream by the journey: Upgrade(roots, engine_version, scope=None, assume_yes=True).upgrade() -> ExitCode and Uninstall(roots, AiToolScope.PROJECT, assume_yes=True).uninstall() -> ExitCode both keep team-owned files. Doctor(...).diagnose() reports no drift for team-owned files, and fails only on unlisted files of the tool folders.
Uses: NameClashResolver, ToolFolderSet and OwnedEntry (hscaffold.module.lifecycle.own), OwnedFileSearch (hscaffold.module.adoption.install.team.team), RuleFileRetirement (hscaffold.module.adoption.install.retire.retire), and NameClash / ClashChoice (hscaffold.model.module.lifecycle.own.clash).

### <a id="k32"></a>K32: READMEs: the lifecycle module and models, the command and the rule budget

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K14](#k14), [K15](#k15), [K19](#k19), [K20](#k20), [K21](#k21), [K22](#k22), [K23](#k23), [K24](#k24), [K25](#k25), [K26](#k26), [K27](#k27) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/README.md`
- `src/hscaffold/model/module/lifecycle/README.md`
- `src/hscaffold/command/README.md`
- `src/hscaffold/module/rule/README.md`
- `docs/manual/f03-harness-lifecycle.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/lifecycle`, `... --folder src/hscaffold/model/module/lifecycle`, `... --folder src/hscaffold/command` and `... --folder src/hscaffold/module/rule` print nothing.

**Brief:**

Update the READMEs of the folders whose code changed (TKT-29, the `readme` skill), in the root README's shape, with their prose and Mermaid diagram, and draw no graph.
- src/hscaffold/module/lifecycle/README.md:
  - the new own/ package (OwnFlow, OwnedEntry, ToolFolderSet, NameClashResolver and the SEOwnError family);
  - the upgrade keeping team-owned files and asking about a clash;
  - the uninstall leaving them;
  - the doctor failing unlisted files and warning about changed team files.
- src/hscaffold/model/module/lifecycle/README.md: ChangeKind.KEPT, ChangePreview.kept, and NameClash with ClashChoice.
- src/hscaffold/command/README.md: `hscaffold own add <path>` and `own remove <path>` in the command table, with the use case column naming REQ-T07-10.
- src/hscaffold/module/rule/README.md: team-owned rule and instruction files counting towards the byte budget.

Link REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md), BR-F2-07 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md), UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), UC-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md), UC-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md) and BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), as relative links. Write British English with no em dash.

Manual page addendum (T9.38 verify stop, tests/layout/documentation/manual/help/test_coverage.py): docs/manual/f03-harness-lifecycle.md gets a new section `## Keep your own files team-owned`, placed just before `## Manage the workflow packs`. Its prose: a file that the team writes in the folder of an AI tool can be marked team-owned; the engine never rewrites it, removes it or reports it as drift. `hscaffold own add <path>` marks a file, and `hscaffold own remove <path>` takes it out of the manifest while the file itself stays. Both act on the project scope and ask before writing; with no terminal to confirm, they write nothing and fail. Then a `console` block holding `$ hscaffold own --help` and the real output of that command, run from the ticket's tree with `uv run hscaffold own --help` (copy it exactly, never write it from memory). Then the same `> **In a terminal:** the same help, with colour when the terminal supports it.` note the other sections of the page use, and a list: `add` marks a file team-owned, its only option is `--help`; `remove` takes a team-owned file out of the manifest and keeps the file, its only option is `--help`. Done when `uv run pytest tests/layout/documentation/manual -n 2` passes.

### <a id="k33"></a>K33: READMEs: the adoption module and models, and the configuration

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K12](#k12), [K15](#k15), [K28](#k28), [K29](#k29), [K30](#k30) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/README.md`
- `src/hscaffold/model/module/adoption/README.md`
- `src/hscaffold/conf/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/adoption`, `... --folder src/hscaffold/model/module/adoption` and `... --folder src/hscaffold/conf` print nothing.

**Brief:**

Update the READMEs of the folders whose code or data changed (TKT-29, the `readme` skill), in the root README's shape, with their prose and Mermaid diagram, and draw no graph.
- src/hscaffold/module/adoption/README.md:
  - the install's team-owned files: OwnedFileSearch, the scan, "kept, team-owned" in the preview, the manifest entries;
  - the rule file retirement;
  - the name clash question and its three choices with `-team` renames;
  - the report's new sections.
- src/hscaffold/model/module/adoption/README.md: AdoptionReport.clashes and team-owned.
- src/hscaffold/conf/README.md: the sections `team-file-kinds` and `adoption.rename-suffix` of app.yaml.

Link BR-F2-07 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md), BR-F2-08 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md), UC-F2-07 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md), E-F2-03 (docs/specs/02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md) and S-F2-03 (docs/specs/02-functional/f02-project-adoption/screens/s-f2-03-adoption-report.md), as relative links. Write British English with no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: the manifest's owner, team-owned entries and old manifests",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/engine/managed/manifest/entry/test_entry.py",
      "tests/model/engine/managed/manifest/entry/test_enums.py",
      "tests/model/engine/managed/manifest/test_manifest.py"
    ],
    "brief": "Write the failing tests of the manifest models' new owner (criteria 1 and 9 of REQ-T07-10: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md; E-F3-01: docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md; BR-F2-08: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md; UC-F2-07: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md; D61: docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). Extend tests/model/engine/managed/manifest/entry/test_entry.py and test_manifest.py, and add test_enums.py with one TestEnums class for ManifestOwner (the enum-tests convention). Cover the following:\n- An entry without `owner` reads as engine, and None also becomes engine.\n- `owner: team` with `tool: team` and `template: none` is valid and `is_team_owned`.\n- A team entry with another tool or template, or with an override, raises SEManifestEntryInvalidTeamEntry.\n- A bad owner (a number, `bot`, a bool) raises SEManifestEntryInvalidOwner.\n- `Manifest.engine_files`, `team_files` and `is_team_owned(path)`.\n- A manifest written before this ticket (no owner keys) validates unchanged.\n\nKeep the six model tests of AGENT.md (Tests) in TestManifestEntry. Follow AGENT.md: one Test<Subject> class per file, no `__init__.py`, tests named as sentences, specific exceptions, no mocks.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/model/engine/managed/manifest/entry/enums.py (new):\n- @unique class ManifestOwner(StrEnum): ENGINE = \"engine\", TEAM = \"team\" (sorted by name, both under Attributes:).\nModule src/hscaffold/model/engine/managed/manifest/entry/exception/manifest_entry_exceptions.py, re-exported by the package hscaffold.model.engine.managed.manifest.entry.exception in a sorted __all__:\n- class SEInvalidManifestEntryException(SEInvalidManagedFileException), first, unchanged.\n- class SEManifestEntryInvalidHash(SEInvalidManifestEntryException), unchanged.\n- class SEManifestEntryInvalidOwner(SEInvalidManifestEntryException): raised for an owner that is neither a ManifestOwner nor one of its values.\n- class SEManifestEntryInvalidTeamEntry(SEInvalidManifestEntryException): raised for a team-owned entry whose tool is not \"team\", whose template is not \"none\", or that has an override.\nModule src/hscaffold/model/engine/managed/manifest/entry/entry.py:\n- class ManifestEntry(ManagedFile): ClassVars HASH_PATTERN (unchanged), TEAM_TOOL: ClassVar[str] = \"team\", TEAM_TEMPLATE: ClassVar[str] = \"none\".\n- Fields: hash: str (unchanged); owner: ManifestOwner = Field(default=ManifestOwner.ENGINE, description=...).\n- @field_validator(\"owner\", mode=\"before\") def validate_owner(cls, value: JsonValue) -> ManifestOwner: None becomes ENGINE; a ManifestOwner, or its value once stripped, gives the member; anything else (bool and int included) raises SEManifestEntryInvalidOwner(\"Invalid owner: {value!r}.\", \"Must be one of engine, team.\").\n- @model_validator(mode=\"after\") def validate_team_entry(self) -> ManifestEntry: raises SEManifestEntryInvalidTeamEntry when owner is TEAM and tool != TEAM_TOOL, template != TEAM_TEMPLATE or override is not None.\n- @property def is_team_owned(self) -> bool: owner is TEAM.\n- An entry read from a manifest without an \"owner\" key is ENGINE (D47: an old manifest behaves as before).\nModule src/hscaffold/model/engine/managed/manifest/manifest.py:\n- class Manifest(BaseModel): fields, SUPPORTED_VERSIONS (1,) and CURRENT_VERSION 1 unchanged. entry(path) and is_managed(path) are unchanged, and is_managed is True for a team-owned entry too.\n- @property def engine_files(self) -> List[ManifestEntry]: the entries whose owner is ENGINE, in manifest order.\n- @property def team_files(self) -> List[ManifestEntry]: the entries whose owner is TEAM, in manifest order.\n- def is_team_owned(self, path: str) -> bool: True only when the entry whose path equals path exactly is team-owned.",
    "done_when": "`uv run pytest tests/model/engine/managed/manifest --collect-only -q` exits 0. The new tests fail only because ManifestOwner, `owner` and the new properties do not exist yet.",
    "interface": "Module src/hscaffold/model/engine/managed/manifest/entry/enums.py (new):\n- @unique class ManifestOwner(StrEnum): ENGINE = \"engine\", TEAM = \"team\" (sorted by name, both under Attributes:).\nModule src/hscaffold/model/engine/managed/manifest/entry/exception/manifest_entry_exceptions.py, re-exported by the package hscaffold.model.engine.managed.manifest.entry.exception in a sorted __all__:\n- class SEInvalidManifestEntryException(SEInvalidManagedFileException), first, unchanged.\n- class SEManifestEntryInvalidHash(SEInvalidManifestEntryException), unchanged.\n- class SEManifestEntryInvalidOwner(SEInvalidManifestEntryException): raised for an owner that is neither a ManifestOwner nor one of its values.\n- class SEManifestEntryInvalidTeamEntry(SEInvalidManifestEntryException): raised for a team-owned entry whose tool is not \"team\", whose template is not \"none\", or that has an override.\nModule src/hscaffold/model/engine/managed/manifest/entry/entry.py:\n- class ManifestEntry(ManagedFile): ClassVars HASH_PATTERN (unchanged), TEAM_TOOL: ClassVar[str] = \"team\", TEAM_TEMPLATE: ClassVar[str] = \"none\".\n- Fields: hash: str (unchanged); owner: ManifestOwner = Field(default=ManifestOwner.ENGINE, description=...).\n- @field_validator(\"owner\", mode=\"before\") def validate_owner(cls, value: JsonValue) -> ManifestOwner: None becomes ENGINE; a ManifestOwner, or its value once stripped, gives the member; anything else (bool and int included) raises SEManifestEntryInvalidOwner(\"Invalid owner: {value!r}.\", \"Must be one of engine, team.\").\n- @model_validator(mode=\"after\") def validate_team_entry(self) -> ManifestEntry: raises SEManifestEntryInvalidTeamEntry when owner is TEAM and tool != TEAM_TOOL, template != TEAM_TEMPLATE or override is not None.\n- @property def is_team_owned(self) -> bool: owner is TEAM.\n- An entry read from a manifest without an \"owner\" key is ENGINE (D47: an old manifest behaves as before).\nModule src/hscaffold/model/engine/managed/manifest/manifest.py:\n- class Manifest(BaseModel): fields, SUPPORTED_VERSIONS (1,) and CURRENT_VERSION 1 unchanged. entry(path) and is_managed(path) are unchanged, and is_managed is True for a team-owned entry too.\n- @property def engine_files(self) -> List[ManifestEntry]: the entries whose owner is ENGINE, in manifest order.\n- @property def team_files(self) -> List[ManifestEntry]: the entries whose owner is TEAM, in manifest order.\n- def is_team_owned(self, path: str) -> bool: True only when the entry whose path equals path exactly is team-owned.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: the KEPT change kind and the preview's kept changes",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/lifecycle/change/test_enums.py",
      "tests/model/module/lifecycle/preview/test_preview.py"
    ],
    "brief": "Write the failing tests of the new change kind KEPT, which the upgrade and uninstall previews show for a team-owned file (criterion 2 of REQ-T07-10: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md; S-F3-01: docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md; UC-F3-01: docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md). Extend TestEnums with KEPT and its sorted place. Extend TestChangePreview with three tests:\n- `kept` lists the KEPT changes in order.\n- A KEPT change is neither pending nor drifted.\n- A preview of only KEPT and UNCHANGED changes is up to date.\n\nFollow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/model/module/lifecycle/change/enums.py: ChangeKind(StrEnum) gains KEPT = \"kept\". The members stay sorted by name: ADDED, CHANGED, DRIFTED, KEPT, ORPHAN, REMOVED, UNCHANGED. The Attributes: docstring lists KEPT as a file the engine leaves as it is because the team owns it.\nModule src/hscaffold/model/module/lifecycle/preview/preview.py: ChangePreview gains @property def kept(self) -> List[FileChange]: the changes of kind KEPT, in order. pending (ADDED, CHANGED, REMOVED), drifted, orphans, unchanged_count and is_up_to_date are unchanged. A KEPT change is neither pending nor drifted, so a preview of only KEPT and UNCHANGED changes is up to date.",
    "done_when": "`uv run pytest tests/model/module/lifecycle/change tests/model/module/lifecycle/preview --collect-only -q` exits 0. The new tests fail only because KEPT and `kept` do not exist yet.",
    "interface": "Module src/hscaffold/model/module/lifecycle/change/enums.py: ChangeKind(StrEnum) gains KEPT = \"kept\". The members stay sorted by name: ADDED, CHANGED, DRIFTED, KEPT, ORPHAN, REMOVED, UNCHANGED. The Attributes: docstring lists KEPT as a file the engine leaves as it is because the team owns it.\nModule src/hscaffold/model/module/lifecycle/preview/preview.py: ChangePreview gains @property def kept(self) -> List[FileChange]: the changes of kind KEPT, in order. pending (ADDED, CHANGED, REMOVED), drifted, orphans, unchanged_count and is_up_to_date are unchanged. A KEPT change is neither pending nor drifted, so a preview of only KEPT and UNCHANGED changes is up to date.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: the NameClash model and the adoption report's clashes and team-owned files",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/lifecycle/own/clash/test_clash.py",
      "tests/model/module/lifecycle/own/clash/test_enums.py",
      "tests/model/module/adoption/report/test_report.py"
    ],
    "brief": "Write the failing tests of the clash model and of the report fields that list each clash and its choice (BR-F2-07: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md; E-F2-03: docs/specs/02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md; BR-F2-08: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md; UC-F2-07: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md).\n- TestNameClash gets the six model tests of AGENT.md: rename is the default; each bad path, renamed-to, choice and hidden-command raises its own exception; the same path twice raises SENameClashSamePath; the round trip goes through the kebab-case keys.\n- TestEnums covers ClashChoice.\n- TestAdoptionReport gets new tests: `clashes` and `team-owned` default to empty lists, round-trip, and are refused with their own exceptions.\n\nFollow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/model/module/lifecycle/own/clash/enums.py (new): @unique class ClashChoice(StrEnum): OVERRIDE = \"override\", RENAME = \"rename\", REPLACE = \"replace\" (sorted by name).\nModule src/hscaffold/model/module/lifecycle/own/clash/exception/name_clash_exceptions.py (new), re-exported by the package hscaffold.model.module.lifecycle.own.clash.exception in a sorted __all__:\n- class SEInvalidNameClashException(SEInvalidModelException, imported from the package hscaffold.core.exception), first.\n- Then SENameClashInvalidChoice, SENameClashInvalidHiddenCommand, SENameClashInvalidPath, SENameClashInvalidRenamedTo and SENameClashSamePath, each subclassing SEInvalidNameClashException, sorted by name.\nModule src/hscaffold/model/module/lifecycle/own/clash/clash.py (new):\n- class NameClash(BaseModel): model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True).\n- path: str: the path of the team's file, which is also the harness's, relative to the scope root with \"/\". validate_path(mode=\"before\") strips it and raises SENameClashInvalidPath for a non-string or empty value, a backslash, an absolute or drive path, or an empty, \".\" or \"..\" segment.\n- renamed_to: str (key \"renamed-to\"): the final path the team's file takes on a rename, shown in the preview. Same rules; SENameClashInvalidRenamedTo.\n- choice: ClashChoice = ClashChoice.RENAME: None becomes RENAME; a member or its value gives the member; else SENameClashInvalidChoice.\n- hidden_command: Optional[str] = None (key \"hidden-command\"): the harness command that a kept override hides. None stays None; a non-empty string is stripped; else SENameClashInvalidHiddenCommand.\n- @model_validator(mode=\"after\") def validate_distinct_paths(self) -> NameClash: raises SENameClashSamePath when renamed_to equals path.\nModule src/hscaffold/model/module/adoption/report/report.py: AdoptionReport gains\n- clashes: List[NameClash] = Field(default_factory=list): each name clash and its choice (E-F2-03). validate_clashes(mode=\"before\") turns None into [] and raises SEAdoptionReportInvalidClashes when the value is no list.\n- team_owned: List[str] = Field(default_factory=list) (key \"team-owned\"): the files listed team-owned, relative with \"/\". validate_team_owned(mode=\"before\") turns None into [] and raises SEAdoptionReportInvalidTeamOwned for a non-list, or an item that is no non-empty string or that holds a backslash.\n- SEAdoptionReportInvalidClashes and SEAdoptionReportInvalidTeamOwned subclass the report's base exception, the first class of src/hscaffold/model/module/adoption/report/exception/adoption_report_exceptions.py. They are sorted by name in that file and re-exported in the package's sorted __all__.",
    "done_when": "`uv run pytest tests/model/module/lifecycle/own tests/model/module/adoption/report --collect-only -q` exits 0. The new tests fail only because the models and fields do not exist yet.",
    "interface": "Module src/hscaffold/model/module/lifecycle/own/clash/enums.py (new): @unique class ClashChoice(StrEnum): OVERRIDE = \"override\", RENAME = \"rename\", REPLACE = \"replace\" (sorted by name).\nModule src/hscaffold/model/module/lifecycle/own/clash/exception/name_clash_exceptions.py (new), re-exported by the package hscaffold.model.module.lifecycle.own.clash.exception in a sorted __all__:\n- class SEInvalidNameClashException(SEInvalidModelException, imported from the package hscaffold.core.exception), first.\n- Then SENameClashInvalidChoice, SENameClashInvalidHiddenCommand, SENameClashInvalidPath, SENameClashInvalidRenamedTo and SENameClashSamePath, each subclassing SEInvalidNameClashException, sorted by name.\nModule src/hscaffold/model/module/lifecycle/own/clash/clash.py (new):\n- class NameClash(BaseModel): model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True).\n- path: str: the path of the team's file, which is also the harness's, relative to the scope root with \"/\". validate_path(mode=\"before\") strips it and raises SENameClashInvalidPath for a non-string or empty value, a backslash, an absolute or drive path, or an empty, \".\" or \"..\" segment.\n- renamed_to: str (key \"renamed-to\"): the final path the team's file takes on a rename, shown in the preview. Same rules; SENameClashInvalidRenamedTo.\n- choice: ClashChoice = ClashChoice.RENAME: None becomes RENAME; a member or its value gives the member; else SENameClashInvalidChoice.\n- hidden_command: Optional[str] = None (key \"hidden-command\"): the harness command that a kept override hides. None stays None; a non-empty string is stripped; else SENameClashInvalidHiddenCommand.\n- @model_validator(mode=\"after\") def validate_distinct_paths(self) -> NameClash: raises SENameClashSamePath when renamed_to equals path.\nModule src/hscaffold/model/module/adoption/report/report.py: AdoptionReport gains\n- clashes: List[NameClash] = Field(default_factory=list): each name clash and its choice (E-F2-03). validate_clashes(mode=\"before\") turns None into [] and raises SEAdoptionReportInvalidClashes when the value is no list.\n- team_owned: List[str] = Field(default_factory=list) (key \"team-owned\"): the files listed team-owned, relative with \"/\". validate_team_owned(mode=\"before\") turns None into [] and raises SEAdoptionReportInvalidTeamOwned for a non-list, or an item that is no non-empty string or that holds a backslash.\n- SEAdoptionReportInvalidClashes and SEAdoptionReportInvalidTeamOwned subclass the report's base exception, the first class of src/hscaffold/model/module/adoption/report/exception/adoption_report_exceptions.py. They are sorted by name in that file and re-exported in the package's sorted __all__.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: the manifest file, the generation and the overrides with team-owned files",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/managed/file/manifest/test_file.py",
      "tests/engine/managed/generation/test_generation.py",
      "tests/engine/managed/override/override/test_team.py"
    ],
    "brief": "Write the failing engine tests for REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md: criteria 1, 8 and 9, and the measure \"Team-owned files changed or removed by an engine command: 0\"). Also apply E-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md), UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md) and I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md: \"An override of a team-owned file is refused\").\n- In test_file.py, ManifestFile.to_json:\n  - leaves out `owner` for an engine entry, so an old manifest parsed and saved again is the same bytes and `save` returns False;\n  - writes `\"owner\": \"team\"` for a team entry;\n  - a team entry round-trips.\n- In test_generation.py, Generation.generate:\n  - leaves a team-owned file's bytes and entry unchanged when the batch holds its path;\n  - keeps team-owned entries that are not in the batch.\n- In the new tests/engine/managed/override/override/test_team.py (one TestTeamOwnedOverride class, reusing helpers.py and conftest.py of that folder):\n  - `read()` of a team-owned target with an override file raises SEOverrideInvalid, and the cause and action match TEAM_OWNED_CAUSE and TEAM_OWNED_ACTION;\n  - without an override file it returns None;\n  - `refused()` lists the team-owned targets;\n  - such a target is no orphan.\n\nUse real files in tmp_path, no mocks.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/engine/managed/file/manifest/manifest.py, class ManifestFile, signatures unchanged:\n- to_json(self, manifest: Manifest) -> str: an entry whose owner is ManifestOwner.ENGINE is written without the \"owner\" key, and a team-owned entry with \"owner\": \"team\". So a manifest with no team-owned entry is written byte for byte as before this ticket. Keys stay sorted and entries sorted by path.\n- parse/read/save are unchanged. An entry without \"owner\" reads as engine.\nModule src/hscaffold/engine/managed/generation/generation.py, class Generation, signatures unchanged:\n- generate(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest: a file of the batch whose path is team-owned in the manifest on disk is never written, and its team-owned entry is kept unchanged. This is logged at WARNING and never raised. Team-owned entries not in the batch are kept as they are. Everything else is unchanged.\nModule src/hscaffold/engine/managed/override/override.py, class OverrideFolder:\n- __init__(self, root: Path, folder: Optional[str] = None, comment_styles: Optional[Mapping[str, CommentStyle]] = None, app_config: Optional[AppConfigFile] = None, team_owned: Optional[Iterable[str]] = None, logger: Optional[Logger] = None) -> None. New attribute team_owned (FrozenSet[str]): the team-owned paths of the scope, backslashes read as \"/\".\n- TEAM_OWNED_CAUSE: ClassVar[str] = \"The override of {path} targets a team-owned file.\"\n- TEAM_OWNED_ACTION: ClassVar[str] = \"The team edits its own file directly: move the change into {path} and remove the override.\"\n- read(self, target: str) -> Optional[Override]: when the normalised target is team-owned and its override file exists, logs at ERROR and raises SEOverrideInvalid(TEAM_OWNED_CAUSE.format(path=target), TEAM_OWNED_ACTION.format(path=target)). Without an override file it returns None. Everything else is unchanged.\n- refused(self) -> List[str]: the targets of targets() that are team-owned, sorted.\n- orphans(self, generated: Iterable[str]) -> List[str]: unchanged, except that a team-owned target is never an orphan (refused() reports it).\n- merge_all is unchanged: a team-owned rendered path whose override is refused lands in the report's skipped.",
    "done_when": "`uv run pytest tests/engine/managed/file/manifest tests/engine/managed/generation/test_generation.py tests/engine/managed/override/override --collect-only -q` exits 0. The new tests fail only for the missing behaviour.",
    "interface": "Module src/hscaffold/engine/managed/file/manifest/manifest.py, class ManifestFile, signatures unchanged:\n- to_json(self, manifest: Manifest) -> str: an entry whose owner is ManifestOwner.ENGINE is written without the \"owner\" key, and a team-owned entry with \"owner\": \"team\". So a manifest with no team-owned entry is written byte for byte as before this ticket. Keys stay sorted and entries sorted by path.\n- parse/read/save are unchanged. An entry without \"owner\" reads as engine.\nModule src/hscaffold/engine/managed/generation/generation.py, class Generation, signatures unchanged:\n- generate(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest: a file of the batch whose path is team-owned in the manifest on disk is never written, and its team-owned entry is kept unchanged. This is logged at WARNING and never raised. Team-owned entries not in the batch are kept as they are. Everything else is unchanged.\nModule src/hscaffold/engine/managed/override/override.py, class OverrideFolder:\n- __init__(self, root: Path, folder: Optional[str] = None, comment_styles: Optional[Mapping[str, CommentStyle]] = None, app_config: Optional[AppConfigFile] = None, team_owned: Optional[Iterable[str]] = None, logger: Optional[Logger] = None) -> None. New attribute team_owned (FrozenSet[str]): the team-owned paths of the scope, backslashes read as \"/\".\n- TEAM_OWNED_CAUSE: ClassVar[str] = \"The override of {path} targets a team-owned file.\"\n- TEAM_OWNED_ACTION: ClassVar[str] = \"The team edits its own file directly: move the change into {path} and remove the override.\"\n- read(self, target: str) -> Optional[Override]: when the normalised target is team-owned and its override file exists, logs at ERROR and raises SEOverrideInvalid(TEAM_OWNED_CAUSE.format(path=target), TEAM_OWNED_ACTION.format(path=target)). Without an override file it returns None. Everything else is unchanged.\n- refused(self) -> List[str]: the targets of targets() that are team-owned, sorted.\n- orphans(self, generated: Iterable[str]) -> List[str]: unchanged, except that a team-owned target is never an orphan (refused() reports it).\n- merge_all is unchanged: a team-owned rendered path whose override is refused lands in the report's skipped.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: the tool folder's way out and the review of changed team-owned files",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/managed/drift/folder/test_folder.py",
      "tests/engine/managed/drift/owned/test_owned.py"
    ],
    "brief": "Write the failing drift tests of REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md: criteria 3 and 4). Also apply UC-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md), REQ-T13-08 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md) and REQ-T08-06 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md).\n- In test_folder.py:\n  - a team-owned path passed in `managed` is never reported;\n  - an unlisted file is reported with UNMANAGED_DETAIL;\n  - `fix(path)` names both `hscaffold own add <path>` and `.hscaffold/overrides/`.\n- In the new tests/engine/managed/drift/owned/test_owned.py (one TestOwnedFileReview class):\n  - `changed()` lists only team entries whose bytes differ, and skips missing and engine files;\n  - `findings()` finds a network call planted in a team hook or skill file;\n  - `record()` updates only the given team paths' hash;\n  - `review()` records at once a changed file without findings;\n  - with a terminal answering yes, it records a file with findings; answering no keeps the old hash;\n  - with no terminal, it records nothing and prints each finding as a warning;\n  - no method writes a file.\n\nUse the console stand-ins of the existing tests (see tests/engine/managed/generation/scan/) and real files in tmp_path.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/engine/managed/drift/folder/folder.py, class ToolFolder (constructor unchanged: root: Path, folders: Sequence[str], managed: Iterable[str], exceptions: Sequence[str], logger: Optional[Logger] = None):\n- UNMANAGED_DETAIL: ClassVar[str] = \"neither managed, team-owned nor an exception\"\n- WAYS_OUT: ClassVar[str] = \"Mark it team-owned with hscaffold own add {path}, or move it to .hscaffold/overrides/ when it changes a managed file.\"\n- `managed` holds every path of the manifest, team-owned ones included, so a team-owned file is never reported.\n- def fix(self, path: str) -> str: WAYS_OUT formatted with path.\n- unmanaged() -> List[str] and report() -> DriftReport are unchanged in shape. report() gives one DriftState.DRIFTED finding per unmanaged path, with detail UNMANAGED_DETAIL.\nModule src/hscaffold/engine/managed/drift/owned/owned.py (new):\n- class OwnedFileReview: compares the team-owned files of a manifest with their recorded hash, scans the changed ones, and asks about their findings.\n- RECORD_QUESTION: ClassVar[str] = \"Keep {path} team-owned with its new content?\"\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, scan: Optional[SafetyScan] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n- def changed(self, manifest: Manifest) -> List[Tuple[ManifestEntry, bytes]]: the team-owned entries (manifest.team_files) whose file exists and whose TextFile digest differs from the entry's hash, each with its bytes, sorted by path. A missing or unreadable team file is skipped and logged at WARNING, never raised.\n- def findings(self, manifest: Manifest) -> List[SafetyScanFinding]: SafetyScan.scan_batch of changed(manifest).\n- def record(self, manifest: Manifest, paths: Sequence[str]) -> Manifest: a copy of the manifest whose team-owned entries of these paths carry the hash of the file now on disk. Other entries are unchanged.\n- def review(self, manifest: Manifest) -> Manifest: a changed file with no finding is recorded. For each changed file with findings, its questions (SafetyScan.questions) are shown with SafetyScan.display, then ConfirmPrompt(console, RECORD_QUESTION.format(path=...), \"--yes\", default=False).ask() is asked:\n  - YES records its hash;\n  - NO keeps the old hash, so it is asked again next time;\n  - UNATTENDED prints each of its questions with SafetyScan.display_warning and records nothing for it.\n  Returns the manifest to save. It writes no file.\nImports: SafetyScan from hscaffold.engine.managed.generation.scan.scan, SafetyScanFinding from hscaffold.model.engine.managed.safety.scan.finding.finding, TextFile from hscaffold.core.file.text.text, ConfirmPrompt from hscaffold.core.terminal.prompt.confirm, ConfirmAnswer from hscaffold.core.terminal.prompt.enums.\nDriftCheck in src/hscaffold/engine/managed/drift/drift.py is unchanged: its callers pass only the engine entries.",
    "done_when": "`uv run pytest tests/engine/managed/drift --collect-only -q` exits 0. The new tests fail only because `fix`, the new texts and OwnedFileReview do not exist yet.",
    "interface": "Module src/hscaffold/engine/managed/drift/folder/folder.py, class ToolFolder (constructor unchanged: root: Path, folders: Sequence[str], managed: Iterable[str], exceptions: Sequence[str], logger: Optional[Logger] = None):\n- UNMANAGED_DETAIL: ClassVar[str] = \"neither managed, team-owned nor an exception\"\n- WAYS_OUT: ClassVar[str] = \"Mark it team-owned with hscaffold own add {path}, or move it to .hscaffold/overrides/ when it changes a managed file.\"\n- `managed` holds every path of the manifest, team-owned ones included, so a team-owned file is never reported.\n- def fix(self, path: str) -> str: WAYS_OUT formatted with path.\n- unmanaged() -> List[str] and report() -> DriftReport are unchanged in shape. report() gives one DriftState.DRIFTED finding per unmanaged path, with detail UNMANAGED_DETAIL.\nModule src/hscaffold/engine/managed/drift/owned/owned.py (new):\n- class OwnedFileReview: compares the team-owned files of a manifest with their recorded hash, scans the changed ones, and asks about their findings.\n- RECORD_QUESTION: ClassVar[str] = \"Keep {path} team-owned with its new content?\"\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, scan: Optional[SafetyScan] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n- def changed(self, manifest: Manifest) -> List[Tuple[ManifestEntry, bytes]]: the team-owned entries (manifest.team_files) whose file exists and whose TextFile digest differs from the entry's hash, each with its bytes, sorted by path. A missing or unreadable team file is skipped and logged at WARNING, never raised.\n- def findings(self, manifest: Manifest) -> List[SafetyScanFinding]: SafetyScan.scan_batch of changed(manifest).\n- def record(self, manifest: Manifest, paths: Sequence[str]) -> Manifest: a copy of the manifest whose team-owned entries of these paths carry the hash of the file now on disk. Other entries are unchanged.\n- def review(self, manifest: Manifest) -> Manifest: a changed file with no finding is recorded. For each changed file with findings, its questions (SafetyScan.questions) are shown with SafetyScan.display, then ConfirmPrompt(console, RECORD_QUESTION.format(path=...), \"--yes\", default=False).ask() is asked:\n  - YES records its hash;\n  - NO keeps the old hash, so it is asked again next time;\n  - UNATTENDED prints each of its questions with SafetyScan.display_warning and records nothing for it.\n  Returns the manifest to save. It writes no file.\nImports: SafetyScan from hscaffold.engine.managed.generation.scan.scan, SafetyScanFinding from hscaffold.model.engine.managed.safety.scan.finding.finding, TextFile from hscaffold.core.file.text.text, ConfirmPrompt from hscaffold.core.terminal.prompt.confirm, ConfirmAnswer from hscaffold.core.terminal.prompt.enums.\nDriftCheck in src/hscaffold/engine/managed/drift/drift.py is unchanged: its callers pass only the engine entries.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: own errors, owned entries, tool folder sets and the name clash resolver",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/lifecycle/own/exception/test_own_errors.py",
      "tests/module/lifecycle/own/entry/test_entry.py",
      "tests/module/lifecycle/own/folder/test_folder.py",
      "tests/module/lifecycle/own/clash/test_clash.py"
    ],
    "brief": "Write the failing tests of the building blocks of module/lifecycle/own/. They cover:\n- REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md), criteria 1, 6 and 7;\n- BR-F2-07 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md), every row of its Examples table;\n- BR-F2-08 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md);\n- REQ-T13-04 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md);\n- UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md).\n\nTests by file:\n- test_own_errors.py: every error subclasses SEOwnError and SELifecycleError, with its exit code.\n- test_entry.py (OwnedEntry):\n  - normalise turns backslashes into \"/\" and refuses absolute, drive or \"..\" paths;\n  - check refuses an engine entry and an exception, with the override folder in the action, and a path outside every tool folder;\n  - kind_of maps skills/agents/commands/hooks/rules from the `team-file-kinds` section of conf/app.yaml, falling back to its default;\n  - build gives owner team, tool team, template none and the sha256 of the bytes.\n- test_folder.py (ToolFolderSet): the folders and exceptions of the chosen tools at a scope, each once, and none for an adapter that does not declare the scope. Use the real adapters through AdapterLookup with a harness.yaml configuration choosing claude-code.\n- test_clash.py (NameClashResolver):\n  - find gives a clash for a team `.claude/skills/board/SKILL.md` with other bytes, none for identical bytes, none outside the tool folders, and none for an engine entry;\n  - renamed gives `board-team`, then `board-team-2` when taken, and `planner-team.md` for a file with no entity folder;\n  - hidden_command is set for a skill or command;\n  - ask with --yes chooses rename without a question; with a terminal it asks rename first, then override, then replace; with no terminal and no --yes it returns None;\n  - move renames the whole folder (rename), copies to `.hscaffold/overrides/<path>` (override), or moves nothing (replace);\n  - batch gives an override clash the team's bytes and `override` set.\n\nUse real files, no mocks.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/lifecycle/own/exception/own_errors.py (new), re-exported by the package hscaffold.module.lifecycle.own.exception in a sorted __all__, base class first:\n- class SEOwnError(SELifecycleError of hscaffold.module.lifecycle.exception): base class for every error raised while marking or unmarking a team-owned file; EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.\n- class SEOwnClashUnmovable(SEOwnError): a clashing file cannot be renamed or copied; EXIT_CODE = ExitCode.FAILURE.\n- class SEOwnNotInstalled(SEOwnError): the scope has no manifest.\n- class SEOwnPathGenerated(SEOwnError): the path is a managed file, an exception or a personal settings file. Its action names the overrides folder \".hscaffold/overrides/\" as the way to change it.\n- class SEOwnPathInvalid(SEOwnError): absolute, with a drive, or with an empty, \".\" or \"..\" segment.\n- class SEOwnPathMissing(SEOwnError): no file at the path.\n- class SEOwnPathNotInToolFolder(SEOwnError): the path is in no folder of a chosen tool.\n- class SEOwnPathNotOwned(SEOwnError): the path is not a team-owned entry.\nModule src/hscaffold/module/lifecycle/own/entry/entry.py (new):\n- class OwnedEntry: SECTION: ClassVar[str] = \"team-file-kinds\"; FOLDERS_KEY: ClassVar[str] = \"folders\"; DEFAULT_KEY: ClassVar[str] = \"default\".\n- def __init__(self, app_config: Optional[AppConfigFile] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n- def normalise(self, path: str) -> str: backslashes read as \"/\", and a leading \"./\" dropped. Raises SEOwnPathInvalid for an empty, absolute or drive path, or one with an empty, \".\" or \"..\" segment.\n- def check(self, path: str, manifest: Optional[Manifest], folders: Sequence[str], exceptions: Sequence[str]) -> None: raises SEOwnPathGenerated when an engine entry of the manifest has the path, or when an exception covers it (an exact path, or a folder exception ending with \"/\" that the path is below). Raises SEOwnPathNotInToolFolder when no folder of folders holds the path.\n- def kind_of(self, path: str, folders: Sequence[str]) -> ManagedFileKind: the first segment below the tool folder that holds the path, looked up in the \"folders\" mapping of the app.yaml section \"team-file-kinds\"; its \"default\" when it is not listed.\n- def build(self, path: str, content: bytes, folders: Sequence[str]) -> ManifestEntry: ManifestEntry(path=path, tool=\"team\", kind=kind_of(...), template=\"none\", owner=ManifestOwner.TEAM, hash=TextFile().digest(content)).\nModule src/hscaffold/module/lifecycle/own/folder/folder.py (new):\n- class ToolFolderSet: def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n- def folders(self, config: HarnessConfig, scope: AiToolScope) -> List[str]: the tool_folders(scope) of every adapter of lookup.ai_tools(config, scope, None), each once, in order. An adapter that does not declare the scope (its SEAdapterScopeUnsupported) gives none and is logged at DEBUG.\n- def exceptions(self, config: HarnessConfig, scope: AiToolScope) -> List[str]: the folder_exceptions(scope) of those adapters, likewise.\nModule src/hscaffold/module/lifecycle/own/clash/clash.py (new):\n- class NameClashResolver: SECTION: ClassVar[str] = \"adoption\"; SUFFIX_KEY: ClassVar[str] = \"rename-suffix\"; DEFAULT_SUFFIX: ClassVar[str] = \"-team\"; OVERRIDES_FOLDER: ClassVar[str] = \".hscaffold/overrides\"; QUESTION: ClassVar[str] = \"{path} has the name of a harness file. Rename yours, keep it as an override, or replace it after its backup?\"; OPTIONS: ClassVar[Tuple[ClashChoice, ...]] = (ClashChoice.RENAME, ClashChoice.OVERRIDE, ClashChoice.REPLACE); COMMAND_KINDS: ClassVar[Tuple[ManagedFileKind, ...]] = (ManagedFileKind.COMMAND, ManagedFileKind.SKILL).\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None. Attribute suffix (str): adoption.rename-suffix of app.yaml, DEFAULT_SUFFIX when the section or key is absent.\n- def find(self, files: Sequence[Tuple[ManagedFile, bytes]], manifest: Optional[Manifest], folders: Sequence[str]) -> List[NameClash]: a clash is a rendered file that meets all four conditions:\n  - its path is inside one of folders;\n  - a file exists at that path on disk;\n  - its bytes differ from the render;\n  - it is no engine entry of the manifest: a team-owned entry or no entry.\n  A byte-for-byte identical file is no clash. Each clash gets renamed_to = renamed(path, rendered paths) and choice RENAME. hidden_command is the entity name when the file's kind is in COMMAND_KINDS, else None. Sorted by path. It only reads.\n- def renamed(self, path: str, taken: Iterable[str]) -> str: when a folder sits between the tool's kind folder and the file (\".claude/skills/board/SKILL.md\"), that folder takes the suffix (\".claude/skills/board-team/SKILL.md\"). Otherwise the file stem takes it (\".claude/agents/planner.md\" -> \".claude/agents/planner-team.md\"). \"-2\", \"-3\"... is appended after the suffix while the renamed entity exists on disk or a path of taken is inside it.\n- def ask(self, clashes: Sequence[NameClash], assume_yes: bool) -> Optional[List[NameClash]]: with assume_yes, every clash is returned with choice RENAME and no question. Otherwise ChoicePrompt(console, QUESTION.format(path=...), \"--yes\", [choice values in OPTIONS order], default=\"rename\") is asked per clash. Returns None when no terminal can answer, the way ChoicePrompt reports an unattended run (read src/hscaffold/core/terminal/prompt/choice/choice.py), so nothing is written.\n- def move(self, clashes: Sequence[NameClash]) -> List[str]: by choice:\n  - RENAME: the entity (folder or file) moves to its renamed place, and the new paths of every file moved are returned, sorted, with \"/\", to be listed team-owned;\n  - OVERRIDE: the team's file is copied, not moved, to OVERRIDES_FOLDER/<path>;\n  - REPLACE: nothing is moved, since the caller backs the file up and the harness's file is written.\n  An OSError raises SEOwnClashUnmovable, logged at ERROR.\n- def batch(self, files: Sequence[Tuple[ManagedFile, bytes]], clashes: Sequence[NameClash]) -> List[Tuple[ManagedFile, bytes]]: the file of each OVERRIDE clash gets override=\"<OVERRIDES_FOLDER>/<path>\" and the team's bytes read from the disk. Every other file is unchanged.",
    "done_when": "`uv run pytest tests/module/lifecycle/own --collect-only -q` exits 0. The new tests fail only because the modules do not exist yet.",
    "interface": "Module src/hscaffold/module/lifecycle/own/exception/own_errors.py (new), re-exported by the package hscaffold.module.lifecycle.own.exception in a sorted __all__, base class first:\n- class SEOwnError(SELifecycleError of hscaffold.module.lifecycle.exception): base class for every error raised while marking or unmarking a team-owned file; EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.\n- class SEOwnClashUnmovable(SEOwnError): a clashing file cannot be renamed or copied; EXIT_CODE = ExitCode.FAILURE.\n- class SEOwnNotInstalled(SEOwnError): the scope has no manifest.\n- class SEOwnPathGenerated(SEOwnError): the path is a managed file, an exception or a personal settings file. Its action names the overrides folder \".hscaffold/overrides/\" as the way to change it.\n- class SEOwnPathInvalid(SEOwnError): absolute, with a drive, or with an empty, \".\" or \"..\" segment.\n- class SEOwnPathMissing(SEOwnError): no file at the path.\n- class SEOwnPathNotInToolFolder(SEOwnError): the path is in no folder of a chosen tool.\n- class SEOwnPathNotOwned(SEOwnError): the path is not a team-owned entry.\nModule src/hscaffold/module/lifecycle/own/entry/entry.py (new):\n- class OwnedEntry: SECTION: ClassVar[str] = \"team-file-kinds\"; FOLDERS_KEY: ClassVar[str] = \"folders\"; DEFAULT_KEY: ClassVar[str] = \"default\".\n- def __init__(self, app_config: Optional[AppConfigFile] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n- def normalise(self, path: str) -> str: backslashes read as \"/\", and a leading \"./\" dropped. Raises SEOwnPathInvalid for an empty, absolute or drive path, or one with an empty, \".\" or \"..\" segment.\n- def check(self, path: str, manifest: Optional[Manifest], folders: Sequence[str], exceptions: Sequence[str]) -> None: raises SEOwnPathGenerated when an engine entry of the manifest has the path, or when an exception covers it (an exact path, or a folder exception ending with \"/\" that the path is below). Raises SEOwnPathNotInToolFolder when no folder of folders holds the path.\n- def kind_of(self, path: str, folders: Sequence[str]) -> ManagedFileKind: the first segment below the tool folder that holds the path, looked up in the \"folders\" mapping of the app.yaml section \"team-file-kinds\"; its \"default\" when it is not listed.\n- def build(self, path: str, content: bytes, folders: Sequence[str]) -> ManifestEntry: ManifestEntry(path=path, tool=\"team\", kind=kind_of(...), template=\"none\", owner=ManifestOwner.TEAM, hash=TextFile().digest(content)).\nModule src/hscaffold/module/lifecycle/own/folder/folder.py (new):\n- class ToolFolderSet: def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n- def folders(self, config: HarnessConfig, scope: AiToolScope) -> List[str]: the tool_folders(scope) of every adapter of lookup.ai_tools(config, scope, None), each once, in order. An adapter that does not declare the scope (its SEAdapterScopeUnsupported) gives none and is logged at DEBUG.\n- def exceptions(self, config: HarnessConfig, scope: AiToolScope) -> List[str]: the folder_exceptions(scope) of those adapters, likewise.\nModule src/hscaffold/module/lifecycle/own/clash/clash.py (new):\n- class NameClashResolver: SECTION: ClassVar[str] = \"adoption\"; SUFFIX_KEY: ClassVar[str] = \"rename-suffix\"; DEFAULT_SUFFIX: ClassVar[str] = \"-team\"; OVERRIDES_FOLDER: ClassVar[str] = \".hscaffold/overrides\"; QUESTION: ClassVar[str] = \"{path} has the name of a harness file. Rename yours, keep it as an override, or replace it after its backup?\"; OPTIONS: ClassVar[Tuple[ClashChoice, ...]] = (ClashChoice.RENAME, ClashChoice.OVERRIDE, ClashChoice.REPLACE); COMMAND_KINDS: ClassVar[Tuple[ManagedFileKind, ...]] = (ManagedFileKind.COMMAND, ManagedFileKind.SKILL).\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None. Attribute suffix (str): adoption.rename-suffix of app.yaml, DEFAULT_SUFFIX when the section or key is absent.\n- def find(self, files: Sequence[Tuple[ManagedFile, bytes]], manifest: Optional[Manifest], folders: Sequence[str]) -> List[NameClash]: a clash is a rendered file that meets all four conditions:\n  - its path is inside one of folders;\n  - a file exists at that path on disk;\n  - its bytes differ from the render;\n  - it is no engine entry of the manifest: a team-owned entry or no entry.\n  A byte-for-byte identical file is no clash. Each clash gets renamed_to = renamed(path, rendered paths) and choice RENAME. hidden_command is the entity name when the file's kind is in COMMAND_KINDS, else None. Sorted by path. It only reads.\n- def renamed(self, path: str, taken: Iterable[str]) -> str: when a folder sits between the tool's kind folder and the file (\".claude/skills/board/SKILL.md\"), that folder takes the suffix (\".claude/skills/board-team/SKILL.md\"). Otherwise the file stem takes it (\".claude/agents/planner.md\" -> \".claude/agents/planner-team.md\"). \"-2\", \"-3\"... is appended after the suffix while the renamed entity exists on disk or a path of taken is inside it.\n- def ask(self, clashes: Sequence[NameClash], assume_yes: bool) -> Optional[List[NameClash]]: with assume_yes, every clash is returned with choice RENAME and no question. Otherwise ChoicePrompt(console, QUESTION.format(path=...), \"--yes\", [choice values in OPTIONS order], default=\"rename\") is asked per clash. Returns None when no terminal can answer, the way ChoicePrompt reports an unattended run (read src/hscaffold/core/terminal/prompt/choice/choice.py), so nothing is written.\n- def move(self, clashes: Sequence[NameClash]) -> List[str]: by choice:\n  - RENAME: the entity (folder or file) moves to its renamed place, and the new paths of every file moved are returned, sorted, with \"/\", to be listed team-owned;\n  - OVERRIDE: the team's file is copied, not moved, to OVERRIDES_FOLDER/<path>;\n  - REPLACE: nothing is moved, since the caller backs the file up and the harness's file is written.\n  An OSError raises SEOwnClashUnmovable, logged at ERROR.\n- def batch(self, files: Sequence[Tuple[ManagedFile, bytes]], clashes: Sequence[NameClash]) -> List[Tuple[ManagedFile, bytes]]: the file of each OVERRIDE clash gets override=\"<OVERRIDES_FOLDER>/<path>\" and the team's bytes read from the disk. Every other file is unchanged.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests: hscaffold own add and own remove",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/lifecycle/own/test_own.py",
      "tests/command/lifecycle/test_own.py"
    ],
    "brief": "Write the failing tests of the own flow and its command. They cover criteria 4, 5 and 6 of REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md), BR-F2-08 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md), UC-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md), UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md), REQ-T13-04 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md) and D49 (nothing written without approval).\n- tests/module/lifecycle/own/test_own.py (TestOwnFlow), on a tmp project with harness.yaml choosing claude-code and a manifest:\n  - add of a team skill shows its findings and the manifest line, and writes nothing until yes;\n  - yes writes the team entry;\n  - no writes nothing; no terminal writes nothing and returns FAILURE;\n  - add of a managed path, an exception or `.claude/settings.local.json` raises SEOwnPathGenerated naming the override;\n  - add of a missing file raises SEOwnPathMissing, and of a path outside `.claude/` raises SEOwnPathNotInToolFolder;\n  - add with no manifest raises SEOwnNotInstalled;\n  - add again of an unchanged team file writes nothing;\n  - remove takes the entry out, leaves the file's bytes, and the file then fails ToolFolder;\n  - remove of a non-team path raises SEOwnPathNotOwned.\n- tests/command/lifecycle/test_own.py (TestOwnCommand), through Typer's CliRunner on a Typer app where OwnCommand registered itself: `own add <path>` and `own remove <path>` run the flow and leave with its exit code, and `own` alone prints its help.\n\nNo mocks: real files and the console stand-ins of the existing lifecycle tests.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/lifecycle/own/own.py (new):\n- class OwnFlow(LifecycleFlow of hscaffold.module.lifecycle.flow): the flow behind hscaffold own add and own remove, at project scope only.\n- COMMAND: ClassVar[str] = \"own\"; ADD_QUESTION: ClassVar[str] = \"Mark {path} team-owned?\"; REMOVE_QUESTION: ClassVar[str] = \"Take {path} out of the manifest? The file stays.\"; ADD_LINE: ClassVar[str] = \"+ team-owned  {path}  {kind}\"; REMOVE_LINE: ClassVar[str] = \"- team-owned  {path}\"; UNCHANGED: ClassVar[str] = \"{path} is already team-owned.\"\n- def __init__(self, roots: ScopeRoots, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None: calls super().__init__(roots, AiToolScope.PROJECT, console).\n- def add(self, path: str) -> ExitCode: the steps, in order:\n  1. OwnRepositoryGuard().check(roots.project).\n  2. Load harness.yaml (LifecycleFlow._load_config) and read the manifest (SEOwnNotInstalled when there is none).\n  3. folders and exceptions = ToolFolderSet(lookup).folders/exceptions(config, AiToolScope.PROJECT).\n  4. OwnedEntry().normalise then check (raising SEOwnPathGenerated, SEOwnPathNotInToolFolder); SEOwnPathMissing when no file is there.\n  5. A team-owned entry with the same hash prints UNCHANGED and returns SUCCESS, writing nothing.\n  6. Scan the bytes with SafetyScan(console).scan and show each question with SafetyScan.display, then print ADD_LINE.\n  7. Ask WriteApproval(console, False).confirm(ADD_QUESTION):\n     - YES saves the manifest with the OwnedEntry.build entry (replacing a stale team entry of that path) through ManifestFile().save and returns SUCCESS;\n     - NO returns SUCCESS and writes nothing;\n     - UNATTENDED returns FAILURE and writes nothing.\n- def remove(self, path: str) -> ExitCode: guard, then manifest, then normalise. SEOwnPathNotOwned unless the entry is team-owned. Prints REMOVE_LINE, then asks WriteApproval.confirm(REMOVE_QUESTION): YES saves the manifest without the entry and leaves the file; NO and UNATTENDED behave as in add.\n- Both raise SEOwnError subclasses (hscaffold.module.lifecycle.own.exception), SELifecycleConfigRefused and SELifecycleDogfoodingOff.\nModule src/hscaffold/command/lifecycle/own.py (new):\n- class OwnCommand(LifecycleCommand of hscaffold.command.lifecycle.lifecycle): NAME = \"own\"; HELP = \"Mark a file of an AI tool's folder team-owned, or take it out of the manifest.\"; ADD_HELP; REMOVE_HELP; PATH_HELP (ClassVar[str] each).\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def callback(self) -> Callable[..., None]: the bound add.\n- def register(self, app: typer.Typer) -> None: a typer.Typer group named \"own\" (no_args_is_help=True) with the commands \"add\" -> self.add and \"remove\" -> self.remove, added with app.add_typer, as command/rule/rule.py does.\n- def add(self, ctx: typer.Context, path: Annotated[str, typer.Argument(help=OwnCommand.PATH_HELP)]) -> None: code = OwnFlow(self._roots()).add(path); self._leave(ctx, code).\n- def remove(self, ctx: typer.Context, path: Annotated[str, typer.Argument(help=OwnCommand.PATH_HELP)]) -> None: the same with remove.\n- The class holds no logic. src/hscaffold/command/hscaffold.py registers OwnCommand().register(app) beside UninstallCommand.",
    "done_when": "`uv run pytest tests/module/lifecycle/own/test_own.py tests/command/lifecycle/test_own.py --collect-only -q` exits 0. The tests fail only because OwnFlow and OwnCommand do not exist yet.",
    "interface": "Module src/hscaffold/module/lifecycle/own/own.py (new):\n- class OwnFlow(LifecycleFlow of hscaffold.module.lifecycle.flow): the flow behind hscaffold own add and own remove, at project scope only.\n- COMMAND: ClassVar[str] = \"own\"; ADD_QUESTION: ClassVar[str] = \"Mark {path} team-owned?\"; REMOVE_QUESTION: ClassVar[str] = \"Take {path} out of the manifest? The file stays.\"; ADD_LINE: ClassVar[str] = \"+ team-owned  {path}  {kind}\"; REMOVE_LINE: ClassVar[str] = \"- team-owned  {path}\"; UNCHANGED: ClassVar[str] = \"{path} is already team-owned.\"\n- def __init__(self, roots: ScopeRoots, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None: calls super().__init__(roots, AiToolScope.PROJECT, console).\n- def add(self, path: str) -> ExitCode: the steps, in order:\n  1. OwnRepositoryGuard().check(roots.project).\n  2. Load harness.yaml (LifecycleFlow._load_config) and read the manifest (SEOwnNotInstalled when there is none).\n  3. folders and exceptions = ToolFolderSet(lookup).folders/exceptions(config, AiToolScope.PROJECT).\n  4. OwnedEntry().normalise then check (raising SEOwnPathGenerated, SEOwnPathNotInToolFolder); SEOwnPathMissing when no file is there.\n  5. A team-owned entry with the same hash prints UNCHANGED and returns SUCCESS, writing nothing.\n  6. Scan the bytes with SafetyScan(console).scan and show each question with SafetyScan.display, then print ADD_LINE.\n  7. Ask WriteApproval(console, False).confirm(ADD_QUESTION):\n     - YES saves the manifest with the OwnedEntry.build entry (replacing a stale team entry of that path) through ManifestFile().save and returns SUCCESS;\n     - NO returns SUCCESS and writes nothing;\n     - UNATTENDED returns FAILURE and writes nothing.\n- def remove(self, path: str) -> ExitCode: guard, then manifest, then normalise. SEOwnPathNotOwned unless the entry is team-owned. Prints REMOVE_LINE, then asks WriteApproval.confirm(REMOVE_QUESTION): YES saves the manifest without the entry and leaves the file; NO and UNATTENDED behave as in add.\n- Both raise SEOwnError subclasses (hscaffold.module.lifecycle.own.exception), SELifecycleConfigRefused and SELifecycleDogfoodingOff.\nModule src/hscaffold/command/lifecycle/own.py (new):\n- class OwnCommand(LifecycleCommand of hscaffold.command.lifecycle.lifecycle): NAME = \"own\"; HELP = \"Mark a file of an AI tool's folder team-owned, or take it out of the manifest.\"; ADD_HELP; REMOVE_HELP; PATH_HELP (ClassVar[str] each).\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def callback(self) -> Callable[..., None]: the bound add.\n- def register(self, app: typer.Typer) -> None: a typer.Typer group named \"own\" (no_args_is_help=True) with the commands \"add\" -> self.add and \"remove\" -> self.remove, added with app.add_typer, as command/rule/rule.py does.\n- def add(self, ctx: typer.Context, path: Annotated[str, typer.Argument(help=OwnCommand.PATH_HELP)]) -> None: code = OwnFlow(self._roots()).add(path); self._leave(ctx, code).\n- def remove(self, ctx: typer.Context, path: Annotated[str, typer.Argument(help=OwnCommand.PATH_HELP)]) -> None: the same with remove.\n- The class holds no logic. src/hscaffold/command/hscaffold.py registers OwnCommand().register(app) beside UninstallCommand.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests: the upgrade keeps team-owned files and asks about a clash",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/lifecycle/upgrade/diff/test_diff.py",
      "tests/module/lifecycle/upgrade/preview/test_preview.py",
      "tests/module/lifecycle/upgrade/upgrade/team/test_team.py",
      "tests/module/lifecycle/upgrade/upgrade/clash/test_clash.py",
      "tests/module/lifecycle/upgrade/upgrade/clash/folder_echo.py"
    ],
    "brief": "Write the failing upgrade tests of REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md: criteria 2, 3 and 7). Also apply UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), S-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md) and BR-F2-07 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md).\n- test_diff.py:\n  - a team entry no longer rendered is KEPT with TEAM_OWNED, never REMOVED or DRIFTED;\n  - a rendered path that is team-owned with other bytes is KEPT with TEAM_CLASH;\n  - with identical bytes it is UNCHANGED.\n- test_preview.py: kept changes print a \"kept\" line with their path and reason, also when the preview is up to date.\n- tests/module/lifecycle/upgrade/upgrade/team/test_team.py (TestUpgradeTeamOwned), reusing the conftest.py and helpers.py of tests/module/lifecycle/upgrade/upgrade/:\n  - a team skill's bytes are unchanged after two upgrades, and the preview lists it as kept;\n  - the manifest is the same bytes after the second run;\n  - a team hook edited to call the network is asked about in a terminal (yes records the new hash), and with no terminal it is warned and not recorded.\n- tests/module/lifecycle/upgrade/upgrade/clash/test_clash.py (TestUpgradeClash): a team-owned path that the render now generates:\n  - with no terminal and no --yes, nothing is written for it;\n  - --yes renames it to `-team`, lists the new path team-owned, and writes the harness's file;\n  - override puts the team's file in `.hscaffold/overrides/` and drops its team entry;\n  - replace backs it up in `.hscaffold/backups/`, then writes the harness's file.\n\nIf a test needs a template that starts to generate a path, stage it the way the existing upgrade tests stage renders. No mocks.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/lifecycle/upgrade/diff/diff.py, class UpgradeDiff (signatures unchanged):\n- TEAM_OWNED: ClassVar[str] = \"team-owned, kept\"; TEAM_CLASH: ClassVar[str] = \"team-owned, the harness now writes this path\".\n- compare(self, scope: AiToolScope, files: Sequence[Tuple[ManagedFile, bytes]], overrides: OverrideReport, manifest: Optional[Manifest], engine_to: str) -> ChangePreview:\n  - a team-owned entry that is not rendered gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_OWNED), never REMOVED or DRIFTED;\n  - a rendered path whose entry is team-owned gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_CLASH) when the disk differs from the render, and UNCHANGED when it is byte-identical;\n  - everything else is unchanged.\nModule src/hscaffold/module/lifecycle/upgrade/preview/preview.py, class UpgradePreview (signatures unchanged): its word and line-kind maps gain ChangeKind.KEPT -> \"kept\" and LineKind.INFORMATION. display(preview) prints one line per change of preview.kept (word, path, reason) after the pending changes, and after the up-to-date line when the preview is up to date.\nModule src/hscaffold/module/lifecycle/upgrade/upgrade.py, class Upgrade (constructor and public signatures unchanged; upgrade() -> ExitCode):\n- For each scope, after reading the manifest and unless dry_run: manifest = OwnedFileReview(root, console).review(manifest), saved with ManifestFile().save when it differs (REQ-T07-10 criterion 3, asked at the next upgrade).\n- clashes = [c for c in NameClashResolver(root, console).find(files, manifest, folders) if manifest.is_team_owned(c.path)], with folders = ToolFolderSet(self.lookup).folders(config, scope). A clash path is left out of the batch unless it is resolved.\n- When there are clashes and it is no dry run, resolver.ask(clashes, assume_yes) is asked before WRITE_QUESTION. None means no file is written for those paths. Otherwise, by choice:\n  - RENAME: move(), the old team entry dropped, and an OwnedEntry().build entry saved for each moved path; the harness's file is written. A line \"Renamed {path} to {renamed_to}.\" is printed.\n  - OVERRIDE: move() copies the file into the overrides folder, the team entry is dropped, and the path is written from batch().\n  - REPLACE: BackupFolder(root).save([path], stamp), the team entry is dropped, and the harness's file is written.\n- Team-owned files are never removed or written otherwise. A second run on the same input changes no file and not the manifest.\nUses: OwnedFileReview (hscaffold.engine.managed.drift.owned.owned), NameClashResolver (hscaffold.module.lifecycle.own.clash.clash), ToolFolderSet (hscaffold.module.lifecycle.own.folder.folder), OwnedEntry (hscaffold.module.lifecycle.own.entry.entry), ClashChoice and NameClash (hscaffold.model.module.lifecycle.own.clash), and ManifestEntry.owner / Manifest.team_files / engine_files / is_team_owned (hscaffold.model.engine.managed.manifest).",
    "done_when": "`uv run pytest tests/module/lifecycle/upgrade --collect-only -q` exits 0. The new tests fail only for the missing behaviour.",
    "interface": "Module src/hscaffold/module/lifecycle/upgrade/diff/diff.py, class UpgradeDiff (signatures unchanged):\n- TEAM_OWNED: ClassVar[str] = \"team-owned, kept\"; TEAM_CLASH: ClassVar[str] = \"team-owned, the harness now writes this path\".\n- compare(self, scope: AiToolScope, files: Sequence[Tuple[ManagedFile, bytes]], overrides: OverrideReport, manifest: Optional[Manifest], engine_to: str) -> ChangePreview:\n  - a team-owned entry that is not rendered gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_OWNED), never REMOVED or DRIFTED;\n  - a rendered path whose entry is team-owned gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_CLASH) when the disk differs from the render, and UNCHANGED when it is byte-identical;\n  - everything else is unchanged.\nModule src/hscaffold/module/lifecycle/upgrade/preview/preview.py, class UpgradePreview (signatures unchanged): its word and line-kind maps gain ChangeKind.KEPT -> \"kept\" and LineKind.INFORMATION. display(preview) prints one line per change of preview.kept (word, path, reason) after the pending changes, and after the up-to-date line when the preview is up to date.\nModule src/hscaffold/module/lifecycle/upgrade/upgrade.py, class Upgrade (constructor and public signatures unchanged; upgrade() -> ExitCode):\n- For each scope, after reading the manifest and unless dry_run: manifest = OwnedFileReview(root, console).review(manifest), saved with ManifestFile().save when it differs (REQ-T07-10 criterion 3, asked at the next upgrade).\n- clashes = [c for c in NameClashResolver(root, console).find(files, manifest, folders) if manifest.is_team_owned(c.path)], with folders = ToolFolderSet(self.lookup).folders(config, scope). A clash path is left out of the batch unless it is resolved.\n- When there are clashes and it is no dry run, resolver.ask(clashes, assume_yes) is asked before WRITE_QUESTION. None means no file is written for those paths. Otherwise, by choice:\n  - RENAME: move(), the old team entry dropped, and an OwnedEntry().build entry saved for each moved path; the harness's file is written. A line \"Renamed {path} to {renamed_to}.\" is printed.\n  - OVERRIDE: move() copies the file into the overrides folder, the team entry is dropped, and the path is written from batch().\n  - REPLACE: BackupFolder(root).save([path], stamp), the team entry is dropped, and the harness's file is written.\n- Team-owned files are never removed or written otherwise. A second run on the same input changes no file and not the manifest.\nUses: OwnedFileReview (hscaffold.engine.managed.drift.owned.owned), NameClashResolver (hscaffold.module.lifecycle.own.clash.clash), ToolFolderSet (hscaffold.module.lifecycle.own.folder.folder), OwnedEntry (hscaffold.module.lifecycle.own.entry.entry), ClashChoice and NameClash (hscaffold.model.module.lifecycle.own.clash), and ManifestEntry.owner / Manifest.team_files / engine_files / is_team_owned (hscaffold.model.engine.managed.manifest).",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests: uninstall, doctor and the byte budget with team-owned files",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/lifecycle/uninstall/team/test_team.py",
      "tests/module/lifecycle/doctor/own/test_own.py",
      "tests/module/rule/budget/test_files.py"
    ],
    "brief": "Write the failing tests of the uninstall, the doctor's drift section and the byte budget with team-owned files. They cover criteria 2, 3, 4, 8 and 10 of REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md), BR-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md), UC-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md), UC-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md), REQ-T13-08 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md) and BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md).\n- tests/module/lifecycle/uninstall/team/test_team.py (TestUninstallTeamOwned), reusing that folder's parent helpers.py and conftest.py:\n  - team files' bytes stay after uninstall;\n  - the preview shows them kept;\n  - they are never asked about;\n  - the exit code is SUCCESS when every engine file was removed;\n  - the manifest is removed when only team entries are left.\n- tests/module/lifecycle/doctor/own/test_own.py (TestDoctorTeamOwned), reusing the doctor folder's helpers.py and conftest.py:\n  - a changed team file is no failure, and its scan findings are WARN checks of the Drift section;\n  - an unlisted file in `.claude/` is a FAIL whose fix names `hscaffold own add <path>` and `.hscaffold/overrides/`, also with drift_only;\n  - a team-owned file is not reported;\n  - an override targeting a team-owned file is a FAIL with the team-owned message;\n  - diagnose() writes nothing;\n  - doctor() in a terminal answering yes records the new hash.\n- tests/module/rule/budget/test_files.py: session_files adds team-owned entries of kind rule or instructions from the project manifest, each once, and not team entries of other kinds.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/lifecycle/uninstall/uninstall.py, class Uninstall (signatures unchanged; uninstall() -> ExitCode):\n- TEAM_OWNED: ClassVar[str] = \"team-owned, left in place\".\n- The drift check and the removal cover only manifest.engine_files. Each team-owned entry gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_OWNED) in the preview shown by UpgradePreview. It is never removed, never asked about, never backed up, and not counted in \"Kept: N\" nor in the exit code.\n- The manifest is deleted when no engine entry is left; team-owned entries go with it and their files stay. Otherwise it is saved with the engine entries kept and every team-owned entry.\nModule src/hscaffold/module/lifecycle/doctor/doctor.py, class Doctor (signatures unchanged):\n- The drift check of each scope uses only manifest.engine_files.\n- For each installed scope with a loaded configuration, also with drift_only, each adapter of lookup.ai_tools(config, scope, self.scope) gets ToolFolder(root, adapter.tool_folders(scope), [every manifest path, team-owned ones included], adapter.folder_exceptions(scope)).unmanaged(). Each path gives DoctorCheck(section=CheckSection.DRIFT, status=CheckStatus.FAIL, subject=path, detail=ToolFolder.UNMANAGED_DETAIL, fix=<ToolFolder>.fix(path)). An adapter that declares no such scope, or a registry error, is skipped with a WARNING.\n- OwnedFileReview(root, console).findings(manifest) gives one DoctorCheck(section=CheckSection.DRIFT, status=CheckStatus.WARN, subject=finding.path, detail=\"team-owned file changed, line {line}: {what}\", fix=\"Run hscaffold doctor or hscaffold upgrade in a terminal to answer it.\") per finding; never FAIL.\n- The overrides check builds OverrideFolder(root, team_owned=[entry.path for entry in manifest.team_files]). Orphans are computed against the engine entries. Each refused() target gives DoctorCheck(section=<the scope's section>, status=CheckStatus.FAIL, subject=\".hscaffold/overrides/<target>\", detail=\"override of a team-owned file\", fix=OverrideFolder.TEAM_OWNED_ACTION.format(path=target)).\n- diagnose() writes nothing. doctor(), after display, runs OwnedFileReview(root, console).review(manifest) for each installed scope and saves the manifest through ManifestFile().save when it differs.\nModule src/hscaffold/module/rule/budget/budget.py, class RuleBudget (signatures unchanged):\n- TEAM_KINDS: ClassVar[Tuple[ManagedFileKind, ...]] = (ManagedFileKind.INSTRUCTIONS, ManagedFileKind.RULE).\n- session_files(self, config: HarnessConfig, settings: RulesConfig) -> List[str]: after the tool files, adds each team-owned entry of the project manifest (ManifestFile().read of the project root) whose kind is in TEAM_KINDS, in manifest order, each path once. With no manifest the result is unchanged.\nUses: ManifestEntry.owner, Manifest.engine_files / team_files (hscaffold.model.engine.managed.manifest), ChangeKind.KEPT (hscaffold.model.module.lifecycle.change.enums), ToolFolder.fix (hscaffold.engine.managed.drift.folder.folder), OwnedFileReview (hscaffold.engine.managed.drift.owned.owned), OverrideFolder(team_owned=...).refused() (hscaffold.engine.managed.override.override).",
    "done_when": "`uv run pytest tests/module/lifecycle/uninstall tests/module/lifecycle/doctor tests/module/rule/budget --collect-only -q` exits 0. The new tests fail only for the missing behaviour.",
    "interface": "Module src/hscaffold/module/lifecycle/uninstall/uninstall.py, class Uninstall (signatures unchanged; uninstall() -> ExitCode):\n- TEAM_OWNED: ClassVar[str] = \"team-owned, left in place\".\n- The drift check and the removal cover only manifest.engine_files. Each team-owned entry gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_OWNED) in the preview shown by UpgradePreview. It is never removed, never asked about, never backed up, and not counted in \"Kept: N\" nor in the exit code.\n- The manifest is deleted when no engine entry is left; team-owned entries go with it and their files stay. Otherwise it is saved with the engine entries kept and every team-owned entry.\nModule src/hscaffold/module/lifecycle/doctor/doctor.py, class Doctor (signatures unchanged):\n- The drift check of each scope uses only manifest.engine_files.\n- For each installed scope with a loaded configuration, also with drift_only, each adapter of lookup.ai_tools(config, scope, self.scope) gets ToolFolder(root, adapter.tool_folders(scope), [every manifest path, team-owned ones included], adapter.folder_exceptions(scope)).unmanaged(). Each path gives DoctorCheck(section=CheckSection.DRIFT, status=CheckStatus.FAIL, subject=path, detail=ToolFolder.UNMANAGED_DETAIL, fix=<ToolFolder>.fix(path)). An adapter that declares no such scope, or a registry error, is skipped with a WARNING.\n- OwnedFileReview(root, console).findings(manifest) gives one DoctorCheck(section=CheckSection.DRIFT, status=CheckStatus.WARN, subject=finding.path, detail=\"team-owned file changed, line {line}: {what}\", fix=\"Run hscaffold doctor or hscaffold upgrade in a terminal to answer it.\") per finding; never FAIL.\n- The overrides check builds OverrideFolder(root, team_owned=[entry.path for entry in manifest.team_files]). Orphans are computed against the engine entries. Each refused() target gives DoctorCheck(section=<the scope's section>, status=CheckStatus.FAIL, subject=\".hscaffold/overrides/<target>\", detail=\"override of a team-owned file\", fix=OverrideFolder.TEAM_OWNED_ACTION.format(path=target)).\n- diagnose() writes nothing. doctor(), after display, runs OwnedFileReview(root, console).review(manifest) for each installed scope and saves the manifest through ManifestFile().save when it differs.\nModule src/hscaffold/module/rule/budget/budget.py, class RuleBudget (signatures unchanged):\n- TEAM_KINDS: ClassVar[Tuple[ManagedFileKind, ...]] = (ManagedFileKind.INSTRUCTIONS, ManagedFileKind.RULE).\n- session_files(self, config: HarnessConfig, settings: RulesConfig) -> List[str]: after the tool files, adds each team-owned entry of the project manifest (ManifestFile().read of the project root) whose kind is in TEAM_KINDS, in manifest order, each path once. With no manifest the result is unchanged.\nUses: ManifestEntry.owner, Manifest.engine_files / team_files (hscaffold.model.engine.managed.manifest), ChangeKind.KEPT (hscaffold.model.module.lifecycle.change.enums), ToolFolder.fix (hscaffold.engine.managed.drift.folder.folder), OwnedFileReview (hscaffold.engine.managed.drift.owned.owned), OverrideFolder(team_owned=...).refused() (hscaffold.engine.managed.override.override).",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Tests: the adoption's team file search, rule file retirement, write, report and view",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/install/team/test_team.py",
      "tests/module/adoption/install/retire/test_retire.py",
      "tests/module/adoption/install/write/test_write.py",
      "tests/module/adoption/install/report/test_report.py",
      "tests/module/adoption/install/view/test_view.py"
    ],
    "brief": "Write the failing tests of the adoption's parts for BR-F2-08 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md, every row of its Examples table). Also apply BR-F2-07 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md), UC-F2-07 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md, alternative flows 5 and 7), E-F2-03 (docs/specs/02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md), S-F2-03 (docs/specs/02-functional/f02-project-adoption/screens/s-f2-03-adoption-report.md) and BR-F2-01 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md).\n- team/test_team.py (TestOwnedFileSearch):\n  - files of `.claude/` that are not generated, not exceptions and not clashes are found;\n  - `.claude/settings.local.json` is not;\n  - a folder of a tool not chosen is not;\n  - changes() gives KEPT \"kept, team-owned\".\n- retire/test_retire.py (TestRuleFileRetirement):\n  - candidates are the team paths from which every extracted rule was kept;\n  - ask defaults to keep;\n  - --yes or no terminal keeps all;\n  - a yes removes.\n- write/test_write.py: InstallWrite.write with `owned` entries lists them team-owned in the manifest and never writes their files.\n- report/test_report.py: report.md lists the team-owned files and each clash with its choice, final name and hidden command.\n- view/test_view.py: the screen prints a `Team-owned` line with the count and a `Clashes` block with each path, choice and final name, and the hidden command for an override.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/adoption/install/team/team.py (new):\n- class OwnedFileSearch: TEAM_REASON: ClassVar[str] = \"kept, team-owned\".\n- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n- def find(self, folders: Sequence[str], exceptions: Sequence[str], generated: Iterable[str], clashes: Iterable[str]) -> List[str]: ToolFolder(root, folders, [*generated, *clashes], exceptions).unmanaged(). These are the files of the chosen tools' project folders that the harness does not generate, that no exception covers (personal settings files included) and that do not clash; sorted, with \"/\". It only reads.\n- def changes(self, paths: Sequence[str]) -> List[FileChange]: FileChange(path=path, kind=ChangeKind.KEPT, reason=TEAM_REASON) for each path, in order.\nModule src/hscaffold/module/adoption/install/retire/retire.py (new):\n- class RuleFileRetirement: QUESTION: ClassVar[str] = \"Remove {path}? Every rule of it is now a harness rule, and a backup is saved first.\"\n- def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n- def candidates(self, team_paths: Sequence[str], rules: Sequence[ExtractedRule]) -> List[str]: the team paths that at least one extracted rule comes from (a RuleSource whose path equals it), and from which every such rule has a kept status (AdoptedRuleFiles.KEPT); sorted.\n- def ask(self, candidates: Sequence[str], assume_yes: bool) -> List[str]: the paths to remove. ConfirmPrompt(console, QUESTION.format(path=...), \"--yes\", default=False) is asked per path, so keep comes first. assume_yes, NO and UNATTENDED keep the file.\nModule src/hscaffold/module/adoption/install/write/write.py, class InstallWrite:\n- write(self, files: Sequence[Tuple[ManagedFile, bytes]], config_text: str, backups: Sequence[ReportBackup], owned: Sequence[ManifestEntry] = ()) -> Manifest: as before, then the team-owned entries of owned are added to the manifest (replacing an entry of the same path) and saved through ManifestFile. Their files are never written. Returns the manifest saved.\nModule src/hscaffold/module/adoption/install/report/report.py, class AdoptionReportFile: write(report) also writes:\n- a \"Team-owned\" section listing report.team_owned;\n- a \"Clashes\" section with one line per report.clashes item: path, choice value, renamed_to when the choice is rename, and \"hides the harness command <hidden_command>\" when the choice is override and hidden_command is set.\nModule src/hscaffold/module/adoption/install/view/view.py, class InstallView: display(report) also prints:\n- a line labelled \"Team-owned\" with \"{n} files kept, listed in the manifest\" when report.team_owned is not empty;\n- a block labelled \"Clashes\" with one line per clash: path, choice value, the final name for a rename, and the hidden command for an override.\nModel fields used: AdoptionReport.clashes: List[NameClash] and AdoptionReport.team_owned: List[str] (hscaffold.model.module.adoption.report.report); NameClash(path, renamed_to, choice: ClashChoice, hidden_command) (hscaffold.model.module.lifecycle.own.clash.clash); ManifestEntry.owner (hscaffold.model.engine.managed.manifest.entry.entry); ChangeKind.KEPT.",
    "done_when": "`uv run pytest tests/module/adoption/install/team tests/module/adoption/install/retire tests/module/adoption/install/write tests/module/adoption/install/report tests/module/adoption/install/view --collect-only -q` exits 0. The new tests fail only for the missing behaviour.",
    "interface": "Module src/hscaffold/module/adoption/install/team/team.py (new):\n- class OwnedFileSearch: TEAM_REASON: ClassVar[str] = \"kept, team-owned\".\n- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n- def find(self, folders: Sequence[str], exceptions: Sequence[str], generated: Iterable[str], clashes: Iterable[str]) -> List[str]: ToolFolder(root, folders, [*generated, *clashes], exceptions).unmanaged(). These are the files of the chosen tools' project folders that the harness does not generate, that no exception covers (personal settings files included) and that do not clash; sorted, with \"/\". It only reads.\n- def changes(self, paths: Sequence[str]) -> List[FileChange]: FileChange(path=path, kind=ChangeKind.KEPT, reason=TEAM_REASON) for each path, in order.\nModule src/hscaffold/module/adoption/install/retire/retire.py (new):\n- class RuleFileRetirement: QUESTION: ClassVar[str] = \"Remove {path}? Every rule of it is now a harness rule, and a backup is saved first.\"\n- def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n- def candidates(self, team_paths: Sequence[str], rules: Sequence[ExtractedRule]) -> List[str]: the team paths that at least one extracted rule comes from (a RuleSource whose path equals it), and from which every such rule has a kept status (AdoptedRuleFiles.KEPT); sorted.\n- def ask(self, candidates: Sequence[str], assume_yes: bool) -> List[str]: the paths to remove. ConfirmPrompt(console, QUESTION.format(path=...), \"--yes\", default=False) is asked per path, so keep comes first. assume_yes, NO and UNATTENDED keep the file.\nModule src/hscaffold/module/adoption/install/write/write.py, class InstallWrite:\n- write(self, files: Sequence[Tuple[ManagedFile, bytes]], config_text: str, backups: Sequence[ReportBackup], owned: Sequence[ManifestEntry] = ()) -> Manifest: as before, then the team-owned entries of owned are added to the manifest (replacing an entry of the same path) and saved through ManifestFile. Their files are never written. Returns the manifest saved.\nModule src/hscaffold/module/adoption/install/report/report.py, class AdoptionReportFile: write(report) also writes:\n- a \"Team-owned\" section listing report.team_owned;\n- a \"Clashes\" section with one line per report.clashes item: path, choice value, renamed_to when the choice is rename, and \"hides the harness command <hidden_command>\" when the choice is override and hidden_command is set.\nModule src/hscaffold/module/adoption/install/view/view.py, class InstallView: display(report) also prints:\n- a line labelled \"Team-owned\" with \"{n} files kept, listed in the manifest\" when report.team_owned is not empty;\n- a block labelled \"Clashes\" with one line per clash: path, choice value, the final name for a rename, and the hidden command for an override.\nModel fields used: AdoptionReport.clashes: List[NameClash] and AdoptionReport.team_owned: List[str] (hscaffold.model.module.adoption.report.report); NameClash(path, renamed_to, choice: ClashChoice, hidden_command) (hscaffold.model.module.lifecycle.own.clash.clash); ManifestEntry.owner (hscaffold.model.engine.managed.manifest.entry.entry); ChangeKind.KEPT.",
    "wave": 1
  },
  {
    "id": "K11",
    "title": "Tests: adoption keeps team files, asks about clashes, and the full journey",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/install/install/team/test_team.py",
      "tests/module/adoption/install/install/clash/test_clash.py",
      "tests/module/adoption/install/install/journey/test_journey.py"
    ],
    "brief": "Write the failing integration tests of AdoptionInstall. Its folder tests/module/adoption/install/install/ is at 5 of 5 files, so add the three sub-folders and reuse its conftest.py and helpers.py by their full path. Cover criteria 9 to 13 and 15 of TICKET.md: BR-F2-08 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md), BR-F2-07 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md), UC-F2-07 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md), BR-F2-01 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), E-F2-03 (docs/specs/02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md) and REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md).\n- team/test_team.py (TestAdoptionTeamFiles):\n  - a team `.claude/skills/deploy/SKILL.md`, a team agent and `.claude/hooks/lint.py` are shown \"kept, team-owned\", and once confirmed are listed team-owned with their bytes unchanged;\n  - `.claude/settings.local.json` and a folder of a tool not chosen are not listed;\n  - a rule file whose rules were all adopted is kept by default and removed after its backup on yes;\n  - a second run changes nothing and offers a new file.\n- clash/test_clash.py (TestAdoptionClash), with a team `.claude/skills/board/SKILL.md` against the harness's board skill:\n  - the question offers rename first;\n  - rename moves it to `board-team`, or `board-team-2` when taken, lists it team-owned and writes the harness's skill;\n  - override puts it in `.hscaffold/overrides/` and the report names the hidden command;\n  - replace backs it up and checks the hash;\n  - identical bytes are no clash;\n  - with no terminal: --yes renames and the report lists each clash and its choice; without --yes nothing is written and the preview lists each clash.\n- journey/test_journey.py (TestTeamOwnedJourney), criterion 15: a sample with a team skill, a team agent, a team hook script and a clashing `board` skill is adopted with --yes, upgraded twice (Upgrade with assume_yes) and uninstalled (Uninstall, project scope, assume_yes):\n  - each team file's bytes are unchanged at every step;\n  - the doctor's drift check passes while installed;\n  - the files stay after uninstall.\n  Paths use pathlib only, so it runs on Windows, macOS and Linux.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/adoption/install/install.py, class AdoptionInstall (constructor unchanged; install() -> ExitCode, async; render(config) and preview(files, config_text, backup) keep their signatures):\n- CLASH_REASON: ClassVar[str] = \"name clash: rename to {renamed_to}, keep as an override, or replace\".\n- After render(config): folders = ToolFolderSet(AdapterLookup(registry)).folders(config, AiToolScope.PROJECT) and exceptions = ...exceptions(config, AiToolScope.PROJECT).\n- clashes = NameClashResolver(state.root, console).find(files, ManifestFile().read(state.root), folders).\n- team = OwnedFileSearch(state.root).find(folders, exceptions, [the rendered paths and harness.yaml], [clash paths]). Global scope is never searched.\n- The preview gains the KEPT changes of OwnedFileSearch.changes(team), and one FileChange(kind=ChangeKind.KEPT, reason=CLASH_REASON.format(renamed_to=...)) per clash. Then RuleFileRetirement(console).candidates(team, state.rules) is shown.\n- \"Nothing to change\" is printed only when the preview is up to date and there is no clash and no team file that is not yet team-owned.\n- After the preview and the dry-run stop, the clashes are asked: resolver.ask(clashes, options.assume_yes). None means nothing is written, the preview has listed each clash, and the result is ExitCode.FAILURE. Then WriteApproval asks QUESTION as today.\n- On YES, in order:\n  1. back up the CHANGED files and the REPLACE clashes (InstallBackup.copy, which checks the hash);\n  2. the paths chosen by RuleFileRetirement.ask are backed up, deleted and not listed;\n  3. renamed = resolver.move(clashes);\n  4. batch = resolver.batch(files, clashes);\n  5. team entries = OwnedEntry().build for each file of team and renamed, the ones left out by SafetyScan(console).review of those entries excluded;\n  6. InstallWrite.write(batch, config_text, backups, owned=team entries).\n- The AdoptionReport gets clashes=<the chosen clashes> and team_owned=<the paths listed team-owned, sorted>.\n- Team files' bytes are never changed, except a rename (moved), an override (copied) or a replace (backed up) that the person chose.\nUsed downstream by the journey: Upgrade(roots, engine_version, scope=None, assume_yes=True).upgrade() -> ExitCode and Uninstall(roots, AiToolScope.PROJECT, assume_yes=True).uninstall() -> ExitCode both keep team-owned files. Doctor(...).diagnose() reports no drift for team-owned files, and fails only on unlisted files of the tool folders.\nUses: NameClashResolver, ToolFolderSet and OwnedEntry (hscaffold.module.lifecycle.own), OwnedFileSearch (hscaffold.module.adoption.install.team.team), RuleFileRetirement (hscaffold.module.adoption.install.retire.retire), and NameClash / ClashChoice (hscaffold.model.module.lifecycle.own.clash).",
    "done_when": "`uv run pytest tests/module/adoption/install/install --collect-only -q` exits 0. The new tests fail only for the missing behaviour.",
    "interface": "Module src/hscaffold/module/adoption/install/install.py, class AdoptionInstall (constructor unchanged; install() -> ExitCode, async; render(config) and preview(files, config_text, backup) keep their signatures):\n- CLASH_REASON: ClassVar[str] = \"name clash: rename to {renamed_to}, keep as an override, or replace\".\n- After render(config): folders = ToolFolderSet(AdapterLookup(registry)).folders(config, AiToolScope.PROJECT) and exceptions = ...exceptions(config, AiToolScope.PROJECT).\n- clashes = NameClashResolver(state.root, console).find(files, ManifestFile().read(state.root), folders).\n- team = OwnedFileSearch(state.root).find(folders, exceptions, [the rendered paths and harness.yaml], [clash paths]). Global scope is never searched.\n- The preview gains the KEPT changes of OwnedFileSearch.changes(team), and one FileChange(kind=ChangeKind.KEPT, reason=CLASH_REASON.format(renamed_to=...)) per clash. Then RuleFileRetirement(console).candidates(team, state.rules) is shown.\n- \"Nothing to change\" is printed only when the preview is up to date and there is no clash and no team file that is not yet team-owned.\n- After the preview and the dry-run stop, the clashes are asked: resolver.ask(clashes, options.assume_yes). None means nothing is written, the preview has listed each clash, and the result is ExitCode.FAILURE. Then WriteApproval asks QUESTION as today.\n- On YES, in order:\n  1. back up the CHANGED files and the REPLACE clashes (InstallBackup.copy, which checks the hash);\n  2. the paths chosen by RuleFileRetirement.ask are backed up, deleted and not listed;\n  3. renamed = resolver.move(clashes);\n  4. batch = resolver.batch(files, clashes);\n  5. team entries = OwnedEntry().build for each file of team and renamed, the ones left out by SafetyScan(console).review of those entries excluded;\n  6. InstallWrite.write(batch, config_text, backups, owned=team entries).\n- The AdoptionReport gets clashes=<the chosen clashes> and team_owned=<the paths listed team-owned, sorted>.\n- Team files' bytes are never changed, except a rename (moved), an override (copied) or a replace (backed up) that the person chose.\nUsed downstream by the journey: Upgrade(roots, engine_version, scope=None, assume_yes=True).upgrade() -> ExitCode and Uninstall(roots, AiToolScope.PROJECT, assume_yes=True).uninstall() -> ExitCode both keep team-owned files. Doctor(...).diagnose() reports no drift for team-owned files, and fails only on unlisted files of the tool folders.\nUses: NameClashResolver, ToolFolderSet and OwnedEntry (hscaffold.module.lifecycle.own), OwnedFileSearch (hscaffold.module.adoption.install.team.team), RuleFileRetirement (hscaffold.module.adoption.install.retire.retire), and NameClash / ClashChoice (hscaffold.model.module.lifecycle.own.clash).",
    "wave": 1
  },
  {
    "id": "K12",
    "title": "Configuration: the team file kinds and the rename suffix in app.yaml",
    "agent": "implementer",
    "depends_on": [
      "K06"
    ],
    "files": [
      "src/hscaffold/conf/app.yaml"
    ],
    "brief": "Add two sections to src/hscaffold/conf/app.yaml (AGENT.md, Data names: kebab-case keys, one section per catalogue).\n- `team-file-kinds:` has `default: skeleton` and `folders:` mapping the first folder below a tool folder to a managed file kind value: agents: agent, commands: command, hooks: hook, rules: rule, skills: skill.\n- `adoption:` has `rename-suffix: \"-team\"`. It is the Proposed key of BR-F2-07 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md, Configurable).\n\nOwnedEntry.kind_of reads the first section to give a team-owned file its kind (REQ-T07-10: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, E-F3-01: docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md). NameClashResolver reads the second. K06's tests (tests/module/lifecycle/own/entry/test_entry.py for kind_of and tests/module/lifecycle/own/clash/test_clash.py for the `-team` suffix) read these two sections: read them first, so that the keys and values you write are the ones they expect. Write a one-line comment above each section, as the file's other sections have. Change nothing else.",
    "done_when": "`uv run python -c \"import yaml;d=yaml.safe_load(open('src/hscaffold/conf/app.yaml',encoding='utf-8'));assert d['adoption']['rename-suffix']=='-team';assert d['team-file-kinds']['folders']['skills']=='skill'\"` exits 0, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "Models: the manifest's owner and team-owned entries",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/engine/managed/manifest/entry/enums.py",
      "src/hscaffold/model/engine/managed/manifest/entry/entry.py",
      "src/hscaffold/model/engine/managed/manifest/entry/exception/manifest_entry_exceptions.py",
      "src/hscaffold/model/engine/managed/manifest/entry/exception/__init__.py",
      "src/hscaffold/model/engine/managed/manifest/manifest.py"
    ],
    "brief": "Implement the third category of manifest entry, team-owned, as REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, criteria 1 and 9), E-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md, `files[].owner`) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md) state, so that K01's tests pass. Follow AGENT.md:\n- Models: Pydantic, never logging, imports of hscaffold.model and hscaffold.core.exception only;\n- Pydantic models: Field descriptions and validate_<field> validators with mode=\"before\";\n- Exceptions: grouped in the existing file, sorted, re-exported in a sorted __all__;\n- Data and enums: @unique StrEnum in the folder's enums.py.\n\nThe manifest version stays 1, and an old manifest without owner keys reads unchanged.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/model/engine/managed/manifest/entry/enums.py (new):\n- @unique class ManifestOwner(StrEnum): ENGINE = \"engine\", TEAM = \"team\" (sorted by name, both under Attributes:).\nModule src/hscaffold/model/engine/managed/manifest/entry/exception/manifest_entry_exceptions.py, re-exported by the package hscaffold.model.engine.managed.manifest.entry.exception in a sorted __all__:\n- class SEInvalidManifestEntryException(SEInvalidManagedFileException), first, unchanged.\n- class SEManifestEntryInvalidHash(SEInvalidManifestEntryException), unchanged.\n- class SEManifestEntryInvalidOwner(SEInvalidManifestEntryException): raised for an owner that is neither a ManifestOwner nor one of its values.\n- class SEManifestEntryInvalidTeamEntry(SEInvalidManifestEntryException): raised for a team-owned entry whose tool is not \"team\", whose template is not \"none\", or that has an override.\nModule src/hscaffold/model/engine/managed/manifest/entry/entry.py:\n- class ManifestEntry(ManagedFile): ClassVars HASH_PATTERN (unchanged), TEAM_TOOL: ClassVar[str] = \"team\", TEAM_TEMPLATE: ClassVar[str] = \"none\".\n- Fields: hash: str (unchanged); owner: ManifestOwner = Field(default=ManifestOwner.ENGINE, description=...).\n- @field_validator(\"owner\", mode=\"before\") def validate_owner(cls, value: JsonValue) -> ManifestOwner: None becomes ENGINE; a ManifestOwner, or its value once stripped, gives the member; anything else (bool and int included) raises SEManifestEntryInvalidOwner(\"Invalid owner: {value!r}.\", \"Must be one of engine, team.\").\n- @model_validator(mode=\"after\") def validate_team_entry(self) -> ManifestEntry: raises SEManifestEntryInvalidTeamEntry when owner is TEAM and tool != TEAM_TOOL, template != TEAM_TEMPLATE or override is not None.\n- @property def is_team_owned(self) -> bool: owner is TEAM.\n- An entry read from a manifest without an \"owner\" key is ENGINE (D47: an old manifest behaves as before).\nModule src/hscaffold/model/engine/managed/manifest/manifest.py:\n- class Manifest(BaseModel): fields, SUPPORTED_VERSIONS (1,) and CURRENT_VERSION 1 unchanged. entry(path) and is_managed(path) are unchanged, and is_managed is True for a team-owned entry too.\n- @property def engine_files(self) -> List[ManifestEntry]: the entries whose owner is ENGINE, in manifest order.\n- @property def team_files(self) -> List[ManifestEntry]: the entries whose owner is TEAM, in manifest order.\n- def is_team_owned(self, path: str) -> bool: True only when the entry whose path equals path exactly is team-owned.",
    "done_when": "`uv run pytest tests/model/engine/managed/manifest -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/model/engine/managed/manifest` reports no error.",
    "interface": "Module src/hscaffold/model/engine/managed/manifest/entry/enums.py (new):\n- @unique class ManifestOwner(StrEnum): ENGINE = \"engine\", TEAM = \"team\" (sorted by name, both under Attributes:).\nModule src/hscaffold/model/engine/managed/manifest/entry/exception/manifest_entry_exceptions.py, re-exported by the package hscaffold.model.engine.managed.manifest.entry.exception in a sorted __all__:\n- class SEInvalidManifestEntryException(SEInvalidManagedFileException), first, unchanged.\n- class SEManifestEntryInvalidHash(SEInvalidManifestEntryException), unchanged.\n- class SEManifestEntryInvalidOwner(SEInvalidManifestEntryException): raised for an owner that is neither a ManifestOwner nor one of its values.\n- class SEManifestEntryInvalidTeamEntry(SEInvalidManifestEntryException): raised for a team-owned entry whose tool is not \"team\", whose template is not \"none\", or that has an override.\nModule src/hscaffold/model/engine/managed/manifest/entry/entry.py:\n- class ManifestEntry(ManagedFile): ClassVars HASH_PATTERN (unchanged), TEAM_TOOL: ClassVar[str] = \"team\", TEAM_TEMPLATE: ClassVar[str] = \"none\".\n- Fields: hash: str (unchanged); owner: ManifestOwner = Field(default=ManifestOwner.ENGINE, description=...).\n- @field_validator(\"owner\", mode=\"before\") def validate_owner(cls, value: JsonValue) -> ManifestOwner: None becomes ENGINE; a ManifestOwner, or its value once stripped, gives the member; anything else (bool and int included) raises SEManifestEntryInvalidOwner(\"Invalid owner: {value!r}.\", \"Must be one of engine, team.\").\n- @model_validator(mode=\"after\") def validate_team_entry(self) -> ManifestEntry: raises SEManifestEntryInvalidTeamEntry when owner is TEAM and tool != TEAM_TOOL, template != TEAM_TEMPLATE or override is not None.\n- @property def is_team_owned(self) -> bool: owner is TEAM.\n- An entry read from a manifest without an \"owner\" key is ENGINE (D47: an old manifest behaves as before).\nModule src/hscaffold/model/engine/managed/manifest/manifest.py:\n- class Manifest(BaseModel): fields, SUPPORTED_VERSIONS (1,) and CURRENT_VERSION 1 unchanged. entry(path) and is_managed(path) are unchanged, and is_managed is True for a team-owned entry too.\n- @property def engine_files(self) -> List[ManifestEntry]: the entries whose owner is ENGINE, in manifest order.\n- @property def team_files(self) -> List[ManifestEntry]: the entries whose owner is TEAM, in manifest order.\n- def is_team_owned(self, path: str) -> bool: True only when the entry whose path equals path exactly is team-owned.",
    "wave": 2
  },
  {
    "id": "K14",
    "title": "Models: the KEPT change kind and ChangePreview.kept",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/module/lifecycle/change/enums.py",
      "src/hscaffold/model/module/lifecycle/preview/preview.py"
    ],
    "brief": "Add the change kind KEPT and ChangePreview.kept so that the upgrade and uninstall previews can list a team-owned file as kept (REQ-T07-10: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, criterion 2; S-F3-01: docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md; UC-F3-01: docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md). K02's tests must pass. Keep the enum sorted and the property under the public banner (AGENT.md, File shape). Every existing use of ChangeKind keeps working, since `match` statements over ChangeKind that list members must still be exhaustive: check them with `uv run mypy`.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/model/module/lifecycle/change/enums.py: ChangeKind(StrEnum) gains KEPT = \"kept\". The members stay sorted by name: ADDED, CHANGED, DRIFTED, KEPT, ORPHAN, REMOVED, UNCHANGED. The Attributes: docstring lists KEPT as a file the engine leaves as it is because the team owns it.\nModule src/hscaffold/model/module/lifecycle/preview/preview.py: ChangePreview gains @property def kept(self) -> List[FileChange]: the changes of kind KEPT, in order. pending (ADDED, CHANGED, REMOVED), drifted, orphans, unchanged_count and is_up_to_date are unchanged. A KEPT change is neither pending nor drifted, so a preview of only KEPT and UNCHANGED changes is up to date.",
    "done_when": "`uv run pytest tests/model/module/lifecycle -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/model/module/lifecycle src/hscaffold/module/lifecycle` reports no new error.",
    "interface": "Module src/hscaffold/model/module/lifecycle/change/enums.py: ChangeKind(StrEnum) gains KEPT = \"kept\". The members stay sorted by name: ADDED, CHANGED, DRIFTED, KEPT, ORPHAN, REMOVED, UNCHANGED. The Attributes: docstring lists KEPT as a file the engine leaves as it is because the team owns it.\nModule src/hscaffold/model/module/lifecycle/preview/preview.py: ChangePreview gains @property def kept(self) -> List[FileChange]: the changes of kind KEPT, in order. pending (ADDED, CHANGED, REMOVED), drifted, orphans, unchanged_count and is_up_to_date are unchanged. A KEPT change is neither pending nor drifted, so a preview of only KEPT and UNCHANGED changes is up to date.",
    "wave": 2
  },
  {
    "id": "K15",
    "title": "Models: NameClash, ClashChoice and the report's clashes and team-owned files",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/model/module/lifecycle/own/__init__.py",
      "src/hscaffold/model/module/lifecycle/own/clash/__init__.py",
      "src/hscaffold/model/module/lifecycle/own/clash/enums.py",
      "src/hscaffold/model/module/lifecycle/own/clash/clash.py",
      "src/hscaffold/model/module/lifecycle/own/clash/exception/__init__.py",
      "src/hscaffold/model/module/lifecycle/own/clash/exception/name_clash_exceptions.py",
      "src/hscaffold/model/module/adoption/report/report.py",
      "src/hscaffold/model/module/adoption/report/exception/adoption_report_exceptions.py",
      "src/hscaffold/model/module/adoption/report/exception/__init__.py"
    ],
    "brief": "Create the NameClash model with its ClashChoice enum and exceptions, and add `clashes` and `team-owned` to AdoptionReport, so that the report lists each clash and its choice. This applies BR-F2-07 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md), E-F2-03 (docs/specs/02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md), BR-F2-08 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md) and UC-F2-07 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md). K03's tests must pass. Follow AGENT.md, Models, Pydantic models and Exceptions: messages read `Invalid <field>: {value!r}.` then `Must be ...`. The layout follows docs/specs/03-technical/repository-layout.md, with models in model/<layer>/<folder>/<entity>/.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/model/module/lifecycle/own/clash/enums.py (new): @unique class ClashChoice(StrEnum): OVERRIDE = \"override\", RENAME = \"rename\", REPLACE = \"replace\" (sorted by name).\nModule src/hscaffold/model/module/lifecycle/own/clash/exception/name_clash_exceptions.py (new), re-exported by the package hscaffold.model.module.lifecycle.own.clash.exception in a sorted __all__:\n- class SEInvalidNameClashException(SEInvalidModelException, imported from the package hscaffold.core.exception), first.\n- Then SENameClashInvalidChoice, SENameClashInvalidHiddenCommand, SENameClashInvalidPath, SENameClashInvalidRenamedTo and SENameClashSamePath, each subclassing SEInvalidNameClashException, sorted by name.\nModule src/hscaffold/model/module/lifecycle/own/clash/clash.py (new):\n- class NameClash(BaseModel): model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True).\n- path: str: the path of the team's file, which is also the harness's, relative to the scope root with \"/\". validate_path(mode=\"before\") strips it and raises SENameClashInvalidPath for a non-string or empty value, a backslash, an absolute or drive path, or an empty, \".\" or \"..\" segment.\n- renamed_to: str (key \"renamed-to\"): the final path the team's file takes on a rename, shown in the preview. Same rules; SENameClashInvalidRenamedTo.\n- choice: ClashChoice = ClashChoice.RENAME: None becomes RENAME; a member or its value gives the member; else SENameClashInvalidChoice.\n- hidden_command: Optional[str] = None (key \"hidden-command\"): the harness command that a kept override hides. None stays None; a non-empty string is stripped; else SENameClashInvalidHiddenCommand.\n- @model_validator(mode=\"after\") def validate_distinct_paths(self) -> NameClash: raises SENameClashSamePath when renamed_to equals path.\nModule src/hscaffold/model/module/adoption/report/report.py: AdoptionReport gains\n- clashes: List[NameClash] = Field(default_factory=list): each name clash and its choice (E-F2-03). validate_clashes(mode=\"before\") turns None into [] and raises SEAdoptionReportInvalidClashes when the value is no list.\n- team_owned: List[str] = Field(default_factory=list) (key \"team-owned\"): the files listed team-owned, relative with \"/\". validate_team_owned(mode=\"before\") turns None into [] and raises SEAdoptionReportInvalidTeamOwned for a non-list, or an item that is no non-empty string or that holds a backslash.\n- SEAdoptionReportInvalidClashes and SEAdoptionReportInvalidTeamOwned subclass the report's base exception, the first class of src/hscaffold/model/module/adoption/report/exception/adoption_report_exceptions.py. They are sorted by name in that file and re-exported in the package's sorted __all__.",
    "done_when": "`uv run pytest tests/model/module/lifecycle/own tests/model/module/adoption/report -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/model/module` reports no new error.",
    "interface": "Module src/hscaffold/model/module/lifecycle/own/clash/enums.py (new): @unique class ClashChoice(StrEnum): OVERRIDE = \"override\", RENAME = \"rename\", REPLACE = \"replace\" (sorted by name).\nModule src/hscaffold/model/module/lifecycle/own/clash/exception/name_clash_exceptions.py (new), re-exported by the package hscaffold.model.module.lifecycle.own.clash.exception in a sorted __all__:\n- class SEInvalidNameClashException(SEInvalidModelException, imported from the package hscaffold.core.exception), first.\n- Then SENameClashInvalidChoice, SENameClashInvalidHiddenCommand, SENameClashInvalidPath, SENameClashInvalidRenamedTo and SENameClashSamePath, each subclassing SEInvalidNameClashException, sorted by name.\nModule src/hscaffold/model/module/lifecycle/own/clash/clash.py (new):\n- class NameClash(BaseModel): model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True).\n- path: str: the path of the team's file, which is also the harness's, relative to the scope root with \"/\". validate_path(mode=\"before\") strips it and raises SENameClashInvalidPath for a non-string or empty value, a backslash, an absolute or drive path, or an empty, \".\" or \"..\" segment.\n- renamed_to: str (key \"renamed-to\"): the final path the team's file takes on a rename, shown in the preview. Same rules; SENameClashInvalidRenamedTo.\n- choice: ClashChoice = ClashChoice.RENAME: None becomes RENAME; a member or its value gives the member; else SENameClashInvalidChoice.\n- hidden_command: Optional[str] = None (key \"hidden-command\"): the harness command that a kept override hides. None stays None; a non-empty string is stripped; else SENameClashInvalidHiddenCommand.\n- @model_validator(mode=\"after\") def validate_distinct_paths(self) -> NameClash: raises SENameClashSamePath when renamed_to equals path.\nModule src/hscaffold/model/module/adoption/report/report.py: AdoptionReport gains\n- clashes: List[NameClash] = Field(default_factory=list): each name clash and its choice (E-F2-03). validate_clashes(mode=\"before\") turns None into [] and raises SEAdoptionReportInvalidClashes when the value is no list.\n- team_owned: List[str] = Field(default_factory=list) (key \"team-owned\"): the files listed team-owned, relative with \"/\". validate_team_owned(mode=\"before\") turns None into [] and raises SEAdoptionReportInvalidTeamOwned for a non-list, or an item that is no non-empty string or that holds a backslash.\n- SEAdoptionReportInvalidClashes and SEAdoptionReportInvalidTeamOwned subclass the report's base exception, the first class of src/hscaffold/model/module/adoption/report/exception/adoption_report_exceptions.py. They are sorted by name in that file and re-exported in the package's sorted __all__.",
    "wave": 2
  },
  {
    "id": "K16",
    "title": "Engine: the manifest file and the generation leave team-owned files alone",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K13"
    ],
    "files": [
      "src/hscaffold/engine/managed/file/manifest/manifest.py",
      "src/hscaffold/engine/managed/generation/generation.py"
    ],
    "brief": "Make ManifestFile.to_json leave out the `owner` key of engine entries, so that a manifest written before this ticket is saved byte for byte as it was. Make Generation.generate never write a team-owned path and keep its entry. This applies REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md: criteria 1 and 9, and its measure of 0 team-owned files changed), E-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md) and the reliability budget (docs/specs/05-non-functional/reliability-and-repeatability.md#measure: 0 files changed by a second run). K04's tests for test_file.py and test_generation.py must pass. Follow AGENT.md, Logging: WARNING for a skipped team-owned path, lazy arguments, no file content logged.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/engine/managed/file/manifest/manifest.py, class ManifestFile, signatures unchanged:\n- to_json(self, manifest: Manifest) -> str: an entry whose owner is ManifestOwner.ENGINE is written without the \"owner\" key, and a team-owned entry with \"owner\": \"team\". So a manifest with no team-owned entry is written byte for byte as before this ticket. Keys stay sorted and entries sorted by path.\n- parse/read/save are unchanged. An entry without \"owner\" reads as engine.\nModule src/hscaffold/engine/managed/generation/generation.py, class Generation, signatures unchanged:\n- generate(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest: a file of the batch whose path is team-owned in the manifest on disk is never written, and its team-owned entry is kept unchanged. This is logged at WARNING and never raised. Team-owned entries not in the batch are kept as they are. Everything else is unchanged.\nModule src/hscaffold/engine/managed/override/override.py, class OverrideFolder:\n- __init__(self, root: Path, folder: Optional[str] = None, comment_styles: Optional[Mapping[str, CommentStyle]] = None, app_config: Optional[AppConfigFile] = None, team_owned: Optional[Iterable[str]] = None, logger: Optional[Logger] = None) -> None. New attribute team_owned (FrozenSet[str]): the team-owned paths of the scope, backslashes read as \"/\".\n- TEAM_OWNED_CAUSE: ClassVar[str] = \"The override of {path} targets a team-owned file.\"\n- TEAM_OWNED_ACTION: ClassVar[str] = \"The team edits its own file directly: move the change into {path} and remove the override.\"\n- read(self, target: str) -> Optional[Override]: when the normalised target is team-owned and its override file exists, logs at ERROR and raises SEOverrideInvalid(TEAM_OWNED_CAUSE.format(path=target), TEAM_OWNED_ACTION.format(path=target)). Without an override file it returns None. Everything else is unchanged.\n- refused(self) -> List[str]: the targets of targets() that are team-owned, sorted.\n- orphans(self, generated: Iterable[str]) -> List[str]: unchanged, except that a team-owned target is never an orphan (refused() reports it).\n- merge_all is unchanged: a team-owned rendered path whose override is refused lands in the report's skipped.",
    "done_when": "`uv run pytest tests/engine/managed/file/manifest tests/engine/managed/generation -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/engine/managed` reports no new error.",
    "interface": "Module src/hscaffold/engine/managed/file/manifest/manifest.py, class ManifestFile, signatures unchanged:\n- to_json(self, manifest: Manifest) -> str: an entry whose owner is ManifestOwner.ENGINE is written without the \"owner\" key, and a team-owned entry with \"owner\": \"team\". So a manifest with no team-owned entry is written byte for byte as before this ticket. Keys stay sorted and entries sorted by path.\n- parse/read/save are unchanged. An entry without \"owner\" reads as engine.\nModule src/hscaffold/engine/managed/generation/generation.py, class Generation, signatures unchanged:\n- generate(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest: a file of the batch whose path is team-owned in the manifest on disk is never written, and its team-owned entry is kept unchanged. This is logged at WARNING and never raised. Team-owned entries not in the batch are kept as they are. Everything else is unchanged.\nModule src/hscaffold/engine/managed/override/override.py, class OverrideFolder:\n- __init__(self, root: Path, folder: Optional[str] = None, comment_styles: Optional[Mapping[str, CommentStyle]] = None, app_config: Optional[AppConfigFile] = None, team_owned: Optional[Iterable[str]] = None, logger: Optional[Logger] = None) -> None. New attribute team_owned (FrozenSet[str]): the team-owned paths of the scope, backslashes read as \"/\".\n- TEAM_OWNED_CAUSE: ClassVar[str] = \"The override of {path} targets a team-owned file.\"\n- TEAM_OWNED_ACTION: ClassVar[str] = \"The team edits its own file directly: move the change into {path} and remove the override.\"\n- read(self, target: str) -> Optional[Override]: when the normalised target is team-owned and its override file exists, logs at ERROR and raises SEOverrideInvalid(TEAM_OWNED_CAUSE.format(path=target), TEAM_OWNED_ACTION.format(path=target)). Without an override file it returns None. Everything else is unchanged.\n- refused(self) -> List[str]: the targets of targets() that are team-owned, sorted.\n- orphans(self, generated: Iterable[str]) -> List[str]: unchanged, except that a team-owned target is never an orphan (refused() reports it).\n- merge_all is unchanged: a team-owned rendered path whose override is refused lands in the report's skipped.",
    "wave": 3
  },
  {
    "id": "K17",
    "title": "Engine: an override of a team-owned file is refused",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K13"
    ],
    "files": [
      "src/hscaffold/engine/managed/override/override.py"
    ],
    "brief": "Make OverrideFolder take the scope's team-owned paths and refuse an override that targets one, with a message that the team edits its own file directly. This applies REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, criterion 8), E-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md), UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md) and I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md). K04's tests in tests/engine/managed/override/override/ must pass, and the existing override tests must stay green. Follow AGENT.md: Messages (one sentence per line, `# noqa: E501` on the first), log at ERROR before raising, and the logger stays the last constructor argument.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/engine/managed/file/manifest/manifest.py, class ManifestFile, signatures unchanged:\n- to_json(self, manifest: Manifest) -> str: an entry whose owner is ManifestOwner.ENGINE is written without the \"owner\" key, and a team-owned entry with \"owner\": \"team\". So a manifest with no team-owned entry is written byte for byte as before this ticket. Keys stay sorted and entries sorted by path.\n- parse/read/save are unchanged. An entry without \"owner\" reads as engine.\nModule src/hscaffold/engine/managed/generation/generation.py, class Generation, signatures unchanged:\n- generate(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest: a file of the batch whose path is team-owned in the manifest on disk is never written, and its team-owned entry is kept unchanged. This is logged at WARNING and never raised. Team-owned entries not in the batch are kept as they are. Everything else is unchanged.\nModule src/hscaffold/engine/managed/override/override.py, class OverrideFolder:\n- __init__(self, root: Path, folder: Optional[str] = None, comment_styles: Optional[Mapping[str, CommentStyle]] = None, app_config: Optional[AppConfigFile] = None, team_owned: Optional[Iterable[str]] = None, logger: Optional[Logger] = None) -> None. New attribute team_owned (FrozenSet[str]): the team-owned paths of the scope, backslashes read as \"/\".\n- TEAM_OWNED_CAUSE: ClassVar[str] = \"The override of {path} targets a team-owned file.\"\n- TEAM_OWNED_ACTION: ClassVar[str] = \"The team edits its own file directly: move the change into {path} and remove the override.\"\n- read(self, target: str) -> Optional[Override]: when the normalised target is team-owned and its override file exists, logs at ERROR and raises SEOverrideInvalid(TEAM_OWNED_CAUSE.format(path=target), TEAM_OWNED_ACTION.format(path=target)). Without an override file it returns None. Everything else is unchanged.\n- refused(self) -> List[str]: the targets of targets() that are team-owned, sorted.\n- orphans(self, generated: Iterable[str]) -> List[str]: unchanged, except that a team-owned target is never an orphan (refused() reports it).\n- merge_all is unchanged: a team-owned rendered path whose override is refused lands in the report's skipped.",
    "done_when": "`uv run pytest tests/engine/managed/override -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/engine/managed/override` reports no new error.",
    "interface": "Module src/hscaffold/engine/managed/file/manifest/manifest.py, class ManifestFile, signatures unchanged:\n- to_json(self, manifest: Manifest) -> str: an entry whose owner is ManifestOwner.ENGINE is written without the \"owner\" key, and a team-owned entry with \"owner\": \"team\". So a manifest with no team-owned entry is written byte for byte as before this ticket. Keys stay sorted and entries sorted by path.\n- parse/read/save are unchanged. An entry without \"owner\" reads as engine.\nModule src/hscaffold/engine/managed/generation/generation.py, class Generation, signatures unchanged:\n- generate(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest: a file of the batch whose path is team-owned in the manifest on disk is never written, and its team-owned entry is kept unchanged. This is logged at WARNING and never raised. Team-owned entries not in the batch are kept as they are. Everything else is unchanged.\nModule src/hscaffold/engine/managed/override/override.py, class OverrideFolder:\n- __init__(self, root: Path, folder: Optional[str] = None, comment_styles: Optional[Mapping[str, CommentStyle]] = None, app_config: Optional[AppConfigFile] = None, team_owned: Optional[Iterable[str]] = None, logger: Optional[Logger] = None) -> None. New attribute team_owned (FrozenSet[str]): the team-owned paths of the scope, backslashes read as \"/\".\n- TEAM_OWNED_CAUSE: ClassVar[str] = \"The override of {path} targets a team-owned file.\"\n- TEAM_OWNED_ACTION: ClassVar[str] = \"The team edits its own file directly: move the change into {path} and remove the override.\"\n- read(self, target: str) -> Optional[Override]: when the normalised target is team-owned and its override file exists, logs at ERROR and raises SEOverrideInvalid(TEAM_OWNED_CAUSE.format(path=target), TEAM_OWNED_ACTION.format(path=target)). Without an override file it returns None. Everything else is unchanged.\n- refused(self) -> List[str]: the targets of targets() that are team-owned, sorted.\n- orphans(self, generated: Iterable[str]) -> List[str]: unchanged, except that a team-owned target is never an orphan (refused() reports it).\n- merge_all is unchanged: a team-owned rendered path whose override is refused lands in the report's skipped.",
    "wave": 3
  },
  {
    "id": "K18",
    "title": "Engine: the tool folder's ways out and the review of changed team-owned files",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K13"
    ],
    "files": [
      "src/hscaffold/engine/managed/drift/folder/folder.py",
      "src/hscaffold/engine/managed/drift/owned/__init__.py",
      "src/hscaffold/engine/managed/drift/owned/owned.py"
    ],
    "brief": "Give ToolFolder the fix that names both ways out of an unlisted file. Create OwnedFileReview, which finds the team-owned files changed since their last scan, scans them for commands, network and secrets with SafetyScan, asks about each finding in a terminal, and records the new hash only once its findings are answered. This applies REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, criteria 3 and 4), REQ-T08-06 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md), UC-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md) and REQ-T13-08 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md). K05's tests must pass. Follow AGENT.md:\n- one class per file, the logger last and stored itself, docstrings with Attributes/Args/Returns/Raises;\n- no file content logged (NFR-SEC-02);\n- the class writes no file;\n- it sits in engine/, so it imports only engine, extension, core and model (D54).\n\nInterface (the tests and the code meet on it): Module src/hscaffold/engine/managed/drift/folder/folder.py, class ToolFolder (constructor unchanged: root: Path, folders: Sequence[str], managed: Iterable[str], exceptions: Sequence[str], logger: Optional[Logger] = None):\n- UNMANAGED_DETAIL: ClassVar[str] = \"neither managed, team-owned nor an exception\"\n- WAYS_OUT: ClassVar[str] = \"Mark it team-owned with hscaffold own add {path}, or move it to .hscaffold/overrides/ when it changes a managed file.\"\n- `managed` holds every path of the manifest, team-owned ones included, so a team-owned file is never reported.\n- def fix(self, path: str) -> str: WAYS_OUT formatted with path.\n- unmanaged() -> List[str] and report() -> DriftReport are unchanged in shape. report() gives one DriftState.DRIFTED finding per unmanaged path, with detail UNMANAGED_DETAIL.\nModule src/hscaffold/engine/managed/drift/owned/owned.py (new):\n- class OwnedFileReview: compares the team-owned files of a manifest with their recorded hash, scans the changed ones, and asks about their findings.\n- RECORD_QUESTION: ClassVar[str] = \"Keep {path} team-owned with its new content?\"\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, scan: Optional[SafetyScan] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n- def changed(self, manifest: Manifest) -> List[Tuple[ManifestEntry, bytes]]: the team-owned entries (manifest.team_files) whose file exists and whose TextFile digest differs from the entry's hash, each with its bytes, sorted by path. A missing or unreadable team file is skipped and logged at WARNING, never raised.\n- def findings(self, manifest: Manifest) -> List[SafetyScanFinding]: SafetyScan.scan_batch of changed(manifest).\n- def record(self, manifest: Manifest, paths: Sequence[str]) -> Manifest: a copy of the manifest whose team-owned entries of these paths carry the hash of the file now on disk. Other entries are unchanged.\n- def review(self, manifest: Manifest) -> Manifest: a changed file with no finding is recorded. For each changed file with findings, its questions (SafetyScan.questions) are shown with SafetyScan.display, then ConfirmPrompt(console, RECORD_QUESTION.format(path=...), \"--yes\", default=False).ask() is asked:\n  - YES records its hash;\n  - NO keeps the old hash, so it is asked again next time;\n  - UNATTENDED prints each of its questions with SafetyScan.display_warning and records nothing for it.\n  Returns the manifest to save. It writes no file.\nImports: SafetyScan from hscaffold.engine.managed.generation.scan.scan, SafetyScanFinding from hscaffold.model.engine.managed.safety.scan.finding.finding, TextFile from hscaffold.core.file.text.text, ConfirmPrompt from hscaffold.core.terminal.prompt.confirm, ConfirmAnswer from hscaffold.core.terminal.prompt.enums.\nDriftCheck in src/hscaffold/engine/managed/drift/drift.py is unchanged: its callers pass only the engine entries.",
    "done_when": "`uv run pytest tests/engine/managed/drift -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/engine/managed/drift` reports no error.",
    "interface": "Module src/hscaffold/engine/managed/drift/folder/folder.py, class ToolFolder (constructor unchanged: root: Path, folders: Sequence[str], managed: Iterable[str], exceptions: Sequence[str], logger: Optional[Logger] = None):\n- UNMANAGED_DETAIL: ClassVar[str] = \"neither managed, team-owned nor an exception\"\n- WAYS_OUT: ClassVar[str] = \"Mark it team-owned with hscaffold own add {path}, or move it to .hscaffold/overrides/ when it changes a managed file.\"\n- `managed` holds every path of the manifest, team-owned ones included, so a team-owned file is never reported.\n- def fix(self, path: str) -> str: WAYS_OUT formatted with path.\n- unmanaged() -> List[str] and report() -> DriftReport are unchanged in shape. report() gives one DriftState.DRIFTED finding per unmanaged path, with detail UNMANAGED_DETAIL.\nModule src/hscaffold/engine/managed/drift/owned/owned.py (new):\n- class OwnedFileReview: compares the team-owned files of a manifest with their recorded hash, scans the changed ones, and asks about their findings.\n- RECORD_QUESTION: ClassVar[str] = \"Keep {path} team-owned with its new content?\"\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, scan: Optional[SafetyScan] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n- def changed(self, manifest: Manifest) -> List[Tuple[ManifestEntry, bytes]]: the team-owned entries (manifest.team_files) whose file exists and whose TextFile digest differs from the entry's hash, each with its bytes, sorted by path. A missing or unreadable team file is skipped and logged at WARNING, never raised.\n- def findings(self, manifest: Manifest) -> List[SafetyScanFinding]: SafetyScan.scan_batch of changed(manifest).\n- def record(self, manifest: Manifest, paths: Sequence[str]) -> Manifest: a copy of the manifest whose team-owned entries of these paths carry the hash of the file now on disk. Other entries are unchanged.\n- def review(self, manifest: Manifest) -> Manifest: a changed file with no finding is recorded. For each changed file with findings, its questions (SafetyScan.questions) are shown with SafetyScan.display, then ConfirmPrompt(console, RECORD_QUESTION.format(path=...), \"--yes\", default=False).ask() is asked:\n  - YES records its hash;\n  - NO keeps the old hash, so it is asked again next time;\n  - UNATTENDED prints each of its questions with SafetyScan.display_warning and records nothing for it.\n  Returns the manifest to save. It writes no file.\nImports: SafetyScan from hscaffold.engine.managed.generation.scan.scan, SafetyScanFinding from hscaffold.model.engine.managed.safety.scan.finding.finding, TextFile from hscaffold.core.file.text.text, ConfirmPrompt from hscaffold.core.terminal.prompt.confirm, ConfirmAnswer from hscaffold.core.terminal.prompt.enums.\nDriftCheck in src/hscaffold/engine/managed/drift/drift.py is unchanged: its callers pass only the engine entries.",
    "wave": 3
  },
  {
    "id": "K19",
    "title": "Module own: its errors, the owned entry and the tool folder set",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K12",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/own/__init__.py",
      "src/hscaffold/module/lifecycle/own/exception/__init__.py",
      "src/hscaffold/module/lifecycle/own/exception/own_errors.py",
      "src/hscaffold/module/lifecycle/own/entry/__init__.py",
      "src/hscaffold/module/lifecycle/own/entry/entry.py",
      "src/hscaffold/module/lifecycle/own/folder/__init__.py",
      "src/hscaffold/module/lifecycle/own/folder/folder.py"
    ],
    "brief": "Create the base of module/lifecycle/own/: the SEOwnError family, OwnedEntry (path normalisation, the refusal of generated paths, the kind of a team file from the `team-file-kinds` catalogue K12 added, the team entry) and ToolFolderSet (the chosen tools' folders and exceptions through the adapters). This applies REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, criteria 1 and 6), BR-F2-08 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md), REQ-T13-04 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md), UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md) and E-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md). K06's tests of exception/, entry/ and folder/ must pass. Read the catalogue with AppConfigFile (hscaffold.core.config.app.file), as OverrideFolder does. Follow AGENT.md, Exceptions (`<domain>_errors.py`, base first) and Logging (ERROR before each raise).\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/lifecycle/own/exception/own_errors.py (new), re-exported by the package hscaffold.module.lifecycle.own.exception in a sorted __all__, base class first:\n- class SEOwnError(SELifecycleError of hscaffold.module.lifecycle.exception): base class for every error raised while marking or unmarking a team-owned file; EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.\n- class SEOwnClashUnmovable(SEOwnError): a clashing file cannot be renamed or copied; EXIT_CODE = ExitCode.FAILURE.\n- class SEOwnNotInstalled(SEOwnError): the scope has no manifest.\n- class SEOwnPathGenerated(SEOwnError): the path is a managed file, an exception or a personal settings file. Its action names the overrides folder \".hscaffold/overrides/\" as the way to change it.\n- class SEOwnPathInvalid(SEOwnError): absolute, with a drive, or with an empty, \".\" or \"..\" segment.\n- class SEOwnPathMissing(SEOwnError): no file at the path.\n- class SEOwnPathNotInToolFolder(SEOwnError): the path is in no folder of a chosen tool.\n- class SEOwnPathNotOwned(SEOwnError): the path is not a team-owned entry.\nModule src/hscaffold/module/lifecycle/own/entry/entry.py (new):\n- class OwnedEntry: SECTION: ClassVar[str] = \"team-file-kinds\"; FOLDERS_KEY: ClassVar[str] = \"folders\"; DEFAULT_KEY: ClassVar[str] = \"default\".\n- def __init__(self, app_config: Optional[AppConfigFile] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n- def normalise(self, path: str) -> str: backslashes read as \"/\", and a leading \"./\" dropped. Raises SEOwnPathInvalid for an empty, absolute or drive path, or one with an empty, \".\" or \"..\" segment.\n- def check(self, path: str, manifest: Optional[Manifest], folders: Sequence[str], exceptions: Sequence[str]) -> None: raises SEOwnPathGenerated when an engine entry of the manifest has the path, or when an exception covers it (an exact path, or a folder exception ending with \"/\" that the path is below). Raises SEOwnPathNotInToolFolder when no folder of folders holds the path.\n- def kind_of(self, path: str, folders: Sequence[str]) -> ManagedFileKind: the first segment below the tool folder that holds the path, looked up in the \"folders\" mapping of the app.yaml section \"team-file-kinds\"; its \"default\" when it is not listed.\n- def build(self, path: str, content: bytes, folders: Sequence[str]) -> ManifestEntry: ManifestEntry(path=path, tool=\"team\", kind=kind_of(...), template=\"none\", owner=ManifestOwner.TEAM, hash=TextFile().digest(content)).\nModule src/hscaffold/module/lifecycle/own/folder/folder.py (new):\n- class ToolFolderSet: def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n- def folders(self, config: HarnessConfig, scope: AiToolScope) -> List[str]: the tool_folders(scope) of every adapter of lookup.ai_tools(config, scope, None), each once, in order. An adapter that does not declare the scope (its SEAdapterScopeUnsupported) gives none and is logged at DEBUG.\n- def exceptions(self, config: HarnessConfig, scope: AiToolScope) -> List[str]: the folder_exceptions(scope) of those adapters, likewise.\nModule src/hscaffold/module/lifecycle/own/clash/clash.py (new):\n- class NameClashResolver: SECTION: ClassVar[str] = \"adoption\"; SUFFIX_KEY: ClassVar[str] = \"rename-suffix\"; DEFAULT_SUFFIX: ClassVar[str] = \"-team\"; OVERRIDES_FOLDER: ClassVar[str] = \".hscaffold/overrides\"; QUESTION: ClassVar[str] = \"{path} has the name of a harness file. Rename yours, keep it as an override, or replace it after its backup?\"; OPTIONS: ClassVar[Tuple[ClashChoice, ...]] = (ClashChoice.RENAME, ClashChoice.OVERRIDE, ClashChoice.REPLACE); COMMAND_KINDS: ClassVar[Tuple[ManagedFileKind, ...]] = (ManagedFileKind.COMMAND, ManagedFileKind.SKILL).\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None. Attribute suffix (str): adoption.rename-suffix of app.yaml, DEFAULT_SUFFIX when the section or key is absent.\n- def find(self, files: Sequence[Tuple[ManagedFile, bytes]], manifest: Optional[Manifest], folders: Sequence[str]) -> List[NameClash]: a clash is a rendered file that meets all four conditions:\n  - its path is inside one of folders;\n  - a file exists at that path on disk;\n  - its bytes differ from the render;\n  - it is no engine entry of the manifest: a team-owned entry or no entry.\n  A byte-for-byte identical file is no clash. Each clash gets renamed_to = renamed(path, rendered paths) and choice RENAME. hidden_command is the entity name when the file's kind is in COMMAND_KINDS, else None. Sorted by path. It only reads.\n- def renamed(self, path: str, taken: Iterable[str]) -> str: when a folder sits between the tool's kind folder and the file (\".claude/skills/board/SKILL.md\"), that folder takes the suffix (\".claude/skills/board-team/SKILL.md\"). Otherwise the file stem takes it (\".claude/agents/planner.md\" -> \".claude/agents/planner-team.md\"). \"-2\", \"-3\"... is appended after the suffix while the renamed entity exists on disk or a path of taken is inside it.\n- def ask(self, clashes: Sequence[NameClash], assume_yes: bool) -> Optional[List[NameClash]]: with assume_yes, every clash is returned with choice RENAME and no question. Otherwise ChoicePrompt(console, QUESTION.format(path=...), \"--yes\", [choice values in OPTIONS order], default=\"rename\") is asked per clash. Returns None when no terminal can answer, the way ChoicePrompt reports an unattended run (read src/hscaffold/core/terminal/prompt/choice/choice.py), so nothing is written.\n- def move(self, clashes: Sequence[NameClash]) -> List[str]: by choice:\n  - RENAME: the entity (folder or file) moves to its renamed place, and the new paths of every file moved are returned, sorted, with \"/\", to be listed team-owned;\n  - OVERRIDE: the team's file is copied, not moved, to OVERRIDES_FOLDER/<path>;\n  - REPLACE: nothing is moved, since the caller backs the file up and the harness's file is written.\n  An OSError raises SEOwnClashUnmovable, logged at ERROR.\n- def batch(self, files: Sequence[Tuple[ManagedFile, bytes]], clashes: Sequence[NameClash]) -> List[Tuple[ManagedFile, bytes]]: the file of each OVERRIDE clash gets override=\"<OVERRIDES_FOLDER>/<path>\" and the team's bytes read from the disk. Every other file is unchanged.",
    "done_when": "`uv run pytest tests/module/lifecycle/own/exception tests/module/lifecycle/own/entry tests/module/lifecycle/own/folder -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/lifecycle/own` reports no error.",
    "interface": "Module src/hscaffold/module/lifecycle/own/exception/own_errors.py (new), re-exported by the package hscaffold.module.lifecycle.own.exception in a sorted __all__, base class first:\n- class SEOwnError(SELifecycleError of hscaffold.module.lifecycle.exception): base class for every error raised while marking or unmarking a team-owned file; EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.\n- class SEOwnClashUnmovable(SEOwnError): a clashing file cannot be renamed or copied; EXIT_CODE = ExitCode.FAILURE.\n- class SEOwnNotInstalled(SEOwnError): the scope has no manifest.\n- class SEOwnPathGenerated(SEOwnError): the path is a managed file, an exception or a personal settings file. Its action names the overrides folder \".hscaffold/overrides/\" as the way to change it.\n- class SEOwnPathInvalid(SEOwnError): absolute, with a drive, or with an empty, \".\" or \"..\" segment.\n- class SEOwnPathMissing(SEOwnError): no file at the path.\n- class SEOwnPathNotInToolFolder(SEOwnError): the path is in no folder of a chosen tool.\n- class SEOwnPathNotOwned(SEOwnError): the path is not a team-owned entry.\nModule src/hscaffold/module/lifecycle/own/entry/entry.py (new):\n- class OwnedEntry: SECTION: ClassVar[str] = \"team-file-kinds\"; FOLDERS_KEY: ClassVar[str] = \"folders\"; DEFAULT_KEY: ClassVar[str] = \"default\".\n- def __init__(self, app_config: Optional[AppConfigFile] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n- def normalise(self, path: str) -> str: backslashes read as \"/\", and a leading \"./\" dropped. Raises SEOwnPathInvalid for an empty, absolute or drive path, or one with an empty, \".\" or \"..\" segment.\n- def check(self, path: str, manifest: Optional[Manifest], folders: Sequence[str], exceptions: Sequence[str]) -> None: raises SEOwnPathGenerated when an engine entry of the manifest has the path, or when an exception covers it (an exact path, or a folder exception ending with \"/\" that the path is below). Raises SEOwnPathNotInToolFolder when no folder of folders holds the path.\n- def kind_of(self, path: str, folders: Sequence[str]) -> ManagedFileKind: the first segment below the tool folder that holds the path, looked up in the \"folders\" mapping of the app.yaml section \"team-file-kinds\"; its \"default\" when it is not listed.\n- def build(self, path: str, content: bytes, folders: Sequence[str]) -> ManifestEntry: ManifestEntry(path=path, tool=\"team\", kind=kind_of(...), template=\"none\", owner=ManifestOwner.TEAM, hash=TextFile().digest(content)).\nModule src/hscaffold/module/lifecycle/own/folder/folder.py (new):\n- class ToolFolderSet: def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n- def folders(self, config: HarnessConfig, scope: AiToolScope) -> List[str]: the tool_folders(scope) of every adapter of lookup.ai_tools(config, scope, None), each once, in order. An adapter that does not declare the scope (its SEAdapterScopeUnsupported) gives none and is logged at DEBUG.\n- def exceptions(self, config: HarnessConfig, scope: AiToolScope) -> List[str]: the folder_exceptions(scope) of those adapters, likewise.\nModule src/hscaffold/module/lifecycle/own/clash/clash.py (new):\n- class NameClashResolver: SECTION: ClassVar[str] = \"adoption\"; SUFFIX_KEY: ClassVar[str] = \"rename-suffix\"; DEFAULT_SUFFIX: ClassVar[str] = \"-team\"; OVERRIDES_FOLDER: ClassVar[str] = \".hscaffold/overrides\"; QUESTION: ClassVar[str] = \"{path} has the name of a harness file. Rename yours, keep it as an override, or replace it after its backup?\"; OPTIONS: ClassVar[Tuple[ClashChoice, ...]] = (ClashChoice.RENAME, ClashChoice.OVERRIDE, ClashChoice.REPLACE); COMMAND_KINDS: ClassVar[Tuple[ManagedFileKind, ...]] = (ManagedFileKind.COMMAND, ManagedFileKind.SKILL).\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None. Attribute suffix (str): adoption.rename-suffix of app.yaml, DEFAULT_SUFFIX when the section or key is absent.\n- def find(self, files: Sequence[Tuple[ManagedFile, bytes]], manifest: Optional[Manifest], folders: Sequence[str]) -> List[NameClash]: a clash is a rendered file that meets all four conditions:\n  - its path is inside one of folders;\n  - a file exists at that path on disk;\n  - its bytes differ from the render;\n  - it is no engine entry of the manifest: a team-owned entry or no entry.\n  A byte-for-byte identical file is no clash. Each clash gets renamed_to = renamed(path, rendered paths) and choice RENAME. hidden_command is the entity name when the file's kind is in COMMAND_KINDS, else None. Sorted by path. It only reads.\n- def renamed(self, path: str, taken: Iterable[str]) -> str: when a folder sits between the tool's kind folder and the file (\".claude/skills/board/SKILL.md\"), that folder takes the suffix (\".claude/skills/board-team/SKILL.md\"). Otherwise the file stem takes it (\".claude/agents/planner.md\" -> \".claude/agents/planner-team.md\"). \"-2\", \"-3\"... is appended after the suffix while the renamed entity exists on disk or a path of taken is inside it.\n- def ask(self, clashes: Sequence[NameClash], assume_yes: bool) -> Optional[List[NameClash]]: with assume_yes, every clash is returned with choice RENAME and no question. Otherwise ChoicePrompt(console, QUESTION.format(path=...), \"--yes\", [choice values in OPTIONS order], default=\"rename\") is asked per clash. Returns None when no terminal can answer, the way ChoicePrompt reports an unattended run (read src/hscaffold/core/terminal/prompt/choice/choice.py), so nothing is written.\n- def move(self, clashes: Sequence[NameClash]) -> List[str]: by choice:\n  - RENAME: the entity (folder or file) moves to its renamed place, and the new paths of every file moved are returned, sorted, with \"/\", to be listed team-owned;\n  - OVERRIDE: the team's file is copied, not moved, to OVERRIDES_FOLDER/<path>;\n  - REPLACE: nothing is moved, since the caller backs the file up and the harness's file is written.\n  An OSError raises SEOwnClashUnmovable, logged at ERROR.\n- def batch(self, files: Sequence[Tuple[ManagedFile, bytes]], clashes: Sequence[NameClash]) -> List[Tuple[ManagedFile, bytes]]: the file of each OVERRIDE clash gets override=\"<OVERRIDES_FOLDER>/<path>\" and the team's bytes read from the disk. Every other file is unchanged.",
    "wave": 3
  },
  {
    "id": "K21",
    "title": "Upgrade: the diff and the preview list team-owned files as kept",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K13",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/upgrade/diff/diff.py",
      "src/hscaffold/module/lifecycle/upgrade/preview/preview.py"
    ],
    "brief": "Make UpgradeDiff never mark a team-owned file removed or drifted: it is KEPT, or KEPT with the clash reason when the harness now renders its path with other bytes. Make UpgradePreview print the kept changes. This applies REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, criteria 2 and 7), UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md) and S-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md, a word beside each marker). K08's tests in tests/module/lifecycle/upgrade/diff and tests/module/lifecycle/upgrade/preview must pass, and the other upgrade tests stay green. These two files lie outside the roadmap's paths for T9.38 and are changed only as the criteria need (TICKET.md, Assumptions).\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/lifecycle/upgrade/diff/diff.py, class UpgradeDiff (signatures unchanged):\n- TEAM_OWNED: ClassVar[str] = \"team-owned, kept\"; TEAM_CLASH: ClassVar[str] = \"team-owned, the harness now writes this path\".\n- compare(self, scope: AiToolScope, files: Sequence[Tuple[ManagedFile, bytes]], overrides: OverrideReport, manifest: Optional[Manifest], engine_to: str) -> ChangePreview:\n  - a team-owned entry that is not rendered gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_OWNED), never REMOVED or DRIFTED;\n  - a rendered path whose entry is team-owned gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_CLASH) when the disk differs from the render, and UNCHANGED when it is byte-identical;\n  - everything else is unchanged.\nModule src/hscaffold/module/lifecycle/upgrade/preview/preview.py, class UpgradePreview (signatures unchanged): its word and line-kind maps gain ChangeKind.KEPT -> \"kept\" and LineKind.INFORMATION. display(preview) prints one line per change of preview.kept (word, path, reason) after the pending changes, and after the up-to-date line when the preview is up to date.\nModule src/hscaffold/module/lifecycle/upgrade/upgrade.py, class Upgrade (constructor and public signatures unchanged; upgrade() -> ExitCode):\n- For each scope, after reading the manifest and unless dry_run: manifest = OwnedFileReview(root, console).review(manifest), saved with ManifestFile().save when it differs (REQ-T07-10 criterion 3, asked at the next upgrade).\n- clashes = [c for c in NameClashResolver(root, console).find(files, manifest, folders) if manifest.is_team_owned(c.path)], with folders = ToolFolderSet(self.lookup).folders(config, scope). A clash path is left out of the batch unless it is resolved.\n- When there are clashes and it is no dry run, resolver.ask(clashes, assume_yes) is asked before WRITE_QUESTION. None means no file is written for those paths. Otherwise, by choice:\n  - RENAME: move(), the old team entry dropped, and an OwnedEntry().build entry saved for each moved path; the harness's file is written. A line \"Renamed {path} to {renamed_to}.\" is printed.\n  - OVERRIDE: move() copies the file into the overrides folder, the team entry is dropped, and the path is written from batch().\n  - REPLACE: BackupFolder(root).save([path], stamp), the team entry is dropped, and the harness's file is written.\n- Team-owned files are never removed or written otherwise. A second run on the same input changes no file and not the manifest.\nUses: OwnedFileReview (hscaffold.engine.managed.drift.owned.owned), NameClashResolver (hscaffold.module.lifecycle.own.clash.clash), ToolFolderSet (hscaffold.module.lifecycle.own.folder.folder), OwnedEntry (hscaffold.module.lifecycle.own.entry.entry), ClashChoice and NameClash (hscaffold.model.module.lifecycle.own.clash), and ManifestEntry.owner / Manifest.team_files / engine_files / is_team_owned (hscaffold.model.engine.managed.manifest).",
    "done_when": "`uv run pytest tests/module/lifecycle/upgrade/diff tests/module/lifecycle/upgrade/preview -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/lifecycle/upgrade` reports no new error.",
    "interface": "Module src/hscaffold/module/lifecycle/upgrade/diff/diff.py, class UpgradeDiff (signatures unchanged):\n- TEAM_OWNED: ClassVar[str] = \"team-owned, kept\"; TEAM_CLASH: ClassVar[str] = \"team-owned, the harness now writes this path\".\n- compare(self, scope: AiToolScope, files: Sequence[Tuple[ManagedFile, bytes]], overrides: OverrideReport, manifest: Optional[Manifest], engine_to: str) -> ChangePreview:\n  - a team-owned entry that is not rendered gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_OWNED), never REMOVED or DRIFTED;\n  - a rendered path whose entry is team-owned gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_CLASH) when the disk differs from the render, and UNCHANGED when it is byte-identical;\n  - everything else is unchanged.\nModule src/hscaffold/module/lifecycle/upgrade/preview/preview.py, class UpgradePreview (signatures unchanged): its word and line-kind maps gain ChangeKind.KEPT -> \"kept\" and LineKind.INFORMATION. display(preview) prints one line per change of preview.kept (word, path, reason) after the pending changes, and after the up-to-date line when the preview is up to date.\nModule src/hscaffold/module/lifecycle/upgrade/upgrade.py, class Upgrade (constructor and public signatures unchanged; upgrade() -> ExitCode):\n- For each scope, after reading the manifest and unless dry_run: manifest = OwnedFileReview(root, console).review(manifest), saved with ManifestFile().save when it differs (REQ-T07-10 criterion 3, asked at the next upgrade).\n- clashes = [c for c in NameClashResolver(root, console).find(files, manifest, folders) if manifest.is_team_owned(c.path)], with folders = ToolFolderSet(self.lookup).folders(config, scope). A clash path is left out of the batch unless it is resolved.\n- When there are clashes and it is no dry run, resolver.ask(clashes, assume_yes) is asked before WRITE_QUESTION. None means no file is written for those paths. Otherwise, by choice:\n  - RENAME: move(), the old team entry dropped, and an OwnedEntry().build entry saved for each moved path; the harness's file is written. A line \"Renamed {path} to {renamed_to}.\" is printed.\n  - OVERRIDE: move() copies the file into the overrides folder, the team entry is dropped, and the path is written from batch().\n  - REPLACE: BackupFolder(root).save([path], stamp), the team entry is dropped, and the harness's file is written.\n- Team-owned files are never removed or written otherwise. A second run on the same input changes no file and not the manifest.\nUses: OwnedFileReview (hscaffold.engine.managed.drift.owned.owned), NameClashResolver (hscaffold.module.lifecycle.own.clash.clash), ToolFolderSet (hscaffold.module.lifecycle.own.folder.folder), OwnedEntry (hscaffold.module.lifecycle.own.entry.entry), ClashChoice and NameClash (hscaffold.model.module.lifecycle.own.clash), and ManifestEntry.owner / Manifest.team_files / engine_files / is_team_owned (hscaffold.model.engine.managed.manifest).",
    "wave": 3
  },
  {
    "id": "K29",
    "title": "Adoption: the report file and the screen list team-owned files and clashes",
    "agent": "implementer",
    "depends_on": [
      "K10",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/adoption/install/report/report.py",
      "src/hscaffold/module/adoption/install/view/view.py"
    ],
    "brief": "Make `.hscaffold/adoption/report.md` (AdoptionReportFile) and the adoption report screen (InstallView) list the files kept team-owned and each name clash with its choice, its final name and, for an override, the harness command it hides. This applies E-F2-03 (docs/specs/02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md), S-F2-03 (docs/specs/02-functional/f02-project-adoption/screens/s-f2-03-adoption-report.md: labels in the same column as the others, plain words, forward slashes), BR-F2-07 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md) and BR-F2-08 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md). K10's tests in tests/module/adoption/install/report and view must pass, and the existing ones stay green. If a template under src/hscaffold/conf/templates/ renders report.md, the change belongs there: name it in blocked_by, since this task does not own it.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/adoption/install/team/team.py (new):\n- class OwnedFileSearch: TEAM_REASON: ClassVar[str] = \"kept, team-owned\".\n- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n- def find(self, folders: Sequence[str], exceptions: Sequence[str], generated: Iterable[str], clashes: Iterable[str]) -> List[str]: ToolFolder(root, folders, [*generated, *clashes], exceptions).unmanaged(). These are the files of the chosen tools' project folders that the harness does not generate, that no exception covers (personal settings files included) and that do not clash; sorted, with \"/\". It only reads.\n- def changes(self, paths: Sequence[str]) -> List[FileChange]: FileChange(path=path, kind=ChangeKind.KEPT, reason=TEAM_REASON) for each path, in order.\nModule src/hscaffold/module/adoption/install/retire/retire.py (new):\n- class RuleFileRetirement: QUESTION: ClassVar[str] = \"Remove {path}? Every rule of it is now a harness rule, and a backup is saved first.\"\n- def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n- def candidates(self, team_paths: Sequence[str], rules: Sequence[ExtractedRule]) -> List[str]: the team paths that at least one extracted rule comes from (a RuleSource whose path equals it), and from which every such rule has a kept status (AdoptedRuleFiles.KEPT); sorted.\n- def ask(self, candidates: Sequence[str], assume_yes: bool) -> List[str]: the paths to remove. ConfirmPrompt(console, QUESTION.format(path=...), \"--yes\", default=False) is asked per path, so keep comes first. assume_yes, NO and UNATTENDED keep the file.\nModule src/hscaffold/module/adoption/install/write/write.py, class InstallWrite:\n- write(self, files: Sequence[Tuple[ManagedFile, bytes]], config_text: str, backups: Sequence[ReportBackup], owned: Sequence[ManifestEntry] = ()) -> Manifest: as before, then the team-owned entries of owned are added to the manifest (replacing an entry of the same path) and saved through ManifestFile. Their files are never written. Returns the manifest saved.\nModule src/hscaffold/module/adoption/install/report/report.py, class AdoptionReportFile: write(report) also writes:\n- a \"Team-owned\" section listing report.team_owned;\n- a \"Clashes\" section with one line per report.clashes item: path, choice value, renamed_to when the choice is rename, and \"hides the harness command <hidden_command>\" when the choice is override and hidden_command is set.\nModule src/hscaffold/module/adoption/install/view/view.py, class InstallView: display(report) also prints:\n- a line labelled \"Team-owned\" with \"{n} files kept, listed in the manifest\" when report.team_owned is not empty;\n- a block labelled \"Clashes\" with one line per clash: path, choice value, the final name for a rename, and the hidden command for an override.\nModel fields used: AdoptionReport.clashes: List[NameClash] and AdoptionReport.team_owned: List[str] (hscaffold.model.module.adoption.report.report); NameClash(path, renamed_to, choice: ClashChoice, hidden_command) (hscaffold.model.module.lifecycle.own.clash.clash); ManifestEntry.owner (hscaffold.model.engine.managed.manifest.entry.entry); ChangeKind.KEPT.",
    "done_when": "`uv run pytest tests/module/adoption/install/report tests/module/adoption/install/view -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/adoption/install` reports no new error.",
    "interface": "Module src/hscaffold/module/adoption/install/team/team.py (new):\n- class OwnedFileSearch: TEAM_REASON: ClassVar[str] = \"kept, team-owned\".\n- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n- def find(self, folders: Sequence[str], exceptions: Sequence[str], generated: Iterable[str], clashes: Iterable[str]) -> List[str]: ToolFolder(root, folders, [*generated, *clashes], exceptions).unmanaged(). These are the files of the chosen tools' project folders that the harness does not generate, that no exception covers (personal settings files included) and that do not clash; sorted, with \"/\". It only reads.\n- def changes(self, paths: Sequence[str]) -> List[FileChange]: FileChange(path=path, kind=ChangeKind.KEPT, reason=TEAM_REASON) for each path, in order.\nModule src/hscaffold/module/adoption/install/retire/retire.py (new):\n- class RuleFileRetirement: QUESTION: ClassVar[str] = \"Remove {path}? Every rule of it is now a harness rule, and a backup is saved first.\"\n- def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n- def candidates(self, team_paths: Sequence[str], rules: Sequence[ExtractedRule]) -> List[str]: the team paths that at least one extracted rule comes from (a RuleSource whose path equals it), and from which every such rule has a kept status (AdoptedRuleFiles.KEPT); sorted.\n- def ask(self, candidates: Sequence[str], assume_yes: bool) -> List[str]: the paths to remove. ConfirmPrompt(console, QUESTION.format(path=...), \"--yes\", default=False) is asked per path, so keep comes first. assume_yes, NO and UNATTENDED keep the file.\nModule src/hscaffold/module/adoption/install/write/write.py, class InstallWrite:\n- write(self, files: Sequence[Tuple[ManagedFile, bytes]], config_text: str, backups: Sequence[ReportBackup], owned: Sequence[ManifestEntry] = ()) -> Manifest: as before, then the team-owned entries of owned are added to the manifest (replacing an entry of the same path) and saved through ManifestFile. Their files are never written. Returns the manifest saved.\nModule src/hscaffold/module/adoption/install/report/report.py, class AdoptionReportFile: write(report) also writes:\n- a \"Team-owned\" section listing report.team_owned;\n- a \"Clashes\" section with one line per report.clashes item: path, choice value, renamed_to when the choice is rename, and \"hides the harness command <hidden_command>\" when the choice is override and hidden_command is set.\nModule src/hscaffold/module/adoption/install/view/view.py, class InstallView: display(report) also prints:\n- a line labelled \"Team-owned\" with \"{n} files kept, listed in the manifest\" when report.team_owned is not empty;\n- a block labelled \"Clashes\" with one line per clash: path, choice value, the final name for a rename, and the hidden command for an override.\nModel fields used: AdoptionReport.clashes: List[NameClash] and AdoptionReport.team_owned: List[str] (hscaffold.model.module.adoption.report.report); NameClash(path, renamed_to, choice: ClashChoice, hidden_command) (hscaffold.model.module.lifecycle.own.clash.clash); ManifestEntry.owner (hscaffold.model.engine.managed.manifest.entry.entry); ChangeKind.KEPT.",
    "wave": 3
  },
  {
    "id": "K20",
    "title": "Module own: the name clash resolver",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K12",
      "K15",
      "K19"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/own/clash/__init__.py",
      "src/hscaffold/module/lifecycle/own/clash/clash.py"
    ],
    "brief": "Create NameClashResolver, which adoption and upgrade share. It finds the team files that carry the name of a harness file and differ from it, works out the suffixed name (`-team`, then `-team-2`...), asks rename (recommended, first), keep as override or replace, and applies the rename or the copy into the overrides folder. This applies BR-F2-07 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md, every row of its Examples), REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, criterion 7), UC-F2-07 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md, alternative flow 5), BR-F2-01 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md) and D49 (nothing written without approval). K06's tests in tests/module/lifecycle/own/clash/ must pass. Use pathlib only, so it behaves the same on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md#measure). Follow AGENT.md: Messages, Logging, `match` on ClashChoice.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/lifecycle/own/exception/own_errors.py (new), re-exported by the package hscaffold.module.lifecycle.own.exception in a sorted __all__, base class first:\n- class SEOwnError(SELifecycleError of hscaffold.module.lifecycle.exception): base class for every error raised while marking or unmarking a team-owned file; EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.\n- class SEOwnClashUnmovable(SEOwnError): a clashing file cannot be renamed or copied; EXIT_CODE = ExitCode.FAILURE.\n- class SEOwnNotInstalled(SEOwnError): the scope has no manifest.\n- class SEOwnPathGenerated(SEOwnError): the path is a managed file, an exception or a personal settings file. Its action names the overrides folder \".hscaffold/overrides/\" as the way to change it.\n- class SEOwnPathInvalid(SEOwnError): absolute, with a drive, or with an empty, \".\" or \"..\" segment.\n- class SEOwnPathMissing(SEOwnError): no file at the path.\n- class SEOwnPathNotInToolFolder(SEOwnError): the path is in no folder of a chosen tool.\n- class SEOwnPathNotOwned(SEOwnError): the path is not a team-owned entry.\nModule src/hscaffold/module/lifecycle/own/entry/entry.py (new):\n- class OwnedEntry: SECTION: ClassVar[str] = \"team-file-kinds\"; FOLDERS_KEY: ClassVar[str] = \"folders\"; DEFAULT_KEY: ClassVar[str] = \"default\".\n- def __init__(self, app_config: Optional[AppConfigFile] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n- def normalise(self, path: str) -> str: backslashes read as \"/\", and a leading \"./\" dropped. Raises SEOwnPathInvalid for an empty, absolute or drive path, or one with an empty, \".\" or \"..\" segment.\n- def check(self, path: str, manifest: Optional[Manifest], folders: Sequence[str], exceptions: Sequence[str]) -> None: raises SEOwnPathGenerated when an engine entry of the manifest has the path, or when an exception covers it (an exact path, or a folder exception ending with \"/\" that the path is below). Raises SEOwnPathNotInToolFolder when no folder of folders holds the path.\n- def kind_of(self, path: str, folders: Sequence[str]) -> ManagedFileKind: the first segment below the tool folder that holds the path, looked up in the \"folders\" mapping of the app.yaml section \"team-file-kinds\"; its \"default\" when it is not listed.\n- def build(self, path: str, content: bytes, folders: Sequence[str]) -> ManifestEntry: ManifestEntry(path=path, tool=\"team\", kind=kind_of(...), template=\"none\", owner=ManifestOwner.TEAM, hash=TextFile().digest(content)).\nModule src/hscaffold/module/lifecycle/own/folder/folder.py (new):\n- class ToolFolderSet: def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n- def folders(self, config: HarnessConfig, scope: AiToolScope) -> List[str]: the tool_folders(scope) of every adapter of lookup.ai_tools(config, scope, None), each once, in order. An adapter that does not declare the scope (its SEAdapterScopeUnsupported) gives none and is logged at DEBUG.\n- def exceptions(self, config: HarnessConfig, scope: AiToolScope) -> List[str]: the folder_exceptions(scope) of those adapters, likewise.\nModule src/hscaffold/module/lifecycle/own/clash/clash.py (new):\n- class NameClashResolver: SECTION: ClassVar[str] = \"adoption\"; SUFFIX_KEY: ClassVar[str] = \"rename-suffix\"; DEFAULT_SUFFIX: ClassVar[str] = \"-team\"; OVERRIDES_FOLDER: ClassVar[str] = \".hscaffold/overrides\"; QUESTION: ClassVar[str] = \"{path} has the name of a harness file. Rename yours, keep it as an override, or replace it after its backup?\"; OPTIONS: ClassVar[Tuple[ClashChoice, ...]] = (ClashChoice.RENAME, ClashChoice.OVERRIDE, ClashChoice.REPLACE); COMMAND_KINDS: ClassVar[Tuple[ManagedFileKind, ...]] = (ManagedFileKind.COMMAND, ManagedFileKind.SKILL).\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None. Attribute suffix (str): adoption.rename-suffix of app.yaml, DEFAULT_SUFFIX when the section or key is absent.\n- def find(self, files: Sequence[Tuple[ManagedFile, bytes]], manifest: Optional[Manifest], folders: Sequence[str]) -> List[NameClash]: a clash is a rendered file that meets all four conditions:\n  - its path is inside one of folders;\n  - a file exists at that path on disk;\n  - its bytes differ from the render;\n  - it is no engine entry of the manifest: a team-owned entry or no entry.\n  A byte-for-byte identical file is no clash. Each clash gets renamed_to = renamed(path, rendered paths) and choice RENAME. hidden_command is the entity name when the file's kind is in COMMAND_KINDS, else None. Sorted by path. It only reads.\n- def renamed(self, path: str, taken: Iterable[str]) -> str: when a folder sits between the tool's kind folder and the file (\".claude/skills/board/SKILL.md\"), that folder takes the suffix (\".claude/skills/board-team/SKILL.md\"). Otherwise the file stem takes it (\".claude/agents/planner.md\" -> \".claude/agents/planner-team.md\"). \"-2\", \"-3\"... is appended after the suffix while the renamed entity exists on disk or a path of taken is inside it.\n- def ask(self, clashes: Sequence[NameClash], assume_yes: bool) -> Optional[List[NameClash]]: with assume_yes, every clash is returned with choice RENAME and no question. Otherwise ChoicePrompt(console, QUESTION.format(path=...), \"--yes\", [choice values in OPTIONS order], default=\"rename\") is asked per clash. Returns None when no terminal can answer, the way ChoicePrompt reports an unattended run (read src/hscaffold/core/terminal/prompt/choice/choice.py), so nothing is written.\n- def move(self, clashes: Sequence[NameClash]) -> List[str]: by choice:\n  - RENAME: the entity (folder or file) moves to its renamed place, and the new paths of every file moved are returned, sorted, with \"/\", to be listed team-owned;\n  - OVERRIDE: the team's file is copied, not moved, to OVERRIDES_FOLDER/<path>;\n  - REPLACE: nothing is moved, since the caller backs the file up and the harness's file is written.\n  An OSError raises SEOwnClashUnmovable, logged at ERROR.\n- def batch(self, files: Sequence[Tuple[ManagedFile, bytes]], clashes: Sequence[NameClash]) -> List[Tuple[ManagedFile, bytes]]: the file of each OVERRIDE clash gets override=\"<OVERRIDES_FOLDER>/<path>\" and the team's bytes read from the disk. Every other file is unchanged.",
    "done_when": "`uv run pytest tests/module/lifecycle/own/clash -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/lifecycle/own` reports no error.",
    "interface": "Module src/hscaffold/module/lifecycle/own/exception/own_errors.py (new), re-exported by the package hscaffold.module.lifecycle.own.exception in a sorted __all__, base class first:\n- class SEOwnError(SELifecycleError of hscaffold.module.lifecycle.exception): base class for every error raised while marking or unmarking a team-owned file; EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.\n- class SEOwnClashUnmovable(SEOwnError): a clashing file cannot be renamed or copied; EXIT_CODE = ExitCode.FAILURE.\n- class SEOwnNotInstalled(SEOwnError): the scope has no manifest.\n- class SEOwnPathGenerated(SEOwnError): the path is a managed file, an exception or a personal settings file. Its action names the overrides folder \".hscaffold/overrides/\" as the way to change it.\n- class SEOwnPathInvalid(SEOwnError): absolute, with a drive, or with an empty, \".\" or \"..\" segment.\n- class SEOwnPathMissing(SEOwnError): no file at the path.\n- class SEOwnPathNotInToolFolder(SEOwnError): the path is in no folder of a chosen tool.\n- class SEOwnPathNotOwned(SEOwnError): the path is not a team-owned entry.\nModule src/hscaffold/module/lifecycle/own/entry/entry.py (new):\n- class OwnedEntry: SECTION: ClassVar[str] = \"team-file-kinds\"; FOLDERS_KEY: ClassVar[str] = \"folders\"; DEFAULT_KEY: ClassVar[str] = \"default\".\n- def __init__(self, app_config: Optional[AppConfigFile] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n- def normalise(self, path: str) -> str: backslashes read as \"/\", and a leading \"./\" dropped. Raises SEOwnPathInvalid for an empty, absolute or drive path, or one with an empty, \".\" or \"..\" segment.\n- def check(self, path: str, manifest: Optional[Manifest], folders: Sequence[str], exceptions: Sequence[str]) -> None: raises SEOwnPathGenerated when an engine entry of the manifest has the path, or when an exception covers it (an exact path, or a folder exception ending with \"/\" that the path is below). Raises SEOwnPathNotInToolFolder when no folder of folders holds the path.\n- def kind_of(self, path: str, folders: Sequence[str]) -> ManagedFileKind: the first segment below the tool folder that holds the path, looked up in the \"folders\" mapping of the app.yaml section \"team-file-kinds\"; its \"default\" when it is not listed.\n- def build(self, path: str, content: bytes, folders: Sequence[str]) -> ManifestEntry: ManifestEntry(path=path, tool=\"team\", kind=kind_of(...), template=\"none\", owner=ManifestOwner.TEAM, hash=TextFile().digest(content)).\nModule src/hscaffold/module/lifecycle/own/folder/folder.py (new):\n- class ToolFolderSet: def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n- def folders(self, config: HarnessConfig, scope: AiToolScope) -> List[str]: the tool_folders(scope) of every adapter of lookup.ai_tools(config, scope, None), each once, in order. An adapter that does not declare the scope (its SEAdapterScopeUnsupported) gives none and is logged at DEBUG.\n- def exceptions(self, config: HarnessConfig, scope: AiToolScope) -> List[str]: the folder_exceptions(scope) of those adapters, likewise.\nModule src/hscaffold/module/lifecycle/own/clash/clash.py (new):\n- class NameClashResolver: SECTION: ClassVar[str] = \"adoption\"; SUFFIX_KEY: ClassVar[str] = \"rename-suffix\"; DEFAULT_SUFFIX: ClassVar[str] = \"-team\"; OVERRIDES_FOLDER: ClassVar[str] = \".hscaffold/overrides\"; QUESTION: ClassVar[str] = \"{path} has the name of a harness file. Rename yours, keep it as an override, or replace it after its backup?\"; OPTIONS: ClassVar[Tuple[ClashChoice, ...]] = (ClashChoice.RENAME, ClashChoice.OVERRIDE, ClashChoice.REPLACE); COMMAND_KINDS: ClassVar[Tuple[ManagedFileKind, ...]] = (ManagedFileKind.COMMAND, ManagedFileKind.SKILL).\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None. Attribute suffix (str): adoption.rename-suffix of app.yaml, DEFAULT_SUFFIX when the section or key is absent.\n- def find(self, files: Sequence[Tuple[ManagedFile, bytes]], manifest: Optional[Manifest], folders: Sequence[str]) -> List[NameClash]: a clash is a rendered file that meets all four conditions:\n  - its path is inside one of folders;\n  - a file exists at that path on disk;\n  - its bytes differ from the render;\n  - it is no engine entry of the manifest: a team-owned entry or no entry.\n  A byte-for-byte identical file is no clash. Each clash gets renamed_to = renamed(path, rendered paths) and choice RENAME. hidden_command is the entity name when the file's kind is in COMMAND_KINDS, else None. Sorted by path. It only reads.\n- def renamed(self, path: str, taken: Iterable[str]) -> str: when a folder sits between the tool's kind folder and the file (\".claude/skills/board/SKILL.md\"), that folder takes the suffix (\".claude/skills/board-team/SKILL.md\"). Otherwise the file stem takes it (\".claude/agents/planner.md\" -> \".claude/agents/planner-team.md\"). \"-2\", \"-3\"... is appended after the suffix while the renamed entity exists on disk or a path of taken is inside it.\n- def ask(self, clashes: Sequence[NameClash], assume_yes: bool) -> Optional[List[NameClash]]: with assume_yes, every clash is returned with choice RENAME and no question. Otherwise ChoicePrompt(console, QUESTION.format(path=...), \"--yes\", [choice values in OPTIONS order], default=\"rename\") is asked per clash. Returns None when no terminal can answer, the way ChoicePrompt reports an unattended run (read src/hscaffold/core/terminal/prompt/choice/choice.py), so nothing is written.\n- def move(self, clashes: Sequence[NameClash]) -> List[str]: by choice:\n  - RENAME: the entity (folder or file) moves to its renamed place, and the new paths of every file moved are returned, sorted, with \"/\", to be listed team-owned;\n  - OVERRIDE: the team's file is copied, not moved, to OVERRIDES_FOLDER/<path>;\n  - REPLACE: nothing is moved, since the caller backs the file up and the harness's file is written.\n  An OSError raises SEOwnClashUnmovable, logged at ERROR.\n- def batch(self, files: Sequence[Tuple[ManagedFile, bytes]], clashes: Sequence[NameClash]) -> List[Tuple[ManagedFile, bytes]]: the file of each OVERRIDE clash gets override=\"<OVERRIDES_FOLDER>/<path>\" and the team's bytes read from the disk. Every other file is unchanged.",
    "wave": 4
  },
  {
    "id": "K22",
    "title": "Uninstall leaves team-owned files in place",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K13",
      "K14",
      "K21"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/uninstall/uninstall.py"
    ],
    "brief": "Make Uninstall remove only the engine entries' files. It shows each team-owned file as kept, never asks about it or removes it, and deletes the manifest when no engine entry is left. This applies REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, criterion 2), BR-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md) and UC-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md). K09's tests in tests/module/lifecycle/uninstall/team/ must pass, and every other test of tests/module/lifecycle/uninstall stays green. This file lies outside the roadmap's paths for T9.38 and is changed only as the criteria need.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/lifecycle/uninstall/uninstall.py, class Uninstall (signatures unchanged; uninstall() -> ExitCode):\n- TEAM_OWNED: ClassVar[str] = \"team-owned, left in place\".\n- The drift check and the removal cover only manifest.engine_files. Each team-owned entry gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_OWNED) in the preview shown by UpgradePreview. It is never removed, never asked about, never backed up, and not counted in \"Kept: N\" nor in the exit code.\n- The manifest is deleted when no engine entry is left; team-owned entries go with it and their files stay. Otherwise it is saved with the engine entries kept and every team-owned entry.\nModule src/hscaffold/module/lifecycle/doctor/doctor.py, class Doctor (signatures unchanged):\n- The drift check of each scope uses only manifest.engine_files.\n- For each installed scope with a loaded configuration, also with drift_only, each adapter of lookup.ai_tools(config, scope, self.scope) gets ToolFolder(root, adapter.tool_folders(scope), [every manifest path, team-owned ones included], adapter.folder_exceptions(scope)).unmanaged(). Each path gives DoctorCheck(section=CheckSection.DRIFT, status=CheckStatus.FAIL, subject=path, detail=ToolFolder.UNMANAGED_DETAIL, fix=<ToolFolder>.fix(path)). An adapter that declares no such scope, or a registry error, is skipped with a WARNING.\n- OwnedFileReview(root, console).findings(manifest) gives one DoctorCheck(section=CheckSection.DRIFT, status=CheckStatus.WARN, subject=finding.path, detail=\"team-owned file changed, line {line}: {what}\", fix=\"Run hscaffold doctor or hscaffold upgrade in a terminal to answer it.\") per finding; never FAIL.\n- The overrides check builds OverrideFolder(root, team_owned=[entry.path for entry in manifest.team_files]). Orphans are computed against the engine entries. Each refused() target gives DoctorCheck(section=<the scope's section>, status=CheckStatus.FAIL, subject=\".hscaffold/overrides/<target>\", detail=\"override of a team-owned file\", fix=OverrideFolder.TEAM_OWNED_ACTION.format(path=target)).\n- diagnose() writes nothing. doctor(), after display, runs OwnedFileReview(root, console).review(manifest) for each installed scope and saves the manifest through ManifestFile().save when it differs.\nModule src/hscaffold/module/rule/budget/budget.py, class RuleBudget (signatures unchanged):\n- TEAM_KINDS: ClassVar[Tuple[ManagedFileKind, ...]] = (ManagedFileKind.INSTRUCTIONS, ManagedFileKind.RULE).\n- session_files(self, config: HarnessConfig, settings: RulesConfig) -> List[str]: after the tool files, adds each team-owned entry of the project manifest (ManifestFile().read of the project root) whose kind is in TEAM_KINDS, in manifest order, each path once. With no manifest the result is unchanged.\nUses: ManifestEntry.owner, Manifest.engine_files / team_files (hscaffold.model.engine.managed.manifest), ChangeKind.KEPT (hscaffold.model.module.lifecycle.change.enums), ToolFolder.fix (hscaffold.engine.managed.drift.folder.folder), OwnedFileReview (hscaffold.engine.managed.drift.owned.owned), OverrideFolder(team_owned=...).refused() (hscaffold.engine.managed.override.override).",
    "done_when": "`uv run pytest tests/module/lifecycle/uninstall -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/lifecycle/uninstall` reports no new error.",
    "interface": "Module src/hscaffold/module/lifecycle/uninstall/uninstall.py, class Uninstall (signatures unchanged; uninstall() -> ExitCode):\n- TEAM_OWNED: ClassVar[str] = \"team-owned, left in place\".\n- The drift check and the removal cover only manifest.engine_files. Each team-owned entry gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_OWNED) in the preview shown by UpgradePreview. It is never removed, never asked about, never backed up, and not counted in \"Kept: N\" nor in the exit code.\n- The manifest is deleted when no engine entry is left; team-owned entries go with it and their files stay. Otherwise it is saved with the engine entries kept and every team-owned entry.\nModule src/hscaffold/module/lifecycle/doctor/doctor.py, class Doctor (signatures unchanged):\n- The drift check of each scope uses only manifest.engine_files.\n- For each installed scope with a loaded configuration, also with drift_only, each adapter of lookup.ai_tools(config, scope, self.scope) gets ToolFolder(root, adapter.tool_folders(scope), [every manifest path, team-owned ones included], adapter.folder_exceptions(scope)).unmanaged(). Each path gives DoctorCheck(section=CheckSection.DRIFT, status=CheckStatus.FAIL, subject=path, detail=ToolFolder.UNMANAGED_DETAIL, fix=<ToolFolder>.fix(path)). An adapter that declares no such scope, or a registry error, is skipped with a WARNING.\n- OwnedFileReview(root, console).findings(manifest) gives one DoctorCheck(section=CheckSection.DRIFT, status=CheckStatus.WARN, subject=finding.path, detail=\"team-owned file changed, line {line}: {what}\", fix=\"Run hscaffold doctor or hscaffold upgrade in a terminal to answer it.\") per finding; never FAIL.\n- The overrides check builds OverrideFolder(root, team_owned=[entry.path for entry in manifest.team_files]). Orphans are computed against the engine entries. Each refused() target gives DoctorCheck(section=<the scope's section>, status=CheckStatus.FAIL, subject=\".hscaffold/overrides/<target>\", detail=\"override of a team-owned file\", fix=OverrideFolder.TEAM_OWNED_ACTION.format(path=target)).\n- diagnose() writes nothing. doctor(), after display, runs OwnedFileReview(root, console).review(manifest) for each installed scope and saves the manifest through ManifestFile().save when it differs.\nModule src/hscaffold/module/rule/budget/budget.py, class RuleBudget (signatures unchanged):\n- TEAM_KINDS: ClassVar[Tuple[ManagedFileKind, ...]] = (ManagedFileKind.INSTRUCTIONS, ManagedFileKind.RULE).\n- session_files(self, config: HarnessConfig, settings: RulesConfig) -> List[str]: after the tool files, adds each team-owned entry of the project manifest (ManifestFile().read of the project root) whose kind is in TEAM_KINDS, in manifest order, each path once. With no manifest the result is unchanged.\nUses: ManifestEntry.owner, Manifest.engine_files / team_files (hscaffold.model.engine.managed.manifest), ChangeKind.KEPT (hscaffold.model.module.lifecycle.change.enums), ToolFolder.fix (hscaffold.engine.managed.drift.folder.folder), OwnedFileReview (hscaffold.engine.managed.drift.owned.owned), OverrideFolder(team_owned=...).refused() (hscaffold.engine.managed.override.override).",
    "wave": 4
  },
  {
    "id": "K23",
    "title": "Byte budget: team-owned files that every session loads count",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K13",
      "K16"
    ],
    "files": [
      "src/hscaffold/module/rule/budget/budget.py"
    ],
    "brief": "Make RuleBudget.session_files count the team-owned files of the project manifest whose kind a tool loads at every start (rule and instructions). Nothing else of the budget changes; the session budget of the generated files is T9.42's. This applies REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, criterion 10), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md) and UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md). K09's tests in tests/module/rule/budget/test_files.py must pass. This file lies outside the roadmap's paths for T9.38 and is changed only as criterion 14 needs.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/lifecycle/uninstall/uninstall.py, class Uninstall (signatures unchanged; uninstall() -> ExitCode):\n- TEAM_OWNED: ClassVar[str] = \"team-owned, left in place\".\n- The drift check and the removal cover only manifest.engine_files. Each team-owned entry gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_OWNED) in the preview shown by UpgradePreview. It is never removed, never asked about, never backed up, and not counted in \"Kept: N\" nor in the exit code.\n- The manifest is deleted when no engine entry is left; team-owned entries go with it and their files stay. Otherwise it is saved with the engine entries kept and every team-owned entry.\nModule src/hscaffold/module/lifecycle/doctor/doctor.py, class Doctor (signatures unchanged):\n- The drift check of each scope uses only manifest.engine_files.\n- For each installed scope with a loaded configuration, also with drift_only, each adapter of lookup.ai_tools(config, scope, self.scope) gets ToolFolder(root, adapter.tool_folders(scope), [every manifest path, team-owned ones included], adapter.folder_exceptions(scope)).unmanaged(). Each path gives DoctorCheck(section=CheckSection.DRIFT, status=CheckStatus.FAIL, subject=path, detail=ToolFolder.UNMANAGED_DETAIL, fix=<ToolFolder>.fix(path)). An adapter that declares no such scope, or a registry error, is skipped with a WARNING.\n- OwnedFileReview(root, console).findings(manifest) gives one DoctorCheck(section=CheckSection.DRIFT, status=CheckStatus.WARN, subject=finding.path, detail=\"team-owned file changed, line {line}: {what}\", fix=\"Run hscaffold doctor or hscaffold upgrade in a terminal to answer it.\") per finding; never FAIL.\n- The overrides check builds OverrideFolder(root, team_owned=[entry.path for entry in manifest.team_files]). Orphans are computed against the engine entries. Each refused() target gives DoctorCheck(section=<the scope's section>, status=CheckStatus.FAIL, subject=\".hscaffold/overrides/<target>\", detail=\"override of a team-owned file\", fix=OverrideFolder.TEAM_OWNED_ACTION.format(path=target)).\n- diagnose() writes nothing. doctor(), after display, runs OwnedFileReview(root, console).review(manifest) for each installed scope and saves the manifest through ManifestFile().save when it differs.\nModule src/hscaffold/module/rule/budget/budget.py, class RuleBudget (signatures unchanged):\n- TEAM_KINDS: ClassVar[Tuple[ManagedFileKind, ...]] = (ManagedFileKind.INSTRUCTIONS, ManagedFileKind.RULE).\n- session_files(self, config: HarnessConfig, settings: RulesConfig) -> List[str]: after the tool files, adds each team-owned entry of the project manifest (ManifestFile().read of the project root) whose kind is in TEAM_KINDS, in manifest order, each path once. With no manifest the result is unchanged.\nUses: ManifestEntry.owner, Manifest.engine_files / team_files (hscaffold.model.engine.managed.manifest), ChangeKind.KEPT (hscaffold.model.module.lifecycle.change.enums), ToolFolder.fix (hscaffold.engine.managed.drift.folder.folder), OwnedFileReview (hscaffold.engine.managed.drift.owned.owned), OverrideFolder(team_owned=...).refused() (hscaffold.engine.managed.override.override).",
    "done_when": "`uv run pytest tests/module/rule/budget -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/rule/budget` reports no new error.",
    "interface": "Module src/hscaffold/module/lifecycle/uninstall/uninstall.py, class Uninstall (signatures unchanged; uninstall() -> ExitCode):\n- TEAM_OWNED: ClassVar[str] = \"team-owned, left in place\".\n- The drift check and the removal cover only manifest.engine_files. Each team-owned entry gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_OWNED) in the preview shown by UpgradePreview. It is never removed, never asked about, never backed up, and not counted in \"Kept: N\" nor in the exit code.\n- The manifest is deleted when no engine entry is left; team-owned entries go with it and their files stay. Otherwise it is saved with the engine entries kept and every team-owned entry.\nModule src/hscaffold/module/lifecycle/doctor/doctor.py, class Doctor (signatures unchanged):\n- The drift check of each scope uses only manifest.engine_files.\n- For each installed scope with a loaded configuration, also with drift_only, each adapter of lookup.ai_tools(config, scope, self.scope) gets ToolFolder(root, adapter.tool_folders(scope), [every manifest path, team-owned ones included], adapter.folder_exceptions(scope)).unmanaged(). Each path gives DoctorCheck(section=CheckSection.DRIFT, status=CheckStatus.FAIL, subject=path, detail=ToolFolder.UNMANAGED_DETAIL, fix=<ToolFolder>.fix(path)). An adapter that declares no such scope, or a registry error, is skipped with a WARNING.\n- OwnedFileReview(root, console).findings(manifest) gives one DoctorCheck(section=CheckSection.DRIFT, status=CheckStatus.WARN, subject=finding.path, detail=\"team-owned file changed, line {line}: {what}\", fix=\"Run hscaffold doctor or hscaffold upgrade in a terminal to answer it.\") per finding; never FAIL.\n- The overrides check builds OverrideFolder(root, team_owned=[entry.path for entry in manifest.team_files]). Orphans are computed against the engine entries. Each refused() target gives DoctorCheck(section=<the scope's section>, status=CheckStatus.FAIL, subject=\".hscaffold/overrides/<target>\", detail=\"override of a team-owned file\", fix=OverrideFolder.TEAM_OWNED_ACTION.format(path=target)).\n- diagnose() writes nothing. doctor(), after display, runs OwnedFileReview(root, console).review(manifest) for each installed scope and saves the manifest through ManifestFile().save when it differs.\nModule src/hscaffold/module/rule/budget/budget.py, class RuleBudget (signatures unchanged):\n- TEAM_KINDS: ClassVar[Tuple[ManagedFileKind, ...]] = (ManagedFileKind.INSTRUCTIONS, ManagedFileKind.RULE).\n- session_files(self, config: HarnessConfig, settings: RulesConfig) -> List[str]: after the tool files, adds each team-owned entry of the project manifest (ManifestFile().read of the project root) whose kind is in TEAM_KINDS, in manifest order, each path once. With no manifest the result is unchanged.\nUses: ManifestEntry.owner, Manifest.engine_files / team_files (hscaffold.model.engine.managed.manifest), ChangeKind.KEPT (hscaffold.model.module.lifecycle.change.enums), ToolFolder.fix (hscaffold.engine.managed.drift.folder.folder), OwnedFileReview (hscaffold.engine.managed.drift.owned.owned), OverrideFolder(team_owned=...).refused() (hscaffold.engine.managed.override.override).",
    "wave": 4
  },
  {
    "id": "K24",
    "title": "Module own: the flow of own add and own remove",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K16",
      "K18",
      "K19"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/own/own.py"
    ],
    "brief": "Create OwnFlow, the flow behind `hscaffold own add <path>` and `hscaffold own remove <path>` (Proposed names). add scans the file, shows its findings and the manifest change, and writes nothing until the person confirms. It refuses a generated path, an exception or a personal settings file, and names the override as the way to change it. remove takes the entry out and leaves the file. This applies REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, criteria 5 and 6), BR-F2-08 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md), UC-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md), UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md), REQ-T08-06 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md) and D49. Build it on LifecycleFlow (src/hscaffold/module/lifecycle/flow.py), as Uninstall is, with WriteApproval and OwnRepositoryGuard. K07's tests in tests/module/lifecycle/own/test_own.py must pass.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/lifecycle/own/own.py (new):\n- class OwnFlow(LifecycleFlow of hscaffold.module.lifecycle.flow): the flow behind hscaffold own add and own remove, at project scope only.\n- COMMAND: ClassVar[str] = \"own\"; ADD_QUESTION: ClassVar[str] = \"Mark {path} team-owned?\"; REMOVE_QUESTION: ClassVar[str] = \"Take {path} out of the manifest? The file stays.\"; ADD_LINE: ClassVar[str] = \"+ team-owned  {path}  {kind}\"; REMOVE_LINE: ClassVar[str] = \"- team-owned  {path}\"; UNCHANGED: ClassVar[str] = \"{path} is already team-owned.\"\n- def __init__(self, roots: ScopeRoots, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None: calls super().__init__(roots, AiToolScope.PROJECT, console).\n- def add(self, path: str) -> ExitCode: the steps, in order:\n  1. OwnRepositoryGuard().check(roots.project).\n  2. Load harness.yaml (LifecycleFlow._load_config) and read the manifest (SEOwnNotInstalled when there is none).\n  3. folders and exceptions = ToolFolderSet(lookup).folders/exceptions(config, AiToolScope.PROJECT).\n  4. OwnedEntry().normalise then check (raising SEOwnPathGenerated, SEOwnPathNotInToolFolder); SEOwnPathMissing when no file is there.\n  5. A team-owned entry with the same hash prints UNCHANGED and returns SUCCESS, writing nothing.\n  6. Scan the bytes with SafetyScan(console).scan and show each question with SafetyScan.display, then print ADD_LINE.\n  7. Ask WriteApproval(console, False).confirm(ADD_QUESTION):\n     - YES saves the manifest with the OwnedEntry.build entry (replacing a stale team entry of that path) through ManifestFile().save and returns SUCCESS;\n     - NO returns SUCCESS and writes nothing;\n     - UNATTENDED returns FAILURE and writes nothing.\n- def remove(self, path: str) -> ExitCode: guard, then manifest, then normalise. SEOwnPathNotOwned unless the entry is team-owned. Prints REMOVE_LINE, then asks WriteApproval.confirm(REMOVE_QUESTION): YES saves the manifest without the entry and leaves the file; NO and UNATTENDED behave as in add.\n- Both raise SEOwnError subclasses (hscaffold.module.lifecycle.own.exception), SELifecycleConfigRefused and SELifecycleDogfoodingOff.\nModule src/hscaffold/command/lifecycle/own.py (new):\n- class OwnCommand(LifecycleCommand of hscaffold.command.lifecycle.lifecycle): NAME = \"own\"; HELP = \"Mark a file of an AI tool's folder team-owned, or take it out of the manifest.\"; ADD_HELP; REMOVE_HELP; PATH_HELP (ClassVar[str] each).\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def callback(self) -> Callable[..., None]: the bound add.\n- def register(self, app: typer.Typer) -> None: a typer.Typer group named \"own\" (no_args_is_help=True) with the commands \"add\" -> self.add and \"remove\" -> self.remove, added with app.add_typer, as command/rule/rule.py does.\n- def add(self, ctx: typer.Context, path: Annotated[str, typer.Argument(help=OwnCommand.PATH_HELP)]) -> None: code = OwnFlow(self._roots()).add(path); self._leave(ctx, code).\n- def remove(self, ctx: typer.Context, path: Annotated[str, typer.Argument(help=OwnCommand.PATH_HELP)]) -> None: the same with remove.\n- The class holds no logic. src/hscaffold/command/hscaffold.py registers OwnCommand().register(app) beside UninstallCommand.",
    "done_when": "`uv run pytest tests/module/lifecycle/own -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/lifecycle/own` reports no error.",
    "interface": "Module src/hscaffold/module/lifecycle/own/own.py (new):\n- class OwnFlow(LifecycleFlow of hscaffold.module.lifecycle.flow): the flow behind hscaffold own add and own remove, at project scope only.\n- COMMAND: ClassVar[str] = \"own\"; ADD_QUESTION: ClassVar[str] = \"Mark {path} team-owned?\"; REMOVE_QUESTION: ClassVar[str] = \"Take {path} out of the manifest? The file stays.\"; ADD_LINE: ClassVar[str] = \"+ team-owned  {path}  {kind}\"; REMOVE_LINE: ClassVar[str] = \"- team-owned  {path}\"; UNCHANGED: ClassVar[str] = \"{path} is already team-owned.\"\n- def __init__(self, roots: ScopeRoots, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None: calls super().__init__(roots, AiToolScope.PROJECT, console).\n- def add(self, path: str) -> ExitCode: the steps, in order:\n  1. OwnRepositoryGuard().check(roots.project).\n  2. Load harness.yaml (LifecycleFlow._load_config) and read the manifest (SEOwnNotInstalled when there is none).\n  3. folders and exceptions = ToolFolderSet(lookup).folders/exceptions(config, AiToolScope.PROJECT).\n  4. OwnedEntry().normalise then check (raising SEOwnPathGenerated, SEOwnPathNotInToolFolder); SEOwnPathMissing when no file is there.\n  5. A team-owned entry with the same hash prints UNCHANGED and returns SUCCESS, writing nothing.\n  6. Scan the bytes with SafetyScan(console).scan and show each question with SafetyScan.display, then print ADD_LINE.\n  7. Ask WriteApproval(console, False).confirm(ADD_QUESTION):\n     - YES saves the manifest with the OwnedEntry.build entry (replacing a stale team entry of that path) through ManifestFile().save and returns SUCCESS;\n     - NO returns SUCCESS and writes nothing;\n     - UNATTENDED returns FAILURE and writes nothing.\n- def remove(self, path: str) -> ExitCode: guard, then manifest, then normalise. SEOwnPathNotOwned unless the entry is team-owned. Prints REMOVE_LINE, then asks WriteApproval.confirm(REMOVE_QUESTION): YES saves the manifest without the entry and leaves the file; NO and UNATTENDED behave as in add.\n- Both raise SEOwnError subclasses (hscaffold.module.lifecycle.own.exception), SELifecycleConfigRefused and SELifecycleDogfoodingOff.\nModule src/hscaffold/command/lifecycle/own.py (new):\n- class OwnCommand(LifecycleCommand of hscaffold.command.lifecycle.lifecycle): NAME = \"own\"; HELP = \"Mark a file of an AI tool's folder team-owned, or take it out of the manifest.\"; ADD_HELP; REMOVE_HELP; PATH_HELP (ClassVar[str] each).\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def callback(self) -> Callable[..., None]: the bound add.\n- def register(self, app: typer.Typer) -> None: a typer.Typer group named \"own\" (no_args_is_help=True) with the commands \"add\" -> self.add and \"remove\" -> self.remove, added with app.add_typer, as command/rule/rule.py does.\n- def add(self, ctx: typer.Context, path: Annotated[str, typer.Argument(help=OwnCommand.PATH_HELP)]) -> None: code = OwnFlow(self._roots()).add(path); self._leave(ctx, code).\n- def remove(self, ctx: typer.Context, path: Annotated[str, typer.Argument(help=OwnCommand.PATH_HELP)]) -> None: the same with remove.\n- The class holds no logic. src/hscaffold/command/hscaffold.py registers OwnCommand().register(app) beside UninstallCommand.",
    "wave": 4
  },
  {
    "id": "K27",
    "title": "Doctor: unlisted files fail the drift check, team-owned files never do",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K13",
      "K17",
      "K18",
      "K19"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/doctor/doctor.py"
    ],
    "brief": "Change Doctor in four ways:\n- The drift check covers only engine entries.\n- Every file of a chosen tool's folder that is neither managed, team-owned nor an exception fails the Drift section, and its fix names `hscaffold own add <path>` or the overrides folder.\n- A changed team-owned file's scan findings are listed as warnings, so it never fails, and they are asked about by `hscaffold doctor` in a terminal, the new hash recorded once they are answered.\n- An override of a team-owned file is a failure.\n\nThis applies REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, criteria 3, 4 and 8), UC-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md), REQ-T13-08 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md) and REQ-T08-06 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md). diagnose() still writes nothing; only doctor() saves a reviewed manifest. K09's tests in tests/module/lifecycle/doctor/own/ must pass, and every other doctor test, and the adoption tests that run the doctor, stay green. This file lies outside the roadmap's paths for T9.38.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/lifecycle/uninstall/uninstall.py, class Uninstall (signatures unchanged; uninstall() -> ExitCode):\n- TEAM_OWNED: ClassVar[str] = \"team-owned, left in place\".\n- The drift check and the removal cover only manifest.engine_files. Each team-owned entry gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_OWNED) in the preview shown by UpgradePreview. It is never removed, never asked about, never backed up, and not counted in \"Kept: N\" nor in the exit code.\n- The manifest is deleted when no engine entry is left; team-owned entries go with it and their files stay. Otherwise it is saved with the engine entries kept and every team-owned entry.\nModule src/hscaffold/module/lifecycle/doctor/doctor.py, class Doctor (signatures unchanged):\n- The drift check of each scope uses only manifest.engine_files.\n- For each installed scope with a loaded configuration, also with drift_only, each adapter of lookup.ai_tools(config, scope, self.scope) gets ToolFolder(root, adapter.tool_folders(scope), [every manifest path, team-owned ones included], adapter.folder_exceptions(scope)).unmanaged(). Each path gives DoctorCheck(section=CheckSection.DRIFT, status=CheckStatus.FAIL, subject=path, detail=ToolFolder.UNMANAGED_DETAIL, fix=<ToolFolder>.fix(path)). An adapter that declares no such scope, or a registry error, is skipped with a WARNING.\n- OwnedFileReview(root, console).findings(manifest) gives one DoctorCheck(section=CheckSection.DRIFT, status=CheckStatus.WARN, subject=finding.path, detail=\"team-owned file changed, line {line}: {what}\", fix=\"Run hscaffold doctor or hscaffold upgrade in a terminal to answer it.\") per finding; never FAIL.\n- The overrides check builds OverrideFolder(root, team_owned=[entry.path for entry in manifest.team_files]). Orphans are computed against the engine entries. Each refused() target gives DoctorCheck(section=<the scope's section>, status=CheckStatus.FAIL, subject=\".hscaffold/overrides/<target>\", detail=\"override of a team-owned file\", fix=OverrideFolder.TEAM_OWNED_ACTION.format(path=target)).\n- diagnose() writes nothing. doctor(), after display, runs OwnedFileReview(root, console).review(manifest) for each installed scope and saves the manifest through ManifestFile().save when it differs.\nModule src/hscaffold/module/rule/budget/budget.py, class RuleBudget (signatures unchanged):\n- TEAM_KINDS: ClassVar[Tuple[ManagedFileKind, ...]] = (ManagedFileKind.INSTRUCTIONS, ManagedFileKind.RULE).\n- session_files(self, config: HarnessConfig, settings: RulesConfig) -> List[str]: after the tool files, adds each team-owned entry of the project manifest (ManifestFile().read of the project root) whose kind is in TEAM_KINDS, in manifest order, each path once. With no manifest the result is unchanged.\nUses: ManifestEntry.owner, Manifest.engine_files / team_files (hscaffold.model.engine.managed.manifest), ChangeKind.KEPT (hscaffold.model.module.lifecycle.change.enums), ToolFolder.fix (hscaffold.engine.managed.drift.folder.folder), OwnedFileReview (hscaffold.engine.managed.drift.owned.owned), OverrideFolder(team_owned=...).refused() (hscaffold.engine.managed.override.override).",
    "done_when": "`uv run pytest tests/module/lifecycle/doctor tests/module/adoption/install/install/test_doctor.py -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/lifecycle/doctor` reports no new error.",
    "interface": "Module src/hscaffold/module/lifecycle/uninstall/uninstall.py, class Uninstall (signatures unchanged; uninstall() -> ExitCode):\n- TEAM_OWNED: ClassVar[str] = \"team-owned, left in place\".\n- The drift check and the removal cover only manifest.engine_files. Each team-owned entry gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_OWNED) in the preview shown by UpgradePreview. It is never removed, never asked about, never backed up, and not counted in \"Kept: N\" nor in the exit code.\n- The manifest is deleted when no engine entry is left; team-owned entries go with it and their files stay. Otherwise it is saved with the engine entries kept and every team-owned entry.\nModule src/hscaffold/module/lifecycle/doctor/doctor.py, class Doctor (signatures unchanged):\n- The drift check of each scope uses only manifest.engine_files.\n- For each installed scope with a loaded configuration, also with drift_only, each adapter of lookup.ai_tools(config, scope, self.scope) gets ToolFolder(root, adapter.tool_folders(scope), [every manifest path, team-owned ones included], adapter.folder_exceptions(scope)).unmanaged(). Each path gives DoctorCheck(section=CheckSection.DRIFT, status=CheckStatus.FAIL, subject=path, detail=ToolFolder.UNMANAGED_DETAIL, fix=<ToolFolder>.fix(path)). An adapter that declares no such scope, or a registry error, is skipped with a WARNING.\n- OwnedFileReview(root, console).findings(manifest) gives one DoctorCheck(section=CheckSection.DRIFT, status=CheckStatus.WARN, subject=finding.path, detail=\"team-owned file changed, line {line}: {what}\", fix=\"Run hscaffold doctor or hscaffold upgrade in a terminal to answer it.\") per finding; never FAIL.\n- The overrides check builds OverrideFolder(root, team_owned=[entry.path for entry in manifest.team_files]). Orphans are computed against the engine entries. Each refused() target gives DoctorCheck(section=<the scope's section>, status=CheckStatus.FAIL, subject=\".hscaffold/overrides/<target>\", detail=\"override of a team-owned file\", fix=OverrideFolder.TEAM_OWNED_ACTION.format(path=target)).\n- diagnose() writes nothing. doctor(), after display, runs OwnedFileReview(root, console).review(manifest) for each installed scope and saves the manifest through ManifestFile().save when it differs.\nModule src/hscaffold/module/rule/budget/budget.py, class RuleBudget (signatures unchanged):\n- TEAM_KINDS: ClassVar[Tuple[ManagedFileKind, ...]] = (ManagedFileKind.INSTRUCTIONS, ManagedFileKind.RULE).\n- session_files(self, config: HarnessConfig, settings: RulesConfig) -> List[str]: after the tool files, adds each team-owned entry of the project manifest (ManifestFile().read of the project root) whose kind is in TEAM_KINDS, in manifest order, each path once. With no manifest the result is unchanged.\nUses: ManifestEntry.owner, Manifest.engine_files / team_files (hscaffold.model.engine.managed.manifest), ChangeKind.KEPT (hscaffold.model.module.lifecycle.change.enums), ToolFolder.fix (hscaffold.engine.managed.drift.folder.folder), OwnedFileReview (hscaffold.engine.managed.drift.owned.owned), OverrideFolder(team_owned=...).refused() (hscaffold.engine.managed.override.override).",
    "wave": 4
  },
  {
    "id": "K28",
    "title": "Adoption: find the team's files, offer to retire a rule file, write team entries",
    "agent": "implementer",
    "depends_on": [
      "K10",
      "K13",
      "K14",
      "K16",
      "K18",
      "K19"
    ],
    "files": [
      "src/hscaffold/module/adoption/install/team/__init__.py",
      "src/hscaffold/module/adoption/install/team/team.py",
      "src/hscaffold/module/adoption/install/retire/__init__.py",
      "src/hscaffold/module/adoption/install/retire/retire.py",
      "src/hscaffold/module/adoption/install/write/write.py"
    ],
    "brief": "Create three parts of the adoption:\n- OwnedFileSearch finds the files of the chosen tools' project folders that the harness does not generate, that are no exception (personal settings files included) and that do not clash.\n- RuleFileRetirement offers to remove, after its backup, a team rule file whose rules were all adopted; keep comes first.\n- InstallWrite.write gains `owned`, the team-owned entries it lists in the manifest without writing their files.\n\nThis applies BR-F2-08 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md, every row of its Examples), UC-F2-07 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md, alternative flow 7), REQ-T13-04 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md) and BR-F2-01 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md). K10's tests in tests/module/adoption/install/team, retire and write must pass, and the other tests of tests/module/adoption/install/write stay green.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/adoption/install/team/team.py (new):\n- class OwnedFileSearch: TEAM_REASON: ClassVar[str] = \"kept, team-owned\".\n- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n- def find(self, folders: Sequence[str], exceptions: Sequence[str], generated: Iterable[str], clashes: Iterable[str]) -> List[str]: ToolFolder(root, folders, [*generated, *clashes], exceptions).unmanaged(). These are the files of the chosen tools' project folders that the harness does not generate, that no exception covers (personal settings files included) and that do not clash; sorted, with \"/\". It only reads.\n- def changes(self, paths: Sequence[str]) -> List[FileChange]: FileChange(path=path, kind=ChangeKind.KEPT, reason=TEAM_REASON) for each path, in order.\nModule src/hscaffold/module/adoption/install/retire/retire.py (new):\n- class RuleFileRetirement: QUESTION: ClassVar[str] = \"Remove {path}? Every rule of it is now a harness rule, and a backup is saved first.\"\n- def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n- def candidates(self, team_paths: Sequence[str], rules: Sequence[ExtractedRule]) -> List[str]: the team paths that at least one extracted rule comes from (a RuleSource whose path equals it), and from which every such rule has a kept status (AdoptedRuleFiles.KEPT); sorted.\n- def ask(self, candidates: Sequence[str], assume_yes: bool) -> List[str]: the paths to remove. ConfirmPrompt(console, QUESTION.format(path=...), \"--yes\", default=False) is asked per path, so keep comes first. assume_yes, NO and UNATTENDED keep the file.\nModule src/hscaffold/module/adoption/install/write/write.py, class InstallWrite:\n- write(self, files: Sequence[Tuple[ManagedFile, bytes]], config_text: str, backups: Sequence[ReportBackup], owned: Sequence[ManifestEntry] = ()) -> Manifest: as before, then the team-owned entries of owned are added to the manifest (replacing an entry of the same path) and saved through ManifestFile. Their files are never written. Returns the manifest saved.\nModule src/hscaffold/module/adoption/install/report/report.py, class AdoptionReportFile: write(report) also writes:\n- a \"Team-owned\" section listing report.team_owned;\n- a \"Clashes\" section with one line per report.clashes item: path, choice value, renamed_to when the choice is rename, and \"hides the harness command <hidden_command>\" when the choice is override and hidden_command is set.\nModule src/hscaffold/module/adoption/install/view/view.py, class InstallView: display(report) also prints:\n- a line labelled \"Team-owned\" with \"{n} files kept, listed in the manifest\" when report.team_owned is not empty;\n- a block labelled \"Clashes\" with one line per clash: path, choice value, the final name for a rename, and the hidden command for an override.\nModel fields used: AdoptionReport.clashes: List[NameClash] and AdoptionReport.team_owned: List[str] (hscaffold.model.module.adoption.report.report); NameClash(path, renamed_to, choice: ClashChoice, hidden_command) (hscaffold.model.module.lifecycle.own.clash.clash); ManifestEntry.owner (hscaffold.model.engine.managed.manifest.entry.entry); ChangeKind.KEPT.",
    "done_when": "`uv run pytest tests/module/adoption/install/team tests/module/adoption/install/retire tests/module/adoption/install/write -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/adoption/install` reports no new error.",
    "interface": "Module src/hscaffold/module/adoption/install/team/team.py (new):\n- class OwnedFileSearch: TEAM_REASON: ClassVar[str] = \"kept, team-owned\".\n- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n- def find(self, folders: Sequence[str], exceptions: Sequence[str], generated: Iterable[str], clashes: Iterable[str]) -> List[str]: ToolFolder(root, folders, [*generated, *clashes], exceptions).unmanaged(). These are the files of the chosen tools' project folders that the harness does not generate, that no exception covers (personal settings files included) and that do not clash; sorted, with \"/\". It only reads.\n- def changes(self, paths: Sequence[str]) -> List[FileChange]: FileChange(path=path, kind=ChangeKind.KEPT, reason=TEAM_REASON) for each path, in order.\nModule src/hscaffold/module/adoption/install/retire/retire.py (new):\n- class RuleFileRetirement: QUESTION: ClassVar[str] = \"Remove {path}? Every rule of it is now a harness rule, and a backup is saved first.\"\n- def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n- def candidates(self, team_paths: Sequence[str], rules: Sequence[ExtractedRule]) -> List[str]: the team paths that at least one extracted rule comes from (a RuleSource whose path equals it), and from which every such rule has a kept status (AdoptedRuleFiles.KEPT); sorted.\n- def ask(self, candidates: Sequence[str], assume_yes: bool) -> List[str]: the paths to remove. ConfirmPrompt(console, QUESTION.format(path=...), \"--yes\", default=False) is asked per path, so keep comes first. assume_yes, NO and UNATTENDED keep the file.\nModule src/hscaffold/module/adoption/install/write/write.py, class InstallWrite:\n- write(self, files: Sequence[Tuple[ManagedFile, bytes]], config_text: str, backups: Sequence[ReportBackup], owned: Sequence[ManifestEntry] = ()) -> Manifest: as before, then the team-owned entries of owned are added to the manifest (replacing an entry of the same path) and saved through ManifestFile. Their files are never written. Returns the manifest saved.\nModule src/hscaffold/module/adoption/install/report/report.py, class AdoptionReportFile: write(report) also writes:\n- a \"Team-owned\" section listing report.team_owned;\n- a \"Clashes\" section with one line per report.clashes item: path, choice value, renamed_to when the choice is rename, and \"hides the harness command <hidden_command>\" when the choice is override and hidden_command is set.\nModule src/hscaffold/module/adoption/install/view/view.py, class InstallView: display(report) also prints:\n- a line labelled \"Team-owned\" with \"{n} files kept, listed in the manifest\" when report.team_owned is not empty;\n- a block labelled \"Clashes\" with one line per clash: path, choice value, the final name for a rename, and the hidden command for an override.\nModel fields used: AdoptionReport.clashes: List[NameClash] and AdoptionReport.team_owned: List[str] (hscaffold.model.module.adoption.report.report); NameClash(path, renamed_to, choice: ClashChoice, hidden_command) (hscaffold.model.module.lifecycle.own.clash.clash); ManifestEntry.owner (hscaffold.model.engine.managed.manifest.entry.entry); ChangeKind.KEPT.",
    "wave": 4
  },
  {
    "id": "K31",
    "title": "READMEs: the engine's managed files and the manifest models",
    "agent": "doc-writer",
    "depends_on": [
      "K13",
      "K16",
      "K17",
      "K18"
    ],
    "files": [
      "src/hscaffold/engine/managed/README.md",
      "src/hscaffold/engine/README.md",
      "src/hscaffold/model/engine/managed/README.md"
    ],
    "brief": "Update the READMEs of the folders whose code changed (TKT-29, the `readme` skill in .claude/skills/readme/), in the root README's shape, with their prose of how it works and their Mermaid diagram. Draw no graph and touch no `.graphify/` folder.\n- src/hscaffold/engine/managed/README.md:\n  - the manifest's owner and its byte-identical old manifests;\n  - Generation never writing a team-owned path;\n  - OverrideFolder's team_owned and refused();\n  - ToolFolder's fix naming both ways out, and that it now has callers;\n  - the new OwnedFileReview in drift/owned/.\n- src/hscaffold/engine/README.md: the class table rows of ToolFolder and OwnedFileReview.\n- src/hscaffold/model/engine/managed/README.md: ManifestOwner, ManifestEntry.owner and its team-entry rule, and Manifest.engine_files / team_files / is_team_owned.\n\nLink REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md), E-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md), D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md) and I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md), as relative links from each README. Write British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/managed`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/engine/managed` print nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K25",
    "title": "Command: hscaffold own add and own remove",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K24"
    ],
    "files": [
      "src/hscaffold/command/lifecycle/own.py",
      "src/hscaffold/command/hscaffold.py"
    ],
    "brief": "Create OwnCommand, the Typer group `own` with `add <path>` and `remove <path>`, and register it in src/hscaffold/command/hscaffold.py beside UninstallCommand. This applies REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, criterion 5) and BR-F2-08 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md, Configurable). Follow AGENT.md's top section: Typer only in command/, a command class holds no logic (no branch, loop, try, with or comprehension) and calls the module. Copy the group pattern of src/hscaffold/command/rule/rule.py (register with add_typer). command/lifecycle/ then holds five Python files, which is the limit. K07's tests in tests/command/lifecycle/test_own.py must pass.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/lifecycle/own/own.py (new):\n- class OwnFlow(LifecycleFlow of hscaffold.module.lifecycle.flow): the flow behind hscaffold own add and own remove, at project scope only.\n- COMMAND: ClassVar[str] = \"own\"; ADD_QUESTION: ClassVar[str] = \"Mark {path} team-owned?\"; REMOVE_QUESTION: ClassVar[str] = \"Take {path} out of the manifest? The file stays.\"; ADD_LINE: ClassVar[str] = \"+ team-owned  {path}  {kind}\"; REMOVE_LINE: ClassVar[str] = \"- team-owned  {path}\"; UNCHANGED: ClassVar[str] = \"{path} is already team-owned.\"\n- def __init__(self, roots: ScopeRoots, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None: calls super().__init__(roots, AiToolScope.PROJECT, console).\n- def add(self, path: str) -> ExitCode: the steps, in order:\n  1. OwnRepositoryGuard().check(roots.project).\n  2. Load harness.yaml (LifecycleFlow._load_config) and read the manifest (SEOwnNotInstalled when there is none).\n  3. folders and exceptions = ToolFolderSet(lookup).folders/exceptions(config, AiToolScope.PROJECT).\n  4. OwnedEntry().normalise then check (raising SEOwnPathGenerated, SEOwnPathNotInToolFolder); SEOwnPathMissing when no file is there.\n  5. A team-owned entry with the same hash prints UNCHANGED and returns SUCCESS, writing nothing.\n  6. Scan the bytes with SafetyScan(console).scan and show each question with SafetyScan.display, then print ADD_LINE.\n  7. Ask WriteApproval(console, False).confirm(ADD_QUESTION):\n     - YES saves the manifest with the OwnedEntry.build entry (replacing a stale team entry of that path) through ManifestFile().save and returns SUCCESS;\n     - NO returns SUCCESS and writes nothing;\n     - UNATTENDED returns FAILURE and writes nothing.\n- def remove(self, path: str) -> ExitCode: guard, then manifest, then normalise. SEOwnPathNotOwned unless the entry is team-owned. Prints REMOVE_LINE, then asks WriteApproval.confirm(REMOVE_QUESTION): YES saves the manifest without the entry and leaves the file; NO and UNATTENDED behave as in add.\n- Both raise SEOwnError subclasses (hscaffold.module.lifecycle.own.exception), SELifecycleConfigRefused and SELifecycleDogfoodingOff.\nModule src/hscaffold/command/lifecycle/own.py (new):\n- class OwnCommand(LifecycleCommand of hscaffold.command.lifecycle.lifecycle): NAME = \"own\"; HELP = \"Mark a file of an AI tool's folder team-owned, or take it out of the manifest.\"; ADD_HELP; REMOVE_HELP; PATH_HELP (ClassVar[str] each).\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def callback(self) -> Callable[..., None]: the bound add.\n- def register(self, app: typer.Typer) -> None: a typer.Typer group named \"own\" (no_args_is_help=True) with the commands \"add\" -> self.add and \"remove\" -> self.remove, added with app.add_typer, as command/rule/rule.py does.\n- def add(self, ctx: typer.Context, path: Annotated[str, typer.Argument(help=OwnCommand.PATH_HELP)]) -> None: code = OwnFlow(self._roots()).add(path); self._leave(ctx, code).\n- def remove(self, ctx: typer.Context, path: Annotated[str, typer.Argument(help=OwnCommand.PATH_HELP)]) -> None: the same with remove.\n- The class holds no logic. src/hscaffold/command/hscaffold.py registers OwnCommand().register(app) beside UninstallCommand.",
    "done_when": "`uv run pytest tests/command -n 2` and `uv run pytest tests/convention -n 2` pass, `uv run mypy src/hscaffold/command` reports no new error, and `uv run hscaffold own --help` lists add and remove.",
    "interface": "Module src/hscaffold/module/lifecycle/own/own.py (new):\n- class OwnFlow(LifecycleFlow of hscaffold.module.lifecycle.flow): the flow behind hscaffold own add and own remove, at project scope only.\n- COMMAND: ClassVar[str] = \"own\"; ADD_QUESTION: ClassVar[str] = \"Mark {path} team-owned?\"; REMOVE_QUESTION: ClassVar[str] = \"Take {path} out of the manifest? The file stays.\"; ADD_LINE: ClassVar[str] = \"+ team-owned  {path}  {kind}\"; REMOVE_LINE: ClassVar[str] = \"- team-owned  {path}\"; UNCHANGED: ClassVar[str] = \"{path} is already team-owned.\"\n- def __init__(self, roots: ScopeRoots, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None: calls super().__init__(roots, AiToolScope.PROJECT, console).\n- def add(self, path: str) -> ExitCode: the steps, in order:\n  1. OwnRepositoryGuard().check(roots.project).\n  2. Load harness.yaml (LifecycleFlow._load_config) and read the manifest (SEOwnNotInstalled when there is none).\n  3. folders and exceptions = ToolFolderSet(lookup).folders/exceptions(config, AiToolScope.PROJECT).\n  4. OwnedEntry().normalise then check (raising SEOwnPathGenerated, SEOwnPathNotInToolFolder); SEOwnPathMissing when no file is there.\n  5. A team-owned entry with the same hash prints UNCHANGED and returns SUCCESS, writing nothing.\n  6. Scan the bytes with SafetyScan(console).scan and show each question with SafetyScan.display, then print ADD_LINE.\n  7. Ask WriteApproval(console, False).confirm(ADD_QUESTION):\n     - YES saves the manifest with the OwnedEntry.build entry (replacing a stale team entry of that path) through ManifestFile().save and returns SUCCESS;\n     - NO returns SUCCESS and writes nothing;\n     - UNATTENDED returns FAILURE and writes nothing.\n- def remove(self, path: str) -> ExitCode: guard, then manifest, then normalise. SEOwnPathNotOwned unless the entry is team-owned. Prints REMOVE_LINE, then asks WriteApproval.confirm(REMOVE_QUESTION): YES saves the manifest without the entry and leaves the file; NO and UNATTENDED behave as in add.\n- Both raise SEOwnError subclasses (hscaffold.module.lifecycle.own.exception), SELifecycleConfigRefused and SELifecycleDogfoodingOff.\nModule src/hscaffold/command/lifecycle/own.py (new):\n- class OwnCommand(LifecycleCommand of hscaffold.command.lifecycle.lifecycle): NAME = \"own\"; HELP = \"Mark a file of an AI tool's folder team-owned, or take it out of the manifest.\"; ADD_HELP; REMOVE_HELP; PATH_HELP (ClassVar[str] each).\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def callback(self) -> Callable[..., None]: the bound add.\n- def register(self, app: typer.Typer) -> None: a typer.Typer group named \"own\" (no_args_is_help=True) with the commands \"add\" -> self.add and \"remove\" -> self.remove, added with app.add_typer, as command/rule/rule.py does.\n- def add(self, ctx: typer.Context, path: Annotated[str, typer.Argument(help=OwnCommand.PATH_HELP)]) -> None: code = OwnFlow(self._roots()).add(path); self._leave(ctx, code).\n- def remove(self, ctx: typer.Context, path: Annotated[str, typer.Argument(help=OwnCommand.PATH_HELP)]) -> None: the same with remove.\n- The class holds no logic. src/hscaffold/command/hscaffold.py registers OwnCommand().register(app) beside UninstallCommand.",
    "wave": 5
  },
  {
    "id": "K26",
    "title": "Upgrade: re-scan changed team files and ask about a team-owned clash",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K16",
      "K17",
      "K18",
      "K19",
      "K20",
      "K21"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/upgrade/upgrade.py"
    ],
    "brief": "Change Upgrade so that a team-owned file is never written or removed. A changed team file is scanned again and its findings asked about at the upgrade, in a terminal. A team-owned path that a newer template starts to generate is asked about with the same question as a name clash at adoption, through NameClashResolver: rename (recommended, the default with --yes), keep as override, or replace after a backup. With no terminal and no --yes, nothing is written. This applies REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md, criteria 2, 3 and 7), BR-F2-07 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md), UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), S-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md) and the reliability budget (docs/specs/05-non-functional/reliability-and-repeatability.md#measure). K08's tests in tests/module/lifecycle/upgrade/upgrade/team and clash must pass, and every other upgrade test stays green. Keep the class's banners and its sync-before-async order. If the class would hold too much, move a helper into a new file only after the person approves the plan change: list it under blocked_by instead (TKT-19). This file lies outside the roadmap's paths for T9.38.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/lifecycle/upgrade/diff/diff.py, class UpgradeDiff (signatures unchanged):\n- TEAM_OWNED: ClassVar[str] = \"team-owned, kept\"; TEAM_CLASH: ClassVar[str] = \"team-owned, the harness now writes this path\".\n- compare(self, scope: AiToolScope, files: Sequence[Tuple[ManagedFile, bytes]], overrides: OverrideReport, manifest: Optional[Manifest], engine_to: str) -> ChangePreview:\n  - a team-owned entry that is not rendered gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_OWNED), never REMOVED or DRIFTED;\n  - a rendered path whose entry is team-owned gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_CLASH) when the disk differs from the render, and UNCHANGED when it is byte-identical;\n  - everything else is unchanged.\nModule src/hscaffold/module/lifecycle/upgrade/preview/preview.py, class UpgradePreview (signatures unchanged): its word and line-kind maps gain ChangeKind.KEPT -> \"kept\" and LineKind.INFORMATION. display(preview) prints one line per change of preview.kept (word, path, reason) after the pending changes, and after the up-to-date line when the preview is up to date.\nModule src/hscaffold/module/lifecycle/upgrade/upgrade.py, class Upgrade (constructor and public signatures unchanged; upgrade() -> ExitCode):\n- For each scope, after reading the manifest and unless dry_run: manifest = OwnedFileReview(root, console).review(manifest), saved with ManifestFile().save when it differs (REQ-T07-10 criterion 3, asked at the next upgrade).\n- clashes = [c for c in NameClashResolver(root, console).find(files, manifest, folders) if manifest.is_team_owned(c.path)], with folders = ToolFolderSet(self.lookup).folders(config, scope). A clash path is left out of the batch unless it is resolved.\n- When there are clashes and it is no dry run, resolver.ask(clashes, assume_yes) is asked before WRITE_QUESTION. None means no file is written for those paths. Otherwise, by choice:\n  - RENAME: move(), the old team entry dropped, and an OwnedEntry().build entry saved for each moved path; the harness's file is written. A line \"Renamed {path} to {renamed_to}.\" is printed.\n  - OVERRIDE: move() copies the file into the overrides folder, the team entry is dropped, and the path is written from batch().\n  - REPLACE: BackupFolder(root).save([path], stamp), the team entry is dropped, and the harness's file is written.\n- Team-owned files are never removed or written otherwise. A second run on the same input changes no file and not the manifest.\nUses: OwnedFileReview (hscaffold.engine.managed.drift.owned.owned), NameClashResolver (hscaffold.module.lifecycle.own.clash.clash), ToolFolderSet (hscaffold.module.lifecycle.own.folder.folder), OwnedEntry (hscaffold.module.lifecycle.own.entry.entry), ClashChoice and NameClash (hscaffold.model.module.lifecycle.own.clash), and ManifestEntry.owner / Manifest.team_files / engine_files / is_team_owned (hscaffold.model.engine.managed.manifest).",
    "done_when": "`uv run pytest tests/module/lifecycle/upgrade -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/lifecycle/upgrade` reports no new error.",
    "interface": "Module src/hscaffold/module/lifecycle/upgrade/diff/diff.py, class UpgradeDiff (signatures unchanged):\n- TEAM_OWNED: ClassVar[str] = \"team-owned, kept\"; TEAM_CLASH: ClassVar[str] = \"team-owned, the harness now writes this path\".\n- compare(self, scope: AiToolScope, files: Sequence[Tuple[ManagedFile, bytes]], overrides: OverrideReport, manifest: Optional[Manifest], engine_to: str) -> ChangePreview:\n  - a team-owned entry that is not rendered gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_OWNED), never REMOVED or DRIFTED;\n  - a rendered path whose entry is team-owned gives FileChange(kind=ChangeKind.KEPT, reason=TEAM_CLASH) when the disk differs from the render, and UNCHANGED when it is byte-identical;\n  - everything else is unchanged.\nModule src/hscaffold/module/lifecycle/upgrade/preview/preview.py, class UpgradePreview (signatures unchanged): its word and line-kind maps gain ChangeKind.KEPT -> \"kept\" and LineKind.INFORMATION. display(preview) prints one line per change of preview.kept (word, path, reason) after the pending changes, and after the up-to-date line when the preview is up to date.\nModule src/hscaffold/module/lifecycle/upgrade/upgrade.py, class Upgrade (constructor and public signatures unchanged; upgrade() -> ExitCode):\n- For each scope, after reading the manifest and unless dry_run: manifest = OwnedFileReview(root, console).review(manifest), saved with ManifestFile().save when it differs (REQ-T07-10 criterion 3, asked at the next upgrade).\n- clashes = [c for c in NameClashResolver(root, console).find(files, manifest, folders) if manifest.is_team_owned(c.path)], with folders = ToolFolderSet(self.lookup).folders(config, scope). A clash path is left out of the batch unless it is resolved.\n- When there are clashes and it is no dry run, resolver.ask(clashes, assume_yes) is asked before WRITE_QUESTION. None means no file is written for those paths. Otherwise, by choice:\n  - RENAME: move(), the old team entry dropped, and an OwnedEntry().build entry saved for each moved path; the harness's file is written. A line \"Renamed {path} to {renamed_to}.\" is printed.\n  - OVERRIDE: move() copies the file into the overrides folder, the team entry is dropped, and the path is written from batch().\n  - REPLACE: BackupFolder(root).save([path], stamp), the team entry is dropped, and the harness's file is written.\n- Team-owned files are never removed or written otherwise. A second run on the same input changes no file and not the manifest.\nUses: OwnedFileReview (hscaffold.engine.managed.drift.owned.owned), NameClashResolver (hscaffold.module.lifecycle.own.clash.clash), ToolFolderSet (hscaffold.module.lifecycle.own.folder.folder), OwnedEntry (hscaffold.module.lifecycle.own.entry.entry), ClashChoice and NameClash (hscaffold.model.module.lifecycle.own.clash), and ManifestEntry.owner / Manifest.team_files / engine_files / is_team_owned (hscaffold.model.engine.managed.manifest).",
    "wave": 5
  },
  {
    "id": "K30",
    "title": "Adoption: mark the team's files team-owned and ask about name clashes",
    "agent": "implementer",
    "depends_on": [
      "K11",
      "K20",
      "K22",
      "K26",
      "K27",
      "K28",
      "K29"
    ],
    "files": [
      "src/hscaffold/module/adoption/install/install.py"
    ],
    "brief": "Wire the team-owned files and the name clashes into AdoptionInstall:\n- The files of a chosen tool's folder that the harness does not generate, that are no exception and do not clash are scanned, shown \"kept, team-owned\" and, once confirmed, listed team-owned.\n- A team rule file whose rules were all adopted is offered for removal after its backup, keep first.\n- A file with the name of a harness file and other bytes is asked about: rename (recommended, first, applied with --yes), keep as override (the report names the hidden command) or replace (backup and hash check first).\n- With no terminal and no --yes, nothing is written and the preview lists each clash.\n- The report lists each clash, its choice and the team-owned files.\n\nThis applies BR-F2-07 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md), BR-F2-08 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md), UC-F2-07 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md, alternative flows 5 and 7), BR-F2-01 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), E-F2-03 (docs/specs/02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md), S-F2-03 (docs/specs/02-functional/f02-project-adoption/screens/s-f2-03-adoption-report.md), REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md) and the platforms budget (docs/specs/05-non-functional/platforms.md#measure). K11's tests must pass, the end-to-end journey included, and every other test of tests/module/adoption/install stays green. If install() grows past what one method should hold, split it into private helpers under the Internal banner, async after sync (CLAUDE.md, Class layout).\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/adoption/install/install.py, class AdoptionInstall (constructor unchanged; install() -> ExitCode, async; render(config) and preview(files, config_text, backup) keep their signatures):\n- CLASH_REASON: ClassVar[str] = \"name clash: rename to {renamed_to}, keep as an override, or replace\".\n- After render(config): folders = ToolFolderSet(AdapterLookup(registry)).folders(config, AiToolScope.PROJECT) and exceptions = ...exceptions(config, AiToolScope.PROJECT).\n- clashes = NameClashResolver(state.root, console).find(files, ManifestFile().read(state.root), folders).\n- team = OwnedFileSearch(state.root).find(folders, exceptions, [the rendered paths and harness.yaml], [clash paths]). Global scope is never searched.\n- The preview gains the KEPT changes of OwnedFileSearch.changes(team), and one FileChange(kind=ChangeKind.KEPT, reason=CLASH_REASON.format(renamed_to=...)) per clash. Then RuleFileRetirement(console).candidates(team, state.rules) is shown.\n- \"Nothing to change\" is printed only when the preview is up to date and there is no clash and no team file that is not yet team-owned.\n- After the preview and the dry-run stop, the clashes are asked: resolver.ask(clashes, options.assume_yes). None means nothing is written, the preview has listed each clash, and the result is ExitCode.FAILURE. Then WriteApproval asks QUESTION as today.\n- On YES, in order:\n  1. back up the CHANGED files and the REPLACE clashes (InstallBackup.copy, which checks the hash);\n  2. the paths chosen by RuleFileRetirement.ask are backed up, deleted and not listed;\n  3. renamed = resolver.move(clashes);\n  4. batch = resolver.batch(files, clashes);\n  5. team entries = OwnedEntry().build for each file of team and renamed, the ones left out by SafetyScan(console).review of those entries excluded;\n  6. InstallWrite.write(batch, config_text, backups, owned=team entries).\n- The AdoptionReport gets clashes=<the chosen clashes> and team_owned=<the paths listed team-owned, sorted>.\n- Team files' bytes are never changed, except a rename (moved), an override (copied) or a replace (backed up) that the person chose.\nUsed downstream by the journey: Upgrade(roots, engine_version, scope=None, assume_yes=True).upgrade() -> ExitCode and Uninstall(roots, AiToolScope.PROJECT, assume_yes=True).uninstall() -> ExitCode both keep team-owned files. Doctor(...).diagnose() reports no drift for team-owned files, and fails only on unlisted files of the tool folders.\nUses: NameClashResolver, ToolFolderSet and OwnedEntry (hscaffold.module.lifecycle.own), OwnedFileSearch (hscaffold.module.adoption.install.team.team), RuleFileRetirement (hscaffold.module.adoption.install.retire.retire), and NameClash / ClashChoice (hscaffold.model.module.lifecycle.own.clash).",
    "done_when": "`uv run pytest tests/module/adoption/install -n 2`, `uv run pytest tests/module/lifecycle -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/adoption` reports no new error.",
    "interface": "Module src/hscaffold/module/adoption/install/install.py, class AdoptionInstall (constructor unchanged; install() -> ExitCode, async; render(config) and preview(files, config_text, backup) keep their signatures):\n- CLASH_REASON: ClassVar[str] = \"name clash: rename to {renamed_to}, keep as an override, or replace\".\n- After render(config): folders = ToolFolderSet(AdapterLookup(registry)).folders(config, AiToolScope.PROJECT) and exceptions = ...exceptions(config, AiToolScope.PROJECT).\n- clashes = NameClashResolver(state.root, console).find(files, ManifestFile().read(state.root), folders).\n- team = OwnedFileSearch(state.root).find(folders, exceptions, [the rendered paths and harness.yaml], [clash paths]). Global scope is never searched.\n- The preview gains the KEPT changes of OwnedFileSearch.changes(team), and one FileChange(kind=ChangeKind.KEPT, reason=CLASH_REASON.format(renamed_to=...)) per clash. Then RuleFileRetirement(console).candidates(team, state.rules) is shown.\n- \"Nothing to change\" is printed only when the preview is up to date and there is no clash and no team file that is not yet team-owned.\n- After the preview and the dry-run stop, the clashes are asked: resolver.ask(clashes, options.assume_yes). None means nothing is written, the preview has listed each clash, and the result is ExitCode.FAILURE. Then WriteApproval asks QUESTION as today.\n- On YES, in order:\n  1. back up the CHANGED files and the REPLACE clashes (InstallBackup.copy, which checks the hash);\n  2. the paths chosen by RuleFileRetirement.ask are backed up, deleted and not listed;\n  3. renamed = resolver.move(clashes);\n  4. batch = resolver.batch(files, clashes);\n  5. team entries = OwnedEntry().build for each file of team and renamed, the ones left out by SafetyScan(console).review of those entries excluded;\n  6. InstallWrite.write(batch, config_text, backups, owned=team entries).\n- The AdoptionReport gets clashes=<the chosen clashes> and team_owned=<the paths listed team-owned, sorted>.\n- Team files' bytes are never changed, except a rename (moved), an override (copied) or a replace (backed up) that the person chose.\nUsed downstream by the journey: Upgrade(roots, engine_version, scope=None, assume_yes=True).upgrade() -> ExitCode and Uninstall(roots, AiToolScope.PROJECT, assume_yes=True).uninstall() -> ExitCode both keep team-owned files. Doctor(...).diagnose() reports no drift for team-owned files, and fails only on unlisted files of the tool folders.\nUses: NameClashResolver, ToolFolderSet and OwnedEntry (hscaffold.module.lifecycle.own), OwnedFileSearch (hscaffold.module.adoption.install.team.team), RuleFileRetirement (hscaffold.module.adoption.install.retire.retire), and NameClash / ClashChoice (hscaffold.model.module.lifecycle.own.clash).",
    "wave": 6
  },
  {
    "id": "K32",
    "title": "READMEs: the lifecycle module and models, the command and the rule budget",
    "agent": "doc-writer",
    "depends_on": [
      "K14",
      "K15",
      "K19",
      "K20",
      "K21",
      "K22",
      "K23",
      "K24",
      "K25",
      "K26",
      "K27"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/README.md",
      "src/hscaffold/model/module/lifecycle/README.md",
      "src/hscaffold/command/README.md",
      "src/hscaffold/module/rule/README.md",
      "docs/manual/f03-harness-lifecycle.md"
    ],
    "brief": "Update the READMEs of the folders whose code changed (TKT-29, the `readme` skill), in the root README's shape, with their prose and Mermaid diagram, and draw no graph.\n- src/hscaffold/module/lifecycle/README.md:\n  - the new own/ package (OwnFlow, OwnedEntry, ToolFolderSet, NameClashResolver and the SEOwnError family);\n  - the upgrade keeping team-owned files and asking about a clash;\n  - the uninstall leaving them;\n  - the doctor failing unlisted files and warning about changed team files.\n- src/hscaffold/model/module/lifecycle/README.md: ChangeKind.KEPT, ChangePreview.kept, and NameClash with ClashChoice.\n- src/hscaffold/command/README.md: `hscaffold own add <path>` and `own remove <path>` in the command table, with the use case column naming REQ-T07-10.\n- src/hscaffold/module/rule/README.md: team-owned rule and instruction files counting towards the byte budget.\n\nLink REQ-T07-10 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md), BR-F2-07 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md), UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), UC-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md), UC-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md) and BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), as relative links. Write British English with no em dash.\n\nManual page addendum (T9.38 verify stop, tests/layout/documentation/manual/help/test_coverage.py): docs/manual/f03-harness-lifecycle.md gets a new section `## Keep your own files team-owned`, placed just before `## Manage the workflow packs`. Its prose: a file that the team writes in the folder of an AI tool can be marked team-owned; the engine never rewrites it, removes it or reports it as drift. `hscaffold own add <path>` marks a file, and `hscaffold own remove <path>` takes it out of the manifest while the file itself stays. Both act on the project scope and ask before writing; with no terminal to confirm, they write nothing and fail. Then a `console` block holding `$ hscaffold own --help` and the real output of that command, run from the ticket's tree with `uv run hscaffold own --help` (copy it exactly, never write it from memory). Then the same `> **In a terminal:** the same help, with colour when the terminal supports it.` note the other sections of the page use, and a list: `add` marks a file team-owned, its only option is `--help`; `remove` takes a team-owned file out of the manifest and keeps the file, its only option is `--help`. Done when `uv run pytest tests/layout/documentation/manual -n 2` passes.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/lifecycle`, `... --folder src/hscaffold/model/module/lifecycle`, `... --folder src/hscaffold/command` and `... --folder src/hscaffold/module/rule` print nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K33",
    "title": "READMEs: the adoption module and models, and the configuration",
    "agent": "doc-writer",
    "depends_on": [
      "K12",
      "K15",
      "K28",
      "K29",
      "K30"
    ],
    "files": [
      "src/hscaffold/module/adoption/README.md",
      "src/hscaffold/model/module/adoption/README.md",
      "src/hscaffold/conf/README.md"
    ],
    "brief": "Update the READMEs of the folders whose code or data changed (TKT-29, the `readme` skill), in the root README's shape, with their prose and Mermaid diagram, and draw no graph.\n- src/hscaffold/module/adoption/README.md:\n  - the install's team-owned files: OwnedFileSearch, the scan, \"kept, team-owned\" in the preview, the manifest entries;\n  - the rule file retirement;\n  - the name clash question and its three choices with `-team` renames;\n  - the report's new sections.\n- src/hscaffold/model/module/adoption/README.md: AdoptionReport.clashes and team-owned.\n- src/hscaffold/conf/README.md: the sections `team-file-kinds` and `adoption.rename-suffix` of app.yaml.\n\nLink BR-F2-07 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md), BR-F2-08 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md), UC-F2-07 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md), E-F2-03 (docs/specs/02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md) and S-F2-03 (docs/specs/02-functional/f02-project-adoption/screens/s-f2-03-adoption-report.md), as relative links. Write British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/adoption`, `... --folder src/hscaffold/model/module/adoption` and `... --folder src/hscaffold/conf` print nothing.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
