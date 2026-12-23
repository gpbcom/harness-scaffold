# 🎫 T7.04: What CI, hooks and branch protection enforce

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `hscaffold adopt` gains a `pipeline` step. It turns what CI jobs, pre-commit and Git hooks, CODEOWNERS and branch protection enforce into extracted rules.
- Each rule names its enforcer and cites its file and line, or its host resource such as `github:branch-protection/main`.
- A source that cannot be read (plain Git, no token, a refusing host, an unparseable or unclaimed CI file) is listed as not read. The least-privilege token to give is named, and no rule is guessed.
- A CI job that runs the same tool as a linter rule joins that rule, which then holds both sources and both enforcers.
- A literal token in a CI file never reaches a rule, a log or the screen: it is replaced by its variable name.

## 🏗️ How it works

1. **The step is found by the registry:** `PipelineStep` performs `AdoptStage.PIPELINE`, so the registry of steps finds it with no change to it, in [`src/hscaffold/module/adoption/pipeline/step/step.py:33`](../../../src/hscaffold/module/adoption/pipeline/step/step.py#L33).
2. **It stops quietly without a scan:** `perform` logs a warning and returns when the state holds no scan, in [`src/hscaffold/module/adoption/pipeline/step/step.py:153`](../../../src/hscaffold/module/adoption/pipeline/step/step.py#L153).
3. **It finds the protection readers:** `_readers` scans the registered Git host adapters, imports `protection.protection` below each adapter's package and builds every `ProtectionReader` it finds. An adapter with no such module is skipped. See [`src/hscaffold/module/adoption/pipeline/step/step.py:81`](../../../src/hscaffold/module/adoption/pipeline/step/step.py#L81).
4. **CI files are read as text:** `CiRuleReader.read` asks each reader whether it `claims` a path, then calls `read_jobs`, which never runs the file. A file nobody claims, or that does not parse, becomes a gap and the other files are kept. See [`src/hscaffold/module/adoption/pipeline/ci/ci.py:157`](../../../src/hscaffold/module/adoption/pipeline/ci/ci.py#L157) and [`src/hscaffold/extension/adapter/git/protection.py:106`](../../../src/hscaffold/extension/adapter/git/protection.py#L106).
5. **Each host parses its own format with line numbers:** [`src/hscaffold/extension/adapter/git/github/protection/protection.py:247`](../../../src/hscaffold/extension/adapter/git/github/protection/protection.py#L247), [`src/hscaffold/extension/adapter/git/gitlab/protection/protection.py:183`](../../../src/hscaffold/extension/adapter/git/gitlab/protection/protection.py#L183) and [`src/hscaffold/extension/adapter/git/bitbucket/protection/protection.py:180`](../../../src/hscaffold/extension/adapter/git/bitbucket/protection/protection.py#L180) return `PipelineJob` values, whose model is in [`src/hscaffold/model/extension/adapter/git/pipeline/job/job.py:23`](../../../src/hscaffold/model/extension/adapter/git/pipeline/job/job.py#L23).
6. **Secrets are masked:** `mask` replaces an environment value that holds a secret by `${NAME}`, and any other secret-looking word by `${SECRET}`, in [`src/hscaffold/extension/adapter/git/protection.py:128`](../../../src/hscaffold/extension/adapter/git/protection.py#L128).
7. **A job becomes a rule:** `CheckCommand.tool` decides whether a command is a check ([`src/hscaffold/module/adoption/pipeline/check/check.py:136`](../../../src/hscaffold/module/adoption/pipeline/check/check.py#L136)), and `CiRuleReader._rule` builds the rule with its CI source and enforcer ([`src/hscaffold/module/adoption/pipeline/ci/ci.py:106`](../../../src/hscaffold/module/adoption/pipeline/ci/ci.py#L106)).
8. **Hooks and CODEOWNERS:** [`src/hscaffold/module/adoption/pipeline/hook/hook.py:251`](../../../src/hscaffold/module/adoption/pipeline/hook/hook.py#L251) reads pre-commit hooks and the hook folders, one rule per hook with its line, and lists the per-user hooks as not read. [`src/hscaffold/module/adoption/pipeline/owner/owner.py:100`](../../../src/hscaffold/module/adoption/pipeline/owner/owner.py#L100) reads one rule per CODEOWNERS pattern.
9. **The host adapter is built:** `_protection` builds the adapter of the scanned host. An address with no `/`, an unknown host, or an adapter that cannot be built (`SEError` or `SEInvalidModelException`) gives a reader that lists each branch as not read, in [`src/hscaffold/module/adoption/pipeline/step/step.py:101-132`](../../../src/hscaffold/module/adoption/pipeline/step/step.py#L101-L132).
10. **Branch protection is read or degraded:** for `main` and `develop`, `read_protection` calls `read_branch_protection` and turns a host refusal into a `Degradation` that names the token ([`src/hscaffold/extension/adapter/git/protection.py:149`](../../../src/hscaffold/extension/adapter/git/protection.py#L149)). `ProtectionRuleReader.read` makes a rule per setting, or a gap that adds the token hint ([`src/hscaffold/module/adoption/pipeline/protection/protection.py:139`](../../../src/hscaffold/module/adoption/pipeline/protection/protection.py#L139)).
11. **Rules are joined and gaps kept:** `RuleJoin.join` merges a CI rule into the linter rule of the same tool ([`src/hscaffold/module/adoption/pipeline/join/join.py:81`](../../../src/hscaffold/module/adoption/pipeline/join/join.py#L81)). `RuleNumbering.take` gives ids that continue after those already taken ([`src/hscaffold/module/adoption/pipeline/number/number.py:40`](../../../src/hscaffold/module/adoption/pipeline/number/number.py#L40)). The step then stores both results in the state, in [`src/hscaffold/module/adoption/pipeline/step/step.py:173-174`](../../../src/hscaffold/module/adoption/pipeline/step/step.py#L173-L174), where `AdoptState.not_read` is the new list ([`src/hscaffold/model/module/adoption/state/state.py:45`](../../../src/hscaffold/model/module/adoption/state/state.py#L45)).
12. **The result is shown:** `_show` prints a table of rules per source kind, the "No CI found." line when there is none, and one warning per gap, in [`src/hscaffold/module/adoption/pipeline/step/step.py:134`](../../../src/hscaffold/module/adoption/pipeline/step/step.py#L134).

```mermaid
flowchart LR
    S[PipelineStep.perform] --> C[CiRuleReader]
    S --> H[HookRuleReader]
    S --> O[CodeOwnerRuleReader]
    S --> P[ProtectionRuleReader]
    C --> R[ProtectionReader per host]
    P --> R
    C --> J[RuleJoin]
    H --> J
    O --> J
    P --> J
    J --> A[AdoptState rules and not_read]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/extension/adapter/git/bitbucket/.graphify/graph.svg`](../../../src/hscaffold/extension/adapter/git/bitbucket/.graphify/graph.svg) | Modified | 🔄 generated | +3311 | −2576 |
| [`src/hscaffold/extension/adapter/git/bitbucket/README.md`](../../../src/hscaffold/extension/adapter/git/bitbucket/README.md) | Modified | [135-158](../../../src/hscaffold/extension/adapter/git/bitbucket/README.md#L135), [268-269](../../../src/hscaffold/extension/adapter/git/bitbucket/README.md#L268) | +26 | −0 |
| [`src/hscaffold/extension/adapter/git/bitbucket/protection/__init__.py`](../../../src/hscaffold/extension/adapter/git/bitbucket/protection/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/adapter/git/bitbucket/protection/protection.py`](../../../src/hscaffold/extension/adapter/git/bitbucket/protection/protection.py) | Added | [1-206](../../../src/hscaffold/extension/adapter/git/bitbucket/protection/protection.py#L1) | +206 | −0 |
| [`src/hscaffold/extension/adapter/git/github/.graphify/graph.svg`](../../../src/hscaffold/extension/adapter/git/github/.graphify/graph.svg) | Modified | 🔄 generated | +3973 | −3062 |
| [`src/hscaffold/extension/adapter/git/github/README.md`](../../../src/hscaffold/extension/adapter/git/github/README.md) | Modified | [277-308](../../../src/hscaffold/extension/adapter/git/github/README.md#L277), [336-338](../../../src/hscaffold/extension/adapter/git/github/README.md#L336) | +35 | −0 |
| [`src/hscaffold/extension/adapter/git/github/protection/__init__.py`](../../../src/hscaffold/extension/adapter/git/github/protection/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/adapter/git/github/protection/protection.py`](../../../src/hscaffold/extension/adapter/git/github/protection/protection.py) | Added | [1-270](../../../src/hscaffold/extension/adapter/git/github/protection/protection.py#L1) | +270 | −0 |
| [`src/hscaffold/extension/adapter/git/gitlab/.graphify/graph.svg`](../../../src/hscaffold/extension/adapter/git/gitlab/.graphify/graph.svg) | Modified | 🔄 generated | +3435 | −2731 |
| [`src/hscaffold/extension/adapter/git/gitlab/README.md`](../../../src/hscaffold/extension/adapter/git/gitlab/README.md) | Modified | [136-152](../../../src/hscaffold/extension/adapter/git/gitlab/README.md#L136), [254-256](../../../src/hscaffold/extension/adapter/git/gitlab/README.md#L254) | +20 | −0 |
| [`src/hscaffold/extension/adapter/git/gitlab/protection/__init__.py`](../../../src/hscaffold/extension/adapter/git/gitlab/protection/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/adapter/git/gitlab/protection/protection.py`](../../../src/hscaffold/extension/adapter/git/gitlab/protection/protection.py) | Added | [1-205](../../../src/hscaffold/extension/adapter/git/gitlab/protection/protection.py#L1) | +205 | −0 |
| [`src/hscaffold/extension/adapter/git/protection.py`](../../../src/hscaffold/extension/adapter/git/protection.py) | Added | [1-181](../../../src/hscaffold/extension/adapter/git/protection.py#L1) | +181 | −0 |
| [`src/hscaffold/model/extension/adapter/git/exception/__init__.py`](../../../src/hscaffold/model/extension/adapter/git/exception/__init__.py) | Modified | [12-16](../../../src/hscaffold/model/extension/adapter/git/exception/__init__.py#L12), [26-28](../../../src/hscaffold/model/extension/adapter/git/exception/__init__.py#L26) | +8 | −0 |
| [`src/hscaffold/model/extension/adapter/git/exception/pipeline_read_errors.py`](../../../src/hscaffold/model/extension/adapter/git/exception/pipeline_read_errors.py) | Added | [1-16](../../../src/hscaffold/model/extension/adapter/git/exception/pipeline_read_errors.py#L1) | +16 | −0 |
| [`src/hscaffold/model/extension/adapter/git/pipeline/job/__init__.py`](../../../src/hscaffold/model/extension/adapter/git/pipeline/job/__init__.py) | Added | [1](../../../src/hscaffold/model/extension/adapter/git/pipeline/job/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/extension/adapter/git/pipeline/job/exception/__init__.py`](../../../src/hscaffold/model/extension/adapter/git/pipeline/job/exception/__init__.py) | Added | [1-23](../../../src/hscaffold/model/extension/adapter/git/pipeline/job/exception/__init__.py#L1) | +23 | −0 |
| [`src/hscaffold/model/extension/adapter/git/pipeline/job/exception/pipeline_job_exceptions.py`](../../../src/hscaffold/model/extension/adapter/git/pipeline/job/exception/pipeline_job_exceptions.py) | Added | [1-35](../../../src/hscaffold/model/extension/adapter/git/pipeline/job/exception/pipeline_job_exceptions.py#L1) | +35 | −0 |
| [`src/hscaffold/model/extension/adapter/git/pipeline/job/job.py`](../../../src/hscaffold/model/extension/adapter/git/pipeline/job/job.py) | Added | [1-210](../../../src/hscaffold/model/extension/adapter/git/pipeline/job/job.py#L1) | +210 | −0 |
| [`src/hscaffold/model/module/adoption/.graphify/graph.svg`](../../../src/hscaffold/model/module/adoption/.graphify/graph.svg) | Modified | 🔄 generated | +5175 | −5066 |
| [`src/hscaffold/model/module/adoption/README.md`](../../../src/hscaffold/model/module/adoption/README.md) | Modified | [21-22](../../../src/hscaffold/model/module/adoption/README.md#L21), [54](../../../src/hscaffold/model/module/adoption/README.md#L54), [67-68](../../../src/hscaffold/model/module/adoption/README.md#L67), [88](../../../src/hscaffold/model/module/adoption/README.md#L88), [166](../../../src/hscaffold/model/module/adoption/README.md#L166), [188](../../../src/hscaffold/model/module/adoption/README.md#L188), [210-211](../../../src/hscaffold/model/module/adoption/README.md#L210), [225](../../../src/hscaffold/model/module/adoption/README.md#L225), [254](../../../src/hscaffold/model/module/adoption/README.md#L254) | +12 | −6 |
| [`src/hscaffold/model/module/adoption/state/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/state/exception/__init__.py) | Modified | [4](../../../src/hscaffold/model/module/adoption/state/exception/__init__.py#L4), [12](../../../src/hscaffold/model/module/adoption/state/exception/__init__.py#L12) | +2 | −0 |
| [`src/hscaffold/model/module/adoption/state/exception/adopt_state_exceptions.py`](../../../src/hscaffold/model/module/adoption/state/exception/adopt_state_exceptions.py) | Modified | [10-13](../../../src/hscaffold/model/module/adoption/state/exception/adopt_state_exceptions.py#L10) | +4 | −0 |
| [`src/hscaffold/model/module/adoption/state/state.py`](../../../src/hscaffold/model/module/adoption/state/state.py) | Modified | [12](../../../src/hscaffold/model/module/adoption/state/state.py#L12), [15](../../../src/hscaffold/model/module/adoption/state/state.py#L15), [29](../../../src/hscaffold/model/module/adoption/state/state.py#L29), [45](../../../src/hscaffold/model/module/adoption/state/state.py#L45), [104-122](../../../src/hscaffold/model/module/adoption/state/state.py#L104) | +23 | −0 |
| [`src/hscaffold/module/adoption/.graphify/graph.svg`](../../../src/hscaffold/module/adoption/.graphify/graph.svg) | Modified | 🔄 generated | +9515 | −5377 |
| [`src/hscaffold/module/adoption/README.md`](../../../src/hscaffold/module/adoption/README.md) | Modified | [7](../../../src/hscaffold/module/adoption/README.md#L7), [15-16](../../../src/hscaffold/module/adoption/README.md#L15), [20-23](../../../src/hscaffold/module/adoption/README.md#L20), [49-50](../../../src/hscaffold/module/adoption/README.md#L49), [63](../../../src/hscaffold/module/adoption/README.md#L63), [96-98](../../../src/hscaffold/module/adoption/README.md#L96), [111](../../../src/hscaffold/module/adoption/README.md#L111), [113-114](../../../src/hscaffold/module/adoption/README.md#L113), [117](../../../src/hscaffold/module/adoption/README.md#L117), [124-125](../../../src/hscaffold/module/adoption/README.md#L124), [132](../../../src/hscaffold/module/adoption/README.md#L132), [136-137](../../../src/hscaffold/module/adoption/README.md#L136), [154-155](../../../src/hscaffold/module/adoption/README.md#L154), [160-163](../../../src/hscaffold/module/adoption/README.md#L160), [165-167](../../../src/hscaffold/module/adoption/README.md#L165), [195-233](../../../src/hscaffold/module/adoption/README.md#L195), [238-239](../../../src/hscaffold/module/adoption/README.md#L238), [241-242](../../../src/hscaffold/module/adoption/README.md#L241), [264-268](../../../src/hscaffold/module/adoption/README.md#L264), [279-287](../../../src/hscaffold/module/adoption/README.md#L279) … and 4 more | +94 | −29 |
| [`src/hscaffold/module/adoption/pipeline/__init__.py`](../../../src/hscaffold/module/adoption/pipeline/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/pipeline/check/__init__.py`](../../../src/hscaffold/module/adoption/pipeline/check/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/pipeline/check/check.py`](../../../src/hscaffold/module/adoption/pipeline/check/check.py) | Added | [1-152](../../../src/hscaffold/module/adoption/pipeline/check/check.py#L1) | +152 | −0 |
| [`src/hscaffold/module/adoption/pipeline/ci/__init__.py`](../../../src/hscaffold/module/adoption/pipeline/ci/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/pipeline/ci/ci.py`](../../../src/hscaffold/module/adoption/pipeline/ci/ci.py) | Added | [1-191](../../../src/hscaffold/module/adoption/pipeline/ci/ci.py#L1) | +191 | −0 |
| [`src/hscaffold/module/adoption/pipeline/hook/__init__.py`](../../../src/hscaffold/module/adoption/pipeline/hook/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/pipeline/hook/hook.py`](../../../src/hscaffold/module/adoption/pipeline/hook/hook.py) | Added | [1-274](../../../src/hscaffold/module/adoption/pipeline/hook/hook.py#L1) | +274 | −0 |
| [`src/hscaffold/module/adoption/pipeline/join/__init__.py`](../../../src/hscaffold/module/adoption/pipeline/join/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/pipeline/join/join.py`](../../../src/hscaffold/module/adoption/pipeline/join/join.py) | Added | [1-99](../../../src/hscaffold/module/adoption/pipeline/join/join.py#L1) | +99 | −0 |
| [`src/hscaffold/module/adoption/pipeline/number/__init__.py`](../../../src/hscaffold/module/adoption/pipeline/number/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/pipeline/number/number.py`](../../../src/hscaffold/module/adoption/pipeline/number/number.py) | Added | [1-49](../../../src/hscaffold/module/adoption/pipeline/number/number.py#L1) | +49 | −0 |
| [`src/hscaffold/module/adoption/pipeline/owner/__init__.py`](../../../src/hscaffold/module/adoption/pipeline/owner/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/pipeline/owner/owner.py`](../../../src/hscaffold/module/adoption/pipeline/owner/owner.py) | Added | [1-125](../../../src/hscaffold/module/adoption/pipeline/owner/owner.py#L1) | +125 | −0 |
| [`src/hscaffold/module/adoption/pipeline/protection/__init__.py`](../../../src/hscaffold/module/adoption/pipeline/protection/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/pipeline/protection/protection.py`](../../../src/hscaffold/module/adoption/pipeline/protection/protection.py) | Added | [1-164](../../../src/hscaffold/module/adoption/pipeline/protection/protection.py#L1) | +164 | −0 |
| [`src/hscaffold/module/adoption/pipeline/step/__init__.py`](../../../src/hscaffold/module/adoption/pipeline/step/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/pipeline/step/step.py`](../../../src/hscaffold/module/adoption/pipeline/step/step.py) | Added | [1-182](../../../src/hscaffold/module/adoption/pipeline/step/step.py#L1) | +182 | −0 |
| [`tests/core/credential/leak/test_token_leaks.py`](../../../tests/core/credential/leak/test_token_leaks.py) | Modified | [46](../../../tests/core/credential/leak/test_token_leaks.py#L46) | +1 | −1 |
| [`tests/extension/adapter/git/bitbucket/protection/test_protection.py`](../../../tests/extension/adapter/git/bitbucket/protection/test_protection.py) | Added | [1-146](../../../tests/extension/adapter/git/bitbucket/protection/test_protection.py#L1) | +146 | −0 |
| [`tests/extension/adapter/git/github/protection/test_protection.py`](../../../tests/extension/adapter/git/github/protection/test_protection.py) | Added | [1-182](../../../tests/extension/adapter/git/github/protection/test_protection.py#L1) | +182 | −0 |
| [`tests/extension/adapter/git/gitlab/protection/test_protection.py`](../../../tests/extension/adapter/git/gitlab/protection/test_protection.py) | Added | [1-127](../../../tests/extension/adapter/git/gitlab/protection/test_protection.py#L1) | +127 | −0 |
| [`tests/extension/adapter/git/protection/stand_in_adapter.py`](../../../tests/extension/adapter/git/protection/stand_in_adapter.py) | Added | [1-24](../../../tests/extension/adapter/git/protection/stand_in_adapter.py#L1) | +24 | −0 |
| [`tests/extension/adapter/git/protection/stand_in_reader.py`](../../../tests/extension/adapter/git/protection/stand_in_reader.py) | Added | [1-18](../../../tests/extension/adapter/git/protection/stand_in_reader.py#L1) | +18 | −0 |
| [`tests/extension/adapter/git/protection/test_protection.py`](../../../tests/extension/adapter/git/protection/test_protection.py) | Added | [1-82](../../../tests/extension/adapter/git/protection/test_protection.py#L1) | +82 | −0 |
| [`tests/model/extension/adapter/git/exception/test_git_host_errors.py`](../../../tests/model/extension/adapter/git/exception/test_git_host_errors.py) | Modified | [59](../../../tests/model/extension/adapter/git/exception/test_git_host_errors.py#L59), [61](../../../tests/model/extension/adapter/git/exception/test_git_host_errors.py#L61) | +2 | −2 |
| [`tests/model/extension/adapter/git/exception/test_pipeline_read_errors.py`](../../../tests/model/extension/adapter/git/exception/test_pipeline_read_errors.py) | Added | [1-38](../../../tests/model/extension/adapter/git/exception/test_pipeline_read_errors.py#L1) | +38 | −0 |
| [`tests/model/extension/adapter/git/pipeline/job/test_job.py`](../../../tests/model/extension/adapter/git/pipeline/job/test_job.py) | Added | [1-153](../../../tests/model/extension/adapter/git/pipeline/job/test_job.py#L1) | +153 | −0 |
| [`tests/model/module/adoption/state/test_state.py`](../../../tests/model/module/adoption/state/test_state.py) | Modified | [4](../../../tests/model/module/adoption/state/test_state.py#L4), [14-15](../../../tests/model/module/adoption/state/test_state.py#L14), [18](../../../tests/model/module/adoption/state/test_state.py#L18), [37-40](../../../tests/model/module/adoption/state/test_state.py#L37), [46](../../../tests/model/module/adoption/state/test_state.py#L46), [59-72](../../../tests/model/module/adoption/state/test_state.py#L59), [78](../../../tests/model/module/adoption/state/test_state.py#L78), [81](../../../tests/model/module/adoption/state/test_state.py#L81), [99-100](../../../tests/model/module/adoption/state/test_state.py#L99), [117-118](../../../tests/model/module/adoption/state/test_state.py#L117), [120](../../../tests/model/module/adoption/state/test_state.py#L120), [141-142](../../../tests/model/module/adoption/state/test_state.py#L141), [156-160](../../../tests/model/module/adoption/state/test_state.py#L156), [166](../../../tests/model/module/adoption/state/test_state.py#L166) | +38 | −5 |
| [`tests/module/adoption/pipeline/check/test_check.py`](../../../tests/module/adoption/pipeline/check/test_check.py) | Added | [1-49](../../../tests/module/adoption/pipeline/check/test_check.py#L1) | +49 | −0 |
| [`tests/module/adoption/pipeline/ci/stand_in_reader.py`](../../../tests/module/adoption/pipeline/ci/stand_in_reader.py) | Added | [1-32](../../../tests/module/adoption/pipeline/ci/stand_in_reader.py#L1) | +32 | −0 |
| [`tests/module/adoption/pipeline/ci/test_ci.py`](../../../tests/module/adoption/pipeline/ci/test_ci.py) | Added | [1-140](../../../tests/module/adoption/pipeline/ci/test_ci.py#L1) | +140 | −0 |
| [`tests/module/adoption/pipeline/hook/test_hook.py`](../../../tests/module/adoption/pipeline/hook/test_hook.py) | Added | [1-126](../../../tests/module/adoption/pipeline/hook/test_hook.py#L1) | +126 | −0 |
| [`tests/module/adoption/pipeline/join/test_join.py`](../../../tests/module/adoption/pipeline/join/test_join.py) | Added | [1-86](../../../tests/module/adoption/pipeline/join/test_join.py#L1) | +86 | −0 |
| [`tests/module/adoption/pipeline/number/test_number.py`](../../../tests/module/adoption/pipeline/number/test_number.py) | Added | [1-23](../../../tests/module/adoption/pipeline/number/test_number.py#L1) | +23 | −0 |
| [`tests/module/adoption/pipeline/owner/test_owner.py`](../../../tests/module/adoption/pipeline/owner/test_owner.py) | Added | [1-43](../../../tests/module/adoption/pipeline/owner/test_owner.py#L1) | +43 | −0 |
| [`tests/module/adoption/pipeline/protection/stand_in_adapter.py`](../../../tests/module/adoption/pipeline/protection/stand_in_adapter.py) | Added | [1-22](../../../tests/module/adoption/pipeline/protection/stand_in_adapter.py#L1) | +22 | −0 |
| [`tests/module/adoption/pipeline/protection/test_protection.py`](../../../tests/module/adoption/pipeline/protection/test_protection.py) | Added | [1-133](../../../tests/module/adoption/pipeline/protection/test_protection.py#L1) | +133 | −0 |
| [`tests/module/adoption/pipeline/step/helpers.py`](../../../tests/module/adoption/pipeline/step/helpers.py) | Added | [1-115](../../../tests/module/adoption/pipeline/step/helpers.py#L1) | +115 | −0 |
| [`tests/module/adoption/pipeline/step/test_step.py`](../../../tests/module/adoption/pipeline/step/test_step.py) | Added | [1-150](../../../tests/module/adoption/pipeline/step/test_step.py#L1) | +150 | −0 |
| **65 files** | | | **+29746** | **−18855** |
<!-- /changes -->

- [`src/hscaffold/extension/adapter/git/protection.py`](../../../src/hscaffold/extension/adapter/git/protection.py): the `ProtectionReader` base: claims a CI path, names a resource, masks secrets, reads protection with a degradation, and declares `read_jobs` abstract. It is a file, not a folder, beside `host.py`.
- [`src/hscaffold/extension/adapter/git/github/protection/protection.py`](../../../src/hscaffold/extension/adapter/git/github/protection/protection.py), [`src/hscaffold/extension/adapter/git/gitlab/protection/protection.py`](../../../src/hscaffold/extension/adapter/git/gitlab/protection/protection.py), [`src/hscaffold/extension/adapter/git/bitbucket/protection/protection.py`](../../../src/hscaffold/extension/adapter/git/bitbucket/protection/protection.py): one reader per host, with its CI paths, its token hint and its own parser. The READMEs and graphs beside them are updated.
- [`src/hscaffold/model/extension/adapter/git/pipeline/job/job.py`](../../../src/hscaffold/model/extension/adapter/git/pipeline/job/job.py) and its [`exceptions`](../../../src/hscaffold/model/extension/adapter/git/pipeline/job/exception/pipeline_job_exceptions.py): the `PipelineJob` model, with a validator per field.
- [`src/hscaffold/model/extension/adapter/git/exception/pipeline_read_errors.py`](../../../src/hscaffold/model/extension/adapter/git/exception/pipeline_read_errors.py): the `SEPipelineReadError` family (unparsable, unreadable).
- [`src/hscaffold/model/module/adoption/state/state.py`](../../../src/hscaffold/model/module/adoption/state/state.py), lines [`45`](../../../src/hscaffold/model/module/adoption/state/state.py#L45) and [`105-122`](../../../src/hscaffold/model/module/adoption/state/state.py#L105-L122), and [`adopt_state_exceptions.py`](../../../src/hscaffold/model/module/adoption/state/exception/adopt_state_exceptions.py): the `not_read` list of gaps and its validator.
- [`src/hscaffold/module/adoption/pipeline/`](../../../src/hscaffold/module/adoption/pipeline/step/step.py): eight one-class sub-folders: [`check`](../../../src/hscaffold/module/adoption/pipeline/check/check.py), [`number`](../../../src/hscaffold/module/adoption/pipeline/number/number.py), [`ci`](../../../src/hscaffold/module/adoption/pipeline/ci/ci.py), [`hook`](../../../src/hscaffold/module/adoption/pipeline/hook/hook.py), [`owner`](../../../src/hscaffold/module/adoption/pipeline/owner/owner.py), [`protection`](../../../src/hscaffold/module/adoption/pipeline/protection/protection.py), [`join`](../../../src/hscaffold/module/adoption/pipeline/join/join.py) and [`step`](../../../src/hscaffold/module/adoption/pipeline/step/step.py). The READMEs of the adoption module and model are updated.
- [`tests/core/credential/leak/test_token_leaks.py`](../../../tests/core/credential/leak/test_token_leaks.py): the token-leak test extended to the new readers (acceptance criterion 5).
- `tests/`: a test file per new class, under [`tests/module/adoption/pipeline/`](../../../tests/module/adoption/pipeline/step/test_step.py), [`tests/extension/adapter/git/`](../../../tests/extension/adapter/git/protection/test_protection.py) and [`tests/model/`](../../../tests/model/extension/adapter/git/pipeline/job/test_job.py). The step tests at [`tests/module/adoption/pipeline/step/test_step.py:131`](../../../tests/module/adoption/pipeline/step/test_step.py#L131) and [`:139`](../../../tests/module/adoption/pipeline/step/test_step.py#L139) run the host path through the real registry and the real GitHub adapter, with no network.

## 🧪 How to test it

```bash
uv run pytest tests/module/adoption/pipeline -n 2
uv run pytest tests/extension/adapter/git -n 2
uv run pytest tests/model/extension/adapter/git tests/model/module/adoption -n 2
uv run pytest tests/convention -n 2
```

The first runs the step and its readers against samples (criteria 1 to 7), the second the host readers, the third the models and the convention tests check the file shape.

## 🧾 Evidence

- [Tests](tests-evidences/pytest.txt): 24911 passed, 30 skipped.
- [Type check](tests-evidences/mypy.txt): no issues in 3646 source files.
- [Lint](tests-evidences/ruff-check.txt): all checks passed.
- [Format](tests-evidences/ruff-format.txt): 55 files already formatted.
- [Merged onto develop](tests-evidences/onto-develop.txt): checked on a commit holding `origin/develop`.
- [Review findings](tests-evidences/review-findings.json) and [verdict](tests-evidences/verdict.json).

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`tests/module/adoption/pipeline/step/test_step.py`](../../../tests/module/adoption/pipeline/step/test_step.py) | Build the variable name with CredentialToken.variable_of(CredentialName.GITHUB) (or whichever member names the GitHub token) instead of the literal string. |
| [`tests/module/adoption/pipeline/step/test_step.py`](../../../tests/module/adoption/pipeline/step/test_step.py) | Capture the logs with caplog and assert one WARNING record that names SEGitConfigInvalidRepository, and that the record does not hold the address. |
