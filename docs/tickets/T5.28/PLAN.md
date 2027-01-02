# 🎫 T5.28: Interview facilitation: panel, elicitation, PRFAQ and three bands

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F11-08](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md)
- [📏 BR-F11-08](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-08-objectives-are-stated-in-three-bands.md)
- [📏 BR-F11-03](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)
- [📏 BR-F11-04 One question at a time, with its options and the recommended one first](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)
- [🗃️ E-F11-04 Answer](../../specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📌 REQ-T06-02 Agents started through the AI coding tool adapter](../../specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md)
- [🖥️ S-F11-01 Interview question](../../specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md)
<!-- /ticket:specs -->

## 📑 Summary

T5.28 adds opt-in facilitation to the requirements interview (UC-F11-08, BR-F11-08, BR-F11-03, BR-F11-04, D47). It has five parts. A panel of five role agents, each reading the record alone. Techniques on request: advanced elicitation, brainstorming, PRFAQ and probes. A choice screen that records only what the person keeps, as the person's answer. Objectives asked in three bands, never refused. Errors that leave the record and every file unchanged. The models (PanelRole, FacilitationTechnique, PanelProposal, PanelAsk, PanelBriefs, ObjectiveBand, InterviewObjective) go in src/hscaffold/model/module/setup/interview/{panel,objective}/ as D37 requires. The module goes in src/hscaffold/module/setup/interview/facilitation/: exceptions, the ProposalAgent interface with its headless implementation on AgentRunFactory (REQ-T06-02), InterviewPanel, ProposalChoice, ObjectiveBandAsk and the InterviewFacilitation entry. Tests go in tests/model/module/setup/interview/... and tests/module/setup/interview/facilitation/. The second part, asked by the person, puts the engine's data in one place: every YAML file of src/hscaffold/ becomes a section of src/hscaffold/conf/app.yaml, read by AppConfigFile; the logging is set from conf/logger.yaml in the source project's format; every template moves to conf/templates/<owner>/; and the rule data-placement refuses any other YAML file, and any other Markdown file but README.md. What hscaffold writes into a project does not change. K01 to K17 build the facilitation and K18 to K34 the move. Wave 1 is the tests. Wave 2 is the models, the exceptions, app.yaml with its reader, and the logging. Waves 3 and 4 are the module classes, the readers that change and the files that move, with the specification pages. Wave 5 is the rule, once every file has moved, and the last READMEs.

## 🧐 Assumptions

- The roadmap row names UC-F11-08, BR-F11-08 and BR-F11-03; BR-F11-04, E-F11-04 and D47 are linked because UC-F11-08 and the row's "Done when" state them for this ticket.
- UC-F11-08 and BR-F11-08 are Proposed, so the ticket keeps their wording as it stands until the owner confirms them, including `hscaffold interview --facilitate`, `interview.facilitation` and `interview.panel`, which it does not build beyond what the row says.
- The roadmap row's "Done when" says the `default` pack reproduces today's flow; that pack is built by T5.15 and not here, so the criteria only require the interview to be unchanged with facilitation off.
- The roadmap row names no technical page for the panel agents; REQ-T06-02 and the repository layout are linked because they settle how agents start and where the code sits.
- The ticket builds no screen and no front end, so TKT-21 does not apply.
- The roadmap row places the code in src/hscaffold/module/setup/interview/facilitation/. AGENT.md (D37) puts every Pydantic model and its enums in src/hscaffold/model/<domain>/<entity>/, so the new models go in src/hscaffold/model/module/setup/interview/panel/ and src/hscaffold/model/module/setup/interview/objective/, with their tests in tests/model/module/setup/interview/. No other ticket holds these files.
- UC-F11-08 marks `hscaffold interview --facilitate`, `interview.facilitation` and `interview.panel` as Proposed. The ticket says it does not build them beyond the row, so the plan does not wire facilitation into the Interview class, the command or the harness.yaml model. InterviewFacilitation(enabled=...) is the entry, off by default, and the P2 interview and its tests stay unchanged.
- Proposals the person does not choose are dropped, never written as `proposed`. UC-F11-08 allows 'stay proposed or are dropped', and acceptance criterion 3 says nothing enters unchosen.
- The facilitation never writes INTERVIEW.md itself: it returns the new record and the caller writes it. A failed agent call therefore changes no file (criterion 6).
- The panel and technique agents run at tier MID, with no tools (they can neither read nor change files) and a 600-second timeout. The specifications fix none of these values, and no tools is the most conservative choice.
- If any role's agent fails, the whole panel fails: the error is printed, the interview goes on without the panel and nothing is recorded (UC-F11-08 error flow 1). Partial panel results are not shown.
- Duplicates are removed by comparing the proposals' questions case-folded with whitespace collapsed, keeping the first role in the order analyst, product manager, UX designer, architect, product owner. UC-F11-08 says only 'removes the duplicates'.
- BR-F11-08 asks for the other bands 'with a proposed option first'. No agent proposes band values here: the bands are asked as typed answers. A band left open is recorded as an `open` answer whose reason is its question. An answer typed for an objective is recorded as one answered answer listing the bands given.
- The person's name is passed in by the caller (`person: str`). E-F11-04 leaves its source as Proposed (Git user name or the name given).
- The technique 'probes of edge cases and prohibitions' is the enum value `probe`. The PRFAQ technique is `prfaq` (D38 kebab-case).
- The role and technique briefs are data: they are the section interview-briefs of src/hscaffold/conf/app.yaml, written only from the wording of UC-F11-08.
- The person asked on 2026-12-14 and 2026-12-17 for one app.yaml, one logger.yaml and the templates in src/hscaffold/conf/templates/, in this ticket (PROGRESS.md, Events). TICKET.md has no acceptance criterion for them; the reviewer checks them against D55 (K32) and the rule data-placement (K19).
- The plan is written against the new code layout (D54, steps 1 to 5) and the removal of the graph reports. The ticket starts only once those pull requests are merged and the main checkout is on that develop.
- The two GitHub issue forms are YAML files that hscaffold copies into projects. They are templates, not configuration, so they stay files, in conf/templates/adapter/git/github/form/, instead of text blocks in app.yaml.
- Every template moves, not only the Markdown ones: the TOML, JSON and .tpl files of an adapter or a pack stay beside its Markdown ones. The GraphQL queries are no templates and stay where they are.
- A pack or an adapter of a third party (T3.27) keeps its templates and YAML files beside its own module: the engine's conf/ holds the shipped ones only.
- The README of a folder is the one Markdown file left in the code. The rule data-placement reads src/hscaffold/ only, not the tests, the packaging or the documentation.
- src/hscaffold/conf/ is not a Python package, since the layer rule (D54) allows no Python file outside the six layers.
- The log file is in the user's log folder (XDG_STATE_HOME or ~/.local/state, %LOCALAPPDATA% on Windows), as the plan approved on 2026-12-14 says; a folder that cannot be created leaves the console logging alone.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K18](#k18), [K20](#k20) | 8 of 9 |
| 2 | [K08](#k08), [K09](#k09), [K10](#k10), [K21](#k21), [K27](#k27) | 5 of 5 |
| 3 | [K11](#k11), [K12](#k12), [K13](#k13), [K16](#k16), [K22](#k22), [K23](#k23), [K24](#k24), [K26](#k26), [K31](#k31), [K32](#k32) | 8 of 10 |
| 4 | [K14](#k14), [K15](#k15), [K25](#k25), [K29](#k29), [K30](#k30) | 5 of 5 |
| 5 | [K17](#k17), [K19](#k19), [K28](#k28), [K33](#k33), [K34](#k34) | 5 of 5 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the panel models: PanelRole, FacilitationTechnique, PanelProposal, PanelAsk, PanelBriefs | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K02](#k02) Tests of the objective models: ObjectiveBand and InterviewObjective | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K03](#k03) Tests of the facilitation errors, a stand-in proposal agent and InterviewPanel | 🧪 test-writer | none | [K10](#k10), [K11](#k11), [K15](#k15) |
| 1 | [K04](#k04) Tests of HeadlessProposalAgent, the panel agent run through the AI coding tool adapter | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K05](#k05) Tests of ProposalChoice: one proposal at a time, only a chosen one enters the record | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K06](#k06) Tests of ObjectiveBandAsk: three bands asked, one value kept, never refused | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K07](#k07) Tests of InterviewFacilitation: off by default, panel, techniques with stop, failure leaves everything unchanged | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K18](#k18) Tests of AppConfigFile, of the merged conf/app.yaml and of the templates' place | 🧪 test-writer | none | [K21](#k21), [K22](#k22), [K23](#k23), [K24](#k24), [K26](#k26), [K31](#k31), [K25](#k25) |
| 1 | [K20](#k20) Tests of the logging set from conf/logger.yaml | 🧪 test-writer | none | [K27](#k27) |
| 2 | [K08](#k08) Implement the panel models: PanelRole, FacilitationTechnique, PanelProposal, PanelAsk, PanelBriefs | 🐍 implementer | [K01](#k01) | [K11](#k11), [K12](#k12), [K16](#k16), [K14](#k14) |
| 2 | [K09](#k09) Implement the objective models: ObjectiveBand and InterviewObjective | 🐍 implementer | [K02](#k02) | [K13](#k13), [K16](#k16) |
| 2 | [K10](#k10) Implement the facilitation package and its errors | 🐍 implementer | [K03](#k03) | [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K17](#k17) |
| 2 | [K21](#k21) Merge every YAML of src/hscaffold/ into conf/app.yaml and write AppConfigFile | 🐍 implementer | [K18](#k18) | [K22](#k22), [K23](#k23), [K24](#k24), [K26](#k26), [K31](#k31), [K32](#k32), [K14](#k14), [K25](#k25), [K28](#k28) |
| 2 | [K27](#k27) Set the logging from conf/logger.yaml in the source project's format, console on stderr | 🐍 implementer | [K20](#k20) | [K30](#k30), [K19](#k19), [K28](#k28) |
| 3 | [K11](#k11) Implement ProposalAgent and InterviewPanel: each role reads the record alone | 🐍 implementer | [K03](#k03), [K08](#k08), [K10](#k10) | [K14](#k14), [K15](#k15), [K17](#k17) |
| 3 | [K12](#k12) Implement ProposalChoice: one proposal at a time, recorded only when the person chooses it | 🐍 implementer | [K05](#k05), [K08](#k08), [K10](#k10) | [K15](#k15), [K17](#k17) |
| 3 | [K13](#k13) Implement ObjectiveBandAsk: the three bands asked, one value kept, open bands left with a question | 🐍 implementer | [K06](#k06), [K09](#k09), [K10](#k10) | [K17](#k17) |
| 3 | [K16](#k16) Update the README and graph of src/hscaffold/model/module/setup/interview for the panel and objective models | 📝 doc-writer | [K08](#k08), [K09](#k09) | none |
| 3 | [K22](#k22) Read the interview catalogues, coverage, fragments and proposal markers from app.yaml | 🐍 implementer | [K18](#k18), [K21](#k21) | [K17](#k17), [K19](#k19), [K28](#k28), [K33](#k33) |
| 3 | [K23](#k23) Read the spec kinds and templates from app.yaml, and move the page templates to conf/templates/spec/ | 🐍 implementer | [K18](#k18), [K21](#k21) | [K30](#k30), [K19](#k19), [K28](#k28) |
| 3 | [K24](#k24) Move the AI adapters' templates to conf/templates/adapter/ai/ and their catalogues to app.yaml | 🐍 implementer | [K18](#k18), [K21](#k21) | [K25](#k25), [K29](#k29), [K30](#k30), [K17](#k17), [K19](#k19), [K28](#k28) |
| 3 | [K26](#k26) Read the scan patterns, comment styles, vendor words and model catalogues from app.yaml, and move the Git adapters' templates | 🐍 implementer | [K18](#k18), [K21](#k21) | [K30](#k30), [K19](#k19), [K28](#k28), [K33](#k33), [K34](#k34) |
| 3 | [K31](#k31) Move the ticket page and the agents' prompts to conf/templates/ticket/ | 🐍 implementer | [K18](#k18), [K21](#k21) | [K19](#k19), [K28](#k28), [K34](#k34) |
| 3 | [K32](#k32) Specifications: decision D55 and the pages that say where data and templates live | 📝 doc-writer | [K21](#k21) | none |
| 4 | [K14](#k14) Implement HeadlessProposalAgent and its briefs catalogue: panel agents through the AI coding tool adapter | 🐍 implementer | [K04](#k04), [K08](#k08), [K10](#k10), [K11](#k11), [K21](#k21) | [K17](#k17), [K19](#k19), [K28](#k28) |
| 4 | [K15](#k15) Implement InterviewFacilitation: the opt-in entry, off by default, failures change nothing | 🐍 implementer | [K03](#k03), [K07](#k07), [K11](#k11), [K12](#k12) | [K17](#k17) |
| 4 | [K25](#k25) Move the language packs' templates to conf/templates/pack/ and their rules and hook sets to app.yaml | 🐍 implementer | [K18](#k18), [K21](#k21), [K24](#k24) | [K17](#k17), [K19](#k19), [K28](#k28), [K33](#k33), [K34](#k34) |
| 4 | [K29](#k29) READMEs of the five AI adapters | 📝 doc-writer | [K24](#k24) | none |
| 4 | [K30](#k30) READMEs of engine/managed, module/lifecycle, module/spec and core/terminal | 📝 doc-writer | [K23](#k23), [K24](#k24), [K26](#k26), [K27](#k27) | none |
| 5 | [K17](#k17) Update the README and graph of src/hscaffold/module/setup for the interview facilitation | 📝 doc-writer | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K22](#k22), [K24](#k24), [K25](#k25) | none |
| 5 | [K19](#k19) Convention rule data-placement: YAML only in conf/, Markdown only in conf/templates/ but README.md | 🐍 implementer | [K14](#k14), [K22](#k22), [K23](#k23), [K24](#k24), [K25](#k25), [K26](#k26), [K27](#k27), [K31](#k31) | none |
| 5 | [K28](#k28) READMEs of src/hscaffold/conf, of core/config and of the package | 📝 doc-writer | [K14](#k14), [K21](#k21), [K22](#k22), [K23](#k23), [K24](#k24), [K25](#k25), [K26](#k26), [K27](#k27), [K31](#k31) | none |
| 5 | [K33](#k33) READMEs of the Git adapters and of the language packs | 📝 doc-writer | [K22](#k22), [K25](#k25), [K26](#k26) | none |
| 5 | [K34](#k34) READMEs of extension/catalog, extension/registry, module/rule and module/ticket | 📝 doc-writer | [K25](#k25), [K26](#k26), [K31](#k31) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the panel models: PanelRole, FacilitationTechnique, PanelProposal, PanelAsk, PanelBriefs"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the objective models: ObjectiveBand and InterviewObjective"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the facilitation errors, a stand-in proposal agent and InterviewPanel"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of HeadlessProposalAgent, the panel agent run through the AI coding tool adapter"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of ProposalChoice: one proposal at a time, only a chosen one enters the record"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of ObjectiveBandAsk: three bands asked, one value kept, never refused"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of InterviewFacilitation: off by default, panel, techniques with stop, failure leaves everything unchanged"]:::test_writer
    K18["K18 · 🧪 test-writer<br/>Tests of AppConfigFile, of the merged conf/app.yaml and of the templates' place"]:::test_writer
    K20["K20 · 🧪 test-writer<br/>Tests of the logging set from conf/logger.yaml"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>Implement the panel models: PanelRole, FacilitationTechnique, PanelProposal, PanelAsk, PanelBriefs"]:::implementer
    K09["K09 · 🐍 implementer<br/>Implement the objective models: ObjectiveBand and InterviewObjective"]:::implementer
    K10["K10 · 🐍 implementer<br/>Implement the facilitation package and its errors"]:::implementer
    K21["K21 · 🐍 implementer<br/>Merge every YAML of src/hscaffold/ into conf/app.yaml and write AppConfigFile"]:::implementer
    K27["K27 · 🐍 implementer<br/>Set the logging from conf/logger.yaml in the source project's format, console on stderr"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Implement ProposalAgent and InterviewPanel: each role reads the record alone"]:::implementer
    K12["K12 · 🐍 implementer<br/>Implement ProposalChoice: one proposal at a time, recorded only when the person chooses it"]:::implementer
    K13["K13 · 🐍 implementer<br/>Implement ObjectiveBandAsk: the three bands asked, one value kept, open bands left with a question"]:::implementer
    K16["K16 · 📝 doc-writer<br/>Update the README and graph of src/hscaffold/model/module/setup/interview for the panel and objective models"]:::doc_writer
    K22["K22 · 🐍 implementer<br/>Read the interview catalogues, coverage, fragments and proposal markers from app.yaml"]:::implementer
    K23["K23 · 🐍 implementer<br/>Read the spec kinds and templates from app.yaml, and move the page templates to conf/templates/spec/"]:::implementer
    K24["K24 · 🐍 implementer<br/>Move the AI adapters' templates to conf/templates/adapter/ai/ and their catalogues to app.yaml"]:::implementer
    K26["K26 · 🐍 implementer<br/>Read the scan patterns, comment styles, vendor words and model catalogues from app.yaml, and move the Git adapters' templates"]:::implementer
    K31["K31 · 🐍 implementer<br/>Move the ticket page and the agents' prompts to conf/templates/ticket/"]:::implementer
    K32["K32 · 📝 doc-writer<br/>Specifications: decision D55 and the pages that say where data and templates live"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K14["K14 · 🐍 implementer<br/>Implement HeadlessProposalAgent and its briefs catalogue: panel agents through the AI coding tool adapter"]:::implementer
    K15["K15 · 🐍 implementer<br/>Implement InterviewFacilitation: the opt-in entry, off by default, failures change nothing"]:::implementer
    K25["K25 · 🐍 implementer<br/>Move the language packs' templates to conf/templates/pack/ and their rules and hook sets to app.yaml"]:::implementer
    K29["K29 · 📝 doc-writer<br/>READMEs of the five AI adapters"]:::doc_writer
    K30["K30 · 📝 doc-writer<br/>READMEs of engine/managed, module/lifecycle, module/spec and core/terminal"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K17["K17 · 📝 doc-writer<br/>Update the README and graph of src/hscaffold/module/setup for the interview facilitation"]:::doc_writer
    K19["K19 · 🐍 implementer<br/>Convention rule data-placement: YAML only in conf/, Markdown only in conf/templates/ but README.md"]:::implementer
    K28["K28 · 📝 doc-writer<br/>READMEs of src/hscaffold/conf, of core/config and of the package"]:::doc_writer
    K33["K33 · 📝 doc-writer<br/>READMEs of the Git adapters and of the language packs"]:::doc_writer
    K34["K34 · 📝 doc-writer<br/>READMEs of extension/catalog, extension/registry, module/rule and module/ticket"]:::doc_writer
  end
  K01 --> K08
  K02 --> K09
  K03 --> K10
  K18 --> K21
  K20 --> K27
  K03 --> K11
  K08 --> K11
  K10 --> K11
  K05 --> K12
  K08 --> K12
  K10 --> K12
  K06 --> K13
  K09 --> K13
  K10 --> K13
  K08 --> K16
  K09 --> K16
  K18 --> K22
  K21 --> K22
  K18 --> K23
  K21 --> K23
  K18 --> K24
  K21 --> K24
  K18 --> K26
  K21 --> K26
  K18 --> K31
  K21 --> K31
  K21 --> K32
  K04 --> K14
  K08 --> K14
  K10 --> K14
  K11 --> K14
  K21 --> K14
  K03 --> K15
  K07 --> K15
  K11 --> K15
  K12 --> K15
  K18 --> K25
  K21 --> K25
  K24 --> K25
  K24 --> K29
  K23 --> K30
  K24 --> K30
  K26 --> K30
  K27 --> K30
  K10 --> K17
  K11 --> K17
  K12 --> K17
  K13 --> K17
  K14 --> K17
  K15 --> K17
  K22 --> K17
  K24 --> K17
  K25 --> K17
  K14 --> K19
  K22 --> K19
  K23 --> K19
  K24 --> K19
  K25 --> K19
  K26 --> K19
  K27 --> K19
  K31 --> K19
  K14 --> K28
  K21 --> K28
  K22 --> K28
  K23 --> K28
  K24 --> K28
  K25 --> K28
  K26 --> K28
  K27 --> K28
  K31 --> K28
  K22 --> K33
  K25 --> K33
  K26 --> K33
  K25 --> K34
  K26 --> K34
  K31 --> K34
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the panel models: PanelRole, FacilitationTechnique, PanelProposal, PanelAsk, PanelBriefs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/model/module/setup/interview/panel/test_enums.py`
- `tests/model/module/setup/interview/panel/proposal/test_proposal.py`
- `tests/model/module/setup/interview/panel/ask/test_ask.py`
- `tests/model/module/setup/interview/panel/brief/test_brief.py`

**Done when:** `uv run pytest --collect-only tests/model/module/setup/interview/panel` fails only on ModuleNotFoundError of hscaffold.model.module.setup.interview.panel modules, `uv run ruff check tests/model/module/setup/interview/panel` passes, and `uv run pytest tests/convention -n 2` reports no breach in these files.

**Brief:**

Write the tests, before the code, of the panel models of the interview facilitation, exactly on the interface of this task (the implementer K08 gets the same text).

Specifications: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08: the five roles, the techniques, each proposal says which role made it and why), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md (BR-F11-03), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md (BR-F11-04: the recommended option first), docs/specs/03-technical/repository-layout.md.

What to write:
- tests/model/module/setup/interview/panel/test_enums.py: one TestEnums class with the values of FacilitationTechnique and PanelRole, all kebab-case (D38) and unique.
- tests/model/module/setup/interview/panel/proposal/test_proposal.py: TestPanelProposal with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip), plus tests for these cases: neither or both of role and technique is refused with SEPanelProposalNoAuthor; the recommended option not first, or two recommended options, is refused with SEPanelProposalOptionOrder; fewer than 2 or more than 4 options is refused with SEPanelProposalInvalidOptions; made_by gives the role value, or the technique value.
- tests/model/module/setup/interview/panel/ask/test_ask.py: TestPanelAsk with the six tests and the author rule.
- tests/model/module/setup/interview/panel/brief/test_brief.py: TestPanelBriefs with the six tests. A missing role or technique, or an empty brief, is refused.

Rules: AGENT.md "Tests" (one Test&lt;Subject> class per file, no __init__.py, tests named as sentences, pytest.raises on the specific exception, parametrize for cases of one behaviour, no unittest.mock). See tests/model/module/setup/interview/answer/test_answer.py for the six-test shape on an InterviewModel. Import QuestionOption from hscaffold.model.module.setup.interview.question.option.option. Change no file outside this task's list.

Interface (the tests and the code meet on it): Module hscaffold.model.module.setup.interview.panel.enums (file src/hscaffold/model/module/setup/interview/panel/enums.py). The enums are sorted by name, each a @unique StrEnum with its members under Attributes:
- class FacilitationTechnique(StrEnum): ADVANCED_ELICITATION = "advanced-elicitation", BRAINSTORMING = "brainstorming", PRFAQ = "prfaq", PROBE = "probe" (probes of edge cases and prohibitions).
- class PanelRole(StrEnum): ANALYST = "analyst", ARCHITECT = "architect", PRODUCT_MANAGER = "product-manager", PRODUCT_OWNER = "product-owner", UX_DESIGNER = "ux-designer".

Module hscaffold.model.module.setup.interview.panel.proposal.proposal:
- class PanelProposal(InterviewModel), one proposal of one author. The base is hscaffold.model.module.setup.interview.model.InterviewModel, and model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True).
  - OPTIONS_MIN: ClassVar[int] = 2; OPTIONS_MAX: ClassVar[int] = 4
  - role: Optional[PanelRole] = None (a PanelRole or its value)
  - technique: Optional[FacilitationTechnique] = None (a FacilitationTechnique or its value)
  - topic_id: str (stripped, non-empty, no whitespace)
  - question: str (stripped, non-empty)
  - reason: str (stripped, non-empty: why the author proposes it)
  - options: List[QuestionOption]. QuestionOption is hscaffold.model.module.setup.interview.question.option.option.QuestionOption, and dicts are accepted. There are OPTIONS_MIN to OPTIONS_MAX items with unique ids, at most one is recommended, and the recommended one is first.
  - @property made_by -> str: role.value when role is set, else technique.value
  - @model_validator(mode="after") validate_author: exactly one of role and technique is set.
- Exceptions in package hscaffold.model.module.setup.interview.panel.proposal.exception, file panel_proposal_exceptions.py, re-exported by the package __init__.py in a sorted __all__. Each takes (cause: str, action: str). SEInvalidPanelProposalException(SEInvalidModelException) comes first, then its subclasses:
  - SEPanelProposalInvalidOptions: not a list, too few or too many, an invalid item, or a repeated id.
  - SEPanelProposalInvalidQuestion, SEPanelProposalInvalidReason, SEPanelProposalInvalidRole, SEPanelProposalInvalidTechnique, SEPanelProposalInvalidTopicId.
  - SEPanelProposalNoAuthor: neither or both of role and technique.
  - SEPanelProposalOptionOrder: more than one recommended option, or the recommended one not first.

Module hscaffold.model.module.setup.interview.panel.ask.ask:
- class PanelAsk(InterviewModel) (the same model_config), what one agent of the panel or of a technique is asked:
  - role: Optional[PanelRole] = None; technique: Optional[FacilitationTechnique] = None
  - topic_id: str (stripped, non-empty, no whitespace)
  - record_text: str (the text of INTERVIEW.md, non-empty after stripping, kept as given)
  - @model_validator(mode="after") validate_author: exactly one of role and technique is set.
- Exceptions in package hscaffold.model.module.setup.interview.panel.ask.exception, file panel_ask_exceptions.py: SEInvalidPanelAskException(SEInvalidModelException) first, then SEPanelAskInvalidRecordText, SEPanelAskInvalidRole, SEPanelAskInvalidTechnique, SEPanelAskInvalidTopicId and SEPanelAskNoAuthor.

Module hscaffold.model.module.setup.interview.panel.brief.brief:
- class PanelBriefs(InterviewModel) (the same model_config), the brief each role agent and each technique agent is given, read from a YAML catalogue:
  - roles: Dict[PanelRole, str]. The keys are PanelRole members or their values. Every PanelRole has exactly one brief, stripped and non-empty.
  - techniques: Dict[FacilitationTechnique, str]. The same rule for every FacilitationTechnique.
- Exceptions in package hscaffold.model.module.setup.interview.panel.brief.exception, file panel_briefs_exceptions.py: SEInvalidPanelBriefsException(SEInvalidModelException) first, then SEPanelBriefsInvalidRoles and SEPanelBriefsInvalidTechniques.

SEInvalidModelException is hscaffold.core.exception.SEInvalidModelException. Validators are named validate_&lt;field> and use mode="before". Each raises its field's own exception, turns None into the default where there is one, and rejects bool where a str is expected. The models never log.

### <a id="k02"></a>K02: Tests of the objective models: ObjectiveBand and InterviewObjective

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/module/setup/interview/objective/test_enums.py`
- `tests/model/module/setup/interview/objective/test_objective.py`

**Done when:** `uv run pytest --collect-only tests/model/module/setup/interview/objective` fails only on ModuleNotFoundError of hscaffold.model.module.setup.interview.objective modules, `uv run ruff check tests/model/module/setup/interview/objective` passes, and `uv run pytest tests/convention -n 2` reports no breach in these files.

**Brief:**

Write the tests, before the code, of the objective models of the three bands, exactly on the interface of this task (the implementer K09 gets the same text).

Specifications: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-08-objectives-are-stated-in-three-bands.md (BR-F11-08: Passable, Good and Excellent; one value is kept and never refused; an objective with no scale has one value), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47: the checks ask and never refuse), docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08 step 7).

What to write:
- tests/model/module/setup/interview/objective/test_enums.py: TestEnums with the three values and their order.
- tests/model/module/setup/interview/objective/test_objective.py: TestInterviewObjective with the six model tests of AGENT.md, plus tests for these cases: an objective with one value, or with two, is valid; an objective with no value is refused with SEInterviewObjectiveNoValue; an empty band string is refused with SEInterviewObjectiveInvalidBand; a non-bool scaled is refused; value(band) gives each band's value.

Rules: AGENT.md "Tests". See tests/model/module/setup/interview/answer/test_answer.py for the shape. Change no other file.

Interface (the tests and the code meet on it): Module hscaffold.model.module.setup.interview.objective.enums (src/hscaffold/model/module/setup/interview/objective/enums.py):
- @unique class ObjectiveBand(StrEnum): PASSABLE = "passable", GOOD = "good", EXCELLENT = "excellent", declared in that order (the order the bands are asked).

Module hscaffold.model.module.setup.interview.objective.objective:
- class InterviewObjective(InterviewModel), one objective of the product with its three bands (BR-F11-08). The base is hscaffold.model.module.setup.interview.model.InterviewModel, and model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True).
  - name: str (stripped, non-empty)
  - passable: Optional[str] = None; good: Optional[str] = None; excellent: Optional[str] = None. Each is stripped and non-empty, or None. An empty string is refused, never turned into None.
  - scaled: bool = True. False for an objective with no scale, such as a yes or no, which has one value. Only a bool is accepted, and None becomes the default.
  - def value(self, band: ObjectiveBand) -> Optional[str]: the value of that band (a match on the band).
  - @model_validator(mode="after") validate_value: at least one band has a value.
  - An objective with one value or two values is valid: it is never refused for missing bands.
- Exceptions in package hscaffold.model.module.setup.interview.objective.exception, file interview_objective_exceptions.py, re-exported in a sorted __all__. Each takes (cause: str, action: str). SEInvalidInterviewObjectiveException(SEInvalidModelException) comes first, then SEInterviewObjectiveInvalidBand (for passable, good or excellent), SEInterviewObjectiveInvalidName, SEInterviewObjectiveInvalidScaled and SEInterviewObjectiveNoValue.

Validators are named validate_&lt;field>, use mode="before", raise their own exception and reject bool where a str is expected. The model never logs.

### <a id="k03"></a>K03: Tests of the facilitation errors, a stand-in proposal agent and InterviewPanel

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10), [K11](#k11), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/setup/interview/facilitation/exception/test_facilitation_errors.py`
- `tests/module/setup/interview/facilitation/stand_in_agent.py`
- `tests/module/setup/interview/facilitation/panel/test_panel.py`

**Done when:** `uv run pytest --collect-only tests/module/setup/interview/facilitation/exception tests/module/setup/interview/facilitation/panel` fails only on ModuleNotFoundError of the hscaffold.module.setup.interview.facilitation or hscaffold.model.module.setup.interview.panel modules, `uv run ruff check tests/module/setup/interview/facilitation` passes, and `uv run pytest tests/convention -n 2` reports no breach in these files.

**Brief:**

Write the tests, before the code, of the facilitation errors and of the panel of role agents, exactly on the interface of this task (the implementers K10 and K11 get the same text). Also write the stand-in agent that every facilitation test uses.

Specifications: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08: steps 2 to 4, alternative flow 2 for picking the roles, error flow 1), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md (BR-F11-03), docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md (REQ-T06-02).

What to write:
- tests/module/setup/interview/facilitation/stand_in_agent.py holds one class, StandInProposalAgent(ProposalAgent). K07 imports it in the same wave, so keep exactly this contract.
  - Constructor: (proposals: Optional[Dict[str, List[PanelProposal]]] = None, failures: Optional[Dict[str, SEFacilitationAgentFailed]] = None), keyed by author value (a role or technique value).
  - It keeps every ask it receives in self.asks: List[PanelAsk].
  - propose(ask) returns the proposals of the ask's author (role value, else technique value), or [] when there are none, and raises the failure given for that author.
  - Write it with a short class docstring. Test files and helpers need no banners.
- tests/module/setup/interview/facilitation/exception/test_facilitation_errors.py: TestFacilitationErrors. Test the bases, the EXIT_CODE of each error, and that cause and action are kept.
- tests/module/setup/interview/facilitation/panel/test_panel.py: TestInterviewPanel. Test acceptance criterion 2 of TICKET.md:
  - With stand-in agents, each role gets its own ask, holding only the record text and the topic, never another role's proposals.
  - Each proposal says which role made it (made_by).
  - Without roles, the five ROLES are asked. With chosen roles, only those are asked.
  - Duplicates are merged, and the first author is kept.
  - One failing role makes read raise SEFacilitationAgentFailed.
  - An empty roles list asks nothing.

A coroutine is called through asyncio.run in a plain test, never an async test, a marker or a runner (convention rule async-test). Build PanelProposal with options as QuestionOption (hscaffold.model.module.setup.interview.question.option.option), the recommended one first. Rules: AGENT.md "Tests", no unittest.mock. Change no other file.

Interface (the tests and the code meet on it): Package hscaffold.module.setup.interview.facilitation.exception (folder src/hscaffold/module/setup/interview/facilitation/exception/, file facilitation_errors.py, re-exported by __init__.py in a sorted __all__):
- class SEFacilitationError(SEError): the base of every error of the facilitation. SEError is hscaffold.core.exception.SEError, with constructor (cause: str, action: str) and attributes cause and action. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums.ExitCode).
- class SEFacilitationAgentFailed(SEFacilitationError): raised when an agent of the panel or of a technique fails or gives no readable proposals. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE.
- class SEFacilitationTopicUnknown(SEFacilitationError): raised when the topic asked for is not in the record. EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.

Module hscaffold.module.setup.interview.facilitation.agent.agent:
- class ProposalAgent(ABC): an agent that reads the record and proposes.
  - @abstractmethod async def propose(self, ask: PanelAsk) -> List[PanelProposal]: the proposals of the ask's author (ask.role or ask.technique) on ask.topic_id. Each has the ask's role, technique and topic_id, and the list may be empty. Raises SEFacilitationAgentFailed.

Module hscaffold.module.setup.interview.facilitation.panel.panel:
- class InterviewPanel: the panel of role agents, each reading the record alone (UC-F11-08 steps 2 to 4).
  - ROLES: ClassVar[Tuple[PanelRole, ...]] = (PanelRole.ANALYST, PanelRole.PRODUCT_MANAGER, PanelRole.UX_DESIGNER, PanelRole.ARCHITECT, PanelRole.PRODUCT_OWNER)
  - def __init__(self, agent: ProposalAgent, logger: Optional[Logger] = None) -> None; attributes agent and logger.
  - def merge(self, found: Sequence[Sequence[PanelProposal]]) -> List[PanelProposal]: the proposals in order. A proposal is dropped when its question, case-folded with its whitespace collapsed to single spaces, equals an earlier one's, so the first author is kept.
  - async def read(self, record_text: str, topic_id: str, roles: Optional[Sequence[PanelRole]] = None) -> List[PanelProposal]:
    - Builds one PanelAsk(role=role, topic_id=topic_id, record_text=record_text) per role: ROLES when roles is None, else the roles given, each once, in the order given.
    - Asks them all at once with asyncio.gather, so that no ask holds another role's proposals.
    - Returns merge() of the results, in role order.
    - Raises SEFacilitationAgentFailed when any role's agent raises it: the first failing role's error, re-raised after every ask has ended.
    - An empty roles sequence asks no agent and returns [].

It is built on these models:
- PanelRole: hscaffold.model.module.setup.interview.panel.enums.
- PanelAsk: hscaffold.model.module.setup.interview.panel.ask.ask, with fields role: Optional[PanelRole], technique: Optional[FacilitationTechnique], topic_id: str and record_text: str, and exactly one of role and technique.
- PanelProposal: hscaffold.model.module.setup.interview.panel.proposal.proposal, with fields role: Optional[PanelRole], technique: Optional[FacilitationTechnique], topic_id: str, question: str, reason: str, options: List[QuestionOption] (2 to 4, the recommended one first), and the property made_by -> str (the role value, else the technique value).

### <a id="k04"></a>K04: Tests of HeadlessProposalAgent, the panel agent run through the AI coding tool adapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/setup/interview/facilitation/agent/headless/test_headless.py`

**Done when:** `uv run pytest --collect-only tests/module/setup/interview/facilitation/agent` fails only on ModuleNotFoundError of the new hscaffold modules, `uv run ruff check tests/module/setup/interview/facilitation/agent` passes, and `uv run pytest tests/convention -n 2` reports no breach in this file.

**Brief:**

Write the tests, before the code, of the agent that runs one panel role, or one technique, through the AI coding tool adapter's headless mode. Use exactly the interface of this task (the implementer K14 gets the same text).

Specifications: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md (REQ-T06-02), docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08: the panel proposes and never answers; error flow 1), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md (BR-F11-03).

What to write: tests/module/setup/interview/facilitation/agent/headless/test_headless.py, with one TestHeadlessProposalAgent class.
- Use the real stand-in tool of the orchestrator's tests, tests.engine.orchestrator.run.agent.stand_in_ai_tool.StandInAiToolAdapter, whose script prints the tool's output. Read tests/engine/orchestrator/run/agent/test_run.py and stand_in_output.py to see how a printed JSON object becomes AgentOutput.result.
- Pass a PanelBriefs built in the test, so that the tests do not depend on app.yaml. Add one test that the default constructor reads the shipped section interview-briefs of app.yaml, with a brief for every role and technique.
- Cases:
  - request(ask) for a role and for a technique: the task id, tier MID, tools [], the worktree, the timeout, and the brief and record text in the prompt.
  - propose returns one PanelProposal per item, each carrying the ask's role or technique and topic.
  - An empty proposals list gives [].
  - Each of these raises SEFacilitationAgentFailed: a tool with no headless mode (with_headless=False), output that is not JSON, a result without "proposals", an item that is not a valid proposal (for example one option only), and a failing script (non-zero exit).

Rules: AGENT.md "Tests", no unittest.mock, a coroutine called through asyncio.run in a plain test, never an async test (convention rule async-test). Change no other file.

Interface (the tests and the code meet on it): Module hscaffold.module.setup.interview.facilitation.agent.headless.headless, with its briefs in the section interview-briefs of src/hscaffold/conf/app.yaml:
- class HeadlessProposalAgent(ProposalAgent): runs one agent per ask through the AI coding tool adapter's headless mode (REQ-T06-02). ProposalAgent is hscaffold.module.setup.interview.facilitation.agent.agent.ProposalAgent(ABC), with the abstract method async def propose(self, ask: PanelAsk) -> List[PanelProposal].
  - BRIEFS_SECTION: ClassVar[str] = "interview-briefs"
  - PROPOSALS_KEY: ClassVar[str] = "proposals"
  - TASK_ID: ClassVar[str] = "interview-{author}"
  - TIER: ClassVar[AgentTier] = AgentTier.MID
  - TIMEOUT_S: ClassVar[int] = 600
  - PROMPT: ClassVar[str]: the prompt template, with the fields {brief}, {topic_id} and {record_text}. It asks for one JSON object {"proposals": [{"question": str, "reason": str, "options": [{"id": str, "label": str, "recommended": bool}]}]}, with 2 to 4 options and the recommended one first, and it says that the agent proposes and never answers for the person.
  - def __init__(self, adapter: AiToolAdapter, project_root: Path, briefs: Optional[PanelBriefs] = None, logger: Optional[Logger] = None) -> None. Attributes: adapter, project_root, briefs and logger. When briefs is None, it is PanelBriefs.model_validate(AppConfigFile().section(BRIEFS_SECTION)).
  - def request(self, ask: PanelAsk) -> AgentRequest. The request has:
    - task_id: TASK_ID.format(author=&lt;ask.role.value, else ask.technique.value>)
    - tier: TIER
    - prompt: PROMPT filled with the author's brief (briefs.roles[ask.role] or briefs.techniques[ask.technique]), ask.topic_id and ask.record_text
    - tools: [] (the agent may not read, edit, write or run anything)
    - worktree: str(project_root)
    - timeout_s: TIMEOUT_S
  - async def propose(self, ask: PanelAsk) -> List[PanelProposal]:
    - Creates the run with AgentRunFactory(adapter, request(ask)).create(), never AgentRun's constructor, and awaits run.execute().
    - Reads run.result.output.result[PROPOSALS_KEY], a list of objects with question, reason and options.
    - Returns one PanelProposal(role=ask.role, technique=ask.technique, topic_id=ask.topic_id, question=..., reason=..., options=...) per item, in order. An empty list gives [].
    - Raises SEFacilitationAgentFailed (hscaffold.module.setup.interview.facilitation.exception), raised from the cause, never a raw adapter, run or model error. It is raised when:
      - the run raises SEAgentRunError (hscaffold.engine.orchestrator.run.agent.exception);
      - the run ends with a status other than AgentStatus.DONE;
      - the run has no structured result, or no PROPOSALS_KEY list;
      - an item is not an object or not a valid PanelProposal (SEInvalidModelException).

It is built on:
- AiToolAdapter: hscaffold.extension.adapter.ai.tool.
- AgentRunFactory: hscaffold.engine.orchestrator.run.agent.factory.factory. create() -> AgentRun; AgentRun.execute(); AgentRun.result: Optional[AgentResult] with status: AgentStatus and output: AgentOutput, whose result is Optional[Dict[str, JsonValue]].
- AgentRequest: hscaffold.model.extension.adapter.ai.run.request.request, with task_id, tier, prompt, tools, worktree and timeout_s.
- AgentTier and AgentStatus: hscaffold.model.extension.adapter.ai.run.enums.
- PanelAsk (role, technique, topic_id, record_text), PanelBriefs (roles: Dict[PanelRole, str], techniques: Dict[FacilitationTechnique, str]) and PanelProposal (role, technique, topic_id, question, reason, options, made_by), of hscaffold.model.module.setup.interview.panel.ask.ask, .brief.brief and .proposal.proposal.
- AppConfigFile: hscaffold.core.config.app.file (K21), with section(*keys: str) -> JsonValue.

### <a id="k05"></a>K05: Tests of ProposalChoice: one proposal at a time, only a chosen one enters the record

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/setup/interview/facilitation/choice/test_choice.py`
- `tests/module/setup/interview/facilitation/choice/conftest.py`

**Done when:** `uv run pytest --collect-only tests/module/setup/interview/facilitation/choice` fails only on ModuleNotFoundError of the new hscaffold modules, `uv run ruff check tests/module/setup/interview/facilitation/choice` passes, and `uv run pytest tests/convention -n 2` reports no breach in these files.

**Brief:**

Write the tests, before the code, of the screen that shows the proposals one at a time and records only what the person chooses. Use exactly the interface of this task (the implementer K12 gets the same text).

Specifications: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md (BR-F11-03), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md (BR-F11-04), docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md (E-F11-04: given-by is the person, never the agent), docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08: steps 4 and 5, alternative flow 3, error flow 3).

What to write: tests/module/setup/interview/facilitation/choice/test_choice.py, with one TestProposalChoice class, and fixtures in conftest.py beside it.
- Build the record with AnswerRecorder().begin(...) and InterviewTopic of hscaffold.model.module.setup.interview.record.topic.topic (see tests/module/setup/interview/answer/test_recorder.py).
- Drive the console with tests.module.lifecycle.tty.TtyProbe, as tests/module/setup/interview/mode/revisit/helpers.py does: TerminalConsole(probe=...) with the person's replies on its input.
- Cover acceptance criterion 3 of TICKET.md:
  - A kept option is answered, given by the person, with the role as its source.
  - A typed answer (0, then text) is answered by the person.
  - "reject" records nothing.
  - "stop" and the end of input drop the rest.
  - An unknown reply asks again.
  - Nothing is ever recorded in state proposed, and the record given is not changed.
- Also cover question(): the next answer id of the topic, the options in order with proposed_from set to the author, the recommended one first, and SEFacilitationTopicUnknown for a topic the record lacks.
- Check that the author and the reason are printed.

Rules: AGENT.md "Tests", no unittest.mock. Change no other file.

Interface (the tests and the code meet on it): Module hscaffold.module.setup.interview.facilitation.choice.choice:
- class ProposalChoice: shows the proposals one at a time, the recommended option first, and records only what the person chooses, as the person's answer (BR-F11-03, BR-F11-04).
  - FREE: ClassVar[str] = "0"; REJECT: ClassVar[str] = "reject"; STOP: ClassVar[str] = "stop"
  - MADE_BY: ClassVar[str] = "Proposed by {author}: {reason}"
  - ACTIONS: ClassVar[str] = 'Type a number to keep that option, 0 to type your own answer, "reject" to drop the proposal or "stop" to end.'
  - TYPE_ANSWER: ClassVar[str] = "Type your answer."
  - def __init__(self, today: date, console: Optional[TerminalConsole] = None, recorder: Optional[AnswerRecorder] = None, screen: Optional[QuestionScreen] = None, logger: Optional[Logger] = None) -> None. Attributes: today; console (TerminalConsole() when None); recorder (AnswerRecorder() when None); screen (QuestionScreen(self.console) when None); logger.
  - def question(self, record: InterviewRecord, proposal: PanelProposal) -> InterviewQuestion. The question has:
    - id: f"{proposal.topic_id}.{n}", with n one more than the highest n of the topic's answer ids (1 for a topic with none)
    - topic_id, topic_title and part: from the record's topic
    - position: the 1-based rank of the topic among the record's topics of the same part; total: their count
    - text: proposal.question
    - options: the proposal's options in their order, each a copy with proposed_from=proposal.made_by
    - harness_key: None
    It raises SEFacilitationTopicUnknown when the record has no topic proposal.topic_id.
  - def choose(self, record: InterviewRecord, proposals: Sequence[PanelProposal], person: str) -> InterviewRecord. For each proposal in order, one at a time, it builds question(current record, proposal), calls screen.display(question) and console.write(MADE_BY.format(author=proposal.made_by, reason=proposal.reason)), then reads console.read(ACTIONS):
    - An option number, "1" to str(len(options)): recorder.choose(record, question, option.id, person, today), so the answer is answered, given by person, with the author as its source.
    - FREE: reads console.read(TYPE_ANSWER). A non-empty text gives recorder.type_answer(record, question, text, person, today). An empty text or None drops the proposal.
    - REJECT: drops the proposal and records nothing.
    - STOP, or None (end of input): stops. This proposal and the ones not shown yet are dropped.
    - Any other reply: ACTIONS is asked again for the same proposal.
    Replies are compared stripped and case-folded. It returns the new record, which holds only the options kept and the answers typed, each answered and given by person. No proposal is ever recorded unchosen or in state proposed. It raises SEFacilitationTopicUnknown.

It is built on:
- PanelProposal: hscaffold.model.module.setup.interview.panel.proposal.proposal, with role, technique, topic_id, question, reason, options: List[QuestionOption] and the property made_by -> str.
- InterviewRecord: hscaffold.model.module.setup.interview.record.record, with topics and topic(topic_id) -> Optional[InterviewTopic].
- InterviewQuestion: hscaffold.model.module.setup.interview.question.question.
- QuestionOption: hscaffold.model.module.setup.interview.question.option.option.
- AnswerRecorder: hscaffold.module.setup.interview.answer.recorder, with choose and type_answer.
- QuestionScreen: hscaffold.module.setup.interview.question.screen, with display(question).
- TerminalConsole: hscaffold.core.terminal.output.console.console, with write(text) and read(question) -> Optional[str].
- SEFacilitationTopicUnknown: hscaffold.module.setup.interview.facilitation.exception.

### <a id="k06"></a>K06: Tests of ObjectiveBandAsk: three bands asked, one value kept, never refused

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/setup/interview/facilitation/band/test_band.py`
- `tests/module/setup/interview/facilitation/band/conftest.py`

**Done when:** `uv run pytest --collect-only tests/module/setup/interview/facilitation/band` fails only on ModuleNotFoundError of the new hscaffold modules, `uv run ruff check tests/module/setup/interview/facilitation/band` passes, and `uv run pytest tests/convention -n 2` reports no breach in these files.

**Brief:**

Write the tests, before the code, of the asking of the three bands of an objective. Use exactly the interface of this task (the implementer K13 gets the same text).

Specifications: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-08-objectives-are-stated-in-three-bands.md (BR-F11-08, and its examples table), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47: ask, never refuse), docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md (E-F11-04: open answers with their reason), docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08 step 7).

What to write: tests/module/setup/interview/facilitation/band/test_band.py, with one TestObjectiveBandAsk class, and fixtures in conftest.py beside it.
- Build the record with AnswerRecorder().begin(...) (see tests/module/setup/interview/answer/test_recorder.py).
- Drive the console with tests.module.lifecycle.tty.TtyProbe (see tests/module/setup/interview/mode/revisit/helpers.py).
- Cover acceptance criterion 4 of TICKET.md:
  - missing() lists the bands without a value, and lists none for an unscaled objective.
  - An objective with one value keeps it, and only the other two bands are asked.
  - Typed values fill the bands. An empty reply leaves a band open. The end of input leaves the rest open.
  - Nothing is refused.
  - record() writes one answered answer with the kept bands, given by the person, and one open answer per band left open, with its question as the reason and the next ids of the topic.
  - An objective with all three bands gives no open answer.

Rules: AGENT.md "Tests", no unittest.mock. Change no other file.

Interface (the tests and the code meet on it): Module hscaffold.module.setup.interview.facilitation.band.band:
- class ObjectiveBandAsk: asks each objective for its three bands, Passable, Good and Excellent. It keeps a value given and never refuses (BR-F11-08, D47).
  - BAND_QUESTION: ClassVar[str] = "Which value is {band} for {name}? Press Enter to leave it open."
  - OPEN_REASON: ClassVar[str] = "Which value is {band} for {name}?"
  - KEPT: ClassVar[str] = "{band}: {value}."
  - {band} is always band.value.capitalize() ("Passable", "Good", "Excellent"), and {name} is the objective's name.
  - def __init__(self, today: date, console: Optional[TerminalConsole] = None, recorder: Optional[AnswerRecorder] = None, logger: Optional[Logger] = None) -> None. Attributes: today; console (TerminalConsole() when None); recorder (AnswerRecorder() when None); logger.
  - def missing(self, objective: InterviewObjective) -> List[ObjectiveBand]: the bands with no value, in ObjectiveBand order. [] for an objective with scaled False.
  - def ask(self, objective: InterviewObjective) -> InterviewObjective:
    - Keeps every value given.
    - For each missing band, in order, reads console.read(BAND_QUESTION.format(band=..., name=objective.name)).
    - A non-empty reply fills the band. An empty reply leaves it open. None (end of input) leaves it and every later band open, and asks no more.
    - Returns a new objective, and never raises for an objective with one value.
  - def record(self, record: InterviewRecord, question: InterviewQuestion, objective: InterviewObjective, person: str) -> InterviewRecord:
    - Records recorder.type_answer(record, question, text, person, today). The text is KEPT.format(band=..., value=...) for each band with a value, in band order, joined by one space.
    - Then, for each band of missing(objective), records recorder.leave_open(record, open_question, OPEN_REASON.format(band=..., name=objective.name), person, today). open_question is question.model_copy(update={"id": f"{question.topic_id}.{n}", "text": OPEN_REASON.format(...), "options": [], "harness_key": None}), with n one more than the highest n of the topic's answer ids in the current record.
    - Returns the new record.
    - Raises SEInterviewTopicUnknown (hscaffold.module.setup.interview.exception, from AnswerRecorder) when the record has no topic question.topic_id.

It is built on:
- ObjectiveBand: hscaffold.model.module.setup.interview.objective.enums, with PASSABLE, GOOD and EXCELLENT in that order.
- InterviewObjective: hscaffold.model.module.setup.interview.objective.objective, with name, passable, good and excellent (Optional[str]), scaled (bool, default True) and value(band) -> Optional[str]. At least one band has a value.
- InterviewRecord: hscaffold.model.module.setup.interview.record.record.
- InterviewQuestion: hscaffold.model.module.setup.interview.question.question.
- AnswerRecorder: hscaffold.module.setup.interview.answer.recorder, with type_answer and leave_open.
- TerminalConsole: hscaffold.core.terminal.output.console.console, with read(question) -> Optional[str].

### <a id="k07"></a>K07: Tests of InterviewFacilitation: off by default, panel, techniques with stop, failure leaves everything unchanged

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/setup/interview/facilitation/test_facilitation.py`

**Done when:** `uv run pytest --collect-only tests/module/setup/interview/facilitation/test_facilitation.py` fails only on ModuleNotFoundError of the new hscaffold modules or of tests.module.setup.interview.facilitation.stand_in_agent (written by K03 in the same wave), `uv run ruff check tests/module/setup/interview/facilitation/test_facilitation.py` passes, and `uv run pytest tests/convention -n 2` reports no breach in this file.

**Brief:**

Write the tests, before the code, of the entry of the facilitation. Use exactly the interface of this task (the implementer K15 gets the same text).

Specifications: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08: the main flow, alternative flows 1 and 3, error flows 1 and 2, and the acceptance criteria), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md (BR-F11-03), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47).

What to write: tests/module/setup/interview/facilitation/test_facilitation.py, with one TestInterviewFacilitation class.
- Use the stand-in agent tests.module.setup.interview.facilitation.stand_in_agent.StandInProposalAgent. Task K03 writes it in the same wave, so it may not exist yet when you start: import it by that path and do not write or change it. Its contract is fixed: StandInProposalAgent(ProposalAgent), constructor (proposals: Optional[Dict[str, List[PanelProposal]]] = None, failures: Optional[Dict[str, SEFacilitationAgentFailed]] = None), keyed by author value (a role or technique value); it keeps every ask in .asks: List[PanelAsk]; propose(ask) returns the author's proposals, or [], and raises the failure given for that author.
- Use a real ProposalChoice, driven through TerminalConsole(probe=tests.module.lifecycle.tty.TtyProbe(...)) (see tests/module/setup/interview/mode/revisit/helpers.py).
- Build records with AnswerRecorder().begin(...).
- Cover the acceptance criteria of TICKET.md:
  1. Facilitation off, or no agent: offered() is False, facilitate and run_technique return the record unchanged (equal), and the stand-in got no ask.
  2 and 3. Facilitation on: every role is asked, the person keeps one proposal and rejects the others, and only the kept one is in the record, answered by the person with the role as its source.
  5. A technique, for each FacilitationTechnique (parametrize): the person keeps the first proposal then types "stop", so the first stays and the rest is dropped.
  6. A failing agent: FAILED is printed with the cause, the record is returned unchanged, and a file written in tmp_path before the call (an INTERVIEW.md written with InterviewRecordFile) is byte-for-byte unchanged.
- Also: an unknown topic raises SEFacilitationTopicUnknown before any ask.

Rules: AGENT.md "Tests", no unittest.mock, a coroutine called through asyncio.run in a plain test, never an async test (convention rule async-test). Change no other file.

Interface (the tests and the code meet on it): Module hscaffold.module.setup.interview.facilitation.facilitation:
- class InterviewFacilitation: the opt-in facilitation of one topic of the interview (UC-F11-08). It is off by default, and then the interview is today's.
  - OFFER: ClassVar[str] = "Facilitate this topic"
  - FAILED: ClassVar[str] = "The facilitation could not run: {cause} The interview goes on without it."
  - def __init__(self, enabled: bool, choice: ProposalChoice, agent: Optional[ProposalAgent] = None, console: Optional[TerminalConsole] = None, record_file: Optional[InterviewRecordFile] = None, logger: Optional[Logger] = None) -> None. Attributes: enabled; choice; agent; console (TerminalConsole() when None); record_file (InterviewRecordFile() when None); logger.
  - def offered(self) -> bool: True only when enabled is True and an agent is set. With no AI coding tool set up, facilitation is not offered.
  - async def facilitate(self, record: InterviewRecord, topic_id: str, person: str, roles: Optional[Sequence[PanelRole]] = None) -> InterviewRecord:
    - When not offered(), returns the record given, unchanged, and asks no agent.
    - Else raises SEFacilitationTopicUnknown when record.topic(topic_id) is None, before any agent is asked.
    - Then proposals = await InterviewPanel(agent).read(record_file.to_text(record), topic_id, roles), and it returns choice.choose(record, proposals, person).
    - On SEFacilitationAgentFailed, it writes console.write(FAILED.format(cause=error.cause)), logs a WARNING and returns the record given, unchanged.
  - async def run_technique(self, record: InterviewRecord, topic_id: str, technique: FacilitationTechnique, person: str) -> InterviewRecord: the same, with one await agent.propose(PanelAsk(technique=technique, topic_id=topic_id, record_text=record_file.to_text(record))) instead of the panel. The person's "stop" keeps what was kept and drops the rest (ProposalChoice).
  - It never writes a file. The caller writes the record it returns, so a failure changes no file.

It is built on:
- InterviewPanel: hscaffold.module.setup.interview.facilitation.panel.panel. InterviewPanel(agent).read(record_text, topic_id, roles) -> List[PanelProposal], and it raises SEFacilitationAgentFailed.
- ProposalAgent: hscaffold.module.setup.interview.facilitation.agent.agent, with async propose(ask: PanelAsk) -> List[PanelProposal].
- ProposalChoice: hscaffold.module.setup.interview.facilitation.choice.choice. Constructor (today: date, console: Optional[TerminalConsole] = None, ...), and choose(record, proposals, person) -> InterviewRecord. The replies are an option number "1".."n" to keep, "0" then a text to type, "reject" and "stop".
- SEFacilitationAgentFailed and SEFacilitationTopicUnknown: hscaffold.module.setup.interview.facilitation.exception.
- PanelAsk, PanelRole and FacilitationTechnique: hscaffold.model.module.setup.interview.panel.ask.ask and hscaffold.model.module.setup.interview.panel.enums.
- InterviewRecordFile: hscaffold.module.setup.interview.record.record, with to_text(record) -> str.
- InterviewRecord: hscaffold.model.module.setup.interview.record.record.
- TerminalConsole: hscaffold.core.terminal.output.console.console.

### <a id="k18"></a>K18: Tests of AppConfigFile, of the merged conf/app.yaml and of the templates' place

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K21](#k21), [K22](#k22), [K23](#k23), [K24](#k24), [K26](#k26), [K31](#k31), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `tests/core/config/app/test_file.py`
- `tests/core/config/app/test_template_folder.py`
- `tests/core/config/app/test_section.py`
- `tests/core/config/app/exception/test_app_config_errors.py`

**Done when:** `uv run pytest tests/core/config/app -n 2 --collect-only` fails only on ModuleNotFoundError of hscaffold.core.config.app modules, and `uv run ruff check tests/core/config/app` prints no error.

**Brief:**

Write the tests, before the code, of the one configuration file of the engine.

Source: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the project the engine was extracted from. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).

What to write:
- tests/core/config/app/test_file.py: TestAppConfigFile. The shipped file is found without a path; section() gives the value under nested keys; a missing key raises SEAppConfigSectionMissing naming the keys, and find() gives None; a missing file and a file that is not YAML raise SEAppConfigUnreadable; the file is read once per instance (a second section() works after the file is removed); a path given to the constructor is used (tmp_path).
- tests/core/config/app/test_template_folder.py: TestTemplateFolder. owner_of and templates_of for the modules of PythonPack and ClaudeCodeAdapter (inspect.getfile), and for a module in tmp_path, which gives an empty owner and the folder 'templates' beside it.
- tests/core/config/app/test_section.py: TestSection, parametrised over every section of the list: each is present and is not empty.
- tests/core/config/app/exception/test_app_config_errors.py: TestAppConfigErrors: both errors subclass SEAppConfigError, which subclasses hscaffold.core.exception.SEError, with EXIT_CODE ExitCode.FAILURE, and the package's __all__ is sorted.

Sections of app.yaml, each equal to the parsed document of the file it replaces, keys kebab-case (D38), paths below src/hscaffold/:
- comment-styles: OverrideFolder.GENERAL_STYLES of engine/managed/override/override.py, file ending to comment style value
- scan-patterns: engine/managed/generation/scan/scan-patterns.yaml
- model-catalog: {anthropic, cursor, google, openai}: extension/catalog/data/&lt;provider>.yaml
- vendor-words: extension/registry/source/manifest/vendor.yaml
- interview-catalog: {functional, technical}: module/setup/interview/catalog/&lt;part>.yaml
- interview-coverage: {&lt;project&gt;}: module/setup/interview/catalog/coverage/&lt;project&gt;.yaml
- proposal-markers: module/setup/interview/question/proposal/proposal-markers.yaml
- spec-kinds: module/spec/page/kind/kinds.yaml
- spec-tree-kinds: module/spec/tree/kinds.yaml
- spec-templates: module/spec/page/template/templates.yaml
- pack: {python, typescript}, each {hook-set: hook/hook-set.yaml, interview: interview.yaml, rules: rule/rules.yaml} of extension/pack/&lt;pack>/
- adapter: {ai: {antigravity, cursor, gemini}}, each {templates: templates/templates.yaml} of extension/adapter/ai/&lt;adapter>/
K14 adds interview-briefs later. The two GitHub issue forms (bug-report.yml, feature-request.yml) are files copied into projects, not configuration: they are templates (K26). Any other YAML file found under src/hscaffold/ when the task starts gets its own section the same way, and is listed in the hand-off.

Interface:
Module hscaffold.core.config.app.file (src/hscaffold/core/config/app/file.py):
- class AppConfigFile: the one configuration file shipped with the engine, and the place of its templates. Constructor (path: Optional[Path] = None, logger: Optional[Logger] = None); path defaults to Path(hscaffold.__file__).resolve().parent / 'conf' / 'app.yaml'. ClassVars: FOLDER = 'conf', FILE_NAME = 'app.yaml', TEMPLATES_FOLDER = 'templates', EXTENSION_FOLDER = 'extension'.
- def section(self, *keys: str) -> JsonValue: the value under the keys, in order, as section('pack', 'python', 'rules'). The file is read and parsed once per instance, with yaml.safe_load and encoding utf-8. Raises SEAppConfigUnreadable (missing, unreadable or not YAML) and SEAppConfigSectionMissing (a key not found, naming the keys).
- def find(self, *keys: str) -> Optional[JsonValue]: the same, or None when a key is not found.
- def templates(self, *owner: str) -> Path: the folder conf/templates/&lt;owner...>, beside the file read.
- def owner_of(self, module: Path) -> Tuple[str, ...]: the folder names below hscaffold/extension/ of a module of a shipped pack or adapter: ('pack', 'python') for extension/pack/python/python.py, ('adapter', 'ai', 'claude') for extension/adapter/ai/claude/claude.py. An empty tuple for a module outside the engine (a pack or adapter of a third party, or of a test).
- def templates_of(self, module: Path) -> Path: templates(*owner_of(module)) for a shipped pack or adapter, else the folder 'templates' beside the module, as today, so that a pack or adapter of a third party (T3.27) keeps its own folder.
- SEAppConfigError(SEError), with SEAppConfigUnreadable and SEAppConfigSectionMissing, in src/hscaffold/core/config/app/exception/app_config_errors.py, re-exported by exception/__init__.py in a sorted __all__, EXIT_CODE ExitCode.FAILURE.
src/hscaffold/conf/ is data, not a Python package: it holds app.yaml, logger.yaml, README.md, templates/ and no Python file (the layer rule, D54).

Interface (the tests and the code meet on it): Module hscaffold.core.config.app.file (src/hscaffold/core/config/app/file.py):
- class AppConfigFile: the one configuration file shipped with the engine, and the place of its templates. Constructor (path: Optional[Path] = None, logger: Optional[Logger] = None); path defaults to Path(hscaffold.__file__).resolve().parent / 'conf' / 'app.yaml'. ClassVars: FOLDER = 'conf', FILE_NAME = 'app.yaml', TEMPLATES_FOLDER = 'templates', EXTENSION_FOLDER = 'extension'.
- def section(self, *keys: str) -> JsonValue: the value under the keys, in order, as section('pack', 'python', 'rules'). The file is read and parsed once per instance, with yaml.safe_load and encoding utf-8. Raises SEAppConfigUnreadable (missing, unreadable or not YAML) and SEAppConfigSectionMissing (a key not found, naming the keys).
- def find(self, *keys: str) -> Optional[JsonValue]: the same, or None when a key is not found.
- def templates(self, *owner: str) -> Path: the folder conf/templates/&lt;owner...>, beside the file read.
- def owner_of(self, module: Path) -> Tuple[str, ...]: the folder names below hscaffold/extension/ of a module of a shipped pack or adapter: ('pack', 'python') for extension/pack/python/python.py, ('adapter', 'ai', 'claude') for extension/adapter/ai/claude/claude.py. An empty tuple for a module outside the engine (a pack or adapter of a third party, or of a test).
- def templates_of(self, module: Path) -> Path: templates(*owner_of(module)) for a shipped pack or adapter, else the folder 'templates' beside the module, as today, so that a pack or adapter of a third party (T3.27) keeps its own folder.
- SEAppConfigError(SEError), with SEAppConfigUnreadable and SEAppConfigSectionMissing, in src/hscaffold/core/config/app/exception/app_config_errors.py, re-exported by exception/__init__.py in a sorted __all__, EXIT_CODE ExitCode.FAILURE.
src/hscaffold/conf/ is data, not a Python package: it holds app.yaml, logger.yaml, README.md, templates/ and no Python file (the layer rule, D54).

Sections of app.yaml, each equal to the parsed document of the file it replaces, keys kebab-case (D38), paths below src/hscaffold/:
- comment-styles: OverrideFolder.GENERAL_STYLES of engine/managed/override/override.py, file ending to comment style value
- scan-patterns: engine/managed/generation/scan/scan-patterns.yaml
- model-catalog: {anthropic, cursor, google, openai}: extension/catalog/data/&lt;provider>.yaml
- vendor-words: extension/registry/source/manifest/vendor.yaml
- interview-catalog: {functional, technical}: module/setup/interview/catalog/&lt;part>.yaml
- interview-coverage: {&lt;project&gt;}: module/setup/interview/catalog/coverage/&lt;project&gt;.yaml
- proposal-markers: module/setup/interview/question/proposal/proposal-markers.yaml
- spec-kinds: module/spec/page/kind/kinds.yaml
- spec-tree-kinds: module/spec/tree/kinds.yaml
- spec-templates: module/spec/page/template/templates.yaml
- pack: {python, typescript}, each {hook-set: hook/hook-set.yaml, interview: interview.yaml, rules: rule/rules.yaml} of extension/pack/&lt;pack>/
- adapter: {ai: {antigravity, cursor, gemini}}, each {templates: templates/templates.yaml} of extension/adapter/ai/&lt;adapter>/
K14 adds interview-briefs later. The two GitHub issue forms (bug-report.yml, feature-request.yml) are files copied into projects, not configuration: they are templates (K26). Any other YAML file found under src/hscaffold/ when the task starts gets its own section the same way, and is listed in the hand-off.

### <a id="k20"></a>K20: Tests of the logging set from conf/logger.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K27](#k27) |

**Files** (only this task may change them in its wave):

- `tests/core/terminal/log/test_setup.py`
- `tests/conftest.py`

**Done when:** `uv run pytest tests/core/terminal/log -n 2 --collect-only` loads, and `uv run ruff check tests/core/terminal tests/conftest.py` prints no error.

**Brief:**

Rewrite the tests of LogSetup for the logging read from src/hscaffold/conf/logger.yaml.

Source: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54). The source project's format: ../&lt;project&gt;/backend/platform/conf/logger.yaml (version 1, disable_existing_loggers false, colorlog.ColoredFormatter formatters console and file sharing one format, datefmt and log colours through YAML anchors, a StreamHandler console and a RotatingFileHandler file of 10 MiB with 5 backups, utf-8, loggers asyncio at WARNING, root at DEBUG).

Keep every test of tests/core/terminal/log/test_setup.py that still holds (the level variable, unknown levels, the secret mask), and add:
- the console handler writes to stderr, never stdout, at the level of HSCAFFOLD_LOG_LEVEL, WARNING when it is unset, empty or unknown;
- a command's stdout holds no log line, even at DEBUG;
- the file handler is a RotatingFileHandler of 10485760 bytes and 5 backups, utf-8, at DEBUG, in the log folder of the user (XDG_STATE_HOME or ~/.local/state, then hscaffold/logs/hscaffold.log; %LOCALAPPDATA%\hscaffold\logs on Windows), never in the working folder, and the folder is created when missing;
- a log folder that cannot be created leaves the console alone, with one WARNING, and the command still runs;
- the secret mask is on both handlers, so a token is masked in the file too;
- configure() called twice adds no second handler.
tests/conftest.py (new, for the whole suite): one autouse fixture that points XDG_STATE_HOME and LOCALAPPDATA at a temporary folder, so that no test writes into the person's own log folder.
Use tmp_path and monkeypatch for the environment; no unittest.mock.

Interface:
Class hscaffold.core.terminal.log.setup.LogSetup keeps its constructor (environment, mask, logger) and its public methods: is_known(), level() and configure() -> logging.Handler (the console handler). New: CONFIG_FILE: ClassVar[str] = 'logger.yaml', read from Path(hscaffold.__file__).resolve().parent / 'conf'; configure() applies it with logging.config.dictConfig after setting the console level from HSCAFFOLD_LOG_LEVEL and the file name from the user's log folder; LOG_FOLDER_VARIABLE: ClassVar[str] = 'XDG_STATE_HOME'. The SecretMask instance given to the constructor is the one on both handlers. src/hscaffold/conf/logger.yaml: the source project's layout with formatters console and file (colorlog.ColoredFormatter, the file one with force_color true), handlers console (logging.StreamHandler, stream ext://sys.stderr, formatter console, filters [secrets]) and file (logging.handlers.RotatingFileHandler, maxBytes 10485760, backupCount 5, encoding utf-8, delay true, formatter file, filters [secrets]), a filter secrets (hscaffold.core.terminal.log.mask.SecretMask), loggers hscaffold at DEBUG with handlers [console, file] and propagate false, asyncio at WARNING; no json handler and no context filter.

### <a id="k08"></a>K08: Implement the panel models: PanelRole, FacilitationTechnique, PanelProposal, PanelAsk, PanelBriefs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K11](#k11), [K12](#k12), [K16](#k16), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/setup/interview/panel/__init__.py`
- `src/hscaffold/model/module/setup/interview/panel/enums.py`
- `src/hscaffold/model/module/setup/interview/panel/proposal/__init__.py`
- `src/hscaffold/model/module/setup/interview/panel/proposal/proposal.py`
- `src/hscaffold/model/module/setup/interview/panel/proposal/exception/__init__.py`
- `src/hscaffold/model/module/setup/interview/panel/proposal/exception/panel_proposal_exceptions.py`
- `src/hscaffold/model/module/setup/interview/panel/ask/__init__.py`
- `src/hscaffold/model/module/setup/interview/panel/ask/ask.py`
- `src/hscaffold/model/module/setup/interview/panel/ask/exception/__init__.py`
- `src/hscaffold/model/module/setup/interview/panel/ask/exception/panel_ask_exceptions.py`
- `src/hscaffold/model/module/setup/interview/panel/brief/__init__.py`
- `src/hscaffold/model/module/setup/interview/panel/brief/brief.py`
- `src/hscaffold/model/module/setup/interview/panel/brief/exception/__init__.py`
- `src/hscaffold/model/module/setup/interview/panel/brief/exception/panel_briefs_exceptions.py`

**Done when:** `uv run pytest tests/model/module/setup/interview/panel -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/model/module/setup/interview/panel` and `uv run mypy src/hscaffold/model/module/setup/interview/panel` print no error.

**Brief:**

Implement the panel models of the interview facilitation so that the tests of K01 (tests/model/module/setup/interview/panel/) pass, exactly on the interface of this task.

Specifications: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md (BR-F11-03), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md (BR-F11-04), docs/specs/03-technical/repository-layout.md.

Follow AGENT.md, read from its top section (D37: models in model/, importing only hscaffold.model and hscaffold.core.exception, never logging; D38: kebab-case values). Also its Pydantic models rules: Field(description=...), validate_&lt;field> with mode="before" and no @classmethod, None to the default, bool rejected, strings stripped, extra="forbid". Also File shape (one class per file, grouped exceptions with the base first, an exception package __init__.py re-exporting in a sorted __all__), Docstrings (Google style, every attribute under Attributes:) and Messages ("Invalid &lt;field>: {value!r}." then "Must be ..."). Mirror src/hscaffold/model/module/setup/interview/question/question.py and src/hscaffold/model/module/setup/interview/answer/exception/interview_answer_exceptions.py. Check the option count and order against InterviewQuestion.OPTIONS_MIN and OPTIONS_MAX. Change no other file.

Interface (the tests and the code meet on it): Module hscaffold.model.module.setup.interview.panel.enums (file src/hscaffold/model/module/setup/interview/panel/enums.py). The enums are sorted by name, each a @unique StrEnum with its members under Attributes:
- class FacilitationTechnique(StrEnum): ADVANCED_ELICITATION = "advanced-elicitation", BRAINSTORMING = "brainstorming", PRFAQ = "prfaq", PROBE = "probe" (probes of edge cases and prohibitions).
- class PanelRole(StrEnum): ANALYST = "analyst", ARCHITECT = "architect", PRODUCT_MANAGER = "product-manager", PRODUCT_OWNER = "product-owner", UX_DESIGNER = "ux-designer".

Module hscaffold.model.module.setup.interview.panel.proposal.proposal:
- class PanelProposal(InterviewModel), one proposal of one author. The base is hscaffold.model.module.setup.interview.model.InterviewModel, and model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True).
  - OPTIONS_MIN: ClassVar[int] = 2; OPTIONS_MAX: ClassVar[int] = 4
  - role: Optional[PanelRole] = None (a PanelRole or its value)
  - technique: Optional[FacilitationTechnique] = None (a FacilitationTechnique or its value)
  - topic_id: str (stripped, non-empty, no whitespace)
  - question: str (stripped, non-empty)
  - reason: str (stripped, non-empty: why the author proposes it)
  - options: List[QuestionOption]. QuestionOption is hscaffold.model.module.setup.interview.question.option.option.QuestionOption, and dicts are accepted. There are OPTIONS_MIN to OPTIONS_MAX items with unique ids, at most one is recommended, and the recommended one is first.
  - @property made_by -> str: role.value when role is set, else technique.value
  - @model_validator(mode="after") validate_author: exactly one of role and technique is set.
- Exceptions in package hscaffold.model.module.setup.interview.panel.proposal.exception, file panel_proposal_exceptions.py, re-exported by the package __init__.py in a sorted __all__. Each takes (cause: str, action: str). SEInvalidPanelProposalException(SEInvalidModelException) comes first, then its subclasses:
  - SEPanelProposalInvalidOptions: not a list, too few or too many, an invalid item, or a repeated id.
  - SEPanelProposalInvalidQuestion, SEPanelProposalInvalidReason, SEPanelProposalInvalidRole, SEPanelProposalInvalidTechnique, SEPanelProposalInvalidTopicId.
  - SEPanelProposalNoAuthor: neither or both of role and technique.
  - SEPanelProposalOptionOrder: more than one recommended option, or the recommended one not first.

Module hscaffold.model.module.setup.interview.panel.ask.ask:
- class PanelAsk(InterviewModel) (the same model_config), what one agent of the panel or of a technique is asked:
  - role: Optional[PanelRole] = None; technique: Optional[FacilitationTechnique] = None
  - topic_id: str (stripped, non-empty, no whitespace)
  - record_text: str (the text of INTERVIEW.md, non-empty after stripping, kept as given)
  - @model_validator(mode="after") validate_author: exactly one of role and technique is set.
- Exceptions in package hscaffold.model.module.setup.interview.panel.ask.exception, file panel_ask_exceptions.py: SEInvalidPanelAskException(SEInvalidModelException) first, then SEPanelAskInvalidRecordText, SEPanelAskInvalidRole, SEPanelAskInvalidTechnique, SEPanelAskInvalidTopicId and SEPanelAskNoAuthor.

Module hscaffold.model.module.setup.interview.panel.brief.brief:
- class PanelBriefs(InterviewModel) (the same model_config), the brief each role agent and each technique agent is given, read from a YAML catalogue:
  - roles: Dict[PanelRole, str]. The keys are PanelRole members or their values. Every PanelRole has exactly one brief, stripped and non-empty.
  - techniques: Dict[FacilitationTechnique, str]. The same rule for every FacilitationTechnique.
- Exceptions in package hscaffold.model.module.setup.interview.panel.brief.exception, file panel_briefs_exceptions.py: SEInvalidPanelBriefsException(SEInvalidModelException) first, then SEPanelBriefsInvalidRoles and SEPanelBriefsInvalidTechniques.

SEInvalidModelException is hscaffold.core.exception.SEInvalidModelException. Validators are named validate_&lt;field> and use mode="before". Each raises its field's own exception, turns None into the default where there is one, and rejects bool where a str is expected. The models never log.

### <a id="k09"></a>K09: Implement the objective models: ObjectiveBand and InterviewObjective

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K13](#k13), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/setup/interview/objective/__init__.py`
- `src/hscaffold/model/module/setup/interview/objective/enums.py`
- `src/hscaffold/model/module/setup/interview/objective/objective.py`
- `src/hscaffold/model/module/setup/interview/objective/exception/__init__.py`
- `src/hscaffold/model/module/setup/interview/objective/exception/interview_objective_exceptions.py`

**Done when:** `uv run pytest tests/model/module/setup/interview/objective -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/model/module/setup/interview/objective` and `uv run mypy src/hscaffold/model/module/setup/interview/objective` print no error.

**Brief:**

Implement the model of an objective in three bands so that the tests of K02 (tests/model/module/setup/interview/objective/) pass, exactly on the interface of this task.

Specifications: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-08-objectives-are-stated-in-three-bands.md (BR-F11-08), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47), docs/specs/03-technical/repository-layout.md.

Follow AGENT.md, read from its top section (D37 and D38), and its Pydantic models, File shape, Exceptions, Docstrings and Messages sections. The model never logs, and branches on the enum with match/case. Mirror src/hscaffold/model/module/setup/interview/answer/answer.py and its exception package. Change no other file.

Interface (the tests and the code meet on it): Module hscaffold.model.module.setup.interview.objective.enums (src/hscaffold/model/module/setup/interview/objective/enums.py):
- @unique class ObjectiveBand(StrEnum): PASSABLE = "passable", GOOD = "good", EXCELLENT = "excellent", declared in that order (the order the bands are asked).

Module hscaffold.model.module.setup.interview.objective.objective:
- class InterviewObjective(InterviewModel), one objective of the product with its three bands (BR-F11-08). The base is hscaffold.model.module.setup.interview.model.InterviewModel, and model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True).
  - name: str (stripped, non-empty)
  - passable: Optional[str] = None; good: Optional[str] = None; excellent: Optional[str] = None. Each is stripped and non-empty, or None. An empty string is refused, never turned into None.
  - scaled: bool = True. False for an objective with no scale, such as a yes or no, which has one value. Only a bool is accepted, and None becomes the default.
  - def value(self, band: ObjectiveBand) -> Optional[str]: the value of that band (a match on the band).
  - @model_validator(mode="after") validate_value: at least one band has a value.
  - An objective with one value or two values is valid: it is never refused for missing bands.
- Exceptions in package hscaffold.model.module.setup.interview.objective.exception, file interview_objective_exceptions.py, re-exported in a sorted __all__. Each takes (cause: str, action: str). SEInvalidInterviewObjectiveException(SEInvalidModelException) comes first, then SEInterviewObjectiveInvalidBand (for passable, good or excellent), SEInterviewObjectiveInvalidName, SEInterviewObjectiveInvalidScaled and SEInterviewObjectiveNoValue.

Validators are named validate_&lt;field>, use mode="before", raise their own exception and reject bool where a str is expected. The model never logs.

### <a id="k10"></a>K10: Implement the facilitation package and its errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/interview/facilitation/__init__.py`
- `src/hscaffold/module/setup/interview/facilitation/exception/__init__.py`
- `src/hscaffold/module/setup/interview/facilitation/exception/facilitation_errors.py`

**Done when:** `uv run pytest tests/module/setup/interview/facilitation/exception -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/setup/interview/facilitation` and `uv run mypy src/hscaffold/module/setup/interview/facilitation` print no error.

**Brief:**

Create the package src/hscaffold/module/setup/interview/facilitation/ (an empty __init__.py, apart from from __future__ import annotations if the neighbours have it) and its error family, so that tests/module/setup/interview/facilitation/exception/test_facilitation_errors.py of K03 passes. Implement only the exception part of the interface of this task: ProposalAgent and InterviewPanel are K11's.

Specifications: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08: error flows), docs/specs/03-technical/repository-layout.md.

Follow AGENT.md: Exceptions (an error family SE&lt;Domain>Error in &lt;domain>_errors.py with the base first, re-exported by exception/__init__.py in a sorted __all__), Docstrings ("Base class for every error raised while ...", "Raised when ...", EXIT_CODE under Attributes:). Mirror src/hscaffold/module/setup/interview/exception/interview_errors.py and its __init__.py. Change no other file.

Interface (the tests and the code meet on it): Package hscaffold.module.setup.interview.facilitation.exception (folder src/hscaffold/module/setup/interview/facilitation/exception/, file facilitation_errors.py, re-exported by __init__.py in a sorted __all__):
- class SEFacilitationError(SEError): the base of every error of the facilitation. SEError is hscaffold.core.exception.SEError, with constructor (cause: str, action: str) and attributes cause and action. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums.ExitCode).
- class SEFacilitationAgentFailed(SEFacilitationError): raised when an agent of the panel or of a technique fails or gives no readable proposals. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE.
- class SEFacilitationTopicUnknown(SEFacilitationError): raised when the topic asked for is not in the record. EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.

Module hscaffold.module.setup.interview.facilitation.agent.agent:
- class ProposalAgent(ABC): an agent that reads the record and proposes.
  - @abstractmethod async def propose(self, ask: PanelAsk) -> List[PanelProposal]: the proposals of the ask's author (ask.role or ask.technique) on ask.topic_id. Each has the ask's role, technique and topic_id, and the list may be empty. Raises SEFacilitationAgentFailed.

Module hscaffold.module.setup.interview.facilitation.panel.panel:
- class InterviewPanel: the panel of role agents, each reading the record alone (UC-F11-08 steps 2 to 4).
  - ROLES: ClassVar[Tuple[PanelRole, ...]] = (PanelRole.ANALYST, PanelRole.PRODUCT_MANAGER, PanelRole.UX_DESIGNER, PanelRole.ARCHITECT, PanelRole.PRODUCT_OWNER)
  - def __init__(self, agent: ProposalAgent, logger: Optional[Logger] = None) -> None; attributes agent and logger.
  - def merge(self, found: Sequence[Sequence[PanelProposal]]) -> List[PanelProposal]: the proposals in order. A proposal is dropped when its question, case-folded with its whitespace collapsed to single spaces, equals an earlier one's, so the first author is kept.
  - async def read(self, record_text: str, topic_id: str, roles: Optional[Sequence[PanelRole]] = None) -> List[PanelProposal]:
    - Builds one PanelAsk(role=role, topic_id=topic_id, record_text=record_text) per role: ROLES when roles is None, else the roles given, each once, in the order given.
    - Asks them all at once with asyncio.gather, so that no ask holds another role's proposals.
    - Returns merge() of the results, in role order.
    - Raises SEFacilitationAgentFailed when any role's agent raises it: the first failing role's error, re-raised after every ask has ended.
    - An empty roles sequence asks no agent and returns [].

It is built on these models:
- PanelRole: hscaffold.model.module.setup.interview.panel.enums.
- PanelAsk: hscaffold.model.module.setup.interview.panel.ask.ask, with fields role: Optional[PanelRole], technique: Optional[FacilitationTechnique], topic_id: str and record_text: str, and exactly one of role and technique.
- PanelProposal: hscaffold.model.module.setup.interview.panel.proposal.proposal, with fields role: Optional[PanelRole], technique: Optional[FacilitationTechnique], topic_id: str, question: str, reason: str, options: List[QuestionOption] (2 to 4, the recommended one first), and the property made_by -> str (the role value, else the technique value).

### <a id="k21"></a>K21: Merge every YAML of src/hscaffold/ into conf/app.yaml and write AppConfigFile

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K18](#k18) | [K22](#k22), [K23](#k23), [K24](#k24), [K26](#k26), [K31](#k31), [K32](#k32), [K14](#k14), [K25](#k25), [K28](#k28) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/app.yaml`
- `src/hscaffold/core/config/app/__init__.py`
- `src/hscaffold/core/config/app/file.py`
- `src/hscaffold/core/config/app/exception/__init__.py`
- `src/hscaffold/core/config/app/exception/app_config_errors.py`

**Done when:** `uv run pytest tests/core/config/app -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/core/config` and `uv run mypy src/hscaffold/core/config` print no error.

**Brief:**

Write src/hscaffold/conf/app.yaml and the class that reads it, until K18's tests pass.

Source: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).

- Copy every section of the interface into app.yaml exactly: the parsed content of each must equal the file it replaces (compare with yaml.safe_load before handing off). Keep each file's comments above its section.
- Do not delete the old files and do not move a template: the tasks that change their readers do.
- Write no __init__.py in src/hscaffold/conf/.
- Check that the data ships: `uv build --wheel --out-dir <a temporary folder>` holds hscaffold/conf/app.yaml. Delete that folder afterwards.
- AppConfigFile follows AGENT.md: Google docstrings, logger as the last argument, an ERROR log before each raise, messages of one sentence per line.

Sections of app.yaml, each equal to the parsed document of the file it replaces, keys kebab-case (D38), paths below src/hscaffold/:
- comment-styles: OverrideFolder.GENERAL_STYLES of engine/managed/override/override.py, file ending to comment style value
- scan-patterns: engine/managed/generation/scan/scan-patterns.yaml
- model-catalog: {anthropic, cursor, google, openai}: extension/catalog/data/&lt;provider>.yaml
- vendor-words: extension/registry/source/manifest/vendor.yaml
- interview-catalog: {functional, technical}: module/setup/interview/catalog/&lt;part>.yaml
- interview-coverage: {&lt;project&gt;}: module/setup/interview/catalog/coverage/&lt;project&gt;.yaml
- proposal-markers: module/setup/interview/question/proposal/proposal-markers.yaml
- spec-kinds: module/spec/page/kind/kinds.yaml
- spec-tree-kinds: module/spec/tree/kinds.yaml
- spec-templates: module/spec/page/template/templates.yaml
- pack: {python, typescript}, each {hook-set: hook/hook-set.yaml, interview: interview.yaml, rules: rule/rules.yaml} of extension/pack/&lt;pack>/
- adapter: {ai: {antigravity, cursor, gemini}}, each {templates: templates/templates.yaml} of extension/adapter/ai/&lt;adapter>/
K14 adds interview-briefs later. The two GitHub issue forms (bug-report.yml, feature-request.yml) are files copied into projects, not configuration: they are templates (K26). Any other YAML file found under src/hscaffold/ when the task starts gets its own section the same way, and is listed in the hand-off.

Interface:
Module hscaffold.core.config.app.file (src/hscaffold/core/config/app/file.py):
- class AppConfigFile: the one configuration file shipped with the engine, and the place of its templates. Constructor (path: Optional[Path] = None, logger: Optional[Logger] = None); path defaults to Path(hscaffold.__file__).resolve().parent / 'conf' / 'app.yaml'. ClassVars: FOLDER = 'conf', FILE_NAME = 'app.yaml', TEMPLATES_FOLDER = 'templates', EXTENSION_FOLDER = 'extension'.
- def section(self, *keys: str) -> JsonValue: the value under the keys, in order, as section('pack', 'python', 'rules'). The file is read and parsed once per instance, with yaml.safe_load and encoding utf-8. Raises SEAppConfigUnreadable (missing, unreadable or not YAML) and SEAppConfigSectionMissing (a key not found, naming the keys).
- def find(self, *keys: str) -> Optional[JsonValue]: the same, or None when a key is not found.
- def templates(self, *owner: str) -> Path: the folder conf/templates/&lt;owner...>, beside the file read.
- def owner_of(self, module: Path) -> Tuple[str, ...]: the folder names below hscaffold/extension/ of a module of a shipped pack or adapter: ('pack', 'python') for extension/pack/python/python.py, ('adapter', 'ai', 'claude') for extension/adapter/ai/claude/claude.py. An empty tuple for a module outside the engine (a pack or adapter of a third party, or of a test).
- def templates_of(self, module: Path) -> Path: templates(*owner_of(module)) for a shipped pack or adapter, else the folder 'templates' beside the module, as today, so that a pack or adapter of a third party (T3.27) keeps its own folder.
- SEAppConfigError(SEError), with SEAppConfigUnreadable and SEAppConfigSectionMissing, in src/hscaffold/core/config/app/exception/app_config_errors.py, re-exported by exception/__init__.py in a sorted __all__, EXIT_CODE ExitCode.FAILURE.
src/hscaffold/conf/ is data, not a Python package: it holds app.yaml, logger.yaml, README.md, templates/ and no Python file (the layer rule, D54).

Interface (the tests and the code meet on it): Module hscaffold.core.config.app.file (src/hscaffold/core/config/app/file.py):
- class AppConfigFile: the one configuration file shipped with the engine, and the place of its templates. Constructor (path: Optional[Path] = None, logger: Optional[Logger] = None); path defaults to Path(hscaffold.__file__).resolve().parent / 'conf' / 'app.yaml'. ClassVars: FOLDER = 'conf', FILE_NAME = 'app.yaml', TEMPLATES_FOLDER = 'templates', EXTENSION_FOLDER = 'extension'.
- def section(self, *keys: str) -> JsonValue: the value under the keys, in order, as section('pack', 'python', 'rules'). The file is read and parsed once per instance, with yaml.safe_load and encoding utf-8. Raises SEAppConfigUnreadable (missing, unreadable or not YAML) and SEAppConfigSectionMissing (a key not found, naming the keys).
- def find(self, *keys: str) -> Optional[JsonValue]: the same, or None when a key is not found.
- def templates(self, *owner: str) -> Path: the folder conf/templates/&lt;owner...>, beside the file read.
- def owner_of(self, module: Path) -> Tuple[str, ...]: the folder names below hscaffold/extension/ of a module of a shipped pack or adapter: ('pack', 'python') for extension/pack/python/python.py, ('adapter', 'ai', 'claude') for extension/adapter/ai/claude/claude.py. An empty tuple for a module outside the engine (a pack or adapter of a third party, or of a test).
- def templates_of(self, module: Path) -> Path: templates(*owner_of(module)) for a shipped pack or adapter, else the folder 'templates' beside the module, as today, so that a pack or adapter of a third party (T3.27) keeps its own folder.
- SEAppConfigError(SEError), with SEAppConfigUnreadable and SEAppConfigSectionMissing, in src/hscaffold/core/config/app/exception/app_config_errors.py, re-exported by exception/__init__.py in a sorted __all__, EXIT_CODE ExitCode.FAILURE.
src/hscaffold/conf/ is data, not a Python package: it holds app.yaml, logger.yaml, README.md, templates/ and no Python file (the layer rule, D54).

Sections of app.yaml, each equal to the parsed document of the file it replaces, keys kebab-case (D38), paths below src/hscaffold/:
- comment-styles: OverrideFolder.GENERAL_STYLES of engine/managed/override/override.py, file ending to comment style value
- scan-patterns: engine/managed/generation/scan/scan-patterns.yaml
- model-catalog: {anthropic, cursor, google, openai}: extension/catalog/data/&lt;provider>.yaml
- vendor-words: extension/registry/source/manifest/vendor.yaml
- interview-catalog: {functional, technical}: module/setup/interview/catalog/&lt;part>.yaml
- interview-coverage: {&lt;project&gt;}: module/setup/interview/catalog/coverage/&lt;project&gt;.yaml
- proposal-markers: module/setup/interview/question/proposal/proposal-markers.yaml
- spec-kinds: module/spec/page/kind/kinds.yaml
- spec-tree-kinds: module/spec/tree/kinds.yaml
- spec-templates: module/spec/page/template/templates.yaml
- pack: {python, typescript}, each {hook-set: hook/hook-set.yaml, interview: interview.yaml, rules: rule/rules.yaml} of extension/pack/&lt;pack>/
- adapter: {ai: {antigravity, cursor, gemini}}, each {templates: templates/templates.yaml} of extension/adapter/ai/&lt;adapter>/
K14 adds interview-briefs later. The two GitHub issue forms (bug-report.yml, feature-request.yml) are files copied into projects, not configuration: they are templates (K26). Any other YAML file found under src/hscaffold/ when the task starts gets its own section the same way, and is listed in the hand-off.

### <a id="k27"></a>K27: Set the logging from conf/logger.yaml in the source project's format, console on stderr

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K20](#k20) | [K30](#k30), [K19](#k19), [K28](#k28) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/logger.yaml`
- `src/hscaffold/core/terminal/log/setup.py`
- `pyproject.toml`
- `uv.lock`
- `tests/command/test_log_levels.py`

**Done when:** `uv run pytest tests/core/terminal tests/core/credential tests/command -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/core/terminal` and `uv run mypy src/hscaffold/core/terminal` print no error, and `uv lock --check` passes.

**Brief:**

Write src/hscaffold/conf/logger.yaml and make LogSetup apply it, until K20's tests pass.

Source: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54). Copy the layout, format, datefmt, colours (YAML anchors) and rotation of ../&lt;project&gt;/backend/platform/conf/logger.yaml, with the differences of the interface: console on stderr (stdout stays the command's output, AGENT.md), the file in the user's log folder (never the working folder, so that a refused command still writes nothing there), the secret mask as filter, no json handler and no context filter (hscaffold has no service, company or request).
- Add colorlog to the dependencies of pyproject.toml and run `uv lock`.
- Write no __init__.py in src/hscaffold/conf/.

Interface:
Class hscaffold.core.terminal.log.setup.LogSetup keeps its constructor (environment, mask, logger) and its public methods: is_known(), level() and configure() -> logging.Handler (the console handler). New: CONFIG_FILE: ClassVar[str] = 'logger.yaml', read from Path(hscaffold.__file__).resolve().parent / 'conf'; configure() applies it with logging.config.dictConfig after setting the console level from HSCAFFOLD_LOG_LEVEL and the file name from the user's log folder; LOG_FOLDER_VARIABLE: ClassVar[str] = 'XDG_STATE_HOME'. The SecretMask instance given to the constructor is the one on both handlers. src/hscaffold/conf/logger.yaml: the source project's layout with formatters console and file (colorlog.ColoredFormatter, the file one with force_color true), handlers console (logging.StreamHandler, stream ext://sys.stderr, formatter console, filters [secrets]) and file (logging.handlers.RotatingFileHandler, maxBytes 10485760, backupCount 5, encoding utf-8, delay true, formatter file, filters [secrets]), a filter secrets (hscaffold.core.terminal.log.mask.SecretMask), loggers hscaffold at DEBUG with handlers [console, file] and propagate false, asyncio at WARNING; no json handler and no context filter.

### <a id="k11"></a>K11: Implement ProposalAgent and InterviewPanel: each role reads the record alone

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K08](#k08), [K10](#k10) | [K14](#k14), [K15](#k15), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/interview/facilitation/agent/__init__.py`
- `src/hscaffold/module/setup/interview/facilitation/agent/agent.py`
- `src/hscaffold/module/setup/interview/facilitation/panel/__init__.py`
- `src/hscaffold/module/setup/interview/facilitation/panel/panel.py`

**Done when:** `uv run pytest tests/module/setup/interview/facilitation/panel tests/module/setup/interview/facilitation/exception -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/setup/interview/facilitation` and `uv run mypy src/hscaffold/module/setup/interview/facilitation` print no error.

**Brief:**

Implement the abstract proposal agent and the panel of role agents so that tests/module/setup/interview/facilitation/panel/test_panel.py of K03 passes, exactly on the interface of this task. The exceptions already exist (K10). Do not change them.

Specifications: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08: steps 2 to 4, alternative flow 2, error flow 1), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md (BR-F11-03), docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md (REQ-T06-02).

Follow AGENT.md and CLAUDE.md:
- File shape: one class per file, the two banners, async methods after sync ones.
- Logging: the logger as the last argument, self.logger = logger if logger else getLogger(__name__), lazy arguments, ERROR before each raise, DEBUG and INFO for what is done, and never the record text or a proposal's text.
- Docstrings: Google style, with Raises:.
- Imports: the three commented groups.
- Typing: no |, Any or object.
InterviewPanel is no runnable: it awaits the agents itself with asyncio.gather(..., return_exceptions=True), then re-raises the first SEFacilitationAgentFailed in role order. Change no other file.

Interface (the tests and the code meet on it): Package hscaffold.module.setup.interview.facilitation.exception (folder src/hscaffold/module/setup/interview/facilitation/exception/, file facilitation_errors.py, re-exported by __init__.py in a sorted __all__):
- class SEFacilitationError(SEError): the base of every error of the facilitation. SEError is hscaffold.core.exception.SEError, with constructor (cause: str, action: str) and attributes cause and action. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums.ExitCode).
- class SEFacilitationAgentFailed(SEFacilitationError): raised when an agent of the panel or of a technique fails or gives no readable proposals. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE.
- class SEFacilitationTopicUnknown(SEFacilitationError): raised when the topic asked for is not in the record. EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.

Module hscaffold.module.setup.interview.facilitation.agent.agent:
- class ProposalAgent(ABC): an agent that reads the record and proposes.
  - @abstractmethod async def propose(self, ask: PanelAsk) -> List[PanelProposal]: the proposals of the ask's author (ask.role or ask.technique) on ask.topic_id. Each has the ask's role, technique and topic_id, and the list may be empty. Raises SEFacilitationAgentFailed.

Module hscaffold.module.setup.interview.facilitation.panel.panel:
- class InterviewPanel: the panel of role agents, each reading the record alone (UC-F11-08 steps 2 to 4).
  - ROLES: ClassVar[Tuple[PanelRole, ...]] = (PanelRole.ANALYST, PanelRole.PRODUCT_MANAGER, PanelRole.UX_DESIGNER, PanelRole.ARCHITECT, PanelRole.PRODUCT_OWNER)
  - def __init__(self, agent: ProposalAgent, logger: Optional[Logger] = None) -> None; attributes agent and logger.
  - def merge(self, found: Sequence[Sequence[PanelProposal]]) -> List[PanelProposal]: the proposals in order. A proposal is dropped when its question, case-folded with its whitespace collapsed to single spaces, equals an earlier one's, so the first author is kept.
  - async def read(self, record_text: str, topic_id: str, roles: Optional[Sequence[PanelRole]] = None) -> List[PanelProposal]:
    - Builds one PanelAsk(role=role, topic_id=topic_id, record_text=record_text) per role: ROLES when roles is None, else the roles given, each once, in the order given.
    - Asks them all at once with asyncio.gather, so that no ask holds another role's proposals.
    - Returns merge() of the results, in role order.
    - Raises SEFacilitationAgentFailed when any role's agent raises it: the first failing role's error, re-raised after every ask has ended.
    - An empty roles sequence asks no agent and returns [].

It is built on these models:
- PanelRole: hscaffold.model.module.setup.interview.panel.enums.
- PanelAsk: hscaffold.model.module.setup.interview.panel.ask.ask, with fields role: Optional[PanelRole], technique: Optional[FacilitationTechnique], topic_id: str and record_text: str, and exactly one of role and technique.
- PanelProposal: hscaffold.model.module.setup.interview.panel.proposal.proposal, with fields role: Optional[PanelRole], technique: Optional[FacilitationTechnique], topic_id: str, question: str, reason: str, options: List[QuestionOption] (2 to 4, the recommended one first), and the property made_by -> str (the role value, else the technique value).

### <a id="k12"></a>K12: Implement ProposalChoice: one proposal at a time, recorded only when the person chooses it

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K08](#k08), [K10](#k10) | [K15](#k15), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/interview/facilitation/choice/__init__.py`
- `src/hscaffold/module/setup/interview/facilitation/choice/choice.py`
- `src/hscaffold/model/module/setup/interview/question/question.py`

**Done when:** `uv run pytest tests/module/setup/interview/facilitation/choice -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/setup/interview/facilitation/choice` and `uv run mypy src/hscaffold/module/setup/interview/facilitation` print no error.

**Brief:**

Implement ProposalChoice so that tests/module/setup/interview/facilitation/choice/ of K05 passes, exactly on the interface of this task.

Specifications: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md (BR-F11-03), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md (BR-F11-04), docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md (E-F11-04), docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08: steps 4 and 5, alternative flow 3, error flow 3).

Show each question through the existing QuestionScreen (S-F11-01) and record through the existing AnswerRecorder (src/hscaffold/module/setup/interview/answer/recorder.py). Do not change either. No answer's text is logged. Follow AGENT.md and CLAUDE.md: File shape and banners, Logging (ERROR before raising SEFacilitationTopicUnknown), Messages (the exception-and-log-messages skill), Docstrings, Imports, Typing, and match/case where it branches on an enum. Change no other file.

Interface (the tests and the code meet on it): Module hscaffold.module.setup.interview.facilitation.choice.choice:
- class ProposalChoice: shows the proposals one at a time, the recommended option first, and records only what the person chooses, as the person's answer (BR-F11-03, BR-F11-04).
  - FREE: ClassVar[str] = "0"; REJECT: ClassVar[str] = "reject"; STOP: ClassVar[str] = "stop"
  - MADE_BY: ClassVar[str] = "Proposed by {author}: {reason}"
  - ACTIONS: ClassVar[str] = 'Type a number to keep that option, 0 to type your own answer, "reject" to drop the proposal or "stop" to end.'
  - TYPE_ANSWER: ClassVar[str] = "Type your answer."
  - def __init__(self, today: date, console: Optional[TerminalConsole] = None, recorder: Optional[AnswerRecorder] = None, screen: Optional[QuestionScreen] = None, logger: Optional[Logger] = None) -> None. Attributes: today; console (TerminalConsole() when None); recorder (AnswerRecorder() when None); screen (QuestionScreen(self.console) when None); logger.
  - def question(self, record: InterviewRecord, proposal: PanelProposal) -> InterviewQuestion. The question has:
    - id: f"{proposal.topic_id}.{n}", with n one more than the highest n of the topic's answer ids (1 for a topic with none)
    - topic_id, topic_title and part: from the record's topic
    - position: the 1-based rank of the topic among the record's topics of the same part; total: their count
    - text: proposal.question
    - options: the proposal's options in their order, each a copy with proposed_from=proposal.made_by
    - harness_key: None
    It raises SEFacilitationTopicUnknown when the record has no topic proposal.topic_id.
  - def choose(self, record: InterviewRecord, proposals: Sequence[PanelProposal], person: str) -> InterviewRecord. For each proposal in order, one at a time, it builds question(current record, proposal), calls screen.display(question) and console.write(MADE_BY.format(author=proposal.made_by, reason=proposal.reason)), then reads console.read(ACTIONS):
    - An option number, "1" to str(len(options)): recorder.choose(record, question, option.id, person, today), so the answer is answered, given by person, with the author as its source.
    - FREE: reads console.read(TYPE_ANSWER). A non-empty text gives recorder.type_answer(record, question, text, person, today). An empty text or None drops the proposal.
    - REJECT: drops the proposal and records nothing.
    - STOP, or None (end of input): stops. This proposal and the ones not shown yet are dropped.
    - Any other reply: ACTIONS is asked again for the same proposal.
    Replies are compared stripped and case-folded. It returns the new record, which holds only the options kept and the answers typed, each answered and given by person. No proposal is ever recorded unchosen or in state proposed. It raises SEFacilitationTopicUnknown.

It is built on:
- PanelProposal: hscaffold.model.module.setup.interview.panel.proposal.proposal, with role, technique, topic_id, question, reason, options: List[QuestionOption] and the property made_by -> str.
- InterviewRecord: hscaffold.model.module.setup.interview.record.record, with topics and topic(topic_id) -> Optional[InterviewTopic].
- InterviewQuestion: hscaffold.model.module.setup.interview.question.question.
- QuestionOption: hscaffold.model.module.setup.interview.question.option.option.
- AnswerRecorder: hscaffold.module.setup.interview.answer.recorder, with choose and type_answer.
- QuestionScreen: hscaffold.module.setup.interview.question.screen, with display(question).
- TerminalConsole: hscaffold.core.terminal.output.console.console, with write(text) and read(question) -> Optional[str].
- SEFacilitationTopicUnknown: hscaffold.module.setup.interview.facilitation.exception.

### <a id="k13"></a>K13: Implement ObjectiveBandAsk: the three bands asked, one value kept, open bands left with a question

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K09](#k09), [K10](#k10) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/interview/facilitation/band/__init__.py`
- `src/hscaffold/module/setup/interview/facilitation/band/band.py`

**Done when:** `uv run pytest tests/module/setup/interview/facilitation/band -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/setup/interview/facilitation/band` and `uv run mypy src/hscaffold/module/setup/interview/facilitation` print no error.

**Brief:**

Implement ObjectiveBandAsk so that tests/module/setup/interview/facilitation/band/ of K06 passes, exactly on the interface of this task.

Specifications: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-08-objectives-are-stated-in-three-bands.md (BR-F11-08), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47: ask, never refuse), docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md (E-F11-04), docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08 step 7).

Record through the existing AnswerRecorder (src/hscaffold/module/setup/interview/answer/recorder.py) and do not change it. No band value is logged: log counts and band names only. Follow AGENT.md and CLAUDE.md: File shape and banners, Logging, Docstrings, Imports, Typing, and match/case on ObjectiveBand where it branches. Change no other file.

Interface (the tests and the code meet on it): Module hscaffold.module.setup.interview.facilitation.band.band:
- class ObjectiveBandAsk: asks each objective for its three bands, Passable, Good and Excellent. It keeps a value given and never refuses (BR-F11-08, D47).
  - BAND_QUESTION: ClassVar[str] = "Which value is {band} for {name}? Press Enter to leave it open."
  - OPEN_REASON: ClassVar[str] = "Which value is {band} for {name}?"
  - KEPT: ClassVar[str] = "{band}: {value}."
  - {band} is always band.value.capitalize() ("Passable", "Good", "Excellent"), and {name} is the objective's name.
  - def __init__(self, today: date, console: Optional[TerminalConsole] = None, recorder: Optional[AnswerRecorder] = None, logger: Optional[Logger] = None) -> None. Attributes: today; console (TerminalConsole() when None); recorder (AnswerRecorder() when None); logger.
  - def missing(self, objective: InterviewObjective) -> List[ObjectiveBand]: the bands with no value, in ObjectiveBand order. [] for an objective with scaled False.
  - def ask(self, objective: InterviewObjective) -> InterviewObjective:
    - Keeps every value given.
    - For each missing band, in order, reads console.read(BAND_QUESTION.format(band=..., name=objective.name)).
    - A non-empty reply fills the band. An empty reply leaves it open. None (end of input) leaves it and every later band open, and asks no more.
    - Returns a new objective, and never raises for an objective with one value.
  - def record(self, record: InterviewRecord, question: InterviewQuestion, objective: InterviewObjective, person: str) -> InterviewRecord:
    - Records recorder.type_answer(record, question, text, person, today). The text is KEPT.format(band=..., value=...) for each band with a value, in band order, joined by one space.
    - Then, for each band of missing(objective), records recorder.leave_open(record, open_question, OPEN_REASON.format(band=..., name=objective.name), person, today). open_question is question.model_copy(update={"id": f"{question.topic_id}.{n}", "text": OPEN_REASON.format(...), "options": [], "harness_key": None}), with n one more than the highest n of the topic's answer ids in the current record.
    - Returns the new record.
    - Raises SEInterviewTopicUnknown (hscaffold.module.setup.interview.exception, from AnswerRecorder) when the record has no topic question.topic_id.

It is built on:
- ObjectiveBand: hscaffold.model.module.setup.interview.objective.enums, with PASSABLE, GOOD and EXCELLENT in that order.
- InterviewObjective: hscaffold.model.module.setup.interview.objective.objective, with name, passable, good and excellent (Optional[str]), scaled (bool, default True) and value(band) -> Optional[str]. At least one band has a value.
- InterviewRecord: hscaffold.model.module.setup.interview.record.record.
- InterviewQuestion: hscaffold.model.module.setup.interview.question.question.
- AnswerRecorder: hscaffold.module.setup.interview.answer.recorder, with type_answer and leave_open.
- TerminalConsole: hscaffold.core.terminal.output.console.console, with read(question) -> Optional[str].

### <a id="k16"></a>K16: Update the README and graph of src/hscaffold/model/module/setup/interview for the panel and objective models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K08](#k08), [K09](#k09) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/setup/interview/README.md`
- `src/hscaffold/model/module/setup/interview/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/setup/interview` prints nothing.

**Brief:**

Update src/hscaffold/model/module/setup/interview/README.md for the new models of K08 and K09:
- the panel models: PanelRole, FacilitationTechnique, PanelProposal, PanelAsk and PanelBriefs, in src/hscaffold/model/module/setup/interview/panel/;
- the objective models: ObjectiveBand and InterviewObjective, in src/hscaffold/model/module/setup/interview/objective/.

Say what each model holds and the rule it enforces:
- a proposal has exactly one author, a role or a technique, and its recommended option first (BR-F11-04);
- an objective has three bands, keeps one value and is never refused for missing bands (BR-F11-08).
Add them to the Mermaid diagram, then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/setup/interview`.

Keep the README's existing shape (the readme skill, .claude/skills/readme/), in plain British English with no em dash. Link the pages: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-08-objectives-are-stated-in-three-bands.md (BR-F11-08), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md (BR-F11-03), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md (BR-F11-04). Do not touch src/hscaffold/model/README.md, which is a container the run redraws. Change no code.

### <a id="k22"></a>K22: Read the interview catalogues, coverage, fragments and proposal markers from app.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K18](#k18), [K21](#k21) | [K17](#k17), [K19](#k19), [K28](#k28), [K33](#k33) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/interview/catalog/catalog.py`
- `src/hscaffold/module/setup/interview/catalog/coverage/coverage.py`
- `src/hscaffold/module/setup/interview/question/proposal/scan.py`
- `src/hscaffold/module/setup/interview/catalog/functional.yaml`
- `src/hscaffold/module/setup/interview/catalog/technical.yaml`
- `src/hscaffold/module/setup/interview/catalog/coverage/<project>.yaml`
- `src/hscaffold/module/setup/interview/question/proposal/proposal-markers.yaml`
- `src/hscaffold/extension/pack/python/interview.yaml`
- `src/hscaffold/extension/pack/typescript/interview.yaml`
- `tests/module/setup/interview/catalog/catalog/helpers.py`
- `tests/module/setup/interview/catalog/catalog/test_load.py`
- `tests/module/setup/interview/catalog/catalog/test_page.py`
- `tests/module/setup/interview/catalog/test_fragment.py`
- `tests/module/setup/interview/catalog/coverage/coverage/test_check.py`
- `tests/module/setup/interview/catalog/coverage/coverage/test_page.py`
- `tests/module/setup/interview/question/proposal/test_scan.py`
- `tests/module/setup/interview/catalog/coverage/coverage/test_missing_section.py`

**Done when:** `uv run pytest tests/module/setup/interview tests/e2e/interview -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/setup/interview` and `uv run mypy src/hscaffold/module/setup/interview` print no error.

**Brief:**

Move the interview's YAML into app.yaml.

Source: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).

Each reader keeps its public methods, its models, its errors and the argument a test gives it today (a folder or a path on disk). Only its default changes: AppConfigFile().section(&lt;keys>) instead of its own YAML file, and a folder of src/hscaffold/conf/templates/ instead of a folder of the code. Move each file with its content unchanged and delete the old one: the task that changes a reader moves its files. A YAML or template problem still raises the reader's own error, from the cause.
- A pack from outside the engine (a Git source, T3.27) still gives its own interview.yaml from its folder.
- An error message names app.yaml and the section when the shipped data is at fault.
- Delete the six YAML files. Change a test only where it names the old place of a file. A test that fails for another reason is a fault of the code: fix the code.

Interface:
- hscaffold.module.setup.interview.catalog.catalog.CatalogFile: reads interview-catalog.functional and interview-catalog.technical, and the fragment of a shipped pack from pack.&lt;pack>.interview. folder and packs_folder stay for a catalogue or packs on disk: when given, the YAML files there are read as today.
- hscaffold.module.setup.interview.catalog.coverage.coverage.CoverageFile: reads interview-coverage.&lt;project&gt;; folder stays for a file on disk.
- hscaffold.module.setup.interview.question.proposal.scan.ProposalScan: reads proposal-markers; markers_path stays for a file on disk.
AppConfigFile is hscaffold.core.config.app.file.AppConfigFile (K21): section(*keys) -> JsonValue, find(*keys) -> Optional[JsonValue], templates(*owner) -> Path, owner_of(module) -> Tuple[str, ...], templates_of(module) -> Path. It raises SEAppConfigUnreadable and SEAppConfigSectionMissing (hscaffold.core.config.app.exception).

### <a id="k23"></a>K23: Read the spec kinds and templates from app.yaml, and move the page templates to conf/templates/spec/

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K18](#k18), [K21](#k21) | [K30](#k30), [K19](#k19), [K28](#k28) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/page/kind/kind.py`
- `src/hscaffold/module/spec/tree/tree.py`
- `src/hscaffold/module/spec/page/template/template.py`
- `src/hscaffold/module/spec/page/kind/kinds.yaml`
- `src/hscaffold/module/spec/tree/kinds.yaml`
- `src/hscaffold/module/spec/page/template/templates.yaml`
- `src/hscaffold/module/spec/page/template/pages/`
- `src/hscaffold/module/spec/page/template/readmes/`
- `src/hscaffold/conf/templates/spec/`
- `tests/module/spec/page/kind/test_catalog.py`
- `tests/module/spec/page/template/test_set.py`
- `tests/module/spec/folder/test_init.py`
- `tests/module/spec/page/creation/helpers.py`
- `tests/module/spec/check/helpers.py`
- `tests/module/spec/page/creation/test_create.py`

**Done when:** `uv run pytest tests/module/spec tests/command/spec -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/spec` and `uv run mypy src/hscaffold/module/spec` print no error.

**Brief:**

Move the specifications' YAML into app.yaml and their templates into src/hscaffold/conf/templates/spec/.

Source: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).

Each reader keeps its public methods, its models, its errors and the argument a test gives it today (a folder or a path on disk). Only its default changes: AppConfigFile().section(&lt;keys>) instead of its own YAML file, and a folder of src/hscaffold/conf/templates/ instead of a folder of the code. Move each file with its content unchanged and delete the old one: the task that changes a reader moves its files. A YAML or template problem still raises the reader's own error, from the cause.
- Move page/template/pages/ and page/template/readmes/ to src/hscaffold/conf/templates/spec/pages/ and spec/readmes/ (18 Markdown files).
- What `hscaffold spec init` and `spec new` write is the same, byte for byte, and a project's own template (T3.05) still wins.
- Delete the three YAML files. Change a test only where it names the old place of a file. A test that fails for another reason is a fault of the code: fix the code.

Interface:
- hscaffold.module.spec.page.kind.kind.SpecKindCatalog: reads the section given, spec-kinds by default. Constructor (folder: Optional[Path] = None, section: str = 'spec-kinds', logger: Optional[Logger] = None); folder stays for a kinds.yaml on disk.
- hscaffold.module.spec.tree.tree.SpecTree: its default kinds are SpecKindCatalog().kinds() + SpecKindCatalog(section='spec-tree-kinds').kinds().
- hscaffold.module.spec.page.template.template.SpecPageTemplate: reads spec-templates, and the template files from conf/templates/spec/ (attribute folder); folder stays for a templates.yaml and its files on disk.
AppConfigFile is hscaffold.core.config.app.file.AppConfigFile (K21): section(*keys) -> JsonValue, find(*keys) -> Optional[JsonValue], templates(*owner) -> Path, owner_of(module) -> Tuple[str, ...], templates_of(module) -> Path. It raises SEAppConfigUnreadable and SEAppConfigSectionMissing (hscaffold.core.config.app.exception).

### <a id="k24"></a>K24: Move the AI adapters' templates to conf/templates/adapter/ai/ and their catalogues to app.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K18](#k18), [K21](#k21) | [K25](#k25), [K29](#k29), [K30](#k30), [K17](#k17), [K19](#k19), [K28](#k28) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/lookup/lookup.py`
- `src/hscaffold/extension/adapter/ai/tool.py`
- `src/hscaffold/module/lifecycle/upgrade/render/render.py`
- `src/hscaffold/module/setup/generation/step/file/file.py`
- `src/hscaffold/extension/adapter/ai/antigravity/templates/`
- `src/hscaffold/extension/adapter/ai/claude/templates/`
- `src/hscaffold/extension/adapter/ai/codex/templates/`
- `src/hscaffold/extension/adapter/ai/cursor/templates/`
- `src/hscaffold/extension/adapter/ai/gemini/templates/`
- `src/hscaffold/conf/templates/adapter/ai/`
- `tests/extension/adapter/ai/antigravity/templates/test_catalog.py`
- `tests/extension/adapter/ai/antigravity/templates/test_generation.py`
- `tests/extension/adapter/ai/antigravity/surface/test_surfaces.py`
- `tests/extension/adapter/ai/antigravity/rule/test_rule.py`
- `tests/extension/adapter/ai/cursor/templates/test_catalog.py`
- `tests/extension/adapter/ai/cursor/templates/test_generation.py`
- `tests/extension/adapter/ai/cursor/templates/test_rendering.py`
- `tests/extension/adapter/ai/cursor/surface/test_surfaces.py`
- `tests/extension/adapter/ai/gemini/templates/test_catalog.py`
- `tests/extension/adapter/ai/gemini/templates/test_generation.py`
- `tests/extension/adapter/ai/gemini/surface/test_surfaces.py`
- `tests/extension/adapter/ai/codex/test_files.py`
- `tests/extension/adapter/lookup/test_lookup.py`
- `tests/engine/managed/generation/scan/test_shipped.py`

**Done when:** `uv run pytest tests/extension/adapter tests/engine/managed tests/module/lifecycle tests/module/setup/generation tests/contract/ai -n 2` passes (leave out a folder that does not exist), `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold` and `uv run mypy src/hscaffold` print no error.

**Brief:**

Move the AI adapters' templates and template catalogues.

Source: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).

Each reader keeps its public methods, its models, its errors and the argument a test gives it today (a folder or a path on disk). Only its default changes: AppConfigFile().section(&lt;keys>) instead of its own YAML file, and a folder of src/hscaffold/conf/templates/ instead of a folder of the code. Move each file with its content unchanged and delete the old one: the task that changes a reader moves its files. A YAML or template problem still raises the reader's own error, from the cause.
- Move src/hscaffold/extension/adapter/ai/&lt;adapter>/templates/ to src/hscaffold/conf/templates/adapter/ai/&lt;adapter>/ for antigravity, claude, codex, cursor and gemini, with every file (Markdown, JSON, TOML, .rules, .mdc) and its path below the folder unchanged. The three templates.yaml files are sections of app.yaml now: delete them.
- What `hscaffold init` and `upgrade` write is the same, byte for byte.
- tests/engine/managed/generation/scan/test_shipped.py scans the shipped templates: point it at the new folder, and make it fail when it finds no file.
- Change a test only where it names the old place of a file. A test that fails for another reason is a fault of the code: fix the code.

Interface:
- hscaffold.extension.adapter.lookup.lookup.AdapterLookup.templates_folder(adapter) -> Path and hscaffold.extension.adapter.ai.tool.AiToolAdapter._templates_folder() -> Path: AppConfigFile().templates_of(&lt;the module of the adapter's class>), so conf/templates/adapter/ai/&lt;folder of the adapter>/ for a shipped one and the folder 'templates' beside the module for any other.
- hscaffold.module.lifecycle.upgrade.render.render.ScopeRender and hscaffold.module.setup.generation.step.file.file.StepFiles: the catalogue of an AI adapter's templates is find(*owner_of(&lt;module>), 'templates'), then a templates.yaml in the templates folder (a third party's or a test's), then a file named by the template id, as today.
AppConfigFile is hscaffold.core.config.app.file.AppConfigFile (K21): section(*keys) -> JsonValue, find(*keys) -> Optional[JsonValue], templates(*owner) -> Path, owner_of(module) -> Tuple[str, ...], templates_of(module) -> Path. It raises SEAppConfigUnreadable and SEAppConfigSectionMissing (hscaffold.core.config.app.exception).

### <a id="k26"></a>K26: Read the scan patterns, comment styles, vendor words and model catalogues from app.yaml, and move the Git adapters' templates

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K18](#k18), [K21](#k21) | [K30](#k30), [K19](#k19), [K28](#k28), [K33](#k33), [K34](#k34) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/managed/generation/scan/scan.py`
- `src/hscaffold/engine/managed/override/override.py`
- `src/hscaffold/engine/managed/generation/scan/scan-patterns.yaml`
- `src/hscaffold/extension/registry/source/manifest/manifest.py`
- `src/hscaffold/extension/registry/source/manifest/vendor.yaml`
- `src/hscaffold/extension/catalog/provider/provider.py`
- `src/hscaffold/extension/catalog/data/`
- `src/hscaffold/extension/adapter/git/github/templates/`
- `src/hscaffold/extension/adapter/git/gitlab/templates/`
- `src/hscaffold/conf/templates/adapter/git/`
- `tests/engine/managed/generation/scan/test_pattern_file.py`
- `tests/engine/managed/generation/scan/test_detection.py`
- `tests/engine/managed/override/override/merge/test_comment_style.py`
- `tests/extension/registry/source/manifest/test_check.py`
- `tests/extension/catalog/provider/test_file.py`
- `tests/extension/adapter/git/github/github/repository/test_tracking.py`
- `tests/extension/adapter/git/gitlab/gitlab/test_issue.py`

**Done when:** `uv run pytest tests/engine/managed tests/extension/registry tests/extension/catalog tests/extension/adapter/git tests/contract/git -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold` and `uv run mypy src/hscaffold` print no error.

**Brief:**

Move the last YAML files and the Git adapters' templates.

Source: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).

Each reader keeps its public methods, its models, its errors and the argument a test gives it today (a folder or a path on disk). Only its default changes: AppConfigFile().section(&lt;keys>) instead of its own YAML file, and a folder of src/hscaffold/conf/templates/ instead of a folder of the code. Move each file with its content unchanged and delete the old one: the task that changes a reader moves its files. A YAML or template problem still raises the reader's own error, from the cause.
- Move the GitHub issue forms to src/hscaffold/conf/templates/adapter/git/github/form/ and the GitLab issue templates to src/hscaffold/conf/templates/adapter/git/gitlab/issue/, byte for byte. The GraphQL queries (*.graphql) stay where they are.
- Delete scan-patterns.yaml, vendor.yaml and the folder extension/catalog/data/.
- tests/extension/registry/test_name_list.py must still pass: the registry code names no pack or adapter.
- The sections are read when needed, not at import, so that a command that uses none of them does not read app.yaml.
- Change a test only where it names the old place of a file. A test that fails for another reason is a fault of the code: fix the code.

Interface:
- hscaffold.engine.managed.generation.scan.scan.SafetyScan.read_patterns(path=None): reads scan-patterns when path is None. catalogue() gives the path of app.yaml.
- hscaffold.engine.managed.override.override.OverrideFolder: GENERAL_STYLES is removed; the general styles are the section comment-styles, each value a CommentStyle, and the styles given to the constructor still win.
- hscaffold.extension.registry.source.manifest.manifest.PackManifestFile: reads vendor-words when vendors is None; CATALOG_NAME is replaced by VENDOR_SECTION: ClassVar[str] = 'vendor-words'.
- hscaffold.extension.catalog.provider.provider.ProviderCatalogFile: reads model-catalog.&lt;provider>; folder stays for files on disk.
- The templates named by GitHubAdapter and GitLabAdapter ('form/&lt;name>.yml', 'issue/&lt;name>.md') are unchanged, and are found below conf/templates/adapter/git/github/ and conf/templates/adapter/git/gitlab/.
AppConfigFile is hscaffold.core.config.app.file.AppConfigFile (K21): section(*keys) -> JsonValue, find(*keys) -> Optional[JsonValue], templates(*owner) -> Path, owner_of(module) -> Tuple[str, ...], templates_of(module) -> Path. It raises SEAppConfigUnreadable and SEAppConfigSectionMissing (hscaffold.core.config.app.exception).

### <a id="k31"></a>K31: Move the ticket page and the agents' prompts to conf/templates/ticket/

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K18](#k18), [K21](#k21) | [K19](#k19), [K28](#k28), [K34](#k34) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/opening/opening.py`
- `src/hscaffold/module/ticket/plan/planning.py`
- `src/hscaffold/module/ticket/opening/template/`
- `src/hscaffold/module/ticket/plan/template/`
- `src/hscaffold/conf/templates/ticket/`
- `tests/module/ticket/opening/test_template.py`
- `tests/module/ticket/opening/helpers.py`
- `tests/module/ticket/plan/planning/helpers.py`
- `src/hscaffold/module/ticket/run/prompt/prompt.py`
- `src/hscaffold/module/ticket/run/prompt/template/integrator.md`
- `src/hscaffold/module/ticket/run/prompt/template/worker.md`

**Done when:** `uv run pytest tests/module/ticket tests/command/ticket -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/ticket` and `uv run mypy src/hscaffold/module/ticket` print no error.

**Brief:**

Move the three Markdown templates of the tickets module.

Source: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).

Each reader keeps its public methods, its models, its errors and the argument a test gives it today (a folder or a path on disk). Only its default changes: AppConfigFile().section(&lt;keys>) instead of its own YAML file, and a folder of src/hscaffold/conf/templates/ instead of a folder of the code. Move each file with its content unchanged and delete the old one: the task that changes a reader moves its files. A YAML or template problem still raises the reader's own error, from the cause.
- Move opening/template/ticket.md, opening/template/ticket-writer.md and plan/template/planner.md to src/hscaffold/conf/templates/ticket/, byte for byte.
- Change a test only where it names the old place of a file. A test that fails for another reason is a fault of the code: fix the code.

Interface:
- hscaffold.module.ticket.opening.opening.TicketOpening: PAGE_TEMPLATE: ClassVar[str] = 'ticket.md' and PROMPT_FILE: ClassVar[str] = 'ticket-writer.md', in AppConfigFile().templates('ticket'); prompt_path() -> Path gives the prompt there.
- hscaffold.module.ticket.plan.planning.TicketPlanning: PROMPT_FILE: ClassVar[str] = 'planner.md', in the same folder.
AppConfigFile is hscaffold.core.config.app.file.AppConfigFile (K21): section(*keys) -> JsonValue, find(*keys) -> Optional[JsonValue], templates(*owner) -> Path, owner_of(module) -> Tuple[str, ...], templates_of(module) -> Path. It raises SEAppConfigUnreadable and SEAppConfigSectionMissing (hscaffold.core.config.app.exception).

### <a id="k32"></a>K32: Specifications: decision D55 and the pages that say where data and templates live

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K21](#k21) | none |

**Files** (only this task may change them in its wave):

- `docs/specs/06-decisions/technical/d55-the-engine-s-data-and-templates-in-one-conf-folder.md`
- `docs/specs/06-decisions/README.md`
- `docs/specs/03-technical/repository-layout.md`
- `docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md`
- `docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md`
- `docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md`
- `docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md`
- `docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md`
- `docs/specs/02-functional/f11-requirements-interview/data/e-f11-05-technical-coverage.md`
- `docs/specs/02-functional/f11-requirements-interview/technical-coverage.md`
- `docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md`

**Done when:** `uv run pytest tests/module/spec/check/repository -n 2` passes (the specification check on this repository), and no page of docs/specs names a file that moved as if it were still in its old place.

**Brief:**

Bring the specifications in line with the person's requests.

Source: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).

- Write D55 in the shape of D54 (docs/specs/06-decisions/technical/), decided by the person on 2026-12-14 and 2026-12-17: the engine's data is in one file, src/hscaffold/conf/app.yaml, one section per catalogue; the logging in conf/logger.yaml; every template in conf/templates/&lt;owner>/; no other YAML and no other Markdown but README.md in src/hscaffold/, kept by the rule data-placement; a pack or an adapter of a third party keeps its own files beside its module. Add it to the decisions index. If D55 is taken, use the next free number and rename the file.
- repository-layout.md: the tree (conf/ with app.yaml, logger.yaml and templates/; the packs and adapters no longer hold templates/) and the sentence that says templates live beside the pack or adapter.
- REQ-T01-04: the log settings are in conf/logger.yaml, the console on stderr, and the file in the user's log folder.
- I-T02-01, I-T05-01, I-T07-01 (the definition of a template, and who contributes them) and REQ-T07-01 (criterion 5): the shipped ones are in conf/templates/, a third party's beside its module.
- E-F11-05 and the technical coverage page: &lt;project&gt;.yaml is the section interview-coverage.&lt;project&gt; of app.yaml.
Write in plain British English with no em dash, keep each page's shape, and change no code.

### <a id="k14"></a>K14: Implement HeadlessProposalAgent and its briefs catalogue: panel agents through the AI coding tool adapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K08](#k08), [K10](#k10), [K11](#k11), [K21](#k21) | [K17](#k17), [K19](#k19), [K28](#k28) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/interview/facilitation/agent/headless/__init__.py`
- `src/hscaffold/module/setup/interview/facilitation/agent/headless/headless.py`
- `src/hscaffold/conf/app.yaml`

**Done when:** `uv run pytest tests/module/setup/interview/facilitation/agent -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/setup/interview/facilitation/agent` and `uv run mypy src/hscaffold/module/setup/interview/facilitation` print no error.

**Brief:**

Implement HeadlessProposalAgent and the section interview-briefs of src/hscaffold/conf/app.yaml so that tests/module/setup/interview/facilitation/agent/headless/test_headless.py of K04 passes, exactly on the interface of this task.

Specifications: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md (REQ-T06-02: agents start through the adapter's headless mode), docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08: what each role looks for, that is what is missing, contradictory or risky; the four techniques; the panel proposes and never answers), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md (BR-F11-03), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md (BR-F11-04).

Add the section interview-briefs at the end of src/hscaffold/conf/app.yaml (K21 wrote the file: change no other section). It has kebab-case keys (D38): roles (analyst, architect, product-manager, product-owner, ux-designer) and techniques (advanced-elicitation, brainstorming, prfaq, probe), with one short brief each. Write the briefs only from the wording of UC-F11-08 and invent no other fact. The role and technique texts are data, so they go in app.yaml, not in Python.

Build the run only through AgentRunFactory (src/hscaffold/engine/orchestrator/run/agent/factory/factory.py). Never call AgentRun's constructor. Never log the prompt, the record text or the output. Log a WARNING or an ERROR, with type(error).__name__, before raising SEFacilitationAgentFailed from the cause. Follow AGENT.md and CLAUDE.md: Lifecycle, Logging, Messages, Docstrings, Imports, Typing and File shape. Change no other file.

Interface (the tests and the code meet on it): Module hscaffold.module.setup.interview.facilitation.agent.headless.headless, with its briefs in the section interview-briefs of src/hscaffold/conf/app.yaml:
- class HeadlessProposalAgent(ProposalAgent): runs one agent per ask through the AI coding tool adapter's headless mode (REQ-T06-02). ProposalAgent is hscaffold.module.setup.interview.facilitation.agent.agent.ProposalAgent(ABC), with the abstract method async def propose(self, ask: PanelAsk) -> List[PanelProposal].
  - BRIEFS_SECTION: ClassVar[str] = "interview-briefs"
  - PROPOSALS_KEY: ClassVar[str] = "proposals"
  - TASK_ID: ClassVar[str] = "interview-{author}"
  - TIER: ClassVar[AgentTier] = AgentTier.MID
  - TIMEOUT_S: ClassVar[int] = 600
  - PROMPT: ClassVar[str]: the prompt template, with the fields {brief}, {topic_id} and {record_text}. It asks for one JSON object {"proposals": [{"question": str, "reason": str, "options": [{"id": str, "label": str, "recommended": bool}]}]}, with 2 to 4 options and the recommended one first, and it says that the agent proposes and never answers for the person.
  - def __init__(self, adapter: AiToolAdapter, project_root: Path, briefs: Optional[PanelBriefs] = None, logger: Optional[Logger] = None) -> None. Attributes: adapter, project_root, briefs and logger. When briefs is None, it is PanelBriefs.model_validate(AppConfigFile().section(BRIEFS_SECTION)).
  - def request(self, ask: PanelAsk) -> AgentRequest. The request has:
    - task_id: TASK_ID.format(author=&lt;ask.role.value, else ask.technique.value>)
    - tier: TIER
    - prompt: PROMPT filled with the author's brief (briefs.roles[ask.role] or briefs.techniques[ask.technique]), ask.topic_id and ask.record_text
    - tools: [] (the agent may not read, edit, write or run anything)
    - worktree: str(project_root)
    - timeout_s: TIMEOUT_S
  - async def propose(self, ask: PanelAsk) -> List[PanelProposal]:
    - Creates the run with AgentRunFactory(adapter, request(ask)).create(), never AgentRun's constructor, and awaits run.execute().
    - Reads run.result.output.result[PROPOSALS_KEY], a list of objects with question, reason and options.
    - Returns one PanelProposal(role=ask.role, technique=ask.technique, topic_id=ask.topic_id, question=..., reason=..., options=...) per item, in order. An empty list gives [].
    - Raises SEFacilitationAgentFailed (hscaffold.module.setup.interview.facilitation.exception), raised from the cause, never a raw adapter, run or model error. It is raised when:
      - the run raises SEAgentRunError (hscaffold.engine.orchestrator.run.agent.exception);
      - the run ends with a status other than AgentStatus.DONE;
      - the run has no structured result, or no PROPOSALS_KEY list;
      - an item is not an object or not a valid PanelProposal (SEInvalidModelException).

It is built on:
- AiToolAdapter: hscaffold.extension.adapter.ai.tool.
- AgentRunFactory: hscaffold.engine.orchestrator.run.agent.factory.factory. create() -> AgentRun; AgentRun.execute(); AgentRun.result: Optional[AgentResult] with status: AgentStatus and output: AgentOutput, whose result is Optional[Dict[str, JsonValue]].
- AgentRequest: hscaffold.model.extension.adapter.ai.run.request.request, with task_id, tier, prompt, tools, worktree and timeout_s.
- AgentTier and AgentStatus: hscaffold.model.extension.adapter.ai.run.enums.
- PanelAsk (role, technique, topic_id, record_text), PanelBriefs (roles: Dict[PanelRole, str], techniques: Dict[FacilitationTechnique, str]) and PanelProposal (role, technique, topic_id, question, reason, options, made_by), of hscaffold.model.module.setup.interview.panel.ask.ask, .brief.brief and .proposal.proposal.
- AppConfigFile: hscaffold.core.config.app.file (K21), with section(*keys: str) -> JsonValue.

### <a id="k15"></a>K15: Implement InterviewFacilitation: the opt-in entry, off by default, failures change nothing

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K03](#k03), [K07](#k07), [K11](#k11), [K12](#k12) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/interview/facilitation/facilitation.py`

**Done when:** `uv run pytest tests/module/setup/interview/facilitation -n 2` passes, the existing interview tests `uv run pytest tests/module/setup/interview tests/model/module/setup/interview -n 2` pass unchanged, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/setup/interview/facilitation` and `uv run mypy src/hscaffold/module/setup/interview/facilitation` print no error.

**Brief:**

Implement InterviewFacilitation so that tests/module/setup/interview/facilitation/test_facilitation.py of K07 passes, exactly on the interface of this task. With facilitation off, the interview of P2 must stay as it is: do not touch src/hscaffold/module/setup/interview/interview.py, the command, or harness.yaml's model. The `--facilitate` option, `interview.facilitation` and `interview.panel` are Proposed in UC-F11-08 and are not built by this ticket.

Specifications: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08: the main flow, alternative flows 1 and 3, error flows 1 and 2), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md (BR-F11-03), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47), docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md (REQ-T06-02).

Follow AGENT.md and CLAUDE.md: banners with the sync offered() before the async methods, Logging (a WARNING for the degraded run without the panel, an ERROR before raising SEFacilitationTopicUnknown, never the record's text), Messages, Docstrings, Imports and Typing. Change no other file.

Interface (the tests and the code meet on it): Module hscaffold.module.setup.interview.facilitation.facilitation:
- class InterviewFacilitation: the opt-in facilitation of one topic of the interview (UC-F11-08). It is off by default, and then the interview is today's.
  - OFFER: ClassVar[str] = "Facilitate this topic"
  - FAILED: ClassVar[str] = "The facilitation could not run: {cause} The interview goes on without it."
  - def __init__(self, enabled: bool, choice: ProposalChoice, agent: Optional[ProposalAgent] = None, console: Optional[TerminalConsole] = None, record_file: Optional[InterviewRecordFile] = None, logger: Optional[Logger] = None) -> None. Attributes: enabled; choice; agent; console (TerminalConsole() when None); record_file (InterviewRecordFile() when None); logger.
  - def offered(self) -> bool: True only when enabled is True and an agent is set. With no AI coding tool set up, facilitation is not offered.
  - async def facilitate(self, record: InterviewRecord, topic_id: str, person: str, roles: Optional[Sequence[PanelRole]] = None) -> InterviewRecord:
    - When not offered(), returns the record given, unchanged, and asks no agent.
    - Else raises SEFacilitationTopicUnknown when record.topic(topic_id) is None, before any agent is asked.
    - Then proposals = await InterviewPanel(agent).read(record_file.to_text(record), topic_id, roles), and it returns choice.choose(record, proposals, person).
    - On SEFacilitationAgentFailed, it writes console.write(FAILED.format(cause=error.cause)), logs a WARNING and returns the record given, unchanged.
  - async def run_technique(self, record: InterviewRecord, topic_id: str, technique: FacilitationTechnique, person: str) -> InterviewRecord: the same, with one await agent.propose(PanelAsk(technique=technique, topic_id=topic_id, record_text=record_file.to_text(record))) instead of the panel. The person's "stop" keeps what was kept and drops the rest (ProposalChoice).
  - It never writes a file. The caller writes the record it returns, so a failure changes no file.

It is built on:
- InterviewPanel: hscaffold.module.setup.interview.facilitation.panel.panel. InterviewPanel(agent).read(record_text, topic_id, roles) -> List[PanelProposal], and it raises SEFacilitationAgentFailed.
- ProposalAgent: hscaffold.module.setup.interview.facilitation.agent.agent, with async propose(ask: PanelAsk) -> List[PanelProposal].
- ProposalChoice: hscaffold.module.setup.interview.facilitation.choice.choice. Constructor (today: date, console: Optional[TerminalConsole] = None, ...), and choose(record, proposals, person) -> InterviewRecord. The replies are an option number "1".."n" to keep, "0" then a text to type, "reject" and "stop".
- SEFacilitationAgentFailed and SEFacilitationTopicUnknown: hscaffold.module.setup.interview.facilitation.exception.
- PanelAsk, PanelRole and FacilitationTechnique: hscaffold.model.module.setup.interview.panel.ask.ask and hscaffold.model.module.setup.interview.panel.enums.
- InterviewRecordFile: hscaffold.module.setup.interview.record.record, with to_text(record) -> str.
- InterviewRecord: hscaffold.model.module.setup.interview.record.record.
- TerminalConsole: hscaffold.core.terminal.output.console.console.

### <a id="k25"></a>K25: Move the language packs' templates to conf/templates/pack/ and their rules and hook sets to app.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K18](#k18), [K21](#k21), [K24](#k24) | [K17](#k17), [K19](#k19), [K28](#k28), [K33](#k33), [K34](#k34) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/catalog.py`
- `src/hscaffold/extension/pack/python/python.py`
- `src/hscaffold/extension/pack/typescript/typescript.py`
- `src/hscaffold/extension/pack/typescript/skeleton/skeleton.py`
- `src/hscaffold/module/rule/hook/set/set.py`
- `src/hscaffold/module/setup/generation/step/file/file.py`
- `src/hscaffold/extension/pack/python/rule/rules.yaml`
- `src/hscaffold/extension/pack/typescript/rule/rules.yaml`
- `src/hscaffold/extension/pack/python/hook/hook-set.yaml`
- `src/hscaffold/extension/pack/typescript/hook/hook-set.yaml`
- `src/hscaffold/extension/pack/python/templates/`
- `src/hscaffold/extension/pack/typescript/templates/`
- `src/hscaffold/conf/templates/pack/`
- `tests/extension/pack/python/rule/conftest.py`
- `tests/extension/pack/python/rule/test_catalog.py`
- `tests/extension/pack/python/test_generated_project.py`
- `tests/extension/pack/typescript/skeleton/test_skeleton.py`
- `tests/extension/pack/typescript/typescript/test_operations.py`
- `tests/extension/pack/typescript/typescript/test_description.py`
- `tests/module/rule/hook/set/test_file.py`
- `tests/contract/language/pack/contract.py`

**Done when:** `uv run pytest tests/extension/pack tests/module/rule tests/module/setup/generation tests/contract/language -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold` and `uv run mypy src/hscaffold` print no error.

**Brief:**

Move the language packs' templates, rule catalogues and hook sets.

Source: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).

Each reader keeps its public methods, its models, its errors and the argument a test gives it today (a folder or a path on disk). Only its default changes: AppConfigFile().section(&lt;keys>) instead of its own YAML file, and a folder of src/hscaffold/conf/templates/ instead of a folder of the code. Move each file with its content unchanged and delete the old one: the task that changes a reader moves its files. A YAML or template problem still raises the reader's own error, from the cause.
- Move src/hscaffold/extension/pack/&lt;pack>/templates/ to src/hscaffold/conf/templates/pack/&lt;pack>/ for python and typescript, every path below the folder unchanged. Delete the two rules.yaml and the two hook-set.yaml files.
- A pack may import hscaffold.core.config.app.file, an engine interface (pack-adapter-imports).
- StepFiles is K24's file, changed in the wave before: read it again before you edit it.
- The projects the packs generate are the same, byte for byte.
- Change a test only where it names the old place of a file. A test that fails for another reason is a fault of the code: fix the code.

Interface:
- hscaffold.extension.pack.catalog.PackRuleCatalog(folder, logger): folder is the pack's folder. For a shipped pack it reads pack.&lt;pack>.rules and lists the convention templates of conf/templates/pack/&lt;pack>/convention/; for any other folder it reads rule/rules.yaml and templates/ there, as today.
- hscaffold.extension.pack.python.python.PythonPack and hscaffold.extension.pack.typescript.skeleton.skeleton.TypeScriptSkeleton.template_root(): the folder conf/templates/pack/&lt;pack>/.
- hscaffold.module.rule.hook.set.set.HookSetFile.of_pack(pack): pack.&lt;pack>.hook-set for a shipped pack, else hook/hook-set.yaml beside the pack's module; load(path) stays for a file on disk.
- hscaffold.module.setup.generation.step.file.file.StepFiles.pack_templates_folder(pack) -> Path: AppConfigFile().templates_of(&lt;the module of the pack's class>).
AppConfigFile is hscaffold.core.config.app.file.AppConfigFile (K21): section(*keys) -> JsonValue, find(*keys) -> Optional[JsonValue], templates(*owner) -> Path, owner_of(module) -> Tuple[str, ...], templates_of(module) -> Path. It raises SEAppConfigUnreadable and SEAppConfigSectionMissing (hscaffold.core.config.app.exception).

### <a id="k29"></a>K29: READMEs of the five AI adapters

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K24](#k24) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/antigravity/README.md`
- `src/hscaffold/extension/adapter/ai/antigravity/.graphify/`
- `src/hscaffold/extension/adapter/ai/claude/README.md`
- `src/hscaffold/extension/adapter/ai/claude/.graphify/`
- `src/hscaffold/extension/adapter/ai/codex/README.md`
- `src/hscaffold/extension/adapter/ai/codex/.graphify/`
- `src/hscaffold/extension/adapter/ai/cursor/README.md`
- `src/hscaffold/extension/adapter/ai/cursor/.graphify/`
- `src/hscaffold/extension/adapter/ai/gemini/README.md`
- `src/hscaffold/extension/adapter/ai/gemini/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check` prints nothing new for the five folders compared with the run before the task.

**Brief:**

Update the README of each AI adapter, whose templates moved.

Source: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).

- Each says that its templates are in src/hscaffold/conf/templates/adapter/ai/&lt;adapter>/ and, for antigravity, cursor and gemini, that their catalogue is the section adapter.ai.&lt;adapter>.templates of app.yaml. Remove the old files from its tree and correct its links.
Keep the README's existing shape (the readme skill, .claude/skills/readme/), in plain British English with no em dash. Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Change no code.

### <a id="k30"></a>K30: READMEs of engine/managed, module/lifecycle, module/spec and core/terminal

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K23](#k23), [K24](#k24), [K26](#k26), [K27](#k27) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/managed/README.md`
- `src/hscaffold/engine/managed/.graphify/`
- `src/hscaffold/module/lifecycle/README.md`
- `src/hscaffold/module/lifecycle/.graphify/`
- `src/hscaffold/module/spec/README.md`
- `src/hscaffold/module/spec/.graphify/`
- `src/hscaffold/core/terminal/README.md`
- `src/hscaffold/core/terminal/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check` prints nothing new for the four folders compared with the run before the task.

**Brief:**

Update each README whose folder's code now reads src/hscaffold/conf/.

Source: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).

- engine/managed: scan-patterns and comment-styles; module/lifecycle: the adapters' templates and catalogues; module/spec: spec-kinds, spec-tree-kinds, spec-templates and conf/templates/spec/; core/terminal: the logging set from conf/logger.yaml (console on stderr at HSCAFFOLD_LOG_LEVEL, the file in the user's log folder, read with less -R). Remove the old files from each tree and correct its links.
Keep the README's existing shape (the readme skill, .claude/skills/readme/), in plain British English with no em dash. Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Change no code.

### <a id="k17"></a>K17: Update the README and graph of src/hscaffold/module/setup for the interview facilitation

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K22](#k22), [K24](#k24), [K25](#k25) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/README.md`
- `src/hscaffold/module/setup/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/setup` prints nothing.

**Brief:**

Update src/hscaffold/module/setup/README.md with the interview facilitation of src/hscaffold/module/setup/interview/facilitation/:
- InterviewFacilitation: opt-in and off by default, with the interview unchanged when off (D47);
- InterviewPanel: the five role agents, each reading the record alone;
- ProposalAgent and HeadlessProposalAgent: agents started through the AI coding tool adapter's headless mode with no tools (REQ-T06-02), with their briefs in the section interview-briefs of src/hscaffold/conf/app.yaml;
- ProposalChoice: one proposal at a time, the recommended option first, only a chosen one recorded as the person's answer (BR-F11-03, BR-F11-04);
- ObjectiveBandAsk: three bands, one value kept, open bands left with a question (BR-F11-08);
- the errors, and how a failure leaves the record and every file unchanged.

Add the facilitation to the Mermaid diagram, then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/setup`. Keep the README's existing shape (the readme skill, .claude/skills/readme/), in plain British English with no em dash. Say that the `hscaffold interview --facilitate` option and the `interview.facilitation` and `interview.panel` keys are Proposed and not wired yet.

Link the pages: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-08-objectives-are-stated-in-three-bands.md (BR-F11-08), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md (BR-F11-03), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md (BR-F11-04), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47), docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md (REQ-T06-02). Do not touch src/hscaffold/module/README.md, which is a container the run redraws. Change no code.
Also bring the README up to date with the files that moved: the interview catalogues, the coverage, the packs' fragments and the proposal markers are sections of src/hscaffold/conf/app.yaml, and the templates of the adapters and packs are in src/hscaffold/conf/templates/. Remove the old files from its tree.

### <a id="k19"></a>K19: Convention rule data-placement: YAML only in conf/, Markdown only in conf/templates/ but README.md

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K14](#k14), [K22](#k22), [K23](#k23), [K24](#k24), [K25](#k25), [K26](#k26), [K27](#k27), [K31](#k31) | none |

**Files** (only this task may change them in its wave):

- `tests/convention/scanner/layout/data_placement.py`
- `tests/convention/scanner/layout/test_data_placement.py`
- `tests/convention/fixtures/data-placement/src/hscaffold/pkg/settings.yaml.txt`
- `tests/convention/catalog/rule_catalog.py`
- `AGENT.md`

**Done when:** `uv run pytest tests/convention -n 2` passes on the whole tree, `uv run pytest tests/harness/rules -n 4` passes, `cat CLAUDE.md AGENT.md .claude/rules/tickets.md | wc -c` gives at most 63000, and `uv run ruff check tests/convention` prints no error.

**Brief:**

Add the convention rule that keeps the engine's data in src/hscaffold/conf/. It comes last, once every file has moved, so that no other task's checks fail on it.

Source: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).

What to write:
- tests/convention/scanner/layout/data_placement.py: DataPlacementScanner, built like KebabFileScanner (tests/convention/scanner/name/kebab_file.py). Under src/hscaffold/ of the tree it scans, it reports each *.yaml or *.yml that is not below src/hscaffold/conf/, and each *.md that is neither named README.md nor below src/hscaffold/conf/templates/, naming the file.
- tests/convention/scanner/layout/test_data_placement.py: TestDataPlacement, in tmp_path: a Markdown file beside a module is reported; a README.md, a template of conf/templates/, conf/app.yaml and an issue form of conf/templates/ are not; a Markdown file of conf/ outside templates/ is reported.
- tests/convention/fixtures/data-placement/src/hscaffold/pkg/settings.yaml.txt: a two-line YAML document, the broken fixture that fails the rule exactly once.
- tests/convention/catalog/rule_catalog.py: the row ConventionRule("data-placement", DataPlacementScanner, "pkg/settings.yaml"), after kebab-case-files.
- AGENT.md, top section only: one short sentence after the Data names paragraph (YAML in src/hscaffold/conf/, one section of app.yaml per catalogue, templates in conf/templates/&lt;owner>/), and the row of data-placement in the table, after kebab-case-files. The files every session loads are 8 bytes under their limit of 63,000: make the room by shortening the wording of the top section, without dropping a rule. Keep the source project's copy below the line word for word.
- When the rule finds a file on the real tree, stop and name it in blocked_by with its owner: never exempt it.

Interface:
Convention rule data-placement: DataPlacementScanner in tests/convention/scanner/layout/data_placement.py, its broken fixture tests/convention/fixtures/data-placement/, its row in tests/convention/catalog/rule_catalog.py and in the table of AGENT.md.

### <a id="k28"></a>K28: READMEs of src/hscaffold/conf, of core/config and of the package

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K14](#k14), [K21](#k21), [K22](#k22), [K23](#k23), [K24](#k24), [K25](#k25), [K26](#k26), [K27](#k27), [K31](#k31) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/README.md`
- `src/hscaffold/conf/.graphify/`
- `src/hscaffold/core/config/README.md`
- `src/hscaffold/core/config/.graphify/`
- `src/hscaffold/README.md`
- `README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check` prints nothing new for the two folders compared with the run before the task.

**Brief:**

Document the configuration folder.

Source: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).

- src/hscaffold/conf/README.md, in the shape of the root README (readme skill): what app.yaml holds, one row per section with the code that reads it; what logger.yaml sets (console on stderr at HSCAFFOLD_LOG_LEVEL, the file in the user's log folder, how to read it with less -R); and templates/, one row per owner with who renders them, with a Mermaid diagram. It holds no code: `> No code graph: <why>` instead of a graph.
- src/hscaffold/core/config/README.md: add AppConfigFile and its errors.
- src/hscaffold/README.md and the root README.md: correct only the lines that name a place of data or templates that changed.
Keep the README's existing shape (the readme skill, .claude/skills/readme/), in plain British English with no em dash. Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Change no code.

### <a id="k33"></a>K33: READMEs of the Git adapters and of the language packs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K22](#k22), [K25](#k25), [K26](#k26) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/github/README.md`
- `src/hscaffold/extension/adapter/git/github/.graphify/`
- `src/hscaffold/extension/adapter/git/gitlab/README.md`
- `src/hscaffold/extension/adapter/git/gitlab/.graphify/`
- `src/hscaffold/extension/pack/python/README.md`
- `src/hscaffold/extension/pack/python/.graphify/`
- `src/hscaffold/extension/pack/typescript/README.md`
- `src/hscaffold/extension/pack/typescript/.graphify/`
- `src/hscaffold/extension/pack/README.md`
- `src/hscaffold/extension/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check` prints nothing new for the six folders compared with the run before the task.

**Brief:**

Update each README whose folder lost its templates or YAML files.

Source: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).

- github and gitlab: the issue forms and templates are in src/hscaffold/conf/templates/adapter/git/&lt;host>/. python and typescript: the templates are in conf/templates/pack/&lt;pack>/, and the rules, the hook set and the interview fragment are the sections pack.&lt;pack>.rules, .hook-set and .interview of app.yaml. extension/pack/README.md and extension/README.md: the same facts, and what a third party's pack or adapter keeps beside its module. Remove the old files from each tree and correct its links.
Keep the README's existing shape (the readme skill, .claude/skills/readme/), in plain British English with no em dash. Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Change no code.

### <a id="k34"></a>K34: READMEs of extension/catalog, extension/registry, module/rule and module/ticket

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K25](#k25), [K26](#k26), [K31](#k31) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/catalog/README.md`
- `src/hscaffold/extension/catalog/.graphify/`
- `src/hscaffold/extension/registry/README.md`
- `src/hscaffold/extension/registry/.graphify/`
- `src/hscaffold/module/rule/README.md`
- `src/hscaffold/module/rule/.graphify/`
- `src/hscaffold/module/ticket/README.md`
- `src/hscaffold/module/ticket/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check` prints nothing new for the four folders compared with the run before the task.

**Brief:**

Update each README whose folder's code now reads src/hscaffold/conf/.

Source: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).

- extension/catalog: the model catalogues are the section model-catalog.&lt;provider>; extension/registry: vendor-words; module/rule: the packs' hook sets, pack.&lt;pack>.hook-set; module/ticket: the page and the prompts in conf/templates/ticket/. Remove the old files from each tree and correct its links.
Keep the README's existing shape (the readme skill, .claude/skills/readme/), in plain British English with no em dash. Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Change no code.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the panel models: PanelRole, FacilitationTechnique, PanelProposal, PanelAsk, PanelBriefs",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/setup/interview/panel/test_enums.py",
      "tests/model/module/setup/interview/panel/proposal/test_proposal.py",
      "tests/model/module/setup/interview/panel/ask/test_ask.py",
      "tests/model/module/setup/interview/panel/brief/test_brief.py"
    ],
    "brief": "Write the tests, before the code, of the panel models of the interview facilitation, exactly on the interface of this task (the implementer K08 gets the same text).\n\nSpecifications: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08: the five roles, the techniques, each proposal says which role made it and why), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md (BR-F11-03), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md (BR-F11-04: the recommended option first), docs/specs/03-technical/repository-layout.md.\n\nWhat to write:\n- tests/model/module/setup/interview/panel/test_enums.py: one TestEnums class with the values of FacilitationTechnique and PanelRole, all kebab-case (D38) and unique.\n- tests/model/module/setup/interview/panel/proposal/test_proposal.py: TestPanelProposal with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip), plus tests for these cases: neither or both of role and technique is refused with SEPanelProposalNoAuthor; the recommended option not first, or two recommended options, is refused with SEPanelProposalOptionOrder; fewer than 2 or more than 4 options is refused with SEPanelProposalInvalidOptions; made_by gives the role value, or the technique value.\n- tests/model/module/setup/interview/panel/ask/test_ask.py: TestPanelAsk with the six tests and the author rule.\n- tests/model/module/setup/interview/panel/brief/test_brief.py: TestPanelBriefs with the six tests. A missing role or technique, or an empty brief, is refused.\n\nRules: AGENT.md \"Tests\" (one Test<Subject> class per file, no __init__.py, tests named as sentences, pytest.raises on the specific exception, parametrize for cases of one behaviour, no unittest.mock). See tests/model/module/setup/interview/answer/test_answer.py for the six-test shape on an InterviewModel. Import QuestionOption from hscaffold.model.module.setup.interview.question.option.option. Change no file outside this task's list.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.setup.interview.panel.enums (file src/hscaffold/model/module/setup/interview/panel/enums.py). The enums are sorted by name, each a @unique StrEnum with its members under Attributes:\n- class FacilitationTechnique(StrEnum): ADVANCED_ELICITATION = \"advanced-elicitation\", BRAINSTORMING = \"brainstorming\", PRFAQ = \"prfaq\", PROBE = \"probe\" (probes of edge cases and prohibitions).\n- class PanelRole(StrEnum): ANALYST = \"analyst\", ARCHITECT = \"architect\", PRODUCT_MANAGER = \"product-manager\", PRODUCT_OWNER = \"product-owner\", UX_DESIGNER = \"ux-designer\".\n\nModule hscaffold.model.module.setup.interview.panel.proposal.proposal:\n- class PanelProposal(InterviewModel), one proposal of one author. The base is hscaffold.model.module.setup.interview.model.InterviewModel, and model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True).\n  - OPTIONS_MIN: ClassVar[int] = 2; OPTIONS_MAX: ClassVar[int] = 4\n  - role: Optional[PanelRole] = None (a PanelRole or its value)\n  - technique: Optional[FacilitationTechnique] = None (a FacilitationTechnique or its value)\n  - topic_id: str (stripped, non-empty, no whitespace)\n  - question: str (stripped, non-empty)\n  - reason: str (stripped, non-empty: why the author proposes it)\n  - options: List[QuestionOption]. QuestionOption is hscaffold.model.module.setup.interview.question.option.option.QuestionOption, and dicts are accepted. There are OPTIONS_MIN to OPTIONS_MAX items with unique ids, at most one is recommended, and the recommended one is first.\n  - @property made_by -> str: role.value when role is set, else technique.value\n  - @model_validator(mode=\"after\") validate_author: exactly one of role and technique is set.\n- Exceptions in package hscaffold.model.module.setup.interview.panel.proposal.exception, file panel_proposal_exceptions.py, re-exported by the package __init__.py in a sorted __all__. Each takes (cause: str, action: str). SEInvalidPanelProposalException(SEInvalidModelException) comes first, then its subclasses:\n  - SEPanelProposalInvalidOptions: not a list, too few or too many, an invalid item, or a repeated id.\n  - SEPanelProposalInvalidQuestion, SEPanelProposalInvalidReason, SEPanelProposalInvalidRole, SEPanelProposalInvalidTechnique, SEPanelProposalInvalidTopicId.\n  - SEPanelProposalNoAuthor: neither or both of role and technique.\n  - SEPanelProposalOptionOrder: more than one recommended option, or the recommended one not first.\n\nModule hscaffold.model.module.setup.interview.panel.ask.ask:\n- class PanelAsk(InterviewModel) (the same model_config), what one agent of the panel or of a technique is asked:\n  - role: Optional[PanelRole] = None; technique: Optional[FacilitationTechnique] = None\n  - topic_id: str (stripped, non-empty, no whitespace)\n  - record_text: str (the text of INTERVIEW.md, non-empty after stripping, kept as given)\n  - @model_validator(mode=\"after\") validate_author: exactly one of role and technique is set.\n- Exceptions in package hscaffold.model.module.setup.interview.panel.ask.exception, file panel_ask_exceptions.py: SEInvalidPanelAskException(SEInvalidModelException) first, then SEPanelAskInvalidRecordText, SEPanelAskInvalidRole, SEPanelAskInvalidTechnique, SEPanelAskInvalidTopicId and SEPanelAskNoAuthor.\n\nModule hscaffold.model.module.setup.interview.panel.brief.brief:\n- class PanelBriefs(InterviewModel) (the same model_config), the brief each role agent and each technique agent is given, read from a YAML catalogue:\n  - roles: Dict[PanelRole, str]. The keys are PanelRole members or their values. Every PanelRole has exactly one brief, stripped and non-empty.\n  - techniques: Dict[FacilitationTechnique, str]. The same rule for every FacilitationTechnique.\n- Exceptions in package hscaffold.model.module.setup.interview.panel.brief.exception, file panel_briefs_exceptions.py: SEInvalidPanelBriefsException(SEInvalidModelException) first, then SEPanelBriefsInvalidRoles and SEPanelBriefsInvalidTechniques.\n\nSEInvalidModelException is hscaffold.core.exception.SEInvalidModelException. Validators are named validate_<field> and use mode=\"before\". Each raises its field's own exception, turns None into the default where there is one, and rejects bool where a str is expected. The models never log.",
    "done_when": "`uv run pytest --collect-only tests/model/module/setup/interview/panel` fails only on ModuleNotFoundError of hscaffold.model.module.setup.interview.panel modules, `uv run ruff check tests/model/module/setup/interview/panel` passes, and `uv run pytest tests/convention -n 2` reports no breach in these files.",
    "interface": "Module hscaffold.model.module.setup.interview.panel.enums (file src/hscaffold/model/module/setup/interview/panel/enums.py). The enums are sorted by name, each a @unique StrEnum with its members under Attributes:\n- class FacilitationTechnique(StrEnum): ADVANCED_ELICITATION = \"advanced-elicitation\", BRAINSTORMING = \"brainstorming\", PRFAQ = \"prfaq\", PROBE = \"probe\" (probes of edge cases and prohibitions).\n- class PanelRole(StrEnum): ANALYST = \"analyst\", ARCHITECT = \"architect\", PRODUCT_MANAGER = \"product-manager\", PRODUCT_OWNER = \"product-owner\", UX_DESIGNER = \"ux-designer\".\n\nModule hscaffold.model.module.setup.interview.panel.proposal.proposal:\n- class PanelProposal(InterviewModel), one proposal of one author. The base is hscaffold.model.module.setup.interview.model.InterviewModel, and model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True).\n  - OPTIONS_MIN: ClassVar[int] = 2; OPTIONS_MAX: ClassVar[int] = 4\n  - role: Optional[PanelRole] = None (a PanelRole or its value)\n  - technique: Optional[FacilitationTechnique] = None (a FacilitationTechnique or its value)\n  - topic_id: str (stripped, non-empty, no whitespace)\n  - question: str (stripped, non-empty)\n  - reason: str (stripped, non-empty: why the author proposes it)\n  - options: List[QuestionOption]. QuestionOption is hscaffold.model.module.setup.interview.question.option.option.QuestionOption, and dicts are accepted. There are OPTIONS_MIN to OPTIONS_MAX items with unique ids, at most one is recommended, and the recommended one is first.\n  - @property made_by -> str: role.value when role is set, else technique.value\n  - @model_validator(mode=\"after\") validate_author: exactly one of role and technique is set.\n- Exceptions in package hscaffold.model.module.setup.interview.panel.proposal.exception, file panel_proposal_exceptions.py, re-exported by the package __init__.py in a sorted __all__. Each takes (cause: str, action: str). SEInvalidPanelProposalException(SEInvalidModelException) comes first, then its subclasses:\n  - SEPanelProposalInvalidOptions: not a list, too few or too many, an invalid item, or a repeated id.\n  - SEPanelProposalInvalidQuestion, SEPanelProposalInvalidReason, SEPanelProposalInvalidRole, SEPanelProposalInvalidTechnique, SEPanelProposalInvalidTopicId.\n  - SEPanelProposalNoAuthor: neither or both of role and technique.\n  - SEPanelProposalOptionOrder: more than one recommended option, or the recommended one not first.\n\nModule hscaffold.model.module.setup.interview.panel.ask.ask:\n- class PanelAsk(InterviewModel) (the same model_config), what one agent of the panel or of a technique is asked:\n  - role: Optional[PanelRole] = None; technique: Optional[FacilitationTechnique] = None\n  - topic_id: str (stripped, non-empty, no whitespace)\n  - record_text: str (the text of INTERVIEW.md, non-empty after stripping, kept as given)\n  - @model_validator(mode=\"after\") validate_author: exactly one of role and technique is set.\n- Exceptions in package hscaffold.model.module.setup.interview.panel.ask.exception, file panel_ask_exceptions.py: SEInvalidPanelAskException(SEInvalidModelException) first, then SEPanelAskInvalidRecordText, SEPanelAskInvalidRole, SEPanelAskInvalidTechnique, SEPanelAskInvalidTopicId and SEPanelAskNoAuthor.\n\nModule hscaffold.model.module.setup.interview.panel.brief.brief:\n- class PanelBriefs(InterviewModel) (the same model_config), the brief each role agent and each technique agent is given, read from a YAML catalogue:\n  - roles: Dict[PanelRole, str]. The keys are PanelRole members or their values. Every PanelRole has exactly one brief, stripped and non-empty.\n  - techniques: Dict[FacilitationTechnique, str]. The same rule for every FacilitationTechnique.\n- Exceptions in package hscaffold.model.module.setup.interview.panel.brief.exception, file panel_briefs_exceptions.py: SEInvalidPanelBriefsException(SEInvalidModelException) first, then SEPanelBriefsInvalidRoles and SEPanelBriefsInvalidTechniques.\n\nSEInvalidModelException is hscaffold.core.exception.SEInvalidModelException. Validators are named validate_<field> and use mode=\"before\". Each raises its field's own exception, turns None into the default where there is one, and rejects bool where a str is expected. The models never log.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the objective models: ObjectiveBand and InterviewObjective",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/setup/interview/objective/test_enums.py",
      "tests/model/module/setup/interview/objective/test_objective.py"
    ],
    "brief": "Write the tests, before the code, of the objective models of the three bands, exactly on the interface of this task (the implementer K09 gets the same text).\n\nSpecifications: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-08-objectives-are-stated-in-three-bands.md (BR-F11-08: Passable, Good and Excellent; one value is kept and never refused; an objective with no scale has one value), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47: the checks ask and never refuse), docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08 step 7).\n\nWhat to write:\n- tests/model/module/setup/interview/objective/test_enums.py: TestEnums with the three values and their order.\n- tests/model/module/setup/interview/objective/test_objective.py: TestInterviewObjective with the six model tests of AGENT.md, plus tests for these cases: an objective with one value, or with two, is valid; an objective with no value is refused with SEInterviewObjectiveNoValue; an empty band string is refused with SEInterviewObjectiveInvalidBand; a non-bool scaled is refused; value(band) gives each band's value.\n\nRules: AGENT.md \"Tests\". See tests/model/module/setup/interview/answer/test_answer.py for the shape. Change no other file.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.setup.interview.objective.enums (src/hscaffold/model/module/setup/interview/objective/enums.py):\n- @unique class ObjectiveBand(StrEnum): PASSABLE = \"passable\", GOOD = \"good\", EXCELLENT = \"excellent\", declared in that order (the order the bands are asked).\n\nModule hscaffold.model.module.setup.interview.objective.objective:\n- class InterviewObjective(InterviewModel), one objective of the product with its three bands (BR-F11-08). The base is hscaffold.model.module.setup.interview.model.InterviewModel, and model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True).\n  - name: str (stripped, non-empty)\n  - passable: Optional[str] = None; good: Optional[str] = None; excellent: Optional[str] = None. Each is stripped and non-empty, or None. An empty string is refused, never turned into None.\n  - scaled: bool = True. False for an objective with no scale, such as a yes or no, which has one value. Only a bool is accepted, and None becomes the default.\n  - def value(self, band: ObjectiveBand) -> Optional[str]: the value of that band (a match on the band).\n  - @model_validator(mode=\"after\") validate_value: at least one band has a value.\n  - An objective with one value or two values is valid: it is never refused for missing bands.\n- Exceptions in package hscaffold.model.module.setup.interview.objective.exception, file interview_objective_exceptions.py, re-exported in a sorted __all__. Each takes (cause: str, action: str). SEInvalidInterviewObjectiveException(SEInvalidModelException) comes first, then SEInterviewObjectiveInvalidBand (for passable, good or excellent), SEInterviewObjectiveInvalidName, SEInterviewObjectiveInvalidScaled and SEInterviewObjectiveNoValue.\n\nValidators are named validate_<field>, use mode=\"before\", raise their own exception and reject bool where a str is expected. The model never logs.",
    "done_when": "`uv run pytest --collect-only tests/model/module/setup/interview/objective` fails only on ModuleNotFoundError of hscaffold.model.module.setup.interview.objective modules, `uv run ruff check tests/model/module/setup/interview/objective` passes, and `uv run pytest tests/convention -n 2` reports no breach in these files.",
    "interface": "Module hscaffold.model.module.setup.interview.objective.enums (src/hscaffold/model/module/setup/interview/objective/enums.py):\n- @unique class ObjectiveBand(StrEnum): PASSABLE = \"passable\", GOOD = \"good\", EXCELLENT = \"excellent\", declared in that order (the order the bands are asked).\n\nModule hscaffold.model.module.setup.interview.objective.objective:\n- class InterviewObjective(InterviewModel), one objective of the product with its three bands (BR-F11-08). The base is hscaffold.model.module.setup.interview.model.InterviewModel, and model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True).\n  - name: str (stripped, non-empty)\n  - passable: Optional[str] = None; good: Optional[str] = None; excellent: Optional[str] = None. Each is stripped and non-empty, or None. An empty string is refused, never turned into None.\n  - scaled: bool = True. False for an objective with no scale, such as a yes or no, which has one value. Only a bool is accepted, and None becomes the default.\n  - def value(self, band: ObjectiveBand) -> Optional[str]: the value of that band (a match on the band).\n  - @model_validator(mode=\"after\") validate_value: at least one band has a value.\n  - An objective with one value or two values is valid: it is never refused for missing bands.\n- Exceptions in package hscaffold.model.module.setup.interview.objective.exception, file interview_objective_exceptions.py, re-exported in a sorted __all__. Each takes (cause: str, action: str). SEInvalidInterviewObjectiveException(SEInvalidModelException) comes first, then SEInterviewObjectiveInvalidBand (for passable, good or excellent), SEInterviewObjectiveInvalidName, SEInterviewObjectiveInvalidScaled and SEInterviewObjectiveNoValue.\n\nValidators are named validate_<field>, use mode=\"before\", raise their own exception and reject bool where a str is expected. The model never logs.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the facilitation errors, a stand-in proposal agent and InterviewPanel",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/setup/interview/facilitation/exception/test_facilitation_errors.py",
      "tests/module/setup/interview/facilitation/stand_in_agent.py",
      "tests/module/setup/interview/facilitation/panel/test_panel.py"
    ],
    "brief": "Write the tests, before the code, of the facilitation errors and of the panel of role agents, exactly on the interface of this task (the implementers K10 and K11 get the same text). Also write the stand-in agent that every facilitation test uses.\n\nSpecifications: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08: steps 2 to 4, alternative flow 2 for picking the roles, error flow 1), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md (BR-F11-03), docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md (REQ-T06-02).\n\nWhat to write:\n- tests/module/setup/interview/facilitation/stand_in_agent.py holds one class, StandInProposalAgent(ProposalAgent). K07 imports it in the same wave, so keep exactly this contract.\n  - Constructor: (proposals: Optional[Dict[str, List[PanelProposal]]] = None, failures: Optional[Dict[str, SEFacilitationAgentFailed]] = None), keyed by author value (a role or technique value).\n  - It keeps every ask it receives in self.asks: List[PanelAsk].\n  - propose(ask) returns the proposals of the ask's author (role value, else technique value), or [] when there are none, and raises the failure given for that author.\n  - Write it with a short class docstring. Test files and helpers need no banners.\n- tests/module/setup/interview/facilitation/exception/test_facilitation_errors.py: TestFacilitationErrors. Test the bases, the EXIT_CODE of each error, and that cause and action are kept.\n- tests/module/setup/interview/facilitation/panel/test_panel.py: TestInterviewPanel. Test acceptance criterion 2 of TICKET.md:\n  - With stand-in agents, each role gets its own ask, holding only the record text and the topic, never another role's proposals.\n  - Each proposal says which role made it (made_by).\n  - Without roles, the five ROLES are asked. With chosen roles, only those are asked.\n  - Duplicates are merged, and the first author is kept.\n  - One failing role makes read raise SEFacilitationAgentFailed.\n  - An empty roles list asks nothing.\n\nA coroutine is called through asyncio.run in a plain test, never an async test, a marker or a runner (convention rule async-test). Build PanelProposal with options as QuestionOption (hscaffold.model.module.setup.interview.question.option.option), the recommended one first. Rules: AGENT.md \"Tests\", no unittest.mock. Change no other file.\n\nInterface (the tests and the code meet on it): Package hscaffold.module.setup.interview.facilitation.exception (folder src/hscaffold/module/setup/interview/facilitation/exception/, file facilitation_errors.py, re-exported by __init__.py in a sorted __all__):\n- class SEFacilitationError(SEError): the base of every error of the facilitation. SEError is hscaffold.core.exception.SEError, with constructor (cause: str, action: str) and attributes cause and action. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums.ExitCode).\n- class SEFacilitationAgentFailed(SEFacilitationError): raised when an agent of the panel or of a technique fails or gives no readable proposals. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE.\n- class SEFacilitationTopicUnknown(SEFacilitationError): raised when the topic asked for is not in the record. EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.\n\nModule hscaffold.module.setup.interview.facilitation.agent.agent:\n- class ProposalAgent(ABC): an agent that reads the record and proposes.\n  - @abstractmethod async def propose(self, ask: PanelAsk) -> List[PanelProposal]: the proposals of the ask's author (ask.role or ask.technique) on ask.topic_id. Each has the ask's role, technique and topic_id, and the list may be empty. Raises SEFacilitationAgentFailed.\n\nModule hscaffold.module.setup.interview.facilitation.panel.panel:\n- class InterviewPanel: the panel of role agents, each reading the record alone (UC-F11-08 steps 2 to 4).\n  - ROLES: ClassVar[Tuple[PanelRole, ...]] = (PanelRole.ANALYST, PanelRole.PRODUCT_MANAGER, PanelRole.UX_DESIGNER, PanelRole.ARCHITECT, PanelRole.PRODUCT_OWNER)\n  - def __init__(self, agent: ProposalAgent, logger: Optional[Logger] = None) -> None; attributes agent and logger.\n  - def merge(self, found: Sequence[Sequence[PanelProposal]]) -> List[PanelProposal]: the proposals in order. A proposal is dropped when its question, case-folded with its whitespace collapsed to single spaces, equals an earlier one's, so the first author is kept.\n  - async def read(self, record_text: str, topic_id: str, roles: Optional[Sequence[PanelRole]] = None) -> List[PanelProposal]:\n    - Builds one PanelAsk(role=role, topic_id=topic_id, record_text=record_text) per role: ROLES when roles is None, else the roles given, each once, in the order given.\n    - Asks them all at once with asyncio.gather, so that no ask holds another role's proposals.\n    - Returns merge() of the results, in role order.\n    - Raises SEFacilitationAgentFailed when any role's agent raises it: the first failing role's error, re-raised after every ask has ended.\n    - An empty roles sequence asks no agent and returns [].\n\nIt is built on these models:\n- PanelRole: hscaffold.model.module.setup.interview.panel.enums.\n- PanelAsk: hscaffold.model.module.setup.interview.panel.ask.ask, with fields role: Optional[PanelRole], technique: Optional[FacilitationTechnique], topic_id: str and record_text: str, and exactly one of role and technique.\n- PanelProposal: hscaffold.model.module.setup.interview.panel.proposal.proposal, with fields role: Optional[PanelRole], technique: Optional[FacilitationTechnique], topic_id: str, question: str, reason: str, options: List[QuestionOption] (2 to 4, the recommended one first), and the property made_by -> str (the role value, else the technique value).",
    "done_when": "`uv run pytest --collect-only tests/module/setup/interview/facilitation/exception tests/module/setup/interview/facilitation/panel` fails only on ModuleNotFoundError of the hscaffold.module.setup.interview.facilitation or hscaffold.model.module.setup.interview.panel modules, `uv run ruff check tests/module/setup/interview/facilitation` passes, and `uv run pytest tests/convention -n 2` reports no breach in these files.",
    "interface": "Package hscaffold.module.setup.interview.facilitation.exception (folder src/hscaffold/module/setup/interview/facilitation/exception/, file facilitation_errors.py, re-exported by __init__.py in a sorted __all__):\n- class SEFacilitationError(SEError): the base of every error of the facilitation. SEError is hscaffold.core.exception.SEError, with constructor (cause: str, action: str) and attributes cause and action. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums.ExitCode).\n- class SEFacilitationAgentFailed(SEFacilitationError): raised when an agent of the panel or of a technique fails or gives no readable proposals. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE.\n- class SEFacilitationTopicUnknown(SEFacilitationError): raised when the topic asked for is not in the record. EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.\n\nModule hscaffold.module.setup.interview.facilitation.agent.agent:\n- class ProposalAgent(ABC): an agent that reads the record and proposes.\n  - @abstractmethod async def propose(self, ask: PanelAsk) -> List[PanelProposal]: the proposals of the ask's author (ask.role or ask.technique) on ask.topic_id. Each has the ask's role, technique and topic_id, and the list may be empty. Raises SEFacilitationAgentFailed.\n\nModule hscaffold.module.setup.interview.facilitation.panel.panel:\n- class InterviewPanel: the panel of role agents, each reading the record alone (UC-F11-08 steps 2 to 4).\n  - ROLES: ClassVar[Tuple[PanelRole, ...]] = (PanelRole.ANALYST, PanelRole.PRODUCT_MANAGER, PanelRole.UX_DESIGNER, PanelRole.ARCHITECT, PanelRole.PRODUCT_OWNER)\n  - def __init__(self, agent: ProposalAgent, logger: Optional[Logger] = None) -> None; attributes agent and logger.\n  - def merge(self, found: Sequence[Sequence[PanelProposal]]) -> List[PanelProposal]: the proposals in order. A proposal is dropped when its question, case-folded with its whitespace collapsed to single spaces, equals an earlier one's, so the first author is kept.\n  - async def read(self, record_text: str, topic_id: str, roles: Optional[Sequence[PanelRole]] = None) -> List[PanelProposal]:\n    - Builds one PanelAsk(role=role, topic_id=topic_id, record_text=record_text) per role: ROLES when roles is None, else the roles given, each once, in the order given.\n    - Asks them all at once with asyncio.gather, so that no ask holds another role's proposals.\n    - Returns merge() of the results, in role order.\n    - Raises SEFacilitationAgentFailed when any role's agent raises it: the first failing role's error, re-raised after every ask has ended.\n    - An empty roles sequence asks no agent and returns [].\n\nIt is built on these models:\n- PanelRole: hscaffold.model.module.setup.interview.panel.enums.\n- PanelAsk: hscaffold.model.module.setup.interview.panel.ask.ask, with fields role: Optional[PanelRole], technique: Optional[FacilitationTechnique], topic_id: str and record_text: str, and exactly one of role and technique.\n- PanelProposal: hscaffold.model.module.setup.interview.panel.proposal.proposal, with fields role: Optional[PanelRole], technique: Optional[FacilitationTechnique], topic_id: str, question: str, reason: str, options: List[QuestionOption] (2 to 4, the recommended one first), and the property made_by -> str (the role value, else the technique value).",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of HeadlessProposalAgent, the panel agent run through the AI coding tool adapter",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/setup/interview/facilitation/agent/headless/test_headless.py"
    ],
    "brief": "Write the tests, before the code, of the agent that runs one panel role, or one technique, through the AI coding tool adapter's headless mode. Use exactly the interface of this task (the implementer K14 gets the same text).\n\nSpecifications: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md (REQ-T06-02), docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08: the panel proposes and never answers; error flow 1), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md (BR-F11-03).\n\nWhat to write: tests/module/setup/interview/facilitation/agent/headless/test_headless.py, with one TestHeadlessProposalAgent class.\n- Use the real stand-in tool of the orchestrator's tests, tests.engine.orchestrator.run.agent.stand_in_ai_tool.StandInAiToolAdapter, whose script prints the tool's output. Read tests/engine/orchestrator/run/agent/test_run.py and stand_in_output.py to see how a printed JSON object becomes AgentOutput.result.\n- Pass a PanelBriefs built in the test, so that the tests do not depend on app.yaml. Add one test that the default constructor reads the shipped section interview-briefs of app.yaml, with a brief for every role and technique.\n- Cases:\n  - request(ask) for a role and for a technique: the task id, tier MID, tools [], the worktree, the timeout, and the brief and record text in the prompt.\n  - propose returns one PanelProposal per item, each carrying the ask's role or technique and topic.\n  - An empty proposals list gives [].\n  - Each of these raises SEFacilitationAgentFailed: a tool with no headless mode (with_headless=False), output that is not JSON, a result without \"proposals\", an item that is not a valid proposal (for example one option only), and a failing script (non-zero exit).\n\nRules: AGENT.md \"Tests\", no unittest.mock, a coroutine called through asyncio.run in a plain test, never an async test (convention rule async-test). Change no other file.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.setup.interview.facilitation.agent.headless.headless, with its briefs in the section interview-briefs of src/hscaffold/conf/app.yaml:\n- class HeadlessProposalAgent(ProposalAgent): runs one agent per ask through the AI coding tool adapter's headless mode (REQ-T06-02). ProposalAgent is hscaffold.module.setup.interview.facilitation.agent.agent.ProposalAgent(ABC), with the abstract method async def propose(self, ask: PanelAsk) -> List[PanelProposal].\n  - BRIEFS_SECTION: ClassVar[str] = \"interview-briefs\"\n  - PROPOSALS_KEY: ClassVar[str] = \"proposals\"\n  - TASK_ID: ClassVar[str] = \"interview-{author}\"\n  - TIER: ClassVar[AgentTier] = AgentTier.MID\n  - TIMEOUT_S: ClassVar[int] = 600\n  - PROMPT: ClassVar[str]: the prompt template, with the fields {brief}, {topic_id} and {record_text}. It asks for one JSON object {\"proposals\": [{\"question\": str, \"reason\": str, \"options\": [{\"id\": str, \"label\": str, \"recommended\": bool}]}]}, with 2 to 4 options and the recommended one first, and it says that the agent proposes and never answers for the person.\n  - def __init__(self, adapter: AiToolAdapter, project_root: Path, briefs: Optional[PanelBriefs] = None, logger: Optional[Logger] = None) -> None. Attributes: adapter, project_root, briefs and logger. When briefs is None, it is PanelBriefs.model_validate(AppConfigFile().section(BRIEFS_SECTION)).\n  - def request(self, ask: PanelAsk) -> AgentRequest. The request has:\n    - task_id: TASK_ID.format(author=<ask.role.value, else ask.technique.value>)\n    - tier: TIER\n    - prompt: PROMPT filled with the author's brief (briefs.roles[ask.role] or briefs.techniques[ask.technique]), ask.topic_id and ask.record_text\n    - tools: [] (the agent may not read, edit, write or run anything)\n    - worktree: str(project_root)\n    - timeout_s: TIMEOUT_S\n  - async def propose(self, ask: PanelAsk) -> List[PanelProposal]:\n    - Creates the run with AgentRunFactory(adapter, request(ask)).create(), never AgentRun's constructor, and awaits run.execute().\n    - Reads run.result.output.result[PROPOSALS_KEY], a list of objects with question, reason and options.\n    - Returns one PanelProposal(role=ask.role, technique=ask.technique, topic_id=ask.topic_id, question=..., reason=..., options=...) per item, in order. An empty list gives [].\n    - Raises SEFacilitationAgentFailed (hscaffold.module.setup.interview.facilitation.exception), raised from the cause, never a raw adapter, run or model error. It is raised when:\n      - the run raises SEAgentRunError (hscaffold.engine.orchestrator.run.agent.exception);\n      - the run ends with a status other than AgentStatus.DONE;\n      - the run has no structured result, or no PROPOSALS_KEY list;\n      - an item is not an object or not a valid PanelProposal (SEInvalidModelException).\n\nIt is built on:\n- AiToolAdapter: hscaffold.extension.adapter.ai.tool.\n- AgentRunFactory: hscaffold.engine.orchestrator.run.agent.factory.factory. create() -> AgentRun; AgentRun.execute(); AgentRun.result: Optional[AgentResult] with status: AgentStatus and output: AgentOutput, whose result is Optional[Dict[str, JsonValue]].\n- AgentRequest: hscaffold.model.extension.adapter.ai.run.request.request, with task_id, tier, prompt, tools, worktree and timeout_s.\n- AgentTier and AgentStatus: hscaffold.model.extension.adapter.ai.run.enums.\n- PanelAsk (role, technique, topic_id, record_text), PanelBriefs (roles: Dict[PanelRole, str], techniques: Dict[FacilitationTechnique, str]) and PanelProposal (role, technique, topic_id, question, reason, options, made_by), of hscaffold.model.module.setup.interview.panel.ask.ask, .brief.brief and .proposal.proposal.\n- AppConfigFile: hscaffold.core.config.app.file (K21), with section(*keys: str) -> JsonValue.",
    "done_when": "`uv run pytest --collect-only tests/module/setup/interview/facilitation/agent` fails only on ModuleNotFoundError of the new hscaffold modules, `uv run ruff check tests/module/setup/interview/facilitation/agent` passes, and `uv run pytest tests/convention -n 2` reports no breach in this file.",
    "interface": "Module hscaffold.module.setup.interview.facilitation.agent.headless.headless, with its briefs in the section interview-briefs of src/hscaffold/conf/app.yaml:\n- class HeadlessProposalAgent(ProposalAgent): runs one agent per ask through the AI coding tool adapter's headless mode (REQ-T06-02). ProposalAgent is hscaffold.module.setup.interview.facilitation.agent.agent.ProposalAgent(ABC), with the abstract method async def propose(self, ask: PanelAsk) -> List[PanelProposal].\n  - BRIEFS_SECTION: ClassVar[str] = \"interview-briefs\"\n  - PROPOSALS_KEY: ClassVar[str] = \"proposals\"\n  - TASK_ID: ClassVar[str] = \"interview-{author}\"\n  - TIER: ClassVar[AgentTier] = AgentTier.MID\n  - TIMEOUT_S: ClassVar[int] = 600\n  - PROMPT: ClassVar[str]: the prompt template, with the fields {brief}, {topic_id} and {record_text}. It asks for one JSON object {\"proposals\": [{\"question\": str, \"reason\": str, \"options\": [{\"id\": str, \"label\": str, \"recommended\": bool}]}]}, with 2 to 4 options and the recommended one first, and it says that the agent proposes and never answers for the person.\n  - def __init__(self, adapter: AiToolAdapter, project_root: Path, briefs: Optional[PanelBriefs] = None, logger: Optional[Logger] = None) -> None. Attributes: adapter, project_root, briefs and logger. When briefs is None, it is PanelBriefs.model_validate(AppConfigFile().section(BRIEFS_SECTION)).\n  - def request(self, ask: PanelAsk) -> AgentRequest. The request has:\n    - task_id: TASK_ID.format(author=<ask.role.value, else ask.technique.value>)\n    - tier: TIER\n    - prompt: PROMPT filled with the author's brief (briefs.roles[ask.role] or briefs.techniques[ask.technique]), ask.topic_id and ask.record_text\n    - tools: [] (the agent may not read, edit, write or run anything)\n    - worktree: str(project_root)\n    - timeout_s: TIMEOUT_S\n  - async def propose(self, ask: PanelAsk) -> List[PanelProposal]:\n    - Creates the run with AgentRunFactory(adapter, request(ask)).create(), never AgentRun's constructor, and awaits run.execute().\n    - Reads run.result.output.result[PROPOSALS_KEY], a list of objects with question, reason and options.\n    - Returns one PanelProposal(role=ask.role, technique=ask.technique, topic_id=ask.topic_id, question=..., reason=..., options=...) per item, in order. An empty list gives [].\n    - Raises SEFacilitationAgentFailed (hscaffold.module.setup.interview.facilitation.exception), raised from the cause, never a raw adapter, run or model error. It is raised when:\n      - the run raises SEAgentRunError (hscaffold.engine.orchestrator.run.agent.exception);\n      - the run ends with a status other than AgentStatus.DONE;\n      - the run has no structured result, or no PROPOSALS_KEY list;\n      - an item is not an object or not a valid PanelProposal (SEInvalidModelException).\n\nIt is built on:\n- AiToolAdapter: hscaffold.extension.adapter.ai.tool.\n- AgentRunFactory: hscaffold.engine.orchestrator.run.agent.factory.factory. create() -> AgentRun; AgentRun.execute(); AgentRun.result: Optional[AgentResult] with status: AgentStatus and output: AgentOutput, whose result is Optional[Dict[str, JsonValue]].\n- AgentRequest: hscaffold.model.extension.adapter.ai.run.request.request, with task_id, tier, prompt, tools, worktree and timeout_s.\n- AgentTier and AgentStatus: hscaffold.model.extension.adapter.ai.run.enums.\n- PanelAsk (role, technique, topic_id, record_text), PanelBriefs (roles: Dict[PanelRole, str], techniques: Dict[FacilitationTechnique, str]) and PanelProposal (role, technique, topic_id, question, reason, options, made_by), of hscaffold.model.module.setup.interview.panel.ask.ask, .brief.brief and .proposal.proposal.\n- AppConfigFile: hscaffold.core.config.app.file (K21), with section(*keys: str) -> JsonValue.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of ProposalChoice: one proposal at a time, only a chosen one enters the record",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/setup/interview/facilitation/choice/test_choice.py",
      "tests/module/setup/interview/facilitation/choice/conftest.py"
    ],
    "brief": "Write the tests, before the code, of the screen that shows the proposals one at a time and records only what the person chooses. Use exactly the interface of this task (the implementer K12 gets the same text).\n\nSpecifications: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md (BR-F11-03), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md (BR-F11-04), docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md (E-F11-04: given-by is the person, never the agent), docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08: steps 4 and 5, alternative flow 3, error flow 3).\n\nWhat to write: tests/module/setup/interview/facilitation/choice/test_choice.py, with one TestProposalChoice class, and fixtures in conftest.py beside it.\n- Build the record with AnswerRecorder().begin(...) and InterviewTopic of hscaffold.model.module.setup.interview.record.topic.topic (see tests/module/setup/interview/answer/test_recorder.py).\n- Drive the console with tests.module.lifecycle.tty.TtyProbe, as tests/module/setup/interview/mode/revisit/helpers.py does: TerminalConsole(probe=...) with the person's replies on its input.\n- Cover acceptance criterion 3 of TICKET.md:\n  - A kept option is answered, given by the person, with the role as its source.\n  - A typed answer (0, then text) is answered by the person.\n  - \"reject\" records nothing.\n  - \"stop\" and the end of input drop the rest.\n  - An unknown reply asks again.\n  - Nothing is ever recorded in state proposed, and the record given is not changed.\n- Also cover question(): the next answer id of the topic, the options in order with proposed_from set to the author, the recommended one first, and SEFacilitationTopicUnknown for a topic the record lacks.\n- Check that the author and the reason are printed.\n\nRules: AGENT.md \"Tests\", no unittest.mock. Change no other file.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.setup.interview.facilitation.choice.choice:\n- class ProposalChoice: shows the proposals one at a time, the recommended option first, and records only what the person chooses, as the person's answer (BR-F11-03, BR-F11-04).\n  - FREE: ClassVar[str] = \"0\"; REJECT: ClassVar[str] = \"reject\"; STOP: ClassVar[str] = \"stop\"\n  - MADE_BY: ClassVar[str] = \"Proposed by {author}: {reason}\"\n  - ACTIONS: ClassVar[str] = 'Type a number to keep that option, 0 to type your own answer, \"reject\" to drop the proposal or \"stop\" to end.'\n  - TYPE_ANSWER: ClassVar[str] = \"Type your answer.\"\n  - def __init__(self, today: date, console: Optional[TerminalConsole] = None, recorder: Optional[AnswerRecorder] = None, screen: Optional[QuestionScreen] = None, logger: Optional[Logger] = None) -> None. Attributes: today; console (TerminalConsole() when None); recorder (AnswerRecorder() when None); screen (QuestionScreen(self.console) when None); logger.\n  - def question(self, record: InterviewRecord, proposal: PanelProposal) -> InterviewQuestion. The question has:\n    - id: f\"{proposal.topic_id}.{n}\", with n one more than the highest n of the topic's answer ids (1 for a topic with none)\n    - topic_id, topic_title and part: from the record's topic\n    - position: the 1-based rank of the topic among the record's topics of the same part; total: their count\n    - text: proposal.question\n    - options: the proposal's options in their order, each a copy with proposed_from=proposal.made_by\n    - harness_key: None\n    It raises SEFacilitationTopicUnknown when the record has no topic proposal.topic_id.\n  - def choose(self, record: InterviewRecord, proposals: Sequence[PanelProposal], person: str) -> InterviewRecord. For each proposal in order, one at a time, it builds question(current record, proposal), calls screen.display(question) and console.write(MADE_BY.format(author=proposal.made_by, reason=proposal.reason)), then reads console.read(ACTIONS):\n    - An option number, \"1\" to str(len(options)): recorder.choose(record, question, option.id, person, today), so the answer is answered, given by person, with the author as its source.\n    - FREE: reads console.read(TYPE_ANSWER). A non-empty text gives recorder.type_answer(record, question, text, person, today). An empty text or None drops the proposal.\n    - REJECT: drops the proposal and records nothing.\n    - STOP, or None (end of input): stops. This proposal and the ones not shown yet are dropped.\n    - Any other reply: ACTIONS is asked again for the same proposal.\n    Replies are compared stripped and case-folded. It returns the new record, which holds only the options kept and the answers typed, each answered and given by person. No proposal is ever recorded unchosen or in state proposed. It raises SEFacilitationTopicUnknown.\n\nIt is built on:\n- PanelProposal: hscaffold.model.module.setup.interview.panel.proposal.proposal, with role, technique, topic_id, question, reason, options: List[QuestionOption] and the property made_by -> str.\n- InterviewRecord: hscaffold.model.module.setup.interview.record.record, with topics and topic(topic_id) -> Optional[InterviewTopic].\n- InterviewQuestion: hscaffold.model.module.setup.interview.question.question.\n- QuestionOption: hscaffold.model.module.setup.interview.question.option.option.\n- AnswerRecorder: hscaffold.module.setup.interview.answer.recorder, with choose and type_answer.\n- QuestionScreen: hscaffold.module.setup.interview.question.screen, with display(question).\n- TerminalConsole: hscaffold.core.terminal.output.console.console, with write(text) and read(question) -> Optional[str].\n- SEFacilitationTopicUnknown: hscaffold.module.setup.interview.facilitation.exception.",
    "done_when": "`uv run pytest --collect-only tests/module/setup/interview/facilitation/choice` fails only on ModuleNotFoundError of the new hscaffold modules, `uv run ruff check tests/module/setup/interview/facilitation/choice` passes, and `uv run pytest tests/convention -n 2` reports no breach in these files.",
    "interface": "Module hscaffold.module.setup.interview.facilitation.choice.choice:\n- class ProposalChoice: shows the proposals one at a time, the recommended option first, and records only what the person chooses, as the person's answer (BR-F11-03, BR-F11-04).\n  - FREE: ClassVar[str] = \"0\"; REJECT: ClassVar[str] = \"reject\"; STOP: ClassVar[str] = \"stop\"\n  - MADE_BY: ClassVar[str] = \"Proposed by {author}: {reason}\"\n  - ACTIONS: ClassVar[str] = 'Type a number to keep that option, 0 to type your own answer, \"reject\" to drop the proposal or \"stop\" to end.'\n  - TYPE_ANSWER: ClassVar[str] = \"Type your answer.\"\n  - def __init__(self, today: date, console: Optional[TerminalConsole] = None, recorder: Optional[AnswerRecorder] = None, screen: Optional[QuestionScreen] = None, logger: Optional[Logger] = None) -> None. Attributes: today; console (TerminalConsole() when None); recorder (AnswerRecorder() when None); screen (QuestionScreen(self.console) when None); logger.\n  - def question(self, record: InterviewRecord, proposal: PanelProposal) -> InterviewQuestion. The question has:\n    - id: f\"{proposal.topic_id}.{n}\", with n one more than the highest n of the topic's answer ids (1 for a topic with none)\n    - topic_id, topic_title and part: from the record's topic\n    - position: the 1-based rank of the topic among the record's topics of the same part; total: their count\n    - text: proposal.question\n    - options: the proposal's options in their order, each a copy with proposed_from=proposal.made_by\n    - harness_key: None\n    It raises SEFacilitationTopicUnknown when the record has no topic proposal.topic_id.\n  - def choose(self, record: InterviewRecord, proposals: Sequence[PanelProposal], person: str) -> InterviewRecord. For each proposal in order, one at a time, it builds question(current record, proposal), calls screen.display(question) and console.write(MADE_BY.format(author=proposal.made_by, reason=proposal.reason)), then reads console.read(ACTIONS):\n    - An option number, \"1\" to str(len(options)): recorder.choose(record, question, option.id, person, today), so the answer is answered, given by person, with the author as its source.\n    - FREE: reads console.read(TYPE_ANSWER). A non-empty text gives recorder.type_answer(record, question, text, person, today). An empty text or None drops the proposal.\n    - REJECT: drops the proposal and records nothing.\n    - STOP, or None (end of input): stops. This proposal and the ones not shown yet are dropped.\n    - Any other reply: ACTIONS is asked again for the same proposal.\n    Replies are compared stripped and case-folded. It returns the new record, which holds only the options kept and the answers typed, each answered and given by person. No proposal is ever recorded unchosen or in state proposed. It raises SEFacilitationTopicUnknown.\n\nIt is built on:\n- PanelProposal: hscaffold.model.module.setup.interview.panel.proposal.proposal, with role, technique, topic_id, question, reason, options: List[QuestionOption] and the property made_by -> str.\n- InterviewRecord: hscaffold.model.module.setup.interview.record.record, with topics and topic(topic_id) -> Optional[InterviewTopic].\n- InterviewQuestion: hscaffold.model.module.setup.interview.question.question.\n- QuestionOption: hscaffold.model.module.setup.interview.question.option.option.\n- AnswerRecorder: hscaffold.module.setup.interview.answer.recorder, with choose and type_answer.\n- QuestionScreen: hscaffold.module.setup.interview.question.screen, with display(question).\n- TerminalConsole: hscaffold.core.terminal.output.console.console, with write(text) and read(question) -> Optional[str].\n- SEFacilitationTopicUnknown: hscaffold.module.setup.interview.facilitation.exception.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of ObjectiveBandAsk: three bands asked, one value kept, never refused",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/setup/interview/facilitation/band/test_band.py",
      "tests/module/setup/interview/facilitation/band/conftest.py"
    ],
    "brief": "Write the tests, before the code, of the asking of the three bands of an objective. Use exactly the interface of this task (the implementer K13 gets the same text).\n\nSpecifications: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-08-objectives-are-stated-in-three-bands.md (BR-F11-08, and its examples table), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47: ask, never refuse), docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md (E-F11-04: open answers with their reason), docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08 step 7).\n\nWhat to write: tests/module/setup/interview/facilitation/band/test_band.py, with one TestObjectiveBandAsk class, and fixtures in conftest.py beside it.\n- Build the record with AnswerRecorder().begin(...) (see tests/module/setup/interview/answer/test_recorder.py).\n- Drive the console with tests.module.lifecycle.tty.TtyProbe (see tests/module/setup/interview/mode/revisit/helpers.py).\n- Cover acceptance criterion 4 of TICKET.md:\n  - missing() lists the bands without a value, and lists none for an unscaled objective.\n  - An objective with one value keeps it, and only the other two bands are asked.\n  - Typed values fill the bands. An empty reply leaves a band open. The end of input leaves the rest open.\n  - Nothing is refused.\n  - record() writes one answered answer with the kept bands, given by the person, and one open answer per band left open, with its question as the reason and the next ids of the topic.\n  - An objective with all three bands gives no open answer.\n\nRules: AGENT.md \"Tests\", no unittest.mock. Change no other file.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.setup.interview.facilitation.band.band:\n- class ObjectiveBandAsk: asks each objective for its three bands, Passable, Good and Excellent. It keeps a value given and never refuses (BR-F11-08, D47).\n  - BAND_QUESTION: ClassVar[str] = \"Which value is {band} for {name}? Press Enter to leave it open.\"\n  - OPEN_REASON: ClassVar[str] = \"Which value is {band} for {name}?\"\n  - KEPT: ClassVar[str] = \"{band}: {value}.\"\n  - {band} is always band.value.capitalize() (\"Passable\", \"Good\", \"Excellent\"), and {name} is the objective's name.\n  - def __init__(self, today: date, console: Optional[TerminalConsole] = None, recorder: Optional[AnswerRecorder] = None, logger: Optional[Logger] = None) -> None. Attributes: today; console (TerminalConsole() when None); recorder (AnswerRecorder() when None); logger.\n  - def missing(self, objective: InterviewObjective) -> List[ObjectiveBand]: the bands with no value, in ObjectiveBand order. [] for an objective with scaled False.\n  - def ask(self, objective: InterviewObjective) -> InterviewObjective:\n    - Keeps every value given.\n    - For each missing band, in order, reads console.read(BAND_QUESTION.format(band=..., name=objective.name)).\n    - A non-empty reply fills the band. An empty reply leaves it open. None (end of input) leaves it and every later band open, and asks no more.\n    - Returns a new objective, and never raises for an objective with one value.\n  - def record(self, record: InterviewRecord, question: InterviewQuestion, objective: InterviewObjective, person: str) -> InterviewRecord:\n    - Records recorder.type_answer(record, question, text, person, today). The text is KEPT.format(band=..., value=...) for each band with a value, in band order, joined by one space.\n    - Then, for each band of missing(objective), records recorder.leave_open(record, open_question, OPEN_REASON.format(band=..., name=objective.name), person, today). open_question is question.model_copy(update={\"id\": f\"{question.topic_id}.{n}\", \"text\": OPEN_REASON.format(...), \"options\": [], \"harness_key\": None}), with n one more than the highest n of the topic's answer ids in the current record.\n    - Returns the new record.\n    - Raises SEInterviewTopicUnknown (hscaffold.module.setup.interview.exception, from AnswerRecorder) when the record has no topic question.topic_id.\n\nIt is built on:\n- ObjectiveBand: hscaffold.model.module.setup.interview.objective.enums, with PASSABLE, GOOD and EXCELLENT in that order.\n- InterviewObjective: hscaffold.model.module.setup.interview.objective.objective, with name, passable, good and excellent (Optional[str]), scaled (bool, default True) and value(band) -> Optional[str]. At least one band has a value.\n- InterviewRecord: hscaffold.model.module.setup.interview.record.record.\n- InterviewQuestion: hscaffold.model.module.setup.interview.question.question.\n- AnswerRecorder: hscaffold.module.setup.interview.answer.recorder, with type_answer and leave_open.\n- TerminalConsole: hscaffold.core.terminal.output.console.console, with read(question) -> Optional[str].",
    "done_when": "`uv run pytest --collect-only tests/module/setup/interview/facilitation/band` fails only on ModuleNotFoundError of the new hscaffold modules, `uv run ruff check tests/module/setup/interview/facilitation/band` passes, and `uv run pytest tests/convention -n 2` reports no breach in these files.",
    "interface": "Module hscaffold.module.setup.interview.facilitation.band.band:\n- class ObjectiveBandAsk: asks each objective for its three bands, Passable, Good and Excellent. It keeps a value given and never refuses (BR-F11-08, D47).\n  - BAND_QUESTION: ClassVar[str] = \"Which value is {band} for {name}? Press Enter to leave it open.\"\n  - OPEN_REASON: ClassVar[str] = \"Which value is {band} for {name}?\"\n  - KEPT: ClassVar[str] = \"{band}: {value}.\"\n  - {band} is always band.value.capitalize() (\"Passable\", \"Good\", \"Excellent\"), and {name} is the objective's name.\n  - def __init__(self, today: date, console: Optional[TerminalConsole] = None, recorder: Optional[AnswerRecorder] = None, logger: Optional[Logger] = None) -> None. Attributes: today; console (TerminalConsole() when None); recorder (AnswerRecorder() when None); logger.\n  - def missing(self, objective: InterviewObjective) -> List[ObjectiveBand]: the bands with no value, in ObjectiveBand order. [] for an objective with scaled False.\n  - def ask(self, objective: InterviewObjective) -> InterviewObjective:\n    - Keeps every value given.\n    - For each missing band, in order, reads console.read(BAND_QUESTION.format(band=..., name=objective.name)).\n    - A non-empty reply fills the band. An empty reply leaves it open. None (end of input) leaves it and every later band open, and asks no more.\n    - Returns a new objective, and never raises for an objective with one value.\n  - def record(self, record: InterviewRecord, question: InterviewQuestion, objective: InterviewObjective, person: str) -> InterviewRecord:\n    - Records recorder.type_answer(record, question, text, person, today). The text is KEPT.format(band=..., value=...) for each band with a value, in band order, joined by one space.\n    - Then, for each band of missing(objective), records recorder.leave_open(record, open_question, OPEN_REASON.format(band=..., name=objective.name), person, today). open_question is question.model_copy(update={\"id\": f\"{question.topic_id}.{n}\", \"text\": OPEN_REASON.format(...), \"options\": [], \"harness_key\": None}), with n one more than the highest n of the topic's answer ids in the current record.\n    - Returns the new record.\n    - Raises SEInterviewTopicUnknown (hscaffold.module.setup.interview.exception, from AnswerRecorder) when the record has no topic question.topic_id.\n\nIt is built on:\n- ObjectiveBand: hscaffold.model.module.setup.interview.objective.enums, with PASSABLE, GOOD and EXCELLENT in that order.\n- InterviewObjective: hscaffold.model.module.setup.interview.objective.objective, with name, passable, good and excellent (Optional[str]), scaled (bool, default True) and value(band) -> Optional[str]. At least one band has a value.\n- InterviewRecord: hscaffold.model.module.setup.interview.record.record.\n- InterviewQuestion: hscaffold.model.module.setup.interview.question.question.\n- AnswerRecorder: hscaffold.module.setup.interview.answer.recorder, with type_answer and leave_open.\n- TerminalConsole: hscaffold.core.terminal.output.console.console, with read(question) -> Optional[str].",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of InterviewFacilitation: off by default, panel, techniques with stop, failure leaves everything unchanged",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/setup/interview/facilitation/test_facilitation.py"
    ],
    "brief": "Write the tests, before the code, of the entry of the facilitation. Use exactly the interface of this task (the implementer K15 gets the same text).\n\nSpecifications: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08: the main flow, alternative flows 1 and 3, error flows 1 and 2, and the acceptance criteria), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md (BR-F11-03), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47).\n\nWhat to write: tests/module/setup/interview/facilitation/test_facilitation.py, with one TestInterviewFacilitation class.\n- Use the stand-in agent tests.module.setup.interview.facilitation.stand_in_agent.StandInProposalAgent. Task K03 writes it in the same wave, so it may not exist yet when you start: import it by that path and do not write or change it. Its contract is fixed: StandInProposalAgent(ProposalAgent), constructor (proposals: Optional[Dict[str, List[PanelProposal]]] = None, failures: Optional[Dict[str, SEFacilitationAgentFailed]] = None), keyed by author value (a role or technique value); it keeps every ask in .asks: List[PanelAsk]; propose(ask) returns the author's proposals, or [], and raises the failure given for that author.\n- Use a real ProposalChoice, driven through TerminalConsole(probe=tests.module.lifecycle.tty.TtyProbe(...)) (see tests/module/setup/interview/mode/revisit/helpers.py).\n- Build records with AnswerRecorder().begin(...).\n- Cover the acceptance criteria of TICKET.md:\n  1. Facilitation off, or no agent: offered() is False, facilitate and run_technique return the record unchanged (equal), and the stand-in got no ask.\n  2 and 3. Facilitation on: every role is asked, the person keeps one proposal and rejects the others, and only the kept one is in the record, answered by the person with the role as its source.\n  5. A technique, for each FacilitationTechnique (parametrize): the person keeps the first proposal then types \"stop\", so the first stays and the rest is dropped.\n  6. A failing agent: FAILED is printed with the cause, the record is returned unchanged, and a file written in tmp_path before the call (an INTERVIEW.md written with InterviewRecordFile) is byte-for-byte unchanged.\n- Also: an unknown topic raises SEFacilitationTopicUnknown before any ask.\n\nRules: AGENT.md \"Tests\", no unittest.mock, a coroutine called through asyncio.run in a plain test, never an async test (convention rule async-test). Change no other file.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.setup.interview.facilitation.facilitation:\n- class InterviewFacilitation: the opt-in facilitation of one topic of the interview (UC-F11-08). It is off by default, and then the interview is today's.\n  - OFFER: ClassVar[str] = \"Facilitate this topic\"\n  - FAILED: ClassVar[str] = \"The facilitation could not run: {cause} The interview goes on without it.\"\n  - def __init__(self, enabled: bool, choice: ProposalChoice, agent: Optional[ProposalAgent] = None, console: Optional[TerminalConsole] = None, record_file: Optional[InterviewRecordFile] = None, logger: Optional[Logger] = None) -> None. Attributes: enabled; choice; agent; console (TerminalConsole() when None); record_file (InterviewRecordFile() when None); logger.\n  - def offered(self) -> bool: True only when enabled is True and an agent is set. With no AI coding tool set up, facilitation is not offered.\n  - async def facilitate(self, record: InterviewRecord, topic_id: str, person: str, roles: Optional[Sequence[PanelRole]] = None) -> InterviewRecord:\n    - When not offered(), returns the record given, unchanged, and asks no agent.\n    - Else raises SEFacilitationTopicUnknown when record.topic(topic_id) is None, before any agent is asked.\n    - Then proposals = await InterviewPanel(agent).read(record_file.to_text(record), topic_id, roles), and it returns choice.choose(record, proposals, person).\n    - On SEFacilitationAgentFailed, it writes console.write(FAILED.format(cause=error.cause)), logs a WARNING and returns the record given, unchanged.\n  - async def run_technique(self, record: InterviewRecord, topic_id: str, technique: FacilitationTechnique, person: str) -> InterviewRecord: the same, with one await agent.propose(PanelAsk(technique=technique, topic_id=topic_id, record_text=record_file.to_text(record))) instead of the panel. The person's \"stop\" keeps what was kept and drops the rest (ProposalChoice).\n  - It never writes a file. The caller writes the record it returns, so a failure changes no file.\n\nIt is built on:\n- InterviewPanel: hscaffold.module.setup.interview.facilitation.panel.panel. InterviewPanel(agent).read(record_text, topic_id, roles) -> List[PanelProposal], and it raises SEFacilitationAgentFailed.\n- ProposalAgent: hscaffold.module.setup.interview.facilitation.agent.agent, with async propose(ask: PanelAsk) -> List[PanelProposal].\n- ProposalChoice: hscaffold.module.setup.interview.facilitation.choice.choice. Constructor (today: date, console: Optional[TerminalConsole] = None, ...), and choose(record, proposals, person) -> InterviewRecord. The replies are an option number \"1\"..\"n\" to keep, \"0\" then a text to type, \"reject\" and \"stop\".\n- SEFacilitationAgentFailed and SEFacilitationTopicUnknown: hscaffold.module.setup.interview.facilitation.exception.\n- PanelAsk, PanelRole and FacilitationTechnique: hscaffold.model.module.setup.interview.panel.ask.ask and hscaffold.model.module.setup.interview.panel.enums.\n- InterviewRecordFile: hscaffold.module.setup.interview.record.record, with to_text(record) -> str.\n- InterviewRecord: hscaffold.model.module.setup.interview.record.record.\n- TerminalConsole: hscaffold.core.terminal.output.console.console.",
    "done_when": "`uv run pytest --collect-only tests/module/setup/interview/facilitation/test_facilitation.py` fails only on ModuleNotFoundError of the new hscaffold modules or of tests.module.setup.interview.facilitation.stand_in_agent (written by K03 in the same wave), `uv run ruff check tests/module/setup/interview/facilitation/test_facilitation.py` passes, and `uv run pytest tests/convention -n 2` reports no breach in this file.",
    "interface": "Module hscaffold.module.setup.interview.facilitation.facilitation:\n- class InterviewFacilitation: the opt-in facilitation of one topic of the interview (UC-F11-08). It is off by default, and then the interview is today's.\n  - OFFER: ClassVar[str] = \"Facilitate this topic\"\n  - FAILED: ClassVar[str] = \"The facilitation could not run: {cause} The interview goes on without it.\"\n  - def __init__(self, enabled: bool, choice: ProposalChoice, agent: Optional[ProposalAgent] = None, console: Optional[TerminalConsole] = None, record_file: Optional[InterviewRecordFile] = None, logger: Optional[Logger] = None) -> None. Attributes: enabled; choice; agent; console (TerminalConsole() when None); record_file (InterviewRecordFile() when None); logger.\n  - def offered(self) -> bool: True only when enabled is True and an agent is set. With no AI coding tool set up, facilitation is not offered.\n  - async def facilitate(self, record: InterviewRecord, topic_id: str, person: str, roles: Optional[Sequence[PanelRole]] = None) -> InterviewRecord:\n    - When not offered(), returns the record given, unchanged, and asks no agent.\n    - Else raises SEFacilitationTopicUnknown when record.topic(topic_id) is None, before any agent is asked.\n    - Then proposals = await InterviewPanel(agent).read(record_file.to_text(record), topic_id, roles), and it returns choice.choose(record, proposals, person).\n    - On SEFacilitationAgentFailed, it writes console.write(FAILED.format(cause=error.cause)), logs a WARNING and returns the record given, unchanged.\n  - async def run_technique(self, record: InterviewRecord, topic_id: str, technique: FacilitationTechnique, person: str) -> InterviewRecord: the same, with one await agent.propose(PanelAsk(technique=technique, topic_id=topic_id, record_text=record_file.to_text(record))) instead of the panel. The person's \"stop\" keeps what was kept and drops the rest (ProposalChoice).\n  - It never writes a file. The caller writes the record it returns, so a failure changes no file.\n\nIt is built on:\n- InterviewPanel: hscaffold.module.setup.interview.facilitation.panel.panel. InterviewPanel(agent).read(record_text, topic_id, roles) -> List[PanelProposal], and it raises SEFacilitationAgentFailed.\n- ProposalAgent: hscaffold.module.setup.interview.facilitation.agent.agent, with async propose(ask: PanelAsk) -> List[PanelProposal].\n- ProposalChoice: hscaffold.module.setup.interview.facilitation.choice.choice. Constructor (today: date, console: Optional[TerminalConsole] = None, ...), and choose(record, proposals, person) -> InterviewRecord. The replies are an option number \"1\"..\"n\" to keep, \"0\" then a text to type, \"reject\" and \"stop\".\n- SEFacilitationAgentFailed and SEFacilitationTopicUnknown: hscaffold.module.setup.interview.facilitation.exception.\n- PanelAsk, PanelRole and FacilitationTechnique: hscaffold.model.module.setup.interview.panel.ask.ask and hscaffold.model.module.setup.interview.panel.enums.\n- InterviewRecordFile: hscaffold.module.setup.interview.record.record, with to_text(record) -> str.\n- InterviewRecord: hscaffold.model.module.setup.interview.record.record.\n- TerminalConsole: hscaffold.core.terminal.output.console.console.",
    "wave": 1
  },
  {
    "id": "K18",
    "title": "Tests of AppConfigFile, of the merged conf/app.yaml and of the templates' place",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/core/config/app/test_file.py",
      "tests/core/config/app/test_template_folder.py",
      "tests/core/config/app/test_section.py",
      "tests/core/config/app/exception/test_app_config_errors.py"
    ],
    "brief": "Write the tests, before the code, of the one configuration file of the engine.\n\nSource: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).\n\nWhat to write:\n- tests/core/config/app/test_file.py: TestAppConfigFile. The shipped file is found without a path; section() gives the value under nested keys; a missing key raises SEAppConfigSectionMissing naming the keys, and find() gives None; a missing file and a file that is not YAML raise SEAppConfigUnreadable; the file is read once per instance (a second section() works after the file is removed); a path given to the constructor is used (tmp_path).\n- tests/core/config/app/test_template_folder.py: TestTemplateFolder. owner_of and templates_of for the modules of PythonPack and ClaudeCodeAdapter (inspect.getfile), and for a module in tmp_path, which gives an empty owner and the folder 'templates' beside it.\n- tests/core/config/app/test_section.py: TestSection, parametrised over every section of the list: each is present and is not empty.\n- tests/core/config/app/exception/test_app_config_errors.py: TestAppConfigErrors: both errors subclass SEAppConfigError, which subclasses hscaffold.core.exception.SEError, with EXIT_CODE ExitCode.FAILURE, and the package's __all__ is sorted.\n\nSections of app.yaml, each equal to the parsed document of the file it replaces, keys kebab-case (D38), paths below src/hscaffold/:\n- comment-styles: OverrideFolder.GENERAL_STYLES of engine/managed/override/override.py, file ending to comment style value\n- scan-patterns: engine/managed/generation/scan/scan-patterns.yaml\n- model-catalog: {anthropic, cursor, google, openai}: extension/catalog/data/<provider>.yaml\n- vendor-words: extension/registry/source/manifest/vendor.yaml\n- interview-catalog: {functional, technical}: module/setup/interview/catalog/<part>.yaml\n- interview-coverage: {<project>}: module/setup/interview/catalog/coverage/<project>.yaml\n- proposal-markers: module/setup/interview/question/proposal/proposal-markers.yaml\n- spec-kinds: module/spec/page/kind/kinds.yaml\n- spec-tree-kinds: module/spec/tree/kinds.yaml\n- spec-templates: module/spec/page/template/templates.yaml\n- pack: {python, typescript}, each {hook-set: hook/hook-set.yaml, interview: interview.yaml, rules: rule/rules.yaml} of extension/pack/<pack>/\n- adapter: {ai: {antigravity, cursor, gemini}}, each {templates: templates/templates.yaml} of extension/adapter/ai/<adapter>/\nK14 adds interview-briefs later. The two GitHub issue forms (bug-report.yml, feature-request.yml) are files copied into projects, not configuration: they are templates (K26). Any other YAML file found under src/hscaffold/ when the task starts gets its own section the same way, and is listed in the hand-off.\n\nInterface:\nModule hscaffold.core.config.app.file (src/hscaffold/core/config/app/file.py):\n- class AppConfigFile: the one configuration file shipped with the engine, and the place of its templates. Constructor (path: Optional[Path] = None, logger: Optional[Logger] = None); path defaults to Path(hscaffold.__file__).resolve().parent / 'conf' / 'app.yaml'. ClassVars: FOLDER = 'conf', FILE_NAME = 'app.yaml', TEMPLATES_FOLDER = 'templates', EXTENSION_FOLDER = 'extension'.\n- def section(self, *keys: str) -> JsonValue: the value under the keys, in order, as section('pack', 'python', 'rules'). The file is read and parsed once per instance, with yaml.safe_load and encoding utf-8. Raises SEAppConfigUnreadable (missing, unreadable or not YAML) and SEAppConfigSectionMissing (a key not found, naming the keys).\n- def find(self, *keys: str) -> Optional[JsonValue]: the same, or None when a key is not found.\n- def templates(self, *owner: str) -> Path: the folder conf/templates/<owner...>, beside the file read.\n- def owner_of(self, module: Path) -> Tuple[str, ...]: the folder names below hscaffold/extension/ of a module of a shipped pack or adapter: ('pack', 'python') for extension/pack/python/python.py, ('adapter', 'ai', 'claude') for extension/adapter/ai/claude/claude.py. An empty tuple for a module outside the engine (a pack or adapter of a third party, or of a test).\n- def templates_of(self, module: Path) -> Path: templates(*owner_of(module)) for a shipped pack or adapter, else the folder 'templates' beside the module, as today, so that a pack or adapter of a third party (T3.27) keeps its own folder.\n- SEAppConfigError(SEError), with SEAppConfigUnreadable and SEAppConfigSectionMissing, in src/hscaffold/core/config/app/exception/app_config_errors.py, re-exported by exception/__init__.py in a sorted __all__, EXIT_CODE ExitCode.FAILURE.\nsrc/hscaffold/conf/ is data, not a Python package: it holds app.yaml, logger.yaml, README.md, templates/ and no Python file (the layer rule, D54).\n\nInterface (the tests and the code meet on it): Module hscaffold.core.config.app.file (src/hscaffold/core/config/app/file.py):\n- class AppConfigFile: the one configuration file shipped with the engine, and the place of its templates. Constructor (path: Optional[Path] = None, logger: Optional[Logger] = None); path defaults to Path(hscaffold.__file__).resolve().parent / 'conf' / 'app.yaml'. ClassVars: FOLDER = 'conf', FILE_NAME = 'app.yaml', TEMPLATES_FOLDER = 'templates', EXTENSION_FOLDER = 'extension'.\n- def section(self, *keys: str) -> JsonValue: the value under the keys, in order, as section('pack', 'python', 'rules'). The file is read and parsed once per instance, with yaml.safe_load and encoding utf-8. Raises SEAppConfigUnreadable (missing, unreadable or not YAML) and SEAppConfigSectionMissing (a key not found, naming the keys).\n- def find(self, *keys: str) -> Optional[JsonValue]: the same, or None when a key is not found.\n- def templates(self, *owner: str) -> Path: the folder conf/templates/<owner...>, beside the file read.\n- def owner_of(self, module: Path) -> Tuple[str, ...]: the folder names below hscaffold/extension/ of a module of a shipped pack or adapter: ('pack', 'python') for extension/pack/python/python.py, ('adapter', 'ai', 'claude') for extension/adapter/ai/claude/claude.py. An empty tuple for a module outside the engine (a pack or adapter of a third party, or of a test).\n- def templates_of(self, module: Path) -> Path: templates(*owner_of(module)) for a shipped pack or adapter, else the folder 'templates' beside the module, as today, so that a pack or adapter of a third party (T3.27) keeps its own folder.\n- SEAppConfigError(SEError), with SEAppConfigUnreadable and SEAppConfigSectionMissing, in src/hscaffold/core/config/app/exception/app_config_errors.py, re-exported by exception/__init__.py in a sorted __all__, EXIT_CODE ExitCode.FAILURE.\nsrc/hscaffold/conf/ is data, not a Python package: it holds app.yaml, logger.yaml, README.md, templates/ and no Python file (the layer rule, D54).\n\nSections of app.yaml, each equal to the parsed document of the file it replaces, keys kebab-case (D38), paths below src/hscaffold/:\n- comment-styles: OverrideFolder.GENERAL_STYLES of engine/managed/override/override.py, file ending to comment style value\n- scan-patterns: engine/managed/generation/scan/scan-patterns.yaml\n- model-catalog: {anthropic, cursor, google, openai}: extension/catalog/data/<provider>.yaml\n- vendor-words: extension/registry/source/manifest/vendor.yaml\n- interview-catalog: {functional, technical}: module/setup/interview/catalog/<part>.yaml\n- interview-coverage: {<project>}: module/setup/interview/catalog/coverage/<project>.yaml\n- proposal-markers: module/setup/interview/question/proposal/proposal-markers.yaml\n- spec-kinds: module/spec/page/kind/kinds.yaml\n- spec-tree-kinds: module/spec/tree/kinds.yaml\n- spec-templates: module/spec/page/template/templates.yaml\n- pack: {python, typescript}, each {hook-set: hook/hook-set.yaml, interview: interview.yaml, rules: rule/rules.yaml} of extension/pack/<pack>/\n- adapter: {ai: {antigravity, cursor, gemini}}, each {templates: templates/templates.yaml} of extension/adapter/ai/<adapter>/\nK14 adds interview-briefs later. The two GitHub issue forms (bug-report.yml, feature-request.yml) are files copied into projects, not configuration: they are templates (K26). Any other YAML file found under src/hscaffold/ when the task starts gets its own section the same way, and is listed in the hand-off.",
    "done_when": "`uv run pytest tests/core/config/app -n 2 --collect-only` fails only on ModuleNotFoundError of hscaffold.core.config.app modules, and `uv run ruff check tests/core/config/app` prints no error.",
    "interface": "Module hscaffold.core.config.app.file (src/hscaffold/core/config/app/file.py):\n- class AppConfigFile: the one configuration file shipped with the engine, and the place of its templates. Constructor (path: Optional[Path] = None, logger: Optional[Logger] = None); path defaults to Path(hscaffold.__file__).resolve().parent / 'conf' / 'app.yaml'. ClassVars: FOLDER = 'conf', FILE_NAME = 'app.yaml', TEMPLATES_FOLDER = 'templates', EXTENSION_FOLDER = 'extension'.\n- def section(self, *keys: str) -> JsonValue: the value under the keys, in order, as section('pack', 'python', 'rules'). The file is read and parsed once per instance, with yaml.safe_load and encoding utf-8. Raises SEAppConfigUnreadable (missing, unreadable or not YAML) and SEAppConfigSectionMissing (a key not found, naming the keys).\n- def find(self, *keys: str) -> Optional[JsonValue]: the same, or None when a key is not found.\n- def templates(self, *owner: str) -> Path: the folder conf/templates/<owner...>, beside the file read.\n- def owner_of(self, module: Path) -> Tuple[str, ...]: the folder names below hscaffold/extension/ of a module of a shipped pack or adapter: ('pack', 'python') for extension/pack/python/python.py, ('adapter', 'ai', 'claude') for extension/adapter/ai/claude/claude.py. An empty tuple for a module outside the engine (a pack or adapter of a third party, or of a test).\n- def templates_of(self, module: Path) -> Path: templates(*owner_of(module)) for a shipped pack or adapter, else the folder 'templates' beside the module, as today, so that a pack or adapter of a third party (T3.27) keeps its own folder.\n- SEAppConfigError(SEError), with SEAppConfigUnreadable and SEAppConfigSectionMissing, in src/hscaffold/core/config/app/exception/app_config_errors.py, re-exported by exception/__init__.py in a sorted __all__, EXIT_CODE ExitCode.FAILURE.\nsrc/hscaffold/conf/ is data, not a Python package: it holds app.yaml, logger.yaml, README.md, templates/ and no Python file (the layer rule, D54).\n\nSections of app.yaml, each equal to the parsed document of the file it replaces, keys kebab-case (D38), paths below src/hscaffold/:\n- comment-styles: OverrideFolder.GENERAL_STYLES of engine/managed/override/override.py, file ending to comment style value\n- scan-patterns: engine/managed/generation/scan/scan-patterns.yaml\n- model-catalog: {anthropic, cursor, google, openai}: extension/catalog/data/<provider>.yaml\n- vendor-words: extension/registry/source/manifest/vendor.yaml\n- interview-catalog: {functional, technical}: module/setup/interview/catalog/<part>.yaml\n- interview-coverage: {<project>}: module/setup/interview/catalog/coverage/<project>.yaml\n- proposal-markers: module/setup/interview/question/proposal/proposal-markers.yaml\n- spec-kinds: module/spec/page/kind/kinds.yaml\n- spec-tree-kinds: module/spec/tree/kinds.yaml\n- spec-templates: module/spec/page/template/templates.yaml\n- pack: {python, typescript}, each {hook-set: hook/hook-set.yaml, interview: interview.yaml, rules: rule/rules.yaml} of extension/pack/<pack>/\n- adapter: {ai: {antigravity, cursor, gemini}}, each {templates: templates/templates.yaml} of extension/adapter/ai/<adapter>/\nK14 adds interview-briefs later. The two GitHub issue forms (bug-report.yml, feature-request.yml) are files copied into projects, not configuration: they are templates (K26). Any other YAML file found under src/hscaffold/ when the task starts gets its own section the same way, and is listed in the hand-off.",
    "wave": 1
  },
  {
    "id": "K20",
    "title": "Tests of the logging set from conf/logger.yaml",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/core/terminal/log/test_setup.py",
      "tests/conftest.py"
    ],
    "brief": "Rewrite the tests of LogSetup for the logging read from src/hscaffold/conf/logger.yaml.\n\nSource: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54). The source project's format: ../<project>/backend/platform/conf/logger.yaml (version 1, disable_existing_loggers false, colorlog.ColoredFormatter formatters console and file sharing one format, datefmt and log colours through YAML anchors, a StreamHandler console and a RotatingFileHandler file of 10 MiB with 5 backups, utf-8, loggers asyncio at WARNING, root at DEBUG).\n\nKeep every test of tests/core/terminal/log/test_setup.py that still holds (the level variable, unknown levels, the secret mask), and add:\n- the console handler writes to stderr, never stdout, at the level of HSCAFFOLD_LOG_LEVEL, WARNING when it is unset, empty or unknown;\n- a command's stdout holds no log line, even at DEBUG;\n- the file handler is a RotatingFileHandler of 10485760 bytes and 5 backups, utf-8, at DEBUG, in the log folder of the user (XDG_STATE_HOME or ~/.local/state, then hscaffold/logs/hscaffold.log; %LOCALAPPDATA%\\hscaffold\\logs on Windows), never in the working folder, and the folder is created when missing;\n- a log folder that cannot be created leaves the console alone, with one WARNING, and the command still runs;\n- the secret mask is on both handlers, so a token is masked in the file too;\n- configure() called twice adds no second handler.\ntests/conftest.py (new, for the whole suite): one autouse fixture that points XDG_STATE_HOME and LOCALAPPDATA at a temporary folder, so that no test writes into the person's own log folder.\nUse tmp_path and monkeypatch for the environment; no unittest.mock.\n\nInterface:\nClass hscaffold.core.terminal.log.setup.LogSetup keeps its constructor (environment, mask, logger) and its public methods: is_known(), level() and configure() -> logging.Handler (the console handler). New: CONFIG_FILE: ClassVar[str] = 'logger.yaml', read from Path(hscaffold.__file__).resolve().parent / 'conf'; configure() applies it with logging.config.dictConfig after setting the console level from HSCAFFOLD_LOG_LEVEL and the file name from the user's log folder; LOG_FOLDER_VARIABLE: ClassVar[str] = 'XDG_STATE_HOME'. The SecretMask instance given to the constructor is the one on both handlers. src/hscaffold/conf/logger.yaml: the source project's layout with formatters console and file (colorlog.ColoredFormatter, the file one with force_color true), handlers console (logging.StreamHandler, stream ext://sys.stderr, formatter console, filters [secrets]) and file (logging.handlers.RotatingFileHandler, maxBytes 10485760, backupCount 5, encoding utf-8, delay true, formatter file, filters [secrets]), a filter secrets (hscaffold.core.terminal.log.mask.SecretMask), loggers hscaffold at DEBUG with handlers [console, file] and propagate false, asyncio at WARNING; no json handler and no context filter.",
    "done_when": "`uv run pytest tests/core/terminal/log -n 2 --collect-only` loads, and `uv run ruff check tests/core/terminal tests/conftest.py` prints no error.",
    "interface": "Class hscaffold.core.terminal.log.setup.LogSetup keeps its constructor (environment, mask, logger) and its public methods: is_known(), level() and configure() -> logging.Handler (the console handler). New: CONFIG_FILE: ClassVar[str] = 'logger.yaml', read from Path(hscaffold.__file__).resolve().parent / 'conf'; configure() applies it with logging.config.dictConfig after setting the console level from HSCAFFOLD_LOG_LEVEL and the file name from the user's log folder; LOG_FOLDER_VARIABLE: ClassVar[str] = 'XDG_STATE_HOME'. The SecretMask instance given to the constructor is the one on both handlers. src/hscaffold/conf/logger.yaml: the source project's layout with formatters console and file (colorlog.ColoredFormatter, the file one with force_color true), handlers console (logging.StreamHandler, stream ext://sys.stderr, formatter console, filters [secrets]) and file (logging.handlers.RotatingFileHandler, maxBytes 10485760, backupCount 5, encoding utf-8, delay true, formatter file, filters [secrets]), a filter secrets (hscaffold.core.terminal.log.mask.SecretMask), loggers hscaffold at DEBUG with handlers [console, file] and propagate false, asyncio at WARNING; no json handler and no context filter.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Implement the panel models: PanelRole, FacilitationTechnique, PanelProposal, PanelAsk, PanelBriefs",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/setup/interview/panel/__init__.py",
      "src/hscaffold/model/module/setup/interview/panel/enums.py",
      "src/hscaffold/model/module/setup/interview/panel/proposal/__init__.py",
      "src/hscaffold/model/module/setup/interview/panel/proposal/proposal.py",
      "src/hscaffold/model/module/setup/interview/panel/proposal/exception/__init__.py",
      "src/hscaffold/model/module/setup/interview/panel/proposal/exception/panel_proposal_exceptions.py",
      "src/hscaffold/model/module/setup/interview/panel/ask/__init__.py",
      "src/hscaffold/model/module/setup/interview/panel/ask/ask.py",
      "src/hscaffold/model/module/setup/interview/panel/ask/exception/__init__.py",
      "src/hscaffold/model/module/setup/interview/panel/ask/exception/panel_ask_exceptions.py",
      "src/hscaffold/model/module/setup/interview/panel/brief/__init__.py",
      "src/hscaffold/model/module/setup/interview/panel/brief/brief.py",
      "src/hscaffold/model/module/setup/interview/panel/brief/exception/__init__.py",
      "src/hscaffold/model/module/setup/interview/panel/brief/exception/panel_briefs_exceptions.py"
    ],
    "brief": "Implement the panel models of the interview facilitation so that the tests of K01 (tests/model/module/setup/interview/panel/) pass, exactly on the interface of this task.\n\nSpecifications: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md (BR-F11-03), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md (BR-F11-04), docs/specs/03-technical/repository-layout.md.\n\nFollow AGENT.md, read from its top section (D37: models in model/, importing only hscaffold.model and hscaffold.core.exception, never logging; D38: kebab-case values). Also its Pydantic models rules: Field(description=...), validate_<field> with mode=\"before\" and no @classmethod, None to the default, bool rejected, strings stripped, extra=\"forbid\". Also File shape (one class per file, grouped exceptions with the base first, an exception package __init__.py re-exporting in a sorted __all__), Docstrings (Google style, every attribute under Attributes:) and Messages (\"Invalid <field>: {value!r}.\" then \"Must be ...\"). Mirror src/hscaffold/model/module/setup/interview/question/question.py and src/hscaffold/model/module/setup/interview/answer/exception/interview_answer_exceptions.py. Check the option count and order against InterviewQuestion.OPTIONS_MIN and OPTIONS_MAX. Change no other file.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.setup.interview.panel.enums (file src/hscaffold/model/module/setup/interview/panel/enums.py). The enums are sorted by name, each a @unique StrEnum with its members under Attributes:\n- class FacilitationTechnique(StrEnum): ADVANCED_ELICITATION = \"advanced-elicitation\", BRAINSTORMING = \"brainstorming\", PRFAQ = \"prfaq\", PROBE = \"probe\" (probes of edge cases and prohibitions).\n- class PanelRole(StrEnum): ANALYST = \"analyst\", ARCHITECT = \"architect\", PRODUCT_MANAGER = \"product-manager\", PRODUCT_OWNER = \"product-owner\", UX_DESIGNER = \"ux-designer\".\n\nModule hscaffold.model.module.setup.interview.panel.proposal.proposal:\n- class PanelProposal(InterviewModel), one proposal of one author. The base is hscaffold.model.module.setup.interview.model.InterviewModel, and model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True).\n  - OPTIONS_MIN: ClassVar[int] = 2; OPTIONS_MAX: ClassVar[int] = 4\n  - role: Optional[PanelRole] = None (a PanelRole or its value)\n  - technique: Optional[FacilitationTechnique] = None (a FacilitationTechnique or its value)\n  - topic_id: str (stripped, non-empty, no whitespace)\n  - question: str (stripped, non-empty)\n  - reason: str (stripped, non-empty: why the author proposes it)\n  - options: List[QuestionOption]. QuestionOption is hscaffold.model.module.setup.interview.question.option.option.QuestionOption, and dicts are accepted. There are OPTIONS_MIN to OPTIONS_MAX items with unique ids, at most one is recommended, and the recommended one is first.\n  - @property made_by -> str: role.value when role is set, else technique.value\n  - @model_validator(mode=\"after\") validate_author: exactly one of role and technique is set.\n- Exceptions in package hscaffold.model.module.setup.interview.panel.proposal.exception, file panel_proposal_exceptions.py, re-exported by the package __init__.py in a sorted __all__. Each takes (cause: str, action: str). SEInvalidPanelProposalException(SEInvalidModelException) comes first, then its subclasses:\n  - SEPanelProposalInvalidOptions: not a list, too few or too many, an invalid item, or a repeated id.\n  - SEPanelProposalInvalidQuestion, SEPanelProposalInvalidReason, SEPanelProposalInvalidRole, SEPanelProposalInvalidTechnique, SEPanelProposalInvalidTopicId.\n  - SEPanelProposalNoAuthor: neither or both of role and technique.\n  - SEPanelProposalOptionOrder: more than one recommended option, or the recommended one not first.\n\nModule hscaffold.model.module.setup.interview.panel.ask.ask:\n- class PanelAsk(InterviewModel) (the same model_config), what one agent of the panel or of a technique is asked:\n  - role: Optional[PanelRole] = None; technique: Optional[FacilitationTechnique] = None\n  - topic_id: str (stripped, non-empty, no whitespace)\n  - record_text: str (the text of INTERVIEW.md, non-empty after stripping, kept as given)\n  - @model_validator(mode=\"after\") validate_author: exactly one of role and technique is set.\n- Exceptions in package hscaffold.model.module.setup.interview.panel.ask.exception, file panel_ask_exceptions.py: SEInvalidPanelAskException(SEInvalidModelException) first, then SEPanelAskInvalidRecordText, SEPanelAskInvalidRole, SEPanelAskInvalidTechnique, SEPanelAskInvalidTopicId and SEPanelAskNoAuthor.\n\nModule hscaffold.model.module.setup.interview.panel.brief.brief:\n- class PanelBriefs(InterviewModel) (the same model_config), the brief each role agent and each technique agent is given, read from a YAML catalogue:\n  - roles: Dict[PanelRole, str]. The keys are PanelRole members or their values. Every PanelRole has exactly one brief, stripped and non-empty.\n  - techniques: Dict[FacilitationTechnique, str]. The same rule for every FacilitationTechnique.\n- Exceptions in package hscaffold.model.module.setup.interview.panel.brief.exception, file panel_briefs_exceptions.py: SEInvalidPanelBriefsException(SEInvalidModelException) first, then SEPanelBriefsInvalidRoles and SEPanelBriefsInvalidTechniques.\n\nSEInvalidModelException is hscaffold.core.exception.SEInvalidModelException. Validators are named validate_<field> and use mode=\"before\". Each raises its field's own exception, turns None into the default where there is one, and rejects bool where a str is expected. The models never log.",
    "done_when": "`uv run pytest tests/model/module/setup/interview/panel -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/model/module/setup/interview/panel` and `uv run mypy src/hscaffold/model/module/setup/interview/panel` print no error.",
    "interface": "Module hscaffold.model.module.setup.interview.panel.enums (file src/hscaffold/model/module/setup/interview/panel/enums.py). The enums are sorted by name, each a @unique StrEnum with its members under Attributes:\n- class FacilitationTechnique(StrEnum): ADVANCED_ELICITATION = \"advanced-elicitation\", BRAINSTORMING = \"brainstorming\", PRFAQ = \"prfaq\", PROBE = \"probe\" (probes of edge cases and prohibitions).\n- class PanelRole(StrEnum): ANALYST = \"analyst\", ARCHITECT = \"architect\", PRODUCT_MANAGER = \"product-manager\", PRODUCT_OWNER = \"product-owner\", UX_DESIGNER = \"ux-designer\".\n\nModule hscaffold.model.module.setup.interview.panel.proposal.proposal:\n- class PanelProposal(InterviewModel), one proposal of one author. The base is hscaffold.model.module.setup.interview.model.InterviewModel, and model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True).\n  - OPTIONS_MIN: ClassVar[int] = 2; OPTIONS_MAX: ClassVar[int] = 4\n  - role: Optional[PanelRole] = None (a PanelRole or its value)\n  - technique: Optional[FacilitationTechnique] = None (a FacilitationTechnique or its value)\n  - topic_id: str (stripped, non-empty, no whitespace)\n  - question: str (stripped, non-empty)\n  - reason: str (stripped, non-empty: why the author proposes it)\n  - options: List[QuestionOption]. QuestionOption is hscaffold.model.module.setup.interview.question.option.option.QuestionOption, and dicts are accepted. There are OPTIONS_MIN to OPTIONS_MAX items with unique ids, at most one is recommended, and the recommended one is first.\n  - @property made_by -> str: role.value when role is set, else technique.value\n  - @model_validator(mode=\"after\") validate_author: exactly one of role and technique is set.\n- Exceptions in package hscaffold.model.module.setup.interview.panel.proposal.exception, file panel_proposal_exceptions.py, re-exported by the package __init__.py in a sorted __all__. Each takes (cause: str, action: str). SEInvalidPanelProposalException(SEInvalidModelException) comes first, then its subclasses:\n  - SEPanelProposalInvalidOptions: not a list, too few or too many, an invalid item, or a repeated id.\n  - SEPanelProposalInvalidQuestion, SEPanelProposalInvalidReason, SEPanelProposalInvalidRole, SEPanelProposalInvalidTechnique, SEPanelProposalInvalidTopicId.\n  - SEPanelProposalNoAuthor: neither or both of role and technique.\n  - SEPanelProposalOptionOrder: more than one recommended option, or the recommended one not first.\n\nModule hscaffold.model.module.setup.interview.panel.ask.ask:\n- class PanelAsk(InterviewModel) (the same model_config), what one agent of the panel or of a technique is asked:\n  - role: Optional[PanelRole] = None; technique: Optional[FacilitationTechnique] = None\n  - topic_id: str (stripped, non-empty, no whitespace)\n  - record_text: str (the text of INTERVIEW.md, non-empty after stripping, kept as given)\n  - @model_validator(mode=\"after\") validate_author: exactly one of role and technique is set.\n- Exceptions in package hscaffold.model.module.setup.interview.panel.ask.exception, file panel_ask_exceptions.py: SEInvalidPanelAskException(SEInvalidModelException) first, then SEPanelAskInvalidRecordText, SEPanelAskInvalidRole, SEPanelAskInvalidTechnique, SEPanelAskInvalidTopicId and SEPanelAskNoAuthor.\n\nModule hscaffold.model.module.setup.interview.panel.brief.brief:\n- class PanelBriefs(InterviewModel) (the same model_config), the brief each role agent and each technique agent is given, read from a YAML catalogue:\n  - roles: Dict[PanelRole, str]. The keys are PanelRole members or their values. Every PanelRole has exactly one brief, stripped and non-empty.\n  - techniques: Dict[FacilitationTechnique, str]. The same rule for every FacilitationTechnique.\n- Exceptions in package hscaffold.model.module.setup.interview.panel.brief.exception, file panel_briefs_exceptions.py: SEInvalidPanelBriefsException(SEInvalidModelException) first, then SEPanelBriefsInvalidRoles and SEPanelBriefsInvalidTechniques.\n\nSEInvalidModelException is hscaffold.core.exception.SEInvalidModelException. Validators are named validate_<field> and use mode=\"before\". Each raises its field's own exception, turns None into the default where there is one, and rejects bool where a str is expected. The models never log.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "Implement the objective models: ObjectiveBand and InterviewObjective",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/module/setup/interview/objective/__init__.py",
      "src/hscaffold/model/module/setup/interview/objective/enums.py",
      "src/hscaffold/model/module/setup/interview/objective/objective.py",
      "src/hscaffold/model/module/setup/interview/objective/exception/__init__.py",
      "src/hscaffold/model/module/setup/interview/objective/exception/interview_objective_exceptions.py"
    ],
    "brief": "Implement the model of an objective in three bands so that the tests of K02 (tests/model/module/setup/interview/objective/) pass, exactly on the interface of this task.\n\nSpecifications: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-08-objectives-are-stated-in-three-bands.md (BR-F11-08), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47), docs/specs/03-technical/repository-layout.md.\n\nFollow AGENT.md, read from its top section (D37 and D38), and its Pydantic models, File shape, Exceptions, Docstrings and Messages sections. The model never logs, and branches on the enum with match/case. Mirror src/hscaffold/model/module/setup/interview/answer/answer.py and its exception package. Change no other file.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.setup.interview.objective.enums (src/hscaffold/model/module/setup/interview/objective/enums.py):\n- @unique class ObjectiveBand(StrEnum): PASSABLE = \"passable\", GOOD = \"good\", EXCELLENT = \"excellent\", declared in that order (the order the bands are asked).\n\nModule hscaffold.model.module.setup.interview.objective.objective:\n- class InterviewObjective(InterviewModel), one objective of the product with its three bands (BR-F11-08). The base is hscaffold.model.module.setup.interview.model.InterviewModel, and model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True).\n  - name: str (stripped, non-empty)\n  - passable: Optional[str] = None; good: Optional[str] = None; excellent: Optional[str] = None. Each is stripped and non-empty, or None. An empty string is refused, never turned into None.\n  - scaled: bool = True. False for an objective with no scale, such as a yes or no, which has one value. Only a bool is accepted, and None becomes the default.\n  - def value(self, band: ObjectiveBand) -> Optional[str]: the value of that band (a match on the band).\n  - @model_validator(mode=\"after\") validate_value: at least one band has a value.\n  - An objective with one value or two values is valid: it is never refused for missing bands.\n- Exceptions in package hscaffold.model.module.setup.interview.objective.exception, file interview_objective_exceptions.py, re-exported in a sorted __all__. Each takes (cause: str, action: str). SEInvalidInterviewObjectiveException(SEInvalidModelException) comes first, then SEInterviewObjectiveInvalidBand (for passable, good or excellent), SEInterviewObjectiveInvalidName, SEInterviewObjectiveInvalidScaled and SEInterviewObjectiveNoValue.\n\nValidators are named validate_<field>, use mode=\"before\", raise their own exception and reject bool where a str is expected. The model never logs.",
    "done_when": "`uv run pytest tests/model/module/setup/interview/objective -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/model/module/setup/interview/objective` and `uv run mypy src/hscaffold/model/module/setup/interview/objective` print no error.",
    "interface": "Module hscaffold.model.module.setup.interview.objective.enums (src/hscaffold/model/module/setup/interview/objective/enums.py):\n- @unique class ObjectiveBand(StrEnum): PASSABLE = \"passable\", GOOD = \"good\", EXCELLENT = \"excellent\", declared in that order (the order the bands are asked).\n\nModule hscaffold.model.module.setup.interview.objective.objective:\n- class InterviewObjective(InterviewModel), one objective of the product with its three bands (BR-F11-08). The base is hscaffold.model.module.setup.interview.model.InterviewModel, and model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True).\n  - name: str (stripped, non-empty)\n  - passable: Optional[str] = None; good: Optional[str] = None; excellent: Optional[str] = None. Each is stripped and non-empty, or None. An empty string is refused, never turned into None.\n  - scaled: bool = True. False for an objective with no scale, such as a yes or no, which has one value. Only a bool is accepted, and None becomes the default.\n  - def value(self, band: ObjectiveBand) -> Optional[str]: the value of that band (a match on the band).\n  - @model_validator(mode=\"after\") validate_value: at least one band has a value.\n  - An objective with one value or two values is valid: it is never refused for missing bands.\n- Exceptions in package hscaffold.model.module.setup.interview.objective.exception, file interview_objective_exceptions.py, re-exported in a sorted __all__. Each takes (cause: str, action: str). SEInvalidInterviewObjectiveException(SEInvalidModelException) comes first, then SEInterviewObjectiveInvalidBand (for passable, good or excellent), SEInterviewObjectiveInvalidName, SEInterviewObjectiveInvalidScaled and SEInterviewObjectiveNoValue.\n\nValidators are named validate_<field>, use mode=\"before\", raise their own exception and reject bool where a str is expected. The model never logs.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Implement the facilitation package and its errors",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/module/setup/interview/facilitation/__init__.py",
      "src/hscaffold/module/setup/interview/facilitation/exception/__init__.py",
      "src/hscaffold/module/setup/interview/facilitation/exception/facilitation_errors.py"
    ],
    "brief": "Create the package src/hscaffold/module/setup/interview/facilitation/ (an empty __init__.py, apart from from __future__ import annotations if the neighbours have it) and its error family, so that tests/module/setup/interview/facilitation/exception/test_facilitation_errors.py of K03 passes. Implement only the exception part of the interface of this task: ProposalAgent and InterviewPanel are K11's.\n\nSpecifications: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08: error flows), docs/specs/03-technical/repository-layout.md.\n\nFollow AGENT.md: Exceptions (an error family SE<Domain>Error in <domain>_errors.py with the base first, re-exported by exception/__init__.py in a sorted __all__), Docstrings (\"Base class for every error raised while ...\", \"Raised when ...\", EXIT_CODE under Attributes:). Mirror src/hscaffold/module/setup/interview/exception/interview_errors.py and its __init__.py. Change no other file.\n\nInterface (the tests and the code meet on it): Package hscaffold.module.setup.interview.facilitation.exception (folder src/hscaffold/module/setup/interview/facilitation/exception/, file facilitation_errors.py, re-exported by __init__.py in a sorted __all__):\n- class SEFacilitationError(SEError): the base of every error of the facilitation. SEError is hscaffold.core.exception.SEError, with constructor (cause: str, action: str) and attributes cause and action. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums.ExitCode).\n- class SEFacilitationAgentFailed(SEFacilitationError): raised when an agent of the panel or of a technique fails or gives no readable proposals. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE.\n- class SEFacilitationTopicUnknown(SEFacilitationError): raised when the topic asked for is not in the record. EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.\n\nModule hscaffold.module.setup.interview.facilitation.agent.agent:\n- class ProposalAgent(ABC): an agent that reads the record and proposes.\n  - @abstractmethod async def propose(self, ask: PanelAsk) -> List[PanelProposal]: the proposals of the ask's author (ask.role or ask.technique) on ask.topic_id. Each has the ask's role, technique and topic_id, and the list may be empty. Raises SEFacilitationAgentFailed.\n\nModule hscaffold.module.setup.interview.facilitation.panel.panel:\n- class InterviewPanel: the panel of role agents, each reading the record alone (UC-F11-08 steps 2 to 4).\n  - ROLES: ClassVar[Tuple[PanelRole, ...]] = (PanelRole.ANALYST, PanelRole.PRODUCT_MANAGER, PanelRole.UX_DESIGNER, PanelRole.ARCHITECT, PanelRole.PRODUCT_OWNER)\n  - def __init__(self, agent: ProposalAgent, logger: Optional[Logger] = None) -> None; attributes agent and logger.\n  - def merge(self, found: Sequence[Sequence[PanelProposal]]) -> List[PanelProposal]: the proposals in order. A proposal is dropped when its question, case-folded with its whitespace collapsed to single spaces, equals an earlier one's, so the first author is kept.\n  - async def read(self, record_text: str, topic_id: str, roles: Optional[Sequence[PanelRole]] = None) -> List[PanelProposal]:\n    - Builds one PanelAsk(role=role, topic_id=topic_id, record_text=record_text) per role: ROLES when roles is None, else the roles given, each once, in the order given.\n    - Asks them all at once with asyncio.gather, so that no ask holds another role's proposals.\n    - Returns merge() of the results, in role order.\n    - Raises SEFacilitationAgentFailed when any role's agent raises it: the first failing role's error, re-raised after every ask has ended.\n    - An empty roles sequence asks no agent and returns [].\n\nIt is built on these models:\n- PanelRole: hscaffold.model.module.setup.interview.panel.enums.\n- PanelAsk: hscaffold.model.module.setup.interview.panel.ask.ask, with fields role: Optional[PanelRole], technique: Optional[FacilitationTechnique], topic_id: str and record_text: str, and exactly one of role and technique.\n- PanelProposal: hscaffold.model.module.setup.interview.panel.proposal.proposal, with fields role: Optional[PanelRole], technique: Optional[FacilitationTechnique], topic_id: str, question: str, reason: str, options: List[QuestionOption] (2 to 4, the recommended one first), and the property made_by -> str (the role value, else the technique value).",
    "done_when": "`uv run pytest tests/module/setup/interview/facilitation/exception -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/setup/interview/facilitation` and `uv run mypy src/hscaffold/module/setup/interview/facilitation` print no error.",
    "interface": "Package hscaffold.module.setup.interview.facilitation.exception (folder src/hscaffold/module/setup/interview/facilitation/exception/, file facilitation_errors.py, re-exported by __init__.py in a sorted __all__):\n- class SEFacilitationError(SEError): the base of every error of the facilitation. SEError is hscaffold.core.exception.SEError, with constructor (cause: str, action: str) and attributes cause and action. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums.ExitCode).\n- class SEFacilitationAgentFailed(SEFacilitationError): raised when an agent of the panel or of a technique fails or gives no readable proposals. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE.\n- class SEFacilitationTopicUnknown(SEFacilitationError): raised when the topic asked for is not in the record. EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.\n\nModule hscaffold.module.setup.interview.facilitation.agent.agent:\n- class ProposalAgent(ABC): an agent that reads the record and proposes.\n  - @abstractmethod async def propose(self, ask: PanelAsk) -> List[PanelProposal]: the proposals of the ask's author (ask.role or ask.technique) on ask.topic_id. Each has the ask's role, technique and topic_id, and the list may be empty. Raises SEFacilitationAgentFailed.\n\nModule hscaffold.module.setup.interview.facilitation.panel.panel:\n- class InterviewPanel: the panel of role agents, each reading the record alone (UC-F11-08 steps 2 to 4).\n  - ROLES: ClassVar[Tuple[PanelRole, ...]] = (PanelRole.ANALYST, PanelRole.PRODUCT_MANAGER, PanelRole.UX_DESIGNER, PanelRole.ARCHITECT, PanelRole.PRODUCT_OWNER)\n  - def __init__(self, agent: ProposalAgent, logger: Optional[Logger] = None) -> None; attributes agent and logger.\n  - def merge(self, found: Sequence[Sequence[PanelProposal]]) -> List[PanelProposal]: the proposals in order. A proposal is dropped when its question, case-folded with its whitespace collapsed to single spaces, equals an earlier one's, so the first author is kept.\n  - async def read(self, record_text: str, topic_id: str, roles: Optional[Sequence[PanelRole]] = None) -> List[PanelProposal]:\n    - Builds one PanelAsk(role=role, topic_id=topic_id, record_text=record_text) per role: ROLES when roles is None, else the roles given, each once, in the order given.\n    - Asks them all at once with asyncio.gather, so that no ask holds another role's proposals.\n    - Returns merge() of the results, in role order.\n    - Raises SEFacilitationAgentFailed when any role's agent raises it: the first failing role's error, re-raised after every ask has ended.\n    - An empty roles sequence asks no agent and returns [].\n\nIt is built on these models:\n- PanelRole: hscaffold.model.module.setup.interview.panel.enums.\n- PanelAsk: hscaffold.model.module.setup.interview.panel.ask.ask, with fields role: Optional[PanelRole], technique: Optional[FacilitationTechnique], topic_id: str and record_text: str, and exactly one of role and technique.\n- PanelProposal: hscaffold.model.module.setup.interview.panel.proposal.proposal, with fields role: Optional[PanelRole], technique: Optional[FacilitationTechnique], topic_id: str, question: str, reason: str, options: List[QuestionOption] (2 to 4, the recommended one first), and the property made_by -> str (the role value, else the technique value).",
    "wave": 2
  },
  {
    "id": "K21",
    "title": "Merge every YAML of src/hscaffold/ into conf/app.yaml and write AppConfigFile",
    "agent": "implementer",
    "depends_on": [
      "K18"
    ],
    "files": [
      "src/hscaffold/conf/app.yaml",
      "src/hscaffold/core/config/app/__init__.py",
      "src/hscaffold/core/config/app/file.py",
      "src/hscaffold/core/config/app/exception/__init__.py",
      "src/hscaffold/core/config/app/exception/app_config_errors.py"
    ],
    "brief": "Write src/hscaffold/conf/app.yaml and the class that reads it, until K18's tests pass.\n\nSource: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).\n\n- Copy every section of the interface into app.yaml exactly: the parsed content of each must equal the file it replaces (compare with yaml.safe_load before handing off). Keep each file's comments above its section.\n- Do not delete the old files and do not move a template: the tasks that change their readers do.\n- Write no __init__.py in src/hscaffold/conf/.\n- Check that the data ships: `uv build --wheel --out-dir <a temporary folder>` holds hscaffold/conf/app.yaml. Delete that folder afterwards.\n- AppConfigFile follows AGENT.md: Google docstrings, logger as the last argument, an ERROR log before each raise, messages of one sentence per line.\n\nSections of app.yaml, each equal to the parsed document of the file it replaces, keys kebab-case (D38), paths below src/hscaffold/:\n- comment-styles: OverrideFolder.GENERAL_STYLES of engine/managed/override/override.py, file ending to comment style value\n- scan-patterns: engine/managed/generation/scan/scan-patterns.yaml\n- model-catalog: {anthropic, cursor, google, openai}: extension/catalog/data/<provider>.yaml\n- vendor-words: extension/registry/source/manifest/vendor.yaml\n- interview-catalog: {functional, technical}: module/setup/interview/catalog/<part>.yaml\n- interview-coverage: {<project>}: module/setup/interview/catalog/coverage/<project>.yaml\n- proposal-markers: module/setup/interview/question/proposal/proposal-markers.yaml\n- spec-kinds: module/spec/page/kind/kinds.yaml\n- spec-tree-kinds: module/spec/tree/kinds.yaml\n- spec-templates: module/spec/page/template/templates.yaml\n- pack: {python, typescript}, each {hook-set: hook/hook-set.yaml, interview: interview.yaml, rules: rule/rules.yaml} of extension/pack/<pack>/\n- adapter: {ai: {antigravity, cursor, gemini}}, each {templates: templates/templates.yaml} of extension/adapter/ai/<adapter>/\nK14 adds interview-briefs later. The two GitHub issue forms (bug-report.yml, feature-request.yml) are files copied into projects, not configuration: they are templates (K26). Any other YAML file found under src/hscaffold/ when the task starts gets its own section the same way, and is listed in the hand-off.\n\nInterface:\nModule hscaffold.core.config.app.file (src/hscaffold/core/config/app/file.py):\n- class AppConfigFile: the one configuration file shipped with the engine, and the place of its templates. Constructor (path: Optional[Path] = None, logger: Optional[Logger] = None); path defaults to Path(hscaffold.__file__).resolve().parent / 'conf' / 'app.yaml'. ClassVars: FOLDER = 'conf', FILE_NAME = 'app.yaml', TEMPLATES_FOLDER = 'templates', EXTENSION_FOLDER = 'extension'.\n- def section(self, *keys: str) -> JsonValue: the value under the keys, in order, as section('pack', 'python', 'rules'). The file is read and parsed once per instance, with yaml.safe_load and encoding utf-8. Raises SEAppConfigUnreadable (missing, unreadable or not YAML) and SEAppConfigSectionMissing (a key not found, naming the keys).\n- def find(self, *keys: str) -> Optional[JsonValue]: the same, or None when a key is not found.\n- def templates(self, *owner: str) -> Path: the folder conf/templates/<owner...>, beside the file read.\n- def owner_of(self, module: Path) -> Tuple[str, ...]: the folder names below hscaffold/extension/ of a module of a shipped pack or adapter: ('pack', 'python') for extension/pack/python/python.py, ('adapter', 'ai', 'claude') for extension/adapter/ai/claude/claude.py. An empty tuple for a module outside the engine (a pack or adapter of a third party, or of a test).\n- def templates_of(self, module: Path) -> Path: templates(*owner_of(module)) for a shipped pack or adapter, else the folder 'templates' beside the module, as today, so that a pack or adapter of a third party (T3.27) keeps its own folder.\n- SEAppConfigError(SEError), with SEAppConfigUnreadable and SEAppConfigSectionMissing, in src/hscaffold/core/config/app/exception/app_config_errors.py, re-exported by exception/__init__.py in a sorted __all__, EXIT_CODE ExitCode.FAILURE.\nsrc/hscaffold/conf/ is data, not a Python package: it holds app.yaml, logger.yaml, README.md, templates/ and no Python file (the layer rule, D54).\n\nInterface (the tests and the code meet on it): Module hscaffold.core.config.app.file (src/hscaffold/core/config/app/file.py):\n- class AppConfigFile: the one configuration file shipped with the engine, and the place of its templates. Constructor (path: Optional[Path] = None, logger: Optional[Logger] = None); path defaults to Path(hscaffold.__file__).resolve().parent / 'conf' / 'app.yaml'. ClassVars: FOLDER = 'conf', FILE_NAME = 'app.yaml', TEMPLATES_FOLDER = 'templates', EXTENSION_FOLDER = 'extension'.\n- def section(self, *keys: str) -> JsonValue: the value under the keys, in order, as section('pack', 'python', 'rules'). The file is read and parsed once per instance, with yaml.safe_load and encoding utf-8. Raises SEAppConfigUnreadable (missing, unreadable or not YAML) and SEAppConfigSectionMissing (a key not found, naming the keys).\n- def find(self, *keys: str) -> Optional[JsonValue]: the same, or None when a key is not found.\n- def templates(self, *owner: str) -> Path: the folder conf/templates/<owner...>, beside the file read.\n- def owner_of(self, module: Path) -> Tuple[str, ...]: the folder names below hscaffold/extension/ of a module of a shipped pack or adapter: ('pack', 'python') for extension/pack/python/python.py, ('adapter', 'ai', 'claude') for extension/adapter/ai/claude/claude.py. An empty tuple for a module outside the engine (a pack or adapter of a third party, or of a test).\n- def templates_of(self, module: Path) -> Path: templates(*owner_of(module)) for a shipped pack or adapter, else the folder 'templates' beside the module, as today, so that a pack or adapter of a third party (T3.27) keeps its own folder.\n- SEAppConfigError(SEError), with SEAppConfigUnreadable and SEAppConfigSectionMissing, in src/hscaffold/core/config/app/exception/app_config_errors.py, re-exported by exception/__init__.py in a sorted __all__, EXIT_CODE ExitCode.FAILURE.\nsrc/hscaffold/conf/ is data, not a Python package: it holds app.yaml, logger.yaml, README.md, templates/ and no Python file (the layer rule, D54).\n\nSections of app.yaml, each equal to the parsed document of the file it replaces, keys kebab-case (D38), paths below src/hscaffold/:\n- comment-styles: OverrideFolder.GENERAL_STYLES of engine/managed/override/override.py, file ending to comment style value\n- scan-patterns: engine/managed/generation/scan/scan-patterns.yaml\n- model-catalog: {anthropic, cursor, google, openai}: extension/catalog/data/<provider>.yaml\n- vendor-words: extension/registry/source/manifest/vendor.yaml\n- interview-catalog: {functional, technical}: module/setup/interview/catalog/<part>.yaml\n- interview-coverage: {<project>}: module/setup/interview/catalog/coverage/<project>.yaml\n- proposal-markers: module/setup/interview/question/proposal/proposal-markers.yaml\n- spec-kinds: module/spec/page/kind/kinds.yaml\n- spec-tree-kinds: module/spec/tree/kinds.yaml\n- spec-templates: module/spec/page/template/templates.yaml\n- pack: {python, typescript}, each {hook-set: hook/hook-set.yaml, interview: interview.yaml, rules: rule/rules.yaml} of extension/pack/<pack>/\n- adapter: {ai: {antigravity, cursor, gemini}}, each {templates: templates/templates.yaml} of extension/adapter/ai/<adapter>/\nK14 adds interview-briefs later. The two GitHub issue forms (bug-report.yml, feature-request.yml) are files copied into projects, not configuration: they are templates (K26). Any other YAML file found under src/hscaffold/ when the task starts gets its own section the same way, and is listed in the hand-off.",
    "done_when": "`uv run pytest tests/core/config/app -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/core/config` and `uv run mypy src/hscaffold/core/config` print no error.",
    "interface": "Module hscaffold.core.config.app.file (src/hscaffold/core/config/app/file.py):\n- class AppConfigFile: the one configuration file shipped with the engine, and the place of its templates. Constructor (path: Optional[Path] = None, logger: Optional[Logger] = None); path defaults to Path(hscaffold.__file__).resolve().parent / 'conf' / 'app.yaml'. ClassVars: FOLDER = 'conf', FILE_NAME = 'app.yaml', TEMPLATES_FOLDER = 'templates', EXTENSION_FOLDER = 'extension'.\n- def section(self, *keys: str) -> JsonValue: the value under the keys, in order, as section('pack', 'python', 'rules'). The file is read and parsed once per instance, with yaml.safe_load and encoding utf-8. Raises SEAppConfigUnreadable (missing, unreadable or not YAML) and SEAppConfigSectionMissing (a key not found, naming the keys).\n- def find(self, *keys: str) -> Optional[JsonValue]: the same, or None when a key is not found.\n- def templates(self, *owner: str) -> Path: the folder conf/templates/<owner...>, beside the file read.\n- def owner_of(self, module: Path) -> Tuple[str, ...]: the folder names below hscaffold/extension/ of a module of a shipped pack or adapter: ('pack', 'python') for extension/pack/python/python.py, ('adapter', 'ai', 'claude') for extension/adapter/ai/claude/claude.py. An empty tuple for a module outside the engine (a pack or adapter of a third party, or of a test).\n- def templates_of(self, module: Path) -> Path: templates(*owner_of(module)) for a shipped pack or adapter, else the folder 'templates' beside the module, as today, so that a pack or adapter of a third party (T3.27) keeps its own folder.\n- SEAppConfigError(SEError), with SEAppConfigUnreadable and SEAppConfigSectionMissing, in src/hscaffold/core/config/app/exception/app_config_errors.py, re-exported by exception/__init__.py in a sorted __all__, EXIT_CODE ExitCode.FAILURE.\nsrc/hscaffold/conf/ is data, not a Python package: it holds app.yaml, logger.yaml, README.md, templates/ and no Python file (the layer rule, D54).\n\nSections of app.yaml, each equal to the parsed document of the file it replaces, keys kebab-case (D38), paths below src/hscaffold/:\n- comment-styles: OverrideFolder.GENERAL_STYLES of engine/managed/override/override.py, file ending to comment style value\n- scan-patterns: engine/managed/generation/scan/scan-patterns.yaml\n- model-catalog: {anthropic, cursor, google, openai}: extension/catalog/data/<provider>.yaml\n- vendor-words: extension/registry/source/manifest/vendor.yaml\n- interview-catalog: {functional, technical}: module/setup/interview/catalog/<part>.yaml\n- interview-coverage: {<project>}: module/setup/interview/catalog/coverage/<project>.yaml\n- proposal-markers: module/setup/interview/question/proposal/proposal-markers.yaml\n- spec-kinds: module/spec/page/kind/kinds.yaml\n- spec-tree-kinds: module/spec/tree/kinds.yaml\n- spec-templates: module/spec/page/template/templates.yaml\n- pack: {python, typescript}, each {hook-set: hook/hook-set.yaml, interview: interview.yaml, rules: rule/rules.yaml} of extension/pack/<pack>/\n- adapter: {ai: {antigravity, cursor, gemini}}, each {templates: templates/templates.yaml} of extension/adapter/ai/<adapter>/\nK14 adds interview-briefs later. The two GitHub issue forms (bug-report.yml, feature-request.yml) are files copied into projects, not configuration: they are templates (K26). Any other YAML file found under src/hscaffold/ when the task starts gets its own section the same way, and is listed in the hand-off.",
    "wave": 2
  },
  {
    "id": "K27",
    "title": "Set the logging from conf/logger.yaml in the source project's format, console on stderr",
    "agent": "implementer",
    "depends_on": [
      "K20"
    ],
    "files": [
      "src/hscaffold/conf/logger.yaml",
      "src/hscaffold/core/terminal/log/setup.py",
      "pyproject.toml",
      "uv.lock",
      "tests/command/test_log_levels.py"
    ],
    "brief": "Write src/hscaffold/conf/logger.yaml and make LogSetup apply it, until K20's tests pass.\n\nSource: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54). Copy the layout, format, datefmt, colours (YAML anchors) and rotation of ../<project>/backend/platform/conf/logger.yaml, with the differences of the interface: console on stderr (stdout stays the command's output, AGENT.md), the file in the user's log folder (never the working folder, so that a refused command still writes nothing there), the secret mask as filter, no json handler and no context filter (hscaffold has no service, company or request).\n- Add colorlog to the dependencies of pyproject.toml and run `uv lock`.\n- Write no __init__.py in src/hscaffold/conf/.\n\nInterface:\nClass hscaffold.core.terminal.log.setup.LogSetup keeps its constructor (environment, mask, logger) and its public methods: is_known(), level() and configure() -> logging.Handler (the console handler). New: CONFIG_FILE: ClassVar[str] = 'logger.yaml', read from Path(hscaffold.__file__).resolve().parent / 'conf'; configure() applies it with logging.config.dictConfig after setting the console level from HSCAFFOLD_LOG_LEVEL and the file name from the user's log folder; LOG_FOLDER_VARIABLE: ClassVar[str] = 'XDG_STATE_HOME'. The SecretMask instance given to the constructor is the one on both handlers. src/hscaffold/conf/logger.yaml: the source project's layout with formatters console and file (colorlog.ColoredFormatter, the file one with force_color true), handlers console (logging.StreamHandler, stream ext://sys.stderr, formatter console, filters [secrets]) and file (logging.handlers.RotatingFileHandler, maxBytes 10485760, backupCount 5, encoding utf-8, delay true, formatter file, filters [secrets]), a filter secrets (hscaffold.core.terminal.log.mask.SecretMask), loggers hscaffold at DEBUG with handlers [console, file] and propagate false, asyncio at WARNING; no json handler and no context filter.",
    "done_when": "`uv run pytest tests/core/terminal tests/core/credential tests/command -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/core/terminal` and `uv run mypy src/hscaffold/core/terminal` print no error, and `uv lock --check` passes.",
    "interface": "Class hscaffold.core.terminal.log.setup.LogSetup keeps its constructor (environment, mask, logger) and its public methods: is_known(), level() and configure() -> logging.Handler (the console handler). New: CONFIG_FILE: ClassVar[str] = 'logger.yaml', read from Path(hscaffold.__file__).resolve().parent / 'conf'; configure() applies it with logging.config.dictConfig after setting the console level from HSCAFFOLD_LOG_LEVEL and the file name from the user's log folder; LOG_FOLDER_VARIABLE: ClassVar[str] = 'XDG_STATE_HOME'. The SecretMask instance given to the constructor is the one on both handlers. src/hscaffold/conf/logger.yaml: the source project's layout with formatters console and file (colorlog.ColoredFormatter, the file one with force_color true), handlers console (logging.StreamHandler, stream ext://sys.stderr, formatter console, filters [secrets]) and file (logging.handlers.RotatingFileHandler, maxBytes 10485760, backupCount 5, encoding utf-8, delay true, formatter file, filters [secrets]), a filter secrets (hscaffold.core.terminal.log.mask.SecretMask), loggers hscaffold at DEBUG with handlers [console, file] and propagate false, asyncio at WARNING; no json handler and no context filter.",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "Implement ProposalAgent and InterviewPanel: each role reads the record alone",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K08",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/setup/interview/facilitation/agent/__init__.py",
      "src/hscaffold/module/setup/interview/facilitation/agent/agent.py",
      "src/hscaffold/module/setup/interview/facilitation/panel/__init__.py",
      "src/hscaffold/module/setup/interview/facilitation/panel/panel.py"
    ],
    "brief": "Implement the abstract proposal agent and the panel of role agents so that tests/module/setup/interview/facilitation/panel/test_panel.py of K03 passes, exactly on the interface of this task. The exceptions already exist (K10). Do not change them.\n\nSpecifications: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08: steps 2 to 4, alternative flow 2, error flow 1), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md (BR-F11-03), docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md (REQ-T06-02).\n\nFollow AGENT.md and CLAUDE.md:\n- File shape: one class per file, the two banners, async methods after sync ones.\n- Logging: the logger as the last argument, self.logger = logger if logger else getLogger(__name__), lazy arguments, ERROR before each raise, DEBUG and INFO for what is done, and never the record text or a proposal's text.\n- Docstrings: Google style, with Raises:.\n- Imports: the three commented groups.\n- Typing: no |, Any or object.\nInterviewPanel is no runnable: it awaits the agents itself with asyncio.gather(..., return_exceptions=True), then re-raises the first SEFacilitationAgentFailed in role order. Change no other file.\n\nInterface (the tests and the code meet on it): Package hscaffold.module.setup.interview.facilitation.exception (folder src/hscaffold/module/setup/interview/facilitation/exception/, file facilitation_errors.py, re-exported by __init__.py in a sorted __all__):\n- class SEFacilitationError(SEError): the base of every error of the facilitation. SEError is hscaffold.core.exception.SEError, with constructor (cause: str, action: str) and attributes cause and action. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums.ExitCode).\n- class SEFacilitationAgentFailed(SEFacilitationError): raised when an agent of the panel or of a technique fails or gives no readable proposals. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE.\n- class SEFacilitationTopicUnknown(SEFacilitationError): raised when the topic asked for is not in the record. EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.\n\nModule hscaffold.module.setup.interview.facilitation.agent.agent:\n- class ProposalAgent(ABC): an agent that reads the record and proposes.\n  - @abstractmethod async def propose(self, ask: PanelAsk) -> List[PanelProposal]: the proposals of the ask's author (ask.role or ask.technique) on ask.topic_id. Each has the ask's role, technique and topic_id, and the list may be empty. Raises SEFacilitationAgentFailed.\n\nModule hscaffold.module.setup.interview.facilitation.panel.panel:\n- class InterviewPanel: the panel of role agents, each reading the record alone (UC-F11-08 steps 2 to 4).\n  - ROLES: ClassVar[Tuple[PanelRole, ...]] = (PanelRole.ANALYST, PanelRole.PRODUCT_MANAGER, PanelRole.UX_DESIGNER, PanelRole.ARCHITECT, PanelRole.PRODUCT_OWNER)\n  - def __init__(self, agent: ProposalAgent, logger: Optional[Logger] = None) -> None; attributes agent and logger.\n  - def merge(self, found: Sequence[Sequence[PanelProposal]]) -> List[PanelProposal]: the proposals in order. A proposal is dropped when its question, case-folded with its whitespace collapsed to single spaces, equals an earlier one's, so the first author is kept.\n  - async def read(self, record_text: str, topic_id: str, roles: Optional[Sequence[PanelRole]] = None) -> List[PanelProposal]:\n    - Builds one PanelAsk(role=role, topic_id=topic_id, record_text=record_text) per role: ROLES when roles is None, else the roles given, each once, in the order given.\n    - Asks them all at once with asyncio.gather, so that no ask holds another role's proposals.\n    - Returns merge() of the results, in role order.\n    - Raises SEFacilitationAgentFailed when any role's agent raises it: the first failing role's error, re-raised after every ask has ended.\n    - An empty roles sequence asks no agent and returns [].\n\nIt is built on these models:\n- PanelRole: hscaffold.model.module.setup.interview.panel.enums.\n- PanelAsk: hscaffold.model.module.setup.interview.panel.ask.ask, with fields role: Optional[PanelRole], technique: Optional[FacilitationTechnique], topic_id: str and record_text: str, and exactly one of role and technique.\n- PanelProposal: hscaffold.model.module.setup.interview.panel.proposal.proposal, with fields role: Optional[PanelRole], technique: Optional[FacilitationTechnique], topic_id: str, question: str, reason: str, options: List[QuestionOption] (2 to 4, the recommended one first), and the property made_by -> str (the role value, else the technique value).",
    "done_when": "`uv run pytest tests/module/setup/interview/facilitation/panel tests/module/setup/interview/facilitation/exception -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/setup/interview/facilitation` and `uv run mypy src/hscaffold/module/setup/interview/facilitation` print no error.",
    "interface": "Package hscaffold.module.setup.interview.facilitation.exception (folder src/hscaffold/module/setup/interview/facilitation/exception/, file facilitation_errors.py, re-exported by __init__.py in a sorted __all__):\n- class SEFacilitationError(SEError): the base of every error of the facilitation. SEError is hscaffold.core.exception.SEError, with constructor (cause: str, action: str) and attributes cause and action. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums.ExitCode).\n- class SEFacilitationAgentFailed(SEFacilitationError): raised when an agent of the panel or of a technique fails or gives no readable proposals. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE.\n- class SEFacilitationTopicUnknown(SEFacilitationError): raised when the topic asked for is not in the record. EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.\n\nModule hscaffold.module.setup.interview.facilitation.agent.agent:\n- class ProposalAgent(ABC): an agent that reads the record and proposes.\n  - @abstractmethod async def propose(self, ask: PanelAsk) -> List[PanelProposal]: the proposals of the ask's author (ask.role or ask.technique) on ask.topic_id. Each has the ask's role, technique and topic_id, and the list may be empty. Raises SEFacilitationAgentFailed.\n\nModule hscaffold.module.setup.interview.facilitation.panel.panel:\n- class InterviewPanel: the panel of role agents, each reading the record alone (UC-F11-08 steps 2 to 4).\n  - ROLES: ClassVar[Tuple[PanelRole, ...]] = (PanelRole.ANALYST, PanelRole.PRODUCT_MANAGER, PanelRole.UX_DESIGNER, PanelRole.ARCHITECT, PanelRole.PRODUCT_OWNER)\n  - def __init__(self, agent: ProposalAgent, logger: Optional[Logger] = None) -> None; attributes agent and logger.\n  - def merge(self, found: Sequence[Sequence[PanelProposal]]) -> List[PanelProposal]: the proposals in order. A proposal is dropped when its question, case-folded with its whitespace collapsed to single spaces, equals an earlier one's, so the first author is kept.\n  - async def read(self, record_text: str, topic_id: str, roles: Optional[Sequence[PanelRole]] = None) -> List[PanelProposal]:\n    - Builds one PanelAsk(role=role, topic_id=topic_id, record_text=record_text) per role: ROLES when roles is None, else the roles given, each once, in the order given.\n    - Asks them all at once with asyncio.gather, so that no ask holds another role's proposals.\n    - Returns merge() of the results, in role order.\n    - Raises SEFacilitationAgentFailed when any role's agent raises it: the first failing role's error, re-raised after every ask has ended.\n    - An empty roles sequence asks no agent and returns [].\n\nIt is built on these models:\n- PanelRole: hscaffold.model.module.setup.interview.panel.enums.\n- PanelAsk: hscaffold.model.module.setup.interview.panel.ask.ask, with fields role: Optional[PanelRole], technique: Optional[FacilitationTechnique], topic_id: str and record_text: str, and exactly one of role and technique.\n- PanelProposal: hscaffold.model.module.setup.interview.panel.proposal.proposal, with fields role: Optional[PanelRole], technique: Optional[FacilitationTechnique], topic_id: str, question: str, reason: str, options: List[QuestionOption] (2 to 4, the recommended one first), and the property made_by -> str (the role value, else the technique value).",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "Implement ProposalChoice: one proposal at a time, recorded only when the person chooses it",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K08",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/setup/interview/facilitation/choice/__init__.py",
      "src/hscaffold/module/setup/interview/facilitation/choice/choice.py",
      "src/hscaffold/model/module/setup/interview/question/question.py"
    ],
    "brief": "Implement ProposalChoice so that tests/module/setup/interview/facilitation/choice/ of K05 passes, exactly on the interface of this task.\n\nSpecifications: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md (BR-F11-03), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md (BR-F11-04), docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md (E-F11-04), docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08: steps 4 and 5, alternative flow 3, error flow 3).\n\nShow each question through the existing QuestionScreen (S-F11-01) and record through the existing AnswerRecorder (src/hscaffold/module/setup/interview/answer/recorder.py). Do not change either. No answer's text is logged. Follow AGENT.md and CLAUDE.md: File shape and banners, Logging (ERROR before raising SEFacilitationTopicUnknown), Messages (the exception-and-log-messages skill), Docstrings, Imports, Typing, and match/case where it branches on an enum. Change no other file.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.setup.interview.facilitation.choice.choice:\n- class ProposalChoice: shows the proposals one at a time, the recommended option first, and records only what the person chooses, as the person's answer (BR-F11-03, BR-F11-04).\n  - FREE: ClassVar[str] = \"0\"; REJECT: ClassVar[str] = \"reject\"; STOP: ClassVar[str] = \"stop\"\n  - MADE_BY: ClassVar[str] = \"Proposed by {author}: {reason}\"\n  - ACTIONS: ClassVar[str] = 'Type a number to keep that option, 0 to type your own answer, \"reject\" to drop the proposal or \"stop\" to end.'\n  - TYPE_ANSWER: ClassVar[str] = \"Type your answer.\"\n  - def __init__(self, today: date, console: Optional[TerminalConsole] = None, recorder: Optional[AnswerRecorder] = None, screen: Optional[QuestionScreen] = None, logger: Optional[Logger] = None) -> None. Attributes: today; console (TerminalConsole() when None); recorder (AnswerRecorder() when None); screen (QuestionScreen(self.console) when None); logger.\n  - def question(self, record: InterviewRecord, proposal: PanelProposal) -> InterviewQuestion. The question has:\n    - id: f\"{proposal.topic_id}.{n}\", with n one more than the highest n of the topic's answer ids (1 for a topic with none)\n    - topic_id, topic_title and part: from the record's topic\n    - position: the 1-based rank of the topic among the record's topics of the same part; total: their count\n    - text: proposal.question\n    - options: the proposal's options in their order, each a copy with proposed_from=proposal.made_by\n    - harness_key: None\n    It raises SEFacilitationTopicUnknown when the record has no topic proposal.topic_id.\n  - def choose(self, record: InterviewRecord, proposals: Sequence[PanelProposal], person: str) -> InterviewRecord. For each proposal in order, one at a time, it builds question(current record, proposal), calls screen.display(question) and console.write(MADE_BY.format(author=proposal.made_by, reason=proposal.reason)), then reads console.read(ACTIONS):\n    - An option number, \"1\" to str(len(options)): recorder.choose(record, question, option.id, person, today), so the answer is answered, given by person, with the author as its source.\n    - FREE: reads console.read(TYPE_ANSWER). A non-empty text gives recorder.type_answer(record, question, text, person, today). An empty text or None drops the proposal.\n    - REJECT: drops the proposal and records nothing.\n    - STOP, or None (end of input): stops. This proposal and the ones not shown yet are dropped.\n    - Any other reply: ACTIONS is asked again for the same proposal.\n    Replies are compared stripped and case-folded. It returns the new record, which holds only the options kept and the answers typed, each answered and given by person. No proposal is ever recorded unchosen or in state proposed. It raises SEFacilitationTopicUnknown.\n\nIt is built on:\n- PanelProposal: hscaffold.model.module.setup.interview.panel.proposal.proposal, with role, technique, topic_id, question, reason, options: List[QuestionOption] and the property made_by -> str.\n- InterviewRecord: hscaffold.model.module.setup.interview.record.record, with topics and topic(topic_id) -> Optional[InterviewTopic].\n- InterviewQuestion: hscaffold.model.module.setup.interview.question.question.\n- QuestionOption: hscaffold.model.module.setup.interview.question.option.option.\n- AnswerRecorder: hscaffold.module.setup.interview.answer.recorder, with choose and type_answer.\n- QuestionScreen: hscaffold.module.setup.interview.question.screen, with display(question).\n- TerminalConsole: hscaffold.core.terminal.output.console.console, with write(text) and read(question) -> Optional[str].\n- SEFacilitationTopicUnknown: hscaffold.module.setup.interview.facilitation.exception.",
    "done_when": "`uv run pytest tests/module/setup/interview/facilitation/choice -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/setup/interview/facilitation/choice` and `uv run mypy src/hscaffold/module/setup/interview/facilitation` print no error.",
    "interface": "Module hscaffold.module.setup.interview.facilitation.choice.choice:\n- class ProposalChoice: shows the proposals one at a time, the recommended option first, and records only what the person chooses, as the person's answer (BR-F11-03, BR-F11-04).\n  - FREE: ClassVar[str] = \"0\"; REJECT: ClassVar[str] = \"reject\"; STOP: ClassVar[str] = \"stop\"\n  - MADE_BY: ClassVar[str] = \"Proposed by {author}: {reason}\"\n  - ACTIONS: ClassVar[str] = 'Type a number to keep that option, 0 to type your own answer, \"reject\" to drop the proposal or \"stop\" to end.'\n  - TYPE_ANSWER: ClassVar[str] = \"Type your answer.\"\n  - def __init__(self, today: date, console: Optional[TerminalConsole] = None, recorder: Optional[AnswerRecorder] = None, screen: Optional[QuestionScreen] = None, logger: Optional[Logger] = None) -> None. Attributes: today; console (TerminalConsole() when None); recorder (AnswerRecorder() when None); screen (QuestionScreen(self.console) when None); logger.\n  - def question(self, record: InterviewRecord, proposal: PanelProposal) -> InterviewQuestion. The question has:\n    - id: f\"{proposal.topic_id}.{n}\", with n one more than the highest n of the topic's answer ids (1 for a topic with none)\n    - topic_id, topic_title and part: from the record's topic\n    - position: the 1-based rank of the topic among the record's topics of the same part; total: their count\n    - text: proposal.question\n    - options: the proposal's options in their order, each a copy with proposed_from=proposal.made_by\n    - harness_key: None\n    It raises SEFacilitationTopicUnknown when the record has no topic proposal.topic_id.\n  - def choose(self, record: InterviewRecord, proposals: Sequence[PanelProposal], person: str) -> InterviewRecord. For each proposal in order, one at a time, it builds question(current record, proposal), calls screen.display(question) and console.write(MADE_BY.format(author=proposal.made_by, reason=proposal.reason)), then reads console.read(ACTIONS):\n    - An option number, \"1\" to str(len(options)): recorder.choose(record, question, option.id, person, today), so the answer is answered, given by person, with the author as its source.\n    - FREE: reads console.read(TYPE_ANSWER). A non-empty text gives recorder.type_answer(record, question, text, person, today). An empty text or None drops the proposal.\n    - REJECT: drops the proposal and records nothing.\n    - STOP, or None (end of input): stops. This proposal and the ones not shown yet are dropped.\n    - Any other reply: ACTIONS is asked again for the same proposal.\n    Replies are compared stripped and case-folded. It returns the new record, which holds only the options kept and the answers typed, each answered and given by person. No proposal is ever recorded unchosen or in state proposed. It raises SEFacilitationTopicUnknown.\n\nIt is built on:\n- PanelProposal: hscaffold.model.module.setup.interview.panel.proposal.proposal, with role, technique, topic_id, question, reason, options: List[QuestionOption] and the property made_by -> str.\n- InterviewRecord: hscaffold.model.module.setup.interview.record.record, with topics and topic(topic_id) -> Optional[InterviewTopic].\n- InterviewQuestion: hscaffold.model.module.setup.interview.question.question.\n- QuestionOption: hscaffold.model.module.setup.interview.question.option.option.\n- AnswerRecorder: hscaffold.module.setup.interview.answer.recorder, with choose and type_answer.\n- QuestionScreen: hscaffold.module.setup.interview.question.screen, with display(question).\n- TerminalConsole: hscaffold.core.terminal.output.console.console, with write(text) and read(question) -> Optional[str].\n- SEFacilitationTopicUnknown: hscaffold.module.setup.interview.facilitation.exception.",
    "wave": 3
  },
  {
    "id": "K13",
    "title": "Implement ObjectiveBandAsk: the three bands asked, one value kept, open bands left with a question",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/setup/interview/facilitation/band/__init__.py",
      "src/hscaffold/module/setup/interview/facilitation/band/band.py"
    ],
    "brief": "Implement ObjectiveBandAsk so that tests/module/setup/interview/facilitation/band/ of K06 passes, exactly on the interface of this task.\n\nSpecifications: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-08-objectives-are-stated-in-three-bands.md (BR-F11-08), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47: ask, never refuse), docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md (E-F11-04), docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08 step 7).\n\nRecord through the existing AnswerRecorder (src/hscaffold/module/setup/interview/answer/recorder.py) and do not change it. No band value is logged: log counts and band names only. Follow AGENT.md and CLAUDE.md: File shape and banners, Logging, Docstrings, Imports, Typing, and match/case on ObjectiveBand where it branches. Change no other file.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.setup.interview.facilitation.band.band:\n- class ObjectiveBandAsk: asks each objective for its three bands, Passable, Good and Excellent. It keeps a value given and never refuses (BR-F11-08, D47).\n  - BAND_QUESTION: ClassVar[str] = \"Which value is {band} for {name}? Press Enter to leave it open.\"\n  - OPEN_REASON: ClassVar[str] = \"Which value is {band} for {name}?\"\n  - KEPT: ClassVar[str] = \"{band}: {value}.\"\n  - {band} is always band.value.capitalize() (\"Passable\", \"Good\", \"Excellent\"), and {name} is the objective's name.\n  - def __init__(self, today: date, console: Optional[TerminalConsole] = None, recorder: Optional[AnswerRecorder] = None, logger: Optional[Logger] = None) -> None. Attributes: today; console (TerminalConsole() when None); recorder (AnswerRecorder() when None); logger.\n  - def missing(self, objective: InterviewObjective) -> List[ObjectiveBand]: the bands with no value, in ObjectiveBand order. [] for an objective with scaled False.\n  - def ask(self, objective: InterviewObjective) -> InterviewObjective:\n    - Keeps every value given.\n    - For each missing band, in order, reads console.read(BAND_QUESTION.format(band=..., name=objective.name)).\n    - A non-empty reply fills the band. An empty reply leaves it open. None (end of input) leaves it and every later band open, and asks no more.\n    - Returns a new objective, and never raises for an objective with one value.\n  - def record(self, record: InterviewRecord, question: InterviewQuestion, objective: InterviewObjective, person: str) -> InterviewRecord:\n    - Records recorder.type_answer(record, question, text, person, today). The text is KEPT.format(band=..., value=...) for each band with a value, in band order, joined by one space.\n    - Then, for each band of missing(objective), records recorder.leave_open(record, open_question, OPEN_REASON.format(band=..., name=objective.name), person, today). open_question is question.model_copy(update={\"id\": f\"{question.topic_id}.{n}\", \"text\": OPEN_REASON.format(...), \"options\": [], \"harness_key\": None}), with n one more than the highest n of the topic's answer ids in the current record.\n    - Returns the new record.\n    - Raises SEInterviewTopicUnknown (hscaffold.module.setup.interview.exception, from AnswerRecorder) when the record has no topic question.topic_id.\n\nIt is built on:\n- ObjectiveBand: hscaffold.model.module.setup.interview.objective.enums, with PASSABLE, GOOD and EXCELLENT in that order.\n- InterviewObjective: hscaffold.model.module.setup.interview.objective.objective, with name, passable, good and excellent (Optional[str]), scaled (bool, default True) and value(band) -> Optional[str]. At least one band has a value.\n- InterviewRecord: hscaffold.model.module.setup.interview.record.record.\n- InterviewQuestion: hscaffold.model.module.setup.interview.question.question.\n- AnswerRecorder: hscaffold.module.setup.interview.answer.recorder, with type_answer and leave_open.\n- TerminalConsole: hscaffold.core.terminal.output.console.console, with read(question) -> Optional[str].",
    "done_when": "`uv run pytest tests/module/setup/interview/facilitation/band -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/setup/interview/facilitation/band` and `uv run mypy src/hscaffold/module/setup/interview/facilitation` print no error.",
    "interface": "Module hscaffold.module.setup.interview.facilitation.band.band:\n- class ObjectiveBandAsk: asks each objective for its three bands, Passable, Good and Excellent. It keeps a value given and never refuses (BR-F11-08, D47).\n  - BAND_QUESTION: ClassVar[str] = \"Which value is {band} for {name}? Press Enter to leave it open.\"\n  - OPEN_REASON: ClassVar[str] = \"Which value is {band} for {name}?\"\n  - KEPT: ClassVar[str] = \"{band}: {value}.\"\n  - {band} is always band.value.capitalize() (\"Passable\", \"Good\", \"Excellent\"), and {name} is the objective's name.\n  - def __init__(self, today: date, console: Optional[TerminalConsole] = None, recorder: Optional[AnswerRecorder] = None, logger: Optional[Logger] = None) -> None. Attributes: today; console (TerminalConsole() when None); recorder (AnswerRecorder() when None); logger.\n  - def missing(self, objective: InterviewObjective) -> List[ObjectiveBand]: the bands with no value, in ObjectiveBand order. [] for an objective with scaled False.\n  - def ask(self, objective: InterviewObjective) -> InterviewObjective:\n    - Keeps every value given.\n    - For each missing band, in order, reads console.read(BAND_QUESTION.format(band=..., name=objective.name)).\n    - A non-empty reply fills the band. An empty reply leaves it open. None (end of input) leaves it and every later band open, and asks no more.\n    - Returns a new objective, and never raises for an objective with one value.\n  - def record(self, record: InterviewRecord, question: InterviewQuestion, objective: InterviewObjective, person: str) -> InterviewRecord:\n    - Records recorder.type_answer(record, question, text, person, today). The text is KEPT.format(band=..., value=...) for each band with a value, in band order, joined by one space.\n    - Then, for each band of missing(objective), records recorder.leave_open(record, open_question, OPEN_REASON.format(band=..., name=objective.name), person, today). open_question is question.model_copy(update={\"id\": f\"{question.topic_id}.{n}\", \"text\": OPEN_REASON.format(...), \"options\": [], \"harness_key\": None}), with n one more than the highest n of the topic's answer ids in the current record.\n    - Returns the new record.\n    - Raises SEInterviewTopicUnknown (hscaffold.module.setup.interview.exception, from AnswerRecorder) when the record has no topic question.topic_id.\n\nIt is built on:\n- ObjectiveBand: hscaffold.model.module.setup.interview.objective.enums, with PASSABLE, GOOD and EXCELLENT in that order.\n- InterviewObjective: hscaffold.model.module.setup.interview.objective.objective, with name, passable, good and excellent (Optional[str]), scaled (bool, default True) and value(band) -> Optional[str]. At least one band has a value.\n- InterviewRecord: hscaffold.model.module.setup.interview.record.record.\n- InterviewQuestion: hscaffold.model.module.setup.interview.question.question.\n- AnswerRecorder: hscaffold.module.setup.interview.answer.recorder, with type_answer and leave_open.\n- TerminalConsole: hscaffold.core.terminal.output.console.console, with read(question) -> Optional[str].",
    "wave": 3
  },
  {
    "id": "K16",
    "title": "Update the README and graph of src/hscaffold/model/module/setup/interview for the panel and objective models",
    "agent": "doc-writer",
    "depends_on": [
      "K08",
      "K09"
    ],
    "files": [
      "src/hscaffold/model/module/setup/interview/README.md",
      "src/hscaffold/model/module/setup/interview/.graphify/"
    ],
    "brief": "Update src/hscaffold/model/module/setup/interview/README.md for the new models of K08 and K09:\n- the panel models: PanelRole, FacilitationTechnique, PanelProposal, PanelAsk and PanelBriefs, in src/hscaffold/model/module/setup/interview/panel/;\n- the objective models: ObjectiveBand and InterviewObjective, in src/hscaffold/model/module/setup/interview/objective/.\n\nSay what each model holds and the rule it enforces:\n- a proposal has exactly one author, a role or a technique, and its recommended option first (BR-F11-04);\n- an objective has three bands, keeps one value and is never refused for missing bands (BR-F11-08).\nAdd them to the Mermaid diagram, then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/setup/interview`.\n\nKeep the README's existing shape (the readme skill, .claude/skills/readme/), in plain British English with no em dash. Link the pages: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-08-objectives-are-stated-in-three-bands.md (BR-F11-08), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md (BR-F11-03), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md (BR-F11-04). Do not touch src/hscaffold/model/README.md, which is a container the run redraws. Change no code.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/setup/interview` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K22",
    "title": "Read the interview catalogues, coverage, fragments and proposal markers from app.yaml",
    "agent": "implementer",
    "depends_on": [
      "K18",
      "K21"
    ],
    "files": [
      "src/hscaffold/module/setup/interview/catalog/catalog.py",
      "src/hscaffold/module/setup/interview/catalog/coverage/coverage.py",
      "src/hscaffold/module/setup/interview/question/proposal/scan.py",
      "src/hscaffold/module/setup/interview/catalog/functional.yaml",
      "src/hscaffold/module/setup/interview/catalog/technical.yaml",
      "src/hscaffold/module/setup/interview/catalog/coverage/<project>.yaml",
      "src/hscaffold/module/setup/interview/question/proposal/proposal-markers.yaml",
      "src/hscaffold/extension/pack/python/interview.yaml",
      "src/hscaffold/extension/pack/typescript/interview.yaml",
      "tests/module/setup/interview/catalog/catalog/helpers.py",
      "tests/module/setup/interview/catalog/catalog/test_load.py",
      "tests/module/setup/interview/catalog/catalog/test_page.py",
      "tests/module/setup/interview/catalog/test_fragment.py",
      "tests/module/setup/interview/catalog/coverage/coverage/test_check.py",
      "tests/module/setup/interview/catalog/coverage/coverage/test_page.py",
      "tests/module/setup/interview/question/proposal/test_scan.py",
      "tests/module/setup/interview/catalog/coverage/coverage/test_missing_section.py"
    ],
    "brief": "Move the interview's YAML into app.yaml.\n\nSource: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).\n\nEach reader keeps its public methods, its models, its errors and the argument a test gives it today (a folder or a path on disk). Only its default changes: AppConfigFile().section(<keys>) instead of its own YAML file, and a folder of src/hscaffold/conf/templates/ instead of a folder of the code. Move each file with its content unchanged and delete the old one: the task that changes a reader moves its files. A YAML or template problem still raises the reader's own error, from the cause.\n- A pack from outside the engine (a Git source, T3.27) still gives its own interview.yaml from its folder.\n- An error message names app.yaml and the section when the shipped data is at fault.\n- Delete the six YAML files. Change a test only where it names the old place of a file. A test that fails for another reason is a fault of the code: fix the code.\n\nInterface:\n- hscaffold.module.setup.interview.catalog.catalog.CatalogFile: reads interview-catalog.functional and interview-catalog.technical, and the fragment of a shipped pack from pack.<pack>.interview. folder and packs_folder stay for a catalogue or packs on disk: when given, the YAML files there are read as today.\n- hscaffold.module.setup.interview.catalog.coverage.coverage.CoverageFile: reads interview-coverage.<project>; folder stays for a file on disk.\n- hscaffold.module.setup.interview.question.proposal.scan.ProposalScan: reads proposal-markers; markers_path stays for a file on disk.\nAppConfigFile is hscaffold.core.config.app.file.AppConfigFile (K21): section(*keys) -> JsonValue, find(*keys) -> Optional[JsonValue], templates(*owner) -> Path, owner_of(module) -> Tuple[str, ...], templates_of(module) -> Path. It raises SEAppConfigUnreadable and SEAppConfigSectionMissing (hscaffold.core.config.app.exception).",
    "done_when": "`uv run pytest tests/module/setup/interview tests/e2e/interview -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/setup/interview` and `uv run mypy src/hscaffold/module/setup/interview` print no error.",
    "interface": "- hscaffold.module.setup.interview.catalog.catalog.CatalogFile: reads interview-catalog.functional and interview-catalog.technical, and the fragment of a shipped pack from pack.<pack>.interview. folder and packs_folder stay for a catalogue or packs on disk: when given, the YAML files there are read as today.\n- hscaffold.module.setup.interview.catalog.coverage.coverage.CoverageFile: reads interview-coverage.<project>; folder stays for a file on disk.\n- hscaffold.module.setup.interview.question.proposal.scan.ProposalScan: reads proposal-markers; markers_path stays for a file on disk.\nAppConfigFile is hscaffold.core.config.app.file.AppConfigFile (K21): section(*keys) -> JsonValue, find(*keys) -> Optional[JsonValue], templates(*owner) -> Path, owner_of(module) -> Tuple[str, ...], templates_of(module) -> Path. It raises SEAppConfigUnreadable and SEAppConfigSectionMissing (hscaffold.core.config.app.exception).",
    "wave": 3
  },
  {
    "id": "K23",
    "title": "Read the spec kinds and templates from app.yaml, and move the page templates to conf/templates/spec/",
    "agent": "implementer",
    "depends_on": [
      "K18",
      "K21"
    ],
    "files": [
      "src/hscaffold/module/spec/page/kind/kind.py",
      "src/hscaffold/module/spec/tree/tree.py",
      "src/hscaffold/module/spec/page/template/template.py",
      "src/hscaffold/module/spec/page/kind/kinds.yaml",
      "src/hscaffold/module/spec/tree/kinds.yaml",
      "src/hscaffold/module/spec/page/template/templates.yaml",
      "src/hscaffold/module/spec/page/template/pages/",
      "src/hscaffold/module/spec/page/template/readmes/",
      "src/hscaffold/conf/templates/spec/",
      "tests/module/spec/page/kind/test_catalog.py",
      "tests/module/spec/page/template/test_set.py",
      "tests/module/spec/folder/test_init.py",
      "tests/module/spec/page/creation/helpers.py",
      "tests/module/spec/check/helpers.py",
      "tests/module/spec/page/creation/test_create.py"
    ],
    "brief": "Move the specifications' YAML into app.yaml and their templates into src/hscaffold/conf/templates/spec/.\n\nSource: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).\n\nEach reader keeps its public methods, its models, its errors and the argument a test gives it today (a folder or a path on disk). Only its default changes: AppConfigFile().section(<keys>) instead of its own YAML file, and a folder of src/hscaffold/conf/templates/ instead of a folder of the code. Move each file with its content unchanged and delete the old one: the task that changes a reader moves its files. A YAML or template problem still raises the reader's own error, from the cause.\n- Move page/template/pages/ and page/template/readmes/ to src/hscaffold/conf/templates/spec/pages/ and spec/readmes/ (18 Markdown files).\n- What `hscaffold spec init` and `spec new` write is the same, byte for byte, and a project's own template (T3.05) still wins.\n- Delete the three YAML files. Change a test only where it names the old place of a file. A test that fails for another reason is a fault of the code: fix the code.\n\nInterface:\n- hscaffold.module.spec.page.kind.kind.SpecKindCatalog: reads the section given, spec-kinds by default. Constructor (folder: Optional[Path] = None, section: str = 'spec-kinds', logger: Optional[Logger] = None); folder stays for a kinds.yaml on disk.\n- hscaffold.module.spec.tree.tree.SpecTree: its default kinds are SpecKindCatalog().kinds() + SpecKindCatalog(section='spec-tree-kinds').kinds().\n- hscaffold.module.spec.page.template.template.SpecPageTemplate: reads spec-templates, and the template files from conf/templates/spec/ (attribute folder); folder stays for a templates.yaml and its files on disk.\nAppConfigFile is hscaffold.core.config.app.file.AppConfigFile (K21): section(*keys) -> JsonValue, find(*keys) -> Optional[JsonValue], templates(*owner) -> Path, owner_of(module) -> Tuple[str, ...], templates_of(module) -> Path. It raises SEAppConfigUnreadable and SEAppConfigSectionMissing (hscaffold.core.config.app.exception).",
    "done_when": "`uv run pytest tests/module/spec tests/command/spec -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/spec` and `uv run mypy src/hscaffold/module/spec` print no error.",
    "interface": "- hscaffold.module.spec.page.kind.kind.SpecKindCatalog: reads the section given, spec-kinds by default. Constructor (folder: Optional[Path] = None, section: str = 'spec-kinds', logger: Optional[Logger] = None); folder stays for a kinds.yaml on disk.\n- hscaffold.module.spec.tree.tree.SpecTree: its default kinds are SpecKindCatalog().kinds() + SpecKindCatalog(section='spec-tree-kinds').kinds().\n- hscaffold.module.spec.page.template.template.SpecPageTemplate: reads spec-templates, and the template files from conf/templates/spec/ (attribute folder); folder stays for a templates.yaml and its files on disk.\nAppConfigFile is hscaffold.core.config.app.file.AppConfigFile (K21): section(*keys) -> JsonValue, find(*keys) -> Optional[JsonValue], templates(*owner) -> Path, owner_of(module) -> Tuple[str, ...], templates_of(module) -> Path. It raises SEAppConfigUnreadable and SEAppConfigSectionMissing (hscaffold.core.config.app.exception).",
    "wave": 3
  },
  {
    "id": "K24",
    "title": "Move the AI adapters' templates to conf/templates/adapter/ai/ and their catalogues to app.yaml",
    "agent": "implementer",
    "depends_on": [
      "K18",
      "K21"
    ],
    "files": [
      "src/hscaffold/extension/adapter/lookup/lookup.py",
      "src/hscaffold/extension/adapter/ai/tool.py",
      "src/hscaffold/module/lifecycle/upgrade/render/render.py",
      "src/hscaffold/module/setup/generation/step/file/file.py",
      "src/hscaffold/extension/adapter/ai/antigravity/templates/",
      "src/hscaffold/extension/adapter/ai/claude/templates/",
      "src/hscaffold/extension/adapter/ai/codex/templates/",
      "src/hscaffold/extension/adapter/ai/cursor/templates/",
      "src/hscaffold/extension/adapter/ai/gemini/templates/",
      "src/hscaffold/conf/templates/adapter/ai/",
      "tests/extension/adapter/ai/antigravity/templates/test_catalog.py",
      "tests/extension/adapter/ai/antigravity/templates/test_generation.py",
      "tests/extension/adapter/ai/antigravity/surface/test_surfaces.py",
      "tests/extension/adapter/ai/antigravity/rule/test_rule.py",
      "tests/extension/adapter/ai/cursor/templates/test_catalog.py",
      "tests/extension/adapter/ai/cursor/templates/test_generation.py",
      "tests/extension/adapter/ai/cursor/templates/test_rendering.py",
      "tests/extension/adapter/ai/cursor/surface/test_surfaces.py",
      "tests/extension/adapter/ai/gemini/templates/test_catalog.py",
      "tests/extension/adapter/ai/gemini/templates/test_generation.py",
      "tests/extension/adapter/ai/gemini/surface/test_surfaces.py",
      "tests/extension/adapter/ai/codex/test_files.py",
      "tests/extension/adapter/lookup/test_lookup.py",
      "tests/engine/managed/generation/scan/test_shipped.py"
    ],
    "brief": "Move the AI adapters' templates and template catalogues.\n\nSource: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).\n\nEach reader keeps its public methods, its models, its errors and the argument a test gives it today (a folder or a path on disk). Only its default changes: AppConfigFile().section(<keys>) instead of its own YAML file, and a folder of src/hscaffold/conf/templates/ instead of a folder of the code. Move each file with its content unchanged and delete the old one: the task that changes a reader moves its files. A YAML or template problem still raises the reader's own error, from the cause.\n- Move src/hscaffold/extension/adapter/ai/<adapter>/templates/ to src/hscaffold/conf/templates/adapter/ai/<adapter>/ for antigravity, claude, codex, cursor and gemini, with every file (Markdown, JSON, TOML, .rules, .mdc) and its path below the folder unchanged. The three templates.yaml files are sections of app.yaml now: delete them.\n- What `hscaffold init` and `upgrade` write is the same, byte for byte.\n- tests/engine/managed/generation/scan/test_shipped.py scans the shipped templates: point it at the new folder, and make it fail when it finds no file.\n- Change a test only where it names the old place of a file. A test that fails for another reason is a fault of the code: fix the code.\n\nInterface:\n- hscaffold.extension.adapter.lookup.lookup.AdapterLookup.templates_folder(adapter) -> Path and hscaffold.extension.adapter.ai.tool.AiToolAdapter._templates_folder() -> Path: AppConfigFile().templates_of(<the module of the adapter's class>), so conf/templates/adapter/ai/<folder of the adapter>/ for a shipped one and the folder 'templates' beside the module for any other.\n- hscaffold.module.lifecycle.upgrade.render.render.ScopeRender and hscaffold.module.setup.generation.step.file.file.StepFiles: the catalogue of an AI adapter's templates is find(*owner_of(<module>), 'templates'), then a templates.yaml in the templates folder (a third party's or a test's), then a file named by the template id, as today.\nAppConfigFile is hscaffold.core.config.app.file.AppConfigFile (K21): section(*keys) -> JsonValue, find(*keys) -> Optional[JsonValue], templates(*owner) -> Path, owner_of(module) -> Tuple[str, ...], templates_of(module) -> Path. It raises SEAppConfigUnreadable and SEAppConfigSectionMissing (hscaffold.core.config.app.exception).",
    "done_when": "`uv run pytest tests/extension/adapter tests/engine/managed tests/module/lifecycle tests/module/setup/generation tests/contract/ai -n 2` passes (leave out a folder that does not exist), `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold` and `uv run mypy src/hscaffold` print no error.",
    "interface": "- hscaffold.extension.adapter.lookup.lookup.AdapterLookup.templates_folder(adapter) -> Path and hscaffold.extension.adapter.ai.tool.AiToolAdapter._templates_folder() -> Path: AppConfigFile().templates_of(<the module of the adapter's class>), so conf/templates/adapter/ai/<folder of the adapter>/ for a shipped one and the folder 'templates' beside the module for any other.\n- hscaffold.module.lifecycle.upgrade.render.render.ScopeRender and hscaffold.module.setup.generation.step.file.file.StepFiles: the catalogue of an AI adapter's templates is find(*owner_of(<module>), 'templates'), then a templates.yaml in the templates folder (a third party's or a test's), then a file named by the template id, as today.\nAppConfigFile is hscaffold.core.config.app.file.AppConfigFile (K21): section(*keys) -> JsonValue, find(*keys) -> Optional[JsonValue], templates(*owner) -> Path, owner_of(module) -> Tuple[str, ...], templates_of(module) -> Path. It raises SEAppConfigUnreadable and SEAppConfigSectionMissing (hscaffold.core.config.app.exception).",
    "wave": 3
  },
  {
    "id": "K26",
    "title": "Read the scan patterns, comment styles, vendor words and model catalogues from app.yaml, and move the Git adapters' templates",
    "agent": "implementer",
    "depends_on": [
      "K18",
      "K21"
    ],
    "files": [
      "src/hscaffold/engine/managed/generation/scan/scan.py",
      "src/hscaffold/engine/managed/override/override.py",
      "src/hscaffold/engine/managed/generation/scan/scan-patterns.yaml",
      "src/hscaffold/extension/registry/source/manifest/manifest.py",
      "src/hscaffold/extension/registry/source/manifest/vendor.yaml",
      "src/hscaffold/extension/catalog/provider/provider.py",
      "src/hscaffold/extension/catalog/data/",
      "src/hscaffold/extension/adapter/git/github/templates/",
      "src/hscaffold/extension/adapter/git/gitlab/templates/",
      "src/hscaffold/conf/templates/adapter/git/",
      "tests/engine/managed/generation/scan/test_pattern_file.py",
      "tests/engine/managed/generation/scan/test_detection.py",
      "tests/engine/managed/override/override/merge/test_comment_style.py",
      "tests/extension/registry/source/manifest/test_check.py",
      "tests/extension/catalog/provider/test_file.py",
      "tests/extension/adapter/git/github/github/repository/test_tracking.py",
      "tests/extension/adapter/git/gitlab/gitlab/test_issue.py"
    ],
    "brief": "Move the last YAML files and the Git adapters' templates.\n\nSource: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).\n\nEach reader keeps its public methods, its models, its errors and the argument a test gives it today (a folder or a path on disk). Only its default changes: AppConfigFile().section(<keys>) instead of its own YAML file, and a folder of src/hscaffold/conf/templates/ instead of a folder of the code. Move each file with its content unchanged and delete the old one: the task that changes a reader moves its files. A YAML or template problem still raises the reader's own error, from the cause.\n- Move the GitHub issue forms to src/hscaffold/conf/templates/adapter/git/github/form/ and the GitLab issue templates to src/hscaffold/conf/templates/adapter/git/gitlab/issue/, byte for byte. The GraphQL queries (*.graphql) stay where they are.\n- Delete scan-patterns.yaml, vendor.yaml and the folder extension/catalog/data/.\n- tests/extension/registry/test_name_list.py must still pass: the registry code names no pack or adapter.\n- The sections are read when needed, not at import, so that a command that uses none of them does not read app.yaml.\n- Change a test only where it names the old place of a file. A test that fails for another reason is a fault of the code: fix the code.\n\nInterface:\n- hscaffold.engine.managed.generation.scan.scan.SafetyScan.read_patterns(path=None): reads scan-patterns when path is None. catalogue() gives the path of app.yaml.\n- hscaffold.engine.managed.override.override.OverrideFolder: GENERAL_STYLES is removed; the general styles are the section comment-styles, each value a CommentStyle, and the styles given to the constructor still win.\n- hscaffold.extension.registry.source.manifest.manifest.PackManifestFile: reads vendor-words when vendors is None; CATALOG_NAME is replaced by VENDOR_SECTION: ClassVar[str] = 'vendor-words'.\n- hscaffold.extension.catalog.provider.provider.ProviderCatalogFile: reads model-catalog.<provider>; folder stays for files on disk.\n- The templates named by GitHubAdapter and GitLabAdapter ('form/<name>.yml', 'issue/<name>.md') are unchanged, and are found below conf/templates/adapter/git/github/ and conf/templates/adapter/git/gitlab/.\nAppConfigFile is hscaffold.core.config.app.file.AppConfigFile (K21): section(*keys) -> JsonValue, find(*keys) -> Optional[JsonValue], templates(*owner) -> Path, owner_of(module) -> Tuple[str, ...], templates_of(module) -> Path. It raises SEAppConfigUnreadable and SEAppConfigSectionMissing (hscaffold.core.config.app.exception).",
    "done_when": "`uv run pytest tests/engine/managed tests/extension/registry tests/extension/catalog tests/extension/adapter/git tests/contract/git -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold` and `uv run mypy src/hscaffold` print no error.",
    "interface": "- hscaffold.engine.managed.generation.scan.scan.SafetyScan.read_patterns(path=None): reads scan-patterns when path is None. catalogue() gives the path of app.yaml.\n- hscaffold.engine.managed.override.override.OverrideFolder: GENERAL_STYLES is removed; the general styles are the section comment-styles, each value a CommentStyle, and the styles given to the constructor still win.\n- hscaffold.extension.registry.source.manifest.manifest.PackManifestFile: reads vendor-words when vendors is None; CATALOG_NAME is replaced by VENDOR_SECTION: ClassVar[str] = 'vendor-words'.\n- hscaffold.extension.catalog.provider.provider.ProviderCatalogFile: reads model-catalog.<provider>; folder stays for files on disk.\n- The templates named by GitHubAdapter and GitLabAdapter ('form/<name>.yml', 'issue/<name>.md') are unchanged, and are found below conf/templates/adapter/git/github/ and conf/templates/adapter/git/gitlab/.\nAppConfigFile is hscaffold.core.config.app.file.AppConfigFile (K21): section(*keys) -> JsonValue, find(*keys) -> Optional[JsonValue], templates(*owner) -> Path, owner_of(module) -> Tuple[str, ...], templates_of(module) -> Path. It raises SEAppConfigUnreadable and SEAppConfigSectionMissing (hscaffold.core.config.app.exception).",
    "wave": 3
  },
  {
    "id": "K31",
    "title": "Move the ticket page and the agents' prompts to conf/templates/ticket/",
    "agent": "implementer",
    "depends_on": [
      "K18",
      "K21"
    ],
    "files": [
      "src/hscaffold/module/ticket/opening/opening.py",
      "src/hscaffold/module/ticket/plan/planning.py",
      "src/hscaffold/module/ticket/opening/template/",
      "src/hscaffold/module/ticket/plan/template/",
      "src/hscaffold/conf/templates/ticket/",
      "tests/module/ticket/opening/test_template.py",
      "tests/module/ticket/opening/helpers.py",
      "tests/module/ticket/plan/planning/helpers.py",
      "src/hscaffold/module/ticket/run/prompt/prompt.py",
      "src/hscaffold/module/ticket/run/prompt/template/integrator.md",
      "src/hscaffold/module/ticket/run/prompt/template/worker.md"
    ],
    "brief": "Move the three Markdown templates of the tickets module.\n\nSource: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).\n\nEach reader keeps its public methods, its models, its errors and the argument a test gives it today (a folder or a path on disk). Only its default changes: AppConfigFile().section(<keys>) instead of its own YAML file, and a folder of src/hscaffold/conf/templates/ instead of a folder of the code. Move each file with its content unchanged and delete the old one: the task that changes a reader moves its files. A YAML or template problem still raises the reader's own error, from the cause.\n- Move opening/template/ticket.md, opening/template/ticket-writer.md and plan/template/planner.md to src/hscaffold/conf/templates/ticket/, byte for byte.\n- Change a test only where it names the old place of a file. A test that fails for another reason is a fault of the code: fix the code.\n\nInterface:\n- hscaffold.module.ticket.opening.opening.TicketOpening: PAGE_TEMPLATE: ClassVar[str] = 'ticket.md' and PROMPT_FILE: ClassVar[str] = 'ticket-writer.md', in AppConfigFile().templates('ticket'); prompt_path() -> Path gives the prompt there.\n- hscaffold.module.ticket.plan.planning.TicketPlanning: PROMPT_FILE: ClassVar[str] = 'planner.md', in the same folder.\nAppConfigFile is hscaffold.core.config.app.file.AppConfigFile (K21): section(*keys) -> JsonValue, find(*keys) -> Optional[JsonValue], templates(*owner) -> Path, owner_of(module) -> Tuple[str, ...], templates_of(module) -> Path. It raises SEAppConfigUnreadable and SEAppConfigSectionMissing (hscaffold.core.config.app.exception).",
    "done_when": "`uv run pytest tests/module/ticket tests/command/ticket -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/ticket` and `uv run mypy src/hscaffold/module/ticket` print no error.",
    "interface": "- hscaffold.module.ticket.opening.opening.TicketOpening: PAGE_TEMPLATE: ClassVar[str] = 'ticket.md' and PROMPT_FILE: ClassVar[str] = 'ticket-writer.md', in AppConfigFile().templates('ticket'); prompt_path() -> Path gives the prompt there.\n- hscaffold.module.ticket.plan.planning.TicketPlanning: PROMPT_FILE: ClassVar[str] = 'planner.md', in the same folder.\nAppConfigFile is hscaffold.core.config.app.file.AppConfigFile (K21): section(*keys) -> JsonValue, find(*keys) -> Optional[JsonValue], templates(*owner) -> Path, owner_of(module) -> Tuple[str, ...], templates_of(module) -> Path. It raises SEAppConfigUnreadable and SEAppConfigSectionMissing (hscaffold.core.config.app.exception).",
    "wave": 3
  },
  {
    "id": "K32",
    "title": "Specifications: decision D55 and the pages that say where data and templates live",
    "agent": "doc-writer",
    "depends_on": [
      "K21"
    ],
    "files": [
      "docs/specs/06-decisions/technical/d55-the-engine-s-data-and-templates-in-one-conf-folder.md",
      "docs/specs/06-decisions/README.md",
      "docs/specs/03-technical/repository-layout.md",
      "docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md",
      "docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md",
      "docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md",
      "docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md",
      "docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md",
      "docs/specs/02-functional/f11-requirements-interview/data/e-f11-05-technical-coverage.md",
      "docs/specs/02-functional/f11-requirements-interview/technical-coverage.md",
      "docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md"
    ],
    "brief": "Bring the specifications in line with the person's requests.\n\nSource: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).\n\n- Write D55 in the shape of D54 (docs/specs/06-decisions/technical/), decided by the person on 2026-12-14 and 2026-12-17: the engine's data is in one file, src/hscaffold/conf/app.yaml, one section per catalogue; the logging in conf/logger.yaml; every template in conf/templates/<owner>/; no other YAML and no other Markdown but README.md in src/hscaffold/, kept by the rule data-placement; a pack or an adapter of a third party keeps its own files beside its module. Add it to the decisions index. If D55 is taken, use the next free number and rename the file.\n- repository-layout.md: the tree (conf/ with app.yaml, logger.yaml and templates/; the packs and adapters no longer hold templates/) and the sentence that says templates live beside the pack or adapter.\n- REQ-T01-04: the log settings are in conf/logger.yaml, the console on stderr, and the file in the user's log folder.\n- I-T02-01, I-T05-01, I-T07-01 (the definition of a template, and who contributes them) and REQ-T07-01 (criterion 5): the shipped ones are in conf/templates/, a third party's beside its module.\n- E-F11-05 and the technical coverage page: <project>.yaml is the section interview-coverage.<project> of app.yaml.\nWrite in plain British English with no em dash, keep each page's shape, and change no code.",
    "done_when": "`uv run pytest tests/module/spec/check/repository -n 2` passes (the specification check on this repository), and no page of docs/specs names a file that moved as if it were still in its old place.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K14",
    "title": "Implement HeadlessProposalAgent and its briefs catalogue: panel agents through the AI coding tool adapter",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K08",
      "K10",
      "K11",
      "K21"
    ],
    "files": [
      "src/hscaffold/module/setup/interview/facilitation/agent/headless/__init__.py",
      "src/hscaffold/module/setup/interview/facilitation/agent/headless/headless.py",
      "src/hscaffold/conf/app.yaml"
    ],
    "brief": "Implement HeadlessProposalAgent and the section interview-briefs of src/hscaffold/conf/app.yaml so that tests/module/setup/interview/facilitation/agent/headless/test_headless.py of K04 passes, exactly on the interface of this task.\n\nSpecifications: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md (REQ-T06-02: agents start through the adapter's headless mode), docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08: what each role looks for, that is what is missing, contradictory or risky; the four techniques; the panel proposes and never answers), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md (BR-F11-03), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md (BR-F11-04).\n\nAdd the section interview-briefs at the end of src/hscaffold/conf/app.yaml (K21 wrote the file: change no other section). It has kebab-case keys (D38): roles (analyst, architect, product-manager, product-owner, ux-designer) and techniques (advanced-elicitation, brainstorming, prfaq, probe), with one short brief each. Write the briefs only from the wording of UC-F11-08 and invent no other fact. The role and technique texts are data, so they go in app.yaml, not in Python.\n\nBuild the run only through AgentRunFactory (src/hscaffold/engine/orchestrator/run/agent/factory/factory.py). Never call AgentRun's constructor. Never log the prompt, the record text or the output. Log a WARNING or an ERROR, with type(error).__name__, before raising SEFacilitationAgentFailed from the cause. Follow AGENT.md and CLAUDE.md: Lifecycle, Logging, Messages, Docstrings, Imports, Typing and File shape. Change no other file.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.setup.interview.facilitation.agent.headless.headless, with its briefs in the section interview-briefs of src/hscaffold/conf/app.yaml:\n- class HeadlessProposalAgent(ProposalAgent): runs one agent per ask through the AI coding tool adapter's headless mode (REQ-T06-02). ProposalAgent is hscaffold.module.setup.interview.facilitation.agent.agent.ProposalAgent(ABC), with the abstract method async def propose(self, ask: PanelAsk) -> List[PanelProposal].\n  - BRIEFS_SECTION: ClassVar[str] = \"interview-briefs\"\n  - PROPOSALS_KEY: ClassVar[str] = \"proposals\"\n  - TASK_ID: ClassVar[str] = \"interview-{author}\"\n  - TIER: ClassVar[AgentTier] = AgentTier.MID\n  - TIMEOUT_S: ClassVar[int] = 600\n  - PROMPT: ClassVar[str]: the prompt template, with the fields {brief}, {topic_id} and {record_text}. It asks for one JSON object {\"proposals\": [{\"question\": str, \"reason\": str, \"options\": [{\"id\": str, \"label\": str, \"recommended\": bool}]}]}, with 2 to 4 options and the recommended one first, and it says that the agent proposes and never answers for the person.\n  - def __init__(self, adapter: AiToolAdapter, project_root: Path, briefs: Optional[PanelBriefs] = None, logger: Optional[Logger] = None) -> None. Attributes: adapter, project_root, briefs and logger. When briefs is None, it is PanelBriefs.model_validate(AppConfigFile().section(BRIEFS_SECTION)).\n  - def request(self, ask: PanelAsk) -> AgentRequest. The request has:\n    - task_id: TASK_ID.format(author=<ask.role.value, else ask.technique.value>)\n    - tier: TIER\n    - prompt: PROMPT filled with the author's brief (briefs.roles[ask.role] or briefs.techniques[ask.technique]), ask.topic_id and ask.record_text\n    - tools: [] (the agent may not read, edit, write or run anything)\n    - worktree: str(project_root)\n    - timeout_s: TIMEOUT_S\n  - async def propose(self, ask: PanelAsk) -> List[PanelProposal]:\n    - Creates the run with AgentRunFactory(adapter, request(ask)).create(), never AgentRun's constructor, and awaits run.execute().\n    - Reads run.result.output.result[PROPOSALS_KEY], a list of objects with question, reason and options.\n    - Returns one PanelProposal(role=ask.role, technique=ask.technique, topic_id=ask.topic_id, question=..., reason=..., options=...) per item, in order. An empty list gives [].\n    - Raises SEFacilitationAgentFailed (hscaffold.module.setup.interview.facilitation.exception), raised from the cause, never a raw adapter, run or model error. It is raised when:\n      - the run raises SEAgentRunError (hscaffold.engine.orchestrator.run.agent.exception);\n      - the run ends with a status other than AgentStatus.DONE;\n      - the run has no structured result, or no PROPOSALS_KEY list;\n      - an item is not an object or not a valid PanelProposal (SEInvalidModelException).\n\nIt is built on:\n- AiToolAdapter: hscaffold.extension.adapter.ai.tool.\n- AgentRunFactory: hscaffold.engine.orchestrator.run.agent.factory.factory. create() -> AgentRun; AgentRun.execute(); AgentRun.result: Optional[AgentResult] with status: AgentStatus and output: AgentOutput, whose result is Optional[Dict[str, JsonValue]].\n- AgentRequest: hscaffold.model.extension.adapter.ai.run.request.request, with task_id, tier, prompt, tools, worktree and timeout_s.\n- AgentTier and AgentStatus: hscaffold.model.extension.adapter.ai.run.enums.\n- PanelAsk (role, technique, topic_id, record_text), PanelBriefs (roles: Dict[PanelRole, str], techniques: Dict[FacilitationTechnique, str]) and PanelProposal (role, technique, topic_id, question, reason, options, made_by), of hscaffold.model.module.setup.interview.panel.ask.ask, .brief.brief and .proposal.proposal.\n- AppConfigFile: hscaffold.core.config.app.file (K21), with section(*keys: str) -> JsonValue.",
    "done_when": "`uv run pytest tests/module/setup/interview/facilitation/agent -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/setup/interview/facilitation/agent` and `uv run mypy src/hscaffold/module/setup/interview/facilitation` print no error.",
    "interface": "Module hscaffold.module.setup.interview.facilitation.agent.headless.headless, with its briefs in the section interview-briefs of src/hscaffold/conf/app.yaml:\n- class HeadlessProposalAgent(ProposalAgent): runs one agent per ask through the AI coding tool adapter's headless mode (REQ-T06-02). ProposalAgent is hscaffold.module.setup.interview.facilitation.agent.agent.ProposalAgent(ABC), with the abstract method async def propose(self, ask: PanelAsk) -> List[PanelProposal].\n  - BRIEFS_SECTION: ClassVar[str] = \"interview-briefs\"\n  - PROPOSALS_KEY: ClassVar[str] = \"proposals\"\n  - TASK_ID: ClassVar[str] = \"interview-{author}\"\n  - TIER: ClassVar[AgentTier] = AgentTier.MID\n  - TIMEOUT_S: ClassVar[int] = 600\n  - PROMPT: ClassVar[str]: the prompt template, with the fields {brief}, {topic_id} and {record_text}. It asks for one JSON object {\"proposals\": [{\"question\": str, \"reason\": str, \"options\": [{\"id\": str, \"label\": str, \"recommended\": bool}]}]}, with 2 to 4 options and the recommended one first, and it says that the agent proposes and never answers for the person.\n  - def __init__(self, adapter: AiToolAdapter, project_root: Path, briefs: Optional[PanelBriefs] = None, logger: Optional[Logger] = None) -> None. Attributes: adapter, project_root, briefs and logger. When briefs is None, it is PanelBriefs.model_validate(AppConfigFile().section(BRIEFS_SECTION)).\n  - def request(self, ask: PanelAsk) -> AgentRequest. The request has:\n    - task_id: TASK_ID.format(author=<ask.role.value, else ask.technique.value>)\n    - tier: TIER\n    - prompt: PROMPT filled with the author's brief (briefs.roles[ask.role] or briefs.techniques[ask.technique]), ask.topic_id and ask.record_text\n    - tools: [] (the agent may not read, edit, write or run anything)\n    - worktree: str(project_root)\n    - timeout_s: TIMEOUT_S\n  - async def propose(self, ask: PanelAsk) -> List[PanelProposal]:\n    - Creates the run with AgentRunFactory(adapter, request(ask)).create(), never AgentRun's constructor, and awaits run.execute().\n    - Reads run.result.output.result[PROPOSALS_KEY], a list of objects with question, reason and options.\n    - Returns one PanelProposal(role=ask.role, technique=ask.technique, topic_id=ask.topic_id, question=..., reason=..., options=...) per item, in order. An empty list gives [].\n    - Raises SEFacilitationAgentFailed (hscaffold.module.setup.interview.facilitation.exception), raised from the cause, never a raw adapter, run or model error. It is raised when:\n      - the run raises SEAgentRunError (hscaffold.engine.orchestrator.run.agent.exception);\n      - the run ends with a status other than AgentStatus.DONE;\n      - the run has no structured result, or no PROPOSALS_KEY list;\n      - an item is not an object or not a valid PanelProposal (SEInvalidModelException).\n\nIt is built on:\n- AiToolAdapter: hscaffold.extension.adapter.ai.tool.\n- AgentRunFactory: hscaffold.engine.orchestrator.run.agent.factory.factory. create() -> AgentRun; AgentRun.execute(); AgentRun.result: Optional[AgentResult] with status: AgentStatus and output: AgentOutput, whose result is Optional[Dict[str, JsonValue]].\n- AgentRequest: hscaffold.model.extension.adapter.ai.run.request.request, with task_id, tier, prompt, tools, worktree and timeout_s.\n- AgentTier and AgentStatus: hscaffold.model.extension.adapter.ai.run.enums.\n- PanelAsk (role, technique, topic_id, record_text), PanelBriefs (roles: Dict[PanelRole, str], techniques: Dict[FacilitationTechnique, str]) and PanelProposal (role, technique, topic_id, question, reason, options, made_by), of hscaffold.model.module.setup.interview.panel.ask.ask, .brief.brief and .proposal.proposal.\n- AppConfigFile: hscaffold.core.config.app.file (K21), with section(*keys: str) -> JsonValue.",
    "wave": 4
  },
  {
    "id": "K15",
    "title": "Implement InterviewFacilitation: the opt-in entry, off by default, failures change nothing",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K07",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/setup/interview/facilitation/facilitation.py"
    ],
    "brief": "Implement InterviewFacilitation so that tests/module/setup/interview/facilitation/test_facilitation.py of K07 passes, exactly on the interface of this task. With facilitation off, the interview of P2 must stay as it is: do not touch src/hscaffold/module/setup/interview/interview.py, the command, or harness.yaml's model. The `--facilitate` option, `interview.facilitation` and `interview.panel` are Proposed in UC-F11-08 and are not built by this ticket.\n\nSpecifications: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08: the main flow, alternative flows 1 and 3, error flows 1 and 2), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md (BR-F11-03), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47), docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md (REQ-T06-02).\n\nFollow AGENT.md and CLAUDE.md: banners with the sync offered() before the async methods, Logging (a WARNING for the degraded run without the panel, an ERROR before raising SEFacilitationTopicUnknown, never the record's text), Messages, Docstrings, Imports and Typing. Change no other file.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.setup.interview.facilitation.facilitation:\n- class InterviewFacilitation: the opt-in facilitation of one topic of the interview (UC-F11-08). It is off by default, and then the interview is today's.\n  - OFFER: ClassVar[str] = \"Facilitate this topic\"\n  - FAILED: ClassVar[str] = \"The facilitation could not run: {cause} The interview goes on without it.\"\n  - def __init__(self, enabled: bool, choice: ProposalChoice, agent: Optional[ProposalAgent] = None, console: Optional[TerminalConsole] = None, record_file: Optional[InterviewRecordFile] = None, logger: Optional[Logger] = None) -> None. Attributes: enabled; choice; agent; console (TerminalConsole() when None); record_file (InterviewRecordFile() when None); logger.\n  - def offered(self) -> bool: True only when enabled is True and an agent is set. With no AI coding tool set up, facilitation is not offered.\n  - async def facilitate(self, record: InterviewRecord, topic_id: str, person: str, roles: Optional[Sequence[PanelRole]] = None) -> InterviewRecord:\n    - When not offered(), returns the record given, unchanged, and asks no agent.\n    - Else raises SEFacilitationTopicUnknown when record.topic(topic_id) is None, before any agent is asked.\n    - Then proposals = await InterviewPanel(agent).read(record_file.to_text(record), topic_id, roles), and it returns choice.choose(record, proposals, person).\n    - On SEFacilitationAgentFailed, it writes console.write(FAILED.format(cause=error.cause)), logs a WARNING and returns the record given, unchanged.\n  - async def run_technique(self, record: InterviewRecord, topic_id: str, technique: FacilitationTechnique, person: str) -> InterviewRecord: the same, with one await agent.propose(PanelAsk(technique=technique, topic_id=topic_id, record_text=record_file.to_text(record))) instead of the panel. The person's \"stop\" keeps what was kept and drops the rest (ProposalChoice).\n  - It never writes a file. The caller writes the record it returns, so a failure changes no file.\n\nIt is built on:\n- InterviewPanel: hscaffold.module.setup.interview.facilitation.panel.panel. InterviewPanel(agent).read(record_text, topic_id, roles) -> List[PanelProposal], and it raises SEFacilitationAgentFailed.\n- ProposalAgent: hscaffold.module.setup.interview.facilitation.agent.agent, with async propose(ask: PanelAsk) -> List[PanelProposal].\n- ProposalChoice: hscaffold.module.setup.interview.facilitation.choice.choice. Constructor (today: date, console: Optional[TerminalConsole] = None, ...), and choose(record, proposals, person) -> InterviewRecord. The replies are an option number \"1\"..\"n\" to keep, \"0\" then a text to type, \"reject\" and \"stop\".\n- SEFacilitationAgentFailed and SEFacilitationTopicUnknown: hscaffold.module.setup.interview.facilitation.exception.\n- PanelAsk, PanelRole and FacilitationTechnique: hscaffold.model.module.setup.interview.panel.ask.ask and hscaffold.model.module.setup.interview.panel.enums.\n- InterviewRecordFile: hscaffold.module.setup.interview.record.record, with to_text(record) -> str.\n- InterviewRecord: hscaffold.model.module.setup.interview.record.record.\n- TerminalConsole: hscaffold.core.terminal.output.console.console.",
    "done_when": "`uv run pytest tests/module/setup/interview/facilitation -n 2` passes, the existing interview tests `uv run pytest tests/module/setup/interview tests/model/module/setup/interview -n 2` pass unchanged, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/setup/interview/facilitation` and `uv run mypy src/hscaffold/module/setup/interview/facilitation` print no error.",
    "interface": "Module hscaffold.module.setup.interview.facilitation.facilitation:\n- class InterviewFacilitation: the opt-in facilitation of one topic of the interview (UC-F11-08). It is off by default, and then the interview is today's.\n  - OFFER: ClassVar[str] = \"Facilitate this topic\"\n  - FAILED: ClassVar[str] = \"The facilitation could not run: {cause} The interview goes on without it.\"\n  - def __init__(self, enabled: bool, choice: ProposalChoice, agent: Optional[ProposalAgent] = None, console: Optional[TerminalConsole] = None, record_file: Optional[InterviewRecordFile] = None, logger: Optional[Logger] = None) -> None. Attributes: enabled; choice; agent; console (TerminalConsole() when None); record_file (InterviewRecordFile() when None); logger.\n  - def offered(self) -> bool: True only when enabled is True and an agent is set. With no AI coding tool set up, facilitation is not offered.\n  - async def facilitate(self, record: InterviewRecord, topic_id: str, person: str, roles: Optional[Sequence[PanelRole]] = None) -> InterviewRecord:\n    - When not offered(), returns the record given, unchanged, and asks no agent.\n    - Else raises SEFacilitationTopicUnknown when record.topic(topic_id) is None, before any agent is asked.\n    - Then proposals = await InterviewPanel(agent).read(record_file.to_text(record), topic_id, roles), and it returns choice.choose(record, proposals, person).\n    - On SEFacilitationAgentFailed, it writes console.write(FAILED.format(cause=error.cause)), logs a WARNING and returns the record given, unchanged.\n  - async def run_technique(self, record: InterviewRecord, topic_id: str, technique: FacilitationTechnique, person: str) -> InterviewRecord: the same, with one await agent.propose(PanelAsk(technique=technique, topic_id=topic_id, record_text=record_file.to_text(record))) instead of the panel. The person's \"stop\" keeps what was kept and drops the rest (ProposalChoice).\n  - It never writes a file. The caller writes the record it returns, so a failure changes no file.\n\nIt is built on:\n- InterviewPanel: hscaffold.module.setup.interview.facilitation.panel.panel. InterviewPanel(agent).read(record_text, topic_id, roles) -> List[PanelProposal], and it raises SEFacilitationAgentFailed.\n- ProposalAgent: hscaffold.module.setup.interview.facilitation.agent.agent, with async propose(ask: PanelAsk) -> List[PanelProposal].\n- ProposalChoice: hscaffold.module.setup.interview.facilitation.choice.choice. Constructor (today: date, console: Optional[TerminalConsole] = None, ...), and choose(record, proposals, person) -> InterviewRecord. The replies are an option number \"1\"..\"n\" to keep, \"0\" then a text to type, \"reject\" and \"stop\".\n- SEFacilitationAgentFailed and SEFacilitationTopicUnknown: hscaffold.module.setup.interview.facilitation.exception.\n- PanelAsk, PanelRole and FacilitationTechnique: hscaffold.model.module.setup.interview.panel.ask.ask and hscaffold.model.module.setup.interview.panel.enums.\n- InterviewRecordFile: hscaffold.module.setup.interview.record.record, with to_text(record) -> str.\n- InterviewRecord: hscaffold.model.module.setup.interview.record.record.\n- TerminalConsole: hscaffold.core.terminal.output.console.console.",
    "wave": 4
  },
  {
    "id": "K25",
    "title": "Move the language packs' templates to conf/templates/pack/ and their rules and hook sets to app.yaml",
    "agent": "implementer",
    "depends_on": [
      "K18",
      "K21",
      "K24"
    ],
    "files": [
      "src/hscaffold/extension/pack/catalog.py",
      "src/hscaffold/extension/pack/python/python.py",
      "src/hscaffold/extension/pack/typescript/typescript.py",
      "src/hscaffold/extension/pack/typescript/skeleton/skeleton.py",
      "src/hscaffold/module/rule/hook/set/set.py",
      "src/hscaffold/module/setup/generation/step/file/file.py",
      "src/hscaffold/extension/pack/python/rule/rules.yaml",
      "src/hscaffold/extension/pack/typescript/rule/rules.yaml",
      "src/hscaffold/extension/pack/python/hook/hook-set.yaml",
      "src/hscaffold/extension/pack/typescript/hook/hook-set.yaml",
      "src/hscaffold/extension/pack/python/templates/",
      "src/hscaffold/extension/pack/typescript/templates/",
      "src/hscaffold/conf/templates/pack/",
      "tests/extension/pack/python/rule/conftest.py",
      "tests/extension/pack/python/rule/test_catalog.py",
      "tests/extension/pack/python/test_generated_project.py",
      "tests/extension/pack/typescript/skeleton/test_skeleton.py",
      "tests/extension/pack/typescript/typescript/test_operations.py",
      "tests/extension/pack/typescript/typescript/test_description.py",
      "tests/module/rule/hook/set/test_file.py",
      "tests/contract/language/pack/contract.py"
    ],
    "brief": "Move the language packs' templates, rule catalogues and hook sets.\n\nSource: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).\n\nEach reader keeps its public methods, its models, its errors and the argument a test gives it today (a folder or a path on disk). Only its default changes: AppConfigFile().section(<keys>) instead of its own YAML file, and a folder of src/hscaffold/conf/templates/ instead of a folder of the code. Move each file with its content unchanged and delete the old one: the task that changes a reader moves its files. A YAML or template problem still raises the reader's own error, from the cause.\n- Move src/hscaffold/extension/pack/<pack>/templates/ to src/hscaffold/conf/templates/pack/<pack>/ for python and typescript, every path below the folder unchanged. Delete the two rules.yaml and the two hook-set.yaml files.\n- A pack may import hscaffold.core.config.app.file, an engine interface (pack-adapter-imports).\n- StepFiles is K24's file, changed in the wave before: read it again before you edit it.\n- The projects the packs generate are the same, byte for byte.\n- Change a test only where it names the old place of a file. A test that fails for another reason is a fault of the code: fix the code.\n\nInterface:\n- hscaffold.extension.pack.catalog.PackRuleCatalog(folder, logger): folder is the pack's folder. For a shipped pack it reads pack.<pack>.rules and lists the convention templates of conf/templates/pack/<pack>/convention/; for any other folder it reads rule/rules.yaml and templates/ there, as today.\n- hscaffold.extension.pack.python.python.PythonPack and hscaffold.extension.pack.typescript.skeleton.skeleton.TypeScriptSkeleton.template_root(): the folder conf/templates/pack/<pack>/.\n- hscaffold.module.rule.hook.set.set.HookSetFile.of_pack(pack): pack.<pack>.hook-set for a shipped pack, else hook/hook-set.yaml beside the pack's module; load(path) stays for a file on disk.\n- hscaffold.module.setup.generation.step.file.file.StepFiles.pack_templates_folder(pack) -> Path: AppConfigFile().templates_of(<the module of the pack's class>).\nAppConfigFile is hscaffold.core.config.app.file.AppConfigFile (K21): section(*keys) -> JsonValue, find(*keys) -> Optional[JsonValue], templates(*owner) -> Path, owner_of(module) -> Tuple[str, ...], templates_of(module) -> Path. It raises SEAppConfigUnreadable and SEAppConfigSectionMissing (hscaffold.core.config.app.exception).",
    "done_when": "`uv run pytest tests/extension/pack tests/module/rule tests/module/setup/generation tests/contract/language -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold` and `uv run mypy src/hscaffold` print no error.",
    "interface": "- hscaffold.extension.pack.catalog.PackRuleCatalog(folder, logger): folder is the pack's folder. For a shipped pack it reads pack.<pack>.rules and lists the convention templates of conf/templates/pack/<pack>/convention/; for any other folder it reads rule/rules.yaml and templates/ there, as today.\n- hscaffold.extension.pack.python.python.PythonPack and hscaffold.extension.pack.typescript.skeleton.skeleton.TypeScriptSkeleton.template_root(): the folder conf/templates/pack/<pack>/.\n- hscaffold.module.rule.hook.set.set.HookSetFile.of_pack(pack): pack.<pack>.hook-set for a shipped pack, else hook/hook-set.yaml beside the pack's module; load(path) stays for a file on disk.\n- hscaffold.module.setup.generation.step.file.file.StepFiles.pack_templates_folder(pack) -> Path: AppConfigFile().templates_of(<the module of the pack's class>).\nAppConfigFile is hscaffold.core.config.app.file.AppConfigFile (K21): section(*keys) -> JsonValue, find(*keys) -> Optional[JsonValue], templates(*owner) -> Path, owner_of(module) -> Tuple[str, ...], templates_of(module) -> Path. It raises SEAppConfigUnreadable and SEAppConfigSectionMissing (hscaffold.core.config.app.exception).",
    "wave": 4
  },
  {
    "id": "K29",
    "title": "READMEs of the five AI adapters",
    "agent": "doc-writer",
    "depends_on": [
      "K24"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/antigravity/README.md",
      "src/hscaffold/extension/adapter/ai/antigravity/.graphify/",
      "src/hscaffold/extension/adapter/ai/claude/README.md",
      "src/hscaffold/extension/adapter/ai/claude/.graphify/",
      "src/hscaffold/extension/adapter/ai/codex/README.md",
      "src/hscaffold/extension/adapter/ai/codex/.graphify/",
      "src/hscaffold/extension/adapter/ai/cursor/README.md",
      "src/hscaffold/extension/adapter/ai/cursor/.graphify/",
      "src/hscaffold/extension/adapter/ai/gemini/README.md",
      "src/hscaffold/extension/adapter/ai/gemini/.graphify/"
    ],
    "brief": "Update the README of each AI adapter, whose templates moved.\n\nSource: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).\n\n- Each says that its templates are in src/hscaffold/conf/templates/adapter/ai/<adapter>/ and, for antigravity, cursor and gemini, that their catalogue is the section adapter.ai.<adapter>.templates of app.yaml. Remove the old files from its tree and correct its links.\nKeep the README's existing shape (the readme skill, .claude/skills/readme/), in plain British English with no em dash. Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Change no code.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check` prints nothing new for the five folders compared with the run before the task.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K30",
    "title": "READMEs of engine/managed, module/lifecycle, module/spec and core/terminal",
    "agent": "doc-writer",
    "depends_on": [
      "K23",
      "K24",
      "K26",
      "K27"
    ],
    "files": [
      "src/hscaffold/engine/managed/README.md",
      "src/hscaffold/engine/managed/.graphify/",
      "src/hscaffold/module/lifecycle/README.md",
      "src/hscaffold/module/lifecycle/.graphify/",
      "src/hscaffold/module/spec/README.md",
      "src/hscaffold/module/spec/.graphify/",
      "src/hscaffold/core/terminal/README.md",
      "src/hscaffold/core/terminal/.graphify/"
    ],
    "brief": "Update each README whose folder's code now reads src/hscaffold/conf/.\n\nSource: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).\n\n- engine/managed: scan-patterns and comment-styles; module/lifecycle: the adapters' templates and catalogues; module/spec: spec-kinds, spec-tree-kinds, spec-templates and conf/templates/spec/; core/terminal: the logging set from conf/logger.yaml (console on stderr at HSCAFFOLD_LOG_LEVEL, the file in the user's log folder, read with less -R). Remove the old files from each tree and correct its links.\nKeep the README's existing shape (the readme skill, .claude/skills/readme/), in plain British English with no em dash. Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Change no code.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check` prints nothing new for the four folders compared with the run before the task.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K17",
    "title": "Update the README and graph of src/hscaffold/module/setup for the interview facilitation",
    "agent": "doc-writer",
    "depends_on": [
      "K10",
      "K11",
      "K12",
      "K13",
      "K14",
      "K15",
      "K22",
      "K24",
      "K25"
    ],
    "files": [
      "src/hscaffold/module/setup/README.md",
      "src/hscaffold/module/setup/.graphify/"
    ],
    "brief": "Update src/hscaffold/module/setup/README.md with the interview facilitation of src/hscaffold/module/setup/interview/facilitation/:\n- InterviewFacilitation: opt-in and off by default, with the interview unchanged when off (D47);\n- InterviewPanel: the five role agents, each reading the record alone;\n- ProposalAgent and HeadlessProposalAgent: agents started through the AI coding tool adapter's headless mode with no tools (REQ-T06-02), with their briefs in the section interview-briefs of src/hscaffold/conf/app.yaml;\n- ProposalChoice: one proposal at a time, the recommended option first, only a chosen one recorded as the person's answer (BR-F11-03, BR-F11-04);\n- ObjectiveBandAsk: three bands, one value kept, open bands left with a question (BR-F11-08);\n- the errors, and how a failure leaves the record and every file unchanged.\n\nAdd the facilitation to the Mermaid diagram, then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/setup`. Keep the README's existing shape (the readme skill, .claude/skills/readme/), in plain British English with no em dash. Say that the `hscaffold interview --facilitate` option and the `interview.facilitation` and `interview.panel` keys are Proposed and not wired yet.\n\nLink the pages: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md (UC-F11-08), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-08-objectives-are-stated-in-three-bands.md (BR-F11-08), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md (BR-F11-03), docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md (BR-F11-04), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47), docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md (REQ-T06-02). Do not touch src/hscaffold/module/README.md, which is a container the run redraws. Change no code.\nAlso bring the README up to date with the files that moved: the interview catalogues, the coverage, the packs' fragments and the proposal markers are sections of src/hscaffold/conf/app.yaml, and the templates of the adapters and packs are in src/hscaffold/conf/templates/. Remove the old files from its tree.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/setup` prints nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K19",
    "title": "Convention rule data-placement: YAML only in conf/, Markdown only in conf/templates/ but README.md",
    "agent": "implementer",
    "depends_on": [
      "K14",
      "K22",
      "K23",
      "K24",
      "K25",
      "K26",
      "K27",
      "K31"
    ],
    "files": [
      "tests/convention/scanner/layout/data_placement.py",
      "tests/convention/scanner/layout/test_data_placement.py",
      "tests/convention/fixtures/data-placement/src/hscaffold/pkg/settings.yaml.txt",
      "tests/convention/catalog/rule_catalog.py",
      "AGENT.md"
    ],
    "brief": "Add the convention rule that keeps the engine's data in src/hscaffold/conf/. It comes last, once every file has moved, so that no other task's checks fail on it.\n\nSource: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).\n\nWhat to write:\n- tests/convention/scanner/layout/data_placement.py: DataPlacementScanner, built like KebabFileScanner (tests/convention/scanner/name/kebab_file.py). Under src/hscaffold/ of the tree it scans, it reports each *.yaml or *.yml that is not below src/hscaffold/conf/, and each *.md that is neither named README.md nor below src/hscaffold/conf/templates/, naming the file.\n- tests/convention/scanner/layout/test_data_placement.py: TestDataPlacement, in tmp_path: a Markdown file beside a module is reported; a README.md, a template of conf/templates/, conf/app.yaml and an issue form of conf/templates/ are not; a Markdown file of conf/ outside templates/ is reported.\n- tests/convention/fixtures/data-placement/src/hscaffold/pkg/settings.yaml.txt: a two-line YAML document, the broken fixture that fails the rule exactly once.\n- tests/convention/catalog/rule_catalog.py: the row ConventionRule(\"data-placement\", DataPlacementScanner, \"pkg/settings.yaml\"), after kebab-case-files.\n- AGENT.md, top section only: one short sentence after the Data names paragraph (YAML in src/hscaffold/conf/, one section of app.yaml per catalogue, templates in conf/templates/<owner>/), and the row of data-placement in the table, after kebab-case-files. The files every session loads are 8 bytes under their limit of 63,000: make the room by shortening the wording of the top section, without dropping a rule. Keep the source project's copy below the line word for word.\n- When the rule finds a file on the real tree, stop and name it in blocked_by with its owner: never exempt it.\n\nInterface:\nConvention rule data-placement: DataPlacementScanner in tests/convention/scanner/layout/data_placement.py, its broken fixture tests/convention/fixtures/data-placement/, its row in tests/convention/catalog/rule_catalog.py and in the table of AGENT.md.",
    "done_when": "`uv run pytest tests/convention -n 2` passes on the whole tree, `uv run pytest tests/harness/rules -n 4` passes, `cat CLAUDE.md AGENT.md .claude/rules/tickets.md | wc -c` gives at most 63000, and `uv run ruff check tests/convention` prints no error.",
    "interface": "Convention rule data-placement: DataPlacementScanner in tests/convention/scanner/layout/data_placement.py, its broken fixture tests/convention/fixtures/data-placement/, its row in tests/convention/catalog/rule_catalog.py and in the table of AGENT.md.",
    "wave": 5
  },
  {
    "id": "K28",
    "title": "READMEs of src/hscaffold/conf, of core/config and of the package",
    "agent": "doc-writer",
    "depends_on": [
      "K14",
      "K21",
      "K22",
      "K23",
      "K24",
      "K25",
      "K26",
      "K27",
      "K31"
    ],
    "files": [
      "src/hscaffold/conf/README.md",
      "src/hscaffold/conf/.graphify/",
      "src/hscaffold/core/config/README.md",
      "src/hscaffold/core/config/.graphify/",
      "src/hscaffold/README.md",
      "README.md"
    ],
    "brief": "Document the configuration folder.\n\nSource: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).\n\n- src/hscaffold/conf/README.md, in the shape of the root README (readme skill): what app.yaml holds, one row per section with the code that reads it; what logger.yaml sets (console on stderr at HSCAFFOLD_LOG_LEVEL, the file in the user's log folder, how to read it with less -R); and templates/, one row per owner with who renders them, with a Mermaid diagram. It holds no code: `> No code graph: <why>` instead of a graph.\n- src/hscaffold/core/config/README.md: add AppConfigFile and its errors.\n- src/hscaffold/README.md and the root README.md: correct only the lines that name a place of data or templates that changed.\nKeep the README's existing shape (the readme skill, .claude/skills/readme/), in plain British English with no em dash. Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Change no code.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check` prints nothing new for the two folders compared with the run before the task.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K33",
    "title": "READMEs of the Git adapters and of the language packs",
    "agent": "doc-writer",
    "depends_on": [
      "K22",
      "K25",
      "K26"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/github/README.md",
      "src/hscaffold/extension/adapter/git/github/.graphify/",
      "src/hscaffold/extension/adapter/git/gitlab/README.md",
      "src/hscaffold/extension/adapter/git/gitlab/.graphify/",
      "src/hscaffold/extension/pack/python/README.md",
      "src/hscaffold/extension/pack/python/.graphify/",
      "src/hscaffold/extension/pack/typescript/README.md",
      "src/hscaffold/extension/pack/typescript/.graphify/",
      "src/hscaffold/extension/pack/README.md",
      "src/hscaffold/extension/README.md"
    ],
    "brief": "Update each README whose folder lost its templates or YAML files.\n\nSource: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).\n\n- github and gitlab: the issue forms and templates are in src/hscaffold/conf/templates/adapter/git/<host>/. python and typescript: the templates are in conf/templates/pack/<pack>/, and the rules, the hook set and the interview fragment are the sections pack.<pack>.rules, .hook-set and .interview of app.yaml. extension/pack/README.md and extension/README.md: the same facts, and what a third party's pack or adapter keeps beside its module. Remove the old files from each tree and correct its links.\nKeep the README's existing shape (the readme skill, .claude/skills/readme/), in plain British English with no em dash. Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Change no code.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check` prints nothing new for the six folders compared with the run before the task.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K34",
    "title": "READMEs of extension/catalog, extension/registry, module/rule and module/ticket",
    "agent": "doc-writer",
    "depends_on": [
      "K25",
      "K26",
      "K31"
    ],
    "files": [
      "src/hscaffold/extension/catalog/README.md",
      "src/hscaffold/extension/catalog/.graphify/",
      "src/hscaffold/extension/registry/README.md",
      "src/hscaffold/extension/registry/.graphify/",
      "src/hscaffold/module/rule/README.md",
      "src/hscaffold/module/rule/.graphify/",
      "src/hscaffold/module/ticket/README.md",
      "src/hscaffold/module/ticket/.graphify/"
    ],
    "brief": "Update each README whose folder's code now reads src/hscaffold/conf/.\n\nSource: the person's requests of 2026-12-14 and 2026-12-17, recorded in docs/tickets/T5.28/PROGRESS.md (Events). No YAML file in the Python code: every YAML the engine reads is merged into src/hscaffold/conf/app.yaml, and the logging is set from src/hscaffold/conf/logger.yaml, in the format of the source project. No Markdown file in the code but README.md: every template is in src/hscaffold/conf/templates/. Layout: docs/specs/03-technical/repository-layout.md, AGENT.md (D37, D38, D54).\n\n- extension/catalog: the model catalogues are the section model-catalog.<provider>; extension/registry: vendor-words; module/rule: the packs' hook sets, pack.<pack>.hook-set; module/ticket: the page and the prompts in conf/templates/ticket/. Remove the old files from each tree and correct its links.\nKeep the README's existing shape (the readme skill, .claude/skills/readme/), in plain British English with no em dash. Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Change no code.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check` prints nothing new for the four folders compared with the run before the task.",
    "interface": "",
    "wave": 5
  }
]
```

</details>
