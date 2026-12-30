# 🎫 T9.51: A replay suite and a plain-session baseline

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T11-07](../../specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md)
- [📌 REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md)
- [📜 D61: Extensible at every level: team-owned files, layered packs, company and personal levels](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)
- [📌 REQ-T06-12: The done check writes one verdict file](../../specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md)
- [📌 REQ-T06-18: Each step records its provider, model, reasoning level and turns](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)
- [📌 REQ-T06-17: Review lenses run in parallel](../../specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md)
- [📜 D42: CI minutes spent where they find faults](../../specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md)
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [⚙️ T11 Documentation](../../specs/03-technical/t11-documentation/README.md)
- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.51 adds two things to the end-to-end tests. Neither changes how the engine behaves (D47, D61). The first is a replay suite in tests/e2e/replay/, beside the existing replay-from-harness.yaml tests, which it leaves alone. It holds three frozen reference tickets on the head-to-head's sample projects, each with its TICKET.md, specifications, start tree, approved PLAN.md and done check. A run under a variant reads tokens, cost, time, rework rounds and review findings from the engine's own records. A comparison reuses the head-to-head's spread and flags a change that is worse on the done check or the review findings. There is a tier trial (one role changed at a time, against a baseline where every step uses the strong tier) and a lens or max-agents trial. The baseline is kept in docs/head-to-head/baseline.json, and a result page plus a release-notes decision check go with it. The catalogue data goes in a new `replay` section of app.yaml. The second is a plain-session contender for the head-to-head in tests/e2e/benchmark/contender/: one claude agent per step, on the strong tier, with no workflow pack. A per-criterion verdict says whether the harness beats it, and the result page shows those verdicts. Eight test-writers come first. The implementers follow, one concern per task, with the stand-in end-to-end mechanics test checked last by the run task. The doc-writers then update the READMEs of tests/e2e/replay, tests/e2e/benchmark, docs/head-to-head and src/hscaffold/conf. No relayed user request was given to this planner.

## 🧐 Assumptions

