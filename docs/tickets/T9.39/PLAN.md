# 🎫 T9.39: MCP and settings files merged key by key, TOML included, and MCP servers checked

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T07-11](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md)
- [📌 REQ-T13-14](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md)
- [📌 REQ-T13-03: The settings file is managed key by key](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md)
- [📌 REQ-T13-09: Every chosen AI coding tool is configured fully](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)
- [📌 REQ-T05-07: What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📌 REQ-T07-02: Manifest of managed files](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)
- [📌 REQ-T08-03: No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [📌 REQ-T08-06: Skills and hooks scanned before they are written](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md)
- [📏 BR-F3-06: Uninstall removes only the files of the manifest](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md)
- [📏 BR-F3-08: Nothing is written without the person's approval](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)
- [📝 UC-F3-01: Upgrade the engine and the managed files](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md)
- [📜 D61: Extensible at every level: team-owned files, layered packs, company and personal levels](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [🔌 I-T07-01 Template and override layout](../../specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md)
- [AI coding tool interface](../../technical/interfaces/ai-tool.md#operations)
- [Architecture](../../technical/architecture.md#managed-files-and-the-orchestrator)
- [🖥️ S-F3-01: Upgrade preview](../../specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md)
- [🖥️ S-F3-02: Doctor report](../../specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md)
- [Performance](../../specs/05-non-functional/performance.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
- [🔐 Security](../../specs/05-non-functional/security.md#measure)
- [📝 UC-F3-04](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md)
- [📝 UC-F3-06](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md)
- [📏 BR-F3-07](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md)
- [📝 UC-F3-05](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md)
- [📝 UC-F2-07](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md)
<!-- /ticket:specs -->

## 📑 Summary

T9.39 is planned as 32 tasks. In the first wave, 13 test-writer tasks each pin one behaviour. Each implementer task then depends on its own tests, and five doc-writer tasks update the READMEs last. The work builds on the existing JSON `SettingsFile`, which nothing in `src/` calls yet.
- A `TomlSettingsFile` subclass handles TOML with tomlkit, so the team's key order and comments are kept. tomlkit is a new MIT dependency.
- A `KeyManagedFile` dispatcher picks the JSON or TOML handler. It reads a new `key-managed-files` section of `conf/app.yaml` that lists the eight files of criterion 1. The manifest stores the harness's keys with their hashes (`ManagedKey`).
- The `extend` override now merges TOML key by key.
- A new `McpServerCheck`, with a `.hscaffold/mcp-answers.json` answers file, checks MCP servers. It finds unpinned package runners, remote or non-https addresses, literal credentials (refused), scan-pattern matches and servers that fetch external content. It also builds the per-server tool list, or reports the lack.
- Codex, Cursor/Grok and Antigravity declare their key-managed paths.
- `Generation`, `DriftCheck`, `Upgrade`, `Uninstall` and `Doctor` are wired to the key-by-key merge and the MCP check. This reaches install, adoption, upgrade, uninstall and doctor without changing their public signatures. These files are outside the roadmap row's paths: TICKET.md's assumption allows that, and no other ticket is open.

There is no Playwright task: the ticket changes no `frontend/` app, and its two screens are terminal output.

## 🧐 Assumptions

- REQ-T07-11 and REQ-T13-14 are proposed. Their "(Proposed)" values are taken as written: comments and key order kept in TOML, the list of package runners, and lists and arrays appended by an `extend` override.
- The specifications name no way to write TOML with its comments kept, and no library for it. The plan chooses one, and any new dependency keeps to the page on the licences of dependencies.
- The roadmap row's paths name no manifest, drift, uninstall, preview, doctor or adoption code, and no Claude Code, Gemini CLI or OpenCode adapter, which some criteria may need. The plan lists any file it changes outside those paths.
- Pack kinds for MCP servers come with T9.47. The data a pack declares (the tools it enables, the fetching of external content) is checked with fixtures, without building that pack kind.
- S-F3-01 and S-F3-02 are listed as touched because the preview and `doctor` show the new facts. No specification gives the layout of the MCP findings on either screen.
- The roadmap row names no use case or business rule. The F3 and F2 pages linked are those of the upgrade, drift check, doctor, uninstall and adoption install that the two requirements act through.
- The specifications do not say where the answers to findings are recorded. The plan takes the most conservative place, and the person approves it.
- Nothing in src/ calls SettingsFile yet, and the roadmap row names no lifecycle code, yet criteria 2, 4, 7, 8, 12 and 14 act through upgrade, uninstall, doctor and the install and adoption writes. The plan therefore changes files outside the roadmap paths: engine/managed/generation/generation.py, engine/managed/drift/drift.py, engine/managed/exception/, engine/managed/override/override.py (the extend merge lives there, not in override/merge/), the model/engine/managed models, module/lifecycle/upgrade, uninstall and doctor, extension/adapter/ai/tool.py (docstrings only), pyproject.toml and uv.lock. No other ticket is open, as the planner facts state.
- Adoption (UC-F2-07) and install are covered through Generation.generate, which every writer calls. The MCP review and the key-by-key write are wired there, so module/adoption is not changed.
- The list of key-managed files, the key of their MCP servers and the per-server tool list key are data. They go in a new key-managed-files section of src/hscaffold/conf/app.yaml, and a test checks that it equals the union of the six adapters' key_managed_paths. The adapters' KEY_MANAGED_PATHS stay the declaration of criterion 1.
- Grok Build's .grok/config.toml is taken to hold its servers under mcp_servers like Codex, and OpenCode's opencode.json under mcp with a command list and environment. The JSON tools are taken to use mcpServers. No page of the specifications gives these keys: they are data in app.yaml, and the implementer checks them against REQ-T13-09's MCP row and records any difference.
- Only Codex is taken to have a per-server tool list (enabled_tools), as REQ-T13-14 names. For every other file, a server with enabled tools gets a reported lack in McpToolList and in the display (REQ-T05-07). No new AdapterCapability is added, which would change the Claude, Gemini and OpenCode adapters.
- Pack kinds for MCP servers come with T9.47. The tools a pack enables and its fetches-external flag are carried by McpServer and tested with fixtures, and nothing in this ticket writes a pack's server into a file.
- The answers to MCP findings are recorded per scope in .hscaffold/mcp-answers.json, beside the manifest. Each answer is keyed by the server's digest, kind and subject, so a changed entry is asked anew. This is the most conservative place; the person approves it with the plan.
- A literal credential in an MCP entry is refused by raising SEMcpServerCredentialRefused before anything is written. Without a terminal, a file with an unanswered finding is left out of the write with a warning line, so no unanswered finding is ever written (REQ-T13-14 measure). In a terminal, the person answers each finding, then confirms with No as the default (BR-F3-08).
- A credential is a literal value that a SECRET pattern of the existing scan-patterns catalogue matches. A value matching ${NAME}, $NAME or {env:NAME} is an environment reference and passes. The specifications give no other credential test.
- The manifest lists, for a key-managed file, one ManagedKey per harness leaf with the sha256 of its canonical JSON value. A list item is one key, written <path>[<item JSON>]. The entry's hash is the digest of the harness part. An entry without keys is a file managed whole, so existing manifests still read (D47).
- tomlkit (MIT) is chosen to write TOML with the team's comments and key order kept, and tomllib checks every written text. The implementer confirms the licence against docs/specs/05-non-functional/licences-of-dependencies.md. No TOML datetime values are expected in the harness's parts, so canonical JSON hashing applies.
- No Playwright task is planned. The ticket changes no frontend/ app, and S-F3-01 and S-F3-02 are terminal screens, which CLAUDE.md lists as not used here yet (TKT-21). Their MCP lines reuse the existing line kinds, since no page gives their layout.
- Test folders already at five files get sub-folders: tests/engine/managed/generation/scan/mcp/, tests/module/lifecycle/upgrade/upgrade/key/, tests/module/lifecycle/uninstall/key/ and tests/module/lifecycle/doctor/mcp/. The TOML override tests go in tests/engine/managed/override/override/, because override/override/merge/ holds five files. The adapter tests change only the existing test_scopes.py, because those folders hold five files.
- The relayed request carried nothing beyond planning T9.39, so nothing else was acted on (TKT-19).
- K33 (plan change after Verify round 1): no specification says how the manifest tells a key-managed file whose harness part holds no key (`{"mcpServers": {}}`) from a file managed whole. The most conservative option is taken: `keys` absent (`None`) means managed whole, as in every manifest before T9.39 (D47), and a list, even empty, means key-managed (REQ-T07-11 criterion 4); uninstall removes whole a key-managed file that holds only the harness's part (BR-F3-06).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | 8 of 13 |
| 2 | [K14](#k14), [K15](#k15), [K16](#k16), [K22](#k22) | 4 of 4 |
| 3 | [K17](#k17), [K29](#k29), [K30](#k30) | 3 of 3 |
| 4 | [K18](#k18) | 1 of 1 |
| 5 | [K19](#k19), [K20](#k20) | 2 of 2 |
| 6 | [K21](#k21), [K24](#k24) | 2 of 2 |
| 7 | [K23](#k23), [K26](#k26), [K27](#k27), [K32](#k32) | 4 of 4 |
| 8 | [K25](#k25), [K28](#k28) | 2 of 2 |
| 9 | [K31](#k31) | 1 of 1 |
| 10 | [K33](#k33) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the MCP models: McpServer, McpFinding, McpAnswerRecord, McpToolList and their enums | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K02](#k02) Tests of the settings, manifest-key and override-format models | 🧪 test-writer | none | [K15](#k15), [K33](#k33) |
| 1 | [K03](#k03) Tests of SettingsFile's key hashes, key drift and key removal | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K04](#k04) Tests of TomlSettingsFile: TOML merged key by key, order and comments kept | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K05](#k05) Tests of KeyManagedFile: the key-managed files catalogue and the JSON or TOML dispatch | 🧪 test-writer | none | [K16](#k16), [K19](#k19) |
| 1 | [K06](#k06) Tests of the extend override of a TOML target | 🧪 test-writer | none | [K20](#k20) |
| 1 | [K07](#k07) Tests of the MCP server check, its review and its answers file | 🧪 test-writer | none | [K16](#k16), [K21](#k21) |
| 1 | [K08](#k08) Tests of the key-managed paths of Codex, Cursor and Grok Build, and Antigravity CLI | 🧪 test-writer | none | [K22](#k22) |
| 1 | [K09](#k09) Tests of Generation writing key-managed files key by key and reviewing MCP servers | 🧪 test-writer | none | [K23](#k23), [K33](#k33) |
| 1 | [K10](#k10) Tests of DriftCheck on key-managed files | 🧪 test-writer | none | [K24](#k24), [K33](#k33) |
| 1 | [K11](#k11) Tests of the upgrade of key-managed files and its key-by-key switch in the preview | 🧪 test-writer | none | [K25](#k25), [K33](#k33) |
| 1 | [K12](#k12) Tests of the uninstall of key-managed files | 🧪 test-writer | none | [K26](#k26), [K33](#k33) |
| 1 | [K13](#k13) Tests of doctor checking the team's MCP servers and the key-managed drift | 🧪 test-writer | none | [K27](#k27) |
| 2 | [K14](#k14) MCP models: McpServer, McpFinding, McpAnswerRecord, McpToolList and their enums | 🐍 implementer | [K01](#k01) | [K29](#k29), [K21](#k21) |
| 2 | [K15](#k15) Settings, manifest-key and override-format models | 🐍 implementer | [K02](#k02) | [K17](#k17), [K29](#k29), [K20](#k20), [K33](#k33) |
| 2 | [K16](#k16) The key-managed-files and mcp-check sections of app.yaml, and the TOML comment style | 🐍 implementer | [K05](#k05), [K07](#k07) | [K19](#k19), [K21](#k21), [K32](#k32), [K25](#k25) |
| 2 | [K22](#k22) Key-managed paths of Codex, Cursor and Grok Build, and Antigravity CLI | 🐍 implementer | [K08](#k08) | [K30](#k30), [K23](#k23), [K25](#k25) |
| 3 | [K17](#k17) SettingsFile: key hashes, key drift and key removal | 🐍 implementer | [K03](#k03), [K15](#k15) | [K18](#k18), [K28](#k28) |
| 3 | [K29](#k29) READMEs of model/engine/managed and model | 📝 doc-writer | [K14](#k14), [K15](#k15) | none |
| 3 | [K30](#k30) READMEs of the Codex, Cursor and Antigravity adapters, and the AI tool interface page | 📝 doc-writer | [K22](#k22) | none |
| 4 | [K18](#k18) TomlSettingsFile with tomlkit, and the tomlkit dependency | 🐍 implementer | [K04](#k04), [K17](#k17) | [K19](#k19), [K20](#k20), [K32](#k32), [K28](#k28) |
| 5 | [K19](#k19) KeyManagedFile: the catalogue of key-managed files and the JSON or TOML dispatch | 🐍 implementer | [K05](#k05), [K16](#k16), [K18](#k18) | [K21](#k21), [K24](#k24), [K23](#k23), [K32](#k32), [K28](#k28) |
| 5 | [K20](#k20) OverrideFolder: the extend override of a TOML target merged key by key | 🐍 implementer | [K06](#k06), [K15](#k15), [K18](#k18) | [K28](#k28) |
| 6 | [K21](#k21) McpServerCheck, McpAnswerFile and the MCP server errors | 🐍 implementer | [K07](#k07), [K14](#k14), [K16](#k16), [K19](#k19) | [K23](#k23), [K27](#k27), [K32](#k32), [K28](#k28) |
| 6 | [K24](#k24) DriftCheck: key-managed files checked key by key | 🐍 implementer | [K10](#k10), [K19](#k19) | [K26](#k26), [K27](#k27), [K25](#k25), [K28](#k28), [K33](#k33) |
| 7 | [K23](#k23) Generation: key-managed files merged key by key and MCP servers reviewed before the write | 🐍 implementer | [K09](#k09), [K19](#k19), [K21](#k21), [K22](#k22) | [K25](#k25), [K28](#k28), [K33](#k33) |
| 7 | [K26](#k26) Uninstall: only the harness's keys removed from key-managed files | 🐍 implementer | [K12](#k12), [K24](#k24) | [K31](#k31), [K33](#k33) |
| 7 | [K27](#k27) Doctor: the team's MCP servers checked and key-managed drift by key | 🐍 implementer | [K13](#k13), [K21](#k21), [K24](#k24) | [K31](#k31), [K33](#k33) |
| 7 | [K32](#k32) READMEs of conf and of the package | 📝 doc-writer | [K16](#k16), [K18](#k18), [K19](#k19), [K21](#k21) | none |
| 8 | [K25](#k25) Upgrade: the key-by-key switch shown in the preview, and key-managed files previewed merged | 🐍 implementer | [K11](#k11), [K16](#k16), [K22](#k22), [K23](#k23), [K24](#k24) | [K31](#k31), [K33](#k33) |
| 8 | [K28](#k28) READMEs of engine/managed and engine | 📝 doc-writer | [K17](#k17), [K18](#k18), [K19](#k19), [K20](#k20), [K21](#k21), [K23](#k23), [K24](#k24) | none |
| 9 | [K31](#k31) READMEs of module/lifecycle and module | 📝 doc-writer | [K25](#k25), [K26](#k26), [K27](#k27) | none |
| 10 | [K33](#k33) One rule for a key-managed file with no harness key, and the three stale test expectations | 🐍 implementer | [K02](#k02), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K15](#k15), [K23](#k23), [K24](#k24), [K25](#k25), [K26](#k26), [K27](#k27) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the MCP models: McpServer, McpFinding, McpAnswerRecord, McpToolList and their enums"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the settings, manifest-key and override-format models"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of SettingsFile's key hashes, key drift and key removal"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of TomlSettingsFile: TOML merged key by key, order and comments kept"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of KeyManagedFile: the key-managed files catalogue and the JSON or TOML dispatch"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the extend override of a TOML target"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the MCP server check, its review and its answers file"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the key-managed paths of Codex, Cursor and Grok Build, and Antigravity CLI"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests of Generation writing key-managed files key by key and reviewing MCP servers"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Tests of DriftCheck on key-managed files"]:::test_writer
    K11["K11 · 🧪 test-writer<br/>Tests of the upgrade of key-managed files and its key-by-key switch in the preview"]:::test_writer
    K12["K12 · 🧪 test-writer<br/>Tests of the uninstall of key-managed files"]:::test_writer
    K13["K13 · 🧪 test-writer<br/>Tests of doctor checking the team's MCP servers and the key-managed drift"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K14["K14 · 🐍 implementer<br/>MCP models: McpServer, McpFinding, McpAnswerRecord, McpToolList and their enums"]:::implementer
    K15["K15 · 🐍 implementer<br/>Settings, manifest-key and override-format models"]:::implementer
    K16["K16 · 🐍 implementer<br/>The key-managed-files and mcp-check sections of app.yaml, and the TOML comment style"]:::implementer
    K22["K22 · 🐍 implementer<br/>Key-managed paths of Codex, Cursor and Grok Build, and Antigravity CLI"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K17["K17 · 🐍 implementer<br/>SettingsFile: key hashes, key drift and key removal"]:::implementer
    K29["K29 · 📝 doc-writer<br/>READMEs of model/engine/managed and model"]:::doc_writer
    K30["K30 · 📝 doc-writer<br/>READMEs of the Codex, Cursor and Antigravity adapters, and the AI tool interface page"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K18["K18 · 🐍 implementer<br/>TomlSettingsFile with tomlkit, and the tomlkit dependency"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K19["K19 · 🐍 implementer<br/>KeyManagedFile: the catalogue of key-managed files and the JSON or TOML dispatch"]:::implementer
    K20["K20 · 🐍 implementer<br/>OverrideFolder: the extend override of a TOML target merged key by key"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K21["K21 · 🐍 implementer<br/>McpServerCheck, McpAnswerFile and the MCP server errors"]:::implementer
    K24["K24 · 🐍 implementer<br/>DriftCheck: key-managed files checked key by key"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K23["K23 · 🐍 implementer<br/>Generation: key-managed files merged key by key and MCP servers reviewed before the write"]:::implementer
    K26["K26 · 🐍 implementer<br/>Uninstall: only the harness's keys removed from key-managed files"]:::implementer
    K27["K27 · 🐍 implementer<br/>Doctor: the team's MCP servers checked and key-managed drift by key"]:::implementer
    K32["K32 · 📝 doc-writer<br/>READMEs of conf and of the package"]:::doc_writer
  end
  subgraph W8["Wave 8"]
    direction TB
    K25["K25 · 🐍 implementer<br/>Upgrade: the key-by-key switch shown in the preview, and key-managed files previewed merged"]:::implementer
    K28["K28 · 📝 doc-writer<br/>READMEs of engine/managed and engine"]:::doc_writer
  end
  subgraph W9["Wave 9"]
    direction TB
    K31["K31 · 📝 doc-writer<br/>READMEs of module/lifecycle and module"]:::doc_writer
  end
  subgraph W10["Wave 10"]
    direction TB
    K33["K33 · 🐍 implementer<br/>One rule for a key-managed file with no harness key, and the three stale test expectations"]:::implementer
  end
  K01 --> K14
  K02 --> K15
  K05 --> K16
  K07 --> K16
  K08 --> K22
  K03 --> K17
  K15 --> K17
  K14 --> K29
  K15 --> K29
  K22 --> K30
  K04 --> K18
  K17 --> K18
  K05 --> K19
  K16 --> K19
  K18 --> K19
  K06 --> K20
  K15 --> K20
  K18 --> K20
  K07 --> K21
  K14 --> K21
  K16 --> K21
  K19 --> K21
  K10 --> K24
  K19 --> K24
  K09 --> K23
  K19 --> K23
  K21 --> K23
  K22 --> K23
  K12 --> K26
  K24 --> K26
  K13 --> K27
  K21 --> K27
  K24 --> K27
  K16 --> K32
  K18 --> K32
  K19 --> K32
  K21 --> K32
  K11 --> K25
  K16 --> K25
  K22 --> K25
  K23 --> K25
  K24 --> K25
  K17 --> K28
  K18 --> K28
  K19 --> K28
  K20 --> K28
  K21 --> K28
  K23 --> K28
  K24 --> K28
  K25 --> K31
  K26 --> K31
  K27 --> K31
  K02 --> K33
  K09 --> K33
  K10 --> K33
  K11 --> K33
  K12 --> K33
  K15 --> K33
  K23 --> K33
  K24 --> K33
  K25 --> K33
  K26 --> K33
  K27 --> K33
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the MCP models: McpServer, McpFinding, McpAnswerRecord, McpToolList and their enums

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/model/engine/managed/safety/mcp/test_enums.py`
- `tests/model/engine/managed/safety/mcp/server/test_server.py`
- `tests/model/engine/managed/safety/mcp/finding/test_finding.py`
- `tests/model/engine/managed/safety/mcp/answer/test_answer.py`
- `tests/model/engine/managed/safety/mcp/tool/test_tool.py`

**Done when:** `uv run pytest tests/model/engine/managed/safety/mcp -n 2` collects every test and fails only because the models do not exist yet; `uv run ruff check tests/model/engine/managed/safety/mcp` passes.

**Brief:**

Write the tests of the new Pydantic models that describe one MCP server entry, one finding of the MCP check, one recorded answer and the per-server tool list. They apply REQ-T13-14 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md), REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). Follow AGENT.md, Tests: one `Test<Model>` class per file, with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`, plus a test of `McpServer.shown` (the exact command with its arguments, or the address), of the cross-field rule (exactly one of command and url) and of `McpFinding.refused`. `test_enums.py` has one `TestEnums` class covering every member and its kebab-case value. Assert the specific exceptions named in the interface. No mocks, no `__init__.py`. Mirror the existing `tests/model/engine/managed/safety/scan/finding/test_finding.py`.

Interface (the tests and the code meet on it): Models: pydantic BaseModel with model_config = ConfigDict(extra="forbid", frozen=True); every field has Field(description=...) and a @field_validator named validate_&lt;field>, mode="before", raising its own exception; None becomes the default of a field that has one; strings are stripped and an empty one is refused; bool is refused where a list or a mapping is expected and a non-bool is refused for a bool. Model exceptions subclass SEInvalidModelException of hscaffold.core.exception, live in &lt;entity>/exception/&lt;model>_exceptions.py with the base SEInvalid&lt;Model>Exception first, then one SE&lt;Model>Invalid&lt;Field> per field (Field in CamelCase), and are re-exported sorted by &lt;entity>/exception/__init__.py.

src/hscaffold/model/engine/managed/safety/mcp/enums.py (each @unique StrEnum, sorted by name):
- McpAnswer: ACCEPT = "accept", SKIP = "skip"
- McpFindingKind: CREDENTIAL = "credential", EXTERNAL_CONTENT = "external-content", NOT_HTTPS = "not-https", REMOTE_HOST = "remote-host", SCAN_PATTERN = "scan-pattern", UNPINNED_PACKAGE = "unpinned-package"
- McpServerOwner: HARNESS = "harness", PACK = "pack", TEAM = "team"

src/hscaffold/model/engine/managed/safety/mcp/server/server.py: class McpServer(BaseModel)
- name: str (required); path: str (required, the file holding the entry, relative with /, a backslash read as /); owner: McpServerOwner = McpServerOwner.HARNESS; command: Optional[str] = None; args: List[str] = []; env: Dict[str, str] = {}; url: Optional[str] = None; headers: Dict[str, str] = {}; enabled_tools: List[str] = []; fetches_external: bool = False
- @model_validator(mode="after") validate_target: exactly one of command and url is set, else SEMcpServerNoTarget
- @property shown -> str: " ".join([command, *args]) for a command, the url otherwise
- exceptions (server/exception/mcp_server_exceptions.py): SEInvalidMcpServerException, SEMcpServerInvalidArgs, SEMcpServerInvalidCommand, SEMcpServerInvalidEnabledTools, SEMcpServerInvalidEnv, SEMcpServerInvalidFetchesExternal, SEMcpServerInvalidHeaders, SEMcpServerInvalidName, SEMcpServerInvalidOwner, SEMcpServerInvalidPath, SEMcpServerInvalidUrl, SEMcpServerNoTarget

src/hscaffold/model/engine/managed/safety/mcp/finding/finding.py: class McpFinding(BaseModel)
- server: str; path: str; kind: McpFindingKind; subject: str (the package, host, env or header name, args[&lt;n>], pattern name or server name); what: str (a sentence that never quotes a value), all required
- @property refused -> bool: kind == McpFindingKind.CREDENTIAL
- exceptions (finding/exception/mcp_finding_exceptions.py): SEInvalidMcpFindingException, SEMcpFindingInvalidKind, SEMcpFindingInvalidPath, SEMcpFindingInvalidServer, SEMcpFindingInvalidSubject, SEMcpFindingInvalidWhat

src/hscaffold/model/engine/managed/safety/mcp/answer/answer.py: class McpAnswerRecord(BaseModel)
- server: str; path: str; digest: str (fully matches ^sha256:[0-9a-f]{64}$, ClassVar DIGEST_PATTERN); kind: McpFindingKind; subject: str; answer: McpAnswer, all required
- exceptions (answer/exception/mcp_answer_record_exceptions.py): SEInvalidMcpAnswerRecordException, SEMcpAnswerRecordInvalidAnswer, SEMcpAnswerRecordInvalidDigest, SEMcpAnswerRecordInvalidKind, SEMcpAnswerRecordInvalidPath, SEMcpAnswerRecordInvalidServer, SEMcpAnswerRecordInvalidSubject

src/hscaffold/model/engine/managed/safety/mcp/tool/tool.py: class McpToolList(BaseModel)
- server: str (required); key: Optional[str] = None (the tool's per-server list key, enabled_tools for Codex); tools: List[str] = []; lack: Optional[str] = None (the reported lack sentence)
- exceptions (tool/exception/mcp_tool_list_exceptions.py): SEInvalidMcpToolListException, SEMcpToolListInvalidKey, SEMcpToolListInvalidLack, SEMcpToolListInvalidServer, SEMcpToolListInvalidTools

### <a id="k02"></a>K02: Tests of the settings, manifest-key and override-format models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15), [K33](#k33) |

**Files** (only this task may change them in its wave):

- `tests/model/engine/managed/settings/test_enums.py`
- `tests/model/engine/managed/settings/part/test_part.py`
- `tests/model/engine/managed/settings/spec/test_spec.py`
- `tests/model/engine/managed/manifest/key/test_key.py`
- `tests/model/engine/managed/manifest/entry/test_entry.py`
- `tests/model/engine/managed/override/test_enums.py`

**Done when:** `uv run pytest tests/model/engine/managed/settings tests/model/engine/managed/manifest tests/model/engine/managed/override/test_enums.py -n 2` collects every test and fails only on the missing models and members; the tests already passing on `ManifestEntry` still pass in substance.

**Brief:**

Write the tests of the models that carry a key-managed file's harness part (`SettingsPart`), the declaration of a key-managed file (`SettingsSpec`) and the harness's keys with their hashes in the manifest (`ManagedKey`, and the new `keys` field of `ManifestEntry`), and of the new `OverrideFormat.TOML`. They apply REQ-T07-11 criteria 1, 4 and 6 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), REQ-T07-02 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md) and I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md). One `Test<Model>` class per file with the six model tests (AGENT.md, Tests). For `ManifestEntry`, extend the existing file: an entry without `keys` still validates (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), `keys` round-trips, and a bad `keys` raises `SEManifestEntryInvalidKeys`. `SettingsSpec` is built from the YAML keys of app.yaml (`tool-list`) and by field name. Extend the existing override `test_enums.py` with TOML.

Interface (the tests and the code meet on it): Models: pydantic BaseModel with model_config = ConfigDict(extra="forbid", frozen=True); every field has Field(description=...) and a @field_validator named validate_&lt;field>, mode="before", raising its own exception; None becomes the default of a field that has one; strings are stripped and an empty one is refused. Model exceptions subclass SEInvalidModelException of hscaffold.core.exception, live in &lt;entity>/exception/&lt;model>_exceptions.py with the base first, and are re-exported sorted by &lt;entity>/exception/__init__.py.

src/hscaffold/model/engine/managed/settings/enums.py: @unique class SettingsFormat(StrEnum): JSON = "json", TOML = "toml"

src/hscaffold/model/engine/managed/settings/part/part.py: class SettingsPart(BaseModel)
- path: str (required, relative with /, a backslash read as /); data: Dict[str, JsonValue] = {} (a mapping with string keys)
- exceptions (part/exception/settings_part_exceptions.py): SEInvalidSettingsPartException, SESettingsPartInvalidData, SESettingsPartInvalidPath

src/hscaffold/model/engine/managed/settings/spec/spec.py: class SettingsSpec(BaseModel), model_config also populate_by_name=True
- path: str (required); format: SettingsFormat (required); servers: Optional[str] = None (the key holding the MCP servers); tool_list: Optional[str] = Field(default=None, alias="tool-list") (the per-server tool list key)
- exceptions (spec/exception/settings_spec_exceptions.py): SEInvalidSettingsSpecException, SESettingsSpecInvalidFormat, SESettingsSpecInvalidPath, SESettingsSpecInvalidServers, SESettingsSpecInvalidToolList

src/hscaffold/model/engine/managed/manifest/key/key.py: class ManagedKey(BaseModel)
- key: str (required, the dotted key, a list item written &lt;path>[&lt;canonical JSON of the item>]); hash: str (required, fully matches ClassVar HASH_PATTERN = r"^sha256:[0-9a-f]{64}$")
- exceptions (key/exception/managed_key_exceptions.py): SEInvalidManagedKeyException, SEManagedKeyInvalidHash, SEManagedKeyInvalidKey

src/hscaffold/model/engine/managed/manifest/entry/entry.py: ManifestEntry(ManagedFile) gains keys: List[ManagedKey] = [] (empty for a file managed whole; None becomes []), validated by validate_keys raising SEManifestEntryInvalidKeys, added to manifest_entry_exceptions.py and re-exported.

src/hscaffold/model/engine/managed/override/enums.py: OverrideFormat gains TOML = "toml" (members sorted: JSON, TEXT, TOML, YAML).

### <a id="k03"></a>K03: Tests of SettingsFile's key hashes, key drift and key removal

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/engine/managed/file/settings/settings/test_key.py`
- `tests/engine/managed/exception/test_settings_file_errors.py`

**Done when:** `uv run pytest tests/engine/managed/file/settings/settings/test_key.py tests/engine/managed/exception/test_settings_file_errors.py -n 2` collects the tests, which fail only on the missing methods and errors.

**Brief:**

Write `TestSettingsFileKeys` for the new public methods of the JSON `SettingsFile`: `parse`, `managed_keys`, `changed_keys`, `key_drift` and `remove_keys`. They apply REQ-T07-11 criteria 4, 5 and 7 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), REQ-T13-03 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md), REQ-T07-02 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md) and BR-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md). Cover these cases.
- The keys of a nested part are dotted, and a list gives one key per item.
- The same part gives the same hashes on every run.
- A team value set on a harness key (`permissions.deny` entry, a hook, `sandbox_mode`) is named by `changed_keys` and by `key_drift`, while team-only keys never are.
- `key_drift` returns MISSING for an absent file and UNREADABLE for an unparsable one.
- `remove_keys` keeps the team's keys and a changed harness key, drops tables left empty, and deletes the file only when nothing is left.
- Nothing is written by `key_drift`.
Use `tmp_path` and the existing `conftest.py` of the folder. Extend `test_settings_file_errors.py` with the two new errors: their base, and their cause and action.

Interface (the tests and the code meet on it): src/hscaffold/engine/managed/file/settings/settings.py, class SettingsFile: constructor and existing public methods unchanged (differences, to_text, digest, upgrade, uninstall, key_report). New public sync methods, placed after the existing ones under the public banner:
- parse(self, path: str, text: str) -> SettingsPart: the harness's part of a rendered file (BOM stripped); SettingsPart(path=path, data=&lt;the JSON object>). Raises SESettingsFileUnparsable when the text is not JSON or not a JSON object.
- managed_keys(self, harness: Dict[str, JsonValue]) -> List[ManagedKey]: one ManagedKey per leaf, sorted by key. A nested mapping gives dotted keys (a.b.c), a list gives one key per item written &lt;path>[&lt;canonical JSON of the item>] (as differences names them), any other value gives &lt;path>. hash = self.text_file.digest of the UTF-8 canonical JSON of the value (json.dumps sort_keys=True, separators=(",", ":"), ensure_ascii=False); a list item's hash is that of the item.
- changed_keys(self, current: Dict[str, JsonValue], keys: Sequence[ManagedKey]) -> List[str]: the sorted keys that current lacks or holds with another hash.
- key_drift(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> DriftReport: a MISSING finding for an absent file, an UNREADABLE finding (detail = the error's cause) for an unreadable or unparsable one, one DRIFTED finding per changed key (detail = the key), no finding otherwise. Never writes.
- remove_keys(self, path: Path, keys: Sequence[ManagedKey]) -> bool: removes each key whose current value still has its hash (a list item removed from its list), drops the mappings left empty, deletes the file when nothing is left, keeps every other key and every changed harness key; True when the disk changed, False for an absent file. Raises SESettingsFileUnreadable, SESettingsFileUnparsable, SESettingsFileUnwritable.
Protected hooks a format subclass overrides: _parse_text(self, path: Path, text: str) -> Dict[str, JsonValue] (raises SESettingsFileUnparsable), _load, _merge_dicts, _remove_dicts, and the public to_text.
Imports: SettingsPart from hscaffold.model.engine.managed.settings.part.part, ManagedKey from hscaffold.model.engine.managed.manifest.key.key.

src/hscaffold/engine/managed/exception/settings_file_errors.py gains, after the existing ones and as subclasses of SESettingsFileError built with (cause, action), re-exported sorted by hscaffold.engine.managed.exception:
- SESettingsFileUnsupported: a key-managed path whose suffix is neither .json nor .toml
- SESettingsSpecUnreadable: the key-managed-files section of app.yaml cannot be read or is not a list of specs

### <a id="k04"></a>K04: Tests of TomlSettingsFile: TOML merged key by key, order and comments kept

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/engine/managed/file/toml/toml/conftest.py`
- `tests/engine/managed/file/toml/toml/test_merge.py`
- `tests/engine/managed/file/toml/toml/test_upgrade.py`
- `tests/engine/managed/file/toml/toml/test_report.py`

**Done when:** `uv run pytest tests/engine/managed/file/toml -n 2` collects the tests, which fail only because `hscaffold.engine.managed.file.toml.toml` does not exist yet.

**Brief:**

Write the tests of `TomlSettingsFile`, the TOML handler of a key-managed file. They apply REQ-T07-11 criteria 2, 3, 4, 5 and 7 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md) and REQ-T13-03 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md).
- `conftest.py` holds a `.codex/config.toml` fixture with a team key, a team `[mcp_servers.team]` table, comments and a team key order, plus a harness part of `sandbox_mode`, `approval_policy` and `[mcp_servers.hscaffold]`.
- `TestTomlMerge`: the merged text keeps every team key in its order with its comments; harness tables are merged and arrays appended; a team value on a harness key gets the harness's value; `tomllib` reads the result back to the merged data; the same bytes on every platform (LF only).
- `TestTomlUpgrade`: `upgrade` twice writes once, and the second run returns False with no byte changed; `uninstall` and `remove_keys` keep the file while team keys remain and delete it when only harness keys were there; invalid TOML raises `SESettingsFileUnparsable` and writes nothing.
- `TestTomlReport`: `key_report` and `key_drift` name a changed harness key; `parse` gives a `SettingsPart`; `digest` and `managed_keys` equal the JSON handler's for the same data.

Interface (the tests and the code meet on it): src/hscaffold/engine/managed/file/toml/toml.py: class TomlSettingsFile(SettingsFile), SettingsFile from hscaffold.engine.managed.file.settings.settings.
- __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None), storing its own logger.
- The same public methods as SettingsFile with the same signatures: parse(path: str, text: str) -> SettingsPart, differences(current, harness) -> List[str], to_text(data: Dict[str, JsonValue]) -> str, digest(harness) -> str, managed_keys(harness) -> List[ManagedKey], changed_keys(current, keys) -> List[str], upgrade(path: Path, harness: Dict[str, JsonValue]) -> bool, uninstall(path: Path, harness: Dict[str, JsonValue]) -> bool, key_report(root: Path, path: str, harness) -> DriftReport, key_drift(root: Path, path: str, keys: Sequence[ManagedKey]) -> DriftReport, remove_keys(path: Path, keys: Sequence[ManagedKey]) -> bool.
- The file is TOML, read and written with tomlkit (new runtime dependency tomlkit, MIT): the team's keys keep their order, comments and formatting; a missing harness key is appended after the team's keys of its table; tables are merged key by key, arrays get the missing items appended, any other harness value replaces the team's.
- harness and current are plain data (tomllib-style dicts, as parse(...).data gives). to_text renders plain data as TOML ending with one line feed. Every written text reads back with tomllib to the merged data.
- digest and managed_keys hash the same canonical JSON as SettingsFile, so a part gives the same hashes in JSON and TOML.
- Text tomllib refuses raises SESettingsFileUnparsable("&lt;path> is not valid TOML.", action); read and write failures raise SESettingsFileUnreadable and SESettingsFileUnwritable; nothing is written on a refusal.
- A second upgrade with the same part returns False and writes nothing.

### <a id="k05"></a>K05: Tests of KeyManagedFile: the key-managed files catalogue and the JSON or TOML dispatch

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/engine/managed/file/key/key/test_catalog.py`
- `tests/engine/managed/file/key/key/test_dispatch.py`
- `tests/engine/managed/file/key/key/test_lifecycle.py`

**Done when:** `uv run pytest tests/engine/managed/file/key -n 2` collects the tests, which fail only because `hscaffold.engine.managed.file.key.key` and the app.yaml section do not exist yet.

**Brief:**

Write the tests of `KeyManagedFile`, the engine's one entry point to key-managed files. It reads the new `key-managed-files` section of app.yaml and hands each path to the JSON or TOML handler. The tests apply REQ-T07-11 criteria 1, 2, 4, 5 and 7 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), REQ-T13-09 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md), REQ-T07-02 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md) and BR-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md).
- `TestKeyManagedCatalog`: `specs()` lists exactly the eight files of the interface with their format, servers key and tool-list key. The union of `key_managed_paths(AiToolScope.PROJECT)` of the six adapters (Claude, Codex, Gemini, Antigravity, Cursor, OpenCode, from `hscaffold.extension.adapter.ai.<name>.<name>`) equals the paths of `specs()`. `spec()` returns None for a file managed whole.
- `TestKeyManagedDispatch`: `.toml` goes to `TomlSettingsFile`, `.json` to `SettingsFile`, and anything else raises `SESettingsFileUnsupported`; `part` strips a BOM; `keys` and `digest` are deterministic.
- `TestKeyManagedLifecycle`: for `.codex/config.toml` and `.mcp.json`, in `tmp_path`, `write` twice writes once and keeps the team's server and key; `drift` names a changed harness key only; `uninstall` keeps the file while team keys remain.

Interface (the tests and the code meet on it): src/hscaffold/engine/managed/file/key/key.py: class KeyManagedFile
- ClassVar SECTION: str = "key-managed-files"
- __init__(self, json_file: Optional[SettingsFile] = None, toml_file: Optional[TomlSettingsFile] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None); AppConfigFile from hscaffold.core.config.app.file, new instances by default.
Public sync methods:
- specs(self) -> List[SettingsSpec]: the section key-managed-files of app.yaml, in its order, read once. Raises SESettingsSpecUnreadable when the section is missing, unreadable or refused by SettingsSpec.
- spec(self, path: str) -> Optional[SettingsSpec]: the spec of a path, a backslash read as /, None for a file managed whole.
- handler(self, path: str) -> SettingsFile: the TomlSettingsFile for a .toml path, the SettingsFile for a .json path. Raises SESettingsFileUnsupported otherwise.
- part(self, path: str, content: bytes) -> SettingsPart: the harness's part of a render, decoded as UTF-8 with a BOM stripped, through handler(path).parse. Raises SESettingsFileUnparsable, SESettingsFileUnsupported.
- keys(self, part: SettingsPart) -> List[ManagedKey]
- digest(self, part: SettingsPart) -> str: the sha256: digest of the part, the manifest entry's hash.
- write(self, root: Path, part: SettingsPart) -> bool: merges the part into root / part.path (handler.upgrade); True when written.
- drift(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> DriftReport (handler.key_drift)
- uninstall(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> bool (handler.remove_keys)
Errors from hscaffold.engine.managed.exception: SESettingsFileUnsupported, SESettingsSpecUnreadable, SESettingsFileUnparsable, SESettingsFileUnreadable, SESettingsFileUnwritable.

The app.yaml section it reads (src/hscaffold/conf/app.yaml):
key-managed-files:
  - {path: .mcp.json, format: json, servers: mcpServers}
  - {path: .claude/settings.json, format: json}
  - {path: .codex/config.toml, format: toml, servers: mcp_servers, tool-list: enabled_tools}
  - {path: .gemini/settings.json, format: json, servers: mcpServers}
  - {path: .agents/mcp_config.json, format: json, servers: mcpServers}
  - {path: .cursor/mcp.json, format: json, servers: mcpServers}
  - {path: .grok/config.toml, format: toml, servers: mcp_servers}
  - {path: opencode.json, format: json, servers: mcp}

### <a id="k06"></a>K06: Tests of the extend override of a TOML target

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/engine/managed/override/override/test_toml.py`

**Done when:** `uv run pytest tests/engine/managed/override/override/test_toml.py -n 2` collects the tests, which fail only on the missing TOML support.

**Brief:**

Write `TestTomlOverride` for `OverrideFolder` on TOML targets. It applies REQ-T07-11 criterion 6 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md) and I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md).
- `target_format('.codex/config.toml')` is TOML, and the header of a `.toml` target is `# hscaffold-override: extend`.
- An extend override is merged key by key: tables merged, arrays appended, a scalar of the override winning. The generated text's comments and key order are kept, and the result reads back with `tomllib`.
- A replace override of a TOML target is checked to be TOML.
- Invalid TOML in the override or the target raises `SEOverrideInvalid`, and `merge_all` skips it with its cause.
- The same inputs give the same bytes.
Use the fixtures of the parent `conftest.py` and `helpers.py` in `tests/engine/managed/override/override/` where they fit. The file sits there because `override/override/merge/` already holds five files.

Interface (the tests and the code meet on it): src/hscaffold/engine/managed/override/override.py, class OverrideFolder (constructor and public signatures unchanged):
- new ClassVar TOML_SUFFIXES: FrozenSet[str] = frozenset({".toml"})
- target_format(self, path: str) -> OverrideFormat: OverrideFormat.TOML for a .toml suffix (JSON and YAML as before, TEXT otherwise)
- header(self, path: str) -> str: "# hscaffold-override: extend" for a .toml target (hash comment style; app.yaml comment-styles gains .toml: hash)
- merge_override(self, generated: str, override: Override) -> str: for an EXTEND override of a TOML target, merges key by key with tomlkit: tables merged, arrays appended (generated items then the override's), the override's value replacing any other value; the generated text's comments and key order are kept; the result ends with one line feed and reads back with tomllib. For a REPLACE or THREE_WAY override of a TOML target, the content is checked to be TOML and returned unchanged.
- Raises SEOverrideInvalid ("The override of &lt;path> is not valid TOML.") when either text is not TOML, or ("... must be a mapping to extend") as for JSON and YAML; merge_all records it under skipped with its cause.
OverrideFormat (hscaffold.model.engine.managed.override.enums) gains TOML = "toml".

### <a id="k07"></a>K07: Tests of the MCP server check, its review and its answers file

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `tests/engine/managed/generation/scan/mcp/mcp/conftest.py`
- `tests/engine/managed/generation/scan/mcp/mcp/test_check.py`
- `tests/engine/managed/generation/scan/mcp/mcp/test_servers.py`
- `tests/engine/managed/generation/scan/mcp/mcp/test_review.py`
- `tests/engine/managed/generation/scan/mcp/mcp/test_tool.py`
- `tests/engine/managed/generation/scan/mcp/answer/test_answer.py`
- `tests/engine/managed/generation/scan/mcp/exception/test_mcp_server_errors.py`

**Done when:** `uv run pytest tests/engine/managed/generation/scan/mcp -n 2` collects the tests, which fail only because the MCP check modules do not exist yet.

**Brief:**

Write the tests of `McpServerCheck` and `McpAnswerFile`. They apply REQ-T13-14 criteria 1 to 8 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md), REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), REQ-T08-06 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md), REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md) and UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md). The tests sit in the sub-folder `scan/mcp/` because `tests/engine/managed/generation/scan/` already holds five files.
- `test_check.py`: one fixture per finding, parametrised:
  - each package runner (`npx`, `uvx`, `pipx run`, `bunx`, `docker run`) unpinned, and pinned (`pkg@1.2.3`, `pkg==1.2.3`, `image@sha256:...`);
  - an `http` and an `https` address;
  - a literal token in `env`, in `headers` and in `args`, and a `${TOKEN}` reference that passes;
  - a scan-pattern match;
  - a server that fetches external content, whose `what` says its results reach agents as untrusted data.
  `what` never quotes a value.
- `test_servers.py`: the servers of one fixture file per key-managed file of each adapter (`.mcp.json`, `.codex/config.toml`, `.gemini/settings.json`, `.agents/mcp_config.json`, `.cursor/mcp.json`, `.grok/config.toml`, `opencode.json`, with OpenCode's command list and `environment`).
- `test_tool.py`: `enabled_tools` for Codex, and a lack for each other file.
- `test_review.py`: uses a real `TerminalConsole` with scripted input, as the existing scan tests do.
  - Every server's exact command or address is printed.
  - Each unanswered finding is asked, then a confirmation.
  - A recorded answer for an unchanged entry is not asked again, and a changed entry is asked anew.
  - A credential raises `SEMcpServerCredentialRefused` before anything is returned.
  - Without a terminal, a warning line is printed per finding and the file is left out.
  - `review_team` never changes a byte of the team's file.
- `test_answer.py`: read, save, round trip and `answered`.
- `test_mcp_server_errors.py`: the family's bases, causes and actions.

Interface (the tests and the code meet on it): src/hscaffold/engine/managed/generation/scan/mcp/mcp.py: class McpServerCheck(TerminalView[McpServer]), TerminalView from hscaffold.core.terminal.output.view.view.
- ClassVars: SECTION: str = "mcp-check"; ANSWER_FROM: str = "a terminal"; QUESTION: str = "Your answer"; CONFIRM: str = "Write these MCP servers?"; LABELS: Dict[McpAnswer, str] = {McpAnswer.ACCEPT: "Write the server as it is", McpAnswer.SKIP: "Leave the file out of this write"}
- __init__(self, console: Optional[TerminalConsole] = None, scan: Optional[SafetyScan] = None, key_files: Optional[KeyManagedFile] = None, answers: Optional[McpAnswerFile] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None); new instances by default.
Public sync methods:
- servers(self, path: str, text: str, owner: McpServerOwner) -> List[McpServer]: the entries under the servers key of key_files.spec(path), sorted by name; [] when the path has no spec or no servers key; the field names come from mcp-check.fields; a command given as a list (OpenCode) is split into command and args. Raises SEMcpServerFileUnparsable when the text is not parsable or an entry is not a mapping with a command or a url.
- check(self, server: McpServer) -> List[McpFinding], sorted by kind then subject:
  UNPINNED_PACKAGE, subject = the package, when the command (with its first argument for the two-word runners pipx run and docker run) is one of mcp-check.package-runners and the package argument has no exact version (name@1.2.3, name==1.2.3, @scope/name@1.2.3) or image digest (@sha256:...); latest, a range or no version is unpinned;
  REMOTE_HOST, subject = the host, for a url; NOT_HTTPS, subject = the host, when its scheme is not https;
  CREDENTIAL, subject = the env name, the header name or args[&lt;n>], for a literal value that a SECRET pattern of the SafetyScan matches, a value matching mcp-check.environment-reference passing;
  SCAN_PATTERN, subject = the pattern name, for each SafetyScan pattern matching server.shown;
  EXTERNAL_CONTENT, subject = the server name, when fetches_external, its what saying that the server's results reach agents as untrusted data.
  what never quotes a value.
- digest(self, server: McpServer) -> str: sha256: of the canonical JSON of the server's fields.
- tool_list(self, server: McpServer) -> McpToolList: key = the spec's tool_list and tools = server.enabled_tools when the file has a tool list (enabled_tools for .codex/config.toml); for a file without one and a server with enabled tools, key None and lack = a sentence saying that the tool has no per-server tool list, so every tool of the server is enabled; neither for a server without enabled tools.
- display(self, server: McpServer) -> None: prints server.shown exactly, then each finding's what and the tool list lack if any.
- review(self, root: Path, files: Sequence[Tuple[ManagedFile, bytes]]) -> List[Tuple[ManagedFile, bytes]]: for each file of the batch with servers: displays every server; raises SEMcpServerCredentialRefused on a CREDENTIAL finding, before returning anything; in a terminal, asks each finding with no answer recorded for the same server digest, kind and subject (ChoicePrompt over McpAnswer values), records the answers with McpAnswerFile, then asks CONFIRM (ConfirmPrompt, default No) and leaves out the files whose findings were answered SKIP or when the confirmation is No; without a terminal, prints one warning line per unanswered finding and leaves those files out. Returns the batch without the files left out.
- review_team(self, root: Path, paths: Sequence[str]) -> List[McpFinding]: checks the TEAM servers found on disk in those files, never writing them; in a terminal asks the unanswered findings and records the answers; without a terminal prints a warning line per unanswered finding. Returns every finding.

src/hscaffold/engine/managed/generation/scan/mcp/answer/answer.py: class McpAnswerFile
- ClassVars FOLDER_NAME: str = ".hscaffold"; FILE_NAME: str = "mcp-answers.json"
- __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None)
- location(self, root: Path) -> Path: root / .hscaffold / mcp-answers.json
- read(self, root: Path) -> List[McpAnswerRecord]: [] when absent. Raises SEMcpAnswerFileUnreadable when unreadable or invalid.
- save(self, root: Path, records: Sequence[McpAnswerRecord]) -> None: writes {"answers": [...]} sorted by path, server, kind, subject, indented by 2, ending with a line feed. Raises SEMcpAnswerFileUnwritable.
- answered(self, records: Sequence[McpAnswerRecord], digest: str, finding: McpFinding) -> Optional[McpAnswer]: the answer recorded for that server digest, path, kind and subject, None otherwise.

src/hscaffold/engine/managed/generation/scan/mcp/exception/mcp_server_errors.py, re-exported sorted by hscaffold.engine.managed.generation.scan.mcp.exception: SEMcpServerError(SEError of hscaffold.core.exception) first, then SEMcpAnswerFileUnreadable, SEMcpAnswerFileUnwritable, SEMcpServerCredentialRefused, SEMcpServerFileUnparsable, each built with (cause, action) like SEScanPatternFileUnparsable.

The app.yaml section it reads (src/hscaffold/conf/app.yaml):
mcp-check:
  package-runners: [npx, uvx, pipx run, bunx, docker run]
  environment-reference: '^(\$\{[A-Za-z_][A-Za-z0-9_]*\}|\$[A-Za-z_][A-Za-z0-9_]*|\{env:[A-Za-z_][A-Za-z0-9_]*\})$'
  fields:
    command: [command]
    args: [args]
    env: [env, environment]
    url: [url, httpUrl, serverUrl]
    headers: [headers, http_headers]
    enabled-tools: [enabled_tools]

### <a id="k08"></a>K08: Tests of the key-managed paths of Codex, Cursor and Grok Build, and Antigravity CLI

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/ai/codex/test_scopes.py`
- `tests/extension/adapter/ai/cursor/test_scopes.py`
- `tests/extension/adapter/ai/antigravity/test_scopes.py`
- `tests/extension/adapter/ai/antigravity/surface/test_surfaces.py`
- `tests/extension/adapter/ai/codex/surface/test_surfaces.py`
- `tests/extension/adapter/ai/cursor/surface/test_surfaces.py`

**Done when:** `uv run pytest tests/extension/adapter/ai/codex/test_scopes.py tests/extension/adapter/ai/cursor/test_scopes.py tests/extension/adapter/ai/antigravity/test_scopes.py -n 2` fails only on the new key-managed path assertions.

**Brief:**

Extend the existing scope tests of the three adapters so that their key-managed paths hold their MCP and settings files, as REQ-T07-11 criterion 1 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md) and REQ-T13-09's MCP row (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md) state, with the interface of docs/technical/interfaces/ai-tool.md. Replace any assertion that the list is empty.
- Codex: `['.codex/config.toml']` at project scope.
- Cursor: `['.cursor/mcp.json', '.grok/config.toml']`.
- Antigravity: `['.agents/mcp_config.json']` at project scope, and `[]` at global scope.
- Each path is among the adapter's `files` of its scope.
The three folders hold five files already, so only the existing `test_scopes.py` files change.

Interface (the tests and the code meet on it): AiToolAdapter.key_managed_paths(self, scope: AiToolScope) -> List[str] (src/hscaffold/extension/adapter/ai/tool.py), signature unchanged, the paths of KEY_MANAGED_PATHS at the scope (JSON or TOML files merged key by key), raising SEAdapterScopeUnsupported for an undeclared scope.
- CodexAdapter (src/hscaffold/extension/adapter/ai/codex/codex.py): KEY_MANAGED_PATHS = {AiToolScope.PROJECT: (".codex/config.toml",)}
- CursorAdapter (src/hscaffold/extension/adapter/ai/cursor/cursor.py): KEY_MANAGED_PATHS = {AiToolScope.PROJECT: (".cursor/mcp.json", ".grok/config.toml")}
- AntigravityAdapter (src/hscaffold/extension/adapter/ai/antigravity/antigravity.py): KEY_MANAGED_PATHS = {AiToolScope.PROJECT: (".agents/mcp_config.json",)}; the global scope lists none.

### <a id="k09"></a>K09: Tests of Generation writing key-managed files key by key and reviewing MCP servers

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K23](#k23), [K33](#k33) |

**Files** (only this task may change them in its wave):

- `tests/engine/managed/generation/test_key.py`
- `tests/engine/managed/generation/test_mcp.py`

**Done when:** `uv run pytest tests/engine/managed/generation/test_key.py tests/engine/managed/generation/test_mcp.py -n 2` collects the tests, which fail only on the missing parameters and behaviour.

**Brief:**

Write `TestGenerationKeyManaged` and `TestGenerationMcpReview` for `Generation.generate`, the one writer that install, adoption (UC-F2-07, docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md) and upgrade (UC-F3-01, docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md) use. The tests apply REQ-T07-11 criteria 2, 4 and 8 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), REQ-T13-14 criteria 3, 5 and 8 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- Key-managed files: a `.codex/config.toml` on disk with a team table and key is merged, not replaced. Its manifest entry has `keys` and the part's digest. A second run changes no file and not the manifest. A file managed whole before keeps every byte the harness did not write. A file not key-managed is written whole as before.
- MCP review: a credential in a harness server raises `SEMcpServerCredentialRefused` with nothing written and no manifest. An unanswered finding without a terminal leaves the file out of the write and of the manifest. Pass a real `McpServerCheck` built on a non-interactive `TerminalConsole`, as the existing `test_scan.py` does for `SafetyScan`.

Interface (the tests and the code meet on it): src/hscaffold/engine/managed/generation/generation.py, class Generation:
- __init__(self, scope_root: Path, scope: AiToolScope, engine_version: str, scan: Optional[SafetyScan] = None, key_files: Optional[KeyManagedFile] = None, mcp_check: Optional[McpServerCheck] = None, logger: Optional[Logger] = None); new KeyManagedFile() and McpServerCheck() by default.
- generate(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest, signature unchanged:
  - a file whose path key_files.spec gives is merged key by key with the file on disk (key_files.write(scope_root, key_files.part(path, content))) instead of written whole; its ManifestEntry has keys = key_files.keys(part) and hash = key_files.digest(part);
  - every other file is written whole, its entry with keys = [] as today;
  - the batch goes through scan.review then mcp_check.review(scope_root, batch) before anything is written, and the files they leave out are neither written nor in the manifest;
  - SEMcpServerCredentialRefused (hscaffold.engine.managed.generation.scan.mcp.exception) propagates with nothing written;
  - an unparsable key-managed file raises its SESettingsFileError subclass (hscaffold.engine.managed.exception) before anything is written;
  - a second run with the same batch changes no file and not the manifest.

### <a id="k10"></a>K10: Tests of DriftCheck on key-managed files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K24](#k24), [K33](#k33) |

**Files** (only this task may change them in its wave):

- `tests/engine/managed/drift/test_key.py`

**Done when:** `uv run pytest tests/engine/managed/drift/test_key.py -n 2` collects the tests, which fail only on the missing keys support.

**Brief:**

Write `TestDriftCheckKeys` for `DriftCheck` with manifest keys. It applies REQ-T07-11 criteria 4 and 5 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), UC-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md) and REQ-T07-02 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md).
- A key-managed `.codex/config.toml` and `.mcp.json` with team keys added report no finding.
- A team value set on a harness key (`sandbox_mode`, a deny entry) is one DRIFTED finding naming the key.
- A removed file is MISSING.
- A file without keys is still checked by its whole hash.
Build the keys with the real `KeyManagedFile`. Read `src/hscaffold/engine/managed/drift/drift.py` and the folder's `conftest.py` for the existing constructor.

Interface (the tests and the code meet on it): src/hscaffold/engine/managed/drift/drift.py, class DriftCheck: its existing constructor parameters stay in place (root, then the mapping of path to expected hash, then the others), with two new optional parameters inserted just before logger: keys: Optional[Mapping[str, Sequence[ManagedKey]]] = None (the manifest keys of each key-managed path) and key_files: Optional[KeyManagedFile] = None (a new one by default).
- check(self) -> DriftReport, signature unchanged: a path with a non-empty keys entry is checked by key_files.drift(root, path, keys) (one DRIFTED finding per changed harness key, detail = the key; MISSING; UNREADABLE) and never by its whole-file hash; every other path as today.

### <a id="k11"></a>K11: Tests of the upgrade of key-managed files and its key-by-key switch in the preview

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K25](#k25), [K33](#k33) |

**Files** (only this task may change them in its wave):

- `tests/module/lifecycle/upgrade/upgrade/key/test_key.py`
- `tests/module/lifecycle/upgrade/preview/test_key.py`

**Done when:** `uv run pytest tests/module/lifecycle/upgrade/upgrade/key tests/module/lifecycle/upgrade/preview/test_key.py -n 2` collects the tests, which fail only on the missing behaviour.

**Brief:**

Write the end-to-end tests of `hscaffold upgrade` on key-managed files. They apply REQ-T07-11 criteria 2, 5 and 8 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), BR-F3-07 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md) and the screen S-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md).
- `TestUpgradeKeyManaged`, in `upgrade/upgrade/key/` because the folder holds five files: uses the parent `conftest.py` and `helpers.py`, on a project whose `.codex/config.toml` holds a team `[mcp_servers.team]` table, a team key and a comment.
  - Upgrade twice: both team entries stay with their values and their comment, the harness's keys are written once, and the second run changes nothing.
  - A team value on `sandbox_mode` gets the harness's value back.
  - A project whose manifest entry for the file has no keys (managed whole) is shown the switch to key by key, and no byte the harness did not write changes.
- `TestUpgradePreviewKeySwitch`: `display_key_switch` prints one line per path and nothing for an empty list.

Interface (the tests and the code meet on it): src/hscaffold/module/lifecycle/upgrade/preview/preview.py, class UpgradePreview: new public sync method display_key_switch(self, paths: Sequence[str]) -> None, which prints, for each path in order, one line saying the file is merged key by key from now on and that the team's keys are kept, and prints nothing for an empty sequence.
src/hscaffold/module/lifecycle/upgrade/upgrade.py, class Upgrade: public methods unchanged (upgrade() -> ExitCode, merges, save_missing_bases); the constructor gains key_files: Optional[KeyManagedFile] = None just before logger (a new one by default). For each scope, before the confirmation, the preview shows display_key_switch for the manifest entries with no keys whose path key_files.spec gives; the preview of a key-managed file compares the file on disk with its merged text, never with the bare render; the write goes through Generation, which merges key-managed files key by key.

### <a id="k12"></a>K12: Tests of the uninstall of key-managed files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K26](#k26), [K33](#k33) |

**Files** (only this task may change them in its wave):

- `tests/module/lifecycle/uninstall/key/test_key.py`

**Done when:** `uv run pytest tests/module/lifecycle/uninstall/key -n 2` collects the tests, which fail only on the missing behaviour.

**Brief:**

Write `TestUninstallKeyManaged` in `uninstall/key/`, because `tests/module/lifecycle/uninstall/` holds five files. Use the parent `conftest.py` and `helpers.py`. It applies REQ-T07-11 criterion 7 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), BR-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md) and UC-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md).
- A `.codex/config.toml` and a `.mcp.json` whose manifest entries have keys and that hold team keys keep the file with only the team's keys.
- A key-managed file holding only harness keys is removed.
- A harness key the team changed is shown as drifted and kept unless confirmed.
- A file without keys is removed whole as before.

Interface (the tests and the code meet on it): src/hscaffold/module/lifecycle/uninstall/uninstall.py, class Uninstall: uninstall(self) -> ExitCode unchanged; the constructor gains key_files: Optional[KeyManagedFile] = None just before logger (a new one by default). For a manifest entry with keys, the drift preview checks it through DriftCheck(..., keys=..., key_files=...), and the removal calls key_files.uninstall(root, entry.path, entry.keys) instead of unlinking the file, which is kept while team keys remain; the entry leaves the manifest either way. A changed harness key is drifted: it is kept unless the person confirms, as for a drifted file. Entries without keys are removed whole as today.

### <a id="k13"></a>K13: Tests of doctor checking the team's MCP servers and the key-managed drift

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K27](#k27) |

**Files** (only this task may change them in its wave):

- `tests/module/lifecycle/doctor/mcp/test_mcp.py`

**Done when:** `uv run pytest tests/module/lifecycle/doctor/mcp -n 2` collects the tests, which fail only on the missing behaviour.

**Brief:**

Write `TestDoctorMcp` in `doctor/mcp/`, because `tests/module/lifecycle/doctor/` holds five files. Use the parent `conftest.py` and `helpers.py`. It applies REQ-T13-14 criterion 7 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md), REQ-T07-11 criterion 4 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), UC-F3-05 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md) and the screen S-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md).
- A project whose `.mcp.json` holds a team server started by an unpinned `npx` and an `http` address: each finding is listed in the report with the server's name, without a terminal (CI).
- The team's file is byte for byte unchanged.
- A team value on a harness key of a key-managed file is reported as drifted, naming the key.
- A project with no MCP finding reports none.

Interface (the tests and the code meet on it): src/hscaffold/module/lifecycle/doctor/doctor.py, class Doctor: public methods unchanged (display(diagnostic) and its run method); the constructor gains mcp_check: Optional[McpServerCheck] = None just before logger (a new one by default). For each installed scope, the drift checks pass the manifest keys to DriftCheck (keys = {entry.path: entry.keys for entries with keys}), and the diagnostic adds one warning DoctorCheck per McpFinding that mcp_check.review_team(root, &lt;the key-managed paths of the manifest>) returns, in the section of the drift checks, its detail the finding's what with the server's name and its fix naming the pin, the https address or the environment reference to use; doctor never writes the team's files.

### <a id="k14"></a>K14: MCP models: McpServer, McpFinding, McpAnswerRecord, McpToolList and their enums

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K29](#k29), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/managed/safety/mcp/__init__.py`
- `src/hscaffold/model/engine/managed/safety/mcp/enums.py`
- `src/hscaffold/model/engine/managed/safety/mcp/server/__init__.py`
- `src/hscaffold/model/engine/managed/safety/mcp/server/server.py`
- `src/hscaffold/model/engine/managed/safety/mcp/server/exception/__init__.py`
- `src/hscaffold/model/engine/managed/safety/mcp/server/exception/mcp_server_exceptions.py`
- `src/hscaffold/model/engine/managed/safety/mcp/finding/__init__.py`
- `src/hscaffold/model/engine/managed/safety/mcp/finding/finding.py`
- `src/hscaffold/model/engine/managed/safety/mcp/finding/exception/__init__.py`
- `src/hscaffold/model/engine/managed/safety/mcp/finding/exception/mcp_finding_exceptions.py`
- `src/hscaffold/model/engine/managed/safety/mcp/answer/__init__.py`
- `src/hscaffold/model/engine/managed/safety/mcp/answer/answer.py`
- `src/hscaffold/model/engine/managed/safety/mcp/answer/exception/__init__.py`
- `src/hscaffold/model/engine/managed/safety/mcp/answer/exception/mcp_answer_record_exceptions.py`
- `src/hscaffold/model/engine/managed/safety/mcp/tool/__init__.py`
- `src/hscaffold/model/engine/managed/safety/mcp/tool/tool.py`
- `src/hscaffold/model/engine/managed/safety/mcp/tool/exception/__init__.py`
- `src/hscaffold/model/engine/managed/safety/mcp/tool/exception/mcp_tool_list_exceptions.py`

**Done when:** `uv run pytest tests/model/engine/managed/safety/mcp -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/model/engine/managed/safety/mcp` and `uv run mypy src/hscaffold/model/engine/managed/safety/mcp` pass.

**Brief:**

Create the MCP models K01's tests describe, following AGENT.md's Models, Pydantic models and Exceptions sections and the shape of `src/hscaffold/model/engine/managed/safety/scan/finding/`. They apply REQ-T13-14 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md), REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). Models import only `hscaffold.model` and `hscaffold.core.exception`, and never log. Messages follow the exception-and-log-messages skill: `Invalid <field>: {value!r}.` then `Must be ...`, with `# noqa: E501` on the first line.

Interface (the tests and the code meet on it): Models: pydantic BaseModel with model_config = ConfigDict(extra="forbid", frozen=True); every field has Field(description=...) and a @field_validator named validate_&lt;field>, mode="before", raising its own exception; None becomes the default of a field that has one; strings are stripped and an empty one is refused; bool is refused where a list or a mapping is expected and a non-bool is refused for a bool. Model exceptions subclass SEInvalidModelException of hscaffold.core.exception, live in &lt;entity>/exception/&lt;model>_exceptions.py with the base SEInvalid&lt;Model>Exception first, then one SE&lt;Model>Invalid&lt;Field> per field (Field in CamelCase), and are re-exported sorted by &lt;entity>/exception/__init__.py.

src/hscaffold/model/engine/managed/safety/mcp/enums.py (each @unique StrEnum, sorted by name):
- McpAnswer: ACCEPT = "accept", SKIP = "skip"
- McpFindingKind: CREDENTIAL = "credential", EXTERNAL_CONTENT = "external-content", NOT_HTTPS = "not-https", REMOTE_HOST = "remote-host", SCAN_PATTERN = "scan-pattern", UNPINNED_PACKAGE = "unpinned-package"
- McpServerOwner: HARNESS = "harness", PACK = "pack", TEAM = "team"

src/hscaffold/model/engine/managed/safety/mcp/server/server.py: class McpServer(BaseModel)
- name: str (required); path: str (required, the file holding the entry, relative with /, a backslash read as /); owner: McpServerOwner = McpServerOwner.HARNESS; command: Optional[str] = None; args: List[str] = []; env: Dict[str, str] = {}; url: Optional[str] = None; headers: Dict[str, str] = {}; enabled_tools: List[str] = []; fetches_external: bool = False
- @model_validator(mode="after") validate_target: exactly one of command and url is set, else SEMcpServerNoTarget
- @property shown -> str: " ".join([command, *args]) for a command, the url otherwise
- exceptions (server/exception/mcp_server_exceptions.py): SEInvalidMcpServerException, SEMcpServerInvalidArgs, SEMcpServerInvalidCommand, SEMcpServerInvalidEnabledTools, SEMcpServerInvalidEnv, SEMcpServerInvalidFetchesExternal, SEMcpServerInvalidHeaders, SEMcpServerInvalidName, SEMcpServerInvalidOwner, SEMcpServerInvalidPath, SEMcpServerInvalidUrl, SEMcpServerNoTarget

src/hscaffold/model/engine/managed/safety/mcp/finding/finding.py: class McpFinding(BaseModel)
- server: str; path: str; kind: McpFindingKind; subject: str (the package, host, env or header name, args[&lt;n>], pattern name or server name); what: str (a sentence that never quotes a value), all required
- @property refused -> bool: kind == McpFindingKind.CREDENTIAL
- exceptions (finding/exception/mcp_finding_exceptions.py): SEInvalidMcpFindingException, SEMcpFindingInvalidKind, SEMcpFindingInvalidPath, SEMcpFindingInvalidServer, SEMcpFindingInvalidSubject, SEMcpFindingInvalidWhat

src/hscaffold/model/engine/managed/safety/mcp/answer/answer.py: class McpAnswerRecord(BaseModel)
- server: str; path: str; digest: str (fully matches ^sha256:[0-9a-f]{64}$, ClassVar DIGEST_PATTERN); kind: McpFindingKind; subject: str; answer: McpAnswer, all required
- exceptions (answer/exception/mcp_answer_record_exceptions.py): SEInvalidMcpAnswerRecordException, SEMcpAnswerRecordInvalidAnswer, SEMcpAnswerRecordInvalidDigest, SEMcpAnswerRecordInvalidKind, SEMcpAnswerRecordInvalidPath, SEMcpAnswerRecordInvalidServer, SEMcpAnswerRecordInvalidSubject

src/hscaffold/model/engine/managed/safety/mcp/tool/tool.py: class McpToolList(BaseModel)
- server: str (required); key: Optional[str] = None (the tool's per-server list key, enabled_tools for Codex); tools: List[str] = []; lack: Optional[str] = None (the reported lack sentence)
- exceptions (tool/exception/mcp_tool_list_exceptions.py): SEInvalidMcpToolListException, SEMcpToolListInvalidKey, SEMcpToolListInvalidLack, SEMcpToolListInvalidServer, SEMcpToolListInvalidTools

### <a id="k15"></a>K15: Settings, manifest-key and override-format models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K17](#k17), [K29](#k29), [K20](#k20), [K33](#k33) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/managed/settings/__init__.py`
- `src/hscaffold/model/engine/managed/settings/enums.py`
- `src/hscaffold/model/engine/managed/settings/part/__init__.py`
- `src/hscaffold/model/engine/managed/settings/part/part.py`
- `src/hscaffold/model/engine/managed/settings/part/exception/__init__.py`
- `src/hscaffold/model/engine/managed/settings/part/exception/settings_part_exceptions.py`
- `src/hscaffold/model/engine/managed/settings/spec/__init__.py`
- `src/hscaffold/model/engine/managed/settings/spec/spec.py`
- `src/hscaffold/model/engine/managed/settings/spec/exception/__init__.py`
- `src/hscaffold/model/engine/managed/settings/spec/exception/settings_spec_exceptions.py`
- `src/hscaffold/model/engine/managed/manifest/key/__init__.py`
- `src/hscaffold/model/engine/managed/manifest/key/key.py`
- `src/hscaffold/model/engine/managed/manifest/key/exception/__init__.py`
- `src/hscaffold/model/engine/managed/manifest/key/exception/managed_key_exceptions.py`
- `src/hscaffold/model/engine/managed/manifest/entry/entry.py`
- `src/hscaffold/model/engine/managed/manifest/entry/exception/__init__.py`
- `src/hscaffold/model/engine/managed/manifest/entry/exception/manifest_entry_exceptions.py`
- `src/hscaffold/model/engine/managed/override/enums.py`

**Done when:** `uv run pytest tests/model/engine/managed -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/model/engine/managed` passes.

**Brief:**

Create `SettingsFormat`, `SettingsPart`, `SettingsSpec` and `ManagedKey`. Add `keys` to `ManifestEntry` and `TOML` to `OverrideFormat`, as K02's tests describe, following AGENT.md's Models, Pydantic models and Exceptions sections. They apply REQ-T07-11 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), REQ-T07-02 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md), I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): an existing manifest without `keys` still reads. Check that every existing `match` on `OverrideFormat` in `src/` still type-checks (`OverrideFolder` gains its TOML branch in K20, so leave `override.py` to it).

Interface (the tests and the code meet on it): Models: pydantic BaseModel with model_config = ConfigDict(extra="forbid", frozen=True); every field has Field(description=...) and a @field_validator named validate_&lt;field>, mode="before", raising its own exception; None becomes the default of a field that has one; strings are stripped and an empty one is refused. Model exceptions subclass SEInvalidModelException of hscaffold.core.exception, live in &lt;entity>/exception/&lt;model>_exceptions.py with the base first, and are re-exported sorted by &lt;entity>/exception/__init__.py.

src/hscaffold/model/engine/managed/settings/enums.py: @unique class SettingsFormat(StrEnum): JSON = "json", TOML = "toml"

src/hscaffold/model/engine/managed/settings/part/part.py: class SettingsPart(BaseModel)
- path: str (required, relative with /, a backslash read as /); data: Dict[str, JsonValue] = {} (a mapping with string keys)
- exceptions (part/exception/settings_part_exceptions.py): SEInvalidSettingsPartException, SESettingsPartInvalidData, SESettingsPartInvalidPath

src/hscaffold/model/engine/managed/settings/spec/spec.py: class SettingsSpec(BaseModel), model_config also populate_by_name=True
- path: str (required); format: SettingsFormat (required); servers: Optional[str] = None (the key holding the MCP servers); tool_list: Optional[str] = Field(default=None, alias="tool-list") (the per-server tool list key)
- exceptions (spec/exception/settings_spec_exceptions.py): SEInvalidSettingsSpecException, SESettingsSpecInvalidFormat, SESettingsSpecInvalidPath, SESettingsSpecInvalidServers, SESettingsSpecInvalidToolList

src/hscaffold/model/engine/managed/manifest/key/key.py: class ManagedKey(BaseModel)
- key: str (required, the dotted key, a list item written &lt;path>[&lt;canonical JSON of the item>]); hash: str (required, fully matches ClassVar HASH_PATTERN = r"^sha256:[0-9a-f]{64}$")
- exceptions (key/exception/managed_key_exceptions.py): SEInvalidManagedKeyException, SEManagedKeyInvalidHash, SEManagedKeyInvalidKey

src/hscaffold/model/engine/managed/manifest/entry/entry.py: ManifestEntry(ManagedFile) gains keys: List[ManagedKey] = [] (empty for a file managed whole; None becomes []), validated by validate_keys raising SEManifestEntryInvalidKeys, added to manifest_entry_exceptions.py and re-exported.

src/hscaffold/model/engine/managed/override/enums.py: OverrideFormat gains TOML = "toml" (members sorted: JSON, TEXT, TOML, YAML).

### <a id="k16"></a>K16: The key-managed-files and mcp-check sections of app.yaml, and the TOML comment style

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05), [K07](#k07) | [K19](#k19), [K21](#k21), [K32](#k32), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/app.yaml`

**Done when:** `python3 -c "import yaml; d=yaml.safe_load(open('src/hscaffold/conf/app.yaml', encoding='utf-8')); assert len(d['key-managed-files'])==8 and 'mcp-check' in d and d['comment-styles']['.toml']=='hash'"` passes, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

~~~~text
Add the data the key-by-key merge and the MCP check read to `src/hscaffold/conf/app.yaml`, one section per catalogue (AGENT.md, Data names, D38): `key-managed-files` and `mcp-check` exactly as below, each with a one-line comment naming the class that reads it, as the other sections have. Also add `.toml: hash` to `comment-styles`, in sorted order. The sections apply REQ-T07-11 criterion 1 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), REQ-T13-09's MCP row (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md) and REQ-T13-14 criteria 1 to 3 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md).

```yaml
# The files merged key by key with the team's keys, each with the key of its MCP servers (KeyManagedFile).
key-managed-files:
  - {path: .mcp.json, format: json, servers: mcpServers}
  - {path: .claude/settings.json, format: json}
  - {path: .codex/config.toml, format: toml, servers: mcp_servers, tool-list: enabled_tools}
  - {path: .gemini/settings.json, format: json, servers: mcpServers}
  - {path: .agents/mcp_config.json, format: json, servers: mcpServers}
  - {path: .cursor/mcp.json, format: json, servers: mcpServers}
  - {path: .grok/config.toml, format: toml, servers: mcp_servers}
  - {path: opencode.json, format: json, servers: mcp}

# The package runners, field names and environment references of an MCP server entry (McpServerCheck).
mcp-check:
  package-runners: [npx, uvx, pipx run, bunx, docker run]
  environment-reference: '^(\$\{[A-Za-z_][A-Za-z0-9_]*\}|\$[A-Za-z_][A-Za-z0-9_]*|\{env:[A-Za-z_][A-Za-z0-9_]*\})$'
  fields:
    command: [command]
    args: [args]
    env: [env, environment]
    url: [url, httpUrl, serverUrl]
    headers: [headers, http_headers]
    enabled-tools: [enabled_tools]
```
Change no other section.
~~~~

### <a id="k22"></a>K22: Key-managed paths of Codex, Cursor and Grok Build, and Antigravity CLI

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K08](#k08) | [K30](#k30), [K23](#k23), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/codex/codex.py`
- `src/hscaffold/extension/adapter/ai/cursor/cursor.py`
- `src/hscaffold/extension/adapter/ai/antigravity/antigravity.py`
- `src/hscaffold/extension/adapter/ai/tool.py`

**Done when:** `uv run pytest tests/extension/adapter/ai/codex tests/extension/adapter/ai/cursor tests/extension/adapter/ai/antigravity -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run mypy src/hscaffold/extension/adapter/ai` passes.

**Brief:**

Declare `KEY_MANAGED_PATHS` in the three adapters, as REQ-T07-11 criterion 1 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md) and REQ-T13-09's MCP row (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md) state, with the interface of docs/technical/interfaces/ai-tool.md.
- Add the class variable and its `Attributes:` line to each adapter.
- Fix the `Notes:` that say Codex's `config.toml` is wholly managed and that Antigravity has no key-managed file (its user settings stay never a target).
- In `tool.py`, change only the docstrings of `KEY_MANAGED_PATHS` and `key_managed_paths` to say JSON or TOML files.
An adapter writes no file (its Notes).

Interface (the tests and the code meet on it): AiToolAdapter.key_managed_paths(self, scope: AiToolScope) -> List[str] (src/hscaffold/extension/adapter/ai/tool.py), signature unchanged, the paths of KEY_MANAGED_PATHS at the scope (JSON or TOML files merged key by key), raising SEAdapterScopeUnsupported for an undeclared scope.
- CodexAdapter (src/hscaffold/extension/adapter/ai/codex/codex.py): KEY_MANAGED_PATHS = {AiToolScope.PROJECT: (".codex/config.toml",)}
- CursorAdapter (src/hscaffold/extension/adapter/ai/cursor/cursor.py): KEY_MANAGED_PATHS = {AiToolScope.PROJECT: (".cursor/mcp.json", ".grok/config.toml")}
- AntigravityAdapter (src/hscaffold/extension/adapter/ai/antigravity/antigravity.py): KEY_MANAGED_PATHS = {AiToolScope.PROJECT: (".agents/mcp_config.json",)}; the global scope lists none.

### <a id="k17"></a>K17: SettingsFile: key hashes, key drift and key removal

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K15](#k15) | [K18](#k18), [K28](#k28) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/managed/file/settings/settings.py`
- `src/hscaffold/engine/managed/exception/settings_file_errors.py`
- `src/hscaffold/engine/managed/exception/__init__.py`

**Done when:** `uv run pytest tests/engine/managed/file/settings tests/engine/managed/exception -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/engine/managed` and `uv run mypy src/hscaffold/engine/managed/file/settings` pass.

**Brief:**

Extend the JSON `SettingsFile` with the methods of the interface. Split its parsing into the protected hooks the TOML subclass overrides, and add the two errors. This applies REQ-T07-11 criteria 4, 5 and 7 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), REQ-T13-03 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md), REQ-T07-02 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md) and BR-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md).
- Keep every existing behaviour and test green.
- Never log a settings value, only paths, key names and counts.
- Follow AGENT.md's banners, docstrings, logging and messages rules.

Interface (the tests and the code meet on it): src/hscaffold/engine/managed/file/settings/settings.py, class SettingsFile: constructor and existing public methods unchanged (differences, to_text, digest, upgrade, uninstall, key_report). New public sync methods, placed after the existing ones under the public banner:
- parse(self, path: str, text: str) -> SettingsPart: the harness's part of a rendered file (BOM stripped); SettingsPart(path=path, data=&lt;the JSON object>). Raises SESettingsFileUnparsable when the text is not JSON or not a JSON object.
- managed_keys(self, harness: Dict[str, JsonValue]) -> List[ManagedKey]: one ManagedKey per leaf, sorted by key. A nested mapping gives dotted keys (a.b.c), a list gives one key per item written &lt;path>[&lt;canonical JSON of the item>] (as differences names them), any other value gives &lt;path>. hash = self.text_file.digest of the UTF-8 canonical JSON of the value (json.dumps sort_keys=True, separators=(",", ":"), ensure_ascii=False); a list item's hash is that of the item.
- changed_keys(self, current: Dict[str, JsonValue], keys: Sequence[ManagedKey]) -> List[str]: the sorted keys that current lacks or holds with another hash.
- key_drift(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> DriftReport: a MISSING finding for an absent file, an UNREADABLE finding (detail = the error's cause) for an unreadable or unparsable one, one DRIFTED finding per changed key (detail = the key), no finding otherwise. Never writes.
- remove_keys(self, path: Path, keys: Sequence[ManagedKey]) -> bool: removes each key whose current value still has its hash (a list item removed from its list), drops the mappings left empty, deletes the file when nothing is left, keeps every other key and every changed harness key; True when the disk changed, False for an absent file. Raises SESettingsFileUnreadable, SESettingsFileUnparsable, SESettingsFileUnwritable.
Protected hooks a format subclass overrides: _parse_text(self, path: Path, text: str) -> Dict[str, JsonValue] (raises SESettingsFileUnparsable), _load, _merge_dicts, _remove_dicts, and the public to_text.
Imports: SettingsPart from hscaffold.model.engine.managed.settings.part.part, ManagedKey from hscaffold.model.engine.managed.manifest.key.key.

src/hscaffold/engine/managed/exception/settings_file_errors.py gains, after the existing ones and as subclasses of SESettingsFileError built with (cause, action), re-exported sorted by hscaffold.engine.managed.exception:
- SESettingsFileUnsupported: a key-managed path whose suffix is neither .json nor .toml
- SESettingsSpecUnreadable: the key-managed-files section of app.yaml cannot be read or is not a list of specs

### <a id="k29"></a>K29: READMEs of model/engine/managed and model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K14](#k14), [K15](#k15) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/managed/README.md`
- `src/hscaffold/model/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/engine/managed` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model` print nothing.

**Brief:**

Update the README of `src/hscaffold/model/engine/managed/` with the readme skill's shape.
- Cover the new models: `McpServer`, `McpFinding`, `McpAnswerRecord`, `McpToolList` and their enums in `safety/mcp/`; `SettingsFormat`, `SettingsPart` and `SettingsSpec` in `settings/`; `ManagedKey` and `ManifestEntry.keys` in `manifest/`; `OverrideFormat.TOML`.
- Update its tables, its folder tree, its Mermaid diagram and its prose.
- Update `src/hscaffold/model/README.md` where it lists these folders.
The pages applied are REQ-T07-11 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), REQ-T13-14 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md) and REQ-T07-02 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md). Draw no graph (TKT-29).

### <a id="k30"></a>K30: READMEs of the Codex, Cursor and Antigravity adapters, and the AI tool interface page

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K22](#k22) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/codex/README.md`
- `src/hscaffold/extension/adapter/ai/cursor/README.md`
- `src/hscaffold/extension/adapter/ai/antigravity/README.md`
- `src/hscaffold/extension/adapter/ai/README.md`
- `src/hscaffold/extension/adapter/README.md`
- `src/hscaffold/extension/README.md`
- `docs/technical/interfaces/ai-tool.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder <folder>` prints nothing for each of src/hscaffold/extension/adapter/ai/codex, src/hscaffold/extension/adapter/ai/cursor, src/hscaffold/extension/adapter/ai/antigravity, src/hscaffold/extension/adapter/ai, src/hscaffold/extension/adapter and src/hscaffold/extension.

**Brief:**

Update the three adapters' READMEs. Codex's no longer says `config.toml` is wholly managed: it is key-managed. Cursor lists `.cursor/mcp.json` and `.grok/config.toml`. Antigravity lists `.agents/mcp_config.json`. Then update the AI adapters README (`key_managed_paths` returns JSON or TOML files), the adapter and extension READMEs where they mention it, and the `key_managed_paths` row of docs/technical/interfaces/ai-tool.md. This applies REQ-T07-11 criterion 1 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md) and REQ-T13-09 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md). Follow the readme skill's shape and draw no graph (TKT-29).

### <a id="k18"></a>K18: TomlSettingsFile with tomlkit, and the tomlkit dependency

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K17](#k17) | [K19](#k19), [K20](#k20), [K32](#k32), [K28](#k28) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/managed/file/toml/__init__.py`
- `src/hscaffold/engine/managed/file/toml/toml.py`
- `pyproject.toml`
- `uv.lock`
- `tests/contract/language/pack/test_failures.py`

**Done when:** `uv run pytest tests/engine/managed/file -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/engine/managed/file` and `uv run mypy src/hscaffold/engine/managed/file` pass; `uv lock --check` passes.

**Brief:**

Create `TomlSettingsFile`, the TOML handler of a key-managed file, as a subclass of `SettingsFile`. It overrides only the protected hooks (`_load`, `_parse_text`, `_merge_dicts`, `_remove_dicts`) and `to_text`/`parse`, working on tomlkit documents so that the team's keys keep their order, comments and formatting. Add `tomlkit` to `[project].dependencies` of `pyproject.toml` with `uv add tomlkit`, which updates `uv.lock` in the same task (LV-P0-02). tomlkit is MIT, which the page docs/specs/05-non-functional/licences-of-dependencies.md allows. Check it there before adding it, and record it in your result. The task applies REQ-T07-11 criteria 2, 3, 5 and 7 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md) and REQ-T13-03 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md).
- Read with `tomllib` to validate, write LF only so the bytes are the same on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md), and never log a value.
- The file name `toml.py` inside the folder `toml` is allowed by AGENT.md's File names. Import tomlkit absolutely.

Interface (the tests and the code meet on it): src/hscaffold/engine/managed/file/toml/toml.py: class TomlSettingsFile(SettingsFile), SettingsFile from hscaffold.engine.managed.file.settings.settings.
- __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None), storing its own logger.
- The same public methods as SettingsFile with the same signatures: parse(path: str, text: str) -> SettingsPart, differences(current, harness) -> List[str], to_text(data: Dict[str, JsonValue]) -> str, digest(harness) -> str, managed_keys(harness) -> List[ManagedKey], changed_keys(current, keys) -> List[str], upgrade(path: Path, harness: Dict[str, JsonValue]) -> bool, uninstall(path: Path, harness: Dict[str, JsonValue]) -> bool, key_report(root: Path, path: str, harness) -> DriftReport, key_drift(root: Path, path: str, keys: Sequence[ManagedKey]) -> DriftReport, remove_keys(path: Path, keys: Sequence[ManagedKey]) -> bool.
- The file is TOML, read and written with tomlkit (new runtime dependency tomlkit, MIT): the team's keys keep their order, comments and formatting; a missing harness key is appended after the team's keys of its table; tables are merged key by key, arrays get the missing items appended, any other harness value replaces the team's.
- harness and current are plain data (tomllib-style dicts, as parse(...).data gives). to_text renders plain data as TOML ending with one line feed. Every written text reads back with tomllib to the merged data.
- digest and managed_keys hash the same canonical JSON as SettingsFile, so a part gives the same hashes in JSON and TOML.
- Text tomllib refuses raises SESettingsFileUnparsable("&lt;path> is not valid TOML.", action); read and write failures raise SESettingsFileUnreadable and SESettingsFileUnwritable; nothing is written on a refusal.
- A second upgrade with the same part returns False and writes nothing.

### <a id="k19"></a>K19: KeyManagedFile: the catalogue of key-managed files and the JSON or TOML dispatch

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K05](#k05), [K16](#k16), [K18](#k18) | [K21](#k21), [K24](#k24), [K23](#k23), [K32](#k32), [K28](#k28) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/managed/file/key/__init__.py`
- `src/hscaffold/engine/managed/file/key/key.py`

**Done when:** `uv run pytest tests/engine/managed/file/key -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/engine/managed/file/key` and `uv run mypy src/hscaffold/engine/managed/file/key` pass.

**Brief:**

Create `KeyManagedFile`, the one engine entry point to key-managed files used by Generation, DriftCheck, Upgrade, Uninstall and the MCP check. It reads the `key-managed-files` section of app.yaml through `AppConfigFile.section` (as `OverrideFolder` reads `comment-styles`), builds `SettingsSpec`s with `model_validate`, and dispatches by suffix to `SettingsFile` or `TomlSettingsFile`. It applies REQ-T07-11 criteria 1, 2, 4 and 7 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md) and REQ-T13-09 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md). Log at ERROR before each raise, never a value.

Interface (the tests and the code meet on it): src/hscaffold/engine/managed/file/key/key.py: class KeyManagedFile
- ClassVar SECTION: str = "key-managed-files"
- __init__(self, json_file: Optional[SettingsFile] = None, toml_file: Optional[TomlSettingsFile] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None); AppConfigFile from hscaffold.core.config.app.file, new instances by default.
Public sync methods:
- specs(self) -> List[SettingsSpec]: the section key-managed-files of app.yaml, in its order, read once. Raises SESettingsSpecUnreadable when the section is missing, unreadable or refused by SettingsSpec.
- spec(self, path: str) -> Optional[SettingsSpec]: the spec of a path, a backslash read as /, None for a file managed whole.
- handler(self, path: str) -> SettingsFile: the TomlSettingsFile for a .toml path, the SettingsFile for a .json path. Raises SESettingsFileUnsupported otherwise.
- part(self, path: str, content: bytes) -> SettingsPart: the harness's part of a render, decoded as UTF-8 with a BOM stripped, through handler(path).parse. Raises SESettingsFileUnparsable, SESettingsFileUnsupported.
- keys(self, part: SettingsPart) -> List[ManagedKey]
- digest(self, part: SettingsPart) -> str: the sha256: digest of the part, the manifest entry's hash.
- write(self, root: Path, part: SettingsPart) -> bool: merges the part into root / part.path (handler.upgrade); True when written.
- drift(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> DriftReport (handler.key_drift)
- uninstall(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> bool (handler.remove_keys)
Errors from hscaffold.engine.managed.exception: SESettingsFileUnsupported, SESettingsSpecUnreadable, SESettingsFileUnparsable, SESettingsFileUnreadable, SESettingsFileUnwritable.

The app.yaml section it reads (src/hscaffold/conf/app.yaml):
key-managed-files:
  - {path: .mcp.json, format: json, servers: mcpServers}
  - {path: .claude/settings.json, format: json}
  - {path: .codex/config.toml, format: toml, servers: mcp_servers, tool-list: enabled_tools}
  - {path: .gemini/settings.json, format: json, servers: mcpServers}
  - {path: .agents/mcp_config.json, format: json, servers: mcpServers}
  - {path: .cursor/mcp.json, format: json, servers: mcpServers}
  - {path: .grok/config.toml, format: toml, servers: mcp_servers}
  - {path: opencode.json, format: json, servers: mcp}

### <a id="k20"></a>K20: OverrideFolder: the extend override of a TOML target merged key by key

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K15](#k15), [K18](#k18) | [K28](#k28) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/managed/override/override.py`

**Done when:** `uv run pytest tests/engine/managed/override -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/engine/managed/override` and `uv run mypy src/hscaffold/engine/managed/override` pass.

**Brief:**

Add TOML to `OverrideFolder`: `TOML_SUFFIXES`, the TOML branch of `target_format`, `_load_toml` (tomllib, `SEOverrideInvalid` on error), `_merge_toml` (tomlkit, keeping the generated text's comments and order, tables merged and arrays appended as `_deep_merge` does), and the TOML case of `_replace` and of `merge_override`'s `match`. This applies REQ-T07-11 criterion 6 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md) and I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md). The roadmap row names `override/merge/`, but the extend merge lives in `override/override.py`, which this task changes. Keep the class's Notes (read only, no content logged, same inputs same bytes) and update its Attributes.

Interface (the tests and the code meet on it): src/hscaffold/engine/managed/override/override.py, class OverrideFolder (constructor and public signatures unchanged):
- new ClassVar TOML_SUFFIXES: FrozenSet[str] = frozenset({".toml"})
- target_format(self, path: str) -> OverrideFormat: OverrideFormat.TOML for a .toml suffix (JSON and YAML as before, TEXT otherwise)
- header(self, path: str) -> str: "# hscaffold-override: extend" for a .toml target (hash comment style; app.yaml comment-styles gains .toml: hash)
- merge_override(self, generated: str, override: Override) -> str: for an EXTEND override of a TOML target, merges key by key with tomlkit: tables merged, arrays appended (generated items then the override's), the override's value replacing any other value; the generated text's comments and key order are kept; the result ends with one line feed and reads back with tomllib. For a REPLACE or THREE_WAY override of a TOML target, the content is checked to be TOML and returned unchanged.
- Raises SEOverrideInvalid ("The override of &lt;path> is not valid TOML.") when either text is not TOML, or ("... must be a mapping to extend") as for JSON and YAML; merge_all records it under skipped with its cause.
OverrideFormat (hscaffold.model.engine.managed.override.enums) gains TOML = "toml".

### <a id="k21"></a>K21: McpServerCheck, McpAnswerFile and the MCP server errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K07](#k07), [K14](#k14), [K16](#k16), [K19](#k19) | [K23](#k23), [K27](#k27), [K32](#k32), [K28](#k28) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/managed/generation/scan/mcp/__init__.py`
- `src/hscaffold/engine/managed/generation/scan/mcp/mcp.py`
- `src/hscaffold/engine/managed/generation/scan/mcp/answer/__init__.py`
- `src/hscaffold/engine/managed/generation/scan/mcp/answer/answer.py`
- `src/hscaffold/engine/managed/generation/scan/mcp/exception/__init__.py`
- `src/hscaffold/engine/managed/generation/scan/mcp/exception/mcp_server_errors.py`

**Done when:** `uv run pytest tests/engine/managed/generation/scan -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/engine/managed/generation/scan` and `uv run mypy src/hscaffold/engine/managed/generation/scan` pass.

**Brief:**

Create the MCP server check: the server reader, the checks, the tool list, the display, the review of a batch and of the team's servers, and the answers file. It applies REQ-T13-14 criteria 1 to 8 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md), REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), REQ-T08-06 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md), REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).
- Model it on `SafetyScan` (`src/hscaffold/engine/managed/generation/scan/scan.py`): `TerminalView`, `ChoicePrompt`, `ConfirmPrompt` defaulting to No, warning lines without a terminal, typed answers never logged.
- The package runners, field names and environment reference come from the `mcp-check` section of app.yaml, never from Python. Credentials are detected with the SECRET patterns of the `SafetyScan` it is given.
- **Never log, print or return a value of env, headers or args**: only names, hosts and package names (NFR-SEC, docs/specs/05-non-functional/security.md).
- The answers file `.hscaffold/mcp-answers.json` is written with `TextFile`, its keys kebab-case.

Interface (the tests and the code meet on it): src/hscaffold/engine/managed/generation/scan/mcp/mcp.py: class McpServerCheck(TerminalView[McpServer]), TerminalView from hscaffold.core.terminal.output.view.view.
- ClassVars: SECTION: str = "mcp-check"; ANSWER_FROM: str = "a terminal"; QUESTION: str = "Your answer"; CONFIRM: str = "Write these MCP servers?"; LABELS: Dict[McpAnswer, str] = {McpAnswer.ACCEPT: "Write the server as it is", McpAnswer.SKIP: "Leave the file out of this write"}
- __init__(self, console: Optional[TerminalConsole] = None, scan: Optional[SafetyScan] = None, key_files: Optional[KeyManagedFile] = None, answers: Optional[McpAnswerFile] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None); new instances by default.
Public sync methods:
- servers(self, path: str, text: str, owner: McpServerOwner) -> List[McpServer]: the entries under the servers key of key_files.spec(path), sorted by name; [] when the path has no spec or no servers key; the field names come from mcp-check.fields; a command given as a list (OpenCode) is split into command and args. Raises SEMcpServerFileUnparsable when the text is not parsable or an entry is not a mapping with a command or a url.
- check(self, server: McpServer) -> List[McpFinding], sorted by kind then subject:
  UNPINNED_PACKAGE, subject = the package, when the command (with its first argument for the two-word runners pipx run and docker run) is one of mcp-check.package-runners and the package argument has no exact version (name@1.2.3, name==1.2.3, @scope/name@1.2.3) or image digest (@sha256:...); latest, a range or no version is unpinned;
  REMOTE_HOST, subject = the host, for a url; NOT_HTTPS, subject = the host, when its scheme is not https;
  CREDENTIAL, subject = the env name, the header name or args[&lt;n>], for a literal value that a SECRET pattern of the SafetyScan matches, a value matching mcp-check.environment-reference passing;
  SCAN_PATTERN, subject = the pattern name, for each SafetyScan pattern matching server.shown;
  EXTERNAL_CONTENT, subject = the server name, when fetches_external, its what saying that the server's results reach agents as untrusted data.
  what never quotes a value.
- digest(self, server: McpServer) -> str: sha256: of the canonical JSON of the server's fields.
- tool_list(self, server: McpServer) -> McpToolList: key = the spec's tool_list and tools = server.enabled_tools when the file has a tool list (enabled_tools for .codex/config.toml); for a file without one and a server with enabled tools, key None and lack = a sentence saying that the tool has no per-server tool list, so every tool of the server is enabled; neither for a server without enabled tools.
- display(self, server: McpServer) -> None: prints server.shown exactly, then each finding's what and the tool list lack if any.
- review(self, root: Path, files: Sequence[Tuple[ManagedFile, bytes]]) -> List[Tuple[ManagedFile, bytes]]: for each file of the batch with servers: displays every server; raises SEMcpServerCredentialRefused on a CREDENTIAL finding, before returning anything; in a terminal, asks each finding with no answer recorded for the same server digest, kind and subject (ChoicePrompt over McpAnswer values), records the answers with McpAnswerFile, then asks CONFIRM (ConfirmPrompt, default No) and leaves out the files whose findings were answered SKIP or when the confirmation is No; without a terminal, prints one warning line per unanswered finding and leaves those files out. Returns the batch without the files left out.
- review_team(self, root: Path, paths: Sequence[str]) -> List[McpFinding]: checks the TEAM servers found on disk in those files, never writing them; in a terminal asks the unanswered findings and records the answers; without a terminal prints a warning line per unanswered finding. Returns every finding.

src/hscaffold/engine/managed/generation/scan/mcp/answer/answer.py: class McpAnswerFile
- ClassVars FOLDER_NAME: str = ".hscaffold"; FILE_NAME: str = "mcp-answers.json"
- __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None)
- location(self, root: Path) -> Path: root / .hscaffold / mcp-answers.json
- read(self, root: Path) -> List[McpAnswerRecord]: [] when absent. Raises SEMcpAnswerFileUnreadable when unreadable or invalid.
- save(self, root: Path, records: Sequence[McpAnswerRecord]) -> None: writes {"answers": [...]} sorted by path, server, kind, subject, indented by 2, ending with a line feed. Raises SEMcpAnswerFileUnwritable.
- answered(self, records: Sequence[McpAnswerRecord], digest: str, finding: McpFinding) -> Optional[McpAnswer]: the answer recorded for that server digest, path, kind and subject, None otherwise.

src/hscaffold/engine/managed/generation/scan/mcp/exception/mcp_server_errors.py, re-exported sorted by hscaffold.engine.managed.generation.scan.mcp.exception: SEMcpServerError(SEError of hscaffold.core.exception) first, then SEMcpAnswerFileUnreadable, SEMcpAnswerFileUnwritable, SEMcpServerCredentialRefused, SEMcpServerFileUnparsable, each built with (cause, action) like SEScanPatternFileUnparsable.

The app.yaml section it reads (src/hscaffold/conf/app.yaml):
mcp-check:
  package-runners: [npx, uvx, pipx run, bunx, docker run]
  environment-reference: '^(\$\{[A-Za-z_][A-Za-z0-9_]*\}|\$[A-Za-z_][A-Za-z0-9_]*|\{env:[A-Za-z_][A-Za-z0-9_]*\})$'
  fields:
    command: [command]
    args: [args]
    env: [env, environment]
    url: [url, httpUrl, serverUrl]
    headers: [headers, http_headers]
    enabled-tools: [enabled_tools]

### <a id="k24"></a>K24: DriftCheck: key-managed files checked key by key

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K10](#k10), [K19](#k19) | [K26](#k26), [K27](#k27), [K25](#k25), [K28](#k28), [K33](#k33) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/managed/drift/drift.py`

**Done when:** `uv run pytest tests/engine/managed/drift -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run mypy src/hscaffold/engine/managed/drift` passes.

**Brief:**

Let `DriftCheck` check a key-managed file by its manifest keys through `KeyManagedFile.drift`, naming each changed harness key, and every other file by its whole hash as today. This applies REQ-T07-11 criteria 4 and 5 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), UC-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md) and the drift budget of docs/specs/05-non-functional/performance.md (a few hundred files in about one second). The check only reads.

Interface (the tests and the code meet on it): src/hscaffold/engine/managed/drift/drift.py, class DriftCheck: its existing constructor parameters stay in place (root, then the mapping of path to expected hash, then the others), with two new optional parameters inserted just before logger: keys: Optional[Mapping[str, Sequence[ManagedKey]]] = None (the manifest keys of each key-managed path) and key_files: Optional[KeyManagedFile] = None (a new one by default).
- check(self) -> DriftReport, signature unchanged: a path with a non-empty keys entry is checked by key_files.drift(root, path, keys) (one DRIFTED finding per changed harness key, detail = the key; MISSING; UNREADABLE) and never by its whole-file hash; every other path as today.

### <a id="k23"></a>K23: Generation: key-managed files merged key by key and MCP servers reviewed before the write

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K09](#k09), [K19](#k19), [K21](#k21), [K22](#k22) | [K25](#k25), [K28](#k28), [K33](#k33) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/managed/generation/generation.py`
- `tests/module/adoption/install/install/test_confirmation.py`

**Done when:** `uv run pytest tests/engine/managed/generation -n 2`, `uv run pytest tests/module/lifecycle tests/module/adoption -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run mypy src/hscaffold/engine/managed/generation` passes.

**Brief:**

Wire `KeyManagedFile` and `McpServerCheck` into `Generation.generate`, the writer that install, adoption, upgrade and the setup flows share. This covers UC-F2-07 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md) and UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md) without changing their callers. The task applies REQ-T07-11 criteria 2, 4 and 8 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), REQ-T13-14 criteria 3, 5 and 8 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- Parse every key-managed part before anything is written, so a refusal writes nothing.
- Keep the failure recovery of `_recover`, and the rule that a second run changes nothing.
- Update the class's Notes and Attributes.

Interface (the tests and the code meet on it): src/hscaffold/engine/managed/generation/generation.py, class Generation:
- __init__(self, scope_root: Path, scope: AiToolScope, engine_version: str, scan: Optional[SafetyScan] = None, key_files: Optional[KeyManagedFile] = None, mcp_check: Optional[McpServerCheck] = None, logger: Optional[Logger] = None); new KeyManagedFile() and McpServerCheck() by default.
- generate(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest, signature unchanged:
  - a file whose path key_files.spec gives is merged key by key with the file on disk (key_files.write(scope_root, key_files.part(path, content))) instead of written whole; its ManifestEntry has keys = key_files.keys(part) and hash = key_files.digest(part);
  - every other file is written whole, its entry with keys = [] as today;
  - the batch goes through scan.review then mcp_check.review(scope_root, batch) before anything is written, and the files they leave out are neither written nor in the manifest;
  - SEMcpServerCredentialRefused (hscaffold.engine.managed.generation.scan.mcp.exception) propagates with nothing written;
  - an unparsable key-managed file raises its SESettingsFileError subclass (hscaffold.engine.managed.exception) before anything is written;
  - a second run with the same batch changes no file and not the manifest.

### <a id="k26"></a>K26: Uninstall: only the harness's keys removed from key-managed files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K12](#k12), [K24](#k24) | [K31](#k31), [K33](#k33) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/uninstall/uninstall.py`

**Done when:** `uv run pytest tests/module/lifecycle/uninstall -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run mypy src/hscaffold/module/lifecycle/uninstall` passes.

**Brief:**

Make `Uninstall` remove only the harness's keys of each key-managed file through `KeyManagedFile.uninstall`, keeping the file while team keys remain. Pass the manifest keys to `DriftCheck` so that a changed harness key shows as drifted. This applies REQ-T07-11 criterion 7 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), BR-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md) and UC-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md). Keep every existing uninstall test green.

Interface (the tests and the code meet on it): src/hscaffold/module/lifecycle/uninstall/uninstall.py, class Uninstall: uninstall(self) -> ExitCode unchanged; the constructor gains key_files: Optional[KeyManagedFile] = None just before logger (a new one by default). For a manifest entry with keys, the drift preview checks it through DriftCheck(..., keys=..., key_files=...), and the removal calls key_files.uninstall(root, entry.path, entry.keys) instead of unlinking the file, which is kept while team keys remain; the entry leaves the manifest either way. A changed harness key is drifted: it is kept unless the person confirms, as for a drifted file. Entries without keys are removed whole as today.

### <a id="k27"></a>K27: Doctor: the team's MCP servers checked and key-managed drift by key

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K13](#k13), [K21](#k21), [K24](#k24) | [K31](#k31), [K33](#k33) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/doctor/doctor.py`

**Done when:** `uv run pytest tests/module/lifecycle/doctor -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run mypy src/hscaffold/module/lifecycle/doctor` passes.

**Brief:**

Make `Doctor` pass the manifest keys to `DriftCheck`, and list one warning check per finding of `McpServerCheck.review_team` on the key-managed paths of each scope's manifest. In a terminal it asks about them, in CI it reports them, and it never writes the team's files. This applies REQ-T13-14 criterion 7 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md), REQ-T07-11 criterion 4 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), UC-F3-05 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md) and the screen S-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md). No page gives the layout of the MCP findings: reuse the section and the shape of the drift checks. Keep every existing doctor test green.

Interface (the tests and the code meet on it): src/hscaffold/module/lifecycle/doctor/doctor.py, class Doctor: public methods unchanged (display(diagnostic) and its run method); the constructor gains mcp_check: Optional[McpServerCheck] = None just before logger (a new one by default). For each installed scope, the drift checks pass the manifest keys to DriftCheck (keys = {entry.path: entry.keys for entries with keys}), and the diagnostic adds one warning DoctorCheck per McpFinding that mcp_check.review_team(root, &lt;the key-managed paths of the manifest>) returns, in the section of the drift checks, its detail the finding's what with the server's name and its fix naming the pin, the https address or the environment reference to use; doctor never writes the team's files.

### <a id="k32"></a>K32: READMEs of conf and of the package

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K16](#k16), [K18](#k18), [K19](#k19), [K21](#k21) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/README.md`
- `src/hscaffold/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold` print nothing.

**Brief:**

Update `src/hscaffold/conf/README.md` with the new `key-managed-files` and `mcp-check` sections of app.yaml and the `.toml` comment style: what each holds and which class reads it. Update `src/hscaffold/README.md` where it lists the runtime dependencies (tomlkit) and the managed files' behaviour. This applies REQ-T07-11 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), REQ-T13-14 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md) and the licences page (docs/specs/05-non-functional/licences-of-dependencies.md). Follow the readme skill's shape and draw no graph (TKT-29).

### <a id="k25"></a>K25: Upgrade: the key-by-key switch shown in the preview, and key-managed files previewed merged

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 8 | [K11](#k11), [K16](#k16), [K22](#k22), [K23](#k23), [K24](#k24) | [K31](#k31), [K33](#k33) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/upgrade/upgrade.py`
- `src/hscaffold/module/lifecycle/upgrade/preview/preview.py`

**Done when:** `uv run pytest tests/module/lifecycle/upgrade -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run mypy src/hscaffold/module/lifecycle/upgrade` passes.

**Brief:**

Add `UpgradePreview.display_key_switch` and use it in `Upgrade`. Before the confirmation, show the switch to key by key for each manifest entry with no keys whose path `KeyManagedFile.spec` gives. Preview a key-managed file as the diff between the disk and its merged text. The write goes through `Generation`, which merges key by key. The task applies REQ-T07-11 criteria 2, 5 and 8 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), BR-F3-07 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md) and the screen S-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md).
- No page gives the layout of the new line: use the preview's existing line kinds.
- Keep every public signature and test of the upgrade green.

Interface (the tests and the code meet on it): src/hscaffold/module/lifecycle/upgrade/preview/preview.py, class UpgradePreview: new public sync method display_key_switch(self, paths: Sequence[str]) -> None, which prints, for each path in order, one line saying the file is merged key by key from now on and that the team's keys are kept, and prints nothing for an empty sequence.
src/hscaffold/module/lifecycle/upgrade/upgrade.py, class Upgrade: public methods unchanged (upgrade() -> ExitCode, merges, save_missing_bases); the constructor gains key_files: Optional[KeyManagedFile] = None just before logger (a new one by default). For each scope, before the confirmation, the preview shows display_key_switch for the manifest entries with no keys whose path key_files.spec gives; the preview of a key-managed file compares the file on disk with its merged text, never with the bare render; the write goes through Generation, which merges key-managed files key by key.

### <a id="k28"></a>K28: READMEs of engine/managed and engine

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K17](#k17), [K18](#k18), [K19](#k19), [K20](#k20), [K21](#k21), [K23](#k23), [K24](#k24) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/managed/README.md`
- `src/hscaffold/engine/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/managed` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine` print nothing.

**Brief:**

Update the README of `src/hscaffold/engine/managed/` with the readme skill's shape (`.claude/skills/readme/`).
- Cover `TomlSettingsFile`, `KeyManagedFile`, the TOML extend override, `McpServerCheck` and `McpAnswerFile`, the manifest keys, the key-by-key drift, and Generation's key-by-key write and MCP review.
- Update its tables, its Mermaid diagrams and its prose on how it works, and its folder tree.
- Update `src/hscaffold/engine/README.md`: its table row of `SettingsFile`, which now has callers, and the new classes.
The pages applied are REQ-T07-11 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md) and REQ-T13-14 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md). Draw no graph, and leave every `.graphify/` folder alone (TKT-29).

### <a id="k31"></a>K31: READMEs of module/lifecycle and module

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 9 | [K25](#k25), [K26](#k26), [K27](#k27) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/README.md`
- `src/hscaffold/module/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/lifecycle` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module` print nothing.

**Brief:**

Update the README of `src/hscaffold/module/lifecycle/`.
- Upgrade shows the switch to key by key and previews key-managed files merged.
- Uninstall removes only the harness's keys.
- Doctor checks the team's MCP servers and reports key-by-key drift.
- Update the prose, the Mermaid diagram and the tables.
Update `src/hscaffold/module/README.md` where it describes these flows. This applies REQ-T07-11 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), REQ-T13-14 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md), UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), UC-F3-05 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md) and UC-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md). Draw no graph (TKT-29).

### <a id="k33"></a>K33: One rule for a key-managed file with no harness key, and the three stale test expectations

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 10 | [K02](#k02), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K15](#k15), [K23](#k23), [K24](#k24), [K25](#k25), [K26](#k26), [K27](#k27) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/managed/manifest/entry/entry.py`
- `src/hscaffold/engine/managed/generation/generation.py`
- `src/hscaffold/engine/managed/drift/drift.py`
- `src/hscaffold/module/lifecycle/doctor/doctor.py`
- `src/hscaffold/module/lifecycle/upgrade/upgrade.py`
- `src/hscaffold/module/lifecycle/uninstall/uninstall.py`
- `tests/model/engine/managed/manifest/entry/test_entry.py`
- `tests/engine/managed/generation/test_key.py`
- `tests/engine/managed/drift/test_key.py`
- `tests/module/lifecycle/upgrade/upgrade/key/test_key.py`
- `tests/module/lifecycle/uninstall/key/test_key.py`
- `tests/module/setup/generation/test_generation.py`
- `tests/contract/language/pack/test_failures.py`

**Done when:** `uv run pytest tests/model/engine/managed tests/engine/managed tests/module/lifecycle tests/module/adoption tests/module/setup tests/contract -n 2`, `uv run pytest tests/e2e/adoption tests/e2e/generation tests/e2e/init tests/e2e/replay -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run mypy src/hscaffold/model/engine/managed/manifest/entry src/hscaffold/engine/managed src/hscaffold/module/lifecycle tests/model/engine/managed/manifest/entry/test_entry.py tests/engine/managed/file/key/key/test_catalog.py tests/engine/managed/generation/scan/mcp/mcp/test_check.py tests/module/lifecycle/doctor/mcp/test_mcp.py tests/engine/managed/generation/test_key.py tests/engine/managed/drift/test_key.py tests/module/lifecycle/upgrade/upgrade/key/test_key.py tests/module/lifecycle/uninstall/key/test_key.py tests/module/setup/generation/test_generation.py tests/contract/language/pack/test_failures.py` passes.

**Brief:**

Fix the cause that left Verify round 1 failing on T9.39's integrated code, with one rule across every reader of the manifest. It applies REQ-T07-11 criteria 4, 7 and 8 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), REQ-T13-14 criterion 7 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md), REQ-T07-02 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md), BR-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- **Cause 1 (48 failed, 6 errors).** The shipped templates of `.mcp.json`, `.cursor/mcp.json` and `.agents/mcp_config.json` are `{"mcpServers": {}}`: a harness part with no leaf. `Generation._entry` records it with `keys = []` and `hash = key_files.digest(part)`. `DriftCheck`, `Doctor._drift_checks`, `Doctor._server_checks`, `Uninstall._keys_of` and `Upgrade._switched` read an empty `keys` as a file managed whole, so the doctor reports `.mcp.json: edited by hand` and every setup, init, replay, adoption and generation flow fails its verify step. Failing: tests/contract/interview/skill/test_skill.py (doctor, claude_code and cursor), tests/contract/ai/skill/test_generation.py (6 errors), tests/module/adoption/install/install/journey/test_journey.py, tests/module/setup/generation/step/performer/test_performer.py, tests/module/setup/generation/test_generation.py (3 tests), tests/module/setup/generation/test_lack.py, tests/module/setup/init/ (init/test_edits.py, init/test_setup.py, replay/test_replay.py, resume/test_resume.py, test_launch.py), tests/e2e/adoption/ (test_python.py, test_typescript.py, test_rerun.py), tests/e2e/generation/ (test_outcomes.py, test_toolchains.py), tests/e2e/init/ and tests/e2e/replay/test_outcomes.py.
- **The rule (assumption, TKT-8):** `ManifestEntry.keys` is `None` for a file managed whole (left out when the manifest is written, as in every manifest before T9.39, D47) and a list, possibly empty, for a key-managed file. `keys is not None` is the only test of "key-managed" in `src/`, never `if entry.keys`. No specification says how a key-managed file with no harness key is told from a file managed whole; this is the option that keeps every existing manifest and every file managed whole as it is, and lists each key-managed file with its keys, as REQ-T07-11 criterion 4 states. Rejected: deciding by the catalogue alone (a file managed whole before T9.39 could no longer be told apart for the switch of criterion 8 or the uninstall), and not writing a file whose part is empty (the engine writes `.mcp.json` today, D47).
- `model/engine/managed/manifest/entry/entry.py`: `keys: Optional[List[ManagedKey]]`, default `None`, without `exclude_if` (`ManifestFile` dumps with `exclude_none=True`, so an empty list is written as `"keys": []` and `None` is left out); `validate_keys` returns `None` for `None`; Attributes and Notes say the rule. Its test file: `test_defaults`, `test_none_becomes_the_default` and `test_an_entry_written_without_keys_still_reads` expect `None`; add `test_an_empty_list_of_keys_stays_a_key_managed_entry` (`[]` validates as `[]` and `model_dump(exclude_none=True)` keeps it). Keep the mypy fixes of lines 144 to 155.
- `engine/managed/generation/generation.py`: `_entry` gives `keys = key_files.keys(part)` when `part is not None`, else `None`. `tests/engine/managed/generation/test_key.py`: the file not key-managed has `entry.keys is None`; add a test that `.mcp.json` rendered `{"mcpServers": {}}` gets `keys == []` and `hash == key_files.digest(part)`, and that a second run changes neither the file nor the manifest.
- `engine/managed/drift/drift.py`: a path whose `keys` entry is not `None` is checked by `key_files.drift`, an empty list included (only a missing or unreadable file is then a finding). `tests/engine/managed/drift/test_key.py`: drop the `empty-entry` case of `test_a_file_without_keys_is_checked_by_its_whole_hash` (an empty list now means key-managed) and add a test that `.mcp.json` with keys `[]` and the digest of `{"mcpServers": {}}` reports nothing with team servers added, and MISSING once removed.
- `module/lifecycle/doctor/doctor.py`: `_drift_checks` and `_server_checks` take the entries whose `keys is not None`, so the team's servers of a `.mcp.json` with an empty harness part are checked (REQ-T13-14 criterion 7).
- `module/lifecycle/upgrade/upgrade.py`: `_switched` lists the entries whose `keys is None`. `tests/module/lifecycle/upgrade/upgrade/key/test_key.py`: add that a project generated with an empty `.mcp.json` part shows no switch line on its upgrade.
- `module/lifecycle/uninstall/uninstall.py`: `_keys_of` takes the entries whose `keys is not None`. A key-managed file whose content, read by `key_files.part(path, bytes)`, has `key_files.digest` equal to the entry's hash holds only the harness's part and is removed whole; any other key-managed file goes through `key_files.uninstall` as now. `tests/module/lifecycle/uninstall/key/test_key.py`: add that an `.mcp.json` holding only `{"mcpServers": {}}` is removed, and one with a team server is kept with every byte.
- **Cause 2.** `tests/module/setup/generation/test_generation.py::test_the_manifest_lists_every_written_file_with_its_hash` asserts that every hash is the file's SHA-256, which REQ-T07-11 criterion 4 reverses for a key-managed file (it fails on `.claude/settings.json`). An entry with `keys` in the JSON is checked as `KeyManagedFile().digest(KeyManagedFile().part(path, bytes))` with its keys equal to `KeyManagedFile().keys(part)`; every other entry keeps the SHA-256 check.
- **Cause 3.** `tests/contract/language/pack/test_failures.py::test_a_pack_with_a_file_type_without_comment_style_fails_naming_it` expects `.toml` to lack a comment style, but K16 added `.toml: hash` to `comment-styles` of app.yaml, as its brief says (TOML treated as a structured format, REQ-T07-11). Assert that the message ends with `describe() gives no comment style for .fake.` instead.
- **Cause 4.** The mypy errors of the evidence (`test_catalog.py`, `test_check.py`, `test_entry.py`, `test_mcp.py`) were fixed by the fix rounds and pass now: keep them passing.
- Update the docstrings, Attributes and Notes that say "an entry with no keys" in the files you change. Change no public signature but the type of `ManifestEntry.keys`.

Interface (the tests and the code meet on it): src/hscaffold/model/engine/managed/manifest/entry/entry.py, class ManifestEntry: field keys: Optional[List[ManagedKey]] = None, None for a file managed whole (left out of the manifest), a list, possibly empty, for a key-managed file; every other field unchanged.
- Generation.generate: unchanged signature; a key-managed file's entry has keys = key_files.keys(part), [] when the part has no leaf, and hash = key_files.digest(part); every other entry has keys None.
- DriftCheck(root, expected, console=None, text_file=None, keys=None, key_files=None, logger=None): unchanged; a path present in keys, even with an empty list, is checked by key_files.drift, every other path by its whole hash.
- Doctor, Upgrade and Uninstall: unchanged public methods; an entry is key-managed exactly when entry.keys is not None.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the MCP models: McpServer, McpFinding, McpAnswerRecord, McpToolList and their enums",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/engine/managed/safety/mcp/test_enums.py",
      "tests/model/engine/managed/safety/mcp/server/test_server.py",
      "tests/model/engine/managed/safety/mcp/finding/test_finding.py",
      "tests/model/engine/managed/safety/mcp/answer/test_answer.py",
      "tests/model/engine/managed/safety/mcp/tool/test_tool.py"
    ],
    "brief": "Write the tests of the new Pydantic models that describe one MCP server entry, one finding of the MCP check, one recorded answer and the per-server tool list. They apply REQ-T13-14 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md), REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). Follow AGENT.md, Tests: one `Test<Model>` class per file, with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`, plus a test of `McpServer.shown` (the exact command with its arguments, or the address), of the cross-field rule (exactly one of command and url) and of `McpFinding.refused`. `test_enums.py` has one `TestEnums` class covering every member and its kebab-case value. Assert the specific exceptions named in the interface. No mocks, no `__init__.py`. Mirror the existing `tests/model/engine/managed/safety/scan/finding/test_finding.py`.\n\nInterface (the tests and the code meet on it): Models: pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True); every field has Field(description=...) and a @field_validator named validate_<field>, mode=\"before\", raising its own exception; None becomes the default of a field that has one; strings are stripped and an empty one is refused; bool is refused where a list or a mapping is expected and a non-bool is refused for a bool. Model exceptions subclass SEInvalidModelException of hscaffold.core.exception, live in <entity>/exception/<model>_exceptions.py with the base SEInvalid<Model>Exception first, then one SE<Model>Invalid<Field> per field (Field in CamelCase), and are re-exported sorted by <entity>/exception/__init__.py.\n\nsrc/hscaffold/model/engine/managed/safety/mcp/enums.py (each @unique StrEnum, sorted by name):\n- McpAnswer: ACCEPT = \"accept\", SKIP = \"skip\"\n- McpFindingKind: CREDENTIAL = \"credential\", EXTERNAL_CONTENT = \"external-content\", NOT_HTTPS = \"not-https\", REMOTE_HOST = \"remote-host\", SCAN_PATTERN = \"scan-pattern\", UNPINNED_PACKAGE = \"unpinned-package\"\n- McpServerOwner: HARNESS = \"harness\", PACK = \"pack\", TEAM = \"team\"\n\nsrc/hscaffold/model/engine/managed/safety/mcp/server/server.py: class McpServer(BaseModel)\n- name: str (required); path: str (required, the file holding the entry, relative with /, a backslash read as /); owner: McpServerOwner = McpServerOwner.HARNESS; command: Optional[str] = None; args: List[str] = []; env: Dict[str, str] = {}; url: Optional[str] = None; headers: Dict[str, str] = {}; enabled_tools: List[str] = []; fetches_external: bool = False\n- @model_validator(mode=\"after\") validate_target: exactly one of command and url is set, else SEMcpServerNoTarget\n- @property shown -> str: \" \".join([command, *args]) for a command, the url otherwise\n- exceptions (server/exception/mcp_server_exceptions.py): SEInvalidMcpServerException, SEMcpServerInvalidArgs, SEMcpServerInvalidCommand, SEMcpServerInvalidEnabledTools, SEMcpServerInvalidEnv, SEMcpServerInvalidFetchesExternal, SEMcpServerInvalidHeaders, SEMcpServerInvalidName, SEMcpServerInvalidOwner, SEMcpServerInvalidPath, SEMcpServerInvalidUrl, SEMcpServerNoTarget\n\nsrc/hscaffold/model/engine/managed/safety/mcp/finding/finding.py: class McpFinding(BaseModel)\n- server: str; path: str; kind: McpFindingKind; subject: str (the package, host, env or header name, args[<n>], pattern name or server name); what: str (a sentence that never quotes a value), all required\n- @property refused -> bool: kind == McpFindingKind.CREDENTIAL\n- exceptions (finding/exception/mcp_finding_exceptions.py): SEInvalidMcpFindingException, SEMcpFindingInvalidKind, SEMcpFindingInvalidPath, SEMcpFindingInvalidServer, SEMcpFindingInvalidSubject, SEMcpFindingInvalidWhat\n\nsrc/hscaffold/model/engine/managed/safety/mcp/answer/answer.py: class McpAnswerRecord(BaseModel)\n- server: str; path: str; digest: str (fully matches ^sha256:[0-9a-f]{64}$, ClassVar DIGEST_PATTERN); kind: McpFindingKind; subject: str; answer: McpAnswer, all required\n- exceptions (answer/exception/mcp_answer_record_exceptions.py): SEInvalidMcpAnswerRecordException, SEMcpAnswerRecordInvalidAnswer, SEMcpAnswerRecordInvalidDigest, SEMcpAnswerRecordInvalidKind, SEMcpAnswerRecordInvalidPath, SEMcpAnswerRecordInvalidServer, SEMcpAnswerRecordInvalidSubject\n\nsrc/hscaffold/model/engine/managed/safety/mcp/tool/tool.py: class McpToolList(BaseModel)\n- server: str (required); key: Optional[str] = None (the tool's per-server list key, enabled_tools for Codex); tools: List[str] = []; lack: Optional[str] = None (the reported lack sentence)\n- exceptions (tool/exception/mcp_tool_list_exceptions.py): SEInvalidMcpToolListException, SEMcpToolListInvalidKey, SEMcpToolListInvalidLack, SEMcpToolListInvalidServer, SEMcpToolListInvalidTools",
    "done_when": "`uv run pytest tests/model/engine/managed/safety/mcp -n 2` collects every test and fails only because the models do not exist yet; `uv run ruff check tests/model/engine/managed/safety/mcp` passes.",
    "interface": "Models: pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True); every field has Field(description=...) and a @field_validator named validate_<field>, mode=\"before\", raising its own exception; None becomes the default of a field that has one; strings are stripped and an empty one is refused; bool is refused where a list or a mapping is expected and a non-bool is refused for a bool. Model exceptions subclass SEInvalidModelException of hscaffold.core.exception, live in <entity>/exception/<model>_exceptions.py with the base SEInvalid<Model>Exception first, then one SE<Model>Invalid<Field> per field (Field in CamelCase), and are re-exported sorted by <entity>/exception/__init__.py.\n\nsrc/hscaffold/model/engine/managed/safety/mcp/enums.py (each @unique StrEnum, sorted by name):\n- McpAnswer: ACCEPT = \"accept\", SKIP = \"skip\"\n- McpFindingKind: CREDENTIAL = \"credential\", EXTERNAL_CONTENT = \"external-content\", NOT_HTTPS = \"not-https\", REMOTE_HOST = \"remote-host\", SCAN_PATTERN = \"scan-pattern\", UNPINNED_PACKAGE = \"unpinned-package\"\n- McpServerOwner: HARNESS = \"harness\", PACK = \"pack\", TEAM = \"team\"\n\nsrc/hscaffold/model/engine/managed/safety/mcp/server/server.py: class McpServer(BaseModel)\n- name: str (required); path: str (required, the file holding the entry, relative with /, a backslash read as /); owner: McpServerOwner = McpServerOwner.HARNESS; command: Optional[str] = None; args: List[str] = []; env: Dict[str, str] = {}; url: Optional[str] = None; headers: Dict[str, str] = {}; enabled_tools: List[str] = []; fetches_external: bool = False\n- @model_validator(mode=\"after\") validate_target: exactly one of command and url is set, else SEMcpServerNoTarget\n- @property shown -> str: \" \".join([command, *args]) for a command, the url otherwise\n- exceptions (server/exception/mcp_server_exceptions.py): SEInvalidMcpServerException, SEMcpServerInvalidArgs, SEMcpServerInvalidCommand, SEMcpServerInvalidEnabledTools, SEMcpServerInvalidEnv, SEMcpServerInvalidFetchesExternal, SEMcpServerInvalidHeaders, SEMcpServerInvalidName, SEMcpServerInvalidOwner, SEMcpServerInvalidPath, SEMcpServerInvalidUrl, SEMcpServerNoTarget\n\nsrc/hscaffold/model/engine/managed/safety/mcp/finding/finding.py: class McpFinding(BaseModel)\n- server: str; path: str; kind: McpFindingKind; subject: str (the package, host, env or header name, args[<n>], pattern name or server name); what: str (a sentence that never quotes a value), all required\n- @property refused -> bool: kind == McpFindingKind.CREDENTIAL\n- exceptions (finding/exception/mcp_finding_exceptions.py): SEInvalidMcpFindingException, SEMcpFindingInvalidKind, SEMcpFindingInvalidPath, SEMcpFindingInvalidServer, SEMcpFindingInvalidSubject, SEMcpFindingInvalidWhat\n\nsrc/hscaffold/model/engine/managed/safety/mcp/answer/answer.py: class McpAnswerRecord(BaseModel)\n- server: str; path: str; digest: str (fully matches ^sha256:[0-9a-f]{64}$, ClassVar DIGEST_PATTERN); kind: McpFindingKind; subject: str; answer: McpAnswer, all required\n- exceptions (answer/exception/mcp_answer_record_exceptions.py): SEInvalidMcpAnswerRecordException, SEMcpAnswerRecordInvalidAnswer, SEMcpAnswerRecordInvalidDigest, SEMcpAnswerRecordInvalidKind, SEMcpAnswerRecordInvalidPath, SEMcpAnswerRecordInvalidServer, SEMcpAnswerRecordInvalidSubject\n\nsrc/hscaffold/model/engine/managed/safety/mcp/tool/tool.py: class McpToolList(BaseModel)\n- server: str (required); key: Optional[str] = None (the tool's per-server list key, enabled_tools for Codex); tools: List[str] = []; lack: Optional[str] = None (the reported lack sentence)\n- exceptions (tool/exception/mcp_tool_list_exceptions.py): SEInvalidMcpToolListException, SEMcpToolListInvalidKey, SEMcpToolListInvalidLack, SEMcpToolListInvalidServer, SEMcpToolListInvalidTools",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the settings, manifest-key and override-format models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/engine/managed/settings/test_enums.py",
      "tests/model/engine/managed/settings/part/test_part.py",
      "tests/model/engine/managed/settings/spec/test_spec.py",
      "tests/model/engine/managed/manifest/key/test_key.py",
      "tests/model/engine/managed/manifest/entry/test_entry.py",
      "tests/model/engine/managed/override/test_enums.py"
    ],
    "brief": "Write the tests of the models that carry a key-managed file's harness part (`SettingsPart`), the declaration of a key-managed file (`SettingsSpec`) and the harness's keys with their hashes in the manifest (`ManagedKey`, and the new `keys` field of `ManifestEntry`), and of the new `OverrideFormat.TOML`. They apply REQ-T07-11 criteria 1, 4 and 6 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), REQ-T07-02 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md) and I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md). One `Test<Model>` class per file with the six model tests (AGENT.md, Tests). For `ManifestEntry`, extend the existing file: an entry without `keys` still validates (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), `keys` round-trips, and a bad `keys` raises `SEManifestEntryInvalidKeys`. `SettingsSpec` is built from the YAML keys of app.yaml (`tool-list`) and by field name. Extend the existing override `test_enums.py` with TOML.\n\nInterface (the tests and the code meet on it): Models: pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True); every field has Field(description=...) and a @field_validator named validate_<field>, mode=\"before\", raising its own exception; None becomes the default of a field that has one; strings are stripped and an empty one is refused. Model exceptions subclass SEInvalidModelException of hscaffold.core.exception, live in <entity>/exception/<model>_exceptions.py with the base first, and are re-exported sorted by <entity>/exception/__init__.py.\n\nsrc/hscaffold/model/engine/managed/settings/enums.py: @unique class SettingsFormat(StrEnum): JSON = \"json\", TOML = \"toml\"\n\nsrc/hscaffold/model/engine/managed/settings/part/part.py: class SettingsPart(BaseModel)\n- path: str (required, relative with /, a backslash read as /); data: Dict[str, JsonValue] = {} (a mapping with string keys)\n- exceptions (part/exception/settings_part_exceptions.py): SEInvalidSettingsPartException, SESettingsPartInvalidData, SESettingsPartInvalidPath\n\nsrc/hscaffold/model/engine/managed/settings/spec/spec.py: class SettingsSpec(BaseModel), model_config also populate_by_name=True\n- path: str (required); format: SettingsFormat (required); servers: Optional[str] = None (the key holding the MCP servers); tool_list: Optional[str] = Field(default=None, alias=\"tool-list\") (the per-server tool list key)\n- exceptions (spec/exception/settings_spec_exceptions.py): SEInvalidSettingsSpecException, SESettingsSpecInvalidFormat, SESettingsSpecInvalidPath, SESettingsSpecInvalidServers, SESettingsSpecInvalidToolList\n\nsrc/hscaffold/model/engine/managed/manifest/key/key.py: class ManagedKey(BaseModel)\n- key: str (required, the dotted key, a list item written <path>[<canonical JSON of the item>]); hash: str (required, fully matches ClassVar HASH_PATTERN = r\"^sha256:[0-9a-f]{64}$\")\n- exceptions (key/exception/managed_key_exceptions.py): SEInvalidManagedKeyException, SEManagedKeyInvalidHash, SEManagedKeyInvalidKey\n\nsrc/hscaffold/model/engine/managed/manifest/entry/entry.py: ManifestEntry(ManagedFile) gains keys: List[ManagedKey] = [] (empty for a file managed whole; None becomes []), validated by validate_keys raising SEManifestEntryInvalidKeys, added to manifest_entry_exceptions.py and re-exported.\n\nsrc/hscaffold/model/engine/managed/override/enums.py: OverrideFormat gains TOML = \"toml\" (members sorted: JSON, TEXT, TOML, YAML).",
    "done_when": "`uv run pytest tests/model/engine/managed/settings tests/model/engine/managed/manifest tests/model/engine/managed/override/test_enums.py -n 2` collects every test and fails only on the missing models and members; the tests already passing on `ManifestEntry` still pass in substance.",
    "interface": "Models: pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True); every field has Field(description=...) and a @field_validator named validate_<field>, mode=\"before\", raising its own exception; None becomes the default of a field that has one; strings are stripped and an empty one is refused. Model exceptions subclass SEInvalidModelException of hscaffold.core.exception, live in <entity>/exception/<model>_exceptions.py with the base first, and are re-exported sorted by <entity>/exception/__init__.py.\n\nsrc/hscaffold/model/engine/managed/settings/enums.py: @unique class SettingsFormat(StrEnum): JSON = \"json\", TOML = \"toml\"\n\nsrc/hscaffold/model/engine/managed/settings/part/part.py: class SettingsPart(BaseModel)\n- path: str (required, relative with /, a backslash read as /); data: Dict[str, JsonValue] = {} (a mapping with string keys)\n- exceptions (part/exception/settings_part_exceptions.py): SEInvalidSettingsPartException, SESettingsPartInvalidData, SESettingsPartInvalidPath\n\nsrc/hscaffold/model/engine/managed/settings/spec/spec.py: class SettingsSpec(BaseModel), model_config also populate_by_name=True\n- path: str (required); format: SettingsFormat (required); servers: Optional[str] = None (the key holding the MCP servers); tool_list: Optional[str] = Field(default=None, alias=\"tool-list\") (the per-server tool list key)\n- exceptions (spec/exception/settings_spec_exceptions.py): SEInvalidSettingsSpecException, SESettingsSpecInvalidFormat, SESettingsSpecInvalidPath, SESettingsSpecInvalidServers, SESettingsSpecInvalidToolList\n\nsrc/hscaffold/model/engine/managed/manifest/key/key.py: class ManagedKey(BaseModel)\n- key: str (required, the dotted key, a list item written <path>[<canonical JSON of the item>]); hash: str (required, fully matches ClassVar HASH_PATTERN = r\"^sha256:[0-9a-f]{64}$\")\n- exceptions (key/exception/managed_key_exceptions.py): SEInvalidManagedKeyException, SEManagedKeyInvalidHash, SEManagedKeyInvalidKey\n\nsrc/hscaffold/model/engine/managed/manifest/entry/entry.py: ManifestEntry(ManagedFile) gains keys: List[ManagedKey] = [] (empty for a file managed whole; None becomes []), validated by validate_keys raising SEManifestEntryInvalidKeys, added to manifest_entry_exceptions.py and re-exported.\n\nsrc/hscaffold/model/engine/managed/override/enums.py: OverrideFormat gains TOML = \"toml\" (members sorted: JSON, TEXT, TOML, YAML).",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of SettingsFile's key hashes, key drift and key removal",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/managed/file/settings/settings/test_key.py",
      "tests/engine/managed/exception/test_settings_file_errors.py"
    ],
    "brief": "Write `TestSettingsFileKeys` for the new public methods of the JSON `SettingsFile`: `parse`, `managed_keys`, `changed_keys`, `key_drift` and `remove_keys`. They apply REQ-T07-11 criteria 4, 5 and 7 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), REQ-T13-03 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md), REQ-T07-02 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md) and BR-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md). Cover these cases.\n- The keys of a nested part are dotted, and a list gives one key per item.\n- The same part gives the same hashes on every run.\n- A team value set on a harness key (`permissions.deny` entry, a hook, `sandbox_mode`) is named by `changed_keys` and by `key_drift`, while team-only keys never are.\n- `key_drift` returns MISSING for an absent file and UNREADABLE for an unparsable one.\n- `remove_keys` keeps the team's keys and a changed harness key, drops tables left empty, and deletes the file only when nothing is left.\n- Nothing is written by `key_drift`.\nUse `tmp_path` and the existing `conftest.py` of the folder. Extend `test_settings_file_errors.py` with the two new errors: their base, and their cause and action.\n\nInterface (the tests and the code meet on it): src/hscaffold/engine/managed/file/settings/settings.py, class SettingsFile: constructor and existing public methods unchanged (differences, to_text, digest, upgrade, uninstall, key_report). New public sync methods, placed after the existing ones under the public banner:\n- parse(self, path: str, text: str) -> SettingsPart: the harness's part of a rendered file (BOM stripped); SettingsPart(path=path, data=<the JSON object>). Raises SESettingsFileUnparsable when the text is not JSON or not a JSON object.\n- managed_keys(self, harness: Dict[str, JsonValue]) -> List[ManagedKey]: one ManagedKey per leaf, sorted by key. A nested mapping gives dotted keys (a.b.c), a list gives one key per item written <path>[<canonical JSON of the item>] (as differences names them), any other value gives <path>. hash = self.text_file.digest of the UTF-8 canonical JSON of the value (json.dumps sort_keys=True, separators=(\",\", \":\"), ensure_ascii=False); a list item's hash is that of the item.\n- changed_keys(self, current: Dict[str, JsonValue], keys: Sequence[ManagedKey]) -> List[str]: the sorted keys that current lacks or holds with another hash.\n- key_drift(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> DriftReport: a MISSING finding for an absent file, an UNREADABLE finding (detail = the error's cause) for an unreadable or unparsable one, one DRIFTED finding per changed key (detail = the key), no finding otherwise. Never writes.\n- remove_keys(self, path: Path, keys: Sequence[ManagedKey]) -> bool: removes each key whose current value still has its hash (a list item removed from its list), drops the mappings left empty, deletes the file when nothing is left, keeps every other key and every changed harness key; True when the disk changed, False for an absent file. Raises SESettingsFileUnreadable, SESettingsFileUnparsable, SESettingsFileUnwritable.\nProtected hooks a format subclass overrides: _parse_text(self, path: Path, text: str) -> Dict[str, JsonValue] (raises SESettingsFileUnparsable), _load, _merge_dicts, _remove_dicts, and the public to_text.\nImports: SettingsPart from hscaffold.model.engine.managed.settings.part.part, ManagedKey from hscaffold.model.engine.managed.manifest.key.key.\n\nsrc/hscaffold/engine/managed/exception/settings_file_errors.py gains, after the existing ones and as subclasses of SESettingsFileError built with (cause, action), re-exported sorted by hscaffold.engine.managed.exception:\n- SESettingsFileUnsupported: a key-managed path whose suffix is neither .json nor .toml\n- SESettingsSpecUnreadable: the key-managed-files section of app.yaml cannot be read or is not a list of specs",
    "done_when": "`uv run pytest tests/engine/managed/file/settings/settings/test_key.py tests/engine/managed/exception/test_settings_file_errors.py -n 2` collects the tests, which fail only on the missing methods and errors.",
    "interface": "src/hscaffold/engine/managed/file/settings/settings.py, class SettingsFile: constructor and existing public methods unchanged (differences, to_text, digest, upgrade, uninstall, key_report). New public sync methods, placed after the existing ones under the public banner:\n- parse(self, path: str, text: str) -> SettingsPart: the harness's part of a rendered file (BOM stripped); SettingsPart(path=path, data=<the JSON object>). Raises SESettingsFileUnparsable when the text is not JSON or not a JSON object.\n- managed_keys(self, harness: Dict[str, JsonValue]) -> List[ManagedKey]: one ManagedKey per leaf, sorted by key. A nested mapping gives dotted keys (a.b.c), a list gives one key per item written <path>[<canonical JSON of the item>] (as differences names them), any other value gives <path>. hash = self.text_file.digest of the UTF-8 canonical JSON of the value (json.dumps sort_keys=True, separators=(\",\", \":\"), ensure_ascii=False); a list item's hash is that of the item.\n- changed_keys(self, current: Dict[str, JsonValue], keys: Sequence[ManagedKey]) -> List[str]: the sorted keys that current lacks or holds with another hash.\n- key_drift(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> DriftReport: a MISSING finding for an absent file, an UNREADABLE finding (detail = the error's cause) for an unreadable or unparsable one, one DRIFTED finding per changed key (detail = the key), no finding otherwise. Never writes.\n- remove_keys(self, path: Path, keys: Sequence[ManagedKey]) -> bool: removes each key whose current value still has its hash (a list item removed from its list), drops the mappings left empty, deletes the file when nothing is left, keeps every other key and every changed harness key; True when the disk changed, False for an absent file. Raises SESettingsFileUnreadable, SESettingsFileUnparsable, SESettingsFileUnwritable.\nProtected hooks a format subclass overrides: _parse_text(self, path: Path, text: str) -> Dict[str, JsonValue] (raises SESettingsFileUnparsable), _load, _merge_dicts, _remove_dicts, and the public to_text.\nImports: SettingsPart from hscaffold.model.engine.managed.settings.part.part, ManagedKey from hscaffold.model.engine.managed.manifest.key.key.\n\nsrc/hscaffold/engine/managed/exception/settings_file_errors.py gains, after the existing ones and as subclasses of SESettingsFileError built with (cause, action), re-exported sorted by hscaffold.engine.managed.exception:\n- SESettingsFileUnsupported: a key-managed path whose suffix is neither .json nor .toml\n- SESettingsSpecUnreadable: the key-managed-files section of app.yaml cannot be read or is not a list of specs",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of TomlSettingsFile: TOML merged key by key, order and comments kept",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/managed/file/toml/toml/conftest.py",
      "tests/engine/managed/file/toml/toml/test_merge.py",
      "tests/engine/managed/file/toml/toml/test_upgrade.py",
      "tests/engine/managed/file/toml/toml/test_report.py"
    ],
    "brief": "Write the tests of `TomlSettingsFile`, the TOML handler of a key-managed file. They apply REQ-T07-11 criteria 2, 3, 4, 5 and 7 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md) and REQ-T13-03 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md).\n- `conftest.py` holds a `.codex/config.toml` fixture with a team key, a team `[mcp_servers.team]` table, comments and a team key order, plus a harness part of `sandbox_mode`, `approval_policy` and `[mcp_servers.hscaffold]`.\n- `TestTomlMerge`: the merged text keeps every team key in its order with its comments; harness tables are merged and arrays appended; a team value on a harness key gets the harness's value; `tomllib` reads the result back to the merged data; the same bytes on every platform (LF only).\n- `TestTomlUpgrade`: `upgrade` twice writes once, and the second run returns False with no byte changed; `uninstall` and `remove_keys` keep the file while team keys remain and delete it when only harness keys were there; invalid TOML raises `SESettingsFileUnparsable` and writes nothing.\n- `TestTomlReport`: `key_report` and `key_drift` name a changed harness key; `parse` gives a `SettingsPart`; `digest` and `managed_keys` equal the JSON handler's for the same data.\n\nInterface (the tests and the code meet on it): src/hscaffold/engine/managed/file/toml/toml.py: class TomlSettingsFile(SettingsFile), SettingsFile from hscaffold.engine.managed.file.settings.settings.\n- __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None), storing its own logger.\n- The same public methods as SettingsFile with the same signatures: parse(path: str, text: str) -> SettingsPart, differences(current, harness) -> List[str], to_text(data: Dict[str, JsonValue]) -> str, digest(harness) -> str, managed_keys(harness) -> List[ManagedKey], changed_keys(current, keys) -> List[str], upgrade(path: Path, harness: Dict[str, JsonValue]) -> bool, uninstall(path: Path, harness: Dict[str, JsonValue]) -> bool, key_report(root: Path, path: str, harness) -> DriftReport, key_drift(root: Path, path: str, keys: Sequence[ManagedKey]) -> DriftReport, remove_keys(path: Path, keys: Sequence[ManagedKey]) -> bool.\n- The file is TOML, read and written with tomlkit (new runtime dependency tomlkit, MIT): the team's keys keep their order, comments and formatting; a missing harness key is appended after the team's keys of its table; tables are merged key by key, arrays get the missing items appended, any other harness value replaces the team's.\n- harness and current are plain data (tomllib-style dicts, as parse(...).data gives). to_text renders plain data as TOML ending with one line feed. Every written text reads back with tomllib to the merged data.\n- digest and managed_keys hash the same canonical JSON as SettingsFile, so a part gives the same hashes in JSON and TOML.\n- Text tomllib refuses raises SESettingsFileUnparsable(\"<path> is not valid TOML.\", action); read and write failures raise SESettingsFileUnreadable and SESettingsFileUnwritable; nothing is written on a refusal.\n- A second upgrade with the same part returns False and writes nothing.",
    "done_when": "`uv run pytest tests/engine/managed/file/toml -n 2` collects the tests, which fail only because `hscaffold.engine.managed.file.toml.toml` does not exist yet.",
    "interface": "src/hscaffold/engine/managed/file/toml/toml.py: class TomlSettingsFile(SettingsFile), SettingsFile from hscaffold.engine.managed.file.settings.settings.\n- __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None), storing its own logger.\n- The same public methods as SettingsFile with the same signatures: parse(path: str, text: str) -> SettingsPart, differences(current, harness) -> List[str], to_text(data: Dict[str, JsonValue]) -> str, digest(harness) -> str, managed_keys(harness) -> List[ManagedKey], changed_keys(current, keys) -> List[str], upgrade(path: Path, harness: Dict[str, JsonValue]) -> bool, uninstall(path: Path, harness: Dict[str, JsonValue]) -> bool, key_report(root: Path, path: str, harness) -> DriftReport, key_drift(root: Path, path: str, keys: Sequence[ManagedKey]) -> DriftReport, remove_keys(path: Path, keys: Sequence[ManagedKey]) -> bool.\n- The file is TOML, read and written with tomlkit (new runtime dependency tomlkit, MIT): the team's keys keep their order, comments and formatting; a missing harness key is appended after the team's keys of its table; tables are merged key by key, arrays get the missing items appended, any other harness value replaces the team's.\n- harness and current are plain data (tomllib-style dicts, as parse(...).data gives). to_text renders plain data as TOML ending with one line feed. Every written text reads back with tomllib to the merged data.\n- digest and managed_keys hash the same canonical JSON as SettingsFile, so a part gives the same hashes in JSON and TOML.\n- Text tomllib refuses raises SESettingsFileUnparsable(\"<path> is not valid TOML.\", action); read and write failures raise SESettingsFileUnreadable and SESettingsFileUnwritable; nothing is written on a refusal.\n- A second upgrade with the same part returns False and writes nothing.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of KeyManagedFile: the key-managed files catalogue and the JSON or TOML dispatch",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/managed/file/key/key/test_catalog.py",
      "tests/engine/managed/file/key/key/test_dispatch.py",
      "tests/engine/managed/file/key/key/test_lifecycle.py"
    ],
    "brief": "Write the tests of `KeyManagedFile`, the engine's one entry point to key-managed files. It reads the new `key-managed-files` section of app.yaml and hands each path to the JSON or TOML handler. The tests apply REQ-T07-11 criteria 1, 2, 4, 5 and 7 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), REQ-T13-09 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md), REQ-T07-02 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md) and BR-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md).\n- `TestKeyManagedCatalog`: `specs()` lists exactly the eight files of the interface with their format, servers key and tool-list key. The union of `key_managed_paths(AiToolScope.PROJECT)` of the six adapters (Claude, Codex, Gemini, Antigravity, Cursor, OpenCode, from `hscaffold.extension.adapter.ai.<name>.<name>`) equals the paths of `specs()`. `spec()` returns None for a file managed whole.\n- `TestKeyManagedDispatch`: `.toml` goes to `TomlSettingsFile`, `.json` to `SettingsFile`, and anything else raises `SESettingsFileUnsupported`; `part` strips a BOM; `keys` and `digest` are deterministic.\n- `TestKeyManagedLifecycle`: for `.codex/config.toml` and `.mcp.json`, in `tmp_path`, `write` twice writes once and keeps the team's server and key; `drift` names a changed harness key only; `uninstall` keeps the file while team keys remain.\n\nInterface (the tests and the code meet on it): src/hscaffold/engine/managed/file/key/key.py: class KeyManagedFile\n- ClassVar SECTION: str = \"key-managed-files\"\n- __init__(self, json_file: Optional[SettingsFile] = None, toml_file: Optional[TomlSettingsFile] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None); AppConfigFile from hscaffold.core.config.app.file, new instances by default.\nPublic sync methods:\n- specs(self) -> List[SettingsSpec]: the section key-managed-files of app.yaml, in its order, read once. Raises SESettingsSpecUnreadable when the section is missing, unreadable or refused by SettingsSpec.\n- spec(self, path: str) -> Optional[SettingsSpec]: the spec of a path, a backslash read as /, None for a file managed whole.\n- handler(self, path: str) -> SettingsFile: the TomlSettingsFile for a .toml path, the SettingsFile for a .json path. Raises SESettingsFileUnsupported otherwise.\n- part(self, path: str, content: bytes) -> SettingsPart: the harness's part of a render, decoded as UTF-8 with a BOM stripped, through handler(path).parse. Raises SESettingsFileUnparsable, SESettingsFileUnsupported.\n- keys(self, part: SettingsPart) -> List[ManagedKey]\n- digest(self, part: SettingsPart) -> str: the sha256: digest of the part, the manifest entry's hash.\n- write(self, root: Path, part: SettingsPart) -> bool: merges the part into root / part.path (handler.upgrade); True when written.\n- drift(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> DriftReport (handler.key_drift)\n- uninstall(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> bool (handler.remove_keys)\nErrors from hscaffold.engine.managed.exception: SESettingsFileUnsupported, SESettingsSpecUnreadable, SESettingsFileUnparsable, SESettingsFileUnreadable, SESettingsFileUnwritable.\n\nThe app.yaml section it reads (src/hscaffold/conf/app.yaml):\nkey-managed-files:\n  - {path: .mcp.json, format: json, servers: mcpServers}\n  - {path: .claude/settings.json, format: json}\n  - {path: .codex/config.toml, format: toml, servers: mcp_servers, tool-list: enabled_tools}\n  - {path: .gemini/settings.json, format: json, servers: mcpServers}\n  - {path: .agents/mcp_config.json, format: json, servers: mcpServers}\n  - {path: .cursor/mcp.json, format: json, servers: mcpServers}\n  - {path: .grok/config.toml, format: toml, servers: mcp_servers}\n  - {path: opencode.json, format: json, servers: mcp}",
    "done_when": "`uv run pytest tests/engine/managed/file/key -n 2` collects the tests, which fail only because `hscaffold.engine.managed.file.key.key` and the app.yaml section do not exist yet.",
    "interface": "src/hscaffold/engine/managed/file/key/key.py: class KeyManagedFile\n- ClassVar SECTION: str = \"key-managed-files\"\n- __init__(self, json_file: Optional[SettingsFile] = None, toml_file: Optional[TomlSettingsFile] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None); AppConfigFile from hscaffold.core.config.app.file, new instances by default.\nPublic sync methods:\n- specs(self) -> List[SettingsSpec]: the section key-managed-files of app.yaml, in its order, read once. Raises SESettingsSpecUnreadable when the section is missing, unreadable or refused by SettingsSpec.\n- spec(self, path: str) -> Optional[SettingsSpec]: the spec of a path, a backslash read as /, None for a file managed whole.\n- handler(self, path: str) -> SettingsFile: the TomlSettingsFile for a .toml path, the SettingsFile for a .json path. Raises SESettingsFileUnsupported otherwise.\n- part(self, path: str, content: bytes) -> SettingsPart: the harness's part of a render, decoded as UTF-8 with a BOM stripped, through handler(path).parse. Raises SESettingsFileUnparsable, SESettingsFileUnsupported.\n- keys(self, part: SettingsPart) -> List[ManagedKey]\n- digest(self, part: SettingsPart) -> str: the sha256: digest of the part, the manifest entry's hash.\n- write(self, root: Path, part: SettingsPart) -> bool: merges the part into root / part.path (handler.upgrade); True when written.\n- drift(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> DriftReport (handler.key_drift)\n- uninstall(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> bool (handler.remove_keys)\nErrors from hscaffold.engine.managed.exception: SESettingsFileUnsupported, SESettingsSpecUnreadable, SESettingsFileUnparsable, SESettingsFileUnreadable, SESettingsFileUnwritable.\n\nThe app.yaml section it reads (src/hscaffold/conf/app.yaml):\nkey-managed-files:\n  - {path: .mcp.json, format: json, servers: mcpServers}\n  - {path: .claude/settings.json, format: json}\n  - {path: .codex/config.toml, format: toml, servers: mcp_servers, tool-list: enabled_tools}\n  - {path: .gemini/settings.json, format: json, servers: mcpServers}\n  - {path: .agents/mcp_config.json, format: json, servers: mcpServers}\n  - {path: .cursor/mcp.json, format: json, servers: mcpServers}\n  - {path: .grok/config.toml, format: toml, servers: mcp_servers}\n  - {path: opencode.json, format: json, servers: mcp}",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the extend override of a TOML target",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/managed/override/override/test_toml.py"
    ],
    "brief": "Write `TestTomlOverride` for `OverrideFolder` on TOML targets. It applies REQ-T07-11 criterion 6 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md) and I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md).\n- `target_format('.codex/config.toml')` is TOML, and the header of a `.toml` target is `# hscaffold-override: extend`.\n- An extend override is merged key by key: tables merged, arrays appended, a scalar of the override winning. The generated text's comments and key order are kept, and the result reads back with `tomllib`.\n- A replace override of a TOML target is checked to be TOML.\n- Invalid TOML in the override or the target raises `SEOverrideInvalid`, and `merge_all` skips it with its cause.\n- The same inputs give the same bytes.\nUse the fixtures of the parent `conftest.py` and `helpers.py` in `tests/engine/managed/override/override/` where they fit. The file sits there because `override/override/merge/` already holds five files.\n\nInterface (the tests and the code meet on it): src/hscaffold/engine/managed/override/override.py, class OverrideFolder (constructor and public signatures unchanged):\n- new ClassVar TOML_SUFFIXES: FrozenSet[str] = frozenset({\".toml\"})\n- target_format(self, path: str) -> OverrideFormat: OverrideFormat.TOML for a .toml suffix (JSON and YAML as before, TEXT otherwise)\n- header(self, path: str) -> str: \"# hscaffold-override: extend\" for a .toml target (hash comment style; app.yaml comment-styles gains .toml: hash)\n- merge_override(self, generated: str, override: Override) -> str: for an EXTEND override of a TOML target, merges key by key with tomlkit: tables merged, arrays appended (generated items then the override's), the override's value replacing any other value; the generated text's comments and key order are kept; the result ends with one line feed and reads back with tomllib. For a REPLACE or THREE_WAY override of a TOML target, the content is checked to be TOML and returned unchanged.\n- Raises SEOverrideInvalid (\"The override of <path> is not valid TOML.\") when either text is not TOML, or (\"... must be a mapping to extend\") as for JSON and YAML; merge_all records it under skipped with its cause.\nOverrideFormat (hscaffold.model.engine.managed.override.enums) gains TOML = \"toml\".",
    "done_when": "`uv run pytest tests/engine/managed/override/override/test_toml.py -n 2` collects the tests, which fail only on the missing TOML support.",
    "interface": "src/hscaffold/engine/managed/override/override.py, class OverrideFolder (constructor and public signatures unchanged):\n- new ClassVar TOML_SUFFIXES: FrozenSet[str] = frozenset({\".toml\"})\n- target_format(self, path: str) -> OverrideFormat: OverrideFormat.TOML for a .toml suffix (JSON and YAML as before, TEXT otherwise)\n- header(self, path: str) -> str: \"# hscaffold-override: extend\" for a .toml target (hash comment style; app.yaml comment-styles gains .toml: hash)\n- merge_override(self, generated: str, override: Override) -> str: for an EXTEND override of a TOML target, merges key by key with tomlkit: tables merged, arrays appended (generated items then the override's), the override's value replacing any other value; the generated text's comments and key order are kept; the result ends with one line feed and reads back with tomllib. For a REPLACE or THREE_WAY override of a TOML target, the content is checked to be TOML and returned unchanged.\n- Raises SEOverrideInvalid (\"The override of <path> is not valid TOML.\") when either text is not TOML, or (\"... must be a mapping to extend\") as for JSON and YAML; merge_all records it under skipped with its cause.\nOverrideFormat (hscaffold.model.engine.managed.override.enums) gains TOML = \"toml\".",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the MCP server check, its review and its answers file",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/managed/generation/scan/mcp/mcp/conftest.py",
      "tests/engine/managed/generation/scan/mcp/mcp/test_check.py",
      "tests/engine/managed/generation/scan/mcp/mcp/test_servers.py",
      "tests/engine/managed/generation/scan/mcp/mcp/test_review.py",
      "tests/engine/managed/generation/scan/mcp/mcp/test_tool.py",
      "tests/engine/managed/generation/scan/mcp/answer/test_answer.py",
      "tests/engine/managed/generation/scan/mcp/exception/test_mcp_server_errors.py"
    ],
    "brief": "Write the tests of `McpServerCheck` and `McpAnswerFile`. They apply REQ-T13-14 criteria 1 to 8 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md), REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), REQ-T08-06 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md), REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md) and UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md). The tests sit in the sub-folder `scan/mcp/` because `tests/engine/managed/generation/scan/` already holds five files.\n- `test_check.py`: one fixture per finding, parametrised:\n  - each package runner (`npx`, `uvx`, `pipx run`, `bunx`, `docker run`) unpinned, and pinned (`pkg@1.2.3`, `pkg==1.2.3`, `image@sha256:...`);\n  - an `http` and an `https` address;\n  - a literal token in `env`, in `headers` and in `args`, and a `${TOKEN}` reference that passes;\n  - a scan-pattern match;\n  - a server that fetches external content, whose `what` says its results reach agents as untrusted data.\n  `what` never quotes a value.\n- `test_servers.py`: the servers of one fixture file per key-managed file of each adapter (`.mcp.json`, `.codex/config.toml`, `.gemini/settings.json`, `.agents/mcp_config.json`, `.cursor/mcp.json`, `.grok/config.toml`, `opencode.json`, with OpenCode's command list and `environment`).\n- `test_tool.py`: `enabled_tools` for Codex, and a lack for each other file.\n- `test_review.py`: uses a real `TerminalConsole` with scripted input, as the existing scan tests do.\n  - Every server's exact command or address is printed.\n  - Each unanswered finding is asked, then a confirmation.\n  - A recorded answer for an unchanged entry is not asked again, and a changed entry is asked anew.\n  - A credential raises `SEMcpServerCredentialRefused` before anything is returned.\n  - Without a terminal, a warning line is printed per finding and the file is left out.\n  - `review_team` never changes a byte of the team's file.\n- `test_answer.py`: read, save, round trip and `answered`.\n- `test_mcp_server_errors.py`: the family's bases, causes and actions.\n\nInterface (the tests and the code meet on it): src/hscaffold/engine/managed/generation/scan/mcp/mcp.py: class McpServerCheck(TerminalView[McpServer]), TerminalView from hscaffold.core.terminal.output.view.view.\n- ClassVars: SECTION: str = \"mcp-check\"; ANSWER_FROM: str = \"a terminal\"; QUESTION: str = \"Your answer\"; CONFIRM: str = \"Write these MCP servers?\"; LABELS: Dict[McpAnswer, str] = {McpAnswer.ACCEPT: \"Write the server as it is\", McpAnswer.SKIP: \"Leave the file out of this write\"}\n- __init__(self, console: Optional[TerminalConsole] = None, scan: Optional[SafetyScan] = None, key_files: Optional[KeyManagedFile] = None, answers: Optional[McpAnswerFile] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None); new instances by default.\nPublic sync methods:\n- servers(self, path: str, text: str, owner: McpServerOwner) -> List[McpServer]: the entries under the servers key of key_files.spec(path), sorted by name; [] when the path has no spec or no servers key; the field names come from mcp-check.fields; a command given as a list (OpenCode) is split into command and args. Raises SEMcpServerFileUnparsable when the text is not parsable or an entry is not a mapping with a command or a url.\n- check(self, server: McpServer) -> List[McpFinding], sorted by kind then subject:\n  UNPINNED_PACKAGE, subject = the package, when the command (with its first argument for the two-word runners pipx run and docker run) is one of mcp-check.package-runners and the package argument has no exact version (name@1.2.3, name==1.2.3, @scope/name@1.2.3) or image digest (@sha256:...); latest, a range or no version is unpinned;\n  REMOTE_HOST, subject = the host, for a url; NOT_HTTPS, subject = the host, when its scheme is not https;\n  CREDENTIAL, subject = the env name, the header name or args[<n>], for a literal value that a SECRET pattern of the SafetyScan matches, a value matching mcp-check.environment-reference passing;\n  SCAN_PATTERN, subject = the pattern name, for each SafetyScan pattern matching server.shown;\n  EXTERNAL_CONTENT, subject = the server name, when fetches_external, its what saying that the server's results reach agents as untrusted data.\n  what never quotes a value.\n- digest(self, server: McpServer) -> str: sha256: of the canonical JSON of the server's fields.\n- tool_list(self, server: McpServer) -> McpToolList: key = the spec's tool_list and tools = server.enabled_tools when the file has a tool list (enabled_tools for .codex/config.toml); for a file without one and a server with enabled tools, key None and lack = a sentence saying that the tool has no per-server tool list, so every tool of the server is enabled; neither for a server without enabled tools.\n- display(self, server: McpServer) -> None: prints server.shown exactly, then each finding's what and the tool list lack if any.\n- review(self, root: Path, files: Sequence[Tuple[ManagedFile, bytes]]) -> List[Tuple[ManagedFile, bytes]]: for each file of the batch with servers: displays every server; raises SEMcpServerCredentialRefused on a CREDENTIAL finding, before returning anything; in a terminal, asks each finding with no answer recorded for the same server digest, kind and subject (ChoicePrompt over McpAnswer values), records the answers with McpAnswerFile, then asks CONFIRM (ConfirmPrompt, default No) and leaves out the files whose findings were answered SKIP or when the confirmation is No; without a terminal, prints one warning line per unanswered finding and leaves those files out. Returns the batch without the files left out.\n- review_team(self, root: Path, paths: Sequence[str]) -> List[McpFinding]: checks the TEAM servers found on disk in those files, never writing them; in a terminal asks the unanswered findings and records the answers; without a terminal prints a warning line per unanswered finding. Returns every finding.\n\nsrc/hscaffold/engine/managed/generation/scan/mcp/answer/answer.py: class McpAnswerFile\n- ClassVars FOLDER_NAME: str = \".hscaffold\"; FILE_NAME: str = \"mcp-answers.json\"\n- __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None)\n- location(self, root: Path) -> Path: root / .hscaffold / mcp-answers.json\n- read(self, root: Path) -> List[McpAnswerRecord]: [] when absent. Raises SEMcpAnswerFileUnreadable when unreadable or invalid.\n- save(self, root: Path, records: Sequence[McpAnswerRecord]) -> None: writes {\"answers\": [...]} sorted by path, server, kind, subject, indented by 2, ending with a line feed. Raises SEMcpAnswerFileUnwritable.\n- answered(self, records: Sequence[McpAnswerRecord], digest: str, finding: McpFinding) -> Optional[McpAnswer]: the answer recorded for that server digest, path, kind and subject, None otherwise.\n\nsrc/hscaffold/engine/managed/generation/scan/mcp/exception/mcp_server_errors.py, re-exported sorted by hscaffold.engine.managed.generation.scan.mcp.exception: SEMcpServerError(SEError of hscaffold.core.exception) first, then SEMcpAnswerFileUnreadable, SEMcpAnswerFileUnwritable, SEMcpServerCredentialRefused, SEMcpServerFileUnparsable, each built with (cause, action) like SEScanPatternFileUnparsable.\n\nThe app.yaml section it reads (src/hscaffold/conf/app.yaml):\nmcp-check:\n  package-runners: [npx, uvx, pipx run, bunx, docker run]\n  environment-reference: '^(\\$\\{[A-Za-z_][A-Za-z0-9_]*\\}|\\$[A-Za-z_][A-Za-z0-9_]*|\\{env:[A-Za-z_][A-Za-z0-9_]*\\})$'\n  fields:\n    command: [command]\n    args: [args]\n    env: [env, environment]\n    url: [url, httpUrl, serverUrl]\n    headers: [headers, http_headers]\n    enabled-tools: [enabled_tools]",
    "done_when": "`uv run pytest tests/engine/managed/generation/scan/mcp -n 2` collects the tests, which fail only because the MCP check modules do not exist yet.",
    "interface": "src/hscaffold/engine/managed/generation/scan/mcp/mcp.py: class McpServerCheck(TerminalView[McpServer]), TerminalView from hscaffold.core.terminal.output.view.view.\n- ClassVars: SECTION: str = \"mcp-check\"; ANSWER_FROM: str = \"a terminal\"; QUESTION: str = \"Your answer\"; CONFIRM: str = \"Write these MCP servers?\"; LABELS: Dict[McpAnswer, str] = {McpAnswer.ACCEPT: \"Write the server as it is\", McpAnswer.SKIP: \"Leave the file out of this write\"}\n- __init__(self, console: Optional[TerminalConsole] = None, scan: Optional[SafetyScan] = None, key_files: Optional[KeyManagedFile] = None, answers: Optional[McpAnswerFile] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None); new instances by default.\nPublic sync methods:\n- servers(self, path: str, text: str, owner: McpServerOwner) -> List[McpServer]: the entries under the servers key of key_files.spec(path), sorted by name; [] when the path has no spec or no servers key; the field names come from mcp-check.fields; a command given as a list (OpenCode) is split into command and args. Raises SEMcpServerFileUnparsable when the text is not parsable or an entry is not a mapping with a command or a url.\n- check(self, server: McpServer) -> List[McpFinding], sorted by kind then subject:\n  UNPINNED_PACKAGE, subject = the package, when the command (with its first argument for the two-word runners pipx run and docker run) is one of mcp-check.package-runners and the package argument has no exact version (name@1.2.3, name==1.2.3, @scope/name@1.2.3) or image digest (@sha256:...); latest, a range or no version is unpinned;\n  REMOTE_HOST, subject = the host, for a url; NOT_HTTPS, subject = the host, when its scheme is not https;\n  CREDENTIAL, subject = the env name, the header name or args[<n>], for a literal value that a SECRET pattern of the SafetyScan matches, a value matching mcp-check.environment-reference passing;\n  SCAN_PATTERN, subject = the pattern name, for each SafetyScan pattern matching server.shown;\n  EXTERNAL_CONTENT, subject = the server name, when fetches_external, its what saying that the server's results reach agents as untrusted data.\n  what never quotes a value.\n- digest(self, server: McpServer) -> str: sha256: of the canonical JSON of the server's fields.\n- tool_list(self, server: McpServer) -> McpToolList: key = the spec's tool_list and tools = server.enabled_tools when the file has a tool list (enabled_tools for .codex/config.toml); for a file without one and a server with enabled tools, key None and lack = a sentence saying that the tool has no per-server tool list, so every tool of the server is enabled; neither for a server without enabled tools.\n- display(self, server: McpServer) -> None: prints server.shown exactly, then each finding's what and the tool list lack if any.\n- review(self, root: Path, files: Sequence[Tuple[ManagedFile, bytes]]) -> List[Tuple[ManagedFile, bytes]]: for each file of the batch with servers: displays every server; raises SEMcpServerCredentialRefused on a CREDENTIAL finding, before returning anything; in a terminal, asks each finding with no answer recorded for the same server digest, kind and subject (ChoicePrompt over McpAnswer values), records the answers with McpAnswerFile, then asks CONFIRM (ConfirmPrompt, default No) and leaves out the files whose findings were answered SKIP or when the confirmation is No; without a terminal, prints one warning line per unanswered finding and leaves those files out. Returns the batch without the files left out.\n- review_team(self, root: Path, paths: Sequence[str]) -> List[McpFinding]: checks the TEAM servers found on disk in those files, never writing them; in a terminal asks the unanswered findings and records the answers; without a terminal prints a warning line per unanswered finding. Returns every finding.\n\nsrc/hscaffold/engine/managed/generation/scan/mcp/answer/answer.py: class McpAnswerFile\n- ClassVars FOLDER_NAME: str = \".hscaffold\"; FILE_NAME: str = \"mcp-answers.json\"\n- __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None)\n- location(self, root: Path) -> Path: root / .hscaffold / mcp-answers.json\n- read(self, root: Path) -> List[McpAnswerRecord]: [] when absent. Raises SEMcpAnswerFileUnreadable when unreadable or invalid.\n- save(self, root: Path, records: Sequence[McpAnswerRecord]) -> None: writes {\"answers\": [...]} sorted by path, server, kind, subject, indented by 2, ending with a line feed. Raises SEMcpAnswerFileUnwritable.\n- answered(self, records: Sequence[McpAnswerRecord], digest: str, finding: McpFinding) -> Optional[McpAnswer]: the answer recorded for that server digest, path, kind and subject, None otherwise.\n\nsrc/hscaffold/engine/managed/generation/scan/mcp/exception/mcp_server_errors.py, re-exported sorted by hscaffold.engine.managed.generation.scan.mcp.exception: SEMcpServerError(SEError of hscaffold.core.exception) first, then SEMcpAnswerFileUnreadable, SEMcpAnswerFileUnwritable, SEMcpServerCredentialRefused, SEMcpServerFileUnparsable, each built with (cause, action) like SEScanPatternFileUnparsable.\n\nThe app.yaml section it reads (src/hscaffold/conf/app.yaml):\nmcp-check:\n  package-runners: [npx, uvx, pipx run, bunx, docker run]\n  environment-reference: '^(\\$\\{[A-Za-z_][A-Za-z0-9_]*\\}|\\$[A-Za-z_][A-Za-z0-9_]*|\\{env:[A-Za-z_][A-Za-z0-9_]*\\})$'\n  fields:\n    command: [command]\n    args: [args]\n    env: [env, environment]\n    url: [url, httpUrl, serverUrl]\n    headers: [headers, http_headers]\n    enabled-tools: [enabled_tools]",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the key-managed paths of Codex, Cursor and Grok Build, and Antigravity CLI",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/ai/codex/test_scopes.py",
      "tests/extension/adapter/ai/cursor/test_scopes.py",
      "tests/extension/adapter/ai/antigravity/test_scopes.py",
      "tests/extension/adapter/ai/antigravity/surface/test_surfaces.py",
      "tests/extension/adapter/ai/codex/surface/test_surfaces.py",
      "tests/extension/adapter/ai/cursor/surface/test_surfaces.py"
    ],
    "brief": "Extend the existing scope tests of the three adapters so that their key-managed paths hold their MCP and settings files, as REQ-T07-11 criterion 1 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md) and REQ-T13-09's MCP row (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md) state, with the interface of docs/technical/interfaces/ai-tool.md. Replace any assertion that the list is empty.\n- Codex: `['.codex/config.toml']` at project scope.\n- Cursor: `['.cursor/mcp.json', '.grok/config.toml']`.\n- Antigravity: `['.agents/mcp_config.json']` at project scope, and `[]` at global scope.\n- Each path is among the adapter's `files` of its scope.\nThe three folders hold five files already, so only the existing `test_scopes.py` files change.\n\nInterface (the tests and the code meet on it): AiToolAdapter.key_managed_paths(self, scope: AiToolScope) -> List[str] (src/hscaffold/extension/adapter/ai/tool.py), signature unchanged, the paths of KEY_MANAGED_PATHS at the scope (JSON or TOML files merged key by key), raising SEAdapterScopeUnsupported for an undeclared scope.\n- CodexAdapter (src/hscaffold/extension/adapter/ai/codex/codex.py): KEY_MANAGED_PATHS = {AiToolScope.PROJECT: (\".codex/config.toml\",)}\n- CursorAdapter (src/hscaffold/extension/adapter/ai/cursor/cursor.py): KEY_MANAGED_PATHS = {AiToolScope.PROJECT: (\".cursor/mcp.json\", \".grok/config.toml\")}\n- AntigravityAdapter (src/hscaffold/extension/adapter/ai/antigravity/antigravity.py): KEY_MANAGED_PATHS = {AiToolScope.PROJECT: (\".agents/mcp_config.json\",)}; the global scope lists none.",
    "done_when": "`uv run pytest tests/extension/adapter/ai/codex/test_scopes.py tests/extension/adapter/ai/cursor/test_scopes.py tests/extension/adapter/ai/antigravity/test_scopes.py -n 2` fails only on the new key-managed path assertions.",
    "interface": "AiToolAdapter.key_managed_paths(self, scope: AiToolScope) -> List[str] (src/hscaffold/extension/adapter/ai/tool.py), signature unchanged, the paths of KEY_MANAGED_PATHS at the scope (JSON or TOML files merged key by key), raising SEAdapterScopeUnsupported for an undeclared scope.\n- CodexAdapter (src/hscaffold/extension/adapter/ai/codex/codex.py): KEY_MANAGED_PATHS = {AiToolScope.PROJECT: (\".codex/config.toml\",)}\n- CursorAdapter (src/hscaffold/extension/adapter/ai/cursor/cursor.py): KEY_MANAGED_PATHS = {AiToolScope.PROJECT: (\".cursor/mcp.json\", \".grok/config.toml\")}\n- AntigravityAdapter (src/hscaffold/extension/adapter/ai/antigravity/antigravity.py): KEY_MANAGED_PATHS = {AiToolScope.PROJECT: (\".agents/mcp_config.json\",)}; the global scope lists none.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests of Generation writing key-managed files key by key and reviewing MCP servers",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/managed/generation/test_key.py",
      "tests/engine/managed/generation/test_mcp.py"
    ],
    "brief": "Write `TestGenerationKeyManaged` and `TestGenerationMcpReview` for `Generation.generate`, the one writer that install, adoption (UC-F2-07, docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md) and upgrade (UC-F3-01, docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md) use. The tests apply REQ-T07-11 criteria 2, 4 and 8 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), REQ-T13-14 criteria 3, 5 and 8 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n- Key-managed files: a `.codex/config.toml` on disk with a team table and key is merged, not replaced. Its manifest entry has `keys` and the part's digest. A second run changes no file and not the manifest. A file managed whole before keeps every byte the harness did not write. A file not key-managed is written whole as before.\n- MCP review: a credential in a harness server raises `SEMcpServerCredentialRefused` with nothing written and no manifest. An unanswered finding without a terminal leaves the file out of the write and of the manifest. Pass a real `McpServerCheck` built on a non-interactive `TerminalConsole`, as the existing `test_scan.py` does for `SafetyScan`.\n\nInterface (the tests and the code meet on it): src/hscaffold/engine/managed/generation/generation.py, class Generation:\n- __init__(self, scope_root: Path, scope: AiToolScope, engine_version: str, scan: Optional[SafetyScan] = None, key_files: Optional[KeyManagedFile] = None, mcp_check: Optional[McpServerCheck] = None, logger: Optional[Logger] = None); new KeyManagedFile() and McpServerCheck() by default.\n- generate(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest, signature unchanged:\n  - a file whose path key_files.spec gives is merged key by key with the file on disk (key_files.write(scope_root, key_files.part(path, content))) instead of written whole; its ManifestEntry has keys = key_files.keys(part) and hash = key_files.digest(part);\n  - every other file is written whole, its entry with keys = [] as today;\n  - the batch goes through scan.review then mcp_check.review(scope_root, batch) before anything is written, and the files they leave out are neither written nor in the manifest;\n  - SEMcpServerCredentialRefused (hscaffold.engine.managed.generation.scan.mcp.exception) propagates with nothing written;\n  - an unparsable key-managed file raises its SESettingsFileError subclass (hscaffold.engine.managed.exception) before anything is written;\n  - a second run with the same batch changes no file and not the manifest.",
    "done_when": "`uv run pytest tests/engine/managed/generation/test_key.py tests/engine/managed/generation/test_mcp.py -n 2` collects the tests, which fail only on the missing parameters and behaviour.",
    "interface": "src/hscaffold/engine/managed/generation/generation.py, class Generation:\n- __init__(self, scope_root: Path, scope: AiToolScope, engine_version: str, scan: Optional[SafetyScan] = None, key_files: Optional[KeyManagedFile] = None, mcp_check: Optional[McpServerCheck] = None, logger: Optional[Logger] = None); new KeyManagedFile() and McpServerCheck() by default.\n- generate(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest, signature unchanged:\n  - a file whose path key_files.spec gives is merged key by key with the file on disk (key_files.write(scope_root, key_files.part(path, content))) instead of written whole; its ManifestEntry has keys = key_files.keys(part) and hash = key_files.digest(part);\n  - every other file is written whole, its entry with keys = [] as today;\n  - the batch goes through scan.review then mcp_check.review(scope_root, batch) before anything is written, and the files they leave out are neither written nor in the manifest;\n  - SEMcpServerCredentialRefused (hscaffold.engine.managed.generation.scan.mcp.exception) propagates with nothing written;\n  - an unparsable key-managed file raises its SESettingsFileError subclass (hscaffold.engine.managed.exception) before anything is written;\n  - a second run with the same batch changes no file and not the manifest.",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Tests of DriftCheck on key-managed files",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/managed/drift/test_key.py"
    ],
    "brief": "Write `TestDriftCheckKeys` for `DriftCheck` with manifest keys. It applies REQ-T07-11 criteria 4 and 5 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), UC-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md) and REQ-T07-02 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md).\n- A key-managed `.codex/config.toml` and `.mcp.json` with team keys added report no finding.\n- A team value set on a harness key (`sandbox_mode`, a deny entry) is one DRIFTED finding naming the key.\n- A removed file is MISSING.\n- A file without keys is still checked by its whole hash.\nBuild the keys with the real `KeyManagedFile`. Read `src/hscaffold/engine/managed/drift/drift.py` and the folder's `conftest.py` for the existing constructor.\n\nInterface (the tests and the code meet on it): src/hscaffold/engine/managed/drift/drift.py, class DriftCheck: its existing constructor parameters stay in place (root, then the mapping of path to expected hash, then the others), with two new optional parameters inserted just before logger: keys: Optional[Mapping[str, Sequence[ManagedKey]]] = None (the manifest keys of each key-managed path) and key_files: Optional[KeyManagedFile] = None (a new one by default).\n- check(self) -> DriftReport, signature unchanged: a path with a non-empty keys entry is checked by key_files.drift(root, path, keys) (one DRIFTED finding per changed harness key, detail = the key; MISSING; UNREADABLE) and never by its whole-file hash; every other path as today.",
    "done_when": "`uv run pytest tests/engine/managed/drift/test_key.py -n 2` collects the tests, which fail only on the missing keys support.",
    "interface": "src/hscaffold/engine/managed/drift/drift.py, class DriftCheck: its existing constructor parameters stay in place (root, then the mapping of path to expected hash, then the others), with two new optional parameters inserted just before logger: keys: Optional[Mapping[str, Sequence[ManagedKey]]] = None (the manifest keys of each key-managed path) and key_files: Optional[KeyManagedFile] = None (a new one by default).\n- check(self) -> DriftReport, signature unchanged: a path with a non-empty keys entry is checked by key_files.drift(root, path, keys) (one DRIFTED finding per changed harness key, detail = the key; MISSING; UNREADABLE) and never by its whole-file hash; every other path as today.",
    "wave": 1
  },
  {
    "id": "K11",
    "title": "Tests of the upgrade of key-managed files and its key-by-key switch in the preview",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/lifecycle/upgrade/upgrade/key/test_key.py",
      "tests/module/lifecycle/upgrade/preview/test_key.py"
    ],
    "brief": "Write the end-to-end tests of `hscaffold upgrade` on key-managed files. They apply REQ-T07-11 criteria 2, 5 and 8 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), BR-F3-07 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md) and the screen S-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md).\n- `TestUpgradeKeyManaged`, in `upgrade/upgrade/key/` because the folder holds five files: uses the parent `conftest.py` and `helpers.py`, on a project whose `.codex/config.toml` holds a team `[mcp_servers.team]` table, a team key and a comment.\n  - Upgrade twice: both team entries stay with their values and their comment, the harness's keys are written once, and the second run changes nothing.\n  - A team value on `sandbox_mode` gets the harness's value back.\n  - A project whose manifest entry for the file has no keys (managed whole) is shown the switch to key by key, and no byte the harness did not write changes.\n- `TestUpgradePreviewKeySwitch`: `display_key_switch` prints one line per path and nothing for an empty list.\n\nInterface (the tests and the code meet on it): src/hscaffold/module/lifecycle/upgrade/preview/preview.py, class UpgradePreview: new public sync method display_key_switch(self, paths: Sequence[str]) -> None, which prints, for each path in order, one line saying the file is merged key by key from now on and that the team's keys are kept, and prints nothing for an empty sequence.\nsrc/hscaffold/module/lifecycle/upgrade/upgrade.py, class Upgrade: public methods unchanged (upgrade() -> ExitCode, merges, save_missing_bases); the constructor gains key_files: Optional[KeyManagedFile] = None just before logger (a new one by default). For each scope, before the confirmation, the preview shows display_key_switch for the manifest entries with no keys whose path key_files.spec gives; the preview of a key-managed file compares the file on disk with its merged text, never with the bare render; the write goes through Generation, which merges key-managed files key by key.",
    "done_when": "`uv run pytest tests/module/lifecycle/upgrade/upgrade/key tests/module/lifecycle/upgrade/preview/test_key.py -n 2` collects the tests, which fail only on the missing behaviour.",
    "interface": "src/hscaffold/module/lifecycle/upgrade/preview/preview.py, class UpgradePreview: new public sync method display_key_switch(self, paths: Sequence[str]) -> None, which prints, for each path in order, one line saying the file is merged key by key from now on and that the team's keys are kept, and prints nothing for an empty sequence.\nsrc/hscaffold/module/lifecycle/upgrade/upgrade.py, class Upgrade: public methods unchanged (upgrade() -> ExitCode, merges, save_missing_bases); the constructor gains key_files: Optional[KeyManagedFile] = None just before logger (a new one by default). For each scope, before the confirmation, the preview shows display_key_switch for the manifest entries with no keys whose path key_files.spec gives; the preview of a key-managed file compares the file on disk with its merged text, never with the bare render; the write goes through Generation, which merges key-managed files key by key.",
    "wave": 1
  },
  {
    "id": "K12",
    "title": "Tests of the uninstall of key-managed files",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/lifecycle/uninstall/key/test_key.py"
    ],
    "brief": "Write `TestUninstallKeyManaged` in `uninstall/key/`, because `tests/module/lifecycle/uninstall/` holds five files. Use the parent `conftest.py` and `helpers.py`. It applies REQ-T07-11 criterion 7 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), BR-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md) and UC-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md).\n- A `.codex/config.toml` and a `.mcp.json` whose manifest entries have keys and that hold team keys keep the file with only the team's keys.\n- A key-managed file holding only harness keys is removed.\n- A harness key the team changed is shown as drifted and kept unless confirmed.\n- A file without keys is removed whole as before.\n\nInterface (the tests and the code meet on it): src/hscaffold/module/lifecycle/uninstall/uninstall.py, class Uninstall: uninstall(self) -> ExitCode unchanged; the constructor gains key_files: Optional[KeyManagedFile] = None just before logger (a new one by default). For a manifest entry with keys, the drift preview checks it through DriftCheck(..., keys=..., key_files=...), and the removal calls key_files.uninstall(root, entry.path, entry.keys) instead of unlinking the file, which is kept while team keys remain; the entry leaves the manifest either way. A changed harness key is drifted: it is kept unless the person confirms, as for a drifted file. Entries without keys are removed whole as today.",
    "done_when": "`uv run pytest tests/module/lifecycle/uninstall/key -n 2` collects the tests, which fail only on the missing behaviour.",
    "interface": "src/hscaffold/module/lifecycle/uninstall/uninstall.py, class Uninstall: uninstall(self) -> ExitCode unchanged; the constructor gains key_files: Optional[KeyManagedFile] = None just before logger (a new one by default). For a manifest entry with keys, the drift preview checks it through DriftCheck(..., keys=..., key_files=...), and the removal calls key_files.uninstall(root, entry.path, entry.keys) instead of unlinking the file, which is kept while team keys remain; the entry leaves the manifest either way. A changed harness key is drifted: it is kept unless the person confirms, as for a drifted file. Entries without keys are removed whole as today.",
    "wave": 1
  },
  {
    "id": "K13",
    "title": "Tests of doctor checking the team's MCP servers and the key-managed drift",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/lifecycle/doctor/mcp/test_mcp.py"
    ],
    "brief": "Write `TestDoctorMcp` in `doctor/mcp/`, because `tests/module/lifecycle/doctor/` holds five files. Use the parent `conftest.py` and `helpers.py`. It applies REQ-T13-14 criterion 7 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md), REQ-T07-11 criterion 4 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), UC-F3-05 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md) and the screen S-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md).\n- A project whose `.mcp.json` holds a team server started by an unpinned `npx` and an `http` address: each finding is listed in the report with the server's name, without a terminal (CI).\n- The team's file is byte for byte unchanged.\n- A team value on a harness key of a key-managed file is reported as drifted, naming the key.\n- A project with no MCP finding reports none.\n\nInterface (the tests and the code meet on it): src/hscaffold/module/lifecycle/doctor/doctor.py, class Doctor: public methods unchanged (display(diagnostic) and its run method); the constructor gains mcp_check: Optional[McpServerCheck] = None just before logger (a new one by default). For each installed scope, the drift checks pass the manifest keys to DriftCheck (keys = {entry.path: entry.keys for entries with keys}), and the diagnostic adds one warning DoctorCheck per McpFinding that mcp_check.review_team(root, <the key-managed paths of the manifest>) returns, in the section of the drift checks, its detail the finding's what with the server's name and its fix naming the pin, the https address or the environment reference to use; doctor never writes the team's files.",
    "done_when": "`uv run pytest tests/module/lifecycle/doctor/mcp -n 2` collects the tests, which fail only on the missing behaviour.",
    "interface": "src/hscaffold/module/lifecycle/doctor/doctor.py, class Doctor: public methods unchanged (display(diagnostic) and its run method); the constructor gains mcp_check: Optional[McpServerCheck] = None just before logger (a new one by default). For each installed scope, the drift checks pass the manifest keys to DriftCheck (keys = {entry.path: entry.keys for entries with keys}), and the diagnostic adds one warning DoctorCheck per McpFinding that mcp_check.review_team(root, <the key-managed paths of the manifest>) returns, in the section of the drift checks, its detail the finding's what with the server's name and its fix naming the pin, the https address or the environment reference to use; doctor never writes the team's files.",
    "wave": 1
  },
  {
    "id": "K14",
    "title": "MCP models: McpServer, McpFinding, McpAnswerRecord, McpToolList and their enums",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/engine/managed/safety/mcp/__init__.py",
      "src/hscaffold/model/engine/managed/safety/mcp/enums.py",
      "src/hscaffold/model/engine/managed/safety/mcp/server/__init__.py",
      "src/hscaffold/model/engine/managed/safety/mcp/server/server.py",
      "src/hscaffold/model/engine/managed/safety/mcp/server/exception/__init__.py",
      "src/hscaffold/model/engine/managed/safety/mcp/server/exception/mcp_server_exceptions.py",
      "src/hscaffold/model/engine/managed/safety/mcp/finding/__init__.py",
      "src/hscaffold/model/engine/managed/safety/mcp/finding/finding.py",
      "src/hscaffold/model/engine/managed/safety/mcp/finding/exception/__init__.py",
      "src/hscaffold/model/engine/managed/safety/mcp/finding/exception/mcp_finding_exceptions.py",
      "src/hscaffold/model/engine/managed/safety/mcp/answer/__init__.py",
      "src/hscaffold/model/engine/managed/safety/mcp/answer/answer.py",
      "src/hscaffold/model/engine/managed/safety/mcp/answer/exception/__init__.py",
      "src/hscaffold/model/engine/managed/safety/mcp/answer/exception/mcp_answer_record_exceptions.py",
      "src/hscaffold/model/engine/managed/safety/mcp/tool/__init__.py",
      "src/hscaffold/model/engine/managed/safety/mcp/tool/tool.py",
      "src/hscaffold/model/engine/managed/safety/mcp/tool/exception/__init__.py",
      "src/hscaffold/model/engine/managed/safety/mcp/tool/exception/mcp_tool_list_exceptions.py"
    ],
    "brief": "Create the MCP models K01's tests describe, following AGENT.md's Models, Pydantic models and Exceptions sections and the shape of `src/hscaffold/model/engine/managed/safety/scan/finding/`. They apply REQ-T13-14 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md), REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). Models import only `hscaffold.model` and `hscaffold.core.exception`, and never log. Messages follow the exception-and-log-messages skill: `Invalid <field>: {value!r}.` then `Must be ...`, with `# noqa: E501` on the first line.\n\nInterface (the tests and the code meet on it): Models: pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True); every field has Field(description=...) and a @field_validator named validate_<field>, mode=\"before\", raising its own exception; None becomes the default of a field that has one; strings are stripped and an empty one is refused; bool is refused where a list or a mapping is expected and a non-bool is refused for a bool. Model exceptions subclass SEInvalidModelException of hscaffold.core.exception, live in <entity>/exception/<model>_exceptions.py with the base SEInvalid<Model>Exception first, then one SE<Model>Invalid<Field> per field (Field in CamelCase), and are re-exported sorted by <entity>/exception/__init__.py.\n\nsrc/hscaffold/model/engine/managed/safety/mcp/enums.py (each @unique StrEnum, sorted by name):\n- McpAnswer: ACCEPT = \"accept\", SKIP = \"skip\"\n- McpFindingKind: CREDENTIAL = \"credential\", EXTERNAL_CONTENT = \"external-content\", NOT_HTTPS = \"not-https\", REMOTE_HOST = \"remote-host\", SCAN_PATTERN = \"scan-pattern\", UNPINNED_PACKAGE = \"unpinned-package\"\n- McpServerOwner: HARNESS = \"harness\", PACK = \"pack\", TEAM = \"team\"\n\nsrc/hscaffold/model/engine/managed/safety/mcp/server/server.py: class McpServer(BaseModel)\n- name: str (required); path: str (required, the file holding the entry, relative with /, a backslash read as /); owner: McpServerOwner = McpServerOwner.HARNESS; command: Optional[str] = None; args: List[str] = []; env: Dict[str, str] = {}; url: Optional[str] = None; headers: Dict[str, str] = {}; enabled_tools: List[str] = []; fetches_external: bool = False\n- @model_validator(mode=\"after\") validate_target: exactly one of command and url is set, else SEMcpServerNoTarget\n- @property shown -> str: \" \".join([command, *args]) for a command, the url otherwise\n- exceptions (server/exception/mcp_server_exceptions.py): SEInvalidMcpServerException, SEMcpServerInvalidArgs, SEMcpServerInvalidCommand, SEMcpServerInvalidEnabledTools, SEMcpServerInvalidEnv, SEMcpServerInvalidFetchesExternal, SEMcpServerInvalidHeaders, SEMcpServerInvalidName, SEMcpServerInvalidOwner, SEMcpServerInvalidPath, SEMcpServerInvalidUrl, SEMcpServerNoTarget\n\nsrc/hscaffold/model/engine/managed/safety/mcp/finding/finding.py: class McpFinding(BaseModel)\n- server: str; path: str; kind: McpFindingKind; subject: str (the package, host, env or header name, args[<n>], pattern name or server name); what: str (a sentence that never quotes a value), all required\n- @property refused -> bool: kind == McpFindingKind.CREDENTIAL\n- exceptions (finding/exception/mcp_finding_exceptions.py): SEInvalidMcpFindingException, SEMcpFindingInvalidKind, SEMcpFindingInvalidPath, SEMcpFindingInvalidServer, SEMcpFindingInvalidSubject, SEMcpFindingInvalidWhat\n\nsrc/hscaffold/model/engine/managed/safety/mcp/answer/answer.py: class McpAnswerRecord(BaseModel)\n- server: str; path: str; digest: str (fully matches ^sha256:[0-9a-f]{64}$, ClassVar DIGEST_PATTERN); kind: McpFindingKind; subject: str; answer: McpAnswer, all required\n- exceptions (answer/exception/mcp_answer_record_exceptions.py): SEInvalidMcpAnswerRecordException, SEMcpAnswerRecordInvalidAnswer, SEMcpAnswerRecordInvalidDigest, SEMcpAnswerRecordInvalidKind, SEMcpAnswerRecordInvalidPath, SEMcpAnswerRecordInvalidServer, SEMcpAnswerRecordInvalidSubject\n\nsrc/hscaffold/model/engine/managed/safety/mcp/tool/tool.py: class McpToolList(BaseModel)\n- server: str (required); key: Optional[str] = None (the tool's per-server list key, enabled_tools for Codex); tools: List[str] = []; lack: Optional[str] = None (the reported lack sentence)\n- exceptions (tool/exception/mcp_tool_list_exceptions.py): SEInvalidMcpToolListException, SEMcpToolListInvalidKey, SEMcpToolListInvalidLack, SEMcpToolListInvalidServer, SEMcpToolListInvalidTools",
    "done_when": "`uv run pytest tests/model/engine/managed/safety/mcp -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/model/engine/managed/safety/mcp` and `uv run mypy src/hscaffold/model/engine/managed/safety/mcp` pass.",
    "interface": "Models: pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True); every field has Field(description=...) and a @field_validator named validate_<field>, mode=\"before\", raising its own exception; None becomes the default of a field that has one; strings are stripped and an empty one is refused; bool is refused where a list or a mapping is expected and a non-bool is refused for a bool. Model exceptions subclass SEInvalidModelException of hscaffold.core.exception, live in <entity>/exception/<model>_exceptions.py with the base SEInvalid<Model>Exception first, then one SE<Model>Invalid<Field> per field (Field in CamelCase), and are re-exported sorted by <entity>/exception/__init__.py.\n\nsrc/hscaffold/model/engine/managed/safety/mcp/enums.py (each @unique StrEnum, sorted by name):\n- McpAnswer: ACCEPT = \"accept\", SKIP = \"skip\"\n- McpFindingKind: CREDENTIAL = \"credential\", EXTERNAL_CONTENT = \"external-content\", NOT_HTTPS = \"not-https\", REMOTE_HOST = \"remote-host\", SCAN_PATTERN = \"scan-pattern\", UNPINNED_PACKAGE = \"unpinned-package\"\n- McpServerOwner: HARNESS = \"harness\", PACK = \"pack\", TEAM = \"team\"\n\nsrc/hscaffold/model/engine/managed/safety/mcp/server/server.py: class McpServer(BaseModel)\n- name: str (required); path: str (required, the file holding the entry, relative with /, a backslash read as /); owner: McpServerOwner = McpServerOwner.HARNESS; command: Optional[str] = None; args: List[str] = []; env: Dict[str, str] = {}; url: Optional[str] = None; headers: Dict[str, str] = {}; enabled_tools: List[str] = []; fetches_external: bool = False\n- @model_validator(mode=\"after\") validate_target: exactly one of command and url is set, else SEMcpServerNoTarget\n- @property shown -> str: \" \".join([command, *args]) for a command, the url otherwise\n- exceptions (server/exception/mcp_server_exceptions.py): SEInvalidMcpServerException, SEMcpServerInvalidArgs, SEMcpServerInvalidCommand, SEMcpServerInvalidEnabledTools, SEMcpServerInvalidEnv, SEMcpServerInvalidFetchesExternal, SEMcpServerInvalidHeaders, SEMcpServerInvalidName, SEMcpServerInvalidOwner, SEMcpServerInvalidPath, SEMcpServerInvalidUrl, SEMcpServerNoTarget\n\nsrc/hscaffold/model/engine/managed/safety/mcp/finding/finding.py: class McpFinding(BaseModel)\n- server: str; path: str; kind: McpFindingKind; subject: str (the package, host, env or header name, args[<n>], pattern name or server name); what: str (a sentence that never quotes a value), all required\n- @property refused -> bool: kind == McpFindingKind.CREDENTIAL\n- exceptions (finding/exception/mcp_finding_exceptions.py): SEInvalidMcpFindingException, SEMcpFindingInvalidKind, SEMcpFindingInvalidPath, SEMcpFindingInvalidServer, SEMcpFindingInvalidSubject, SEMcpFindingInvalidWhat\n\nsrc/hscaffold/model/engine/managed/safety/mcp/answer/answer.py: class McpAnswerRecord(BaseModel)\n- server: str; path: str; digest: str (fully matches ^sha256:[0-9a-f]{64}$, ClassVar DIGEST_PATTERN); kind: McpFindingKind; subject: str; answer: McpAnswer, all required\n- exceptions (answer/exception/mcp_answer_record_exceptions.py): SEInvalidMcpAnswerRecordException, SEMcpAnswerRecordInvalidAnswer, SEMcpAnswerRecordInvalidDigest, SEMcpAnswerRecordInvalidKind, SEMcpAnswerRecordInvalidPath, SEMcpAnswerRecordInvalidServer, SEMcpAnswerRecordInvalidSubject\n\nsrc/hscaffold/model/engine/managed/safety/mcp/tool/tool.py: class McpToolList(BaseModel)\n- server: str (required); key: Optional[str] = None (the tool's per-server list key, enabled_tools for Codex); tools: List[str] = []; lack: Optional[str] = None (the reported lack sentence)\n- exceptions (tool/exception/mcp_tool_list_exceptions.py): SEInvalidMcpToolListException, SEMcpToolListInvalidKey, SEMcpToolListInvalidLack, SEMcpToolListInvalidServer, SEMcpToolListInvalidTools",
    "wave": 2
  },
  {
    "id": "K15",
    "title": "Settings, manifest-key and override-format models",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/engine/managed/settings/__init__.py",
      "src/hscaffold/model/engine/managed/settings/enums.py",
      "src/hscaffold/model/engine/managed/settings/part/__init__.py",
      "src/hscaffold/model/engine/managed/settings/part/part.py",
      "src/hscaffold/model/engine/managed/settings/part/exception/__init__.py",
      "src/hscaffold/model/engine/managed/settings/part/exception/settings_part_exceptions.py",
      "src/hscaffold/model/engine/managed/settings/spec/__init__.py",
      "src/hscaffold/model/engine/managed/settings/spec/spec.py",
      "src/hscaffold/model/engine/managed/settings/spec/exception/__init__.py",
      "src/hscaffold/model/engine/managed/settings/spec/exception/settings_spec_exceptions.py",
      "src/hscaffold/model/engine/managed/manifest/key/__init__.py",
      "src/hscaffold/model/engine/managed/manifest/key/key.py",
      "src/hscaffold/model/engine/managed/manifest/key/exception/__init__.py",
      "src/hscaffold/model/engine/managed/manifest/key/exception/managed_key_exceptions.py",
      "src/hscaffold/model/engine/managed/manifest/entry/entry.py",
      "src/hscaffold/model/engine/managed/manifest/entry/exception/__init__.py",
      "src/hscaffold/model/engine/managed/manifest/entry/exception/manifest_entry_exceptions.py",
      "src/hscaffold/model/engine/managed/override/enums.py"
    ],
    "brief": "Create `SettingsFormat`, `SettingsPart`, `SettingsSpec` and `ManagedKey`. Add `keys` to `ManifestEntry` and `TOML` to `OverrideFormat`, as K02's tests describe, following AGENT.md's Models, Pydantic models and Exceptions sections. They apply REQ-T07-11 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), REQ-T07-02 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md), I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): an existing manifest without `keys` still reads. Check that every existing `match` on `OverrideFormat` in `src/` still type-checks (`OverrideFolder` gains its TOML branch in K20, so leave `override.py` to it).\n\nInterface (the tests and the code meet on it): Models: pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True); every field has Field(description=...) and a @field_validator named validate_<field>, mode=\"before\", raising its own exception; None becomes the default of a field that has one; strings are stripped and an empty one is refused. Model exceptions subclass SEInvalidModelException of hscaffold.core.exception, live in <entity>/exception/<model>_exceptions.py with the base first, and are re-exported sorted by <entity>/exception/__init__.py.\n\nsrc/hscaffold/model/engine/managed/settings/enums.py: @unique class SettingsFormat(StrEnum): JSON = \"json\", TOML = \"toml\"\n\nsrc/hscaffold/model/engine/managed/settings/part/part.py: class SettingsPart(BaseModel)\n- path: str (required, relative with /, a backslash read as /); data: Dict[str, JsonValue] = {} (a mapping with string keys)\n- exceptions (part/exception/settings_part_exceptions.py): SEInvalidSettingsPartException, SESettingsPartInvalidData, SESettingsPartInvalidPath\n\nsrc/hscaffold/model/engine/managed/settings/spec/spec.py: class SettingsSpec(BaseModel), model_config also populate_by_name=True\n- path: str (required); format: SettingsFormat (required); servers: Optional[str] = None (the key holding the MCP servers); tool_list: Optional[str] = Field(default=None, alias=\"tool-list\") (the per-server tool list key)\n- exceptions (spec/exception/settings_spec_exceptions.py): SEInvalidSettingsSpecException, SESettingsSpecInvalidFormat, SESettingsSpecInvalidPath, SESettingsSpecInvalidServers, SESettingsSpecInvalidToolList\n\nsrc/hscaffold/model/engine/managed/manifest/key/key.py: class ManagedKey(BaseModel)\n- key: str (required, the dotted key, a list item written <path>[<canonical JSON of the item>]); hash: str (required, fully matches ClassVar HASH_PATTERN = r\"^sha256:[0-9a-f]{64}$\")\n- exceptions (key/exception/managed_key_exceptions.py): SEInvalidManagedKeyException, SEManagedKeyInvalidHash, SEManagedKeyInvalidKey\n\nsrc/hscaffold/model/engine/managed/manifest/entry/entry.py: ManifestEntry(ManagedFile) gains keys: List[ManagedKey] = [] (empty for a file managed whole; None becomes []), validated by validate_keys raising SEManifestEntryInvalidKeys, added to manifest_entry_exceptions.py and re-exported.\n\nsrc/hscaffold/model/engine/managed/override/enums.py: OverrideFormat gains TOML = \"toml\" (members sorted: JSON, TEXT, TOML, YAML).",
    "done_when": "`uv run pytest tests/model/engine/managed -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/model/engine/managed` passes.",
    "interface": "Models: pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True); every field has Field(description=...) and a @field_validator named validate_<field>, mode=\"before\", raising its own exception; None becomes the default of a field that has one; strings are stripped and an empty one is refused. Model exceptions subclass SEInvalidModelException of hscaffold.core.exception, live in <entity>/exception/<model>_exceptions.py with the base first, and are re-exported sorted by <entity>/exception/__init__.py.\n\nsrc/hscaffold/model/engine/managed/settings/enums.py: @unique class SettingsFormat(StrEnum): JSON = \"json\", TOML = \"toml\"\n\nsrc/hscaffold/model/engine/managed/settings/part/part.py: class SettingsPart(BaseModel)\n- path: str (required, relative with /, a backslash read as /); data: Dict[str, JsonValue] = {} (a mapping with string keys)\n- exceptions (part/exception/settings_part_exceptions.py): SEInvalidSettingsPartException, SESettingsPartInvalidData, SESettingsPartInvalidPath\n\nsrc/hscaffold/model/engine/managed/settings/spec/spec.py: class SettingsSpec(BaseModel), model_config also populate_by_name=True\n- path: str (required); format: SettingsFormat (required); servers: Optional[str] = None (the key holding the MCP servers); tool_list: Optional[str] = Field(default=None, alias=\"tool-list\") (the per-server tool list key)\n- exceptions (spec/exception/settings_spec_exceptions.py): SEInvalidSettingsSpecException, SESettingsSpecInvalidFormat, SESettingsSpecInvalidPath, SESettingsSpecInvalidServers, SESettingsSpecInvalidToolList\n\nsrc/hscaffold/model/engine/managed/manifest/key/key.py: class ManagedKey(BaseModel)\n- key: str (required, the dotted key, a list item written <path>[<canonical JSON of the item>]); hash: str (required, fully matches ClassVar HASH_PATTERN = r\"^sha256:[0-9a-f]{64}$\")\n- exceptions (key/exception/managed_key_exceptions.py): SEInvalidManagedKeyException, SEManagedKeyInvalidHash, SEManagedKeyInvalidKey\n\nsrc/hscaffold/model/engine/managed/manifest/entry/entry.py: ManifestEntry(ManagedFile) gains keys: List[ManagedKey] = [] (empty for a file managed whole; None becomes []), validated by validate_keys raising SEManifestEntryInvalidKeys, added to manifest_entry_exceptions.py and re-exported.\n\nsrc/hscaffold/model/engine/managed/override/enums.py: OverrideFormat gains TOML = \"toml\" (members sorted: JSON, TEXT, TOML, YAML).",
    "wave": 2
  },
  {
    "id": "K16",
    "title": "The key-managed-files and mcp-check sections of app.yaml, and the TOML comment style",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K07"
    ],
    "files": [
      "src/hscaffold/conf/app.yaml"
    ],
    "brief": "Add the data the key-by-key merge and the MCP check read to `src/hscaffold/conf/app.yaml`, one section per catalogue (AGENT.md, Data names, D38): `key-managed-files` and `mcp-check` exactly as below, each with a one-line comment naming the class that reads it, as the other sections have. Also add `.toml: hash` to `comment-styles`, in sorted order. The sections apply REQ-T07-11 criterion 1 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), REQ-T13-09's MCP row (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md) and REQ-T13-14 criteria 1 to 3 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md).\n\n```yaml\n# The files merged key by key with the team's keys, each with the key of its MCP servers (KeyManagedFile).\nkey-managed-files:\n  - {path: .mcp.json, format: json, servers: mcpServers}\n  - {path: .claude/settings.json, format: json}\n  - {path: .codex/config.toml, format: toml, servers: mcp_servers, tool-list: enabled_tools}\n  - {path: .gemini/settings.json, format: json, servers: mcpServers}\n  - {path: .agents/mcp_config.json, format: json, servers: mcpServers}\n  - {path: .cursor/mcp.json, format: json, servers: mcpServers}\n  - {path: .grok/config.toml, format: toml, servers: mcp_servers}\n  - {path: opencode.json, format: json, servers: mcp}\n\n# The package runners, field names and environment references of an MCP server entry (McpServerCheck).\nmcp-check:\n  package-runners: [npx, uvx, pipx run, bunx, docker run]\n  environment-reference: '^(\\$\\{[A-Za-z_][A-Za-z0-9_]*\\}|\\$[A-Za-z_][A-Za-z0-9_]*|\\{env:[A-Za-z_][A-Za-z0-9_]*\\})$'\n  fields:\n    command: [command]\n    args: [args]\n    env: [env, environment]\n    url: [url, httpUrl, serverUrl]\n    headers: [headers, http_headers]\n    enabled-tools: [enabled_tools]\n```\nChange no other section.",
    "done_when": "`python3 -c \"import yaml; d=yaml.safe_load(open('src/hscaffold/conf/app.yaml', encoding='utf-8')); assert len(d['key-managed-files'])==8 and 'mcp-check' in d and d['comment-styles']['.toml']=='hash'\"` passes, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "",
    "wave": 2
  },
  {
    "id": "K22",
    "title": "Key-managed paths of Codex, Cursor and Grok Build, and Antigravity CLI",
    "agent": "implementer",
    "depends_on": [
      "K08"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/codex/codex.py",
      "src/hscaffold/extension/adapter/ai/cursor/cursor.py",
      "src/hscaffold/extension/adapter/ai/antigravity/antigravity.py",
      "src/hscaffold/extension/adapter/ai/tool.py"
    ],
    "brief": "Declare `KEY_MANAGED_PATHS` in the three adapters, as REQ-T07-11 criterion 1 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md) and REQ-T13-09's MCP row (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md) state, with the interface of docs/technical/interfaces/ai-tool.md.\n- Add the class variable and its `Attributes:` line to each adapter.\n- Fix the `Notes:` that say Codex's `config.toml` is wholly managed and that Antigravity has no key-managed file (its user settings stay never a target).\n- In `tool.py`, change only the docstrings of `KEY_MANAGED_PATHS` and `key_managed_paths` to say JSON or TOML files.\nAn adapter writes no file (its Notes).\n\nInterface (the tests and the code meet on it): AiToolAdapter.key_managed_paths(self, scope: AiToolScope) -> List[str] (src/hscaffold/extension/adapter/ai/tool.py), signature unchanged, the paths of KEY_MANAGED_PATHS at the scope (JSON or TOML files merged key by key), raising SEAdapterScopeUnsupported for an undeclared scope.\n- CodexAdapter (src/hscaffold/extension/adapter/ai/codex/codex.py): KEY_MANAGED_PATHS = {AiToolScope.PROJECT: (\".codex/config.toml\",)}\n- CursorAdapter (src/hscaffold/extension/adapter/ai/cursor/cursor.py): KEY_MANAGED_PATHS = {AiToolScope.PROJECT: (\".cursor/mcp.json\", \".grok/config.toml\")}\n- AntigravityAdapter (src/hscaffold/extension/adapter/ai/antigravity/antigravity.py): KEY_MANAGED_PATHS = {AiToolScope.PROJECT: (\".agents/mcp_config.json\",)}; the global scope lists none.",
    "done_when": "`uv run pytest tests/extension/adapter/ai/codex tests/extension/adapter/ai/cursor tests/extension/adapter/ai/antigravity -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run mypy src/hscaffold/extension/adapter/ai` passes.",
    "interface": "AiToolAdapter.key_managed_paths(self, scope: AiToolScope) -> List[str] (src/hscaffold/extension/adapter/ai/tool.py), signature unchanged, the paths of KEY_MANAGED_PATHS at the scope (JSON or TOML files merged key by key), raising SEAdapterScopeUnsupported for an undeclared scope.\n- CodexAdapter (src/hscaffold/extension/adapter/ai/codex/codex.py): KEY_MANAGED_PATHS = {AiToolScope.PROJECT: (\".codex/config.toml\",)}\n- CursorAdapter (src/hscaffold/extension/adapter/ai/cursor/cursor.py): KEY_MANAGED_PATHS = {AiToolScope.PROJECT: (\".cursor/mcp.json\", \".grok/config.toml\")}\n- AntigravityAdapter (src/hscaffold/extension/adapter/ai/antigravity/antigravity.py): KEY_MANAGED_PATHS = {AiToolScope.PROJECT: (\".agents/mcp_config.json\",)}; the global scope lists none.",
    "wave": 2
  },
  {
    "id": "K17",
    "title": "SettingsFile: key hashes, key drift and key removal",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K15"
    ],
    "files": [
      "src/hscaffold/engine/managed/file/settings/settings.py",
      "src/hscaffold/engine/managed/exception/settings_file_errors.py",
      "src/hscaffold/engine/managed/exception/__init__.py"
    ],
    "brief": "Extend the JSON `SettingsFile` with the methods of the interface. Split its parsing into the protected hooks the TOML subclass overrides, and add the two errors. This applies REQ-T07-11 criteria 4, 5 and 7 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), REQ-T13-03 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md), REQ-T07-02 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md) and BR-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md).\n- Keep every existing behaviour and test green.\n- Never log a settings value, only paths, key names and counts.\n- Follow AGENT.md's banners, docstrings, logging and messages rules.\n\nInterface (the tests and the code meet on it): src/hscaffold/engine/managed/file/settings/settings.py, class SettingsFile: constructor and existing public methods unchanged (differences, to_text, digest, upgrade, uninstall, key_report). New public sync methods, placed after the existing ones under the public banner:\n- parse(self, path: str, text: str) -> SettingsPart: the harness's part of a rendered file (BOM stripped); SettingsPart(path=path, data=<the JSON object>). Raises SESettingsFileUnparsable when the text is not JSON or not a JSON object.\n- managed_keys(self, harness: Dict[str, JsonValue]) -> List[ManagedKey]: one ManagedKey per leaf, sorted by key. A nested mapping gives dotted keys (a.b.c), a list gives one key per item written <path>[<canonical JSON of the item>] (as differences names them), any other value gives <path>. hash = self.text_file.digest of the UTF-8 canonical JSON of the value (json.dumps sort_keys=True, separators=(\",\", \":\"), ensure_ascii=False); a list item's hash is that of the item.\n- changed_keys(self, current: Dict[str, JsonValue], keys: Sequence[ManagedKey]) -> List[str]: the sorted keys that current lacks or holds with another hash.\n- key_drift(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> DriftReport: a MISSING finding for an absent file, an UNREADABLE finding (detail = the error's cause) for an unreadable or unparsable one, one DRIFTED finding per changed key (detail = the key), no finding otherwise. Never writes.\n- remove_keys(self, path: Path, keys: Sequence[ManagedKey]) -> bool: removes each key whose current value still has its hash (a list item removed from its list), drops the mappings left empty, deletes the file when nothing is left, keeps every other key and every changed harness key; True when the disk changed, False for an absent file. Raises SESettingsFileUnreadable, SESettingsFileUnparsable, SESettingsFileUnwritable.\nProtected hooks a format subclass overrides: _parse_text(self, path: Path, text: str) -> Dict[str, JsonValue] (raises SESettingsFileUnparsable), _load, _merge_dicts, _remove_dicts, and the public to_text.\nImports: SettingsPart from hscaffold.model.engine.managed.settings.part.part, ManagedKey from hscaffold.model.engine.managed.manifest.key.key.\n\nsrc/hscaffold/engine/managed/exception/settings_file_errors.py gains, after the existing ones and as subclasses of SESettingsFileError built with (cause, action), re-exported sorted by hscaffold.engine.managed.exception:\n- SESettingsFileUnsupported: a key-managed path whose suffix is neither .json nor .toml\n- SESettingsSpecUnreadable: the key-managed-files section of app.yaml cannot be read or is not a list of specs",
    "done_when": "`uv run pytest tests/engine/managed/file/settings tests/engine/managed/exception -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/engine/managed` and `uv run mypy src/hscaffold/engine/managed/file/settings` pass.",
    "interface": "src/hscaffold/engine/managed/file/settings/settings.py, class SettingsFile: constructor and existing public methods unchanged (differences, to_text, digest, upgrade, uninstall, key_report). New public sync methods, placed after the existing ones under the public banner:\n- parse(self, path: str, text: str) -> SettingsPart: the harness's part of a rendered file (BOM stripped); SettingsPart(path=path, data=<the JSON object>). Raises SESettingsFileUnparsable when the text is not JSON or not a JSON object.\n- managed_keys(self, harness: Dict[str, JsonValue]) -> List[ManagedKey]: one ManagedKey per leaf, sorted by key. A nested mapping gives dotted keys (a.b.c), a list gives one key per item written <path>[<canonical JSON of the item>] (as differences names them), any other value gives <path>. hash = self.text_file.digest of the UTF-8 canonical JSON of the value (json.dumps sort_keys=True, separators=(\",\", \":\"), ensure_ascii=False); a list item's hash is that of the item.\n- changed_keys(self, current: Dict[str, JsonValue], keys: Sequence[ManagedKey]) -> List[str]: the sorted keys that current lacks or holds with another hash.\n- key_drift(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> DriftReport: a MISSING finding for an absent file, an UNREADABLE finding (detail = the error's cause) for an unreadable or unparsable one, one DRIFTED finding per changed key (detail = the key), no finding otherwise. Never writes.\n- remove_keys(self, path: Path, keys: Sequence[ManagedKey]) -> bool: removes each key whose current value still has its hash (a list item removed from its list), drops the mappings left empty, deletes the file when nothing is left, keeps every other key and every changed harness key; True when the disk changed, False for an absent file. Raises SESettingsFileUnreadable, SESettingsFileUnparsable, SESettingsFileUnwritable.\nProtected hooks a format subclass overrides: _parse_text(self, path: Path, text: str) -> Dict[str, JsonValue] (raises SESettingsFileUnparsable), _load, _merge_dicts, _remove_dicts, and the public to_text.\nImports: SettingsPart from hscaffold.model.engine.managed.settings.part.part, ManagedKey from hscaffold.model.engine.managed.manifest.key.key.\n\nsrc/hscaffold/engine/managed/exception/settings_file_errors.py gains, after the existing ones and as subclasses of SESettingsFileError built with (cause, action), re-exported sorted by hscaffold.engine.managed.exception:\n- SESettingsFileUnsupported: a key-managed path whose suffix is neither .json nor .toml\n- SESettingsSpecUnreadable: the key-managed-files section of app.yaml cannot be read or is not a list of specs",
    "wave": 3
  },
  {
    "id": "K29",
    "title": "READMEs of model/engine/managed and model",
    "agent": "doc-writer",
    "depends_on": [
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/model/engine/managed/README.md",
      "src/hscaffold/model/README.md"
    ],
    "brief": "Update the README of `src/hscaffold/model/engine/managed/` with the readme skill's shape.\n- Cover the new models: `McpServer`, `McpFinding`, `McpAnswerRecord`, `McpToolList` and their enums in `safety/mcp/`; `SettingsFormat`, `SettingsPart` and `SettingsSpec` in `settings/`; `ManagedKey` and `ManifestEntry.keys` in `manifest/`; `OverrideFormat.TOML`.\n- Update its tables, its folder tree, its Mermaid diagram and its prose.\n- Update `src/hscaffold/model/README.md` where it lists these folders.\nThe pages applied are REQ-T07-11 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), REQ-T13-14 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md) and REQ-T07-02 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md). Draw no graph (TKT-29).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/engine/managed` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model` print nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K30",
    "title": "READMEs of the Codex, Cursor and Antigravity adapters, and the AI tool interface page",
    "agent": "doc-writer",
    "depends_on": [
      "K22"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/codex/README.md",
      "src/hscaffold/extension/adapter/ai/cursor/README.md",
      "src/hscaffold/extension/adapter/ai/antigravity/README.md",
      "src/hscaffold/extension/adapter/ai/README.md",
      "src/hscaffold/extension/adapter/README.md",
      "src/hscaffold/extension/README.md",
      "docs/technical/interfaces/ai-tool.md"
    ],
    "brief": "Update the three adapters' READMEs. Codex's no longer says `config.toml` is wholly managed: it is key-managed. Cursor lists `.cursor/mcp.json` and `.grok/config.toml`. Antigravity lists `.agents/mcp_config.json`. Then update the AI adapters README (`key_managed_paths` returns JSON or TOML files), the adapter and extension READMEs where they mention it, and the `key_managed_paths` row of docs/technical/interfaces/ai-tool.md. This applies REQ-T07-11 criterion 1 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md) and REQ-T13-09 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md). Follow the readme skill's shape and draw no graph (TKT-29).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder <folder>` prints nothing for each of src/hscaffold/extension/adapter/ai/codex, src/hscaffold/extension/adapter/ai/cursor, src/hscaffold/extension/adapter/ai/antigravity, src/hscaffold/extension/adapter/ai, src/hscaffold/extension/adapter and src/hscaffold/extension.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K18",
    "title": "TomlSettingsFile with tomlkit, and the tomlkit dependency",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K17"
    ],
    "files": [
      "src/hscaffold/engine/managed/file/toml/__init__.py",
      "src/hscaffold/engine/managed/file/toml/toml.py",
      "pyproject.toml",
      "uv.lock",
      "tests/contract/language/pack/test_failures.py"
    ],
    "brief": "Create `TomlSettingsFile`, the TOML handler of a key-managed file, as a subclass of `SettingsFile`. It overrides only the protected hooks (`_load`, `_parse_text`, `_merge_dicts`, `_remove_dicts`) and `to_text`/`parse`, working on tomlkit documents so that the team's keys keep their order, comments and formatting. Add `tomlkit` to `[project].dependencies` of `pyproject.toml` with `uv add tomlkit`, which updates `uv.lock` in the same task (LV-P0-02). tomlkit is MIT, which the page docs/specs/05-non-functional/licences-of-dependencies.md allows. Check it there before adding it, and record it in your result. The task applies REQ-T07-11 criteria 2, 3, 5 and 7 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md) and REQ-T13-03 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md).\n- Read with `tomllib` to validate, write LF only so the bytes are the same on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md), and never log a value.\n- The file name `toml.py` inside the folder `toml` is allowed by AGENT.md's File names. Import tomlkit absolutely.\n\nInterface (the tests and the code meet on it): src/hscaffold/engine/managed/file/toml/toml.py: class TomlSettingsFile(SettingsFile), SettingsFile from hscaffold.engine.managed.file.settings.settings.\n- __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None), storing its own logger.\n- The same public methods as SettingsFile with the same signatures: parse(path: str, text: str) -> SettingsPart, differences(current, harness) -> List[str], to_text(data: Dict[str, JsonValue]) -> str, digest(harness) -> str, managed_keys(harness) -> List[ManagedKey], changed_keys(current, keys) -> List[str], upgrade(path: Path, harness: Dict[str, JsonValue]) -> bool, uninstall(path: Path, harness: Dict[str, JsonValue]) -> bool, key_report(root: Path, path: str, harness) -> DriftReport, key_drift(root: Path, path: str, keys: Sequence[ManagedKey]) -> DriftReport, remove_keys(path: Path, keys: Sequence[ManagedKey]) -> bool.\n- The file is TOML, read and written with tomlkit (new runtime dependency tomlkit, MIT): the team's keys keep their order, comments and formatting; a missing harness key is appended after the team's keys of its table; tables are merged key by key, arrays get the missing items appended, any other harness value replaces the team's.\n- harness and current are plain data (tomllib-style dicts, as parse(...).data gives). to_text renders plain data as TOML ending with one line feed. Every written text reads back with tomllib to the merged data.\n- digest and managed_keys hash the same canonical JSON as SettingsFile, so a part gives the same hashes in JSON and TOML.\n- Text tomllib refuses raises SESettingsFileUnparsable(\"<path> is not valid TOML.\", action); read and write failures raise SESettingsFileUnreadable and SESettingsFileUnwritable; nothing is written on a refusal.\n- A second upgrade with the same part returns False and writes nothing.",
    "done_when": "`uv run pytest tests/engine/managed/file -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/engine/managed/file` and `uv run mypy src/hscaffold/engine/managed/file` pass; `uv lock --check` passes.",
    "interface": "src/hscaffold/engine/managed/file/toml/toml.py: class TomlSettingsFile(SettingsFile), SettingsFile from hscaffold.engine.managed.file.settings.settings.\n- __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None), storing its own logger.\n- The same public methods as SettingsFile with the same signatures: parse(path: str, text: str) -> SettingsPart, differences(current, harness) -> List[str], to_text(data: Dict[str, JsonValue]) -> str, digest(harness) -> str, managed_keys(harness) -> List[ManagedKey], changed_keys(current, keys) -> List[str], upgrade(path: Path, harness: Dict[str, JsonValue]) -> bool, uninstall(path: Path, harness: Dict[str, JsonValue]) -> bool, key_report(root: Path, path: str, harness) -> DriftReport, key_drift(root: Path, path: str, keys: Sequence[ManagedKey]) -> DriftReport, remove_keys(path: Path, keys: Sequence[ManagedKey]) -> bool.\n- The file is TOML, read and written with tomlkit (new runtime dependency tomlkit, MIT): the team's keys keep their order, comments and formatting; a missing harness key is appended after the team's keys of its table; tables are merged key by key, arrays get the missing items appended, any other harness value replaces the team's.\n- harness and current are plain data (tomllib-style dicts, as parse(...).data gives). to_text renders plain data as TOML ending with one line feed. Every written text reads back with tomllib to the merged data.\n- digest and managed_keys hash the same canonical JSON as SettingsFile, so a part gives the same hashes in JSON and TOML.\n- Text tomllib refuses raises SESettingsFileUnparsable(\"<path> is not valid TOML.\", action); read and write failures raise SESettingsFileUnreadable and SESettingsFileUnwritable; nothing is written on a refusal.\n- A second upgrade with the same part returns False and writes nothing.",
    "wave": 4
  },
  {
    "id": "K19",
    "title": "KeyManagedFile: the catalogue of key-managed files and the JSON or TOML dispatch",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K16",
      "K18"
    ],
    "files": [
      "src/hscaffold/engine/managed/file/key/__init__.py",
      "src/hscaffold/engine/managed/file/key/key.py"
    ],
    "brief": "Create `KeyManagedFile`, the one engine entry point to key-managed files used by Generation, DriftCheck, Upgrade, Uninstall and the MCP check. It reads the `key-managed-files` section of app.yaml through `AppConfigFile.section` (as `OverrideFolder` reads `comment-styles`), builds `SettingsSpec`s with `model_validate`, and dispatches by suffix to `SettingsFile` or `TomlSettingsFile`. It applies REQ-T07-11 criteria 1, 2, 4 and 7 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md) and REQ-T13-09 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md). Log at ERROR before each raise, never a value.\n\nInterface (the tests and the code meet on it): src/hscaffold/engine/managed/file/key/key.py: class KeyManagedFile\n- ClassVar SECTION: str = \"key-managed-files\"\n- __init__(self, json_file: Optional[SettingsFile] = None, toml_file: Optional[TomlSettingsFile] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None); AppConfigFile from hscaffold.core.config.app.file, new instances by default.\nPublic sync methods:\n- specs(self) -> List[SettingsSpec]: the section key-managed-files of app.yaml, in its order, read once. Raises SESettingsSpecUnreadable when the section is missing, unreadable or refused by SettingsSpec.\n- spec(self, path: str) -> Optional[SettingsSpec]: the spec of a path, a backslash read as /, None for a file managed whole.\n- handler(self, path: str) -> SettingsFile: the TomlSettingsFile for a .toml path, the SettingsFile for a .json path. Raises SESettingsFileUnsupported otherwise.\n- part(self, path: str, content: bytes) -> SettingsPart: the harness's part of a render, decoded as UTF-8 with a BOM stripped, through handler(path).parse. Raises SESettingsFileUnparsable, SESettingsFileUnsupported.\n- keys(self, part: SettingsPart) -> List[ManagedKey]\n- digest(self, part: SettingsPart) -> str: the sha256: digest of the part, the manifest entry's hash.\n- write(self, root: Path, part: SettingsPart) -> bool: merges the part into root / part.path (handler.upgrade); True when written.\n- drift(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> DriftReport (handler.key_drift)\n- uninstall(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> bool (handler.remove_keys)\nErrors from hscaffold.engine.managed.exception: SESettingsFileUnsupported, SESettingsSpecUnreadable, SESettingsFileUnparsable, SESettingsFileUnreadable, SESettingsFileUnwritable.\n\nThe app.yaml section it reads (src/hscaffold/conf/app.yaml):\nkey-managed-files:\n  - {path: .mcp.json, format: json, servers: mcpServers}\n  - {path: .claude/settings.json, format: json}\n  - {path: .codex/config.toml, format: toml, servers: mcp_servers, tool-list: enabled_tools}\n  - {path: .gemini/settings.json, format: json, servers: mcpServers}\n  - {path: .agents/mcp_config.json, format: json, servers: mcpServers}\n  - {path: .cursor/mcp.json, format: json, servers: mcpServers}\n  - {path: .grok/config.toml, format: toml, servers: mcp_servers}\n  - {path: opencode.json, format: json, servers: mcp}",
    "done_when": "`uv run pytest tests/engine/managed/file/key -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/engine/managed/file/key` and `uv run mypy src/hscaffold/engine/managed/file/key` pass.",
    "interface": "src/hscaffold/engine/managed/file/key/key.py: class KeyManagedFile\n- ClassVar SECTION: str = \"key-managed-files\"\n- __init__(self, json_file: Optional[SettingsFile] = None, toml_file: Optional[TomlSettingsFile] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None); AppConfigFile from hscaffold.core.config.app.file, new instances by default.\nPublic sync methods:\n- specs(self) -> List[SettingsSpec]: the section key-managed-files of app.yaml, in its order, read once. Raises SESettingsSpecUnreadable when the section is missing, unreadable or refused by SettingsSpec.\n- spec(self, path: str) -> Optional[SettingsSpec]: the spec of a path, a backslash read as /, None for a file managed whole.\n- handler(self, path: str) -> SettingsFile: the TomlSettingsFile for a .toml path, the SettingsFile for a .json path. Raises SESettingsFileUnsupported otherwise.\n- part(self, path: str, content: bytes) -> SettingsPart: the harness's part of a render, decoded as UTF-8 with a BOM stripped, through handler(path).parse. Raises SESettingsFileUnparsable, SESettingsFileUnsupported.\n- keys(self, part: SettingsPart) -> List[ManagedKey]\n- digest(self, part: SettingsPart) -> str: the sha256: digest of the part, the manifest entry's hash.\n- write(self, root: Path, part: SettingsPart) -> bool: merges the part into root / part.path (handler.upgrade); True when written.\n- drift(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> DriftReport (handler.key_drift)\n- uninstall(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> bool (handler.remove_keys)\nErrors from hscaffold.engine.managed.exception: SESettingsFileUnsupported, SESettingsSpecUnreadable, SESettingsFileUnparsable, SESettingsFileUnreadable, SESettingsFileUnwritable.\n\nThe app.yaml section it reads (src/hscaffold/conf/app.yaml):\nkey-managed-files:\n  - {path: .mcp.json, format: json, servers: mcpServers}\n  - {path: .claude/settings.json, format: json}\n  - {path: .codex/config.toml, format: toml, servers: mcp_servers, tool-list: enabled_tools}\n  - {path: .gemini/settings.json, format: json, servers: mcpServers}\n  - {path: .agents/mcp_config.json, format: json, servers: mcpServers}\n  - {path: .cursor/mcp.json, format: json, servers: mcpServers}\n  - {path: .grok/config.toml, format: toml, servers: mcp_servers}\n  - {path: opencode.json, format: json, servers: mcp}",
    "wave": 5
  },
  {
    "id": "K20",
    "title": "OverrideFolder: the extend override of a TOML target merged key by key",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K15",
      "K18"
    ],
    "files": [
      "src/hscaffold/engine/managed/override/override.py"
    ],
    "brief": "Add TOML to `OverrideFolder`: `TOML_SUFFIXES`, the TOML branch of `target_format`, `_load_toml` (tomllib, `SEOverrideInvalid` on error), `_merge_toml` (tomlkit, keeping the generated text's comments and order, tables merged and arrays appended as `_deep_merge` does), and the TOML case of `_replace` and of `merge_override`'s `match`. This applies REQ-T07-11 criterion 6 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md) and I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md). The roadmap row names `override/merge/`, but the extend merge lives in `override/override.py`, which this task changes. Keep the class's Notes (read only, no content logged, same inputs same bytes) and update its Attributes.\n\nInterface (the tests and the code meet on it): src/hscaffold/engine/managed/override/override.py, class OverrideFolder (constructor and public signatures unchanged):\n- new ClassVar TOML_SUFFIXES: FrozenSet[str] = frozenset({\".toml\"})\n- target_format(self, path: str) -> OverrideFormat: OverrideFormat.TOML for a .toml suffix (JSON and YAML as before, TEXT otherwise)\n- header(self, path: str) -> str: \"# hscaffold-override: extend\" for a .toml target (hash comment style; app.yaml comment-styles gains .toml: hash)\n- merge_override(self, generated: str, override: Override) -> str: for an EXTEND override of a TOML target, merges key by key with tomlkit: tables merged, arrays appended (generated items then the override's), the override's value replacing any other value; the generated text's comments and key order are kept; the result ends with one line feed and reads back with tomllib. For a REPLACE or THREE_WAY override of a TOML target, the content is checked to be TOML and returned unchanged.\n- Raises SEOverrideInvalid (\"The override of <path> is not valid TOML.\") when either text is not TOML, or (\"... must be a mapping to extend\") as for JSON and YAML; merge_all records it under skipped with its cause.\nOverrideFormat (hscaffold.model.engine.managed.override.enums) gains TOML = \"toml\".",
    "done_when": "`uv run pytest tests/engine/managed/override -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/engine/managed/override` and `uv run mypy src/hscaffold/engine/managed/override` pass.",
    "interface": "src/hscaffold/engine/managed/override/override.py, class OverrideFolder (constructor and public signatures unchanged):\n- new ClassVar TOML_SUFFIXES: FrozenSet[str] = frozenset({\".toml\"})\n- target_format(self, path: str) -> OverrideFormat: OverrideFormat.TOML for a .toml suffix (JSON and YAML as before, TEXT otherwise)\n- header(self, path: str) -> str: \"# hscaffold-override: extend\" for a .toml target (hash comment style; app.yaml comment-styles gains .toml: hash)\n- merge_override(self, generated: str, override: Override) -> str: for an EXTEND override of a TOML target, merges key by key with tomlkit: tables merged, arrays appended (generated items then the override's), the override's value replacing any other value; the generated text's comments and key order are kept; the result ends with one line feed and reads back with tomllib. For a REPLACE or THREE_WAY override of a TOML target, the content is checked to be TOML and returned unchanged.\n- Raises SEOverrideInvalid (\"The override of <path> is not valid TOML.\") when either text is not TOML, or (\"... must be a mapping to extend\") as for JSON and YAML; merge_all records it under skipped with its cause.\nOverrideFormat (hscaffold.model.engine.managed.override.enums) gains TOML = \"toml\".",
    "wave": 5
  },
  {
    "id": "K21",
    "title": "McpServerCheck, McpAnswerFile and the MCP server errors",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K14",
      "K16",
      "K19"
    ],
    "files": [
      "src/hscaffold/engine/managed/generation/scan/mcp/__init__.py",
      "src/hscaffold/engine/managed/generation/scan/mcp/mcp.py",
      "src/hscaffold/engine/managed/generation/scan/mcp/answer/__init__.py",
      "src/hscaffold/engine/managed/generation/scan/mcp/answer/answer.py",
      "src/hscaffold/engine/managed/generation/scan/mcp/exception/__init__.py",
      "src/hscaffold/engine/managed/generation/scan/mcp/exception/mcp_server_errors.py"
    ],
    "brief": "Create the MCP server check: the server reader, the checks, the tool list, the display, the review of a batch and of the team's servers, and the answers file. It applies REQ-T13-14 criteria 1 to 8 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md), REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), REQ-T08-06 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md), REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).\n- Model it on `SafetyScan` (`src/hscaffold/engine/managed/generation/scan/scan.py`): `TerminalView`, `ChoicePrompt`, `ConfirmPrompt` defaulting to No, warning lines without a terminal, typed answers never logged.\n- The package runners, field names and environment reference come from the `mcp-check` section of app.yaml, never from Python. Credentials are detected with the SECRET patterns of the `SafetyScan` it is given.\n- **Never log, print or return a value of env, headers or args**: only names, hosts and package names (NFR-SEC, docs/specs/05-non-functional/security.md).\n- The answers file `.hscaffold/mcp-answers.json` is written with `TextFile`, its keys kebab-case.\n\nInterface (the tests and the code meet on it): src/hscaffold/engine/managed/generation/scan/mcp/mcp.py: class McpServerCheck(TerminalView[McpServer]), TerminalView from hscaffold.core.terminal.output.view.view.\n- ClassVars: SECTION: str = \"mcp-check\"; ANSWER_FROM: str = \"a terminal\"; QUESTION: str = \"Your answer\"; CONFIRM: str = \"Write these MCP servers?\"; LABELS: Dict[McpAnswer, str] = {McpAnswer.ACCEPT: \"Write the server as it is\", McpAnswer.SKIP: \"Leave the file out of this write\"}\n- __init__(self, console: Optional[TerminalConsole] = None, scan: Optional[SafetyScan] = None, key_files: Optional[KeyManagedFile] = None, answers: Optional[McpAnswerFile] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None); new instances by default.\nPublic sync methods:\n- servers(self, path: str, text: str, owner: McpServerOwner) -> List[McpServer]: the entries under the servers key of key_files.spec(path), sorted by name; [] when the path has no spec or no servers key; the field names come from mcp-check.fields; a command given as a list (OpenCode) is split into command and args. Raises SEMcpServerFileUnparsable when the text is not parsable or an entry is not a mapping with a command or a url.\n- check(self, server: McpServer) -> List[McpFinding], sorted by kind then subject:\n  UNPINNED_PACKAGE, subject = the package, when the command (with its first argument for the two-word runners pipx run and docker run) is one of mcp-check.package-runners and the package argument has no exact version (name@1.2.3, name==1.2.3, @scope/name@1.2.3) or image digest (@sha256:...); latest, a range or no version is unpinned;\n  REMOTE_HOST, subject = the host, for a url; NOT_HTTPS, subject = the host, when its scheme is not https;\n  CREDENTIAL, subject = the env name, the header name or args[<n>], for a literal value that a SECRET pattern of the SafetyScan matches, a value matching mcp-check.environment-reference passing;\n  SCAN_PATTERN, subject = the pattern name, for each SafetyScan pattern matching server.shown;\n  EXTERNAL_CONTENT, subject = the server name, when fetches_external, its what saying that the server's results reach agents as untrusted data.\n  what never quotes a value.\n- digest(self, server: McpServer) -> str: sha256: of the canonical JSON of the server's fields.\n- tool_list(self, server: McpServer) -> McpToolList: key = the spec's tool_list and tools = server.enabled_tools when the file has a tool list (enabled_tools for .codex/config.toml); for a file without one and a server with enabled tools, key None and lack = a sentence saying that the tool has no per-server tool list, so every tool of the server is enabled; neither for a server without enabled tools.\n- display(self, server: McpServer) -> None: prints server.shown exactly, then each finding's what and the tool list lack if any.\n- review(self, root: Path, files: Sequence[Tuple[ManagedFile, bytes]]) -> List[Tuple[ManagedFile, bytes]]: for each file of the batch with servers: displays every server; raises SEMcpServerCredentialRefused on a CREDENTIAL finding, before returning anything; in a terminal, asks each finding with no answer recorded for the same server digest, kind and subject (ChoicePrompt over McpAnswer values), records the answers with McpAnswerFile, then asks CONFIRM (ConfirmPrompt, default No) and leaves out the files whose findings were answered SKIP or when the confirmation is No; without a terminal, prints one warning line per unanswered finding and leaves those files out. Returns the batch without the files left out.\n- review_team(self, root: Path, paths: Sequence[str]) -> List[McpFinding]: checks the TEAM servers found on disk in those files, never writing them; in a terminal asks the unanswered findings and records the answers; without a terminal prints a warning line per unanswered finding. Returns every finding.\n\nsrc/hscaffold/engine/managed/generation/scan/mcp/answer/answer.py: class McpAnswerFile\n- ClassVars FOLDER_NAME: str = \".hscaffold\"; FILE_NAME: str = \"mcp-answers.json\"\n- __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None)\n- location(self, root: Path) -> Path: root / .hscaffold / mcp-answers.json\n- read(self, root: Path) -> List[McpAnswerRecord]: [] when absent. Raises SEMcpAnswerFileUnreadable when unreadable or invalid.\n- save(self, root: Path, records: Sequence[McpAnswerRecord]) -> None: writes {\"answers\": [...]} sorted by path, server, kind, subject, indented by 2, ending with a line feed. Raises SEMcpAnswerFileUnwritable.\n- answered(self, records: Sequence[McpAnswerRecord], digest: str, finding: McpFinding) -> Optional[McpAnswer]: the answer recorded for that server digest, path, kind and subject, None otherwise.\n\nsrc/hscaffold/engine/managed/generation/scan/mcp/exception/mcp_server_errors.py, re-exported sorted by hscaffold.engine.managed.generation.scan.mcp.exception: SEMcpServerError(SEError of hscaffold.core.exception) first, then SEMcpAnswerFileUnreadable, SEMcpAnswerFileUnwritable, SEMcpServerCredentialRefused, SEMcpServerFileUnparsable, each built with (cause, action) like SEScanPatternFileUnparsable.\n\nThe app.yaml section it reads (src/hscaffold/conf/app.yaml):\nmcp-check:\n  package-runners: [npx, uvx, pipx run, bunx, docker run]\n  environment-reference: '^(\\$\\{[A-Za-z_][A-Za-z0-9_]*\\}|\\$[A-Za-z_][A-Za-z0-9_]*|\\{env:[A-Za-z_][A-Za-z0-9_]*\\})$'\n  fields:\n    command: [command]\n    args: [args]\n    env: [env, environment]\n    url: [url, httpUrl, serverUrl]\n    headers: [headers, http_headers]\n    enabled-tools: [enabled_tools]",
    "done_when": "`uv run pytest tests/engine/managed/generation/scan -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/engine/managed/generation/scan` and `uv run mypy src/hscaffold/engine/managed/generation/scan` pass.",
    "interface": "src/hscaffold/engine/managed/generation/scan/mcp/mcp.py: class McpServerCheck(TerminalView[McpServer]), TerminalView from hscaffold.core.terminal.output.view.view.\n- ClassVars: SECTION: str = \"mcp-check\"; ANSWER_FROM: str = \"a terminal\"; QUESTION: str = \"Your answer\"; CONFIRM: str = \"Write these MCP servers?\"; LABELS: Dict[McpAnswer, str] = {McpAnswer.ACCEPT: \"Write the server as it is\", McpAnswer.SKIP: \"Leave the file out of this write\"}\n- __init__(self, console: Optional[TerminalConsole] = None, scan: Optional[SafetyScan] = None, key_files: Optional[KeyManagedFile] = None, answers: Optional[McpAnswerFile] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None); new instances by default.\nPublic sync methods:\n- servers(self, path: str, text: str, owner: McpServerOwner) -> List[McpServer]: the entries under the servers key of key_files.spec(path), sorted by name; [] when the path has no spec or no servers key; the field names come from mcp-check.fields; a command given as a list (OpenCode) is split into command and args. Raises SEMcpServerFileUnparsable when the text is not parsable or an entry is not a mapping with a command or a url.\n- check(self, server: McpServer) -> List[McpFinding], sorted by kind then subject:\n  UNPINNED_PACKAGE, subject = the package, when the command (with its first argument for the two-word runners pipx run and docker run) is one of mcp-check.package-runners and the package argument has no exact version (name@1.2.3, name==1.2.3, @scope/name@1.2.3) or image digest (@sha256:...); latest, a range or no version is unpinned;\n  REMOTE_HOST, subject = the host, for a url; NOT_HTTPS, subject = the host, when its scheme is not https;\n  CREDENTIAL, subject = the env name, the header name or args[<n>], for a literal value that a SECRET pattern of the SafetyScan matches, a value matching mcp-check.environment-reference passing;\n  SCAN_PATTERN, subject = the pattern name, for each SafetyScan pattern matching server.shown;\n  EXTERNAL_CONTENT, subject = the server name, when fetches_external, its what saying that the server's results reach agents as untrusted data.\n  what never quotes a value.\n- digest(self, server: McpServer) -> str: sha256: of the canonical JSON of the server's fields.\n- tool_list(self, server: McpServer) -> McpToolList: key = the spec's tool_list and tools = server.enabled_tools when the file has a tool list (enabled_tools for .codex/config.toml); for a file without one and a server with enabled tools, key None and lack = a sentence saying that the tool has no per-server tool list, so every tool of the server is enabled; neither for a server without enabled tools.\n- display(self, server: McpServer) -> None: prints server.shown exactly, then each finding's what and the tool list lack if any.\n- review(self, root: Path, files: Sequence[Tuple[ManagedFile, bytes]]) -> List[Tuple[ManagedFile, bytes]]: for each file of the batch with servers: displays every server; raises SEMcpServerCredentialRefused on a CREDENTIAL finding, before returning anything; in a terminal, asks each finding with no answer recorded for the same server digest, kind and subject (ChoicePrompt over McpAnswer values), records the answers with McpAnswerFile, then asks CONFIRM (ConfirmPrompt, default No) and leaves out the files whose findings were answered SKIP or when the confirmation is No; without a terminal, prints one warning line per unanswered finding and leaves those files out. Returns the batch without the files left out.\n- review_team(self, root: Path, paths: Sequence[str]) -> List[McpFinding]: checks the TEAM servers found on disk in those files, never writing them; in a terminal asks the unanswered findings and records the answers; without a terminal prints a warning line per unanswered finding. Returns every finding.\n\nsrc/hscaffold/engine/managed/generation/scan/mcp/answer/answer.py: class McpAnswerFile\n- ClassVars FOLDER_NAME: str = \".hscaffold\"; FILE_NAME: str = \"mcp-answers.json\"\n- __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None)\n- location(self, root: Path) -> Path: root / .hscaffold / mcp-answers.json\n- read(self, root: Path) -> List[McpAnswerRecord]: [] when absent. Raises SEMcpAnswerFileUnreadable when unreadable or invalid.\n- save(self, root: Path, records: Sequence[McpAnswerRecord]) -> None: writes {\"answers\": [...]} sorted by path, server, kind, subject, indented by 2, ending with a line feed. Raises SEMcpAnswerFileUnwritable.\n- answered(self, records: Sequence[McpAnswerRecord], digest: str, finding: McpFinding) -> Optional[McpAnswer]: the answer recorded for that server digest, path, kind and subject, None otherwise.\n\nsrc/hscaffold/engine/managed/generation/scan/mcp/exception/mcp_server_errors.py, re-exported sorted by hscaffold.engine.managed.generation.scan.mcp.exception: SEMcpServerError(SEError of hscaffold.core.exception) first, then SEMcpAnswerFileUnreadable, SEMcpAnswerFileUnwritable, SEMcpServerCredentialRefused, SEMcpServerFileUnparsable, each built with (cause, action) like SEScanPatternFileUnparsable.\n\nThe app.yaml section it reads (src/hscaffold/conf/app.yaml):\nmcp-check:\n  package-runners: [npx, uvx, pipx run, bunx, docker run]\n  environment-reference: '^(\\$\\{[A-Za-z_][A-Za-z0-9_]*\\}|\\$[A-Za-z_][A-Za-z0-9_]*|\\{env:[A-Za-z_][A-Za-z0-9_]*\\})$'\n  fields:\n    command: [command]\n    args: [args]\n    env: [env, environment]\n    url: [url, httpUrl, serverUrl]\n    headers: [headers, http_headers]\n    enabled-tools: [enabled_tools]",
    "wave": 6
  },
  {
    "id": "K24",
    "title": "DriftCheck: key-managed files checked key by key",
    "agent": "implementer",
    "depends_on": [
      "K10",
      "K19"
    ],
    "files": [
      "src/hscaffold/engine/managed/drift/drift.py"
    ],
    "brief": "Let `DriftCheck` check a key-managed file by its manifest keys through `KeyManagedFile.drift`, naming each changed harness key, and every other file by its whole hash as today. This applies REQ-T07-11 criteria 4 and 5 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), UC-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md) and the drift budget of docs/specs/05-non-functional/performance.md (a few hundred files in about one second). The check only reads.\n\nInterface (the tests and the code meet on it): src/hscaffold/engine/managed/drift/drift.py, class DriftCheck: its existing constructor parameters stay in place (root, then the mapping of path to expected hash, then the others), with two new optional parameters inserted just before logger: keys: Optional[Mapping[str, Sequence[ManagedKey]]] = None (the manifest keys of each key-managed path) and key_files: Optional[KeyManagedFile] = None (a new one by default).\n- check(self) -> DriftReport, signature unchanged: a path with a non-empty keys entry is checked by key_files.drift(root, path, keys) (one DRIFTED finding per changed harness key, detail = the key; MISSING; UNREADABLE) and never by its whole-file hash; every other path as today.",
    "done_when": "`uv run pytest tests/engine/managed/drift -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run mypy src/hscaffold/engine/managed/drift` passes.",
    "interface": "src/hscaffold/engine/managed/drift/drift.py, class DriftCheck: its existing constructor parameters stay in place (root, then the mapping of path to expected hash, then the others), with two new optional parameters inserted just before logger: keys: Optional[Mapping[str, Sequence[ManagedKey]]] = None (the manifest keys of each key-managed path) and key_files: Optional[KeyManagedFile] = None (a new one by default).\n- check(self) -> DriftReport, signature unchanged: a path with a non-empty keys entry is checked by key_files.drift(root, path, keys) (one DRIFTED finding per changed harness key, detail = the key; MISSING; UNREADABLE) and never by its whole-file hash; every other path as today.",
    "wave": 6
  },
  {
    "id": "K23",
    "title": "Generation: key-managed files merged key by key and MCP servers reviewed before the write",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K19",
      "K21",
      "K22"
    ],
    "files": [
      "src/hscaffold/engine/managed/generation/generation.py",
      "tests/module/adoption/install/install/test_confirmation.py"
    ],
    "brief": "Wire `KeyManagedFile` and `McpServerCheck` into `Generation.generate`, the writer that install, adoption, upgrade and the setup flows share. This covers UC-F2-07 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md) and UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md) without changing their callers. The task applies REQ-T07-11 criteria 2, 4 and 8 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), REQ-T13-14 criteria 3, 5 and 8 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n- Parse every key-managed part before anything is written, so a refusal writes nothing.\n- Keep the failure recovery of `_recover`, and the rule that a second run changes nothing.\n- Update the class's Notes and Attributes.\n\nInterface (the tests and the code meet on it): src/hscaffold/engine/managed/generation/generation.py, class Generation:\n- __init__(self, scope_root: Path, scope: AiToolScope, engine_version: str, scan: Optional[SafetyScan] = None, key_files: Optional[KeyManagedFile] = None, mcp_check: Optional[McpServerCheck] = None, logger: Optional[Logger] = None); new KeyManagedFile() and McpServerCheck() by default.\n- generate(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest, signature unchanged:\n  - a file whose path key_files.spec gives is merged key by key with the file on disk (key_files.write(scope_root, key_files.part(path, content))) instead of written whole; its ManifestEntry has keys = key_files.keys(part) and hash = key_files.digest(part);\n  - every other file is written whole, its entry with keys = [] as today;\n  - the batch goes through scan.review then mcp_check.review(scope_root, batch) before anything is written, and the files they leave out are neither written nor in the manifest;\n  - SEMcpServerCredentialRefused (hscaffold.engine.managed.generation.scan.mcp.exception) propagates with nothing written;\n  - an unparsable key-managed file raises its SESettingsFileError subclass (hscaffold.engine.managed.exception) before anything is written;\n  - a second run with the same batch changes no file and not the manifest.",
    "done_when": "`uv run pytest tests/engine/managed/generation -n 2`, `uv run pytest tests/module/lifecycle tests/module/adoption -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run mypy src/hscaffold/engine/managed/generation` passes.",
    "interface": "src/hscaffold/engine/managed/generation/generation.py, class Generation:\n- __init__(self, scope_root: Path, scope: AiToolScope, engine_version: str, scan: Optional[SafetyScan] = None, key_files: Optional[KeyManagedFile] = None, mcp_check: Optional[McpServerCheck] = None, logger: Optional[Logger] = None); new KeyManagedFile() and McpServerCheck() by default.\n- generate(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest, signature unchanged:\n  - a file whose path key_files.spec gives is merged key by key with the file on disk (key_files.write(scope_root, key_files.part(path, content))) instead of written whole; its ManifestEntry has keys = key_files.keys(part) and hash = key_files.digest(part);\n  - every other file is written whole, its entry with keys = [] as today;\n  - the batch goes through scan.review then mcp_check.review(scope_root, batch) before anything is written, and the files they leave out are neither written nor in the manifest;\n  - SEMcpServerCredentialRefused (hscaffold.engine.managed.generation.scan.mcp.exception) propagates with nothing written;\n  - an unparsable key-managed file raises its SESettingsFileError subclass (hscaffold.engine.managed.exception) before anything is written;\n  - a second run with the same batch changes no file and not the manifest.",
    "wave": 7
  },
  {
    "id": "K26",
    "title": "Uninstall: only the harness's keys removed from key-managed files",
    "agent": "implementer",
    "depends_on": [
      "K12",
      "K24"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/uninstall/uninstall.py"
    ],
    "brief": "Make `Uninstall` remove only the harness's keys of each key-managed file through `KeyManagedFile.uninstall`, keeping the file while team keys remain. Pass the manifest keys to `DriftCheck` so that a changed harness key shows as drifted. This applies REQ-T07-11 criterion 7 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), BR-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md) and UC-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md). Keep every existing uninstall test green.\n\nInterface (the tests and the code meet on it): src/hscaffold/module/lifecycle/uninstall/uninstall.py, class Uninstall: uninstall(self) -> ExitCode unchanged; the constructor gains key_files: Optional[KeyManagedFile] = None just before logger (a new one by default). For a manifest entry with keys, the drift preview checks it through DriftCheck(..., keys=..., key_files=...), and the removal calls key_files.uninstall(root, entry.path, entry.keys) instead of unlinking the file, which is kept while team keys remain; the entry leaves the manifest either way. A changed harness key is drifted: it is kept unless the person confirms, as for a drifted file. Entries without keys are removed whole as today.",
    "done_when": "`uv run pytest tests/module/lifecycle/uninstall -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run mypy src/hscaffold/module/lifecycle/uninstall` passes.",
    "interface": "src/hscaffold/module/lifecycle/uninstall/uninstall.py, class Uninstall: uninstall(self) -> ExitCode unchanged; the constructor gains key_files: Optional[KeyManagedFile] = None just before logger (a new one by default). For a manifest entry with keys, the drift preview checks it through DriftCheck(..., keys=..., key_files=...), and the removal calls key_files.uninstall(root, entry.path, entry.keys) instead of unlinking the file, which is kept while team keys remain; the entry leaves the manifest either way. A changed harness key is drifted: it is kept unless the person confirms, as for a drifted file. Entries without keys are removed whole as today.",
    "wave": 7
  },
  {
    "id": "K27",
    "title": "Doctor: the team's MCP servers checked and key-managed drift by key",
    "agent": "implementer",
    "depends_on": [
      "K13",
      "K21",
      "K24"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/doctor/doctor.py"
    ],
    "brief": "Make `Doctor` pass the manifest keys to `DriftCheck`, and list one warning check per finding of `McpServerCheck.review_team` on the key-managed paths of each scope's manifest. In a terminal it asks about them, in CI it reports them, and it never writes the team's files. This applies REQ-T13-14 criterion 7 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md), REQ-T07-11 criterion 4 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), UC-F3-05 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md) and the screen S-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md). No page gives the layout of the MCP findings: reuse the section and the shape of the drift checks. Keep every existing doctor test green.\n\nInterface (the tests and the code meet on it): src/hscaffold/module/lifecycle/doctor/doctor.py, class Doctor: public methods unchanged (display(diagnostic) and its run method); the constructor gains mcp_check: Optional[McpServerCheck] = None just before logger (a new one by default). For each installed scope, the drift checks pass the manifest keys to DriftCheck (keys = {entry.path: entry.keys for entries with keys}), and the diagnostic adds one warning DoctorCheck per McpFinding that mcp_check.review_team(root, <the key-managed paths of the manifest>) returns, in the section of the drift checks, its detail the finding's what with the server's name and its fix naming the pin, the https address or the environment reference to use; doctor never writes the team's files.",
    "done_when": "`uv run pytest tests/module/lifecycle/doctor -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run mypy src/hscaffold/module/lifecycle/doctor` passes.",
    "interface": "src/hscaffold/module/lifecycle/doctor/doctor.py, class Doctor: public methods unchanged (display(diagnostic) and its run method); the constructor gains mcp_check: Optional[McpServerCheck] = None just before logger (a new one by default). For each installed scope, the drift checks pass the manifest keys to DriftCheck (keys = {entry.path: entry.keys for entries with keys}), and the diagnostic adds one warning DoctorCheck per McpFinding that mcp_check.review_team(root, <the key-managed paths of the manifest>) returns, in the section of the drift checks, its detail the finding's what with the server's name and its fix naming the pin, the https address or the environment reference to use; doctor never writes the team's files.",
    "wave": 7
  },
  {
    "id": "K32",
    "title": "READMEs of conf and of the package",
    "agent": "doc-writer",
    "depends_on": [
      "K16",
      "K18",
      "K19",
      "K21"
    ],
    "files": [
      "src/hscaffold/conf/README.md",
      "src/hscaffold/README.md"
    ],
    "brief": "Update `src/hscaffold/conf/README.md` with the new `key-managed-files` and `mcp-check` sections of app.yaml and the `.toml` comment style: what each holds and which class reads it. Update `src/hscaffold/README.md` where it lists the runtime dependencies (tomlkit) and the managed files' behaviour. This applies REQ-T07-11 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), REQ-T13-14 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md) and the licences page (docs/specs/05-non-functional/licences-of-dependencies.md). Follow the readme skill's shape and draw no graph (TKT-29).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold` print nothing.",
    "interface": "",
    "wave": 7
  },
  {
    "id": "K25",
    "title": "Upgrade: the key-by-key switch shown in the preview, and key-managed files previewed merged",
    "agent": "implementer",
    "depends_on": [
      "K11",
      "K16",
      "K22",
      "K23",
      "K24"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/upgrade/upgrade.py",
      "src/hscaffold/module/lifecycle/upgrade/preview/preview.py"
    ],
    "brief": "Add `UpgradePreview.display_key_switch` and use it in `Upgrade`. Before the confirmation, show the switch to key by key for each manifest entry with no keys whose path `KeyManagedFile.spec` gives. Preview a key-managed file as the diff between the disk and its merged text. The write goes through `Generation`, which merges key by key. The task applies REQ-T07-11 criteria 2, 5 and 8 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), BR-F3-07 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md) and the screen S-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md).\n- No page gives the layout of the new line: use the preview's existing line kinds.\n- Keep every public signature and test of the upgrade green.\n\nInterface (the tests and the code meet on it): src/hscaffold/module/lifecycle/upgrade/preview/preview.py, class UpgradePreview: new public sync method display_key_switch(self, paths: Sequence[str]) -> None, which prints, for each path in order, one line saying the file is merged key by key from now on and that the team's keys are kept, and prints nothing for an empty sequence.\nsrc/hscaffold/module/lifecycle/upgrade/upgrade.py, class Upgrade: public methods unchanged (upgrade() -> ExitCode, merges, save_missing_bases); the constructor gains key_files: Optional[KeyManagedFile] = None just before logger (a new one by default). For each scope, before the confirmation, the preview shows display_key_switch for the manifest entries with no keys whose path key_files.spec gives; the preview of a key-managed file compares the file on disk with its merged text, never with the bare render; the write goes through Generation, which merges key-managed files key by key.",
    "done_when": "`uv run pytest tests/module/lifecycle/upgrade -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run mypy src/hscaffold/module/lifecycle/upgrade` passes.",
    "interface": "src/hscaffold/module/lifecycle/upgrade/preview/preview.py, class UpgradePreview: new public sync method display_key_switch(self, paths: Sequence[str]) -> None, which prints, for each path in order, one line saying the file is merged key by key from now on and that the team's keys are kept, and prints nothing for an empty sequence.\nsrc/hscaffold/module/lifecycle/upgrade/upgrade.py, class Upgrade: public methods unchanged (upgrade() -> ExitCode, merges, save_missing_bases); the constructor gains key_files: Optional[KeyManagedFile] = None just before logger (a new one by default). For each scope, before the confirmation, the preview shows display_key_switch for the manifest entries with no keys whose path key_files.spec gives; the preview of a key-managed file compares the file on disk with its merged text, never with the bare render; the write goes through Generation, which merges key-managed files key by key.",
    "wave": 8
  },
  {
    "id": "K28",
    "title": "READMEs of engine/managed and engine",
    "agent": "doc-writer",
    "depends_on": [
      "K17",
      "K18",
      "K19",
      "K20",
      "K21",
      "K23",
      "K24"
    ],
    "files": [
      "src/hscaffold/engine/managed/README.md",
      "src/hscaffold/engine/README.md"
    ],
    "brief": "Update the README of `src/hscaffold/engine/managed/` with the readme skill's shape (`.claude/skills/readme/`).\n- Cover `TomlSettingsFile`, `KeyManagedFile`, the TOML extend override, `McpServerCheck` and `McpAnswerFile`, the manifest keys, the key-by-key drift, and Generation's key-by-key write and MCP review.\n- Update its tables, its Mermaid diagrams and its prose on how it works, and its folder tree.\n- Update `src/hscaffold/engine/README.md`: its table row of `SettingsFile`, which now has callers, and the new classes.\nThe pages applied are REQ-T07-11 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md) and REQ-T13-14 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md). Draw no graph, and leave every `.graphify/` folder alone (TKT-29).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/managed` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine` print nothing.",
    "interface": "",
    "wave": 8
  },
  {
    "id": "K31",
    "title": "READMEs of module/lifecycle and module",
    "agent": "doc-writer",
    "depends_on": [
      "K25",
      "K26",
      "K27"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/README.md",
      "src/hscaffold/module/README.md"
    ],
    "brief": "Update the README of `src/hscaffold/module/lifecycle/`.\n- Upgrade shows the switch to key by key and previews key-managed files merged.\n- Uninstall removes only the harness's keys.\n- Doctor checks the team's MCP servers and reports key-by-key drift.\n- Update the prose, the Mermaid diagram and the tables.\nUpdate `src/hscaffold/module/README.md` where it describes these flows. This applies REQ-T07-11 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), REQ-T13-14 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md), UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), UC-F3-05 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md) and UC-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md). Draw no graph (TKT-29).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/lifecycle` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module` print nothing.",
    "interface": "",
    "wave": 9
  },
  {
    "id": "K33",
    "title": "One rule for a key-managed file with no harness key, and the three stale test expectations",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K09",
      "K10",
      "K11",
      "K12",
      "K15",
      "K23",
      "K24",
      "K25",
      "K26",
      "K27"
    ],
    "files": [
      "src/hscaffold/model/engine/managed/manifest/entry/entry.py",
      "src/hscaffold/engine/managed/generation/generation.py",
      "src/hscaffold/engine/managed/drift/drift.py",
      "src/hscaffold/module/lifecycle/doctor/doctor.py",
      "src/hscaffold/module/lifecycle/upgrade/upgrade.py",
      "src/hscaffold/module/lifecycle/uninstall/uninstall.py",
      "tests/model/engine/managed/manifest/entry/test_entry.py",
      "tests/engine/managed/generation/test_key.py",
      "tests/engine/managed/drift/test_key.py",
      "tests/module/lifecycle/upgrade/upgrade/key/test_key.py",
      "tests/module/lifecycle/uninstall/key/test_key.py",
      "tests/module/setup/generation/test_generation.py",
      "tests/contract/language/pack/test_failures.py"
    ],
    "brief": "Fix the cause that left Verify round 1 failing on T9.39's integrated code, with one rule across every reader of the manifest. It applies REQ-T07-11 criteria 4, 7 and 8 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), REQ-T13-14 criterion 7 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md), REQ-T07-02 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md), BR-F3-06 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n- **Cause 1 (48 failed, 6 errors).** The shipped templates of `.mcp.json`, `.cursor/mcp.json` and `.agents/mcp_config.json` are `{\"mcpServers\": {}}`: a harness part with no leaf. `Generation._entry` records it with `keys = []` and `hash = key_files.digest(part)`. `DriftCheck`, `Doctor._drift_checks`, `Doctor._server_checks`, `Uninstall._keys_of` and `Upgrade._switched` read an empty `keys` as a file managed whole, so the doctor reports `.mcp.json: edited by hand` and every setup, init, replay, adoption and generation flow fails its verify step. Failing: tests/contract/interview/skill/test_skill.py (doctor, claude_code and cursor), tests/contract/ai/skill/test_generation.py (6 errors), tests/module/adoption/install/install/journey/test_journey.py, tests/module/setup/generation/step/performer/test_performer.py, tests/module/setup/generation/test_generation.py (3 tests), tests/module/setup/generation/test_lack.py, tests/module/setup/init/ (init/test_edits.py, init/test_setup.py, replay/test_replay.py, resume/test_resume.py, test_launch.py), tests/e2e/adoption/ (test_python.py, test_typescript.py, test_rerun.py), tests/e2e/generation/ (test_outcomes.py, test_toolchains.py), tests/e2e/init/ and tests/e2e/replay/test_outcomes.py.\n- **The rule (assumption, TKT-8):** `ManifestEntry.keys` is `None` for a file managed whole (left out when the manifest is written, as in every manifest before T9.39, D47) and a list, possibly empty, for a key-managed file. `keys is not None` is the only test of \"key-managed\" in `src/`, never `if entry.keys`. No specification says how a key-managed file with no harness key is told from a file managed whole; this is the option that keeps every existing manifest and every file managed whole as it is, and lists each key-managed file with its keys, as REQ-T07-11 criterion 4 states. Rejected: deciding by the catalogue alone (a file managed whole before T9.39 could no longer be told apart for the switch of criterion 8 or the uninstall), and not writing a file whose part is empty (the engine writes `.mcp.json` today, D47).\n- `model/engine/managed/manifest/entry/entry.py`: `keys: Optional[List[ManagedKey]]`, default `None`, without `exclude_if` (`ManifestFile` dumps with `exclude_none=True`, so an empty list is written as `\"keys\": []` and `None` is left out); `validate_keys` returns `None` for `None`; Attributes and Notes say the rule. Its test file: `test_defaults`, `test_none_becomes_the_default` and `test_an_entry_written_without_keys_still_reads` expect `None`; add `test_an_empty_list_of_keys_stays_a_key_managed_entry` (`[]` validates as `[]` and `model_dump(exclude_none=True)` keeps it). Keep the mypy fixes of lines 144 to 155.\n- `engine/managed/generation/generation.py`: `_entry` gives `keys = key_files.keys(part)` when `part is not None`, else `None`. `tests/engine/managed/generation/test_key.py`: the file not key-managed has `entry.keys is None`; add a test that `.mcp.json` rendered `{\"mcpServers\": {}}` gets `keys == []` and `hash == key_files.digest(part)`, and that a second run changes neither the file nor the manifest.\n- `engine/managed/drift/drift.py`: a path whose `keys` entry is not `None` is checked by `key_files.drift`, an empty list included (only a missing or unreadable file is then a finding). `tests/engine/managed/drift/test_key.py`: drop the `empty-entry` case of `test_a_file_without_keys_is_checked_by_its_whole_hash` (an empty list now means key-managed) and add a test that `.mcp.json` with keys `[]` and the digest of `{\"mcpServers\": {}}` reports nothing with team servers added, and MISSING once removed.\n- `module/lifecycle/doctor/doctor.py`: `_drift_checks` and `_server_checks` take the entries whose `keys is not None`, so the team's servers of a `.mcp.json` with an empty harness part are checked (REQ-T13-14 criterion 7).\n- `module/lifecycle/upgrade/upgrade.py`: `_switched` lists the entries whose `keys is None`. `tests/module/lifecycle/upgrade/upgrade/key/test_key.py`: add that a project generated with an empty `.mcp.json` part shows no switch line on its upgrade.\n- `module/lifecycle/uninstall/uninstall.py`: `_keys_of` takes the entries whose `keys is not None`. A key-managed file whose content, read by `key_files.part(path, bytes)`, has `key_files.digest` equal to the entry's hash holds only the harness's part and is removed whole; any other key-managed file goes through `key_files.uninstall` as now. `tests/module/lifecycle/uninstall/key/test_key.py`: add that an `.mcp.json` holding only `{\"mcpServers\": {}}` is removed, and one with a team server is kept with every byte.\n- **Cause 2.** `tests/module/setup/generation/test_generation.py::test_the_manifest_lists_every_written_file_with_its_hash` asserts that every hash is the file's SHA-256, which REQ-T07-11 criterion 4 reverses for a key-managed file (it fails on `.claude/settings.json`). An entry with `keys` in the JSON is checked as `KeyManagedFile().digest(KeyManagedFile().part(path, bytes))` with its keys equal to `KeyManagedFile().keys(part)`; every other entry keeps the SHA-256 check.\n- **Cause 3.** `tests/contract/language/pack/test_failures.py::test_a_pack_with_a_file_type_without_comment_style_fails_naming_it` expects `.toml` to lack a comment style, but K16 added `.toml: hash` to `comment-styles` of app.yaml, as its brief says (TOML treated as a structured format, REQ-T07-11). Assert that the message ends with `describe() gives no comment style for .fake.` instead.\n- **Cause 4.** The mypy errors of the evidence (`test_catalog.py`, `test_check.py`, `test_entry.py`, `test_mcp.py`) were fixed by the fix rounds and pass now: keep them passing.\n- Update the docstrings, Attributes and Notes that say \"an entry with no keys\" in the files you change. Change no public signature but the type of `ManifestEntry.keys`.\n\nInterface (the tests and the code meet on it): src/hscaffold/model/engine/managed/manifest/entry/entry.py, class ManifestEntry: field keys: Optional[List[ManagedKey]] = None, None for a file managed whole (left out of the manifest), a list, possibly empty, for a key-managed file; every other field unchanged.\n- Generation.generate: unchanged signature; a key-managed file's entry has keys = key_files.keys(part), [] when the part has no leaf, and hash = key_files.digest(part); every other entry has keys None.\n- DriftCheck(root, expected, console=None, text_file=None, keys=None, key_files=None, logger=None): unchanged; a path present in keys, even with an empty list, is checked by key_files.drift, every other path by its whole hash.\n- Doctor, Upgrade and Uninstall: unchanged public methods; an entry is key-managed exactly when entry.keys is not None.",
    "done_when": "`uv run pytest tests/model/engine/managed tests/engine/managed tests/module/lifecycle tests/module/adoption tests/module/setup tests/contract -n 2`, `uv run pytest tests/e2e/adoption tests/e2e/generation tests/e2e/init tests/e2e/replay -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run mypy src/hscaffold/model/engine/managed/manifest/entry src/hscaffold/engine/managed src/hscaffold/module/lifecycle tests/model/engine/managed/manifest/entry/test_entry.py tests/engine/managed/file/key/key/test_catalog.py tests/engine/managed/generation/scan/mcp/mcp/test_check.py tests/module/lifecycle/doctor/mcp/test_mcp.py tests/engine/managed/generation/test_key.py tests/engine/managed/drift/test_key.py tests/module/lifecycle/upgrade/upgrade/key/test_key.py tests/module/lifecycle/uninstall/key/test_key.py tests/module/setup/generation/test_generation.py tests/contract/language/pack/test_failures.py` passes.",
    "interface": "src/hscaffold/model/engine/managed/manifest/entry/entry.py, class ManifestEntry: field keys: Optional[List[ManagedKey]] = None, None for a file managed whole (left out of the manifest), a list, possibly empty, for a key-managed file; every other field unchanged.\n- Generation.generate: unchanged signature; a key-managed file's entry has keys = key_files.keys(part), [] when the part has no leaf, and hash = key_files.digest(part); every other entry has keys None.\n- DriftCheck(root, expected, console=None, text_file=None, keys=None, key_files=None, logger=None): unchanged; a path present in keys, even with an empty list, is checked by key_files.drift, every other path by its whole hash.\n- Doctor, Upgrade and Uninstall: unchanged public methods; an entry is key-managed exactly when entry.keys is not None.",
    "wave": 10
  }
]
```

</details>
