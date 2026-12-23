# 🎫 T3.26: Rule packs, rules turned off with their reason, and adoption backlogs

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F7-09](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md)
- [🗃️ E-F7-04](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md)
- [📏 BR-F7-05](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md)
- [📏 BR-F7-08](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md)
- [📏 BR-F7-06](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md)
- [📌 REQ-T01-07](../../specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md)
- [🗃️ E-F7-01 Rule](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md)
- [🗃️ E-F3-04 Pack pin and lock](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md)
- [📜 D45 Rules in any language, and rule packs](../../specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [🔌 I-T01-02 harness.yaml schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)
<!-- /ticket:specs -->

## 📑 Summary

T3.26 adds the rule packs a project chooses, the rules turned off with their reason, and the adoption backlogs. Tests come first: the fourteen test tasks are all in wave 1. One of them writes the shared test project, and the four flow test tasks that use it carry its interface in their briefs, since it is written beside them. The code is built in layers: the pack models, the optional keys `rules.packs`, `rules.dir` and `rules.start-severity`, the new finding kinds and the backlogs in the report, the removals in the index, page and registry classes, then the module `src/hscaffold/module/rule/pack/` (content and proof, backlog, project files, language rules, install, removal, check), and last the command group `hscaffold rule pack add|off|update|remove`. A project with no `rules.packs` reads, runs and writes exactly what it does today. Fetching, signing and pinning stay in `PackSource` (T3.27), and running an enforcer stays in `RuleEnforcer` (T3.23). Four README tasks close the plan. Two of those READMEs are held by other tickets, `src/hscaffold/module/rule/README.md` by T5.28 and `src/hscaffold/command/README.md` by T5.07, so the run waits for both to merge.

## 🧐 Assumptions

- The ticket graph names T3.02, T3.23 and T3.27 as prerequisites, so the pack fetch, the lock and the enforcer proof are used as those tickets deliver them, not rebuilt here.
- The command names `hscaffold rule pack add|off|update|remove` and the keys `rules.packs`, `rules.dir` and `rules.start-severity` are Proposed in the specifications, taken as written.
- A pack rule turned off without a reason is asked about, not refused, as the roadmap row says; UC-F7-09 also states that nothing is turned off before the reason is given, so nothing is written meanwhile.
- The roadmap row names UC-F7-09, BR-F7-08 and E-F7-04; BR-F7-05, BR-F7-06, E-F7-01 and E-F3-04 are linked because those pages cite them for this use case.
- The `update` and `remove` alternative flows of UC-F7-09 are taken as in scope, as the use case lists them; the roadmap row does not name them.
- The pages UC-F7-09, BR-F7-08 and E-F7-04 are still Proposed and wait for the owner's confirmation of their "(Proposed)" items.
- File lock: TKT-29 makes the plan own src/hscaffold/module/rule/README.md (held by T5.28, open) and src/hscaffold/command/README.md (held by T5.07, committed and not merged), each with its graph. No split avoids the first one, so the run waits for T5.28 and T5.07 to merge. Leaving out the command group would remove only the wait for T5.07, but the acceptance criteria speak of the command running.
- T3.04 and T3.24 plan changes to some of the same files (the rules configuration, the rule enums, the report, the check, the rule READMEs). The start rule runs the three tickets one after the other, and the later one adapts to what is merged.
- The command names hscaffold rule pack add|off|update|remove and the keys rules.packs, rules.dir and rules.start-severity are Proposed in the specifications and taken as written. The options --version and --yes of add, update and remove are added by this plan, from UC-F7-09 (no --yes) and from the version argument of T3.27's pack fetch.
- The specifications do not give the layout of a rule pack's repository. The plan takes hscaffold-pack.yaml, index.md in the format of the project index, pages/<ID>.md, pages/<ID>.yaml, and any other file (examples, scripts of the enforcers).
- The pack's pages and rule files go where the project keeps its own (rules.pages-dir), because the check reads them there. Its other files go to <rules.dir>/packs/<name>/ and the backlogs to <rules.dir>/backlogs/<ID>.yaml, with rules.dir defaulting to .harness/rules. The place and format of a backlog are not specified.
- The enforcers that name a file are written in the registry and in the rule file. The pattern and command enforcers are only in the rule file, as T3.23 built them, because a registry entry holds a path.
- A pack rule with no enforcer that can run on its examples (only a review, an agent or a script with no command) is refused at the addition, because it cannot prove itself (BR-F7-06).
- The enforcers of a pack run on its examples and on the project's files before the approval, because the preview of UC-F7-09 shows the proof and the backlogs. For an unsigned pack the person types its name first, and --yes does not replace that, as T3.27 asks the name to be confirmed.
- A rule whose scope holds no file of the project starts as an error, which is how the plan reads 'a project with no code starts its rules as errors' (BR-F7-08). Its empty backlog is still written, so that its first break is an error.
- Every rule of a pack has a backlog file, empty when nothing breaks it. hscaffold rule check judges the project's files only for the rules that have one, so a project with no pack pays nothing and sees today's report.
- hscaffold rule check writes one kind of file, a backlog that shrinks. A fix followed by a new break of the same file between two checks cannot be seen, since nothing recorded the fix.
- No command is specified to turn a rule into an error. The team writes severity: error in the rule's file, and the check then lists the files left as failing.
- A rule of a language pack can be turned off too, by its name or by <language>:<name>. It is recorded in a rules.packs entry named after the language, with the source registry and the engine's version. Its scanner file and manifest entry leave at once, and its line in the AI tool's file leaves at the next hscaffold upgrade. Its broken fixture stays and does no harm.
- The rendered instruction files of the AI tools are not rewritten by the rule pack commands, as rule new does not rewrite them today. Each command prints the next step, hscaffold upgrade.
- rule pack off needs no second confirmation: giving the reason is the person's decision. With nobody to answer and no reason, nothing is turned off and the exit code is 1.
- rule pack remove asks for a confirmation unless --yes is given, as uninstall does. UC-F7-09 does not say it.
- On an update, a rule turned off stays off with its reason, a rule already there keeps its severity and its backlog, a new rule starts as at the addition, and a dropped rule leaves.
- A pack whose name is already taken by another pack or by a language of the project, or that brings a rule ID the project already has, is refused. The specifications only say that a pack's name is unique.
- The preview shows the bytes added to the index. Comparing them with the byte budget and asking which rules to leave out (error flow 3 of UC-F7-09) needs the budget of T3.04, which is no prerequisite of this ticket, so it is not built here.
- Offering the rule packs in init and adopt, which the trigger of UC-F7-09 mentions, is not in TICKET.md and is not built.
- The existing test tests/model/module/rule/test_enums.py lists every finding kind, so it gains the four new ones. No other existing test changes.
- A language named in the scope of a pack's rule that the project does not use covers no file.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) | 8 of 14 |
| 2 | [K15](#k15), [K18](#k18), [K19](#k19) | 3 of 3 |
| 3 | [K16](#k16), [K17](#k17), [K20](#k20) | 3 of 3 |
| 4 | [K21](#k21), [K23](#k23), [K28](#k28), [K29](#k29) | 4 of 4 |
| 5 | [K22](#k22), [K26](#k26) | 2 of 2 |
| 6 | [K24](#k24) | 1 of 1 |
| 7 | [K25](#k25) | 1 of 1 |
| 8 | [K27](#k27) | 1 of 1 |
| 9 | [K30](#k30), [K31](#k31) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Shared test project and local pack builder for the rule pack tests | 🧪 test-writer | none | [K26](#k26), [K24](#k24), [K25](#k25), [K27](#k27) |
| 1 | [K02](#k02) Tests of the rule pack models | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K03](#k03) Tests of the keys rules.packs, rules.dir and rules.start-severity | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K04](#k04) Tests of the scope match, the new finding kinds and the backlogs of the report | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K05](#k05) Tests of the removal of an index entry, a rule file and a registry rule | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K06](#k06) Tests of the reading, the relocation and the proof of a pack's rules | 🧪 test-writer | none | [K20](#k20) |
| 1 | [K07](#k07) Tests of the backlog of a rule | 🧪 test-writer | none | [K21](#k21) |
| 1 | [K08](#k08) Tests of the files a rule pack writes in a project and takes away | 🧪 test-writer | none | [K22](#k22) |
| 1 | [K09](#k09) Tests of a language pack's rule turned off, and of the default that keeps them all | 🧪 test-writer | none | [K23](#k23) |
| 1 | [K10](#k10) Tests of the errors of the rule packs | 🧪 test-writer | none | [K19](#k19) |
| 1 | [K11](#k11) Tests of the addition and the update of a rule pack | 🧪 test-writer | none | [K24](#k24) |
| 1 | [K12](#k12) Tests of a rule turned off with its reason and of the removal of a pack | 🧪 test-writer | none | [K25](#k25) |
| 1 | [K13](#k13) Tests of the rule check with packs and backlogs | 🧪 test-writer | none | [K26](#k26) |
| 1 | [K14](#k14) Tests of the commands hscaffold rule pack add, off, update and remove | 🧪 test-writer | none | [K27](#k27) |
| 2 | [K15](#k15) The rule pack models | 🐍 implementer | [K02](#k02) | [K16](#k16), [K17](#k17), [K20](#k20), [K29](#k29) |
| 2 | [K18](#k18) An index entry, a rule file and a registry rule that can be written and can leave | 🐍 implementer | [K05](#k05) | [K20](#k20), [K29](#k29), [K22](#k22) |
| 2 | [K19](#k19) The errors of the rule packs | 🐍 implementer | [K10](#k10) | [K20](#k20), [K21](#k21), [K23](#k23) |
| 3 | [K16](#k16) The keys rules.packs, rules.dir and rules.start-severity | 🐍 implementer | [K03](#k03), [K15](#k15) | [K21](#k21), [K23](#k23), [K28](#k28), [K22](#k22) |
| 3 | [K17](#k17) The scope match, the new finding kinds and the backlogs of the report | 🐍 implementer | [K04](#k04), [K15](#k15) | [K21](#k21), [K29](#k29) |
| 3 | [K20](#k20) The reading, the relocation and the proof of a pack's rules | 🐍 implementer | [K06](#k06), [K15](#k15), [K18](#k18), [K19](#k19) | [K24](#k24) |
| 4 | [K21](#k21) The backlog of a rule: listed, judged and only ever shrunk | 🐍 implementer | [K07](#k07), [K16](#k16), [K17](#k17), [K19](#k19) | [K22](#k22), [K26](#k26) |
| 4 | [K23](#k23) A language pack's rule turned off, in the rendered rules and in the project's files | 🐍 implementer | [K09](#k09), [K16](#k16), [K19](#k19) | [K26](#k26), [K25](#k25) |
| 4 | [K28](#k28) README of the configuration models | 📝 doc-writer | [K16](#k16) | none |
| 4 | [K29](#k29) README of the rule models | 📝 doc-writer | [K15](#k15), [K17](#k17), [K18](#k18) | none |
| 5 | [K22](#k22) The files a rule pack writes in a project and takes away | 🐍 implementer | [K08](#k08), [K16](#k16), [K18](#k18), [K21](#k21) | [K24](#k24), [K25](#k25) |
| 5 | [K26](#k26) The rule check with packs and backlogs | 🐍 implementer | [K01](#k01), [K13](#k13), [K21](#k21), [K23](#k23) | [K27](#k27), [K30](#k30) |
| 6 | [K24](#k24) The addition and the update of a rule pack | 🐍 implementer | [K01](#k01), [K11](#k11), [K20](#k20), [K22](#k22) | [K25](#k25), [K27](#k27) |
| 7 | [K25](#k25) A rule turned off with its reason, and a pack removed | 🐍 implementer | [K01](#k01), [K12](#k12), [K22](#k22), [K23](#k23), [K24](#k24) | [K27](#k27) |
| 8 | [K27](#k27) The commands hscaffold rule pack add, off, update and remove | 🐍 implementer | [K01](#k01), [K14](#k14), [K24](#k24), [K25](#k25), [K26](#k26) | [K30](#k30), [K31](#k31) |
| 9 | [K30](#k30) README of the rules module | 📝 doc-writer | [K26](#k26), [K27](#k27) | none |
| 9 | [K31](#k31) README of the commands | 📝 doc-writer | [K27](#k27) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Shared test project and local pack builder for the rule pack tests"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the rule pack models"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the keys rules.packs, rules.dir and rules.start-severity"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the scope match, the new finding kinds and the backlogs of the report"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the removal of an index entry, a rule file and a registry rule"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the reading, the relocation and the proof of a pack's rules"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the backlog of a rule"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the files a rule pack writes in a project and takes away"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests of a language pack's rule turned off, and of the default that keeps them all"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Tests of the errors of the rule packs"]:::test_writer
    K11["K11 · 🧪 test-writer<br/>Tests of the addition and the update of a rule pack"]:::test_writer
    K12["K12 · 🧪 test-writer<br/>Tests of a rule turned off with its reason and of the removal of a pack"]:::test_writer
    K13["K13 · 🧪 test-writer<br/>Tests of the rule check with packs and backlogs"]:::test_writer
    K14["K14 · 🧪 test-writer<br/>Tests of the commands hscaffold rule pack add, off, update and remove"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K15["K15 · 🐍 implementer<br/>The rule pack models"]:::implementer
    K18["K18 · 🐍 implementer<br/>An index entry, a rule file and a registry rule that can be written and can leave"]:::implementer
    K19["K19 · 🐍 implementer<br/>The errors of the rule packs"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K16["K16 · 🐍 implementer<br/>The keys rules.packs, rules.dir and rules.start-severity"]:::implementer
    K17["K17 · 🐍 implementer<br/>The scope match, the new finding kinds and the backlogs of the report"]:::implementer
    K20["K20 · 🐍 implementer<br/>The reading, the relocation and the proof of a pack's rules"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K21["K21 · 🐍 implementer<br/>The backlog of a rule: listed, judged and only ever shrunk"]:::implementer
    K23["K23 · 🐍 implementer<br/>A language pack's rule turned off, in the rendered rules and in the project's files"]:::implementer
    K28["K28 · 📝 doc-writer<br/>README of the configuration models"]:::doc_writer
    K29["K29 · 📝 doc-writer<br/>README of the rule models"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K22["K22 · 🐍 implementer<br/>The files a rule pack writes in a project and takes away"]:::implementer
    K26["K26 · 🐍 implementer<br/>The rule check with packs and backlogs"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K24["K24 · 🐍 implementer<br/>The addition and the update of a rule pack"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K25["K25 · 🐍 implementer<br/>A rule turned off with its reason, and a pack removed"]:::implementer
  end
  subgraph W8["Wave 8"]
    direction TB
    K27["K27 · 🐍 implementer<br/>The commands hscaffold rule pack add, off, update and remove"]:::implementer
  end
  subgraph W9["Wave 9"]
    direction TB
    K30["K30 · 📝 doc-writer<br/>README of the rules module"]:::doc_writer
    K31["K31 · 📝 doc-writer<br/>README of the commands"]:::doc_writer
  end
  K02 --> K15
  K05 --> K18
  K10 --> K19
  K03 --> K16
  K15 --> K16
  K04 --> K17
  K15 --> K17
  K06 --> K20
  K15 --> K20
  K18 --> K20
  K19 --> K20
  K07 --> K21
  K16 --> K21
  K17 --> K21
  K19 --> K21
  K09 --> K23
  K16 --> K23
  K19 --> K23
  K16 --> K28
  K15 --> K29
  K17 --> K29
  K18 --> K29
  K08 --> K22
  K16 --> K22
  K18 --> K22
  K21 --> K22
  K01 --> K26
  K13 --> K26
  K21 --> K26
  K23 --> K26
  K01 --> K24
  K11 --> K24
  K20 --> K24
  K22 --> K24
  K01 --> K25
  K12 --> K25
  K22 --> K25
  K23 --> K25
  K24 --> K25
  K01 --> K27
  K14 --> K27
  K24 --> K27
  K25 --> K27
  K26 --> K27
  K26 --> K30
  K27 --> K30
  K27 --> K31
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Shared test project and local pack builder for the rule pack tests

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K26](#k26), [K24](#k24), [K25](#k25), [K27](#k27) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/pack/project.py`
- `tests/module/rule/pack/conftest.py`

**Done when:** `uv run ruff check tests/module/rule/pack` passes, and `uv run python -c "import tests.module.rule.pack.project"` succeeds.

**Brief:**

Write the support code that the tests of the rule pack flows share. No test is written here.

Specifications: UC-F7-09 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md). Rules: AGENT.md (Tests), TKT-4 (docs/harness/rules/tkt-4.md).

1. `tests/module/rule/pack/project.py`: the class `RulePackProject` of the interface. It builds a real project in a folder, and a real pack in a local Git repository with the existing `LocalSource` of `tests/extension/registry/source/local_source.py` (`with_manifest(kind, name, engine)`, `with_file(path, text)`, `tag(version, signing="trusted"|"none")`, `.url`). Take the shape of harness.yaml, of the index and of a page from `tests/module/rule/check/test_run.py`.
2. `tests/module/rule/pack/conftest.py`: the fixture `pack_source`, which returns `RulePackProject.trust(tmp_path, monkeypatch)`. `trust` does what the fixture of `tests/extension/registry/source/conftest.py` does (keys, allowed signers, `GIT_CONFIG_GLOBAL`, `GIT_CONFIG_NOSYSTEM`), so that tests outside this folder can call it too.

Other test tasks of this wave are written against the interface of this task while you write it: keep its names and signatures exactly.

The pack layout is the one of this ticket: `hscaffold-pack.yaml`, `index.md` in the format of the project index, `pages/<ID>.md`, `pages/<ID>.yaml`, `examples/<ID>/broken.txt` and `examples/<ID>/clean.txt`. Each rule has one `pattern` enforcer that refuses a word. Use no mock and no `__init__.py`, one class per file, no module-level code, `encoding="utf-8"` everywhere, and the code must run on Windows, macOS and Linux.

Interface (the tests and the code meet on it): MODULE tests/module/rule/pack/project.py
class RulePackProject:
    HARNESS: ClassVar[str]      # harness.yaml with project demo, languages [python], git github, project-management none, ai-tools claude-code at project scope, modules.rules true
    def __init__(self, root: Path, rules: str = "") -> None     # creates root and writes harness.yaml, `rules` being YAML text appended at the top level, such as 'rules:\n  start-severity: error\n'
    root: Path
    def write(self, relative: str, text: str) -> Path           # creates the parent folders, LF line ends
    def read(self, relative: str) -> str
    def exists(self, relative: str) -> bool
    def snapshot(self) -> Dict[str, bytes]                      # the bytes of every file, by project-relative POSIX path
    def console(self, answers: Sequence[str] = (), attended: bool = False) -> Tuple[TerminalConsole, io.StringIO]
        # plain output, NO_COLOR and COLUMNS=200; attended=False means nobody can answer a prompt, attended=True feeds the answers as lines of input
    @staticmethod
    def trust(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]
    @staticmethod
    def fill(source: LocalSource, words: Mapping[str, str], name: str = "team-rules", engine: str = ">=0.0.0", unproved: Sequence[str] = ()) -> LocalSource
        # writes a rule pack: one rule per key (a rule ID) whose pattern enforcer refuses the word given; the broken example of an ID in `unproved` does not hold the word, so that the rule does not prove itself. The caller tags the source. Use an engine range the installed engine satisfies.

MODULE tests/module/rule/pack/conftest.py
@pytest.fixture
def pack_source(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]

### <a id="k02"></a>K02: Tests of the rule pack models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/model/module/rule/pack/test_pack.py`
- `tests/model/module/rule/pack/off/test_off.py`
- `tests/model/module/rule/pack/backlog/test_backlog.py`
- `tests/model/module/rule/pack/rule/test_rule.py`

**Done when:** `uv run ruff check tests/model/module/rule/pack` passes, and `uv run pytest tests/model/module/rule/pack -n 2` fails only because the models do not exist yet.

**Brief:**

Write, before the code, the tests of the four models of a rule pack, on the interface pinned for this task.

Specifications: E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md). Rules: AGENT.md (Tests, Pydantic models), TKT-4 (docs/harness/rules/tkt-4.md).

Each file holds one class, `TestRulePack`, `TestRuleOff`, `TestRuleBacklog` and `TestRulePackRule`, with the six model tests of AGENT.md: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`. A required field has no default, so its test checks that a missing value and `None` are refused with the field's own exception.

Also cover:
- `RuleOff`: a blank reason is refused, a rule ID (`PY-3`) and a language rule name (`one-class-per-file`) are both accepted, `py_3` is refused.
- `RulePack`: a rule both on and off is refused, the same rule twice in `off` is refused, `to_data` leaves out an absent signature, `is_language` is true only for the source `registry`, `reason_of` gives the reason or `None`.
- `RuleBacklog`: files are sorted and unique; with 14 files and 13 that still break the rule, `shrunk` gives 13; `shrunk` never adds a file; `new_breaks` gives only the files outside the backlog, so a fixed file that breaks again is a new break.
- `RulePackRule`: an entry and a definition with two different IDs are refused.

No `__init__.py` in tests, one Test class per file, no mock.

Interface (the tests and the code meet on it): Every model is a pydantic BaseModel with extra="forbid" and frozen=True. Every exception is built as (cause, action), and each base derives from SEInvalidModelException of hscaffold.core.exception.

MODULE src/hscaffold/model/module/rule/pack/off/off.py
class RuleOff(BaseModel):
    RULE_PATTERN: ClassVar[str] = r"^([A-Z][A-Z0-9]*-[1-9][0-9]*|[a-z0-9]+(-[a-z0-9]+)*)$"
    rule: str      # required, stripped: a rule ID or the kebab-case name of a language pack's rule; else SERuleOffInvalidRule
    reason: str    # required, stripped, never blank; else SERuleOffInvalidReason
PACKAGE hscaffold.model.module.rule.pack.off.exception (file rule_off_exceptions.py): SEInvalidRuleOffException, SERuleOffInvalidReason, SERuleOffInvalidRule

MODULE src/hscaffold/model/module/rule/pack/pack.py
class RulePack(BaseModel):
    REGISTRY: ClassVar[str] = "registry"
    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"
    name: str                          # required, kebab-case; SERulePackInvalidName
    version: str                       # required, non-blank string; SERulePackInvalidVersion
    source: str                        # required, one non-blank line: a Git address, a path or "registry"; SERulePackInvalidSource
    signature: Optional[str] = None    # non-blank string or None; SERulePackInvalidSignature
    rules: List[str] = []              # the IDs of the rules that are on, unique, each matching RuleOff.RULE_PATTERN, order kept; None gives []; SERulePackInvalidRules
    off: List[RuleOff] = []            # the rules turned off, each rule once; None gives []; mappings are accepted; SERulePackInvalidOff
    model validator: a rule in both rules and off raises SERulePackRuleOnAndOff
    @property is_language -> bool      # source == REGISTRY
    def reason_of(self, rule: str) -> Optional[str]
    def to_data(self) -> Dict[str, JsonValue]   # the mapping written in harness.yaml, keys in field order, without signature when it is None
PACKAGE hscaffold.model.module.rule.pack.exception (file rule_pack_exceptions.py): SEInvalidRulePackException, SERulePackInvalidName, SERulePackInvalidOff, SERulePackInvalidRules, SERulePackInvalidSignature, SERulePackInvalidSource, SERulePackInvalidVersion, SERulePackRuleOnAndOff

MODULE src/hscaffold/model/module/rule/pack/backlog/backlog.py
class RuleBacklog(BaseModel):
    rule: str                  # required, matches RuleEntry.ID_PATTERN; SERuleBacklogInvalidRule
    files: List[str] = []      # project-relative POSIX paths, backslashes turned into /, no absolute path, drive letter or '..'; sorted and unique; None gives []; SERuleBacklogInvalidFiles
    def shrunk(self, breaking: Sequence[str]) -> RuleBacklog       # keeps only the files that are also in breaking
    def new_breaks(self, breaking: Sequence[str]) -> List[str]     # the files of breaking that are not in files, sorted
PACKAGE hscaffold.model.module.rule.pack.backlog.exception (file rule_backlog_exceptions.py): SEInvalidRuleBacklogException, SERuleBacklogInvalidFiles, SERuleBacklogInvalidRule

MODULE src/hscaffold/model/module/rule/pack/rule/rule.py
class RulePackRule(BaseModel):     # one rule read from a pack
    entry: RuleEntry               # required, hscaffold.model.module.rule.entry.entry; SERulePackRuleInvalidEntry
    page: str                      # required, the Markdown of the page, kept as given, never blank; SERulePackRuleInvalidPage
    definition: RuleDefinition     # required, hscaffold.model.module.rule.definition.definition; SERulePackRuleInvalidDefinition
    model validator: entry.id and definition.id differ raises SERulePackRuleIdMismatch
    @property id -> str            # entry.id
PACKAGE hscaffold.model.module.rule.pack.rule.exception (file rule_pack_rule_exceptions.py): SEInvalidRulePackRuleException, SERulePackRuleIdMismatch, SERulePackRuleInvalidDefinition, SERulePackRuleInvalidEntry, SERulePackRuleInvalidPage

### <a id="k03"></a>K03: Tests of the keys rules.packs, rules.dir and rules.start-severity

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/rule/test_packs.py`

**Done when:** `uv run ruff check tests/model/core/config/rule` passes, `uv run pytest tests/model/core/config/rule/test_config.py -n 2` passes, and `uv run pytest tests/model/core/config/rule/test_packs.py -n 2` fails only because the new keys do not exist yet.

**Brief:**

Write, before the code, the tests of the three optional keys that the `rules` section of harness.yaml gains, on the interface pinned for this task. Write them in a new file, class `TestPacks`: the existing `tests/model/core/config/rule/test_config.py` is not changed and must keep passing as it is, its round trip included, which asserts that the dump of a section without the new keys holds only today's keys.

Specifications: I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Rules: AGENT.md (Tests), TKT-4 (docs/harness/rules/tkt-4.md).

Cover: the three keys are absent by default, `None` gives the default, and the dump (by alias and by name) has none of them when they are unset; a full YAML with the three keys is read and round-trips; each bad value is refused with its own exception (an unsafe path for `dir`, an unknown severity, `packs` that is no list, an invalid pack, an `off` entry with no reason, the same pack name twice); `rules_dir` and `starting_severity` give the defaults; `pack` finds a pack by name or gives `None`; `off_rules` gives the names turned off for a language pack, and nothing for a Git pack of the same name or for an unknown one; a whole harness.yaml with `rules.packs` loads through `HarnessConfigFile` of `hscaffold.core.config.file` and `write_keys({"rules.packs": [...]}, path)` writes it and reads it back.

Interface (the tests and the code meet on it): MODULE src/hscaffold/model/core/config/rule/config.py (existing RulesConfig(HarnessSection), frozen, unknown keys refused, snake_case fields read and written under kebab-case keys)
    DIR_DEFAULT: ClassVar[str] = ".harness/rules"
    packs: Optional[List[RulePack]] = None              # key packs
    dir: Optional[str] = None                           # key dir
    start_severity: Optional[RuleSeverity] = None       # key start-severity, RuleSeverity of hscaffold.model.module.rule.enums
    validate_packs: None stays None; a list of RulePack or mappings gives RulePack objects; anything else, an invalid pack or two packs of one name raises SERulesConfigInvalidPacks
    validate_dir: None stays None; the same checks as index_path, raises SERulesConfigInvalidDir
    validate_start_severity: None stays None; 'warning' or 'error', else SERulesConfigInvalidStartSeverity
    A dump, by alias or by name, leaves out each of these three keys while it is None. Every other key is dumped as today.
    @property rules_dir -> str                          # dir, or DIR_DEFAULT
    @property starting_severity -> RuleSeverity         # start_severity, or RuleSeverity.WARNING
    def pack(self, name: str) -> Optional[RulePack]
    def off_rules(self, language: str) -> List[str]     # the rules turned off in the pack of that name whose is_language is True, else []
PACKAGE hscaffold.model.core.config.rule.exception gains SERulesConfigInvalidDir, SERulesConfigInvalidPacks and SERulesConfigInvalidStartSeverity, each a subclass of SEInvalidRulesConfigException built as (cause, action).

USED, MODULE hscaffold.model.module.rule.pack.pack
class RulePack(BaseModel): name: str; version: str; source: str ("registry" for a language pack); signature: Optional[str] = None; rules: List[str] = []; off: List[RuleOff] = []; property is_language -> bool; to_data() -> Dict[str, JsonValue]
USED, MODULE hscaffold.model.module.rule.pack.off.off
class RuleOff(BaseModel): rule: str; reason: str

### <a id="k04"></a>K04: Tests of the scope match, the new finding kinds and the backlogs of the report

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/model/module/rule/scope/test_covers.py`
- `tests/model/module/rule/test_enums.py`
- `tests/model/module/rule/report/test_backlogs.py`

**Done when:** `uv run ruff check tests/model/module/rule` passes, and `uv run pytest tests/model/module/rule/scope tests/model/module/rule/report tests/model/module/rule/test_enums.py -n 2` fails only because the additions do not exist yet.

**Brief:**

Write, before the code, the tests of three small additions to the rule models, on the interface pinned for this task.

Specifications: E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md). Rules: AGENT.md (Tests), TKT-4 (docs/harness/rules/tkt-4.md).

1. `tests/model/module/rule/scope/test_covers.py`, class `TestCovers`: `**` covers every path; `src/**/*.py` covers `src/a.py` and `src/a/b.py` but not `tests/a.py`; `*.py` covers `a.py` and not `src/a.py`; `src/**` covers everything below `src` and not `src` itself; `?` is one character and never a slash; a dot in a glob is a plain dot; a scope with two globs covers the paths of either; the match is case-sensitive.
2. `tests/model/module/rule/test_enums.py` (existing): add the four new members to the expected values of `FindingKind`, and one to the words test. Keep every other test: only `EXAMPLES_MISSING` is a question.
3. `tests/model/module/rule/report/test_backlogs.py`, class `TestBacklogs`: `backlogs` is empty by default and for `None`; objects and mappings are accepted; a text, a number and an invalid mapping are refused with their exception; the round trip keeps them; `backlog_of` finds one by rule ID or gives `None`; a report with a backlog and no finding passes.

The existing `tests/model/module/rule/report/test_report.py` and the existing scope tests are not changed. No `__init__.py`, one Test class per file.

Interface (the tests and the code meet on it): MODULE src/hscaffold/model/module/rule/scope/scope.py (existing class RuleScope: paths: List[str] globs, default ["**"]; languages: List[str])
    def covers(self, path: str) -> bool
        # True when one glob of paths matches the whole project-relative POSIX path. `**` is any number of segments, none included (`src/**` needs at least one segment after src); `*` and `?` never match a slash; [abc] is a character class; case-sensitive. Languages are not judged here. It works on Python 3.11, so it does not use PurePath.full_match.

MODULE src/hscaffold/model/module/rule/enums.py (existing FindingKind), four new members, the members staying sorted by name, none of them a question:
    BACKLOG_OPEN = "backlog-open"            # a file left in the backlog of a rule that is an error
    PACK_INVALID = "pack-invalid"            # a chosen rule pack whose pin, stored copy or engine range is not valid
    RULE_BROKEN = "rule-broken"              # a file outside the backlog breaks the rule
    RULE_OFF_PRESENT = "rule-off-present"    # a rule turned off still has its page, entry or enforcer

MODULE src/hscaffold/model/module/rule/report/report.py (existing class RuleReport, extra="forbid", frozen=True)
    backlogs: List[RuleBacklog] = []         # the backlog of each rule that has one, after the check
    validate_backlogs: None gives []; a list of RuleBacklog or valid mappings; anything else raises SERuleReportInvalidBacklogs
    def backlog_of(self, rule_id: str) -> Optional[RuleBacklog]
    passed is unchanged: True when findings is empty
PACKAGE hscaffold.model.module.rule.report.exception gains SERuleReportInvalidBacklogs(SEInvalidRuleReportException), built as (cause, action).

USED, MODULE hscaffold.model.module.rule.pack.backlog.backlog
class RuleBacklog(BaseModel): rule: str (a rule ID, required); files: List[str] = [] (project-relative POSIX paths, sorted and unique)

### <a id="k05"></a>K05: Tests of the removal of an index entry, a rule file and a registry rule

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/index/test_without.py`
- `tests/module/rule/index/page/test_render.py`
- `tests/model/module/rule/registry/test_without.py`

**Done when:** `uv run ruff check tests/module/rule/index tests/model/module/rule/registry` passes, and `uv run pytest tests/module/rule/index tests/model/module/rule/registry -n 2` fails only because the three methods do not exist yet.

**Brief:**

Write, before the code, the tests of what the rule index, the rule file and the registry gain so that a rule can be written from a pack and can leave, on the interface pinned for this task.

Specifications: UC-F7-09, alternative flows 1 and 4 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md). Rules: AGENT.md (Tests), TKT-4 (docs/harness/rules/tkt-4.md).

1. `tests/module/rule/index/test_without.py`, class `TestWithout`: the entry leaves with its continuation lines; headings, prose and the other entries keep their bytes; `RULE-1` does not take `RULE-10` away; a text without the entry comes back unchanged; a malformed index is refused.
2. `tests/module/rule/index/page/test_render.py`, class `TestRender`: a definition rendered, written and read with `read_definition` is equal to the first one, for a `pattern`, a `command` (with `output`, `file-pattern` and `file-key` in kebab-case) and a `test` enforcer with a path; keys with no value are left out; the text ends with one line end; rendering twice gives the same text.
3. `tests/model/module/rule/registry/test_without.py`, class `TestWithoutRule`: the rule and its key leave, the other rules stay in order, an absent rule changes nothing, and the first registry is not changed.

The existing tests of these three classes are not changed. No `__init__.py`, one Test class per file.

Interface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/index/index.py (existing class RuleIndexFile(RulesFlow), built as RuleIndexFile(root, console=None, pages=None, text=None, logger=None))
    def without(self, text: str, rule_id: str, source: str) -> str
        # the text of the index without the entry of rule_id and its continuation lines, every other line unchanged; the text itself when the entry is absent; SERuleIndexMalformedError when the index is malformed. It writes nothing.

MODULE src/hscaffold/module/rule/index/page/page.py (existing class RulePageFile, built as RulePageFile(text=None, logger=None))
    def render_definition(self, definition: RuleDefinition) -> str
        # the YAML of the rule file: keys in field order, kebab-case where the models use it, keys whose value is None left out, one final line end. read_definition reads it back to an equal definition. It writes nothing.

MODULE src/hscaffold/model/module/rule/registry/registry.py (existing class EnforcementRegistry: rules: Dict[str, List[Enforcer]])
    def without_rule(self, rule_id: str) -> EnforcementRegistry
        # a copy without the key rule_id, an equal copy when it is absent

### <a id="k06"></a>K06: Tests of the reading, the relocation and the proof of a pack's rules

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/pack/content/helpers.py`
- `tests/module/rule/pack/content/test_read.py`
- `tests/module/rule/pack/content/test_located.py`
- `tests/module/rule/pack/content/test_unproved.py`

**Done when:** `uv run ruff check tests/module/rule/pack/content` passes, and `uv run pytest tests/module/rule/pack/content -n 2` fails only because `hscaffold.module.rule.pack.content.content` and its models do not exist yet.

**Brief:**

Write, before the code, the tests of `RulePackContent`, on the interface pinned for this task. Build the folder of a pack by hand in `tmp_path`: no Git is needed here. `helpers.py` holds the shared functions that write a pack folder.

Specifications: BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), UC-F7-09, steps 2 and 3 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md). Rules: AGENT.md (Tests), TKT-4 (docs/harness/rules/tkt-4.md).

- `test_read.py`, `TestRead`: the rules come in the order of the index; `payload` leaves out the manifest, the index and the pages; each gap is refused with `SERulePackContentInvalidError` and names the rule or the file: no index, an empty index, a retired entry, a missing page, a page without its Why part, a missing or invalid rule file, an example or an enforcer path the pack does not hold.
- `test_located.py`, `TestLocated`: the examples, the path of an enforcer and the pack file named in a command line get the prefix, with or without a leading `./`; a path that only contains the name of a pack file, the `{file}` placeholder and a pattern expression stay as they are; the severity is changed only when one is given; the first rule is not changed.
- `test_unproved.py`, `TestUnproved`: rules that prove themselves give no finding; a rule whose broken example passes is named with `BROKEN_EXAMPLE_PASSES`; a rule whose clean example is flagged is named with `CLEAN_EXAMPLE_FLAGGED`; a rule with only a `review` enforcer is named with `ENFORCER_UNRUNNABLE`; a `command` enforcer runs (use `sys.executable`, written with forward slashes, and a script of the pack). Run a coroutine through `asyncio.run`.

No `__init__.py`, one Test class per file, no mock. The tests run on Windows, macOS and Linux.

Interface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/content/content.py
class RulePackContent:
    INDEX: ClassVar[str] = "index.md"
    PAGES: ClassVar[str] = "pages"
    MANIFEST: ClassVar[str] = "hscaffold-pack.yaml"
    def __init__(self, enforcer: Optional[RuleEnforcer] = None, pages: Optional[RulePageFile] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
    def payload(self, files: Sequence[str]) -> List[str]
        # the files of a pack (POSIX paths relative to its root) that a project receives: all but MANIFEST, INDEX and what is below PAGES, sorted
    def read(self, folder: Path, files: Sequence[str]) -> List[RulePackRule]
        # one rule per entry of index.md, in its order, with the text of pages/&lt;ID>.md and the definition of pages/&lt;ID>.yaml
        # raises SERulePackContentInvalidError, naming the rule or the file, when index.md is absent, malformed or empty, an entry is retired, a page is absent or lacks a part, a rule file is absent or invalid, or an example or an enforcer path is not in files
    def located(self, rule: RulePackRule, payload: Sequence[str], prefix: str, severity: Optional[RuleSeverity] = None) -> RulePackRule
        # a copy whose definition names each file of payload below prefix (a project-relative POSIX folder): examples.broken, examples.clean, the path of an enforcer, and each whole occurrence of such a path in the line of a command, with or without './' before it. severity replaces the severity when given. Entry and page are unchanged.
    async def unproved(self, root: Path, rules: Sequence[RulePackRule]) -> List[RuleFinding]
        # the findings of RuleEnforcer.prove for the located rules, run from root, and one ENFORCER_UNRUNNABLE finding for a rule with no provable enforcer. Empty when every rule proves itself.

PACKAGE hscaffold.module.rule.pack.exception: SERulePackContentInvalidError(SERulePackError), built as (cause, action)

USED, MODULE hscaffold.model.module.rule.pack.rule.rule
class RulePackRule(BaseModel): entry: RuleEntry; page: str; definition: RuleDefinition; property id -> str
USED, existing: RuleEnforcer (hscaffold.module.rule.enforcer.enforcer) with async prove(root, settings: RulesConfig, report: RuleReport) -> RuleReport; RulePageFile (hscaffold.module.rule.index.page.page); RuleIndexFile.parse_entries(text, source) (hscaffold.module.rule.index.index); RuleFinding(kind, rule_id, subject, file, line); RuleSeverity and FindingKind (hscaffold.model.module.rule.enums)

### <a id="k07"></a>K07: Tests of the backlog of a rule

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/pack/backlog/helpers.py`
- `tests/module/rule/pack/backlog/test_file.py`
- `tests/module/rule/pack/backlog/test_breaking.py`
- `tests/module/rule/pack/backlog/test_review.py`

**Done when:** `uv run ruff check tests/module/rule/pack/backlog` passes, and `uv run pytest tests/module/rule/pack/backlog -n 2` fails only because `hscaffold.module.rule.pack.backlog.backlog` and what it uses do not exist yet.

**Brief:**

Write, before the code, the tests of `RuleBacklogFile`, on the interface pinned for this task. Build real projects in `tmp_path`, with a real `git init` where a case needs Git. `helpers.py` holds the shared functions: a HarnessConfig, a rule definition with a `pattern` enforcer, and a RuleReport with one entry and its definition.

Specifications: BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), UC-F7-09, step 4 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md). Rules: AGENT.md (Tests), TKT-4 (docs/harness/rules/tkt-4.md).

- `test_file.py`, `TestFile`: the path of a backlog follows `rules.dir`; an absent file gives `None`; a backlog rendered and written is read back equal; invalid YAML, a wrong shape or another rule's ID is refused with `SERulePackBacklogUnreadableError`.
- `test_breaking.py`, `TestBreaking`: `project_files` lists tracked and new files, leaves out the files Git ignores, and walks the folders when the project has no Git; the rules folder, the pages folder, `.git/` and `.hscaffold/` are always left out; `in_scope` follows the globs and the languages of a scope, and a language the project does not use covers nothing; `breaking` gives the sorted files that break the rule; a binary file is skipped for a `pattern` enforcer; a command that cannot start raises `SERuleEnforcerRunError`.
- `test_review.py`, `TestReview`: 14 files break the rule and one is fixed: the backlog holds 13, on the disk and in the report, with no finding for a `warning` rule; the fixed file breaks again: `RULE_BROKEN`; a new file breaks: `RULE_BROKEN`; the same backlog with severity `error`: one `BACKLOG_OPEN` per file left; an empty backlog and no break: no finding; a rule with no backlog file is never run on the project's files and the report comes back equal; a retired rule is left alone; a command that cannot start gives `ENFORCER_UNRUNNABLE` and leaves the backlog as it was; a second review changes no byte.

Run a coroutine through `asyncio.run`. No `__init__.py`, one Test class per file, no mock. The tests run on Windows, macOS and Linux.

Interface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/backlog/backlog.py
class RuleBacklogFile:
    FOLDER: ClassVar[str] = "backlogs"
    LEFT_OUT: ClassVar[Tuple[str, ...]] = (".git", ".hscaffold")
    def __init__(self, root: Path, enforcer: Optional[RuleEnforcer] = None, text: Optional[TextFile] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None
    def path(self, settings: RulesConfig, rule_id: str) -> Path          # &lt;root>/&lt;settings.rules_dir>/backlogs/&lt;rule_id>.yaml
    def read(self, settings: RulesConfig, rule_id: str) -> Optional[RuleBacklog]   # None when the file is absent; SERulePackBacklogUnreadableError when it is unreadable, invalid or holds another rule
    def render(self, backlog: RuleBacklog) -> str                        # YAML with the keys rule and files, one final line end
    def in_scope(self, config: HarnessConfig, scope: RuleScope, files: Sequence[str]) -> List[str]
        # the files scope.covers, kept when scope.languages is empty or the file has an extension of one of these languages among the language packs of the project (PackSet.packs(config), describe().id and .extensions)
    async def project_files(self, config: HarnessConfig) -> List[str]
        # project-relative POSIX paths of the regular files, sorted: `git ls-files --cached --others --exclude-standard -z` run from root through EnforcerCommandRunFactory, or a walk of the folders when Git cannot answer. LEFT_OUT, the folder rules_dir and the folder pages_dir are left out, and so are files that do not exist and symbolic links.
    async def breaking(self, definition: RuleDefinition, files: Sequence[str]) -> List[str]
        # the files for which one provable enforcer fails, sorted. A file that is not UTF-8 text is skipped for a pattern enforcer. Raises SERuleEnforcerRunError when a command cannot run.
    async def review(self, config: HarnessConfig, report: RuleReport) -> RuleReport
        # for each entry of the report that is not retired, has a definition and has a backlog file: judge the files in its scope, write the shrunk backlog when it changed, add it to report.backlogs, and add these findings, each with rule_id, subject and file set to the path:
        #   RULE_BROKEN for each file that breaks the rule outside the backlog, whatever the severity
        #   BACKLOG_OPEN for each file left in the backlog when the severity of the definition is ERROR
        #   ENFORCER_UNRUNNABLE, subject the enforcer's error type, when a command cannot run; the backlog is then left as it was
        # A report with no such rule comes back equal, and the files of the project are not listed.

PACKAGE hscaffold.module.rule.pack.exception: SERulePackBacklogUnreadableError(SERulePackError), built as (cause, action)

USED, MODULE hscaffold.model.core.config.rule.config: RulesConfig with rules_dir -> str, pages_dir: str; config.rules is Optional, RulesConfig() standing for None
USED, MODULE hscaffold.model.module.rule.pack.backlog.backlog: class RuleBacklog(BaseModel): rule: str; files: List[str]; shrunk(breaking) -> RuleBacklog; new_breaks(breaking) -> List[str]
USED, RuleScope.covers(path: str) -> bool (hscaffold.model.module.rule.scope.scope); RuleReport.backlogs: List[RuleBacklog] and backlog_of(rule_id) (hscaffold.model.module.rule.report.report); FindingKind.BACKLOG_OPEN, RULE_BROKEN, ENFORCER_UNRUNNABLE (hscaffold.model.module.rule.enums)
USED, existing: RuleEnforcer.judge(enforcer, root, relative) -> EnforcerOutcome(failed, files) (async, hscaffold.module.rule.enforcer.enforcer); PackSet (hscaffold.module.setup.generation.pack.set); EnforcerCommandRunFactory(arguments, cwd, environment).create() (hscaffold.module.rule.enforcer.command.factory.factory); SERuleEnforcerRunError (hscaffold.module.rule.exception)

### <a id="k08"></a>K08: Tests of the files a rule pack writes in a project and takes away

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/pack/file/helpers.py`
- `tests/module/rule/pack/file/test_write.py`
- `tests/module/rule/pack/file/test_remove.py`
- `tests/module/rule/pack/file/test_restore.py`

**Done when:** `uv run ruff check tests/module/rule/pack/file` passes, and `uv run pytest tests/module/rule/pack/file -n 2` fails only because `hscaffold.module.rule.pack.file.file` and what it uses do not exist yet.

**Brief:**

Write, before the code, the tests of `RulePackFiles`, on the interface pinned for this task. `helpers.py` builds a project, the folder of a pack and its located rules in `tmp_path`: no Git is needed here.

Specifications: UC-F7-09, step 5 and alternative flows 1 and 4 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md). Rules: AGENT.md (Tests), TKT-4 (docs/harness/rules/tkt-4.md).

- `test_write.py`, `TestWrite`: each rule has its index entry, its page with the pack's bytes, its rule file and its backlog; an enforcer that names a path is in the registry too, and a `pattern` or a `command` one is only in the rule file; the pack's other files are copied below the pack's folder; a project with no index gets one; the project's own rules are unchanged; writing again with new texts replaces the entry once and takes away a file the pack no longer has; the paths follow `rules.dir`, `rules.index-path` and `rules.pages-dir`.
- `test_remove.py`, `TestRemove`: the entry, the page, the rule file, the backlog and the registry key of a rule all leave together; an example another rule still names stays; removing every rule of a pack and its folder leaves the project's own rules as they were; a file already absent is no error.
- `test_restore.py`, `TestRestore`: after `saved`, a write and `restore`, the snapshot of the project is the one before, files created in between included; `record` writes `rules.packs` in harness.yaml, keeps the other keys, and gives `False` when nothing changes.

No `__init__.py`, one Test class per file, no mock.

Interface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/file/file.py
class RulePackFiles:
    FOLDER: ClassVar[str] = "packs"
    def __init__(self, root: Path, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
    def folder(self, settings: RulesConfig, name: str) -> str
        # the project-relative POSIX folder of a pack's files: &lt;settings.rules_dir>/packs/&lt;name>
    def paths(self, settings: RulesConfig, name: str, rule_ids: Sequence[str]) -> List[Path]
        # every file a change of the pack may touch: harness.yaml, the index, the registry, the page, the rule file and the backlog of each rule, and the files now in the pack's folder
    def saved(self, paths: Sequence[Path]) -> Dict[Path, Optional[bytes]]        # the bytes of each path, None when it is absent
    def restore(self, settings: RulesConfig, name: str, saved: Mapping[Path, Optional[bytes]]) -> None
        # puts each path back, removes the ones that were absent, and removes the files of the pack's folder that saved does not hold, with the folders left empty
    def write(self, settings: RulesConfig, name: str, source: Path, payload: Sequence[str], rules: Sequence[RulePackRule], backlogs: Sequence[RuleBacklog]) -> None
        # copies payload (POSIX paths relative to source) below folder(name) and removes what was there and is no longer in payload; writes the page, the rule file and the index entry of each rule, replacing the ones that exist; puts in the registry the enforcers whose kind needs a path, replacing the rule's earlier ones; writes each backlog
    def remove(self, settings: RulesConfig, name: str, rule_ids: Sequence[str], whole: bool = False) -> None
        # removes the index entry, the page, the rule file, the backlog and the registry key of each rule, then the pack files only these rules named; whole=True removes the pack's folder too. An absent file is ignored.
    def record(self, packs: Sequence[RulePack]) -> bool
        # writes rules.packs in harness.yaml with HarnessConfigFile().write_keys, as RulePack.to_data() gives each pack, sorted by name; True when the file changed
    Errors of TextFile (SETextFileError) and of HarnessConfigFile pass through. The class does not roll back by itself: its caller does, with saved and restore.

USED, MODULE hscaffold.model.module.rule.pack.rule.rule: class RulePackRule(BaseModel): entry: RuleEntry; page: str; definition: RuleDefinition; property id -> str
USED, MODULE hscaffold.model.module.rule.pack.backlog.backlog: class RuleBacklog(BaseModel): rule: str; files: List[str]
USED, MODULE hscaffold.model.module.rule.pack.pack: class RulePack(BaseModel): name, version, source, signature: Optional[str], rules: List[str], off: List[RuleOff]; to_data() -> Dict[str, JsonValue]
USED, RulesConfig.rules_dir -> str, index_path, pages_dir, registry_path (hscaffold.model.core.config.rule.config)
USED, RuleIndexFile.without(text, rule_id, source) -> str, append(path, entry, link) -> bool, link(index_path, page_path) -> str (hscaffold.module.rule.index.index); RulePageFile.render_definition(definition) -> str, page_path, definition_path (hscaffold.module.rule.index.page.page); EnforcementRegistry.without_rule(rule_id) and with_enforcer(rule_id, enforcer); EnforcementRegistryFile.load(path) and save(path, registry) (hscaffold.module.rule.enforcer.registry.file); HarnessConfigFile (hscaffold.core.config.file)
The backlog of a rule is the file &lt;rules_dir>/backlogs/&lt;ID>.yaml, with the path and the text that RuleBacklogFile of hscaffold.module.rule.pack.backlog.backlog gives: path(settings, rule_id) -> Path and render(backlog) -> str.

### <a id="k09"></a>K09: Tests of a language pack's rule turned off, and of the default that keeps them all

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K23](#k23) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/pack/language/test_language.py`
- `tests/module/rule/render/test_off.py`
- `tests/module/rule/render/off/test_off.py`

**Done when:** `uv run ruff check tests/module/rule/pack/language tests/module/rule/render` passes, and `uv run pytest tests/module/rule/pack/language tests/module/rule/render -n 2` fails only because `hscaffold.module.rule.pack.language.language` and the key `rules.packs` do not exist yet.

**Brief:**

Write, before the code, the tests of the rules of the language packs: all on by default, one of them off only when `rules.packs` says so. Use the interface pinned for this task.

Specifications: BR-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), UC-F7-09 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md). Rules: AGENT.md (Tests), TKT-4 (docs/harness/rules/tkt-4.md).

1. `tests/module/rule/render/test_off.py`, class `TestOff`, with the real Python pack: without `rules.packs`, `RuleRender.lines` gives one line per rule of the pack, in the pack's order and with its statement (acceptance criteria 1 and 8); with one rule off, only its line leaves; a Git pack entry named `python` takes nothing away.
2. `tests/module/rule/pack/language/test_language.py`, class `TestLanguageRuleFiles`: `find` finds a rule by its name and by `python:<name>`, and gives `None` for an unknown one; the same name in two language packs (use two stand-in packs in a small Registry, or the real ones if they share a name) is refused and the message names the two keys to choose from; `paths` gives the enforcer files in the folder of the language, at the root for one language and below `python/` for two, then the manifest; `remove` deletes the enforcer file, takes its entry out of the manifest and leaves every other file and entry as it was; a project that never ran `init` (no file, no manifest) is no error.

For the project, write the files a rule names by hand, and a manifest with `ManifestFile` of `src/hscaffold/engine/managed/file/manifest/manifest.py`. No `__init__.py`, one Test class per file, no mock.

Interface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/language/language.py
class LanguageRuleFiles:
    SEPARATOR: ClassVar[str] = ":"
    def __init__(self, root: Path, packs: Optional[PackSet] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
    def find(self, config: HarnessConfig, rule: str) -> Optional[Tuple[str, str]]
        # (language pack ID, rule name) for a rule name or the key "&lt;pack>:&lt;rule>" of a language of the configuration; None when no language pack has it; SERulePackRuleAmbiguousError when several have it and no pack is named
    def paths(self, config: HarnessConfig, language: str, rule: str) -> List[Path]
        # the enforcer files PackRule.enforcers names, in each folder of PackSet.folders(config, pack), then the manifest of the project
    def remove(self, config: HarnessConfig, language: str, rule: str) -> List[str]
        # deletes the enforcer files that no other rule of the pack names and takes their entries out of the project's manifest; gives the project-relative POSIX paths deleted, sorted. An absent file or manifest is ignored.
PACKAGE hscaffold.module.rule.pack.exception: SERulePackRuleAmbiguousError(SERulePackError), built as (cause, action)

MODULE src/hscaffold/module/rule/render/render.py (existing class RuleRender)
    lines(config, project_root) leaves out each rule of a language pack that config.rules.off_rules(&lt;pack ID>) names. With no rules section, or no rules.packs, the lines are today's.

USED, MODULE hscaffold.model.core.config.rule.config: RulesConfig.packs: Optional[List[RulePack]]; off_rules(language: str) -> List[str], the rules turned off in the pack of that name whose source is "registry", else []
USED in harness.yaml: rules: {packs: [{name: python, version: '1.0.0', source: registry, off: [{rule: one-class-per-file, reason: Generated code.}]}]}
USED, existing: PackSet (hscaffold.module.setup.generation.pack.set) with packs(config), folders(config, pack); PackRule(name, statement, enforcers: List[str]) (hscaffold.model.extension.pack.rule.rule); ManifestFile (hscaffold.engine.managed.file.manifest.manifest) with location(scope_root) -> Path, read(scope_root) -> Optional[Manifest], save(manifest, path) -> bool

### <a id="k10"></a>K10: Tests of the errors of the rule packs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/pack/exception/test_rule_pack_errors.py`

**Done when:** `uv run ruff check tests/module/rule/pack/exception` passes, and `uv run pytest tests/module/rule/pack/exception -n 2` fails only because the package `hscaffold.module.rule.pack.exception` does not exist yet.

**Brief:**

Write, before the code, the tests of the error family of the rule packs, on the interface pinned for this task, as `tests/module/rule/exception/test_rule_errors.py` does for the rules.

Specifications: UC-F7-09, error flows (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md). Rules: AGENT.md (Exceptions, Tests), TKT-4 (docs/harness/rules/tkt-4.md).

One class, `TestRulePackErrors`: each error is a `SERulePackError` and a `SERuleError`, keeps its cause and its action, and has the exit code of the interface; the package re-exports every one in a sorted `__all__`. No `__init__.py` in tests.

Interface (the tests and the code meet on it): PACKAGE hscaffold.module.rule.pack.exception (file src/hscaffold/module/rule/pack/exception/rule_pack_errors.py, re-exported by its __init__.py through a sorted __all__)
class SERulePackError(SERuleError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE      # SERuleError of hscaffold.module.rule.exception, built as (cause, action)
Then, sorted by name, each a direct subclass of SERulePackError with its own EXIT_CODE:
    SERulePackAlreadyAddedError      ExitCode.USAGE     # a pack or a language of that name is already in the project
    SERulePackBacklogUnreadableError ExitCode.FAILURE   # a backlog file cannot be read
    SERulePackContentInvalidError    ExitCode.FAILURE   # the pack's index, a page, a rule file or an example is absent or invalid
    SERulePackRuleAmbiguousError     ExitCode.USAGE     # several language packs have a rule of that name
    SERulePackRuleTakenError         ExitCode.FAILURE   # the project already has a rule with an ID of the pack
    SERulePackRuleUnknownError       ExitCode.USAGE     # no pack of the project has that rule
    SERulePackUnknownError           ExitCode.USAGE     # no pack of that name was added
    SERulePackUnprovedError          ExitCode.FAILURE   # a rule of the pack does not prove itself on its examples

### <a id="k11"></a>K11: Tests of the addition and the update of a rule pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K24](#k24) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/pack/install/test_add.py`
- `tests/module/rule/pack/install/test_refusal.py`
- `tests/module/rule/pack/install/test_update.py`

**Done when:** `uv run ruff check tests/module/rule/pack/install` passes, and `uv run pytest tests/module/rule/pack/install -n 2` fails only because `hscaffold.module.rule.pack.install.install` does not exist yet.

**Brief:**

Write, before the code, the tests of `RulePackInstall`, on the interface pinned for this task. Use the fixture `pack_source` of `tests/module/rule/pack/conftest.py` and the class `RulePackProject` of `tests/module/rule/pack/project.py`, both pinned below. The packs are real local Git repositories.

Specifications: UC-F7-09 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md), REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md). Rules: AGENT.md (Tests), TKT-4 (docs/harness/rules/tkt-4.md).

- `test_add.py`, `TestAdd`: an approved pack (acceptance criterion 5) writes its rules as `warning` with their backlogs, records the pack in `rules.packs`, and pins its version, hash and signature in the lock; the preview names each rule with its enforcer kinds and severity, the bytes added to the index and the size of each backlog; a rule whose scope holds no file starts as `error`; `rules.start-severity: error` is followed; the project's own rules keep their severity (criterion 8); an answer of yes at the prompt works as `--yes`; after `add`, `RuleCheck(root).check()` gives `SUCCESS`.
- `test_refusal.py`, `TestRefusal`: for each case the snapshot of the project's files is unchanged and no checkout is left in `.hscaffold/`: a rule whose broken example passes is refused and named (criterion 2); a rule ID the project already has; a pack name already added or that is a language of the project; an engine range that does not fit; nobody to answer and no `--yes`, where the preview is printed and the code is `FAILURE`; an answer of no, where the code is `SUCCESS`; an unsigned pack when nobody can answer or the name typed is wrong, none of its enforcers having run; a failure of the last step (a lock that cannot be written), after which every file is back.
- `test_update.py`, `TestUpdate`: a new version replaces the pages, adds its new rule as `warning` with a backlog, takes away a rule it dropped, keeps a rule turned off as off with its reason, and keeps the severity and the backlog of the rules already there; the same version changes nothing; no approval changes nothing; an unknown name and a language pack's name are refused.

Run a coroutine through `asyncio.run`. No `__init__.py`, one Test class per file, no mock.

Support code, pinned here with this task's interface. Task K01 writes it in this same wave, so it is not in your worktree yet: write against this text, and never create, copy or stand in for these two files.

MODULE tests/module/rule/pack/project.py
class RulePackProject:
    HARNESS: ClassVar[str]      # harness.yaml with project demo, languages [python], git github, project-management none, ai-tools claude-code at project scope, modules.rules true
    def __init__(self, root: Path, rules: str = "") -> None     # creates root and writes harness.yaml, `rules` being YAML text appended at the top level, such as 'rules:\n  start-severity: error\n'
    root: Path
    def write(self, relative: str, text: str) -> Path           # creates the parent folders, LF line ends
    def read(self, relative: str) -> str
    def exists(self, relative: str) -> bool
    def snapshot(self) -> Dict[str, bytes]                      # the bytes of every file, by project-relative POSIX path
    def console(self, answers: Sequence[str] = (), attended: bool = False) -> Tuple[TerminalConsole, io.StringIO]
        # plain output, NO_COLOR and COLUMNS=200; attended=False means nobody can answer a prompt, attended=True feeds the answers as lines of input
    @staticmethod
    def trust(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]
    @staticmethod
    def fill(source: LocalSource, words: Mapping[str, str], name: str = "team-rules", engine: str = ">=0.0.0", unproved: Sequence[str] = ()) -> LocalSource
        # writes a rule pack: one rule per key (a rule ID) whose pattern enforcer refuses the word given; the broken example of an ID in `unproved` does not hold the word, so that the rule does not prove itself. The caller tags the source.
        # the pack holds hscaffold-pack.yaml, index.md, pages/&lt;ID>.md, pages/&lt;ID>.yaml, examples/&lt;ID>/broken.txt and examples/&lt;ID>/clean.txt
MODULE tests/module/rule/pack/conftest.py
@pytest.fixture
def pack_source(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]     # returns RulePackProject.trust(tmp_path, monkeypatch)
EXISTING, tests/extension/registry/source/local_source.py: class LocalSource with with_manifest(kind, name, engine), with_file(path, text), tag(version, signing="trusted"|"none") and the property url.

Loading (TKT-4): the hand-off check accepts a collection error only when it names a missing `hscaffold` module, and refuses a missing `tests` one. So each test file imports `RulePackInstall` from `hscaffold.module.rule.pack.install.install`, which ruff sorts before the imports from `tests`: the collection then stops on that module, as expected. Report it in your result.

Interface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/install/install.py
class RulePackInstall(RulesFlow):      # hscaffold.module.rule.flow.RulesFlow: harness() -> HarnessConfig, settings(config) -> RulesConfig, project_path(relative) -> Path
    ADD_COMMAND: ClassVar[str] = "rule pack add"
    UPDATE_COMMAND: ClassVar[str] = "rule pack update"
    YES_OPTION: ClassVar[str] = "--yes"
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, source: Optional[PackSource] = None, logger: Optional[Logger] = None) -> None
    async def add(self, source: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode
    async def update(self, name: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode
Order of add:
    1. harness() and settings(); PackSource.preview(PackKind.RULE, source, version), whose errors pass through
    2. SERulePackAlreadyAddedError when rules.packs or the languages already hold the pack's name
    3. an unsigned pack: console.read asks for its name; nobody to answer or another name gives a refused line and ExitCode.FAILURE, before any enforcer runs
    4. RulePackContent.read, then SERulePackRuleTakenError for an ID of the project's index or of a page
    5. RulePackContent.unproved on the rules located in the checkout: a finding gives SERulePackUnprovedError, whose cause names each rule
    6. the backlog of each rule on the project's files. A rule starts as ERROR when no file is in its scope, else at settings.starting_severity
    7. the preview, printed in every case: pack, version and signature, one line per rule with its ID, title, enforcer kinds, severity and number of backlog files, then the UTF-8 bytes added to the index
    8. assume_yes or ConfirmPrompt: NO gives SUCCESS with nothing written, UNATTENDED gives FAILURE with nothing written
    9. RulePackFiles.write with the rules located in the pack's folder, RulePackFiles.record, then PackSource.install. Any failure restores every file.
    The checkout is removed on every path. After success, a next step line names hscaffold upgrade, which renders the rules for each AI tool.
update does the same for a pack already added, from its recorded source: SERulePackUnknownError for a name that rules.packs does not hold or whose pack is a language's; the version already pinned gives SUCCESS and changes nothing; a rule turned off is not written and keeps its reason; a rule already there keeps its severity and its backlog; a new rule starts as in add; a rule the new version dropped leaves with its page, entry and enforcer.
The recorded pack is RulePack(name, version=pin.version, source=pin.source, signature=pin.signature, rules=&lt;the IDs written>, off=&lt;the rules turned off>).

USED, existing, hscaffold.extension.registry.source.source: class PackSource(root, engine_version=None, logger=None): async preview(kind, source, version=None) -> PackPreview (pin: PackPin with name, source, version, signature, hash, signed; files: List[str]; checkout: Path); install(preview, trusted_name=None) -> PackPin; discard(preview); lock.read(root) -> PackLock with find(kind, name). PackKind.RULE is in hscaffold.model.extension.registry.source.enums.
USED, hscaffold.module.rule.pack.content.content: class RulePackContent(enforcer=None, pages=None, text=None, logger=None): payload(files) -> List[str]; read(folder, files) -> List[RulePackRule]; located(rule, payload, prefix, severity=None) -> RulePackRule; async unproved(root, rules) -> List[RuleFinding]
USED, hscaffold.module.rule.pack.backlog.backlog: class RuleBacklogFile(root, enforcer=None, text=None, packs=None, logger=None): read(settings, rule_id) -> Optional[RuleBacklog]; in_scope(config, scope, files) -> List[str]; async project_files(config) -> List[str]; async breaking(definition, files) -> List[str]
USED, hscaffold.module.rule.pack.file.file: class RulePackFiles(root, text=None, logger=None): folder(settings, name) -> str; paths(settings, name, rule_ids) -> List[Path]; saved(paths) -> Dict[Path, Optional[bytes]]; restore(settings, name, saved) -> None; write(settings, name, source, payload, rules, backlogs) -> None; remove(settings, name, rule_ids, whole=False) -> None; record(packs) -> bool
USED, hscaffold.module.rule.pack.exception: SERulePackAlreadyAddedError, SERulePackRuleTakenError, SERulePackUnknownError, SERulePackUnprovedError

### <a id="k12"></a>K12: Tests of a rule turned off with its reason and of the removal of a pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K25](#k25) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/pack/removal/helpers.py`
- `tests/module/rule/pack/removal/test_off.py`
- `tests/module/rule/pack/removal/test_language.py`
- `tests/module/rule/pack/removal/test_remove.py`

**Done when:** `uv run ruff check tests/module/rule/pack/removal` passes, and `uv run pytest tests/module/rule/pack/removal -n 2` fails only because `hscaffold.module.rule.pack.removal.removal` and `hscaffold.module.rule.pack.install.install` do not exist yet.

**Brief:**

Write, before the code, the tests of `RulePackRemoval`, on the interface pinned for this task. Use the fixture `pack_source` of `tests/module/rule/pack/conftest.py` and the class `RulePackProject` of `tests/module/rule/pack/project.py`, both pinned below. `helpers.py` installs a pack of two rules in a project through `RulePackInstall(root).add(source, None, True)` of `hscaffold.module.rule.pack.install.install`.

Specifications: UC-F7-09, alternative flows 1 and 4 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), BR-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md). Rules: AGENT.md (Tests), TKT-4 (docs/harness/rules/tkt-4.md).

- `test_off.py`, `TestOff`: without a reason the question is asked, and a blank answer or nobody to answer leaves every file as it was, with `FAILURE` (acceptance criterion 3); a typed reason, or `reason=`, removes the page, the entry, the rule file, the backlog and the registry key together, records the reason in the pack's `off` list, leaves the other rule, and `RuleCheck(root).check()` then gives `SUCCESS` (criterion 4); a rule already off says so and changes nothing; an unknown rule and one of the project's own rules are refused; a failed write puts every file back.
- `test_language.py`, `TestLanguage`: a rule of the Python pack turned off leaves its scanner file and its manifest entry, its reason is recorded in a pack entry named `python` with the source `registry`, and a second rule joins the same entry; the other rules of the language stay.
- `test_remove.py`, `TestRemove`: the rules, pages, backlogs, files and enforcers of a pack leave together, with its entry in `rules.packs`, its pin in the lock and its stored copy; the project's own rules stay; nobody to answer and no `--yes` gives `FAILURE` with nothing changed, an answer of no `SUCCESS`; an unknown pack and a language's pack are refused.

No `__init__.py`, one Test class per file, no mock.

Support code, pinned here with this task's interface. Task K01 writes it in this same wave, so it is not in your worktree yet: write against this text, and never create, copy or stand in for these two files.

MODULE tests/module/rule/pack/project.py
class RulePackProject:
    HARNESS: ClassVar[str]      # harness.yaml with project demo, languages [python], git github, project-management none, ai-tools claude-code at project scope, modules.rules true
    def __init__(self, root: Path, rules: str = "") -> None     # creates root and writes harness.yaml, `rules` being YAML text appended at the top level, such as 'rules:\n  start-severity: error\n'
    root: Path
    def write(self, relative: str, text: str) -> Path           # creates the parent folders, LF line ends
    def read(self, relative: str) -> str
    def exists(self, relative: str) -> bool
    def snapshot(self) -> Dict[str, bytes]                      # the bytes of every file, by project-relative POSIX path
    def console(self, answers: Sequence[str] = (), attended: bool = False) -> Tuple[TerminalConsole, io.StringIO]
        # plain output, NO_COLOR and COLUMNS=200; attended=False means nobody can answer a prompt, attended=True feeds the answers as lines of input
    @staticmethod
    def trust(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]
    @staticmethod
    def fill(source: LocalSource, words: Mapping[str, str], name: str = "team-rules", engine: str = ">=0.0.0", unproved: Sequence[str] = ()) -> LocalSource
        # writes a rule pack: one rule per key (a rule ID) whose pattern enforcer refuses the word given; the broken example of an ID in `unproved` does not hold the word, so that the rule does not prove itself. The caller tags the source.
        # the pack holds hscaffold-pack.yaml, index.md, pages/&lt;ID>.md, pages/&lt;ID>.yaml, examples/&lt;ID>/broken.txt and examples/&lt;ID>/clean.txt
MODULE tests/module/rule/pack/conftest.py
@pytest.fixture
def pack_source(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]     # returns RulePackProject.trust(tmp_path, monkeypatch)
EXISTING, tests/extension/registry/source/local_source.py: class LocalSource with with_manifest(kind, name, engine), with_file(path, text), tag(version, signing="trusted"|"none") and the property url.

Loading (TKT-4): the hand-off check accepts a collection error only when it names a missing `hscaffold` module, and refuses a missing `tests` one. So each test file imports `RulePackRemoval` from `hscaffold.module.rule.pack.removal.removal`, and `helpers.py` imports `RulePackInstall` from `hscaffold.module.rule.pack.install.install`, which ruff sorts before the imports from `tests`: the collection then stops on that module, as expected. Report it in your result.

Interface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/removal/removal.py
class RulePackRemoval(RulesFlow):      # hscaffold.module.rule.flow.RulesFlow: harness() -> HarnessConfig, settings(config) -> RulesConfig, project_path(relative) -> Path
    OFF_COMMAND: ClassVar[str] = "rule pack off"
    REMOVE_COMMAND: ClassVar[str] = "rule pack remove"
    YES_OPTION: ClassVar[str] = "--yes"
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, source: Optional[PackSource] = None, logger: Optional[Logger] = None) -> None
    def off(self, rule: str, reason: Optional[str] = None) -> ExitCode
    def remove(self, name: str, assume_yes: bool = False) -> ExitCode
off: finds rule among the rules of the packs of rules.packs, then among the language packs with LanguageRuleFiles.find; SERulePackRuleUnknownError when neither has it. A rule already off gives an information line and SUCCESS. A missing or blank reason is asked with console.read; a blank answer or None gives a refused line that names --reason, ExitCode.FAILURE and nothing changed. Then, for a pack from Git: RulePackFiles.remove and RulePackFiles.record with the rule moved from rules to off. For a language's rule: LanguageRuleFiles.remove and RulePackFiles.record with the pack RulePack(name=&lt;language ID>, version=&lt;PackageVersion().read()>, source="registry", off=[...]), created at the first rule turned off. Any failure restores every file, and the reason is never logged.
remove: SERulePackUnknownError when rules.packs does not hold the name or the pack is a language's. It prints the rules that leave, then asks with ConfirmPrompt unless assume_yes: NO gives SUCCESS, UNATTENDED gives FAILURE, both with nothing changed. Then RulePackFiles.remove(whole=True), RulePackFiles.record without the pack, and PackSource.remove(PackKind.RULE, name). Any failure restores every file.
Both print a next step line that names hscaffold upgrade, which renders the rules for each AI tool.

USED, hscaffold.module.rule.pack.file.file: class RulePackFiles(root, text=None, logger=None): folder(settings, name) -> str; paths(settings, name, rule_ids) -> List[Path]; saved(paths) -> Dict[Path, Optional[bytes]]; restore(settings, name, saved) -> None; remove(settings, name, rule_ids, whole=False) -> None; record(packs) -> bool
USED, hscaffold.module.rule.pack.language.language: class LanguageRuleFiles(root, packs=None, text=None, logger=None): find(config, rule) -> Optional[Tuple[str, str]]; paths(config, language, rule) -> List[Path]; remove(config, language, rule) -> List[str]
USED, hscaffold.module.rule.pack.install.install, by the tests only: RulePackInstall(root, console=None, source=None, logger=None) with async add(source, version=None, assume_yes=False) -> ExitCode
USED, hscaffold.model.module.rule.pack.pack.RulePack(name, version, source, signature=None, rules=[], off=[]) with reason_of(rule) -> Optional[str]; hscaffold.model.module.rule.pack.off.off.RuleOff(rule, reason)
USED, hscaffold.module.rule.pack.exception: SERulePackRuleUnknownError, SERulePackUnknownError
USED, existing: PackSource.remove(kind, name) (hscaffold.extension.registry.source.source); PackageVersion (hscaffold.core.terminal.version.version); ConfirmPrompt (hscaffold.core.terminal.prompt.confirm) and ConfirmAnswer (hscaffold.core.terminal.prompt.enums)

### <a id="k13"></a>K13: Tests of the rule check with packs and backlogs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K26](#k26) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/pack/check/test_check.py`
- `tests/module/rule/check/test_backlog.py`
- `tests/module/rule/check/backlog/test_backlog.py`

**Done when:** `uv run ruff check tests/module/rule/pack/check tests/module/rule/check` passes, and `uv run pytest tests/module/rule/pack/check tests/module/rule/check -n 2` fails only in the two new files, because the code does not exist yet.

**Brief:**

Write, before the code, the tests of what `hscaffold rule check` gains, on the interface pinned for this task. Use the fixture `pack_source` of `tests/module/rule/pack/conftest.py` in the first file, and the class `RulePackProject` of `tests/module/rule/pack/project.py` in both. Both are pinned below.

Specifications: BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Rules: AGENT.md (Tests), TKT-4 (docs/harness/rules/tkt-4.md).

- `tests/module/rule/pack/check/test_check.py`, `TestRulePackCheck`: no `rules.packs` gives no finding and reads no lock; a pack in order gives none; a pack with no pin, a stored copy that was changed, a version that differs from the pin and an engine range that no longer fits each give one `PACK_INVALID` that names the pack and the reason; a rule turned off whose page, entry or registry key came back gives `RULE_OFF_PRESENT`; a language's pack entry needs no pin, and its rule turned off gives `RULE_OFF_PRESENT` when its enforcer file is there again. Write the lock and the stored copy by adding a real pack with `PackSource` (`preview`, then `install`).
- `tests/module/rule/check/test_backlog.py`, `TestBacklog`, with a project whose rule file, page, entry and backlog file are written by hand: 14 files break a `warning` rule and one is fixed: `SUCCESS`, the backlog file holds 13 and the output says so (acceptance criterion 6); that file breaks again, or a new file breaks: `FAILURE` and the file is named; the rule file is changed to `severity: error`: `FAILURE` and each file left is named (criterion 7); a project with no backlog prints what it prints today and writes no file; `check("RULE-1")` judges only that rule's backlog; the verdict of a rule with 13 open files names the kind once.

The existing tests of `tests/module/rule/check/` are not changed and must keep passing. Run a coroutine through `asyncio.run`. No `__init__.py`, one Test class per file, no mock.

Support code, pinned here with this task's interface. Task K01 writes it in this same wave, so it is not in your worktree yet: write against this text, and never create, copy or stand in for these two files.

MODULE tests/module/rule/pack/project.py
class RulePackProject:
    HARNESS: ClassVar[str]      # harness.yaml with project demo, languages [python], git github, project-management none, ai-tools claude-code at project scope, modules.rules true
    def __init__(self, root: Path, rules: str = "") -> None     # creates root and writes harness.yaml, `rules` being YAML text appended at the top level, such as 'rules:\n  start-severity: error\n'
    root: Path
    def write(self, relative: str, text: str) -> Path           # creates the parent folders, LF line ends
    def read(self, relative: str) -> str
    def exists(self, relative: str) -> bool
    def snapshot(self) -> Dict[str, bytes]                      # the bytes of every file, by project-relative POSIX path
    def console(self, answers: Sequence[str] = (), attended: bool = False) -> Tuple[TerminalConsole, io.StringIO]
        # plain output, NO_COLOR and COLUMNS=200; attended=False means nobody can answer a prompt, attended=True feeds the answers as lines of input
    @staticmethod
    def trust(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]
    @staticmethod
    def fill(source: LocalSource, words: Mapping[str, str], name: str = "team-rules", engine: str = ">=0.0.0", unproved: Sequence[str] = ()) -> LocalSource
        # writes a rule pack: one rule per key (a rule ID) whose pattern enforcer refuses the word given; the broken example of an ID in `unproved` does not hold the word, so that the rule does not prove itself. The caller tags the source.
        # the pack holds hscaffold-pack.yaml, index.md, pages/&lt;ID>.md, pages/&lt;ID>.yaml, examples/&lt;ID>/broken.txt and examples/&lt;ID>/clean.txt
MODULE tests/module/rule/pack/conftest.py (seen only by the tests below tests/module/rule/pack/)
@pytest.fixture
def pack_source(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]     # returns RulePackProject.trust(tmp_path, monkeypatch)
EXISTING, tests/extension/registry/source/local_source.py: class LocalSource with with_manifest(kind, name, engine), with_file(path, text), tag(version, signing="trusted"|"none") and the property url.

Loading (TKT-4): the hand-off check accepts a collection error only when it names a missing `hscaffold` module, and refuses a missing `tests` one. So `test_check.py` imports `RulePackCheck` from `hscaffold.module.rule.pack.check.check`, and `test_backlog.py` imports `RuleBacklogFile` from `hscaffold.module.rule.pack.backlog.backlog` and uses its `path` to find the backlog file. ruff sorts these imports before the ones from `tests`: the collection then stops on the missing `hscaffold` module, as expected. Report it in your result.

Interface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/check/check.py
class RulePackCheck:
    def __init__(self, root: Path, source: Optional[PackSource] = None, languages: Optional[LanguageRuleFiles] = None, logger: Optional[Logger] = None) -> None
    def findings(self, config: HarnessConfig, report: RuleReport) -> List[RuleFinding]
        # [] when config.rules or config.rules.packs is None, reading nothing. Else, pack by pack:
        #   PACK_INVALID, subject "&lt;name>: &lt;reason>", file "harness.yaml", rule_id None, for a pack from Git with no pin of kind PackKind.RULE, another version or signature than its pin, a stored copy absent or whose hash is not the pin's, or a pin whose engine range does not hold the installed engine
        #   RULE_OFF_PRESENT, rule_id the rule, subject and file the path found, once per rule, for a rule turned off that still has an index entry, a page, a rule file or a registry key, or, for a language's rule, an enforcer file

MODULE src/hscaffold/module/rule/check/check.py (existing class RuleCheck(RulesFlow))
    __init__ gains, before logger: backlogs: Optional[RuleBacklogFile] = None, packs: Optional[RulePackCheck] = None
    async check(only): after enforcer.prove, report = await backlogs.review(config, report); when only is None the findings of packs.findings(config, report) are added; then show
    show prints, after the Proof lines and before the last line:
        "Backlog  &lt;rule>: &lt;n> files left  warning"    for each backlog of the report that is not empty and whose rule is a warning ("1 file left" for one)
        "Backlog  &lt;rule>: &lt;file>  FAIL"               for each BACKLOG_OPEN
        "Break  &lt;rule>: &lt;file>  FAIL"                 for each RULE_BROKEN
        "Off  &lt;rule>: &lt;subject>  FAIL"                for each RULE_OFF_PRESENT
        "Pack  &lt;subject>  FAIL"                       for each PACK_INVALID
    The verdict of a rule names each of these new kinds once. An enforcer of the rule file equal to one of the registry is listed once.
    A project with no backlog and no rules.packs gets today's output, and no file is written.

USED, hscaffold.module.rule.pack.backlog.backlog: class RuleBacklogFile(root, enforcer=None, text=None, packs=None, logger=None): path(settings, rule_id) -> Path, the file &lt;rules_dir>/backlogs/&lt;ID>.yaml with the keys rule and files; async review(config, report) -> RuleReport, which shrinks the backlogs, fills report.backlogs and adds RULE_BROKEN, BACKLOG_OPEN and ENFORCER_UNRUNNABLE findings
USED, hscaffold.module.rule.pack.language.language: class LanguageRuleFiles(root, packs=None, text=None, logger=None): paths(config, language, rule) -> List[Path], the enforcer files then the manifest
USED, hscaffold.model.module.rule.pack.pack.RulePack: name, version, source, signature, rules, off: List[RuleOff(rule, reason)], is_language
USED, RuleReport.backlogs: List[RuleBacklog(rule, files)] and backlog_of(rule_id); FindingKind.BACKLOG_OPEN, PACK_INVALID, RULE_BROKEN, RULE_OFF_PRESENT (hscaffold.model.module.rule.enums)
USED, existing: PackSource (hscaffold.extension.registry.source.source) with lock.read(root).find(kind, name) -> Optional[PackPin], store.folder(kind, name), store.holds(kind, name), store.hash_of(folder); EngineRange(text=...).contains(version) (hscaffold.model.extension.registry.source.range.range)

### <a id="k14"></a>K14: Tests of the commands hscaffold rule pack add, off, update and remove

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K27](#k27) |

**Files** (only this task may change them in its wave):

- `tests/command/rule/test_pack.py`

**Done when:** `uv run ruff check tests/command/rule/test_pack.py` passes, and `uv run pytest tests/command/rule/test_pack.py -n 2` fails only because the command group does not exist yet.

**Brief:**

Write, before the code, the tests of the command group `hscaffold rule pack`, on the interface pinned for this task, with Typer's `CliRunner` and the real application, as `tests/command/rule/test_rule.py` does. Use the class `RulePackProject` of `tests/module/rule/pack/project.py`, pinned below: its static methods `trust(tmp_path, monkeypatch)` and `fill(source, words)` give a signed local pack here too.

Specifications: UC-F7-09 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md). Rules: AGENT.md (the engine is a command line, Tests), TKT-4 (docs/harness/rules/tkt-4.md).

One class, `TestRulePackCommand`: the help of `rule` lists `pack` with `new`, `enforce` and `check`; the help of `rule pack` lists the four commands; `rule pack add <url> --yes` installs the pack and ends with 0, `rule check` then ends with 0; `rule pack add <url>` with nobody to answer prints the preview, writes nothing and ends with 1; `rule pack off <ID>` with no reason ends with 1 and changes no file; `rule pack off <ID> --reason "Generated code."` ends with 0 and the rule is gone; `rule pack update <name> --yes` with no newer version ends with 0; `rule pack remove <name> --yes` ends with 0; an unknown pack name does not end with 0. No `__init__.py`, no mock.

Support code, pinned here with this task's interface. Task K01 writes it in this same wave, so it is not in your worktree yet: write against this text, and never create, copy or stand in for this file.

MODULE tests/module/rule/pack/project.py
class RulePackProject:
    HARNESS: ClassVar[str]      # harness.yaml with project demo, languages [python], git github, project-management none, ai-tools claude-code at project scope, modules.rules true
    def __init__(self, root: Path, rules: str = "") -> None     # creates root and writes harness.yaml, `rules` being YAML text appended at the top level, such as 'rules:\n  start-severity: error\n'
    root: Path
    def write(self, relative: str, text: str) -> Path           # creates the parent folders, LF line ends
    def read(self, relative: str) -> str
    def exists(self, relative: str) -> bool
    def snapshot(self) -> Dict[str, bytes]                      # the bytes of every file, by project-relative POSIX path
    def console(self, answers: Sequence[str] = (), attended: bool = False) -> Tuple[TerminalConsole, io.StringIO]
        # plain output, NO_COLOR and COLUMNS=200; attended=False means nobody can answer a prompt, attended=True feeds the answers as lines of input
    @staticmethod
    def trust(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]
    @staticmethod
    def fill(source: LocalSource, words: Mapping[str, str], name: str = "team-rules", engine: str = ">=0.0.0", unproved: Sequence[str] = ()) -> LocalSource
        # writes a rule pack: one rule per key (a rule ID) whose pattern enforcer refuses the word given; the broken example of an ID in `unproved` does not hold the word, so that the rule does not prove itself. The caller tags the source.
        # the pack holds hscaffold-pack.yaml, index.md, pages/&lt;ID>.md, pages/&lt;ID>.yaml, examples/&lt;ID>/broken.txt and examples/&lt;ID>/clean.txt
EXISTING, tests/extension/registry/source/local_source.py: class LocalSource with with_manifest(kind, name, engine), with_file(path, text), tag(version, signing="trusted"|"none") and the property url.

Loading (TKT-4): the hand-off check accepts a collection error only when it names a missing `hscaffold` module, and refuses a missing `tests` one. So the test file imports `RulePackCommand` from `hscaffold.command.rule.pack` and uses its `NAME` in the test of the help. ruff sorts this import before the ones from `tests`: the collection then stops on the missing `hscaffold` module, as expected. Report it in your result.

Interface (the tests and the code meet on it): MODULE src/hscaffold/command/rule/pack.py
class RulePackCommand(LifecycleCommand):     # hscaffold.command.lifecycle.lifecycle
    NAME: ClassVar[str] = "pack"
    HELP: ClassVar[str]                        # help of the group, and one &lt;NAME>_HELP constant per command and per option
    def __init__(self, logger: Optional[Logger] = None) -> None
    def callback(self) -> Callable[..., None]  # the bound add method
    def register(self, app: typer.Typer) -> None    # adds the group pack, with no_args_is_help, and its four commands
    def add(self, ctx, source: argument SOURCE, version: Optional[str] = --version, yes: bool = --yes) -> None
    def off(self, ctx, rule: argument RULE, reason: Optional[str] = --reason) -> None
    def update(self, ctx, name: argument NAME, version: Optional[str] = --version, yes: bool = --yes) -> None
    def remove(self, ctx, name: argument NAME, yes: bool = --yes) -> None
    Each one calls the module and leaves with its code through self._leave(ctx, code). No branch, loop, try, with or comprehension.

MODULE src/hscaffold/command/rule/rule.py (existing class RuleCommand)
    register(app) also calls RulePackCommand().register(group), so that the commands are hscaffold rule pack add|off|update|remove. Nothing else changes.

USED, hscaffold.module.rule.pack.install.install: RulePackInstall(root) with async add(source, version=None, assume_yes=False) -> ExitCode and async update(name, version=None, assume_yes=False) -> ExitCode, run through asyncio.run
USED, hscaffold.module.rule.pack.removal.removal: RulePackRemoval(root) with off(rule, reason=None) -> ExitCode and remove(name, assume_yes=False) -> ExitCode
The project root is self._roots().project, as in RuleCommand.

### <a id="k15"></a>K15: The rule pack models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K16](#k16), [K17](#k17), [K20](#k20), [K29](#k29) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/rule/pack/__init__.py`
- `src/hscaffold/model/module/rule/pack/pack.py`
- `src/hscaffold/model/module/rule/pack/exception/__init__.py`
- `src/hscaffold/model/module/rule/pack/exception/rule_pack_exceptions.py`
- `src/hscaffold/model/module/rule/pack/off/__init__.py`
- `src/hscaffold/model/module/rule/pack/off/off.py`
- `src/hscaffold/model/module/rule/pack/off/exception/__init__.py`
- `src/hscaffold/model/module/rule/pack/off/exception/rule_off_exceptions.py`
- `src/hscaffold/model/module/rule/pack/backlog/__init__.py`
- `src/hscaffold/model/module/rule/pack/backlog/backlog.py`
- `src/hscaffold/model/module/rule/pack/backlog/exception/__init__.py`
- `src/hscaffold/model/module/rule/pack/backlog/exception/rule_backlog_exceptions.py`
- `src/hscaffold/model/module/rule/pack/rule/__init__.py`
- `src/hscaffold/model/module/rule/pack/rule/rule.py`
- `src/hscaffold/model/module/rule/pack/rule/exception/__init__.py`
- `src/hscaffold/model/module/rule/pack/rule/exception/rule_pack_rule_exceptions.py`

**Done when:** `uv run pytest tests/model/module/rule/pack -n 2`, `uv run ruff check src/hscaffold/model/module/rule/pack`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the four models of a rule pack, on the interface pinned for this task, so that the tests of `tests/model/module/rule/pack/` pass. Take `src/hscaffold/model/module/rule/registry/registry.py` and its exception package as the pattern.

Specifications: E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), repository layout (docs/specs/03-technical/repository-layout.md). Rules: AGENT.md (Pydantic models, Exceptions, File shape).

Models import only `hscaffold.model` and `hscaffold.core.exception`, never log, and have no `@classmethod`. `pack.py` must not import anything of `hscaffold.model.core.config`, because the configuration imports it. Every field has a `Field(description=...)` and a `mode="before"` validator with its own exception. Do not change the tests.

Interface (the tests and the code meet on it): Every model is a pydantic BaseModel with extra="forbid" and frozen=True. Every exception is built as (cause, action), and each base derives from SEInvalidModelException of hscaffold.core.exception.

MODULE src/hscaffold/model/module/rule/pack/off/off.py
class RuleOff(BaseModel):
    RULE_PATTERN: ClassVar[str] = r"^([A-Z][A-Z0-9]*-[1-9][0-9]*|[a-z0-9]+(-[a-z0-9]+)*)$"
    rule: str      # required, stripped: a rule ID or the kebab-case name of a language pack's rule; else SERuleOffInvalidRule
    reason: str    # required, stripped, never blank; else SERuleOffInvalidReason
PACKAGE hscaffold.model.module.rule.pack.off.exception (file rule_off_exceptions.py): SEInvalidRuleOffException, SERuleOffInvalidReason, SERuleOffInvalidRule

MODULE src/hscaffold/model/module/rule/pack/pack.py
class RulePack(BaseModel):
    REGISTRY: ClassVar[str] = "registry"
    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"
    name: str                          # required, kebab-case; SERulePackInvalidName
    version: str                       # required, non-blank string; SERulePackInvalidVersion
    source: str                        # required, one non-blank line: a Git address, a path or "registry"; SERulePackInvalidSource
    signature: Optional[str] = None    # non-blank string or None; SERulePackInvalidSignature
    rules: List[str] = []              # the IDs of the rules that are on, unique, each matching RuleOff.RULE_PATTERN, order kept; None gives []; SERulePackInvalidRules
    off: List[RuleOff] = []            # the rules turned off, each rule once; None gives []; mappings are accepted; SERulePackInvalidOff
    model validator: a rule in both rules and off raises SERulePackRuleOnAndOff
    @property is_language -> bool      # source == REGISTRY
    def reason_of(self, rule: str) -> Optional[str]
    def to_data(self) -> Dict[str, JsonValue]   # the mapping written in harness.yaml, keys in field order, without signature when it is None
PACKAGE hscaffold.model.module.rule.pack.exception (file rule_pack_exceptions.py): SEInvalidRulePackException, SERulePackInvalidName, SERulePackInvalidOff, SERulePackInvalidRules, SERulePackInvalidSignature, SERulePackInvalidSource, SERulePackInvalidVersion, SERulePackRuleOnAndOff

MODULE src/hscaffold/model/module/rule/pack/backlog/backlog.py
class RuleBacklog(BaseModel):
    rule: str                  # required, matches RuleEntry.ID_PATTERN; SERuleBacklogInvalidRule
    files: List[str] = []      # project-relative POSIX paths, backslashes turned into /, no absolute path, drive letter or '..'; sorted and unique; None gives []; SERuleBacklogInvalidFiles
    def shrunk(self, breaking: Sequence[str]) -> RuleBacklog       # keeps only the files that are also in breaking
    def new_breaks(self, breaking: Sequence[str]) -> List[str]     # the files of breaking that are not in files, sorted
PACKAGE hscaffold.model.module.rule.pack.backlog.exception (file rule_backlog_exceptions.py): SEInvalidRuleBacklogException, SERuleBacklogInvalidFiles, SERuleBacklogInvalidRule

MODULE src/hscaffold/model/module/rule/pack/rule/rule.py
class RulePackRule(BaseModel):     # one rule read from a pack
    entry: RuleEntry               # required, hscaffold.model.module.rule.entry.entry; SERulePackRuleInvalidEntry
    page: str                      # required, the Markdown of the page, kept as given, never blank; SERulePackRuleInvalidPage
    definition: RuleDefinition     # required, hscaffold.model.module.rule.definition.definition; SERulePackRuleInvalidDefinition
    model validator: entry.id and definition.id differ raises SERulePackRuleIdMismatch
    @property id -> str            # entry.id
PACKAGE hscaffold.model.module.rule.pack.rule.exception (file rule_pack_rule_exceptions.py): SEInvalidRulePackRuleException, SERulePackRuleIdMismatch, SERulePackRuleInvalidDefinition, SERulePackRuleInvalidEntry, SERulePackRuleInvalidPage

### <a id="k18"></a>K18: An index entry, a rule file and a registry rule that can be written and can leave

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K20](#k20), [K29](#k29), [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/index/index.py`
- `src/hscaffold/module/rule/index/page/page.py`
- `src/hscaffold/model/module/rule/registry/registry.py`

**Done when:** `uv run pytest tests/module/rule/index tests/model/module/rule/registry -n 2`, `uv run ruff check src/hscaffold/module/rule/index src/hscaffold/model/module/rule/registry`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Add one method to each of three existing classes, on the interface pinned for this task, so that the tests of `tests/module/rule/index/` and `tests/model/module/rule/registry/` pass. AGENT.md wants every operation on one entity in its one class, so no new class is written.

Specifications: UC-F7-09, alternative flows 1 and 4 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md). Rules: AGENT.md (File shape, Logging).

- `RuleIndexFile.without` takes the lines of the entry from `parse_entries` (`RuleEntry.line` is its first line, then its continuation lines), so that an index the reader refuses is refused here too.
- `RulePageFile.render_definition` dumps the model by alias, without the keys that are `None`, and writes it with `yaml.safe_dump(..., sort_keys=False, allow_unicode=True)`. Update the class note that says a rule file is only read here.
- `EnforcementRegistry.without_rule` returns a copy.

No rule text is logged, only paths, IDs and counts.

Interface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/index/index.py (existing class RuleIndexFile(RulesFlow), built as RuleIndexFile(root, console=None, pages=None, text=None, logger=None))
    def without(self, text: str, rule_id: str, source: str) -> str
        # the text of the index without the entry of rule_id and its continuation lines, every other line unchanged; the text itself when the entry is absent; SERuleIndexMalformedError when the index is malformed. It writes nothing.

MODULE src/hscaffold/module/rule/index/page/page.py (existing class RulePageFile, built as RulePageFile(text=None, logger=None))
    def render_definition(self, definition: RuleDefinition) -> str
        # the YAML of the rule file: keys in field order, kebab-case where the models use it, keys whose value is None left out, one final line end. read_definition reads it back to an equal definition. It writes nothing.

MODULE src/hscaffold/model/module/rule/registry/registry.py (existing class EnforcementRegistry: rules: Dict[str, List[Enforcer]])
    def without_rule(self, rule_id: str) -> EnforcementRegistry
        # a copy without the key rule_id, an equal copy when it is absent

### <a id="k19"></a>K19: The errors of the rule packs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K10](#k10) | [K20](#k20), [K21](#k21), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/pack/__init__.py`
- `src/hscaffold/module/rule/pack/exception/__init__.py`
- `src/hscaffold/module/rule/pack/exception/rule_pack_errors.py`

**Done when:** `uv run pytest tests/module/rule/pack/exception -n 2`, `uv run ruff check src/hscaffold/module/rule/pack`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Create the package `hscaffold.module.rule.pack` (an empty `__init__.py`) and its error family, on the interface pinned for this task, so that `tests/module/rule/pack/exception/` passes. Take `src/hscaffold/module/rule/exception/rule_errors.py` as the pattern, docstrings included.

Specifications: UC-F7-09, error flows (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), repository layout (docs/specs/03-technical/repository-layout.md). Rules: AGENT.md (Exceptions).

Interface (the tests and the code meet on it): PACKAGE hscaffold.module.rule.pack.exception (file src/hscaffold/module/rule/pack/exception/rule_pack_errors.py, re-exported by its __init__.py through a sorted __all__)
class SERulePackError(SERuleError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE      # SERuleError of hscaffold.module.rule.exception, built as (cause, action)
Then, sorted by name, each a direct subclass of SERulePackError with its own EXIT_CODE:
    SERulePackAlreadyAddedError      ExitCode.USAGE     # a pack or a language of that name is already in the project
    SERulePackBacklogUnreadableError ExitCode.FAILURE   # a backlog file cannot be read
    SERulePackContentInvalidError    ExitCode.FAILURE   # the pack's index, a page, a rule file or an example is absent or invalid
    SERulePackRuleAmbiguousError     ExitCode.USAGE     # several language packs have a rule of that name
    SERulePackRuleTakenError         ExitCode.FAILURE   # the project already has a rule with an ID of the pack
    SERulePackRuleUnknownError       ExitCode.USAGE     # no pack of the project has that rule
    SERulePackUnknownError           ExitCode.USAGE     # no pack of that name was added
    SERulePackUnprovedError          ExitCode.FAILURE   # a rule of the pack does not prove itself on its examples

### <a id="k16"></a>K16: The keys rules.packs, rules.dir and rules.start-severity

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K15](#k15) | [K21](#k21), [K23](#k23), [K28](#k28), [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/rule/config.py`
- `src/hscaffold/model/core/config/rule/exception/__init__.py`
- `src/hscaffold/model/core/config/rule/exception/rules_config_exceptions.py`

**Done when:** `uv run pytest tests/model/core/config -n 2`, `uv run pytest tests/core/config -n 2`, `uv run ruff check src/hscaffold/model/core/config/rule`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Add the three optional keys to `RulesConfig`, on the interface pinned for this task, so that `tests/model/core/config/rule/test_packs.py` passes and `tests/model/core/config/rule/test_config.py` keeps passing unchanged.

Specifications: I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Rules: AGENT.md (Pydantic models).

D47: a harness.yaml written today reads, dumps and is written back with the same keys. So each new key is `None` while it is unset, and a dump leaves it out then. A wrap `@model_serializer` that drops these three keys when they are `None`, under both their names (`start-severity` and `start_severity`), does it. The dump of the whole `HarnessConfig` must be unchanged too. Reuse `UNSAFE_PATH` for `dir`. Keep the class docstring's `Attributes:` complete. Check with a search that nothing else compares the keys of this section.

Interface (the tests and the code meet on it): MODULE src/hscaffold/model/core/config/rule/config.py (existing RulesConfig(HarnessSection), frozen, unknown keys refused, snake_case fields read and written under kebab-case keys)
    DIR_DEFAULT: ClassVar[str] = ".harness/rules"
    packs: Optional[List[RulePack]] = None              # key packs
    dir: Optional[str] = None                           # key dir
    start_severity: Optional[RuleSeverity] = None       # key start-severity, RuleSeverity of hscaffold.model.module.rule.enums
    validate_packs: None stays None; a list of RulePack or mappings gives RulePack objects; anything else, an invalid pack or two packs of one name raises SERulesConfigInvalidPacks
    validate_dir: None stays None; the same checks as index_path, raises SERulesConfigInvalidDir
    validate_start_severity: None stays None; 'warning' or 'error', else SERulesConfigInvalidStartSeverity
    A dump, by alias or by name, leaves out each of these three keys while it is None. Every other key is dumped as today.
    @property rules_dir -> str                          # dir, or DIR_DEFAULT
    @property starting_severity -> RuleSeverity         # start_severity, or RuleSeverity.WARNING
    def pack(self, name: str) -> Optional[RulePack]
    def off_rules(self, language: str) -> List[str]     # the rules turned off in the pack of that name whose is_language is True, else []
PACKAGE hscaffold.model.core.config.rule.exception gains SERulesConfigInvalidDir, SERulesConfigInvalidPacks and SERulesConfigInvalidStartSeverity, each a subclass of SEInvalidRulesConfigException built as (cause, action).

USED, MODULE hscaffold.model.module.rule.pack.pack
class RulePack(BaseModel): name: str; version: str; source: str ("registry" for a language pack); signature: Optional[str] = None; rules: List[str] = []; off: List[RuleOff] = []; property is_language -> bool; to_data() -> Dict[str, JsonValue]
USED, MODULE hscaffold.model.module.rule.pack.off.off
class RuleOff(BaseModel): rule: str; reason: str

### <a id="k17"></a>K17: The scope match, the new finding kinds and the backlogs of the report

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K15](#k15) | [K21](#k21), [K29](#k29) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/rule/scope/scope.py`
- `src/hscaffold/model/module/rule/enums.py`
- `src/hscaffold/model/module/rule/report/report.py`
- `src/hscaffold/model/module/rule/report/exception/__init__.py`
- `src/hscaffold/model/module/rule/report/exception/rule_report_exceptions.py`

**Done when:** `uv run pytest tests/model/module/rule -n 2`, `uv run ruff check src/hscaffold/model/module/rule`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Add `RuleScope.covers`, four members of `FindingKind` and the field `backlogs` of `RuleReport`, on the interface pinned for this task, so that the tests of `tests/model/module/rule/scope/`, `tests/model/module/rule/report/` and `tests/model/module/rule/test_enums.py` pass.

Specifications: E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md). Rules: AGENT.md (Pydantic models, Data and enums).

The package supports Python 3.11, so translate the globs to a regular expression by hand. Keep every docstring's `Attributes:` complete and the members of the enum sorted by name. Before adding the members, search for code that matches on every member of `FindingKind`.

Interface (the tests and the code meet on it): MODULE src/hscaffold/model/module/rule/scope/scope.py (existing class RuleScope: paths: List[str] globs, default ["**"]; languages: List[str])
    def covers(self, path: str) -> bool
        # True when one glob of paths matches the whole project-relative POSIX path. `**` is any number of segments, none included (`src/**` needs at least one segment after src); `*` and `?` never match a slash; [abc] is a character class; case-sensitive. Languages are not judged here. It works on Python 3.11, so it does not use PurePath.full_match.

MODULE src/hscaffold/model/module/rule/enums.py (existing FindingKind), four new members, the members staying sorted by name, none of them a question:
    BACKLOG_OPEN = "backlog-open"            # a file left in the backlog of a rule that is an error
    PACK_INVALID = "pack-invalid"            # a chosen rule pack whose pin, stored copy or engine range is not valid
    RULE_BROKEN = "rule-broken"              # a file outside the backlog breaks the rule
    RULE_OFF_PRESENT = "rule-off-present"    # a rule turned off still has its page, entry or enforcer

MODULE src/hscaffold/model/module/rule/report/report.py (existing class RuleReport, extra="forbid", frozen=True)
    backlogs: List[RuleBacklog] = []         # the backlog of each rule that has one, after the check
    validate_backlogs: None gives []; a list of RuleBacklog or valid mappings; anything else raises SERuleReportInvalidBacklogs
    def backlog_of(self, rule_id: str) -> Optional[RuleBacklog]
    passed is unchanged: True when findings is empty
PACKAGE hscaffold.model.module.rule.report.exception gains SERuleReportInvalidBacklogs(SEInvalidRuleReportException), built as (cause, action).

USED, MODULE hscaffold.model.module.rule.pack.backlog.backlog
class RuleBacklog(BaseModel): rule: str (a rule ID, required); files: List[str] = [] (project-relative POSIX paths, sorted and unique)

### <a id="k20"></a>K20: The reading, the relocation and the proof of a pack's rules

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K15](#k15), [K18](#k18), [K19](#k19) | [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/pack/content/__init__.py`
- `src/hscaffold/module/rule/pack/content/content.py`

**Done when:** `uv run pytest tests/module/rule/pack/content -n 2`, `uv run ruff check src/hscaffold/module/rule/pack/content`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write `RulePackContent`, on the interface pinned for this task, so that `tests/module/rule/pack/content/` passes.

Specifications: BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), UC-F7-09, steps 2 and 3 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md). Rules: AGENT.md (Logging, Messages).

- Read the index, the pages and the rule files with the existing `RuleIndexFile` and `RulePageFile`, and wrap what they raise in `SERulePackContentInvalidError`, the cause kept.
- The proof is the existing `RuleEnforcer.prove`, on a `RuleReport` built with the entries and the definitions: do not write a second proof. `RuleReport` wants a non-empty `registry_path`, and `prove` a `RulesConfig`, whose defaults are right here.
- In `located`, replace a path in a command line only as a whole word: no letter, digit, `_`, `.`, `/` or `-` touches it, but for one leading `./`.
- Nothing is written. No text of a rule or a file is logged.

Interface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/content/content.py
class RulePackContent:
    INDEX: ClassVar[str] = "index.md"
    PAGES: ClassVar[str] = "pages"
    MANIFEST: ClassVar[str] = "hscaffold-pack.yaml"
    def __init__(self, enforcer: Optional[RuleEnforcer] = None, pages: Optional[RulePageFile] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
    def payload(self, files: Sequence[str]) -> List[str]
        # the files of a pack (POSIX paths relative to its root) that a project receives: all but MANIFEST, INDEX and what is below PAGES, sorted
    def read(self, folder: Path, files: Sequence[str]) -> List[RulePackRule]
        # one rule per entry of index.md, in its order, with the text of pages/&lt;ID>.md and the definition of pages/&lt;ID>.yaml
        # raises SERulePackContentInvalidError, naming the rule or the file, when index.md is absent, malformed or empty, an entry is retired, a page is absent or lacks a part, a rule file is absent or invalid, or an example or an enforcer path is not in files
    def located(self, rule: RulePackRule, payload: Sequence[str], prefix: str, severity: Optional[RuleSeverity] = None) -> RulePackRule
        # a copy whose definition names each file of payload below prefix (a project-relative POSIX folder): examples.broken, examples.clean, the path of an enforcer, and each whole occurrence of such a path in the line of a command, with or without './' before it. severity replaces the severity when given. Entry and page are unchanged.
    async def unproved(self, root: Path, rules: Sequence[RulePackRule]) -> List[RuleFinding]
        # the findings of RuleEnforcer.prove for the located rules, run from root, and one ENFORCER_UNRUNNABLE finding for a rule with no provable enforcer. Empty when every rule proves itself.

PACKAGE hscaffold.module.rule.pack.exception: SERulePackContentInvalidError(SERulePackError), built as (cause, action)

USED, MODULE hscaffold.model.module.rule.pack.rule.rule
class RulePackRule(BaseModel): entry: RuleEntry; page: str; definition: RuleDefinition; property id -> str
USED, existing: RuleEnforcer (hscaffold.module.rule.enforcer.enforcer) with async prove(root, settings: RulesConfig, report: RuleReport) -> RuleReport; RulePageFile (hscaffold.module.rule.index.page.page); RuleIndexFile.parse_entries(text, source) (hscaffold.module.rule.index.index); RuleFinding(kind, rule_id, subject, file, line); RuleSeverity and FindingKind (hscaffold.model.module.rule.enums)

### <a id="k21"></a>K21: The backlog of a rule: listed, judged and only ever shrunk

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K16](#k16), [K17](#k17), [K19](#k19) | [K22](#k22), [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/pack/backlog/__init__.py`
- `src/hscaffold/module/rule/pack/backlog/backlog.py`

**Done when:** `uv run pytest tests/module/rule/pack/backlog -n 2`, `uv run ruff check src/hscaffold/module/rule/pack/backlog`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write `RuleBacklogFile`, on the interface pinned for this task, so that `tests/module/rule/pack/backlog/` passes.

Specifications: BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), UC-F7-09, step 4 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Rules: AGENT.md (Lifecycle, Logging, async methods after the sync ones).

- The backlog only shrinks: `review` writes `RuleBacklog.shrunk`, never a file added.
- Only an `AsyncRunnable` built by a factory may start a process: run Git through the existing `EnforcerCommandRunFactory` (`src/hscaffold/module/rule/enforcer/command/factory/factory.py`). Read how its run captures and decodes the output first; when Git is absent, fails, or its output cannot be trusted, walk the folders instead and log a `WARNING`.
- `review` lists the files of the project at most once per call, and not at all when no rule has a backlog, so that today's check costs nothing more.
- A file that is not UTF-8 is skipped for a `pattern` enforcer with a `DEBUG` line. Paths are POSIX on every system.
- No file text is logged.

Interface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/backlog/backlog.py
class RuleBacklogFile:
    FOLDER: ClassVar[str] = "backlogs"
    LEFT_OUT: ClassVar[Tuple[str, ...]] = (".git", ".hscaffold")
    def __init__(self, root: Path, enforcer: Optional[RuleEnforcer] = None, text: Optional[TextFile] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None
    def path(self, settings: RulesConfig, rule_id: str) -> Path          # &lt;root>/&lt;settings.rules_dir>/backlogs/&lt;rule_id>.yaml
    def read(self, settings: RulesConfig, rule_id: str) -> Optional[RuleBacklog]   # None when the file is absent; SERulePackBacklogUnreadableError when it is unreadable, invalid or holds another rule
    def render(self, backlog: RuleBacklog) -> str                        # YAML with the keys rule and files, one final line end
    def in_scope(self, config: HarnessConfig, scope: RuleScope, files: Sequence[str]) -> List[str]
        # the files scope.covers, kept when scope.languages is empty or the file has an extension of one of these languages among the language packs of the project (PackSet.packs(config), describe().id and .extensions)
    async def project_files(self, config: HarnessConfig) -> List[str]
        # project-relative POSIX paths of the regular files, sorted: `git ls-files --cached --others --exclude-standard -z` run from root through EnforcerCommandRunFactory, or a walk of the folders when Git cannot answer. LEFT_OUT, the folder rules_dir and the folder pages_dir are left out, and so are files that do not exist and symbolic links.
    async def breaking(self, definition: RuleDefinition, files: Sequence[str]) -> List[str]
        # the files for which one provable enforcer fails, sorted. A file that is not UTF-8 text is skipped for a pattern enforcer. Raises SERuleEnforcerRunError when a command cannot run.
    async def review(self, config: HarnessConfig, report: RuleReport) -> RuleReport
        # for each entry of the report that is not retired, has a definition and has a backlog file: judge the files in its scope, write the shrunk backlog when it changed, add it to report.backlogs, and add these findings, each with rule_id, subject and file set to the path:
        #   RULE_BROKEN for each file that breaks the rule outside the backlog, whatever the severity
        #   BACKLOG_OPEN for each file left in the backlog when the severity of the definition is ERROR
        #   ENFORCER_UNRUNNABLE, subject the enforcer's error type, when a command cannot run; the backlog is then left as it was
        # A report with no such rule comes back equal, and the files of the project are not listed.

PACKAGE hscaffold.module.rule.pack.exception: SERulePackBacklogUnreadableError(SERulePackError), built as (cause, action)

USED, MODULE hscaffold.model.core.config.rule.config: RulesConfig with rules_dir -> str, pages_dir: str; config.rules is Optional, RulesConfig() standing for None
USED, MODULE hscaffold.model.module.rule.pack.backlog.backlog: class RuleBacklog(BaseModel): rule: str; files: List[str]; shrunk(breaking) -> RuleBacklog; new_breaks(breaking) -> List[str]
USED, RuleScope.covers(path: str) -> bool (hscaffold.model.module.rule.scope.scope); RuleReport.backlogs: List[RuleBacklog] and backlog_of(rule_id) (hscaffold.model.module.rule.report.report); FindingKind.BACKLOG_OPEN, RULE_BROKEN, ENFORCER_UNRUNNABLE (hscaffold.model.module.rule.enums)
USED, existing: RuleEnforcer.judge(enforcer, root, relative) -> EnforcerOutcome(failed, files) (async, hscaffold.module.rule.enforcer.enforcer); PackSet (hscaffold.module.setup.generation.pack.set); EnforcerCommandRunFactory(arguments, cwd, environment).create() (hscaffold.module.rule.enforcer.command.factory.factory); SERuleEnforcerRunError (hscaffold.module.rule.exception)

### <a id="k23"></a>K23: A language pack's rule turned off, in the rendered rules and in the project's files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K09](#k09), [K16](#k16), [K19](#k19) | [K26](#k26), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/pack/language/__init__.py`
- `src/hscaffold/module/rule/pack/language/language.py`
- `src/hscaffold/module/rule/render/render.py`

**Done when:** `uv run pytest tests/module/rule/pack/language tests/module/rule/render -n 2`, `uv run ruff check src/hscaffold/module/rule/pack/language src/hscaffold/module/rule/render`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write `LanguageRuleFiles`, and make `RuleRender` leave out the rules of a language pack that `rules.packs` turns off, on the interface pinned for this task, so that `tests/module/rule/pack/language/` and `tests/module/rule/render/` pass.

Specifications: BR-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), UC-F7-09 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md). Rules: AGENT.md (Logging).

- The convention suite of a generated project finds its rules by listing the scanner files it holds (`src/hscaffold/conf/templates/pack/python/convention/catalog/catalog.py.tpl`), so deleting the scanner file of a rule turns that rule off and leaves the suite working. The broken fixture of the rule may stay.
- In `RuleRender._pack_lines`, `config.rules` may be `None`: the lines are then today's, byte for byte.
- Change no language pack and no template: those files belong to another ticket.
- Take the manifest's model as it is, with a copy whose `files` lack the removed paths, and save it with `ManifestFile`.

Interface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/language/language.py
class LanguageRuleFiles:
    SEPARATOR: ClassVar[str] = ":"
    def __init__(self, root: Path, packs: Optional[PackSet] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
    def find(self, config: HarnessConfig, rule: str) -> Optional[Tuple[str, str]]
        # (language pack ID, rule name) for a rule name or the key "&lt;pack>:&lt;rule>" of a language of the configuration; None when no language pack has it; SERulePackRuleAmbiguousError when several have it and no pack is named
    def paths(self, config: HarnessConfig, language: str, rule: str) -> List[Path]
        # the enforcer files PackRule.enforcers names, in each folder of PackSet.folders(config, pack), then the manifest of the project
    def remove(self, config: HarnessConfig, language: str, rule: str) -> List[str]
        # deletes the enforcer files that no other rule of the pack names and takes their entries out of the project's manifest; gives the project-relative POSIX paths deleted, sorted. An absent file or manifest is ignored.
PACKAGE hscaffold.module.rule.pack.exception: SERulePackRuleAmbiguousError(SERulePackError), built as (cause, action)

MODULE src/hscaffold/module/rule/render/render.py (existing class RuleRender)
    lines(config, project_root) leaves out each rule of a language pack that config.rules.off_rules(&lt;pack ID>) names. With no rules section, or no rules.packs, the lines are today's.

USED, MODULE hscaffold.model.core.config.rule.config: RulesConfig.packs: Optional[List[RulePack]]; off_rules(language: str) -> List[str], the rules turned off in the pack of that name whose source is "registry", else []
USED in harness.yaml: rules: {packs: [{name: python, version: '1.0.0', source: registry, off: [{rule: one-class-per-file, reason: Generated code.}]}]}
USED, existing: PackSet (hscaffold.module.setup.generation.pack.set) with packs(config), folders(config, pack); PackRule(name, statement, enforcers: List[str]) (hscaffold.model.extension.pack.rule.rule); ManifestFile (hscaffold.engine.managed.file.manifest.manifest) with location(scope_root) -> Path, read(scope_root) -> Optional[Manifest], save(manifest, path) -> bool

### <a id="k28"></a>K28: README of the configuration models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/README.md`
- `src/hscaffold/model/core/config/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` prints nothing.

**Brief:**

Update `src/hscaffold/model/core/config/README.md` for the three optional keys of the `rules` section: `rules.packs` (the packs a project chose and the rules turned off with their reason), `rules.dir` (where a pack's files and the backlogs are kept, `.harness/rules` by default) and `rules.start-severity` (`warning` by default, for a rule added to existing code). Say that a harness.yaml without them reads and is written as before. Read `src/hscaffold/model/core/config/rule/config.py` first, and write only what the code does.

Specifications: I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Rules: TKT-29 (docs/harness/rules/tkt-29.md), the `readme` skill, plain British English, no em dash. Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/core/config`.

### <a id="k29"></a>K29: README of the rule models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K15](#k15), [K17](#k17), [K18](#k18) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/rule/README.md`
- `src/hscaffold/model/module/rule/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/rule` prints nothing.

**Brief:**

Update `src/hscaffold/model/module/rule/README.md` for the models of `src/hscaffold/model/module/rule/pack/` (`RulePack`, `RuleOff`, `RuleBacklog`, `RulePackRule`), the method `RuleScope.covers`, the four new finding kinds (`backlog-open`, `pack-invalid`, `rule-broken`, `rule-off-present`), the backlogs of `RuleReport` and `EnforcementRegistry.without_rule`. Explain why a backlog only shrinks. Read the code first, and write only what it does.

Specifications: E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md). Rules: TKT-29 (docs/harness/rules/tkt-29.md), the `readme` skill, plain British English, no em dash. Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/rule`.

### <a id="k22"></a>K22: The files a rule pack writes in a project and takes away

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K08](#k08), [K16](#k16), [K18](#k18), [K21](#k21) | [K24](#k24), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/pack/file/__init__.py`
- `src/hscaffold/module/rule/pack/file/file.py`

**Done when:** `uv run pytest tests/module/rule/pack/file -n 2`, `uv run ruff check src/hscaffold/module/rule/pack/file`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write `RulePackFiles`, on the interface pinned for this task, so that `tests/module/rule/pack/file/` passes.

Specifications: UC-F7-09, step 5 and alternative flows 1 and 4 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md). Rules: AGENT.md (File shape, Logging).

- Use the one class of each entity: `RuleIndexFile`, `RulePageFile`, `EnforcementRegistryFile`, `RuleBacklogFile` and `HarnessConfigFile`. Read `write_keys` of `src/hscaffold/core/config/file.py` first, for what it validates and how it keeps the other keys.
- Files are written with `TextFile.replace`, which creates the missing folders, and the payload is copied as bytes. Refuse a payload path that is absolute or holds `..`, and never follow a symbolic link out of the pack.
- Remove a folder only when it is empty.
- No text of a rule, a page or a reason is logged, only paths, IDs and counts.

Interface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/file/file.py
class RulePackFiles:
    FOLDER: ClassVar[str] = "packs"
    def __init__(self, root: Path, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
    def folder(self, settings: RulesConfig, name: str) -> str
        # the project-relative POSIX folder of a pack's files: &lt;settings.rules_dir>/packs/&lt;name>
    def paths(self, settings: RulesConfig, name: str, rule_ids: Sequence[str]) -> List[Path]
        # every file a change of the pack may touch: harness.yaml, the index, the registry, the page, the rule file and the backlog of each rule, and the files now in the pack's folder
    def saved(self, paths: Sequence[Path]) -> Dict[Path, Optional[bytes]]        # the bytes of each path, None when it is absent
    def restore(self, settings: RulesConfig, name: str, saved: Mapping[Path, Optional[bytes]]) -> None
        # puts each path back, removes the ones that were absent, and removes the files of the pack's folder that saved does not hold, with the folders left empty
    def write(self, settings: RulesConfig, name: str, source: Path, payload: Sequence[str], rules: Sequence[RulePackRule], backlogs: Sequence[RuleBacklog]) -> None
        # copies payload (POSIX paths relative to source) below folder(name) and removes what was there and is no longer in payload; writes the page, the rule file and the index entry of each rule, replacing the ones that exist; puts in the registry the enforcers whose kind needs a path, replacing the rule's earlier ones; writes each backlog
    def remove(self, settings: RulesConfig, name: str, rule_ids: Sequence[str], whole: bool = False) -> None
        # removes the index entry, the page, the rule file, the backlog and the registry key of each rule, then the pack files only these rules named; whole=True removes the pack's folder too. An absent file is ignored.
    def record(self, packs: Sequence[RulePack]) -> bool
        # writes rules.packs in harness.yaml with HarnessConfigFile().write_keys, as RulePack.to_data() gives each pack, sorted by name; True when the file changed
    Errors of TextFile (SETextFileError) and of HarnessConfigFile pass through. The class does not roll back by itself: its caller does, with saved and restore.

USED, MODULE hscaffold.model.module.rule.pack.rule.rule: class RulePackRule(BaseModel): entry: RuleEntry; page: str; definition: RuleDefinition; property id -> str
USED, MODULE hscaffold.model.module.rule.pack.backlog.backlog: class RuleBacklog(BaseModel): rule: str; files: List[str]
USED, MODULE hscaffold.model.module.rule.pack.pack: class RulePack(BaseModel): name, version, source, signature: Optional[str], rules: List[str], off: List[RuleOff]; to_data() -> Dict[str, JsonValue]
USED, RulesConfig.rules_dir -> str, index_path, pages_dir, registry_path (hscaffold.model.core.config.rule.config)
USED, RuleIndexFile.without(text, rule_id, source) -> str, append(path, entry, link) -> bool, link(index_path, page_path) -> str (hscaffold.module.rule.index.index); RulePageFile.render_definition(definition) -> str, page_path, definition_path (hscaffold.module.rule.index.page.page); EnforcementRegistry.without_rule(rule_id) and with_enforcer(rule_id, enforcer); EnforcementRegistryFile.load(path) and save(path, registry) (hscaffold.module.rule.enforcer.registry.file); HarnessConfigFile (hscaffold.core.config.file)
The backlog of a rule is the file &lt;rules_dir>/backlogs/&lt;ID>.yaml, with the path and the text that RuleBacklogFile of hscaffold.module.rule.pack.backlog.backlog gives: path(settings, rule_id) -> Path and render(backlog) -> str.

### <a id="k26"></a>K26: The rule check with packs and backlogs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K01](#k01), [K13](#k13), [K21](#k21), [K23](#k23) | [K27](#k27), [K30](#k30) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/pack/check/__init__.py`
- `src/hscaffold/module/rule/pack/check/check.py`
- `src/hscaffold/module/rule/check/check.py`

**Done when:** `uv run pytest tests/module/rule/check tests/module/rule/pack/check -n 2`, `uv run pytest tests/command/rule/test_rule.py -n 2`, `uv run ruff check src/hscaffold/module/rule/check src/hscaffold/module/rule/pack/check`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write `RulePackCheck`, and make `RuleCheck` review the backlogs and the packs, on the interface pinned for this task, so that `tests/module/rule/pack/check/` and every test of `tests/module/rule/check/` pass, the existing ones unchanged.

Specifications: BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Rules: AGENT.md (Logging, async methods after the sync ones).

- A project with no backlog file and no `rules.packs` gets the report it gets today, word for word, and no file is written.
- The only file the check ever writes is a backlog, to shrink it. Update the class note that says it writes no file.
- `RulePackCheck` judges each pack on its own with the lock and the store of `PackSource`, so that one broken pack does not hide another. It does not call `PackSource.pinned`, which stops at the first bad pack of any kind.
- Colour is never the only signal: each line ends with a word.

Interface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/check/check.py
class RulePackCheck:
    def __init__(self, root: Path, source: Optional[PackSource] = None, languages: Optional[LanguageRuleFiles] = None, logger: Optional[Logger] = None) -> None
    def findings(self, config: HarnessConfig, report: RuleReport) -> List[RuleFinding]
        # [] when config.rules or config.rules.packs is None, reading nothing. Else, pack by pack:
        #   PACK_INVALID, subject "&lt;name>: &lt;reason>", file "harness.yaml", rule_id None, for a pack from Git with no pin of kind PackKind.RULE, another version or signature than its pin, a stored copy absent or whose hash is not the pin's, or a pin whose engine range does not hold the installed engine
        #   RULE_OFF_PRESENT, rule_id the rule, subject and file the path found, once per rule, for a rule turned off that still has an index entry, a page, a rule file or a registry key, or, for a language's rule, an enforcer file

MODULE src/hscaffold/module/rule/check/check.py (existing class RuleCheck(RulesFlow))
    __init__ gains, before logger: backlogs: Optional[RuleBacklogFile] = None, packs: Optional[RulePackCheck] = None
    async check(only): after enforcer.prove, report = await backlogs.review(config, report); when only is None the findings of packs.findings(config, report) are added; then show
    show prints, after the Proof lines and before the last line:
        "Backlog  &lt;rule>: &lt;n> files left  warning"    for each backlog of the report that is not empty and whose rule is a warning ("1 file left" for one)
        "Backlog  &lt;rule>: &lt;file>  FAIL"               for each BACKLOG_OPEN
        "Break  &lt;rule>: &lt;file>  FAIL"                 for each RULE_BROKEN
        "Off  &lt;rule>: &lt;subject>  FAIL"                for each RULE_OFF_PRESENT
        "Pack  &lt;subject>  FAIL"                       for each PACK_INVALID
    The verdict of a rule names each of these new kinds once. An enforcer of the rule file equal to one of the registry is listed once.
    A project with no backlog and no rules.packs gets today's output, and no file is written.

USED, hscaffold.module.rule.pack.backlog.backlog: class RuleBacklogFile(root, enforcer=None, text=None, packs=None, logger=None): path(settings, rule_id) -> Path, the file &lt;rules_dir>/backlogs/&lt;ID>.yaml with the keys rule and files; async review(config, report) -> RuleReport, which shrinks the backlogs, fills report.backlogs and adds RULE_BROKEN, BACKLOG_OPEN and ENFORCER_UNRUNNABLE findings
USED, hscaffold.module.rule.pack.language.language: class LanguageRuleFiles(root, packs=None, text=None, logger=None): paths(config, language, rule) -> List[Path], the enforcer files then the manifest
USED, hscaffold.model.module.rule.pack.pack.RulePack: name, version, source, signature, rules, off: List[RuleOff(rule, reason)], is_language
USED, RuleReport.backlogs: List[RuleBacklog(rule, files)] and backlog_of(rule_id); FindingKind.BACKLOG_OPEN, PACK_INVALID, RULE_BROKEN, RULE_OFF_PRESENT (hscaffold.model.module.rule.enums)
USED, existing: PackSource (hscaffold.extension.registry.source.source) with lock.read(root).find(kind, name) -> Optional[PackPin], store.folder(kind, name), store.holds(kind, name), store.hash_of(folder); EngineRange(text=...).contains(version) (hscaffold.model.extension.registry.source.range.range)

### <a id="k24"></a>K24: The addition and the update of a rule pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K01](#k01), [K11](#k11), [K20](#k20), [K22](#k22) | [K25](#k25), [K27](#k27) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/pack/install/__init__.py`
- `src/hscaffold/module/rule/pack/install/install.py`

**Done when:** `uv run pytest tests/module/rule/pack/install -n 2 -k "not check"`, `uv run ruff check src/hscaffold/module/rule/pack/install`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write `RulePackInstall`, on the interface pinned for this task, so that `tests/module/rule/pack/install/test_add.py`, `test_refusal.py` and `test_update.py` pass.

Specifications: UC-F7-09 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md), REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md). Rules: AGENT.md (Messages, Logging).

- Fetching, the signature, the engine range and the pin belong to `PackSource` (T3.27): use it, rebuild nothing. `install` removes the checkout itself; call `discard` on every other path, errors included.
- The checkout is `<root>/.hscaffold/pack-*`, inside the project, so its project-relative path is the prefix that `RulePackContent.located` needs to prove the rules and to compute the backlogs before anything is written. The rules written are located in `RulePackFiles.folder(settings, name)`.
- **No enforcer of an unsigned pack runs before the person has typed the pack's name**, and `--yes` does not replace that. Pass the name typed as `trusted_name`.
- **Nothing is written before the approval**: the preview is computed in memory. Save the files with `RulePackFiles.saved` before the first write, and restore them on any failure, `PackSource.install` included, which comes last.
- The approval follows `_approved` of `src/hscaffold/module/lifecycle/uninstall/uninstall.py`, with `match` on `ConfirmAnswer`.
- `add` and `update` share their steps through private methods. Never log the source: it may be private.
- No rule of the project changes its severity, and no language pack rule is touched.

Interface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/install/install.py
class RulePackInstall(RulesFlow):      # hscaffold.module.rule.flow.RulesFlow: harness() -> HarnessConfig, settings(config) -> RulesConfig, project_path(relative) -> Path
    ADD_COMMAND: ClassVar[str] = "rule pack add"
    UPDATE_COMMAND: ClassVar[str] = "rule pack update"
    YES_OPTION: ClassVar[str] = "--yes"
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, source: Optional[PackSource] = None, logger: Optional[Logger] = None) -> None
    async def add(self, source: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode
    async def update(self, name: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode
Order of add:
    1. harness() and settings(); PackSource.preview(PackKind.RULE, source, version), whose errors pass through
    2. SERulePackAlreadyAddedError when rules.packs or the languages already hold the pack's name
    3. an unsigned pack: console.read asks for its name; nobody to answer or another name gives a refused line and ExitCode.FAILURE, before any enforcer runs
    4. RulePackContent.read, then SERulePackRuleTakenError for an ID of the project's index or of a page
    5. RulePackContent.unproved on the rules located in the checkout: a finding gives SERulePackUnprovedError, whose cause names each rule
    6. the backlog of each rule on the project's files. A rule starts as ERROR when no file is in its scope, else at settings.starting_severity
    7. the preview, printed in every case: pack, version and signature, one line per rule with its ID, title, enforcer kinds, severity and number of backlog files, then the UTF-8 bytes added to the index
    8. assume_yes or ConfirmPrompt: NO gives SUCCESS with nothing written, UNATTENDED gives FAILURE with nothing written
    9. RulePackFiles.write with the rules located in the pack's folder, RulePackFiles.record, then PackSource.install. Any failure restores every file.
    The checkout is removed on every path. After success, a next step line names hscaffold upgrade, which renders the rules for each AI tool.
update does the same for a pack already added, from its recorded source: SERulePackUnknownError for a name that rules.packs does not hold or whose pack is a language's; the version already pinned gives SUCCESS and changes nothing; a rule turned off is not written and keeps its reason; a rule already there keeps its severity and its backlog; a new rule starts as in add; a rule the new version dropped leaves with its page, entry and enforcer.
The recorded pack is RulePack(name, version=pin.version, source=pin.source, signature=pin.signature, rules=&lt;the IDs written>, off=&lt;the rules turned off>).

USED, existing, hscaffold.extension.registry.source.source: class PackSource(root, engine_version=None, logger=None): async preview(kind, source, version=None) -> PackPreview (pin: PackPin with name, source, version, signature, hash, signed; files: List[str]; checkout: Path); install(preview, trusted_name=None) -> PackPin; discard(preview); lock.read(root) -> PackLock with find(kind, name). PackKind.RULE is in hscaffold.model.extension.registry.source.enums.
USED, hscaffold.module.rule.pack.content.content: class RulePackContent(enforcer=None, pages=None, text=None, logger=None): payload(files) -> List[str]; read(folder, files) -> List[RulePackRule]; located(rule, payload, prefix, severity=None) -> RulePackRule; async unproved(root, rules) -> List[RuleFinding]
USED, hscaffold.module.rule.pack.backlog.backlog: class RuleBacklogFile(root, enforcer=None, text=None, packs=None, logger=None): read(settings, rule_id) -> Optional[RuleBacklog]; in_scope(config, scope, files) -> List[str]; async project_files(config) -> List[str]; async breaking(definition, files) -> List[str]
USED, hscaffold.module.rule.pack.file.file: class RulePackFiles(root, text=None, logger=None): folder(settings, name) -> str; paths(settings, name, rule_ids) -> List[Path]; saved(paths) -> Dict[Path, Optional[bytes]]; restore(settings, name, saved) -> None; write(settings, name, source, payload, rules, backlogs) -> None; remove(settings, name, rule_ids, whole=False) -> None; record(packs) -> bool
USED, hscaffold.module.rule.pack.exception: SERulePackAlreadyAddedError, SERulePackRuleTakenError, SERulePackUnknownError, SERulePackUnprovedError

### <a id="k25"></a>K25: A rule turned off with its reason, and a pack removed

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K01](#k01), [K12](#k12), [K22](#k22), [K23](#k23), [K24](#k24) | [K27](#k27) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/pack/removal/__init__.py`
- `src/hscaffold/module/rule/pack/removal/removal.py`

**Done when:** `uv run pytest tests/module/rule/pack/removal -n 2`, `uv run ruff check src/hscaffold/module/rule/pack/removal`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write `RulePackRemoval`, on the interface pinned for this task, so that `tests/module/rule/pack/removal/` passes.

Specifications: UC-F7-09, alternative flows 1 and 4 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), BR-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md). Rules: AGENT.md (Messages, Logging).

- **Nothing is turned off before the reason is known**: ask first, then save the files with `RulePackFiles.saved` (the paths of `LanguageRuleFiles.paths` added for a language's rule), then write. Any failure restores every file.
- The page, the entry and the enforcer leave in one call, never one without the others.
- In `remove`, `PackSource.remove` comes last, since it handles the lock and the stored copy by itself.
- The reason is a person's text: never log it.
- The approval of `remove` follows `_approved` of `src/hscaffold/module/lifecycle/uninstall/uninstall.py`, with `match` on `ConfirmAnswer`.

Interface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/removal/removal.py
class RulePackRemoval(RulesFlow):      # hscaffold.module.rule.flow.RulesFlow: harness() -> HarnessConfig, settings(config) -> RulesConfig, project_path(relative) -> Path
    OFF_COMMAND: ClassVar[str] = "rule pack off"
    REMOVE_COMMAND: ClassVar[str] = "rule pack remove"
    YES_OPTION: ClassVar[str] = "--yes"
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, source: Optional[PackSource] = None, logger: Optional[Logger] = None) -> None
    def off(self, rule: str, reason: Optional[str] = None) -> ExitCode
    def remove(self, name: str, assume_yes: bool = False) -> ExitCode
off: finds rule among the rules of the packs of rules.packs, then among the language packs with LanguageRuleFiles.find; SERulePackRuleUnknownError when neither has it. A rule already off gives an information line and SUCCESS. A missing or blank reason is asked with console.read; a blank answer or None gives a refused line that names --reason, ExitCode.FAILURE and nothing changed. Then, for a pack from Git: RulePackFiles.remove and RulePackFiles.record with the rule moved from rules to off. For a language's rule: LanguageRuleFiles.remove and RulePackFiles.record with the pack RulePack(name=&lt;language ID>, version=&lt;PackageVersion().read()>, source="registry", off=[...]), created at the first rule turned off. Any failure restores every file, and the reason is never logged.
remove: SERulePackUnknownError when rules.packs does not hold the name or the pack is a language's. It prints the rules that leave, then asks with ConfirmPrompt unless assume_yes: NO gives SUCCESS, UNATTENDED gives FAILURE, both with nothing changed. Then RulePackFiles.remove(whole=True), RulePackFiles.record without the pack, and PackSource.remove(PackKind.RULE, name). Any failure restores every file.
Both print a next step line that names hscaffold upgrade, which renders the rules for each AI tool.

USED, hscaffold.module.rule.pack.file.file: class RulePackFiles(root, text=None, logger=None): folder(settings, name) -> str; paths(settings, name, rule_ids) -> List[Path]; saved(paths) -> Dict[Path, Optional[bytes]]; restore(settings, name, saved) -> None; remove(settings, name, rule_ids, whole=False) -> None; record(packs) -> bool
USED, hscaffold.module.rule.pack.language.language: class LanguageRuleFiles(root, packs=None, text=None, logger=None): find(config, rule) -> Optional[Tuple[str, str]]; paths(config, language, rule) -> List[Path]; remove(config, language, rule) -> List[str]
USED, hscaffold.module.rule.pack.install.install, by the tests only: RulePackInstall(root, console=None, source=None, logger=None) with async add(source, version=None, assume_yes=False) -> ExitCode
USED, hscaffold.model.module.rule.pack.pack.RulePack(name, version, source, signature=None, rules=[], off=[]) with reason_of(rule) -> Optional[str]; hscaffold.model.module.rule.pack.off.off.RuleOff(rule, reason)
USED, hscaffold.module.rule.pack.exception: SERulePackRuleUnknownError, SERulePackUnknownError
USED, existing: PackSource.remove(kind, name) (hscaffold.extension.registry.source.source); PackageVersion (hscaffold.core.terminal.version.version); ConfirmPrompt (hscaffold.core.terminal.prompt.confirm) and ConfirmAnswer (hscaffold.core.terminal.prompt.enums)

### <a id="k27"></a>K27: The commands hscaffold rule pack add, off, update and remove

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 8 | [K01](#k01), [K14](#k14), [K24](#k24), [K25](#k25), [K26](#k26) | [K30](#k30), [K31](#k31) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/rule/pack.py`
- `src/hscaffold/command/rule/rule.py`

**Done when:** `uv run pytest tests/command/rule -n 2`, `uv run pytest tests/module/rule -n 2`, `uv run ruff check src/hscaffold/command/rule`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write `RulePackCommand` and register it in the `rule` group, on the interface pinned for this task, so that `tests/command/rule/` passes, the existing tests unchanged. Take `src/hscaffold/command/rule/rule.py` as the pattern: the help constants, the `Annotated` options, `self._roots().project` and `self._leave(ctx, code)`.

Specifications: UC-F7-09 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md). Rules: AGENT.md (a command class holds no logic, Typer only in `src/hscaffold/command/`).

The names of the commands are the ones UC-F7-09 proposes. The debug line of each method names the pack or the rule, never the source nor the reason.

Interface (the tests and the code meet on it): MODULE src/hscaffold/command/rule/pack.py
class RulePackCommand(LifecycleCommand):     # hscaffold.command.lifecycle.lifecycle
    NAME: ClassVar[str] = "pack"
    HELP: ClassVar[str]                        # help of the group, and one &lt;NAME>_HELP constant per command and per option
    def __init__(self, logger: Optional[Logger] = None) -> None
    def callback(self) -> Callable[..., None]  # the bound add method
    def register(self, app: typer.Typer) -> None    # adds the group pack, with no_args_is_help, and its four commands
    def add(self, ctx, source: argument SOURCE, version: Optional[str] = --version, yes: bool = --yes) -> None
    def off(self, ctx, rule: argument RULE, reason: Optional[str] = --reason) -> None
    def update(self, ctx, name: argument NAME, version: Optional[str] = --version, yes: bool = --yes) -> None
    def remove(self, ctx, name: argument NAME, yes: bool = --yes) -> None
    Each one calls the module and leaves with its code through self._leave(ctx, code). No branch, loop, try, with or comprehension.

MODULE src/hscaffold/command/rule/rule.py (existing class RuleCommand)
    register(app) also calls RulePackCommand().register(group), so that the commands are hscaffold rule pack add|off|update|remove. Nothing else changes.

USED, hscaffold.module.rule.pack.install.install: RulePackInstall(root) with async add(source, version=None, assume_yes=False) -> ExitCode and async update(name, version=None, assume_yes=False) -> ExitCode, run through asyncio.run
USED, hscaffold.module.rule.pack.removal.removal: RulePackRemoval(root) with off(rule, reason=None) -> ExitCode and remove(name, assume_yes=False) -> ExitCode
The project root is self._roots().project, as in RuleCommand.

### <a id="k30"></a>K30: README of the rules module

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 9 | [K26](#k26), [K27](#k27) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/README.md`
- `src/hscaffold/module/rule/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule` prints nothing.

**Brief:**

Update `src/hscaffold/module/rule/README.md` for the rule packs. Read the code of `src/hscaffold/module/rule/pack/`, `src/hscaffold/module/rule/check/check.py` and `src/hscaffold/module/rule/render/render.py` first, and write only what it does.

Cover: the layout of a pack's repository (`hscaffold-pack.yaml`, `index.md`, `pages/<ID>.md`, `pages/<ID>.yaml`, the examples and the files the enforcers need) and where each part goes in a project; the order of `add` (fetch, trust, read, prove, backlogs, preview, approval, write, pin) with a Mermaid diagram; what `update`, `off` and `remove` do; how a backlog shrinks at each `rule check`, what a new break gives, and how a team turns the rule into an error by writing `severity: error` in its rule file; what `rule check` reports about a pack; that a project which chose nothing keeps every language rule.

Specifications: UC-F7-09 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), BR-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md). Rules: TKT-29 (docs/harness/rules/tkt-29.md), the `readme` skill, plain British English, no em dash. Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/rule`.

### <a id="k31"></a>K31: README of the commands

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 9 | [K27](#k27) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/README.md`
- `src/hscaffold/command/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.

**Brief:**

Update `src/hscaffold/command/README.md` for the group `hscaffold rule pack` and its four commands: `add <source> [--version] [--yes]`, `off <rule> [--reason]`, `update <name> [--version] [--yes]` and `remove <name> [--yes]`, with what each one asks, writes and returns as exit code. Read `src/hscaffold/command/rule/pack.py` and the two modules it calls first, and write only what they do.

Specifications: UC-F7-09 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md). Rules: TKT-29 (docs/harness/rules/tkt-29.md), the `readme` skill, plain British English, no em dash. Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command`.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Shared test project and local pack builder for the rule pack tests",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/pack/project.py",
      "tests/module/rule/pack/conftest.py"
    ],
    "brief": "Write the support code that the tests of the rule pack flows share. No test is written here.\n\nSpecifications: UC-F7-09 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md). Rules: AGENT.md (Tests), TKT-4 (docs/harness/rules/tkt-4.md).\n\n1. `tests/module/rule/pack/project.py`: the class `RulePackProject` of the interface. It builds a real project in a folder, and a real pack in a local Git repository with the existing `LocalSource` of `tests/extension/registry/source/local_source.py` (`with_manifest(kind, name, engine)`, `with_file(path, text)`, `tag(version, signing=\"trusted\"|\"none\")`, `.url`). Take the shape of harness.yaml, of the index and of a page from `tests/module/rule/check/test_run.py`.\n2. `tests/module/rule/pack/conftest.py`: the fixture `pack_source`, which returns `RulePackProject.trust(tmp_path, monkeypatch)`. `trust` does what the fixture of `tests/extension/registry/source/conftest.py` does (keys, allowed signers, `GIT_CONFIG_GLOBAL`, `GIT_CONFIG_NOSYSTEM`), so that tests outside this folder can call it too.\n\nOther test tasks of this wave are written against the interface of this task while you write it: keep its names and signatures exactly.\n\nThe pack layout is the one of this ticket: `hscaffold-pack.yaml`, `index.md` in the format of the project index, `pages/<ID>.md`, `pages/<ID>.yaml`, `examples/<ID>/broken.txt` and `examples/<ID>/clean.txt`. Each rule has one `pattern` enforcer that refuses a word. Use no mock and no `__init__.py`, one class per file, no module-level code, `encoding=\"utf-8\"` everywhere, and the code must run on Windows, macOS and Linux.\n\nInterface (the tests and the code meet on it): MODULE tests/module/rule/pack/project.py\nclass RulePackProject:\n    HARNESS: ClassVar[str]      # harness.yaml with project demo, languages [python], git github, project-management none, ai-tools claude-code at project scope, modules.rules true\n    def __init__(self, root: Path, rules: str = \"\") -> None     # creates root and writes harness.yaml, `rules` being YAML text appended at the top level, such as 'rules:\\n  start-severity: error\\n'\n    root: Path\n    def write(self, relative: str, text: str) -> Path           # creates the parent folders, LF line ends\n    def read(self, relative: str) -> str\n    def exists(self, relative: str) -> bool\n    def snapshot(self) -> Dict[str, bytes]                      # the bytes of every file, by project-relative POSIX path\n    def console(self, answers: Sequence[str] = (), attended: bool = False) -> Tuple[TerminalConsole, io.StringIO]\n        # plain output, NO_COLOR and COLUMNS=200; attended=False means nobody can answer a prompt, attended=True feeds the answers as lines of input\n    @staticmethod\n    def trust(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]\n    @staticmethod\n    def fill(source: LocalSource, words: Mapping[str, str], name: str = \"team-rules\", engine: str = \">=0.0.0\", unproved: Sequence[str] = ()) -> LocalSource\n        # writes a rule pack: one rule per key (a rule ID) whose pattern enforcer refuses the word given; the broken example of an ID in `unproved` does not hold the word, so that the rule does not prove itself. The caller tags the source. Use an engine range the installed engine satisfies.\n\nMODULE tests/module/rule/pack/conftest.py\n@pytest.fixture\ndef pack_source(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]",
    "done_when": "`uv run ruff check tests/module/rule/pack` passes, and `uv run python -c \"import tests.module.rule.pack.project\"` succeeds.",
    "interface": "MODULE tests/module/rule/pack/project.py\nclass RulePackProject:\n    HARNESS: ClassVar[str]      # harness.yaml with project demo, languages [python], git github, project-management none, ai-tools claude-code at project scope, modules.rules true\n    def __init__(self, root: Path, rules: str = \"\") -> None     # creates root and writes harness.yaml, `rules` being YAML text appended at the top level, such as 'rules:\\n  start-severity: error\\n'\n    root: Path\n    def write(self, relative: str, text: str) -> Path           # creates the parent folders, LF line ends\n    def read(self, relative: str) -> str\n    def exists(self, relative: str) -> bool\n    def snapshot(self) -> Dict[str, bytes]                      # the bytes of every file, by project-relative POSIX path\n    def console(self, answers: Sequence[str] = (), attended: bool = False) -> Tuple[TerminalConsole, io.StringIO]\n        # plain output, NO_COLOR and COLUMNS=200; attended=False means nobody can answer a prompt, attended=True feeds the answers as lines of input\n    @staticmethod\n    def trust(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]\n    @staticmethod\n    def fill(source: LocalSource, words: Mapping[str, str], name: str = \"team-rules\", engine: str = \">=0.0.0\", unproved: Sequence[str] = ()) -> LocalSource\n        # writes a rule pack: one rule per key (a rule ID) whose pattern enforcer refuses the word given; the broken example of an ID in `unproved` does not hold the word, so that the rule does not prove itself. The caller tags the source. Use an engine range the installed engine satisfies.\n\nMODULE tests/module/rule/pack/conftest.py\n@pytest.fixture\ndef pack_source(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the rule pack models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/rule/pack/test_pack.py",
      "tests/model/module/rule/pack/off/test_off.py",
      "tests/model/module/rule/pack/backlog/test_backlog.py",
      "tests/model/module/rule/pack/rule/test_rule.py"
    ],
    "brief": "Write, before the code, the tests of the four models of a rule pack, on the interface pinned for this task.\n\nSpecifications: E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md). Rules: AGENT.md (Tests, Pydantic models), TKT-4 (docs/harness/rules/tkt-4.md).\n\nEach file holds one class, `TestRulePack`, `TestRuleOff`, `TestRuleBacklog` and `TestRulePackRule`, with the six model tests of AGENT.md: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`. A required field has no default, so its test checks that a missing value and `None` are refused with the field's own exception.\n\nAlso cover:\n- `RuleOff`: a blank reason is refused, a rule ID (`PY-3`) and a language rule name (`one-class-per-file`) are both accepted, `py_3` is refused.\n- `RulePack`: a rule both on and off is refused, the same rule twice in `off` is refused, `to_data` leaves out an absent signature, `is_language` is true only for the source `registry`, `reason_of` gives the reason or `None`.\n- `RuleBacklog`: files are sorted and unique; with 14 files and 13 that still break the rule, `shrunk` gives 13; `shrunk` never adds a file; `new_breaks` gives only the files outside the backlog, so a fixed file that breaks again is a new break.\n- `RulePackRule`: an entry and a definition with two different IDs are refused.\n\nNo `__init__.py` in tests, one Test class per file, no mock.\n\nInterface (the tests and the code meet on it): Every model is a pydantic BaseModel with extra=\"forbid\" and frozen=True. Every exception is built as (cause, action), and each base derives from SEInvalidModelException of hscaffold.core.exception.\n\nMODULE src/hscaffold/model/module/rule/pack/off/off.py\nclass RuleOff(BaseModel):\n    RULE_PATTERN: ClassVar[str] = r\"^([A-Z][A-Z0-9]*-[1-9][0-9]*|[a-z0-9]+(-[a-z0-9]+)*)$\"\n    rule: str      # required, stripped: a rule ID or the kebab-case name of a language pack's rule; else SERuleOffInvalidRule\n    reason: str    # required, stripped, never blank; else SERuleOffInvalidReason\nPACKAGE hscaffold.model.module.rule.pack.off.exception (file rule_off_exceptions.py): SEInvalidRuleOffException, SERuleOffInvalidReason, SERuleOffInvalidRule\n\nMODULE src/hscaffold/model/module/rule/pack/pack.py\nclass RulePack(BaseModel):\n    REGISTRY: ClassVar[str] = \"registry\"\n    NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"\n    name: str                          # required, kebab-case; SERulePackInvalidName\n    version: str                       # required, non-blank string; SERulePackInvalidVersion\n    source: str                        # required, one non-blank line: a Git address, a path or \"registry\"; SERulePackInvalidSource\n    signature: Optional[str] = None    # non-blank string or None; SERulePackInvalidSignature\n    rules: List[str] = []              # the IDs of the rules that are on, unique, each matching RuleOff.RULE_PATTERN, order kept; None gives []; SERulePackInvalidRules\n    off: List[RuleOff] = []            # the rules turned off, each rule once; None gives []; mappings are accepted; SERulePackInvalidOff\n    model validator: a rule in both rules and off raises SERulePackRuleOnAndOff\n    @property is_language -> bool      # source == REGISTRY\n    def reason_of(self, rule: str) -> Optional[str]\n    def to_data(self) -> Dict[str, JsonValue]   # the mapping written in harness.yaml, keys in field order, without signature when it is None\nPACKAGE hscaffold.model.module.rule.pack.exception (file rule_pack_exceptions.py): SEInvalidRulePackException, SERulePackInvalidName, SERulePackInvalidOff, SERulePackInvalidRules, SERulePackInvalidSignature, SERulePackInvalidSource, SERulePackInvalidVersion, SERulePackRuleOnAndOff\n\nMODULE src/hscaffold/model/module/rule/pack/backlog/backlog.py\nclass RuleBacklog(BaseModel):\n    rule: str                  # required, matches RuleEntry.ID_PATTERN; SERuleBacklogInvalidRule\n    files: List[str] = []      # project-relative POSIX paths, backslashes turned into /, no absolute path, drive letter or '..'; sorted and unique; None gives []; SERuleBacklogInvalidFiles\n    def shrunk(self, breaking: Sequence[str]) -> RuleBacklog       # keeps only the files that are also in breaking\n    def new_breaks(self, breaking: Sequence[str]) -> List[str]     # the files of breaking that are not in files, sorted\nPACKAGE hscaffold.model.module.rule.pack.backlog.exception (file rule_backlog_exceptions.py): SEInvalidRuleBacklogException, SERuleBacklogInvalidFiles, SERuleBacklogInvalidRule\n\nMODULE src/hscaffold/model/module/rule/pack/rule/rule.py\nclass RulePackRule(BaseModel):     # one rule read from a pack\n    entry: RuleEntry               # required, hscaffold.model.module.rule.entry.entry; SERulePackRuleInvalidEntry\n    page: str                      # required, the Markdown of the page, kept as given, never blank; SERulePackRuleInvalidPage\n    definition: RuleDefinition     # required, hscaffold.model.module.rule.definition.definition; SERulePackRuleInvalidDefinition\n    model validator: entry.id and definition.id differ raises SERulePackRuleIdMismatch\n    @property id -> str            # entry.id\nPACKAGE hscaffold.model.module.rule.pack.rule.exception (file rule_pack_rule_exceptions.py): SEInvalidRulePackRuleException, SERulePackRuleIdMismatch, SERulePackRuleInvalidDefinition, SERulePackRuleInvalidEntry, SERulePackRuleInvalidPage",
    "done_when": "`uv run ruff check tests/model/module/rule/pack` passes, and `uv run pytest tests/model/module/rule/pack -n 2` fails only because the models do not exist yet.",
    "interface": "Every model is a pydantic BaseModel with extra=\"forbid\" and frozen=True. Every exception is built as (cause, action), and each base derives from SEInvalidModelException of hscaffold.core.exception.\n\nMODULE src/hscaffold/model/module/rule/pack/off/off.py\nclass RuleOff(BaseModel):\n    RULE_PATTERN: ClassVar[str] = r\"^([A-Z][A-Z0-9]*-[1-9][0-9]*|[a-z0-9]+(-[a-z0-9]+)*)$\"\n    rule: str      # required, stripped: a rule ID or the kebab-case name of a language pack's rule; else SERuleOffInvalidRule\n    reason: str    # required, stripped, never blank; else SERuleOffInvalidReason\nPACKAGE hscaffold.model.module.rule.pack.off.exception (file rule_off_exceptions.py): SEInvalidRuleOffException, SERuleOffInvalidReason, SERuleOffInvalidRule\n\nMODULE src/hscaffold/model/module/rule/pack/pack.py\nclass RulePack(BaseModel):\n    REGISTRY: ClassVar[str] = \"registry\"\n    NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"\n    name: str                          # required, kebab-case; SERulePackInvalidName\n    version: str                       # required, non-blank string; SERulePackInvalidVersion\n    source: str                        # required, one non-blank line: a Git address, a path or \"registry\"; SERulePackInvalidSource\n    signature: Optional[str] = None    # non-blank string or None; SERulePackInvalidSignature\n    rules: List[str] = []              # the IDs of the rules that are on, unique, each matching RuleOff.RULE_PATTERN, order kept; None gives []; SERulePackInvalidRules\n    off: List[RuleOff] = []            # the rules turned off, each rule once; None gives []; mappings are accepted; SERulePackInvalidOff\n    model validator: a rule in both rules and off raises SERulePackRuleOnAndOff\n    @property is_language -> bool      # source == REGISTRY\n    def reason_of(self, rule: str) -> Optional[str]\n    def to_data(self) -> Dict[str, JsonValue]   # the mapping written in harness.yaml, keys in field order, without signature when it is None\nPACKAGE hscaffold.model.module.rule.pack.exception (file rule_pack_exceptions.py): SEInvalidRulePackException, SERulePackInvalidName, SERulePackInvalidOff, SERulePackInvalidRules, SERulePackInvalidSignature, SERulePackInvalidSource, SERulePackInvalidVersion, SERulePackRuleOnAndOff\n\nMODULE src/hscaffold/model/module/rule/pack/backlog/backlog.py\nclass RuleBacklog(BaseModel):\n    rule: str                  # required, matches RuleEntry.ID_PATTERN; SERuleBacklogInvalidRule\n    files: List[str] = []      # project-relative POSIX paths, backslashes turned into /, no absolute path, drive letter or '..'; sorted and unique; None gives []; SERuleBacklogInvalidFiles\n    def shrunk(self, breaking: Sequence[str]) -> RuleBacklog       # keeps only the files that are also in breaking\n    def new_breaks(self, breaking: Sequence[str]) -> List[str]     # the files of breaking that are not in files, sorted\nPACKAGE hscaffold.model.module.rule.pack.backlog.exception (file rule_backlog_exceptions.py): SEInvalidRuleBacklogException, SERuleBacklogInvalidFiles, SERuleBacklogInvalidRule\n\nMODULE src/hscaffold/model/module/rule/pack/rule/rule.py\nclass RulePackRule(BaseModel):     # one rule read from a pack\n    entry: RuleEntry               # required, hscaffold.model.module.rule.entry.entry; SERulePackRuleInvalidEntry\n    page: str                      # required, the Markdown of the page, kept as given, never blank; SERulePackRuleInvalidPage\n    definition: RuleDefinition     # required, hscaffold.model.module.rule.definition.definition; SERulePackRuleInvalidDefinition\n    model validator: entry.id and definition.id differ raises SERulePackRuleIdMismatch\n    @property id -> str            # entry.id\nPACKAGE hscaffold.model.module.rule.pack.rule.exception (file rule_pack_rule_exceptions.py): SEInvalidRulePackRuleException, SERulePackRuleIdMismatch, SERulePackRuleInvalidDefinition, SERulePackRuleInvalidEntry, SERulePackRuleInvalidPage",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the keys rules.packs, rules.dir and rules.start-severity",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/rule/test_packs.py"
    ],
    "brief": "Write, before the code, the tests of the three optional keys that the `rules` section of harness.yaml gains, on the interface pinned for this task. Write them in a new file, class `TestPacks`: the existing `tests/model/core/config/rule/test_config.py` is not changed and must keep passing as it is, its round trip included, which asserts that the dump of a section without the new keys holds only today's keys.\n\nSpecifications: I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Rules: AGENT.md (Tests), TKT-4 (docs/harness/rules/tkt-4.md).\n\nCover: the three keys are absent by default, `None` gives the default, and the dump (by alias and by name) has none of them when they are unset; a full YAML with the three keys is read and round-trips; each bad value is refused with its own exception (an unsafe path for `dir`, an unknown severity, `packs` that is no list, an invalid pack, an `off` entry with no reason, the same pack name twice); `rules_dir` and `starting_severity` give the defaults; `pack` finds a pack by name or gives `None`; `off_rules` gives the names turned off for a language pack, and nothing for a Git pack of the same name or for an unknown one; a whole harness.yaml with `rules.packs` loads through `HarnessConfigFile` of `hscaffold.core.config.file` and `write_keys({\"rules.packs\": [...]}, path)` writes it and reads it back.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/model/core/config/rule/config.py (existing RulesConfig(HarnessSection), frozen, unknown keys refused, snake_case fields read and written under kebab-case keys)\n    DIR_DEFAULT: ClassVar[str] = \".harness/rules\"\n    packs: Optional[List[RulePack]] = None              # key packs\n    dir: Optional[str] = None                           # key dir\n    start_severity: Optional[RuleSeverity] = None       # key start-severity, RuleSeverity of hscaffold.model.module.rule.enums\n    validate_packs: None stays None; a list of RulePack or mappings gives RulePack objects; anything else, an invalid pack or two packs of one name raises SERulesConfigInvalidPacks\n    validate_dir: None stays None; the same checks as index_path, raises SERulesConfigInvalidDir\n    validate_start_severity: None stays None; 'warning' or 'error', else SERulesConfigInvalidStartSeverity\n    A dump, by alias or by name, leaves out each of these three keys while it is None. Every other key is dumped as today.\n    @property rules_dir -> str                          # dir, or DIR_DEFAULT\n    @property starting_severity -> RuleSeverity         # start_severity, or RuleSeverity.WARNING\n    def pack(self, name: str) -> Optional[RulePack]\n    def off_rules(self, language: str) -> List[str]     # the rules turned off in the pack of that name whose is_language is True, else []\nPACKAGE hscaffold.model.core.config.rule.exception gains SERulesConfigInvalidDir, SERulesConfigInvalidPacks and SERulesConfigInvalidStartSeverity, each a subclass of SEInvalidRulesConfigException built as (cause, action).\n\nUSED, MODULE hscaffold.model.module.rule.pack.pack\nclass RulePack(BaseModel): name: str; version: str; source: str (\"registry\" for a language pack); signature: Optional[str] = None; rules: List[str] = []; off: List[RuleOff] = []; property is_language -> bool; to_data() -> Dict[str, JsonValue]\nUSED, MODULE hscaffold.model.module.rule.pack.off.off\nclass RuleOff(BaseModel): rule: str; reason: str",
    "done_when": "`uv run ruff check tests/model/core/config/rule` passes, `uv run pytest tests/model/core/config/rule/test_config.py -n 2` passes, and `uv run pytest tests/model/core/config/rule/test_packs.py -n 2` fails only because the new keys do not exist yet.",
    "interface": "MODULE src/hscaffold/model/core/config/rule/config.py (existing RulesConfig(HarnessSection), frozen, unknown keys refused, snake_case fields read and written under kebab-case keys)\n    DIR_DEFAULT: ClassVar[str] = \".harness/rules\"\n    packs: Optional[List[RulePack]] = None              # key packs\n    dir: Optional[str] = None                           # key dir\n    start_severity: Optional[RuleSeverity] = None       # key start-severity, RuleSeverity of hscaffold.model.module.rule.enums\n    validate_packs: None stays None; a list of RulePack or mappings gives RulePack objects; anything else, an invalid pack or two packs of one name raises SERulesConfigInvalidPacks\n    validate_dir: None stays None; the same checks as index_path, raises SERulesConfigInvalidDir\n    validate_start_severity: None stays None; 'warning' or 'error', else SERulesConfigInvalidStartSeverity\n    A dump, by alias or by name, leaves out each of these three keys while it is None. Every other key is dumped as today.\n    @property rules_dir -> str                          # dir, or DIR_DEFAULT\n    @property starting_severity -> RuleSeverity         # start_severity, or RuleSeverity.WARNING\n    def pack(self, name: str) -> Optional[RulePack]\n    def off_rules(self, language: str) -> List[str]     # the rules turned off in the pack of that name whose is_language is True, else []\nPACKAGE hscaffold.model.core.config.rule.exception gains SERulesConfigInvalidDir, SERulesConfigInvalidPacks and SERulesConfigInvalidStartSeverity, each a subclass of SEInvalidRulesConfigException built as (cause, action).\n\nUSED, MODULE hscaffold.model.module.rule.pack.pack\nclass RulePack(BaseModel): name: str; version: str; source: str (\"registry\" for a language pack); signature: Optional[str] = None; rules: List[str] = []; off: List[RuleOff] = []; property is_language -> bool; to_data() -> Dict[str, JsonValue]\nUSED, MODULE hscaffold.model.module.rule.pack.off.off\nclass RuleOff(BaseModel): rule: str; reason: str",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the scope match, the new finding kinds and the backlogs of the report",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/rule/scope/test_covers.py",
      "tests/model/module/rule/test_enums.py",
      "tests/model/module/rule/report/test_backlogs.py"
    ],
    "brief": "Write, before the code, the tests of three small additions to the rule models, on the interface pinned for this task.\n\nSpecifications: E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md). Rules: AGENT.md (Tests), TKT-4 (docs/harness/rules/tkt-4.md).\n\n1. `tests/model/module/rule/scope/test_covers.py`, class `TestCovers`: `**` covers every path; `src/**/*.py` covers `src/a.py` and `src/a/b.py` but not `tests/a.py`; `*.py` covers `a.py` and not `src/a.py`; `src/**` covers everything below `src` and not `src` itself; `?` is one character and never a slash; a dot in a glob is a plain dot; a scope with two globs covers the paths of either; the match is case-sensitive.\n2. `tests/model/module/rule/test_enums.py` (existing): add the four new members to the expected values of `FindingKind`, and one to the words test. Keep every other test: only `EXAMPLES_MISSING` is a question.\n3. `tests/model/module/rule/report/test_backlogs.py`, class `TestBacklogs`: `backlogs` is empty by default and for `None`; objects and mappings are accepted; a text, a number and an invalid mapping are refused with their exception; the round trip keeps them; `backlog_of` finds one by rule ID or gives `None`; a report with a backlog and no finding passes.\n\nThe existing `tests/model/module/rule/report/test_report.py` and the existing scope tests are not changed. No `__init__.py`, one Test class per file.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/model/module/rule/scope/scope.py (existing class RuleScope: paths: List[str] globs, default [\"**\"]; languages: List[str])\n    def covers(self, path: str) -> bool\n        # True when one glob of paths matches the whole project-relative POSIX path. `**` is any number of segments, none included (`src/**` needs at least one segment after src); `*` and `?` never match a slash; [abc] is a character class; case-sensitive. Languages are not judged here. It works on Python 3.11, so it does not use PurePath.full_match.\n\nMODULE src/hscaffold/model/module/rule/enums.py (existing FindingKind), four new members, the members staying sorted by name, none of them a question:\n    BACKLOG_OPEN = \"backlog-open\"            # a file left in the backlog of a rule that is an error\n    PACK_INVALID = \"pack-invalid\"            # a chosen rule pack whose pin, stored copy or engine range is not valid\n    RULE_BROKEN = \"rule-broken\"              # a file outside the backlog breaks the rule\n    RULE_OFF_PRESENT = \"rule-off-present\"    # a rule turned off still has its page, entry or enforcer\n\nMODULE src/hscaffold/model/module/rule/report/report.py (existing class RuleReport, extra=\"forbid\", frozen=True)\n    backlogs: List[RuleBacklog] = []         # the backlog of each rule that has one, after the check\n    validate_backlogs: None gives []; a list of RuleBacklog or valid mappings; anything else raises SERuleReportInvalidBacklogs\n    def backlog_of(self, rule_id: str) -> Optional[RuleBacklog]\n    passed is unchanged: True when findings is empty\nPACKAGE hscaffold.model.module.rule.report.exception gains SERuleReportInvalidBacklogs(SEInvalidRuleReportException), built as (cause, action).\n\nUSED, MODULE hscaffold.model.module.rule.pack.backlog.backlog\nclass RuleBacklog(BaseModel): rule: str (a rule ID, required); files: List[str] = [] (project-relative POSIX paths, sorted and unique)",
    "done_when": "`uv run ruff check tests/model/module/rule` passes, and `uv run pytest tests/model/module/rule/scope tests/model/module/rule/report tests/model/module/rule/test_enums.py -n 2` fails only because the additions do not exist yet.",
    "interface": "MODULE src/hscaffold/model/module/rule/scope/scope.py (existing class RuleScope: paths: List[str] globs, default [\"**\"]; languages: List[str])\n    def covers(self, path: str) -> bool\n        # True when one glob of paths matches the whole project-relative POSIX path. `**` is any number of segments, none included (`src/**` needs at least one segment after src); `*` and `?` never match a slash; [abc] is a character class; case-sensitive. Languages are not judged here. It works on Python 3.11, so it does not use PurePath.full_match.\n\nMODULE src/hscaffold/model/module/rule/enums.py (existing FindingKind), four new members, the members staying sorted by name, none of them a question:\n    BACKLOG_OPEN = \"backlog-open\"            # a file left in the backlog of a rule that is an error\n    PACK_INVALID = \"pack-invalid\"            # a chosen rule pack whose pin, stored copy or engine range is not valid\n    RULE_BROKEN = \"rule-broken\"              # a file outside the backlog breaks the rule\n    RULE_OFF_PRESENT = \"rule-off-present\"    # a rule turned off still has its page, entry or enforcer\n\nMODULE src/hscaffold/model/module/rule/report/report.py (existing class RuleReport, extra=\"forbid\", frozen=True)\n    backlogs: List[RuleBacklog] = []         # the backlog of each rule that has one, after the check\n    validate_backlogs: None gives []; a list of RuleBacklog or valid mappings; anything else raises SERuleReportInvalidBacklogs\n    def backlog_of(self, rule_id: str) -> Optional[RuleBacklog]\n    passed is unchanged: True when findings is empty\nPACKAGE hscaffold.model.module.rule.report.exception gains SERuleReportInvalidBacklogs(SEInvalidRuleReportException), built as (cause, action).\n\nUSED, MODULE hscaffold.model.module.rule.pack.backlog.backlog\nclass RuleBacklog(BaseModel): rule: str (a rule ID, required); files: List[str] = [] (project-relative POSIX paths, sorted and unique)",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the removal of an index entry, a rule file and a registry rule",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/index/test_without.py",
      "tests/module/rule/index/page/test_render.py",
      "tests/model/module/rule/registry/test_without.py"
    ],
    "brief": "Write, before the code, the tests of what the rule index, the rule file and the registry gain so that a rule can be written from a pack and can leave, on the interface pinned for this task.\n\nSpecifications: UC-F7-09, alternative flows 1 and 4 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md). Rules: AGENT.md (Tests), TKT-4 (docs/harness/rules/tkt-4.md).\n\n1. `tests/module/rule/index/test_without.py`, class `TestWithout`: the entry leaves with its continuation lines; headings, prose and the other entries keep their bytes; `RULE-1` does not take `RULE-10` away; a text without the entry comes back unchanged; a malformed index is refused.\n2. `tests/module/rule/index/page/test_render.py`, class `TestRender`: a definition rendered, written and read with `read_definition` is equal to the first one, for a `pattern`, a `command` (with `output`, `file-pattern` and `file-key` in kebab-case) and a `test` enforcer with a path; keys with no value are left out; the text ends with one line end; rendering twice gives the same text.\n3. `tests/model/module/rule/registry/test_without.py`, class `TestWithoutRule`: the rule and its key leave, the other rules stay in order, an absent rule changes nothing, and the first registry is not changed.\n\nThe existing tests of these three classes are not changed. No `__init__.py`, one Test class per file.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/index/index.py (existing class RuleIndexFile(RulesFlow), built as RuleIndexFile(root, console=None, pages=None, text=None, logger=None))\n    def without(self, text: str, rule_id: str, source: str) -> str\n        # the text of the index without the entry of rule_id and its continuation lines, every other line unchanged; the text itself when the entry is absent; SERuleIndexMalformedError when the index is malformed. It writes nothing.\n\nMODULE src/hscaffold/module/rule/index/page/page.py (existing class RulePageFile, built as RulePageFile(text=None, logger=None))\n    def render_definition(self, definition: RuleDefinition) -> str\n        # the YAML of the rule file: keys in field order, kebab-case where the models use it, keys whose value is None left out, one final line end. read_definition reads it back to an equal definition. It writes nothing.\n\nMODULE src/hscaffold/model/module/rule/registry/registry.py (existing class EnforcementRegistry: rules: Dict[str, List[Enforcer]])\n    def without_rule(self, rule_id: str) -> EnforcementRegistry\n        # a copy without the key rule_id, an equal copy when it is absent",
    "done_when": "`uv run ruff check tests/module/rule/index tests/model/module/rule/registry` passes, and `uv run pytest tests/module/rule/index tests/model/module/rule/registry -n 2` fails only because the three methods do not exist yet.",
    "interface": "MODULE src/hscaffold/module/rule/index/index.py (existing class RuleIndexFile(RulesFlow), built as RuleIndexFile(root, console=None, pages=None, text=None, logger=None))\n    def without(self, text: str, rule_id: str, source: str) -> str\n        # the text of the index without the entry of rule_id and its continuation lines, every other line unchanged; the text itself when the entry is absent; SERuleIndexMalformedError when the index is malformed. It writes nothing.\n\nMODULE src/hscaffold/module/rule/index/page/page.py (existing class RulePageFile, built as RulePageFile(text=None, logger=None))\n    def render_definition(self, definition: RuleDefinition) -> str\n        # the YAML of the rule file: keys in field order, kebab-case where the models use it, keys whose value is None left out, one final line end. read_definition reads it back to an equal definition. It writes nothing.\n\nMODULE src/hscaffold/model/module/rule/registry/registry.py (existing class EnforcementRegistry: rules: Dict[str, List[Enforcer]])\n    def without_rule(self, rule_id: str) -> EnforcementRegistry\n        # a copy without the key rule_id, an equal copy when it is absent",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the reading, the relocation and the proof of a pack's rules",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/pack/content/helpers.py",
      "tests/module/rule/pack/content/test_read.py",
      "tests/module/rule/pack/content/test_located.py",
      "tests/module/rule/pack/content/test_unproved.py"
    ],
    "brief": "Write, before the code, the tests of `RulePackContent`, on the interface pinned for this task. Build the folder of a pack by hand in `tmp_path`: no Git is needed here. `helpers.py` holds the shared functions that write a pack folder.\n\nSpecifications: BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), UC-F7-09, steps 2 and 3 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md). Rules: AGENT.md (Tests), TKT-4 (docs/harness/rules/tkt-4.md).\n\n- `test_read.py`, `TestRead`: the rules come in the order of the index; `payload` leaves out the manifest, the index and the pages; each gap is refused with `SERulePackContentInvalidError` and names the rule or the file: no index, an empty index, a retired entry, a missing page, a page without its Why part, a missing or invalid rule file, an example or an enforcer path the pack does not hold.\n- `test_located.py`, `TestLocated`: the examples, the path of an enforcer and the pack file named in a command line get the prefix, with or without a leading `./`; a path that only contains the name of a pack file, the `{file}` placeholder and a pattern expression stay as they are; the severity is changed only when one is given; the first rule is not changed.\n- `test_unproved.py`, `TestUnproved`: rules that prove themselves give no finding; a rule whose broken example passes is named with `BROKEN_EXAMPLE_PASSES`; a rule whose clean example is flagged is named with `CLEAN_EXAMPLE_FLAGGED`; a rule with only a `review` enforcer is named with `ENFORCER_UNRUNNABLE`; a `command` enforcer runs (use `sys.executable`, written with forward slashes, and a script of the pack). Run a coroutine through `asyncio.run`.\n\nNo `__init__.py`, one Test class per file, no mock. The tests run on Windows, macOS and Linux.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/content/content.py\nclass RulePackContent:\n    INDEX: ClassVar[str] = \"index.md\"\n    PAGES: ClassVar[str] = \"pages\"\n    MANIFEST: ClassVar[str] = \"hscaffold-pack.yaml\"\n    def __init__(self, enforcer: Optional[RuleEnforcer] = None, pages: Optional[RulePageFile] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def payload(self, files: Sequence[str]) -> List[str]\n        # the files of a pack (POSIX paths relative to its root) that a project receives: all but MANIFEST, INDEX and what is below PAGES, sorted\n    def read(self, folder: Path, files: Sequence[str]) -> List[RulePackRule]\n        # one rule per entry of index.md, in its order, with the text of pages/<ID>.md and the definition of pages/<ID>.yaml\n        # raises SERulePackContentInvalidError, naming the rule or the file, when index.md is absent, malformed or empty, an entry is retired, a page is absent or lacks a part, a rule file is absent or invalid, or an example or an enforcer path is not in files\n    def located(self, rule: RulePackRule, payload: Sequence[str], prefix: str, severity: Optional[RuleSeverity] = None) -> RulePackRule\n        # a copy whose definition names each file of payload below prefix (a project-relative POSIX folder): examples.broken, examples.clean, the path of an enforcer, and each whole occurrence of such a path in the line of a command, with or without './' before it. severity replaces the severity when given. Entry and page are unchanged.\n    async def unproved(self, root: Path, rules: Sequence[RulePackRule]) -> List[RuleFinding]\n        # the findings of RuleEnforcer.prove for the located rules, run from root, and one ENFORCER_UNRUNNABLE finding for a rule with no provable enforcer. Empty when every rule proves itself.\n\nPACKAGE hscaffold.module.rule.pack.exception: SERulePackContentInvalidError(SERulePackError), built as (cause, action)\n\nUSED, MODULE hscaffold.model.module.rule.pack.rule.rule\nclass RulePackRule(BaseModel): entry: RuleEntry; page: str; definition: RuleDefinition; property id -> str\nUSED, existing: RuleEnforcer (hscaffold.module.rule.enforcer.enforcer) with async prove(root, settings: RulesConfig, report: RuleReport) -> RuleReport; RulePageFile (hscaffold.module.rule.index.page.page); RuleIndexFile.parse_entries(text, source) (hscaffold.module.rule.index.index); RuleFinding(kind, rule_id, subject, file, line); RuleSeverity and FindingKind (hscaffold.model.module.rule.enums)",
    "done_when": "`uv run ruff check tests/module/rule/pack/content` passes, and `uv run pytest tests/module/rule/pack/content -n 2` fails only because `hscaffold.module.rule.pack.content.content` and its models do not exist yet.",
    "interface": "MODULE src/hscaffold/module/rule/pack/content/content.py\nclass RulePackContent:\n    INDEX: ClassVar[str] = \"index.md\"\n    PAGES: ClassVar[str] = \"pages\"\n    MANIFEST: ClassVar[str] = \"hscaffold-pack.yaml\"\n    def __init__(self, enforcer: Optional[RuleEnforcer] = None, pages: Optional[RulePageFile] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def payload(self, files: Sequence[str]) -> List[str]\n        # the files of a pack (POSIX paths relative to its root) that a project receives: all but MANIFEST, INDEX and what is below PAGES, sorted\n    def read(self, folder: Path, files: Sequence[str]) -> List[RulePackRule]\n        # one rule per entry of index.md, in its order, with the text of pages/<ID>.md and the definition of pages/<ID>.yaml\n        # raises SERulePackContentInvalidError, naming the rule or the file, when index.md is absent, malformed or empty, an entry is retired, a page is absent or lacks a part, a rule file is absent or invalid, or an example or an enforcer path is not in files\n    def located(self, rule: RulePackRule, payload: Sequence[str], prefix: str, severity: Optional[RuleSeverity] = None) -> RulePackRule\n        # a copy whose definition names each file of payload below prefix (a project-relative POSIX folder): examples.broken, examples.clean, the path of an enforcer, and each whole occurrence of such a path in the line of a command, with or without './' before it. severity replaces the severity when given. Entry and page are unchanged.\n    async def unproved(self, root: Path, rules: Sequence[RulePackRule]) -> List[RuleFinding]\n        # the findings of RuleEnforcer.prove for the located rules, run from root, and one ENFORCER_UNRUNNABLE finding for a rule with no provable enforcer. Empty when every rule proves itself.\n\nPACKAGE hscaffold.module.rule.pack.exception: SERulePackContentInvalidError(SERulePackError), built as (cause, action)\n\nUSED, MODULE hscaffold.model.module.rule.pack.rule.rule\nclass RulePackRule(BaseModel): entry: RuleEntry; page: str; definition: RuleDefinition; property id -> str\nUSED, existing: RuleEnforcer (hscaffold.module.rule.enforcer.enforcer) with async prove(root, settings: RulesConfig, report: RuleReport) -> RuleReport; RulePageFile (hscaffold.module.rule.index.page.page); RuleIndexFile.parse_entries(text, source) (hscaffold.module.rule.index.index); RuleFinding(kind, rule_id, subject, file, line); RuleSeverity and FindingKind (hscaffold.model.module.rule.enums)",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the backlog of a rule",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/pack/backlog/helpers.py",
      "tests/module/rule/pack/backlog/test_file.py",
      "tests/module/rule/pack/backlog/test_breaking.py",
      "tests/module/rule/pack/backlog/test_review.py"
    ],
    "brief": "Write, before the code, the tests of `RuleBacklogFile`, on the interface pinned for this task. Build real projects in `tmp_path`, with a real `git init` where a case needs Git. `helpers.py` holds the shared functions: a HarnessConfig, a rule definition with a `pattern` enforcer, and a RuleReport with one entry and its definition.\n\nSpecifications: BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), UC-F7-09, step 4 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md). Rules: AGENT.md (Tests), TKT-4 (docs/harness/rules/tkt-4.md).\n\n- `test_file.py`, `TestFile`: the path of a backlog follows `rules.dir`; an absent file gives `None`; a backlog rendered and written is read back equal; invalid YAML, a wrong shape or another rule's ID is refused with `SERulePackBacklogUnreadableError`.\n- `test_breaking.py`, `TestBreaking`: `project_files` lists tracked and new files, leaves out the files Git ignores, and walks the folders when the project has no Git; the rules folder, the pages folder, `.git/` and `.hscaffold/` are always left out; `in_scope` follows the globs and the languages of a scope, and a language the project does not use covers nothing; `breaking` gives the sorted files that break the rule; a binary file is skipped for a `pattern` enforcer; a command that cannot start raises `SERuleEnforcerRunError`.\n- `test_review.py`, `TestReview`: 14 files break the rule and one is fixed: the backlog holds 13, on the disk and in the report, with no finding for a `warning` rule; the fixed file breaks again: `RULE_BROKEN`; a new file breaks: `RULE_BROKEN`; the same backlog with severity `error`: one `BACKLOG_OPEN` per file left; an empty backlog and no break: no finding; a rule with no backlog file is never run on the project's files and the report comes back equal; a retired rule is left alone; a command that cannot start gives `ENFORCER_UNRUNNABLE` and leaves the backlog as it was; a second review changes no byte.\n\nRun a coroutine through `asyncio.run`. No `__init__.py`, one Test class per file, no mock. The tests run on Windows, macOS and Linux.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/backlog/backlog.py\nclass RuleBacklogFile:\n    FOLDER: ClassVar[str] = \"backlogs\"\n    LEFT_OUT: ClassVar[Tuple[str, ...]] = (\".git\", \".hscaffold\")\n    def __init__(self, root: Path, enforcer: Optional[RuleEnforcer] = None, text: Optional[TextFile] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n    def path(self, settings: RulesConfig, rule_id: str) -> Path          # <root>/<settings.rules_dir>/backlogs/<rule_id>.yaml\n    def read(self, settings: RulesConfig, rule_id: str) -> Optional[RuleBacklog]   # None when the file is absent; SERulePackBacklogUnreadableError when it is unreadable, invalid or holds another rule\n    def render(self, backlog: RuleBacklog) -> str                        # YAML with the keys rule and files, one final line end\n    def in_scope(self, config: HarnessConfig, scope: RuleScope, files: Sequence[str]) -> List[str]\n        # the files scope.covers, kept when scope.languages is empty or the file has an extension of one of these languages among the language packs of the project (PackSet.packs(config), describe().id and .extensions)\n    async def project_files(self, config: HarnessConfig) -> List[str]\n        # project-relative POSIX paths of the regular files, sorted: `git ls-files --cached --others --exclude-standard -z` run from root through EnforcerCommandRunFactory, or a walk of the folders when Git cannot answer. LEFT_OUT, the folder rules_dir and the folder pages_dir are left out, and so are files that do not exist and symbolic links.\n    async def breaking(self, definition: RuleDefinition, files: Sequence[str]) -> List[str]\n        # the files for which one provable enforcer fails, sorted. A file that is not UTF-8 text is skipped for a pattern enforcer. Raises SERuleEnforcerRunError when a command cannot run.\n    async def review(self, config: HarnessConfig, report: RuleReport) -> RuleReport\n        # for each entry of the report that is not retired, has a definition and has a backlog file: judge the files in its scope, write the shrunk backlog when it changed, add it to report.backlogs, and add these findings, each with rule_id, subject and file set to the path:\n        #   RULE_BROKEN for each file that breaks the rule outside the backlog, whatever the severity\n        #   BACKLOG_OPEN for each file left in the backlog when the severity of the definition is ERROR\n        #   ENFORCER_UNRUNNABLE, subject the enforcer's error type, when a command cannot run; the backlog is then left as it was\n        # A report with no such rule comes back equal, and the files of the project are not listed.\n\nPACKAGE hscaffold.module.rule.pack.exception: SERulePackBacklogUnreadableError(SERulePackError), built as (cause, action)\n\nUSED, MODULE hscaffold.model.core.config.rule.config: RulesConfig with rules_dir -> str, pages_dir: str; config.rules is Optional, RulesConfig() standing for None\nUSED, MODULE hscaffold.model.module.rule.pack.backlog.backlog: class RuleBacklog(BaseModel): rule: str; files: List[str]; shrunk(breaking) -> RuleBacklog; new_breaks(breaking) -> List[str]\nUSED, RuleScope.covers(path: str) -> bool (hscaffold.model.module.rule.scope.scope); RuleReport.backlogs: List[RuleBacklog] and backlog_of(rule_id) (hscaffold.model.module.rule.report.report); FindingKind.BACKLOG_OPEN, RULE_BROKEN, ENFORCER_UNRUNNABLE (hscaffold.model.module.rule.enums)\nUSED, existing: RuleEnforcer.judge(enforcer, root, relative) -> EnforcerOutcome(failed, files) (async, hscaffold.module.rule.enforcer.enforcer); PackSet (hscaffold.module.setup.generation.pack.set); EnforcerCommandRunFactory(arguments, cwd, environment).create() (hscaffold.module.rule.enforcer.command.factory.factory); SERuleEnforcerRunError (hscaffold.module.rule.exception)",
    "done_when": "`uv run ruff check tests/module/rule/pack/backlog` passes, and `uv run pytest tests/module/rule/pack/backlog -n 2` fails only because `hscaffold.module.rule.pack.backlog.backlog` and what it uses do not exist yet.",
    "interface": "MODULE src/hscaffold/module/rule/pack/backlog/backlog.py\nclass RuleBacklogFile:\n    FOLDER: ClassVar[str] = \"backlogs\"\n    LEFT_OUT: ClassVar[Tuple[str, ...]] = (\".git\", \".hscaffold\")\n    def __init__(self, root: Path, enforcer: Optional[RuleEnforcer] = None, text: Optional[TextFile] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n    def path(self, settings: RulesConfig, rule_id: str) -> Path          # <root>/<settings.rules_dir>/backlogs/<rule_id>.yaml\n    def read(self, settings: RulesConfig, rule_id: str) -> Optional[RuleBacklog]   # None when the file is absent; SERulePackBacklogUnreadableError when it is unreadable, invalid or holds another rule\n    def render(self, backlog: RuleBacklog) -> str                        # YAML with the keys rule and files, one final line end\n    def in_scope(self, config: HarnessConfig, scope: RuleScope, files: Sequence[str]) -> List[str]\n        # the files scope.covers, kept when scope.languages is empty or the file has an extension of one of these languages among the language packs of the project (PackSet.packs(config), describe().id and .extensions)\n    async def project_files(self, config: HarnessConfig) -> List[str]\n        # project-relative POSIX paths of the regular files, sorted: `git ls-files --cached --others --exclude-standard -z` run from root through EnforcerCommandRunFactory, or a walk of the folders when Git cannot answer. LEFT_OUT, the folder rules_dir and the folder pages_dir are left out, and so are files that do not exist and symbolic links.\n    async def breaking(self, definition: RuleDefinition, files: Sequence[str]) -> List[str]\n        # the files for which one provable enforcer fails, sorted. A file that is not UTF-8 text is skipped for a pattern enforcer. Raises SERuleEnforcerRunError when a command cannot run.\n    async def review(self, config: HarnessConfig, report: RuleReport) -> RuleReport\n        # for each entry of the report that is not retired, has a definition and has a backlog file: judge the files in its scope, write the shrunk backlog when it changed, add it to report.backlogs, and add these findings, each with rule_id, subject and file set to the path:\n        #   RULE_BROKEN for each file that breaks the rule outside the backlog, whatever the severity\n        #   BACKLOG_OPEN for each file left in the backlog when the severity of the definition is ERROR\n        #   ENFORCER_UNRUNNABLE, subject the enforcer's error type, when a command cannot run; the backlog is then left as it was\n        # A report with no such rule comes back equal, and the files of the project are not listed.\n\nPACKAGE hscaffold.module.rule.pack.exception: SERulePackBacklogUnreadableError(SERulePackError), built as (cause, action)\n\nUSED, MODULE hscaffold.model.core.config.rule.config: RulesConfig with rules_dir -> str, pages_dir: str; config.rules is Optional, RulesConfig() standing for None\nUSED, MODULE hscaffold.model.module.rule.pack.backlog.backlog: class RuleBacklog(BaseModel): rule: str; files: List[str]; shrunk(breaking) -> RuleBacklog; new_breaks(breaking) -> List[str]\nUSED, RuleScope.covers(path: str) -> bool (hscaffold.model.module.rule.scope.scope); RuleReport.backlogs: List[RuleBacklog] and backlog_of(rule_id) (hscaffold.model.module.rule.report.report); FindingKind.BACKLOG_OPEN, RULE_BROKEN, ENFORCER_UNRUNNABLE (hscaffold.model.module.rule.enums)\nUSED, existing: RuleEnforcer.judge(enforcer, root, relative) -> EnforcerOutcome(failed, files) (async, hscaffold.module.rule.enforcer.enforcer); PackSet (hscaffold.module.setup.generation.pack.set); EnforcerCommandRunFactory(arguments, cwd, environment).create() (hscaffold.module.rule.enforcer.command.factory.factory); SERuleEnforcerRunError (hscaffold.module.rule.exception)",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the files a rule pack writes in a project and takes away",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/pack/file/helpers.py",
      "tests/module/rule/pack/file/test_write.py",
      "tests/module/rule/pack/file/test_remove.py",
      "tests/module/rule/pack/file/test_restore.py"
    ],
    "brief": "Write, before the code, the tests of `RulePackFiles`, on the interface pinned for this task. `helpers.py` builds a project, the folder of a pack and its located rules in `tmp_path`: no Git is needed here.\n\nSpecifications: UC-F7-09, step 5 and alternative flows 1 and 4 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md). Rules: AGENT.md (Tests), TKT-4 (docs/harness/rules/tkt-4.md).\n\n- `test_write.py`, `TestWrite`: each rule has its index entry, its page with the pack's bytes, its rule file and its backlog; an enforcer that names a path is in the registry too, and a `pattern` or a `command` one is only in the rule file; the pack's other files are copied below the pack's folder; a project with no index gets one; the project's own rules are unchanged; writing again with new texts replaces the entry once and takes away a file the pack no longer has; the paths follow `rules.dir`, `rules.index-path` and `rules.pages-dir`.\n- `test_remove.py`, `TestRemove`: the entry, the page, the rule file, the backlog and the registry key of a rule all leave together; an example another rule still names stays; removing every rule of a pack and its folder leaves the project's own rules as they were; a file already absent is no error.\n- `test_restore.py`, `TestRestore`: after `saved`, a write and `restore`, the snapshot of the project is the one before, files created in between included; `record` writes `rules.packs` in harness.yaml, keeps the other keys, and gives `False` when nothing changes.\n\nNo `__init__.py`, one Test class per file, no mock.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/file/file.py\nclass RulePackFiles:\n    FOLDER: ClassVar[str] = \"packs\"\n    def __init__(self, root: Path, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def folder(self, settings: RulesConfig, name: str) -> str\n        # the project-relative POSIX folder of a pack's files: <settings.rules_dir>/packs/<name>\n    def paths(self, settings: RulesConfig, name: str, rule_ids: Sequence[str]) -> List[Path]\n        # every file a change of the pack may touch: harness.yaml, the index, the registry, the page, the rule file and the backlog of each rule, and the files now in the pack's folder\n    def saved(self, paths: Sequence[Path]) -> Dict[Path, Optional[bytes]]        # the bytes of each path, None when it is absent\n    def restore(self, settings: RulesConfig, name: str, saved: Mapping[Path, Optional[bytes]]) -> None\n        # puts each path back, removes the ones that were absent, and removes the files of the pack's folder that saved does not hold, with the folders left empty\n    def write(self, settings: RulesConfig, name: str, source: Path, payload: Sequence[str], rules: Sequence[RulePackRule], backlogs: Sequence[RuleBacklog]) -> None\n        # copies payload (POSIX paths relative to source) below folder(name) and removes what was there and is no longer in payload; writes the page, the rule file and the index entry of each rule, replacing the ones that exist; puts in the registry the enforcers whose kind needs a path, replacing the rule's earlier ones; writes each backlog\n    def remove(self, settings: RulesConfig, name: str, rule_ids: Sequence[str], whole: bool = False) -> None\n        # removes the index entry, the page, the rule file, the backlog and the registry key of each rule, then the pack files only these rules named; whole=True removes the pack's folder too. An absent file is ignored.\n    def record(self, packs: Sequence[RulePack]) -> bool\n        # writes rules.packs in harness.yaml with HarnessConfigFile().write_keys, as RulePack.to_data() gives each pack, sorted by name; True when the file changed\n    Errors of TextFile (SETextFileError) and of HarnessConfigFile pass through. The class does not roll back by itself: its caller does, with saved and restore.\n\nUSED, MODULE hscaffold.model.module.rule.pack.rule.rule: class RulePackRule(BaseModel): entry: RuleEntry; page: str; definition: RuleDefinition; property id -> str\nUSED, MODULE hscaffold.model.module.rule.pack.backlog.backlog: class RuleBacklog(BaseModel): rule: str; files: List[str]\nUSED, MODULE hscaffold.model.module.rule.pack.pack: class RulePack(BaseModel): name, version, source, signature: Optional[str], rules: List[str], off: List[RuleOff]; to_data() -> Dict[str, JsonValue]\nUSED, RulesConfig.rules_dir -> str, index_path, pages_dir, registry_path (hscaffold.model.core.config.rule.config)\nUSED, RuleIndexFile.without(text, rule_id, source) -> str, append(path, entry, link) -> bool, link(index_path, page_path) -> str (hscaffold.module.rule.index.index); RulePageFile.render_definition(definition) -> str, page_path, definition_path (hscaffold.module.rule.index.page.page); EnforcementRegistry.without_rule(rule_id) and with_enforcer(rule_id, enforcer); EnforcementRegistryFile.load(path) and save(path, registry) (hscaffold.module.rule.enforcer.registry.file); HarnessConfigFile (hscaffold.core.config.file)\nThe backlog of a rule is the file <rules_dir>/backlogs/<ID>.yaml, with the path and the text that RuleBacklogFile of hscaffold.module.rule.pack.backlog.backlog gives: path(settings, rule_id) -> Path and render(backlog) -> str.",
    "done_when": "`uv run ruff check tests/module/rule/pack/file` passes, and `uv run pytest tests/module/rule/pack/file -n 2` fails only because `hscaffold.module.rule.pack.file.file` and what it uses do not exist yet.",
    "interface": "MODULE src/hscaffold/module/rule/pack/file/file.py\nclass RulePackFiles:\n    FOLDER: ClassVar[str] = \"packs\"\n    def __init__(self, root: Path, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def folder(self, settings: RulesConfig, name: str) -> str\n        # the project-relative POSIX folder of a pack's files: <settings.rules_dir>/packs/<name>\n    def paths(self, settings: RulesConfig, name: str, rule_ids: Sequence[str]) -> List[Path]\n        # every file a change of the pack may touch: harness.yaml, the index, the registry, the page, the rule file and the backlog of each rule, and the files now in the pack's folder\n    def saved(self, paths: Sequence[Path]) -> Dict[Path, Optional[bytes]]        # the bytes of each path, None when it is absent\n    def restore(self, settings: RulesConfig, name: str, saved: Mapping[Path, Optional[bytes]]) -> None\n        # puts each path back, removes the ones that were absent, and removes the files of the pack's folder that saved does not hold, with the folders left empty\n    def write(self, settings: RulesConfig, name: str, source: Path, payload: Sequence[str], rules: Sequence[RulePackRule], backlogs: Sequence[RuleBacklog]) -> None\n        # copies payload (POSIX paths relative to source) below folder(name) and removes what was there and is no longer in payload; writes the page, the rule file and the index entry of each rule, replacing the ones that exist; puts in the registry the enforcers whose kind needs a path, replacing the rule's earlier ones; writes each backlog\n    def remove(self, settings: RulesConfig, name: str, rule_ids: Sequence[str], whole: bool = False) -> None\n        # removes the index entry, the page, the rule file, the backlog and the registry key of each rule, then the pack files only these rules named; whole=True removes the pack's folder too. An absent file is ignored.\n    def record(self, packs: Sequence[RulePack]) -> bool\n        # writes rules.packs in harness.yaml with HarnessConfigFile().write_keys, as RulePack.to_data() gives each pack, sorted by name; True when the file changed\n    Errors of TextFile (SETextFileError) and of HarnessConfigFile pass through. The class does not roll back by itself: its caller does, with saved and restore.\n\nUSED, MODULE hscaffold.model.module.rule.pack.rule.rule: class RulePackRule(BaseModel): entry: RuleEntry; page: str; definition: RuleDefinition; property id -> str\nUSED, MODULE hscaffold.model.module.rule.pack.backlog.backlog: class RuleBacklog(BaseModel): rule: str; files: List[str]\nUSED, MODULE hscaffold.model.module.rule.pack.pack: class RulePack(BaseModel): name, version, source, signature: Optional[str], rules: List[str], off: List[RuleOff]; to_data() -> Dict[str, JsonValue]\nUSED, RulesConfig.rules_dir -> str, index_path, pages_dir, registry_path (hscaffold.model.core.config.rule.config)\nUSED, RuleIndexFile.without(text, rule_id, source) -> str, append(path, entry, link) -> bool, link(index_path, page_path) -> str (hscaffold.module.rule.index.index); RulePageFile.render_definition(definition) -> str, page_path, definition_path (hscaffold.module.rule.index.page.page); EnforcementRegistry.without_rule(rule_id) and with_enforcer(rule_id, enforcer); EnforcementRegistryFile.load(path) and save(path, registry) (hscaffold.module.rule.enforcer.registry.file); HarnessConfigFile (hscaffold.core.config.file)\nThe backlog of a rule is the file <rules_dir>/backlogs/<ID>.yaml, with the path and the text that RuleBacklogFile of hscaffold.module.rule.pack.backlog.backlog gives: path(settings, rule_id) -> Path and render(backlog) -> str.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests of a language pack's rule turned off, and of the default that keeps them all",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/pack/language/test_language.py",
      "tests/module/rule/render/test_off.py",
      "tests/module/rule/render/off/test_off.py"
    ],
    "brief": "Write, before the code, the tests of the rules of the language packs: all on by default, one of them off only when `rules.packs` says so. Use the interface pinned for this task.\n\nSpecifications: BR-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), UC-F7-09 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md). Rules: AGENT.md (Tests), TKT-4 (docs/harness/rules/tkt-4.md).\n\n1. `tests/module/rule/render/test_off.py`, class `TestOff`, with the real Python pack: without `rules.packs`, `RuleRender.lines` gives one line per rule of the pack, in the pack's order and with its statement (acceptance criteria 1 and 8); with one rule off, only its line leaves; a Git pack entry named `python` takes nothing away.\n2. `tests/module/rule/pack/language/test_language.py`, class `TestLanguageRuleFiles`: `find` finds a rule by its name and by `python:<name>`, and gives `None` for an unknown one; the same name in two language packs (use two stand-in packs in a small Registry, or the real ones if they share a name) is refused and the message names the two keys to choose from; `paths` gives the enforcer files in the folder of the language, at the root for one language and below `python/` for two, then the manifest; `remove` deletes the enforcer file, takes its entry out of the manifest and leaves every other file and entry as it was; a project that never ran `init` (no file, no manifest) is no error.\n\nFor the project, write the files a rule names by hand, and a manifest with `ManifestFile` of `src/hscaffold/engine/managed/file/manifest/manifest.py`. No `__init__.py`, one Test class per file, no mock.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/language/language.py\nclass LanguageRuleFiles:\n    SEPARATOR: ClassVar[str] = \":\"\n    def __init__(self, root: Path, packs: Optional[PackSet] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def find(self, config: HarnessConfig, rule: str) -> Optional[Tuple[str, str]]\n        # (language pack ID, rule name) for a rule name or the key \"<pack>:<rule>\" of a language of the configuration; None when no language pack has it; SERulePackRuleAmbiguousError when several have it and no pack is named\n    def paths(self, config: HarnessConfig, language: str, rule: str) -> List[Path]\n        # the enforcer files PackRule.enforcers names, in each folder of PackSet.folders(config, pack), then the manifest of the project\n    def remove(self, config: HarnessConfig, language: str, rule: str) -> List[str]\n        # deletes the enforcer files that no other rule of the pack names and takes their entries out of the project's manifest; gives the project-relative POSIX paths deleted, sorted. An absent file or manifest is ignored.\nPACKAGE hscaffold.module.rule.pack.exception: SERulePackRuleAmbiguousError(SERulePackError), built as (cause, action)\n\nMODULE src/hscaffold/module/rule/render/render.py (existing class RuleRender)\n    lines(config, project_root) leaves out each rule of a language pack that config.rules.off_rules(<pack ID>) names. With no rules section, or no rules.packs, the lines are today's.\n\nUSED, MODULE hscaffold.model.core.config.rule.config: RulesConfig.packs: Optional[List[RulePack]]; off_rules(language: str) -> List[str], the rules turned off in the pack of that name whose source is \"registry\", else []\nUSED in harness.yaml: rules: {packs: [{name: python, version: '1.0.0', source: registry, off: [{rule: one-class-per-file, reason: Generated code.}]}]}\nUSED, existing: PackSet (hscaffold.module.setup.generation.pack.set) with packs(config), folders(config, pack); PackRule(name, statement, enforcers: List[str]) (hscaffold.model.extension.pack.rule.rule); ManifestFile (hscaffold.engine.managed.file.manifest.manifest) with location(scope_root) -> Path, read(scope_root) -> Optional[Manifest], save(manifest, path) -> bool",
    "done_when": "`uv run ruff check tests/module/rule/pack/language tests/module/rule/render` passes, and `uv run pytest tests/module/rule/pack/language tests/module/rule/render -n 2` fails only because `hscaffold.module.rule.pack.language.language` and the key `rules.packs` do not exist yet.",
    "interface": "MODULE src/hscaffold/module/rule/pack/language/language.py\nclass LanguageRuleFiles:\n    SEPARATOR: ClassVar[str] = \":\"\n    def __init__(self, root: Path, packs: Optional[PackSet] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def find(self, config: HarnessConfig, rule: str) -> Optional[Tuple[str, str]]\n        # (language pack ID, rule name) for a rule name or the key \"<pack>:<rule>\" of a language of the configuration; None when no language pack has it; SERulePackRuleAmbiguousError when several have it and no pack is named\n    def paths(self, config: HarnessConfig, language: str, rule: str) -> List[Path]\n        # the enforcer files PackRule.enforcers names, in each folder of PackSet.folders(config, pack), then the manifest of the project\n    def remove(self, config: HarnessConfig, language: str, rule: str) -> List[str]\n        # deletes the enforcer files that no other rule of the pack names and takes their entries out of the project's manifest; gives the project-relative POSIX paths deleted, sorted. An absent file or manifest is ignored.\nPACKAGE hscaffold.module.rule.pack.exception: SERulePackRuleAmbiguousError(SERulePackError), built as (cause, action)\n\nMODULE src/hscaffold/module/rule/render/render.py (existing class RuleRender)\n    lines(config, project_root) leaves out each rule of a language pack that config.rules.off_rules(<pack ID>) names. With no rules section, or no rules.packs, the lines are today's.\n\nUSED, MODULE hscaffold.model.core.config.rule.config: RulesConfig.packs: Optional[List[RulePack]]; off_rules(language: str) -> List[str], the rules turned off in the pack of that name whose source is \"registry\", else []\nUSED in harness.yaml: rules: {packs: [{name: python, version: '1.0.0', source: registry, off: [{rule: one-class-per-file, reason: Generated code.}]}]}\nUSED, existing: PackSet (hscaffold.module.setup.generation.pack.set) with packs(config), folders(config, pack); PackRule(name, statement, enforcers: List[str]) (hscaffold.model.extension.pack.rule.rule); ManifestFile (hscaffold.engine.managed.file.manifest.manifest) with location(scope_root) -> Path, read(scope_root) -> Optional[Manifest], save(manifest, path) -> bool",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Tests of the errors of the rule packs",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/pack/exception/test_rule_pack_errors.py"
    ],
    "brief": "Write, before the code, the tests of the error family of the rule packs, on the interface pinned for this task, as `tests/module/rule/exception/test_rule_errors.py` does for the rules.\n\nSpecifications: UC-F7-09, error flows (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md). Rules: AGENT.md (Exceptions, Tests), TKT-4 (docs/harness/rules/tkt-4.md).\n\nOne class, `TestRulePackErrors`: each error is a `SERulePackError` and a `SERuleError`, keeps its cause and its action, and has the exit code of the interface; the package re-exports every one in a sorted `__all__`. No `__init__.py` in tests.\n\nInterface (the tests and the code meet on it): PACKAGE hscaffold.module.rule.pack.exception (file src/hscaffold/module/rule/pack/exception/rule_pack_errors.py, re-exported by its __init__.py through a sorted __all__)\nclass SERulePackError(SERuleError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE      # SERuleError of hscaffold.module.rule.exception, built as (cause, action)\nThen, sorted by name, each a direct subclass of SERulePackError with its own EXIT_CODE:\n    SERulePackAlreadyAddedError      ExitCode.USAGE     # a pack or a language of that name is already in the project\n    SERulePackBacklogUnreadableError ExitCode.FAILURE   # a backlog file cannot be read\n    SERulePackContentInvalidError    ExitCode.FAILURE   # the pack's index, a page, a rule file or an example is absent or invalid\n    SERulePackRuleAmbiguousError     ExitCode.USAGE     # several language packs have a rule of that name\n    SERulePackRuleTakenError         ExitCode.FAILURE   # the project already has a rule with an ID of the pack\n    SERulePackRuleUnknownError       ExitCode.USAGE     # no pack of the project has that rule\n    SERulePackUnknownError           ExitCode.USAGE     # no pack of that name was added\n    SERulePackUnprovedError          ExitCode.FAILURE   # a rule of the pack does not prove itself on its examples",
    "done_when": "`uv run ruff check tests/module/rule/pack/exception` passes, and `uv run pytest tests/module/rule/pack/exception -n 2` fails only because the package `hscaffold.module.rule.pack.exception` does not exist yet.",
    "interface": "PACKAGE hscaffold.module.rule.pack.exception (file src/hscaffold/module/rule/pack/exception/rule_pack_errors.py, re-exported by its __init__.py through a sorted __all__)\nclass SERulePackError(SERuleError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE      # SERuleError of hscaffold.module.rule.exception, built as (cause, action)\nThen, sorted by name, each a direct subclass of SERulePackError with its own EXIT_CODE:\n    SERulePackAlreadyAddedError      ExitCode.USAGE     # a pack or a language of that name is already in the project\n    SERulePackBacklogUnreadableError ExitCode.FAILURE   # a backlog file cannot be read\n    SERulePackContentInvalidError    ExitCode.FAILURE   # the pack's index, a page, a rule file or an example is absent or invalid\n    SERulePackRuleAmbiguousError     ExitCode.USAGE     # several language packs have a rule of that name\n    SERulePackRuleTakenError         ExitCode.FAILURE   # the project already has a rule with an ID of the pack\n    SERulePackRuleUnknownError       ExitCode.USAGE     # no pack of the project has that rule\n    SERulePackUnknownError           ExitCode.USAGE     # no pack of that name was added\n    SERulePackUnprovedError          ExitCode.FAILURE   # a rule of the pack does not prove itself on its examples",
    "wave": 1
  },
  {
    "id": "K11",
    "title": "Tests of the addition and the update of a rule pack",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/pack/install/test_add.py",
      "tests/module/rule/pack/install/test_refusal.py",
      "tests/module/rule/pack/install/test_update.py"
    ],
    "brief": "Write, before the code, the tests of `RulePackInstall`, on the interface pinned for this task. Use the fixture `pack_source` of `tests/module/rule/pack/conftest.py` and the class `RulePackProject` of `tests/module/rule/pack/project.py`, both pinned below. The packs are real local Git repositories.\n\nSpecifications: UC-F7-09 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md), REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md). Rules: AGENT.md (Tests), TKT-4 (docs/harness/rules/tkt-4.md).\n\n- `test_add.py`, `TestAdd`: an approved pack (acceptance criterion 5) writes its rules as `warning` with their backlogs, records the pack in `rules.packs`, and pins its version, hash and signature in the lock; the preview names each rule with its enforcer kinds and severity, the bytes added to the index and the size of each backlog; a rule whose scope holds no file starts as `error`; `rules.start-severity: error` is followed; the project's own rules keep their severity (criterion 8); an answer of yes at the prompt works as `--yes`; after `add`, `RuleCheck(root).check()` gives `SUCCESS`.\n- `test_refusal.py`, `TestRefusal`: for each case the snapshot of the project's files is unchanged and no checkout is left in `.hscaffold/`: a rule whose broken example passes is refused and named (criterion 2); a rule ID the project already has; a pack name already added or that is a language of the project; an engine range that does not fit; nobody to answer and no `--yes`, where the preview is printed and the code is `FAILURE`; an answer of no, where the code is `SUCCESS`; an unsigned pack when nobody can answer or the name typed is wrong, none of its enforcers having run; a failure of the last step (a lock that cannot be written), after which every file is back.\n- `test_update.py`, `TestUpdate`: a new version replaces the pages, adds its new rule as `warning` with a backlog, takes away a rule it dropped, keeps a rule turned off as off with its reason, and keeps the severity and the backlog of the rules already there; the same version changes nothing; no approval changes nothing; an unknown name and a language pack's name are refused.\n\nRun a coroutine through `asyncio.run`. No `__init__.py`, one Test class per file, no mock.\n\nSupport code, pinned here with this task's interface. Task K01 writes it in this same wave, so it is not in your worktree yet: write against this text, and never create, copy or stand in for these two files.\n\nMODULE tests/module/rule/pack/project.py\nclass RulePackProject:\n    HARNESS: ClassVar[str]      # harness.yaml with project demo, languages [python], git github, project-management none, ai-tools claude-code at project scope, modules.rules true\n    def __init__(self, root: Path, rules: str = \"\") -> None     # creates root and writes harness.yaml, `rules` being YAML text appended at the top level, such as 'rules:\\n  start-severity: error\\n'\n    root: Path\n    def write(self, relative: str, text: str) -> Path           # creates the parent folders, LF line ends\n    def read(self, relative: str) -> str\n    def exists(self, relative: str) -> bool\n    def snapshot(self) -> Dict[str, bytes]                      # the bytes of every file, by project-relative POSIX path\n    def console(self, answers: Sequence[str] = (), attended: bool = False) -> Tuple[TerminalConsole, io.StringIO]\n        # plain output, NO_COLOR and COLUMNS=200; attended=False means nobody can answer a prompt, attended=True feeds the answers as lines of input\n    @staticmethod\n    def trust(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]\n    @staticmethod\n    def fill(source: LocalSource, words: Mapping[str, str], name: str = \"team-rules\", engine: str = \">=0.0.0\", unproved: Sequence[str] = ()) -> LocalSource\n        # writes a rule pack: one rule per key (a rule ID) whose pattern enforcer refuses the word given; the broken example of an ID in `unproved` does not hold the word, so that the rule does not prove itself. The caller tags the source.\n        # the pack holds hscaffold-pack.yaml, index.md, pages/<ID>.md, pages/<ID>.yaml, examples/<ID>/broken.txt and examples/<ID>/clean.txt\nMODULE tests/module/rule/pack/conftest.py\n@pytest.fixture\ndef pack_source(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]     # returns RulePackProject.trust(tmp_path, monkeypatch)\nEXISTING, tests/extension/registry/source/local_source.py: class LocalSource with with_manifest(kind, name, engine), with_file(path, text), tag(version, signing=\"trusted\"|\"none\") and the property url.\n\nLoading (TKT-4): the hand-off check accepts a collection error only when it names a missing `hscaffold` module, and refuses a missing `tests` one. So each test file imports `RulePackInstall` from `hscaffold.module.rule.pack.install.install`, which ruff sorts before the imports from `tests`: the collection then stops on that module, as expected. Report it in your result.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/install/install.py\nclass RulePackInstall(RulesFlow):      # hscaffold.module.rule.flow.RulesFlow: harness() -> HarnessConfig, settings(config) -> RulesConfig, project_path(relative) -> Path\n    ADD_COMMAND: ClassVar[str] = \"rule pack add\"\n    UPDATE_COMMAND: ClassVar[str] = \"rule pack update\"\n    YES_OPTION: ClassVar[str] = \"--yes\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, source: Optional[PackSource] = None, logger: Optional[Logger] = None) -> None\n    async def add(self, source: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\n    async def update(self, name: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\nOrder of add:\n    1. harness() and settings(); PackSource.preview(PackKind.RULE, source, version), whose errors pass through\n    2. SERulePackAlreadyAddedError when rules.packs or the languages already hold the pack's name\n    3. an unsigned pack: console.read asks for its name; nobody to answer or another name gives a refused line and ExitCode.FAILURE, before any enforcer runs\n    4. RulePackContent.read, then SERulePackRuleTakenError for an ID of the project's index or of a page\n    5. RulePackContent.unproved on the rules located in the checkout: a finding gives SERulePackUnprovedError, whose cause names each rule\n    6. the backlog of each rule on the project's files. A rule starts as ERROR when no file is in its scope, else at settings.starting_severity\n    7. the preview, printed in every case: pack, version and signature, one line per rule with its ID, title, enforcer kinds, severity and number of backlog files, then the UTF-8 bytes added to the index\n    8. assume_yes or ConfirmPrompt: NO gives SUCCESS with nothing written, UNATTENDED gives FAILURE with nothing written\n    9. RulePackFiles.write with the rules located in the pack's folder, RulePackFiles.record, then PackSource.install. Any failure restores every file.\n    The checkout is removed on every path. After success, a next step line names hscaffold upgrade, which renders the rules for each AI tool.\nupdate does the same for a pack already added, from its recorded source: SERulePackUnknownError for a name that rules.packs does not hold or whose pack is a language's; the version already pinned gives SUCCESS and changes nothing; a rule turned off is not written and keeps its reason; a rule already there keeps its severity and its backlog; a new rule starts as in add; a rule the new version dropped leaves with its page, entry and enforcer.\nThe recorded pack is RulePack(name, version=pin.version, source=pin.source, signature=pin.signature, rules=<the IDs written>, off=<the rules turned off>).\n\nUSED, existing, hscaffold.extension.registry.source.source: class PackSource(root, engine_version=None, logger=None): async preview(kind, source, version=None) -> PackPreview (pin: PackPin with name, source, version, signature, hash, signed; files: List[str]; checkout: Path); install(preview, trusted_name=None) -> PackPin; discard(preview); lock.read(root) -> PackLock with find(kind, name). PackKind.RULE is in hscaffold.model.extension.registry.source.enums.\nUSED, hscaffold.module.rule.pack.content.content: class RulePackContent(enforcer=None, pages=None, text=None, logger=None): payload(files) -> List[str]; read(folder, files) -> List[RulePackRule]; located(rule, payload, prefix, severity=None) -> RulePackRule; async unproved(root, rules) -> List[RuleFinding]\nUSED, hscaffold.module.rule.pack.backlog.backlog: class RuleBacklogFile(root, enforcer=None, text=None, packs=None, logger=None): read(settings, rule_id) -> Optional[RuleBacklog]; in_scope(config, scope, files) -> List[str]; async project_files(config) -> List[str]; async breaking(definition, files) -> List[str]\nUSED, hscaffold.module.rule.pack.file.file: class RulePackFiles(root, text=None, logger=None): folder(settings, name) -> str; paths(settings, name, rule_ids) -> List[Path]; saved(paths) -> Dict[Path, Optional[bytes]]; restore(settings, name, saved) -> None; write(settings, name, source, payload, rules, backlogs) -> None; remove(settings, name, rule_ids, whole=False) -> None; record(packs) -> bool\nUSED, hscaffold.module.rule.pack.exception: SERulePackAlreadyAddedError, SERulePackRuleTakenError, SERulePackUnknownError, SERulePackUnprovedError",
    "done_when": "`uv run ruff check tests/module/rule/pack/install` passes, and `uv run pytest tests/module/rule/pack/install -n 2` fails only because `hscaffold.module.rule.pack.install.install` does not exist yet.",
    "interface": "MODULE src/hscaffold/module/rule/pack/install/install.py\nclass RulePackInstall(RulesFlow):      # hscaffold.module.rule.flow.RulesFlow: harness() -> HarnessConfig, settings(config) -> RulesConfig, project_path(relative) -> Path\n    ADD_COMMAND: ClassVar[str] = \"rule pack add\"\n    UPDATE_COMMAND: ClassVar[str] = \"rule pack update\"\n    YES_OPTION: ClassVar[str] = \"--yes\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, source: Optional[PackSource] = None, logger: Optional[Logger] = None) -> None\n    async def add(self, source: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\n    async def update(self, name: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\nOrder of add:\n    1. harness() and settings(); PackSource.preview(PackKind.RULE, source, version), whose errors pass through\n    2. SERulePackAlreadyAddedError when rules.packs or the languages already hold the pack's name\n    3. an unsigned pack: console.read asks for its name; nobody to answer or another name gives a refused line and ExitCode.FAILURE, before any enforcer runs\n    4. RulePackContent.read, then SERulePackRuleTakenError for an ID of the project's index or of a page\n    5. RulePackContent.unproved on the rules located in the checkout: a finding gives SERulePackUnprovedError, whose cause names each rule\n    6. the backlog of each rule on the project's files. A rule starts as ERROR when no file is in its scope, else at settings.starting_severity\n    7. the preview, printed in every case: pack, version and signature, one line per rule with its ID, title, enforcer kinds, severity and number of backlog files, then the UTF-8 bytes added to the index\n    8. assume_yes or ConfirmPrompt: NO gives SUCCESS with nothing written, UNATTENDED gives FAILURE with nothing written\n    9. RulePackFiles.write with the rules located in the pack's folder, RulePackFiles.record, then PackSource.install. Any failure restores every file.\n    The checkout is removed on every path. After success, a next step line names hscaffold upgrade, which renders the rules for each AI tool.\nupdate does the same for a pack already added, from its recorded source: SERulePackUnknownError for a name that rules.packs does not hold or whose pack is a language's; the version already pinned gives SUCCESS and changes nothing; a rule turned off is not written and keeps its reason; a rule already there keeps its severity and its backlog; a new rule starts as in add; a rule the new version dropped leaves with its page, entry and enforcer.\nThe recorded pack is RulePack(name, version=pin.version, source=pin.source, signature=pin.signature, rules=<the IDs written>, off=<the rules turned off>).\n\nUSED, existing, hscaffold.extension.registry.source.source: class PackSource(root, engine_version=None, logger=None): async preview(kind, source, version=None) -> PackPreview (pin: PackPin with name, source, version, signature, hash, signed; files: List[str]; checkout: Path); install(preview, trusted_name=None) -> PackPin; discard(preview); lock.read(root) -> PackLock with find(kind, name). PackKind.RULE is in hscaffold.model.extension.registry.source.enums.\nUSED, hscaffold.module.rule.pack.content.content: class RulePackContent(enforcer=None, pages=None, text=None, logger=None): payload(files) -> List[str]; read(folder, files) -> List[RulePackRule]; located(rule, payload, prefix, severity=None) -> RulePackRule; async unproved(root, rules) -> List[RuleFinding]\nUSED, hscaffold.module.rule.pack.backlog.backlog: class RuleBacklogFile(root, enforcer=None, text=None, packs=None, logger=None): read(settings, rule_id) -> Optional[RuleBacklog]; in_scope(config, scope, files) -> List[str]; async project_files(config) -> List[str]; async breaking(definition, files) -> List[str]\nUSED, hscaffold.module.rule.pack.file.file: class RulePackFiles(root, text=None, logger=None): folder(settings, name) -> str; paths(settings, name, rule_ids) -> List[Path]; saved(paths) -> Dict[Path, Optional[bytes]]; restore(settings, name, saved) -> None; write(settings, name, source, payload, rules, backlogs) -> None; remove(settings, name, rule_ids, whole=False) -> None; record(packs) -> bool\nUSED, hscaffold.module.rule.pack.exception: SERulePackAlreadyAddedError, SERulePackRuleTakenError, SERulePackUnknownError, SERulePackUnprovedError",
    "wave": 1
  },
  {
    "id": "K12",
    "title": "Tests of a rule turned off with its reason and of the removal of a pack",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/pack/removal/helpers.py",
      "tests/module/rule/pack/removal/test_off.py",
      "tests/module/rule/pack/removal/test_language.py",
      "tests/module/rule/pack/removal/test_remove.py"
    ],
    "brief": "Write, before the code, the tests of `RulePackRemoval`, on the interface pinned for this task. Use the fixture `pack_source` of `tests/module/rule/pack/conftest.py` and the class `RulePackProject` of `tests/module/rule/pack/project.py`, both pinned below. `helpers.py` installs a pack of two rules in a project through `RulePackInstall(root).add(source, None, True)` of `hscaffold.module.rule.pack.install.install`.\n\nSpecifications: UC-F7-09, alternative flows 1 and 4 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), BR-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md). Rules: AGENT.md (Tests), TKT-4 (docs/harness/rules/tkt-4.md).\n\n- `test_off.py`, `TestOff`: without a reason the question is asked, and a blank answer or nobody to answer leaves every file as it was, with `FAILURE` (acceptance criterion 3); a typed reason, or `reason=`, removes the page, the entry, the rule file, the backlog and the registry key together, records the reason in the pack's `off` list, leaves the other rule, and `RuleCheck(root).check()` then gives `SUCCESS` (criterion 4); a rule already off says so and changes nothing; an unknown rule and one of the project's own rules are refused; a failed write puts every file back.\n- `test_language.py`, `TestLanguage`: a rule of the Python pack turned off leaves its scanner file and its manifest entry, its reason is recorded in a pack entry named `python` with the source `registry`, and a second rule joins the same entry; the other rules of the language stay.\n- `test_remove.py`, `TestRemove`: the rules, pages, backlogs, files and enforcers of a pack leave together, with its entry in `rules.packs`, its pin in the lock and its stored copy; the project's own rules stay; nobody to answer and no `--yes` gives `FAILURE` with nothing changed, an answer of no `SUCCESS`; an unknown pack and a language's pack are refused.\n\nNo `__init__.py`, one Test class per file, no mock.\n\nSupport code, pinned here with this task's interface. Task K01 writes it in this same wave, so it is not in your worktree yet: write against this text, and never create, copy or stand in for these two files.\n\nMODULE tests/module/rule/pack/project.py\nclass RulePackProject:\n    HARNESS: ClassVar[str]      # harness.yaml with project demo, languages [python], git github, project-management none, ai-tools claude-code at project scope, modules.rules true\n    def __init__(self, root: Path, rules: str = \"\") -> None     # creates root and writes harness.yaml, `rules` being YAML text appended at the top level, such as 'rules:\\n  start-severity: error\\n'\n    root: Path\n    def write(self, relative: str, text: str) -> Path           # creates the parent folders, LF line ends\n    def read(self, relative: str) -> str\n    def exists(self, relative: str) -> bool\n    def snapshot(self) -> Dict[str, bytes]                      # the bytes of every file, by project-relative POSIX path\n    def console(self, answers: Sequence[str] = (), attended: bool = False) -> Tuple[TerminalConsole, io.StringIO]\n        # plain output, NO_COLOR and COLUMNS=200; attended=False means nobody can answer a prompt, attended=True feeds the answers as lines of input\n    @staticmethod\n    def trust(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]\n    @staticmethod\n    def fill(source: LocalSource, words: Mapping[str, str], name: str = \"team-rules\", engine: str = \">=0.0.0\", unproved: Sequence[str] = ()) -> LocalSource\n        # writes a rule pack: one rule per key (a rule ID) whose pattern enforcer refuses the word given; the broken example of an ID in `unproved` does not hold the word, so that the rule does not prove itself. The caller tags the source.\n        # the pack holds hscaffold-pack.yaml, index.md, pages/<ID>.md, pages/<ID>.yaml, examples/<ID>/broken.txt and examples/<ID>/clean.txt\nMODULE tests/module/rule/pack/conftest.py\n@pytest.fixture\ndef pack_source(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]     # returns RulePackProject.trust(tmp_path, monkeypatch)\nEXISTING, tests/extension/registry/source/local_source.py: class LocalSource with with_manifest(kind, name, engine), with_file(path, text), tag(version, signing=\"trusted\"|\"none\") and the property url.\n\nLoading (TKT-4): the hand-off check accepts a collection error only when it names a missing `hscaffold` module, and refuses a missing `tests` one. So each test file imports `RulePackRemoval` from `hscaffold.module.rule.pack.removal.removal`, and `helpers.py` imports `RulePackInstall` from `hscaffold.module.rule.pack.install.install`, which ruff sorts before the imports from `tests`: the collection then stops on that module, as expected. Report it in your result.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/removal/removal.py\nclass RulePackRemoval(RulesFlow):      # hscaffold.module.rule.flow.RulesFlow: harness() -> HarnessConfig, settings(config) -> RulesConfig, project_path(relative) -> Path\n    OFF_COMMAND: ClassVar[str] = \"rule pack off\"\n    REMOVE_COMMAND: ClassVar[str] = \"rule pack remove\"\n    YES_OPTION: ClassVar[str] = \"--yes\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, source: Optional[PackSource] = None, logger: Optional[Logger] = None) -> None\n    def off(self, rule: str, reason: Optional[str] = None) -> ExitCode\n    def remove(self, name: str, assume_yes: bool = False) -> ExitCode\noff: finds rule among the rules of the packs of rules.packs, then among the language packs with LanguageRuleFiles.find; SERulePackRuleUnknownError when neither has it. A rule already off gives an information line and SUCCESS. A missing or blank reason is asked with console.read; a blank answer or None gives a refused line that names --reason, ExitCode.FAILURE and nothing changed. Then, for a pack from Git: RulePackFiles.remove and RulePackFiles.record with the rule moved from rules to off. For a language's rule: LanguageRuleFiles.remove and RulePackFiles.record with the pack RulePack(name=<language ID>, version=<PackageVersion().read()>, source=\"registry\", off=[...]), created at the first rule turned off. Any failure restores every file, and the reason is never logged.\nremove: SERulePackUnknownError when rules.packs does not hold the name or the pack is a language's. It prints the rules that leave, then asks with ConfirmPrompt unless assume_yes: NO gives SUCCESS, UNATTENDED gives FAILURE, both with nothing changed. Then RulePackFiles.remove(whole=True), RulePackFiles.record without the pack, and PackSource.remove(PackKind.RULE, name). Any failure restores every file.\nBoth print a next step line that names hscaffold upgrade, which renders the rules for each AI tool.\n\nUSED, hscaffold.module.rule.pack.file.file: class RulePackFiles(root, text=None, logger=None): folder(settings, name) -> str; paths(settings, name, rule_ids) -> List[Path]; saved(paths) -> Dict[Path, Optional[bytes]]; restore(settings, name, saved) -> None; remove(settings, name, rule_ids, whole=False) -> None; record(packs) -> bool\nUSED, hscaffold.module.rule.pack.language.language: class LanguageRuleFiles(root, packs=None, text=None, logger=None): find(config, rule) -> Optional[Tuple[str, str]]; paths(config, language, rule) -> List[Path]; remove(config, language, rule) -> List[str]\nUSED, hscaffold.module.rule.pack.install.install, by the tests only: RulePackInstall(root, console=None, source=None, logger=None) with async add(source, version=None, assume_yes=False) -> ExitCode\nUSED, hscaffold.model.module.rule.pack.pack.RulePack(name, version, source, signature=None, rules=[], off=[]) with reason_of(rule) -> Optional[str]; hscaffold.model.module.rule.pack.off.off.RuleOff(rule, reason)\nUSED, hscaffold.module.rule.pack.exception: SERulePackRuleUnknownError, SERulePackUnknownError\nUSED, existing: PackSource.remove(kind, name) (hscaffold.extension.registry.source.source); PackageVersion (hscaffold.core.terminal.version.version); ConfirmPrompt (hscaffold.core.terminal.prompt.confirm) and ConfirmAnswer (hscaffold.core.terminal.prompt.enums)",
    "done_when": "`uv run ruff check tests/module/rule/pack/removal` passes, and `uv run pytest tests/module/rule/pack/removal -n 2` fails only because `hscaffold.module.rule.pack.removal.removal` and `hscaffold.module.rule.pack.install.install` do not exist yet.",
    "interface": "MODULE src/hscaffold/module/rule/pack/removal/removal.py\nclass RulePackRemoval(RulesFlow):      # hscaffold.module.rule.flow.RulesFlow: harness() -> HarnessConfig, settings(config) -> RulesConfig, project_path(relative) -> Path\n    OFF_COMMAND: ClassVar[str] = \"rule pack off\"\n    REMOVE_COMMAND: ClassVar[str] = \"rule pack remove\"\n    YES_OPTION: ClassVar[str] = \"--yes\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, source: Optional[PackSource] = None, logger: Optional[Logger] = None) -> None\n    def off(self, rule: str, reason: Optional[str] = None) -> ExitCode\n    def remove(self, name: str, assume_yes: bool = False) -> ExitCode\noff: finds rule among the rules of the packs of rules.packs, then among the language packs with LanguageRuleFiles.find; SERulePackRuleUnknownError when neither has it. A rule already off gives an information line and SUCCESS. A missing or blank reason is asked with console.read; a blank answer or None gives a refused line that names --reason, ExitCode.FAILURE and nothing changed. Then, for a pack from Git: RulePackFiles.remove and RulePackFiles.record with the rule moved from rules to off. For a language's rule: LanguageRuleFiles.remove and RulePackFiles.record with the pack RulePack(name=<language ID>, version=<PackageVersion().read()>, source=\"registry\", off=[...]), created at the first rule turned off. Any failure restores every file, and the reason is never logged.\nremove: SERulePackUnknownError when rules.packs does not hold the name or the pack is a language's. It prints the rules that leave, then asks with ConfirmPrompt unless assume_yes: NO gives SUCCESS, UNATTENDED gives FAILURE, both with nothing changed. Then RulePackFiles.remove(whole=True), RulePackFiles.record without the pack, and PackSource.remove(PackKind.RULE, name). Any failure restores every file.\nBoth print a next step line that names hscaffold upgrade, which renders the rules for each AI tool.\n\nUSED, hscaffold.module.rule.pack.file.file: class RulePackFiles(root, text=None, logger=None): folder(settings, name) -> str; paths(settings, name, rule_ids) -> List[Path]; saved(paths) -> Dict[Path, Optional[bytes]]; restore(settings, name, saved) -> None; remove(settings, name, rule_ids, whole=False) -> None; record(packs) -> bool\nUSED, hscaffold.module.rule.pack.language.language: class LanguageRuleFiles(root, packs=None, text=None, logger=None): find(config, rule) -> Optional[Tuple[str, str]]; paths(config, language, rule) -> List[Path]; remove(config, language, rule) -> List[str]\nUSED, hscaffold.module.rule.pack.install.install, by the tests only: RulePackInstall(root, console=None, source=None, logger=None) with async add(source, version=None, assume_yes=False) -> ExitCode\nUSED, hscaffold.model.module.rule.pack.pack.RulePack(name, version, source, signature=None, rules=[], off=[]) with reason_of(rule) -> Optional[str]; hscaffold.model.module.rule.pack.off.off.RuleOff(rule, reason)\nUSED, hscaffold.module.rule.pack.exception: SERulePackRuleUnknownError, SERulePackUnknownError\nUSED, existing: PackSource.remove(kind, name) (hscaffold.extension.registry.source.source); PackageVersion (hscaffold.core.terminal.version.version); ConfirmPrompt (hscaffold.core.terminal.prompt.confirm) and ConfirmAnswer (hscaffold.core.terminal.prompt.enums)",
    "wave": 1
  },
  {
    "id": "K13",
    "title": "Tests of the rule check with packs and backlogs",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/pack/check/test_check.py",
      "tests/module/rule/check/test_backlog.py",
      "tests/module/rule/check/backlog/test_backlog.py"
    ],
    "brief": "Write, before the code, the tests of what `hscaffold rule check` gains, on the interface pinned for this task. Use the fixture `pack_source` of `tests/module/rule/pack/conftest.py` in the first file, and the class `RulePackProject` of `tests/module/rule/pack/project.py` in both. Both are pinned below.\n\nSpecifications: BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Rules: AGENT.md (Tests), TKT-4 (docs/harness/rules/tkt-4.md).\n\n- `tests/module/rule/pack/check/test_check.py`, `TestRulePackCheck`: no `rules.packs` gives no finding and reads no lock; a pack in order gives none; a pack with no pin, a stored copy that was changed, a version that differs from the pin and an engine range that no longer fits each give one `PACK_INVALID` that names the pack and the reason; a rule turned off whose page, entry or registry key came back gives `RULE_OFF_PRESENT`; a language's pack entry needs no pin, and its rule turned off gives `RULE_OFF_PRESENT` when its enforcer file is there again. Write the lock and the stored copy by adding a real pack with `PackSource` (`preview`, then `install`).\n- `tests/module/rule/check/test_backlog.py`, `TestBacklog`, with a project whose rule file, page, entry and backlog file are written by hand: 14 files break a `warning` rule and one is fixed: `SUCCESS`, the backlog file holds 13 and the output says so (acceptance criterion 6); that file breaks again, or a new file breaks: `FAILURE` and the file is named; the rule file is changed to `severity: error`: `FAILURE` and each file left is named (criterion 7); a project with no backlog prints what it prints today and writes no file; `check(\"RULE-1\")` judges only that rule's backlog; the verdict of a rule with 13 open files names the kind once.\n\nThe existing tests of `tests/module/rule/check/` are not changed and must keep passing. Run a coroutine through `asyncio.run`. No `__init__.py`, one Test class per file, no mock.\n\nSupport code, pinned here with this task's interface. Task K01 writes it in this same wave, so it is not in your worktree yet: write against this text, and never create, copy or stand in for these two files.\n\nMODULE tests/module/rule/pack/project.py\nclass RulePackProject:\n    HARNESS: ClassVar[str]      # harness.yaml with project demo, languages [python], git github, project-management none, ai-tools claude-code at project scope, modules.rules true\n    def __init__(self, root: Path, rules: str = \"\") -> None     # creates root and writes harness.yaml, `rules` being YAML text appended at the top level, such as 'rules:\\n  start-severity: error\\n'\n    root: Path\n    def write(self, relative: str, text: str) -> Path           # creates the parent folders, LF line ends\n    def read(self, relative: str) -> str\n    def exists(self, relative: str) -> bool\n    def snapshot(self) -> Dict[str, bytes]                      # the bytes of every file, by project-relative POSIX path\n    def console(self, answers: Sequence[str] = (), attended: bool = False) -> Tuple[TerminalConsole, io.StringIO]\n        # plain output, NO_COLOR and COLUMNS=200; attended=False means nobody can answer a prompt, attended=True feeds the answers as lines of input\n    @staticmethod\n    def trust(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]\n    @staticmethod\n    def fill(source: LocalSource, words: Mapping[str, str], name: str = \"team-rules\", engine: str = \">=0.0.0\", unproved: Sequence[str] = ()) -> LocalSource\n        # writes a rule pack: one rule per key (a rule ID) whose pattern enforcer refuses the word given; the broken example of an ID in `unproved` does not hold the word, so that the rule does not prove itself. The caller tags the source.\n        # the pack holds hscaffold-pack.yaml, index.md, pages/<ID>.md, pages/<ID>.yaml, examples/<ID>/broken.txt and examples/<ID>/clean.txt\nMODULE tests/module/rule/pack/conftest.py (seen only by the tests below tests/module/rule/pack/)\n@pytest.fixture\ndef pack_source(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]     # returns RulePackProject.trust(tmp_path, monkeypatch)\nEXISTING, tests/extension/registry/source/local_source.py: class LocalSource with with_manifest(kind, name, engine), with_file(path, text), tag(version, signing=\"trusted\"|\"none\") and the property url.\n\nLoading (TKT-4): the hand-off check accepts a collection error only when it names a missing `hscaffold` module, and refuses a missing `tests` one. So `test_check.py` imports `RulePackCheck` from `hscaffold.module.rule.pack.check.check`, and `test_backlog.py` imports `RuleBacklogFile` from `hscaffold.module.rule.pack.backlog.backlog` and uses its `path` to find the backlog file. ruff sorts these imports before the ones from `tests`: the collection then stops on the missing `hscaffold` module, as expected. Report it in your result.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/check/check.py\nclass RulePackCheck:\n    def __init__(self, root: Path, source: Optional[PackSource] = None, languages: Optional[LanguageRuleFiles] = None, logger: Optional[Logger] = None) -> None\n    def findings(self, config: HarnessConfig, report: RuleReport) -> List[RuleFinding]\n        # [] when config.rules or config.rules.packs is None, reading nothing. Else, pack by pack:\n        #   PACK_INVALID, subject \"<name>: <reason>\", file \"harness.yaml\", rule_id None, for a pack from Git with no pin of kind PackKind.RULE, another version or signature than its pin, a stored copy absent or whose hash is not the pin's, or a pin whose engine range does not hold the installed engine\n        #   RULE_OFF_PRESENT, rule_id the rule, subject and file the path found, once per rule, for a rule turned off that still has an index entry, a page, a rule file or a registry key, or, for a language's rule, an enforcer file\n\nMODULE src/hscaffold/module/rule/check/check.py (existing class RuleCheck(RulesFlow))\n    __init__ gains, before logger: backlogs: Optional[RuleBacklogFile] = None, packs: Optional[RulePackCheck] = None\n    async check(only): after enforcer.prove, report = await backlogs.review(config, report); when only is None the findings of packs.findings(config, report) are added; then show\n    show prints, after the Proof lines and before the last line:\n        \"Backlog  <rule>: <n> files left  warning\"    for each backlog of the report that is not empty and whose rule is a warning (\"1 file left\" for one)\n        \"Backlog  <rule>: <file>  FAIL\"               for each BACKLOG_OPEN\n        \"Break  <rule>: <file>  FAIL\"                 for each RULE_BROKEN\n        \"Off  <rule>: <subject>  FAIL\"                for each RULE_OFF_PRESENT\n        \"Pack  <subject>  FAIL\"                       for each PACK_INVALID\n    The verdict of a rule names each of these new kinds once. An enforcer of the rule file equal to one of the registry is listed once.\n    A project with no backlog and no rules.packs gets today's output, and no file is written.\n\nUSED, hscaffold.module.rule.pack.backlog.backlog: class RuleBacklogFile(root, enforcer=None, text=None, packs=None, logger=None): path(settings, rule_id) -> Path, the file <rules_dir>/backlogs/<ID>.yaml with the keys rule and files; async review(config, report) -> RuleReport, which shrinks the backlogs, fills report.backlogs and adds RULE_BROKEN, BACKLOG_OPEN and ENFORCER_UNRUNNABLE findings\nUSED, hscaffold.module.rule.pack.language.language: class LanguageRuleFiles(root, packs=None, text=None, logger=None): paths(config, language, rule) -> List[Path], the enforcer files then the manifest\nUSED, hscaffold.model.module.rule.pack.pack.RulePack: name, version, source, signature, rules, off: List[RuleOff(rule, reason)], is_language\nUSED, RuleReport.backlogs: List[RuleBacklog(rule, files)] and backlog_of(rule_id); FindingKind.BACKLOG_OPEN, PACK_INVALID, RULE_BROKEN, RULE_OFF_PRESENT (hscaffold.model.module.rule.enums)\nUSED, existing: PackSource (hscaffold.extension.registry.source.source) with lock.read(root).find(kind, name) -> Optional[PackPin], store.folder(kind, name), store.holds(kind, name), store.hash_of(folder); EngineRange(text=...).contains(version) (hscaffold.model.extension.registry.source.range.range)",
    "done_when": "`uv run ruff check tests/module/rule/pack/check tests/module/rule/check` passes, and `uv run pytest tests/module/rule/pack/check tests/module/rule/check -n 2` fails only in the two new files, because the code does not exist yet.",
    "interface": "MODULE src/hscaffold/module/rule/pack/check/check.py\nclass RulePackCheck:\n    def __init__(self, root: Path, source: Optional[PackSource] = None, languages: Optional[LanguageRuleFiles] = None, logger: Optional[Logger] = None) -> None\n    def findings(self, config: HarnessConfig, report: RuleReport) -> List[RuleFinding]\n        # [] when config.rules or config.rules.packs is None, reading nothing. Else, pack by pack:\n        #   PACK_INVALID, subject \"<name>: <reason>\", file \"harness.yaml\", rule_id None, for a pack from Git with no pin of kind PackKind.RULE, another version or signature than its pin, a stored copy absent or whose hash is not the pin's, or a pin whose engine range does not hold the installed engine\n        #   RULE_OFF_PRESENT, rule_id the rule, subject and file the path found, once per rule, for a rule turned off that still has an index entry, a page, a rule file or a registry key, or, for a language's rule, an enforcer file\n\nMODULE src/hscaffold/module/rule/check/check.py (existing class RuleCheck(RulesFlow))\n    __init__ gains, before logger: backlogs: Optional[RuleBacklogFile] = None, packs: Optional[RulePackCheck] = None\n    async check(only): after enforcer.prove, report = await backlogs.review(config, report); when only is None the findings of packs.findings(config, report) are added; then show\n    show prints, after the Proof lines and before the last line:\n        \"Backlog  <rule>: <n> files left  warning\"    for each backlog of the report that is not empty and whose rule is a warning (\"1 file left\" for one)\n        \"Backlog  <rule>: <file>  FAIL\"               for each BACKLOG_OPEN\n        \"Break  <rule>: <file>  FAIL\"                 for each RULE_BROKEN\n        \"Off  <rule>: <subject>  FAIL\"                for each RULE_OFF_PRESENT\n        \"Pack  <subject>  FAIL\"                       for each PACK_INVALID\n    The verdict of a rule names each of these new kinds once. An enforcer of the rule file equal to one of the registry is listed once.\n    A project with no backlog and no rules.packs gets today's output, and no file is written.\n\nUSED, hscaffold.module.rule.pack.backlog.backlog: class RuleBacklogFile(root, enforcer=None, text=None, packs=None, logger=None): path(settings, rule_id) -> Path, the file <rules_dir>/backlogs/<ID>.yaml with the keys rule and files; async review(config, report) -> RuleReport, which shrinks the backlogs, fills report.backlogs and adds RULE_BROKEN, BACKLOG_OPEN and ENFORCER_UNRUNNABLE findings\nUSED, hscaffold.module.rule.pack.language.language: class LanguageRuleFiles(root, packs=None, text=None, logger=None): paths(config, language, rule) -> List[Path], the enforcer files then the manifest\nUSED, hscaffold.model.module.rule.pack.pack.RulePack: name, version, source, signature, rules, off: List[RuleOff(rule, reason)], is_language\nUSED, RuleReport.backlogs: List[RuleBacklog(rule, files)] and backlog_of(rule_id); FindingKind.BACKLOG_OPEN, PACK_INVALID, RULE_BROKEN, RULE_OFF_PRESENT (hscaffold.model.module.rule.enums)\nUSED, existing: PackSource (hscaffold.extension.registry.source.source) with lock.read(root).find(kind, name) -> Optional[PackPin], store.folder(kind, name), store.holds(kind, name), store.hash_of(folder); EngineRange(text=...).contains(version) (hscaffold.model.extension.registry.source.range.range)",
    "wave": 1
  },
  {
    "id": "K14",
    "title": "Tests of the commands hscaffold rule pack add, off, update and remove",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/rule/test_pack.py"
    ],
    "brief": "Write, before the code, the tests of the command group `hscaffold rule pack`, on the interface pinned for this task, with Typer's `CliRunner` and the real application, as `tests/command/rule/test_rule.py` does. Use the class `RulePackProject` of `tests/module/rule/pack/project.py`, pinned below: its static methods `trust(tmp_path, monkeypatch)` and `fill(source, words)` give a signed local pack here too.\n\nSpecifications: UC-F7-09 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md). Rules: AGENT.md (the engine is a command line, Tests), TKT-4 (docs/harness/rules/tkt-4.md).\n\nOne class, `TestRulePackCommand`: the help of `rule` lists `pack` with `new`, `enforce` and `check`; the help of `rule pack` lists the four commands; `rule pack add <url> --yes` installs the pack and ends with 0, `rule check` then ends with 0; `rule pack add <url>` with nobody to answer prints the preview, writes nothing and ends with 1; `rule pack off <ID>` with no reason ends with 1 and changes no file; `rule pack off <ID> --reason \"Generated code.\"` ends with 0 and the rule is gone; `rule pack update <name> --yes` with no newer version ends with 0; `rule pack remove <name> --yes` ends with 0; an unknown pack name does not end with 0. No `__init__.py`, no mock.\n\nSupport code, pinned here with this task's interface. Task K01 writes it in this same wave, so it is not in your worktree yet: write against this text, and never create, copy or stand in for this file.\n\nMODULE tests/module/rule/pack/project.py\nclass RulePackProject:\n    HARNESS: ClassVar[str]      # harness.yaml with project demo, languages [python], git github, project-management none, ai-tools claude-code at project scope, modules.rules true\n    def __init__(self, root: Path, rules: str = \"\") -> None     # creates root and writes harness.yaml, `rules` being YAML text appended at the top level, such as 'rules:\\n  start-severity: error\\n'\n    root: Path\n    def write(self, relative: str, text: str) -> Path           # creates the parent folders, LF line ends\n    def read(self, relative: str) -> str\n    def exists(self, relative: str) -> bool\n    def snapshot(self) -> Dict[str, bytes]                      # the bytes of every file, by project-relative POSIX path\n    def console(self, answers: Sequence[str] = (), attended: bool = False) -> Tuple[TerminalConsole, io.StringIO]\n        # plain output, NO_COLOR and COLUMNS=200; attended=False means nobody can answer a prompt, attended=True feeds the answers as lines of input\n    @staticmethod\n    def trust(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]\n    @staticmethod\n    def fill(source: LocalSource, words: Mapping[str, str], name: str = \"team-rules\", engine: str = \">=0.0.0\", unproved: Sequence[str] = ()) -> LocalSource\n        # writes a rule pack: one rule per key (a rule ID) whose pattern enforcer refuses the word given; the broken example of an ID in `unproved` does not hold the word, so that the rule does not prove itself. The caller tags the source.\n        # the pack holds hscaffold-pack.yaml, index.md, pages/<ID>.md, pages/<ID>.yaml, examples/<ID>/broken.txt and examples/<ID>/clean.txt\nEXISTING, tests/extension/registry/source/local_source.py: class LocalSource with with_manifest(kind, name, engine), with_file(path, text), tag(version, signing=\"trusted\"|\"none\") and the property url.\n\nLoading (TKT-4): the hand-off check accepts a collection error only when it names a missing `hscaffold` module, and refuses a missing `tests` one. So the test file imports `RulePackCommand` from `hscaffold.command.rule.pack` and uses its `NAME` in the test of the help. ruff sorts this import before the ones from `tests`: the collection then stops on the missing `hscaffold` module, as expected. Report it in your result.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/command/rule/pack.py\nclass RulePackCommand(LifecycleCommand):     # hscaffold.command.lifecycle.lifecycle\n    NAME: ClassVar[str] = \"pack\"\n    HELP: ClassVar[str]                        # help of the group, and one <NAME>_HELP constant per command and per option\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]  # the bound add method\n    def register(self, app: typer.Typer) -> None    # adds the group pack, with no_args_is_help, and its four commands\n    def add(self, ctx, source: argument SOURCE, version: Optional[str] = --version, yes: bool = --yes) -> None\n    def off(self, ctx, rule: argument RULE, reason: Optional[str] = --reason) -> None\n    def update(self, ctx, name: argument NAME, version: Optional[str] = --version, yes: bool = --yes) -> None\n    def remove(self, ctx, name: argument NAME, yes: bool = --yes) -> None\n    Each one calls the module and leaves with its code through self._leave(ctx, code). No branch, loop, try, with or comprehension.\n\nMODULE src/hscaffold/command/rule/rule.py (existing class RuleCommand)\n    register(app) also calls RulePackCommand().register(group), so that the commands are hscaffold rule pack add|off|update|remove. Nothing else changes.\n\nUSED, hscaffold.module.rule.pack.install.install: RulePackInstall(root) with async add(source, version=None, assume_yes=False) -> ExitCode and async update(name, version=None, assume_yes=False) -> ExitCode, run through asyncio.run\nUSED, hscaffold.module.rule.pack.removal.removal: RulePackRemoval(root) with off(rule, reason=None) -> ExitCode and remove(name, assume_yes=False) -> ExitCode\nThe project root is self._roots().project, as in RuleCommand.",
    "done_when": "`uv run ruff check tests/command/rule/test_pack.py` passes, and `uv run pytest tests/command/rule/test_pack.py -n 2` fails only because the command group does not exist yet.",
    "interface": "MODULE src/hscaffold/command/rule/pack.py\nclass RulePackCommand(LifecycleCommand):     # hscaffold.command.lifecycle.lifecycle\n    NAME: ClassVar[str] = \"pack\"\n    HELP: ClassVar[str]                        # help of the group, and one <NAME>_HELP constant per command and per option\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]  # the bound add method\n    def register(self, app: typer.Typer) -> None    # adds the group pack, with no_args_is_help, and its four commands\n    def add(self, ctx, source: argument SOURCE, version: Optional[str] = --version, yes: bool = --yes) -> None\n    def off(self, ctx, rule: argument RULE, reason: Optional[str] = --reason) -> None\n    def update(self, ctx, name: argument NAME, version: Optional[str] = --version, yes: bool = --yes) -> None\n    def remove(self, ctx, name: argument NAME, yes: bool = --yes) -> None\n    Each one calls the module and leaves with its code through self._leave(ctx, code). No branch, loop, try, with or comprehension.\n\nMODULE src/hscaffold/command/rule/rule.py (existing class RuleCommand)\n    register(app) also calls RulePackCommand().register(group), so that the commands are hscaffold rule pack add|off|update|remove. Nothing else changes.\n\nUSED, hscaffold.module.rule.pack.install.install: RulePackInstall(root) with async add(source, version=None, assume_yes=False) -> ExitCode and async update(name, version=None, assume_yes=False) -> ExitCode, run through asyncio.run\nUSED, hscaffold.module.rule.pack.removal.removal: RulePackRemoval(root) with off(rule, reason=None) -> ExitCode and remove(name, assume_yes=False) -> ExitCode\nThe project root is self._roots().project, as in RuleCommand.",
    "wave": 1
  },
  {
    "id": "K15",
    "title": "The rule pack models",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/module/rule/pack/__init__.py",
      "src/hscaffold/model/module/rule/pack/pack.py",
      "src/hscaffold/model/module/rule/pack/exception/__init__.py",
      "src/hscaffold/model/module/rule/pack/exception/rule_pack_exceptions.py",
      "src/hscaffold/model/module/rule/pack/off/__init__.py",
      "src/hscaffold/model/module/rule/pack/off/off.py",
      "src/hscaffold/model/module/rule/pack/off/exception/__init__.py",
      "src/hscaffold/model/module/rule/pack/off/exception/rule_off_exceptions.py",
      "src/hscaffold/model/module/rule/pack/backlog/__init__.py",
      "src/hscaffold/model/module/rule/pack/backlog/backlog.py",
      "src/hscaffold/model/module/rule/pack/backlog/exception/__init__.py",
      "src/hscaffold/model/module/rule/pack/backlog/exception/rule_backlog_exceptions.py",
      "src/hscaffold/model/module/rule/pack/rule/__init__.py",
      "src/hscaffold/model/module/rule/pack/rule/rule.py",
      "src/hscaffold/model/module/rule/pack/rule/exception/__init__.py",
      "src/hscaffold/model/module/rule/pack/rule/exception/rule_pack_rule_exceptions.py"
    ],
    "brief": "Write the four models of a rule pack, on the interface pinned for this task, so that the tests of `tests/model/module/rule/pack/` pass. Take `src/hscaffold/model/module/rule/registry/registry.py` and its exception package as the pattern.\n\nSpecifications: E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), repository layout (docs/specs/03-technical/repository-layout.md). Rules: AGENT.md (Pydantic models, Exceptions, File shape).\n\nModels import only `hscaffold.model` and `hscaffold.core.exception`, never log, and have no `@classmethod`. `pack.py` must not import anything of `hscaffold.model.core.config`, because the configuration imports it. Every field has a `Field(description=...)` and a `mode=\"before\"` validator with its own exception. Do not change the tests.\n\nInterface (the tests and the code meet on it): Every model is a pydantic BaseModel with extra=\"forbid\" and frozen=True. Every exception is built as (cause, action), and each base derives from SEInvalidModelException of hscaffold.core.exception.\n\nMODULE src/hscaffold/model/module/rule/pack/off/off.py\nclass RuleOff(BaseModel):\n    RULE_PATTERN: ClassVar[str] = r\"^([A-Z][A-Z0-9]*-[1-9][0-9]*|[a-z0-9]+(-[a-z0-9]+)*)$\"\n    rule: str      # required, stripped: a rule ID or the kebab-case name of a language pack's rule; else SERuleOffInvalidRule\n    reason: str    # required, stripped, never blank; else SERuleOffInvalidReason\nPACKAGE hscaffold.model.module.rule.pack.off.exception (file rule_off_exceptions.py): SEInvalidRuleOffException, SERuleOffInvalidReason, SERuleOffInvalidRule\n\nMODULE src/hscaffold/model/module/rule/pack/pack.py\nclass RulePack(BaseModel):\n    REGISTRY: ClassVar[str] = \"registry\"\n    NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"\n    name: str                          # required, kebab-case; SERulePackInvalidName\n    version: str                       # required, non-blank string; SERulePackInvalidVersion\n    source: str                        # required, one non-blank line: a Git address, a path or \"registry\"; SERulePackInvalidSource\n    signature: Optional[str] = None    # non-blank string or None; SERulePackInvalidSignature\n    rules: List[str] = []              # the IDs of the rules that are on, unique, each matching RuleOff.RULE_PATTERN, order kept; None gives []; SERulePackInvalidRules\n    off: List[RuleOff] = []            # the rules turned off, each rule once; None gives []; mappings are accepted; SERulePackInvalidOff\n    model validator: a rule in both rules and off raises SERulePackRuleOnAndOff\n    @property is_language -> bool      # source == REGISTRY\n    def reason_of(self, rule: str) -> Optional[str]\n    def to_data(self) -> Dict[str, JsonValue]   # the mapping written in harness.yaml, keys in field order, without signature when it is None\nPACKAGE hscaffold.model.module.rule.pack.exception (file rule_pack_exceptions.py): SEInvalidRulePackException, SERulePackInvalidName, SERulePackInvalidOff, SERulePackInvalidRules, SERulePackInvalidSignature, SERulePackInvalidSource, SERulePackInvalidVersion, SERulePackRuleOnAndOff\n\nMODULE src/hscaffold/model/module/rule/pack/backlog/backlog.py\nclass RuleBacklog(BaseModel):\n    rule: str                  # required, matches RuleEntry.ID_PATTERN; SERuleBacklogInvalidRule\n    files: List[str] = []      # project-relative POSIX paths, backslashes turned into /, no absolute path, drive letter or '..'; sorted and unique; None gives []; SERuleBacklogInvalidFiles\n    def shrunk(self, breaking: Sequence[str]) -> RuleBacklog       # keeps only the files that are also in breaking\n    def new_breaks(self, breaking: Sequence[str]) -> List[str]     # the files of breaking that are not in files, sorted\nPACKAGE hscaffold.model.module.rule.pack.backlog.exception (file rule_backlog_exceptions.py): SEInvalidRuleBacklogException, SERuleBacklogInvalidFiles, SERuleBacklogInvalidRule\n\nMODULE src/hscaffold/model/module/rule/pack/rule/rule.py\nclass RulePackRule(BaseModel):     # one rule read from a pack\n    entry: RuleEntry               # required, hscaffold.model.module.rule.entry.entry; SERulePackRuleInvalidEntry\n    page: str                      # required, the Markdown of the page, kept as given, never blank; SERulePackRuleInvalidPage\n    definition: RuleDefinition     # required, hscaffold.model.module.rule.definition.definition; SERulePackRuleInvalidDefinition\n    model validator: entry.id and definition.id differ raises SERulePackRuleIdMismatch\n    @property id -> str            # entry.id\nPACKAGE hscaffold.model.module.rule.pack.rule.exception (file rule_pack_rule_exceptions.py): SEInvalidRulePackRuleException, SERulePackRuleIdMismatch, SERulePackRuleInvalidDefinition, SERulePackRuleInvalidEntry, SERulePackRuleInvalidPage",
    "done_when": "`uv run pytest tests/model/module/rule/pack -n 2`, `uv run ruff check src/hscaffold/model/module/rule/pack`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Every model is a pydantic BaseModel with extra=\"forbid\" and frozen=True. Every exception is built as (cause, action), and each base derives from SEInvalidModelException of hscaffold.core.exception.\n\nMODULE src/hscaffold/model/module/rule/pack/off/off.py\nclass RuleOff(BaseModel):\n    RULE_PATTERN: ClassVar[str] = r\"^([A-Z][A-Z0-9]*-[1-9][0-9]*|[a-z0-9]+(-[a-z0-9]+)*)$\"\n    rule: str      # required, stripped: a rule ID or the kebab-case name of a language pack's rule; else SERuleOffInvalidRule\n    reason: str    # required, stripped, never blank; else SERuleOffInvalidReason\nPACKAGE hscaffold.model.module.rule.pack.off.exception (file rule_off_exceptions.py): SEInvalidRuleOffException, SERuleOffInvalidReason, SERuleOffInvalidRule\n\nMODULE src/hscaffold/model/module/rule/pack/pack.py\nclass RulePack(BaseModel):\n    REGISTRY: ClassVar[str] = \"registry\"\n    NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"\n    name: str                          # required, kebab-case; SERulePackInvalidName\n    version: str                       # required, non-blank string; SERulePackInvalidVersion\n    source: str                        # required, one non-blank line: a Git address, a path or \"registry\"; SERulePackInvalidSource\n    signature: Optional[str] = None    # non-blank string or None; SERulePackInvalidSignature\n    rules: List[str] = []              # the IDs of the rules that are on, unique, each matching RuleOff.RULE_PATTERN, order kept; None gives []; SERulePackInvalidRules\n    off: List[RuleOff] = []            # the rules turned off, each rule once; None gives []; mappings are accepted; SERulePackInvalidOff\n    model validator: a rule in both rules and off raises SERulePackRuleOnAndOff\n    @property is_language -> bool      # source == REGISTRY\n    def reason_of(self, rule: str) -> Optional[str]\n    def to_data(self) -> Dict[str, JsonValue]   # the mapping written in harness.yaml, keys in field order, without signature when it is None\nPACKAGE hscaffold.model.module.rule.pack.exception (file rule_pack_exceptions.py): SEInvalidRulePackException, SERulePackInvalidName, SERulePackInvalidOff, SERulePackInvalidRules, SERulePackInvalidSignature, SERulePackInvalidSource, SERulePackInvalidVersion, SERulePackRuleOnAndOff\n\nMODULE src/hscaffold/model/module/rule/pack/backlog/backlog.py\nclass RuleBacklog(BaseModel):\n    rule: str                  # required, matches RuleEntry.ID_PATTERN; SERuleBacklogInvalidRule\n    files: List[str] = []      # project-relative POSIX paths, backslashes turned into /, no absolute path, drive letter or '..'; sorted and unique; None gives []; SERuleBacklogInvalidFiles\n    def shrunk(self, breaking: Sequence[str]) -> RuleBacklog       # keeps only the files that are also in breaking\n    def new_breaks(self, breaking: Sequence[str]) -> List[str]     # the files of breaking that are not in files, sorted\nPACKAGE hscaffold.model.module.rule.pack.backlog.exception (file rule_backlog_exceptions.py): SEInvalidRuleBacklogException, SERuleBacklogInvalidFiles, SERuleBacklogInvalidRule\n\nMODULE src/hscaffold/model/module/rule/pack/rule/rule.py\nclass RulePackRule(BaseModel):     # one rule read from a pack\n    entry: RuleEntry               # required, hscaffold.model.module.rule.entry.entry; SERulePackRuleInvalidEntry\n    page: str                      # required, the Markdown of the page, kept as given, never blank; SERulePackRuleInvalidPage\n    definition: RuleDefinition     # required, hscaffold.model.module.rule.definition.definition; SERulePackRuleInvalidDefinition\n    model validator: entry.id and definition.id differ raises SERulePackRuleIdMismatch\n    @property id -> str            # entry.id\nPACKAGE hscaffold.model.module.rule.pack.rule.exception (file rule_pack_rule_exceptions.py): SEInvalidRulePackRuleException, SERulePackRuleIdMismatch, SERulePackRuleInvalidDefinition, SERulePackRuleInvalidEntry, SERulePackRuleInvalidPage",
    "wave": 2
  },
  {
    "id": "K18",
    "title": "An index entry, a rule file and a registry rule that can be written and can leave",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/module/rule/index/index.py",
      "src/hscaffold/module/rule/index/page/page.py",
      "src/hscaffold/model/module/rule/registry/registry.py"
    ],
    "brief": "Add one method to each of three existing classes, on the interface pinned for this task, so that the tests of `tests/module/rule/index/` and `tests/model/module/rule/registry/` pass. AGENT.md wants every operation on one entity in its one class, so no new class is written.\n\nSpecifications: UC-F7-09, alternative flows 1 and 4 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md). Rules: AGENT.md (File shape, Logging).\n\n- `RuleIndexFile.without` takes the lines of the entry from `parse_entries` (`RuleEntry.line` is its first line, then its continuation lines), so that an index the reader refuses is refused here too.\n- `RulePageFile.render_definition` dumps the model by alias, without the keys that are `None`, and writes it with `yaml.safe_dump(..., sort_keys=False, allow_unicode=True)`. Update the class note that says a rule file is only read here.\n- `EnforcementRegistry.without_rule` returns a copy.\n\nNo rule text is logged, only paths, IDs and counts.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/index/index.py (existing class RuleIndexFile(RulesFlow), built as RuleIndexFile(root, console=None, pages=None, text=None, logger=None))\n    def without(self, text: str, rule_id: str, source: str) -> str\n        # the text of the index without the entry of rule_id and its continuation lines, every other line unchanged; the text itself when the entry is absent; SERuleIndexMalformedError when the index is malformed. It writes nothing.\n\nMODULE src/hscaffold/module/rule/index/page/page.py (existing class RulePageFile, built as RulePageFile(text=None, logger=None))\n    def render_definition(self, definition: RuleDefinition) -> str\n        # the YAML of the rule file: keys in field order, kebab-case where the models use it, keys whose value is None left out, one final line end. read_definition reads it back to an equal definition. It writes nothing.\n\nMODULE src/hscaffold/model/module/rule/registry/registry.py (existing class EnforcementRegistry: rules: Dict[str, List[Enforcer]])\n    def without_rule(self, rule_id: str) -> EnforcementRegistry\n        # a copy without the key rule_id, an equal copy when it is absent",
    "done_when": "`uv run pytest tests/module/rule/index tests/model/module/rule/registry -n 2`, `uv run ruff check src/hscaffold/module/rule/index src/hscaffold/model/module/rule/registry`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "MODULE src/hscaffold/module/rule/index/index.py (existing class RuleIndexFile(RulesFlow), built as RuleIndexFile(root, console=None, pages=None, text=None, logger=None))\n    def without(self, text: str, rule_id: str, source: str) -> str\n        # the text of the index without the entry of rule_id and its continuation lines, every other line unchanged; the text itself when the entry is absent; SERuleIndexMalformedError when the index is malformed. It writes nothing.\n\nMODULE src/hscaffold/module/rule/index/page/page.py (existing class RulePageFile, built as RulePageFile(text=None, logger=None))\n    def render_definition(self, definition: RuleDefinition) -> str\n        # the YAML of the rule file: keys in field order, kebab-case where the models use it, keys whose value is None left out, one final line end. read_definition reads it back to an equal definition. It writes nothing.\n\nMODULE src/hscaffold/model/module/rule/registry/registry.py (existing class EnforcementRegistry: rules: Dict[str, List[Enforcer]])\n    def without_rule(self, rule_id: str) -> EnforcementRegistry\n        # a copy without the key rule_id, an equal copy when it is absent",
    "wave": 2
  },
  {
    "id": "K19",
    "title": "The errors of the rule packs",
    "agent": "implementer",
    "depends_on": [
      "K10"
    ],
    "files": [
      "src/hscaffold/module/rule/pack/__init__.py",
      "src/hscaffold/module/rule/pack/exception/__init__.py",
      "src/hscaffold/module/rule/pack/exception/rule_pack_errors.py"
    ],
    "brief": "Create the package `hscaffold.module.rule.pack` (an empty `__init__.py`) and its error family, on the interface pinned for this task, so that `tests/module/rule/pack/exception/` passes. Take `src/hscaffold/module/rule/exception/rule_errors.py` as the pattern, docstrings included.\n\nSpecifications: UC-F7-09, error flows (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), repository layout (docs/specs/03-technical/repository-layout.md). Rules: AGENT.md (Exceptions).\n\nInterface (the tests and the code meet on it): PACKAGE hscaffold.module.rule.pack.exception (file src/hscaffold/module/rule/pack/exception/rule_pack_errors.py, re-exported by its __init__.py through a sorted __all__)\nclass SERulePackError(SERuleError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE      # SERuleError of hscaffold.module.rule.exception, built as (cause, action)\nThen, sorted by name, each a direct subclass of SERulePackError with its own EXIT_CODE:\n    SERulePackAlreadyAddedError      ExitCode.USAGE     # a pack or a language of that name is already in the project\n    SERulePackBacklogUnreadableError ExitCode.FAILURE   # a backlog file cannot be read\n    SERulePackContentInvalidError    ExitCode.FAILURE   # the pack's index, a page, a rule file or an example is absent or invalid\n    SERulePackRuleAmbiguousError     ExitCode.USAGE     # several language packs have a rule of that name\n    SERulePackRuleTakenError         ExitCode.FAILURE   # the project already has a rule with an ID of the pack\n    SERulePackRuleUnknownError       ExitCode.USAGE     # no pack of the project has that rule\n    SERulePackUnknownError           ExitCode.USAGE     # no pack of that name was added\n    SERulePackUnprovedError          ExitCode.FAILURE   # a rule of the pack does not prove itself on its examples",
    "done_when": "`uv run pytest tests/module/rule/pack/exception -n 2`, `uv run ruff check src/hscaffold/module/rule/pack`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "PACKAGE hscaffold.module.rule.pack.exception (file src/hscaffold/module/rule/pack/exception/rule_pack_errors.py, re-exported by its __init__.py through a sorted __all__)\nclass SERulePackError(SERuleError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE      # SERuleError of hscaffold.module.rule.exception, built as (cause, action)\nThen, sorted by name, each a direct subclass of SERulePackError with its own EXIT_CODE:\n    SERulePackAlreadyAddedError      ExitCode.USAGE     # a pack or a language of that name is already in the project\n    SERulePackBacklogUnreadableError ExitCode.FAILURE   # a backlog file cannot be read\n    SERulePackContentInvalidError    ExitCode.FAILURE   # the pack's index, a page, a rule file or an example is absent or invalid\n    SERulePackRuleAmbiguousError     ExitCode.USAGE     # several language packs have a rule of that name\n    SERulePackRuleTakenError         ExitCode.FAILURE   # the project already has a rule with an ID of the pack\n    SERulePackRuleUnknownError       ExitCode.USAGE     # no pack of the project has that rule\n    SERulePackUnknownError           ExitCode.USAGE     # no pack of that name was added\n    SERulePackUnprovedError          ExitCode.FAILURE   # a rule of the pack does not prove itself on its examples",
    "wave": 2
  },
  {
    "id": "K16",
    "title": "The keys rules.packs, rules.dir and rules.start-severity",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K15"
    ],
    "files": [
      "src/hscaffold/model/core/config/rule/config.py",
      "src/hscaffold/model/core/config/rule/exception/__init__.py",
      "src/hscaffold/model/core/config/rule/exception/rules_config_exceptions.py"
    ],
    "brief": "Add the three optional keys to `RulesConfig`, on the interface pinned for this task, so that `tests/model/core/config/rule/test_packs.py` passes and `tests/model/core/config/rule/test_config.py` keeps passing unchanged.\n\nSpecifications: I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Rules: AGENT.md (Pydantic models).\n\nD47: a harness.yaml written today reads, dumps and is written back with the same keys. So each new key is `None` while it is unset, and a dump leaves it out then. A wrap `@model_serializer` that drops these three keys when they are `None`, under both their names (`start-severity` and `start_severity`), does it. The dump of the whole `HarnessConfig` must be unchanged too. Reuse `UNSAFE_PATH` for `dir`. Keep the class docstring's `Attributes:` complete. Check with a search that nothing else compares the keys of this section.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/model/core/config/rule/config.py (existing RulesConfig(HarnessSection), frozen, unknown keys refused, snake_case fields read and written under kebab-case keys)\n    DIR_DEFAULT: ClassVar[str] = \".harness/rules\"\n    packs: Optional[List[RulePack]] = None              # key packs\n    dir: Optional[str] = None                           # key dir\n    start_severity: Optional[RuleSeverity] = None       # key start-severity, RuleSeverity of hscaffold.model.module.rule.enums\n    validate_packs: None stays None; a list of RulePack or mappings gives RulePack objects; anything else, an invalid pack or two packs of one name raises SERulesConfigInvalidPacks\n    validate_dir: None stays None; the same checks as index_path, raises SERulesConfigInvalidDir\n    validate_start_severity: None stays None; 'warning' or 'error', else SERulesConfigInvalidStartSeverity\n    A dump, by alias or by name, leaves out each of these three keys while it is None. Every other key is dumped as today.\n    @property rules_dir -> str                          # dir, or DIR_DEFAULT\n    @property starting_severity -> RuleSeverity         # start_severity, or RuleSeverity.WARNING\n    def pack(self, name: str) -> Optional[RulePack]\n    def off_rules(self, language: str) -> List[str]     # the rules turned off in the pack of that name whose is_language is True, else []\nPACKAGE hscaffold.model.core.config.rule.exception gains SERulesConfigInvalidDir, SERulesConfigInvalidPacks and SERulesConfigInvalidStartSeverity, each a subclass of SEInvalidRulesConfigException built as (cause, action).\n\nUSED, MODULE hscaffold.model.module.rule.pack.pack\nclass RulePack(BaseModel): name: str; version: str; source: str (\"registry\" for a language pack); signature: Optional[str] = None; rules: List[str] = []; off: List[RuleOff] = []; property is_language -> bool; to_data() -> Dict[str, JsonValue]\nUSED, MODULE hscaffold.model.module.rule.pack.off.off\nclass RuleOff(BaseModel): rule: str; reason: str",
    "done_when": "`uv run pytest tests/model/core/config -n 2`, `uv run pytest tests/core/config -n 2`, `uv run ruff check src/hscaffold/model/core/config/rule`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "MODULE src/hscaffold/model/core/config/rule/config.py (existing RulesConfig(HarnessSection), frozen, unknown keys refused, snake_case fields read and written under kebab-case keys)\n    DIR_DEFAULT: ClassVar[str] = \".harness/rules\"\n    packs: Optional[List[RulePack]] = None              # key packs\n    dir: Optional[str] = None                           # key dir\n    start_severity: Optional[RuleSeverity] = None       # key start-severity, RuleSeverity of hscaffold.model.module.rule.enums\n    validate_packs: None stays None; a list of RulePack or mappings gives RulePack objects; anything else, an invalid pack or two packs of one name raises SERulesConfigInvalidPacks\n    validate_dir: None stays None; the same checks as index_path, raises SERulesConfigInvalidDir\n    validate_start_severity: None stays None; 'warning' or 'error', else SERulesConfigInvalidStartSeverity\n    A dump, by alias or by name, leaves out each of these three keys while it is None. Every other key is dumped as today.\n    @property rules_dir -> str                          # dir, or DIR_DEFAULT\n    @property starting_severity -> RuleSeverity         # start_severity, or RuleSeverity.WARNING\n    def pack(self, name: str) -> Optional[RulePack]\n    def off_rules(self, language: str) -> List[str]     # the rules turned off in the pack of that name whose is_language is True, else []\nPACKAGE hscaffold.model.core.config.rule.exception gains SERulesConfigInvalidDir, SERulesConfigInvalidPacks and SERulesConfigInvalidStartSeverity, each a subclass of SEInvalidRulesConfigException built as (cause, action).\n\nUSED, MODULE hscaffold.model.module.rule.pack.pack\nclass RulePack(BaseModel): name: str; version: str; source: str (\"registry\" for a language pack); signature: Optional[str] = None; rules: List[str] = []; off: List[RuleOff] = []; property is_language -> bool; to_data() -> Dict[str, JsonValue]\nUSED, MODULE hscaffold.model.module.rule.pack.off.off\nclass RuleOff(BaseModel): rule: str; reason: str",
    "wave": 3
  },
  {
    "id": "K17",
    "title": "The scope match, the new finding kinds and the backlogs of the report",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K15"
    ],
    "files": [
      "src/hscaffold/model/module/rule/scope/scope.py",
      "src/hscaffold/model/module/rule/enums.py",
      "src/hscaffold/model/module/rule/report/report.py",
      "src/hscaffold/model/module/rule/report/exception/__init__.py",
      "src/hscaffold/model/module/rule/report/exception/rule_report_exceptions.py"
    ],
    "brief": "Add `RuleScope.covers`, four members of `FindingKind` and the field `backlogs` of `RuleReport`, on the interface pinned for this task, so that the tests of `tests/model/module/rule/scope/`, `tests/model/module/rule/report/` and `tests/model/module/rule/test_enums.py` pass.\n\nSpecifications: E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md). Rules: AGENT.md (Pydantic models, Data and enums).\n\nThe package supports Python 3.11, so translate the globs to a regular expression by hand. Keep every docstring's `Attributes:` complete and the members of the enum sorted by name. Before adding the members, search for code that matches on every member of `FindingKind`.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/model/module/rule/scope/scope.py (existing class RuleScope: paths: List[str] globs, default [\"**\"]; languages: List[str])\n    def covers(self, path: str) -> bool\n        # True when one glob of paths matches the whole project-relative POSIX path. `**` is any number of segments, none included (`src/**` needs at least one segment after src); `*` and `?` never match a slash; [abc] is a character class; case-sensitive. Languages are not judged here. It works on Python 3.11, so it does not use PurePath.full_match.\n\nMODULE src/hscaffold/model/module/rule/enums.py (existing FindingKind), four new members, the members staying sorted by name, none of them a question:\n    BACKLOG_OPEN = \"backlog-open\"            # a file left in the backlog of a rule that is an error\n    PACK_INVALID = \"pack-invalid\"            # a chosen rule pack whose pin, stored copy or engine range is not valid\n    RULE_BROKEN = \"rule-broken\"              # a file outside the backlog breaks the rule\n    RULE_OFF_PRESENT = \"rule-off-present\"    # a rule turned off still has its page, entry or enforcer\n\nMODULE src/hscaffold/model/module/rule/report/report.py (existing class RuleReport, extra=\"forbid\", frozen=True)\n    backlogs: List[RuleBacklog] = []         # the backlog of each rule that has one, after the check\n    validate_backlogs: None gives []; a list of RuleBacklog or valid mappings; anything else raises SERuleReportInvalidBacklogs\n    def backlog_of(self, rule_id: str) -> Optional[RuleBacklog]\n    passed is unchanged: True when findings is empty\nPACKAGE hscaffold.model.module.rule.report.exception gains SERuleReportInvalidBacklogs(SEInvalidRuleReportException), built as (cause, action).\n\nUSED, MODULE hscaffold.model.module.rule.pack.backlog.backlog\nclass RuleBacklog(BaseModel): rule: str (a rule ID, required); files: List[str] = [] (project-relative POSIX paths, sorted and unique)",
    "done_when": "`uv run pytest tests/model/module/rule -n 2`, `uv run ruff check src/hscaffold/model/module/rule`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "MODULE src/hscaffold/model/module/rule/scope/scope.py (existing class RuleScope: paths: List[str] globs, default [\"**\"]; languages: List[str])\n    def covers(self, path: str) -> bool\n        # True when one glob of paths matches the whole project-relative POSIX path. `**` is any number of segments, none included (`src/**` needs at least one segment after src); `*` and `?` never match a slash; [abc] is a character class; case-sensitive. Languages are not judged here. It works on Python 3.11, so it does not use PurePath.full_match.\n\nMODULE src/hscaffold/model/module/rule/enums.py (existing FindingKind), four new members, the members staying sorted by name, none of them a question:\n    BACKLOG_OPEN = \"backlog-open\"            # a file left in the backlog of a rule that is an error\n    PACK_INVALID = \"pack-invalid\"            # a chosen rule pack whose pin, stored copy or engine range is not valid\n    RULE_BROKEN = \"rule-broken\"              # a file outside the backlog breaks the rule\n    RULE_OFF_PRESENT = \"rule-off-present\"    # a rule turned off still has its page, entry or enforcer\n\nMODULE src/hscaffold/model/module/rule/report/report.py (existing class RuleReport, extra=\"forbid\", frozen=True)\n    backlogs: List[RuleBacklog] = []         # the backlog of each rule that has one, after the check\n    validate_backlogs: None gives []; a list of RuleBacklog or valid mappings; anything else raises SERuleReportInvalidBacklogs\n    def backlog_of(self, rule_id: str) -> Optional[RuleBacklog]\n    passed is unchanged: True when findings is empty\nPACKAGE hscaffold.model.module.rule.report.exception gains SERuleReportInvalidBacklogs(SEInvalidRuleReportException), built as (cause, action).\n\nUSED, MODULE hscaffold.model.module.rule.pack.backlog.backlog\nclass RuleBacklog(BaseModel): rule: str (a rule ID, required); files: List[str] = [] (project-relative POSIX paths, sorted and unique)",
    "wave": 3
  },
  {
    "id": "K20",
    "title": "The reading, the relocation and the proof of a pack's rules",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K15",
      "K18",
      "K19"
    ],
    "files": [
      "src/hscaffold/module/rule/pack/content/__init__.py",
      "src/hscaffold/module/rule/pack/content/content.py"
    ],
    "brief": "Write `RulePackContent`, on the interface pinned for this task, so that `tests/module/rule/pack/content/` passes.\n\nSpecifications: BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), UC-F7-09, steps 2 and 3 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md). Rules: AGENT.md (Logging, Messages).\n\n- Read the index, the pages and the rule files with the existing `RuleIndexFile` and `RulePageFile`, and wrap what they raise in `SERulePackContentInvalidError`, the cause kept.\n- The proof is the existing `RuleEnforcer.prove`, on a `RuleReport` built with the entries and the definitions: do not write a second proof. `RuleReport` wants a non-empty `registry_path`, and `prove` a `RulesConfig`, whose defaults are right here.\n- In `located`, replace a path in a command line only as a whole word: no letter, digit, `_`, `.`, `/` or `-` touches it, but for one leading `./`.\n- Nothing is written. No text of a rule or a file is logged.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/content/content.py\nclass RulePackContent:\n    INDEX: ClassVar[str] = \"index.md\"\n    PAGES: ClassVar[str] = \"pages\"\n    MANIFEST: ClassVar[str] = \"hscaffold-pack.yaml\"\n    def __init__(self, enforcer: Optional[RuleEnforcer] = None, pages: Optional[RulePageFile] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def payload(self, files: Sequence[str]) -> List[str]\n        # the files of a pack (POSIX paths relative to its root) that a project receives: all but MANIFEST, INDEX and what is below PAGES, sorted\n    def read(self, folder: Path, files: Sequence[str]) -> List[RulePackRule]\n        # one rule per entry of index.md, in its order, with the text of pages/<ID>.md and the definition of pages/<ID>.yaml\n        # raises SERulePackContentInvalidError, naming the rule or the file, when index.md is absent, malformed or empty, an entry is retired, a page is absent or lacks a part, a rule file is absent or invalid, or an example or an enforcer path is not in files\n    def located(self, rule: RulePackRule, payload: Sequence[str], prefix: str, severity: Optional[RuleSeverity] = None) -> RulePackRule\n        # a copy whose definition names each file of payload below prefix (a project-relative POSIX folder): examples.broken, examples.clean, the path of an enforcer, and each whole occurrence of such a path in the line of a command, with or without './' before it. severity replaces the severity when given. Entry and page are unchanged.\n    async def unproved(self, root: Path, rules: Sequence[RulePackRule]) -> List[RuleFinding]\n        # the findings of RuleEnforcer.prove for the located rules, run from root, and one ENFORCER_UNRUNNABLE finding for a rule with no provable enforcer. Empty when every rule proves itself.\n\nPACKAGE hscaffold.module.rule.pack.exception: SERulePackContentInvalidError(SERulePackError), built as (cause, action)\n\nUSED, MODULE hscaffold.model.module.rule.pack.rule.rule\nclass RulePackRule(BaseModel): entry: RuleEntry; page: str; definition: RuleDefinition; property id -> str\nUSED, existing: RuleEnforcer (hscaffold.module.rule.enforcer.enforcer) with async prove(root, settings: RulesConfig, report: RuleReport) -> RuleReport; RulePageFile (hscaffold.module.rule.index.page.page); RuleIndexFile.parse_entries(text, source) (hscaffold.module.rule.index.index); RuleFinding(kind, rule_id, subject, file, line); RuleSeverity and FindingKind (hscaffold.model.module.rule.enums)",
    "done_when": "`uv run pytest tests/module/rule/pack/content -n 2`, `uv run ruff check src/hscaffold/module/rule/pack/content`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "MODULE src/hscaffold/module/rule/pack/content/content.py\nclass RulePackContent:\n    INDEX: ClassVar[str] = \"index.md\"\n    PAGES: ClassVar[str] = \"pages\"\n    MANIFEST: ClassVar[str] = \"hscaffold-pack.yaml\"\n    def __init__(self, enforcer: Optional[RuleEnforcer] = None, pages: Optional[RulePageFile] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def payload(self, files: Sequence[str]) -> List[str]\n        # the files of a pack (POSIX paths relative to its root) that a project receives: all but MANIFEST, INDEX and what is below PAGES, sorted\n    def read(self, folder: Path, files: Sequence[str]) -> List[RulePackRule]\n        # one rule per entry of index.md, in its order, with the text of pages/<ID>.md and the definition of pages/<ID>.yaml\n        # raises SERulePackContentInvalidError, naming the rule or the file, when index.md is absent, malformed or empty, an entry is retired, a page is absent or lacks a part, a rule file is absent or invalid, or an example or an enforcer path is not in files\n    def located(self, rule: RulePackRule, payload: Sequence[str], prefix: str, severity: Optional[RuleSeverity] = None) -> RulePackRule\n        # a copy whose definition names each file of payload below prefix (a project-relative POSIX folder): examples.broken, examples.clean, the path of an enforcer, and each whole occurrence of such a path in the line of a command, with or without './' before it. severity replaces the severity when given. Entry and page are unchanged.\n    async def unproved(self, root: Path, rules: Sequence[RulePackRule]) -> List[RuleFinding]\n        # the findings of RuleEnforcer.prove for the located rules, run from root, and one ENFORCER_UNRUNNABLE finding for a rule with no provable enforcer. Empty when every rule proves itself.\n\nPACKAGE hscaffold.module.rule.pack.exception: SERulePackContentInvalidError(SERulePackError), built as (cause, action)\n\nUSED, MODULE hscaffold.model.module.rule.pack.rule.rule\nclass RulePackRule(BaseModel): entry: RuleEntry; page: str; definition: RuleDefinition; property id -> str\nUSED, existing: RuleEnforcer (hscaffold.module.rule.enforcer.enforcer) with async prove(root, settings: RulesConfig, report: RuleReport) -> RuleReport; RulePageFile (hscaffold.module.rule.index.page.page); RuleIndexFile.parse_entries(text, source) (hscaffold.module.rule.index.index); RuleFinding(kind, rule_id, subject, file, line); RuleSeverity and FindingKind (hscaffold.model.module.rule.enums)",
    "wave": 3
  },
  {
    "id": "K21",
    "title": "The backlog of a rule: listed, judged and only ever shrunk",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K16",
      "K17",
      "K19"
    ],
    "files": [
      "src/hscaffold/module/rule/pack/backlog/__init__.py",
      "src/hscaffold/module/rule/pack/backlog/backlog.py"
    ],
    "brief": "Write `RuleBacklogFile`, on the interface pinned for this task, so that `tests/module/rule/pack/backlog/` passes.\n\nSpecifications: BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), UC-F7-09, step 4 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Rules: AGENT.md (Lifecycle, Logging, async methods after the sync ones).\n\n- The backlog only shrinks: `review` writes `RuleBacklog.shrunk`, never a file added.\n- Only an `AsyncRunnable` built by a factory may start a process: run Git through the existing `EnforcerCommandRunFactory` (`src/hscaffold/module/rule/enforcer/command/factory/factory.py`). Read how its run captures and decodes the output first; when Git is absent, fails, or its output cannot be trusted, walk the folders instead and log a `WARNING`.\n- `review` lists the files of the project at most once per call, and not at all when no rule has a backlog, so that today's check costs nothing more.\n- A file that is not UTF-8 is skipped for a `pattern` enforcer with a `DEBUG` line. Paths are POSIX on every system.\n- No file text is logged.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/backlog/backlog.py\nclass RuleBacklogFile:\n    FOLDER: ClassVar[str] = \"backlogs\"\n    LEFT_OUT: ClassVar[Tuple[str, ...]] = (\".git\", \".hscaffold\")\n    def __init__(self, root: Path, enforcer: Optional[RuleEnforcer] = None, text: Optional[TextFile] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n    def path(self, settings: RulesConfig, rule_id: str) -> Path          # <root>/<settings.rules_dir>/backlogs/<rule_id>.yaml\n    def read(self, settings: RulesConfig, rule_id: str) -> Optional[RuleBacklog]   # None when the file is absent; SERulePackBacklogUnreadableError when it is unreadable, invalid or holds another rule\n    def render(self, backlog: RuleBacklog) -> str                        # YAML with the keys rule and files, one final line end\n    def in_scope(self, config: HarnessConfig, scope: RuleScope, files: Sequence[str]) -> List[str]\n        # the files scope.covers, kept when scope.languages is empty or the file has an extension of one of these languages among the language packs of the project (PackSet.packs(config), describe().id and .extensions)\n    async def project_files(self, config: HarnessConfig) -> List[str]\n        # project-relative POSIX paths of the regular files, sorted: `git ls-files --cached --others --exclude-standard -z` run from root through EnforcerCommandRunFactory, or a walk of the folders when Git cannot answer. LEFT_OUT, the folder rules_dir and the folder pages_dir are left out, and so are files that do not exist and symbolic links.\n    async def breaking(self, definition: RuleDefinition, files: Sequence[str]) -> List[str]\n        # the files for which one provable enforcer fails, sorted. A file that is not UTF-8 text is skipped for a pattern enforcer. Raises SERuleEnforcerRunError when a command cannot run.\n    async def review(self, config: HarnessConfig, report: RuleReport) -> RuleReport\n        # for each entry of the report that is not retired, has a definition and has a backlog file: judge the files in its scope, write the shrunk backlog when it changed, add it to report.backlogs, and add these findings, each with rule_id, subject and file set to the path:\n        #   RULE_BROKEN for each file that breaks the rule outside the backlog, whatever the severity\n        #   BACKLOG_OPEN for each file left in the backlog when the severity of the definition is ERROR\n        #   ENFORCER_UNRUNNABLE, subject the enforcer's error type, when a command cannot run; the backlog is then left as it was\n        # A report with no such rule comes back equal, and the files of the project are not listed.\n\nPACKAGE hscaffold.module.rule.pack.exception: SERulePackBacklogUnreadableError(SERulePackError), built as (cause, action)\n\nUSED, MODULE hscaffold.model.core.config.rule.config: RulesConfig with rules_dir -> str, pages_dir: str; config.rules is Optional, RulesConfig() standing for None\nUSED, MODULE hscaffold.model.module.rule.pack.backlog.backlog: class RuleBacklog(BaseModel): rule: str; files: List[str]; shrunk(breaking) -> RuleBacklog; new_breaks(breaking) -> List[str]\nUSED, RuleScope.covers(path: str) -> bool (hscaffold.model.module.rule.scope.scope); RuleReport.backlogs: List[RuleBacklog] and backlog_of(rule_id) (hscaffold.model.module.rule.report.report); FindingKind.BACKLOG_OPEN, RULE_BROKEN, ENFORCER_UNRUNNABLE (hscaffold.model.module.rule.enums)\nUSED, existing: RuleEnforcer.judge(enforcer, root, relative) -> EnforcerOutcome(failed, files) (async, hscaffold.module.rule.enforcer.enforcer); PackSet (hscaffold.module.setup.generation.pack.set); EnforcerCommandRunFactory(arguments, cwd, environment).create() (hscaffold.module.rule.enforcer.command.factory.factory); SERuleEnforcerRunError (hscaffold.module.rule.exception)",
    "done_when": "`uv run pytest tests/module/rule/pack/backlog -n 2`, `uv run ruff check src/hscaffold/module/rule/pack/backlog`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "MODULE src/hscaffold/module/rule/pack/backlog/backlog.py\nclass RuleBacklogFile:\n    FOLDER: ClassVar[str] = \"backlogs\"\n    LEFT_OUT: ClassVar[Tuple[str, ...]] = (\".git\", \".hscaffold\")\n    def __init__(self, root: Path, enforcer: Optional[RuleEnforcer] = None, text: Optional[TextFile] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n    def path(self, settings: RulesConfig, rule_id: str) -> Path          # <root>/<settings.rules_dir>/backlogs/<rule_id>.yaml\n    def read(self, settings: RulesConfig, rule_id: str) -> Optional[RuleBacklog]   # None when the file is absent; SERulePackBacklogUnreadableError when it is unreadable, invalid or holds another rule\n    def render(self, backlog: RuleBacklog) -> str                        # YAML with the keys rule and files, one final line end\n    def in_scope(self, config: HarnessConfig, scope: RuleScope, files: Sequence[str]) -> List[str]\n        # the files scope.covers, kept when scope.languages is empty or the file has an extension of one of these languages among the language packs of the project (PackSet.packs(config), describe().id and .extensions)\n    async def project_files(self, config: HarnessConfig) -> List[str]\n        # project-relative POSIX paths of the regular files, sorted: `git ls-files --cached --others --exclude-standard -z` run from root through EnforcerCommandRunFactory, or a walk of the folders when Git cannot answer. LEFT_OUT, the folder rules_dir and the folder pages_dir are left out, and so are files that do not exist and symbolic links.\n    async def breaking(self, definition: RuleDefinition, files: Sequence[str]) -> List[str]\n        # the files for which one provable enforcer fails, sorted. A file that is not UTF-8 text is skipped for a pattern enforcer. Raises SERuleEnforcerRunError when a command cannot run.\n    async def review(self, config: HarnessConfig, report: RuleReport) -> RuleReport\n        # for each entry of the report that is not retired, has a definition and has a backlog file: judge the files in its scope, write the shrunk backlog when it changed, add it to report.backlogs, and add these findings, each with rule_id, subject and file set to the path:\n        #   RULE_BROKEN for each file that breaks the rule outside the backlog, whatever the severity\n        #   BACKLOG_OPEN for each file left in the backlog when the severity of the definition is ERROR\n        #   ENFORCER_UNRUNNABLE, subject the enforcer's error type, when a command cannot run; the backlog is then left as it was\n        # A report with no such rule comes back equal, and the files of the project are not listed.\n\nPACKAGE hscaffold.module.rule.pack.exception: SERulePackBacklogUnreadableError(SERulePackError), built as (cause, action)\n\nUSED, MODULE hscaffold.model.core.config.rule.config: RulesConfig with rules_dir -> str, pages_dir: str; config.rules is Optional, RulesConfig() standing for None\nUSED, MODULE hscaffold.model.module.rule.pack.backlog.backlog: class RuleBacklog(BaseModel): rule: str; files: List[str]; shrunk(breaking) -> RuleBacklog; new_breaks(breaking) -> List[str]\nUSED, RuleScope.covers(path: str) -> bool (hscaffold.model.module.rule.scope.scope); RuleReport.backlogs: List[RuleBacklog] and backlog_of(rule_id) (hscaffold.model.module.rule.report.report); FindingKind.BACKLOG_OPEN, RULE_BROKEN, ENFORCER_UNRUNNABLE (hscaffold.model.module.rule.enums)\nUSED, existing: RuleEnforcer.judge(enforcer, root, relative) -> EnforcerOutcome(failed, files) (async, hscaffold.module.rule.enforcer.enforcer); PackSet (hscaffold.module.setup.generation.pack.set); EnforcerCommandRunFactory(arguments, cwd, environment).create() (hscaffold.module.rule.enforcer.command.factory.factory); SERuleEnforcerRunError (hscaffold.module.rule.exception)",
    "wave": 4
  },
  {
    "id": "K23",
    "title": "A language pack's rule turned off, in the rendered rules and in the project's files",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K16",
      "K19"
    ],
    "files": [
      "src/hscaffold/module/rule/pack/language/__init__.py",
      "src/hscaffold/module/rule/pack/language/language.py",
      "src/hscaffold/module/rule/render/render.py"
    ],
    "brief": "Write `LanguageRuleFiles`, and make `RuleRender` leave out the rules of a language pack that `rules.packs` turns off, on the interface pinned for this task, so that `tests/module/rule/pack/language/` and `tests/module/rule/render/` pass.\n\nSpecifications: BR-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), UC-F7-09 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md). Rules: AGENT.md (Logging).\n\n- The convention suite of a generated project finds its rules by listing the scanner files it holds (`src/hscaffold/conf/templates/pack/python/convention/catalog/catalog.py.tpl`), so deleting the scanner file of a rule turns that rule off and leaves the suite working. The broken fixture of the rule may stay.\n- In `RuleRender._pack_lines`, `config.rules` may be `None`: the lines are then today's, byte for byte.\n- Change no language pack and no template: those files belong to another ticket.\n- Take the manifest's model as it is, with a copy whose `files` lack the removed paths, and save it with `ManifestFile`.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/language/language.py\nclass LanguageRuleFiles:\n    SEPARATOR: ClassVar[str] = \":\"\n    def __init__(self, root: Path, packs: Optional[PackSet] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def find(self, config: HarnessConfig, rule: str) -> Optional[Tuple[str, str]]\n        # (language pack ID, rule name) for a rule name or the key \"<pack>:<rule>\" of a language of the configuration; None when no language pack has it; SERulePackRuleAmbiguousError when several have it and no pack is named\n    def paths(self, config: HarnessConfig, language: str, rule: str) -> List[Path]\n        # the enforcer files PackRule.enforcers names, in each folder of PackSet.folders(config, pack), then the manifest of the project\n    def remove(self, config: HarnessConfig, language: str, rule: str) -> List[str]\n        # deletes the enforcer files that no other rule of the pack names and takes their entries out of the project's manifest; gives the project-relative POSIX paths deleted, sorted. An absent file or manifest is ignored.\nPACKAGE hscaffold.module.rule.pack.exception: SERulePackRuleAmbiguousError(SERulePackError), built as (cause, action)\n\nMODULE src/hscaffold/module/rule/render/render.py (existing class RuleRender)\n    lines(config, project_root) leaves out each rule of a language pack that config.rules.off_rules(<pack ID>) names. With no rules section, or no rules.packs, the lines are today's.\n\nUSED, MODULE hscaffold.model.core.config.rule.config: RulesConfig.packs: Optional[List[RulePack]]; off_rules(language: str) -> List[str], the rules turned off in the pack of that name whose source is \"registry\", else []\nUSED in harness.yaml: rules: {packs: [{name: python, version: '1.0.0', source: registry, off: [{rule: one-class-per-file, reason: Generated code.}]}]}\nUSED, existing: PackSet (hscaffold.module.setup.generation.pack.set) with packs(config), folders(config, pack); PackRule(name, statement, enforcers: List[str]) (hscaffold.model.extension.pack.rule.rule); ManifestFile (hscaffold.engine.managed.file.manifest.manifest) with location(scope_root) -> Path, read(scope_root) -> Optional[Manifest], save(manifest, path) -> bool",
    "done_when": "`uv run pytest tests/module/rule/pack/language tests/module/rule/render -n 2`, `uv run ruff check src/hscaffold/module/rule/pack/language src/hscaffold/module/rule/render`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "MODULE src/hscaffold/module/rule/pack/language/language.py\nclass LanguageRuleFiles:\n    SEPARATOR: ClassVar[str] = \":\"\n    def __init__(self, root: Path, packs: Optional[PackSet] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def find(self, config: HarnessConfig, rule: str) -> Optional[Tuple[str, str]]\n        # (language pack ID, rule name) for a rule name or the key \"<pack>:<rule>\" of a language of the configuration; None when no language pack has it; SERulePackRuleAmbiguousError when several have it and no pack is named\n    def paths(self, config: HarnessConfig, language: str, rule: str) -> List[Path]\n        # the enforcer files PackRule.enforcers names, in each folder of PackSet.folders(config, pack), then the manifest of the project\n    def remove(self, config: HarnessConfig, language: str, rule: str) -> List[str]\n        # deletes the enforcer files that no other rule of the pack names and takes their entries out of the project's manifest; gives the project-relative POSIX paths deleted, sorted. An absent file or manifest is ignored.\nPACKAGE hscaffold.module.rule.pack.exception: SERulePackRuleAmbiguousError(SERulePackError), built as (cause, action)\n\nMODULE src/hscaffold/module/rule/render/render.py (existing class RuleRender)\n    lines(config, project_root) leaves out each rule of a language pack that config.rules.off_rules(<pack ID>) names. With no rules section, or no rules.packs, the lines are today's.\n\nUSED, MODULE hscaffold.model.core.config.rule.config: RulesConfig.packs: Optional[List[RulePack]]; off_rules(language: str) -> List[str], the rules turned off in the pack of that name whose source is \"registry\", else []\nUSED in harness.yaml: rules: {packs: [{name: python, version: '1.0.0', source: registry, off: [{rule: one-class-per-file, reason: Generated code.}]}]}\nUSED, existing: PackSet (hscaffold.module.setup.generation.pack.set) with packs(config), folders(config, pack); PackRule(name, statement, enforcers: List[str]) (hscaffold.model.extension.pack.rule.rule); ManifestFile (hscaffold.engine.managed.file.manifest.manifest) with location(scope_root) -> Path, read(scope_root) -> Optional[Manifest], save(manifest, path) -> bool",
    "wave": 4
  },
  {
    "id": "K28",
    "title": "README of the configuration models",
    "agent": "doc-writer",
    "depends_on": [
      "K16"
    ],
    "files": [
      "src/hscaffold/model/core/config/README.md",
      "src/hscaffold/model/core/config/.graphify/"
    ],
    "brief": "Update `src/hscaffold/model/core/config/README.md` for the three optional keys of the `rules` section: `rules.packs` (the packs a project chose and the rules turned off with their reason), `rules.dir` (where a pack's files and the backlogs are kept, `.harness/rules` by default) and `rules.start-severity` (`warning` by default, for a rule added to existing code). Say that a harness.yaml without them reads and is written as before. Read `src/hscaffold/model/core/config/rule/config.py` first, and write only what the code does.\n\nSpecifications: I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Rules: TKT-29 (docs/harness/rules/tkt-29.md), the `readme` skill, plain British English, no em dash. Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/core/config`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` prints nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K29",
    "title": "README of the rule models",
    "agent": "doc-writer",
    "depends_on": [
      "K15",
      "K17",
      "K18"
    ],
    "files": [
      "src/hscaffold/model/module/rule/README.md",
      "src/hscaffold/model/module/rule/.graphify/"
    ],
    "brief": "Update `src/hscaffold/model/module/rule/README.md` for the models of `src/hscaffold/model/module/rule/pack/` (`RulePack`, `RuleOff`, `RuleBacklog`, `RulePackRule`), the method `RuleScope.covers`, the four new finding kinds (`backlog-open`, `pack-invalid`, `rule-broken`, `rule-off-present`), the backlogs of `RuleReport` and `EnforcementRegistry.without_rule`. Explain why a backlog only shrinks. Read the code first, and write only what it does.\n\nSpecifications: E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md). Rules: TKT-29 (docs/harness/rules/tkt-29.md), the `readme` skill, plain British English, no em dash. Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/rule`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/rule` prints nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K22",
    "title": "The files a rule pack writes in a project and takes away",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K16",
      "K18",
      "K21"
    ],
    "files": [
      "src/hscaffold/module/rule/pack/file/__init__.py",
      "src/hscaffold/module/rule/pack/file/file.py"
    ],
    "brief": "Write `RulePackFiles`, on the interface pinned for this task, so that `tests/module/rule/pack/file/` passes.\n\nSpecifications: UC-F7-09, step 5 and alternative flows 1 and 4 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md). Rules: AGENT.md (File shape, Logging).\n\n- Use the one class of each entity: `RuleIndexFile`, `RulePageFile`, `EnforcementRegistryFile`, `RuleBacklogFile` and `HarnessConfigFile`. Read `write_keys` of `src/hscaffold/core/config/file.py` first, for what it validates and how it keeps the other keys.\n- Files are written with `TextFile.replace`, which creates the missing folders, and the payload is copied as bytes. Refuse a payload path that is absolute or holds `..`, and never follow a symbolic link out of the pack.\n- Remove a folder only when it is empty.\n- No text of a rule, a page or a reason is logged, only paths, IDs and counts.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/file/file.py\nclass RulePackFiles:\n    FOLDER: ClassVar[str] = \"packs\"\n    def __init__(self, root: Path, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def folder(self, settings: RulesConfig, name: str) -> str\n        # the project-relative POSIX folder of a pack's files: <settings.rules_dir>/packs/<name>\n    def paths(self, settings: RulesConfig, name: str, rule_ids: Sequence[str]) -> List[Path]\n        # every file a change of the pack may touch: harness.yaml, the index, the registry, the page, the rule file and the backlog of each rule, and the files now in the pack's folder\n    def saved(self, paths: Sequence[Path]) -> Dict[Path, Optional[bytes]]        # the bytes of each path, None when it is absent\n    def restore(self, settings: RulesConfig, name: str, saved: Mapping[Path, Optional[bytes]]) -> None\n        # puts each path back, removes the ones that were absent, and removes the files of the pack's folder that saved does not hold, with the folders left empty\n    def write(self, settings: RulesConfig, name: str, source: Path, payload: Sequence[str], rules: Sequence[RulePackRule], backlogs: Sequence[RuleBacklog]) -> None\n        # copies payload (POSIX paths relative to source) below folder(name) and removes what was there and is no longer in payload; writes the page, the rule file and the index entry of each rule, replacing the ones that exist; puts in the registry the enforcers whose kind needs a path, replacing the rule's earlier ones; writes each backlog\n    def remove(self, settings: RulesConfig, name: str, rule_ids: Sequence[str], whole: bool = False) -> None\n        # removes the index entry, the page, the rule file, the backlog and the registry key of each rule, then the pack files only these rules named; whole=True removes the pack's folder too. An absent file is ignored.\n    def record(self, packs: Sequence[RulePack]) -> bool\n        # writes rules.packs in harness.yaml with HarnessConfigFile().write_keys, as RulePack.to_data() gives each pack, sorted by name; True when the file changed\n    Errors of TextFile (SETextFileError) and of HarnessConfigFile pass through. The class does not roll back by itself: its caller does, with saved and restore.\n\nUSED, MODULE hscaffold.model.module.rule.pack.rule.rule: class RulePackRule(BaseModel): entry: RuleEntry; page: str; definition: RuleDefinition; property id -> str\nUSED, MODULE hscaffold.model.module.rule.pack.backlog.backlog: class RuleBacklog(BaseModel): rule: str; files: List[str]\nUSED, MODULE hscaffold.model.module.rule.pack.pack: class RulePack(BaseModel): name, version, source, signature: Optional[str], rules: List[str], off: List[RuleOff]; to_data() -> Dict[str, JsonValue]\nUSED, RulesConfig.rules_dir -> str, index_path, pages_dir, registry_path (hscaffold.model.core.config.rule.config)\nUSED, RuleIndexFile.without(text, rule_id, source) -> str, append(path, entry, link) -> bool, link(index_path, page_path) -> str (hscaffold.module.rule.index.index); RulePageFile.render_definition(definition) -> str, page_path, definition_path (hscaffold.module.rule.index.page.page); EnforcementRegistry.without_rule(rule_id) and with_enforcer(rule_id, enforcer); EnforcementRegistryFile.load(path) and save(path, registry) (hscaffold.module.rule.enforcer.registry.file); HarnessConfigFile (hscaffold.core.config.file)\nThe backlog of a rule is the file <rules_dir>/backlogs/<ID>.yaml, with the path and the text that RuleBacklogFile of hscaffold.module.rule.pack.backlog.backlog gives: path(settings, rule_id) -> Path and render(backlog) -> str.",
    "done_when": "`uv run pytest tests/module/rule/pack/file -n 2`, `uv run ruff check src/hscaffold/module/rule/pack/file`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "MODULE src/hscaffold/module/rule/pack/file/file.py\nclass RulePackFiles:\n    FOLDER: ClassVar[str] = \"packs\"\n    def __init__(self, root: Path, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def folder(self, settings: RulesConfig, name: str) -> str\n        # the project-relative POSIX folder of a pack's files: <settings.rules_dir>/packs/<name>\n    def paths(self, settings: RulesConfig, name: str, rule_ids: Sequence[str]) -> List[Path]\n        # every file a change of the pack may touch: harness.yaml, the index, the registry, the page, the rule file and the backlog of each rule, and the files now in the pack's folder\n    def saved(self, paths: Sequence[Path]) -> Dict[Path, Optional[bytes]]        # the bytes of each path, None when it is absent\n    def restore(self, settings: RulesConfig, name: str, saved: Mapping[Path, Optional[bytes]]) -> None\n        # puts each path back, removes the ones that were absent, and removes the files of the pack's folder that saved does not hold, with the folders left empty\n    def write(self, settings: RulesConfig, name: str, source: Path, payload: Sequence[str], rules: Sequence[RulePackRule], backlogs: Sequence[RuleBacklog]) -> None\n        # copies payload (POSIX paths relative to source) below folder(name) and removes what was there and is no longer in payload; writes the page, the rule file and the index entry of each rule, replacing the ones that exist; puts in the registry the enforcers whose kind needs a path, replacing the rule's earlier ones; writes each backlog\n    def remove(self, settings: RulesConfig, name: str, rule_ids: Sequence[str], whole: bool = False) -> None\n        # removes the index entry, the page, the rule file, the backlog and the registry key of each rule, then the pack files only these rules named; whole=True removes the pack's folder too. An absent file is ignored.\n    def record(self, packs: Sequence[RulePack]) -> bool\n        # writes rules.packs in harness.yaml with HarnessConfigFile().write_keys, as RulePack.to_data() gives each pack, sorted by name; True when the file changed\n    Errors of TextFile (SETextFileError) and of HarnessConfigFile pass through. The class does not roll back by itself: its caller does, with saved and restore.\n\nUSED, MODULE hscaffold.model.module.rule.pack.rule.rule: class RulePackRule(BaseModel): entry: RuleEntry; page: str; definition: RuleDefinition; property id -> str\nUSED, MODULE hscaffold.model.module.rule.pack.backlog.backlog: class RuleBacklog(BaseModel): rule: str; files: List[str]\nUSED, MODULE hscaffold.model.module.rule.pack.pack: class RulePack(BaseModel): name, version, source, signature: Optional[str], rules: List[str], off: List[RuleOff]; to_data() -> Dict[str, JsonValue]\nUSED, RulesConfig.rules_dir -> str, index_path, pages_dir, registry_path (hscaffold.model.core.config.rule.config)\nUSED, RuleIndexFile.without(text, rule_id, source) -> str, append(path, entry, link) -> bool, link(index_path, page_path) -> str (hscaffold.module.rule.index.index); RulePageFile.render_definition(definition) -> str, page_path, definition_path (hscaffold.module.rule.index.page.page); EnforcementRegistry.without_rule(rule_id) and with_enforcer(rule_id, enforcer); EnforcementRegistryFile.load(path) and save(path, registry) (hscaffold.module.rule.enforcer.registry.file); HarnessConfigFile (hscaffold.core.config.file)\nThe backlog of a rule is the file <rules_dir>/backlogs/<ID>.yaml, with the path and the text that RuleBacklogFile of hscaffold.module.rule.pack.backlog.backlog gives: path(settings, rule_id) -> Path and render(backlog) -> str.",
    "wave": 5
  },
  {
    "id": "K26",
    "title": "The rule check with packs and backlogs",
    "agent": "implementer",
    "depends_on": [
      "K01",
      "K13",
      "K21",
      "K23"
    ],
    "files": [
      "src/hscaffold/module/rule/pack/check/__init__.py",
      "src/hscaffold/module/rule/pack/check/check.py",
      "src/hscaffold/module/rule/check/check.py"
    ],
    "brief": "Write `RulePackCheck`, and make `RuleCheck` review the backlogs and the packs, on the interface pinned for this task, so that `tests/module/rule/pack/check/` and every test of `tests/module/rule/check/` pass, the existing ones unchanged.\n\nSpecifications: BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md), S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Rules: AGENT.md (Logging, async methods after the sync ones).\n\n- A project with no backlog file and no `rules.packs` gets the report it gets today, word for word, and no file is written.\n- The only file the check ever writes is a backlog, to shrink it. Update the class note that says it writes no file.\n- `RulePackCheck` judges each pack on its own with the lock and the store of `PackSource`, so that one broken pack does not hide another. It does not call `PackSource.pinned`, which stops at the first bad pack of any kind.\n- Colour is never the only signal: each line ends with a word.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/check/check.py\nclass RulePackCheck:\n    def __init__(self, root: Path, source: Optional[PackSource] = None, languages: Optional[LanguageRuleFiles] = None, logger: Optional[Logger] = None) -> None\n    def findings(self, config: HarnessConfig, report: RuleReport) -> List[RuleFinding]\n        # [] when config.rules or config.rules.packs is None, reading nothing. Else, pack by pack:\n        #   PACK_INVALID, subject \"<name>: <reason>\", file \"harness.yaml\", rule_id None, for a pack from Git with no pin of kind PackKind.RULE, another version or signature than its pin, a stored copy absent or whose hash is not the pin's, or a pin whose engine range does not hold the installed engine\n        #   RULE_OFF_PRESENT, rule_id the rule, subject and file the path found, once per rule, for a rule turned off that still has an index entry, a page, a rule file or a registry key, or, for a language's rule, an enforcer file\n\nMODULE src/hscaffold/module/rule/check/check.py (existing class RuleCheck(RulesFlow))\n    __init__ gains, before logger: backlogs: Optional[RuleBacklogFile] = None, packs: Optional[RulePackCheck] = None\n    async check(only): after enforcer.prove, report = await backlogs.review(config, report); when only is None the findings of packs.findings(config, report) are added; then show\n    show prints, after the Proof lines and before the last line:\n        \"Backlog  <rule>: <n> files left  warning\"    for each backlog of the report that is not empty and whose rule is a warning (\"1 file left\" for one)\n        \"Backlog  <rule>: <file>  FAIL\"               for each BACKLOG_OPEN\n        \"Break  <rule>: <file>  FAIL\"                 for each RULE_BROKEN\n        \"Off  <rule>: <subject>  FAIL\"                for each RULE_OFF_PRESENT\n        \"Pack  <subject>  FAIL\"                       for each PACK_INVALID\n    The verdict of a rule names each of these new kinds once. An enforcer of the rule file equal to one of the registry is listed once.\n    A project with no backlog and no rules.packs gets today's output, and no file is written.\n\nUSED, hscaffold.module.rule.pack.backlog.backlog: class RuleBacklogFile(root, enforcer=None, text=None, packs=None, logger=None): path(settings, rule_id) -> Path, the file <rules_dir>/backlogs/<ID>.yaml with the keys rule and files; async review(config, report) -> RuleReport, which shrinks the backlogs, fills report.backlogs and adds RULE_BROKEN, BACKLOG_OPEN and ENFORCER_UNRUNNABLE findings\nUSED, hscaffold.module.rule.pack.language.language: class LanguageRuleFiles(root, packs=None, text=None, logger=None): paths(config, language, rule) -> List[Path], the enforcer files then the manifest\nUSED, hscaffold.model.module.rule.pack.pack.RulePack: name, version, source, signature, rules, off: List[RuleOff(rule, reason)], is_language\nUSED, RuleReport.backlogs: List[RuleBacklog(rule, files)] and backlog_of(rule_id); FindingKind.BACKLOG_OPEN, PACK_INVALID, RULE_BROKEN, RULE_OFF_PRESENT (hscaffold.model.module.rule.enums)\nUSED, existing: PackSource (hscaffold.extension.registry.source.source) with lock.read(root).find(kind, name) -> Optional[PackPin], store.folder(kind, name), store.holds(kind, name), store.hash_of(folder); EngineRange(text=...).contains(version) (hscaffold.model.extension.registry.source.range.range)",
    "done_when": "`uv run pytest tests/module/rule/check tests/module/rule/pack/check -n 2`, `uv run pytest tests/command/rule/test_rule.py -n 2`, `uv run ruff check src/hscaffold/module/rule/check src/hscaffold/module/rule/pack/check`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "MODULE src/hscaffold/module/rule/pack/check/check.py\nclass RulePackCheck:\n    def __init__(self, root: Path, source: Optional[PackSource] = None, languages: Optional[LanguageRuleFiles] = None, logger: Optional[Logger] = None) -> None\n    def findings(self, config: HarnessConfig, report: RuleReport) -> List[RuleFinding]\n        # [] when config.rules or config.rules.packs is None, reading nothing. Else, pack by pack:\n        #   PACK_INVALID, subject \"<name>: <reason>\", file \"harness.yaml\", rule_id None, for a pack from Git with no pin of kind PackKind.RULE, another version or signature than its pin, a stored copy absent or whose hash is not the pin's, or a pin whose engine range does not hold the installed engine\n        #   RULE_OFF_PRESENT, rule_id the rule, subject and file the path found, once per rule, for a rule turned off that still has an index entry, a page, a rule file or a registry key, or, for a language's rule, an enforcer file\n\nMODULE src/hscaffold/module/rule/check/check.py (existing class RuleCheck(RulesFlow))\n    __init__ gains, before logger: backlogs: Optional[RuleBacklogFile] = None, packs: Optional[RulePackCheck] = None\n    async check(only): after enforcer.prove, report = await backlogs.review(config, report); when only is None the findings of packs.findings(config, report) are added; then show\n    show prints, after the Proof lines and before the last line:\n        \"Backlog  <rule>: <n> files left  warning\"    for each backlog of the report that is not empty and whose rule is a warning (\"1 file left\" for one)\n        \"Backlog  <rule>: <file>  FAIL\"               for each BACKLOG_OPEN\n        \"Break  <rule>: <file>  FAIL\"                 for each RULE_BROKEN\n        \"Off  <rule>: <subject>  FAIL\"                for each RULE_OFF_PRESENT\n        \"Pack  <subject>  FAIL\"                       for each PACK_INVALID\n    The verdict of a rule names each of these new kinds once. An enforcer of the rule file equal to one of the registry is listed once.\n    A project with no backlog and no rules.packs gets today's output, and no file is written.\n\nUSED, hscaffold.module.rule.pack.backlog.backlog: class RuleBacklogFile(root, enforcer=None, text=None, packs=None, logger=None): path(settings, rule_id) -> Path, the file <rules_dir>/backlogs/<ID>.yaml with the keys rule and files; async review(config, report) -> RuleReport, which shrinks the backlogs, fills report.backlogs and adds RULE_BROKEN, BACKLOG_OPEN and ENFORCER_UNRUNNABLE findings\nUSED, hscaffold.module.rule.pack.language.language: class LanguageRuleFiles(root, packs=None, text=None, logger=None): paths(config, language, rule) -> List[Path], the enforcer files then the manifest\nUSED, hscaffold.model.module.rule.pack.pack.RulePack: name, version, source, signature, rules, off: List[RuleOff(rule, reason)], is_language\nUSED, RuleReport.backlogs: List[RuleBacklog(rule, files)] and backlog_of(rule_id); FindingKind.BACKLOG_OPEN, PACK_INVALID, RULE_BROKEN, RULE_OFF_PRESENT (hscaffold.model.module.rule.enums)\nUSED, existing: PackSource (hscaffold.extension.registry.source.source) with lock.read(root).find(kind, name) -> Optional[PackPin], store.folder(kind, name), store.holds(kind, name), store.hash_of(folder); EngineRange(text=...).contains(version) (hscaffold.model.extension.registry.source.range.range)",
    "wave": 5
  },
  {
    "id": "K24",
    "title": "The addition and the update of a rule pack",
    "agent": "implementer",
    "depends_on": [
      "K01",
      "K11",
      "K20",
      "K22"
    ],
    "files": [
      "src/hscaffold/module/rule/pack/install/__init__.py",
      "src/hscaffold/module/rule/pack/install/install.py"
    ],
    "brief": "Write `RulePackInstall`, on the interface pinned for this task, so that `tests/module/rule/pack/install/test_add.py`, `test_refusal.py` and `test_update.py` pass.\n\nSpecifications: UC-F7-09 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md), REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md). Rules: AGENT.md (Messages, Logging).\n\n- Fetching, the signature, the engine range and the pin belong to `PackSource` (T3.27): use it, rebuild nothing. `install` removes the checkout itself; call `discard` on every other path, errors included.\n- The checkout is `<root>/.hscaffold/pack-*`, inside the project, so its project-relative path is the prefix that `RulePackContent.located` needs to prove the rules and to compute the backlogs before anything is written. The rules written are located in `RulePackFiles.folder(settings, name)`.\n- **No enforcer of an unsigned pack runs before the person has typed the pack's name**, and `--yes` does not replace that. Pass the name typed as `trusted_name`.\n- **Nothing is written before the approval**: the preview is computed in memory. Save the files with `RulePackFiles.saved` before the first write, and restore them on any failure, `PackSource.install` included, which comes last.\n- The approval follows `_approved` of `src/hscaffold/module/lifecycle/uninstall/uninstall.py`, with `match` on `ConfirmAnswer`.\n- `add` and `update` share their steps through private methods. Never log the source: it may be private.\n- No rule of the project changes its severity, and no language pack rule is touched.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/install/install.py\nclass RulePackInstall(RulesFlow):      # hscaffold.module.rule.flow.RulesFlow: harness() -> HarnessConfig, settings(config) -> RulesConfig, project_path(relative) -> Path\n    ADD_COMMAND: ClassVar[str] = \"rule pack add\"\n    UPDATE_COMMAND: ClassVar[str] = \"rule pack update\"\n    YES_OPTION: ClassVar[str] = \"--yes\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, source: Optional[PackSource] = None, logger: Optional[Logger] = None) -> None\n    async def add(self, source: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\n    async def update(self, name: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\nOrder of add:\n    1. harness() and settings(); PackSource.preview(PackKind.RULE, source, version), whose errors pass through\n    2. SERulePackAlreadyAddedError when rules.packs or the languages already hold the pack's name\n    3. an unsigned pack: console.read asks for its name; nobody to answer or another name gives a refused line and ExitCode.FAILURE, before any enforcer runs\n    4. RulePackContent.read, then SERulePackRuleTakenError for an ID of the project's index or of a page\n    5. RulePackContent.unproved on the rules located in the checkout: a finding gives SERulePackUnprovedError, whose cause names each rule\n    6. the backlog of each rule on the project's files. A rule starts as ERROR when no file is in its scope, else at settings.starting_severity\n    7. the preview, printed in every case: pack, version and signature, one line per rule with its ID, title, enforcer kinds, severity and number of backlog files, then the UTF-8 bytes added to the index\n    8. assume_yes or ConfirmPrompt: NO gives SUCCESS with nothing written, UNATTENDED gives FAILURE with nothing written\n    9. RulePackFiles.write with the rules located in the pack's folder, RulePackFiles.record, then PackSource.install. Any failure restores every file.\n    The checkout is removed on every path. After success, a next step line names hscaffold upgrade, which renders the rules for each AI tool.\nupdate does the same for a pack already added, from its recorded source: SERulePackUnknownError for a name that rules.packs does not hold or whose pack is a language's; the version already pinned gives SUCCESS and changes nothing; a rule turned off is not written and keeps its reason; a rule already there keeps its severity and its backlog; a new rule starts as in add; a rule the new version dropped leaves with its page, entry and enforcer.\nThe recorded pack is RulePack(name, version=pin.version, source=pin.source, signature=pin.signature, rules=<the IDs written>, off=<the rules turned off>).\n\nUSED, existing, hscaffold.extension.registry.source.source: class PackSource(root, engine_version=None, logger=None): async preview(kind, source, version=None) -> PackPreview (pin: PackPin with name, source, version, signature, hash, signed; files: List[str]; checkout: Path); install(preview, trusted_name=None) -> PackPin; discard(preview); lock.read(root) -> PackLock with find(kind, name). PackKind.RULE is in hscaffold.model.extension.registry.source.enums.\nUSED, hscaffold.module.rule.pack.content.content: class RulePackContent(enforcer=None, pages=None, text=None, logger=None): payload(files) -> List[str]; read(folder, files) -> List[RulePackRule]; located(rule, payload, prefix, severity=None) -> RulePackRule; async unproved(root, rules) -> List[RuleFinding]\nUSED, hscaffold.module.rule.pack.backlog.backlog: class RuleBacklogFile(root, enforcer=None, text=None, packs=None, logger=None): read(settings, rule_id) -> Optional[RuleBacklog]; in_scope(config, scope, files) -> List[str]; async project_files(config) -> List[str]; async breaking(definition, files) -> List[str]\nUSED, hscaffold.module.rule.pack.file.file: class RulePackFiles(root, text=None, logger=None): folder(settings, name) -> str; paths(settings, name, rule_ids) -> List[Path]; saved(paths) -> Dict[Path, Optional[bytes]]; restore(settings, name, saved) -> None; write(settings, name, source, payload, rules, backlogs) -> None; remove(settings, name, rule_ids, whole=False) -> None; record(packs) -> bool\nUSED, hscaffold.module.rule.pack.exception: SERulePackAlreadyAddedError, SERulePackRuleTakenError, SERulePackUnknownError, SERulePackUnprovedError",
    "done_when": "`uv run pytest tests/module/rule/pack/install -n 2 -k \"not check\"`, `uv run ruff check src/hscaffold/module/rule/pack/install`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "MODULE src/hscaffold/module/rule/pack/install/install.py\nclass RulePackInstall(RulesFlow):      # hscaffold.module.rule.flow.RulesFlow: harness() -> HarnessConfig, settings(config) -> RulesConfig, project_path(relative) -> Path\n    ADD_COMMAND: ClassVar[str] = \"rule pack add\"\n    UPDATE_COMMAND: ClassVar[str] = \"rule pack update\"\n    YES_OPTION: ClassVar[str] = \"--yes\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, source: Optional[PackSource] = None, logger: Optional[Logger] = None) -> None\n    async def add(self, source: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\n    async def update(self, name: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\nOrder of add:\n    1. harness() and settings(); PackSource.preview(PackKind.RULE, source, version), whose errors pass through\n    2. SERulePackAlreadyAddedError when rules.packs or the languages already hold the pack's name\n    3. an unsigned pack: console.read asks for its name; nobody to answer or another name gives a refused line and ExitCode.FAILURE, before any enforcer runs\n    4. RulePackContent.read, then SERulePackRuleTakenError for an ID of the project's index or of a page\n    5. RulePackContent.unproved on the rules located in the checkout: a finding gives SERulePackUnprovedError, whose cause names each rule\n    6. the backlog of each rule on the project's files. A rule starts as ERROR when no file is in its scope, else at settings.starting_severity\n    7. the preview, printed in every case: pack, version and signature, one line per rule with its ID, title, enforcer kinds, severity and number of backlog files, then the UTF-8 bytes added to the index\n    8. assume_yes or ConfirmPrompt: NO gives SUCCESS with nothing written, UNATTENDED gives FAILURE with nothing written\n    9. RulePackFiles.write with the rules located in the pack's folder, RulePackFiles.record, then PackSource.install. Any failure restores every file.\n    The checkout is removed on every path. After success, a next step line names hscaffold upgrade, which renders the rules for each AI tool.\nupdate does the same for a pack already added, from its recorded source: SERulePackUnknownError for a name that rules.packs does not hold or whose pack is a language's; the version already pinned gives SUCCESS and changes nothing; a rule turned off is not written and keeps its reason; a rule already there keeps its severity and its backlog; a new rule starts as in add; a rule the new version dropped leaves with its page, entry and enforcer.\nThe recorded pack is RulePack(name, version=pin.version, source=pin.source, signature=pin.signature, rules=<the IDs written>, off=<the rules turned off>).\n\nUSED, existing, hscaffold.extension.registry.source.source: class PackSource(root, engine_version=None, logger=None): async preview(kind, source, version=None) -> PackPreview (pin: PackPin with name, source, version, signature, hash, signed; files: List[str]; checkout: Path); install(preview, trusted_name=None) -> PackPin; discard(preview); lock.read(root) -> PackLock with find(kind, name). PackKind.RULE is in hscaffold.model.extension.registry.source.enums.\nUSED, hscaffold.module.rule.pack.content.content: class RulePackContent(enforcer=None, pages=None, text=None, logger=None): payload(files) -> List[str]; read(folder, files) -> List[RulePackRule]; located(rule, payload, prefix, severity=None) -> RulePackRule; async unproved(root, rules) -> List[RuleFinding]\nUSED, hscaffold.module.rule.pack.backlog.backlog: class RuleBacklogFile(root, enforcer=None, text=None, packs=None, logger=None): read(settings, rule_id) -> Optional[RuleBacklog]; in_scope(config, scope, files) -> List[str]; async project_files(config) -> List[str]; async breaking(definition, files) -> List[str]\nUSED, hscaffold.module.rule.pack.file.file: class RulePackFiles(root, text=None, logger=None): folder(settings, name) -> str; paths(settings, name, rule_ids) -> List[Path]; saved(paths) -> Dict[Path, Optional[bytes]]; restore(settings, name, saved) -> None; write(settings, name, source, payload, rules, backlogs) -> None; remove(settings, name, rule_ids, whole=False) -> None; record(packs) -> bool\nUSED, hscaffold.module.rule.pack.exception: SERulePackAlreadyAddedError, SERulePackRuleTakenError, SERulePackUnknownError, SERulePackUnprovedError",
    "wave": 6
  },
  {
    "id": "K25",
    "title": "A rule turned off with its reason, and a pack removed",
    "agent": "implementer",
    "depends_on": [
      "K01",
      "K12",
      "K22",
      "K23",
      "K24"
    ],
    "files": [
      "src/hscaffold/module/rule/pack/removal/__init__.py",
      "src/hscaffold/module/rule/pack/removal/removal.py"
    ],
    "brief": "Write `RulePackRemoval`, on the interface pinned for this task, so that `tests/module/rule/pack/removal/` passes.\n\nSpecifications: UC-F7-09, alternative flows 1 and 4 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), BR-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md), E-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md). Rules: AGENT.md (Messages, Logging).\n\n- **Nothing is turned off before the reason is known**: ask first, then save the files with `RulePackFiles.saved` (the paths of `LanguageRuleFiles.paths` added for a language's rule), then write. Any failure restores every file.\n- The page, the entry and the enforcer leave in one call, never one without the others.\n- In `remove`, `PackSource.remove` comes last, since it handles the lock and the stored copy by itself.\n- The reason is a person's text: never log it.\n- The approval of `remove` follows `_approved` of `src/hscaffold/module/lifecycle/uninstall/uninstall.py`, with `match` on `ConfirmAnswer`.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/pack/removal/removal.py\nclass RulePackRemoval(RulesFlow):      # hscaffold.module.rule.flow.RulesFlow: harness() -> HarnessConfig, settings(config) -> RulesConfig, project_path(relative) -> Path\n    OFF_COMMAND: ClassVar[str] = \"rule pack off\"\n    REMOVE_COMMAND: ClassVar[str] = \"rule pack remove\"\n    YES_OPTION: ClassVar[str] = \"--yes\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, source: Optional[PackSource] = None, logger: Optional[Logger] = None) -> None\n    def off(self, rule: str, reason: Optional[str] = None) -> ExitCode\n    def remove(self, name: str, assume_yes: bool = False) -> ExitCode\noff: finds rule among the rules of the packs of rules.packs, then among the language packs with LanguageRuleFiles.find; SERulePackRuleUnknownError when neither has it. A rule already off gives an information line and SUCCESS. A missing or blank reason is asked with console.read; a blank answer or None gives a refused line that names --reason, ExitCode.FAILURE and nothing changed. Then, for a pack from Git: RulePackFiles.remove and RulePackFiles.record with the rule moved from rules to off. For a language's rule: LanguageRuleFiles.remove and RulePackFiles.record with the pack RulePack(name=<language ID>, version=<PackageVersion().read()>, source=\"registry\", off=[...]), created at the first rule turned off. Any failure restores every file, and the reason is never logged.\nremove: SERulePackUnknownError when rules.packs does not hold the name or the pack is a language's. It prints the rules that leave, then asks with ConfirmPrompt unless assume_yes: NO gives SUCCESS, UNATTENDED gives FAILURE, both with nothing changed. Then RulePackFiles.remove(whole=True), RulePackFiles.record without the pack, and PackSource.remove(PackKind.RULE, name). Any failure restores every file.\nBoth print a next step line that names hscaffold upgrade, which renders the rules for each AI tool.\n\nUSED, hscaffold.module.rule.pack.file.file: class RulePackFiles(root, text=None, logger=None): folder(settings, name) -> str; paths(settings, name, rule_ids) -> List[Path]; saved(paths) -> Dict[Path, Optional[bytes]]; restore(settings, name, saved) -> None; remove(settings, name, rule_ids, whole=False) -> None; record(packs) -> bool\nUSED, hscaffold.module.rule.pack.language.language: class LanguageRuleFiles(root, packs=None, text=None, logger=None): find(config, rule) -> Optional[Tuple[str, str]]; paths(config, language, rule) -> List[Path]; remove(config, language, rule) -> List[str]\nUSED, hscaffold.module.rule.pack.install.install, by the tests only: RulePackInstall(root, console=None, source=None, logger=None) with async add(source, version=None, assume_yes=False) -> ExitCode\nUSED, hscaffold.model.module.rule.pack.pack.RulePack(name, version, source, signature=None, rules=[], off=[]) with reason_of(rule) -> Optional[str]; hscaffold.model.module.rule.pack.off.off.RuleOff(rule, reason)\nUSED, hscaffold.module.rule.pack.exception: SERulePackRuleUnknownError, SERulePackUnknownError\nUSED, existing: PackSource.remove(kind, name) (hscaffold.extension.registry.source.source); PackageVersion (hscaffold.core.terminal.version.version); ConfirmPrompt (hscaffold.core.terminal.prompt.confirm) and ConfirmAnswer (hscaffold.core.terminal.prompt.enums)",
    "done_when": "`uv run pytest tests/module/rule/pack/removal -n 2`, `uv run ruff check src/hscaffold/module/rule/pack/removal`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "MODULE src/hscaffold/module/rule/pack/removal/removal.py\nclass RulePackRemoval(RulesFlow):      # hscaffold.module.rule.flow.RulesFlow: harness() -> HarnessConfig, settings(config) -> RulesConfig, project_path(relative) -> Path\n    OFF_COMMAND: ClassVar[str] = \"rule pack off\"\n    REMOVE_COMMAND: ClassVar[str] = \"rule pack remove\"\n    YES_OPTION: ClassVar[str] = \"--yes\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, source: Optional[PackSource] = None, logger: Optional[Logger] = None) -> None\n    def off(self, rule: str, reason: Optional[str] = None) -> ExitCode\n    def remove(self, name: str, assume_yes: bool = False) -> ExitCode\noff: finds rule among the rules of the packs of rules.packs, then among the language packs with LanguageRuleFiles.find; SERulePackRuleUnknownError when neither has it. A rule already off gives an information line and SUCCESS. A missing or blank reason is asked with console.read; a blank answer or None gives a refused line that names --reason, ExitCode.FAILURE and nothing changed. Then, for a pack from Git: RulePackFiles.remove and RulePackFiles.record with the rule moved from rules to off. For a language's rule: LanguageRuleFiles.remove and RulePackFiles.record with the pack RulePack(name=<language ID>, version=<PackageVersion().read()>, source=\"registry\", off=[...]), created at the first rule turned off. Any failure restores every file, and the reason is never logged.\nremove: SERulePackUnknownError when rules.packs does not hold the name or the pack is a language's. It prints the rules that leave, then asks with ConfirmPrompt unless assume_yes: NO gives SUCCESS, UNATTENDED gives FAILURE, both with nothing changed. Then RulePackFiles.remove(whole=True), RulePackFiles.record without the pack, and PackSource.remove(PackKind.RULE, name). Any failure restores every file.\nBoth print a next step line that names hscaffold upgrade, which renders the rules for each AI tool.\n\nUSED, hscaffold.module.rule.pack.file.file: class RulePackFiles(root, text=None, logger=None): folder(settings, name) -> str; paths(settings, name, rule_ids) -> List[Path]; saved(paths) -> Dict[Path, Optional[bytes]]; restore(settings, name, saved) -> None; remove(settings, name, rule_ids, whole=False) -> None; record(packs) -> bool\nUSED, hscaffold.module.rule.pack.language.language: class LanguageRuleFiles(root, packs=None, text=None, logger=None): find(config, rule) -> Optional[Tuple[str, str]]; paths(config, language, rule) -> List[Path]; remove(config, language, rule) -> List[str]\nUSED, hscaffold.module.rule.pack.install.install, by the tests only: RulePackInstall(root, console=None, source=None, logger=None) with async add(source, version=None, assume_yes=False) -> ExitCode\nUSED, hscaffold.model.module.rule.pack.pack.RulePack(name, version, source, signature=None, rules=[], off=[]) with reason_of(rule) -> Optional[str]; hscaffold.model.module.rule.pack.off.off.RuleOff(rule, reason)\nUSED, hscaffold.module.rule.pack.exception: SERulePackRuleUnknownError, SERulePackUnknownError\nUSED, existing: PackSource.remove(kind, name) (hscaffold.extension.registry.source.source); PackageVersion (hscaffold.core.terminal.version.version); ConfirmPrompt (hscaffold.core.terminal.prompt.confirm) and ConfirmAnswer (hscaffold.core.terminal.prompt.enums)",
    "wave": 7
  },
  {
    "id": "K27",
    "title": "The commands hscaffold rule pack add, off, update and remove",
    "agent": "implementer",
    "depends_on": [
      "K01",
      "K14",
      "K24",
      "K25",
      "K26"
    ],
    "files": [
      "src/hscaffold/command/rule/pack.py",
      "src/hscaffold/command/rule/rule.py"
    ],
    "brief": "Write `RulePackCommand` and register it in the `rule` group, on the interface pinned for this task, so that `tests/command/rule/` passes, the existing tests unchanged. Take `src/hscaffold/command/rule/rule.py` as the pattern: the help constants, the `Annotated` options, `self._roots().project` and `self._leave(ctx, code)`.\n\nSpecifications: UC-F7-09 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md). Rules: AGENT.md (a command class holds no logic, Typer only in `src/hscaffold/command/`).\n\nThe names of the commands are the ones UC-F7-09 proposes. The debug line of each method names the pack or the rule, never the source nor the reason.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/command/rule/pack.py\nclass RulePackCommand(LifecycleCommand):     # hscaffold.command.lifecycle.lifecycle\n    NAME: ClassVar[str] = \"pack\"\n    HELP: ClassVar[str]                        # help of the group, and one <NAME>_HELP constant per command and per option\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]  # the bound add method\n    def register(self, app: typer.Typer) -> None    # adds the group pack, with no_args_is_help, and its four commands\n    def add(self, ctx, source: argument SOURCE, version: Optional[str] = --version, yes: bool = --yes) -> None\n    def off(self, ctx, rule: argument RULE, reason: Optional[str] = --reason) -> None\n    def update(self, ctx, name: argument NAME, version: Optional[str] = --version, yes: bool = --yes) -> None\n    def remove(self, ctx, name: argument NAME, yes: bool = --yes) -> None\n    Each one calls the module and leaves with its code through self._leave(ctx, code). No branch, loop, try, with or comprehension.\n\nMODULE src/hscaffold/command/rule/rule.py (existing class RuleCommand)\n    register(app) also calls RulePackCommand().register(group), so that the commands are hscaffold rule pack add|off|update|remove. Nothing else changes.\n\nUSED, hscaffold.module.rule.pack.install.install: RulePackInstall(root) with async add(source, version=None, assume_yes=False) -> ExitCode and async update(name, version=None, assume_yes=False) -> ExitCode, run through asyncio.run\nUSED, hscaffold.module.rule.pack.removal.removal: RulePackRemoval(root) with off(rule, reason=None) -> ExitCode and remove(name, assume_yes=False) -> ExitCode\nThe project root is self._roots().project, as in RuleCommand.",
    "done_when": "`uv run pytest tests/command/rule -n 2`, `uv run pytest tests/module/rule -n 2`, `uv run ruff check src/hscaffold/command/rule`, `uv run mypy src` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "MODULE src/hscaffold/command/rule/pack.py\nclass RulePackCommand(LifecycleCommand):     # hscaffold.command.lifecycle.lifecycle\n    NAME: ClassVar[str] = \"pack\"\n    HELP: ClassVar[str]                        # help of the group, and one <NAME>_HELP constant per command and per option\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]  # the bound add method\n    def register(self, app: typer.Typer) -> None    # adds the group pack, with no_args_is_help, and its four commands\n    def add(self, ctx, source: argument SOURCE, version: Optional[str] = --version, yes: bool = --yes) -> None\n    def off(self, ctx, rule: argument RULE, reason: Optional[str] = --reason) -> None\n    def update(self, ctx, name: argument NAME, version: Optional[str] = --version, yes: bool = --yes) -> None\n    def remove(self, ctx, name: argument NAME, yes: bool = --yes) -> None\n    Each one calls the module and leaves with its code through self._leave(ctx, code). No branch, loop, try, with or comprehension.\n\nMODULE src/hscaffold/command/rule/rule.py (existing class RuleCommand)\n    register(app) also calls RulePackCommand().register(group), so that the commands are hscaffold rule pack add|off|update|remove. Nothing else changes.\n\nUSED, hscaffold.module.rule.pack.install.install: RulePackInstall(root) with async add(source, version=None, assume_yes=False) -> ExitCode and async update(name, version=None, assume_yes=False) -> ExitCode, run through asyncio.run\nUSED, hscaffold.module.rule.pack.removal.removal: RulePackRemoval(root) with off(rule, reason=None) -> ExitCode and remove(name, assume_yes=False) -> ExitCode\nThe project root is self._roots().project, as in RuleCommand.",
    "wave": 8
  },
  {
    "id": "K30",
    "title": "README of the rules module",
    "agent": "doc-writer",
    "depends_on": [
      "K26",
      "K27"
    ],
    "files": [
      "src/hscaffold/module/rule/README.md",
      "src/hscaffold/module/rule/.graphify/"
    ],
    "brief": "Update `src/hscaffold/module/rule/README.md` for the rule packs. Read the code of `src/hscaffold/module/rule/pack/`, `src/hscaffold/module/rule/check/check.py` and `src/hscaffold/module/rule/render/render.py` first, and write only what it does.\n\nCover: the layout of a pack's repository (`hscaffold-pack.yaml`, `index.md`, `pages/<ID>.md`, `pages/<ID>.yaml`, the examples and the files the enforcers need) and where each part goes in a project; the order of `add` (fetch, trust, read, prove, backlogs, preview, approval, write, pin) with a Mermaid diagram; what `update`, `off` and `remove` do; how a backlog shrinks at each `rule check`, what a new break gives, and how a team turns the rule into an error by writing `severity: error` in its rule file; what `rule check` reports about a pack; that a project which chose nothing keeps every language rule.\n\nSpecifications: UC-F7-09 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), BR-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md). Rules: TKT-29 (docs/harness/rules/tkt-29.md), the `readme` skill, plain British English, no em dash. Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/rule`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule` prints nothing.",
    "interface": "",
    "wave": 9
  },
  {
    "id": "K31",
    "title": "README of the commands",
    "agent": "doc-writer",
    "depends_on": [
      "K27"
    ],
    "files": [
      "src/hscaffold/command/README.md",
      "src/hscaffold/command/.graphify/"
    ],
    "brief": "Update `src/hscaffold/command/README.md` for the group `hscaffold rule pack` and its four commands: `add <source> [--version] [--yes]`, `off <rule> [--reason]`, `update <name> [--version] [--yes]` and `remove <name> [--yes]`, with what each one asks, writes and returns as exit code. Read `src/hscaffold/command/rule/pack.py` and the two modules it calls first, and write only what they do.\n\nSpecifications: UC-F7-09 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md). Rules: TKT-29 (docs/harness/rules/tkt-29.md), the `readme` skill, plain British English, no em dash. Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.",
    "interface": "",
    "wave": 9
  }
]
```

</details>
