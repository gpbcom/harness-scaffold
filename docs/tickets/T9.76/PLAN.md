# 🎫 T9.76: The test job of the generated pipelines split into shards

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T03-10](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md)
- [📜 D67 Faster tickets with the same gates](../../specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md)
- [📌 REQ-T03-06 The CI pipeline of each host](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)
- [📜 D47 v2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [Git host interface, operations](../../technical/interfaces/git-host.md#operations)
- [Language pack interface, operations](../../technical/interfaces/language-pack.md#operations)
- [Configuration, git](../../technical/configuration.md#git)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.76 adds the key `git.test-shards` to `GitConfig`. It defaults to 1, and leaving it out or setting 1 keeps today's pipelines byte for byte. It also adds a new module class, `ShardJobRender`. Above 1, it splits the `test` step of each pack folder job into N shard jobs. Each shard job repeats the `install` step and runs its own slice of the collected test ids. The other steps still run once in the pack job. Each split pack also gets a check job that compares the shard reports with a collection of the whole suite. It names every test run in no shard or in two. Per-host template parts in `conf/templates/adapter/git/<host>/pipeline/shard/` carry the host differences: matching the "host differs only by templates" pattern, the parts are GitHub/GitLab/Bitbucket job, check and pytest runner parts, a Bitbucket parallel group and a GitHub automerge gate. A pack whose test runner has no shard part on the host keeps one job. The engine reports this through `PipelineRender.shard_lacks` and a WARNING log. The packs, `CiStep`, `PackSet` and `app.yaml` stay untouched. The wiring in `render.py`, and the READMEs TKT-29 requires, overlap files the open ticket T9.71 holds (see the assumptions). The graph has 13 tasks. Wave 1 is five test-writers: the model, `ShardJobRender`, the rendered pipelines with fixtures of today's output, the gate and the lack, and the two inline programs. Wave 2 is the model and the three hosts' templates. Wave 3 is `ShardJobRender` and the configuration docs. Wave 4 is the render and automerge wiring. Wave 5 is the conf and setup READMEs.

## 🧐 Assumptions

- REQ-T03-10 is "proposed, waiting for the owner's confirmation": the key `git.test-shards`, its default 1 and one job as the default are taken as proposed, and are not settled facts.
- The specifications give no upper bound and no validation rule for `git.test-shards`: the most conservative option is an integer of at least 1, with no upper bound added.
- The specifications do not say how a language pack splits its suite or says that it cannot: the most conservative option is that a pack that does not declare a way to split keeps one test job.
- The specifications do not say where the engine reports a pack that cannot split: the most conservative option is a degradation reported as the adapters report their own.
- The specifications do not say how the automerge gate of each host waits for the shards and the check: the plan takes each host's own mechanism, and a pipeline that cannot prove every shard passed does not merge.
- The relayed user request ('Start planning the 2 next batches') was addressed to the coordinator, not to this planner. I planned only T9.76 and changed nothing for it (TKT-19).
- T9.76 cannot avoid files that the open ticket T9.71 holds. Without render.py (src/hscaffold/module/setup/generation/pipeline/render.py), criteria 1 to 5 cannot be delivered. TKT-29 and check_plan.py then require the READMEs of the changed folders, which T9.71 also holds: src/hscaffold/module/setup/README.md, src/hscaffold/conf/README.md and src/hscaffold/model/core/config/README.md. K11, K12 and K13 own those four files, so T9.76 waits for T9.71 under the start rule (TKT-16) and cannot be in the next batch alongside T9.71.
- To keep the overlap with T9.71 to those four files, the packs are left untouched: src/hscaffold/extension/pack/pack.py, python.py, typescript.py and generic.py, the CiStep model, PackSet and conf/app.yaml. A pack 'can split its suite' on a host when the runner its test step runs has the shard runner parts in that host's templates. This follows the engine's existing 'a host differs only by its templates' pattern.
- The test step is the CiStep named 'test' (LanguageCommand.TEST). Each shard job also repeats the pack's 'install' step so that its tests can run. Lint, typecheck, format and any other step run once, in the pack's own job.
- Only a pytest runner is shipped (the runner parts pytest-collect.txt and pytest-run.txt), because pytest takes test ids on its command line. The TypeScript pack's and the generic pack's test steps stay one job, and the engine reports it. Other runners can be added later as template parts alone.
- Shards split the sorted, unique test ids in turn: position p goes to shard p mod N + 1. Each shard reports the ids it was given to run. A shard that fails, is cancelled or does not run fails the gate, or leaves a report missing, which the check names.
- Each host's gate uses that host's own mechanism, as the ticket's assumption says. GitHub gets an extra condition in the automerge job's if, requiring each check job's result to be 'success', and its check job runs unless the run is cancelled. GitLab's needs and Bitbucket's sequential steps already keep the automerge job from running after a failed or missing shard or check. The new GitHub placeholder is empty with one shard, so today's file is unchanged.
- The engine 'says so' the same way it reports the missing rebase job (rebase_lack). PipelineRender.shard_lacks returns one Degradation per pack, and the render logs a WARNING. Showing it in the init summary or doctor would need more files T9.71 holds, so that is left to a follow-up.
- git.test-shards is a whole number of at least 1. A bool is refused, there is no upper bound, and the key is left out of a written harness.yaml while it is 1.
- The byte-for-byte guarantee of criterion 1 is checked against fixtures of today's render. K03 writes them in wave 1, before any code changes.
- The check program and the shard program are inline standard-library Python in each host's parts, with the same text on every host. They do not rely on the engine being installed in the generated project's CI, which the specifications do not say.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05) | 5 of 5 |
| 2 | [K06](#k06), [K08](#k08), [K09](#k09), [K10](#k10) | 4 of 4 |
| 3 | [K07](#k07), [K12](#k12) | 2 of 2 |
| 4 | [K11](#k11) | 1 of 1 |
| 5 | [K13](#k13) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the git.test-shards key of GitConfig | 🧪 test-writer | none | [K06](#k06) |
| 1 | [K02](#k02) Tests of ShardJobRender | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K03](#k03) Tests: pipelines unchanged without shards, split with shards, valid on each host | 🧪 test-writer | none | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11) |
| 1 | [K04](#k04) Tests: the automerge gate waits for every shard, and a pack that cannot split is reported | 🧪 test-writer | none | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11) |
| 1 | [K05](#k05) Tests of the shard and check programs on a sample suite | 🧪 test-writer | none | [K08](#k08), [K09](#k09), [K10](#k10) |
| 2 | [K06](#k06) The git.test-shards key of GitConfig | 🐍 implementer | [K01](#k01) | [K07](#k07), [K12](#k12) |
| 2 | [K08](#k08) GitHub shard parts and automerge gate | 🐍 implementer | [K03](#k03), [K04](#k04), [K05](#k05) | [K11](#k11) |
| 2 | [K09](#k09) GitLab shard parts | 🐍 implementer | [K03](#k03), [K04](#k04), [K05](#k05) | [K11](#k11) |
| 2 | [K10](#k10) Bitbucket shard parts and parallel group | 🐍 implementer | [K03](#k03), [K04](#k04), [K05](#k05) | [K11](#k11) |
| 3 | [K07](#k07) ShardJobRender, the shard jobs, check and gate of a pipeline | 🐍 implementer | [K02](#k02), [K06](#k06) | [K11](#k11) |
| 3 | [K12](#k12) Document git.test-shards in the configuration page and the config models README | 📝 doc-writer | [K06](#k06) | none |
| 4 | [K11](#k11) Wire the shards into PipelineRender and the automerge gate | 🐍 implementer | [K03](#k03), [K04](#k04), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10) | [K13](#k13) |
| 5 | [K13](#k13) Document the shard parts and ShardJobRender in the conf and setup READMEs | 📝 doc-writer | [K11](#k11) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the git.test-shards key of GitConfig"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of ShardJobRender"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: pipelines unchanged without shards, split with shards, valid on each host"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: the automerge gate waits for every shard, and a pack that cannot split is reported"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the shard and check programs on a sample suite"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K06["K06 · 🐍 implementer<br/>The git.test-shards key of GitConfig"]:::implementer
    K08["K08 · 🐍 implementer<br/>GitHub shard parts and automerge gate"]:::implementer
    K09["K09 · 🐍 implementer<br/>GitLab shard parts"]:::implementer
    K10["K10 · 🐍 implementer<br/>Bitbucket shard parts and parallel group"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K07["K07 · 🐍 implementer<br/>ShardJobRender, the shard jobs, check and gate of a pipeline"]:::implementer
    K12["K12 · 📝 doc-writer<br/>Document git.test-shards in the configuration page and the config models README"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Wire the shards into PipelineRender and the automerge gate"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K13["K13 · 📝 doc-writer<br/>Document the shard parts and ShardJobRender in the conf and setup READMEs"]:::doc_writer
  end
  K01 --> K06
  K03 --> K08
  K04 --> K08
  K05 --> K08
  K03 --> K09
  K04 --> K09
  K05 --> K09
  K03 --> K10
  K04 --> K10
  K05 --> K10
  K02 --> K07
  K06 --> K07
  K06 --> K12
  K03 --> K11
  K04 --> K11
  K07 --> K11
  K08 --> K11
  K09 --> K11
  K10 --> K11
  K11 --> K13
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the git.test-shards key of GitConfig

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K06](#k06) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/git/test_config.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/model/core/config/git/test_config.py` loads the file, with no error but the import of the pinned `SEGitConfigInvalidTestShards`, and the new cases fail only because `test_shards` does not exist yet.

**Brief:**

Write the tests of the new `test_shards` field of `GitConfig` (key `git.test-shards`), in the existing `TestGitConfig` class of `tests/model/core/config/git/test_config.py`. Read the file first and extend its six model tests (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`) rather than adding a second class.

Cover these cases:
- The default is 1.
- `None` becomes 1.
- 1 and 5 are accepted.
- 0, -1, `True`, `False`, 2.5, "3" and "" each raise `SEGitConfigInvalidTestShards`, imported from `hscaffold.model.core.config.git.exception`. Use `pytest.raises` with that exact class, and use `pytest.mark.parametrize` for the bad values.
- A dump with `by_alias=True` holds no `test-shards` key while the value is 1, and holds `test-shards: 3` when it is 3.
- A `git` section loaded without the key is dumped back unchanged.
- There is no upper bound: 1000 is accepted.

Specifications:
- REQ-T03-10, criterion 1 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md).
- D47, a project without the key keeps today's behaviour (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- The configuration page's git section (docs/technical/configuration.md).

Tests import only the names of the pinned interface. An import of `SEGitConfigInvalidTestShards`, which is not written yet, is the only collection error expected (TKT-4). Tests run on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md).

Interface (the tests and the code meet on it): Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.

A. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:
- TEST_SHARDS_MIN: ClassVar[int] = 1
- test_shards: int = Field(default=1, description="The number of parallel jobs the test step of each language pack runs in."). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.
- @field_validator("test_shards", mode="before") def validate_test_shards(cls, value: JsonValue) -> int
  - None gives 1.
  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.
  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards("Invalid git.test-shards: {value!r}.", "Give a whole number of at least 1.").
  - There is no upper bound.
- The existing serialize_without_absent_pipeline also pops "test-shards" and "test_shards" while test_shards == 1, so a harness.yaml without the key is written back unchanged.
- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.

B. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.

ClassVars:
- SHARD_FOLDER: ClassVar[str] = "shard"
- JOB_PART: ClassVar[str] = "job.yml"
- CHECK_PART: ClassVar[str] = "check.yml"
- GROUP_PART: ClassVar[str] = "group.yml"
- GATE_PART: ClassVar[str] = "gate.txt"
- RUNNER_FOLDER: ClassVar[str] = "runner"
- COLLECT_SUFFIX: ClassVar[str] = "-collect.txt"
- RUN_SUFFIX: ClassVar[str] = "-run.txt"
- SPLIT_STEP: ClassVar[str] = "test", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums
- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = ("install",)
- REPORT_PREFIX: ClassVar[str] = "test-shard"
- LACK_OPERATION: ClassVar[str] = "test-shards"

Methods:
- def __init__(self, logger: Optional[Logger] = None) -> None
- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.
- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.
- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.
- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.
- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.
- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]
  - Gives the first argument of the test step, in order, for which both &lt;parts>/shard/runner/&lt;argument>-collect.txt and &lt;parts>/shard/runner/&lt;argument>-run.txt exist.
  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.
  - Gives None when there is no test step or no such argument.
- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f"{job_id}-shard-{i}" for i from 1 to count(config)].
- def check_id(self, job_id: str) -> str: gives f"{job_id}-shards".
- def report(self, job_id: str) -> str: gives f"test-shard-{job_id}" (REPORT_PREFIX, then the job id).
- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]
  - Fills &lt;parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.
  - When &lt;parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.
- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills &lt;parts>/shard/check.yml and gives it with no trailing line feed.
- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str
  - Gives "" when enabled(config) is False, when checks is empty, or when &lt;parts>/shard/gate.txt does not exist.
  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.
- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation
  - operation is LACK_OPERATION; reason is f"The language pack {pack} cannot split its tests on {host}."; instead is "Its test step runs in one job."; off is False.
  - Logs a WARNING.

Arguments of jobs and check:
- name: the pack's display name, unquoted.
- image: the image text the pipeline render chose, unquoted, empty when the host has none.
- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.
- folder: the POSIX folder the test step runs in, "." at the root.
- step: the test step.
- runner: the value runner gave.

Placeholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.
- &lt;parts>/shard/job.yml:
  - id: bare, f"{job_id}-shard-{i}"
  - name: quoted, f"{name} (shard {i} of {count})"
  - image: quoted
  - steps: raw, the lines joined by line feeds
  - index: bare decimal i
  - shards: bare decimal count
  - collect: quoted, the runner's collect part filled
  - run: quoted, the runner's run part filled
  - folder: quoted
  - report: quoted, report(job_id)
- &lt;parts>/shard/check.yml:
  - id: bare, check_id(job_id)
  - name: quoted, f"{name} shards"
  - image: quoted
  - steps: raw
  - needs: json.dumps(job_ids(config, job_id))
  - shards: bare decimal
  - collect: quoted
  - folder: quoted
  - report: quoted
- &lt;parts>/shard/group.yml: jobs, raw.
- &lt;parts>/shard/gate.txt: check, a bare job id.
- &lt;parts>/shard/runner/&lt;runner>-collect.txt and &lt;runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.

C. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:
- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]
- It behaves as today, and the placeholder values of its parts gain "shard-gate": ShardJobRender().gate(config, parts, checks or []).

D. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.
- render:
  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.
  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).
  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.
  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.
  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.
  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.
- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]
  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.
  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).

E. Templates, per host in src/hscaffold/conf/templates/adapter/git/&lt;host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):
- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.
- Only Bitbucket has shard/group.yml, its parallel block.
- Only GitHub has shard/gate.txt: a one-line condition, starting with " && ", that needs.{{ check }}.result is 'success'.
- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.
- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.
- pytest-run.txt is the command the selected ids are appended to: {{ command }}.
- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.
- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.
- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.

F. The two inline programs, with the same text on every host.

Each is a Python 3 program:
- It sits between a line ending with python3 - &lt;&lt;'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).
- It holds no {{ }} placeholder and uses the standard library only.
- It reads only environment variables, which its part sets from the placeholders.

Shard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.
- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.
- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.
- It writes them, one per line, to &lt;report>-&lt;index>.txt in the directory it started in.
- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.
- A shard with no id writes an empty report, runs nothing and exits 0.

Check program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.
- It collects the whole suite as the shard program does.
- It reads &lt;report>-&lt;i>.txt, for i from 1 to count, in its working directory.
- It prints one line per problem, sorted:
  - "Missed: &lt;id>": collected, and in no report.
  - "Twice: &lt;id>": in two reports or more.
  - "Unknown: &lt;id>": in a report, and not collected.
  - "No report: &lt;file name>".
- It exits 1 when there is a problem.
- Otherwise it prints "Every one of the &lt;n> tests ran in exactly one shard." and exits 0.

### <a id="k02"></a>K02: Tests of ShardJobRender

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/module/setup/generation/pipeline/shard/test_shard.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/setup/generation/pipeline/shard/test_shard.py` loads the file, with no error but the import of the pinned `hscaffold.module.setup.generation.pipeline.shard.shard`.

**Brief:**

Write `tests/module/setup/generation/pipeline/shard/test_shard.py`, with one `TestShardJobRender` class for the new `ShardJobRender` of the pinned interface (part B). Name the tests as sentences.

Build each `parts` folder in `tmp_path`, holding the small parts each test needs under `shard/` and `shard/runner/`, with the placeholders the interface names. Build `CiStep` instances directly (`hscaffold.model.extension.pack.ci.step.step.CiStep`). Build `HarnessConfig` as `config_of` does in `tests/extension/adapter/git/pipeline/test_syntax.py`, with `git.test-shards` set.

Cover these behaviours:
- `count` and `enabled` read 1, no key and 3.
- `test_step` gives the step named `test`, or None.
- `once` drops only the test step.
- `repeated` keeps only `install`, in order.
- `runner` gives `pytest` for `["uv", "run", "pytest"]` when both runner parts exist. It gives None when one part is missing, when there is no test step, or when the command runs no known runner (`["make", "test"]`). An argument holding `/` or upper case is skipped.
- `job_ids`, `check_id` and `report` give the pinned strings.
- `jobs` fills `shard/job.yml` once per shard, with each placeholder value quoted as pinned. Check the name `Python (shard 2 of 3)`, the bare index and shards, collect and run filled from the runner parts with `shlex.join(step.arguments)`, and no trailing line feed.
- With a `shard/group.yml`, `jobs` gives one text, the group filled with the shard jobs.
- `check` fills `shard/check.yml`, with `needs` as the JSON list of the shard ids.
- `gate` gives "" with 1 shard, with no checks or with no `gate.txt`. Otherwise it gives the part filled once per check, joined with no separator.
- `lack` gives a `Degradation` with operation `test-shards` that names the pack and the host, and logs a WARNING (`caplog`).

Specifications:
- REQ-T03-10, criteria 2 and 5 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md).
- REQ-T05-07, a lack is reported and never silent (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).
- REQ-T03-06, the templates live beside the adapter (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md).

The class under test is named `ShardJobRender` on purpose, so pytest never collects it. Tests run on Windows, macOS and Linux: build paths with `pathlib`. The only collection error expected is the import of the pinned module, which is not written yet (TKT-4).

Interface (the tests and the code meet on it): Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.

A. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:
- TEST_SHARDS_MIN: ClassVar[int] = 1
- test_shards: int = Field(default=1, description="The number of parallel jobs the test step of each language pack runs in."). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.
- @field_validator("test_shards", mode="before") def validate_test_shards(cls, value: JsonValue) -> int
  - None gives 1.
  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.
  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards("Invalid git.test-shards: {value!r}.", "Give a whole number of at least 1.").
  - There is no upper bound.
- The existing serialize_without_absent_pipeline also pops "test-shards" and "test_shards" while test_shards == 1, so a harness.yaml without the key is written back unchanged.
- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.

B. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.

ClassVars:
- SHARD_FOLDER: ClassVar[str] = "shard"
- JOB_PART: ClassVar[str] = "job.yml"
- CHECK_PART: ClassVar[str] = "check.yml"
- GROUP_PART: ClassVar[str] = "group.yml"
- GATE_PART: ClassVar[str] = "gate.txt"
- RUNNER_FOLDER: ClassVar[str] = "runner"
- COLLECT_SUFFIX: ClassVar[str] = "-collect.txt"
- RUN_SUFFIX: ClassVar[str] = "-run.txt"
- SPLIT_STEP: ClassVar[str] = "test", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums
- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = ("install",)
- REPORT_PREFIX: ClassVar[str] = "test-shard"
- LACK_OPERATION: ClassVar[str] = "test-shards"

Methods:
- def __init__(self, logger: Optional[Logger] = None) -> None
- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.
- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.
- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.
- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.
- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.
- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]
  - Gives the first argument of the test step, in order, for which both &lt;parts>/shard/runner/&lt;argument>-collect.txt and &lt;parts>/shard/runner/&lt;argument>-run.txt exist.
  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.
  - Gives None when there is no test step or no such argument.
- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f"{job_id}-shard-{i}" for i from 1 to count(config)].
- def check_id(self, job_id: str) -> str: gives f"{job_id}-shards".
- def report(self, job_id: str) -> str: gives f"test-shard-{job_id}" (REPORT_PREFIX, then the job id).
- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]
  - Fills &lt;parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.
  - When &lt;parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.
- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills &lt;parts>/shard/check.yml and gives it with no trailing line feed.
- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str
  - Gives "" when enabled(config) is False, when checks is empty, or when &lt;parts>/shard/gate.txt does not exist.
  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.
- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation
  - operation is LACK_OPERATION; reason is f"The language pack {pack} cannot split its tests on {host}."; instead is "Its test step runs in one job."; off is False.
  - Logs a WARNING.

Arguments of jobs and check:
- name: the pack's display name, unquoted.
- image: the image text the pipeline render chose, unquoted, empty when the host has none.
- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.
- folder: the POSIX folder the test step runs in, "." at the root.
- step: the test step.
- runner: the value runner gave.

Placeholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.
- &lt;parts>/shard/job.yml:
  - id: bare, f"{job_id}-shard-{i}"
  - name: quoted, f"{name} (shard {i} of {count})"
  - image: quoted
  - steps: raw, the lines joined by line feeds
  - index: bare decimal i
  - shards: bare decimal count
  - collect: quoted, the runner's collect part filled
  - run: quoted, the runner's run part filled
  - folder: quoted
  - report: quoted, report(job_id)
- &lt;parts>/shard/check.yml:
  - id: bare, check_id(job_id)
  - name: quoted, f"{name} shards"
  - image: quoted
  - steps: raw
  - needs: json.dumps(job_ids(config, job_id))
  - shards: bare decimal
  - collect: quoted
  - folder: quoted
  - report: quoted
- &lt;parts>/shard/group.yml: jobs, raw.
- &lt;parts>/shard/gate.txt: check, a bare job id.
- &lt;parts>/shard/runner/&lt;runner>-collect.txt and &lt;runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.

C. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:
- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]
- It behaves as today, and the placeholder values of its parts gain "shard-gate": ShardJobRender().gate(config, parts, checks or []).

D. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.
- render:
  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.
  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).
  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.
  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.
  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.
  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.
- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]
  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.
  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).

E. Templates, per host in src/hscaffold/conf/templates/adapter/git/&lt;host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):
- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.
- Only Bitbucket has shard/group.yml, its parallel block.
- Only GitHub has shard/gate.txt: a one-line condition, starting with " && ", that needs.{{ check }}.result is 'success'.
- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.
- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.
- pytest-run.txt is the command the selected ids are appended to: {{ command }}.
- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.
- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.
- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.

F. The two inline programs, with the same text on every host.

Each is a Python 3 program:
- It sits between a line ending with python3 - &lt;&lt;'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).
- It holds no {{ }} placeholder and uses the standard library only.
- It reads only environment variables, which its part sets from the placeholders.

Shard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.
- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.
- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.
- It writes them, one per line, to &lt;report>-&lt;index>.txt in the directory it started in.
- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.
- A shard with no id writes an empty report, runs nothing and exits 0.

Check program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.
- It collects the whole suite as the shard program does.
- It reads &lt;report>-&lt;i>.txt, for i from 1 to count, in its working directory.
- It prints one line per problem, sorted:
  - "Missed: &lt;id>": collected, and in no report.
  - "Twice: &lt;id>": in two reports or more.
  - "Unknown: &lt;id>": in a report, and not collected.
  - "No report: &lt;file name>".
- It exits 1 when there is a problem.
- Otherwise it prints "Every one of the &lt;n> tests ran in exactly one shard." and exits 0.

### <a id="k03"></a>K03: Tests: pipelines unchanged without shards, split with shards, valid on each host

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/pipeline/shard/test_unchanged.py`
- `tests/extension/adapter/git/pipeline/shard/test_jobs.py`
- `tests/extension/adapter/git/pipeline/shard/test_syntax.py`
- `tests/extension/adapter/git/pipeline/shard/fixture/github-python.txt`
- `tests/extension/adapter/git/pipeline/shard/fixture/github-typescript.txt`
- `tests/extension/adapter/git/pipeline/shard/fixture/github-both.txt`
- `tests/extension/adapter/git/pipeline/shard/fixture/gitlab-python.txt`
- `tests/extension/adapter/git/pipeline/shard/fixture/gitlab-typescript.txt`
- `tests/extension/adapter/git/pipeline/shard/fixture/gitlab-both.txt`
- `tests/extension/adapter/git/pipeline/shard/fixture/bitbucket-python.txt`
- `tests/extension/adapter/git/pipeline/shard/fixture/bitbucket-typescript.txt`
- `tests/extension/adapter/git/pipeline/shard/fixture/bitbucket-both.txt`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/extension/adapter/git/pipeline/shard/test_unchanged.py tests/extension/adapter/git/pipeline/shard/test_jobs.py tests/extension/adapter/git/pipeline/shard/test_syntax.py` loads the three files. `uv run pytest tests/extension/adapter/git/pipeline/shard/test_unchanged.py -n 2 -k "not shards"` passes today for the renders with no key.

**Brief:**

Write the pipeline tests of REQ-T03-10, criteria 1, 2 and 6 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md), in the new folder `tests/extension/adapter/git/pipeline/shard/`. Follow the style of `tests/extension/adapter/git/pipeline/test_syntax.py`: its `config_of`, the `HostSchema` of `tests/extension/adapter/git/pipeline/host_schema.py`, and `PipelineRender().render`. Each file holds one class, and each file defines its own `config_of` with an optional `shards` argument that sets `git.test-shards`.

1. **Fixtures first.** Before writing any test, capture today's render as fixtures. This worktree still holds today's code, and that is what they must hold. Run a throwaway snippet, never committed, that writes `PipelineRender().render(config_of(host, languages))[0].text` for hosts github, gitlab and bitbucket and languages `["python"]`, `["typescript"]` and `["python", "typescript"]`. Write the results to `fixture/<host>-python.txt`, `fixture/<host>-typescript.txt` and `fixture/<host>-both.txt`, UTF-8 with LF line endings.
2. **`test_unchanged.py`, `TestUnchangedPipeline`, criterion 1.** For every host and language set, the render with no `test-shards` key, and the render with `test-shards: 1`, each equal the fixture byte for byte. On the fixture side only, replace CRLF by LF, so a Windows checkout passes. Also check that plain Git renders nothing with 3 shards.
3. **`test_jobs.py`, `TestShardedJobs`, criterion 2.** With `test-shards: 3` and Python, on each host, load the YAML and check:
   - There are three shard jobs with the pinned ids `python-shard-1` to `python-shard-3`, and one check job `python-shards`. On Bitbucket, they are the steps of one `parallel` block, then a step.
   - Each shard job sets `HSCAFFOLD_SHARD_INDEX` to its own index and `HSCAFFOLD_SHARD_COUNT` to 3.
   - The pack's own job still holds its lint and typecheck steps once, and no longer holds the test step.
   - The test command appears only inside the shard and check jobs.
   - With Python and TypeScript, only the Python job is split.
   - The number of shards follows the key: test 2 and 4.
4. **`test_syntax.py`, `TestShardedSyntax`, criterion 6.** The sharded pipeline of each host, with 2 and 4 shards and each language set, has no `HostSchema` problem. `PipelineRender().paths(config)` gives the same paths as without shards, so the file stays the one managed file, with its drift check and overrides (REQ-T03-06). Each rendered `RawFile` keeps the adapter's template and kind.

More specifications:
- D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- The git-host interface (docs/technical/interfaces/git-host.md).
- The language-pack interface (docs/technical/interfaces/language-pack.md).

The folder holds at most five Python files; this task writes three of them. Tests run on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md). Use only the pinned interface. Any failure today, other than the missing key, is yours to fix.

Interface (the tests and the code meet on it): Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.

A. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:
- TEST_SHARDS_MIN: ClassVar[int] = 1
- test_shards: int = Field(default=1, description="The number of parallel jobs the test step of each language pack runs in."). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.
- @field_validator("test_shards", mode="before") def validate_test_shards(cls, value: JsonValue) -> int
  - None gives 1.
  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.
  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards("Invalid git.test-shards: {value!r}.", "Give a whole number of at least 1.").
  - There is no upper bound.
- The existing serialize_without_absent_pipeline also pops "test-shards" and "test_shards" while test_shards == 1, so a harness.yaml without the key is written back unchanged.
- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.

B. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.

ClassVars:
- SHARD_FOLDER: ClassVar[str] = "shard"
- JOB_PART: ClassVar[str] = "job.yml"
- CHECK_PART: ClassVar[str] = "check.yml"
- GROUP_PART: ClassVar[str] = "group.yml"
- GATE_PART: ClassVar[str] = "gate.txt"
- RUNNER_FOLDER: ClassVar[str] = "runner"
- COLLECT_SUFFIX: ClassVar[str] = "-collect.txt"
- RUN_SUFFIX: ClassVar[str] = "-run.txt"
- SPLIT_STEP: ClassVar[str] = "test", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums
- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = ("install",)
- REPORT_PREFIX: ClassVar[str] = "test-shard"
- LACK_OPERATION: ClassVar[str] = "test-shards"

Methods:
- def __init__(self, logger: Optional[Logger] = None) -> None
- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.
- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.
- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.
- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.
- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.
- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]
  - Gives the first argument of the test step, in order, for which both &lt;parts>/shard/runner/&lt;argument>-collect.txt and &lt;parts>/shard/runner/&lt;argument>-run.txt exist.
  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.
  - Gives None when there is no test step or no such argument.
- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f"{job_id}-shard-{i}" for i from 1 to count(config)].
- def check_id(self, job_id: str) -> str: gives f"{job_id}-shards".
- def report(self, job_id: str) -> str: gives f"test-shard-{job_id}" (REPORT_PREFIX, then the job id).
- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]
  - Fills &lt;parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.
  - When &lt;parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.
- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills &lt;parts>/shard/check.yml and gives it with no trailing line feed.
- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str
  - Gives "" when enabled(config) is False, when checks is empty, or when &lt;parts>/shard/gate.txt does not exist.
  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.
- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation
  - operation is LACK_OPERATION; reason is f"The language pack {pack} cannot split its tests on {host}."; instead is "Its test step runs in one job."; off is False.
  - Logs a WARNING.

Arguments of jobs and check:
- name: the pack's display name, unquoted.
- image: the image text the pipeline render chose, unquoted, empty when the host has none.
- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.
- folder: the POSIX folder the test step runs in, "." at the root.
- step: the test step.
- runner: the value runner gave.

Placeholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.
- &lt;parts>/shard/job.yml:
  - id: bare, f"{job_id}-shard-{i}"
  - name: quoted, f"{name} (shard {i} of {count})"
  - image: quoted
  - steps: raw, the lines joined by line feeds
  - index: bare decimal i
  - shards: bare decimal count
  - collect: quoted, the runner's collect part filled
  - run: quoted, the runner's run part filled
  - folder: quoted
  - report: quoted, report(job_id)
- &lt;parts>/shard/check.yml:
  - id: bare, check_id(job_id)
  - name: quoted, f"{name} shards"
  - image: quoted
  - steps: raw
  - needs: json.dumps(job_ids(config, job_id))
  - shards: bare decimal
  - collect: quoted
  - folder: quoted
  - report: quoted
- &lt;parts>/shard/group.yml: jobs, raw.
- &lt;parts>/shard/gate.txt: check, a bare job id.
- &lt;parts>/shard/runner/&lt;runner>-collect.txt and &lt;runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.

C. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:
- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]
- It behaves as today, and the placeholder values of its parts gain "shard-gate": ShardJobRender().gate(config, parts, checks or []).

D. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.
- render:
  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.
  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).
  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.
  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.
  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.
  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.
- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]
  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.
  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).

E. Templates, per host in src/hscaffold/conf/templates/adapter/git/&lt;host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):
- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.
- Only Bitbucket has shard/group.yml, its parallel block.
- Only GitHub has shard/gate.txt: a one-line condition, starting with " && ", that needs.{{ check }}.result is 'success'.
- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.
- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.
- pytest-run.txt is the command the selected ids are appended to: {{ command }}.
- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.
- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.
- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.

F. The two inline programs, with the same text on every host.

Each is a Python 3 program:
- It sits between a line ending with python3 - &lt;&lt;'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).
- It holds no {{ }} placeholder and uses the standard library only.
- It reads only environment variables, which its part sets from the placeholders.

Shard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.
- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.
- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.
- It writes them, one per line, to &lt;report>-&lt;index>.txt in the directory it started in.
- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.
- A shard with no id writes an empty report, runs nothing and exits 0.

Check program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.
- It collects the whole suite as the shard program does.
- It reads &lt;report>-&lt;i>.txt, for i from 1 to count, in its working directory.
- It prints one line per problem, sorted:
  - "Missed: &lt;id>": collected, and in no report.
  - "Twice: &lt;id>": in two reports or more.
  - "Unknown: &lt;id>": in a report, and not collected.
  - "No report: &lt;file name>".
- It exits 1 when there is a problem.
- Otherwise it prints "Every one of the &lt;n> tests ran in exactly one shard." and exits 0.

### <a id="k04"></a>K04: Tests: the automerge gate waits for every shard, and a pack that cannot split is reported

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/pipeline/shard/test_gate.py`
- `tests/extension/adapter/git/pipeline/shard/test_lack.py`
- `tests/module/setup/generation/pipeline/automerge/test_automerge.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/extension/adapter/git/pipeline/shard/test_gate.py tests/extension/adapter/git/pipeline/shard/test_lack.py tests/module/setup/generation/pipeline/automerge/test_automerge.py` loads the three files, with no error but imports of pinned names not written yet. The existing automerge tests still pass.

**Brief:**

Write the tests of REQ-T03-10, criteria 4 and 5 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md), and extend the automerge tests.

1. **`tests/extension/adapter/git/pipeline/shard/test_gate.py`, `TestShardGate`, criterion 4.** With `test-shards: 3` and Python, load each host's rendered pipeline and check:
   - On GitHub:
     - The `automerge` job's `needs` holds every shard id and `python-shards`.
     - Its `if` holds `needs.python-shards.result == 'success'`.
     - The check job has an `if` that holds `!cancelled()`, so a failed or skipped shard makes the check fail rather than be skipped.
   - On GitLab, the automerge job's `needs` holds every shard id and the check id.
   - On Bitbucket, the automerge step comes after the `parallel` block of the shards and after the check step.
   - With no key, GitHub's `if` condition equals today's exactly.
2. **`tests/extension/adapter/git/pipeline/shard/test_lack.py`, `TestShardLack`, criterion 5.**
   - With `test-shards: 3` and TypeScript, its test step runs no runner that has a shard part. On each host:
     - The TypeScript job is rendered as it is with no key, as one job that still holds its test step.
     - `PipelineRender().shard_lacks(config)` gives one `Degradation` with operation `test-shards`, naming the pack and the host.
     - A WARNING is logged (`caplog`).
   - With Python and TypeScript, only TypeScript is lacking.
   - With 1 shard, and on plain Git, `shard_lacks` gives an empty list.
   - To reach a pack whose test command is a custom one, `StepPack` of `tests/module/setup/generation/pipeline/step_pack.py` gives a stand-in pack with the steps you choose. See how `tests/module/setup/generation/pipeline/test_render.py` feeds one to `PipelineRender`.
3. **`tests/module/setup/generation/pipeline/automerge/test_automerge.py`.** This file is an importer of `AutomergeJobRender.jobs`, whose signature gains `checks`. Keep its existing tests passing, and add these to its one class:
   - `jobs(config, parts, needs)` fills a `{{ shard-gate }}` placeholder with "".
   - With `test-shards: 3`, `checks=["python-shards"]` and a `shard/gate.txt` in the `tmp_path` parts, the gate is filled once per check.

More specifications:
- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).
- D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).

Each file holds one class. Tests run on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md). Use only the pinned interface.

Interface (the tests and the code meet on it): Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.

A. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:
- TEST_SHARDS_MIN: ClassVar[int] = 1
- test_shards: int = Field(default=1, description="The number of parallel jobs the test step of each language pack runs in."). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.
- @field_validator("test_shards", mode="before") def validate_test_shards(cls, value: JsonValue) -> int
  - None gives 1.
  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.
  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards("Invalid git.test-shards: {value!r}.", "Give a whole number of at least 1.").
  - There is no upper bound.
- The existing serialize_without_absent_pipeline also pops "test-shards" and "test_shards" while test_shards == 1, so a harness.yaml without the key is written back unchanged.
- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.

B. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.

ClassVars:
- SHARD_FOLDER: ClassVar[str] = "shard"
- JOB_PART: ClassVar[str] = "job.yml"
- CHECK_PART: ClassVar[str] = "check.yml"
- GROUP_PART: ClassVar[str] = "group.yml"
- GATE_PART: ClassVar[str] = "gate.txt"
- RUNNER_FOLDER: ClassVar[str] = "runner"
- COLLECT_SUFFIX: ClassVar[str] = "-collect.txt"
- RUN_SUFFIX: ClassVar[str] = "-run.txt"
- SPLIT_STEP: ClassVar[str] = "test", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums
- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = ("install",)
- REPORT_PREFIX: ClassVar[str] = "test-shard"
- LACK_OPERATION: ClassVar[str] = "test-shards"

Methods:
- def __init__(self, logger: Optional[Logger] = None) -> None
- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.
- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.
- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.
- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.
- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.
- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]
  - Gives the first argument of the test step, in order, for which both &lt;parts>/shard/runner/&lt;argument>-collect.txt and &lt;parts>/shard/runner/&lt;argument>-run.txt exist.
  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.
  - Gives None when there is no test step or no such argument.
- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f"{job_id}-shard-{i}" for i from 1 to count(config)].
- def check_id(self, job_id: str) -> str: gives f"{job_id}-shards".
- def report(self, job_id: str) -> str: gives f"test-shard-{job_id}" (REPORT_PREFIX, then the job id).
- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]
  - Fills &lt;parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.
  - When &lt;parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.
- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills &lt;parts>/shard/check.yml and gives it with no trailing line feed.
- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str
  - Gives "" when enabled(config) is False, when checks is empty, or when &lt;parts>/shard/gate.txt does not exist.
  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.
- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation
  - operation is LACK_OPERATION; reason is f"The language pack {pack} cannot split its tests on {host}."; instead is "Its test step runs in one job."; off is False.
  - Logs a WARNING.

Arguments of jobs and check:
- name: the pack's display name, unquoted.
- image: the image text the pipeline render chose, unquoted, empty when the host has none.
- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.
- folder: the POSIX folder the test step runs in, "." at the root.
- step: the test step.
- runner: the value runner gave.

Placeholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.
- &lt;parts>/shard/job.yml:
  - id: bare, f"{job_id}-shard-{i}"
  - name: quoted, f"{name} (shard {i} of {count})"
  - image: quoted
  - steps: raw, the lines joined by line feeds
  - index: bare decimal i
  - shards: bare decimal count
  - collect: quoted, the runner's collect part filled
  - run: quoted, the runner's run part filled
  - folder: quoted
  - report: quoted, report(job_id)
- &lt;parts>/shard/check.yml:
  - id: bare, check_id(job_id)
  - name: quoted, f"{name} shards"
  - image: quoted
  - steps: raw
  - needs: json.dumps(job_ids(config, job_id))
  - shards: bare decimal
  - collect: quoted
  - folder: quoted
  - report: quoted
- &lt;parts>/shard/group.yml: jobs, raw.
- &lt;parts>/shard/gate.txt: check, a bare job id.
- &lt;parts>/shard/runner/&lt;runner>-collect.txt and &lt;runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.

C. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:
- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]
- It behaves as today, and the placeholder values of its parts gain "shard-gate": ShardJobRender().gate(config, parts, checks or []).

D. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.
- render:
  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.
  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).
  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.
  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.
  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.
  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.
- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]
  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.
  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).

E. Templates, per host in src/hscaffold/conf/templates/adapter/git/&lt;host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):
- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.
- Only Bitbucket has shard/group.yml, its parallel block.
- Only GitHub has shard/gate.txt: a one-line condition, starting with " && ", that needs.{{ check }}.result is 'success'.
- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.
- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.
- pytest-run.txt is the command the selected ids are appended to: {{ command }}.
- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.
- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.
- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.

F. The two inline programs, with the same text on every host.

Each is a Python 3 program:
- It sits between a line ending with python3 - &lt;&lt;'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).
- It holds no {{ }} placeholder and uses the standard library only.
- It reads only environment variables, which its part sets from the placeholders.

Shard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.
- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.
- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.
- It writes them, one per line, to &lt;report>-&lt;index>.txt in the directory it started in.
- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.
- A shard with no id writes an empty report, runs nothing and exits 0.

Check program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.
- It collects the whole suite as the shard program does.
- It reads &lt;report>-&lt;i>.txt, for i from 1 to count, in its working directory.
- It prints one line per problem, sorted:
  - "Missed: &lt;id>": collected, and in no report.
  - "Twice: &lt;id>": in two reports or more.
  - "Unknown: &lt;id>": in a report, and not collected.
  - "No report: &lt;file name>".
- It exits 1 when there is a problem.
- Otherwise it prints "Every one of the &lt;n> tests ran in exactly one shard." and exits 0.

### <a id="k05"></a>K05: Tests of the shard and check programs on a sample suite

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08), [K09](#k09), [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/pipeline/shard/check/test_check.py`
- `tests/extension/adapter/git/pipeline/shard/check/test_program.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/extension/adapter/git/pipeline/shard/check/test_check.py tests/extension/adapter/git/pipeline/shard/check/test_program.py` loads both files with no collection error.

**Brief:**

Write the tests of REQ-T03-10, criterion 3 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md). Its Tests section asks that the shard check be run on a sample suite with one test missed and one run twice.

Read each program straight from the template parts, as part F of the pinned interface says, so that no pipeline render is needed:
- For host in github, gitlab and bitbucket, the parts are `src/hscaffold/conf/templates/adapter/git/<host>/pipeline/shard/job.yml` (the shard program) and `src/hscaffold/conf/templates/adapter/git/<host>/pipeline/shard/check.yml` (the check program).
- Take the lines between the line ending with `python3 - <<'EOF'` and the next line that is `EOF` once stripped, then `textwrap.dedent` them.
- Check that the program text is the same on the three hosts.
- Run it with `subprocess.run([sys.executable, "-"], input=program, cwd=tmp_path, env=...)`.
- Set the pinned `HSCAFFOLD_SHARD_*` variables. The sample suite's collect command is `shlex.join([sys.executable, "-c", "print('a.py::t1'); print('a.py::t2'); print('b.py::t3')"])`, or a `subprocess.list2cmdline` equivalent on Windows.
- The run command is a Python one-liner that writes its arguments to a file, so the test can read what ran.

1. **`test_check.py`, `TestShardCheck`.**
   - The check exits 0 and prints the pinned sentence when the reports cover the suite once.
   - It exits 1 and prints `Missed: b.py::t3` when one test is in no report.
   - It exits 1 and prints `Twice: a.py::t1` when one test is in two reports.
   - It prints `Unknown: ...` for an id not collected.
   - It prints `No report: test-shard-python-3.txt` for a missing report file.
   - Problems are sorted. Parametrise over the three hosts.
2. **`test_program.py`, `TestShardProgram`.**
   - Running the shard program for index 1..N (N = 2 and 3) writes reports that together hold every collected id exactly once.
   - Each shard runs only its own ids, and the program exits with the run command's exit code.
   - A shard with no id (N = 5 over 3 tests) writes an empty report and does not run the command.
   - Parametrise over the three hosts.

More specifications:
- D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).
- Platforms: run on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md), so use `sys.executable`, never `python3`, and quote for the platform's shell.

