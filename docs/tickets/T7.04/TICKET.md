# 🎫 T7.04: What CI, hooks and branch protection enforce

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T7.04](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19) in [🛣️ P7: Project adoption](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md)
- **Phase:** [🛣️ P7: Project adoption](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md)
- **Sprint:** [S19](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19), no fixed dates (sprints are ordering groups): the scan, three deterministic extractors and the screens found
- **Epic:** [E7.1 Extraction](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#epics): the scan, then one extractor per source of D11, all producing the same extracted-rule model with its sources

## 🔭 What it delivers

- Rules from the CI files, pre-commit and Git hooks, CODEOWNERS and the branch protection the Git host adapter can read, each with the check as its enforcer and each citing its file and line (or its host API resource), as [UC-F2-04](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md) states, in `src/hscaffold/module/adoption/pipeline/`.
- The reading of each host's CI files and branch protection through the Git host adapters, in `src/hscaffold/extension/adapter/git/github/protection/`, `src/hscaffold/extension/adapter/git/gitlab/protection/` and `src/hscaffold/extension/adapter/git/bitbucket/protection/`, through `pipeline_files` and `read_branch_protection` of the [Git host interface](../../technical/interfaces/git-host.md#operations).
- Branch protection that cannot be read (plain Git, no credential, a refusing host) listed as not read, with the least-privilege token to give, and never guessed.
- A literal token in a CI file replaced by its variable name in the rule, as [REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md) requires.
- The tests in `tests/module/adoption/pipeline/`.

## 📚 Features, use cases and business rules

- [📝 UC-F2-04 Extract what CI, hooks, CODEOWNERS and branch protection enforce](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md)
- [📏 BR-F2-02 Every extracted rule cites its source file and line](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)
- [📏 BR-F2-04 A rule with no enforcer is listed as unenforced](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md)
- [📏 BR-F2-05 The same rule from several sources is one rule with all its sources](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md)
- [🗃️ E-F2-01 Extracted rule](../../specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md)
- [🗃️ E-F2-02 Rule source](../../specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md)
- [📌 REQ-T03-01 One interface for every Git host](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md)
- [📌 REQ-T08-03 No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)

## 🏗️ Technical pages it builds on

- [🏗️ Git host interface](../../technical/interfaces/git-host.md#operations): `pipeline_files` and `read_branch_protection` give the CI files and the protection of a branch, or a degradation that says what was not read.
- [🏗️ GitHub adapter](../../technical/adapters/github.md): its `pipeline` and `branch-protection` capabilities and the token scopes to name when protection is not read.
- [🏗️ GitLab adapter](../../technical/adapters/gitlab.md): its `read_branch_protection` degradation when the token may not read the protection.
- [🔌 I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md): the interface every host implements.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds no front end, and the rules appear on the S-F2-02 Rule review screen, which T7.06 builds.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure.

## ☑️ Acceptance criteria

1. **Given** a sample with a CI job that runs a linter and a CODEOWNERS file, **when** the step runs, **then** a rule exists for each, with its file and line. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-04](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md))
2. **Given** plain Git or no token, **when** the step runs, **then** branch protection is listed as not read, the least-privilege token is named, and no rule is guessed. ([📏 BR-F2-04](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), [📝 UC-F2-04](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md))
3. **Given** a CI job that runs the same linter command as a ruff setting, **when** the step runs, **then** the rule has both the setting and the job as sources and enforcers. ([📏 BR-F2-05](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md), [📝 UC-F2-04](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md))
4. **Given** a pre-commit configuration with three hooks, **when** the step runs, **then** three rules exist, each with its enforcer. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-04](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md))
5. **Given** a CI file with a literal token, **when** the step runs, **then** no output holds the token. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-04](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md))
6. **Given** the host API is unreachable, **when** the step runs, **then** the run ends and the report lists the protection as not read. ([📏 BR-F2-04](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), [📝 UC-F2-04](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md))
7. **Given** an unparseable CI file or a CI file no adapter claims, **when** the step runs, **then** the file is listed as not read and the other sources are kept. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-04](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md))

## 🚫 Out of scope

- The scan, the rule and rule-source models and the registry of steps of `adopt`, see [T7.01](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19).
- The rules of the linter and formatter configuration, see [T7.03](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19).
- The conventions inferred by an agent, see [T7.05](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20).
- The review of the rules and the screen that shows them, see [T7.06](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20).

## 🧐 Assumptions

- The roadmap row names UC-F2-04, REQ-T03-01 and REQ-T08-03; BR-F2-02, BR-F2-04 and BR-F2-05 are taken from the "Business rules" of UC-F2-04, and the merge itself of BR-F2-05 is left to the review ticket where the use case does not require it here.
- UC-F2-04 names the operation `ci_files`, while the design page of the Git host interface names it `pipeline_files`; the ticket follows the design page.
- The citation form `github:branch-protection/main` and the 10-second time-out of network calls are Proposed in the specifications; the ticket takes them as written there, to be confirmed by the owner.
- The roadmap lists adapter folders for GitHub, GitLab and Bitbucket only; plain Git has no protection to read and is listed as not read.
- T7.01 is taken as merged, since the ticket graph names the sprint before this one for its prerequisites.
