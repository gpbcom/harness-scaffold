# 🎫 T9.76: The test job of the generated pipelines split into shards

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.76](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S34](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34), no fixed dates: the five speed-ups of D67, each keeping every gate.
- **Epic:** [E9.10 Faster tickets, same gates](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the five speed-ups of D67, each keeping every quality gate, one lever per ticket.

## 🔭 What it delivers

- The key `git.test-shards` (Proposed, default 1): with no key, or 1, a rendered pipeline is byte for byte the one rendered today, as [REQ-T03-10](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md) asks.
- Above 1, the test step of each language pack run in that number of parallel jobs on GitHub, GitLab and Bitbucket, each running its own part of the suite, the other steps run once, as [REQ-T03-10](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md) asks.
- A check that compares the tests the shards ran with a collection of the whole suite, and names the tests run in no shard or in two, as [REQ-T03-10](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md) asks.
- An automerge gate that waits for every shard and the check, as [REQ-T03-10](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md) asks.
- A test step that stays one job, and an engine that says so, for a language pack that cannot split its suite, as [REQ-T03-10](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md) asks.

## 📚 Features, use cases and business rules

- [📌 REQ-T03-10 The test job of a generated pipeline split into shards](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md): "The engine must be able to generate a pipeline whose test job is split into parallel shards, with a check that the shards add up to the whole suite and an automerge gate that waits for every shard."
- [📜 D67 Faster tickets with the same gates](../../specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md): "The test job of a generated pipeline can be split into parallel shards".
- [📌 REQ-T03-06 The CI pipeline of each host](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md): the pipelines are generated "from templates that live beside its adapter, as managed files", and run the `ci_steps` of each pack.
- [📜 D47 v2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a project without the key gets today's pipeline.
- [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md): REQ-T03-10 asks the same of a pack that cannot split its suite.

## 🏗️ Technical pages it builds on

- [🏗️ Git host interface, operations](../../technical/interfaces/git-host.md#operations): `pipeline_files` "Gives the pipeline files the host runs."
- [🏗️ Language pack interface, operations](../../technical/interfaces/language-pack.md#operations): `ci_steps` "Lists the steps of the continuous integration."
- [🏗️ Configuration, git](../../technical/configuration.md#git): the `git` section, whose model is `GitConfig`, where `test-shards` belongs.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the generated pipeline files, the Git host adapters, the language packs and the configuration model, and no front end.

## 📊 Budgets touched

- [⏱️ Platforms](../../specs/05-non-functional/platforms.md#measure): the tests of REQ-T03-10 run on Windows, macOS and Linux, the three systems of the CI matrix.

## ☑️ Acceptance criteria

1. **Given** no `git.test-shards`, or 1, **when** a pipeline is rendered, **then** it is byte for byte the one rendered today. ([📌 REQ-T03-10](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md), criterion 1)
2. **Given** `git.test-shards` above 1, **when** the pipeline of GitHub, GitLab or Bitbucket is rendered, **then** the test step of each language pack runs in that number of parallel jobs, each running its own part of the suite, and the other steps run once. ([📌 REQ-T03-10](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md), criterion 2)
3. **Given** the shards of one run, **when** they end, **then** a check compares the tests they ran with the tests a collection of the whole suite gives, and fails, naming them, when a test ran in no shard or in two. ([📌 REQ-T03-10](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md), criterion 3)
4. **Given** a shard, or the check of criterion 3, that fails, is cancelled or does not run, **when** the pull request has the automerge label, **then** it is not merged: the gate waits for every shard and the check. ([📌 REQ-T03-10](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md), criterion 4)
5. **Given** a language pack that cannot split its suite, **when** the pipeline is rendered, **then** its test step stays one job and the engine says so, never silently. ([📌 REQ-T03-10](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md), criterion 5)
6. **Given** a rendered pipeline with shards, **when** it is checked, **then** it passes its host's own syntax check or schema and is a managed file with its drift check and overrides, and plain Git has no pipeline. ([📌 REQ-T03-10](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md), criterion 6)

## 🚫 Out of scope

- The reuse of the passing verdict in the push run, see [T9.72](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34).
- The measure of the queues of a run, see [T9.73](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34).
- The verification of only what a fix changed, see [T9.74](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34).
- Plans that own every file their tasks need, see [T9.75](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34).
- The publication of 1.0.0, see [T9.70](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s35).

## 🧐 Assumptions

- REQ-T03-10 is "proposed, waiting for the owner's confirmation": the key `git.test-shards`, its default 1 and one job as the default are taken as proposed, and are not settled facts.
- The specifications give no upper bound and no validation rule for `git.test-shards`: the most conservative option is an integer of at least 1, with no upper bound added.
- The specifications do not say how a language pack splits its suite or says that it cannot: the most conservative option is that a pack that does not declare a way to split keeps one test job.
- The specifications do not say where the engine reports a pack that cannot split: the most conservative option is a degradation reported as the adapters report their own.
- The specifications do not say how the automerge gate of each host waits for the shards and the check: the plan takes each host's own mechanism, and a pipeline that cannot prove every shard passed does not merge.