One class per file. The parts do not exist until the template tasks write them: a missing part is the expected failure, never a collection error.

Interface (the tests and the code meet on it): Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.

A. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:
- TEST_SHARDS_MIN: ClassVar[int] = 1
- test_shards: int = Field(default=1, description="The number of parallel jobs the test step of each language pack runs in."). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.
- @field_validator("test_shards", mode="before") def validate_test_shards(cls, value: JsonValue) -> int
  - None gives 1.
  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.
  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards("Invalid git.test-shards: {value!r}.", "Give a whole number of at least 1.").
  - There is no upper bound.
- The existing serialize_without_absent_pipeline also pops "test-shards" and "test_shards" while test_shards == 1, so a harness.yaml without the key is written back unchanged.
- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.

B. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.

ClassVars:
- SHARD_FOLDER: ClassVar[str] = "shard"
- JOB_PART: ClassVar[str] = "job.yml"
- CHECK_PART: ClassVar[str] = "check.yml"
- GROUP_PART: ClassVar[str] = "group.yml"
- GATE_PART: ClassVar[str] = "gate.txt"
- RUNNER_FOLDER: ClassVar[str] = "runner"
- COLLECT_SUFFIX: ClassVar[str] = "-collect.txt"
- RUN_SUFFIX: ClassVar[str] = "-run.txt"
- SPLIT_STEP: ClassVar[str] = "test", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums
- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = ("install",)
- REPORT_PREFIX: ClassVar[str] = "test-shard"
- LACK_OPERATION: ClassVar[str] = "test-shards"

Methods:
- def __init__(self, logger: Optional[Logger] = None) -> None
- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.
- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.
- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.
- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.
- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.
- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]
  - Gives the first argument of the test step, in order, for which both &lt;parts>/shard/runner/&lt;argument>-collect.txt and &lt;parts>/shard/runner/&lt;argument>-run.txt exist.
  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.
  - Gives None when there is no test step or no such argument.
- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f"{job_id}-shard-{i}" for i from 1 to count(config)].
- def check_id(self, job_id: str) -> str: gives f"{job_id}-shards".
- def report(self, job_id: str) -> str: gives f"test-shard-{job_id}" (REPORT_PREFIX, then the job id).
- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]
  - Fills &lt;parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.
  - When &lt;parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.
- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills &lt;parts>/shard/check.yml and gives it with no trailing line feed.
- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str
  - Gives "" when enabled(config) is False, when checks is empty, or when &lt;parts>/shard/gate.txt does not exist.
  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.
- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation
  - operation is LACK_OPERATION; reason is f"The language pack {pack} cannot split its tests on {host}."; instead is "Its test step runs in one job."; off is False.
  - Logs a WARNING.

Arguments of jobs and check:
- name: the pack's display name, unquoted.
- image: the image text the pipeline render chose, unquoted, empty when the host has none.
- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.
- folder: the POSIX folder the test step runs in, "." at the root.
- step: the test step.
- runner: the value runner gave.

Placeholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.
- &lt;parts>/shard/job.yml:
  - id: bare, f"{job_id}-shard-{i}"
  - name: quoted, f"{name} (shard {i} of {count})"
  - image: quoted
  - steps: raw, the lines joined by line feeds
  - index: bare decimal i
  - shards: bare decimal count
  - collect: quoted, the runner's collect part filled
  - run: quoted, the runner's run part filled
  - folder: quoted
  - report: quoted, report(job_id)
- &lt;parts>/shard/check.yml:
  - id: bare, check_id(job_id)
  - name: quoted, f"{name} shards"
  - image: quoted
  - steps: raw
  - needs: json.dumps(job_ids(config, job_id))
  - shards: bare decimal
  - collect: quoted
  - folder: quoted
  - report: quoted
- &lt;parts>/shard/group.yml: jobs, raw.
- &lt;parts>/shard/gate.txt: check, a bare job id.
- &lt;parts>/shard/runner/&lt;runner>-collect.txt and &lt;runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.

C. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:
- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]
- It behaves as today, and the placeholder values of its parts gain "shard-gate": ShardJobRender().gate(config, parts, checks or []).

D. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.
- render:
  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.
  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).
  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.
  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.
  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.
  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.
- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]
  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.
  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).

E. Templates, per host in src/hscaffold/conf/templates/adapter/git/&lt;host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):
- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.
- Only Bitbucket has shard/group.yml, its parallel block.
- Only GitHub has shard/gate.txt: a one-line condition, starting with " && ", that needs.{{ check }}.result is 'success'.
- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.
- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.
- pytest-run.txt is the command the selected ids are appended to: {{ command }}.
- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.
- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.
- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.

F. The two inline programs, with the same text on every host.

Each is a Python 3 program:
- It sits between a line ending with python3 - &lt;&lt;'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).
- It holds no {{ }} placeholder and uses the standard library only.
- It reads only environment variables, which its part sets from the placeholders.

Shard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.
- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.
- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.
- It writes them, one per line, to &lt;report>-&lt;index>.txt in the directory it started in.
- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.
- A shard with no id writes an empty report, runs nothing and exits 0.

Check program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.
- It collects the whole suite as the shard program does.
- It reads &lt;report>-&lt;i>.txt, for i from 1 to count, in its working directory.
- It prints one line per problem, sorted:
  - "Missed: &lt;id>": collected, and in no report.
  - "Twice: &lt;id>": in two reports or more.
  - "Unknown: &lt;id>": in a report, and not collected.
  - "No report: &lt;file name>".
- It exits 1 when there is a problem.
- Otherwise it prints "Every one of the &lt;n> tests ran in exactly one shard." and exits 0.

### <a id="k06"></a>K06: The git.test-shards key of GitConfig

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K07](#k07), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/git/config.py`
- `src/hscaffold/model/core/config/git/exception/git_config_exceptions.py`
- `src/hscaffold/model/core/config/git/exception/__init__.py`

**Done when:** `uv run pytest tests/model/core/config/git -n 2` and `uv run pytest tests/core/config -n 2` pass, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Add the Proposed key `git.test-shards` to `GitConfig`, as part A of the pinned interface says. Follow the shape of the existing `rebase_after_merge` field and of its validator and serializer.

The field:
- Add `TEST_SHARDS_MIN` and the `test_shards` field.
- Add `validate_test_shards` (mode before). It refuses a bool, a non-integer and a value below the minimum, and there is no upper bound.
- Extend `serialize_without_absent_pipeline` so the key is left out of a dump while it is 1, and update its docstring and the class's `Attributes:` and `Notes:`.

The exception:
- Add `SEGitConfigInvalidTestShards(SEInvalidGitConfigException)` to `git_config_exceptions.py`, sorted by name after the base class.
- Re-export it in the sorted `__all__` of `exception/__init__.py`.

Models never log, and messages follow the message-lines rule.

Specifications:
- REQ-T03-10, criterion 1 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- The git section of docs/technical/configuration.md.

The tests are in `tests/model/core/config/git/test_config.py`.

Interface (the tests and the code meet on it): Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.

A. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:
- TEST_SHARDS_MIN: ClassVar[int] = 1
- test_shards: int = Field(default=1, description="The number of parallel jobs the test step of each language pack runs in."). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.
- @field_validator("test_shards", mode="before") def validate_test_shards(cls, value: JsonValue) -> int
  - None gives 1.
  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.
  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards("Invalid git.test-shards: {value!r}.", "Give a whole number of at least 1.").
  - There is no upper bound.
- The existing serialize_without_absent_pipeline also pops "test-shards" and "test_shards" while test_shards == 1, so a harness.yaml without the key is written back unchanged.
- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.

B. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.

ClassVars:
- SHARD_FOLDER: ClassVar[str] = "shard"
- JOB_PART: ClassVar[str] = "job.yml"
- CHECK_PART: ClassVar[str] = "check.yml"
- GROUP_PART: ClassVar[str] = "group.yml"
- GATE_PART: ClassVar[str] = "gate.txt"
- RUNNER_FOLDER: ClassVar[str] = "runner"
- COLLECT_SUFFIX: ClassVar[str] = "-collect.txt"
- RUN_SUFFIX: ClassVar[str] = "-run.txt"
- SPLIT_STEP: ClassVar[str] = "test", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums
- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = ("install",)
- REPORT_PREFIX: ClassVar[str] = "test-shard"
- LACK_OPERATION: ClassVar[str] = "test-shards"

Methods:
- def __init__(self, logger: Optional[Logger] = None) -> None
- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.
- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.
- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.
- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.
- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.
- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]
  - Gives the first argument of the test step, in order, for which both &lt;parts>/shard/runner/&lt;argument>-collect.txt and &lt;parts>/shard/runner/&lt;argument>-run.txt exist.
  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.
  - Gives None when there is no test step or no such argument.
- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f"{job_id}-shard-{i}" for i from 1 to count(config)].
- def check_id(self, job_id: str) -> str: gives f"{job_id}-shards".
- def report(self, job_id: str) -> str: gives f"test-shard-{job_id}" (REPORT_PREFIX, then the job id).
- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]
  - Fills &lt;parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.
  - When &lt;parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.
- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills &lt;parts>/shard/check.yml and gives it with no trailing line feed.
- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str
  - Gives "" when enabled(config) is False, when checks is empty, or when &lt;parts>/shard/gate.txt does not exist.
  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.
- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation
  - operation is LACK_OPERATION; reason is f"The language pack {pack} cannot split its tests on {host}."; instead is "Its test step runs in one job."; off is False.
  - Logs a WARNING.

Arguments of jobs and check:
- name: the pack's display name, unquoted.
- image: the image text the pipeline render chose, unquoted, empty when the host has none.
- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.
- folder: the POSIX folder the test step runs in, "." at the root.
- step: the test step.
- runner: the value runner gave.

Placeholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.
- &lt;parts>/shard/job.yml:
  - id: bare, f"{job_id}-shard-{i}"
  - name: quoted, f"{name} (shard {i} of {count})"
  - image: quoted
  - steps: raw, the lines joined by line feeds
  - index: bare decimal i
  - shards: bare decimal count
  - collect: quoted, the runner's collect part filled
  - run: quoted, the runner's run part filled
  - folder: quoted
  - report: quoted, report(job_id)
- &lt;parts>/shard/check.yml:
  - id: bare, check_id(job_id)
  - name: quoted, f"{name} shards"
  - image: quoted
  - steps: raw
  - needs: json.dumps(job_ids(config, job_id))
  - shards: bare decimal
  - collect: quoted
  - folder: quoted
  - report: quoted
- &lt;parts>/shard/group.yml: jobs, raw.
- &lt;parts>/shard/gate.txt: check, a bare job id.
- &lt;parts>/shard/runner/&lt;runner>-collect.txt and &lt;runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.

C. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:
- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]
- It behaves as today, and the placeholder values of its parts gain "shard-gate": ShardJobRender().gate(config, parts, checks or []).

D. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.
- render:
  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.
  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).
  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.
  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.
  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.
  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.
- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]
  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.
  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).

E. Templates, per host in src/hscaffold/conf/templates/adapter/git/&lt;host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):
- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.
- Only Bitbucket has shard/group.yml, its parallel block.
- Only GitHub has shard/gate.txt: a one-line condition, starting with " && ", that needs.{{ check }}.result is 'success'.
- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.
- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.
- pytest-run.txt is the command the selected ids are appended to: {{ command }}.
- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.
- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.
- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.

F. The two inline programs, with the same text on every host.

Each is a Python 3 program:
- It sits between a line ending with python3 - &lt;&lt;'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).
- It holds no {{ }} placeholder and uses the standard library only.
- It reads only environment variables, which its part sets from the placeholders.

Shard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.
- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.
- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.
- It writes them, one per line, to &lt;report>-&lt;index>.txt in the directory it started in.
- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.
- A shard with no id writes an empty report, runs nothing and exits 0.

Check program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.
- It collects the whole suite as the shard program does.
- It reads &lt;report>-&lt;i>.txt, for i from 1 to count, in its working directory.
- It prints one line per problem, sorted:
  - "Missed: &lt;id>": collected, and in no report.
  - "Twice: &lt;id>": in two reports or more.
  - "Unknown: &lt;id>": in a report, and not collected.
  - "No report: &lt;file name>".
- It exits 1 when there is a problem.
- Otherwise it prints "Every one of the &lt;n> tests ran in exactly one shard." and exits 0.

### <a id="k08"></a>K08: GitHub shard parts and automerge gate

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03), [K04](#k04), [K05](#k05) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/job.yml`
- `src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/check.yml`
- `src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/gate.txt`
- `src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/runner/pytest-collect.txt`
- `src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/runner/pytest-run.txt`
- `src/hscaffold/conf/templates/adapter/git/github/pipeline/automerge.yml`

**Done when:** `uv run pytest tests/extension/adapter/git/pipeline/shard/check -n 2 -k github` passes. The rendered automerge job with an empty `shard-gate` is byte for byte the one of `tests/extension/adapter/git/pipeline/shard/fixture/github-python.txt`, once K11 wires the render.

**Brief:**

Write GitHub's shard parts, as parts E and F of the pinned interface say, beside the existing parts in `src/hscaffold/conf/templates/adapter/git/github/pipeline/`. Start from the existing `job.yml`, `step.yml` and `automerge.yml` there. The inline Python of the Bitbucket `automerge.yml` shows the heredoc form.

The parts:
1. **`shard/job.yml`.** A job keyed `{{ id }}`, with the same runner and checkout as `job.yml`, then `{{ steps }}`. Its last step:
   - sets the `HSCAFFOLD_SHARD_*` variables from the placeholders in `env:`;
   - runs the shard program in a `python3 - <<'EOF'` heredoc;
   - uploads the report file `<report>-<index>.txt` with `actions/upload-artifact@v4`, under a name unique to the shard, with `if: ${{ !cancelled() }}`.
2. **`shard/check.yml`.** A job keyed `{{ id }}`, with `needs: {{ needs }}` and `if: ${{ !cancelled() }}`. It runs `{{ steps }}`, downloads every report into its working directory (`actions/download-artifact@v4` with a pattern and merge-multiple), then runs the check program.
3. **`shard/gate.txt`.** One line, ` && needs.{{ check }}.result == 'success'`.
4. **`shard/runner/pytest-collect.txt` and `shard/runner/pytest-run.txt`.** As pinned.
5. **`automerge.yml`.** Insert `{{ shard-gate }}` right after `!failure()` in the `if:`, and change nothing else: with an empty value the file must render byte for byte as today.

The program text must be identical to the GitLab and Bitbucket parts of tasks K09 and K10. Write it from part F: the same lines, standard library only, reading only the pinned variables, with no `{{ }}` inside.

Check how `TemplateRenderer.fill` (`src/hscaffold/engine/managed/file/template/template.py`) matches placeholders, so that GitHub's own `${{ ... }}` expressions are left alone. Every part must pass GitHub's schema in `tests/extension/adapter/git/pipeline/host_schema.py` once rendered.

Specifications:
- REQ-T03-10, criteria 2, 3, 4 and 6 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md).
- REQ-T03-06, templates beside the adapter, as managed files (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md).
- D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).

File names are kebab-case. No Python file goes under `conf/`.

Interface (the tests and the code meet on it): Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.

A. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:
- TEST_SHARDS_MIN: ClassVar[int] = 1
- test_shards: int = Field(default=1, description="The number of parallel jobs the test step of each language pack runs in."). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.
- @field_validator("test_shards", mode="before") def validate_test_shards(cls, value: JsonValue) -> int
  - None gives 1.
  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.
  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards("Invalid git.test-shards: {value!r}.", "Give a whole number of at least 1.").
  - There is no upper bound.
- The existing serialize_without_absent_pipeline also pops "test-shards" and "test_shards" while test_shards == 1, so a harness.yaml without the key is written back unchanged.
- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.

B. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.

ClassVars:
- SHARD_FOLDER: ClassVar[str] = "shard"
- JOB_PART: ClassVar[str] = "job.yml"
- CHECK_PART: ClassVar[str] = "check.yml"
- GROUP_PART: ClassVar[str] = "group.yml"
- GATE_PART: ClassVar[str] = "gate.txt"
- RUNNER_FOLDER: ClassVar[str] = "runner"
- COLLECT_SUFFIX: ClassVar[str] = "-collect.txt"
- RUN_SUFFIX: ClassVar[str] = "-run.txt"
- SPLIT_STEP: ClassVar[str] = "test", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums
- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = ("install",)
- REPORT_PREFIX: ClassVar[str] = "test-shard"
- LACK_OPERATION: ClassVar[str] = "test-shards"

Methods:
- def __init__(self, logger: Optional[Logger] = None) -> None
- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.
- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.
- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.
- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.
- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.
- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]
  - Gives the first argument of the test step, in order, for which both &lt;parts>/shard/runner/&lt;argument>-collect.txt and &lt;parts>/shard/runner/&lt;argument>-run.txt exist.
  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.
  - Gives None when there is no test step or no such argument.
- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f"{job_id}-shard-{i}" for i from 1 to count(config)].
- def check_id(self, job_id: str) -> str: gives f"{job_id}-shards".
- def report(self, job_id: str) -> str: gives f"test-shard-{job_id}" (REPORT_PREFIX, then the job id).
- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]
  - Fills &lt;parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.
  - When &lt;parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.
- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills &lt;parts>/shard/check.yml and gives it with no trailing line feed.
- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str
  - Gives "" when enabled(config) is False, when checks is empty, or when &lt;parts>/shard/gate.txt does not exist.
  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.
- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation
  - operation is LACK_OPERATION; reason is f"The language pack {pack} cannot split its tests on {host}."; instead is "Its test step runs in one job."; off is False.
  - Logs a WARNING.

Arguments of jobs and check:
- name: the pack's display name, unquoted.
- image: the image text the pipeline render chose, unquoted, empty when the host has none.
- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.
- folder: the POSIX folder the test step runs in, "." at the root.
- step: the test step.
- runner: the value runner gave.

Placeholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.
- &lt;parts>/shard/job.yml:
  - id: bare, f"{job_id}-shard-{i}"
  - name: quoted, f"{name} (shard {i} of {count})"
  - image: quoted
  - steps: raw, the lines joined by line feeds
  - index: bare decimal i
  - shards: bare decimal count
  - collect: quoted, the runner's collect part filled
  - run: quoted, the runner's run part filled
  - folder: quoted
  - report: quoted, report(job_id)
- &lt;parts>/shard/check.yml:
  - id: bare, check_id(job_id)
  - name: quoted, f"{name} shards"
  - image: quoted
  - steps: raw
  - needs: json.dumps(job_ids(config, job_id))
  - shards: bare decimal
  - collect: quoted
  - folder: quoted
  - report: quoted
- &lt;parts>/shard/group.yml: jobs, raw.
- &lt;parts>/shard/gate.txt: check, a bare job id.
- &lt;parts>/shard/runner/&lt;runner>-collect.txt and &lt;runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.

C. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:
- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]
- It behaves as today, and the placeholder values of its parts gain "shard-gate": ShardJobRender().gate(config, parts, checks or []).

D. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.
- render:
  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.
  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).
  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.
  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.
  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.
  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.
- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]
  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.
  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).

E. Templates, per host in src/hscaffold/conf/templates/adapter/git/&lt;host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):
- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.
- Only Bitbucket has shard/group.yml, its parallel block.
- Only GitHub has shard/gate.txt: a one-line condition, starting with " && ", that needs.{{ check }}.result is 'success'.
- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.
- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.
- pytest-run.txt is the command the selected ids are appended to: {{ command }}.
- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.
- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.
- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.

F. The two inline programs, with the same text on every host.

Each is a Python 3 program:
- It sits between a line ending with python3 - &lt;&lt;'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).
- It holds no {{ }} placeholder and uses the standard library only.
- It reads only environment variables, which its part sets from the placeholders.

Shard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.
- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.
- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.
- It writes them, one per line, to &lt;report>-&lt;index>.txt in the directory it started in.
- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.
- A shard with no id writes an empty report, runs nothing and exits 0.

