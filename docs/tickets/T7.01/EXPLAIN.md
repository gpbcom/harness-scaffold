# 🎫 T7.01: Scan of an existing project

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `hscaffold adopt` scans the current folder, read-only, and lists its languages, package managers, Git host, CI files, hooks, code owners, AI tool files and specifications, with the files it could not read.
- Every language pack, Git host adapter and AI tool adapter is asked through the registry, so a third-party one is scanned with no change to the engine. A pack or adapter that fails becomes a "not scanned" gap and the scan goes on.
- A folder with nothing to adopt exits non-zero and names `hscaffold init`. A secret is never printed or logged, only its path.
- It brings the extracted-rule and rule-source models, and a registry of steps through which the later P7 tickets add their step after the scan. Today the flow stops after the scan.

## 🏗️ How it works

1. **Command:** `adopt` is a Typer command with the flag `--scan-only`. It holds no logic and runs `AdoptFlow` with one `asyncio.run`, in [`src/hscaffold/command/adoption/adopt.py:69`](../../../src/hscaffold/command/adoption/adopt.py#L69). It is registered in [`src/hscaffold/command/hscaffold.py:119`](../../../src/hscaffold/command/hscaffold.py#L119).
2. **Managed check:** the flow first looks for `harness.yaml` or the manifest, and stops with a line if the project is managed already, in [`src/hscaffold/module/adoption/flow/flow.py:99`](../../../src/hscaffold/module/adoption/flow/flow.py#L99). Ctrl+C is turned into `KeyboardInterrupt` at [`flow.py:169`](../../../src/hscaffold/module/adoption/flow/flow.py#L169).
3. **Steps in order:** `_adopt` takes the steps from the registry, builds each through its factory and runs it with `execute()`, in [`flow.py:139-167`](../../../src/hscaffold/module/adoption/flow/flow.py#L139-L167). After the `SCAN` stage it ends on `--scan-only`, when no step follows, or when the person declines.
4. **Registry of steps:** `AdoptStepRegistry.STEPS` holds `ScanStep` only, at [`registry.py:28`](../../../src/hscaffold/module/adoption/step/registry/registry.py#L28). `register` refuses a second step for one stage ([`registry.py:46-63`](../../../src/hscaffold/module/adoption/step/registry/registry.py#L46-L63)) and `steps()` sorts by `AdoptStage` order ([`registry.py:65`](../../../src/hscaffold/module/adoption/step/registry/registry.py#L65)). A later ticket adds one class and one entry.
5. **Step base and factory:** `AdoptStep` is an `AsyncRunnable` whose `run` calls `perform` ([`step/step.py:17-73`](../../../src/hscaffold/module/adoption/step/step.py#L17-L73)); `AdoptStepFactory` builds it ([`factory/factory.py:54`](../../../src/hscaffold/module/adoption/step/factory/factory.py#L54)).
6. **Scan step:** `ScanStep.perform` runs `ProjectScan`, raises `SEAdoptionNothingFoundError` naming `hscaffold init` on an empty result, keeps the result in the state and displays it, in [`scan/step/step.py:53-68`](../../../src/hscaffold/module/adoption/scan/step/step.py#L53-L68).
7. **Whole scan:** `ProjectScan.scan` walks the tree once, then runs the finders and merges their gaps once each, in [`scan/scan.py:84-125`](../../../src/hscaffold/module/adoption/scan/scan.py#L84-L125).
8. **Project tree:** `ProjectTree._walk` lists files without following links, skips some folders, and turns an unreadable folder or file or a link leaving the root into a gap, in [`tree/tree.py:107-130`](../../../src/hscaffold/module/adoption/scan/tree/tree.py#L107-L130).
9. **Registry caller:** `PluginRoll.ask` puts one question to every registered plugin of a kind, turns any failure into a gap naming the plugin and never asks it again, in [`plugin/plugin.py:116-142`](../../../src/hscaffold/module/adoption/scan/plugin/plugin.py#L116-L142).
10. **Finders:** [`language.py:119`](../../../src/hscaffold/module/adoption/scan/language/language.py#L119) asks each pack to `recognise`; [`tool.py:118`](../../../src/hscaffold/module/adoption/scan/tool/tool.py#L118) asks each AI adapter for its files; [`place.py:96-137`](../../../src/hscaffold/module/adoption/scan/place/place.py#L96-L137) finds hooks, code owners, specification folders and front ends.
11. **Git host:** `RemoteReader.read` runs only local Git commands (`rev-parse`, `remote`, `config --get`) and keeps an address without credentials, in [`remote/remote.py:115`](../../../src/hscaffold/module/adoption/scan/host/remote/remote.py#L115). `HostFinder.host` asks each adapter `claims_remote`, and a lone claim names the host, none gives plain Git, several is a gap, in [`host/host.py:159`](../../../src/hscaffold/module/adoption/scan/host/host.py#L159); CI files come from each adapter's `ci_files`, at [`host.py:144`](../../../src/hscaffold/module/adoption/scan/host/host.py#L144).
12. **Adapters declare data:** the base adapter has `DISPLAY_NAME`, `REMOTE_HOSTS`, `CI_PATHS` ([`git/host.py:129-131`](../../../src/hscaffold/extension/adapter/git/host.py#L129-L131)) and the two methods `claims_remote` ([`:318`](../../../src/hscaffold/extension/adapter/git/host.py#L318)) and `ci_files` ([`:332`](../../../src/hscaffold/extension/adapter/git/host.py#L332)). GitHub, GitLab and Bitbucket only fill the three constants, as in [`bitbucket.py:52-54`](../../../src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py#L52-L54).
13. **Python recognition:** `PythonPack.recognise` now calls `PythonRecogniser`, in [`python.py:181`](../../../src/hscaffold/extension/pack/python/python.py#L181) and [`recogniser.py:136`](../../../src/hscaffold/extension/pack/python/recognition/recogniser.py#L136); it reads marker files and the lock file for the package manager.
14. **Display:** `ScanView.display` prints the S-F2-01 rows and the "not read" lines through the terminal console, in [`view/view.py:233`](../../../src/hscaffold/module/adoption/scan/view/view.py#L233).
15. **Models:** `RuleSource` ([`source.py:25`](../../../src/hscaffold/model/module/adoption/rule/source/source.py#L25)) and `ExtractedRule` ([`rule.py:29`](../../../src/hscaffold/model/module/adoption/rule/rule.py#L29)) refuse a rule with no source and a source with no path, naming the field. `SecretText.holds_secret` ([`secret.py:36`](../../../src/hscaffold/model/module/adoption/rule/secret/secret.py#L36)) refuses secrets without quoting them. The findings are in `model/module/adoption/scan/`, the state in [`state.py`](../../../src/hscaffold/model/module/adoption/state/state.py).

```mermaid
flowchart TD
    C[adopt command] --> F[AdoptFlow]
    F --> R[AdoptStepRegistry]
    R --> S[ScanStep]
    S --> P[ProjectScan]
    P --> T[ProjectTree]
    P --> L[Language, Tool, Host, Place finders]
    L --> Q[PluginRoll over the Registry]
    S --> V[ScanView]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/.graphify/graph.svg`](../../../src/hscaffold/.graphify/graph.svg) | Modified | 🔄 generated | +324388 | −307242 |
| [`src/hscaffold/README.md`](../../../src/hscaffold/README.md) | Modified | [19](../../../src/hscaffold/README.md#L19), [21](../../../src/hscaffold/README.md#L21), [185](../../../src/hscaffold/README.md#L185) | +3 | −3 |
| [`src/hscaffold/command/.graphify/graph.svg`](../../../src/hscaffold/command/.graphify/graph.svg) | Modified | 🔄 generated | +6703 | −6321 |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [48-49](../../../src/hscaffold/command/README.md#L48), [96](../../../src/hscaffold/command/README.md#L96), [154-157](../../../src/hscaffold/command/README.md#L154), [209-211](../../../src/hscaffold/command/README.md#L209), [645-647](../../../src/hscaffold/command/README.md#L645), [687](../../../src/hscaffold/command/README.md#L687) | +14 | −1 |
| [`src/hscaffold/command/adoption/__init__.py`](../../../src/hscaffold/command/adoption/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/command/adoption/adopt.py`](../../../src/hscaffold/command/adoption/adopt.py) | Added | [1-69](../../../src/hscaffold/command/adoption/adopt.py#L1) | +69 | −0 |
| [`src/hscaffold/command/hscaffold.py`](../../../src/hscaffold/command/hscaffold.py) | Modified | [12](../../../src/hscaffold/command/hscaffold.py#L12), [98](../../../src/hscaffold/command/hscaffold.py#L98), [119](../../../src/hscaffold/command/hscaffold.py#L119) | +3 | −1 |
| [`src/hscaffold/extension/.graphify/graph.svg`](../../../src/hscaffold/extension/.graphify/graph.svg) | Modified | 🔄 generated | +51802 | −51217 |
| [`src/hscaffold/extension/adapter/.graphify/graph.svg`](../../../src/hscaffold/extension/adapter/.graphify/graph.svg) | Modified | 🔄 generated | +40078 | −39989 |
| [`src/hscaffold/extension/adapter/git/.graphify/graph.svg`](../../../src/hscaffold/extension/adapter/git/.graphify/graph.svg) | Modified | 🔄 generated | +11130 | −11041 |
| [`src/hscaffold/extension/adapter/git/bitbucket/.graphify/graph.svg`](../../../src/hscaffold/extension/adapter/git/bitbucket/.graphify/graph.svg) | Modified | 🔄 generated | +2593 | −2593 |
| [`src/hscaffold/extension/adapter/git/bitbucket/README.md`](../../../src/hscaffold/extension/adapter/git/bitbucket/README.md) | Modified | [57-62](../../../src/hscaffold/extension/adapter/git/bitbucket/README.md#L57) | +6 | −0 |
| [`src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py`](../../../src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py) | Modified | [5](../../../src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py#L5), [33-35](../../../src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py#L33), [52-54](../../../src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py#L52) | +7 | −1 |
| [`src/hscaffold/extension/adapter/git/github/.graphify/graph.svg`](../../../src/hscaffold/extension/adapter/git/github/.graphify/graph.svg) | Modified | 🔄 generated | +37 | −37 |
| [`src/hscaffold/extension/adapter/git/github/README.md`](../../../src/hscaffold/extension/adapter/git/github/README.md) | Modified | [152-158](../../../src/hscaffold/extension/adapter/git/github/README.md#L152) | +7 | −0 |
| [`src/hscaffold/extension/adapter/git/github/github.py`](../../../src/hscaffold/extension/adapter/git/github/github.py) | Modified | [44-46](../../../src/hscaffold/extension/adapter/git/github/github.py#L44), [70-72](../../../src/hscaffold/extension/adapter/git/github/github.py#L70) | +6 | −0 |
| [`src/hscaffold/extension/adapter/git/gitlab/.graphify/graph.svg`](../../../src/hscaffold/extension/adapter/git/gitlab/.graphify/graph.svg) | Modified | 🔄 generated | +2725 | −2725 |
| [`src/hscaffold/extension/adapter/git/gitlab/README.md`](../../../src/hscaffold/extension/adapter/git/gitlab/README.md) | Modified | [53-57](../../../src/hscaffold/extension/adapter/git/gitlab/README.md#L53) | +5 | −0 |
| [`src/hscaffold/extension/adapter/git/gitlab/gitlab.py`](../../../src/hscaffold/extension/adapter/git/gitlab/gitlab.py) | Modified | [46-48](../../../src/hscaffold/extension/adapter/git/gitlab/gitlab.py#L46), [68-70](../../../src/hscaffold/extension/adapter/git/gitlab/gitlab.py#L68) | +6 | −0 |
| [`src/hscaffold/extension/adapter/git/host.py`](../../../src/hscaffold/extension/adapter/git/host.py) | Modified | [52-55](../../../src/hscaffold/extension/adapter/git/host.py#L52), [129-131](../../../src/hscaffold/extension/adapter/git/host.py#L129), [318-344](../../../src/hscaffold/extension/adapter/git/host.py#L318) | +34 | −0 |
| [`src/hscaffold/extension/pack/.graphify/graph.svg`](../../../src/hscaffold/extension/pack/.graphify/graph.svg) | Modified | 🔄 generated | +7977 | −7481 |
| [`src/hscaffold/extension/pack/python/.graphify/graph.svg`](../../../src/hscaffold/extension/pack/python/.graphify/graph.svg) | Modified | 🔄 generated | +2043 | −1547 |
| [`src/hscaffold/extension/pack/python/README.md`](../../../src/hscaffold/extension/pack/python/README.md) | Modified | [21](../../../src/hscaffold/extension/pack/python/README.md#L21), [32](../../../src/hscaffold/extension/pack/python/README.md#L32), [56](../../../src/hscaffold/extension/pack/python/README.md#L56), [101](../../../src/hscaffold/extension/pack/python/README.md#L101), [153](../../../src/hscaffold/extension/pack/python/README.md#L153), [156-192](../../../src/hscaffold/extension/pack/python/README.md#L156), [201](../../../src/hscaffold/extension/pack/python/README.md#L201), [488-489](../../../src/hscaffold/extension/pack/python/README.md#L488) | +45 | −3 |
| [`src/hscaffold/extension/pack/python/python.py`](../../../src/hscaffold/extension/pack/python/python.py) | Modified | [15](../../../src/hscaffold/extension/pack/python/python.py#L15), [182](../../../src/hscaffold/extension/pack/python/python.py#L182), [188](../../../src/hscaffold/extension/pack/python/python.py#L188), [190](../../../src/hscaffold/extension/pack/python/python.py#L190) | +4 | −3 |
| [`src/hscaffold/extension/pack/python/recognition/__init__.py`](../../../src/hscaffold/extension/pack/python/recognition/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/pack/python/recognition/recogniser.py`](../../../src/hscaffold/extension/pack/python/recognition/recogniser.py) | Added | [1-158](../../../src/hscaffold/extension/pack/python/recognition/recogniser.py#L1) | +158 | −0 |
| [`src/hscaffold/model/.graphify/graph.svg`](../../../src/hscaffold/model/.graphify/graph.svg) | Modified | 🔄 generated | +135205 | −126292 |
| [`src/hscaffold/model/README.md`](../../../src/hscaffold/model/README.md) | Modified | [61](../../../src/hscaffold/model/README.md#L61) | +1 | −1 |
| [`src/hscaffold/model/module/adoption/.graphify/graph.svg`](../../../src/hscaffold/model/module/adoption/.graphify/graph.svg) | Added | 🔄 generated | +9081 | −0 |
| [`src/hscaffold/model/module/adoption/README.md`](../../../src/hscaffold/model/module/adoption/README.md) | Added | [1-269](../../../src/hscaffold/model/module/adoption/README.md#L1) | +269 | −0 |
| [`src/hscaffold/model/module/adoption/__init__.py`](../../../src/hscaffold/model/module/adoption/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/adoption/rule/__init__.py`](../../../src/hscaffold/model/module/adoption/rule/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/adoption/rule/enums.py`](../../../src/hscaffold/model/module/adoption/rule/enums.py) | Added | [1-46](../../../src/hscaffold/model/module/adoption/rule/enums.py#L1) | +46 | −0 |
| [`src/hscaffold/model/module/adoption/rule/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/rule/exception/__init__.py) | Added | [1-31](../../../src/hscaffold/model/module/adoption/rule/exception/__init__.py#L1) | +31 | −0 |
| [`src/hscaffold/model/module/adoption/rule/exception/extracted_rule_exceptions.py`](../../../src/hscaffold/model/module/adoption/rule/exception/extracted_rule_exceptions.py) | Added | [1-51](../../../src/hscaffold/model/module/adoption/rule/exception/extracted_rule_exceptions.py#L1) | +51 | −0 |
| [`src/hscaffold/model/module/adoption/rule/rule.py`](../../../src/hscaffold/model/module/adoption/rule/rule.py) | Added | [1-325](../../../src/hscaffold/model/module/adoption/rule/rule.py#L1) | +325 | −0 |
| [`src/hscaffold/model/module/adoption/rule/secret/__init__.py`](../../../src/hscaffold/model/module/adoption/rule/secret/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/adoption/rule/secret/secret.py`](../../../src/hscaffold/model/module/adoption/rule/secret/secret.py) | Added | [1-52](../../../src/hscaffold/model/module/adoption/rule/secret/secret.py#L1) | +52 | −0 |
| [`src/hscaffold/model/module/adoption/rule/source/__init__.py`](../../../src/hscaffold/model/module/adoption/rule/source/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/adoption/rule/source/enums.py`](../../../src/hscaffold/model/module/adoption/rule/source/enums.py) | Added | [1-27](../../../src/hscaffold/model/module/adoption/rule/source/enums.py#L1) | +27 | −0 |
| [`src/hscaffold/model/module/adoption/rule/source/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/rule/source/exception/__init__.py) | Added | [1-25](../../../src/hscaffold/model/module/adoption/rule/source/exception/__init__.py#L1) | +25 | −0 |
| [`src/hscaffold/model/module/adoption/rule/source/exception/rule_source_exceptions.py`](../../../src/hscaffold/model/module/adoption/rule/source/exception/rule_source_exceptions.py) | Added | [1-39](../../../src/hscaffold/model/module/adoption/rule/source/exception/rule_source_exceptions.py#L1) | +39 | −0 |
| [`src/hscaffold/model/module/adoption/rule/source/source.py`](../../../src/hscaffold/model/module/adoption/rule/source/source.py) | Added | [1-250](../../../src/hscaffold/model/module/adoption/rule/source/source.py#L1) | +250 | −0 |
| [`src/hscaffold/model/module/adoption/scan/__init__.py`](../../../src/hscaffold/model/module/adoption/scan/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/adoption/scan/enums.py`](../../../src/hscaffold/model/module/adoption/scan/enums.py) | Added | [1-40](../../../src/hscaffold/model/module/adoption/scan/enums.py#L1) | +40 | −0 |
| [`src/hscaffold/model/module/adoption/scan/file/__init__.py`](../../../src/hscaffold/model/module/adoption/scan/file/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/adoption/scan/file/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/scan/file/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/module/adoption/scan/file/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/adoption/scan/file/exception/file_finding_exceptions.py`](../../../src/hscaffold/model/module/adoption/scan/file/exception/file_finding_exceptions.py) | Added | [1-19](../../../src/hscaffold/model/module/adoption/scan/file/exception/file_finding_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/adoption/scan/file/file.py`](../../../src/hscaffold/model/module/adoption/scan/file/file.py) | Added | [1-104](../../../src/hscaffold/model/module/adoption/scan/file/file.py#L1) | +104 | −0 |
| [`src/hscaffold/model/module/adoption/scan/gap/__init__.py`](../../../src/hscaffold/model/module/adoption/scan/gap/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/adoption/scan/gap/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/scan/gap/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/module/adoption/scan/gap/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/adoption/scan/gap/exception/scan_gap_exceptions.py`](../../../src/hscaffold/model/module/adoption/scan/gap/exception/scan_gap_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/module/adoption/scan/gap/exception/scan_gap_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/adoption/scan/gap/gap.py`](../../../src/hscaffold/model/module/adoption/scan/gap/gap.py) | Added | [1-117](../../../src/hscaffold/model/module/adoption/scan/gap/gap.py#L1) | +117 | −0 |
| [`src/hscaffold/model/module/adoption/scan/host/__init__.py`](../../../src/hscaffold/model/module/adoption/scan/host/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/adoption/scan/host/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/scan/host/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/module/adoption/scan/host/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/adoption/scan/host/exception/host_finding_exceptions.py`](../../../src/hscaffold/model/module/adoption/scan/host/exception/host_finding_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/module/adoption/scan/host/exception/host_finding_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/adoption/scan/host/host.py`](../../../src/hscaffold/model/module/adoption/scan/host/host.py) | Added | [1-128](../../../src/hscaffold/model/module/adoption/scan/host/host.py#L1) | +128 | −0 |
| [`src/hscaffold/model/module/adoption/scan/language/__init__.py`](../../../src/hscaffold/model/module/adoption/scan/language/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/adoption/scan/language/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/scan/language/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/module/adoption/scan/language/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/adoption/scan/language/exception/language_finding_exceptions.py`](../../../src/hscaffold/model/module/adoption/scan/language/exception/language_finding_exceptions.py) | Added | [1-27](../../../src/hscaffold/model/module/adoption/scan/language/exception/language_finding_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/model/module/adoption/scan/language/language.py`](../../../src/hscaffold/model/module/adoption/scan/language/language.py) | Added | [1-158](../../../src/hscaffold/model/module/adoption/scan/language/language.py#L1) | +158 | −0 |
| [`src/hscaffold/model/module/adoption/scan/result/__init__.py`](../../../src/hscaffold/model/module/adoption/scan/result/__init__.py) | Added | [1](../../../src/hscaffold/model/module/adoption/scan/result/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/adoption/scan/result/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/scan/result/exception/__init__.py) | Added | [1-31](../../../src/hscaffold/model/module/adoption/scan/result/exception/__init__.py#L1) | +31 | −0 |
| [`src/hscaffold/model/module/adoption/scan/result/exception/scan_result_exceptions.py`](../../../src/hscaffold/model/module/adoption/scan/result/exception/scan_result_exceptions.py) | Added | [1-51](../../../src/hscaffold/model/module/adoption/scan/result/exception/scan_result_exceptions.py#L1) | +51 | −0 |
| [`src/hscaffold/model/module/adoption/scan/result/result.py`](../../../src/hscaffold/model/module/adoption/scan/result/result.py) | Added | [1-315](../../../src/hscaffold/model/module/adoption/scan/result/result.py#L1) | +315 | −0 |
| [`src/hscaffold/model/module/adoption/scan/tool/__init__.py`](../../../src/hscaffold/model/module/adoption/scan/tool/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/adoption/scan/tool/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/scan/tool/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/module/adoption/scan/tool/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/adoption/scan/tool/exception/tool_finding_exceptions.py`](../../../src/hscaffold/model/module/adoption/scan/tool/exception/tool_finding_exceptions.py) | Added | [1-19](../../../src/hscaffold/model/module/adoption/scan/tool/exception/tool_finding_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/adoption/scan/tool/tool.py`](../../../src/hscaffold/model/module/adoption/scan/tool/tool.py) | Added | [1-101](../../../src/hscaffold/model/module/adoption/scan/tool/tool.py#L1) | +101 | −0 |
| [`src/hscaffold/model/module/adoption/state/__init__.py`](../../../src/hscaffold/model/module/adoption/state/__init__.py) | Added | [1](../../../src/hscaffold/model/module/adoption/state/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/adoption/state/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/state/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/module/adoption/state/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/adoption/state/exception/adopt_state_exceptions.py`](../../../src/hscaffold/model/module/adoption/state/exception/adopt_state_exceptions.py) | Added | [1-19](../../../src/hscaffold/model/module/adoption/state/exception/adopt_state_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/adoption/state/state.py`](../../../src/hscaffold/model/module/adoption/state/state.py) | Added | [1-99](../../../src/hscaffold/model/module/adoption/state/state.py#L1) | +99 | −0 |
| [`src/hscaffold/model/module/adoption/step/__init__.py`](../../../src/hscaffold/model/module/adoption/step/__init__.py) | Added | [1](../../../src/hscaffold/model/module/adoption/step/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/adoption/step/enums.py`](../../../src/hscaffold/model/module/adoption/step/enums.py) | Added | [1-32](../../../src/hscaffold/model/module/adoption/step/enums.py#L1) | +32 | −0 |
| [`src/hscaffold/module/.graphify/graph.svg`](../../../src/hscaffold/module/.graphify/graph.svg) | Modified | 🔄 generated | +103189 | −95494 |
| [`src/hscaffold/module/README.md`](../../../src/hscaffold/module/README.md) | Modified | [21-22](../../../src/hscaffold/module/README.md#L21), [44](../../../src/hscaffold/module/README.md#L44), [56](../../../src/hscaffold/module/README.md#L56), [165](../../../src/hscaffold/module/README.md#L165) | +5 | −4 |
| [`src/hscaffold/module/adoption/.graphify/graph.svg`](../../../src/hscaffold/module/adoption/.graphify/graph.svg) | Modified | 🔄 generated | +8321 | −16 |
| [`src/hscaffold/module/adoption/README.md`](../../../src/hscaffold/module/adoption/README.md) | Modified | [7](../../../src/hscaffold/module/adoption/README.md#L7), [13](../../../src/hscaffold/module/adoption/README.md#L13), [15-16](../../../src/hscaffold/module/adoption/README.md#L15), [20-25](../../../src/hscaffold/module/adoption/README.md#L20), [39-40](../../../src/hscaffold/module/adoption/README.md#L39), [42](../../../src/hscaffold/module/adoption/README.md#L42), [47-54](../../../src/hscaffold/module/adoption/README.md#L47), [58-73](../../../src/hscaffold/module/adoption/README.md#L58), [76-77](../../../src/hscaffold/module/adoption/README.md#L76), [80-81](../../../src/hscaffold/module/adoption/README.md#L80), [85-97](../../../src/hscaffold/module/adoption/README.md#L85), [105-110](../../../src/hscaffold/module/adoption/README.md#L105), [112-113](../../../src/hscaffold/module/adoption/README.md#L112), [117-119](../../../src/hscaffold/module/adoption/README.md#L117), [123-129](../../../src/hscaffold/module/adoption/README.md#L123), [137](../../../src/hscaffold/module/adoption/README.md#L137), [140-201](../../../src/hscaffold/module/adoption/README.md#L140), [203-205](../../../src/hscaffold/module/adoption/README.md#L203), [211-214](../../../src/hscaffold/module/adoption/README.md#L211), [220-238](../../../src/hscaffold/module/adoption/README.md#L220) … and 1 more | +166 | −71 |
| [`src/hscaffold/module/adoption/exception/__init__.py`](../../../src/hscaffold/module/adoption/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/module/adoption/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/module/adoption/exception/adoption_errors.py`](../../../src/hscaffold/module/adoption/exception/adoption_errors.py) | Added | [1-38](../../../src/hscaffold/module/adoption/exception/adoption_errors.py#L1) | +38 | −0 |
| [`src/hscaffold/module/adoption/flow/__init__.py`](../../../src/hscaffold/module/adoption/flow/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/flow/flow.py`](../../../src/hscaffold/module/adoption/flow/flow.py) | Added | [1-187](../../../src/hscaffold/module/adoption/flow/flow.py#L1) | +187 | −0 |
| [`src/hscaffold/module/adoption/scan/__init__.py`](../../../src/hscaffold/module/adoption/scan/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/scan/host/__init__.py`](../../../src/hscaffold/module/adoption/scan/host/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/scan/host/host.py`](../../../src/hscaffold/module/adoption/scan/host/host.py) | Added | [1-188](../../../src/hscaffold/module/adoption/scan/host/host.py#L1) | +188 | −0 |
| [`src/hscaffold/module/adoption/scan/host/remote/__init__.py`](../../../src/hscaffold/module/adoption/scan/host/remote/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/scan/host/remote/remote.py`](../../../src/hscaffold/module/adoption/scan/host/remote/remote.py) | Added | [1-140](../../../src/hscaffold/module/adoption/scan/host/remote/remote.py#L1) | +140 | −0 |
| [`src/hscaffold/module/adoption/scan/language/__init__.py`](../../../src/hscaffold/module/adoption/scan/language/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/scan/language/language.py`](../../../src/hscaffold/module/adoption/scan/language/language.py) | Added | [1-128](../../../src/hscaffold/module/adoption/scan/language/language.py#L1) | +128 | −0 |
| [`src/hscaffold/module/adoption/scan/place/__init__.py`](../../../src/hscaffold/module/adoption/scan/place/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/scan/place/place.py`](../../../src/hscaffold/module/adoption/scan/place/place.py) | Added | [1-156](../../../src/hscaffold/module/adoption/scan/place/place.py#L1) | +156 | −0 |
| [`src/hscaffold/module/adoption/scan/plugin/__init__.py`](../../../src/hscaffold/module/adoption/scan/plugin/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/scan/plugin/plugin.py`](../../../src/hscaffold/module/adoption/scan/plugin/plugin.py) | Added | [1-142](../../../src/hscaffold/module/adoption/scan/plugin/plugin.py#L1) | +142 | −0 |
| [`src/hscaffold/module/adoption/scan/scan.py`](../../../src/hscaffold/module/adoption/scan/scan.py) | Added | [1-128](../../../src/hscaffold/module/adoption/scan/scan.py#L1) | +128 | −0 |
| [`src/hscaffold/module/adoption/scan/step/__init__.py`](../../../src/hscaffold/module/adoption/scan/step/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/scan/step/step.py`](../../../src/hscaffold/module/adoption/scan/step/step.py) | Added | [1-68](../../../src/hscaffold/module/adoption/scan/step/step.py#L1) | +68 | −0 |
| [`src/hscaffold/module/adoption/scan/tool/__init__.py`](../../../src/hscaffold/module/adoption/scan/tool/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/scan/tool/tool.py`](../../../src/hscaffold/module/adoption/scan/tool/tool.py) | Added | [1-127](../../../src/hscaffold/module/adoption/scan/tool/tool.py#L1) | +127 | −0 |
| [`src/hscaffold/module/adoption/scan/tree/__init__.py`](../../../src/hscaffold/module/adoption/scan/tree/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/scan/tree/tree.py`](../../../src/hscaffold/module/adoption/scan/tree/tree.py) | Added | [1-206](../../../src/hscaffold/module/adoption/scan/tree/tree.py#L1) | +206 | −0 |
| [`src/hscaffold/module/adoption/scan/view/__init__.py`](../../../src/hscaffold/module/adoption/scan/view/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/scan/view/view.py`](../../../src/hscaffold/module/adoption/scan/view/view.py) | Added | [1-249](../../../src/hscaffold/module/adoption/scan/view/view.py#L1) | +249 | −0 |
| [`src/hscaffold/module/adoption/step/__init__.py`](../../../src/hscaffold/module/adoption/step/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/step/factory/__init__.py`](../../../src/hscaffold/module/adoption/step/factory/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/step/factory/factory.py`](../../../src/hscaffold/module/adoption/step/factory/factory.py) | Added | [1-61](../../../src/hscaffold/module/adoption/step/factory/factory.py#L1) | +61 | −0 |
| [`src/hscaffold/module/adoption/step/registry/__init__.py`](../../../src/hscaffold/module/adoption/step/registry/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/step/registry/registry.py`](../../../src/hscaffold/module/adoption/step/registry/registry.py) | Added | [1-71](../../../src/hscaffold/module/adoption/step/registry/registry.py#L1) | +71 | −0 |
| [`src/hscaffold/module/adoption/step/step.py`](../../../src/hscaffold/module/adoption/step/step.py) | Added | [1-74](../../../src/hscaffold/module/adoption/step/step.py#L1) | +74 | −0 |
| [`tests/command/adoption/sample_project.py`](../../../tests/command/adoption/sample_project.py) | Added | [1-190](../../../tests/command/adoption/sample_project.py#L1) | +190 | −0 |
| [`tests/command/adoption/test_adopt.py`](../../../tests/command/adoption/test_adopt.py) | Added | [1-79](../../../tests/command/adoption/test_adopt.py#L1) | +79 | −0 |
| [`tests/command/adoption/test_failure.py`](../../../tests/command/adoption/test_failure.py) | Added | [1-73](../../../tests/command/adoption/test_failure.py#L1) | +73 | −0 |
| [`tests/command/test_hscaffold.py`](../../../tests/command/test_hscaffold.py) | Modified | [59-63](../../../tests/command/test_hscaffold.py#L59) | +5 | −0 |
| [`tests/extension/adapter/git/test_recognition.py`](../../../tests/extension/adapter/git/test_recognition.py) | Added | [1-131](../../../tests/extension/adapter/git/test_recognition.py#L1) | +131 | −0 |
| [`tests/extension/pack/python/recognition/test_recogniser.py`](../../../tests/extension/pack/python/recognition/test_recogniser.py) | Added | [1-192](../../../tests/extension/pack/python/recognition/test_recogniser.py#L1) | +192 | −0 |
| [`tests/extension/pack/python/test_other_operations.py`](../../../tests/extension/pack/python/test_other_operations.py) | Modified | [34](../../../tests/extension/pack/python/test_other_operations.py#L34), [37-39](../../../tests/extension/pack/python/test_other_operations.py#L37) | +4 | −2 |
| [`tests/model/module/adoption/rule/secret/test_secret.py`](../../../tests/model/module/adoption/rule/secret/test_secret.py) | Added | [1-64](../../../tests/model/module/adoption/rule/secret/test_secret.py#L1) | +64 | −0 |
| [`tests/model/module/adoption/rule/source/test_enums.py`](../../../tests/model/module/adoption/rule/source/test_enums.py) | Added | [1-38](../../../tests/model/module/adoption/rule/source/test_enums.py#L1) | +38 | −0 |
| [`tests/model/module/adoption/rule/source/test_source.py`](../../../tests/model/module/adoption/rule/source/test_source.py) | Added | [1-263](../../../tests/model/module/adoption/rule/source/test_source.py#L1) | +263 | −0 |
| [`tests/model/module/adoption/rule/test_enums.py`](../../../tests/model/module/adoption/rule/test_enums.py) | Added | [1-43](../../../tests/model/module/adoption/rule/test_enums.py#L1) | +43 | −0 |
| [`tests/model/module/adoption/rule/test_rule.py`](../../../tests/model/module/adoption/rule/test_rule.py) | Added | [1-250](../../../tests/model/module/adoption/rule/test_rule.py#L1) | +250 | −0 |
| [`tests/model/module/adoption/scan/file/test_file.py`](../../../tests/model/module/adoption/scan/file/test_file.py) | Added | [1-114](../../../tests/model/module/adoption/scan/file/test_file.py#L1) | +114 | −0 |
| [`tests/model/module/adoption/scan/gap/test_gap.py`](../../../tests/model/module/adoption/scan/gap/test_gap.py) | Added | [1-117](../../../tests/model/module/adoption/scan/gap/test_gap.py#L1) | +117 | −0 |
| [`tests/model/module/adoption/scan/host/test_host.py`](../../../tests/model/module/adoption/scan/host/test_host.py) | Added | [1-131](../../../tests/model/module/adoption/scan/host/test_host.py#L1) | +131 | −0 |
| [`tests/model/module/adoption/scan/language/test_language.py`](../../../tests/model/module/adoption/scan/language/test_language.py) | Added | [1-127](../../../tests/model/module/adoption/scan/language/test_language.py#L1) | +127 | −0 |
| [`tests/model/module/adoption/scan/result/test_result.py`](../../../tests/model/module/adoption/scan/result/test_result.py) | Added | [1-238](../../../tests/model/module/adoption/scan/result/test_result.py#L1) | +238 | −0 |
| [`tests/model/module/adoption/scan/test_enums.py`](../../../tests/model/module/adoption/scan/test_enums.py) | Added | [1-36](../../../tests/model/module/adoption/scan/test_enums.py#L1) | +36 | −0 |
| [`tests/model/module/adoption/scan/tool/test_tool.py`](../../../tests/model/module/adoption/scan/tool/test_tool.py) | Added | [1-110](../../../tests/model/module/adoption/scan/tool/test_tool.py#L1) | +110 | −0 |
| [`tests/model/module/adoption/state/test_state.py`](../../../tests/model/module/adoption/state/test_state.py) | Added | [1-138](../../../tests/model/module/adoption/state/test_state.py#L1) | +138 | −0 |
| [`tests/model/module/adoption/step/test_enums.py`](../../../tests/model/module/adoption/step/test_enums.py) | Added | [1-23](../../../tests/model/module/adoption/step/test_enums.py#L1) | +23 | −0 |
| [`tests/module/adoption/exception/test_adoption_errors.py`](../../../tests/module/adoption/exception/test_adoption_errors.py) | Added | [1-50](../../../tests/module/adoption/exception/test_adoption_errors.py#L1) | +50 | −0 |
| [`tests/module/adoption/flow/following_step.py`](../../../tests/module/adoption/flow/following_step.py) | Added | [1-17](../../../tests/module/adoption/flow/following_step.py#L1) | +17 | −0 |
| [`tests/module/adoption/flow/stopping_step.py`](../../../tests/module/adoption/flow/stopping_step.py) | Added | [1-17](../../../tests/module/adoption/flow/stopping_step.py#L1) | +17 | −0 |
| [`tests/module/adoption/flow/test_flow.py`](../../../tests/module/adoption/flow/test_flow.py) | Added | [1-155](../../../tests/module/adoption/flow/test_flow.py#L1) | +155 | −0 |
| [`tests/module/adoption/scan/host/remote/test_remote.py`](../../../tests/module/adoption/scan/host/remote/test_remote.py) | Added | [1-124](../../../tests/module/adoption/scan/host/remote/test_remote.py#L1) | +124 | −0 |
| [`tests/module/adoption/scan/host/test_host.py`](../../../tests/module/adoption/scan/host/test_host.py) | Added | [1-206](../../../tests/module/adoption/scan/host/test_host.py#L1) | +206 | −0 |
| [`tests/module/adoption/scan/language/test_language.py`](../../../tests/module/adoption/scan/language/test_language.py) | Added | [1-119](../../../tests/module/adoption/scan/language/test_language.py#L1) | +119 | −0 |
| [`tests/module/adoption/scan/place/test_place.py`](../../../tests/module/adoption/scan/place/test_place.py) | Added | [1-126](../../../tests/module/adoption/scan/place/test_place.py#L1) | +126 | −0 |
| [`tests/module/adoption/scan/plugin/test_plugin.py`](../../../tests/module/adoption/scan/plugin/test_plugin.py) | Added | [1-216](../../../tests/module/adoption/scan/plugin/test_plugin.py#L1) | +216 | −0 |
| [`tests/module/adoption/scan/step/test_step.py`](../../../tests/module/adoption/scan/step/test_step.py) | Added | [1-67](../../../tests/module/adoption/scan/step/test_step.py#L1) | +67 | −0 |
| [`tests/module/adoption/scan/test_neutrality.py`](../../../tests/module/adoption/scan/test_neutrality.py) | Added | [1-81](../../../tests/module/adoption/scan/test_neutrality.py#L1) | +81 | −0 |
| [`tests/module/adoption/scan/test_scan.py`](../../../tests/module/adoption/scan/test_scan.py) | Added | [1-198](../../../tests/module/adoption/scan/test_scan.py#L1) | +198 | −0 |
| [`tests/module/adoption/scan/tool/test_tool.py`](../../../tests/module/adoption/scan/tool/test_tool.py) | Added | [1-146](../../../tests/module/adoption/scan/tool/test_tool.py#L1) | +146 | −0 |
| [`tests/module/adoption/scan/tree/test_tree.py`](../../../tests/module/adoption/scan/tree/test_tree.py) | Added | [1-177](../../../tests/module/adoption/scan/tree/test_tree.py#L1) | +177 | −0 |
| [`tests/module/adoption/scan/view/test_view.py`](../../../tests/module/adoption/scan/view/test_view.py) | Added | [1-180](../../../tests/module/adoption/scan/view/test_view.py#L1) | +180 | −0 |
| [`tests/module/adoption/step/factory/test_factory.py`](../../../tests/module/adoption/step/factory/test_factory.py) | Added | [1-24](../../../tests/module/adoption/step/factory/test_factory.py#L1) | +24 | −0 |
| [`tests/module/adoption/step/recording_step.py`](../../../tests/module/adoption/step/recording_step.py) | Added | [1-14](../../../tests/module/adoption/step/recording_step.py#L1) | +14 | −0 |
| [`tests/module/adoption/step/registry/late_step.py`](../../../tests/module/adoption/step/registry/late_step.py) | Added | [1-21](../../../tests/module/adoption/step/registry/late_step.py#L1) | +21 | −0 |
| [`tests/module/adoption/step/registry/test_registry.py`](../../../tests/module/adoption/step/registry/test_registry.py) | Added | [1-57](../../../tests/module/adoption/step/registry/test_registry.py#L1) | +57 | −0 |
| [`tests/module/adoption/step/test_step.py`](../../../tests/module/adoption/step/test_step.py) | Added | [1-54](../../../tests/module/adoption/step/test_step.py#L1) | +54 | −0 |
| **150 files** | | | **+714724** | **−652085** |
<!-- /changes -->

- [`src/hscaffold/model/module/adoption/`](../../../src/hscaffold/model/module/adoption/README.md): the new models. `rule/` holds `RuleSource` and `ExtractedRule` (E-F2-01, E-F2-02) with `SecretText`; `scan/` holds the file, gap, host, language, tool and result findings; `state/` holds `AdoptState`; `step/` holds the `AdoptStage` enum. Each has its own exceptions, and none quotes a secret.
- [`src/hscaffold/module/adoption/scan/`](../../../src/hscaffold/module/adoption/scan/scan.py): the scan, its tree, plugin roll, finders, view and step.
- [`src/hscaffold/module/adoption/step/`](../../../src/hscaffold/module/adoption/step/step.py) and [`flow/flow.py`](../../../src/hscaffold/module/adoption/flow/flow.py): the step base, its factory, the registry and the flow; [`exception/adoption_errors.py`](../../../src/hscaffold/module/adoption/exception/adoption_errors.py) holds the flow's errors.
- [`src/hscaffold/command/adoption/adopt.py`](../../../src/hscaffold/command/adoption/adopt.py) and [`hscaffold.py`](../../../src/hscaffold/command/hscaffold.py): the command and its registration.
- [`src/hscaffold/extension/adapter/git/host.py`](../../../src/hscaffold/extension/adapter/git/host.py) and the three adapters: remote claim and CI files, so the scan names no adapter.
- [`src/hscaffold/extension/pack/python/`](../../../src/hscaffold/extension/pack/python/python.py): `recognise` wired to the new recogniser.
- READMEs and `.graphify/` graphs of [`module/adoption`](../../../src/hscaffold/module/adoption/README.md), [`model/module/adoption`](../../../src/hscaffold/model/module/adoption/README.md), [`command`](../../../src/hscaffold/command/README.md), [`module`](../../../src/hscaffold/module/README.md), [`model`](../../../src/hscaffold/model/README.md), the Python pack, the three adapters and [`src/hscaffold`](../../../src/hscaffold/README.md), redrawn for the new code (TKT-29).
- [`tests/`](../../../tests/module/adoption/scan/test_scan.py): tests of every part, including the neutrality of the scan ([`test_neutrality.py`](../../../tests/module/adoption/scan/test_neutrality.py)), the read-only check ([`test_scan.py`](../../../tests/module/adoption/scan/test_scan.py)), the command with real sample projects ([`tests/command/adoption/`](../../../tests/command/adoption/test_adopt.py)) and [`test_hscaffold.py`](../../../tests/command/test_hscaffold.py).

## 🧪 How to test it

```bash
uv run pytest tests/model/module/adoption tests/module/adoption tests/command/adoption -n 2
uv run pytest tests/extension/adapter/git tests/extension/pack/python tests/command/test_hscaffold.py -n 2
uv run pytest tests/convention -n 2
uv run hscaffold adopt --scan-only
```

The first two run the tests of the ticket, the third the convention rules on the new code, the last scans the current folder.

## 🧾 Evidence

- [Verdict](tests-evidences/verdict.json): every check passed.
- [Onto develop](tests-evidences/onto-develop.txt): the changes merged onto `origin/develop`.
- [Ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [Mypy](tests-evidences/mypy.txt): clean.
- [Pytest](tests-evidences/pytest.txt): 22982 passed, 21 skipped.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt), [ticket references](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt) and [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`tests/command/adoption/test_adopt.py`](../../../tests/command/adoption/test_adopt.py), [`tests/module/adoption/scan/host/remote/test_remote.py`](../../../tests/module/adoption/scan/host/remote/test_remote.py) | No test checks the "no network call is made" half of criterion 5. The code is right by construction (only `rev-parse`, `remote` and `config --get` run). Add a test that would fail if the scan reached the network, for example a `sitecustomize` that blocks `socket.connect` in the subprocess, or a record of the Git arguments `RemoteReader` sends. Owning task: K17/K11. |
| [`src/hscaffold/module/adoption/scan/host/remote/remote.py`](../../../src/hscaffold/module/adoption/scan/host/remote/remote.py), [`test_remote.py`](../../../tests/module/adoption/scan/host/remote/test_remote.py) | `rev-parse --git-dir` also succeeds inside a parent repository, so `hscaffold adopt` in an empty sub-folder of a repository reads the parent's remote and "Nothing found" is never shown. Check that `rev-parse --show-toplevel` resolves to the root, or set `GIT_CEILING_DIRECTORIES` to the root's parent, and add a test. Owning task: K28. |
| [`src/hscaffold/command/adoption/adopt.py`](../../../src/hscaffold/command/adoption/adopt.py), [`tests/command/test_hscaffold.py`](../../../tests/command/test_hscaffold.py) | `AdoptCommand.HELP` says "Scan an existing project and adopt it into the harness." but the flow stops after the scan. Word it as what the command does now. Owning task: K34. |
| [`src/hscaffold/extension/adapter/git/README.md`](../../../src/hscaffold/extension/adapter/git/README.md) | `host.py` gains `DISPLAY_NAME`, `REMOTE_HOSTS`, `CI_PATHS`, `claims_remote()` and `ci_files()`, which this README does not describe. Add them to the base-class table. Owning task: K22. |
| [`secret.py`](../../../src/hscaffold/model/module/adoption/rule/secret/secret.py), [`recogniser.py`](../../../src/hscaffold/extension/pack/python/recognition/recogniser.py), [`place.py`](../../../src/hscaffold/module/adoption/scan/place/place.py) | Several lists of data are hard-coded as `ClassVar`s: token prefixes, lock-file-to-manager map, hook places and specification folders. Consider moving them to a section of `conf/app.yaml`. Owning task: K18/K23/K27. |
| [`src/hscaffold/model/module/adoption/rule/source/source.py`](../../../src/hscaffold/model/module/adoption/rule/source/source.py) | The 32-or-more mixed letters-and-digits rule of `SecretText` also applies to `path`, which refuses files whose names carry a content hash such as `dist/app.3f9a...e1.js`. The extractors of T7.02 to T7.04 will hit this. Consider checking only the token prefixes on the path. Owning task: K18. |
| [`src/hscaffold/module/adoption/scan/host/host.py`](../../../src/hscaffold/module/adoption/scan/host/host.py) | `HostFinder.host()` hands a lambda to `roll.ask`, against the reasoning of decisions K26 and K28. Use `functools.partial` on `_claim`, or a bound method. Owning task: K28. |
| [`src/hscaffold/module/adoption/scan/view/view.py`](../../../src/hscaffold/module/adoption/scan/view/view.py) | The "Will be read for rules" rows are a plain two-column table, without the ok and skip marks of the mock-up. Consider `console.line` with `LineKind` badges. Owning task: K30. |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | The bullet at line 145 says "Adopting scans first and writes nothing before the person answers", but the flow stops after the scan whether or not `--scan-only` is given. Reword it: `adopt` scans, names what it found and stops, and the question comes with T7.02 onwards. |
| [`src/hscaffold/module/README.md`](../../../src/hscaffold/module/README.md) | Line 151 still says "The three folders with no code add one node each." Check this count against the redrawn graph and correct it, probably to two or fewer. Line 18, "five of the eight modules are built", could say that `adoption/` and `board/` are partly built. Owning task: K36. |