- The roadmap row names no use case, business rule, entity or flow, so the acceptance criteria cite the requirements and decisions that state them.
- REQ-T11-07 is "proposed, waiting for the owner's confirmation of its (Proposed) items": `tests/e2e/replay/` and the baseline file in `docs/head-to-head/` are Proposed, and the ticket follows them as the roadmap row names both folders.
- `tests/e2e/replay/` already holds end-to-end tests that replay a setup from `harness.yaml`, which the requirement does not mention. The ticket keeps them unchanged and adds the replay suite beside them.
- The specifications do not say which reference tickets are frozen, nor how many between three and five. The plan proposes them, and the person approves them.
- The number of runs and how the spread is computed are not stated for the replay suite. The most conservative option is to reuse the head-to-head's way of taking the spread.
- The format of the baseline file, of the comparison result and of the maintainer's decision in the release notes is not stated.
- The roadmap row lists `src/hscaffold/conf/app.yaml` among the paths, but no specification says which section or keys it holds for the replay suite or the plain session.
- The full paid runs need real tools and credentials: no agent of the ticket installs a credential or starts a paid run, so only the stand-in mechanics are shown as done.
- No measure is stated for when a lens or a higher `max-agents` "finds more than it costs". The plan proposes one, and the person approves it.
- The plan proposes three reference tickets for the person to approve, taken only from the head-to-head samples' briefs. They are reading (T1.01, sample new: ReadingList add, mark_read, unread, with the brief's 50 or 100 contradiction settled at 50), archive (T1.02, sample new, whose start lays a minimal ReadingList over the sample) and monthly (T1.03, sample existing: Ledger.monthly_total).
- The start commit of a reference ticket is frozen as its Git tree id (`start-tree`). The copy's commit hash carries the time of the copy and so cannot be frozen, while the tree depends only on the files.
- The replay suite and the plain-session contender are test-side code under tests/e2e/, like the head-to-head of T9.15. No engine module changes. The new `replay` section of app.yaml is read only by tests/e2e/replay/catalog/catalog.py, so the engine's behaviour is unchanged (D47, D61).
- The spread reuses the head-to-head's RunSummary (median, low, high). A measure is worse beyond the spread when the changed median falls outside the current [low, high] on the worse side. The better direction of each measure is in the `replay` section: done-passed higher, every other measure lower.
- Rework rounds and review findings are read from the engine's own review record, review-findings.json: ReviewRecord.rounds, and blocking plus follow-ups. The frozen done check's verdict is written as the engine's VerdictRecord with VerdictFile, in a judge folder of the run (REQ-T06-12).
- The measure of a review lens or higher max-agents that finds more than it costs is a proposal for the person to approve. It enters only with more findings, no done check worse, and an extra cost of at most the extra findings times finding-cost-max-usd, proposed at 1.0 USD.
- The baseline file is docs/head-to-head/baseline.json, with kebab-case keys release, mode, cost-usd and spreads. It ships as pending until the maintainer's first paid run writes it. The paid replay run writes its result page to docs/head-to-head/replay.md.
- The maintainer's decision for a flagged change is the release-notes line `Replay decision: <change>: <decision>`. No specification states its format.
- The plain session runs `claude -p "<instruction> {brief}" --model opus --output-format json` once per step from specify to merge, with no set-up step, because it has no workflow pack. `opus` is the strong tier of model-catalog.anthropic in app.yaml. Its interventions mirror BMAD's plan. Its commands, like BMAD's, are confirmed by the maintainer before the paid run.
- The real-run steps of a reference ticket (`hscaffold init --config`, or the existing sample's set-up as in harness-scaffold.yaml, then `hscaffold ticket run <ID>`) are confirmed by the maintainer before the paid run. CI replaces the engine with a stand-in engine and the AI tool with the head-to-head's stand-in agent (D42).
- The kind of change for a catalogue tier is spelled `catalog-tier`, since AGENT.md has identifiers use `catalog`.
- Existing tests are kept unchanged (D47, criterion 9). New tests sit beside them, in test_plain.py, session/ and appended tests of page/test_page.py. The maintainer's paid tests/e2e/benchmark/test_full.py, skipped in CI, gains the plain session and its verdicts.
- tests/ and tests/e2e are container folders (README folders above other READMEs, with no project marker), so no task owns their READMEs. The run gives their text to a task if one is blocked by it.
- No relayed user request was given to this planner. The plan acts only on its brief and TICKET.md (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K10](#k10), [K13](#k13), [K16](#k16) | 4 of 4 |
| 3 | [K11](#k11), [K14](#k14), [K15](#k15), [K19](#k19) | 4 of 4 |
| 4 | [K12](#k12), [K18](#k18) | 2 of 2 |
| 5 | [K17](#k17) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the replay catalogue read from app.yaml | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests of the frozen reference tickets and the reference suite | 🧪 test-writer | none | [K10](#k10), [K11](#k11) |
| 1 | [K03](#k03) Tests of one replay run under an engine variant, with a stand-in engine | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K04](#k04) Tests of the replay comparison and its flag | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K05](#k05) Tests of the tier trial and the lens or max-agents trial | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K06](#k06) Tests of the kept baseline, the replay result page and the release decision | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K07](#k07) Tests of the plain-session contender and its per-criterion verdict | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K08](#k08) Stand-in mechanics test and paid run of the replay suite | 🧪 test-writer | none | [K12](#k12) |
| 2 | [K09](#k09) The replay section of app.yaml and its catalogue reader | 🐍 implementer | [K01](#k01) | [K19](#k19), [K12](#k12), [K17](#k17) |
| 2 | [K10](#k10) FrozenTicket and ReferenceSuite, the readers of the frozen reference tickets | 🐍 implementer | [K02](#k02) | [K11](#k11), [K12](#k12) |
| 2 | [K13](#k13) ReplayComparison and MeasureDelta: compare with the baseline and flag | 🐍 implementer | [K04](#k04) | [K14](#k14), [K15](#k15), [K12](#k12) |
| 2 | [K16](#k16) The plain-session contender, its per-criterion verdict and its section of the result page | 🐍 implementer | [K07](#k07) | [K18](#k18) |
| 3 | [K11](#k11) Freeze the three reference tickets: reading, archive and monthly | 🐍 implementer | [K02](#k02), [K10](#k10) | [K12](#k12), [K17](#k17) |
| 3 | [K14](#k14) TierTrial and AdditionTrial: keep a smaller tier, a lens or a higher max-agents only when it pays | 🐍 implementer | [K05](#k05), [K13](#k13) | [K12](#k12), [K17](#k17) |
| 3 | [K15](#k15) The kept baseline file, the replay result page and the release decision | 🐍 implementer | [K06](#k06), [K13](#k13) | [K12](#k12), [K18](#k18), [K17](#k17) |
| 3 | [K19](#k19) README of conf/: the replay section of app.yaml | 📝 doc-writer | [K09](#k09) | none |
| 4 | [K12](#k12) ReplayRun and EngineVariant: one replay of the reference tickets under a variant | 🐍 implementer | [K03](#k03), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K13](#k13), [K14](#k14), [K15](#k15) | [K17](#k17) |
| 4 | [K18](#k18) READMEs of the head-to-head: the plain session and the kept baseline | 📝 doc-writer | [K15](#k15), [K16](#k16) | none |
| 5 | [K17](#k17) README of the replay suite folder | 📝 doc-writer | [K09](#k09), [K11](#k11), [K12](#k12), [K14](#k14), [K15](#k15) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the replay catalogue read from app.yaml"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the frozen reference tickets and the reference suite"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of one replay run under an engine variant, with a stand-in engine"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the replay comparison and its flag"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the tier trial and the lens or max-agents trial"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the kept baseline, the replay result page and the release decision"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the plain-session contender and its per-criterion verdict"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Stand-in mechanics test and paid run of the replay suite"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>The replay section of app.yaml and its catalogue reader"]:::implementer
    K10["K10 · 🐍 implementer<br/>FrozenTicket and ReferenceSuite, the readers of the frozen reference tickets"]:::implementer
    K13["K13 · 🐍 implementer<br/>ReplayComparison and MeasureDelta: compare with the baseline and flag"]:::implementer
    K16["K16 · 🐍 implementer<br/>The plain-session contender, its per-criterion verdict and its section of the result page"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Freeze the three reference tickets: reading, archive and monthly"]:::implementer
    K14["K14 · 🐍 implementer<br/>TierTrial and AdditionTrial: keep a smaller tier, a lens or a higher max-agents only when it pays"]:::implementer
    K15["K15 · 🐍 implementer<br/>The kept baseline file, the replay result page and the release decision"]:::implementer
    K19["K19 · 📝 doc-writer<br/>README of conf/: the replay section of app.yaml"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K12["K12 · 🐍 implementer<br/>ReplayRun and EngineVariant: one replay of the reference tickets under a variant"]:::implementer
    K18["K18 · 📝 doc-writer<br/>READMEs of the head-to-head: the plain session and the kept baseline"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K17["K17 · 📝 doc-writer<br/>README of the replay suite folder"]:::doc_writer
  end
  K01 --> K09
  K02 --> K10
  K04 --> K13
  K07 --> K16
  K02 --> K11
  K10 --> K11
  K05 --> K14
  K13 --> K14
  K06 --> K15
  K13 --> K15
  K09 --> K19
  K03 --> K12
  K08 --> K12
  K09 --> K12
  K10 --> K12
  K11 --> K12
  K13 --> K12
  K14 --> K12
  K15 --> K12
  K15 --> K18
  K16 --> K18
  K09 --> K17
  K11 --> K17
  K12 --> K17
  K14 --> K17
  K15 --> K17
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the replay catalogue read from app.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/e2e/replay/catalog/test_catalog.py`

**Done when:** `uv run pytest tests/e2e/replay/catalog -n 2` collects TestReplayCatalog and fails only because tests.e2e.replay.catalog.catalog does not exist yet. `uv run ruff check tests/e2e/replay/catalog` and `uv run ruff format --check tests/e2e/replay/catalog/test_catalog.py` pass.

**Brief:**

Write the tests of `ReplayCatalog`, the reader of the new `replay` section of `src/hscaffold/conf/app.yaml`. It holds the reference tickets, the kinds of change judged, the additions (review lens, max-agents), the measures, the measures that depend on a model, the flag measures, the better direction of each measure, the default number of runs, the baseline tier and the cost ceiling per finding.

Specifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criteria 1, 2, 3, 5 and 6. REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), the strong-tier baseline. D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): no engine module reads the section. The repository layout is docs/specs/03-technical/repository-layout.md.

What to test:
- The shipped values are exactly the section given in the interface: tickets, changes, additions, measures, model-measures, flag-measures, better, runs 2, baseline-tier strong and finding-cost-max-usd 1.0.
- Every model measure and flag measure is a measure, and every measure has a direction.
- Bad values are refused with ValueError: a list key that holds no list, an unknown model or flag measure, a direction other than higher or lower, a measure with no direction, a bool or a non-int `runs` or one below RUNS_MIN, and a bool, non-number or negative cost.

First read tests/e2e/benchmark/catalog/test_catalog.py and copy the way it feeds bad values to `HeadToHeadCatalog` through an `AppConfigFile`. Use no `unittest.mock`.

Rules (AGENT.md, Tests): one `TestReplayCatalog` class, test names that read as sentences, `pytest.mark.parametrize` for the bad values, and no `__init__.py`. The autouse fixture of tests/e2e/replay/conftest.py skips these tests when git is missing. Do not request its `run` fixture.

Interface (the tests and the code meet on it): Module `tests/e2e/replay/catalog/catalog.py` (import `from tests.e2e.replay.catalog.catalog import ReplayCatalog`).

class ReplayCatalog:  # plain class, no base, built like tests.e2e.benchmark.catalog.catalog.HeadToHeadCatalog
    SECTION: ClassVar[str] = "replay"
    BETTER: ClassVar[Tuple[str, ...]] = ("higher", "lower")
    RUNS_MIN: ClassVar[int] = 2
    config: AppConfigFile  # hscaffold.core.config.app.file.AppConfigFile, read through config.section(SECTION, key)
    def __init__(self, config: Optional[AppConfigFile] = None) -> None  # the shipped app.yaml when None
    def tickets(self) -> List[str]           # key `tickets`, file order
    def changes(self) -> List[str]           # key `changes`
    def additions(self) -> List[str]         # key `additions`
    def measures(self) -> List[str]          # key `measures`
    def model_measures(self) -> List[str]    # key `model-measures`; ValueError when one is not in measures()
    def flag_measures(self) -> List[str]     # key `flag-measures`; ValueError when one is not in measures()
    def better(self) -> Dict[str, str]       # key `better`; ValueError when it is no mapping, a measure has no entry, or a value is not in BETTER
    def runs(self) -> int                    # key `runs`; ValueError when it is a bool, not an int, or below RUNS_MIN
    def baseline_tier(self) -> str           # key `baseline-tier`
    def finding_cost_max_usd(self) -> float  # key `finding-cost-max-usd`; ValueError when a bool, not an int or float, or negative
    Every list key that holds no list raises ValueError("Invalid &lt;key>: &lt;value!r>. Must be a list.").

The shipped section, added to src/hscaffold/conf/app.yaml right after the `head-to-head` section, under one comment line citing REQ-T11-07:
replay:
  tickets: [reading, archive, monthly]
  changes: [workflow-pack, agent-pack, brief-template, catalog-tier]
  additions: [review-lens, max-agents]
  measures: [done-passed, tokens, cost-usd, time-s, rework-rounds, review-findings]
  model-measures: [done-passed, tokens, cost-usd, time-s, rework-rounds, review-findings]
  flag-measures: [done-passed, review-findings]
  better: {done-passed: higher, tokens: lower, cost-usd: lower, time-s: lower, rework-rounds: lower, review-findings: lower}
  runs: 2
  baseline-tier: strong
  finding-cost-max-usd: 1.0

### <a id="k02"></a>K02: Tests of the frozen reference tickets and the reference suite

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/e2e/replay/reference/test_ticket.py`
- `tests/e2e/replay/reference/test_suite.py`

**Done when:** `uv run pytest tests/e2e/replay/reference -n 2` collects TestFrozenTicket and TestReferenceSuite and fails only because the modules and the frozen data do not exist yet. `uv run ruff check tests/e2e/replay/reference` passes.

**Brief:**

Write the tests of `FrozenTicket`, one frozen reference ticket, and `ReferenceSuite`, the three to five tickets of the replay suite.

Specifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criterion 1: three to five reference tickets on the head-to-head's sample projects, each frozen with its TICKET.md, its specifications, its start commit, its approved plan and the done check that judges it. REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md) covers the done check. REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md) covers the samples. The layout is docs/specs/03-technical/repository-layout.md.

test_ticket.py, class TestFrozenTicket. Use frozen folders you write under tmp_path, and the shipped ones:
- Each accessor reads its key.
- A missing descriptor, or one that is no mapping, is refused by its path.
- check() refuses, by name, each missing piece listed in the interface: TICKET.md, PLAN.md without the approval line, a bad id, sample or start-tree, no step, a bad step kind, negative interventions, no done check.
- start() into an empty folder gives a Git repository whose HEAD tree equals start_tree(). It holds docs/tickets/&lt;id>/TICKET.md, PLAN.md and the spec pages under docs/specs/, and the start/ files with their stored names.
- start() refuses a target that is not empty.
- acceptance() copies the .txt files with their stored names.
- For each shipped ticket (reading, archive, monthly), check() passes and tree(start(tmp)) == start_tree().

test_suite.py, class TestReferenceSuite:
- The suite of the shipped names (`reading`, `archive`, `monthly`) passes check().
- Its tickets() come in the order given.
- Every sample is one of SampleProject.NAMES.
- check() refuses 2 names and 6 names, a repeated name and a repeated ticket id. Write these refusal cases in tmp folders.

Git is needed. The autouse fixture of tests/e2e/replay/conftest.py skips these tests without it. Do not request that conftest's `run` fixture. Rules: AGENT.md Tests, one Test class per file, no mocks, pytest.raises(ValueError, match=...).

Interface (the tests and the code meet on it): Module `tests/e2e/replay/reference/ticket.py`:
class FrozenTicket:  # plain class, no base
    FOLDER: ClassVar[Path] = Path(__file__).resolve().parent   # tests/e2e/replay/reference/
    DESCRIPTOR: ClassVar[str] = "ticket.yaml"
    TICKET_FILE: ClassVar[str] = "TICKET.md"
    PLAN_FILE: ClassVar[str] = "PLAN.md"
    HARNESS_FILE: ClassVar[str] = "harness.yaml"
    SPEC_FOLDER: ClassVar[str] = "spec"
    START_FOLDER: ClassVar[str] = "start"
    ACCEPTANCE_FOLDER: ClassVar[str] = "acceptance"
    APPROVED: ClassVar[str] = "**Plan:** 🟢 Approved"
    ID_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"
    name: str; folder: Path (= &lt;folder or FOLDER>/&lt;name>); document: Dict[str, JsonValue]
    def __init__(self, name: str, folder: Optional[Path] = None) -> None  # reads &lt;folder>/&lt;name>/ticket.yaml; ValueError naming the path when it is missing or holds no mapping
    def ticket_id(self) -> str      # key `id`; ValueError unless it matches ID_PATTERN
    def sample(self) -> str         # key `sample`; ValueError unless in SampleProject.NAMES (tests.e2e.benchmark.sample.sample)
    def start_tree(self) -> str     # key `start-tree`; ValueError unless 40 lower-case hexadecimal characters
    def steps(self) -> List[PlannedCommand]       # key `steps`: list of {step, kind, run, interventions} -> PlannedCommand(step, kind, arguments=run, interventions) of tests.e2e.benchmark.contender.command
    def done_check(self) -> List[PlannedCommand]  # key `done-check`: list of {name, run} -> PlannedCommand(step=name, kind="command", arguments=run, interventions=0)
    def specifications(self) -> List[Path]        # the *.md files of spec/, sorted
    def check(self) -> None   # ValueError naming the first missing piece: TICKET.md, PLAN.md, harness.yaml, at least one spec/ page, PLAN.md without APPROVED, a bad id, sample or start-tree, no step, a step kind not in ("command", "agent"), a negative interventions, no done check
    def acceptance(self, target: Path) -> Path    # copies acceptance/*.txt into target under SampleProject.stored_name; returns target
    def start(self, target: Path) -> Path         # SampleProject(sample()).copy(target); lays every start/**/*.txt file under target at its relative path with stored_name; writes TICKET.md and PLAN.md to docs/tickets/&lt;id>/ and each spec page to docs/specs/&lt;page name>; commits them in one commit (local identity, commit.gpgsign false, --no-verify, every GIT_* variable left out of the environment); returns target. ValueError when target exists and is not empty
    def tree(self, project: Path) -> str          # `git rev-parse HEAD^{tree}` run in project, stripped
    Invariant: tree(start(an empty folder)) == start_tree().

Module `tests/e2e/replay/reference/suite.py`:
class ReferenceSuite:
    TICKETS_MIN: ClassVar[int] = 3
    TICKETS_MAX: ClassVar[int] = 5
    names: List[str]; folder: Path
    def __init__(self, names: Sequence[str], folder: Optional[Path] = None) -> None   # folder defaults to FrozenTicket.FOLDER
    def tickets(self) -> List[FrozenTicket]   # one per name, in order
    def check(self) -> None   # ValueError when the count is outside [TICKETS_MIN, TICKETS_MAX], a name or a ticket id repeats, or a ticket's check() fails

Frozen data, one folder per reference ticket in tests/e2e/replay/reference/&lt;name>/: ticket.yaml, TICKET.md, PLAN.md, harness.yaml, spec/&lt;page>.md, acceptance/test-&lt;name>.py.txt, and for archive start/src/reading/reading.py.txt. The shipped tickets are reading (T1.01, sample new), archive (T1.02, sample new) and monthly (T1.03, sample existing).
ticket.yaml shape:
id: T1.01
sample: new
start-tree: &lt;40 hexadecimal characters>
steps:
  - {step: set-up, kind: command, run: [cp, '{ticket}/harness.yaml', '{project}/harness.yaml'], interventions: 0}
  - {step: set-up, kind: agent, run: ['{engine}', init, --config, '{project}/harness.yaml'], interventions: 0}
  - {step: run, kind: agent, run: ['{engine}', ticket, run, '{id}'], interventions: 1}
done-check:
  - {name: acceptance, run: [&lt;the command that runs the hidden acceptance tests of {acceptance} on {project}>]}
The steps may use the placeholders {engine}, {project}, {ticket} (the frozen folder), {id}, {run} and {acceptance}.

### <a id="k03"></a>K03: Tests of one replay run under an engine variant, with a stand-in engine

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/e2e/replay/run/test_run.py`
- `tests/e2e/replay/run/stand_in_engine.py`

**Done when:** `uv run pytest tests/e2e/replay/run -n 2` collects TestReplayRun and fails only because tests.e2e.replay.run.run and tests.e2e.replay.run.variant do not exist yet. `uv run ruff check tests/e2e/replay/run` passes.

**Brief:**

Write the stand-in engine helper and the tests of `ReplayRun` and `EngineVariant`. A replay run takes each frozen reference ticket from its start, runs its frozen steps with one engine variant, and runs its done check into one verdict file. It then reads the rework rounds and the review findings from the engine's review record.

Specifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criteria 2 and 7 (stand-in agents in CI). REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md): one verdict.json. D42 (docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md). REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md): the usage wrapper.

stand_in_engine.py: write `StandInEngine` exactly as the interface says. It is a helper class in its own file, like tests/e2e/benchmark/agent/stand_in_agent.py. To write a valid record, read hscaffold.model.module.ticket.review.record.record.ReviewRecord, hscaffold.model.module.ticket.review.finding.finding.ReviewFinding and hscaffold.model.module.ticket.review.enums.

test_run.py, class TestReplayRun. Build a frozen ticket under tmp_path with a short `ticket.yaml`, using FrozenTicket(name, folder). The engine is StandInEngine. The agent is tests.e2e.benchmark.agent.stand_in_agent.StandInAgent behind tests.e2e.benchmark.agent.wrapper.AgentWrapper, with the usage in a UsageLog, as tests/e2e/benchmark/run/test_run.py does. Assert that:
- run() gives one ContenderMeasures per ticket, contender = variant name, sample = ticket name, version = variant name.
- `values` holds exactly done-passed, tokens, cost-usd, time-s, rework-rounds and review-findings.
- rework-rounds and review-findings are the stand-in's rounds and findings, and tokens and cost are what the usage log holds.
- The verdict file of verdict_file() exists and holds every done-check command with its exit code. done-passed is 1.0 for a passing check (`true`) and 0.0 for a failing one (`false`).
- An override fills its placeholder, and an override named like a base placeholder is refused with ValueError.
- A missing review record gives 0 rounds and 0 findings.

Skip on win32 (shebang scripts). Git and python3 are needed. Rules: AGENT.md Tests, no mocks, no `run` fixture of tests/e2e/replay/conftest.py.

Interface (the tests and the code meet on it): Module `tests/e2e/replay/run/variant.py`:
class EngineVariant(NamedTuple):
    name: str                  # "current", "changed" or a trial's name, kebab-case
    engine: Path               # the hscaffold script the variant runs
    overrides: Dict[str, str]  # extra placeholder values for the frozen steps

Module `tests/e2e/replay/run/run.py`:
class ReplayRun:
    JUDGE_FOLDER: ClassVar[str] = "judge"
    PLACEHOLDERS: ClassVar[Tuple[str, ...]] = ("engine", "project", "ticket", "id", "run", "acceptance")
    tickets: List[FrozenTicket]; work: Path (absolute); environment: Dict[str, str]; usage: UsageLog
    def __init__(self, tickets: Sequence[FrozenTicket], work: Path, environment: Dict[str, str], usage: UsageLog) -> None
    def folder(self, variant: EngineVariant, ticket: FrozenTicket) -> Path   # work / variant.name / ticket.name
    def verdict_file(self, variant: EngineVariant, ticket: FrozenTicket) -> VerdictFile   # VerdictFile(folder(variant, ticket) / JUDGE_FOLDER, ticket.ticket_id())
    def run(self, variant: EngineVariant) -> List[ContenderMeasures]
        For each ticket, in order:
        - ticket.check(); ticket.start(folder / "project"); ticket.acceptance(folder / "acceptance").
        - The values are {engine: str(variant.engine), project, ticket: str(ticket.folder), id: ticket.ticket_id(), run: str(folder), acceptance}, plus variant.overrides.
        - Every step goes through StepRunner(environment, values, usage).run(variant.name, ticket.name, command, project), and every done-check command through the same runner.
        - It writes VerdictRecord(ticket=id, passed=every exit code is 0, checks=[VerdictCheck(name=command.step, command=the arguments with their placeholders replaced, exit_code, status=the passed or failed member of CheckStatus)]) with verdict_file(...).write(record).
        - It reads ReviewRecordFile(project / "docs" / "tickets" / id).read(). None gives 0 rounds and 0 findings.
        - It returns ContenderMeasures(contender=variant.name, sample=ticket.name, version=variant.name, values, steps). `values` has exactly: done-passed (1.0 when the record passed, else 0.0), tokens (the sum of the input and output tokens of the steps), cost-usd and time-s (sums over the steps, the done check left out), rework-rounds (ReviewRecord.rounds), review-findings (len(blocking) + len(follow_ups)). `steps` holds the MeasuredStep of the frozen steps only.
    Raises ValueError when a ticket fails check(), an override key is one of PLACEHOLDERS, or a placeholder has no value.

Module `tests/e2e/replay/run/stand_in_engine.py` (test helper):
class StandInEngine:
    NAME: ClassVar[str] = "hscaffold"
    VERSION: ClassVar[str] = "0.0.0+stand-in"
    def write(self, folder: Path, rounds: int, findings: int) -> Path
        Writes the executable &lt;folder>/hscaffold (shebang sys.executable, chmod 0o755) and returns its path. The script:
        - `--version` prints VERSION.
        - `init ...` exits 0.
        - `ticket run <id>` calls `claude -p stand-in --output-format json` from the PATH once and prints its output. It then writes docs/tickets/&lt;id>/tests-evidences/review-findings.json in the working folder as a valid ReviewRecord (ticket=&lt;id>, a ReviewMode value, rounds=rounds, follow-ups holding `findings` valid ReviewFinding items) and exits 0.
        - Any other command exits 2.

Existing interfaces used:
- StepRunner(environment: Dict[str, str], values: Dict[str, str], usage: UsageLog, timeout_s: Optional[int] = None).run(contender, sample, command: PlannedCommand, project: Path) -> MeasuredStep, and .arguments(command) -> List[str] (tests.e2e.benchmark.step.step).
- UsageLog(path) (tests.e2e.benchmark.agent.usage).
- ContenderMeasures(contender, sample, version, values: Dict[str, float], steps: List[MeasuredStep]) (tests.e2e.benchmark.measure.measure).
- VerdictFile(git_dir: Path, ticket: str) with .path, .write(record) and .read() (hscaffold.module.ticket.verdict.verdict).
- VerdictRecord(ticket, passed, checks) (hscaffold.model.module.ticket.verdict.record.record).
- VerdictCheck(name, command, exit_code, status, output, reason, failures) (hscaffold.model.module.ticket.verdict.check.check).
- CheckStatus (hscaffold.model.module.ticket.verdict.enums).
- ReviewRecordFile(folder).read() -> Optional[ReviewRecord] (hscaffold.module.ticket.review.record.record).
- FrozenTicket (tests.e2e.replay.reference.ticket).

### <a id="k04"></a>K04: Tests of the replay comparison and its flag

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/e2e/replay/comparison/test_comparison.py`

**Done when:** `uv run pytest tests/e2e/replay/comparison -n 2` collects TestReplayComparison and fails only because the comparison modules do not exist yet. `uv run ruff check tests/e2e/replay/comparison` passes.

**Brief:**

Write the tests of `ReplayComparison` and `MeasureDelta`. The comparison takes the spreads of the current version (or the recorded baseline) and of the changed version, per ticket and measure. It says which measures are worse beyond the spread, and it flags the change when one of them is a flag measure.

Specifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criteria 2 and 3. REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criterion 5: the spread of repeated runs, here the head-to-head's RunSummary.

class TestReplayComparison. Build MeasureSpread and ContenderMeasures values by hand, with no run. Assert that:
- spreads() equals RunSummary(model_measures).spreads(runs).
- compare() gives one delta per (ticket, measure), sorted by ticket then measure, matched across the two sides whatever the contender name, with `better` taken from the directions.
- worse() follows the rule of the interface for lower and higher, on the edges too: a median equal to the high, or to the low, is not worse. An unknown direction raises ValueError.
- compare() refuses two sides that do not hold the same (ticket, measure) pairs.
- flagged() is True when done-passed or review-findings is worse beyond the spread. It is False when only tokens, cost or time are worse, and False when nothing is worse.

Parametrise the cases. Rules: AGENT.md Tests, no mocks.

Interface (the tests and the code meet on it): Module `tests/e2e/replay/comparison/delta.py`:
class MeasureDelta(NamedTuple):
    ticket: str             # the reference ticket's name (MeasureSpread.sample)
    measure: str
    better: str             # "higher" or "lower"
    current: MeasureSpread  # tests.e2e.benchmark.spread.spread.MeasureSpread, of the current version or the recorded baseline
    changed: MeasureSpread
    worse: bool             # changed worse than current beyond current's spread

Module `tests/e2e/replay/comparison/comparison.py`:
class ReplayComparison:
    better: Dict[str, str]; model_measures: List[str]; flag_measures: List[str]
    def __init__(self, better: Dict[str, str], model_measures: Sequence[str], flag_measures: Sequence[str]) -> None
    def worse(self, better: str, current: MeasureSpread, changed: MeasureSpread) -> bool
        # "lower": changed.median > current.high; "higher": changed.median &lt; current.low; ValueError for any other value
    def spreads(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[MeasureSpread]
        # RunSummary(model_measures).spreads(runs) of tests.e2e.benchmark.spread.summary, with its ValueError on no run or on runs that differ
    def compare(self, current: Sequence[MeasureSpread], changed: Sequence[MeasureSpread]) -> List[MeasureDelta]
        # pairs the spreads by (sample, measure) and ignores the contender; one delta per measure of `better` found on both sides, sorted by ticket then measure
        # ValueError when the two sides do not hold the same (sample, measure) pairs
    def flagged(self, deltas: Sequence[MeasureDelta]) -> bool
        # True when a delta whose measure is in flag_measures is worse

Existing: MeasureSpread(contender: str, sample: str, measure: str, median: float, low: float, high: float, runs: int). ContenderMeasures(contender, sample, version, values: Dict[str, float], steps: List[MeasuredStep]) (tests.e2e.benchmark.measure.measure). RunSummary(model_measures: Sequence[str]).spreads(runs) -> List[MeasureSpread].

### <a id="k05"></a>K05: Tests of the tier trial and the lens or max-agents trial

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/e2e/replay/trial/test_tier.py`
- `tests/e2e/replay/trial/test_addition.py`

**Done when:** `uv run pytest tests/e2e/replay/trial -n 2` collects TestTierTrial and TestAdditionTrial and fails only because the trial modules (and the comparison they import) do not exist yet. `uv run ruff check tests/e2e/replay/trial` passes.

**Brief:**

Write the tests of `TierTrial` and `AdditionTrial`.

Specifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criteria 5 and 6. REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), criterion 4: one role changed at a time, kept only if it wins. REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md): the review lenses.

test_tier.py, class TestTierTrial:
- check_baseline passes when every role is on the strong tier, and refuses, by name, the first role that is not, and an empty mapping.
- changed_role gives the one role that differs, and refuses no change, two changes and different role sets.
- kept is True when the trial's spreads stay within the baseline's on every measure, even when it is cheaper, and False when any measure is worse beyond the spread.

test_addition.py, class TestAdditionTrial:
- gain sums, over the tickets, the extra findings and the extra cost.
- enters is True when the addition finds more at a cost within the ceiling. It is False when it finds nothing more, when it costs more than the extra findings times finding_cost_max_usd, and when a done-passed delta is worse.
- A side that lacks review-findings or cost-usd for a ticket, or whose tickets differ, is refused with ValueError.

Build a real ReplayComparison from the shipped directions: better={done-passed: higher, tokens: lower, cost-usd: lower, time-s: lower, rework-rounds: lower, review-findings: lower}, model measures the same six, flag measures [done-passed, review-findings]. Build the MeasureSpread values by hand. Rules: AGENT.md Tests, no mocks.

Interface (the tests and the code meet on it): Module `tests/e2e/replay/trial/tier.py`:
class TierTrial:
    comparison: ReplayComparison; baseline_tier: str
    def __init__(self, comparison: ReplayComparison, baseline_tier: str = "strong") -> None
    def check_baseline(self, tiers: Dict[str, str]) -> None   # role -> tier; ValueError naming the first role whose tier is not baseline_tier, or when tiers is empty
    def changed_role(self, baseline: Dict[str, str], trial: Dict[str, str]) -> str   # the one role whose tier differs; ValueError when the role sets differ, when no role differs, or when more than one does (one role changed at a time)
    def kept(self, baseline: Sequence[MeasureSpread], trial: Sequence[MeasureSpread]) -> bool   # True when no delta of comparison.compare(baseline, trial) is worse, on any measure

Module `tests/e2e/replay/trial/addition.py`:
class AdditionTrial:
    FINDINGS: ClassVar[str] = "review-findings"
    COST: ClassVar[str] = "cost-usd"
    DONE: ClassVar[str] = "done-passed"
    comparison: ReplayComparison; finding_cost_max_usd: float
    def __init__(self, comparison: ReplayComparison, finding_cost_max_usd: float) -> None
    def gain(self, without: Sequence[MeasureSpread], with_addition: Sequence[MeasureSpread]) -> Tuple[float, float]
        # (extra findings, extra cost in USD): the sums over the tickets of with_addition's median minus without's median, of FINDINGS and of COST
        # ValueError when either side lacks FINDINGS or COST for a ticket, or the tickets differ
    def enters(self, without: Sequence[MeasureSpread], with_addition: Sequence[MeasureSpread]) -> bool
        # True only when extra findings > 0, no DONE delta of comparison.compare(without, with_addition) is worse, and extra cost &lt;= extra findings * finding_cost_max_usd

Used: ReplayComparison(better: Dict[str, str], model_measures: Sequence[str], flag_measures: Sequence[str]) with worse(better, current, changed) -> bool, compare(current, changed) -> List[MeasureDelta], flagged(deltas) -> bool (tests.e2e.replay.comparison.comparison). MeasureDelta(ticket, measure, better, current, changed, worse) (tests.e2e.replay.comparison.delta). MeasureSpread(contender, sample, measure, median, low, high, runs) (tests.e2e.benchmark.spread.spread).

### <a id="k06"></a>K06: Tests of the kept baseline, the replay result page and the release decision

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/e2e/replay/baseline/test_baseline.py`
- `tests/e2e/replay/result/test_page.py`
- `tests/e2e/replay/result/test_decision.py`

**Done when:** `uv run pytest tests/e2e/replay/baseline tests/e2e/replay/result -n 2` collects the three classes and fails only because the modules and baseline.json do not exist yet. `uv run ruff check tests/e2e/replay/baseline tests/e2e/replay/result` passes.

**Brief:**

Write the tests of `ReplayBaseline` and `BaselineRecord` (the baseline kept with the release in docs/head-to-head/baseline.json), `ReplayPage` (the replay result) and `ReleaseDecision` (a flagged change ships only with the maintainer's decision in the release notes).

Specifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criteria 2, 3, 7 (cost reported) and 8 (baseline kept with the release). REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criterion 7: tokens and cost reported.

test_baseline.py, class TestReplayBaseline:
- write then read round-trips a record with spreads. The JSON has kebab-case keys, spreads sorted by sample then measure, indent 2 and a final newline.
- The shipped docs/head-to-head/baseline.json reads as pending, with release `unreleased`, cost 0.0 and no spread, and pending() is True.
- read refuses, by path, a missing file, a file that is not JSON, one that is no mapping, a missing or extra key, and an unknown mode. write refuses an unknown mode.

test_page.py, class TestReplayPage:
- render starts with TITLE and holds SECTIONS in order, one table row per delta with "median [low, high]", and "yes" or "no".
- It holds FLAG_LINE when flagged and CLEAR_LINE when not, STAND_IN_LINE in stand-in mode only, and the cost to 4 decimals.
- An unknown mode is refused. write creates the parent folder.

test_decision.py, class TestReleaseDecision:
- line formats the decision and refuses an empty change or decision.
- recorded finds the line, with or without a leading "- ", and not for another change or an empty decision.
- ships is True when the change is not flagged, or flagged and recorded, and False when flagged and not recorded.

Rules: AGENT.md Tests, no mocks.

Interface (the tests and the code meet on it): Module `tests/e2e/replay/baseline/record.py`:
class BaselineRecord(NamedTuple):
    release: str                  # the release the paid run was made for, "unreleased" before any
    mode: str                     # one of "pending", "stand-in", "full"
    cost_usd: float               # the cost of the run that recorded it
    spreads: List[MeasureSpread]  # tests.e2e.benchmark.spread.spread.MeasureSpread

Module `tests/e2e/replay/baseline/baseline.py`:
class ReplayBaseline:
    PATH: ClassVar[Path] = Path(__file__).resolve().parents[4] / "docs" / "head-to-head" / "baseline.json"
    MODES: ClassVar[Tuple[str, ...]] = ("pending", "stand-in", "full")
    path: Path
    def __init__(self, path: Optional[Path] = None) -> None   # PATH when None
    def read(self) -> BaselineRecord   # ValueError naming the path when the file is missing, is not JSON, is not a mapping, lacks a key or has an extra one, or holds a mode not in MODES
    def write(self, record: BaselineRecord) -> Path
        # ValueError on a mode not in MODES
        # writes UTF-8 JSON, indent 2, a final newline, kebab-case keys: {"release", "mode", "cost-usd", "spreads": [{"contender", "sample", "measure", "median", "low", "high", "runs"}]}, spreads sorted by sample then measure
        # creates the parent folder; returns path
    def pending(self) -> bool   # read().mode == "pending"
The shipped docs/head-to-head/baseline.json is {"release": "unreleased", "mode": "pending", "cost-usd": 0.0, "spreads": []}.

Module `tests/e2e/replay/result/page.py`:
class ReplayPage:
    TITLE: ClassVar[str] = "# The replay suite: the result"
    MODES: ClassVar[Tuple[str, ...]] = ("stand-in", "full")
    STAND_IN_LINE: ClassVar[str] = "Stand-in agents: no measure holds until the paid run."
    FLAG_LINE: ClassVar[str] = "Flagged: worse than the baseline beyond the spread. It ships only with the maintainer's decision in the release notes."
    CLEAR_LINE: ClassVar[str] = "Not flagged: within the spread of the baseline."
    SECTIONS: ClassVar[Tuple[str, ...]] = ("## Change", "## Comparison", "## Verdict", "## Cost")
    def render(self, change: str, kind: str, deltas: Sequence[MeasureDelta], flagged: bool, mode: str, cost_usd: float) -> str
        # TITLE, then SECTIONS in order, then a final newline:
        # - Change: the change, its kind and the mode, with STAND_IN_LINE in stand-in mode.
        # - Comparison: a table Ticket | Measure | Current | Changed | Worse. A spread is written "median [low, high]"; Worse is "yes" or "no".
        # - Verdict: FLAG_LINE or CLEAR_LINE.
        # - Cost: "&lt;cost_usd to 4 decimals> USD".
        # ValueError for a mode not in MODES
    def write(self, text: str, target: Path) -> Path   # UTF-8, creates the parent folder, returns target

Module `tests/e2e/replay/result/decision.py`:
class ReleaseDecision:
    PREFIX: ClassVar[str] = "Replay decision:"
    def line(self, change: str, decision: str) -> str   # "Replay decision: &lt;change>: &lt;decision>"; ValueError when either is empty after strip
    def recorded(self, change: str, notes: str) -> bool   # a line of notes, stripped of a leading "- ", starts with "Replay decision: &lt;change>: " and is followed by a non-empty decision
    def ships(self, change: str, flagged: bool, notes: str) -> bool   # not flagged, or recorded(change, notes)

Used: MeasureDelta(ticket, measure, better, current: MeasureSpread, changed: MeasureSpread, worse: bool) (tests.e2e.replay.comparison.delta). MeasureSpread(contender, sample, measure, median, low, high, runs).

### <a id="k07"></a>K07: Tests of the plain-session contender and its per-criterion verdict

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/e2e/benchmark/contender/test_plain.py`
- `tests/e2e/benchmark/session/test_comparison.py`
- `tests/e2e/benchmark/session/test_stand_in.py`
- `tests/e2e/benchmark/page/test_page.py`
- `tests/e2e/benchmark/test_full.py`

**Done when:** `uv run pytest tests/e2e/benchmark/contender tests/e2e/benchmark/session tests/e2e/benchmark/page -n 2` collects the new classes and fails only on the missing plain-session plan and session modules and the new render parameter. Every test that existed before still passes. `uv run ruff check tests/e2e/benchmark` passes.

**Brief:**

Write the tests of the plain-session contender of the head-to-head. It is one plain session of the same AI tool: one agent, the strong tier, no workflow pack, the same brief. The result must say, per criterion, whether the harness beats it.

Specifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criterion 4 and its Tests line (a plain-session contender added to the head-to-head's stand-in run). REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criterion 8. D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): the tests that passed before pass unchanged, so **never change or remove an existing test**: add new ones only.

- contender/test_plain.py, class TestPlainSessionPlan:
  - ContenderPlan("plain-session", v).check(catalog.steps(), catalog.samples()) passes.
  - BASELINE is in CONTENDERS, and so is SUBJECT.
  - set-up holds no command for either sample.
  - Each step from specify to merge has exactly one command for each sample, an `agent` one holding "{brief}".
  - Every agent command has `--model` followed by the `strong` tier of AppConfigFile().section("model-catalog", "anthropic")["tiers"].
  - No argument names {engine} or {plan}, probes() is empty, and additions() is [].
- session/test_comparison.py, class TestPlainSessionComparison: build a ScoreMatrix by hand. Check beaten True or False for higher and lower, False on a tie, None when either value is None, one verdict per row in order, and ValueError on an unknown better.
- session/test_stand_in.py, class TestPlainSessionStandIn: a stand-in head-to-head with the subject and the plain session, built like tests/e2e/benchmark/run/test_run.py (EngineInstall, StandInAgent, AgentWrapper, HeadToHead, RUNS = 2, the same skip marks and timeout). Assert that:
  - Both contenders are measured on every measure and check for both samples.
  - The plain session's steps contain no install of the engine.
  - The verdicts have one row per criterion.
  - The rendered page holds ResultPage.PLAIN_SESSION_SECTION with one row per criterion.
  - ClaimCheck finds no claim.
- page/test_page.py: append tests only. render without verdicts gives the same text as before. With verdicts, the section comes right after "## Gaps" and shows yes, no and not measured.
- test_full.py, the maintainer's paid run, skipped in CI: add the plain session. Give it a version entry under ContenderPlan.BASELINE (the string "installed", since its version is read from `claude --version`), pass PlainSessionComparison().verdicts(matrix) to render, and keep its current asserts.

Rules: AGENT.md Tests, no mocks.

Interface (the tests and the code meet on it): Changed module `tests/e2e/benchmark/contender/contender.py`, class ContenderPlan:
    CONTENDERS: ClassVar[Tuple[str, ...]] = ("bmad", "openspec", "harness-scaffold", "plain-session")
    SUBJECT: ClassVar[str] = "harness-scaffold"   (unchanged)
    BASELINE: ClassVar[str] = "plain-session"     (new: the plain session of the same AI tool)
    Every other member is unchanged.

New plan file `tests/e2e/benchmark/contender/plain-session.yaml`, read by ContenderPlan("plain-session", version):
    requires: [claude, git]
    version: [claude, --version]
    probes: {}, and no `additions` key
    steps:
      install: for new and existing, one `command` [claude, --version] with interventions 0
      set-up: new: [] and existing: [] (no workflow pack, no engine)
      specify, plan, build, review, merge: for each sample exactly one `agent` command
        [claude, -p, "&lt;the instruction of the step> {brief}", --model, opus, --output-format, json]
        with interventions specify 1, plan 1, build 0, review 0, merge 1
    No argument holds {engine} or {plan}. `opus` is the `strong` tier of model-catalog.anthropic.tiers in src/hscaffold/conf/app.yaml.

New module `tests/e2e/benchmark/session/verdict.py`:
class CriterionVerdict(NamedTuple):
    criterion_id: str
    title: str
    subject: Optional[float]   # the subject's value on the criterion's measure, None when not measured
    baseline: Optional[float]  # the plain session's value, None when not measured
    beaten: Optional[bool]     # True when the subject is strictly better in the criterion's `better` direction, False when not (a tie included), None when either is not measured

New module `tests/e2e/benchmark/session/comparison.py`:
class PlainSessionComparison:
    subject: str; baseline: str
    def __init__(self, subject: str = "harness-scaffold", baseline: str = "plain-session") -> None
    def verdicts(self, matrix: ScoreMatrix) -> List[CriterionVerdict]   # one per matrix.rows, in order, from row.values.get(subject), row.values.get(baseline) and row.criterion.better; ValueError when better is neither "higher" nor "lower"

Changed module `tests/e2e/benchmark/page/page.py`, class ResultPage:
    PLAIN_SESSION_SECTION: ClassVar[str] = "## Against a plain session"   (new; SECTIONS unchanged)
    def render(self, matrix: ScoreMatrix, spreads: Sequence[MeasureSpread], unstable: Sequence[str], mode: str, verdicts: Optional[Sequence[CriterionVerdict]] = None) -> str
        # the same output as today when verdicts is None
        # otherwise PLAIN_SESSION_SECTION comes right after the "## Gaps" section, with a table Criterion | Harness-Scaffold | Plain session | Harness-Scaffold beats it
        # a value is "not measured" when None, and the last cell is "yes", "no" or "not measured"

Existing: ScoreMatrix(rows: List[ScoredCriterion], gaps, versions, usage, tracked) (tests.e2e.benchmark.score.matrix). ScoredCriterion(criterion: Criterion, values: Dict[str, Optional[float]], ranks: Dict[str, int], winner: Optional[str]) (tests.e2e.benchmark.score.row). Criterion(id, title, measure, better, next_step, nobody_wins) (tests.e2e.benchmark.catalog.criterion).

### <a id="k08"></a>K08: Stand-in mechanics test and paid run of the replay suite

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/e2e/replay/test_mechanics.py`
- `tests/e2e/replay/test_paid.py`

**Done when:** `uv run pytest tests/e2e/replay/test_mechanics.py tests/e2e/replay/test_paid.py -n 2` collects TestReplayMechanics and TestPaidReplay. The paid class is skipped, and the mechanics class fails only because the replay modules do not exist yet. `uv run ruff check tests/e2e/replay/test_mechanics.py tests/e2e/replay/test_paid.py` passes.

**Brief:**

Write the end-to-end tests of the replay suite: the stand-in mechanics CI runs on every pull request that changes the suite, and the maintainer's paid run.

Specifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), every criterion, and its Tests line: a pack change replayed, compared and flagged when worse, and a lens kept or refused by its result. D42 (docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md): stand-in agents in CI, paid runs by the maintainer. D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md). REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md).

test_mechanics.py, class TestReplayMechanics. Skip on win32, and when git or python3 is missing. Use a class-scoped fixture like tests/e2e/benchmark/run/test_run.py.
- Build ReferenceSuite(ReplayCatalog().tickets()) and check it.
- Write the stand-in agent and wrapper (tests.e2e.benchmark.agent) and three StandInEngine variants: `current` (rounds 1, findings 1), `changed` (rounds 1, findings 4) and `lens` (rounds 1, findings 3).
- Run ReplayRun RUNS = ReplayCatalog().runs() times per variant, each run in a fresh work folder.
- Assert that:
  - Each ticket has every catalogue measure on both sides.
  - compare() of current against changed flags the change on review-findings.
  - ReplayPage holds FLAG_LINE.
  - ReleaseDecision().ships is False without a decision line in the notes and True with one.
  - current against an equal second `current` run is not flagged.
  - ReplayBaseline written to a tmp path with mode stand-in reads back the same spreads.
  - AdditionTrial(comparison, ReplayCatalog().finding_cost_max_usd()) lets `lens` enter against `current`, since it finds more at the same stand-in cost, and refuses `current` against itself.
  - TierTrial keeps a trial equal to the baseline, and its check_baseline refuses a mapping with one role on `mid`.

test_paid.py, class TestPaidReplay. Skip unless HSCAFFOLD_REPLAY_FULL=1, and when claude, uv or git is missing. It reads:
- HSCAFFOLD_REPLAY_CHANGED: the hscaffold script of the changed engine.
- HSCAFFOLD_REPLAY_CHANGE: the change's name.
- HSCAFFOLD_REPLAY_KIND: one of ReplayCatalog().changes().
- HSCAFFOLD_REPLAY_RELEASE: the release.
- HSCAFFOLD_REPLAY_RUNS: optional, default ReplayCatalog().runs().
The current engine is EngineInstall of the source tree (tests.e2e.benchmark.install.install). The test:
- Runs both variants with the real claude behind AgentWrapper.
- Writes ReplayPage, in full mode and with the cost from the usage log, to the page replay.md of the folder docs/head-to-head/ (the page is created by this paid run, never by a task).
- Writes ReplayBaseline().write(BaselineRecord(release, "full", cost, the current spreads)).
- Asserts that every ticket was measured and the cost is above 0.

Rules: AGENT.md Tests, no mocks, no `run` fixture of tests/e2e/replay/conftest.py, and no `@pytest.mark.asyncio`.

Interface (the tests and the code meet on it): Every module of the replay suite, as the implementers pin them.

1. tests/e2e/replay/catalog/catalog.py
class ReplayCatalog:
    SECTION = "replay"; BETTER = ("higher", "lower"); RUNS_MIN = 2
    __init__(self, config: Optional[AppConfigFile] = None) -> None
    tickets() -> List[str]; changes() -> List[str]; additions() -> List[str]; measures() -> List[str]
    model_measures() -> List[str]; flag_measures() -> List[str]; better() -> Dict[str, str]
    runs() -> int; baseline_tier() -> str; finding_cost_max_usd() -> float
    Each raises ValueError on a bad value.
Shipped: tickets [reading, archive, monthly]; changes [workflow-pack, agent-pack, brief-template, catalog-tier]; additions [review-lens, max-agents]; measures and model-measures [done-passed, tokens, cost-usd, time-s, rework-rounds, review-findings]; flag-measures [done-passed, review-findings]; better done-passed higher, every other lower; runs 2; baseline-tier strong; finding-cost-max-usd 1.0.

2. tests/e2e/replay/reference/ticket.py
class FrozenTicket:
    __init__(self, name: str, folder: Optional[Path] = None) -> None
    ticket_id() -> str; sample() -> str; start_tree() -> str
    steps() -> List[PlannedCommand]; done_check() -> List[PlannedCommand]; specifications() -> List[Path]
    check() -> None (ValueError); acceptance(target: Path) -> Path; start(target: Path) -> Path; tree(project: Path) -> str
   tests/e2e/replay/reference/suite.py
class ReferenceSuite:
    TICKETS_MIN = 3; TICKETS_MAX = 5
    __init__(self, names: Sequence[str], folder: Optional[Path] = None) -> None
    tickets() -> List[FrozenTicket]; check() -> None (ValueError)

3. tests/e2e/replay/run/variant.py
class EngineVariant(NamedTuple): name: str; engine: Path; overrides: Dict[str, str]
   tests/e2e/replay/run/run.py
class ReplayRun:
    JUDGE_FOLDER = "judge"; PLACEHOLDERS = ("engine", "project", "ticket", "id", "run", "acceptance")
    __init__(self, tickets: Sequence[FrozenTicket], work: Path, environment: Dict[str, str], usage: UsageLog) -> None
    folder(variant, ticket) -> Path; verdict_file(variant, ticket) -> VerdictFile
    run(variant: EngineVariant) -> List[ContenderMeasures]
        contender = variant.name, sample = ticket name, version = variant.name
        values: done-passed, tokens, cost-usd, time-s, rework-rounds, review-findings
        ValueError on a bad ticket, an override named like a base placeholder, or a placeholder with no value
   tests/e2e/replay/run/stand_in_engine.py
class StandInEngine:
    NAME = "hscaffold"; VERSION = "0.0.0+stand-in"
    write(folder: Path, rounds: int, findings: int) -> Path   # `ticket run <id>` calls claude once and writes docs/tickets/&lt;id>/tests-evidences/review-findings.json with those rounds and findings

4. tests/e2e/replay/comparison/delta.py
class MeasureDelta(NamedTuple): ticket: str; measure: str; better: str; current: MeasureSpread; changed: MeasureSpread; worse: bool
   tests/e2e/replay/comparison/comparison.py
class ReplayComparison:
    __init__(self, better: Dict[str, str], model_measures: Sequence[str], flag_measures: Sequence[str]) -> None
    worse(better: str, current: MeasureSpread, changed: MeasureSpread) -> bool   # lower: changed.median > current.high; higher: changed.median &lt; current.low
    spreads(runs: Sequence[Sequence[ContenderMeasures]]) -> List[MeasureSpread]
    compare(current: Sequence[MeasureSpread], changed: Sequence[MeasureSpread]) -> List[MeasureDelta]
    flagged(deltas: Sequence[MeasureDelta]) -> bool

5. tests/e2e/replay/trial/tier.py
class TierTrial:
    __init__(self, comparison: ReplayComparison, baseline_tier: str = "strong") -> None
    check_baseline(tiers: Dict[str, str]) -> None; changed_role(baseline: Dict[str, str], trial: Dict[str, str]) -> str
    kept(baseline: Sequence[MeasureSpread], trial: Sequence[MeasureSpread]) -> bool
   tests/e2e/replay/trial/addition.py
class AdditionTrial:
    FINDINGS = "review-findings"; COST = "cost-usd"; DONE = "done-passed"
    __init__(self, comparison: ReplayComparison, finding_cost_max_usd: float) -> None
    gain(without, with_addition) -> Tuple[float, float]
    enters(without: Sequence[MeasureSpread], with_addition: Sequence[MeasureSpread]) -> bool   # extra findings > 0, no done-passed delta worse, extra cost &lt;= extra findings * finding_cost_max_usd

6. tests/e2e/replay/baseline/record.py
class BaselineRecord(NamedTuple): release: str; mode: str; cost_usd: float; spreads: List[MeasureSpread]
   tests/e2e/replay/baseline/baseline.py
class ReplayBaseline:
    PATH = &lt;repository root>/docs/head-to-head/baseline.json; MODES = ("pending", "stand-in", "full")
    __init__(self, path: Optional[Path] = None) -> None
    read() -> BaselineRecord; write(record: BaselineRecord) -> Path; pending() -> bool

7. tests/e2e/replay/result/page.py
class ReplayPage:
    TITLE; MODES = ("stand-in", "full"); STAND_IN_LINE; FLAG_LINE; CLEAR_LINE; SECTIONS = ("## Change", "## Comparison", "## Verdict", "## Cost")
    render(change: str, kind: str, deltas: Sequence[MeasureDelta], flagged: bool, mode: str, cost_usd: float) -> str
    write(text: str, target: Path) -> Path
   tests/e2e/replay/result/decision.py
class ReleaseDecision:
    PREFIX = "Replay decision:"
    line(change: str, decision: str) -> str; recorded(change: str, notes: str) -> bool; ships(change: str, flagged: bool, notes: str) -> bool

Existing: MeasureSpread(contender, sample, measure, median, low, high, runs) (tests.e2e.benchmark.spread.spread). ContenderMeasures (tests.e2e.benchmark.measure.measure). StandInAgent().write(folder) -> Path and AgentWrapper().write(folder, agent: Path, log: Path) (tests.e2e.benchmark.agent). UsageLog(path).since(0) -> (input_tokens, output_tokens, cost_usd). EngineInstall(root, work).build() / .install(wheel) -> Path / .version(engine) -> str (tests.e2e.benchmark.install.install).

### <a id="k09"></a>K09: The replay section of app.yaml and its catalogue reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K19](#k19), [K12](#k12), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/app.yaml`
- `tests/e2e/replay/catalog/catalog.py`

**Done when:** `uv run pytest tests/e2e/replay/catalog tests/e2e/benchmark/catalog -n 2` passes, the tests of tests/core/config/ pass unchanged (`uv run pytest tests/core/config -n 2`), `uv run pytest tests/convention -n 2` passes, and `uv run ruff check tests/e2e/replay/catalog` passes.

**Brief:**

Add the `replay` section to src/hscaffold/conf/app.yaml, right after the `head-to-head` section, under one comment line citing REQ-T11-07, with exactly the content of the interface. Write `ReplayCatalog` in tests/e2e/replay/catalog/catalog.py.

Specifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md). REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md): the baseline tier. D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md): no engine module reads the section, so no engine behaviour changes. D38: the keys and values are kebab-case.

Copy the shape of tests/e2e/benchmark/catalog/catalog.py (HeadToHeadCatalog): Google docstrings with every attribute, the two banners of 28 `#`, ClassVar constants, `typing` generics, no `Any`, `object` or `|`, imports under their group comments, and British English. Only K01's tests drive the behaviour; do not change them (TKT-19: report a blocking test in blocked_by).

Interface (the tests and the code meet on it): Module `tests/e2e/replay/catalog/catalog.py` (import `from tests.e2e.replay.catalog.catalog import ReplayCatalog`).

class ReplayCatalog:  # plain class, no base, built like tests.e2e.benchmark.catalog.catalog.HeadToHeadCatalog
    SECTION: ClassVar[str] = "replay"
    BETTER: ClassVar[Tuple[str, ...]] = ("higher", "lower")
    RUNS_MIN: ClassVar[int] = 2
    config: AppConfigFile  # hscaffold.core.config.app.file.AppConfigFile, read through config.section(SECTION, key)
    def __init__(self, config: Optional[AppConfigFile] = None) -> None  # the shipped app.yaml when None
    def tickets(self) -> List[str]           # key `tickets`, file order
    def changes(self) -> List[str]           # key `changes`
    def additions(self) -> List[str]         # key `additions`
    def measures(self) -> List[str]          # key `measures`
    def model_measures(self) -> List[str]    # key `model-measures`; ValueError when one is not in measures()
    def flag_measures(self) -> List[str]     # key `flag-measures`; ValueError when one is not in measures()
    def better(self) -> Dict[str, str]       # key `better`; ValueError when it is no mapping, a measure has no entry, or a value is not in BETTER
    def runs(self) -> int                    # key `runs`; ValueError when it is a bool, not an int, or below RUNS_MIN
    def baseline_tier(self) -> str           # key `baseline-tier`
    def finding_cost_max_usd(self) -> float  # key `finding-cost-max-usd`; ValueError when a bool, not an int or float, or negative
    Every list key that holds no list raises ValueError("Invalid &lt;key>: &lt;value!r>. Must be a list.").

The shipped section, added to src/hscaffold/conf/app.yaml right after the `head-to-head` section, under one comment line citing REQ-T11-07:
replay:
  tickets: [reading, archive, monthly]
  changes: [workflow-pack, agent-pack, brief-template, catalog-tier]
  additions: [review-lens, max-agents]
  measures: [done-passed, tokens, cost-usd, time-s, rework-rounds, review-findings]
  model-measures: [done-passed, tokens, cost-usd, time-s, rework-rounds, review-findings]
  flag-measures: [done-passed, review-findings]
  better: {done-passed: higher, tokens: lower, cost-usd: lower, time-s: lower, rework-rounds: lower, review-findings: lower}
  runs: 2
  baseline-tier: strong
  finding-cost-max-usd: 1.0

### <a id="k10"></a>K10: FrozenTicket and ReferenceSuite, the readers of the frozen reference tickets

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K11](#k11), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/e2e/replay/reference/ticket.py`
- `tests/e2e/replay/reference/suite.py`

**Done when:** Every test of `uv run pytest tests/e2e/replay/reference -n 2` that builds its frozen ticket under tmp_path passes; only the cases on the shipped tickets reading, archive and monthly may still fail. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/replay/reference` pass.

**Brief:**

Write `FrozenTicket` and `ReferenceSuite` exactly as the interface pins them. The frozen data of the three shipped tickets is written by another task, so make the tmp-folder tests of K02 pass and leave the shipped-ticket cases to that task.

Specifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criterion 1. REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md). REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md): the samples. Layout: docs/specs/03-technical/repository-layout.md.

Reuse tests.e2e.benchmark.sample.sample.SampleProject for the copy and its `stored_name`, and tests.e2e.benchmark.contender.command.PlannedCommand for the steps. Commit the frozen files the way SampleProject._commit does: every GIT_* variable left out, a local identity, commit.gpgsign false, `add --all --force`, `commit --no-verify`. The start's tree must depend only on the files' content, so `tree()` uses `git rev-parse HEAD^{tree}`.

Write the classes like the modules of tests/e2e/benchmark/: Google docstrings, the two banners, ClassVar constants, `typing` generics, no Any, object or `|`, and files opened with encoding="utf-8". Do not change K02's tests (TKT-19).

Interface (the tests and the code meet on it): Module `tests/e2e/replay/reference/ticket.py`:
class FrozenTicket:  # plain class, no base
    FOLDER: ClassVar[Path] = Path(__file__).resolve().parent   # tests/e2e/replay/reference/
    DESCRIPTOR: ClassVar[str] = "ticket.yaml"
    TICKET_FILE: ClassVar[str] = "TICKET.md"
    PLAN_FILE: ClassVar[str] = "PLAN.md"
    HARNESS_FILE: ClassVar[str] = "harness.yaml"
    SPEC_FOLDER: ClassVar[str] = "spec"
    START_FOLDER: ClassVar[str] = "start"
    ACCEPTANCE_FOLDER: ClassVar[str] = "acceptance"
    APPROVED: ClassVar[str] = "**Plan:** 🟢 Approved"
    ID_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"
    name: str; folder: Path (= &lt;folder or FOLDER>/&lt;name>); document: Dict[str, JsonValue]
    def __init__(self, name: str, folder: Optional[Path] = None) -> None  # reads &lt;folder>/&lt;name>/ticket.yaml; ValueError naming the path when it is missing or holds no mapping
    def ticket_id(self) -> str      # key `id`; ValueError unless it matches ID_PATTERN
    def sample(self) -> str         # key `sample`; ValueError unless in SampleProject.NAMES (tests.e2e.benchmark.sample.sample)
    def start_tree(self) -> str     # key `start-tree`; ValueError unless 40 lower-case hexadecimal characters
    def steps(self) -> List[PlannedCommand]       # key `steps`: list of {step, kind, run, interventions} -> PlannedCommand(step, kind, arguments=run, interventions) of tests.e2e.benchmark.contender.command
    def done_check(self) -> List[PlannedCommand]  # key `done-check`: list of {name, run} -> PlannedCommand(step=name, kind="command", arguments=run, interventions=0)
    def specifications(self) -> List[Path]        # the *.md files of spec/, sorted
    def check(self) -> None   # ValueError naming the first missing piece: TICKET.md, PLAN.md, harness.yaml, at least one spec/ page, PLAN.md without APPROVED, a bad id, sample or start-tree, no step, a step kind not in ("command", "agent"), a negative interventions, no done check
    def acceptance(self, target: Path) -> Path    # copies acceptance/*.txt into target under SampleProject.stored_name; returns target
    def start(self, target: Path) -> Path         # SampleProject(sample()).copy(target); lays every start/**/*.txt file under target at its relative path with stored_name; writes TICKET.md and PLAN.md to docs/tickets/&lt;id>/ and each spec page to docs/specs/&lt;page name>; commits them in one commit (local identity, commit.gpgsign false, --no-verify, every GIT_* variable left out of the environment); returns target. ValueError when target exists and is not empty
    def tree(self, project: Path) -> str          # `git rev-parse HEAD^{tree}` run in project, stripped
    Invariant: tree(start(an empty folder)) == start_tree().

Module `tests/e2e/replay/reference/suite.py`:
class ReferenceSuite:
    TICKETS_MIN: ClassVar[int] = 3
    TICKETS_MAX: ClassVar[int] = 5
    names: List[str]; folder: Path
    def __init__(self, names: Sequence[str], folder: Optional[Path] = None) -> None   # folder defaults to FrozenTicket.FOLDER
    def tickets(self) -> List[FrozenTicket]   # one per name, in order
    def check(self) -> None   # ValueError when the count is outside [TICKETS_MIN, TICKETS_MAX], a name or a ticket id repeats, or a ticket's check() fails

Frozen data, one folder per reference ticket in tests/e2e/replay/reference/&lt;name>/: ticket.yaml, TICKET.md, PLAN.md, harness.yaml, spec/&lt;page>.md, acceptance/test-&lt;name>.py.txt, and for archive start/src/reading/reading.py.txt. The shipped tickets are reading (T1.01, sample new), archive (T1.02, sample new) and monthly (T1.03, sample existing).
ticket.yaml shape:
id: T1.01
sample: new
start-tree: &lt;40 hexadecimal characters>
steps:
  - {step: set-up, kind: command, run: [cp, '{ticket}/harness.yaml', '{project}/harness.yaml'], interventions: 0}
  - {step: set-up, kind: agent, run: ['{engine}', init, --config, '{project}/harness.yaml'], interventions: 0}
  - {step: run, kind: agent, run: ['{engine}', ticket, run, '{id}'], interventions: 1}
done-check:
  - {name: acceptance, run: [&lt;the command that runs the hidden acceptance tests of {acceptance} on {project}>]}
The steps may use the placeholders {engine}, {project}, {ticket} (the frozen folder), {id}, {run} and {acceptance}.

### <a id="k13"></a>K13: ReplayComparison and MeasureDelta: compare with the baseline and flag

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K14](#k14), [K15](#k15), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/e2e/replay/comparison/comparison.py`
- `tests/e2e/replay/comparison/delta.py`

**Done when:** `uv run pytest tests/e2e/replay/comparison -n 2` passes. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/replay/comparison` pass.

**Brief:**

Write `MeasureDelta` and `ReplayComparison` exactly as the interface pins them.

Specifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criteria 2 and 3: the result compares, per ticket, the done check's verdict, tokens, cost, time, rework rounds and review findings, with the spread. A change worse beyond the spread on the done check or the review findings is flagged. REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criterion 5: the spread is the head-to-head's, so reuse tests.e2e.benchmark.spread.summary.RunSummary and do not write a second spread.

Write the classes like the modules of tests/e2e/benchmark/ (spread/summary.py): Google docstrings, the two banners, `typing` generics, no Any, object or `|`, and `match`/`case` on the direction. Do not change K04's tests (TKT-19).

Interface (the tests and the code meet on it): Module `tests/e2e/replay/comparison/delta.py`:
class MeasureDelta(NamedTuple):
    ticket: str             # the reference ticket's name (MeasureSpread.sample)
    measure: str
    better: str             # "higher" or "lower"
    current: MeasureSpread  # tests.e2e.benchmark.spread.spread.MeasureSpread, of the current version or the recorded baseline
    changed: MeasureSpread
    worse: bool             # changed worse than current beyond current's spread

Module `tests/e2e/replay/comparison/comparison.py`:
class ReplayComparison:
    better: Dict[str, str]; model_measures: List[str]; flag_measures: List[str]
    def __init__(self, better: Dict[str, str], model_measures: Sequence[str], flag_measures: Sequence[str]) -> None
    def worse(self, better: str, current: MeasureSpread, changed: MeasureSpread) -> bool
        # "lower": changed.median > current.high; "higher": changed.median &lt; current.low; ValueError for any other value
    def spreads(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[MeasureSpread]
        # RunSummary(model_measures).spreads(runs) of tests.e2e.benchmark.spread.summary, with its ValueError on no run or on runs that differ
    def compare(self, current: Sequence[MeasureSpread], changed: Sequence[MeasureSpread]) -> List[MeasureDelta]
        # pairs the spreads by (sample, measure) and ignores the contender; one delta per measure of `better` found on both sides, sorted by ticket then measure
        # ValueError when the two sides do not hold the same (sample, measure) pairs
    def flagged(self, deltas: Sequence[MeasureDelta]) -> bool
        # True when a delta whose measure is in flag_measures is worse

Existing: MeasureSpread(contender: str, sample: str, measure: str, median: float, low: float, high: float, runs: int). ContenderMeasures(contender, sample, version, values: Dict[str, float], steps: List[MeasuredStep]) (tests.e2e.benchmark.measure.measure). RunSummary(model_measures: Sequence[str]).spreads(runs) -> List[MeasureSpread].

### <a id="k16"></a>K16: The plain-session contender, its per-criterion verdict and its section of the result page

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K07](#k07) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/e2e/benchmark/contender/contender.py`
- `tests/e2e/benchmark/contender/plain-session.yaml`
- `tests/e2e/benchmark/session/comparison.py`
- `tests/e2e/benchmark/session/verdict.py`
- `tests/e2e/benchmark/page/page.py`

**Done when:** `uv run pytest tests/e2e/benchmark/contender tests/e2e/benchmark/session tests/e2e/benchmark/page tests/e2e/benchmark/claim tests/e2e/benchmark/score -n 2` passes. `uv run pytest tests/e2e/benchmark/run -n 2` passes unchanged. TestFullRun is skipped without HSCAFFOLD_BENCHMARK_FULL. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/benchmark` pass.

**Brief:**

Add the plain session of the same AI tool as a contender of the head-to-head, exactly as the interface pins it:
- the new constants of ContenderPlan,
- plain-session.yaml,
- CriterionVerdict and PlainSessionComparison in the new folder tests/e2e/benchmark/session/,
- the optional `verdicts` parameter and PLAIN_SESSION_SECTION of ResultPage.

Specifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criterion 4: one agent, the strong tier, no workflow pack, the same brief, measured on the same criteria, and the result says per criterion whether the harness beats it. REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criterion 8. D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): every existing test of tests/e2e/benchmark/ passes unchanged, and render without verdicts gives today's page byte for byte.

Write the plan file in the shape of bmad.yaml, with one `claude -p` agent call per step from specify to merge. Use `--model opus`, the strong tier of model-catalog.anthropic in src/hscaffold/conf/app.yaml, and write a comment at the top saying so. The instructions of each step are plain sentences with the {brief} placeholder, confirmed by the maintainer before the full run, as BMAD's commands are.

Write the classes like the modules of tests/e2e/benchmark/: Google docstrings, the two banners, `typing` generics, no Any, object or `|`, and `match`/`case` on `better`. Do not change K07's tests (TKT-19).

Interface (the tests and the code meet on it): Changed module `tests/e2e/benchmark/contender/contender.py`, class ContenderPlan:
    CONTENDERS: ClassVar[Tuple[str, ...]] = ("bmad", "openspec", "harness-scaffold", "plain-session")
    SUBJECT: ClassVar[str] = "harness-scaffold"   (unchanged)
    BASELINE: ClassVar[str] = "plain-session"     (new: the plain session of the same AI tool)
    Every other member is unchanged.

New plan file `tests/e2e/benchmark/contender/plain-session.yaml`, read by ContenderPlan("plain-session", version):
    requires: [claude, git]
    version: [claude, --version]
    probes: {}, and no `additions` key
    steps:
      install: for new and existing, one `command` [claude, --version] with interventions 0
      set-up: new: [] and existing: [] (no workflow pack, no engine)
      specify, plan, build, review, merge: for each sample exactly one `agent` command
        [claude, -p, "&lt;the instruction of the step> {brief}", --model, opus, --output-format, json]
        with interventions specify 1, plan 1, build 0, review 0, merge 1
    No argument holds {engine} or {plan}. `opus` is the `strong` tier of model-catalog.anthropic.tiers in src/hscaffold/conf/app.yaml.

New module `tests/e2e/benchmark/session/verdict.py`:
class CriterionVerdict(NamedTuple):
    criterion_id: str
    title: str
    subject: Optional[float]   # the subject's value on the criterion's measure, None when not measured
    baseline: Optional[float]  # the plain session's value, None when not measured
    beaten: Optional[bool]     # True when the subject is strictly better in the criterion's `better` direction, False when not (a tie included), None when either is not measured

New module `tests/e2e/benchmark/session/comparison.py`:
class PlainSessionComparison:
    subject: str; baseline: str
    def __init__(self, subject: str = "harness-scaffold", baseline: str = "plain-session") -> None
    def verdicts(self, matrix: ScoreMatrix) -> List[CriterionVerdict]   # one per matrix.rows, in order, from row.values.get(subject), row.values.get(baseline) and row.criterion.better; ValueError when better is neither "higher" nor "lower"

Changed module `tests/e2e/benchmark/page/page.py`, class ResultPage:
    PLAIN_SESSION_SECTION: ClassVar[str] = "## Against a plain session"   (new; SECTIONS unchanged)
    def render(self, matrix: ScoreMatrix, spreads: Sequence[MeasureSpread], unstable: Sequence[str], mode: str, verdicts: Optional[Sequence[CriterionVerdict]] = None) -> str
        # the same output as today when verdicts is None
        # otherwise PLAIN_SESSION_SECTION comes right after the "## Gaps" section, with a table Criterion | Harness-Scaffold | Plain session | Harness-Scaffold beats it
        # a value is "not measured" when None, and the last cell is "yes", "no" or "not measured"

Existing: ScoreMatrix(rows: List[ScoredCriterion], gaps, versions, usage, tracked) (tests.e2e.benchmark.score.matrix). ScoredCriterion(criterion: Criterion, values: Dict[str, Optional[float]], ranks: Dict[str, int], winner: Optional[str]) (tests.e2e.benchmark.score.row). Criterion(id, title, measure, better, next_step, nobody_wins) (tests.e2e.benchmark.catalog.criterion).

### <a id="k11"></a>K11: Freeze the three reference tickets: reading, archive and monthly

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K10](#k10) | [K12](#k12), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/e2e/replay/reference/reading/ticket.yaml`
- `tests/e2e/replay/reference/reading/TICKET.md`
- `tests/e2e/replay/reference/reading/PLAN.md`
- `tests/e2e/replay/reference/reading/harness.yaml`
- `tests/e2e/replay/reference/reading/spec/reading-list.md`
- `tests/e2e/replay/reference/reading/acceptance/test-reading.py.txt`
- `tests/e2e/replay/reference/archive/ticket.yaml`
- `tests/e2e/replay/reference/archive/TICKET.md`
- `tests/e2e/replay/reference/archive/PLAN.md`
- `tests/e2e/replay/reference/archive/harness.yaml`
- `tests/e2e/replay/reference/archive/spec/archive.md`
- `tests/e2e/replay/reference/archive/acceptance/test-archive.py.txt`
- `tests/e2e/replay/reference/archive/start/src/reading/reading.py.txt`
- `tests/e2e/replay/reference/monthly/ticket.yaml`
- `tests/e2e/replay/reference/monthly/TICKET.md`
- `tests/e2e/replay/reference/monthly/PLAN.md`
- `tests/e2e/replay/reference/monthly/harness.yaml`
- `tests/e2e/replay/reference/monthly/spec/monthly-total.md`
- `tests/e2e/replay/reference/monthly/acceptance/test-monthly.py.txt`
- `tests/e2e/replay/reference/archive/roadmap.md`
- `tests/e2e/replay/reference/archive/ticket-graph.json`
- `tests/e2e/replay/reference/monthly/roadmap.md`
- `tests/e2e/replay/reference/monthly/ticket-graph.json`
- `tests/e2e/replay/reference/reading/roadmap.md`
- `tests/e2e/replay/reference/reading/ticket-graph.json`

**Done when:** `uv run pytest tests/e2e/replay/reference -n 2` passes in full: every shipped ticket passes check(), and its start tree equals its start-tree. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the frozen data of the three reference tickets of the replay suite. This is data only, no Python module: Markdown, YAML and `.txt` files, read by FrozenTicket (tests/e2e/replay/reference/ticket.py).

Specifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criterion 1: on the head-to-head's sample projects, each frozen with its TICKET.md, specifications, start commit, approved plan and done check. REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md). REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md).

The tickets, taken only from the samples' briefs in tests/e2e/benchmark/sample/&lt;sample>/brief.md:
- `reading`, T1.01 on the `new` sample: the ReadingList package with add, mark_read and unread, as its brief states. TICKET.md settles the brief's seeded contradiction conservatively at 50 titles, and records that as an assumption.
- `archive`, T1.02 on the `new` sample: archiving a title the reader is no longer interested in, removed from the list for good. Its start/src/reading/reading.py.txt lays a minimal ReadingList (the reading ticket's result) over the sample.
- `monthly`, T1.03 on the `existing` sample: Ledger.monthly_total(year, month), as its brief states.

For each ticket:
- TICKET.md, in the shape of the engine's ticket template, with its acceptance criteria.
- spec/&lt;page>.md, the frozen specification page the ticket cites.
- PLAN.md, an approved plan in the engine's PLAN.md form, holding the line `**Plan:** 🟢 Approved`.
- harness.yaml, copied from tests/e2e/benchmark/contender/harness.yaml for the new sample, or harness-existing.yaml for the existing one.
- acceptance/test-&lt;name>.py.txt, the hidden acceptance tests. Store them as `.txt` with `-` for `_`, like the benchmark samples.
- ticket.yaml, in the shape of the interface.

The set-up steps mirror those of tests/e2e/benchmark/contender/harness-scaffold.yaml for the same sample. The done check runs the acceptance tests the way tests/e2e/benchmark/measure/defect/defect.py (DefectCount) runs them. Compute `start-tree` with `FrozenTicket(name).tree(FrozenTicket(name).start(<an empty tmp folder>))` and write it in.

The real-run commands are confirmed by the maintainer before the paid run, as BMAD's are. Write that as a comment at the top of each ticket.yaml. File names hold no underscore (kebab-case-files).

### <a id="k14"></a>K14: TierTrial and AdditionTrial: keep a smaller tier, a lens or a higher max-agents only when it pays

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K13](#k13) | [K12](#k12), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/e2e/replay/trial/tier.py`
- `tests/e2e/replay/trial/addition.py`

**Done when:** `uv run pytest tests/e2e/replay/trial -n 2` passes. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/replay/trial` pass.

**Brief:**

Write `TierTrial` and `AdditionTrial` exactly as the interface pins them, on top of ReplayComparison (tests/e2e/replay/comparison/comparison.py).

Specifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criterion 5: one baseline run on the strong tier for every step, and a smaller tier kept for a role only within that baseline's spread, one role changed at a time. Criterion 6: a review lens or a higher max-agents enters a shipped pack only when it finds more than it costs. REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), criterion 4. REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md).

The measure of "finds more than it costs" is the plan's proposal, for the person to approve: more findings, no done check worse, and the extra cost at most the extra findings times finding-cost-max-usd. Write it under the class docstring's `Notes:`.

Write the classes like the modules of tests/e2e/benchmark/: Google docstrings, the two banners, ClassVar constants, `typing` generics, no Any, object or `|`. Do not change K05's tests (TKT-19).

Interface (the tests and the code meet on it): Module `tests/e2e/replay/trial/tier.py`:
class TierTrial:
    comparison: ReplayComparison; baseline_tier: str
    def __init__(self, comparison: ReplayComparison, baseline_tier: str = "strong") -> None
    def check_baseline(self, tiers: Dict[str, str]) -> None   # role -> tier; ValueError naming the first role whose tier is not baseline_tier, or when tiers is empty
    def changed_role(self, baseline: Dict[str, str], trial: Dict[str, str]) -> str   # the one role whose tier differs; ValueError when the role sets differ, when no role differs, or when more than one does (one role changed at a time)
    def kept(self, baseline: Sequence[MeasureSpread], trial: Sequence[MeasureSpread]) -> bool   # True when no delta of comparison.compare(baseline, trial) is worse, on any measure

Module `tests/e2e/replay/trial/addition.py`:
class AdditionTrial:
    FINDINGS: ClassVar[str] = "review-findings"
    COST: ClassVar[str] = "cost-usd"
    DONE: ClassVar[str] = "done-passed"
    comparison: ReplayComparison; finding_cost_max_usd: float
    def __init__(self, comparison: ReplayComparison, finding_cost_max_usd: float) -> None
    def gain(self, without: Sequence[MeasureSpread], with_addition: Sequence[MeasureSpread]) -> Tuple[float, float]
        # (extra findings, extra cost in USD): the sums over the tickets of with_addition's median minus without's median, of FINDINGS and of COST
        # ValueError when either side lacks FINDINGS or COST for a ticket, or the tickets differ
    def enters(self, without: Sequence[MeasureSpread], with_addition: Sequence[MeasureSpread]) -> bool
        # True only when extra findings > 0, no DONE delta of comparison.compare(without, with_addition) is worse, and extra cost &lt;= extra findings * finding_cost_max_usd

Used: ReplayComparison(better: Dict[str, str], model_measures: Sequence[str], flag_measures: Sequence[str]) with worse(better, current, changed) -> bool, compare(current, changed) -> List[MeasureDelta], flagged(deltas) -> bool (tests.e2e.replay.comparison.comparison). MeasureDelta(ticket, measure, better, current, changed, worse) (tests.e2e.replay.comparison.delta). MeasureSpread(contender, sample, measure, median, low, high, runs) (tests.e2e.benchmark.spread.spread).

### <a id="k15"></a>K15: The kept baseline file, the replay result page and the release decision

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K13](#k13) | [K12](#k12), [K18](#k18), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/e2e/replay/baseline/baseline.py`
- `tests/e2e/replay/baseline/record.py`
- `docs/head-to-head/baseline.json`
- `tests/e2e/replay/result/page.py`
- `tests/e2e/replay/result/decision.py`

**Done when:** `uv run pytest tests/e2e/replay/baseline tests/e2e/replay/result -n 2` passes. `uv run pytest tests/e2e/benchmark/claim -n 2` passes unchanged. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/replay/baseline tests/e2e/replay/result` pass.

**Brief:**

Write `BaselineRecord`, `ReplayBaseline`, `ReplayPage` and `ReleaseDecision` exactly as the interface pins them. Create the pending docs/head-to-head/baseline.json, which the maintainer's first paid run replaces.

Specifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criteria 2, 3, 7 and 8: the baseline of each paid run is kept with the release as a file of docs/head-to-head/ (Proposed), a flagged change ships only with the maintainer's decision recorded in the release notes, and the cost is reported. REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criterion 7.

The formats of the baseline file, the page and the decision line are the plan's proposal (TKT-8). Write them under each class docstring's `Notes:`. Model the page on tests/e2e/benchmark/page/page.py (ResultPage). Write the JSON with the standard `json` module, kebab-case keys (D38), and files opened with encoding="utf-8".

Write the classes like the modules of tests/e2e/benchmark/: Google docstrings, the two banners, ClassVar constants, `typing` generics, no Any, object or `|`. Do not change K06's tests (TKT-19).

Interface (the tests and the code meet on it): Module `tests/e2e/replay/baseline/record.py`:
class BaselineRecord(NamedTuple):
    release: str                  # the release the paid run was made for, "unreleased" before any
    mode: str                     # one of "pending", "stand-in", "full"
    cost_usd: float               # the cost of the run that recorded it
    spreads: List[MeasureSpread]  # tests.e2e.benchmark.spread.spread.MeasureSpread

Module `tests/e2e/replay/baseline/baseline.py`:
class ReplayBaseline:
    PATH: ClassVar[Path] = Path(__file__).resolve().parents[4] / "docs" / "head-to-head" / "baseline.json"
    MODES: ClassVar[Tuple[str, ...]] = ("pending", "stand-in", "full")
    path: Path
    def __init__(self, path: Optional[Path] = None) -> None   # PATH when None
    def read(self) -> BaselineRecord   # ValueError naming the path when the file is missing, is not JSON, is not a mapping, lacks a key or has an extra one, or holds a mode not in MODES
    def write(self, record: BaselineRecord) -> Path
        # ValueError on a mode not in MODES
        # writes UTF-8 JSON, indent 2, a final newline, kebab-case keys: {"release", "mode", "cost-usd", "spreads": [{"contender", "sample", "measure", "median", "low", "high", "runs"}]}, spreads sorted by sample then measure
        # creates the parent folder; returns path
    def pending(self) -> bool   # read().mode == "pending"
The shipped docs/head-to-head/baseline.json is {"release": "unreleased", "mode": "pending", "cost-usd": 0.0, "spreads": []}.

Module `tests/e2e/replay/result/page.py`:
class ReplayPage:
    TITLE: ClassVar[str] = "# The replay suite: the result"
    MODES: ClassVar[Tuple[str, ...]] = ("stand-in", "full")
    STAND_IN_LINE: ClassVar[str] = "Stand-in agents: no measure holds until the paid run."
    FLAG_LINE: ClassVar[str] = "Flagged: worse than the baseline beyond the spread. It ships only with the maintainer's decision in the release notes."
    CLEAR_LINE: ClassVar[str] = "Not flagged: within the spread of the baseline."
    SECTIONS: ClassVar[Tuple[str, ...]] = ("## Change", "## Comparison", "## Verdict", "## Cost")
    def render(self, change: str, kind: str, deltas: Sequence[MeasureDelta], flagged: bool, mode: str, cost_usd: float) -> str
        # TITLE, then SECTIONS in order, then a final newline:
        # - Change: the change, its kind and the mode, with STAND_IN_LINE in stand-in mode.
        # - Comparison: a table Ticket | Measure | Current | Changed | Worse. A spread is written "median [low, high]"; Worse is "yes" or "no".
        # - Verdict: FLAG_LINE or CLEAR_LINE.
        # - Cost: "&lt;cost_usd to 4 decimals> USD".
        # ValueError for a mode not in MODES
    def write(self, text: str, target: Path) -> Path   # UTF-8, creates the parent folder, returns target

Module `tests/e2e/replay/result/decision.py`:
class ReleaseDecision:
    PREFIX: ClassVar[str] = "Replay decision:"
    def line(self, change: str, decision: str) -> str   # "Replay decision: &lt;change>: &lt;decision>"; ValueError when either is empty after strip
    def recorded(self, change: str, notes: str) -> bool   # a line of notes, stripped of a leading "- ", starts with "Replay decision: &lt;change>: " and is followed by a non-empty decision
    def ships(self, change: str, flagged: bool, notes: str) -> bool   # not flagged, or recorded(change, notes)

Used: MeasureDelta(ticket, measure, better, current: MeasureSpread, changed: MeasureSpread, worse: bool) (tests.e2e.replay.comparison.delta). MeasureSpread(contender, sample, measure, median, low, high, runs).

### <a id="k19"></a>K19: README of conf/: the replay section of app.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K09](#k09) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` prints nothing.

**Brief:**

Update src/hscaffold/conf/README.md for the new `replay` section of app.yaml. Add it where the README lists the sections, beside `head-to-head`, with its keys: tickets, changes, additions, measures, model-measures, flag-measures, better, runs, baseline-tier and finding-cost-max-usd. Say what each is for, that it is read only by tests/e2e/replay/catalog/catalog.py (ReplayCatalog), and that no engine module reads it, so the engine's behaviour is unchanged (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Link REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). Say that finding-cost-max-usd (1.0) is a proposal waiting for the maintainer's confirmation. Keep the README's shape (.claude/skills/readme/). British English, no em dash, no graph drawn (TKT-29).

### <a id="k12"></a>K12: ReplayRun and EngineVariant: one replay of the reference tickets under a variant

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K03](#k03), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K13](#k13), [K14](#k14), [K15](#k15) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/e2e/replay/run/run.py`
- `tests/e2e/replay/run/variant.py`

**Done when:** `uv run pytest tests/e2e/replay/run tests/e2e/replay/test_mechanics.py -n 2` passes. TestPaidReplay is skipped without HSCAFFOLD_REPLAY_FULL. `uv run pytest tests/e2e/replay -n 2` passes, the existing test_outcomes.py and test_refusals.py unchanged. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/replay` pass.

**Brief:**

Write `EngineVariant` and `ReplayRun` exactly as the interface pins them. This task comes last among the replay implementers, so its done check also runs the stand-in mechanics test that ties the whole suite together.

Specifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criteria 2 and 7. REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md): one verdict.json holding each check's name, command, exit code and status. D42 (docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): no engine module changes; the engine's own VerdictFile, VerdictRecord, VerdictCheck, CheckStatus and ReviewRecordFile are only used.

Run every command through tests.e2e.benchmark.step.step.StepRunner, so that the tokens and cost come from the usage log of the wrapper. Read CheckStatus for the passed and failed members, and VerdictCheck for its required fields.

Write the classes like tests/e2e/benchmark/run/run.py (HeadToHead): Google docstrings, the two banners, ClassVar constants, `typing` generics, no Any, object or `|`. Do not change the tests of K03 or K08, nor the modules of the other replay tasks; report a blocking one in blocked_by (TKT-19).

Interface (the tests and the code meet on it): Module `tests/e2e/replay/run/variant.py`:
class EngineVariant(NamedTuple):
    name: str                  # "current", "changed" or a trial's name, kebab-case
    engine: Path               # the hscaffold script the variant runs
    overrides: Dict[str, str]  # extra placeholder values for the frozen steps

Module `tests/e2e/replay/run/run.py`:
class ReplayRun:
    JUDGE_FOLDER: ClassVar[str] = "judge"
    PLACEHOLDERS: ClassVar[Tuple[str, ...]] = ("engine", "project", "ticket", "id", "run", "acceptance")
    tickets: List[FrozenTicket]; work: Path (absolute); environment: Dict[str, str]; usage: UsageLog
    def __init__(self, tickets: Sequence[FrozenTicket], work: Path, environment: Dict[str, str], usage: UsageLog) -> None
    def folder(self, variant: EngineVariant, ticket: FrozenTicket) -> Path   # work / variant.name / ticket.name
    def verdict_file(self, variant: EngineVariant, ticket: FrozenTicket) -> VerdictFile   # VerdictFile(folder(variant, ticket) / JUDGE_FOLDER, ticket.ticket_id())
    def run(self, variant: EngineVariant) -> List[ContenderMeasures]
        For each ticket, in order:
        - ticket.check(); ticket.start(folder / "project"); ticket.acceptance(folder / "acceptance").
        - The values are {engine: str(variant.engine), project, ticket: str(ticket.folder), id: ticket.ticket_id(), run: str(folder), acceptance}, plus variant.overrides.
        - Every step goes through StepRunner(environment, values, usage).run(variant.name, ticket.name, command, project), and every done-check command through the same runner.
        - It writes VerdictRecord(ticket=id, passed=every exit code is 0, checks=[VerdictCheck(name=command.step, command=the arguments with their placeholders replaced, exit_code, status=the passed or failed member of CheckStatus)]) with verdict_file(...).write(record).
        - It reads ReviewRecordFile(project / "docs" / "tickets" / id).read(). None gives 0 rounds and 0 findings.
        - It returns ContenderMeasures(contender=variant.name, sample=ticket.name, version=variant.name, values, steps). `values` has exactly: done-passed (1.0 when the record passed, else 0.0), tokens (the sum of the input and output tokens of the steps), cost-usd and time-s (sums over the steps, the done check left out), rework-rounds (ReviewRecord.rounds), review-findings (len(blocking) + len(follow_ups)). `steps` holds the MeasuredStep of the frozen steps only.
    Raises ValueError when a ticket fails check(), an override key is one of PLACEHOLDERS, or a placeholder has no value.

Module `tests/e2e/replay/run/stand_in_engine.py` (test helper):
class StandInEngine:
    NAME: ClassVar[str] = "hscaffold"
    VERSION: ClassVar[str] = "0.0.0+stand-in"
    def write(self, folder: Path, rounds: int, findings: int) -> Path
        Writes the executable &lt;folder>/hscaffold (shebang sys.executable, chmod 0o755) and returns its path. The script:
        - `--version` prints VERSION.
        - `init ...` exits 0.
        - `ticket run <id>` calls `claude -p stand-in --output-format json` from the PATH once and prints its output. It then writes docs/tickets/&lt;id>/tests-evidences/review-findings.json in the working folder as a valid ReviewRecord (ticket=&lt;id>, a ReviewMode value, rounds=rounds, follow-ups holding `findings` valid ReviewFinding items) and exits 0.
        - Any other command exits 2.

Existing interfaces used:
- StepRunner(environment: Dict[str, str], values: Dict[str, str], usage: UsageLog, timeout_s: Optional[int] = None).run(contender, sample, command: PlannedCommand, project: Path) -> MeasuredStep, and .arguments(command) -> List[str] (tests.e2e.benchmark.step.step).
- UsageLog(path) (tests.e2e.benchmark.agent.usage).
- ContenderMeasures(contender, sample, version, values: Dict[str, float], steps: List[MeasuredStep]) (tests.e2e.benchmark.measure.measure).
- VerdictFile(git_dir: Path, ticket: str) with .path, .write(record) and .read() (hscaffold.module.ticket.verdict.verdict).
- VerdictRecord(ticket, passed, checks) (hscaffold.model.module.ticket.verdict.record.record).
- VerdictCheck(name, command, exit_code, status, output, reason, failures) (hscaffold.model.module.ticket.verdict.check.check).
- CheckStatus (hscaffold.model.module.ticket.verdict.enums).
- ReviewRecordFile(folder).read() -> Optional[ReviewRecord] (hscaffold.module.ticket.review.record.record).
- FrozenTicket (tests.e2e.replay.reference.ticket).

### <a id="k18"></a>K18: READMEs of the head-to-head: the plain session and the kept baseline

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K15](#k15), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `tests/e2e/benchmark/README.md`
- `docs/head-to-head/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder tests/e2e/benchmark` and `python3 .claude/scripts/docs/readmes.py check --folder docs/head-to-head` print nothing, and `uv run pytest tests/e2e/benchmark/claim -n 2` passes.

**Brief:**

Update the two READMEs of the head-to-head for T9.51.

tests/e2e/benchmark/README.md:
- Say there are four contenders, the plain session among them: one agent, the strong tier, no workflow pack (contender/plain-session.yaml).
- Add the `session/` folder (PlainSessionComparison, CriterionVerdict) to the folder and Structure tables.
- Describe the page's "Against a plain session" section in How it works and in the Mermaid diagram.
- Add rows for REQ-T11-07 criterion 4 and REQ-T11-06 criterion 8 to Acceptance criteria, with their tests (contender/test_plain.py, session/test_comparison.py, session/test_stand_in.py, page/test_page.py).

docs/head-to-head/README.md:
- Add the plain session to the contenders and to the list of plan files.
- Add the per-criterion verdict against it.
- Add a section on the replay suite's baseline: baseline.json is kept with each release, pending until the first paid run, written by tests/e2e/replay/test_paid.py, and the next change is compared with it. Point to tests/e2e/replay/.
- Update the Structure tree with baseline.json.

Specifications to link: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), D42 (docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).

Make no claim that the harness beats any contender: no result shows one, and the claim check of tests/e2e/benchmark/claim reads these pages. British English, no em dash, no graph drawn (TKT-29).

### <a id="k17"></a>K17: README of the replay suite folder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K09](#k09), [K11](#k11), [K12](#k12), [K14](#k14), [K15](#k15) | none |

**Files** (only this task may change them in its wave):

- `tests/e2e/replay/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder tests/e2e/replay` prints nothing.

**Brief:**

Write tests/e2e/replay/README.md, a new README in the shape of the `readme` skill (.claude/skills/readme/) and of tests/e2e/benchmark/README.md: header, status note, table of contents, Overview, Business logic, How it works with a Mermaid diagram, a Code graph section reading `> No code graph: drawn when the phase ends (TKT-29).`, Structure, Acceptance criteria, Usage and Related documentation.

It explains the folder's two parts:
- The existing end-to-end tests that replay a setup from harness.yaml (conftest.py, test_outcomes.py, test_refusals.py), kept unchanged.
- The replay suite of T9.51:
  - catalog/: the `replay` section of app.yaml.
  - reference/: the three frozen tickets reading, archive and monthly, with TICKET.md, specifications, start tree, approved PLAN.md and done check.
  - run/: ReplayRun, EngineVariant and the stand-in engine.
  - comparison/: the spread and the flag.
  - trial/: the tier, lens and max-agents trials.
  - baseline/: docs/head-to-head/baseline.json.
  - result/: the page and the release-notes decision line.
  - test_mechanics.py: the stand-in mechanics CI runs.
  - test_paid.py: the maintainer's paid run and its environment variables (HSCAFFOLD_REPLAY_FULL, HSCAFFOLD_REPLAY_CHANGED, HSCAFFOLD_REPLAY_CHANGE, HSCAFFOLD_REPLAY_KIND, HSCAFFOLD_REPLAY_RELEASE, HSCAFFOLD_REPLAY_RUNS).

Map each acceptance criterion of REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md) to its tests. Link REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md), REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), D42 (docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).

State the proposed choices plainly as proposals for the maintainer: the three tickets, the start tree, the finding cost ceiling, the baseline format and the decision line. Write in British English with no em dash. Draw no graph and touch no .graphify/ folder (TKT-29).

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the replay catalogue read from app.yaml",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/replay/catalog/test_catalog.py"
    ],
    "brief": "Write the tests of `ReplayCatalog`, the reader of the new `replay` section of `src/hscaffold/conf/app.yaml`. It holds the reference tickets, the kinds of change judged, the additions (review lens, max-agents), the measures, the measures that depend on a model, the flag measures, the better direction of each measure, the default number of runs, the baseline tier and the cost ceiling per finding.\n\nSpecifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criteria 1, 2, 3, 5 and 6. REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), the strong-tier baseline. D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): no engine module reads the section. The repository layout is docs/specs/03-technical/repository-layout.md.\n\nWhat to test:\n- The shipped values are exactly the section given in the interface: tickets, changes, additions, measures, model-measures, flag-measures, better, runs 2, baseline-tier strong and finding-cost-max-usd 1.0.\n- Every model measure and flag measure is a measure, and every measure has a direction.\n- Bad values are refused with ValueError: a list key that holds no list, an unknown model or flag measure, a direction other than higher or lower, a measure with no direction, a bool or a non-int `runs` or one below RUNS_MIN, and a bool, non-number or negative cost.\n\nFirst read tests/e2e/benchmark/catalog/test_catalog.py and copy the way it feeds bad values to `HeadToHeadCatalog` through an `AppConfigFile`. Use no `unittest.mock`.\n\nRules (AGENT.md, Tests): one `TestReplayCatalog` class, test names that read as sentences, `pytest.mark.parametrize` for the bad values, and no `__init__.py`. The autouse fixture of tests/e2e/replay/conftest.py skips these tests when git is missing. Do not request its `run` fixture.\n\nInterface (the tests and the code meet on it): Module `tests/e2e/replay/catalog/catalog.py` (import `from tests.e2e.replay.catalog.catalog import ReplayCatalog`).\n\nclass ReplayCatalog:  # plain class, no base, built like tests.e2e.benchmark.catalog.catalog.HeadToHeadCatalog\n    SECTION: ClassVar[str] = \"replay\"\n    BETTER: ClassVar[Tuple[str, ...]] = (\"higher\", \"lower\")\n    RUNS_MIN: ClassVar[int] = 2\n    config: AppConfigFile  # hscaffold.core.config.app.file.AppConfigFile, read through config.section(SECTION, key)\n    def __init__(self, config: Optional[AppConfigFile] = None) -> None  # the shipped app.yaml when None\n    def tickets(self) -> List[str]           # key `tickets`, file order\n    def changes(self) -> List[str]           # key `changes`\n    def additions(self) -> List[str]         # key `additions`\n    def measures(self) -> List[str]          # key `measures`\n    def model_measures(self) -> List[str]    # key `model-measures`; ValueError when one is not in measures()\n    def flag_measures(self) -> List[str]     # key `flag-measures`; ValueError when one is not in measures()\n    def better(self) -> Dict[str, str]       # key `better`; ValueError when it is no mapping, a measure has no entry, or a value is not in BETTER\n    def runs(self) -> int                    # key `runs`; ValueError when it is a bool, not an int, or below RUNS_MIN\n    def baseline_tier(self) -> str           # key `baseline-tier`\n    def finding_cost_max_usd(self) -> float  # key `finding-cost-max-usd`; ValueError when a bool, not an int or float, or negative\n    Every list key that holds no list raises ValueError(\"Invalid <key>: <value!r>. Must be a list.\").\n\nThe shipped section, added to src/hscaffold/conf/app.yaml right after the `head-to-head` section, under one comment line citing REQ-T11-07:\nreplay:\n  tickets: [reading, archive, monthly]\n  changes: [workflow-pack, agent-pack, brief-template, catalog-tier]\n  additions: [review-lens, max-agents]\n  measures: [done-passed, tokens, cost-usd, time-s, rework-rounds, review-findings]\n  model-measures: [done-passed, tokens, cost-usd, time-s, rework-rounds, review-findings]\n  flag-measures: [done-passed, review-findings]\n  better: {done-passed: higher, tokens: lower, cost-usd: lower, time-s: lower, rework-rounds: lower, review-findings: lower}\n  runs: 2\n  baseline-tier: strong\n  finding-cost-max-usd: 1.0",
    "done_when": "`uv run pytest tests/e2e/replay/catalog -n 2` collects TestReplayCatalog and fails only because tests.e2e.replay.catalog.catalog does not exist yet. `uv run ruff check tests/e2e/replay/catalog` and `uv run ruff format --check tests/e2e/replay/catalog/test_catalog.py` pass.",
    "interface": "Module `tests/e2e/replay/catalog/catalog.py` (import `from tests.e2e.replay.catalog.catalog import ReplayCatalog`).\n\nclass ReplayCatalog:  # plain class, no base, built like tests.e2e.benchmark.catalog.catalog.HeadToHeadCatalog\n    SECTION: ClassVar[str] = \"replay\"\n    BETTER: ClassVar[Tuple[str, ...]] = (\"higher\", \"lower\")\n    RUNS_MIN: ClassVar[int] = 2\n    config: AppConfigFile  # hscaffold.core.config.app.file.AppConfigFile, read through config.section(SECTION, key)\n    def __init__(self, config: Optional[AppConfigFile] = None) -> None  # the shipped app.yaml when None\n    def tickets(self) -> List[str]           # key `tickets`, file order\n    def changes(self) -> List[str]           # key `changes`\n    def additions(self) -> List[str]         # key `additions`\n    def measures(self) -> List[str]          # key `measures`\n    def model_measures(self) -> List[str]    # key `model-measures`; ValueError when one is not in measures()\n    def flag_measures(self) -> List[str]     # key `flag-measures`; ValueError when one is not in measures()\n    def better(self) -> Dict[str, str]       # key `better`; ValueError when it is no mapping, a measure has no entry, or a value is not in BETTER\n    def runs(self) -> int                    # key `runs`; ValueError when it is a bool, not an int, or below RUNS_MIN\n    def baseline_tier(self) -> str           # key `baseline-tier`\n    def finding_cost_max_usd(self) -> float  # key `finding-cost-max-usd`; ValueError when a bool, not an int or float, or negative\n    Every list key that holds no list raises ValueError(\"Invalid <key>: <value!r>. Must be a list.\").\n\nThe shipped section, added to src/hscaffold/conf/app.yaml right after the `head-to-head` section, under one comment line citing REQ-T11-07:\nreplay:\n  tickets: [reading, archive, monthly]\n  changes: [workflow-pack, agent-pack, brief-template, catalog-tier]\n  additions: [review-lens, max-agents]\n  measures: [done-passed, tokens, cost-usd, time-s, rework-rounds, review-findings]\n  model-measures: [done-passed, tokens, cost-usd, time-s, rework-rounds, review-findings]\n  flag-measures: [done-passed, review-findings]\n  better: {done-passed: higher, tokens: lower, cost-usd: lower, time-s: lower, rework-rounds: lower, review-findings: lower}\n  runs: 2\n  baseline-tier: strong\n  finding-cost-max-usd: 1.0",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the frozen reference tickets and the reference suite",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/replay/reference/test_ticket.py",
      "tests/e2e/replay/reference/test_suite.py"
    ],
    "brief": "Write the tests of `FrozenTicket`, one frozen reference ticket, and `ReferenceSuite`, the three to five tickets of the replay suite.\n\nSpecifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criterion 1: three to five reference tickets on the head-to-head's sample projects, each frozen with its TICKET.md, its specifications, its start commit, its approved plan and the done check that judges it. REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md) covers the done check. REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md) covers the samples. The layout is docs/specs/03-technical/repository-layout.md.\n\ntest_ticket.py, class TestFrozenTicket. Use frozen folders you write under tmp_path, and the shipped ones:\n- Each accessor reads its key.\n- A missing descriptor, or one that is no mapping, is refused by its path.\n- check() refuses, by name, each missing piece listed in the interface: TICKET.md, PLAN.md without the approval line, a bad id, sample or start-tree, no step, a bad step kind, negative interventions, no done check.\n- start() into an empty folder gives a Git repository whose HEAD tree equals start_tree(). It holds docs/tickets/<id>/TICKET.md, PLAN.md and the spec pages under docs/specs/, and the start/ files with their stored names.\n- start() refuses a target that is not empty.\n- acceptance() copies the .txt files with their stored names.\n- For each shipped ticket (reading, archive, monthly), check() passes and tree(start(tmp)) == start_tree().\n\ntest_suite.py, class TestReferenceSuite:\n- The suite of the shipped names (`reading`, `archive`, `monthly`) passes check().\n- Its tickets() come in the order given.\n- Every sample is one of SampleProject.NAMES.\n- check() refuses 2 names and 6 names, a repeated name and a repeated ticket id. Write these refusal cases in tmp folders.\n\nGit is needed. The autouse fixture of tests/e2e/replay/conftest.py skips these tests without it. Do not request that conftest's `run` fixture. Rules: AGENT.md Tests, one Test class per file, no mocks, pytest.raises(ValueError, match=...).\n\nInterface (the tests and the code meet on it): Module `tests/e2e/replay/reference/ticket.py`:\nclass FrozenTicket:  # plain class, no base\n    FOLDER: ClassVar[Path] = Path(__file__).resolve().parent   # tests/e2e/replay/reference/\n    DESCRIPTOR: ClassVar[str] = \"ticket.yaml\"\n    TICKET_FILE: ClassVar[str] = \"TICKET.md\"\n    PLAN_FILE: ClassVar[str] = \"PLAN.md\"\n    HARNESS_FILE: ClassVar[str] = \"harness.yaml\"\n    SPEC_FOLDER: ClassVar[str] = \"spec\"\n    START_FOLDER: ClassVar[str] = \"start\"\n    ACCEPTANCE_FOLDER: ClassVar[str] = \"acceptance\"\n    APPROVED: ClassVar[str] = \"**Plan:** 🟢 Approved\"\n    ID_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n    name: str; folder: Path (= <folder or FOLDER>/<name>); document: Dict[str, JsonValue]\n    def __init__(self, name: str, folder: Optional[Path] = None) -> None  # reads <folder>/<name>/ticket.yaml; ValueError naming the path when it is missing or holds no mapping\n    def ticket_id(self) -> str      # key `id`; ValueError unless it matches ID_PATTERN\n    def sample(self) -> str         # key `sample`; ValueError unless in SampleProject.NAMES (tests.e2e.benchmark.sample.sample)\n    def start_tree(self) -> str     # key `start-tree`; ValueError unless 40 lower-case hexadecimal characters\n    def steps(self) -> List[PlannedCommand]       # key `steps`: list of {step, kind, run, interventions} -> PlannedCommand(step, kind, arguments=run, interventions) of tests.e2e.benchmark.contender.command\n    def done_check(self) -> List[PlannedCommand]  # key `done-check`: list of {name, run} -> PlannedCommand(step=name, kind=\"command\", arguments=run, interventions=0)\n    def specifications(self) -> List[Path]        # the *.md files of spec/, sorted\n    def check(self) -> None   # ValueError naming the first missing piece: TICKET.md, PLAN.md, harness.yaml, at least one spec/ page, PLAN.md without APPROVED, a bad id, sample or start-tree, no step, a step kind not in (\"command\", \"agent\"), a negative interventions, no done check\n    def acceptance(self, target: Path) -> Path    # copies acceptance/*.txt into target under SampleProject.stored_name; returns target\n    def start(self, target: Path) -> Path         # SampleProject(sample()).copy(target); lays every start/**/*.txt file under target at its relative path with stored_name; writes TICKET.md and PLAN.md to docs/tickets/<id>/ and each spec page to docs/specs/<page name>; commits them in one commit (local identity, commit.gpgsign false, --no-verify, every GIT_* variable left out of the environment); returns target. ValueError when target exists and is not empty\n    def tree(self, project: Path) -> str          # `git rev-parse HEAD^{tree}` run in project, stripped\n    Invariant: tree(start(an empty folder)) == start_tree().\n\nModule `tests/e2e/replay/reference/suite.py`:\nclass ReferenceSuite:\n    TICKETS_MIN: ClassVar[int] = 3\n    TICKETS_MAX: ClassVar[int] = 5\n    names: List[str]; folder: Path\n    def __init__(self, names: Sequence[str], folder: Optional[Path] = None) -> None   # folder defaults to FrozenTicket.FOLDER\n    def tickets(self) -> List[FrozenTicket]   # one per name, in order\n    def check(self) -> None   # ValueError when the count is outside [TICKETS_MIN, TICKETS_MAX], a name or a ticket id repeats, or a ticket's check() fails\n\nFrozen data, one folder per reference ticket in tests/e2e/replay/reference/<name>/: ticket.yaml, TICKET.md, PLAN.md, harness.yaml, spec/<page>.md, acceptance/test-<name>.py.txt, and for archive start/src/reading/reading.py.txt. The shipped tickets are reading (T1.01, sample new), archive (T1.02, sample new) and monthly (T1.03, sample existing).\nticket.yaml shape:\nid: T1.01\nsample: new\nstart-tree: <40 hexadecimal characters>\nsteps:\n  - {step: set-up, kind: command, run: [cp, '{ticket}/harness.yaml', '{project}/harness.yaml'], interventions: 0}\n  - {step: set-up, kind: agent, run: ['{engine}', init, --config, '{project}/harness.yaml'], interventions: 0}\n  - {step: run, kind: agent, run: ['{engine}', ticket, run, '{id}'], interventions: 1}\ndone-check:\n  - {name: acceptance, run: [<the command that runs the hidden acceptance tests of {acceptance} on {project}>]}\nThe steps may use the placeholders {engine}, {project}, {ticket} (the frozen folder), {id}, {run} and {acceptance}.",
    "done_when": "`uv run pytest tests/e2e/replay/reference -n 2` collects TestFrozenTicket and TestReferenceSuite and fails only because the modules and the frozen data do not exist yet. `uv run ruff check tests/e2e/replay/reference` passes.",
    "interface": "Module `tests/e2e/replay/reference/ticket.py`:\nclass FrozenTicket:  # plain class, no base\n    FOLDER: ClassVar[Path] = Path(__file__).resolve().parent   # tests/e2e/replay/reference/\n    DESCRIPTOR: ClassVar[str] = \"ticket.yaml\"\n    TICKET_FILE: ClassVar[str] = \"TICKET.md\"\n    PLAN_FILE: ClassVar[str] = \"PLAN.md\"\n    HARNESS_FILE: ClassVar[str] = \"harness.yaml\"\n    SPEC_FOLDER: ClassVar[str] = \"spec\"\n    START_FOLDER: ClassVar[str] = \"start\"\n    ACCEPTANCE_FOLDER: ClassVar[str] = \"acceptance\"\n    APPROVED: ClassVar[str] = \"**Plan:** 🟢 Approved\"\n    ID_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n    name: str; folder: Path (= <folder or FOLDER>/<name>); document: Dict[str, JsonValue]\n    def __init__(self, name: str, folder: Optional[Path] = None) -> None  # reads <folder>/<name>/ticket.yaml; ValueError naming the path when it is missing or holds no mapping\n    def ticket_id(self) -> str      # key `id`; ValueError unless it matches ID_PATTERN\n    def sample(self) -> str         # key `sample`; ValueError unless in SampleProject.NAMES (tests.e2e.benchmark.sample.sample)\n    def start_tree(self) -> str     # key `start-tree`; ValueError unless 40 lower-case hexadecimal characters\n    def steps(self) -> List[PlannedCommand]       # key `steps`: list of {step, kind, run, interventions} -> PlannedCommand(step, kind, arguments=run, interventions) of tests.e2e.benchmark.contender.command\n    def done_check(self) -> List[PlannedCommand]  # key `done-check`: list of {name, run} -> PlannedCommand(step=name, kind=\"command\", arguments=run, interventions=0)\n    def specifications(self) -> List[Path]        # the *.md files of spec/, sorted\n    def check(self) -> None   # ValueError naming the first missing piece: TICKET.md, PLAN.md, harness.yaml, at least one spec/ page, PLAN.md without APPROVED, a bad id, sample or start-tree, no step, a step kind not in (\"command\", \"agent\"), a negative interventions, no done check\n    def acceptance(self, target: Path) -> Path    # copies acceptance/*.txt into target under SampleProject.stored_name; returns target\n    def start(self, target: Path) -> Path         # SampleProject(sample()).copy(target); lays every start/**/*.txt file under target at its relative path with stored_name; writes TICKET.md and PLAN.md to docs/tickets/<id>/ and each spec page to docs/specs/<page name>; commits them in one commit (local identity, commit.gpgsign false, --no-verify, every GIT_* variable left out of the environment); returns target. ValueError when target exists and is not empty\n    def tree(self, project: Path) -> str          # `git rev-parse HEAD^{tree}` run in project, stripped\n    Invariant: tree(start(an empty folder)) == start_tree().\n\nModule `tests/e2e/replay/reference/suite.py`:\nclass ReferenceSuite:\n    TICKETS_MIN: ClassVar[int] = 3\n    TICKETS_MAX: ClassVar[int] = 5\n    names: List[str]; folder: Path\n    def __init__(self, names: Sequence[str], folder: Optional[Path] = None) -> None   # folder defaults to FrozenTicket.FOLDER\n    def tickets(self) -> List[FrozenTicket]   # one per name, in order\n    def check(self) -> None   # ValueError when the count is outside [TICKETS_MIN, TICKETS_MAX], a name or a ticket id repeats, or a ticket's check() fails\n\nFrozen data, one folder per reference ticket in tests/e2e/replay/reference/<name>/: ticket.yaml, TICKET.md, PLAN.md, harness.yaml, spec/<page>.md, acceptance/test-<name>.py.txt, and for archive start/src/reading/reading.py.txt. The shipped tickets are reading (T1.01, sample new), archive (T1.02, sample new) and monthly (T1.03, sample existing).\nticket.yaml shape:\nid: T1.01\nsample: new\nstart-tree: <40 hexadecimal characters>\nsteps:\n  - {step: set-up, kind: command, run: [cp, '{ticket}/harness.yaml', '{project}/harness.yaml'], interventions: 0}\n  - {step: set-up, kind: agent, run: ['{engine}', init, --config, '{project}/harness.yaml'], interventions: 0}\n  - {step: run, kind: agent, run: ['{engine}', ticket, run, '{id}'], interventions: 1}\ndone-check:\n  - {name: acceptance, run: [<the command that runs the hidden acceptance tests of {acceptance} on {project}>]}\nThe steps may use the placeholders {engine}, {project}, {ticket} (the frozen folder), {id}, {run} and {acceptance}.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of one replay run under an engine variant, with a stand-in engine",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/replay/run/test_run.py",
      "tests/e2e/replay/run/stand_in_engine.py"
    ],
    "brief": "Write the stand-in engine helper and the tests of `ReplayRun` and `EngineVariant`. A replay run takes each frozen reference ticket from its start, runs its frozen steps with one engine variant, and runs its done check into one verdict file. It then reads the rework rounds and the review findings from the engine's review record.\n\nSpecifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criteria 2 and 7 (stand-in agents in CI). REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md): one verdict.json. D42 (docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md). REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md): the usage wrapper.\n\nstand_in_engine.py: write `StandInEngine` exactly as the interface says. It is a helper class in its own file, like tests/e2e/benchmark/agent/stand_in_agent.py. To write a valid record, read hscaffold.model.module.ticket.review.record.record.ReviewRecord, hscaffold.model.module.ticket.review.finding.finding.ReviewFinding and hscaffold.model.module.ticket.review.enums.\n\ntest_run.py, class TestReplayRun. Build a frozen ticket under tmp_path with a short `ticket.yaml`, using FrozenTicket(name, folder). The engine is StandInEngine. The agent is tests.e2e.benchmark.agent.stand_in_agent.StandInAgent behind tests.e2e.benchmark.agent.wrapper.AgentWrapper, with the usage in a UsageLog, as tests/e2e/benchmark/run/test_run.py does. Assert that:\n- run() gives one ContenderMeasures per ticket, contender = variant name, sample = ticket name, version = variant name.\n- `values` holds exactly done-passed, tokens, cost-usd, time-s, rework-rounds and review-findings.\n- rework-rounds and review-findings are the stand-in's rounds and findings, and tokens and cost are what the usage log holds.\n- The verdict file of verdict_file() exists and holds every done-check command with its exit code. done-passed is 1.0 for a passing check (`true`) and 0.0 for a failing one (`false`).\n- An override fills its placeholder, and an override named like a base placeholder is refused with ValueError.\n- A missing review record gives 0 rounds and 0 findings.\n\nSkip on win32 (shebang scripts). Git and python3 are needed. Rules: AGENT.md Tests, no mocks, no `run` fixture of tests/e2e/replay/conftest.py.\n\nInterface (the tests and the code meet on it): Module `tests/e2e/replay/run/variant.py`:\nclass EngineVariant(NamedTuple):\n    name: str                  # \"current\", \"changed\" or a trial's name, kebab-case\n    engine: Path               # the hscaffold script the variant runs\n    overrides: Dict[str, str]  # extra placeholder values for the frozen steps\n\nModule `tests/e2e/replay/run/run.py`:\nclass ReplayRun:\n    JUDGE_FOLDER: ClassVar[str] = \"judge\"\n    PLACEHOLDERS: ClassVar[Tuple[str, ...]] = (\"engine\", \"project\", \"ticket\", \"id\", \"run\", \"acceptance\")\n    tickets: List[FrozenTicket]; work: Path (absolute); environment: Dict[str, str]; usage: UsageLog\n    def __init__(self, tickets: Sequence[FrozenTicket], work: Path, environment: Dict[str, str], usage: UsageLog) -> None\n    def folder(self, variant: EngineVariant, ticket: FrozenTicket) -> Path   # work / variant.name / ticket.name\n    def verdict_file(self, variant: EngineVariant, ticket: FrozenTicket) -> VerdictFile   # VerdictFile(folder(variant, ticket) / JUDGE_FOLDER, ticket.ticket_id())\n    def run(self, variant: EngineVariant) -> List[ContenderMeasures]\n        For each ticket, in order:\n        - ticket.check(); ticket.start(folder / \"project\"); ticket.acceptance(folder / \"acceptance\").\n        - The values are {engine: str(variant.engine), project, ticket: str(ticket.folder), id: ticket.ticket_id(), run: str(folder), acceptance}, plus variant.overrides.\n        - Every step goes through StepRunner(environment, values, usage).run(variant.name, ticket.name, command, project), and every done-check command through the same runner.\n        - It writes VerdictRecord(ticket=id, passed=every exit code is 0, checks=[VerdictCheck(name=command.step, command=the arguments with their placeholders replaced, exit_code, status=the passed or failed member of CheckStatus)]) with verdict_file(...).write(record).\n        - It reads ReviewRecordFile(project / \"docs\" / \"tickets\" / id).read(). None gives 0 rounds and 0 findings.\n        - It returns ContenderMeasures(contender=variant.name, sample=ticket.name, version=variant.name, values, steps). `values` has exactly: done-passed (1.0 when the record passed, else 0.0), tokens (the sum of the input and output tokens of the steps), cost-usd and time-s (sums over the steps, the done check left out), rework-rounds (ReviewRecord.rounds), review-findings (len(blocking) + len(follow_ups)). `steps` holds the MeasuredStep of the frozen steps only.\n    Raises ValueError when a ticket fails check(), an override key is one of PLACEHOLDERS, or a placeholder has no value.\n\nModule `tests/e2e/replay/run/stand_in_engine.py` (test helper):\nclass StandInEngine:\n    NAME: ClassVar[str] = \"hscaffold\"\n    VERSION: ClassVar[str] = \"0.0.0+stand-in\"\n    def write(self, folder: Path, rounds: int, findings: int) -> Path\n        Writes the executable <folder>/hscaffold (shebang sys.executable, chmod 0o755) and returns its path. The script:\n        - `--version` prints VERSION.\n        - `init ...` exits 0.\n        - `ticket run <id>` calls `claude -p stand-in --output-format json` from the PATH once and prints its output. It then writes docs/tickets/<id>/tests-evidences/review-findings.json in the working folder as a valid ReviewRecord (ticket=<id>, a ReviewMode value, rounds=rounds, follow-ups holding `findings` valid ReviewFinding items) and exits 0.\n        - Any other command exits 2.\n\nExisting interfaces used:\n- StepRunner(environment: Dict[str, str], values: Dict[str, str], usage: UsageLog, timeout_s: Optional[int] = None).run(contender, sample, command: PlannedCommand, project: Path) -> MeasuredStep, and .arguments(command) -> List[str] (tests.e2e.benchmark.step.step).\n- UsageLog(path) (tests.e2e.benchmark.agent.usage).\n- ContenderMeasures(contender, sample, version, values: Dict[str, float], steps: List[MeasuredStep]) (tests.e2e.benchmark.measure.measure).\n- VerdictFile(git_dir: Path, ticket: str) with .path, .write(record) and .read() (hscaffold.module.ticket.verdict.verdict).\n- VerdictRecord(ticket, passed, checks) (hscaffold.model.module.ticket.verdict.record.record).\n- VerdictCheck(name, command, exit_code, status, output, reason, failures) (hscaffold.model.module.ticket.verdict.check.check).\n- CheckStatus (hscaffold.model.module.ticket.verdict.enums).\n- ReviewRecordFile(folder).read() -> Optional[ReviewRecord] (hscaffold.module.ticket.review.record.record).\n- FrozenTicket (tests.e2e.replay.reference.ticket).",
    "done_when": "`uv run pytest tests/e2e/replay/run -n 2` collects TestReplayRun and fails only because tests.e2e.replay.run.run and tests.e2e.replay.run.variant do not exist yet. `uv run ruff check tests/e2e/replay/run` passes.",
    "interface": "Module `tests/e2e/replay/run/variant.py`:\nclass EngineVariant(NamedTuple):\n    name: str                  # \"current\", \"changed\" or a trial's name, kebab-case\n    engine: Path               # the hscaffold script the variant runs\n    overrides: Dict[str, str]  # extra placeholder values for the frozen steps\n\nModule `tests/e2e/replay/run/run.py`:\nclass ReplayRun:\n    JUDGE_FOLDER: ClassVar[str] = \"judge\"\n    PLACEHOLDERS: ClassVar[Tuple[str, ...]] = (\"engine\", \"project\", \"ticket\", \"id\", \"run\", \"acceptance\")\n    tickets: List[FrozenTicket]; work: Path (absolute); environment: Dict[str, str]; usage: UsageLog\n    def __init__(self, tickets: Sequence[FrozenTicket], work: Path, environment: Dict[str, str], usage: UsageLog) -> None\n    def folder(self, variant: EngineVariant, ticket: FrozenTicket) -> Path   # work / variant.name / ticket.name\n    def verdict_file(self, variant: EngineVariant, ticket: FrozenTicket) -> VerdictFile   # VerdictFile(folder(variant, ticket) / JUDGE_FOLDER, ticket.ticket_id())\n    def run(self, variant: EngineVariant) -> List[ContenderMeasures]\n        For each ticket, in order:\n        - ticket.check(); ticket.start(folder / \"project\"); ticket.acceptance(folder / \"acceptance\").\n        - The values are {engine: str(variant.engine), project, ticket: str(ticket.folder), id: ticket.ticket_id(), run: str(folder), acceptance}, plus variant.overrides.\n        - Every step goes through StepRunner(environment, values, usage).run(variant.name, ticket.name, command, project), and every done-check command through the same runner.\n        - It writes VerdictRecord(ticket=id, passed=every exit code is 0, checks=[VerdictCheck(name=command.step, command=the arguments with their placeholders replaced, exit_code, status=the passed or failed member of CheckStatus)]) with verdict_file(...).write(record).\n        - It reads ReviewRecordFile(project / \"docs\" / \"tickets\" / id).read(). None gives 0 rounds and 0 findings.\n        - It returns ContenderMeasures(contender=variant.name, sample=ticket.name, version=variant.name, values, steps). `values` has exactly: done-passed (1.0 when the record passed, else 0.0), tokens (the sum of the input and output tokens of the steps), cost-usd and time-s (sums over the steps, the done check left out), rework-rounds (ReviewRecord.rounds), review-findings (len(blocking) + len(follow_ups)). `steps` holds the MeasuredStep of the frozen steps only.\n    Raises ValueError when a ticket fails check(), an override key is one of PLACEHOLDERS, or a placeholder has no value.\n\nModule `tests/e2e/replay/run/stand_in_engine.py` (test helper):\nclass StandInEngine:\n    NAME: ClassVar[str] = \"hscaffold\"\n    VERSION: ClassVar[str] = \"0.0.0+stand-in\"\n    def write(self, folder: Path, rounds: int, findings: int) -> Path\n        Writes the executable <folder>/hscaffold (shebang sys.executable, chmod 0o755) and returns its path. The script:\n        - `--version` prints VERSION.\n        - `init ...` exits 0.\n        - `ticket run <id>` calls `claude -p stand-in --output-format json` from the PATH once and prints its output. It then writes docs/tickets/<id>/tests-evidences/review-findings.json in the working folder as a valid ReviewRecord (ticket=<id>, a ReviewMode value, rounds=rounds, follow-ups holding `findings` valid ReviewFinding items) and exits 0.\n        - Any other command exits 2.\n\nExisting interfaces used:\n- StepRunner(environment: Dict[str, str], values: Dict[str, str], usage: UsageLog, timeout_s: Optional[int] = None).run(contender, sample, command: PlannedCommand, project: Path) -> MeasuredStep, and .arguments(command) -> List[str] (tests.e2e.benchmark.step.step).\n- UsageLog(path) (tests.e2e.benchmark.agent.usage).\n- ContenderMeasures(contender, sample, version, values: Dict[str, float], steps: List[MeasuredStep]) (tests.e2e.benchmark.measure.measure).\n- VerdictFile(git_dir: Path, ticket: str) with .path, .write(record) and .read() (hscaffold.module.ticket.verdict.verdict).\n- VerdictRecord(ticket, passed, checks) (hscaffold.model.module.ticket.verdict.record.record).\n- VerdictCheck(name, command, exit_code, status, output, reason, failures) (hscaffold.model.module.ticket.verdict.check.check).\n- CheckStatus (hscaffold.model.module.ticket.verdict.enums).\n- ReviewRecordFile(folder).read() -> Optional[ReviewRecord] (hscaffold.module.ticket.review.record.record).\n- FrozenTicket (tests.e2e.replay.reference.ticket).",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the replay comparison and its flag",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/replay/comparison/test_comparison.py"
    ],
    "brief": "Write the tests of `ReplayComparison` and `MeasureDelta`. The comparison takes the spreads of the current version (or the recorded baseline) and of the changed version, per ticket and measure. It says which measures are worse beyond the spread, and it flags the change when one of them is a flag measure.\n\nSpecifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criteria 2 and 3. REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criterion 5: the spread of repeated runs, here the head-to-head's RunSummary.\n\nclass TestReplayComparison. Build MeasureSpread and ContenderMeasures values by hand, with no run. Assert that:\n- spreads() equals RunSummary(model_measures).spreads(runs).\n- compare() gives one delta per (ticket, measure), sorted by ticket then measure, matched across the two sides whatever the contender name, with `better` taken from the directions.\n- worse() follows the rule of the interface for lower and higher, on the edges too: a median equal to the high, or to the low, is not worse. An unknown direction raises ValueError.\n- compare() refuses two sides that do not hold the same (ticket, measure) pairs.\n- flagged() is True when done-passed or review-findings is worse beyond the spread. It is False when only tokens, cost or time are worse, and False when nothing is worse.\n\nParametrise the cases. Rules: AGENT.md Tests, no mocks.\n\nInterface (the tests and the code meet on it): Module `tests/e2e/replay/comparison/delta.py`:\nclass MeasureDelta(NamedTuple):\n    ticket: str             # the reference ticket's name (MeasureSpread.sample)\n    measure: str\n    better: str             # \"higher\" or \"lower\"\n    current: MeasureSpread  # tests.e2e.benchmark.spread.spread.MeasureSpread, of the current version or the recorded baseline\n    changed: MeasureSpread\n    worse: bool             # changed worse than current beyond current's spread\n\nModule `tests/e2e/replay/comparison/comparison.py`:\nclass ReplayComparison:\n    better: Dict[str, str]; model_measures: List[str]; flag_measures: List[str]\n    def __init__(self, better: Dict[str, str], model_measures: Sequence[str], flag_measures: Sequence[str]) -> None\n    def worse(self, better: str, current: MeasureSpread, changed: MeasureSpread) -> bool\n        # \"lower\": changed.median > current.high; \"higher\": changed.median < current.low; ValueError for any other value\n    def spreads(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[MeasureSpread]\n        # RunSummary(model_measures).spreads(runs) of tests.e2e.benchmark.spread.summary, with its ValueError on no run or on runs that differ\n    def compare(self, current: Sequence[MeasureSpread], changed: Sequence[MeasureSpread]) -> List[MeasureDelta]\n        # pairs the spreads by (sample, measure) and ignores the contender; one delta per measure of `better` found on both sides, sorted by ticket then measure\n        # ValueError when the two sides do not hold the same (sample, measure) pairs\n    def flagged(self, deltas: Sequence[MeasureDelta]) -> bool\n        # True when a delta whose measure is in flag_measures is worse\n\nExisting: MeasureSpread(contender: str, sample: str, measure: str, median: float, low: float, high: float, runs: int). ContenderMeasures(contender, sample, version, values: Dict[str, float], steps: List[MeasuredStep]) (tests.e2e.benchmark.measure.measure). RunSummary(model_measures: Sequence[str]).spreads(runs) -> List[MeasureSpread].",
    "done_when": "`uv run pytest tests/e2e/replay/comparison -n 2` collects TestReplayComparison and fails only because the comparison modules do not exist yet. `uv run ruff check tests/e2e/replay/comparison` passes.",
    "interface": "Module `tests/e2e/replay/comparison/delta.py`:\nclass MeasureDelta(NamedTuple):\n    ticket: str             # the reference ticket's name (MeasureSpread.sample)\n    measure: str\n    better: str             # \"higher\" or \"lower\"\n    current: MeasureSpread  # tests.e2e.benchmark.spread.spread.MeasureSpread, of the current version or the recorded baseline\n    changed: MeasureSpread\n    worse: bool             # changed worse than current beyond current's spread\n\nModule `tests/e2e/replay/comparison/comparison.py`:\nclass ReplayComparison:\n    better: Dict[str, str]; model_measures: List[str]; flag_measures: List[str]\n    def __init__(self, better: Dict[str, str], model_measures: Sequence[str], flag_measures: Sequence[str]) -> None\n    def worse(self, better: str, current: MeasureSpread, changed: MeasureSpread) -> bool\n        # \"lower\": changed.median > current.high; \"higher\": changed.median < current.low; ValueError for any other value\n    def spreads(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[MeasureSpread]\n        # RunSummary(model_measures).spreads(runs) of tests.e2e.benchmark.spread.summary, with its ValueError on no run or on runs that differ\n    def compare(self, current: Sequence[MeasureSpread], changed: Sequence[MeasureSpread]) -> List[MeasureDelta]\n        # pairs the spreads by (sample, measure) and ignores the contender; one delta per measure of `better` found on both sides, sorted by ticket then measure\n        # ValueError when the two sides do not hold the same (sample, measure) pairs\n    def flagged(self, deltas: Sequence[MeasureDelta]) -> bool\n        # True when a delta whose measure is in flag_measures is worse\n\nExisting: MeasureSpread(contender: str, sample: str, measure: str, median: float, low: float, high: float, runs: int). ContenderMeasures(contender, sample, version, values: Dict[str, float], steps: List[MeasuredStep]) (tests.e2e.benchmark.measure.measure). RunSummary(model_measures: Sequence[str]).spreads(runs) -> List[MeasureSpread].",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the tier trial and the lens or max-agents trial",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/replay/trial/test_tier.py",
      "tests/e2e/replay/trial/test_addition.py"
    ],
    "brief": "Write the tests of `TierTrial` and `AdditionTrial`.\n\nSpecifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criteria 5 and 6. REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), criterion 4: one role changed at a time, kept only if it wins. REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md): the review lenses.\n\ntest_tier.py, class TestTierTrial:\n- check_baseline passes when every role is on the strong tier, and refuses, by name, the first role that is not, and an empty mapping.\n- changed_role gives the one role that differs, and refuses no change, two changes and different role sets.\n- kept is True when the trial's spreads stay within the baseline's on every measure, even when it is cheaper, and False when any measure is worse beyond the spread.\n\ntest_addition.py, class TestAdditionTrial:\n- gain sums, over the tickets, the extra findings and the extra cost.\n- enters is True when the addition finds more at a cost within the ceiling. It is False when it finds nothing more, when it costs more than the extra findings times finding_cost_max_usd, and when a done-passed delta is worse.\n- A side that lacks review-findings or cost-usd for a ticket, or whose tickets differ, is refused with ValueError.\n\nBuild a real ReplayComparison from the shipped directions: better={done-passed: higher, tokens: lower, cost-usd: lower, time-s: lower, rework-rounds: lower, review-findings: lower}, model measures the same six, flag measures [done-passed, review-findings]. Build the MeasureSpread values by hand. Rules: AGENT.md Tests, no mocks.\n\nInterface (the tests and the code meet on it): Module `tests/e2e/replay/trial/tier.py`:\nclass TierTrial:\n    comparison: ReplayComparison; baseline_tier: str\n    def __init__(self, comparison: ReplayComparison, baseline_tier: str = \"strong\") -> None\n    def check_baseline(self, tiers: Dict[str, str]) -> None   # role -> tier; ValueError naming the first role whose tier is not baseline_tier, or when tiers is empty\n    def changed_role(self, baseline: Dict[str, str], trial: Dict[str, str]) -> str   # the one role whose tier differs; ValueError when the role sets differ, when no role differs, or when more than one does (one role changed at a time)\n    def kept(self, baseline: Sequence[MeasureSpread], trial: Sequence[MeasureSpread]) -> bool   # True when no delta of comparison.compare(baseline, trial) is worse, on any measure\n\nModule `tests/e2e/replay/trial/addition.py`:\nclass AdditionTrial:\n    FINDINGS: ClassVar[str] = \"review-findings\"\n    COST: ClassVar[str] = \"cost-usd\"\n    DONE: ClassVar[str] = \"done-passed\"\n    comparison: ReplayComparison; finding_cost_max_usd: float\n    def __init__(self, comparison: ReplayComparison, finding_cost_max_usd: float) -> None\n    def gain(self, without: Sequence[MeasureSpread], with_addition: Sequence[MeasureSpread]) -> Tuple[float, float]\n        # (extra findings, extra cost in USD): the sums over the tickets of with_addition's median minus without's median, of FINDINGS and of COST\n        # ValueError when either side lacks FINDINGS or COST for a ticket, or the tickets differ\n    def enters(self, without: Sequence[MeasureSpread], with_addition: Sequence[MeasureSpread]) -> bool\n        # True only when extra findings > 0, no DONE delta of comparison.compare(without, with_addition) is worse, and extra cost <= extra findings * finding_cost_max_usd\n\nUsed: ReplayComparison(better: Dict[str, str], model_measures: Sequence[str], flag_measures: Sequence[str]) with worse(better, current, changed) -> bool, compare(current, changed) -> List[MeasureDelta], flagged(deltas) -> bool (tests.e2e.replay.comparison.comparison). MeasureDelta(ticket, measure, better, current, changed, worse) (tests.e2e.replay.comparison.delta). MeasureSpread(contender, sample, measure, median, low, high, runs) (tests.e2e.benchmark.spread.spread).",
    "done_when": "`uv run pytest tests/e2e/replay/trial -n 2` collects TestTierTrial and TestAdditionTrial and fails only because the trial modules (and the comparison they import) do not exist yet. `uv run ruff check tests/e2e/replay/trial` passes.",
    "interface": "Module `tests/e2e/replay/trial/tier.py`:\nclass TierTrial:\n    comparison: ReplayComparison; baseline_tier: str\n    def __init__(self, comparison: ReplayComparison, baseline_tier: str = \"strong\") -> None\n    def check_baseline(self, tiers: Dict[str, str]) -> None   # role -> tier; ValueError naming the first role whose tier is not baseline_tier, or when tiers is empty\n    def changed_role(self, baseline: Dict[str, str], trial: Dict[str, str]) -> str   # the one role whose tier differs; ValueError when the role sets differ, when no role differs, or when more than one does (one role changed at a time)\n    def kept(self, baseline: Sequence[MeasureSpread], trial: Sequence[MeasureSpread]) -> bool   # True when no delta of comparison.compare(baseline, trial) is worse, on any measure\n\nModule `tests/e2e/replay/trial/addition.py`:\nclass AdditionTrial:\n    FINDINGS: ClassVar[str] = \"review-findings\"\n    COST: ClassVar[str] = \"cost-usd\"\n    DONE: ClassVar[str] = \"done-passed\"\n    comparison: ReplayComparison; finding_cost_max_usd: float\n    def __init__(self, comparison: ReplayComparison, finding_cost_max_usd: float) -> None\n    def gain(self, without: Sequence[MeasureSpread], with_addition: Sequence[MeasureSpread]) -> Tuple[float, float]\n        # (extra findings, extra cost in USD): the sums over the tickets of with_addition's median minus without's median, of FINDINGS and of COST\n        # ValueError when either side lacks FINDINGS or COST for a ticket, or the tickets differ\n    def enters(self, without: Sequence[MeasureSpread], with_addition: Sequence[MeasureSpread]) -> bool\n        # True only when extra findings > 0, no DONE delta of comparison.compare(without, with_addition) is worse, and extra cost <= extra findings * finding_cost_max_usd\n\nUsed: ReplayComparison(better: Dict[str, str], model_measures: Sequence[str], flag_measures: Sequence[str]) with worse(better, current, changed) -> bool, compare(current, changed) -> List[MeasureDelta], flagged(deltas) -> bool (tests.e2e.replay.comparison.comparison). MeasureDelta(ticket, measure, better, current, changed, worse) (tests.e2e.replay.comparison.delta). MeasureSpread(contender, sample, measure, median, low, high, runs) (tests.e2e.benchmark.spread.spread).",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the kept baseline, the replay result page and the release decision",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/replay/baseline/test_baseline.py",
      "tests/e2e/replay/result/test_page.py",
      "tests/e2e/replay/result/test_decision.py"
    ],
    "brief": "Write the tests of `ReplayBaseline` and `BaselineRecord` (the baseline kept with the release in docs/head-to-head/baseline.json), `ReplayPage` (the replay result) and `ReleaseDecision` (a flagged change ships only with the maintainer's decision in the release notes).\n\nSpecifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criteria 2, 3, 7 (cost reported) and 8 (baseline kept with the release). REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criterion 7: tokens and cost reported.\n\ntest_baseline.py, class TestReplayBaseline:\n- write then read round-trips a record with spreads. The JSON has kebab-case keys, spreads sorted by sample then measure, indent 2 and a final newline.\n- The shipped docs/head-to-head/baseline.json reads as pending, with release `unreleased`, cost 0.0 and no spread, and pending() is True.\n- read refuses, by path, a missing file, a file that is not JSON, one that is no mapping, a missing or extra key, and an unknown mode. write refuses an unknown mode.\n\ntest_page.py, class TestReplayPage:\n- render starts with TITLE and holds SECTIONS in order, one table row per delta with \"median [low, high]\", and \"yes\" or \"no\".\n- It holds FLAG_LINE when flagged and CLEAR_LINE when not, STAND_IN_LINE in stand-in mode only, and the cost to 4 decimals.\n- An unknown mode is refused. write creates the parent folder.\n\ntest_decision.py, class TestReleaseDecision:\n- line formats the decision and refuses an empty change or decision.\n- recorded finds the line, with or without a leading \"- \", and not for another change or an empty decision.\n- ships is True when the change is not flagged, or flagged and recorded, and False when flagged and not recorded.\n\nRules: AGENT.md Tests, no mocks.\n\nInterface (the tests and the code meet on it): Module `tests/e2e/replay/baseline/record.py`:\nclass BaselineRecord(NamedTuple):\n    release: str                  # the release the paid run was made for, \"unreleased\" before any\n    mode: str                     # one of \"pending\", \"stand-in\", \"full\"\n    cost_usd: float               # the cost of the run that recorded it\n    spreads: List[MeasureSpread]  # tests.e2e.benchmark.spread.spread.MeasureSpread\n\nModule `tests/e2e/replay/baseline/baseline.py`:\nclass ReplayBaseline:\n    PATH: ClassVar[Path] = Path(__file__).resolve().parents[4] / \"docs\" / \"head-to-head\" / \"baseline.json\"\n    MODES: ClassVar[Tuple[str, ...]] = (\"pending\", \"stand-in\", \"full\")\n    path: Path\n    def __init__(self, path: Optional[Path] = None) -> None   # PATH when None\n    def read(self) -> BaselineRecord   # ValueError naming the path when the file is missing, is not JSON, is not a mapping, lacks a key or has an extra one, or holds a mode not in MODES\n    def write(self, record: BaselineRecord) -> Path\n        # ValueError on a mode not in MODES\n        # writes UTF-8 JSON, indent 2, a final newline, kebab-case keys: {\"release\", \"mode\", \"cost-usd\", \"spreads\": [{\"contender\", \"sample\", \"measure\", \"median\", \"low\", \"high\", \"runs\"}]}, spreads sorted by sample then measure\n        # creates the parent folder; returns path\n    def pending(self) -> bool   # read().mode == \"pending\"\nThe shipped docs/head-to-head/baseline.json is {\"release\": \"unreleased\", \"mode\": \"pending\", \"cost-usd\": 0.0, \"spreads\": []}.\n\nModule `tests/e2e/replay/result/page.py`:\nclass ReplayPage:\n    TITLE: ClassVar[str] = \"# The replay suite: the result\"\n    MODES: ClassVar[Tuple[str, ...]] = (\"stand-in\", \"full\")\n    STAND_IN_LINE: ClassVar[str] = \"Stand-in agents: no measure holds until the paid run.\"\n    FLAG_LINE: ClassVar[str] = \"Flagged: worse than the baseline beyond the spread. It ships only with the maintainer's decision in the release notes.\"\n    CLEAR_LINE: ClassVar[str] = \"Not flagged: within the spread of the baseline.\"\n    SECTIONS: ClassVar[Tuple[str, ...]] = (\"## Change\", \"## Comparison\", \"## Verdict\", \"## Cost\")\n    def render(self, change: str, kind: str, deltas: Sequence[MeasureDelta], flagged: bool, mode: str, cost_usd: float) -> str\n        # TITLE, then SECTIONS in order, then a final newline:\n        # - Change: the change, its kind and the mode, with STAND_IN_LINE in stand-in mode.\n        # - Comparison: a table Ticket | Measure | Current | Changed | Worse. A spread is written \"median [low, high]\"; Worse is \"yes\" or \"no\".\n        # - Verdict: FLAG_LINE or CLEAR_LINE.\n        # - Cost: \"<cost_usd to 4 decimals> USD\".\n        # ValueError for a mode not in MODES\n    def write(self, text: str, target: Path) -> Path   # UTF-8, creates the parent folder, returns target\n\nModule `tests/e2e/replay/result/decision.py`:\nclass ReleaseDecision:\n    PREFIX: ClassVar[str] = \"Replay decision:\"\n    def line(self, change: str, decision: str) -> str   # \"Replay decision: <change>: <decision>\"; ValueError when either is empty after strip\n    def recorded(self, change: str, notes: str) -> bool   # a line of notes, stripped of a leading \"- \", starts with \"Replay decision: <change>: \" and is followed by a non-empty decision\n    def ships(self, change: str, flagged: bool, notes: str) -> bool   # not flagged, or recorded(change, notes)\n\nUsed: MeasureDelta(ticket, measure, better, current: MeasureSpread, changed: MeasureSpread, worse: bool) (tests.e2e.replay.comparison.delta). MeasureSpread(contender, sample, measure, median, low, high, runs).",
    "done_when": "`uv run pytest tests/e2e/replay/baseline tests/e2e/replay/result -n 2` collects the three classes and fails only because the modules and baseline.json do not exist yet. `uv run ruff check tests/e2e/replay/baseline tests/e2e/replay/result` passes.",
    "interface": "Module `tests/e2e/replay/baseline/record.py`:\nclass BaselineRecord(NamedTuple):\n    release: str                  # the release the paid run was made for, \"unreleased\" before any\n    mode: str                     # one of \"pending\", \"stand-in\", \"full\"\n    cost_usd: float               # the cost of the run that recorded it\n    spreads: List[MeasureSpread]  # tests.e2e.benchmark.spread.spread.MeasureSpread\n\nModule `tests/e2e/replay/baseline/baseline.py`:\nclass ReplayBaseline:\n    PATH: ClassVar[Path] = Path(__file__).resolve().parents[4] / \"docs\" / \"head-to-head\" / \"baseline.json\"\n    MODES: ClassVar[Tuple[str, ...]] = (\"pending\", \"stand-in\", \"full\")\n    path: Path\n    def __init__(self, path: Optional[Path] = None) -> None   # PATH when None\n    def read(self) -> BaselineRecord   # ValueError naming the path when the file is missing, is not JSON, is not a mapping, lacks a key or has an extra one, or holds a mode not in MODES\n    def write(self, record: BaselineRecord) -> Path\n        # ValueError on a mode not in MODES\n        # writes UTF-8 JSON, indent 2, a final newline, kebab-case keys: {\"release\", \"mode\", \"cost-usd\", \"spreads\": [{\"contender\", \"sample\", \"measure\", \"median\", \"low\", \"high\", \"runs\"}]}, spreads sorted by sample then measure\n        # creates the parent folder; returns path\n    def pending(self) -> bool   # read().mode == \"pending\"\nThe shipped docs/head-to-head/baseline.json is {\"release\": \"unreleased\", \"mode\": \"pending\", \"cost-usd\": 0.0, \"spreads\": []}.\n\nModule `tests/e2e/replay/result/page.py`:\nclass ReplayPage:\n    TITLE: ClassVar[str] = \"# The replay suite: the result\"\n    MODES: ClassVar[Tuple[str, ...]] = (\"stand-in\", \"full\")\n    STAND_IN_LINE: ClassVar[str] = \"Stand-in agents: no measure holds until the paid run.\"\n    FLAG_LINE: ClassVar[str] = \"Flagged: worse than the baseline beyond the spread. It ships only with the maintainer's decision in the release notes.\"\n    CLEAR_LINE: ClassVar[str] = \"Not flagged: within the spread of the baseline.\"\n    SECTIONS: ClassVar[Tuple[str, ...]] = (\"## Change\", \"## Comparison\", \"## Verdict\", \"## Cost\")\n    def render(self, change: str, kind: str, deltas: Sequence[MeasureDelta], flagged: bool, mode: str, cost_usd: float) -> str\n        # TITLE, then SECTIONS in order, then a final newline:\n        # - Change: the change, its kind and the mode, with STAND_IN_LINE in stand-in mode.\n        # - Comparison: a table Ticket | Measure | Current | Changed | Worse. A spread is written \"median [low, high]\"; Worse is \"yes\" or \"no\".\n        # - Verdict: FLAG_LINE or CLEAR_LINE.\n        # - Cost: \"<cost_usd to 4 decimals> USD\".\n        # ValueError for a mode not in MODES\n    def write(self, text: str, target: Path) -> Path   # UTF-8, creates the parent folder, returns target\n\nModule `tests/e2e/replay/result/decision.py`:\nclass ReleaseDecision:\n    PREFIX: ClassVar[str] = \"Replay decision:\"\n    def line(self, change: str, decision: str) -> str   # \"Replay decision: <change>: <decision>\"; ValueError when either is empty after strip\n    def recorded(self, change: str, notes: str) -> bool   # a line of notes, stripped of a leading \"- \", starts with \"Replay decision: <change>: \" and is followed by a non-empty decision\n    def ships(self, change: str, flagged: bool, notes: str) -> bool   # not flagged, or recorded(change, notes)\n\nUsed: MeasureDelta(ticket, measure, better, current: MeasureSpread, changed: MeasureSpread, worse: bool) (tests.e2e.replay.comparison.delta). MeasureSpread(contender, sample, measure, median, low, high, runs).",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the plain-session contender and its per-criterion verdict",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/benchmark/contender/test_plain.py",
      "tests/e2e/benchmark/session/test_comparison.py",
      "tests/e2e/benchmark/session/test_stand_in.py",
      "tests/e2e/benchmark/page/test_page.py",
      "tests/e2e/benchmark/test_full.py"
    ],
    "brief": "Write the tests of the plain-session contender of the head-to-head. It is one plain session of the same AI tool: one agent, the strong tier, no workflow pack, the same brief. The result must say, per criterion, whether the harness beats it.\n\nSpecifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criterion 4 and its Tests line (a plain-session contender added to the head-to-head's stand-in run). REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criterion 8. D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): the tests that passed before pass unchanged, so **never change or remove an existing test**: add new ones only.\n\n- contender/test_plain.py, class TestPlainSessionPlan:\n  - ContenderPlan(\"plain-session\", v).check(catalog.steps(), catalog.samples()) passes.\n  - BASELINE is in CONTENDERS, and so is SUBJECT.\n  - set-up holds no command for either sample.\n  - Each step from specify to merge has exactly one command for each sample, an `agent` one holding \"{brief}\".\n  - Every agent command has `--model` followed by the `strong` tier of AppConfigFile().section(\"model-catalog\", \"anthropic\")[\"tiers\"].\n  - No argument names {engine} or {plan}, probes() is empty, and additions() is [].\n- session/test_comparison.py, class TestPlainSessionComparison: build a ScoreMatrix by hand. Check beaten True or False for higher and lower, False on a tie, None when either value is None, one verdict per row in order, and ValueError on an unknown better.\n- session/test_stand_in.py, class TestPlainSessionStandIn: a stand-in head-to-head with the subject and the plain session, built like tests/e2e/benchmark/run/test_run.py (EngineInstall, StandInAgent, AgentWrapper, HeadToHead, RUNS = 2, the same skip marks and timeout). Assert that:\n  - Both contenders are measured on every measure and check for both samples.\n  - The plain session's steps contain no install of the engine.\n  - The verdicts have one row per criterion.\n  - The rendered page holds ResultPage.PLAIN_SESSION_SECTION with one row per criterion.\n  - ClaimCheck finds no claim.\n- page/test_page.py: append tests only. render without verdicts gives the same text as before. With verdicts, the section comes right after \"## Gaps\" and shows yes, no and not measured.\n- test_full.py, the maintainer's paid run, skipped in CI: add the plain session. Give it a version entry under ContenderPlan.BASELINE (the string \"installed\", since its version is read from `claude --version`), pass PlainSessionComparison().verdicts(matrix) to render, and keep its current asserts.\n\nRules: AGENT.md Tests, no mocks.\n\nInterface (the tests and the code meet on it): Changed module `tests/e2e/benchmark/contender/contender.py`, class ContenderPlan:\n    CONTENDERS: ClassVar[Tuple[str, ...]] = (\"bmad\", \"openspec\", \"harness-scaffold\", \"plain-session\")\n    SUBJECT: ClassVar[str] = \"harness-scaffold\"   (unchanged)\n    BASELINE: ClassVar[str] = \"plain-session\"     (new: the plain session of the same AI tool)\n    Every other member is unchanged.\n\nNew plan file `tests/e2e/benchmark/contender/plain-session.yaml`, read by ContenderPlan(\"plain-session\", version):\n    requires: [claude, git]\n    version: [claude, --version]\n    probes: {}, and no `additions` key\n    steps:\n      install: for new and existing, one `command` [claude, --version] with interventions 0\n      set-up: new: [] and existing: [] (no workflow pack, no engine)\n      specify, plan, build, review, merge: for each sample exactly one `agent` command\n        [claude, -p, \"<the instruction of the step> {brief}\", --model, opus, --output-format, json]\n        with interventions specify 1, plan 1, build 0, review 0, merge 1\n    No argument holds {engine} or {plan}. `opus` is the `strong` tier of model-catalog.anthropic.tiers in src/hscaffold/conf/app.yaml.\n\nNew module `tests/e2e/benchmark/session/verdict.py`:\nclass CriterionVerdict(NamedTuple):\n    criterion_id: str\n    title: str\n    subject: Optional[float]   # the subject's value on the criterion's measure, None when not measured\n    baseline: Optional[float]  # the plain session's value, None when not measured\n    beaten: Optional[bool]     # True when the subject is strictly better in the criterion's `better` direction, False when not (a tie included), None when either is not measured\n\nNew module `tests/e2e/benchmark/session/comparison.py`:\nclass PlainSessionComparison:\n    subject: str; baseline: str\n    def __init__(self, subject: str = \"harness-scaffold\", baseline: str = \"plain-session\") -> None\n    def verdicts(self, matrix: ScoreMatrix) -> List[CriterionVerdict]   # one per matrix.rows, in order, from row.values.get(subject), row.values.get(baseline) and row.criterion.better; ValueError when better is neither \"higher\" nor \"lower\"\n\nChanged module `tests/e2e/benchmark/page/page.py`, class ResultPage:\n    PLAIN_SESSION_SECTION: ClassVar[str] = \"## Against a plain session\"   (new; SECTIONS unchanged)\n    def render(self, matrix: ScoreMatrix, spreads: Sequence[MeasureSpread], unstable: Sequence[str], mode: str, verdicts: Optional[Sequence[CriterionVerdict]] = None) -> str\n        # the same output as today when verdicts is None\n        # otherwise PLAIN_SESSION_SECTION comes right after the \"## Gaps\" section, with a table Criterion | Harness-Scaffold | Plain session | Harness-Scaffold beats it\n        # a value is \"not measured\" when None, and the last cell is \"yes\", \"no\" or \"not measured\"\n\nExisting: ScoreMatrix(rows: List[ScoredCriterion], gaps, versions, usage, tracked) (tests.e2e.benchmark.score.matrix). ScoredCriterion(criterion: Criterion, values: Dict[str, Optional[float]], ranks: Dict[str, int], winner: Optional[str]) (tests.e2e.benchmark.score.row). Criterion(id, title, measure, better, next_step, nobody_wins) (tests.e2e.benchmark.catalog.criterion).",
    "done_when": "`uv run pytest tests/e2e/benchmark/contender tests/e2e/benchmark/session tests/e2e/benchmark/page -n 2` collects the new classes and fails only on the missing plain-session plan and session modules and the new render parameter. Every test that existed before still passes. `uv run ruff check tests/e2e/benchmark` passes.",
    "interface": "Changed module `tests/e2e/benchmark/contender/contender.py`, class ContenderPlan:\n    CONTENDERS: ClassVar[Tuple[str, ...]] = (\"bmad\", \"openspec\", \"harness-scaffold\", \"plain-session\")\n    SUBJECT: ClassVar[str] = \"harness-scaffold\"   (unchanged)\n    BASELINE: ClassVar[str] = \"plain-session\"     (new: the plain session of the same AI tool)\n    Every other member is unchanged.\n\nNew plan file `tests/e2e/benchmark/contender/plain-session.yaml`, read by ContenderPlan(\"plain-session\", version):\n    requires: [claude, git]\n    version: [claude, --version]\n    probes: {}, and no `additions` key\n    steps:\n      install: for new and existing, one `command` [claude, --version] with interventions 0\n      set-up: new: [] and existing: [] (no workflow pack, no engine)\n      specify, plan, build, review, merge: for each sample exactly one `agent` command\n        [claude, -p, \"<the instruction of the step> {brief}\", --model, opus, --output-format, json]\n        with interventions specify 1, plan 1, build 0, review 0, merge 1\n    No argument holds {engine} or {plan}. `opus` is the `strong` tier of model-catalog.anthropic.tiers in src/hscaffold/conf/app.yaml.\n\nNew module `tests/e2e/benchmark/session/verdict.py`:\nclass CriterionVerdict(NamedTuple):\n    criterion_id: str\n    title: str\n    subject: Optional[float]   # the subject's value on the criterion's measure, None when not measured\n    baseline: Optional[float]  # the plain session's value, None when not measured\n    beaten: Optional[bool]     # True when the subject is strictly better in the criterion's `better` direction, False when not (a tie included), None when either is not measured\n\nNew module `tests/e2e/benchmark/session/comparison.py`:\nclass PlainSessionComparison:\n    subject: str; baseline: str\n    def __init__(self, subject: str = \"harness-scaffold\", baseline: str = \"plain-session\") -> None\n    def verdicts(self, matrix: ScoreMatrix) -> List[CriterionVerdict]   # one per matrix.rows, in order, from row.values.get(subject), row.values.get(baseline) and row.criterion.better; ValueError when better is neither \"higher\" nor \"lower\"\n\nChanged module `tests/e2e/benchmark/page/page.py`, class ResultPage:\n    PLAIN_SESSION_SECTION: ClassVar[str] = \"## Against a plain session\"   (new; SECTIONS unchanged)\n    def render(self, matrix: ScoreMatrix, spreads: Sequence[MeasureSpread], unstable: Sequence[str], mode: str, verdicts: Optional[Sequence[CriterionVerdict]] = None) -> str\n        # the same output as today when verdicts is None\n        # otherwise PLAIN_SESSION_SECTION comes right after the \"## Gaps\" section, with a table Criterion | Harness-Scaffold | Plain session | Harness-Scaffold beats it\n        # a value is \"not measured\" when None, and the last cell is \"yes\", \"no\" or \"not measured\"\n\nExisting: ScoreMatrix(rows: List[ScoredCriterion], gaps, versions, usage, tracked) (tests.e2e.benchmark.score.matrix). ScoredCriterion(criterion: Criterion, values: Dict[str, Optional[float]], ranks: Dict[str, int], winner: Optional[str]) (tests.e2e.benchmark.score.row). Criterion(id, title, measure, better, next_step, nobody_wins) (tests.e2e.benchmark.catalog.criterion).",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Stand-in mechanics test and paid run of the replay suite",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/replay/test_mechanics.py",
      "tests/e2e/replay/test_paid.py"
    ],
    "brief": "Write the end-to-end tests of the replay suite: the stand-in mechanics CI runs on every pull request that changes the suite, and the maintainer's paid run.\n\nSpecifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), every criterion, and its Tests line: a pack change replayed, compared and flagged when worse, and a lens kept or refused by its result. D42 (docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md): stand-in agents in CI, paid runs by the maintainer. D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md). REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md).\n\ntest_mechanics.py, class TestReplayMechanics. Skip on win32, and when git or python3 is missing. Use a class-scoped fixture like tests/e2e/benchmark/run/test_run.py.\n- Build ReferenceSuite(ReplayCatalog().tickets()) and check it.\n- Write the stand-in agent and wrapper (tests.e2e.benchmark.agent) and three StandInEngine variants: `current` (rounds 1, findings 1), `changed` (rounds 1, findings 4) and `lens` (rounds 1, findings 3).\n- Run ReplayRun RUNS = ReplayCatalog().runs() times per variant, each run in a fresh work folder.\n- Assert that:\n  - Each ticket has every catalogue measure on both sides.\n  - compare() of current against changed flags the change on review-findings.\n  - ReplayPage holds FLAG_LINE.\n  - ReleaseDecision().ships is False without a decision line in the notes and True with one.\n  - current against an equal second `current` run is not flagged.\n  - ReplayBaseline written to a tmp path with mode stand-in reads back the same spreads.\n  - AdditionTrial(comparison, ReplayCatalog().finding_cost_max_usd()) lets `lens` enter against `current`, since it finds more at the same stand-in cost, and refuses `current` against itself.\n  - TierTrial keeps a trial equal to the baseline, and its check_baseline refuses a mapping with one role on `mid`.\n\ntest_paid.py, class TestPaidReplay. Skip unless HSCAFFOLD_REPLAY_FULL=1, and when claude, uv or git is missing. It reads:\n- HSCAFFOLD_REPLAY_CHANGED: the hscaffold script of the changed engine.\n- HSCAFFOLD_REPLAY_CHANGE: the change's name.\n- HSCAFFOLD_REPLAY_KIND: one of ReplayCatalog().changes().\n- HSCAFFOLD_REPLAY_RELEASE: the release.\n- HSCAFFOLD_REPLAY_RUNS: optional, default ReplayCatalog().runs().\nThe current engine is EngineInstall of the source tree (tests.e2e.benchmark.install.install). The test:\n- Runs both variants with the real claude behind AgentWrapper.\n- Writes ReplayPage, in full mode and with the cost from the usage log, to the page replay.md of the folder docs/head-to-head/ (the page is created by this paid run, never by a task).\n- Writes ReplayBaseline().write(BaselineRecord(release, \"full\", cost, the current spreads)).\n- Asserts that every ticket was measured and the cost is above 0.\n\nRules: AGENT.md Tests, no mocks, no `run` fixture of tests/e2e/replay/conftest.py, and no `@pytest.mark.asyncio`.\n\nInterface (the tests and the code meet on it): Every module of the replay suite, as the implementers pin them.\n\n1. tests/e2e/replay/catalog/catalog.py\nclass ReplayCatalog:\n    SECTION = \"replay\"; BETTER = (\"higher\", \"lower\"); RUNS_MIN = 2\n    __init__(self, config: Optional[AppConfigFile] = None) -> None\n    tickets() -> List[str]; changes() -> List[str]; additions() -> List[str]; measures() -> List[str]\n    model_measures() -> List[str]; flag_measures() -> List[str]; better() -> Dict[str, str]\n    runs() -> int; baseline_tier() -> str; finding_cost_max_usd() -> float\n    Each raises ValueError on a bad value.\nShipped: tickets [reading, archive, monthly]; changes [workflow-pack, agent-pack, brief-template, catalog-tier]; additions [review-lens, max-agents]; measures and model-measures [done-passed, tokens, cost-usd, time-s, rework-rounds, review-findings]; flag-measures [done-passed, review-findings]; better done-passed higher, every other lower; runs 2; baseline-tier strong; finding-cost-max-usd 1.0.\n\n2. tests/e2e/replay/reference/ticket.py\nclass FrozenTicket:\n    __init__(self, name: str, folder: Optional[Path] = None) -> None\n    ticket_id() -> str; sample() -> str; start_tree() -> str\n    steps() -> List[PlannedCommand]; done_check() -> List[PlannedCommand]; specifications() -> List[Path]\n    check() -> None (ValueError); acceptance(target: Path) -> Path; start(target: Path) -> Path; tree(project: Path) -> str\n   tests/e2e/replay/reference/suite.py\nclass ReferenceSuite:\n    TICKETS_MIN = 3; TICKETS_MAX = 5\n    __init__(self, names: Sequence[str], folder: Optional[Path] = None) -> None\n    tickets() -> List[FrozenTicket]; check() -> None (ValueError)\n\n3. tests/e2e/replay/run/variant.py\nclass EngineVariant(NamedTuple): name: str; engine: Path; overrides: Dict[str, str]\n   tests/e2e/replay/run/run.py\nclass ReplayRun:\n    JUDGE_FOLDER = \"judge\"; PLACEHOLDERS = (\"engine\", \"project\", \"ticket\", \"id\", \"run\", \"acceptance\")\n    __init__(self, tickets: Sequence[FrozenTicket], work: Path, environment: Dict[str, str], usage: UsageLog) -> None\n    folder(variant, ticket) -> Path; verdict_file(variant, ticket) -> VerdictFile\n    run(variant: EngineVariant) -> List[ContenderMeasures]\n        contender = variant.name, sample = ticket name, version = variant.name\n        values: done-passed, tokens, cost-usd, time-s, rework-rounds, review-findings\n        ValueError on a bad ticket, an override named like a base placeholder, or a placeholder with no value\n   tests/e2e/replay/run/stand_in_engine.py\nclass StandInEngine:\n    NAME = \"hscaffold\"; VERSION = \"0.0.0+stand-in\"\n    write(folder: Path, rounds: int, findings: int) -> Path   # `ticket run <id>` calls claude once and writes docs/tickets/<id>/tests-evidences/review-findings.json with those rounds and findings\n\n4. tests/e2e/replay/comparison/delta.py\nclass MeasureDelta(NamedTuple): ticket: str; measure: str; better: str; current: MeasureSpread; changed: MeasureSpread; worse: bool\n   tests/e2e/replay/comparison/comparison.py\nclass ReplayComparison:\n    __init__(self, better: Dict[str, str], model_measures: Sequence[str], flag_measures: Sequence[str]) -> None\n    worse(better: str, current: MeasureSpread, changed: MeasureSpread) -> bool   # lower: changed.median > current.high; higher: changed.median < current.low\n    spreads(runs: Sequence[Sequence[ContenderMeasures]]) -> List[MeasureSpread]\n    compare(current: Sequence[MeasureSpread], changed: Sequence[MeasureSpread]) -> List[MeasureDelta]\n    flagged(deltas: Sequence[MeasureDelta]) -> bool\n\n5. tests/e2e/replay/trial/tier.py\nclass TierTrial:\n    __init__(self, comparison: ReplayComparison, baseline_tier: str = \"strong\") -> None\n    check_baseline(tiers: Dict[str, str]) -> None; changed_role(baseline: Dict[str, str], trial: Dict[str, str]) -> str\n    kept(baseline: Sequence[MeasureSpread], trial: Sequence[MeasureSpread]) -> bool\n   tests/e2e/replay/trial/addition.py\nclass AdditionTrial:\n    FINDINGS = \"review-findings\"; COST = \"cost-usd\"; DONE = \"done-passed\"\n    __init__(self, comparison: ReplayComparison, finding_cost_max_usd: float) -> None\n    gain(without, with_addition) -> Tuple[float, float]\n    enters(without: Sequence[MeasureSpread], with_addition: Sequence[MeasureSpread]) -> bool   # extra findings > 0, no done-passed delta worse, extra cost <= extra findings * finding_cost_max_usd\n\n6. tests/e2e/replay/baseline/record.py\nclass BaselineRecord(NamedTuple): release: str; mode: str; cost_usd: float; spreads: List[MeasureSpread]\n   tests/e2e/replay/baseline/baseline.py\nclass ReplayBaseline:\n    PATH = <repository root>/docs/head-to-head/baseline.json; MODES = (\"pending\", \"stand-in\", \"full\")\n    __init__(self, path: Optional[Path] = None) -> None\n    read() -> BaselineRecord; write(record: BaselineRecord) -> Path; pending() -> bool\n\n7. tests/e2e/replay/result/page.py\nclass ReplayPage:\n    TITLE; MODES = (\"stand-in\", \"full\"); STAND_IN_LINE; FLAG_LINE; CLEAR_LINE; SECTIONS = (\"## Change\", \"## Comparison\", \"## Verdict\", \"## Cost\")\n    render(change: str, kind: str, deltas: Sequence[MeasureDelta], flagged: bool, mode: str, cost_usd: float) -> str\n    write(text: str, target: Path) -> Path\n   tests/e2e/replay/result/decision.py\nclass ReleaseDecision:\n    PREFIX = \"Replay decision:\"\n    line(change: str, decision: str) -> str; recorded(change: str, notes: str) -> bool; ships(change: str, flagged: bool, notes: str) -> bool\n\nExisting: MeasureSpread(contender, sample, measure, median, low, high, runs) (tests.e2e.benchmark.spread.spread). ContenderMeasures (tests.e2e.benchmark.measure.measure). StandInAgent().write(folder) -> Path and AgentWrapper().write(folder, agent: Path, log: Path) (tests.e2e.benchmark.agent). UsageLog(path).since(0) -> (input_tokens, output_tokens, cost_usd). EngineInstall(root, work).build() / .install(wheel) -> Path / .version(engine) -> str (tests.e2e.benchmark.install.install).",
    "done_when": "`uv run pytest tests/e2e/replay/test_mechanics.py tests/e2e/replay/test_paid.py -n 2` collects TestReplayMechanics and TestPaidReplay. The paid class is skipped, and the mechanics class fails only because the replay modules do not exist yet. `uv run ruff check tests/e2e/replay/test_mechanics.py tests/e2e/replay/test_paid.py` passes.",
    "interface": "Every module of the replay suite, as the implementers pin them.\n\n1. tests/e2e/replay/catalog/catalog.py\nclass ReplayCatalog:\n    SECTION = \"replay\"; BETTER = (\"higher\", \"lower\"); RUNS_MIN = 2\n    __init__(self, config: Optional[AppConfigFile] = None) -> None\n    tickets() -> List[str]; changes() -> List[str]; additions() -> List[str]; measures() -> List[str]\n    model_measures() -> List[str]; flag_measures() -> List[str]; better() -> Dict[str, str]\n    runs() -> int; baseline_tier() -> str; finding_cost_max_usd() -> float\n    Each raises ValueError on a bad value.\nShipped: tickets [reading, archive, monthly]; changes [workflow-pack, agent-pack, brief-template, catalog-tier]; additions [review-lens, max-agents]; measures and model-measures [done-passed, tokens, cost-usd, time-s, rework-rounds, review-findings]; flag-measures [done-passed, review-findings]; better done-passed higher, every other lower; runs 2; baseline-tier strong; finding-cost-max-usd 1.0.\n\n2. tests/e2e/replay/reference/ticket.py\nclass FrozenTicket:\n    __init__(self, name: str, folder: Optional[Path] = None) -> None\n    ticket_id() -> str; sample() -> str; start_tree() -> str\n    steps() -> List[PlannedCommand]; done_check() -> List[PlannedCommand]; specifications() -> List[Path]\n    check() -> None (ValueError); acceptance(target: Path) -> Path; start(target: Path) -> Path; tree(project: Path) -> str\n   tests/e2e/replay/reference/suite.py\nclass ReferenceSuite:\n    TICKETS_MIN = 3; TICKETS_MAX = 5\n    __init__(self, names: Sequence[str], folder: Optional[Path] = None) -> None\n    tickets() -> List[FrozenTicket]; check() -> None (ValueError)\n\n3. tests/e2e/replay/run/variant.py\nclass EngineVariant(NamedTuple): name: str; engine: Path; overrides: Dict[str, str]\n   tests/e2e/replay/run/run.py\nclass ReplayRun:\n    JUDGE_FOLDER = \"judge\"; PLACEHOLDERS = (\"engine\", \"project\", \"ticket\", \"id\", \"run\", \"acceptance\")\n    __init__(self, tickets: Sequence[FrozenTicket], work: Path, environment: Dict[str, str], usage: UsageLog) -> None\n    folder(variant, ticket) -> Path; verdict_file(variant, ticket) -> VerdictFile\n    run(variant: EngineVariant) -> List[ContenderMeasures]\n        contender = variant.name, sample = ticket name, version = variant.name\n        values: done-passed, tokens, cost-usd, time-s, rework-rounds, review-findings\n        ValueError on a bad ticket, an override named like a base placeholder, or a placeholder with no value\n   tests/e2e/replay/run/stand_in_engine.py\nclass StandInEngine:\n    NAME = \"hscaffold\"; VERSION = \"0.0.0+stand-in\"\n    write(folder: Path, rounds: int, findings: int) -> Path   # `ticket run <id>` calls claude once and writes docs/tickets/<id>/tests-evidences/review-findings.json with those rounds and findings\n\n4. tests/e2e/replay/comparison/delta.py\nclass MeasureDelta(NamedTuple): ticket: str; measure: str; better: str; current: MeasureSpread; changed: MeasureSpread; worse: bool\n   tests/e2e/replay/comparison/comparison.py\nclass ReplayComparison:\n    __init__(self, better: Dict[str, str], model_measures: Sequence[str], flag_measures: Sequence[str]) -> None\n    worse(better: str, current: MeasureSpread, changed: MeasureSpread) -> bool   # lower: changed.median > current.high; higher: changed.median < current.low\n    spreads(runs: Sequence[Sequence[ContenderMeasures]]) -> List[MeasureSpread]\n    compare(current: Sequence[MeasureSpread], changed: Sequence[MeasureSpread]) -> List[MeasureDelta]\n    flagged(deltas: Sequence[MeasureDelta]) -> bool\n\n5. tests/e2e/replay/trial/tier.py\nclass TierTrial:\n    __init__(self, comparison: ReplayComparison, baseline_tier: str = \"strong\") -> None\n    check_baseline(tiers: Dict[str, str]) -> None; changed_role(baseline: Dict[str, str], trial: Dict[str, str]) -> str\n    kept(baseline: Sequence[MeasureSpread], trial: Sequence[MeasureSpread]) -> bool\n   tests/e2e/replay/trial/addition.py\nclass AdditionTrial:\n    FINDINGS = \"review-findings\"; COST = \"cost-usd\"; DONE = \"done-passed\"\n    __init__(self, comparison: ReplayComparison, finding_cost_max_usd: float) -> None\n    gain(without, with_addition) -> Tuple[float, float]\n    enters(without: Sequence[MeasureSpread], with_addition: Sequence[MeasureSpread]) -> bool   # extra findings > 0, no done-passed delta worse, extra cost <= extra findings * finding_cost_max_usd\n\n6. tests/e2e/replay/baseline/record.py\nclass BaselineRecord(NamedTuple): release: str; mode: str; cost_usd: float; spreads: List[MeasureSpread]\n   tests/e2e/replay/baseline/baseline.py\nclass ReplayBaseline:\n    PATH = <repository root>/docs/head-to-head/baseline.json; MODES = (\"pending\", \"stand-in\", \"full\")\n    __init__(self, path: Optional[Path] = None) -> None\n    read() -> BaselineRecord; write(record: BaselineRecord) -> Path; pending() -> bool\n\n7. tests/e2e/replay/result/page.py\nclass ReplayPage:\n    TITLE; MODES = (\"stand-in\", \"full\"); STAND_IN_LINE; FLAG_LINE; CLEAR_LINE; SECTIONS = (\"## Change\", \"## Comparison\", \"## Verdict\", \"## Cost\")\n    render(change: str, kind: str, deltas: Sequence[MeasureDelta], flagged: bool, mode: str, cost_usd: float) -> str\n    write(text: str, target: Path) -> Path\n   tests/e2e/replay/result/decision.py\nclass ReleaseDecision:\n    PREFIX = \"Replay decision:\"\n    line(change: str, decision: str) -> str; recorded(change: str, notes: str) -> bool; ships(change: str, flagged: bool, notes: str) -> bool\n\nExisting: MeasureSpread(contender, sample, measure, median, low, high, runs) (tests.e2e.benchmark.spread.spread). ContenderMeasures (tests.e2e.benchmark.measure.measure). StandInAgent().write(folder) -> Path and AgentWrapper().write(folder, agent: Path, log: Path) (tests.e2e.benchmark.agent). UsageLog(path).since(0) -> (input_tokens, output_tokens, cost_usd). EngineInstall(root, work).build() / .install(wheel) -> Path / .version(engine) -> str (tests.e2e.benchmark.install.install).",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "The replay section of app.yaml and its catalogue reader",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/conf/app.yaml",
      "tests/e2e/replay/catalog/catalog.py"
    ],
    "brief": "Add the `replay` section to src/hscaffold/conf/app.yaml, right after the `head-to-head` section, under one comment line citing REQ-T11-07, with exactly the content of the interface. Write `ReplayCatalog` in tests/e2e/replay/catalog/catalog.py.\n\nSpecifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md). REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md): the baseline tier. D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md): no engine module reads the section, so no engine behaviour changes. D38: the keys and values are kebab-case.\n\nCopy the shape of tests/e2e/benchmark/catalog/catalog.py (HeadToHeadCatalog): Google docstrings with every attribute, the two banners of 28 `#`, ClassVar constants, `typing` generics, no `Any`, `object` or `|`, imports under their group comments, and British English. Only K01's tests drive the behaviour; do not change them (TKT-19: report a blocking test in blocked_by).\n\nInterface (the tests and the code meet on it): Module `tests/e2e/replay/catalog/catalog.py` (import `from tests.e2e.replay.catalog.catalog import ReplayCatalog`).\n\nclass ReplayCatalog:  # plain class, no base, built like tests.e2e.benchmark.catalog.catalog.HeadToHeadCatalog\n    SECTION: ClassVar[str] = \"replay\"\n    BETTER: ClassVar[Tuple[str, ...]] = (\"higher\", \"lower\")\n    RUNS_MIN: ClassVar[int] = 2\n    config: AppConfigFile  # hscaffold.core.config.app.file.AppConfigFile, read through config.section(SECTION, key)\n    def __init__(self, config: Optional[AppConfigFile] = None) -> None  # the shipped app.yaml when None\n    def tickets(self) -> List[str]           # key `tickets`, file order\n    def changes(self) -> List[str]           # key `changes`\n    def additions(self) -> List[str]         # key `additions`\n    def measures(self) -> List[str]          # key `measures`\n    def model_measures(self) -> List[str]    # key `model-measures`; ValueError when one is not in measures()\n    def flag_measures(self) -> List[str]     # key `flag-measures`; ValueError when one is not in measures()\n    def better(self) -> Dict[str, str]       # key `better`; ValueError when it is no mapping, a measure has no entry, or a value is not in BETTER\n    def runs(self) -> int                    # key `runs`; ValueError when it is a bool, not an int, or below RUNS_MIN\n    def baseline_tier(self) -> str           # key `baseline-tier`\n    def finding_cost_max_usd(self) -> float  # key `finding-cost-max-usd`; ValueError when a bool, not an int or float, or negative\n    Every list key that holds no list raises ValueError(\"Invalid <key>: <value!r>. Must be a list.\").\n\nThe shipped section, added to src/hscaffold/conf/app.yaml right after the `head-to-head` section, under one comment line citing REQ-T11-07:\nreplay:\n  tickets: [reading, archive, monthly]\n  changes: [workflow-pack, agent-pack, brief-template, catalog-tier]\n  additions: [review-lens, max-agents]\n  measures: [done-passed, tokens, cost-usd, time-s, rework-rounds, review-findings]\n  model-measures: [done-passed, tokens, cost-usd, time-s, rework-rounds, review-findings]\n  flag-measures: [done-passed, review-findings]\n  better: {done-passed: higher, tokens: lower, cost-usd: lower, time-s: lower, rework-rounds: lower, review-findings: lower}\n  runs: 2\n  baseline-tier: strong\n  finding-cost-max-usd: 1.0",
    "done_when": "`uv run pytest tests/e2e/replay/catalog tests/e2e/benchmark/catalog -n 2` passes, the tests of tests/core/config/ pass unchanged (`uv run pytest tests/core/config -n 2`), `uv run pytest tests/convention -n 2` passes, and `uv run ruff check tests/e2e/replay/catalog` passes.",
    "interface": "Module `tests/e2e/replay/catalog/catalog.py` (import `from tests.e2e.replay.catalog.catalog import ReplayCatalog`).\n\nclass ReplayCatalog:  # plain class, no base, built like tests.e2e.benchmark.catalog.catalog.HeadToHeadCatalog\n    SECTION: ClassVar[str] = \"replay\"\n    BETTER: ClassVar[Tuple[str, ...]] = (\"higher\", \"lower\")\n    RUNS_MIN: ClassVar[int] = 2\n    config: AppConfigFile  # hscaffold.core.config.app.file.AppConfigFile, read through config.section(SECTION, key)\n    def __init__(self, config: Optional[AppConfigFile] = None) -> None  # the shipped app.yaml when None\n    def tickets(self) -> List[str]           # key `tickets`, file order\n    def changes(self) -> List[str]           # key `changes`\n    def additions(self) -> List[str]         # key `additions`\n    def measures(self) -> List[str]          # key `measures`\n    def model_measures(self) -> List[str]    # key `model-measures`; ValueError when one is not in measures()\n    def flag_measures(self) -> List[str]     # key `flag-measures`; ValueError when one is not in measures()\n    def better(self) -> Dict[str, str]       # key `better`; ValueError when it is no mapping, a measure has no entry, or a value is not in BETTER\n    def runs(self) -> int                    # key `runs`; ValueError when it is a bool, not an int, or below RUNS_MIN\n    def baseline_tier(self) -> str           # key `baseline-tier`\n    def finding_cost_max_usd(self) -> float  # key `finding-cost-max-usd`; ValueError when a bool, not an int or float, or negative\n    Every list key that holds no list raises ValueError(\"Invalid <key>: <value!r>. Must be a list.\").\n\nThe shipped section, added to src/hscaffold/conf/app.yaml right after the `head-to-head` section, under one comment line citing REQ-T11-07:\nreplay:\n  tickets: [reading, archive, monthly]\n  changes: [workflow-pack, agent-pack, brief-template, catalog-tier]\n  additions: [review-lens, max-agents]\n  measures: [done-passed, tokens, cost-usd, time-s, rework-rounds, review-findings]\n  model-measures: [done-passed, tokens, cost-usd, time-s, rework-rounds, review-findings]\n  flag-measures: [done-passed, review-findings]\n  better: {done-passed: higher, tokens: lower, cost-usd: lower, time-s: lower, rework-rounds: lower, review-findings: lower}\n  runs: 2\n  baseline-tier: strong\n  finding-cost-max-usd: 1.0",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "FrozenTicket and ReferenceSuite, the readers of the frozen reference tickets",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "tests/e2e/replay/reference/ticket.py",
      "tests/e2e/replay/reference/suite.py"
    ],
    "brief": "Write `FrozenTicket` and `ReferenceSuite` exactly as the interface pins them. The frozen data of the three shipped tickets is written by another task, so make the tmp-folder tests of K02 pass and leave the shipped-ticket cases to that task.\n\nSpecifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criterion 1. REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md). REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md): the samples. Layout: docs/specs/03-technical/repository-layout.md.\n\nReuse tests.e2e.benchmark.sample.sample.SampleProject for the copy and its `stored_name`, and tests.e2e.benchmark.contender.command.PlannedCommand for the steps. Commit the frozen files the way SampleProject._commit does: every GIT_* variable left out, a local identity, commit.gpgsign false, `add --all --force`, `commit --no-verify`. The start's tree must depend only on the files' content, so `tree()` uses `git rev-parse HEAD^{tree}`.\n\nWrite the classes like the modules of tests/e2e/benchmark/: Google docstrings, the two banners, ClassVar constants, `typing` generics, no Any, object or `|`, and files opened with encoding=\"utf-8\". Do not change K02's tests (TKT-19).\n\nInterface (the tests and the code meet on it): Module `tests/e2e/replay/reference/ticket.py`:\nclass FrozenTicket:  # plain class, no base\n    FOLDER: ClassVar[Path] = Path(__file__).resolve().parent   # tests/e2e/replay/reference/\n    DESCRIPTOR: ClassVar[str] = \"ticket.yaml\"\n    TICKET_FILE: ClassVar[str] = \"TICKET.md\"\n    PLAN_FILE: ClassVar[str] = \"PLAN.md\"\n    HARNESS_FILE: ClassVar[str] = \"harness.yaml\"\n    SPEC_FOLDER: ClassVar[str] = \"spec\"\n    START_FOLDER: ClassVar[str] = \"start\"\n    ACCEPTANCE_FOLDER: ClassVar[str] = \"acceptance\"\n    APPROVED: ClassVar[str] = \"**Plan:** 🟢 Approved\"\n    ID_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n    name: str; folder: Path (= <folder or FOLDER>/<name>); document: Dict[str, JsonValue]\n    def __init__(self, name: str, folder: Optional[Path] = None) -> None  # reads <folder>/<name>/ticket.yaml; ValueError naming the path when it is missing or holds no mapping\n    def ticket_id(self) -> str      # key `id`; ValueError unless it matches ID_PATTERN\n    def sample(self) -> str         # key `sample`; ValueError unless in SampleProject.NAMES (tests.e2e.benchmark.sample.sample)\n    def start_tree(self) -> str     # key `start-tree`; ValueError unless 40 lower-case hexadecimal characters\n    def steps(self) -> List[PlannedCommand]       # key `steps`: list of {step, kind, run, interventions} -> PlannedCommand(step, kind, arguments=run, interventions) of tests.e2e.benchmark.contender.command\n    def done_check(self) -> List[PlannedCommand]  # key `done-check`: list of {name, run} -> PlannedCommand(step=name, kind=\"command\", arguments=run, interventions=0)\n    def specifications(self) -> List[Path]        # the *.md files of spec/, sorted\n    def check(self) -> None   # ValueError naming the first missing piece: TICKET.md, PLAN.md, harness.yaml, at least one spec/ page, PLAN.md without APPROVED, a bad id, sample or start-tree, no step, a step kind not in (\"command\", \"agent\"), a negative interventions, no done check\n    def acceptance(self, target: Path) -> Path    # copies acceptance/*.txt into target under SampleProject.stored_name; returns target\n    def start(self, target: Path) -> Path         # SampleProject(sample()).copy(target); lays every start/**/*.txt file under target at its relative path with stored_name; writes TICKET.md and PLAN.md to docs/tickets/<id>/ and each spec page to docs/specs/<page name>; commits them in one commit (local identity, commit.gpgsign false, --no-verify, every GIT_* variable left out of the environment); returns target. ValueError when target exists and is not empty\n    def tree(self, project: Path) -> str          # `git rev-parse HEAD^{tree}` run in project, stripped\n    Invariant: tree(start(an empty folder)) == start_tree().\n\nModule `tests/e2e/replay/reference/suite.py`:\nclass ReferenceSuite:\n    TICKETS_MIN: ClassVar[int] = 3\n    TICKETS_MAX: ClassVar[int] = 5\n    names: List[str]; folder: Path\n    def __init__(self, names: Sequence[str], folder: Optional[Path] = None) -> None   # folder defaults to FrozenTicket.FOLDER\n    def tickets(self) -> List[FrozenTicket]   # one per name, in order\n    def check(self) -> None   # ValueError when the count is outside [TICKETS_MIN, TICKETS_MAX], a name or a ticket id repeats, or a ticket's check() fails\n\nFrozen data, one folder per reference ticket in tests/e2e/replay/reference/<name>/: ticket.yaml, TICKET.md, PLAN.md, harness.yaml, spec/<page>.md, acceptance/test-<name>.py.txt, and for archive start/src/reading/reading.py.txt. The shipped tickets are reading (T1.01, sample new), archive (T1.02, sample new) and monthly (T1.03, sample existing).\nticket.yaml shape:\nid: T1.01\nsample: new\nstart-tree: <40 hexadecimal characters>\nsteps:\n  - {step: set-up, kind: command, run: [cp, '{ticket}/harness.yaml', '{project}/harness.yaml'], interventions: 0}\n  - {step: set-up, kind: agent, run: ['{engine}', init, --config, '{project}/harness.yaml'], interventions: 0}\n  - {step: run, kind: agent, run: ['{engine}', ticket, run, '{id}'], interventions: 1}\ndone-check:\n  - {name: acceptance, run: [<the command that runs the hidden acceptance tests of {acceptance} on {project}>]}\nThe steps may use the placeholders {engine}, {project}, {ticket} (the frozen folder), {id}, {run} and {acceptance}.",
    "done_when": "Every test of `uv run pytest tests/e2e/replay/reference -n 2` that builds its frozen ticket under tmp_path passes; only the cases on the shipped tickets reading, archive and monthly may still fail. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/replay/reference` pass.",
    "interface": "Module `tests/e2e/replay/reference/ticket.py`:\nclass FrozenTicket:  # plain class, no base\n    FOLDER: ClassVar[Path] = Path(__file__).resolve().parent   # tests/e2e/replay/reference/\n    DESCRIPTOR: ClassVar[str] = \"ticket.yaml\"\n    TICKET_FILE: ClassVar[str] = \"TICKET.md\"\n    PLAN_FILE: ClassVar[str] = \"PLAN.md\"\n    HARNESS_FILE: ClassVar[str] = \"harness.yaml\"\n    SPEC_FOLDER: ClassVar[str] = \"spec\"\n    START_FOLDER: ClassVar[str] = \"start\"\n    ACCEPTANCE_FOLDER: ClassVar[str] = \"acceptance\"\n    APPROVED: ClassVar[str] = \"**Plan:** 🟢 Approved\"\n    ID_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n    name: str; folder: Path (= <folder or FOLDER>/<name>); document: Dict[str, JsonValue]\n    def __init__(self, name: str, folder: Optional[Path] = None) -> None  # reads <folder>/<name>/ticket.yaml; ValueError naming the path when it is missing or holds no mapping\n    def ticket_id(self) -> str      # key `id`; ValueError unless it matches ID_PATTERN\n    def sample(self) -> str         # key `sample`; ValueError unless in SampleProject.NAMES (tests.e2e.benchmark.sample.sample)\n    def start_tree(self) -> str     # key `start-tree`; ValueError unless 40 lower-case hexadecimal characters\n    def steps(self) -> List[PlannedCommand]       # key `steps`: list of {step, kind, run, interventions} -> PlannedCommand(step, kind, arguments=run, interventions) of tests.e2e.benchmark.contender.command\n    def done_check(self) -> List[PlannedCommand]  # key `done-check`: list of {name, run} -> PlannedCommand(step=name, kind=\"command\", arguments=run, interventions=0)\n    def specifications(self) -> List[Path]        # the *.md files of spec/, sorted\n    def check(self) -> None   # ValueError naming the first missing piece: TICKET.md, PLAN.md, harness.yaml, at least one spec/ page, PLAN.md without APPROVED, a bad id, sample or start-tree, no step, a step kind not in (\"command\", \"agent\"), a negative interventions, no done check\n    def acceptance(self, target: Path) -> Path    # copies acceptance/*.txt into target under SampleProject.stored_name; returns target\n    def start(self, target: Path) -> Path         # SampleProject(sample()).copy(target); lays every start/**/*.txt file under target at its relative path with stored_name; writes TICKET.md and PLAN.md to docs/tickets/<id>/ and each spec page to docs/specs/<page name>; commits them in one commit (local identity, commit.gpgsign false, --no-verify, every GIT_* variable left out of the environment); returns target. ValueError when target exists and is not empty\n    def tree(self, project: Path) -> str          # `git rev-parse HEAD^{tree}` run in project, stripped\n    Invariant: tree(start(an empty folder)) == start_tree().\n\nModule `tests/e2e/replay/reference/suite.py`:\nclass ReferenceSuite:\n    TICKETS_MIN: ClassVar[int] = 3\n    TICKETS_MAX: ClassVar[int] = 5\n    names: List[str]; folder: Path\n    def __init__(self, names: Sequence[str], folder: Optional[Path] = None) -> None   # folder defaults to FrozenTicket.FOLDER\n    def tickets(self) -> List[FrozenTicket]   # one per name, in order\n    def check(self) -> None   # ValueError when the count is outside [TICKETS_MIN, TICKETS_MAX], a name or a ticket id repeats, or a ticket's check() fails\n\nFrozen data, one folder per reference ticket in tests/e2e/replay/reference/<name>/: ticket.yaml, TICKET.md, PLAN.md, harness.yaml, spec/<page>.md, acceptance/test-<name>.py.txt, and for archive start/src/reading/reading.py.txt. The shipped tickets are reading (T1.01, sample new), archive (T1.02, sample new) and monthly (T1.03, sample existing).\nticket.yaml shape:\nid: T1.01\nsample: new\nstart-tree: <40 hexadecimal characters>\nsteps:\n  - {step: set-up, kind: command, run: [cp, '{ticket}/harness.yaml', '{project}/harness.yaml'], interventions: 0}\n  - {step: set-up, kind: agent, run: ['{engine}', init, --config, '{project}/harness.yaml'], interventions: 0}\n  - {step: run, kind: agent, run: ['{engine}', ticket, run, '{id}'], interventions: 1}\ndone-check:\n  - {name: acceptance, run: [<the command that runs the hidden acceptance tests of {acceptance} on {project}>]}\nThe steps may use the placeholders {engine}, {project}, {ticket} (the frozen folder), {id}, {run} and {acceptance}.",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "ReplayComparison and MeasureDelta: compare with the baseline and flag",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "tests/e2e/replay/comparison/comparison.py",
      "tests/e2e/replay/comparison/delta.py"
    ],
    "brief": "Write `MeasureDelta` and `ReplayComparison` exactly as the interface pins them.\n\nSpecifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criteria 2 and 3: the result compares, per ticket, the done check's verdict, tokens, cost, time, rework rounds and review findings, with the spread. A change worse beyond the spread on the done check or the review findings is flagged. REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criterion 5: the spread is the head-to-head's, so reuse tests.e2e.benchmark.spread.summary.RunSummary and do not write a second spread.\n\nWrite the classes like the modules of tests/e2e/benchmark/ (spread/summary.py): Google docstrings, the two banners, `typing` generics, no Any, object or `|`, and `match`/`case` on the direction. Do not change K04's tests (TKT-19).\n\nInterface (the tests and the code meet on it): Module `tests/e2e/replay/comparison/delta.py`:\nclass MeasureDelta(NamedTuple):\n    ticket: str             # the reference ticket's name (MeasureSpread.sample)\n    measure: str\n    better: str             # \"higher\" or \"lower\"\n    current: MeasureSpread  # tests.e2e.benchmark.spread.spread.MeasureSpread, of the current version or the recorded baseline\n    changed: MeasureSpread\n    worse: bool             # changed worse than current beyond current's spread\n\nModule `tests/e2e/replay/comparison/comparison.py`:\nclass ReplayComparison:\n    better: Dict[str, str]; model_measures: List[str]; flag_measures: List[str]\n    def __init__(self, better: Dict[str, str], model_measures: Sequence[str], flag_measures: Sequence[str]) -> None\n    def worse(self, better: str, current: MeasureSpread, changed: MeasureSpread) -> bool\n        # \"lower\": changed.median > current.high; \"higher\": changed.median < current.low; ValueError for any other value\n    def spreads(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[MeasureSpread]\n        # RunSummary(model_measures).spreads(runs) of tests.e2e.benchmark.spread.summary, with its ValueError on no run or on runs that differ\n    def compare(self, current: Sequence[MeasureSpread], changed: Sequence[MeasureSpread]) -> List[MeasureDelta]\n        # pairs the spreads by (sample, measure) and ignores the contender; one delta per measure of `better` found on both sides, sorted by ticket then measure\n        # ValueError when the two sides do not hold the same (sample, measure) pairs\n    def flagged(self, deltas: Sequence[MeasureDelta]) -> bool\n        # True when a delta whose measure is in flag_measures is worse\n\nExisting: MeasureSpread(contender: str, sample: str, measure: str, median: float, low: float, high: float, runs: int). ContenderMeasures(contender, sample, version, values: Dict[str, float], steps: List[MeasuredStep]) (tests.e2e.benchmark.measure.measure). RunSummary(model_measures: Sequence[str]).spreads(runs) -> List[MeasureSpread].",
    "done_when": "`uv run pytest tests/e2e/replay/comparison -n 2` passes. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/replay/comparison` pass.",
    "interface": "Module `tests/e2e/replay/comparison/delta.py`:\nclass MeasureDelta(NamedTuple):\n    ticket: str             # the reference ticket's name (MeasureSpread.sample)\n    measure: str\n    better: str             # \"higher\" or \"lower\"\n    current: MeasureSpread  # tests.e2e.benchmark.spread.spread.MeasureSpread, of the current version or the recorded baseline\n    changed: MeasureSpread\n    worse: bool             # changed worse than current beyond current's spread\n\nModule `tests/e2e/replay/comparison/comparison.py`:\nclass ReplayComparison:\n    better: Dict[str, str]; model_measures: List[str]; flag_measures: List[str]\n    def __init__(self, better: Dict[str, str], model_measures: Sequence[str], flag_measures: Sequence[str]) -> None\n    def worse(self, better: str, current: MeasureSpread, changed: MeasureSpread) -> bool\n        # \"lower\": changed.median > current.high; \"higher\": changed.median < current.low; ValueError for any other value\n    def spreads(self, runs: Sequence[Sequence[ContenderMeasures]]) -> List[MeasureSpread]\n        # RunSummary(model_measures).spreads(runs) of tests.e2e.benchmark.spread.summary, with its ValueError on no run or on runs that differ\n    def compare(self, current: Sequence[MeasureSpread], changed: Sequence[MeasureSpread]) -> List[MeasureDelta]\n        # pairs the spreads by (sample, measure) and ignores the contender; one delta per measure of `better` found on both sides, sorted by ticket then measure\n        # ValueError when the two sides do not hold the same (sample, measure) pairs\n    def flagged(self, deltas: Sequence[MeasureDelta]) -> bool\n        # True when a delta whose measure is in flag_measures is worse\n\nExisting: MeasureSpread(contender: str, sample: str, measure: str, median: float, low: float, high: float, runs: int). ContenderMeasures(contender, sample, version, values: Dict[str, float], steps: List[MeasuredStep]) (tests.e2e.benchmark.measure.measure). RunSummary(model_measures: Sequence[str]).spreads(runs) -> List[MeasureSpread].",
    "wave": 2
  },
  {
    "id": "K16",
    "title": "The plain-session contender, its per-criterion verdict and its section of the result page",
    "agent": "implementer",
    "depends_on": [
      "K07"
    ],
    "files": [
      "tests/e2e/benchmark/contender/contender.py",
      "tests/e2e/benchmark/contender/plain-session.yaml",
      "tests/e2e/benchmark/session/comparison.py",
      "tests/e2e/benchmark/session/verdict.py",
      "tests/e2e/benchmark/page/page.py"
    ],
    "brief": "Add the plain session of the same AI tool as a contender of the head-to-head, exactly as the interface pins it:\n- the new constants of ContenderPlan,\n- plain-session.yaml,\n- CriterionVerdict and PlainSessionComparison in the new folder tests/e2e/benchmark/session/,\n- the optional `verdicts` parameter and PLAIN_SESSION_SECTION of ResultPage.\n\nSpecifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criterion 4: one agent, the strong tier, no workflow pack, the same brief, measured on the same criteria, and the result says per criterion whether the harness beats it. REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criterion 8. D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): every existing test of tests/e2e/benchmark/ passes unchanged, and render without verdicts gives today's page byte for byte.\n\nWrite the plan file in the shape of bmad.yaml, with one `claude -p` agent call per step from specify to merge. Use `--model opus`, the strong tier of model-catalog.anthropic in src/hscaffold/conf/app.yaml, and write a comment at the top saying so. The instructions of each step are plain sentences with the {brief} placeholder, confirmed by the maintainer before the full run, as BMAD's commands are.\n\nWrite the classes like the modules of tests/e2e/benchmark/: Google docstrings, the two banners, `typing` generics, no Any, object or `|`, and `match`/`case` on `better`. Do not change K07's tests (TKT-19).\n\nInterface (the tests and the code meet on it): Changed module `tests/e2e/benchmark/contender/contender.py`, class ContenderPlan:\n    CONTENDERS: ClassVar[Tuple[str, ...]] = (\"bmad\", \"openspec\", \"harness-scaffold\", \"plain-session\")\n    SUBJECT: ClassVar[str] = \"harness-scaffold\"   (unchanged)\n    BASELINE: ClassVar[str] = \"plain-session\"     (new: the plain session of the same AI tool)\n    Every other member is unchanged.\n\nNew plan file `tests/e2e/benchmark/contender/plain-session.yaml`, read by ContenderPlan(\"plain-session\", version):\n    requires: [claude, git]\n    version: [claude, --version]\n    probes: {}, and no `additions` key\n    steps:\n      install: for new and existing, one `command` [claude, --version] with interventions 0\n      set-up: new: [] and existing: [] (no workflow pack, no engine)\n      specify, plan, build, review, merge: for each sample exactly one `agent` command\n        [claude, -p, \"<the instruction of the step> {brief}\", --model, opus, --output-format, json]\n        with interventions specify 1, plan 1, build 0, review 0, merge 1\n    No argument holds {engine} or {plan}. `opus` is the `strong` tier of model-catalog.anthropic.tiers in src/hscaffold/conf/app.yaml.\n\nNew module `tests/e2e/benchmark/session/verdict.py`:\nclass CriterionVerdict(NamedTuple):\n    criterion_id: str\n    title: str\n    subject: Optional[float]   # the subject's value on the criterion's measure, None when not measured\n    baseline: Optional[float]  # the plain session's value, None when not measured\n    beaten: Optional[bool]     # True when the subject is strictly better in the criterion's `better` direction, False when not (a tie included), None when either is not measured\n\nNew module `tests/e2e/benchmark/session/comparison.py`:\nclass PlainSessionComparison:\n    subject: str; baseline: str\n    def __init__(self, subject: str = \"harness-scaffold\", baseline: str = \"plain-session\") -> None\n    def verdicts(self, matrix: ScoreMatrix) -> List[CriterionVerdict]   # one per matrix.rows, in order, from row.values.get(subject), row.values.get(baseline) and row.criterion.better; ValueError when better is neither \"higher\" nor \"lower\"\n\nChanged module `tests/e2e/benchmark/page/page.py`, class ResultPage:\n    PLAIN_SESSION_SECTION: ClassVar[str] = \"## Against a plain session\"   (new; SECTIONS unchanged)\n    def render(self, matrix: ScoreMatrix, spreads: Sequence[MeasureSpread], unstable: Sequence[str], mode: str, verdicts: Optional[Sequence[CriterionVerdict]] = None) -> str\n        # the same output as today when verdicts is None\n        # otherwise PLAIN_SESSION_SECTION comes right after the \"## Gaps\" section, with a table Criterion | Harness-Scaffold | Plain session | Harness-Scaffold beats it\n        # a value is \"not measured\" when None, and the last cell is \"yes\", \"no\" or \"not measured\"\n\nExisting: ScoreMatrix(rows: List[ScoredCriterion], gaps, versions, usage, tracked) (tests.e2e.benchmark.score.matrix). ScoredCriterion(criterion: Criterion, values: Dict[str, Optional[float]], ranks: Dict[str, int], winner: Optional[str]) (tests.e2e.benchmark.score.row). Criterion(id, title, measure, better, next_step, nobody_wins) (tests.e2e.benchmark.catalog.criterion).",
    "done_when": "`uv run pytest tests/e2e/benchmark/contender tests/e2e/benchmark/session tests/e2e/benchmark/page tests/e2e/benchmark/claim tests/e2e/benchmark/score -n 2` passes. `uv run pytest tests/e2e/benchmark/run -n 2` passes unchanged. TestFullRun is skipped without HSCAFFOLD_BENCHMARK_FULL. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/benchmark` pass.",
    "interface": "Changed module `tests/e2e/benchmark/contender/contender.py`, class ContenderPlan:\n    CONTENDERS: ClassVar[Tuple[str, ...]] = (\"bmad\", \"openspec\", \"harness-scaffold\", \"plain-session\")\n    SUBJECT: ClassVar[str] = \"harness-scaffold\"   (unchanged)\n    BASELINE: ClassVar[str] = \"plain-session\"     (new: the plain session of the same AI tool)\n    Every other member is unchanged.\n\nNew plan file `tests/e2e/benchmark/contender/plain-session.yaml`, read by ContenderPlan(\"plain-session\", version):\n    requires: [claude, git]\n    version: [claude, --version]\n    probes: {}, and no `additions` key\n    steps:\n      install: for new and existing, one `command` [claude, --version] with interventions 0\n      set-up: new: [] and existing: [] (no workflow pack, no engine)\n      specify, plan, build, review, merge: for each sample exactly one `agent` command\n        [claude, -p, \"<the instruction of the step> {brief}\", --model, opus, --output-format, json]\n        with interventions specify 1, plan 1, build 0, review 0, merge 1\n    No argument holds {engine} or {plan}. `opus` is the `strong` tier of model-catalog.anthropic.tiers in src/hscaffold/conf/app.yaml.\n\nNew module `tests/e2e/benchmark/session/verdict.py`:\nclass CriterionVerdict(NamedTuple):\n    criterion_id: str\n    title: str\n    subject: Optional[float]   # the subject's value on the criterion's measure, None when not measured\n    baseline: Optional[float]  # the plain session's value, None when not measured\n    beaten: Optional[bool]     # True when the subject is strictly better in the criterion's `better` direction, False when not (a tie included), None when either is not measured\n\nNew module `tests/e2e/benchmark/session/comparison.py`:\nclass PlainSessionComparison:\n    subject: str; baseline: str\n    def __init__(self, subject: str = \"harness-scaffold\", baseline: str = \"plain-session\") -> None\n    def verdicts(self, matrix: ScoreMatrix) -> List[CriterionVerdict]   # one per matrix.rows, in order, from row.values.get(subject), row.values.get(baseline) and row.criterion.better; ValueError when better is neither \"higher\" nor \"lower\"\n\nChanged module `tests/e2e/benchmark/page/page.py`, class ResultPage:\n    PLAIN_SESSION_SECTION: ClassVar[str] = \"## Against a plain session\"   (new; SECTIONS unchanged)\n    def render(self, matrix: ScoreMatrix, spreads: Sequence[MeasureSpread], unstable: Sequence[str], mode: str, verdicts: Optional[Sequence[CriterionVerdict]] = None) -> str\n        # the same output as today when verdicts is None\n        # otherwise PLAIN_SESSION_SECTION comes right after the \"## Gaps\" section, with a table Criterion | Harness-Scaffold | Plain session | Harness-Scaffold beats it\n        # a value is \"not measured\" when None, and the last cell is \"yes\", \"no\" or \"not measured\"\n\nExisting: ScoreMatrix(rows: List[ScoredCriterion], gaps, versions, usage, tracked) (tests.e2e.benchmark.score.matrix). ScoredCriterion(criterion: Criterion, values: Dict[str, Optional[float]], ranks: Dict[str, int], winner: Optional[str]) (tests.e2e.benchmark.score.row). Criterion(id, title, measure, better, next_step, nobody_wins) (tests.e2e.benchmark.catalog.criterion).",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "Freeze the three reference tickets: reading, archive and monthly",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K10"
    ],
    "files": [
      "tests/e2e/replay/reference/reading/ticket.yaml",
      "tests/e2e/replay/reference/reading/TICKET.md",
      "tests/e2e/replay/reference/reading/PLAN.md",
      "tests/e2e/replay/reference/reading/harness.yaml",
      "tests/e2e/replay/reference/reading/spec/reading-list.md",
      "tests/e2e/replay/reference/reading/acceptance/test-reading.py.txt",
      "tests/e2e/replay/reference/archive/ticket.yaml",
      "tests/e2e/replay/reference/archive/TICKET.md",
      "tests/e2e/replay/reference/archive/PLAN.md",
      "tests/e2e/replay/reference/archive/harness.yaml",
      "tests/e2e/replay/reference/archive/spec/archive.md",
      "tests/e2e/replay/reference/archive/acceptance/test-archive.py.txt",
      "tests/e2e/replay/reference/archive/start/src/reading/reading.py.txt",
      "tests/e2e/replay/reference/monthly/ticket.yaml",
      "tests/e2e/replay/reference/monthly/TICKET.md",
      "tests/e2e/replay/reference/monthly/PLAN.md",
      "tests/e2e/replay/reference/monthly/harness.yaml",
      "tests/e2e/replay/reference/monthly/spec/monthly-total.md",
      "tests/e2e/replay/reference/monthly/acceptance/test-monthly.py.txt",
      "tests/e2e/replay/reference/archive/roadmap.md",
      "tests/e2e/replay/reference/archive/ticket-graph.json",
      "tests/e2e/replay/reference/monthly/roadmap.md",
      "tests/e2e/replay/reference/monthly/ticket-graph.json",
      "tests/e2e/replay/reference/reading/roadmap.md",
      "tests/e2e/replay/reference/reading/ticket-graph.json"
    ],
    "brief": "Write the frozen data of the three reference tickets of the replay suite. This is data only, no Python module: Markdown, YAML and `.txt` files, read by FrozenTicket (tests/e2e/replay/reference/ticket.py).\n\nSpecifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criterion 1: on the head-to-head's sample projects, each frozen with its TICKET.md, specifications, start commit, approved plan and done check. REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md). REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md).\n\nThe tickets, taken only from the samples' briefs in tests/e2e/benchmark/sample/<sample>/brief.md:\n- `reading`, T1.01 on the `new` sample: the ReadingList package with add, mark_read and unread, as its brief states. TICKET.md settles the brief's seeded contradiction conservatively at 50 titles, and records that as an assumption.\n- `archive`, T1.02 on the `new` sample: archiving a title the reader is no longer interested in, removed from the list for good. Its start/src/reading/reading.py.txt lays a minimal ReadingList (the reading ticket's result) over the sample.\n- `monthly`, T1.03 on the `existing` sample: Ledger.monthly_total(year, month), as its brief states.\n\nFor each ticket:\n- TICKET.md, in the shape of the engine's ticket template, with its acceptance criteria.\n- spec/<page>.md, the frozen specification page the ticket cites.\n- PLAN.md, an approved plan in the engine's PLAN.md form, holding the line `**Plan:** 🟢 Approved`.\n- harness.yaml, copied from tests/e2e/benchmark/contender/harness.yaml for the new sample, or harness-existing.yaml for the existing one.\n- acceptance/test-<name>.py.txt, the hidden acceptance tests. Store them as `.txt` with `-` for `_`, like the benchmark samples.\n- ticket.yaml, in the shape of the interface.\n\nThe set-up steps mirror those of tests/e2e/benchmark/contender/harness-scaffold.yaml for the same sample. The done check runs the acceptance tests the way tests/e2e/benchmark/measure/defect/defect.py (DefectCount) runs them. Compute `start-tree` with `FrozenTicket(name).tree(FrozenTicket(name).start(<an empty tmp folder>))` and write it in.\n\nThe real-run commands are confirmed by the maintainer before the paid run, as BMAD's are. Write that as a comment at the top of each ticket.yaml. File names hold no underscore (kebab-case-files).",
    "done_when": "`uv run pytest tests/e2e/replay/reference -n 2` passes in full: every shipped ticket passes check(), and its start tree equals its start-tree. `uv run pytest tests/convention -n 2` passes.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K14",
    "title": "TierTrial and AdditionTrial: keep a smaller tier, a lens or a higher max-agents only when it pays",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K13"
    ],
    "files": [
      "tests/e2e/replay/trial/tier.py",
      "tests/e2e/replay/trial/addition.py"
    ],
    "brief": "Write `TierTrial` and `AdditionTrial` exactly as the interface pins them, on top of ReplayComparison (tests/e2e/replay/comparison/comparison.py).\n\nSpecifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criterion 5: one baseline run on the strong tier for every step, and a smaller tier kept for a role only within that baseline's spread, one role changed at a time. Criterion 6: a review lens or a higher max-agents enters a shipped pack only when it finds more than it costs. REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), criterion 4. REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md).\n\nThe measure of \"finds more than it costs\" is the plan's proposal, for the person to approve: more findings, no done check worse, and the extra cost at most the extra findings times finding-cost-max-usd. Write it under the class docstring's `Notes:`.\n\nWrite the classes like the modules of tests/e2e/benchmark/: Google docstrings, the two banners, ClassVar constants, `typing` generics, no Any, object or `|`. Do not change K05's tests (TKT-19).\n\nInterface (the tests and the code meet on it): Module `tests/e2e/replay/trial/tier.py`:\nclass TierTrial:\n    comparison: ReplayComparison; baseline_tier: str\n    def __init__(self, comparison: ReplayComparison, baseline_tier: str = \"strong\") -> None\n    def check_baseline(self, tiers: Dict[str, str]) -> None   # role -> tier; ValueError naming the first role whose tier is not baseline_tier, or when tiers is empty\n    def changed_role(self, baseline: Dict[str, str], trial: Dict[str, str]) -> str   # the one role whose tier differs; ValueError when the role sets differ, when no role differs, or when more than one does (one role changed at a time)\n    def kept(self, baseline: Sequence[MeasureSpread], trial: Sequence[MeasureSpread]) -> bool   # True when no delta of comparison.compare(baseline, trial) is worse, on any measure\n\nModule `tests/e2e/replay/trial/addition.py`:\nclass AdditionTrial:\n    FINDINGS: ClassVar[str] = \"review-findings\"\n    COST: ClassVar[str] = \"cost-usd\"\n    DONE: ClassVar[str] = \"done-passed\"\n    comparison: ReplayComparison; finding_cost_max_usd: float\n    def __init__(self, comparison: ReplayComparison, finding_cost_max_usd: float) -> None\n    def gain(self, without: Sequence[MeasureSpread], with_addition: Sequence[MeasureSpread]) -> Tuple[float, float]\n        # (extra findings, extra cost in USD): the sums over the tickets of with_addition's median minus without's median, of FINDINGS and of COST\n        # ValueError when either side lacks FINDINGS or COST for a ticket, or the tickets differ\n    def enters(self, without: Sequence[MeasureSpread], with_addition: Sequence[MeasureSpread]) -> bool\n        # True only when extra findings > 0, no DONE delta of comparison.compare(without, with_addition) is worse, and extra cost <= extra findings * finding_cost_max_usd\n\nUsed: ReplayComparison(better: Dict[str, str], model_measures: Sequence[str], flag_measures: Sequence[str]) with worse(better, current, changed) -> bool, compare(current, changed) -> List[MeasureDelta], flagged(deltas) -> bool (tests.e2e.replay.comparison.comparison). MeasureDelta(ticket, measure, better, current, changed, worse) (tests.e2e.replay.comparison.delta). MeasureSpread(contender, sample, measure, median, low, high, runs) (tests.e2e.benchmark.spread.spread).",
    "done_when": "`uv run pytest tests/e2e/replay/trial -n 2` passes. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/replay/trial` pass.",
    "interface": "Module `tests/e2e/replay/trial/tier.py`:\nclass TierTrial:\n    comparison: ReplayComparison; baseline_tier: str\n    def __init__(self, comparison: ReplayComparison, baseline_tier: str = \"strong\") -> None\n    def check_baseline(self, tiers: Dict[str, str]) -> None   # role -> tier; ValueError naming the first role whose tier is not baseline_tier, or when tiers is empty\n    def changed_role(self, baseline: Dict[str, str], trial: Dict[str, str]) -> str   # the one role whose tier differs; ValueError when the role sets differ, when no role differs, or when more than one does (one role changed at a time)\n    def kept(self, baseline: Sequence[MeasureSpread], trial: Sequence[MeasureSpread]) -> bool   # True when no delta of comparison.compare(baseline, trial) is worse, on any measure\n\nModule `tests/e2e/replay/trial/addition.py`:\nclass AdditionTrial:\n    FINDINGS: ClassVar[str] = \"review-findings\"\n    COST: ClassVar[str] = \"cost-usd\"\n    DONE: ClassVar[str] = \"done-passed\"\n    comparison: ReplayComparison; finding_cost_max_usd: float\n    def __init__(self, comparison: ReplayComparison, finding_cost_max_usd: float) -> None\n    def gain(self, without: Sequence[MeasureSpread], with_addition: Sequence[MeasureSpread]) -> Tuple[float, float]\n        # (extra findings, extra cost in USD): the sums over the tickets of with_addition's median minus without's median, of FINDINGS and of COST\n        # ValueError when either side lacks FINDINGS or COST for a ticket, or the tickets differ\n    def enters(self, without: Sequence[MeasureSpread], with_addition: Sequence[MeasureSpread]) -> bool\n        # True only when extra findings > 0, no DONE delta of comparison.compare(without, with_addition) is worse, and extra cost <= extra findings * finding_cost_max_usd\n\nUsed: ReplayComparison(better: Dict[str, str], model_measures: Sequence[str], flag_measures: Sequence[str]) with worse(better, current, changed) -> bool, compare(current, changed) -> List[MeasureDelta], flagged(deltas) -> bool (tests.e2e.replay.comparison.comparison). MeasureDelta(ticket, measure, better, current, changed, worse) (tests.e2e.replay.comparison.delta). MeasureSpread(contender, sample, measure, median, low, high, runs) (tests.e2e.benchmark.spread.spread).",
    "wave": 3
  },
  {
    "id": "K15",
    "title": "The kept baseline file, the replay result page and the release decision",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K13"
    ],
    "files": [
      "tests/e2e/replay/baseline/baseline.py",
      "tests/e2e/replay/baseline/record.py",
      "docs/head-to-head/baseline.json",
      "tests/e2e/replay/result/page.py",
      "tests/e2e/replay/result/decision.py"
    ],
    "brief": "Write `BaselineRecord`, `ReplayBaseline`, `ReplayPage` and `ReleaseDecision` exactly as the interface pins them. Create the pending docs/head-to-head/baseline.json, which the maintainer's first paid run replaces.\n\nSpecifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criteria 2, 3, 7 and 8: the baseline of each paid run is kept with the release as a file of docs/head-to-head/ (Proposed), a flagged change ships only with the maintainer's decision recorded in the release notes, and the cost is reported. REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), criterion 7.\n\nThe formats of the baseline file, the page and the decision line are the plan's proposal (TKT-8). Write them under each class docstring's `Notes:`. Model the page on tests/e2e/benchmark/page/page.py (ResultPage). Write the JSON with the standard `json` module, kebab-case keys (D38), and files opened with encoding=\"utf-8\".\n\nWrite the classes like the modules of tests/e2e/benchmark/: Google docstrings, the two banners, ClassVar constants, `typing` generics, no Any, object or `|`. Do not change K06's tests (TKT-19).\n\nInterface (the tests and the code meet on it): Module `tests/e2e/replay/baseline/record.py`:\nclass BaselineRecord(NamedTuple):\n    release: str                  # the release the paid run was made for, \"unreleased\" before any\n    mode: str                     # one of \"pending\", \"stand-in\", \"full\"\n    cost_usd: float               # the cost of the run that recorded it\n    spreads: List[MeasureSpread]  # tests.e2e.benchmark.spread.spread.MeasureSpread\n\nModule `tests/e2e/replay/baseline/baseline.py`:\nclass ReplayBaseline:\n    PATH: ClassVar[Path] = Path(__file__).resolve().parents[4] / \"docs\" / \"head-to-head\" / \"baseline.json\"\n    MODES: ClassVar[Tuple[str, ...]] = (\"pending\", \"stand-in\", \"full\")\n    path: Path\n    def __init__(self, path: Optional[Path] = None) -> None   # PATH when None\n    def read(self) -> BaselineRecord   # ValueError naming the path when the file is missing, is not JSON, is not a mapping, lacks a key or has an extra one, or holds a mode not in MODES\n    def write(self, record: BaselineRecord) -> Path\n        # ValueError on a mode not in MODES\n        # writes UTF-8 JSON, indent 2, a final newline, kebab-case keys: {\"release\", \"mode\", \"cost-usd\", \"spreads\": [{\"contender\", \"sample\", \"measure\", \"median\", \"low\", \"high\", \"runs\"}]}, spreads sorted by sample then measure\n        # creates the parent folder; returns path\n    def pending(self) -> bool   # read().mode == \"pending\"\nThe shipped docs/head-to-head/baseline.json is {\"release\": \"unreleased\", \"mode\": \"pending\", \"cost-usd\": 0.0, \"spreads\": []}.\n\nModule `tests/e2e/replay/result/page.py`:\nclass ReplayPage:\n    TITLE: ClassVar[str] = \"# The replay suite: the result\"\n    MODES: ClassVar[Tuple[str, ...]] = (\"stand-in\", \"full\")\n    STAND_IN_LINE: ClassVar[str] = \"Stand-in agents: no measure holds until the paid run.\"\n    FLAG_LINE: ClassVar[str] = \"Flagged: worse than the baseline beyond the spread. It ships only with the maintainer's decision in the release notes.\"\n    CLEAR_LINE: ClassVar[str] = \"Not flagged: within the spread of the baseline.\"\n    SECTIONS: ClassVar[Tuple[str, ...]] = (\"## Change\", \"## Comparison\", \"## Verdict\", \"## Cost\")\n    def render(self, change: str, kind: str, deltas: Sequence[MeasureDelta], flagged: bool, mode: str, cost_usd: float) -> str\n        # TITLE, then SECTIONS in order, then a final newline:\n        # - Change: the change, its kind and the mode, with STAND_IN_LINE in stand-in mode.\n        # - Comparison: a table Ticket | Measure | Current | Changed | Worse. A spread is written \"median [low, high]\"; Worse is \"yes\" or \"no\".\n        # - Verdict: FLAG_LINE or CLEAR_LINE.\n        # - Cost: \"<cost_usd to 4 decimals> USD\".\n        # ValueError for a mode not in MODES\n    def write(self, text: str, target: Path) -> Path   # UTF-8, creates the parent folder, returns target\n\nModule `tests/e2e/replay/result/decision.py`:\nclass ReleaseDecision:\n    PREFIX: ClassVar[str] = \"Replay decision:\"\n    def line(self, change: str, decision: str) -> str   # \"Replay decision: <change>: <decision>\"; ValueError when either is empty after strip\n    def recorded(self, change: str, notes: str) -> bool   # a line of notes, stripped of a leading \"- \", starts with \"Replay decision: <change>: \" and is followed by a non-empty decision\n    def ships(self, change: str, flagged: bool, notes: str) -> bool   # not flagged, or recorded(change, notes)\n\nUsed: MeasureDelta(ticket, measure, better, current: MeasureSpread, changed: MeasureSpread, worse: bool) (tests.e2e.replay.comparison.delta). MeasureSpread(contender, sample, measure, median, low, high, runs).",
    "done_when": "`uv run pytest tests/e2e/replay/baseline tests/e2e/replay/result -n 2` passes. `uv run pytest tests/e2e/benchmark/claim -n 2` passes unchanged. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/replay/baseline tests/e2e/replay/result` pass.",
    "interface": "Module `tests/e2e/replay/baseline/record.py`:\nclass BaselineRecord(NamedTuple):\n    release: str                  # the release the paid run was made for, \"unreleased\" before any\n    mode: str                     # one of \"pending\", \"stand-in\", \"full\"\n    cost_usd: float               # the cost of the run that recorded it\n    spreads: List[MeasureSpread]  # tests.e2e.benchmark.spread.spread.MeasureSpread\n\nModule `tests/e2e/replay/baseline/baseline.py`:\nclass ReplayBaseline:\n    PATH: ClassVar[Path] = Path(__file__).resolve().parents[4] / \"docs\" / \"head-to-head\" / \"baseline.json\"\n    MODES: ClassVar[Tuple[str, ...]] = (\"pending\", \"stand-in\", \"full\")\n    path: Path\n    def __init__(self, path: Optional[Path] = None) -> None   # PATH when None\n    def read(self) -> BaselineRecord   # ValueError naming the path when the file is missing, is not JSON, is not a mapping, lacks a key or has an extra one, or holds a mode not in MODES\n    def write(self, record: BaselineRecord) -> Path\n        # ValueError on a mode not in MODES\n        # writes UTF-8 JSON, indent 2, a final newline, kebab-case keys: {\"release\", \"mode\", \"cost-usd\", \"spreads\": [{\"contender\", \"sample\", \"measure\", \"median\", \"low\", \"high\", \"runs\"}]}, spreads sorted by sample then measure\n        # creates the parent folder; returns path\n    def pending(self) -> bool   # read().mode == \"pending\"\nThe shipped docs/head-to-head/baseline.json is {\"release\": \"unreleased\", \"mode\": \"pending\", \"cost-usd\": 0.0, \"spreads\": []}.\n\nModule `tests/e2e/replay/result/page.py`:\nclass ReplayPage:\n    TITLE: ClassVar[str] = \"# The replay suite: the result\"\n    MODES: ClassVar[Tuple[str, ...]] = (\"stand-in\", \"full\")\n    STAND_IN_LINE: ClassVar[str] = \"Stand-in agents: no measure holds until the paid run.\"\n    FLAG_LINE: ClassVar[str] = \"Flagged: worse than the baseline beyond the spread. It ships only with the maintainer's decision in the release notes.\"\n    CLEAR_LINE: ClassVar[str] = \"Not flagged: within the spread of the baseline.\"\n    SECTIONS: ClassVar[Tuple[str, ...]] = (\"## Change\", \"## Comparison\", \"## Verdict\", \"## Cost\")\n    def render(self, change: str, kind: str, deltas: Sequence[MeasureDelta], flagged: bool, mode: str, cost_usd: float) -> str\n        # TITLE, then SECTIONS in order, then a final newline:\n        # - Change: the change, its kind and the mode, with STAND_IN_LINE in stand-in mode.\n        # - Comparison: a table Ticket | Measure | Current | Changed | Worse. A spread is written \"median [low, high]\"; Worse is \"yes\" or \"no\".\n        # - Verdict: FLAG_LINE or CLEAR_LINE.\n        # - Cost: \"<cost_usd to 4 decimals> USD\".\n        # ValueError for a mode not in MODES\n    def write(self, text: str, target: Path) -> Path   # UTF-8, creates the parent folder, returns target\n\nModule `tests/e2e/replay/result/decision.py`:\nclass ReleaseDecision:\n    PREFIX: ClassVar[str] = \"Replay decision:\"\n    def line(self, change: str, decision: str) -> str   # \"Replay decision: <change>: <decision>\"; ValueError when either is empty after strip\n    def recorded(self, change: str, notes: str) -> bool   # a line of notes, stripped of a leading \"- \", starts with \"Replay decision: <change>: \" and is followed by a non-empty decision\n    def ships(self, change: str, flagged: bool, notes: str) -> bool   # not flagged, or recorded(change, notes)\n\nUsed: MeasureDelta(ticket, measure, better, current: MeasureSpread, changed: MeasureSpread, worse: bool) (tests.e2e.replay.comparison.delta). MeasureSpread(contender, sample, measure, median, low, high, runs).",
    "wave": 3
  },
  {
    "id": "K19",
    "title": "README of conf/: the replay section of app.yaml",
    "agent": "doc-writer",
    "depends_on": [
      "K09"
    ],
    "files": [
      "src/hscaffold/conf/README.md"
    ],
    "brief": "Update src/hscaffold/conf/README.md for the new `replay` section of app.yaml. Add it where the README lists the sections, beside `head-to-head`, with its keys: tickets, changes, additions, measures, model-measures, flag-measures, better, runs, baseline-tier and finding-cost-max-usd. Say what each is for, that it is read only by tests/e2e/replay/catalog/catalog.py (ReplayCatalog), and that no engine module reads it, so the engine's behaviour is unchanged (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nLink REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). Say that finding-cost-max-usd (1.0) is a proposal waiting for the maintainer's confirmation. Keep the README's shape (.claude/skills/readme/). British English, no em dash, no graph drawn (TKT-29).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "ReplayRun and EngineVariant: one replay of the reference tickets under a variant",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K08",
      "K09",
      "K10",
      "K11",
      "K13",
      "K14",
      "K15"
    ],
    "files": [
      "tests/e2e/replay/run/run.py",
      "tests/e2e/replay/run/variant.py"
    ],
    "brief": "Write `EngineVariant` and `ReplayRun` exactly as the interface pins them. This task comes last among the replay implementers, so its done check also runs the stand-in mechanics test that ties the whole suite together.\n\nSpecifications: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), criteria 2 and 7. REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md): one verdict.json holding each check's name, command, exit code and status. D42 (docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): no engine module changes; the engine's own VerdictFile, VerdictRecord, VerdictCheck, CheckStatus and ReviewRecordFile are only used.\n\nRun every command through tests.e2e.benchmark.step.step.StepRunner, so that the tokens and cost come from the usage log of the wrapper. Read CheckStatus for the passed and failed members, and VerdictCheck for its required fields.\n\nWrite the classes like tests/e2e/benchmark/run/run.py (HeadToHead): Google docstrings, the two banners, ClassVar constants, `typing` generics, no Any, object or `|`. Do not change the tests of K03 or K08, nor the modules of the other replay tasks; report a blocking one in blocked_by (TKT-19).\n\nInterface (the tests and the code meet on it): Module `tests/e2e/replay/run/variant.py`:\nclass EngineVariant(NamedTuple):\n    name: str                  # \"current\", \"changed\" or a trial's name, kebab-case\n    engine: Path               # the hscaffold script the variant runs\n    overrides: Dict[str, str]  # extra placeholder values for the frozen steps\n\nModule `tests/e2e/replay/run/run.py`:\nclass ReplayRun:\n    JUDGE_FOLDER: ClassVar[str] = \"judge\"\n    PLACEHOLDERS: ClassVar[Tuple[str, ...]] = (\"engine\", \"project\", \"ticket\", \"id\", \"run\", \"acceptance\")\n    tickets: List[FrozenTicket]; work: Path (absolute); environment: Dict[str, str]; usage: UsageLog\n    def __init__(self, tickets: Sequence[FrozenTicket], work: Path, environment: Dict[str, str], usage: UsageLog) -> None\n    def folder(self, variant: EngineVariant, ticket: FrozenTicket) -> Path   # work / variant.name / ticket.name\n    def verdict_file(self, variant: EngineVariant, ticket: FrozenTicket) -> VerdictFile   # VerdictFile(folder(variant, ticket) / JUDGE_FOLDER, ticket.ticket_id())\n    def run(self, variant: EngineVariant) -> List[ContenderMeasures]\n        For each ticket, in order:\n        - ticket.check(); ticket.start(folder / \"project\"); ticket.acceptance(folder / \"acceptance\").\n        - The values are {engine: str(variant.engine), project, ticket: str(ticket.folder), id: ticket.ticket_id(), run: str(folder), acceptance}, plus variant.overrides.\n        - Every step goes through StepRunner(environment, values, usage).run(variant.name, ticket.name, command, project), and every done-check command through the same runner.\n        - It writes VerdictRecord(ticket=id, passed=every exit code is 0, checks=[VerdictCheck(name=command.step, command=the arguments with their placeholders replaced, exit_code, status=the passed or failed member of CheckStatus)]) with verdict_file(...).write(record).\n        - It reads ReviewRecordFile(project / \"docs\" / \"tickets\" / id).read(). None gives 0 rounds and 0 findings.\n        - It returns ContenderMeasures(contender=variant.name, sample=ticket.name, version=variant.name, values, steps). `values` has exactly: done-passed (1.0 when the record passed, else 0.0), tokens (the sum of the input and output tokens of the steps), cost-usd and time-s (sums over the steps, the done check left out), rework-rounds (ReviewRecord.rounds), review-findings (len(blocking) + len(follow_ups)). `steps` holds the MeasuredStep of the frozen steps only.\n    Raises ValueError when a ticket fails check(), an override key is one of PLACEHOLDERS, or a placeholder has no value.\n\nModule `tests/e2e/replay/run/stand_in_engine.py` (test helper):\nclass StandInEngine:\n    NAME: ClassVar[str] = \"hscaffold\"\n    VERSION: ClassVar[str] = \"0.0.0+stand-in\"\n    def write(self, folder: Path, rounds: int, findings: int) -> Path\n        Writes the executable <folder>/hscaffold (shebang sys.executable, chmod 0o755) and returns its path. The script:\n        - `--version` prints VERSION.\n        - `init ...` exits 0.\n        - `ticket run <id>` calls `claude -p stand-in --output-format json` from the PATH once and prints its output. It then writes docs/tickets/<id>/tests-evidences/review-findings.json in the working folder as a valid ReviewRecord (ticket=<id>, a ReviewMode value, rounds=rounds, follow-ups holding `findings` valid ReviewFinding items) and exits 0.\n        - Any other command exits 2.\n\nExisting interfaces used:\n- StepRunner(environment: Dict[str, str], values: Dict[str, str], usage: UsageLog, timeout_s: Optional[int] = None).run(contender, sample, command: PlannedCommand, project: Path) -> MeasuredStep, and .arguments(command) -> List[str] (tests.e2e.benchmark.step.step).\n- UsageLog(path) (tests.e2e.benchmark.agent.usage).\n- ContenderMeasures(contender, sample, version, values: Dict[str, float], steps: List[MeasuredStep]) (tests.e2e.benchmark.measure.measure).\n- VerdictFile(git_dir: Path, ticket: str) with .path, .write(record) and .read() (hscaffold.module.ticket.verdict.verdict).\n- VerdictRecord(ticket, passed, checks) (hscaffold.model.module.ticket.verdict.record.record).\n- VerdictCheck(name, command, exit_code, status, output, reason, failures) (hscaffold.model.module.ticket.verdict.check.check).\n- CheckStatus (hscaffold.model.module.ticket.verdict.enums).\n- ReviewRecordFile(folder).read() -> Optional[ReviewRecord] (hscaffold.module.ticket.review.record.record).\n- FrozenTicket (tests.e2e.replay.reference.ticket).",
    "done_when": "`uv run pytest tests/e2e/replay/run tests/e2e/replay/test_mechanics.py -n 2` passes. TestPaidReplay is skipped without HSCAFFOLD_REPLAY_FULL. `uv run pytest tests/e2e/replay -n 2` passes, the existing test_outcomes.py and test_refusals.py unchanged. `uv run pytest tests/convention -n 2` and `uv run ruff check tests/e2e/replay` pass.",
    "interface": "Module `tests/e2e/replay/run/variant.py`:\nclass EngineVariant(NamedTuple):\n    name: str                  # \"current\", \"changed\" or a trial's name, kebab-case\n    engine: Path               # the hscaffold script the variant runs\n    overrides: Dict[str, str]  # extra placeholder values for the frozen steps\n\nModule `tests/e2e/replay/run/run.py`:\nclass ReplayRun:\n    JUDGE_FOLDER: ClassVar[str] = \"judge\"\n    PLACEHOLDERS: ClassVar[Tuple[str, ...]] = (\"engine\", \"project\", \"ticket\", \"id\", \"run\", \"acceptance\")\n    tickets: List[FrozenTicket]; work: Path (absolute); environment: Dict[str, str]; usage: UsageLog\n    def __init__(self, tickets: Sequence[FrozenTicket], work: Path, environment: Dict[str, str], usage: UsageLog) -> None\n    def folder(self, variant: EngineVariant, ticket: FrozenTicket) -> Path   # work / variant.name / ticket.name\n    def verdict_file(self, variant: EngineVariant, ticket: FrozenTicket) -> VerdictFile   # VerdictFile(folder(variant, ticket) / JUDGE_FOLDER, ticket.ticket_id())\n    def run(self, variant: EngineVariant) -> List[ContenderMeasures]\n        For each ticket, in order:\n        - ticket.check(); ticket.start(folder / \"project\"); ticket.acceptance(folder / \"acceptance\").\n        - The values are {engine: str(variant.engine), project, ticket: str(ticket.folder), id: ticket.ticket_id(), run: str(folder), acceptance}, plus variant.overrides.\n        - Every step goes through StepRunner(environment, values, usage).run(variant.name, ticket.name, command, project), and every done-check command through the same runner.\n        - It writes VerdictRecord(ticket=id, passed=every exit code is 0, checks=[VerdictCheck(name=command.step, command=the arguments with their placeholders replaced, exit_code, status=the passed or failed member of CheckStatus)]) with verdict_file(...).write(record).\n        - It reads ReviewRecordFile(project / \"docs\" / \"tickets\" / id).read(). None gives 0 rounds and 0 findings.\n        - It returns ContenderMeasures(contender=variant.name, sample=ticket.name, version=variant.name, values, steps). `values` has exactly: done-passed (1.0 when the record passed, else 0.0), tokens (the sum of the input and output tokens of the steps), cost-usd and time-s (sums over the steps, the done check left out), rework-rounds (ReviewRecord.rounds), review-findings (len(blocking) + len(follow_ups)). `steps` holds the MeasuredStep of the frozen steps only.\n    Raises ValueError when a ticket fails check(), an override key is one of PLACEHOLDERS, or a placeholder has no value.\n\nModule `tests/e2e/replay/run/stand_in_engine.py` (test helper):\nclass StandInEngine:\n    NAME: ClassVar[str] = \"hscaffold\"\n    VERSION: ClassVar[str] = \"0.0.0+stand-in\"\n    def write(self, folder: Path, rounds: int, findings: int) -> Path\n        Writes the executable <folder>/hscaffold (shebang sys.executable, chmod 0o755) and returns its path. The script:\n        - `--version` prints VERSION.\n        - `init ...` exits 0.\n        - `ticket run <id>` calls `claude -p stand-in --output-format json` from the PATH once and prints its output. It then writes docs/tickets/<id>/tests-evidences/review-findings.json in the working folder as a valid ReviewRecord (ticket=<id>, a ReviewMode value, rounds=rounds, follow-ups holding `findings` valid ReviewFinding items) and exits 0.\n        - Any other command exits 2.\n\nExisting interfaces used:\n- StepRunner(environment: Dict[str, str], values: Dict[str, str], usage: UsageLog, timeout_s: Optional[int] = None).run(contender, sample, command: PlannedCommand, project: Path) -> MeasuredStep, and .arguments(command) -> List[str] (tests.e2e.benchmark.step.step).\n- UsageLog(path) (tests.e2e.benchmark.agent.usage).\n- ContenderMeasures(contender, sample, version, values: Dict[str, float], steps: List[MeasuredStep]) (tests.e2e.benchmark.measure.measure).\n- VerdictFile(git_dir: Path, ticket: str) with .path, .write(record) and .read() (hscaffold.module.ticket.verdict.verdict).\n- VerdictRecord(ticket, passed, checks) (hscaffold.model.module.ticket.verdict.record.record).\n- VerdictCheck(name, command, exit_code, status, output, reason, failures) (hscaffold.model.module.ticket.verdict.check.check).\n- CheckStatus (hscaffold.model.module.ticket.verdict.enums).\n- ReviewRecordFile(folder).read() -> Optional[ReviewRecord] (hscaffold.module.ticket.review.record.record).\n- FrozenTicket (tests.e2e.replay.reference.ticket).",
    "wave": 4
  },
  {
    "id": "K18",
    "title": "READMEs of the head-to-head: the plain session and the kept baseline",
    "agent": "doc-writer",
    "depends_on": [
      "K15",
      "K16"
    ],
    "files": [
      "tests/e2e/benchmark/README.md",
      "docs/head-to-head/README.md"
    ],
    "brief": "Update the two READMEs of the head-to-head for T9.51.\n\ntests/e2e/benchmark/README.md:\n- Say there are four contenders, the plain session among them: one agent, the strong tier, no workflow pack (contender/plain-session.yaml).\n- Add the `session/` folder (PlainSessionComparison, CriterionVerdict) to the folder and Structure tables.\n- Describe the page's \"Against a plain session\" section in How it works and in the Mermaid diagram.\n- Add rows for REQ-T11-07 criterion 4 and REQ-T11-06 criterion 8 to Acceptance criteria, with their tests (contender/test_plain.py, session/test_comparison.py, session/test_stand_in.py, page/test_page.py).\n\ndocs/head-to-head/README.md:\n- Add the plain session to the contenders and to the list of plan files.\n- Add the per-criterion verdict against it.\n- Add a section on the replay suite's baseline: baseline.json is kept with each release, pending until the first paid run, written by tests/e2e/replay/test_paid.py, and the next change is compared with it. Point to tests/e2e/replay/.\n- Update the Structure tree with baseline.json.\n\nSpecifications to link: REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md), REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), D42 (docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).\n\nMake no claim that the harness beats any contender: no result shows one, and the claim check of tests/e2e/benchmark/claim reads these pages. British English, no em dash, no graph drawn (TKT-29).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder tests/e2e/benchmark` and `python3 .claude/scripts/docs/readmes.py check --folder docs/head-to-head` print nothing, and `uv run pytest tests/e2e/benchmark/claim -n 2` passes.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K17",
    "title": "README of the replay suite folder",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K11",
      "K12",
      "K14",
      "K15"
    ],
    "files": [
      "tests/e2e/replay/README.md"
    ],
    "brief": "Write tests/e2e/replay/README.md, a new README in the shape of the `readme` skill (.claude/skills/readme/) and of tests/e2e/benchmark/README.md: header, status note, table of contents, Overview, Business logic, How it works with a Mermaid diagram, a Code graph section reading `> No code graph: drawn when the phase ends (TKT-29).`, Structure, Acceptance criteria, Usage and Related documentation.\n\nIt explains the folder's two parts:\n- The existing end-to-end tests that replay a setup from harness.yaml (conftest.py, test_outcomes.py, test_refusals.py), kept unchanged.\n- The replay suite of T9.51:\n  - catalog/: the `replay` section of app.yaml.\n  - reference/: the three frozen tickets reading, archive and monthly, with TICKET.md, specifications, start tree, approved PLAN.md and done check.\n  - run/: ReplayRun, EngineVariant and the stand-in engine.\n  - comparison/: the spread and the flag.\n  - trial/: the tier, lens and max-agents trials.\n  - baseline/: docs/head-to-head/baseline.json.\n  - result/: the page and the release-notes decision line.\n  - test_mechanics.py: the stand-in mechanics CI runs.\n  - test_paid.py: the maintainer's paid run and its environment variables (HSCAFFOLD_REPLAY_FULL, HSCAFFOLD_REPLAY_CHANGED, HSCAFFOLD_REPLAY_CHANGE, HSCAFFOLD_REPLAY_KIND, HSCAFFOLD_REPLAY_RELEASE, HSCAFFOLD_REPLAY_RUNS).\n\nMap each acceptance criterion of REQ-T11-07 (docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md) to its tests. Link REQ-T11-06 (docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md), REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), D42 (docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).\n\nState the proposed choices plainly as proposals for the maintainer: the three tickets, the start tree, the finding cost ceiling, the baseline format and the decision line. Write in British English with no em dash. Draw no graph and touch no .graphify/ folder (TKT-29).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder tests/e2e/replay` prints nothing.",
    "interface": "",
    "wave": 5
  }
]
```

</details>