Check program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.
- It collects the whole suite as the shard program does.
- It reads &lt;report>-&lt;i>.txt, for i from 1 to count, in its working directory.
- It prints one line per problem, sorted:
  - "Missed: &lt;id>": collected, and in no report.
  - "Twice: &lt;id>": in two reports or more.
  - "Unknown: &lt;id>": in a report, and not collected.
  - "No report: &lt;file name>".
- It exits 1 when there is a problem.
- Otherwise it prints "Every one of the &lt;n> tests ran in exactly one shard." and exits 0.

### <a id="k09"></a>K09: GitLab shard parts

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03), [K04](#k04), [K05](#k05) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/shard/job.yml`
- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/shard/check.yml`
- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/shard/runner/pytest-collect.txt`
- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/shard/runner/pytest-run.txt`

**Done when:** `uv run pytest tests/extension/adapter/git/pipeline/shard/check -n 2 -k gitlab` passes.

**Brief:**

Write GitLab's shard parts, as parts E and F of the pinned interface say, beside the existing parts in `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/`. Start from its `job.yml`, `step.yml`, `ci.yml` (stages) and `automerge.yml`. GitLab gets no `gate.txt` and no `group.yml`: its `needs:` already keeps the automerge job from running after a failed, cancelled or missing shard or check.

The parts:
1. **`shard/job.yml`.** A job keyed `{{ id }}`, in the same stage and image as `job.yml`. It sets the `HSCAFFOLD_SHARD_*` variables from the placeholders in `variables:`, runs `{{ steps }}` then the shard program in a `python3 - <<'EOF'` heredoc, and keeps the report file `<report>-<index>.txt` in `artifacts: paths` with `when: always`.
2. **`shard/check.yml`.** A job keyed `{{ id }}`, with `needs: {{ needs }}`, each need with its artefacts, so every report lands in the working directory. It runs `{{ steps }}` then the check program.
3. **`shard/runner/pytest-collect.txt` and `shard/runner/pytest-run.txt`.** As pinned.

The program text must be identical to the GitHub and Bitbucket parts of tasks K08 and K10. Write it from part F: standard library only, the pinned variables only, no `{{ }}` inside.

The rendered pipeline must pass GitLab's schema in `tests/extension/adapter/git/pipeline/host_schema.py`. Never add a `rules` key to these jobs: `PipelineRender` leaves a job under `rules` out of the automerge `needs`.

Specifications:
- REQ-T03-10, criteria 2, 3, 4 and 6 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md).
- REQ-T03-06 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md).
- D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).

Interface (the tests and the code meet on it): Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.

A. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:
- TEST_SHARDS_MIN: ClassVar[int] = 1
- test_shards: int = Field(default=1, description="The number of parallel jobs the test step of each language pack runs in."). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.
- @field_validator("test_shards", mode="before") def validate_test_shards(cls, value: JsonValue) -> int
  - None gives 1.
  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.
  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards("Invalid git.test-shards: {value!r}.", "Give a whole number of at least 1.").
  - There is no upper bound.
- The existing serialize_without_absent_pipeline also pops "test-shards" and "test_shards" while test_shards == 1, so a harness.yaml without the key is written back unchanged.
- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.

B. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.

ClassVars:
- SHARD_FOLDER: ClassVar[str] = "shard"
- JOB_PART: ClassVar[str] = "job.yml"
- CHECK_PART: ClassVar[str] = "check.yml"
- GROUP_PART: ClassVar[str] = "group.yml"
- GATE_PART: ClassVar[str] = "gate.txt"
- RUNNER_FOLDER: ClassVar[str] = "runner"
- COLLECT_SUFFIX: ClassVar[str] = "-collect.txt"
- RUN_SUFFIX: ClassVar[str] = "-run.txt"
- SPLIT_STEP: ClassVar[str] = "test", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums
- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = ("install",)
- REPORT_PREFIX: ClassVar[str] = "test-shard"
- LACK_OPERATION: ClassVar[str] = "test-shards"

Methods:
- def __init__(self, logger: Optional[Logger] = None) -> None
- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.
- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.
- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.
- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.
- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.
- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]
  - Gives the first argument of the test step, in order, for which both &lt;parts>/shard/runner/&lt;argument>-collect.txt and &lt;parts>/shard/runner/&lt;argument>-run.txt exist.
  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.
  - Gives None when there is no test step or no such argument.
- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f"{job_id}-shard-{i}" for i from 1 to count(config)].
- def check_id(self, job_id: str) -> str: gives f"{job_id}-shards".
- def report(self, job_id: str) -> str: gives f"test-shard-{job_id}" (REPORT_PREFIX, then the job id).
- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]
  - Fills &lt;parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.
  - When &lt;parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.
- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills &lt;parts>/shard/check.yml and gives it with no trailing line feed.
- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str
  - Gives "" when enabled(config) is False, when checks is empty, or when &lt;parts>/shard/gate.txt does not exist.
  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.
- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation
  - operation is LACK_OPERATION; reason is f"The language pack {pack} cannot split its tests on {host}."; instead is "Its test step runs in one job."; off is False.
  - Logs a WARNING.

Arguments of jobs and check:
- name: the pack's display name, unquoted.
- image: the image text the pipeline render chose, unquoted, empty when the host has none.
- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.
- folder: the POSIX folder the test step runs in, "." at the root.
- step: the test step.
- runner: the value runner gave.

Placeholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.
- &lt;parts>/shard/job.yml:
  - id: bare, f"{job_id}-shard-{i}"
  - name: quoted, f"{name} (shard {i} of {count})"
  - image: quoted
  - steps: raw, the lines joined by line feeds
  - index: bare decimal i
  - shards: bare decimal count
  - collect: quoted, the runner's collect part filled
  - run: quoted, the runner's run part filled
  - folder: quoted
  - report: quoted, report(job_id)
- &lt;parts>/shard/check.yml:
  - id: bare, check_id(job_id)
  - name: quoted, f"{name} shards"
  - image: quoted
  - steps: raw
  - needs: json.dumps(job_ids(config, job_id))
  - shards: bare decimal
  - collect: quoted
  - folder: quoted
  - report: quoted
- &lt;parts>/shard/group.yml: jobs, raw.
- &lt;parts>/shard/gate.txt: check, a bare job id.
- &lt;parts>/shard/runner/&lt;runner>-collect.txt and &lt;runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.

C. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:
- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]
- It behaves as today, and the placeholder values of its parts gain "shard-gate": ShardJobRender().gate(config, parts, checks or []).

D. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.
- render:
  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.
  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).
  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.
  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.
  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.
  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.
- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]
  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.
  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).

E. Templates, per host in src/hscaffold/conf/templates/adapter/git/&lt;host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):
- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.
- Only Bitbucket has shard/group.yml, its parallel block.
- Only GitHub has shard/gate.txt: a one-line condition, starting with " && ", that needs.{{ check }}.result is 'success'.
- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.
- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.
- pytest-run.txt is the command the selected ids are appended to: {{ command }}.
- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.
- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.
- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.

F. The two inline programs, with the same text on every host.

Each is a Python 3 program:
- It sits between a line ending with python3 - &lt;&lt;'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).
- It holds no {{ }} placeholder and uses the standard library only.
- It reads only environment variables, which its part sets from the placeholders.

Shard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.
- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.
- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.
- It writes them, one per line, to &lt;report>-&lt;index>.txt in the directory it started in.
- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.
- A shard with no id writes an empty report, runs nothing and exits 0.

Check program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.
- It collects the whole suite as the shard program does.
- It reads &lt;report>-&lt;i>.txt, for i from 1 to count, in its working directory.
- It prints one line per problem, sorted:
  - "Missed: &lt;id>": collected, and in no report.
  - "Twice: &lt;id>": in two reports or more.
  - "Unknown: &lt;id>": in a report, and not collected.
  - "No report: &lt;file name>".
- It exits 1 when there is a problem.
- Otherwise it prints "Every one of the &lt;n> tests ran in exactly one shard." and exits 0.

### <a id="k10"></a>K10: Bitbucket shard parts and parallel group

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03), [K04](#k04), [K05](#k05) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/job.yml`
- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/check.yml`
- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/group.yml`
- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/runner/pytest-collect.txt`
- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/runner/pytest-run.txt`

**Done when:** `uv run pytest tests/extension/adapter/git/pipeline/shard/check -n 2 -k bitbucket` passes.

**Brief:**

Write Bitbucket's shard parts, as parts E and F of the pinned interface say, beside the existing parts in `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/`. Start from its `ci.yml`, `job.yml`, `step.yml` and `automerge.yml`: Bitbucket's steps are list items that run in order, and the automerge step starts once every step before it has passed. Bitbucket gets no `gate.txt`.

The parts:
1. **`shard/job.yml`.** One `- step:` item named `{{ name }}`, with `image: {{ image }}`. It exports the `HSCAFFOLD_SHARD_*` variables from the placeholders, as `automerge.yml` exports its own, runs `{{ steps }}` then the shard program in a `python3 - <<'EOF'` heredoc, and declares the report file `<report>-<index>.txt` in `artifacts`. The `id` value is not a Bitbucket key: keep it in a comment, as `automerge.yml` keeps `needs`.
2. **`shard/group.yml`.** The `- parallel:` block, with its `steps:` holding `{{ jobs }}`, indented so that the filled shard steps are valid inside it.
3. **`shard/check.yml`.** One `- step:` after the group. It runs `{{ steps }}` then the check program. The artefacts of the earlier steps land in its working directory. Keep `{{ needs }}` and `{{ id }}` in a comment.
4. **`shard/runner/pytest-collect.txt` and `shard/runner/pytest-run.txt`.** As pinned.

The program text must be identical to the GitHub and GitLab parts of tasks K08 and K09. Write it from part F: standard library only, the pinned variables only, no `{{ }}` inside.

The rendered pipeline must pass Bitbucket's schema in `tests/extension/adapter/git/pipeline/host_schema.py`.

Specifications:
- REQ-T03-10, criteria 2, 3, 4 and 6 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md).
- REQ-T03-06 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md).
- D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).

Interface (the tests and the code meet on it): Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.

A. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:
- TEST_SHARDS_MIN: ClassVar[int] = 1
- test_shards: int = Field(default=1, description="The number of parallel jobs the test step of each language pack runs in."). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.
- @field_validator("test_shards", mode="before") def validate_test_shards(cls, value: JsonValue) -> int
  - None gives 1.
  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.
  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards("Invalid git.test-shards: {value!r}.", "Give a whole number of at least 1.").
  - There is no upper bound.
- The existing serialize_without_absent_pipeline also pops "test-shards" and "test_shards" while test_shards == 1, so a harness.yaml without the key is written back unchanged.
- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.

B. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.

ClassVars:
- SHARD_FOLDER: ClassVar[str] = "shard"
- JOB_PART: ClassVar[str] = "job.yml"
- CHECK_PART: ClassVar[str] = "check.yml"
- GROUP_PART: ClassVar[str] = "group.yml"
- GATE_PART: ClassVar[str] = "gate.txt"
- RUNNER_FOLDER: ClassVar[str] = "runner"
- COLLECT_SUFFIX: ClassVar[str] = "-collect.txt"
- RUN_SUFFIX: ClassVar[str] = "-run.txt"
- SPLIT_STEP: ClassVar[str] = "test", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums
- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = ("install",)
- REPORT_PREFIX: ClassVar[str] = "test-shard"
- LACK_OPERATION: ClassVar[str] = "test-shards"

Methods:
- def __init__(self, logger: Optional[Logger] = None) -> None
- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.
- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.
- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.
- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.
- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.
- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]
  - Gives the first argument of the test step, in order, for which both &lt;parts>/shard/runner/&lt;argument>-collect.txt and &lt;parts>/shard/runner/&lt;argument>-run.txt exist.
  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.
  - Gives None when there is no test step or no such argument.
- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f"{job_id}-shard-{i}" for i from 1 to count(config)].
- def check_id(self, job_id: str) -> str: gives f"{job_id}-shards".
- def report(self, job_id: str) -> str: gives f"test-shard-{job_id}" (REPORT_PREFIX, then the job id).
- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]
  - Fills &lt;parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.
  - When &lt;parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.
- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills &lt;parts>/shard/check.yml and gives it with no trailing line feed.
- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str
  - Gives "" when enabled(config) is False, when checks is empty, or when &lt;parts>/shard/gate.txt does not exist.
  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.
- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation
  - operation is LACK_OPERATION; reason is f"The language pack {pack} cannot split its tests on {host}."; instead is "Its test step runs in one job."; off is False.
  - Logs a WARNING.

Arguments of jobs and check:
- name: the pack's display name, unquoted.
- image: the image text the pipeline render chose, unquoted, empty when the host has none.
- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.
- folder: the POSIX folder the test step runs in, "." at the root.
- step: the test step.
- runner: the value runner gave.

Placeholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.
- &lt;parts>/shard/job.yml:
  - id: bare, f"{job_id}-shard-{i}"
  - name: quoted, f"{name} (shard {i} of {count})"
  - image: quoted
  - steps: raw, the lines joined by line feeds
  - index: bare decimal i
  - shards: bare decimal count
  - collect: quoted, the runner's collect part filled
  - run: quoted, the runner's run part filled
  - folder: quoted
  - report: quoted, report(job_id)
- &lt;parts>/shard/check.yml:
  - id: bare, check_id(job_id)
  - name: quoted, f"{name} shards"
  - image: quoted
  - steps: raw
  - needs: json.dumps(job_ids(config, job_id))
  - shards: bare decimal
  - collect: quoted
  - folder: quoted
  - report: quoted
- &lt;parts>/shard/group.yml: jobs, raw.
- &lt;parts>/shard/gate.txt: check, a bare job id.
- &lt;parts>/shard/runner/&lt;runner>-collect.txt and &lt;runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.

C. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:
- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]
- It behaves as today, and the placeholder values of its parts gain "shard-gate": ShardJobRender().gate(config, parts, checks or []).

D. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.
- render:
  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.
  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).
  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.
  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.
  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.
  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.
- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]
  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.
  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).

E. Templates, per host in src/hscaffold/conf/templates/adapter/git/&lt;host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):
- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.
- Only Bitbucket has shard/group.yml, its parallel block.
- Only GitHub has shard/gate.txt: a one-line condition, starting with " && ", that needs.{{ check }}.result is 'success'.
- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.
- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.
- pytest-run.txt is the command the selected ids are appended to: {{ command }}.
- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.
- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.
- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.

F. The two inline programs, with the same text on every host.

Each is a Python 3 program:
- It sits between a line ending with python3 - &lt;&lt;'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).
- It holds no {{ }} placeholder and uses the standard library only.
- It reads only environment variables, which its part sets from the placeholders.

Shard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.
- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.
- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.
- It writes them, one per line, to &lt;report>-&lt;index>.txt in the directory it started in.
- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.
- A shard with no id writes an empty report, runs nothing and exits 0.

Check program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.
- It collects the whole suite as the shard program does.
- It reads &lt;report>-&lt;i>.txt, for i from 1 to count, in its working directory.
- It prints one line per problem, sorted:
  - "Missed: &lt;id>": collected, and in no report.
  - "Twice: &lt;id>": in two reports or more.
  - "Unknown: &lt;id>": in a report, and not collected.
  - "No report: &lt;file name>".
- It exits 1 when there is a problem.
- Otherwise it prints "Every one of the &lt;n> tests ran in exactly one shard." and exits 0.

### <a id="k07"></a>K07: ShardJobRender, the shard jobs, check and gate of a pipeline

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K06](#k06) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/generation/pipeline/shard/__init__.py`
- `src/hscaffold/module/setup/generation/pipeline/shard/shard.py`

**Done when:** `uv run pytest tests/module/setup/generation/pipeline/shard -n 2` passes, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Create `ShardJobRender` in the new package `src/hscaffold/module/setup/generation/pipeline/shard/`, exactly as part B of the pinned interface says. Model it on `AutomergeJobRender` in `src/hscaffold/module/setup/generation/pipeline/automerge/automerge.py`.

File shape:
- One class, ClassVar constants, and the logger taken last and stored by the class itself.
- The two banners, with private helpers first.
- Google docstrings with `Attributes:`, `Args:`, `Returns:` and `Raises:`.

Rendering:
- The parts are filled with `TemplateRenderer().fill` of `hscaffold.engine.managed.file.template.template`, and values are quoted with `json.dumps(..., ensure_ascii=False)`.
- The code never branches on a host's name: a host differs only by the parts it has (group.yml, gate.txt).

Logging:
- DEBUG for decisions: runner found or not, group or not.
- INFO for what was rendered, with counts only, never a file's content.
- `lack` logs a WARNING.

The test step is the `CiStep` named `test` (`LanguageCommand.TEST`). Build `shlex.join(step.arguments)` for the runner parts.

Specifications:
- REQ-T03-10, criteria 2, 3 and 5 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md).
- REQ-T03-06 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md).
- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).
- D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).

The tests are `tests/module/setup/generation/pipeline/shard/test_shard.py`.

Interface (the tests and the code meet on it): Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.

A. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:
- TEST_SHARDS_MIN: ClassVar[int] = 1
- test_shards: int = Field(default=1, description="The number of parallel jobs the test step of each language pack runs in."). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.
- @field_validator("test_shards", mode="before") def validate_test_shards(cls, value: JsonValue) -> int
  - None gives 1.
  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.
  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards("Invalid git.test-shards: {value!r}.", "Give a whole number of at least 1.").
  - There is no upper bound.
- The existing serialize_without_absent_pipeline also pops "test-shards" and "test_shards" while test_shards == 1, so a harness.yaml without the key is written back unchanged.
- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.

B. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.

ClassVars:
- SHARD_FOLDER: ClassVar[str] = "shard"
- JOB_PART: ClassVar[str] = "job.yml"
- CHECK_PART: ClassVar[str] = "check.yml"
- GROUP_PART: ClassVar[str] = "group.yml"
- GATE_PART: ClassVar[str] = "gate.txt"
- RUNNER_FOLDER: ClassVar[str] = "runner"
- COLLECT_SUFFIX: ClassVar[str] = "-collect.txt"
- RUN_SUFFIX: ClassVar[str] = "-run.txt"
- SPLIT_STEP: ClassVar[str] = "test", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums
- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = ("install",)
- REPORT_PREFIX: ClassVar[str] = "test-shard"
- LACK_OPERATION: ClassVar[str] = "test-shards"

Methods:
- def __init__(self, logger: Optional[Logger] = None) -> None
- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.
- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.
- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.
- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.
- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.
- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]
  - Gives the first argument of the test step, in order, for which both &lt;parts>/shard/runner/&lt;argument>-collect.txt and &lt;parts>/shard/runner/&lt;argument>-run.txt exist.
  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.
  - Gives None when there is no test step or no such argument.
- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f"{job_id}-shard-{i}" for i from 1 to count(config)].
- def check_id(self, job_id: str) -> str: gives f"{job_id}-shards".
- def report(self, job_id: str) -> str: gives f"test-shard-{job_id}" (REPORT_PREFIX, then the job id).
- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]
  - Fills &lt;parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.
  - When &lt;parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.
- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills &lt;parts>/shard/check.yml and gives it with no trailing line feed.
- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str
  - Gives "" when enabled(config) is False, when checks is empty, or when &lt;parts>/shard/gate.txt does not exist.
  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.
- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation
  - operation is LACK_OPERATION; reason is f"The language pack {pack} cannot split its tests on {host}."; instead is "Its test step runs in one job."; off is False.
  - Logs a WARNING.

Arguments of jobs and check:
- name: the pack's display name, unquoted.
- image: the image text the pipeline render chose, unquoted, empty when the host has none.
- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.
- folder: the POSIX folder the test step runs in, "." at the root.
- step: the test step.
- runner: the value runner gave.

Placeholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.
- &lt;parts>/shard/job.yml:
  - id: bare, f"{job_id}-shard-{i}"
  - name: quoted, f"{name} (shard {i} of {count})"
  - image: quoted
  - steps: raw, the lines joined by line feeds
  - index: bare decimal i
  - shards: bare decimal count
  - collect: quoted, the runner's collect part filled
  - run: quoted, the runner's run part filled
  - folder: quoted
  - report: quoted, report(job_id)
- &lt;parts>/shard/check.yml:
  - id: bare, check_id(job_id)
  - name: quoted, f"{name} shards"
  - image: quoted
  - steps: raw
  - needs: json.dumps(job_ids(config, job_id))
  - shards: bare decimal
  - collect: quoted
  - folder: quoted
  - report: quoted
- &lt;parts>/shard/group.yml: jobs, raw.
- &lt;parts>/shard/gate.txt: check, a bare job id.
- &lt;parts>/shard/runner/&lt;runner>-collect.txt and &lt;runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.

C. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:
- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]
- It behaves as today, and the placeholder values of its parts gain "shard-gate": ShardJobRender().gate(config, parts, checks or []).

D. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.
- render:
  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.
  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).
  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.
  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.
  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.
  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.
- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]
  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.
  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).

E. Templates, per host in src/hscaffold/conf/templates/adapter/git/&lt;host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):
- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.
- Only Bitbucket has shard/group.yml, its parallel block.
- Only GitHub has shard/gate.txt: a one-line condition, starting with " && ", that needs.{{ check }}.result is 'success'.
- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.
- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.
- pytest-run.txt is the command the selected ids are appended to: {{ command }}.
- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.
- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.
- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.

F. The two inline programs, with the same text on every host.

Each is a Python 3 program:
- It sits between a line ending with python3 - &lt;&lt;'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).
- It holds no {{ }} placeholder and uses the standard library only.
- It reads only environment variables, which its part sets from the placeholders.

Shard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.
- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.
- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.
- It writes them, one per line, to &lt;report>-&lt;index>.txt in the directory it started in.
- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.
- A shard with no id writes an empty report, runs nothing and exits 0.

Check program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.
- It collects the whole suite as the shard program does.
- It reads &lt;report>-&lt;i>.txt, for i from 1 to count, in its working directory.
- It prints one line per problem, sorted:
  - "Missed: &lt;id>": collected, and in no report.
  - "Twice: &lt;id>": in two reports or more.
  - "Unknown: &lt;id>": in a report, and not collected.
  - "No report: &lt;file name>".
- It exits 1 when there is a problem.
- Otherwise it prints "Every one of the &lt;n> tests ran in exactly one shard." and exits 0.

### <a id="k12"></a>K12: Document git.test-shards in the configuration page and the config models README

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K06](#k06) | none |

**Files** (only this task may change them in its wave):

- `docs/technical/configuration.md`
- `src/hscaffold/model/core/config/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` prints nothing, and the git section of `docs/technical/configuration.md` lists `test-shards` with its default and its rule.

**Brief:**

Document the Proposed key `git.test-shards`, whose model is `GitConfig` in `src/hscaffold/model/core/config/git/config.py`.

- **`docs/technical/configuration.md`, git section.** Add a row for the key, in the style of the section's other keys. Give:
  - its default, 1, and that leaving it out or setting 1 gives today's pipeline byte for byte;
  - its rule, a whole number of at least 1, refused with `SEGitConfigInvalidTestShards`;
  - that it is left out of a written `harness.yaml` while it is 1;
  - what it does above 1: the test step of each language pack runs in that number of parallel jobs, a check compares what the shards ran with the whole suite, and the automerge gate waits for every shard and the check;
  - that it is Proposed, waiting for the owner's confirmation.
- **`src/hscaffold/model/core/config/README.md`.** Update it where it describes `GitConfig` and its fields, in the shape the `readme` skill gives (`.claude/skills/readme/`). Do not draw or touch any `.graphify/` folder.

Specifications:
- REQ-T03-10 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md).
- D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Write plain British English, with no em dash.

### <a id="k11"></a>K11: Wire the shards into PipelineRender and the automerge gate

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K03](#k03), [K04](#k04), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/generation/pipeline/render.py`
- `src/hscaffold/module/setup/generation/pipeline/automerge/automerge.py`

**Changes for its callers:** `hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender.jobs`

**Done when:** `uv run pytest tests/extension/adapter/git/pipeline -n 2`, `uv run pytest tests/extension/adapter/git/rebase -n 2` and `uv run pytest tests/module/setup/generation/pipeline -n 2` pass, the byte-for-byte fixtures included, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Wire `ShardJobRender` into the pipeline render, as parts C and D of the pinned interface say.

1. **`automerge.py`.**
   - `AutomergeJobRender.jobs` gains `checks: Optional[List[str]] = None`.
   - `_values` gains the `shard-gate` value, `ShardJobRender().gate(config, parts, checks or [])`, so GitHub's `automerge.yml` placeholder is filled. It is "" with one shard.
   - Update the docstrings.
2. **`render.py`.**
   - In `_jobs`, when `ShardJobRender().enabled(config)` is True, each pack folder job whose steps have a runner on the host is handled as follows:
     - Fill the pack job from `once(steps)`.
     - Build the repeated lines: the job's tool set-ups (`_tools`, `_image`, `_setups`) then the `step.yml` of each `repeated(steps)` step, filled as `_job` fills its steps. Extract a private helper for that, rather than copying code.
     - Append `jobs(...)`, then `check(...)`. Pass the pack's display name, the chosen image, those lines, `_folder_of(folder, test_step)`, the test step and the runner.
   - A pack with a test step and no runner keeps today's job, and a WARNING is logged.
   - Collect the check ids, and pass them through `_pull_jobs` to `AutomergeJobRender.jobs(..., checks=...)`.
   - Add the public `shard_lacks(config)`, modelled on `rebase_lack`: one `ShardJobRender().lack(host, pack)` per pack with a test step and no runner on the host, where host is `DISPLAY_NAME` or else `ID`. It gives an empty list with one shard or when the host gives no pipeline.
   - With the key absent or 1, no new code path may change one byte of the output.
   - Keep "a host differs only by its templates": no branch on a host's name.
   - Async after sync, the two banners, docstrings and logging as `AGENT.md` says.

Importers of the changed `AutomergeJobRender.jobs`: `render.py` (this task) and `tests/module/setup/generation/pipeline/automerge/test_automerge.py` (task K04). The new parameter is optional, so other callers stay valid.

Specifications:
- REQ-T03-10, criteria 1 to 6 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md).
- REQ-T03-06 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).
- D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).
- The git-host interface (docs/technical/interfaces/git-host.md).

Interface (the tests and the code meet on it): Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.

A. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:
- TEST_SHARDS_MIN: ClassVar[int] = 1
- test_shards: int = Field(default=1, description="The number of parallel jobs the test step of each language pack runs in."). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.
- @field_validator("test_shards", mode="before") def validate_test_shards(cls, value: JsonValue) -> int
  - None gives 1.
  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.
  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards("Invalid git.test-shards: {value!r}.", "Give a whole number of at least 1.").
  - There is no upper bound.
- The existing serialize_without_absent_pipeline also pops "test-shards" and "test_shards" while test_shards == 1, so a harness.yaml without the key is written back unchanged.
- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.

B. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.

ClassVars:
- SHARD_FOLDER: ClassVar[str] = "shard"
- JOB_PART: ClassVar[str] = "job.yml"
- CHECK_PART: ClassVar[str] = "check.yml"
- GROUP_PART: ClassVar[str] = "group.yml"
- GATE_PART: ClassVar[str] = "gate.txt"
- RUNNER_FOLDER: ClassVar[str] = "runner"
- COLLECT_SUFFIX: ClassVar[str] = "-collect.txt"
- RUN_SUFFIX: ClassVar[str] = "-run.txt"
- SPLIT_STEP: ClassVar[str] = "test", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums
- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = ("install",)
- REPORT_PREFIX: ClassVar[str] = "test-shard"
- LACK_OPERATION: ClassVar[str] = "test-shards"

Methods:
- def __init__(self, logger: Optional[Logger] = None) -> None
- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.
- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.
- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.
- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.
- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.
- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]
  - Gives the first argument of the test step, in order, for which both &lt;parts>/shard/runner/&lt;argument>-collect.txt and &lt;parts>/shard/runner/&lt;argument>-run.txt exist.
  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.
  - Gives None when there is no test step or no such argument.
- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f"{job_id}-shard-{i}" for i from 1 to count(config)].
- def check_id(self, job_id: str) -> str: gives f"{job_id}-shards".
- def report(self, job_id: str) -> str: gives f"test-shard-{job_id}" (REPORT_PREFIX, then the job id).
- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]
  - Fills &lt;parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.
  - When &lt;parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.
- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills &lt;parts>/shard/check.yml and gives it with no trailing line feed.
- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str
  - Gives "" when enabled(config) is False, when checks is empty, or when &lt;parts>/shard/gate.txt does not exist.
  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.
- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation
  - operation is LACK_OPERATION; reason is f"The language pack {pack} cannot split its tests on {host}."; instead is "Its test step runs in one job."; off is False.
  - Logs a WARNING.

Arguments of jobs and check:
- name: the pack's display name, unquoted.
- image: the image text the pipeline render chose, unquoted, empty when the host has none.
- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.
- folder: the POSIX folder the test step runs in, "." at the root.
- step: the test step.
- runner: the value runner gave.

Placeholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.
- &lt;parts>/shard/job.yml:
  - id: bare, f"{job_id}-shard-{i}"
  - name: quoted, f"{name} (shard {i} of {count})"
  - image: quoted
  - steps: raw, the lines joined by line feeds
  - index: bare decimal i
  - shards: bare decimal count
  - collect: quoted, the runner's collect part filled
  - run: quoted, the runner's run part filled
  - folder: quoted
  - report: quoted, report(job_id)
- &lt;parts>/shard/check.yml:
  - id: bare, check_id(job_id)
  - name: quoted, f"{name} shards"
  - image: quoted
  - steps: raw
  - needs: json.dumps(job_ids(config, job_id))
  - shards: bare decimal
  - collect: quoted
  - folder: quoted
  - report: quoted
- &lt;parts>/shard/group.yml: jobs, raw.
- &lt;parts>/shard/gate.txt: check, a bare job id.
- &lt;parts>/shard/runner/&lt;runner>-collect.txt and &lt;runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.

C. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:
- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]
- It behaves as today, and the placeholder values of its parts gain "shard-gate": ShardJobRender().gate(config, parts, checks or []).

D. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.
- render:
  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.
  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).
  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.
  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.
  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.
  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.
- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]
  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.
  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).

E. Templates, per host in src/hscaffold/conf/templates/adapter/git/&lt;host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):
- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.
- Only Bitbucket has shard/group.yml, its parallel block.
- Only GitHub has shard/gate.txt: a one-line condition, starting with " && ", that needs.{{ check }}.result is 'success'.
- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.
- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.
- pytest-run.txt is the command the selected ids are appended to: {{ command }}.
- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.
- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.
- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.

F. The two inline programs, with the same text on every host.

Each is a Python 3 program:
- It sits between a line ending with python3 - &lt;&lt;'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).
- It holds no {{ }} placeholder and uses the standard library only.
- It reads only environment variables, which its part sets from the placeholders.

Shard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.
- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.
- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.
- It writes them, one per line, to &lt;report>-&lt;index>.txt in the directory it started in.
- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.
- A shard with no id writes an empty report, runs nothing and exits 0.

Check program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.
- It collects the whole suite as the shard program does.
- It reads &lt;report>-&lt;i>.txt, for i from 1 to count, in its working directory.
- It prints one line per problem, sorted:
  - "Missed: &lt;id>": collected, and in no report.
  - "Twice: &lt;id>": in two reports or more.
  - "Unknown: &lt;id>": in a report, and not collected.
  - "No report: &lt;file name>".
- It exits 1 when there is a problem.
- Otherwise it prints "Every one of the &lt;n> tests ran in exactly one shard." and exits 0.

### <a id="k13"></a>K13: Document the shard parts and ShardJobRender in the conf and setup READMEs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K11](#k11) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/README.md`
- `src/hscaffold/module/setup/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/setup` print nothing.

**Brief:**

Update two READMEs for the sharded test job, in the shape the `readme` skill gives (`.claude/skills/readme/`). Do not draw or touch any `.graphify/` folder.

1. **`src/hscaffold/conf/README.md`.** Its table of the pipeline parts lists `ci.yml`, `job.yml`, `step.yml` and the rest. Add:
   - the shard parts of each host in `conf/templates/adapter/git/<host>/pipeline/shard/`: `job.yml`, `check.yml`, `runner/pytest-collect.txt` and `runner/pytest-run.txt`, plus Bitbucket's `group.yml` and GitHub's `gate.txt`;
   - the new `shard-gate` placeholder of GitHub's `automerge.yml`;
   - for each part, where it is used, its placeholders, and what it holds, as the table does today;
   - a sentence saying a runner with no parts on a host keeps one test job.
2. **`src/hscaffold/module/setup/README.md`.** Where it explains `PipelineRender` and `AutomergeJobRender`, add how `ShardJobRender` (`generation/pipeline/shard/shard.py`) works:
   - The key `git.test-shards`: with 1, nothing changes.
   - The test step is split; the install step is repeated in each shard; the other steps run once.
   - There are N shard jobs and one check job per split pack folder.
   - The check compares what the shards ran with a collection of the whole suite.
   - The gate of each host waits for every shard and the check.
   - `PipelineRender.shard_lacks` and a WARNING report a pack that cannot split.
   - Add a short Mermaid diagram of that flow.

Specifications:
- REQ-T03-10 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md).
- REQ-T03-06 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md).
- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).
- D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).

Write plain British English, with no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the git.test-shards key of GitConfig",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/git/test_config.py"
    ],
    "brief": "Write the tests of the new `test_shards` field of `GitConfig` (key `git.test-shards`), in the existing `TestGitConfig` class of `tests/model/core/config/git/test_config.py`. Read the file first and extend its six model tests (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`) rather than adding a second class.\n\nCover these cases:\n- The default is 1.\n- `None` becomes 1.\n- 1 and 5 are accepted.\n- 0, -1, `True`, `False`, 2.5, \"3\" and \"\" each raise `SEGitConfigInvalidTestShards`, imported from `hscaffold.model.core.config.git.exception`. Use `pytest.raises` with that exact class, and use `pytest.mark.parametrize` for the bad values.\n- A dump with `by_alias=True` holds no `test-shards` key while the value is 1, and holds `test-shards: 3` when it is 3.\n- A `git` section loaded without the key is dumped back unchanged.\n- There is no upper bound: 1000 is accepted.\n\nSpecifications:\n- REQ-T03-10, criterion 1 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md).\n- D47, a project without the key keeps today's behaviour (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n- The configuration page's git section (docs/technical/configuration.md).\n\nTests import only the names of the pinned interface. An import of `SEGitConfigInvalidTestShards`, which is not written yet, is the only collection error expected (TKT-4). Tests run on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md).\n\nInterface (the tests and the code meet on it): Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.\n\nA. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:\n- TEST_SHARDS_MIN: ClassVar[int] = 1\n- test_shards: int = Field(default=1, description=\"The number of parallel jobs the test step of each language pack runs in.\"). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.\n- @field_validator(\"test_shards\", mode=\"before\") def validate_test_shards(cls, value: JsonValue) -> int\n  - None gives 1.\n  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.\n  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards(\"Invalid git.test-shards: {value!r}.\", \"Give a whole number of at least 1.\").\n  - There is no upper bound.\n- The existing serialize_without_absent_pipeline also pops \"test-shards\" and \"test_shards\" while test_shards == 1, so a harness.yaml without the key is written back unchanged.\n- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.\n\nB. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.\n\nClassVars:\n- SHARD_FOLDER: ClassVar[str] = \"shard\"\n- JOB_PART: ClassVar[str] = \"job.yml\"\n- CHECK_PART: ClassVar[str] = \"check.yml\"\n- GROUP_PART: ClassVar[str] = \"group.yml\"\n- GATE_PART: ClassVar[str] = \"gate.txt\"\n- RUNNER_FOLDER: ClassVar[str] = \"runner\"\n- COLLECT_SUFFIX: ClassVar[str] = \"-collect.txt\"\n- RUN_SUFFIX: ClassVar[str] = \"-run.txt\"\n- SPLIT_STEP: ClassVar[str] = \"test\", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums\n- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = (\"install\",)\n- REPORT_PREFIX: ClassVar[str] = \"test-shard\"\n- LACK_OPERATION: ClassVar[str] = \"test-shards\"\n\nMethods:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.\n- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.\n- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.\n- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.\n- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.\n- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]\n  - Gives the first argument of the test step, in order, for which both <parts>/shard/runner/<argument>-collect.txt and <parts>/shard/runner/<argument>-run.txt exist.\n  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.\n  - Gives None when there is no test step or no such argument.\n- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f\"{job_id}-shard-{i}\" for i from 1 to count(config)].\n- def check_id(self, job_id: str) -> str: gives f\"{job_id}-shards\".\n- def report(self, job_id: str) -> str: gives f\"test-shard-{job_id}\" (REPORT_PREFIX, then the job id).\n- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]\n  - Fills <parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.\n  - When <parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.\n- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills <parts>/shard/check.yml and gives it with no trailing line feed.\n- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str\n  - Gives \"\" when enabled(config) is False, when checks is empty, or when <parts>/shard/gate.txt does not exist.\n  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.\n- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation\n  - operation is LACK_OPERATION; reason is f\"The language pack {pack} cannot split its tests on {host}.\"; instead is \"Its test step runs in one job.\"; off is False.\n  - Logs a WARNING.\n\nArguments of jobs and check:\n- name: the pack's display name, unquoted.\n- image: the image text the pipeline render chose, unquoted, empty when the host has none.\n- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.\n- folder: the POSIX folder the test step runs in, \".\" at the root.\n- step: the test step.\n- runner: the value runner gave.\n\nPlaceholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.\n- <parts>/shard/job.yml:\n  - id: bare, f\"{job_id}-shard-{i}\"\n  - name: quoted, f\"{name} (shard {i} of {count})\"\n  - image: quoted\n  - steps: raw, the lines joined by line feeds\n  - index: bare decimal i\n  - shards: bare decimal count\n  - collect: quoted, the runner's collect part filled\n  - run: quoted, the runner's run part filled\n  - folder: quoted\n  - report: quoted, report(job_id)\n- <parts>/shard/check.yml:\n  - id: bare, check_id(job_id)\n  - name: quoted, f\"{name} shards\"\n  - image: quoted\n  - steps: raw\n  - needs: json.dumps(job_ids(config, job_id))\n  - shards: bare decimal\n  - collect: quoted\n  - folder: quoted\n  - report: quoted\n- <parts>/shard/group.yml: jobs, raw.\n- <parts>/shard/gate.txt: check, a bare job id.\n- <parts>/shard/runner/<runner>-collect.txt and <runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.\n\nC. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:\n- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]\n- It behaves as today, and the placeholder values of its parts gain \"shard-gate\": ShardJobRender().gate(config, parts, checks or []).\n\nD. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.\n- render:\n  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.\n  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).\n  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.\n  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.\n  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.\n  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.\n- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]\n  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.\n  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).\n\nE. Templates, per host in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):\n- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.\n- Only Bitbucket has shard/group.yml, its parallel block.\n- Only GitHub has shard/gate.txt: a one-line condition, starting with \" && \", that needs.{{ check }}.result is 'success'.\n- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.\n- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.\n- pytest-run.txt is the command the selected ids are appended to: {{ command }}.\n- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.\n- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.\n- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.\n\nF. The two inline programs, with the same text on every host.\n\nEach is a Python 3 program:\n- It sits between a line ending with python3 - <<'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).\n- It holds no {{ }} placeholder and uses the standard library only.\n- It reads only environment variables, which its part sets from the placeholders.\n\nShard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.\n- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.\n- It writes them, one per line, to <report>-<index>.txt in the directory it started in.\n- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.\n- A shard with no id writes an empty report, runs nothing and exits 0.\n\nCheck program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It collects the whole suite as the shard program does.\n- It reads <report>-<i>.txt, for i from 1 to count, in its working directory.\n- It prints one line per problem, sorted:\n  - \"Missed: <id>\": collected, and in no report.\n  - \"Twice: <id>\": in two reports or more.\n  - \"Unknown: <id>\": in a report, and not collected.\n  - \"No report: <file name>\".\n- It exits 1 when there is a problem.\n- Otherwise it prints \"Every one of the <n> tests ran in exactly one shard.\" and exits 0.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/model/core/config/git/test_config.py` loads the file, with no error but the import of the pinned `SEGitConfigInvalidTestShards`, and the new cases fail only because `test_shards` does not exist yet.",
    "interface": "Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.\n\nA. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:\n- TEST_SHARDS_MIN: ClassVar[int] = 1\n- test_shards: int = Field(default=1, description=\"The number of parallel jobs the test step of each language pack runs in.\"). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.\n- @field_validator(\"test_shards\", mode=\"before\") def validate_test_shards(cls, value: JsonValue) -> int\n  - None gives 1.\n  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.\n  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards(\"Invalid git.test-shards: {value!r}.\", \"Give a whole number of at least 1.\").\n  - There is no upper bound.\n- The existing serialize_without_absent_pipeline also pops \"test-shards\" and \"test_shards\" while test_shards == 1, so a harness.yaml without the key is written back unchanged.\n- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.\n\nB. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.\n\nClassVars:\n- SHARD_FOLDER: ClassVar[str] = \"shard\"\n- JOB_PART: ClassVar[str] = \"job.yml\"\n- CHECK_PART: ClassVar[str] = \"check.yml\"\n- GROUP_PART: ClassVar[str] = \"group.yml\"\n- GATE_PART: ClassVar[str] = \"gate.txt\"\n- RUNNER_FOLDER: ClassVar[str] = \"runner\"\n- COLLECT_SUFFIX: ClassVar[str] = \"-collect.txt\"\n- RUN_SUFFIX: ClassVar[str] = \"-run.txt\"\n- SPLIT_STEP: ClassVar[str] = \"test\", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums\n- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = (\"install\",)\n- REPORT_PREFIX: ClassVar[str] = \"test-shard\"\n- LACK_OPERATION: ClassVar[str] = \"test-shards\"\n\nMethods:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.\n- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.\n- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.\n- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.\n- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.\n- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]\n  - Gives the first argument of the test step, in order, for which both <parts>/shard/runner/<argument>-collect.txt and <parts>/shard/runner/<argument>-run.txt exist.\n  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.\n  - Gives None when there is no test step or no such argument.\n- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f\"{job_id}-shard-{i}\" for i from 1 to count(config)].\n- def check_id(self, job_id: str) -> str: gives f\"{job_id}-shards\".\n- def report(self, job_id: str) -> str: gives f\"test-shard-{job_id}\" (REPORT_PREFIX, then the job id).\n- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]\n  - Fills <parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.\n  - When <parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.\n- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills <parts>/shard/check.yml and gives it with no trailing line feed.\n- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str\n  - Gives \"\" when enabled(config) is False, when checks is empty, or when <parts>/shard/gate.txt does not exist.\n  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.\n- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation\n  - operation is LACK_OPERATION; reason is f\"The language pack {pack} cannot split its tests on {host}.\"; instead is \"Its test step runs in one job.\"; off is False.\n  - Logs a WARNING.\n\nArguments of jobs and check:\n- name: the pack's display name, unquoted.\n- image: the image text the pipeline render chose, unquoted, empty when the host has none.\n- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.\n- folder: the POSIX folder the test step runs in, \".\" at the root.\n- step: the test step.\n- runner: the value runner gave.\n\nPlaceholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.\n- <parts>/shard/job.yml:\n  - id: bare, f\"{job_id}-shard-{i}\"\n  - name: quoted, f\"{name} (shard {i} of {count})\"\n  - image: quoted\n  - steps: raw, the lines joined by line feeds\n  - index: bare decimal i\n  - shards: bare decimal count\n  - collect: quoted, the runner's collect part filled\n  - run: quoted, the runner's run part filled\n  - folder: quoted\n  - report: quoted, report(job_id)\n- <parts>/shard/check.yml:\n  - id: bare, check_id(job_id)\n  - name: quoted, f\"{name} shards\"\n  - image: quoted\n  - steps: raw\n  - needs: json.dumps(job_ids(config, job_id))\n  - shards: bare decimal\n  - collect: quoted\n  - folder: quoted\n  - report: quoted\n- <parts>/shard/group.yml: jobs, raw.\n- <parts>/shard/gate.txt: check, a bare job id.\n- <parts>/shard/runner/<runner>-collect.txt and <runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.\n\nC. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:\n- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]\n- It behaves as today, and the placeholder values of its parts gain \"shard-gate\": ShardJobRender().gate(config, parts, checks or []).\n\nD. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.\n- render:\n  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.\n  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).\n  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.\n  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.\n  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.\n  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.\n- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]\n  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.\n  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).\n\nE. Templates, per host in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):\n- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.\n- Only Bitbucket has shard/group.yml, its parallel block.\n- Only GitHub has shard/gate.txt: a one-line condition, starting with \" && \", that needs.{{ check }}.result is 'success'.\n- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.\n- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.\n- pytest-run.txt is the command the selected ids are appended to: {{ command }}.\n- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.\n- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.\n- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.\n\nF. The two inline programs, with the same text on every host.\n\nEach is a Python 3 program:\n- It sits between a line ending with python3 - <<'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).\n- It holds no {{ }} placeholder and uses the standard library only.\n- It reads only environment variables, which its part sets from the placeholders.\n\nShard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.\n- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.\n- It writes them, one per line, to <report>-<index>.txt in the directory it started in.\n- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.\n- A shard with no id writes an empty report, runs nothing and exits 0.\n\nCheck program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It collects the whole suite as the shard program does.\n- It reads <report>-<i>.txt, for i from 1 to count, in its working directory.\n- It prints one line per problem, sorted:\n  - \"Missed: <id>\": collected, and in no report.\n  - \"Twice: <id>\": in two reports or more.\n  - \"Unknown: <id>\": in a report, and not collected.\n  - \"No report: <file name>\".\n- It exits 1 when there is a problem.\n- Otherwise it prints \"Every one of the <n> tests ran in exactly one shard.\" and exits 0.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of ShardJobRender",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/setup/generation/pipeline/shard/test_shard.py"
    ],
    "brief": "Write `tests/module/setup/generation/pipeline/shard/test_shard.py`, with one `TestShardJobRender` class for the new `ShardJobRender` of the pinned interface (part B). Name the tests as sentences.\n\nBuild each `parts` folder in `tmp_path`, holding the small parts each test needs under `shard/` and `shard/runner/`, with the placeholders the interface names. Build `CiStep` instances directly (`hscaffold.model.extension.pack.ci.step.step.CiStep`). Build `HarnessConfig` as `config_of` does in `tests/extension/adapter/git/pipeline/test_syntax.py`, with `git.test-shards` set.\n\nCover these behaviours:\n- `count` and `enabled` read 1, no key and 3.\n- `test_step` gives the step named `test`, or None.\n- `once` drops only the test step.\n- `repeated` keeps only `install`, in order.\n- `runner` gives `pytest` for `[\"uv\", \"run\", \"pytest\"]` when both runner parts exist. It gives None when one part is missing, when there is no test step, or when the command runs no known runner (`[\"make\", \"test\"]`). An argument holding `/` or upper case is skipped.\n- `job_ids`, `check_id` and `report` give the pinned strings.\n- `jobs` fills `shard/job.yml` once per shard, with each placeholder value quoted as pinned. Check the name `Python (shard 2 of 3)`, the bare index and shards, collect and run filled from the runner parts with `shlex.join(step.arguments)`, and no trailing line feed.\n- With a `shard/group.yml`, `jobs` gives one text, the group filled with the shard jobs.\n- `check` fills `shard/check.yml`, with `needs` as the JSON list of the shard ids.\n- `gate` gives \"\" with 1 shard, with no checks or with no `gate.txt`. Otherwise it gives the part filled once per check, joined with no separator.\n- `lack` gives a `Degradation` with operation `test-shards` that names the pack and the host, and logs a WARNING (`caplog`).\n\nSpecifications:\n- REQ-T03-10, criteria 2 and 5 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md).\n- REQ-T05-07, a lack is reported and never silent (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).\n- REQ-T03-06, the templates live beside the adapter (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md).\n\nThe class under test is named `ShardJobRender` on purpose, so pytest never collects it. Tests run on Windows, macOS and Linux: build paths with `pathlib`. The only collection error expected is the import of the pinned module, which is not written yet (TKT-4).\n\nInterface (the tests and the code meet on it): Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.\n\nA. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:\n- TEST_SHARDS_MIN: ClassVar[int] = 1\n- test_shards: int = Field(default=1, description=\"The number of parallel jobs the test step of each language pack runs in.\"). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.\n- @field_validator(\"test_shards\", mode=\"before\") def validate_test_shards(cls, value: JsonValue) -> int\n  - None gives 1.\n  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.\n  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards(\"Invalid git.test-shards: {value!r}.\", \"Give a whole number of at least 1.\").\n  - There is no upper bound.\n- The existing serialize_without_absent_pipeline also pops \"test-shards\" and \"test_shards\" while test_shards == 1, so a harness.yaml without the key is written back unchanged.\n- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.\n\nB. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.\n\nClassVars:\n- SHARD_FOLDER: ClassVar[str] = \"shard\"\n- JOB_PART: ClassVar[str] = \"job.yml\"\n- CHECK_PART: ClassVar[str] = \"check.yml\"\n- GROUP_PART: ClassVar[str] = \"group.yml\"\n- GATE_PART: ClassVar[str] = \"gate.txt\"\n- RUNNER_FOLDER: ClassVar[str] = \"runner\"\n- COLLECT_SUFFIX: ClassVar[str] = \"-collect.txt\"\n- RUN_SUFFIX: ClassVar[str] = \"-run.txt\"\n- SPLIT_STEP: ClassVar[str] = \"test\", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums\n- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = (\"install\",)\n- REPORT_PREFIX: ClassVar[str] = \"test-shard\"\n- LACK_OPERATION: ClassVar[str] = \"test-shards\"\n\nMethods:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.\n- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.\n- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.\n- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.\n- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.\n- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]\n  - Gives the first argument of the test step, in order, for which both <parts>/shard/runner/<argument>-collect.txt and <parts>/shard/runner/<argument>-run.txt exist.\n  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.\n  - Gives None when there is no test step or no such argument.\n- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f\"{job_id}-shard-{i}\" for i from 1 to count(config)].\n- def check_id(self, job_id: str) -> str: gives f\"{job_id}-shards\".\n- def report(self, job_id: str) -> str: gives f\"test-shard-{job_id}\" (REPORT_PREFIX, then the job id).\n- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]\n  - Fills <parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.\n  - When <parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.\n- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills <parts>/shard/check.yml and gives it with no trailing line feed.\n- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str\n  - Gives \"\" when enabled(config) is False, when checks is empty, or when <parts>/shard/gate.txt does not exist.\n  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.\n- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation\n  - operation is LACK_OPERATION; reason is f\"The language pack {pack} cannot split its tests on {host}.\"; instead is \"Its test step runs in one job.\"; off is False.\n  - Logs a WARNING.\n\nArguments of jobs and check:\n- name: the pack's display name, unquoted.\n- image: the image text the pipeline render chose, unquoted, empty when the host has none.\n- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.\n- folder: the POSIX folder the test step runs in, \".\" at the root.\n- step: the test step.\n- runner: the value runner gave.\n\nPlaceholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.\n- <parts>/shard/job.yml:\n  - id: bare, f\"{job_id}-shard-{i}\"\n  - name: quoted, f\"{name} (shard {i} of {count})\"\n  - image: quoted\n  - steps: raw, the lines joined by line feeds\n  - index: bare decimal i\n  - shards: bare decimal count\n  - collect: quoted, the runner's collect part filled\n  - run: quoted, the runner's run part filled\n  - folder: quoted\n  - report: quoted, report(job_id)\n- <parts>/shard/check.yml:\n  - id: bare, check_id(job_id)\n  - name: quoted, f\"{name} shards\"\n  - image: quoted\n  - steps: raw\n  - needs: json.dumps(job_ids(config, job_id))\n  - shards: bare decimal\n  - collect: quoted\n  - folder: quoted\n  - report: quoted\n- <parts>/shard/group.yml: jobs, raw.\n- <parts>/shard/gate.txt: check, a bare job id.\n- <parts>/shard/runner/<runner>-collect.txt and <runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.\n\nC. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:\n- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]\n- It behaves as today, and the placeholder values of its parts gain \"shard-gate\": ShardJobRender().gate(config, parts, checks or []).\n\nD. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.\n- render:\n  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.\n  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).\n  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.\n  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.\n  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.\n  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.\n- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]\n  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.\n  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).\n\nE. Templates, per host in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):\n- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.\n- Only Bitbucket has shard/group.yml, its parallel block.\n- Only GitHub has shard/gate.txt: a one-line condition, starting with \" && \", that needs.{{ check }}.result is 'success'.\n- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.\n- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.\n- pytest-run.txt is the command the selected ids are appended to: {{ command }}.\n- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.\n- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.\n- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.\n\nF. The two inline programs, with the same text on every host.\n\nEach is a Python 3 program:\n- It sits between a line ending with python3 - <<'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).\n- It holds no {{ }} placeholder and uses the standard library only.\n- It reads only environment variables, which its part sets from the placeholders.\n\nShard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.\n- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.\n- It writes them, one per line, to <report>-<index>.txt in the directory it started in.\n- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.\n- A shard with no id writes an empty report, runs nothing and exits 0.\n\nCheck program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It collects the whole suite as the shard program does.\n- It reads <report>-<i>.txt, for i from 1 to count, in its working directory.\n- It prints one line per problem, sorted:\n  - \"Missed: <id>\": collected, and in no report.\n  - \"Twice: <id>\": in two reports or more.\n  - \"Unknown: <id>\": in a report, and not collected.\n  - \"No report: <file name>\".\n- It exits 1 when there is a problem.\n- Otherwise it prints \"Every one of the <n> tests ran in exactly one shard.\" and exits 0.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/setup/generation/pipeline/shard/test_shard.py` loads the file, with no error but the import of the pinned `hscaffold.module.setup.generation.pipeline.shard.shard`.",
    "interface": "Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.\n\nA. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:\n- TEST_SHARDS_MIN: ClassVar[int] = 1\n- test_shards: int = Field(default=1, description=\"The number of parallel jobs the test step of each language pack runs in.\"). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.\n- @field_validator(\"test_shards\", mode=\"before\") def validate_test_shards(cls, value: JsonValue) -> int\n  - None gives 1.\n  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.\n  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards(\"Invalid git.test-shards: {value!r}.\", \"Give a whole number of at least 1.\").\n  - There is no upper bound.\n- The existing serialize_without_absent_pipeline also pops \"test-shards\" and \"test_shards\" while test_shards == 1, so a harness.yaml without the key is written back unchanged.\n- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.\n\nB. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.\n\nClassVars:\n- SHARD_FOLDER: ClassVar[str] = \"shard\"\n- JOB_PART: ClassVar[str] = \"job.yml\"\n- CHECK_PART: ClassVar[str] = \"check.yml\"\n- GROUP_PART: ClassVar[str] = \"group.yml\"\n- GATE_PART: ClassVar[str] = \"gate.txt\"\n- RUNNER_FOLDER: ClassVar[str] = \"runner\"\n- COLLECT_SUFFIX: ClassVar[str] = \"-collect.txt\"\n- RUN_SUFFIX: ClassVar[str] = \"-run.txt\"\n- SPLIT_STEP: ClassVar[str] = \"test\", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums\n- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = (\"install\",)\n- REPORT_PREFIX: ClassVar[str] = \"test-shard\"\n- LACK_OPERATION: ClassVar[str] = \"test-shards\"\n\nMethods:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.\n- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.\n- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.\n- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.\n- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.\n- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]\n  - Gives the first argument of the test step, in order, for which both <parts>/shard/runner/<argument>-collect.txt and <parts>/shard/runner/<argument>-run.txt exist.\n  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.\n  - Gives None when there is no test step or no such argument.\n- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f\"{job_id}-shard-{i}\" for i from 1 to count(config)].\n- def check_id(self, job_id: str) -> str: gives f\"{job_id}-shards\".\n- def report(self, job_id: str) -> str: gives f\"test-shard-{job_id}\" (REPORT_PREFIX, then the job id).\n- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]\n  - Fills <parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.\n  - When <parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.\n- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills <parts>/shard/check.yml and gives it with no trailing line feed.\n- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str\n  - Gives \"\" when enabled(config) is False, when checks is empty, or when <parts>/shard/gate.txt does not exist.\n  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.\n- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation\n  - operation is LACK_OPERATION; reason is f\"The language pack {pack} cannot split its tests on {host}.\"; instead is \"Its test step runs in one job.\"; off is False.\n  - Logs a WARNING.\n\nArguments of jobs and check:\n- name: the pack's display name, unquoted.\n- image: the image text the pipeline render chose, unquoted, empty when the host has none.\n- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.\n- folder: the POSIX folder the test step runs in, \".\" at the root.\n- step: the test step.\n- runner: the value runner gave.\n\nPlaceholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.\n- <parts>/shard/job.yml:\n  - id: bare, f\"{job_id}-shard-{i}\"\n  - name: quoted, f\"{name} (shard {i} of {count})\"\n  - image: quoted\n  - steps: raw, the lines joined by line feeds\n  - index: bare decimal i\n  - shards: bare decimal count\n  - collect: quoted, the runner's collect part filled\n  - run: quoted, the runner's run part filled\n  - folder: quoted\n  - report: quoted, report(job_id)\n- <parts>/shard/check.yml:\n  - id: bare, check_id(job_id)\n  - name: quoted, f\"{name} shards\"\n  - image: quoted\n  - steps: raw\n  - needs: json.dumps(job_ids(config, job_id))\n  - shards: bare decimal\n  - collect: quoted\n  - folder: quoted\n  - report: quoted\n- <parts>/shard/group.yml: jobs, raw.\n- <parts>/shard/gate.txt: check, a bare job id.\n- <parts>/shard/runner/<runner>-collect.txt and <runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.\n\nC. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:\n- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]\n- It behaves as today, and the placeholder values of its parts gain \"shard-gate\": ShardJobRender().gate(config, parts, checks or []).\n\nD. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.\n- render:\n  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.\n  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).\n  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.\n  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.\n  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.\n  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.\n- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]\n  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.\n  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).\n\nE. Templates, per host in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):\n- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.\n- Only Bitbucket has shard/group.yml, its parallel block.\n- Only GitHub has shard/gate.txt: a one-line condition, starting with \" && \", that needs.{{ check }}.result is 'success'.\n- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.\n- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.\n- pytest-run.txt is the command the selected ids are appended to: {{ command }}.\n- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.\n- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.\n- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.\n\nF. The two inline programs, with the same text on every host.\n\nEach is a Python 3 program:\n- It sits between a line ending with python3 - <<'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).\n- It holds no {{ }} placeholder and uses the standard library only.\n- It reads only environment variables, which its part sets from the placeholders.\n\nShard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.\n- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.\n- It writes them, one per line, to <report>-<index>.txt in the directory it started in.\n- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.\n- A shard with no id writes an empty report, runs nothing and exits 0.\n\nCheck program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It collects the whole suite as the shard program does.\n- It reads <report>-<i>.txt, for i from 1 to count, in its working directory.\n- It prints one line per problem, sorted:\n  - \"Missed: <id>\": collected, and in no report.\n  - \"Twice: <id>\": in two reports or more.\n  - \"Unknown: <id>\": in a report, and not collected.\n  - \"No report: <file name>\".\n- It exits 1 when there is a problem.\n- Otherwise it prints \"Every one of the <n> tests ran in exactly one shard.\" and exits 0.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: pipelines unchanged without shards, split with shards, valid on each host",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/pipeline/shard/test_unchanged.py",
      "tests/extension/adapter/git/pipeline/shard/test_jobs.py",
      "tests/extension/adapter/git/pipeline/shard/test_syntax.py",
      "tests/extension/adapter/git/pipeline/shard/fixture/github-python.txt",
      "tests/extension/adapter/git/pipeline/shard/fixture/github-typescript.txt",
      "tests/extension/adapter/git/pipeline/shard/fixture/github-both.txt",
      "tests/extension/adapter/git/pipeline/shard/fixture/gitlab-python.txt",
      "tests/extension/adapter/git/pipeline/shard/fixture/gitlab-typescript.txt",
      "tests/extension/adapter/git/pipeline/shard/fixture/gitlab-both.txt",
      "tests/extension/adapter/git/pipeline/shard/fixture/bitbucket-python.txt",
      "tests/extension/adapter/git/pipeline/shard/fixture/bitbucket-typescript.txt",
      "tests/extension/adapter/git/pipeline/shard/fixture/bitbucket-both.txt"
    ],
    "brief": "Write the pipeline tests of REQ-T03-10, criteria 1, 2 and 6 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md), in the new folder `tests/extension/adapter/git/pipeline/shard/`. Follow the style of `tests/extension/adapter/git/pipeline/test_syntax.py`: its `config_of`, the `HostSchema` of `tests/extension/adapter/git/pipeline/host_schema.py`, and `PipelineRender().render`. Each file holds one class, and each file defines its own `config_of` with an optional `shards` argument that sets `git.test-shards`.\n\n1. **Fixtures first.** Before writing any test, capture today's render as fixtures. This worktree still holds today's code, and that is what they must hold. Run a throwaway snippet, never committed, that writes `PipelineRender().render(config_of(host, languages))[0].text` for hosts github, gitlab and bitbucket and languages `[\"python\"]`, `[\"typescript\"]` and `[\"python\", \"typescript\"]`. Write the results to `fixture/<host>-python.txt`, `fixture/<host>-typescript.txt` and `fixture/<host>-both.txt`, UTF-8 with LF line endings.\n2. **`test_unchanged.py`, `TestUnchangedPipeline`, criterion 1.** For every host and language set, the render with no `test-shards` key, and the render with `test-shards: 1`, each equal the fixture byte for byte. On the fixture side only, replace CRLF by LF, so a Windows checkout passes. Also check that plain Git renders nothing with 3 shards.\n3. **`test_jobs.py`, `TestShardedJobs`, criterion 2.** With `test-shards: 3` and Python, on each host, load the YAML and check:\n   - There are three shard jobs with the pinned ids `python-shard-1` to `python-shard-3`, and one check job `python-shards`. On Bitbucket, they are the steps of one `parallel` block, then a step.\n   - Each shard job sets `HSCAFFOLD_SHARD_INDEX` to its own index and `HSCAFFOLD_SHARD_COUNT` to 3.\n   - The pack's own job still holds its lint and typecheck steps once, and no longer holds the test step.\n   - The test command appears only inside the shard and check jobs.\n   - With Python and TypeScript, only the Python job is split.\n   - The number of shards follows the key: test 2 and 4.\n4. **`test_syntax.py`, `TestShardedSyntax`, criterion 6.** The sharded pipeline of each host, with 2 and 4 shards and each language set, has no `HostSchema` problem. `PipelineRender().paths(config)` gives the same paths as without shards, so the file stays the one managed file, with its drift check and overrides (REQ-T03-06). Each rendered `RawFile` keeps the adapter's template and kind.\n\nMore specifications:\n- D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n- The git-host interface (docs/technical/interfaces/git-host.md).\n- The language-pack interface (docs/technical/interfaces/language-pack.md).\n\nThe folder holds at most five Python files; this task writes three of them. Tests run on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md). Use only the pinned interface. Any failure today, other than the missing key, is yours to fix.\n\nInterface (the tests and the code meet on it): Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.\n\nA. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:\n- TEST_SHARDS_MIN: ClassVar[int] = 1\n- test_shards: int = Field(default=1, description=\"The number of parallel jobs the test step of each language pack runs in.\"). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.\n- @field_validator(\"test_shards\", mode=\"before\") def validate_test_shards(cls, value: JsonValue) -> int\n  - None gives 1.\n  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.\n  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards(\"Invalid git.test-shards: {value!r}.\", \"Give a whole number of at least 1.\").\n  - There is no upper bound.\n- The existing serialize_without_absent_pipeline also pops \"test-shards\" and \"test_shards\" while test_shards == 1, so a harness.yaml without the key is written back unchanged.\n- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.\n\nB. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.\n\nClassVars:\n- SHARD_FOLDER: ClassVar[str] = \"shard\"\n- JOB_PART: ClassVar[str] = \"job.yml\"\n- CHECK_PART: ClassVar[str] = \"check.yml\"\n- GROUP_PART: ClassVar[str] = \"group.yml\"\n- GATE_PART: ClassVar[str] = \"gate.txt\"\n- RUNNER_FOLDER: ClassVar[str] = \"runner\"\n- COLLECT_SUFFIX: ClassVar[str] = \"-collect.txt\"\n- RUN_SUFFIX: ClassVar[str] = \"-run.txt\"\n- SPLIT_STEP: ClassVar[str] = \"test\", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums\n- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = (\"install\",)\n- REPORT_PREFIX: ClassVar[str] = \"test-shard\"\n- LACK_OPERATION: ClassVar[str] = \"test-shards\"\n\nMethods:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.\n- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.\n- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.\n- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.\n- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.\n- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]\n  - Gives the first argument of the test step, in order, for which both <parts>/shard/runner/<argument>-collect.txt and <parts>/shard/runner/<argument>-run.txt exist.\n  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.\n  - Gives None when there is no test step or no such argument.\n- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f\"{job_id}-shard-{i}\" for i from 1 to count(config)].\n- def check_id(self, job_id: str) -> str: gives f\"{job_id}-shards\".\n- def report(self, job_id: str) -> str: gives f\"test-shard-{job_id}\" (REPORT_PREFIX, then the job id).\n- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]\n  - Fills <parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.\n  - When <parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.\n- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills <parts>/shard/check.yml and gives it with no trailing line feed.\n- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str\n  - Gives \"\" when enabled(config) is False, when checks is empty, or when <parts>/shard/gate.txt does not exist.\n  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.\n- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation\n  - operation is LACK_OPERATION; reason is f\"The language pack {pack} cannot split its tests on {host}.\"; instead is \"Its test step runs in one job.\"; off is False.\n  - Logs a WARNING.\n\nArguments of jobs and check:\n- name: the pack's display name, unquoted.\n- image: the image text the pipeline render chose, unquoted, empty when the host has none.\n- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.\n- folder: the POSIX folder the test step runs in, \".\" at the root.\n- step: the test step.\n- runner: the value runner gave.\n\nPlaceholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.\n- <parts>/shard/job.yml:\n  - id: bare, f\"{job_id}-shard-{i}\"\n  - name: quoted, f\"{name} (shard {i} of {count})\"\n  - image: quoted\n  - steps: raw, the lines joined by line feeds\n  - index: bare decimal i\n  - shards: bare decimal count\n  - collect: quoted, the runner's collect part filled\n  - run: quoted, the runner's run part filled\n  - folder: quoted\n  - report: quoted, report(job_id)\n- <parts>/shard/check.yml:\n  - id: bare, check_id(job_id)\n  - name: quoted, f\"{name} shards\"\n  - image: quoted\n  - steps: raw\n  - needs: json.dumps(job_ids(config, job_id))\n  - shards: bare decimal\n  - collect: quoted\n  - folder: quoted\n  - report: quoted\n- <parts>/shard/group.yml: jobs, raw.\n- <parts>/shard/gate.txt: check, a bare job id.\n- <parts>/shard/runner/<runner>-collect.txt and <runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.\n\nC. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:\n- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]\n- It behaves as today, and the placeholder values of its parts gain \"shard-gate\": ShardJobRender().gate(config, parts, checks or []).\n\nD. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.\n- render:\n  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.\n  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).\n  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.\n  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.\n  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.\n  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.\n- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]\n  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.\n  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).\n\nE. Templates, per host in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):\n- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.\n- Only Bitbucket has shard/group.yml, its parallel block.\n- Only GitHub has shard/gate.txt: a one-line condition, starting with \" && \", that needs.{{ check }}.result is 'success'.\n- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.\n- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.\n- pytest-run.txt is the command the selected ids are appended to: {{ command }}.\n- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.\n- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.\n- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.\n\nF. The two inline programs, with the same text on every host.\n\nEach is a Python 3 program:\n- It sits between a line ending with python3 - <<'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).\n- It holds no {{ }} placeholder and uses the standard library only.\n- It reads only environment variables, which its part sets from the placeholders.\n\nShard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.\n- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.\n- It writes them, one per line, to <report>-<index>.txt in the directory it started in.\n- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.\n- A shard with no id writes an empty report, runs nothing and exits 0.\n\nCheck program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It collects the whole suite as the shard program does.\n- It reads <report>-<i>.txt, for i from 1 to count, in its working directory.\n- It prints one line per problem, sorted:\n  - \"Missed: <id>\": collected, and in no report.\n  - \"Twice: <id>\": in two reports or more.\n  - \"Unknown: <id>\": in a report, and not collected.\n  - \"No report: <file name>\".\n- It exits 1 when there is a problem.\n- Otherwise it prints \"Every one of the <n> tests ran in exactly one shard.\" and exits 0.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/extension/adapter/git/pipeline/shard/test_unchanged.py tests/extension/adapter/git/pipeline/shard/test_jobs.py tests/extension/adapter/git/pipeline/shard/test_syntax.py` loads the three files. `uv run pytest tests/extension/adapter/git/pipeline/shard/test_unchanged.py -n 2 -k \"not shards\"` passes today for the renders with no key.",
    "interface": "Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.\n\nA. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:\n- TEST_SHARDS_MIN: ClassVar[int] = 1\n- test_shards: int = Field(default=1, description=\"The number of parallel jobs the test step of each language pack runs in.\"). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.\n- @field_validator(\"test_shards\", mode=\"before\") def validate_test_shards(cls, value: JsonValue) -> int\n  - None gives 1.\n  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.\n  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards(\"Invalid git.test-shards: {value!r}.\", \"Give a whole number of at least 1.\").\n  - There is no upper bound.\n- The existing serialize_without_absent_pipeline also pops \"test-shards\" and \"test_shards\" while test_shards == 1, so a harness.yaml without the key is written back unchanged.\n- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.\n\nB. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.\n\nClassVars:\n- SHARD_FOLDER: ClassVar[str] = \"shard\"\n- JOB_PART: ClassVar[str] = \"job.yml\"\n- CHECK_PART: ClassVar[str] = \"check.yml\"\n- GROUP_PART: ClassVar[str] = \"group.yml\"\n- GATE_PART: ClassVar[str] = \"gate.txt\"\n- RUNNER_FOLDER: ClassVar[str] = \"runner\"\n- COLLECT_SUFFIX: ClassVar[str] = \"-collect.txt\"\n- RUN_SUFFIX: ClassVar[str] = \"-run.txt\"\n- SPLIT_STEP: ClassVar[str] = \"test\", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums\n- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = (\"install\",)\n- REPORT_PREFIX: ClassVar[str] = \"test-shard\"\n- LACK_OPERATION: ClassVar[str] = \"test-shards\"\n\nMethods:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.\n- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.\n- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.\n- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.\n- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.\n- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]\n  - Gives the first argument of the test step, in order, for which both <parts>/shard/runner/<argument>-collect.txt and <parts>/shard/runner/<argument>-run.txt exist.\n  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.\n  - Gives None when there is no test step or no such argument.\n- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f\"{job_id}-shard-{i}\" for i from 1 to count(config)].\n- def check_id(self, job_id: str) -> str: gives f\"{job_id}-shards\".\n- def report(self, job_id: str) -> str: gives f\"test-shard-{job_id}\" (REPORT_PREFIX, then the job id).\n- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]\n  - Fills <parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.\n  - When <parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.\n- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills <parts>/shard/check.yml and gives it with no trailing line feed.\n- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str\n  - Gives \"\" when enabled(config) is False, when checks is empty, or when <parts>/shard/gate.txt does not exist.\n  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.\n- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation\n  - operation is LACK_OPERATION; reason is f\"The language pack {pack} cannot split its tests on {host}.\"; instead is \"Its test step runs in one job.\"; off is False.\n  - Logs a WARNING.\n\nArguments of jobs and check:\n- name: the pack's display name, unquoted.\n- image: the image text the pipeline render chose, unquoted, empty when the host has none.\n- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.\n- folder: the POSIX folder the test step runs in, \".\" at the root.\n- step: the test step.\n- runner: the value runner gave.\n\nPlaceholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.\n- <parts>/shard/job.yml:\n  - id: bare, f\"{job_id}-shard-{i}\"\n  - name: quoted, f\"{name} (shard {i} of {count})\"\n  - image: quoted\n  - steps: raw, the lines joined by line feeds\n  - index: bare decimal i\n  - shards: bare decimal count\n  - collect: quoted, the runner's collect part filled\n  - run: quoted, the runner's run part filled\n  - folder: quoted\n  - report: quoted, report(job_id)\n- <parts>/shard/check.yml:\n  - id: bare, check_id(job_id)\n  - name: quoted, f\"{name} shards\"\n  - image: quoted\n  - steps: raw\n  - needs: json.dumps(job_ids(config, job_id))\n  - shards: bare decimal\n  - collect: quoted\n  - folder: quoted\n  - report: quoted\n- <parts>/shard/group.yml: jobs, raw.\n- <parts>/shard/gate.txt: check, a bare job id.\n- <parts>/shard/runner/<runner>-collect.txt and <runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.\n\nC. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:\n- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]\n- It behaves as today, and the placeholder values of its parts gain \"shard-gate\": ShardJobRender().gate(config, parts, checks or []).\n\nD. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.\n- render:\n  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.\n  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).\n  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.\n  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.\n  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.\n  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.\n- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]\n  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.\n  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).\n\nE. Templates, per host in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):\n- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.\n- Only Bitbucket has shard/group.yml, its parallel block.\n- Only GitHub has shard/gate.txt: a one-line condition, starting with \" && \", that needs.{{ check }}.result is 'success'.\n- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.\n- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.\n- pytest-run.txt is the command the selected ids are appended to: {{ command }}.\n- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.\n- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.\n- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.\n\nF. The two inline programs, with the same text on every host.\n\nEach is a Python 3 program:\n- It sits between a line ending with python3 - <<'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).\n- It holds no {{ }} placeholder and uses the standard library only.\n- It reads only environment variables, which its part sets from the placeholders.\n\nShard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.\n- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.\n- It writes them, one per line, to <report>-<index>.txt in the directory it started in.\n- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.\n- A shard with no id writes an empty report, runs nothing and exits 0.\n\nCheck program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It collects the whole suite as the shard program does.\n- It reads <report>-<i>.txt, for i from 1 to count, in its working directory.\n- It prints one line per problem, sorted:\n  - \"Missed: <id>\": collected, and in no report.\n  - \"Twice: <id>\": in two reports or more.\n  - \"Unknown: <id>\": in a report, and not collected.\n  - \"No report: <file name>\".\n- It exits 1 when there is a problem.\n- Otherwise it prints \"Every one of the <n> tests ran in exactly one shard.\" and exits 0.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: the automerge gate waits for every shard, and a pack that cannot split is reported",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/pipeline/shard/test_gate.py",
      "tests/extension/adapter/git/pipeline/shard/test_lack.py",
      "tests/module/setup/generation/pipeline/automerge/test_automerge.py"
    ],
    "brief": "Write the tests of REQ-T03-10, criteria 4 and 5 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md), and extend the automerge tests.\n\n1. **`tests/extension/adapter/git/pipeline/shard/test_gate.py`, `TestShardGate`, criterion 4.** With `test-shards: 3` and Python, load each host's rendered pipeline and check:\n   - On GitHub:\n     - The `automerge` job's `needs` holds every shard id and `python-shards`.\n     - Its `if` holds `needs.python-shards.result == 'success'`.\n     - The check job has an `if` that holds `!cancelled()`, so a failed or skipped shard makes the check fail rather than be skipped.\n   - On GitLab, the automerge job's `needs` holds every shard id and the check id.\n   - On Bitbucket, the automerge step comes after the `parallel` block of the shards and after the check step.\n   - With no key, GitHub's `if` condition equals today's exactly.\n2. **`tests/extension/adapter/git/pipeline/shard/test_lack.py`, `TestShardLack`, criterion 5.**\n   - With `test-shards: 3` and TypeScript, its test step runs no runner that has a shard part. On each host:\n     - The TypeScript job is rendered as it is with no key, as one job that still holds its test step.\n     - `PipelineRender().shard_lacks(config)` gives one `Degradation` with operation `test-shards`, naming the pack and the host.\n     - A WARNING is logged (`caplog`).\n   - With Python and TypeScript, only TypeScript is lacking.\n   - With 1 shard, and on plain Git, `shard_lacks` gives an empty list.\n   - To reach a pack whose test command is a custom one, `StepPack` of `tests/module/setup/generation/pipeline/step_pack.py` gives a stand-in pack with the steps you choose. See how `tests/module/setup/generation/pipeline/test_render.py` feeds one to `PipelineRender`.\n3. **`tests/module/setup/generation/pipeline/automerge/test_automerge.py`.** This file is an importer of `AutomergeJobRender.jobs`, whose signature gains `checks`. Keep its existing tests passing, and add these to its one class:\n   - `jobs(config, parts, needs)` fills a `{{ shard-gate }}` placeholder with \"\".\n   - With `test-shards: 3`, `checks=[\"python-shards\"]` and a `shard/gate.txt` in the `tmp_path` parts, the gate is filled once per check.\n\nMore specifications:\n- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).\n- D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).\n\nEach file holds one class. Tests run on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md). Use only the pinned interface.\n\nInterface (the tests and the code meet on it): Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.\n\nA. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:\n- TEST_SHARDS_MIN: ClassVar[int] = 1\n- test_shards: int = Field(default=1, description=\"The number of parallel jobs the test step of each language pack runs in.\"). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.\n- @field_validator(\"test_shards\", mode=\"before\") def validate_test_shards(cls, value: JsonValue) -> int\n  - None gives 1.\n  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.\n  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards(\"Invalid git.test-shards: {value!r}.\", \"Give a whole number of at least 1.\").\n  - There is no upper bound.\n- The existing serialize_without_absent_pipeline also pops \"test-shards\" and \"test_shards\" while test_shards == 1, so a harness.yaml without the key is written back unchanged.\n- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.\n\nB. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.\n\nClassVars:\n- SHARD_FOLDER: ClassVar[str] = \"shard\"\n- JOB_PART: ClassVar[str] = \"job.yml\"\n- CHECK_PART: ClassVar[str] = \"check.yml\"\n- GROUP_PART: ClassVar[str] = \"group.yml\"\n- GATE_PART: ClassVar[str] = \"gate.txt\"\n- RUNNER_FOLDER: ClassVar[str] = \"runner\"\n- COLLECT_SUFFIX: ClassVar[str] = \"-collect.txt\"\n- RUN_SUFFIX: ClassVar[str] = \"-run.txt\"\n- SPLIT_STEP: ClassVar[str] = \"test\", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums\n- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = (\"install\",)\n- REPORT_PREFIX: ClassVar[str] = \"test-shard\"\n- LACK_OPERATION: ClassVar[str] = \"test-shards\"\n\nMethods:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.\n- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.\n- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.\n- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.\n- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.\n- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]\n  - Gives the first argument of the test step, in order, for which both <parts>/shard/runner/<argument>-collect.txt and <parts>/shard/runner/<argument>-run.txt exist.\n  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.\n  - Gives None when there is no test step or no such argument.\n- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f\"{job_id}-shard-{i}\" for i from 1 to count(config)].\n- def check_id(self, job_id: str) -> str: gives f\"{job_id}-shards\".\n- def report(self, job_id: str) -> str: gives f\"test-shard-{job_id}\" (REPORT_PREFIX, then the job id).\n- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]\n  - Fills <parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.\n  - When <parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.\n- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills <parts>/shard/check.yml and gives it with no trailing line feed.\n- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str\n  - Gives \"\" when enabled(config) is False, when checks is empty, or when <parts>/shard/gate.txt does not exist.\n  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.\n- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation\n  - operation is LACK_OPERATION; reason is f\"The language pack {pack} cannot split its tests on {host}.\"; instead is \"Its test step runs in one job.\"; off is False.\n  - Logs a WARNING.\n\nArguments of jobs and check:\n- name: the pack's display name, unquoted.\n- image: the image text the pipeline render chose, unquoted, empty when the host has none.\n- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.\n- folder: the POSIX folder the test step runs in, \".\" at the root.\n- step: the test step.\n- runner: the value runner gave.\n\nPlaceholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.\n- <parts>/shard/job.yml:\n  - id: bare, f\"{job_id}-shard-{i}\"\n  - name: quoted, f\"{name} (shard {i} of {count})\"\n  - image: quoted\n  - steps: raw, the lines joined by line feeds\n  - index: bare decimal i\n  - shards: bare decimal count\n  - collect: quoted, the runner's collect part filled\n  - run: quoted, the runner's run part filled\n  - folder: quoted\n  - report: quoted, report(job_id)\n- <parts>/shard/check.yml:\n  - id: bare, check_id(job_id)\n  - name: quoted, f\"{name} shards\"\n  - image: quoted\n  - steps: raw\n  - needs: json.dumps(job_ids(config, job_id))\n  - shards: bare decimal\n  - collect: quoted\n  - folder: quoted\n  - report: quoted\n- <parts>/shard/group.yml: jobs, raw.\n- <parts>/shard/gate.txt: check, a bare job id.\n- <parts>/shard/runner/<runner>-collect.txt and <runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.\n\nC. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:\n- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]\n- It behaves as today, and the placeholder values of its parts gain \"shard-gate\": ShardJobRender().gate(config, parts, checks or []).\n\nD. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.\n- render:\n  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.\n  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).\n  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.\n  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.\n  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.\n  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.\n- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]\n  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.\n  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).\n\nE. Templates, per host in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):\n- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.\n- Only Bitbucket has shard/group.yml, its parallel block.\n- Only GitHub has shard/gate.txt: a one-line condition, starting with \" && \", that needs.{{ check }}.result is 'success'.\n- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.\n- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.\n- pytest-run.txt is the command the selected ids are appended to: {{ command }}.\n- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.\n- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.\n- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.\n\nF. The two inline programs, with the same text on every host.\n\nEach is a Python 3 program:\n- It sits between a line ending with python3 - <<'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).\n- It holds no {{ }} placeholder and uses the standard library only.\n- It reads only environment variables, which its part sets from the placeholders.\n\nShard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.\n- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.\n- It writes them, one per line, to <report>-<index>.txt in the directory it started in.\n- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.\n- A shard with no id writes an empty report, runs nothing and exits 0.\n\nCheck program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It collects the whole suite as the shard program does.\n- It reads <report>-<i>.txt, for i from 1 to count, in its working directory.\n- It prints one line per problem, sorted:\n  - \"Missed: <id>\": collected, and in no report.\n  - \"Twice: <id>\": in two reports or more.\n  - \"Unknown: <id>\": in a report, and not collected.\n  - \"No report: <file name>\".\n- It exits 1 when there is a problem.\n- Otherwise it prints \"Every one of the <n> tests ran in exactly one shard.\" and exits 0.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/extension/adapter/git/pipeline/shard/test_gate.py tests/extension/adapter/git/pipeline/shard/test_lack.py tests/module/setup/generation/pipeline/automerge/test_automerge.py` loads the three files, with no error but imports of pinned names not written yet. The existing automerge tests still pass.",
    "interface": "Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.\n\nA. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:\n- TEST_SHARDS_MIN: ClassVar[int] = 1\n- test_shards: int = Field(default=1, description=\"The number of parallel jobs the test step of each language pack runs in.\"). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.\n- @field_validator(\"test_shards\", mode=\"before\") def validate_test_shards(cls, value: JsonValue) -> int\n  - None gives 1.\n  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.\n  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards(\"Invalid git.test-shards: {value!r}.\", \"Give a whole number of at least 1.\").\n  - There is no upper bound.\n- The existing serialize_without_absent_pipeline also pops \"test-shards\" and \"test_shards\" while test_shards == 1, so a harness.yaml without the key is written back unchanged.\n- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.\n\nB. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.\n\nClassVars:\n- SHARD_FOLDER: ClassVar[str] = \"shard\"\n- JOB_PART: ClassVar[str] = \"job.yml\"\n- CHECK_PART: ClassVar[str] = \"check.yml\"\n- GROUP_PART: ClassVar[str] = \"group.yml\"\n- GATE_PART: ClassVar[str] = \"gate.txt\"\n- RUNNER_FOLDER: ClassVar[str] = \"runner\"\n- COLLECT_SUFFIX: ClassVar[str] = \"-collect.txt\"\n- RUN_SUFFIX: ClassVar[str] = \"-run.txt\"\n- SPLIT_STEP: ClassVar[str] = \"test\", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums\n- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = (\"install\",)\n- REPORT_PREFIX: ClassVar[str] = \"test-shard\"\n- LACK_OPERATION: ClassVar[str] = \"test-shards\"\n\nMethods:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.\n- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.\n- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.\n- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.\n- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.\n- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]\n  - Gives the first argument of the test step, in order, for which both <parts>/shard/runner/<argument>-collect.txt and <parts>/shard/runner/<argument>-run.txt exist.\n  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.\n  - Gives None when there is no test step or no such argument.\n- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f\"{job_id}-shard-{i}\" for i from 1 to count(config)].\n- def check_id(self, job_id: str) -> str: gives f\"{job_id}-shards\".\n- def report(self, job_id: str) -> str: gives f\"test-shard-{job_id}\" (REPORT_PREFIX, then the job id).\n- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]\n  - Fills <parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.\n  - When <parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.\n- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills <parts>/shard/check.yml and gives it with no trailing line feed.\n- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str\n  - Gives \"\" when enabled(config) is False, when checks is empty, or when <parts>/shard/gate.txt does not exist.\n  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.\n- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation\n  - operation is LACK_OPERATION; reason is f\"The language pack {pack} cannot split its tests on {host}.\"; instead is \"Its test step runs in one job.\"; off is False.\n  - Logs a WARNING.\n\nArguments of jobs and check:\n- name: the pack's display name, unquoted.\n- image: the image text the pipeline render chose, unquoted, empty when the host has none.\n- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.\n- folder: the POSIX folder the test step runs in, \".\" at the root.\n- step: the test step.\n- runner: the value runner gave.\n\nPlaceholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.\n- <parts>/shard/job.yml:\n  - id: bare, f\"{job_id}-shard-{i}\"\n  - name: quoted, f\"{name} (shard {i} of {count})\"\n  - image: quoted\n  - steps: raw, the lines joined by line feeds\n  - index: bare decimal i\n  - shards: bare decimal count\n  - collect: quoted, the runner's collect part filled\n  - run: quoted, the runner's run part filled\n  - folder: quoted\n  - report: quoted, report(job_id)\n- <parts>/shard/check.yml:\n  - id: bare, check_id(job_id)\n  - name: quoted, f\"{name} shards\"\n  - image: quoted\n  - steps: raw\n  - needs: json.dumps(job_ids(config, job_id))\n  - shards: bare decimal\n  - collect: quoted\n  - folder: quoted\n  - report: quoted\n- <parts>/shard/group.yml: jobs, raw.\n- <parts>/shard/gate.txt: check, a bare job id.\n- <parts>/shard/runner/<runner>-collect.txt and <runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.\n\nC. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:\n- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]\n- It behaves as today, and the placeholder values of its parts gain \"shard-gate\": ShardJobRender().gate(config, parts, checks or []).\n\nD. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.\n- render:\n  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.\n  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).\n  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.\n  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.\n  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.\n  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.\n- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]\n  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.\n  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).\n\nE. Templates, per host in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):\n- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.\n- Only Bitbucket has shard/group.yml, its parallel block.\n- Only GitHub has shard/gate.txt: a one-line condition, starting with \" && \", that needs.{{ check }}.result is 'success'.\n- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.\n- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.\n- pytest-run.txt is the command the selected ids are appended to: {{ command }}.\n- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.\n- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.\n- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.\n\nF. The two inline programs, with the same text on every host.\n\nEach is a Python 3 program:\n- It sits between a line ending with python3 - <<'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).\n- It holds no {{ }} placeholder and uses the standard library only.\n- It reads only environment variables, which its part sets from the placeholders.\n\nShard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.\n- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.\n- It writes them, one per line, to <report>-<index>.txt in the directory it started in.\n- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.\n- A shard with no id writes an empty report, runs nothing and exits 0.\n\nCheck program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It collects the whole suite as the shard program does.\n- It reads <report>-<i>.txt, for i from 1 to count, in its working directory.\n- It prints one line per problem, sorted:\n  - \"Missed: <id>\": collected, and in no report.\n  - \"Twice: <id>\": in two reports or more.\n  - \"Unknown: <id>\": in a report, and not collected.\n  - \"No report: <file name>\".\n- It exits 1 when there is a problem.\n- Otherwise it prints \"Every one of the <n> tests ran in exactly one shard.\" and exits 0.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the shard and check programs on a sample suite",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/pipeline/shard/check/test_check.py",
      "tests/extension/adapter/git/pipeline/shard/check/test_program.py"
    ],
    "brief": "Write the tests of REQ-T03-10, criterion 3 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md). Its Tests section asks that the shard check be run on a sample suite with one test missed and one run twice.\n\nRead each program straight from the template parts, as part F of the pinned interface says, so that no pipeline render is needed:\n- For host in github, gitlab and bitbucket, the parts are `src/hscaffold/conf/templates/adapter/git/<host>/pipeline/shard/job.yml` (the shard program) and `src/hscaffold/conf/templates/adapter/git/<host>/pipeline/shard/check.yml` (the check program).\n- Take the lines between the line ending with `python3 - <<'EOF'` and the next line that is `EOF` once stripped, then `textwrap.dedent` them.\n- Check that the program text is the same on the three hosts.\n- Run it with `subprocess.run([sys.executable, \"-\"], input=program, cwd=tmp_path, env=...)`.\n- Set the pinned `HSCAFFOLD_SHARD_*` variables. The sample suite's collect command is `shlex.join([sys.executable, \"-c\", \"print('a.py::t1'); print('a.py::t2'); print('b.py::t3')\"])`, or a `subprocess.list2cmdline` equivalent on Windows.\n- The run command is a Python one-liner that writes its arguments to a file, so the test can read what ran.\n\n1. **`test_check.py`, `TestShardCheck`.**\n   - The check exits 0 and prints the pinned sentence when the reports cover the suite once.\n   - It exits 1 and prints `Missed: b.py::t3` when one test is in no report.\n   - It exits 1 and prints `Twice: a.py::t1` when one test is in two reports.\n   - It prints `Unknown: ...` for an id not collected.\n   - It prints `No report: test-shard-python-3.txt` for a missing report file.\n   - Problems are sorted. Parametrise over the three hosts.\n2. **`test_program.py`, `TestShardProgram`.**\n   - Running the shard program for index 1..N (N = 2 and 3) writes reports that together hold every collected id exactly once.\n   - Each shard runs only its own ids, and the program exits with the run command's exit code.\n   - A shard with no id (N = 5 over 3 tests) writes an empty report and does not run the command.\n   - Parametrise over the three hosts.\n\nMore specifications:\n- D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).\n- Platforms: run on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md), so use `sys.executable`, never `python3`, and quote for the platform's shell.\n\nOne class per file. The parts do not exist until the template tasks write them: a missing part is the expected failure, never a collection error.\n\nInterface (the tests and the code meet on it): Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.\n\nA. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:\n- TEST_SHARDS_MIN: ClassVar[int] = 1\n- test_shards: int = Field(default=1, description=\"The number of parallel jobs the test step of each language pack runs in.\"). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.\n- @field_validator(\"test_shards\", mode=\"before\") def validate_test_shards(cls, value: JsonValue) -> int\n  - None gives 1.\n  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.\n  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards(\"Invalid git.test-shards: {value!r}.\", \"Give a whole number of at least 1.\").\n  - There is no upper bound.\n- The existing serialize_without_absent_pipeline also pops \"test-shards\" and \"test_shards\" while test_shards == 1, so a harness.yaml without the key is written back unchanged.\n- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.\n\nB. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.\n\nClassVars:\n- SHARD_FOLDER: ClassVar[str] = \"shard\"\n- JOB_PART: ClassVar[str] = \"job.yml\"\n- CHECK_PART: ClassVar[str] = \"check.yml\"\n- GROUP_PART: ClassVar[str] = \"group.yml\"\n- GATE_PART: ClassVar[str] = \"gate.txt\"\n- RUNNER_FOLDER: ClassVar[str] = \"runner\"\n- COLLECT_SUFFIX: ClassVar[str] = \"-collect.txt\"\n- RUN_SUFFIX: ClassVar[str] = \"-run.txt\"\n- SPLIT_STEP: ClassVar[str] = \"test\", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums\n- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = (\"install\",)\n- REPORT_PREFIX: ClassVar[str] = \"test-shard\"\n- LACK_OPERATION: ClassVar[str] = \"test-shards\"\n\nMethods:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.\n- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.\n- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.\n- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.\n- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.\n- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]\n  - Gives the first argument of the test step, in order, for which both <parts>/shard/runner/<argument>-collect.txt and <parts>/shard/runner/<argument>-run.txt exist.\n  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.\n  - Gives None when there is no test step or no such argument.\n- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f\"{job_id}-shard-{i}\" for i from 1 to count(config)].\n- def check_id(self, job_id: str) -> str: gives f\"{job_id}-shards\".\n- def report(self, job_id: str) -> str: gives f\"test-shard-{job_id}\" (REPORT_PREFIX, then the job id).\n- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]\n  - Fills <parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.\n  - When <parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.\n- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills <parts>/shard/check.yml and gives it with no trailing line feed.\n- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str\n  - Gives \"\" when enabled(config) is False, when checks is empty, or when <parts>/shard/gate.txt does not exist.\n  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.\n- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation\n  - operation is LACK_OPERATION; reason is f\"The language pack {pack} cannot split its tests on {host}.\"; instead is \"Its test step runs in one job.\"; off is False.\n  - Logs a WARNING.\n\nArguments of jobs and check:\n- name: the pack's display name, unquoted.\n- image: the image text the pipeline render chose, unquoted, empty when the host has none.\n- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.\n- folder: the POSIX folder the test step runs in, \".\" at the root.\n- step: the test step.\n- runner: the value runner gave.\n\nPlaceholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.\n- <parts>/shard/job.yml:\n  - id: bare, f\"{job_id}-shard-{i}\"\n  - name: quoted, f\"{name} (shard {i} of {count})\"\n  - image: quoted\n  - steps: raw, the lines joined by line feeds\n  - index: bare decimal i\n  - shards: bare decimal count\n  - collect: quoted, the runner's collect part filled\n  - run: quoted, the runner's run part filled\n  - folder: quoted\n  - report: quoted, report(job_id)\n- <parts>/shard/check.yml:\n  - id: bare, check_id(job_id)\n  - name: quoted, f\"{name} shards\"\n  - image: quoted\n  - steps: raw\n  - needs: json.dumps(job_ids(config, job_id))\n  - shards: bare decimal\n  - collect: quoted\n  - folder: quoted\n  - report: quoted\n- <parts>/shard/group.yml: jobs, raw.\n- <parts>/shard/gate.txt: check, a bare job id.\n- <parts>/shard/runner/<runner>-collect.txt and <runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.\n\nC. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:\n- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]\n- It behaves as today, and the placeholder values of its parts gain \"shard-gate\": ShardJobRender().gate(config, parts, checks or []).\n\nD. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.\n- render:\n  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.\n  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).\n  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.\n  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.\n  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.\n  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.\n- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]\n  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.\n  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).\n\nE. Templates, per host in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):\n- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.\n- Only Bitbucket has shard/group.yml, its parallel block.\n- Only GitHub has shard/gate.txt: a one-line condition, starting with \" && \", that needs.{{ check }}.result is 'success'.\n- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.\n- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.\n- pytest-run.txt is the command the selected ids are appended to: {{ command }}.\n- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.\n- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.\n- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.\n\nF. The two inline programs, with the same text on every host.\n\nEach is a Python 3 program:\n- It sits between a line ending with python3 - <<'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).\n- It holds no {{ }} placeholder and uses the standard library only.\n- It reads only environment variables, which its part sets from the placeholders.\n\nShard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.\n- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.\n- It writes them, one per line, to <report>-<index>.txt in the directory it started in.\n- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.\n- A shard with no id writes an empty report, runs nothing and exits 0.\n\nCheck program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It collects the whole suite as the shard program does.\n- It reads <report>-<i>.txt, for i from 1 to count, in its working directory.\n- It prints one line per problem, sorted:\n  - \"Missed: <id>\": collected, and in no report.\n  - \"Twice: <id>\": in two reports or more.\n  - \"Unknown: <id>\": in a report, and not collected.\n  - \"No report: <file name>\".\n- It exits 1 when there is a problem.\n- Otherwise it prints \"Every one of the <n> tests ran in exactly one shard.\" and exits 0.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/extension/adapter/git/pipeline/shard/check/test_check.py tests/extension/adapter/git/pipeline/shard/check/test_program.py` loads both files with no collection error.",
    "interface": "Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.\n\nA. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:\n- TEST_SHARDS_MIN: ClassVar[int] = 1\n- test_shards: int = Field(default=1, description=\"The number of parallel jobs the test step of each language pack runs in.\"). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.\n- @field_validator(\"test_shards\", mode=\"before\") def validate_test_shards(cls, value: JsonValue) -> int\n  - None gives 1.\n  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.\n  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards(\"Invalid git.test-shards: {value!r}.\", \"Give a whole number of at least 1.\").\n  - There is no upper bound.\n- The existing serialize_without_absent_pipeline also pops \"test-shards\" and \"test_shards\" while test_shards == 1, so a harness.yaml without the key is written back unchanged.\n- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.\n\nB. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.\n\nClassVars:\n- SHARD_FOLDER: ClassVar[str] = \"shard\"\n- JOB_PART: ClassVar[str] = \"job.yml\"\n- CHECK_PART: ClassVar[str] = \"check.yml\"\n- GROUP_PART: ClassVar[str] = \"group.yml\"\n- GATE_PART: ClassVar[str] = \"gate.txt\"\n- RUNNER_FOLDER: ClassVar[str] = \"runner\"\n- COLLECT_SUFFIX: ClassVar[str] = \"-collect.txt\"\n- RUN_SUFFIX: ClassVar[str] = \"-run.txt\"\n- SPLIT_STEP: ClassVar[str] = \"test\", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums\n- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = (\"install\",)\n- REPORT_PREFIX: ClassVar[str] = \"test-shard\"\n- LACK_OPERATION: ClassVar[str] = \"test-shards\"\n\nMethods:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.\n- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.\n- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.\n- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.\n- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.\n- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]\n  - Gives the first argument of the test step, in order, for which both <parts>/shard/runner/<argument>-collect.txt and <parts>/shard/runner/<argument>-run.txt exist.\n  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.\n  - Gives None when there is no test step or no such argument.\n- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f\"{job_id}-shard-{i}\" for i from 1 to count(config)].\n- def check_id(self, job_id: str) -> str: gives f\"{job_id}-shards\".\n- def report(self, job_id: str) -> str: gives f\"test-shard-{job_id}\" (REPORT_PREFIX, then the job id).\n- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]\n  - Fills <parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.\n  - When <parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.\n- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills <parts>/shard/check.yml and gives it with no trailing line feed.\n- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str\n  - Gives \"\" when enabled(config) is False, when checks is empty, or when <parts>/shard/gate.txt does not exist.\n  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.\n- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation\n  - operation is LACK_OPERATION; reason is f\"The language pack {pack} cannot split its tests on {host}.\"; instead is \"Its test step runs in one job.\"; off is False.\n  - Logs a WARNING.\n\nArguments of jobs and check:\n- name: the pack's display name, unquoted.\n- image: the image text the pipeline render chose, unquoted, empty when the host has none.\n- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.\n- folder: the POSIX folder the test step runs in, \".\" at the root.\n- step: the test step.\n- runner: the value runner gave.\n\nPlaceholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.\n- <parts>/shard/job.yml:\n  - id: bare, f\"{job_id}-shard-{i}\"\n  - name: quoted, f\"{name} (shard {i} of {count})\"\n  - image: quoted\n  - steps: raw, the lines joined by line feeds\n  - index: bare decimal i\n  - shards: bare decimal count\n  - collect: quoted, the runner's collect part filled\n  - run: quoted, the runner's run part filled\n  - folder: quoted\n  - report: quoted, report(job_id)\n- <parts>/shard/check.yml:\n  - id: bare, check_id(job_id)\n  - name: quoted, f\"{name} shards\"\n  - image: quoted\n  - steps: raw\n  - needs: json.dumps(job_ids(config, job_id))\n  - shards: bare decimal\n  - collect: quoted\n  - folder: quoted\n  - report: quoted\n- <parts>/shard/group.yml: jobs, raw.\n- <parts>/shard/gate.txt: check, a bare job id.\n- <parts>/shard/runner/<runner>-collect.txt and <runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.\n\nC. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:\n- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]\n- It behaves as today, and the placeholder values of its parts gain \"shard-gate\": ShardJobRender().gate(config, parts, checks or []).\n\nD. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.\n- render:\n  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.\n  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).\n  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.\n  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.\n  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.\n  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.\n- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]\n  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.\n  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).\n\nE. Templates, per host in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):\n- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.\n- Only Bitbucket has shard/group.yml, its parallel block.\n- Only GitHub has shard/gate.txt: a one-line condition, starting with \" && \", that needs.{{ check }}.result is 'success'.\n- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.\n- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.\n- pytest-run.txt is the command the selected ids are appended to: {{ command }}.\n- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.\n- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.\n- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.\n\nF. The two inline programs, with the same text on every host.\n\nEach is a Python 3 program:\n- It sits between a line ending with python3 - <<'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).\n- It holds no {{ }} placeholder and uses the standard library only.\n- It reads only environment variables, which its part sets from the placeholders.\n\nShard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.\n- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.\n- It writes them, one per line, to <report>-<index>.txt in the directory it started in.\n- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.\n- A shard with no id writes an empty report, runs nothing and exits 0.\n\nCheck program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It collects the whole suite as the shard program does.\n- It reads <report>-<i>.txt, for i from 1 to count, in its working directory.\n- It prints one line per problem, sorted:\n  - \"Missed: <id>\": collected, and in no report.\n  - \"Twice: <id>\": in two reports or more.\n  - \"Unknown: <id>\": in a report, and not collected.\n  - \"No report: <file name>\".\n- It exits 1 when there is a problem.\n- Otherwise it prints \"Every one of the <n> tests ran in exactly one shard.\" and exits 0.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K06",
    "title": "The git.test-shards key of GitConfig",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/core/config/git/config.py",
      "src/hscaffold/model/core/config/git/exception/git_config_exceptions.py",
      "src/hscaffold/model/core/config/git/exception/__init__.py"
    ],
    "brief": "Add the Proposed key `git.test-shards` to `GitConfig`, as part A of the pinned interface says. Follow the shape of the existing `rebase_after_merge` field and of its validator and serializer.\n\nThe field:\n- Add `TEST_SHARDS_MIN` and the `test_shards` field.\n- Add `validate_test_shards` (mode before). It refuses a bool, a non-integer and a value below the minimum, and there is no upper bound.\n- Extend `serialize_without_absent_pipeline` so the key is left out of a dump while it is 1, and update its docstring and the class's `Attributes:` and `Notes:`.\n\nThe exception:\n- Add `SEGitConfigInvalidTestShards(SEInvalidGitConfigException)` to `git_config_exceptions.py`, sorted by name after the base class.\n- Re-export it in the sorted `__all__` of `exception/__init__.py`.\n\nModels never log, and messages follow the message-lines rule.\n\nSpecifications:\n- REQ-T03-10, criterion 1 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n- The git section of docs/technical/configuration.md.\n\nThe tests are in `tests/model/core/config/git/test_config.py`.\n\nInterface (the tests and the code meet on it): Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.\n\nA. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:\n- TEST_SHARDS_MIN: ClassVar[int] = 1\n- test_shards: int = Field(default=1, description=\"The number of parallel jobs the test step of each language pack runs in.\"). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.\n- @field_validator(\"test_shards\", mode=\"before\") def validate_test_shards(cls, value: JsonValue) -> int\n  - None gives 1.\n  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.\n  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards(\"Invalid git.test-shards: {value!r}.\", \"Give a whole number of at least 1.\").\n  - There is no upper bound.\n- The existing serialize_without_absent_pipeline also pops \"test-shards\" and \"test_shards\" while test_shards == 1, so a harness.yaml without the key is written back unchanged.\n- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.\n\nB. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.\n\nClassVars:\n- SHARD_FOLDER: ClassVar[str] = \"shard\"\n- JOB_PART: ClassVar[str] = \"job.yml\"\n- CHECK_PART: ClassVar[str] = \"check.yml\"\n- GROUP_PART: ClassVar[str] = \"group.yml\"\n- GATE_PART: ClassVar[str] = \"gate.txt\"\n- RUNNER_FOLDER: ClassVar[str] = \"runner\"\n- COLLECT_SUFFIX: ClassVar[str] = \"-collect.txt\"\n- RUN_SUFFIX: ClassVar[str] = \"-run.txt\"\n- SPLIT_STEP: ClassVar[str] = \"test\", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums\n- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = (\"install\",)\n- REPORT_PREFIX: ClassVar[str] = \"test-shard\"\n- LACK_OPERATION: ClassVar[str] = \"test-shards\"\n\nMethods:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.\n- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.\n- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.\n- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.\n- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.\n- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]\n  - Gives the first argument of the test step, in order, for which both <parts>/shard/runner/<argument>-collect.txt and <parts>/shard/runner/<argument>-run.txt exist.\n  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.\n  - Gives None when there is no test step or no such argument.\n- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f\"{job_id}-shard-{i}\" for i from 1 to count(config)].\n- def check_id(self, job_id: str) -> str: gives f\"{job_id}-shards\".\n- def report(self, job_id: str) -> str: gives f\"test-shard-{job_id}\" (REPORT_PREFIX, then the job id).\n- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]\n  - Fills <parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.\n  - When <parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.\n- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills <parts>/shard/check.yml and gives it with no trailing line feed.\n- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str\n  - Gives \"\" when enabled(config) is False, when checks is empty, or when <parts>/shard/gate.txt does not exist.\n  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.\n- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation\n  - operation is LACK_OPERATION; reason is f\"The language pack {pack} cannot split its tests on {host}.\"; instead is \"Its test step runs in one job.\"; off is False.\n  - Logs a WARNING.\n\nArguments of jobs and check:\n- name: the pack's display name, unquoted.\n- image: the image text the pipeline render chose, unquoted, empty when the host has none.\n- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.\n- folder: the POSIX folder the test step runs in, \".\" at the root.\n- step: the test step.\n- runner: the value runner gave.\n\nPlaceholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.\n- <parts>/shard/job.yml:\n  - id: bare, f\"{job_id}-shard-{i}\"\n  - name: quoted, f\"{name} (shard {i} of {count})\"\n  - image: quoted\n  - steps: raw, the lines joined by line feeds\n  - index: bare decimal i\n  - shards: bare decimal count\n  - collect: quoted, the runner's collect part filled\n  - run: quoted, the runner's run part filled\n  - folder: quoted\n  - report: quoted, report(job_id)\n- <parts>/shard/check.yml:\n  - id: bare, check_id(job_id)\n  - name: quoted, f\"{name} shards\"\n  - image: quoted\n  - steps: raw\n  - needs: json.dumps(job_ids(config, job_id))\n  - shards: bare decimal\n  - collect: quoted\n  - folder: quoted\n  - report: quoted\n- <parts>/shard/group.yml: jobs, raw.\n- <parts>/shard/gate.txt: check, a bare job id.\n- <parts>/shard/runner/<runner>-collect.txt and <runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.\n\nC. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:\n- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]\n- It behaves as today, and the placeholder values of its parts gain \"shard-gate\": ShardJobRender().gate(config, parts, checks or []).\n\nD. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.\n- render:\n  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.\n  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).\n  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.\n  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.\n  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.\n  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.\n- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]\n  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.\n  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).\n\nE. Templates, per host in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):\n- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.\n- Only Bitbucket has shard/group.yml, its parallel block.\n- Only GitHub has shard/gate.txt: a one-line condition, starting with \" && \", that needs.{{ check }}.result is 'success'.\n- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.\n- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.\n- pytest-run.txt is the command the selected ids are appended to: {{ command }}.\n- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.\n- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.\n- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.\n\nF. The two inline programs, with the same text on every host.\n\nEach is a Python 3 program:\n- It sits between a line ending with python3 - <<'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).\n- It holds no {{ }} placeholder and uses the standard library only.\n- It reads only environment variables, which its part sets from the placeholders.\n\nShard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.\n- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.\n- It writes them, one per line, to <report>-<index>.txt in the directory it started in.\n- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.\n- A shard with no id writes an empty report, runs nothing and exits 0.\n\nCheck program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It collects the whole suite as the shard program does.\n- It reads <report>-<i>.txt, for i from 1 to count, in its working directory.\n- It prints one line per problem, sorted:\n  - \"Missed: <id>\": collected, and in no report.\n  - \"Twice: <id>\": in two reports or more.\n  - \"Unknown: <id>\": in a report, and not collected.\n  - \"No report: <file name>\".\n- It exits 1 when there is a problem.\n- Otherwise it prints \"Every one of the <n> tests ran in exactly one shard.\" and exits 0.",
    "done_when": "`uv run pytest tests/model/core/config/git -n 2` and `uv run pytest tests/core/config -n 2` pass, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.\n\nA. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:\n- TEST_SHARDS_MIN: ClassVar[int] = 1\n- test_shards: int = Field(default=1, description=\"The number of parallel jobs the test step of each language pack runs in.\"). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.\n- @field_validator(\"test_shards\", mode=\"before\") def validate_test_shards(cls, value: JsonValue) -> int\n  - None gives 1.\n  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.\n  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards(\"Invalid git.test-shards: {value!r}.\", \"Give a whole number of at least 1.\").\n  - There is no upper bound.\n- The existing serialize_without_absent_pipeline also pops \"test-shards\" and \"test_shards\" while test_shards == 1, so a harness.yaml without the key is written back unchanged.\n- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.\n\nB. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.\n\nClassVars:\n- SHARD_FOLDER: ClassVar[str] = \"shard\"\n- JOB_PART: ClassVar[str] = \"job.yml\"\n- CHECK_PART: ClassVar[str] = \"check.yml\"\n- GROUP_PART: ClassVar[str] = \"group.yml\"\n- GATE_PART: ClassVar[str] = \"gate.txt\"\n- RUNNER_FOLDER: ClassVar[str] = \"runner\"\n- COLLECT_SUFFIX: ClassVar[str] = \"-collect.txt\"\n- RUN_SUFFIX: ClassVar[str] = \"-run.txt\"\n- SPLIT_STEP: ClassVar[str] = \"test\", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums\n- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = (\"install\",)\n- REPORT_PREFIX: ClassVar[str] = \"test-shard\"\n- LACK_OPERATION: ClassVar[str] = \"test-shards\"\n\nMethods:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.\n- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.\n- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.\n- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.\n- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.\n- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]\n  - Gives the first argument of the test step, in order, for which both <parts>/shard/runner/<argument>-collect.txt and <parts>/shard/runner/<argument>-run.txt exist.\n  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.\n  - Gives None when there is no test step or no such argument.\n- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f\"{job_id}-shard-{i}\" for i from 1 to count(config)].\n- def check_id(self, job_id: str) -> str: gives f\"{job_id}-shards\".\n- def report(self, job_id: str) -> str: gives f\"test-shard-{job_id}\" (REPORT_PREFIX, then the job id).\n- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]\n  - Fills <parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.\n  - When <parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.\n- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills <parts>/shard/check.yml and gives it with no trailing line feed.\n- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str\n  - Gives \"\" when enabled(config) is False, when checks is empty, or when <parts>/shard/gate.txt does not exist.\n  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.\n- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation\n  - operation is LACK_OPERATION; reason is f\"The language pack {pack} cannot split its tests on {host}.\"; instead is \"Its test step runs in one job.\"; off is False.\n  - Logs a WARNING.\n\nArguments of jobs and check:\n- name: the pack's display name, unquoted.\n- image: the image text the pipeline render chose, unquoted, empty when the host has none.\n- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.\n- folder: the POSIX folder the test step runs in, \".\" at the root.\n- step: the test step.\n- runner: the value runner gave.\n\nPlaceholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.\n- <parts>/shard/job.yml:\n  - id: bare, f\"{job_id}-shard-{i}\"\n  - name: quoted, f\"{name} (shard {i} of {count})\"\n  - image: quoted\n  - steps: raw, the lines joined by line feeds\n  - index: bare decimal i\n  - shards: bare decimal count\n  - collect: quoted, the runner's collect part filled\n  - run: quoted, the runner's run part filled\n  - folder: quoted\n  - report: quoted, report(job_id)\n- <parts>/shard/check.yml:\n  - id: bare, check_id(job_id)\n  - name: quoted, f\"{name} shards\"\n  - image: quoted\n  - steps: raw\n  - needs: json.dumps(job_ids(config, job_id))\n  - shards: bare decimal\n  - collect: quoted\n  - folder: quoted\n  - report: quoted\n- <parts>/shard/group.yml: jobs, raw.\n- <parts>/shard/gate.txt: check, a bare job id.\n- <parts>/shard/runner/<runner>-collect.txt and <runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.\n\nC. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:\n- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]\n- It behaves as today, and the placeholder values of its parts gain \"shard-gate\": ShardJobRender().gate(config, parts, checks or []).\n\nD. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.\n- render:\n  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.\n  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).\n  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.\n  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.\n  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.\n  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.\n- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]\n  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.\n  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).\n\nE. Templates, per host in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):\n- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.\n- Only Bitbucket has shard/group.yml, its parallel block.\n- Only GitHub has shard/gate.txt: a one-line condition, starting with \" && \", that needs.{{ check }}.result is 'success'.\n- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.\n- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.\n- pytest-run.txt is the command the selected ids are appended to: {{ command }}.\n- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.\n- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.\n- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.\n\nF. The two inline programs, with the same text on every host.\n\nEach is a Python 3 program:\n- It sits between a line ending with python3 - <<'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).\n- It holds no {{ }} placeholder and uses the standard library only.\n- It reads only environment variables, which its part sets from the placeholders.\n\nShard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.\n- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.\n- It writes them, one per line, to <report>-<index>.txt in the directory it started in.\n- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.\n- A shard with no id writes an empty report, runs nothing and exits 0.\n\nCheck program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It collects the whole suite as the shard program does.\n- It reads <report>-<i>.txt, for i from 1 to count, in its working directory.\n- It prints one line per problem, sorted:\n  - \"Missed: <id>\": collected, and in no report.\n  - \"Twice: <id>\": in two reports or more.\n  - \"Unknown: <id>\": in a report, and not collected.\n  - \"No report: <file name>\".\n- It exits 1 when there is a problem.\n- Otherwise it prints \"Every one of the <n> tests ran in exactly one shard.\" and exits 0.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K08",
    "title": "GitHub shard parts and automerge gate",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K04",
      "K05"
    ],
    "files": [
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/job.yml",
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/check.yml",
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/gate.txt",
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/runner/pytest-collect.txt",
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/runner/pytest-run.txt",
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/automerge.yml"
    ],
    "brief": "Write GitHub's shard parts, as parts E and F of the pinned interface say, beside the existing parts in `src/hscaffold/conf/templates/adapter/git/github/pipeline/`. Start from the existing `job.yml`, `step.yml` and `automerge.yml` there. The inline Python of the Bitbucket `automerge.yml` shows the heredoc form.\n\nThe parts:\n1. **`shard/job.yml`.** A job keyed `{{ id }}`, with the same runner and checkout as `job.yml`, then `{{ steps }}`. Its last step:\n   - sets the `HSCAFFOLD_SHARD_*` variables from the placeholders in `env:`;\n   - runs the shard program in a `python3 - <<'EOF'` heredoc;\n   - uploads the report file `<report>-<index>.txt` with `actions/upload-artifact@v4`, under a name unique to the shard, with `if: ${{ !cancelled() }}`.\n2. **`shard/check.yml`.** A job keyed `{{ id }}`, with `needs: {{ needs }}` and `if: ${{ !cancelled() }}`. It runs `{{ steps }}`, downloads every report into its working directory (`actions/download-artifact@v4` with a pattern and merge-multiple), then runs the check program.\n3. **`shard/gate.txt`.** One line, ` && needs.{{ check }}.result == 'success'`.\n4. **`shard/runner/pytest-collect.txt` and `shard/runner/pytest-run.txt`.** As pinned.\n5. **`automerge.yml`.** Insert `{{ shard-gate }}` right after `!failure()` in the `if:`, and change nothing else: with an empty value the file must render byte for byte as today.\n\nThe program text must be identical to the GitLab and Bitbucket parts of tasks K09 and K10. Write it from part F: the same lines, standard library only, reading only the pinned variables, with no `{{ }}` inside.\n\nCheck how `TemplateRenderer.fill` (`src/hscaffold/engine/managed/file/template/template.py`) matches placeholders, so that GitHub's own `${{ ... }}` expressions are left alone. Every part must pass GitHub's schema in `tests/extension/adapter/git/pipeline/host_schema.py` once rendered.\n\nSpecifications:\n- REQ-T03-10, criteria 2, 3, 4 and 6 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md).\n- REQ-T03-06, templates beside the adapter, as managed files (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md).\n- D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).\n\nFile names are kebab-case. No Python file goes under `conf/`.\n\nInterface (the tests and the code meet on it): Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.\n\nA. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:\n- TEST_SHARDS_MIN: ClassVar[int] = 1\n- test_shards: int = Field(default=1, description=\"The number of parallel jobs the test step of each language pack runs in.\"). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.\n- @field_validator(\"test_shards\", mode=\"before\") def validate_test_shards(cls, value: JsonValue) -> int\n  - None gives 1.\n  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.\n  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards(\"Invalid git.test-shards: {value!r}.\", \"Give a whole number of at least 1.\").\n  - There is no upper bound.\n- The existing serialize_without_absent_pipeline also pops \"test-shards\" and \"test_shards\" while test_shards == 1, so a harness.yaml without the key is written back unchanged.\n- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.\n\nB. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.\n\nClassVars:\n- SHARD_FOLDER: ClassVar[str] = \"shard\"\n- JOB_PART: ClassVar[str] = \"job.yml\"\n- CHECK_PART: ClassVar[str] = \"check.yml\"\n- GROUP_PART: ClassVar[str] = \"group.yml\"\n- GATE_PART: ClassVar[str] = \"gate.txt\"\n- RUNNER_FOLDER: ClassVar[str] = \"runner\"\n- COLLECT_SUFFIX: ClassVar[str] = \"-collect.txt\"\n- RUN_SUFFIX: ClassVar[str] = \"-run.txt\"\n- SPLIT_STEP: ClassVar[str] = \"test\", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums\n- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = (\"install\",)\n- REPORT_PREFIX: ClassVar[str] = \"test-shard\"\n- LACK_OPERATION: ClassVar[str] = \"test-shards\"\n\nMethods:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.\n- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.\n- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.\n- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.\n- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.\n- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]\n  - Gives the first argument of the test step, in order, for which both <parts>/shard/runner/<argument>-collect.txt and <parts>/shard/runner/<argument>-run.txt exist.\n  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.\n  - Gives None when there is no test step or no such argument.\n- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f\"{job_id}-shard-{i}\" for i from 1 to count(config)].\n- def check_id(self, job_id: str) -> str: gives f\"{job_id}-shards\".\n- def report(self, job_id: str) -> str: gives f\"test-shard-{job_id}\" (REPORT_PREFIX, then the job id).\n- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]\n  - Fills <parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.\n  - When <parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.\n- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills <parts>/shard/check.yml and gives it with no trailing line feed.\n- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str\n  - Gives \"\" when enabled(config) is False, when checks is empty, or when <parts>/shard/gate.txt does not exist.\n  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.\n- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation\n  - operation is LACK_OPERATION; reason is f\"The language pack {pack} cannot split its tests on {host}.\"; instead is \"Its test step runs in one job.\"; off is False.\n  - Logs a WARNING.\n\nArguments of jobs and check:\n- name: the pack's display name, unquoted.\n- image: the image text the pipeline render chose, unquoted, empty when the host has none.\n- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.\n- folder: the POSIX folder the test step runs in, \".\" at the root.\n- step: the test step.\n- runner: the value runner gave.\n\nPlaceholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.\n- <parts>/shard/job.yml:\n  - id: bare, f\"{job_id}-shard-{i}\"\n  - name: quoted, f\"{name} (shard {i} of {count})\"\n  - image: quoted\n  - steps: raw, the lines joined by line feeds\n  - index: bare decimal i\n  - shards: bare decimal count\n  - collect: quoted, the runner's collect part filled\n  - run: quoted, the runner's run part filled\n  - folder: quoted\n  - report: quoted, report(job_id)\n- <parts>/shard/check.yml:\n  - id: bare, check_id(job_id)\n  - name: quoted, f\"{name} shards\"\n  - image: quoted\n  - steps: raw\n  - needs: json.dumps(job_ids(config, job_id))\n  - shards: bare decimal\n  - collect: quoted\n  - folder: quoted\n  - report: quoted\n- <parts>/shard/group.yml: jobs, raw.\n- <parts>/shard/gate.txt: check, a bare job id.\n- <parts>/shard/runner/<runner>-collect.txt and <runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.\n\nC. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:\n- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]\n- It behaves as today, and the placeholder values of its parts gain \"shard-gate\": ShardJobRender().gate(config, parts, checks or []).\n\nD. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.\n- render:\n  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.\n  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).\n  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.\n  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.\n  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.\n  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.\n- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]\n  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.\n  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).\n\nE. Templates, per host in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):\n- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.\n- Only Bitbucket has shard/group.yml, its parallel block.\n- Only GitHub has shard/gate.txt: a one-line condition, starting with \" && \", that needs.{{ check }}.result is 'success'.\n- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.\n- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.\n- pytest-run.txt is the command the selected ids are appended to: {{ command }}.\n- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.\n- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.\n- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.\n\nF. The two inline programs, with the same text on every host.\n\nEach is a Python 3 program:\n- It sits between a line ending with python3 - <<'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).\n- It holds no {{ }} placeholder and uses the standard library only.\n- It reads only environment variables, which its part sets from the placeholders.\n\nShard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.\n- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.\n- It writes them, one per line, to <report>-<index>.txt in the directory it started in.\n- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.\n- A shard with no id writes an empty report, runs nothing and exits 0.\n\nCheck program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It collects the whole suite as the shard program does.\n- It reads <report>-<i>.txt, for i from 1 to count, in its working directory.\n- It prints one line per problem, sorted:\n  - \"Missed: <id>\": collected, and in no report.\n  - \"Twice: <id>\": in two reports or more.\n  - \"Unknown: <id>\": in a report, and not collected.\n  - \"No report: <file name>\".\n- It exits 1 when there is a problem.\n- Otherwise it prints \"Every one of the <n> tests ran in exactly one shard.\" and exits 0.",
    "done_when": "`uv run pytest tests/extension/adapter/git/pipeline/shard/check -n 2 -k github` passes. The rendered automerge job with an empty `shard-gate` is byte for byte the one of `tests/extension/adapter/git/pipeline/shard/fixture/github-python.txt`, once K11 wires the render.",
    "interface": "Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.\n\nA. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:\n- TEST_SHARDS_MIN: ClassVar[int] = 1\n- test_shards: int = Field(default=1, description=\"The number of parallel jobs the test step of each language pack runs in.\"). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.\n- @field_validator(\"test_shards\", mode=\"before\") def validate_test_shards(cls, value: JsonValue) -> int\n  - None gives 1.\n  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.\n  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards(\"Invalid git.test-shards: {value!r}.\", \"Give a whole number of at least 1.\").\n  - There is no upper bound.\n- The existing serialize_without_absent_pipeline also pops \"test-shards\" and \"test_shards\" while test_shards == 1, so a harness.yaml without the key is written back unchanged.\n- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.\n\nB. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.\n\nClassVars:\n- SHARD_FOLDER: ClassVar[str] = \"shard\"\n- JOB_PART: ClassVar[str] = \"job.yml\"\n- CHECK_PART: ClassVar[str] = \"check.yml\"\n- GROUP_PART: ClassVar[str] = \"group.yml\"\n- GATE_PART: ClassVar[str] = \"gate.txt\"\n- RUNNER_FOLDER: ClassVar[str] = \"runner\"\n- COLLECT_SUFFIX: ClassVar[str] = \"-collect.txt\"\n- RUN_SUFFIX: ClassVar[str] = \"-run.txt\"\n- SPLIT_STEP: ClassVar[str] = \"test\", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums\n- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = (\"install\",)\n- REPORT_PREFIX: ClassVar[str] = \"test-shard\"\n- LACK_OPERATION: ClassVar[str] = \"test-shards\"\n\nMethods:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.\n- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.\n- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.\n- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.\n- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.\n- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]\n  - Gives the first argument of the test step, in order, for which both <parts>/shard/runner/<argument>-collect.txt and <parts>/shard/runner/<argument>-run.txt exist.\n  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.\n  - Gives None when there is no test step or no such argument.\n- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f\"{job_id}-shard-{i}\" for i from 1 to count(config)].\n- def check_id(self, job_id: str) -> str: gives f\"{job_id}-shards\".\n- def report(self, job_id: str) -> str: gives f\"test-shard-{job_id}\" (REPORT_PREFIX, then the job id).\n- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]\n  - Fills <parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.\n  - When <parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.\n- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills <parts>/shard/check.yml and gives it with no trailing line feed.\n- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str\n  - Gives \"\" when enabled(config) is False, when checks is empty, or when <parts>/shard/gate.txt does not exist.\n  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.\n- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation\n  - operation is LACK_OPERATION; reason is f\"The language pack {pack} cannot split its tests on {host}.\"; instead is \"Its test step runs in one job.\"; off is False.\n  - Logs a WARNING.\n\nArguments of jobs and check:\n- name: the pack's display name, unquoted.\n- image: the image text the pipeline render chose, unquoted, empty when the host has none.\n- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.\n- folder: the POSIX folder the test step runs in, \".\" at the root.\n- step: the test step.\n- runner: the value runner gave.\n\nPlaceholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.\n- <parts>/shard/job.yml:\n  - id: bare, f\"{job_id}-shard-{i}\"\n  - name: quoted, f\"{name} (shard {i} of {count})\"\n  - image: quoted\n  - steps: raw, the lines joined by line feeds\n  - index: bare decimal i\n  - shards: bare decimal count\n  - collect: quoted, the runner's collect part filled\n  - run: quoted, the runner's run part filled\n  - folder: quoted\n  - report: quoted, report(job_id)\n- <parts>/shard/check.yml:\n  - id: bare, check_id(job_id)\n  - name: quoted, f\"{name} shards\"\n  - image: quoted\n  - steps: raw\n  - needs: json.dumps(job_ids(config, job_id))\n  - shards: bare decimal\n  - collect: quoted\n  - folder: quoted\n  - report: quoted\n- <parts>/shard/group.yml: jobs, raw.\n- <parts>/shard/gate.txt: check, a bare job id.\n- <parts>/shard/runner/<runner>-collect.txt and <runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.\n\nC. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:\n- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]\n- It behaves as today, and the placeholder values of its parts gain \"shard-gate\": ShardJobRender().gate(config, parts, checks or []).\n\nD. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.\n- render:\n  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.\n  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).\n  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.\n  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.\n  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.\n  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.\n- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]\n  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.\n  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).\n\nE. Templates, per host in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):\n- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.\n- Only Bitbucket has shard/group.yml, its parallel block.\n- Only GitHub has shard/gate.txt: a one-line condition, starting with \" && \", that needs.{{ check }}.result is 'success'.\n- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.\n- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.\n- pytest-run.txt is the command the selected ids are appended to: {{ command }}.\n- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.\n- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.\n- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.\n\nF. The two inline programs, with the same text on every host.\n\nEach is a Python 3 program:\n- It sits between a line ending with python3 - <<'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).\n- It holds no {{ }} placeholder and uses the standard library only.\n- It reads only environment variables, which its part sets from the placeholders.\n\nShard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.\n- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.\n- It writes them, one per line, to <report>-<index>.txt in the directory it started in.\n- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.\n- A shard with no id writes an empty report, runs nothing and exits 0.\n\nCheck program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It collects the whole suite as the shard program does.\n- It reads <report>-<i>.txt, for i from 1 to count, in its working directory.\n- It prints one line per problem, sorted:\n  - \"Missed: <id>\": collected, and in no report.\n  - \"Twice: <id>\": in two reports or more.\n  - \"Unknown: <id>\": in a report, and not collected.\n  - \"No report: <file name>\".\n- It exits 1 when there is a problem.\n- Otherwise it prints \"Every one of the <n> tests ran in exactly one shard.\" and exits 0.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K09",
    "title": "GitLab shard parts",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K04",
      "K05"
    ],
    "files": [
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/shard/job.yml",
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/shard/check.yml",
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/shard/runner/pytest-collect.txt",
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/shard/runner/pytest-run.txt"
    ],
    "brief": "Write GitLab's shard parts, as parts E and F of the pinned interface say, beside the existing parts in `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/`. Start from its `job.yml`, `step.yml`, `ci.yml` (stages) and `automerge.yml`. GitLab gets no `gate.txt` and no `group.yml`: its `needs:` already keeps the automerge job from running after a failed, cancelled or missing shard or check.\n\nThe parts:\n1. **`shard/job.yml`.** A job keyed `{{ id }}`, in the same stage and image as `job.yml`. It sets the `HSCAFFOLD_SHARD_*` variables from the placeholders in `variables:`, runs `{{ steps }}` then the shard program in a `python3 - <<'EOF'` heredoc, and keeps the report file `<report>-<index>.txt` in `artifacts: paths` with `when: always`.\n2. **`shard/check.yml`.** A job keyed `{{ id }}`, with `needs: {{ needs }}`, each need with its artefacts, so every report lands in the working directory. It runs `{{ steps }}` then the check program.\n3. **`shard/runner/pytest-collect.txt` and `shard/runner/pytest-run.txt`.** As pinned.\n\nThe program text must be identical to the GitHub and Bitbucket parts of tasks K08 and K10. Write it from part F: standard library only, the pinned variables only, no `{{ }}` inside.\n\nThe rendered pipeline must pass GitLab's schema in `tests/extension/adapter/git/pipeline/host_schema.py`. Never add a `rules` key to these jobs: `PipelineRender` leaves a job under `rules` out of the automerge `needs`.\n\nSpecifications:\n- REQ-T03-10, criteria 2, 3, 4 and 6 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md).\n- REQ-T03-06 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md).\n- D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).\n\nInterface (the tests and the code meet on it): Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.\n\nA. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:\n- TEST_SHARDS_MIN: ClassVar[int] = 1\n- test_shards: int = Field(default=1, description=\"The number of parallel jobs the test step of each language pack runs in.\"). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.\n- @field_validator(\"test_shards\", mode=\"before\") def validate_test_shards(cls, value: JsonValue) -> int\n  - None gives 1.\n  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.\n  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards(\"Invalid git.test-shards: {value!r}.\", \"Give a whole number of at least 1.\").\n  - There is no upper bound.\n- The existing serialize_without_absent_pipeline also pops \"test-shards\" and \"test_shards\" while test_shards == 1, so a harness.yaml without the key is written back unchanged.\n- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.\n\nB. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.\n\nClassVars:\n- SHARD_FOLDER: ClassVar[str] = \"shard\"\n- JOB_PART: ClassVar[str] = \"job.yml\"\n- CHECK_PART: ClassVar[str] = \"check.yml\"\n- GROUP_PART: ClassVar[str] = \"group.yml\"\n- GATE_PART: ClassVar[str] = \"gate.txt\"\n- RUNNER_FOLDER: ClassVar[str] = \"runner\"\n- COLLECT_SUFFIX: ClassVar[str] = \"-collect.txt\"\n- RUN_SUFFIX: ClassVar[str] = \"-run.txt\"\n- SPLIT_STEP: ClassVar[str] = \"test\", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums\n- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = (\"install\",)\n- REPORT_PREFIX: ClassVar[str] = \"test-shard\"\n- LACK_OPERATION: ClassVar[str] = \"test-shards\"\n\nMethods:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.\n- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.\n- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.\n- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.\n- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.\n- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]\n  - Gives the first argument of the test step, in order, for which both <parts>/shard/runner/<argument>-collect.txt and <parts>/shard/runner/<argument>-run.txt exist.\n  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.\n  - Gives None when there is no test step or no such argument.\n- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f\"{job_id}-shard-{i}\" for i from 1 to count(config)].\n- def check_id(self, job_id: str) -> str: gives f\"{job_id}-shards\".\n- def report(self, job_id: str) -> str: gives f\"test-shard-{job_id}\" (REPORT_PREFIX, then the job id).\n- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]\n  - Fills <parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.\n  - When <parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.\n- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills <parts>/shard/check.yml and gives it with no trailing line feed.\n- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str\n  - Gives \"\" when enabled(config) is False, when checks is empty, or when <parts>/shard/gate.txt does not exist.\n  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.\n- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation\n  - operation is LACK_OPERATION; reason is f\"The language pack {pack} cannot split its tests on {host}.\"; instead is \"Its test step runs in one job.\"; off is False.\n  - Logs a WARNING.\n\nArguments of jobs and check:\n- name: the pack's display name, unquoted.\n- image: the image text the pipeline render chose, unquoted, empty when the host has none.\n- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.\n- folder: the POSIX folder the test step runs in, \".\" at the root.\n- step: the test step.\n- runner: the value runner gave.\n\nPlaceholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.\n- <parts>/shard/job.yml:\n  - id: bare, f\"{job_id}-shard-{i}\"\n  - name: quoted, f\"{name} (shard {i} of {count})\"\n  - image: quoted\n  - steps: raw, the lines joined by line feeds\n  - index: bare decimal i\n  - shards: bare decimal count\n  - collect: quoted, the runner's collect part filled\n  - run: quoted, the runner's run part filled\n  - folder: quoted\n  - report: quoted, report(job_id)\n- <parts>/shard/check.yml:\n  - id: bare, check_id(job_id)\n  - name: quoted, f\"{name} shards\"\n  - image: quoted\n  - steps: raw\n  - needs: json.dumps(job_ids(config, job_id))\n  - shards: bare decimal\n  - collect: quoted\n  - folder: quoted\n  - report: quoted\n- <parts>/shard/group.yml: jobs, raw.\n- <parts>/shard/gate.txt: check, a bare job id.\n- <parts>/shard/runner/<runner>-collect.txt and <runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.\n\nC. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:\n- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]\n- It behaves as today, and the placeholder values of its parts gain \"shard-gate\": ShardJobRender().gate(config, parts, checks or []).\n\nD. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.\n- render:\n  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.\n  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).\n  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.\n  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.\n  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.\n  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.\n- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]\n  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.\n  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).\n\nE. Templates, per host in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):\n- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.\n- Only Bitbucket has shard/group.yml, its parallel block.\n- Only GitHub has shard/gate.txt: a one-line condition, starting with \" && \", that needs.{{ check }}.result is 'success'.\n- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.\n- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.\n- pytest-run.txt is the command the selected ids are appended to: {{ command }}.\n- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.\n- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.\n- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.\n\nF. The two inline programs, with the same text on every host.\n\nEach is a Python 3 program:\n- It sits between a line ending with python3 - <<'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).\n- It holds no {{ }} placeholder and uses the standard library only.\n- It reads only environment variables, which its part sets from the placeholders.\n\nShard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.\n- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.\n- It writes them, one per line, to <report>-<index>.txt in the directory it started in.\n- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.\n- A shard with no id writes an empty report, runs nothing and exits 0.\n\nCheck program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It collects the whole suite as the shard program does.\n- It reads <report>-<i>.txt, for i from 1 to count, in its working directory.\n- It prints one line per problem, sorted:\n  - \"Missed: <id>\": collected, and in no report.\n  - \"Twice: <id>\": in two reports or more.\n  - \"Unknown: <id>\": in a report, and not collected.\n  - \"No report: <file name>\".\n- It exits 1 when there is a problem.\n- Otherwise it prints \"Every one of the <n> tests ran in exactly one shard.\" and exits 0.",
    "done_when": "`uv run pytest tests/extension/adapter/git/pipeline/shard/check -n 2 -k gitlab` passes.",
    "interface": "Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.\n\nA. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:\n- TEST_SHARDS_MIN: ClassVar[int] = 1\n- test_shards: int = Field(default=1, description=\"The number of parallel jobs the test step of each language pack runs in.\"). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.\n- @field_validator(\"test_shards\", mode=\"before\") def validate_test_shards(cls, value: JsonValue) -> int\n  - None gives 1.\n  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.\n  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards(\"Invalid git.test-shards: {value!r}.\", \"Give a whole number of at least 1.\").\n  - There is no upper bound.\n- The existing serialize_without_absent_pipeline also pops \"test-shards\" and \"test_shards\" while test_shards == 1, so a harness.yaml without the key is written back unchanged.\n- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.\n\nB. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.\n\nClassVars:\n- SHARD_FOLDER: ClassVar[str] = \"shard\"\n- JOB_PART: ClassVar[str] = \"job.yml\"\n- CHECK_PART: ClassVar[str] = \"check.yml\"\n- GROUP_PART: ClassVar[str] = \"group.yml\"\n- GATE_PART: ClassVar[str] = \"gate.txt\"\n- RUNNER_FOLDER: ClassVar[str] = \"runner\"\n- COLLECT_SUFFIX: ClassVar[str] = \"-collect.txt\"\n- RUN_SUFFIX: ClassVar[str] = \"-run.txt\"\n- SPLIT_STEP: ClassVar[str] = \"test\", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums\n- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = (\"install\",)\n- REPORT_PREFIX: ClassVar[str] = \"test-shard\"\n- LACK_OPERATION: ClassVar[str] = \"test-shards\"\n\nMethods:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.\n- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.\n- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.\n- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.\n- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.\n- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]\n  - Gives the first argument of the test step, in order, for which both <parts>/shard/runner/<argument>-collect.txt and <parts>/shard/runner/<argument>-run.txt exist.\n  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.\n  - Gives None when there is no test step or no such argument.\n- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f\"{job_id}-shard-{i}\" for i from 1 to count(config)].\n- def check_id(self, job_id: str) -> str: gives f\"{job_id}-shards\".\n- def report(self, job_id: str) -> str: gives f\"test-shard-{job_id}\" (REPORT_PREFIX, then the job id).\n- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]\n  - Fills <parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.\n  - When <parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.\n- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills <parts>/shard/check.yml and gives it with no trailing line feed.\n- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str\n  - Gives \"\" when enabled(config) is False, when checks is empty, or when <parts>/shard/gate.txt does not exist.\n  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.\n- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation\n  - operation is LACK_OPERATION; reason is f\"The language pack {pack} cannot split its tests on {host}.\"; instead is \"Its test step runs in one job.\"; off is False.\n  - Logs a WARNING.\n\nArguments of jobs and check:\n- name: the pack's display name, unquoted.\n- image: the image text the pipeline render chose, unquoted, empty when the host has none.\n- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.\n- folder: the POSIX folder the test step runs in, \".\" at the root.\n- step: the test step.\n- runner: the value runner gave.\n\nPlaceholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.\n- <parts>/shard/job.yml:\n  - id: bare, f\"{job_id}-shard-{i}\"\n  - name: quoted, f\"{name} (shard {i} of {count})\"\n  - image: quoted\n  - steps: raw, the lines joined by line feeds\n  - index: bare decimal i\n  - shards: bare decimal count\n  - collect: quoted, the runner's collect part filled\n  - run: quoted, the runner's run part filled\n  - folder: quoted\n  - report: quoted, report(job_id)\n- <parts>/shard/check.yml:\n  - id: bare, check_id(job_id)\n  - name: quoted, f\"{name} shards\"\n  - image: quoted\n  - steps: raw\n  - needs: json.dumps(job_ids(config, job_id))\n  - shards: bare decimal\n  - collect: quoted\n  - folder: quoted\n  - report: quoted\n- <parts>/shard/group.yml: jobs, raw.\n- <parts>/shard/gate.txt: check, a bare job id.\n- <parts>/shard/runner/<runner>-collect.txt and <runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.\n\nC. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:\n- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]\n- It behaves as today, and the placeholder values of its parts gain \"shard-gate\": ShardJobRender().gate(config, parts, checks or []).\n\nD. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.\n- render:\n  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.\n  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).\n  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.\n  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.\n  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.\n  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.\n- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]\n  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.\n  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).\n\nE. Templates, per host in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):\n- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.\n- Only Bitbucket has shard/group.yml, its parallel block.\n- Only GitHub has shard/gate.txt: a one-line condition, starting with \" && \", that needs.{{ check }}.result is 'success'.\n- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.\n- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.\n- pytest-run.txt is the command the selected ids are appended to: {{ command }}.\n- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.\n- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.\n- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.\n\nF. The two inline programs, with the same text on every host.\n\nEach is a Python 3 program:\n- It sits between a line ending with python3 - <<'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).\n- It holds no {{ }} placeholder and uses the standard library only.\n- It reads only environment variables, which its part sets from the placeholders.\n\nShard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.\n- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.\n- It writes them, one per line, to <report>-<index>.txt in the directory it started in.\n- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.\n- A shard with no id writes an empty report, runs nothing and exits 0.\n\nCheck program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It collects the whole suite as the shard program does.\n- It reads <report>-<i>.txt, for i from 1 to count, in its working directory.\n- It prints one line per problem, sorted:\n  - \"Missed: <id>\": collected, and in no report.\n  - \"Twice: <id>\": in two reports or more.\n  - \"Unknown: <id>\": in a report, and not collected.\n  - \"No report: <file name>\".\n- It exits 1 when there is a problem.\n- Otherwise it prints \"Every one of the <n> tests ran in exactly one shard.\" and exits 0.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Bitbucket shard parts and parallel group",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K04",
      "K05"
    ],
    "files": [
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/job.yml",
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/check.yml",
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/group.yml",
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/runner/pytest-collect.txt",
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/runner/pytest-run.txt"
    ],
    "brief": "Write Bitbucket's shard parts, as parts E and F of the pinned interface say, beside the existing parts in `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/`. Start from its `ci.yml`, `job.yml`, `step.yml` and `automerge.yml`: Bitbucket's steps are list items that run in order, and the automerge step starts once every step before it has passed. Bitbucket gets no `gate.txt`.\n\nThe parts:\n1. **`shard/job.yml`.** One `- step:` item named `{{ name }}`, with `image: {{ image }}`. It exports the `HSCAFFOLD_SHARD_*` variables from the placeholders, as `automerge.yml` exports its own, runs `{{ steps }}` then the shard program in a `python3 - <<'EOF'` heredoc, and declares the report file `<report>-<index>.txt` in `artifacts`. The `id` value is not a Bitbucket key: keep it in a comment, as `automerge.yml` keeps `needs`.\n2. **`shard/group.yml`.** The `- parallel:` block, with its `steps:` holding `{{ jobs }}`, indented so that the filled shard steps are valid inside it.\n3. **`shard/check.yml`.** One `- step:` after the group. It runs `{{ steps }}` then the check program. The artefacts of the earlier steps land in its working directory. Keep `{{ needs }}` and `{{ id }}` in a comment.\n4. **`shard/runner/pytest-collect.txt` and `shard/runner/pytest-run.txt`.** As pinned.\n\nThe program text must be identical to the GitHub and GitLab parts of tasks K08 and K09. Write it from part F: standard library only, the pinned variables only, no `{{ }}` inside.\n\nThe rendered pipeline must pass Bitbucket's schema in `tests/extension/adapter/git/pipeline/host_schema.py`.\n\nSpecifications:\n- REQ-T03-10, criteria 2, 3, 4 and 6 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md).\n- REQ-T03-06 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md).\n- D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).\n\nInterface (the tests and the code meet on it): Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.\n\nA. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:\n- TEST_SHARDS_MIN: ClassVar[int] = 1\n- test_shards: int = Field(default=1, description=\"The number of parallel jobs the test step of each language pack runs in.\"). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.\n- @field_validator(\"test_shards\", mode=\"before\") def validate_test_shards(cls, value: JsonValue) -> int\n  - None gives 1.\n  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.\n  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards(\"Invalid git.test-shards: {value!r}.\", \"Give a whole number of at least 1.\").\n  - There is no upper bound.\n- The existing serialize_without_absent_pipeline also pops \"test-shards\" and \"test_shards\" while test_shards == 1, so a harness.yaml without the key is written back unchanged.\n- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.\n\nB. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.\n\nClassVars:\n- SHARD_FOLDER: ClassVar[str] = \"shard\"\n- JOB_PART: ClassVar[str] = \"job.yml\"\n- CHECK_PART: ClassVar[str] = \"check.yml\"\n- GROUP_PART: ClassVar[str] = \"group.yml\"\n- GATE_PART: ClassVar[str] = \"gate.txt\"\n- RUNNER_FOLDER: ClassVar[str] = \"runner\"\n- COLLECT_SUFFIX: ClassVar[str] = \"-collect.txt\"\n- RUN_SUFFIX: ClassVar[str] = \"-run.txt\"\n- SPLIT_STEP: ClassVar[str] = \"test\", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums\n- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = (\"install\",)\n- REPORT_PREFIX: ClassVar[str] = \"test-shard\"\n- LACK_OPERATION: ClassVar[str] = \"test-shards\"\n\nMethods:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.\n- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.\n- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.\n- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.\n- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.\n- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]\n  - Gives the first argument of the test step, in order, for which both <parts>/shard/runner/<argument>-collect.txt and <parts>/shard/runner/<argument>-run.txt exist.\n  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.\n  - Gives None when there is no test step or no such argument.\n- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f\"{job_id}-shard-{i}\" for i from 1 to count(config)].\n- def check_id(self, job_id: str) -> str: gives f\"{job_id}-shards\".\n- def report(self, job_id: str) -> str: gives f\"test-shard-{job_id}\" (REPORT_PREFIX, then the job id).\n- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]\n  - Fills <parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.\n  - When <parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.\n- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills <parts>/shard/check.yml and gives it with no trailing line feed.\n- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str\n  - Gives \"\" when enabled(config) is False, when checks is empty, or when <parts>/shard/gate.txt does not exist.\n  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.\n- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation\n  - operation is LACK_OPERATION; reason is f\"The language pack {pack} cannot split its tests on {host}.\"; instead is \"Its test step runs in one job.\"; off is False.\n  - Logs a WARNING.\n\nArguments of jobs and check:\n- name: the pack's display name, unquoted.\n- image: the image text the pipeline render chose, unquoted, empty when the host has none.\n- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.\n- folder: the POSIX folder the test step runs in, \".\" at the root.\n- step: the test step.\n- runner: the value runner gave.\n\nPlaceholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.\n- <parts>/shard/job.yml:\n  - id: bare, f\"{job_id}-shard-{i}\"\n  - name: quoted, f\"{name} (shard {i} of {count})\"\n  - image: quoted\n  - steps: raw, the lines joined by line feeds\n  - index: bare decimal i\n  - shards: bare decimal count\n  - collect: quoted, the runner's collect part filled\n  - run: quoted, the runner's run part filled\n  - folder: quoted\n  - report: quoted, report(job_id)\n- <parts>/shard/check.yml:\n  - id: bare, check_id(job_id)\n  - name: quoted, f\"{name} shards\"\n  - image: quoted\n  - steps: raw\n  - needs: json.dumps(job_ids(config, job_id))\n  - shards: bare decimal\n  - collect: quoted\n  - folder: quoted\n  - report: quoted\n- <parts>/shard/group.yml: jobs, raw.\n- <parts>/shard/gate.txt: check, a bare job id.\n- <parts>/shard/runner/<runner>-collect.txt and <runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.\n\nC. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:\n- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]\n- It behaves as today, and the placeholder values of its parts gain \"shard-gate\": ShardJobRender().gate(config, parts, checks or []).\n\nD. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.\n- render:\n  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.\n  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).\n  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.\n  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.\n  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.\n  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.\n- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]\n  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.\n  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).\n\nE. Templates, per host in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):\n- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.\n- Only Bitbucket has shard/group.yml, its parallel block.\n- Only GitHub has shard/gate.txt: a one-line condition, starting with \" && \", that needs.{{ check }}.result is 'success'.\n- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.\n- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.\n- pytest-run.txt is the command the selected ids are appended to: {{ command }}.\n- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.\n- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.\n- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.\n\nF. The two inline programs, with the same text on every host.\n\nEach is a Python 3 program:\n- It sits between a line ending with python3 - <<'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).\n- It holds no {{ }} placeholder and uses the standard library only.\n- It reads only environment variables, which its part sets from the placeholders.\n\nShard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.\n- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.\n- It writes them, one per line, to <report>-<index>.txt in the directory it started in.\n- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.\n- A shard with no id writes an empty report, runs nothing and exits 0.\n\nCheck program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It collects the whole suite as the shard program does.\n- It reads <report>-<i>.txt, for i from 1 to count, in its working directory.\n- It prints one line per problem, sorted:\n  - \"Missed: <id>\": collected, and in no report.\n  - \"Twice: <id>\": in two reports or more.\n  - \"Unknown: <id>\": in a report, and not collected.\n  - \"No report: <file name>\".\n- It exits 1 when there is a problem.\n- Otherwise it prints \"Every one of the <n> tests ran in exactly one shard.\" and exits 0.",
    "done_when": "`uv run pytest tests/extension/adapter/git/pipeline/shard/check -n 2 -k bitbucket` passes.",
    "interface": "Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.\n\nA. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:\n- TEST_SHARDS_MIN: ClassVar[int] = 1\n- test_shards: int = Field(default=1, description=\"The number of parallel jobs the test step of each language pack runs in.\"). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.\n- @field_validator(\"test_shards\", mode=\"before\") def validate_test_shards(cls, value: JsonValue) -> int\n  - None gives 1.\n  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.\n  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards(\"Invalid git.test-shards: {value!r}.\", \"Give a whole number of at least 1.\").\n  - There is no upper bound.\n- The existing serialize_without_absent_pipeline also pops \"test-shards\" and \"test_shards\" while test_shards == 1, so a harness.yaml without the key is written back unchanged.\n- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.\n\nB. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.\n\nClassVars:\n- SHARD_FOLDER: ClassVar[str] = \"shard\"\n- JOB_PART: ClassVar[str] = \"job.yml\"\n- CHECK_PART: ClassVar[str] = \"check.yml\"\n- GROUP_PART: ClassVar[str] = \"group.yml\"\n- GATE_PART: ClassVar[str] = \"gate.txt\"\n- RUNNER_FOLDER: ClassVar[str] = \"runner\"\n- COLLECT_SUFFIX: ClassVar[str] = \"-collect.txt\"\n- RUN_SUFFIX: ClassVar[str] = \"-run.txt\"\n- SPLIT_STEP: ClassVar[str] = \"test\", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums\n- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = (\"install\",)\n- REPORT_PREFIX: ClassVar[str] = \"test-shard\"\n- LACK_OPERATION: ClassVar[str] = \"test-shards\"\n\nMethods:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.\n- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.\n- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.\n- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.\n- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.\n- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]\n  - Gives the first argument of the test step, in order, for which both <parts>/shard/runner/<argument>-collect.txt and <parts>/shard/runner/<argument>-run.txt exist.\n  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.\n  - Gives None when there is no test step or no such argument.\n- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f\"{job_id}-shard-{i}\" for i from 1 to count(config)].\n- def check_id(self, job_id: str) -> str: gives f\"{job_id}-shards\".\n- def report(self, job_id: str) -> str: gives f\"test-shard-{job_id}\" (REPORT_PREFIX, then the job id).\n- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]\n  - Fills <parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.\n  - When <parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.\n- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills <parts>/shard/check.yml and gives it with no trailing line feed.\n- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str\n  - Gives \"\" when enabled(config) is False, when checks is empty, or when <parts>/shard/gate.txt does not exist.\n  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.\n- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation\n  - operation is LACK_OPERATION; reason is f\"The language pack {pack} cannot split its tests on {host}.\"; instead is \"Its test step runs in one job.\"; off is False.\n  - Logs a WARNING.\n\nArguments of jobs and check:\n- name: the pack's display name, unquoted.\n- image: the image text the pipeline render chose, unquoted, empty when the host has none.\n- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.\n- folder: the POSIX folder the test step runs in, \".\" at the root.\n- step: the test step.\n- runner: the value runner gave.\n\nPlaceholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.\n- <parts>/shard/job.yml:\n  - id: bare, f\"{job_id}-shard-{i}\"\n  - name: quoted, f\"{name} (shard {i} of {count})\"\n  - image: quoted\n  - steps: raw, the lines joined by line feeds\n  - index: bare decimal i\n  - shards: bare decimal count\n  - collect: quoted, the runner's collect part filled\n  - run: quoted, the runner's run part filled\n  - folder: quoted\n  - report: quoted, report(job_id)\n- <parts>/shard/check.yml:\n  - id: bare, check_id(job_id)\n  - name: quoted, f\"{name} shards\"\n  - image: quoted\n  - steps: raw\n  - needs: json.dumps(job_ids(config, job_id))\n  - shards: bare decimal\n  - collect: quoted\n  - folder: quoted\n  - report: quoted\n- <parts>/shard/group.yml: jobs, raw.\n- <parts>/shard/gate.txt: check, a bare job id.\n- <parts>/shard/runner/<runner>-collect.txt and <runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.\n\nC. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:\n- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]\n- It behaves as today, and the placeholder values of its parts gain \"shard-gate\": ShardJobRender().gate(config, parts, checks or []).\n\nD. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.\n- render:\n  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.\n  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).\n  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.\n  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.\n  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.\n  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.\n- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]\n  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.\n  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).\n\nE. Templates, per host in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):\n- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.\n- Only Bitbucket has shard/group.yml, its parallel block.\n- Only GitHub has shard/gate.txt: a one-line condition, starting with \" && \", that needs.{{ check }}.result is 'success'.\n- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.\n- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.\n- pytest-run.txt is the command the selected ids are appended to: {{ command }}.\n- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.\n- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.\n- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.\n\nF. The two inline programs, with the same text on every host.\n\nEach is a Python 3 program:\n- It sits between a line ending with python3 - <<'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).\n- It holds no {{ }} placeholder and uses the standard library only.\n- It reads only environment variables, which its part sets from the placeholders.\n\nShard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.\n- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.\n- It writes them, one per line, to <report>-<index>.txt in the directory it started in.\n- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.\n- A shard with no id writes an empty report, runs nothing and exits 0.\n\nCheck program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It collects the whole suite as the shard program does.\n- It reads <report>-<i>.txt, for i from 1 to count, in its working directory.\n- It prints one line per problem, sorted:\n  - \"Missed: <id>\": collected, and in no report.\n  - \"Twice: <id>\": in two reports or more.\n  - \"Unknown: <id>\": in a report, and not collected.\n  - \"No report: <file name>\".\n- It exits 1 when there is a problem.\n- Otherwise it prints \"Every one of the <n> tests ran in exactly one shard.\" and exits 0.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K07",
    "title": "ShardJobRender, the shard jobs, check and gate of a pipeline",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K06"
    ],
    "files": [
      "src/hscaffold/module/setup/generation/pipeline/shard/__init__.py",
      "src/hscaffold/module/setup/generation/pipeline/shard/shard.py"
    ],
    "brief": "Create `ShardJobRender` in the new package `src/hscaffold/module/setup/generation/pipeline/shard/`, exactly as part B of the pinned interface says. Model it on `AutomergeJobRender` in `src/hscaffold/module/setup/generation/pipeline/automerge/automerge.py`.\n\nFile shape:\n- One class, ClassVar constants, and the logger taken last and stored by the class itself.\n- The two banners, with private helpers first.\n- Google docstrings with `Attributes:`, `Args:`, `Returns:` and `Raises:`.\n\nRendering:\n- The parts are filled with `TemplateRenderer().fill` of `hscaffold.engine.managed.file.template.template`, and values are quoted with `json.dumps(..., ensure_ascii=False)`.\n- The code never branches on a host's name: a host differs only by the parts it has (group.yml, gate.txt).\n\nLogging:\n- DEBUG for decisions: runner found or not, group or not.\n- INFO for what was rendered, with counts only, never a file's content.\n- `lack` logs a WARNING.\n\nThe test step is the `CiStep` named `test` (`LanguageCommand.TEST`). Build `shlex.join(step.arguments)` for the runner parts.\n\nSpecifications:\n- REQ-T03-10, criteria 2, 3 and 5 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md).\n- REQ-T03-06 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md).\n- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).\n- D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).\n\nThe tests are `tests/module/setup/generation/pipeline/shard/test_shard.py`.\n\nInterface (the tests and the code meet on it): Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.\n\nA. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:\n- TEST_SHARDS_MIN: ClassVar[int] = 1\n- test_shards: int = Field(default=1, description=\"The number of parallel jobs the test step of each language pack runs in.\"). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.\n- @field_validator(\"test_shards\", mode=\"before\") def validate_test_shards(cls, value: JsonValue) -> int\n  - None gives 1.\n  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.\n  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards(\"Invalid git.test-shards: {value!r}.\", \"Give a whole number of at least 1.\").\n  - There is no upper bound.\n- The existing serialize_without_absent_pipeline also pops \"test-shards\" and \"test_shards\" while test_shards == 1, so a harness.yaml without the key is written back unchanged.\n- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.\n\nB. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.\n\nClassVars:\n- SHARD_FOLDER: ClassVar[str] = \"shard\"\n- JOB_PART: ClassVar[str] = \"job.yml\"\n- CHECK_PART: ClassVar[str] = \"check.yml\"\n- GROUP_PART: ClassVar[str] = \"group.yml\"\n- GATE_PART: ClassVar[str] = \"gate.txt\"\n- RUNNER_FOLDER: ClassVar[str] = \"runner\"\n- COLLECT_SUFFIX: ClassVar[str] = \"-collect.txt\"\n- RUN_SUFFIX: ClassVar[str] = \"-run.txt\"\n- SPLIT_STEP: ClassVar[str] = \"test\", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums\n- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = (\"install\",)\n- REPORT_PREFIX: ClassVar[str] = \"test-shard\"\n- LACK_OPERATION: ClassVar[str] = \"test-shards\"\n\nMethods:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.\n- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.\n- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.\n- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.\n- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.\n- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]\n  - Gives the first argument of the test step, in order, for which both <parts>/shard/runner/<argument>-collect.txt and <parts>/shard/runner/<argument>-run.txt exist.\n  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.\n  - Gives None when there is no test step or no such argument.\n- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f\"{job_id}-shard-{i}\" for i from 1 to count(config)].\n- def check_id(self, job_id: str) -> str: gives f\"{job_id}-shards\".\n- def report(self, job_id: str) -> str: gives f\"test-shard-{job_id}\" (REPORT_PREFIX, then the job id).\n- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]\n  - Fills <parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.\n  - When <parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.\n- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills <parts>/shard/check.yml and gives it with no trailing line feed.\n- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str\n  - Gives \"\" when enabled(config) is False, when checks is empty, or when <parts>/shard/gate.txt does not exist.\n  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.\n- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation\n  - operation is LACK_OPERATION; reason is f\"The language pack {pack} cannot split its tests on {host}.\"; instead is \"Its test step runs in one job.\"; off is False.\n  - Logs a WARNING.\n\nArguments of jobs and check:\n- name: the pack's display name, unquoted.\n- image: the image text the pipeline render chose, unquoted, empty when the host has none.\n- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.\n- folder: the POSIX folder the test step runs in, \".\" at the root.\n- step: the test step.\n- runner: the value runner gave.\n\nPlaceholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.\n- <parts>/shard/job.yml:\n  - id: bare, f\"{job_id}-shard-{i}\"\n  - name: quoted, f\"{name} (shard {i} of {count})\"\n  - image: quoted\n  - steps: raw, the lines joined by line feeds\n  - index: bare decimal i\n  - shards: bare decimal count\n  - collect: quoted, the runner's collect part filled\n  - run: quoted, the runner's run part filled\n  - folder: quoted\n  - report: quoted, report(job_id)\n- <parts>/shard/check.yml:\n  - id: bare, check_id(job_id)\n  - name: quoted, f\"{name} shards\"\n  - image: quoted\n  - steps: raw\n  - needs: json.dumps(job_ids(config, job_id))\n  - shards: bare decimal\n  - collect: quoted\n  - folder: quoted\n  - report: quoted\n- <parts>/shard/group.yml: jobs, raw.\n- <parts>/shard/gate.txt: check, a bare job id.\n- <parts>/shard/runner/<runner>-collect.txt and <runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.\n\nC. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:\n- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]\n- It behaves as today, and the placeholder values of its parts gain \"shard-gate\": ShardJobRender().gate(config, parts, checks or []).\n\nD. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.\n- render:\n  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.\n  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).\n  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.\n  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.\n  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.\n  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.\n- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]\n  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.\n  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).\n\nE. Templates, per host in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):\n- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.\n- Only Bitbucket has shard/group.yml, its parallel block.\n- Only GitHub has shard/gate.txt: a one-line condition, starting with \" && \", that needs.{{ check }}.result is 'success'.\n- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.\n- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.\n- pytest-run.txt is the command the selected ids are appended to: {{ command }}.\n- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.\n- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.\n- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.\n\nF. The two inline programs, with the same text on every host.\n\nEach is a Python 3 program:\n- It sits between a line ending with python3 - <<'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).\n- It holds no {{ }} placeholder and uses the standard library only.\n- It reads only environment variables, which its part sets from the placeholders.\n\nShard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.\n- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.\n- It writes them, one per line, to <report>-<index>.txt in the directory it started in.\n- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.\n- A shard with no id writes an empty report, runs nothing and exits 0.\n\nCheck program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It collects the whole suite as the shard program does.\n- It reads <report>-<i>.txt, for i from 1 to count, in its working directory.\n- It prints one line per problem, sorted:\n  - \"Missed: <id>\": collected, and in no report.\n  - \"Twice: <id>\": in two reports or more.\n  - \"Unknown: <id>\": in a report, and not collected.\n  - \"No report: <file name>\".\n- It exits 1 when there is a problem.\n- Otherwise it prints \"Every one of the <n> tests ran in exactly one shard.\" and exits 0.",
    "done_when": "`uv run pytest tests/module/setup/generation/pipeline/shard -n 2` passes, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.\n\nA. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:\n- TEST_SHARDS_MIN: ClassVar[int] = 1\n- test_shards: int = Field(default=1, description=\"The number of parallel jobs the test step of each language pack runs in.\"). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.\n- @field_validator(\"test_shards\", mode=\"before\") def validate_test_shards(cls, value: JsonValue) -> int\n  - None gives 1.\n  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.\n  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards(\"Invalid git.test-shards: {value!r}.\", \"Give a whole number of at least 1.\").\n  - There is no upper bound.\n- The existing serialize_without_absent_pipeline also pops \"test-shards\" and \"test_shards\" while test_shards == 1, so a harness.yaml without the key is written back unchanged.\n- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.\n\nB. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.\n\nClassVars:\n- SHARD_FOLDER: ClassVar[str] = \"shard\"\n- JOB_PART: ClassVar[str] = \"job.yml\"\n- CHECK_PART: ClassVar[str] = \"check.yml\"\n- GROUP_PART: ClassVar[str] = \"group.yml\"\n- GATE_PART: ClassVar[str] = \"gate.txt\"\n- RUNNER_FOLDER: ClassVar[str] = \"runner\"\n- COLLECT_SUFFIX: ClassVar[str] = \"-collect.txt\"\n- RUN_SUFFIX: ClassVar[str] = \"-run.txt\"\n- SPLIT_STEP: ClassVar[str] = \"test\", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums\n- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = (\"install\",)\n- REPORT_PREFIX: ClassVar[str] = \"test-shard\"\n- LACK_OPERATION: ClassVar[str] = \"test-shards\"\n\nMethods:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.\n- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.\n- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.\n- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.\n- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.\n- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]\n  - Gives the first argument of the test step, in order, for which both <parts>/shard/runner/<argument>-collect.txt and <parts>/shard/runner/<argument>-run.txt exist.\n  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.\n  - Gives None when there is no test step or no such argument.\n- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f\"{job_id}-shard-{i}\" for i from 1 to count(config)].\n- def check_id(self, job_id: str) -> str: gives f\"{job_id}-shards\".\n- def report(self, job_id: str) -> str: gives f\"test-shard-{job_id}\" (REPORT_PREFIX, then the job id).\n- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]\n  - Fills <parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.\n  - When <parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.\n- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills <parts>/shard/check.yml and gives it with no trailing line feed.\n- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str\n  - Gives \"\" when enabled(config) is False, when checks is empty, or when <parts>/shard/gate.txt does not exist.\n  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.\n- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation\n  - operation is LACK_OPERATION; reason is f\"The language pack {pack} cannot split its tests on {host}.\"; instead is \"Its test step runs in one job.\"; off is False.\n  - Logs a WARNING.\n\nArguments of jobs and check:\n- name: the pack's display name, unquoted.\n- image: the image text the pipeline render chose, unquoted, empty when the host has none.\n- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.\n- folder: the POSIX folder the test step runs in, \".\" at the root.\n- step: the test step.\n- runner: the value runner gave.\n\nPlaceholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.\n- <parts>/shard/job.yml:\n  - id: bare, f\"{job_id}-shard-{i}\"\n  - name: quoted, f\"{name} (shard {i} of {count})\"\n  - image: quoted\n  - steps: raw, the lines joined by line feeds\n  - index: bare decimal i\n  - shards: bare decimal count\n  - collect: quoted, the runner's collect part filled\n  - run: quoted, the runner's run part filled\n  - folder: quoted\n  - report: quoted, report(job_id)\n- <parts>/shard/check.yml:\n  - id: bare, check_id(job_id)\n  - name: quoted, f\"{name} shards\"\n  - image: quoted\n  - steps: raw\n  - needs: json.dumps(job_ids(config, job_id))\n  - shards: bare decimal\n  - collect: quoted\n  - folder: quoted\n  - report: quoted\n- <parts>/shard/group.yml: jobs, raw.\n- <parts>/shard/gate.txt: check, a bare job id.\n- <parts>/shard/runner/<runner>-collect.txt and <runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.\n\nC. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:\n- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]\n- It behaves as today, and the placeholder values of its parts gain \"shard-gate\": ShardJobRender().gate(config, parts, checks or []).\n\nD. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.\n- render:\n  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.\n  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).\n  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.\n  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.\n  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.\n  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.\n- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]\n  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.\n  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).\n\nE. Templates, per host in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):\n- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.\n- Only Bitbucket has shard/group.yml, its parallel block.\n- Only GitHub has shard/gate.txt: a one-line condition, starting with \" && \", that needs.{{ check }}.result is 'success'.\n- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.\n- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.\n- pytest-run.txt is the command the selected ids are appended to: {{ command }}.\n- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.\n- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.\n- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.\n\nF. The two inline programs, with the same text on every host.\n\nEach is a Python 3 program:\n- It sits between a line ending with python3 - <<'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).\n- It holds no {{ }} placeholder and uses the standard library only.\n- It reads only environment variables, which its part sets from the placeholders.\n\nShard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.\n- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.\n- It writes them, one per line, to <report>-<index>.txt in the directory it started in.\n- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.\n- A shard with no id writes an empty report, runs nothing and exits 0.\n\nCheck program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It collects the whole suite as the shard program does.\n- It reads <report>-<i>.txt, for i from 1 to count, in its working directory.\n- It prints one line per problem, sorted:\n  - \"Missed: <id>\": collected, and in no report.\n  - \"Twice: <id>\": in two reports or more.\n  - \"Unknown: <id>\": in a report, and not collected.\n  - \"No report: <file name>\".\n- It exits 1 when there is a problem.\n- Otherwise it prints \"Every one of the <n> tests ran in exactly one shard.\" and exits 0.",
    "changes": [],
    "wave": 3
  },
  {
    "id": "K12",
    "title": "Document git.test-shards in the configuration page and the config models README",
    "agent": "doc-writer",
    "depends_on": [
      "K06"
    ],
    "files": [
      "docs/technical/configuration.md",
      "src/hscaffold/model/core/config/README.md"
    ],
    "brief": "Document the Proposed key `git.test-shards`, whose model is `GitConfig` in `src/hscaffold/model/core/config/git/config.py`.\n\n- **`docs/technical/configuration.md`, git section.** Add a row for the key, in the style of the section's other keys. Give:\n  - its default, 1, and that leaving it out or setting 1 gives today's pipeline byte for byte;\n  - its rule, a whole number of at least 1, refused with `SEGitConfigInvalidTestShards`;\n  - that it is left out of a written `harness.yaml` while it is 1;\n  - what it does above 1: the test step of each language pack runs in that number of parallel jobs, a check compares what the shards ran with the whole suite, and the automerge gate waits for every shard and the check;\n  - that it is Proposed, waiting for the owner's confirmation.\n- **`src/hscaffold/model/core/config/README.md`.** Update it where it describes `GitConfig` and its fields, in the shape the `readme` skill gives (`.claude/skills/readme/`). Do not draw or touch any `.graphify/` folder.\n\nSpecifications:\n- REQ-T03-10 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md).\n- D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nWrite plain British English, with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` prints nothing, and the git section of `docs/technical/configuration.md` lists `test-shards` with its default and its rule.",
    "interface": "",
    "changes": [],
    "wave": 3
  },
  {
    "id": "K11",
    "title": "Wire the shards into PipelineRender and the automerge gate",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K04",
      "K07",
      "K08",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/setup/generation/pipeline/render.py",
      "src/hscaffold/module/setup/generation/pipeline/automerge/automerge.py"
    ],
    "brief": "Wire `ShardJobRender` into the pipeline render, as parts C and D of the pinned interface say.\n\n1. **`automerge.py`.**\n   - `AutomergeJobRender.jobs` gains `checks: Optional[List[str]] = None`.\n   - `_values` gains the `shard-gate` value, `ShardJobRender().gate(config, parts, checks or [])`, so GitHub's `automerge.yml` placeholder is filled. It is \"\" with one shard.\n   - Update the docstrings.\n2. **`render.py`.**\n   - In `_jobs`, when `ShardJobRender().enabled(config)` is True, each pack folder job whose steps have a runner on the host is handled as follows:\n     - Fill the pack job from `once(steps)`.\n     - Build the repeated lines: the job's tool set-ups (`_tools`, `_image`, `_setups`) then the `step.yml` of each `repeated(steps)` step, filled as `_job` fills its steps. Extract a private helper for that, rather than copying code.\n     - Append `jobs(...)`, then `check(...)`. Pass the pack's display name, the chosen image, those lines, `_folder_of(folder, test_step)`, the test step and the runner.\n   - A pack with a test step and no runner keeps today's job, and a WARNING is logged.\n   - Collect the check ids, and pass them through `_pull_jobs` to `AutomergeJobRender.jobs(..., checks=...)`.\n   - Add the public `shard_lacks(config)`, modelled on `rebase_lack`: one `ShardJobRender().lack(host, pack)` per pack with a test step and no runner on the host, where host is `DISPLAY_NAME` or else `ID`. It gives an empty list with one shard or when the host gives no pipeline.\n   - With the key absent or 1, no new code path may change one byte of the output.\n   - Keep \"a host differs only by its templates\": no branch on a host's name.\n   - Async after sync, the two banners, docstrings and logging as `AGENT.md` says.\n\nImporters of the changed `AutomergeJobRender.jobs`: `render.py` (this task) and `tests/module/setup/generation/pipeline/automerge/test_automerge.py` (task K04). The new parameter is optional, so other callers stay valid.\n\nSpecifications:\n- REQ-T03-10, criteria 1 to 6 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md).\n- REQ-T03-06 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).\n- D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).\n- The git-host interface (docs/technical/interfaces/git-host.md).\n\nInterface (the tests and the code meet on it): Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.\n\nA. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:\n- TEST_SHARDS_MIN: ClassVar[int] = 1\n- test_shards: int = Field(default=1, description=\"The number of parallel jobs the test step of each language pack runs in.\"). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.\n- @field_validator(\"test_shards\", mode=\"before\") def validate_test_shards(cls, value: JsonValue) -> int\n  - None gives 1.\n  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.\n  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards(\"Invalid git.test-shards: {value!r}.\", \"Give a whole number of at least 1.\").\n  - There is no upper bound.\n- The existing serialize_without_absent_pipeline also pops \"test-shards\" and \"test_shards\" while test_shards == 1, so a harness.yaml without the key is written back unchanged.\n- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.\n\nB. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.\n\nClassVars:\n- SHARD_FOLDER: ClassVar[str] = \"shard\"\n- JOB_PART: ClassVar[str] = \"job.yml\"\n- CHECK_PART: ClassVar[str] = \"check.yml\"\n- GROUP_PART: ClassVar[str] = \"group.yml\"\n- GATE_PART: ClassVar[str] = \"gate.txt\"\n- RUNNER_FOLDER: ClassVar[str] = \"runner\"\n- COLLECT_SUFFIX: ClassVar[str] = \"-collect.txt\"\n- RUN_SUFFIX: ClassVar[str] = \"-run.txt\"\n- SPLIT_STEP: ClassVar[str] = \"test\", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums\n- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = (\"install\",)\n- REPORT_PREFIX: ClassVar[str] = \"test-shard\"\n- LACK_OPERATION: ClassVar[str] = \"test-shards\"\n\nMethods:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.\n- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.\n- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.\n- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.\n- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.\n- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]\n  - Gives the first argument of the test step, in order, for which both <parts>/shard/runner/<argument>-collect.txt and <parts>/shard/runner/<argument>-run.txt exist.\n  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.\n  - Gives None when there is no test step or no such argument.\n- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f\"{job_id}-shard-{i}\" for i from 1 to count(config)].\n- def check_id(self, job_id: str) -> str: gives f\"{job_id}-shards\".\n- def report(self, job_id: str) -> str: gives f\"test-shard-{job_id}\" (REPORT_PREFIX, then the job id).\n- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]\n  - Fills <parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.\n  - When <parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.\n- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills <parts>/shard/check.yml and gives it with no trailing line feed.\n- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str\n  - Gives \"\" when enabled(config) is False, when checks is empty, or when <parts>/shard/gate.txt does not exist.\n  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.\n- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation\n  - operation is LACK_OPERATION; reason is f\"The language pack {pack} cannot split its tests on {host}.\"; instead is \"Its test step runs in one job.\"; off is False.\n  - Logs a WARNING.\n\nArguments of jobs and check:\n- name: the pack's display name, unquoted.\n- image: the image text the pipeline render chose, unquoted, empty when the host has none.\n- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.\n- folder: the POSIX folder the test step runs in, \".\" at the root.\n- step: the test step.\n- runner: the value runner gave.\n\nPlaceholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.\n- <parts>/shard/job.yml:\n  - id: bare, f\"{job_id}-shard-{i}\"\n  - name: quoted, f\"{name} (shard {i} of {count})\"\n  - image: quoted\n  - steps: raw, the lines joined by line feeds\n  - index: bare decimal i\n  - shards: bare decimal count\n  - collect: quoted, the runner's collect part filled\n  - run: quoted, the runner's run part filled\n  - folder: quoted\n  - report: quoted, report(job_id)\n- <parts>/shard/check.yml:\n  - id: bare, check_id(job_id)\n  - name: quoted, f\"{name} shards\"\n  - image: quoted\n  - steps: raw\n  - needs: json.dumps(job_ids(config, job_id))\n  - shards: bare decimal\n  - collect: quoted\n  - folder: quoted\n  - report: quoted\n- <parts>/shard/group.yml: jobs, raw.\n- <parts>/shard/gate.txt: check, a bare job id.\n- <parts>/shard/runner/<runner>-collect.txt and <runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.\n\nC. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:\n- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]\n- It behaves as today, and the placeholder values of its parts gain \"shard-gate\": ShardJobRender().gate(config, parts, checks or []).\n\nD. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.\n- render:\n  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.\n  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).\n  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.\n  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.\n  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.\n  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.\n- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]\n  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.\n  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).\n\nE. Templates, per host in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):\n- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.\n- Only Bitbucket has shard/group.yml, its parallel block.\n- Only GitHub has shard/gate.txt: a one-line condition, starting with \" && \", that needs.{{ check }}.result is 'success'.\n- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.\n- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.\n- pytest-run.txt is the command the selected ids are appended to: {{ command }}.\n- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.\n- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.\n- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.\n\nF. The two inline programs, with the same text on every host.\n\nEach is a Python 3 program:\n- It sits between a line ending with python3 - <<'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).\n- It holds no {{ }} placeholder and uses the standard library only.\n- It reads only environment variables, which its part sets from the placeholders.\n\nShard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.\n- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.\n- It writes them, one per line, to <report>-<index>.txt in the directory it started in.\n- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.\n- A shard with no id writes an empty report, runs nothing and exits 0.\n\nCheck program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It collects the whole suite as the shard program does.\n- It reads <report>-<i>.txt, for i from 1 to count, in its working directory.\n- It prints one line per problem, sorted:\n  - \"Missed: <id>\": collected, and in no report.\n  - \"Twice: <id>\": in two reports or more.\n  - \"Unknown: <id>\": in a report, and not collected.\n  - \"No report: <file name>\".\n- It exits 1 when there is a problem.\n- Otherwise it prints \"Every one of the <n> tests ran in exactly one shard.\" and exits 0.",
    "done_when": "`uv run pytest tests/extension/adapter/git/pipeline -n 2`, `uv run pytest tests/extension/adapter/git/rebase -n 2` and `uv run pytest tests/module/setup/generation/pipeline -n 2` pass, the byte-for-byte fixtures included, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Pinned interface of T9.76 (REQ-T03-10). Names marked existing are in the tree already; every other name is new.\n\nA. Model. Existing class hscaffold.model.core.config.git.config.GitConfig(HarnessSection) gains:\n- TEST_SHARDS_MIN: ClassVar[int] = 1\n- test_shards: int = Field(default=1, description=\"The number of parallel jobs the test step of each language pack runs in.\"). Its harness.yaml key is git.test-shards, through the section's kebab-case alias like the other fields.\n- @field_validator(\"test_shards\", mode=\"before\") def validate_test_shards(cls, value: JsonValue) -> int\n  - None gives 1.\n  - An int that is not a bool and is at least TEST_SHARDS_MIN is returned as it is.\n  - Anything else (a bool, a float, a str, 0, a negative number) raises SEGitConfigInvalidTestShards(\"Invalid git.test-shards: {value!r}.\", \"Give a whole number of at least 1.\").\n  - There is no upper bound.\n- The existing serialize_without_absent_pipeline also pops \"test-shards\" and \"test_shards\" while test_shards == 1, so a harness.yaml without the key is written back unchanged.\n- Exception: class SEGitConfigInvalidTestShards(SEInvalidGitConfigException), in hscaffold.model.core.config.git.exception.git_config_exceptions. It is re-exported in the sorted __all__ of hscaffold.model.core.config.git.exception, and callers import it from that package.\n\nB. Module hscaffold.module.setup.generation.pipeline.shard.shard, class ShardJobRender (no base class). It renders the shard jobs, the shard check and the automerge gate of a Git host's pipeline.\n\nClassVars:\n- SHARD_FOLDER: ClassVar[str] = \"shard\"\n- JOB_PART: ClassVar[str] = \"job.yml\"\n- CHECK_PART: ClassVar[str] = \"check.yml\"\n- GROUP_PART: ClassVar[str] = \"group.yml\"\n- GATE_PART: ClassVar[str] = \"gate.txt\"\n- RUNNER_FOLDER: ClassVar[str] = \"runner\"\n- COLLECT_SUFFIX: ClassVar[str] = \"-collect.txt\"\n- RUN_SUFFIX: ClassVar[str] = \"-run.txt\"\n- SPLIT_STEP: ClassVar[str] = \"test\", the value of LanguageCommand.TEST of hscaffold.model.core.config.language.enums\n- REPEATED_STEPS: ClassVar[Tuple[str, ...]] = (\"install\",)\n- REPORT_PREFIX: ClassVar[str] = \"test-shard\"\n- LACK_OPERATION: ClassVar[str] = \"test-shards\"\n\nMethods:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def count(self, config: HarnessConfig) -> int: gives config.git.test_shards.\n- def enabled(self, config: HarnessConfig) -> bool: True when count(config) > 1.\n- def test_step(self, steps: Sequence[CiStep]) -> Optional[CiStep]: gives the first step whose name is SPLIT_STEP, or None.\n- def once(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, without the step test_step gives.\n- def repeated(self, steps: Sequence[CiStep]) -> List[CiStep]: gives the steps, in order, whose name is in REPEATED_STEPS.\n- def runner(self, parts: Path, steps: Sequence[CiStep]) -> Optional[str]\n  - Gives the first argument of the test step, in order, for which both <parts>/shard/runner/<argument>-collect.txt and <parts>/shard/runner/<argument>-run.txt exist.\n  - An argument that does not fully match [a-z0-9][a-z0-9-]* is skipped.\n  - Gives None when there is no test step or no such argument.\n- def job_ids(self, config: HarnessConfig, job_id: str) -> List[str]: gives [f\"{job_id}-shard-{i}\" for i from 1 to count(config)].\n- def check_id(self, job_id: str) -> str: gives f\"{job_id}-shards\".\n- def report(self, job_id: str) -> str: gives f\"test-shard-{job_id}\" (REPORT_PREFIX, then the job id).\n- def jobs(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> List[str]\n  - Fills <parts>/shard/job.yml once per shard i, from 1 to count(config), and gives the filled texts with no trailing line feed.\n  - When <parts>/shard/group.yml exists, gives one text instead: that part filled with jobs set to the shard texts joined by line feeds.\n- def check(self, config: HarnessConfig, parts: Path, job_id: str, name: str, image: str, steps: List[str], folder: str, step: CiStep, runner: str) -> str: fills <parts>/shard/check.yml and gives it with no trailing line feed.\n- def gate(self, config: HarnessConfig, parts: Path, checks: List[str]) -> str\n  - Gives \"\" when enabled(config) is False, when checks is empty, or when <parts>/shard/gate.txt does not exist.\n  - Otherwise fills that part once per check id (placeholder check), removes the trailing line feeds of each, and joins them with no separator.\n- def lack(self, host: str, pack: str) -> Degradation, of hscaffold.model.extension.adapter.git.degradation.degradation\n  - operation is LACK_OPERATION; reason is f\"The language pack {pack} cannot split its tests on {host}.\"; instead is \"Its test step runs in one job.\"; off is False.\n  - Logs a WARNING.\n\nArguments of jobs and check:\n- name: the pack's display name, unquoted.\n- image: the image text the pipeline render chose, unquoted, empty when the host has none.\n- steps: the filled lines, in the host's syntax, of the job's tool set-ups and then of each repeated step.\n- folder: the POSIX folder the test step runs in, \".\" at the root.\n- step: the test step.\n- runner: the value runner gave.\n\nPlaceholders are filled with TemplateRenderer().fill of the existing hscaffold.engine.managed.file.template.template. A quoted value is json.dumps(text, ensure_ascii=False), as PipelineRender._quoted does.\n- <parts>/shard/job.yml:\n  - id: bare, f\"{job_id}-shard-{i}\"\n  - name: quoted, f\"{name} (shard {i} of {count})\"\n  - image: quoted\n  - steps: raw, the lines joined by line feeds\n  - index: bare decimal i\n  - shards: bare decimal count\n  - collect: quoted, the runner's collect part filled\n  - run: quoted, the runner's run part filled\n  - folder: quoted\n  - report: quoted, report(job_id)\n- <parts>/shard/check.yml:\n  - id: bare, check_id(job_id)\n  - name: quoted, f\"{name} shards\"\n  - image: quoted\n  - steps: raw\n  - needs: json.dumps(job_ids(config, job_id))\n  - shards: bare decimal\n  - collect: quoted\n  - folder: quoted\n  - report: quoted\n- <parts>/shard/group.yml: jobs, raw.\n- <parts>/shard/gate.txt: check, a bare job id.\n- <parts>/shard/runner/<runner>-collect.txt and <runner>-run.txt: command, raw, shlex.join(step.arguments). Each filled runner part is stripped of surrounding whitespace.\n\nC. Existing hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender changes one signature:\n- def jobs(self, config: HarnessConfig, parts: Path, needs: List[str], checks: Optional[List[str]] = None) -> List[str]\n- It behaves as today, and the placeholder values of its parts gain \"shard-gate\": ShardJobRender().gate(config, parts, checks or []).\n\nD. Existing hscaffold.module.setup.generation.pipeline.render.PipelineRender. Its constructor and its methods paths, render and rebase_lack keep their signatures.\n- render:\n  - When ShardJobRender().enabled(config) is False, the output is byte for byte today's.\n  - When it is True, each pack folder job whose steps have a test step and a runner on the host is filled from once(steps). Right after that job come the texts of jobs(...), then the text of check(...).\n  - For those two calls, steps is the job's tool set-up lines then the filled step.yml of each repeated step, and folder is the joined folder of the test step.\n  - A pack whose test step has no runner on the host keeps its one job as today, and render logs a WARNING.\n  - The ids of the check jobs are given to AutomergeJobRender.jobs as checks.\n  - The shard and check jobs have no rules key, so the automerge job of every host waits for them.\n- New: def shard_lacks(self, config: HarnessConfig) -> List[Degradation]\n  - Gives one ShardJobRender().lack(host name, pack display name) per pack that has a test step and no runner on the host, in pack order. The host name is DISPLAY_NAME, or ID when it is empty.\n  - Gives an empty list when enabled(config) is False, or when the host gives no pipeline (plain Git).\n\nE. Templates, per host in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/ (github, gitlab and bitbucket; plain Git has no pipeline):\n- Every host has shard/job.yml, shard/check.yml, shard/runner/pytest-collect.txt and shard/runner/pytest-run.txt.\n- Only Bitbucket has shard/group.yml, its parallel block.\n- Only GitHub has shard/gate.txt: a one-line condition, starting with \" && \", that needs.{{ check }}.result is 'success'.\n- GitHub's existing automerge.yml gains {{ shard-gate }} right after !failure() in its if condition, so an empty value leaves it byte for byte unchanged.\n- pytest-collect.txt is a shell command that prints the node ids of the whole suite, one per line and nothing else: {{ command }} --collect-only -q, filtered to the lines holding ::.\n- pytest-run.txt is the command the selected ids are appended to: {{ command }}.\n- Each shard job publishes its report file as an artefact of the run. The check job gets every report into its working directory.\n- The check job runs even when a shard failed or did not run, is not run when the run is cancelled (GitHub: if: ${{ !cancelled() }}), and fails when a report is missing. GitLab's needs and Bitbucket's sequential steps already stop the automerge job after a failed shard or check.\n- No GitHub expression in a part may look like a placeholder of TemplateRenderer.fill.\n\nF. The two inline programs, with the same text on every host.\n\nEach is a Python 3 program:\n- It sits between a line ending with python3 - <<'EOF' and a line holding only EOF once dedented (textwrap.dedent of the lines between).\n- It holds no {{ }} placeholder and uses the standard library only.\n- It reads only environment variables, which its part sets from the placeholders.\n\nShard program (in shard/job.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_RUN, HSCAFFOLD_SHARD_INDEX (1-based), HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It runs the collect command through the shell in the folder. Every stripped, non-empty line of its stdout is a test id.\n- It sorts the unique ids and keeps those at the 0-based positions p with p % count == index - 1.\n- It writes them, one per line, to <report>-<index>.txt in the directory it started in.\n- It then runs the run command through the shell, in the folder, with the kept ids appended shell-quoted, and exits with its exit code.\n- A shard with no id writes an empty report, runs nothing and exits 0.\n\nCheck program (in shard/check.yml). Its variables are HSCAFFOLD_SHARD_COLLECT, HSCAFFOLD_SHARD_COUNT, HSCAFFOLD_SHARD_FOLDER and HSCAFFOLD_SHARD_REPORT.\n- It collects the whole suite as the shard program does.\n- It reads <report>-<i>.txt, for i from 1 to count, in its working directory.\n- It prints one line per problem, sorted:\n  - \"Missed: <id>\": collected, and in no report.\n  - \"Twice: <id>\": in two reports or more.\n  - \"Unknown: <id>\": in a report, and not collected.\n  - \"No report: <file name>\".\n- It exits 1 when there is a problem.\n- Otherwise it prints \"Every one of the <n> tests ran in exactly one shard.\" and exits 0.",
    "changes": [
      "hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender.jobs"
    ],
    "wave": 4
  },
  {
    "id": "K13",
    "title": "Document the shard parts and ShardJobRender in the conf and setup READMEs",
    "agent": "doc-writer",
    "depends_on": [
      "K11"
    ],
    "files": [
      "src/hscaffold/conf/README.md",
      "src/hscaffold/module/setup/README.md"
    ],
    "brief": "Update two READMEs for the sharded test job, in the shape the `readme` skill gives (`.claude/skills/readme/`). Do not draw or touch any `.graphify/` folder.\n\n1. **`src/hscaffold/conf/README.md`.** Its table of the pipeline parts lists `ci.yml`, `job.yml`, `step.yml` and the rest. Add:\n   - the shard parts of each host in `conf/templates/adapter/git/<host>/pipeline/shard/`: `job.yml`, `check.yml`, `runner/pytest-collect.txt` and `runner/pytest-run.txt`, plus Bitbucket's `group.yml` and GitHub's `gate.txt`;\n   - the new `shard-gate` placeholder of GitHub's `automerge.yml`;\n   - for each part, where it is used, its placeholders, and what it holds, as the table does today;\n   - a sentence saying a runner with no parts on a host keeps one test job.\n2. **`src/hscaffold/module/setup/README.md`.** Where it explains `PipelineRender` and `AutomergeJobRender`, add how `ShardJobRender` (`generation/pipeline/shard/shard.py`) works:\n   - The key `git.test-shards`: with 1, nothing changes.\n   - The test step is split; the install step is repeated in each shard; the other steps run once.\n   - There are N shard jobs and one check job per split pack folder.\n   - The check compares what the shards ran with a collection of the whole suite.\n   - The gate of each host waits for every shard and the check.\n   - `PipelineRender.shard_lacks` and a WARNING report a pack that cannot split.\n   - Add a short Mermaid diagram of that flow.\n\nSpecifications:\n- REQ-T03-10 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md).\n- REQ-T03-06 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md).\n- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).\n- D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).\n\nWrite plain British English, with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/setup` print nothing.",
    "interface": "",
    "changes": [],
    "wave": 5
  }
]
```

</details>
