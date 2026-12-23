# 🎫 T8.07: Replay of a reported bug

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `hscaffold qa replay <fingerprint>`, or `--item <ref>`, plays the stored script of a reported bug once and says whether this build still shows it.
- A reproduced bug prints the failed `then` line, its specification quotation, the evidence paths and the build, and exits 1. A passing replay exits 0.
- Every replay is recorded on the finding with its date and build, unless the script is quarantined.
- **A replay is refused unless `--local` is given**, because no runner image can play one script yet. With `--local` the script runs on this machine, after a warning line.
- The project tool is only read, and no agent is started.

## 🏗️ How it works

1. **The command:** Typer runs `replay`, which holds no logic. It builds `QaReplay`, runs it with `asyncio.run` and leaves with its exit code, in [`src/hscaffold/command/qa/replay.py:86-88`](../../../src/hscaffold/command/qa/replay.py#L86-L88). The group registers it in [`src/hscaffold/command/qa/qa.py:65`](../../../src/hscaffold/command/qa/qa.py#L65).
2. **The fingerprint:** exactly one of a fingerprint and an item must be given, in [`src/hscaffold/module/qa/replay/replay.py:114-138`](../../../src/hscaffold/module/qa/replay/replay.py#L114-L138). With an item, the project adapter is taken from `harness.yaml` and `ReplayItem` reads the fingerprint from the item.
3. **The item is read, never written:** only `read_item` is called, and a refused or degraded read stops the replay, in [`src/hscaffold/module/qa/replay/item/item.py:49-75`](../../../src/hscaffold/module/qa/replay/item/item.py#L49-L75). The fingerprint comes from the `qa-fp-` label, else from the first word of the title, in [`src/hscaffold/module/qa/replay/item/item.py:81-109`](../../../src/hscaffold/module/qa/replay/item/item.py#L81-L109).
4. **The run is built:** `QaReplay` reads the credential variable names to hide from the script and asks the factory for a `QaReplayRun`, in [`src/hscaffold/module/qa/replay/replay.py:156-172`](../../../src/hscaffold/module/qa/replay/replay.py#L156-L172).
5. **The warning:** with `--local` and no injected runner, the warning line is printed before the run starts, in [`src/hscaffold/module/qa/replay/replay.py:173-175`](../../../src/hscaffold/module/qa/replay/replay.py#L173-L175).
6. **The finding is checked:** `initialize` reads the report from the ledger, then its script and scenario, in [`src/hscaffold/module/qa/replay/run/run.py:211-214`](../../../src/hscaffold/module/qa/replay/run/run.py#L211-L214). The lookups are in [`src/hscaffold/module/qa/replay/finding/finding.py:57`](../../../src/hscaffold/module/qa/replay/finding/finding.py#L57), [`src/hscaffold/module/qa/replay/finding/finding.py:80`](../../../src/hscaffold/module/qa/replay/finding/finding.py#L80) and [`src/hscaffold/module/qa/replay/finding/finding.py:108`](../../../src/hscaffold/module/qa/replay/finding/finding.py#L108).
7. **The play is allowed or refused:** without an injected runner, a replay without `--local` raises `SEReplayArgumentInvalid` (exit 2), in [`src/hscaffold/module/qa/replay/run/run.py:152-173`](../../../src/hscaffold/module/qa/replay/run/run.py#L152-L173). Nothing has been written at this point.
8. **Restore or degrade:** with a test-environment contract the runner restores first, and a failed restore stops with `aborted-env`. Without one the replay is degraded, in [`src/hscaffold/module/qa/replay/run/run.py:175-195`](../../../src/hscaffold/module/qa/replay/run/run.py#L175-L195). The command line never has a contract.
9. **The script is played once:** `ProcessScriptRunner.play` builds one `ScriptPlayRun`, in [`src/hscaffold/module/qa/replay/script/runner/runner.py:72-92`](../../../src/hscaffold/module/qa/replay/script/runner/runner.py#L72-L92). The child starts without a shell, in `qa/runs/replay-<fingerprint>-<n>/`, in [`src/hscaffold/module/qa/replay/script/run/run.py:158-181`](../../../src/hscaffold/module/qa/replay/script/run/run.py#L158-L181). It gets the target, clock, fixtures and evidence folder as `HSCAFFOLD_QA_*` variables, without the hidden ones, in [`src/hscaffold/module/qa/replay/script/run/run.py:101-115`](../../../src/hscaffold/module/qa/replay/script/run/run.py#L101-L115).
10. **The attempt is read:** the last non-empty line of the standard output must be a JSON attempt of the same scenario, in [`src/hscaffold/module/qa/replay/script/run/run.py:131-156`](../../../src/hscaffold/module/qa/replay/script/run/run.py#L131-L156). A script that runs past 600 seconds is refused and killed with what it started, in [`src/hscaffold/module/qa/replay/script/run/run.py:192-232`](../../../src/hscaffold/module/qa/replay/script/run/run.py#L192-L232).
11. **The outcome:** a passed attempt is `not-reproduced` and a failed one is `reproduced`, in [`src/hscaffold/module/qa/replay/run/run.py:233-242`](../../../src/hscaffold/module/qa/replay/run/run.py#L233-L242).
12. **The lines and the record:** `ReplayText` writes the result lines, in [`src/hscaffold/module/qa/replay/text/text.py:58-89`](../../../src/hscaffold/module/qa/replay/text/text.py#L58-L89). The replay is then added to `BugReport.replays` and the ledger file is written, unless the script is quarantined, in [`src/hscaffold/module/qa/replay/run/run.py:243-248`](../../../src/hscaffold/module/qa/replay/run/run.py#L243-L248) and [`src/hscaffold/module/qa/replay/run/run.py:137-150`](../../../src/hscaffold/module/qa/replay/run/run.py#L137-L150).
13. **The exit code:** the lines are printed, and `QaReplay` gives 1 for a reproduced bug and 0 otherwise, in [`src/hscaffold/module/qa/replay/replay.py:176-180`](../../../src/hscaffold/module/qa/replay/replay.py#L176-L180). Every replay error carries its own exit code, in [`src/hscaffold/module/qa/replay/exception/replay_errors.py:11-21`](../../../src/hscaffold/module/qa/replay/exception/replay_errors.py#L11-L21).

```mermaid
sequenceDiagram
    participant C as QaReplayCommand
    participant Q as QaReplay
    participant I as ReplayItem
    participant R as QaReplayRun
    participant S as ScriptPlayRun
    participant L as BugLedger
    C->>Q: replay()
    opt --item
        Q->>I: fingerprint(reference)
    end
    Q->>R: execute()
    R->>L: read(fingerprint)
    R->>S: play once (only with --local)
    S-->>R: ScriptAttempt
    R->>L: write(report with the new replay)
    R-->>Q: result lines
    Q-->>C: exit code
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [788-794](../../../src/hscaffold/command/README.md#L788), [829](../../../src/hscaffold/command/README.md#L829), [879](../../../src/hscaffold/command/README.md#L879), [883-885](../../../src/hscaffold/command/README.md#L883), [938-939](../../../src/hscaffold/command/README.md#L938) | +14 | −2 |
| [`src/hscaffold/command/qa/README.md`](../../../src/hscaffold/command/qa/README.md) | Added | [1-153](../../../src/hscaffold/command/qa/README.md#L1) | +153 | −0 |
| [`src/hscaffold/command/qa/qa.py`](../../../src/hscaffold/command/qa/qa.py) | Modified | [14](../../../src/hscaffold/command/qa/qa.py#L14), [27-28](../../../src/hscaffold/command/qa/qa.py#L27), [65](../../../src/hscaffold/command/qa/qa.py#L65) | +4 | −1 |
| [`src/hscaffold/command/qa/replay.py`](../../../src/hscaffold/command/qa/replay.py) | Added | [1-88](../../../src/hscaffold/command/qa/replay.py#L1) | +88 | −0 |
| [`src/hscaffold/model/module/qa/README.md`](../../../src/hscaffold/model/module/qa/README.md) | Modified | [50](../../../src/hscaffold/model/module/qa/README.md#L50), [237-242](../../../src/hscaffold/model/module/qa/README.md#L237), [340](../../../src/hscaffold/model/module/qa/README.md#L340) | +8 | −1 |
| [`src/hscaffold/model/module/qa/bug/bug.py`](../../../src/hscaffold/model/module/qa/bug/bug.py) | Modified | [27](../../../src/hscaffold/model/module/qa/bug/bug.py#L27), [45-46](../../../src/hscaffold/model/module/qa/bug/bug.py#L45), [79](../../../src/hscaffold/model/module/qa/bug/bug.py#L79), [127-129](../../../src/hscaffold/model/module/qa/bug/bug.py#L127), [578-604](../../../src/hscaffold/model/module/qa/bug/bug.py#L578) | +34 | −0 |
| [`src/hscaffold/model/module/qa/bug/exception/__init__.py`](../../../src/hscaffold/model/module/qa/bug/exception/__init__.py) | Modified | [18](../../../src/hscaffold/model/module/qa/bug/exception/__init__.py#L18), [51](../../../src/hscaffold/model/module/qa/bug/exception/__init__.py#L51) | +2 | −0 |
| [`src/hscaffold/model/module/qa/bug/exception/bug_report_exceptions.py`](../../../src/hscaffold/model/module/qa/bug/exception/bug_report_exceptions.py) | Modified | [66-69](../../../src/hscaffold/model/module/qa/bug/exception/bug_report_exceptions.py#L66) | +4 | −0 |
| [`src/hscaffold/model/module/qa/bug/replay/__init__.py`](../../../src/hscaffold/model/module/qa/bug/replay/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/bug/replay/enums.py`](../../../src/hscaffold/model/module/qa/bug/replay/enums.py) | Added | [1-17](../../../src/hscaffold/model/module/qa/bug/replay/enums.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/qa/bug/replay/exception/__init__.py`](../../../src/hscaffold/model/module/qa/bug/replay/exception/__init__.py) | Added | [1-23](../../../src/hscaffold/model/module/qa/bug/replay/exception/__init__.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/qa/bug/replay/exception/bug_replay_exceptions.py`](../../../src/hscaffold/model/module/qa/bug/replay/exception/bug_replay_exceptions.py) | Added | [1-35](../../../src/hscaffold/model/module/qa/bug/replay/exception/bug_replay_exceptions.py#L1) | +35 | −0 |
| [`src/hscaffold/model/module/qa/bug/replay/replay.py`](../../../src/hscaffold/model/module/qa/bug/replay/replay.py) | Added | [1-199](../../../src/hscaffold/model/module/qa/bug/replay/replay.py#L1) | +199 | −0 |
| [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md) | Modified | [20](../../../src/hscaffold/module/qa/README.md#L20), [75](../../../src/hscaffold/module/qa/README.md#L75), [119](../../../src/hscaffold/module/qa/README.md#L119), [407](../../../src/hscaffold/module/qa/README.md#L407), [631-718](../../../src/hscaffold/module/qa/README.md#L631), [808-815](../../../src/hscaffold/module/qa/README.md#L808) | +100 | −4 |
| [`src/hscaffold/module/qa/contract/schema/bug-report.json`](../../../src/hscaffold/module/qa/contract/schema/bug-report.json) | Modified | [170-176](../../../src/hscaffold/module/qa/contract/schema/bug-report.json#L170), [216-263](../../../src/hscaffold/module/qa/contract/schema/bug-report.json#L216) | +55 | −0 |
| [`src/hscaffold/module/qa/replay/__init__.py`](../../../src/hscaffold/module/qa/replay/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/replay/exception/__init__.py`](../../../src/hscaffold/module/qa/replay/exception/__init__.py) | Added | [1-23](../../../src/hscaffold/module/qa/replay/exception/__init__.py#L1) | +23 | −0 |
| [`src/hscaffold/module/qa/replay/exception/replay_errors.py`](../../../src/hscaffold/module/qa/replay/exception/replay_errors.py) | Added | [1-88](../../../src/hscaffold/module/qa/replay/exception/replay_errors.py#L1) | +88 | −0 |
| [`src/hscaffold/module/qa/replay/finding/__init__.py`](../../../src/hscaffold/module/qa/replay/finding/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/replay/finding/finding.py`](../../../src/hscaffold/module/qa/replay/finding/finding.py) | Added | [1-138](../../../src/hscaffold/module/qa/replay/finding/finding.py#L1) | +138 | −0 |
| [`src/hscaffold/module/qa/replay/item/__init__.py`](../../../src/hscaffold/module/qa/replay/item/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/replay/item/item.py`](../../../src/hscaffold/module/qa/replay/item/item.py) | Added | [1-109](../../../src/hscaffold/module/qa/replay/item/item.py#L1) | +109 | −0 |
| [`src/hscaffold/module/qa/replay/replay.py`](../../../src/hscaffold/module/qa/replay/replay.py) | Added | [1-180](../../../src/hscaffold/module/qa/replay/replay.py#L1) | +180 | −0 |
| [`src/hscaffold/module/qa/replay/run/__init__.py`](../../../src/hscaffold/module/qa/replay/run/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/replay/run/factory/__init__.py`](../../../src/hscaffold/module/qa/replay/run/factory/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/replay/run/factory/factory.py`](../../../src/hscaffold/module/qa/replay/run/factory/factory.py) | Added | [1-111](../../../src/hscaffold/module/qa/replay/run/factory/factory.py#L1) | +111 | −0 |
| [`src/hscaffold/module/qa/replay/run/run.py`](../../../src/hscaffold/module/qa/replay/run/run.py) | Added | [1-252](../../../src/hscaffold/module/qa/replay/run/run.py#L1) | +252 | −0 |
| [`src/hscaffold/module/qa/replay/script/__init__.py`](../../../src/hscaffold/module/qa/replay/script/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/replay/script/run/__init__.py`](../../../src/hscaffold/module/qa/replay/script/run/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/replay/script/run/factory/__init__.py`](../../../src/hscaffold/module/qa/replay/script/run/factory/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/replay/script/run/factory/factory.py`](../../../src/hscaffold/module/qa/replay/script/run/factory/factory.py) | Added | [1-80](../../../src/hscaffold/module/qa/replay/script/run/factory/factory.py#L1) | +80 | −0 |
| [`src/hscaffold/module/qa/replay/script/run/run.py`](../../../src/hscaffold/module/qa/replay/script/run/run.py) | Added | [1-232](../../../src/hscaffold/module/qa/replay/script/run/run.py#L1) | +232 | −0 |
| [`src/hscaffold/module/qa/replay/script/runner/__init__.py`](../../../src/hscaffold/module/qa/replay/script/runner/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/replay/script/runner/runner.py`](../../../src/hscaffold/module/qa/replay/script/runner/runner.py) | Added | [1-92](../../../src/hscaffold/module/qa/replay/script/runner/runner.py#L1) | +92 | −0 |
| [`src/hscaffold/module/qa/replay/text/__init__.py`](../../../src/hscaffold/module/qa/replay/text/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/replay/text/text.py`](../../../src/hscaffold/module/qa/replay/text/text.py) | Added | [1-89](../../../src/hscaffold/module/qa/replay/text/text.py#L1) | +89 | −0 |
| [`tests/command/qa/test_qa.py`](../../../tests/command/qa/test_qa.py) | Modified | [44-49](../../../tests/command/qa/test_qa.py#L44) | +6 | −0 |
| [`tests/command/qa/test_replay.py`](../../../tests/command/qa/test_replay.py) | Added | [1-171](../../../tests/command/qa/test_replay.py#L1) | +171 | −0 |
| [`tests/e2e/qa/replay/exception/test_replay_errors.py`](../../../tests/e2e/qa/replay/exception/test_replay_errors.py) | Added | [1-70](../../../tests/e2e/qa/replay/exception/test_replay_errors.py#L1) | +70 | −0 |
| [`tests/e2e/qa/replay/finding/test_finding.py`](../../../tests/e2e/qa/replay/finding/test_finding.py) | Added | [1-158](../../../tests/e2e/qa/replay/finding/test_finding.py#L1) | +158 | −0 |
| [`tests/e2e/qa/replay/item/stand_in_tool.py`](../../../tests/e2e/qa/replay/item/stand_in_tool.py) | Added | [1-43](../../../tests/e2e/qa/replay/item/stand_in_tool.py#L1) | +43 | −0 |
| [`tests/e2e/qa/replay/item/test_item.py`](../../../tests/e2e/qa/replay/item/test_item.py) | Added | [1-117](../../../tests/e2e/qa/replay/item/test_item.py#L1) | +117 | −0 |
| [`tests/e2e/qa/replay/replay/helpers.py`](../../../tests/e2e/qa/replay/replay/helpers.py) | Added | [1-116](../../../tests/e2e/qa/replay/replay/helpers.py#L1) | +116 | −0 |
| [`tests/e2e/qa/replay/replay/stand_in_tool.py`](../../../tests/e2e/qa/replay/replay/stand_in_tool.py) | Added | [1-32](../../../tests/e2e/qa/replay/replay/stand_in_tool.py#L1) | +32 | −0 |
| [`tests/e2e/qa/replay/replay/test_fingerprint.py`](../../../tests/e2e/qa/replay/replay/test_fingerprint.py) | Added | [1-63](../../../tests/e2e/qa/replay/replay/test_fingerprint.py#L1) | +63 | −0 |
| [`tests/e2e/qa/replay/replay/test_item.py`](../../../tests/e2e/qa/replay/replay/test_item.py) | Added | [1-20](../../../tests/e2e/qa/replay/replay/test_item.py#L1) | +20 | −0 |
| [`tests/e2e/qa/replay/replay/test_usage.py`](../../../tests/e2e/qa/replay/replay/test_usage.py) | Added | [1-64](../../../tests/e2e/qa/replay/replay/test_usage.py#L1) | +64 | −0 |
| [`tests/e2e/qa/replay/report/test_report.py`](../../../tests/e2e/qa/replay/report/test_report.py) | Added | [1-19](../../../tests/e2e/qa/replay/report/test_report.py#L1) | +19 | −0 |
| [`tests/e2e/qa/replay/run/factory/test_factory.py`](../../../tests/e2e/qa/replay/run/factory/test_factory.py) | Added | [1-63](../../../tests/e2e/qa/replay/run/factory/test_factory.py#L1) | +63 | −0 |
| [`tests/e2e/qa/replay/run/run/conftest.py`](../../../tests/e2e/qa/replay/run/run/conftest.py) | Added | [1-12](../../../tests/e2e/qa/replay/run/run/conftest.py#L1) | +12 | −0 |
| [`tests/e2e/qa/replay/run/run/helpers.py`](../../../tests/e2e/qa/replay/run/run/helpers.py) | Added | [1-105](../../../tests/e2e/qa/replay/run/run/helpers.py#L1) | +105 | −0 |
| [`tests/e2e/qa/replay/run/run/stand_in_runner.py`](../../../tests/e2e/qa/replay/run/run/stand_in_runner.py) | Added | [1-28](../../../tests/e2e/qa/replay/run/run/stand_in_runner.py#L1) | +28 | −0 |
| [`tests/e2e/qa/replay/run/run/test_label.py`](../../../tests/e2e/qa/replay/run/run/test_label.py) | Added | [1-111](../../../tests/e2e/qa/replay/run/run/test_label.py#L1) | +111 | −0 |
| [`tests/e2e/qa/replay/run/run/test_outcome.py`](../../../tests/e2e/qa/replay/run/run/test_outcome.py) | Added | [1-100](../../../tests/e2e/qa/replay/run/run/test_outcome.py#L1) | +100 | −0 |
| [`tests/e2e/qa/replay/run/run/test_refusal.py`](../../../tests/e2e/qa/replay/run/run/test_refusal.py) | Added | [1-74](../../../tests/e2e/qa/replay/run/run/test_refusal.py#L1) | +74 | −0 |
| [`tests/e2e/qa/replay/script/run/factory/test_factory.py`](../../../tests/e2e/qa/replay/script/run/factory/test_factory.py) | Added | [1-64](../../../tests/e2e/qa/replay/script/run/factory/test_factory.py#L1) | +64 | −0 |
| [`tests/e2e/qa/replay/script/run/helpers.py`](../../../tests/e2e/qa/replay/script/run/helpers.py) | Added | [1-114](../../../tests/e2e/qa/replay/script/run/helpers.py#L1) | +114 | −0 |
| [`tests/e2e/qa/replay/script/run/test_run.py`](../../../tests/e2e/qa/replay/script/run/test_run.py) | Added | [1-174](../../../tests/e2e/qa/replay/script/run/test_run.py#L1) | +174 | −0 |
| [`tests/e2e/qa/replay/script/runner/test_runner.py`](../../../tests/e2e/qa/replay/script/runner/test_runner.py) | Added | [1-80](../../../tests/e2e/qa/replay/script/runner/test_runner.py#L1) | +80 | −0 |
| [`tests/e2e/qa/replay/text/test_text.py`](../../../tests/e2e/qa/replay/text/test_text.py) | Added | [1-146](../../../tests/e2e/qa/replay/text/test_text.py#L1) | +146 | −0 |
| [`tests/model/module/qa/bug/replay/test_enums.py`](../../../tests/model/module/qa/bug/replay/test_enums.py) | Added | [1-32](../../../tests/model/module/qa/bug/replay/test_enums.py#L1) | +32 | −0 |
| [`tests/model/module/qa/bug/replay/test_replay.py`](../../../tests/model/module/qa/bug/replay/test_replay.py) | Added | [1-190](../../../tests/model/module/qa/bug/replay/test_replay.py#L1) | +190 | −0 |
| [`tests/model/module/qa/bug/test_replays.py`](../../../tests/model/module/qa/bug/test_replays.py) | Added | [1-121](../../../tests/model/module/qa/bug/test_replays.py#L1) | +121 | −0 |
| **63 files** | | | **+4423** | **−8** |
<!-- /changes -->

- [`src/hscaffold/command/qa/replay.py`](../../../src/hscaffold/command/qa/replay.py), lines [`16-88`](../../../src/hscaffold/command/qa/replay.py#L16-L88): the new command class with the fingerprint argument and the `--item`, `--target`, `--build` and `--local` options. `--local` defaults to false, so the safe path is the default.
- [`src/hscaffold/command/qa/qa.py`](../../../src/hscaffold/command/qa/qa.py), line [`65`](../../../src/hscaffold/command/qa/qa.py#L65): registers the new command in the `qa` group.
- [`src/hscaffold/module/qa/replay/replay.py`](../../../src/hscaffold/module/qa/replay/replay.py), lines [`24-180`](../../../src/hscaffold/module/qa/replay/replay.py#L24-L180): `QaReplay`, the module entry. It resolves the fingerprint, builds the run, prints the lines and gives the exit code.
- [`src/hscaffold/module/qa/replay/run/run.py`](../../../src/hscaffold/module/qa/replay/run/run.py), lines [`26-252`](../../../src/hscaffold/module/qa/replay/run/run.py#L26-L252), and [`src/hscaffold/module/qa/replay/run/factory/factory.py`](../../../src/hscaffold/module/qa/replay/run/factory/factory.py): the `AsyncRunnable` that checks, restores, plays, describes and records one replay, and the factory that builds it.
- [`src/hscaffold/module/qa/replay/finding/finding.py`](../../../src/hscaffold/module/qa/replay/finding/finding.py) and [`src/hscaffold/module/qa/replay/item/item.py`](../../../src/hscaffold/module/qa/replay/item/item.py): the finding with its script and scenario from the project, and the fingerprint from a filed item.
- [`src/hscaffold/module/qa/replay/script/run/run.py`](../../../src/hscaffold/module/qa/replay/script/run/run.py), [`src/hscaffold/module/qa/replay/script/run/factory/factory.py`](../../../src/hscaffold/module/qa/replay/script/run/factory/factory.py) and [`src/hscaffold/module/qa/replay/script/runner/runner.py`](../../../src/hscaffold/module/qa/replay/script/runner/runner.py): one play of a script in a child process, and the `ScriptRunner` of T8.05 implemented on top of it.
- [`src/hscaffold/module/qa/replay/text/text.py`](../../../src/hscaffold/module/qa/replay/text/text.py), lines [`36-89`](../../../src/hscaffold/module/qa/replay/text/text.py#L36-L89): the result lines. They hold no date, absolute path or colour code, so they are the same on the three systems.
- [`src/hscaffold/module/qa/replay/exception/replay_errors.py`](../../../src/hscaffold/module/qa/replay/exception/replay_errors.py): the replay errors and their exit codes.
- [`src/hscaffold/model/module/qa/bug/replay/replay.py`](../../../src/hscaffold/model/module/qa/bug/replay/replay.py), lines [`24-199`](../../../src/hscaffold/model/module/qa/bug/replay/replay.py#L24-L199), with [`src/hscaffold/model/module/qa/bug/replay/enums.py`](../../../src/hscaffold/model/module/qa/bug/replay/enums.py) and [`src/hscaffold/model/module/qa/bug/replay/exception/bug_replay_exceptions.py`](../../../src/hscaffold/model/module/qa/bug/replay/exception/bug_replay_exceptions.py): the dated `BugReplay` entry, its outcome enum and its exceptions. `failed_then` is given for a reproduced replay only.
- [`src/hscaffold/model/module/qa/bug/bug.py`](../../../src/hscaffold/model/module/qa/bug/bug.py), lines [`127-129`](../../../src/hscaffold/model/module/qa/bug/bug.py#L127-L129) and [`578-603`](../../../src/hscaffold/model/module/qa/bug/bug.py#L578-L603), with [`src/hscaffold/model/module/qa/bug/exception/bug_report_exceptions.py`](../../../src/hscaffold/model/module/qa/bug/exception/bug_report_exceptions.py): the new `replays` list, empty by default, and its validator.
- [`src/hscaffold/module/qa/contract/schema/bug-report.json`](../../../src/hscaffold/module/qa/contract/schema/bug-report.json), lines [`171-177`](../../../src/hscaffold/module/qa/contract/schema/bug-report.json#L171-L177) and [`217-263`](../../../src/hscaffold/module/qa/contract/schema/bug-report.json#L217-L263): the optional `replays` property and the `replay` definition of the ledger contract.
- The package `__init__.py` files under the new folders, and [`src/hscaffold/model/module/qa/bug/exception/__init__.py`](../../../src/hscaffold/model/module/qa/bug/exception/__init__.py): re-exports.
- [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md), [`src/hscaffold/command/qa/README.md`](../../../src/hscaffold/command/qa/README.md) (new), [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) and [`src/hscaffold/model/module/qa/README.md`](../../../src/hscaffold/model/module/qa/README.md): document the replay, and say that it does not run isolated yet.
- [`tests/command/qa/test_replay.py`](../../../tests/command/qa/test_replay.py) and [`tests/command/qa/test_qa.py`](../../../tests/command/qa/test_qa.py): the command from the outside, and its place in the group help.
- The tests under `tests/e2e/qa/replay/` mirror the module, with stand-in tools and runners as real classes. [`tests/e2e/qa/replay/script/run/helpers.py`](../../../tests/e2e/qa/replay/script/run/helpers.py), lines [`102-114`](../../../tests/e2e/qa/replay/script/run/helpers.py#L102-L114), gives three typed readers of what a sample script saw.
- [`tests/model/module/qa/bug/test_replays.py`](../../../tests/model/module/qa/bug/test_replays.py), [`tests/model/module/qa/bug/replay/test_replay.py`](../../../tests/model/module/qa/bug/replay/test_replay.py) and [`tests/model/module/qa/bug/replay/test_enums.py`](../../../tests/model/module/qa/bug/replay/test_enums.py): the model, its enum and `BugReport.replays`.

The report of a bug already names `hscaffold qa replay <fingerprint>` (built by T8.06), so no code changed for that criterion; [`tests/e2e/qa/replay/report/test_report.py`](../../../tests/e2e/qa/replay/report/test_report.py) checks it.

## 🧪 How to test it

The module, on sample bugs:

```bash
uv run pytest tests/e2e/qa/replay -n 2
```

The command and its exit codes:

```bash
uv run pytest tests/command/qa -n 2
```

The dated replay entry and the finding that holds it:

```bash
uv run pytest tests/model/module/qa/bug -n 2
```

## 🧾 Evidence

- [Verdict of the checks](tests-evidences/verdict.json): `passed` is true.
- [pytest](tests-evidences/pytest.txt): 34128 passed, 58 skipped, 1 warning.
- [mypy](tests-evidences/mypy.txt): no issues in 5245 source files.
- [ruff check](tests-evidences/ruff-check.txt): all checks passed.
- [ruff format](tests-evidences/ruff-format.txt): 58 files already formatted.
- [Merge onto develop](tests-evidences/onto-develop.txt): the code checks ran on the ticket's changes merged onto `origin/develop`.
- [Ticket references](tests-evidences/ticket-refs.txt): nothing to report.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt): no folder goes over the limit.

## 🧐 Assumptions accepted

- The fallback of BR-F8-04: no runner image can play one stored script yet (the runner mounts no script and has no per-script timeout). So a replay is refused with exit 2 unless `--local` is given. With `--local` it plays on the host, without the `credential-variables`, after a warning line. This is the conservative option of the round-1 finding, and the `--local` exception (Proposed) in UC-F8-06 / BR-F8-04. It still has to be recorded in PROGRESS.md (follow-up).

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/qa/replay/replay.py`](../../../src/hscaffold/module/qa/replay/replay.py) [`src/hscaffold/command/qa/replay.py`](../../../src/hscaffold/command/qa/replay.py) [`tests/command/qa/test_replay.py`](../../../tests/command/qa/test_replay.py) | The command always passes an empty `flaky_history`, so a replay from the command line is never quarantined, and a quarantined script's replay is recorded on the finding. AC 7 is only proven through the module API with an injected history. Once T8.05 stores the flaky history of a script, read it here and add a command-level test. Until then, say in the READMEs that the command does not detect quarantine (K15/K16). |
| [`src/hscaffold/module/qa/replay/replay.py`](../../../src/hscaffold/module/qa/replay/replay.py) [`src/hscaffold/command/qa/replay.py`](../../../src/hscaffold/command/qa/replay.py) | Without `--build`, the entry records the build `unknown` and prints 'Not reproduced on this build: unknown.'. Consider refusing a replay without a build, or reading it from the target once a contract gives it, so that a passing replay never counts towards closing an item against an unknown build (K15/K16). |
| [`src/hscaffold/module/qa/replay/finding/finding.py`](../../../src/hscaffold/module/qa/replay/finding/finding.py) [`tests/e2e/qa/replay/finding/test_finding.py`](../../../tests/e2e/qa/replay/finding/test_finding.py) | `self.project / report.script` accepts a relative path with `..`, because `BugReport.validate_script` only asks for a relative path with forward slashes. Check that the resolved script stays inside the project before playing it (K11). |
| [`src/hscaffold/module/qa/replay/item/item.py`](../../../src/hscaffold/module/qa/replay/item/item.py) | `rest = label[len(self.label_prefix):]` is computed before `label.startswith(...)` is checked. Slice only after the prefix matches (K10). |
| [`tests/command/qa/test_replay.py`](../../../tests/command/qa/test_replay.py) | The 'three systems' criterion is checked by a proxy: two projects in different folders print the same lines, with no backslash. CI runs on Linux only. When the engine's CI gains a Windows and a macOS job, run these tests there. |
| [`docs/tickets/T8.07/PROGRESS.md`](PROGRESS.md) [`docs/tickets/T8.07/PLAN.md`](PLAN.md) | The fix takes the fallback: a replay is refused without `--local`, and with `--local` it plays on the host with a warning. PROGRESS.md does not record this as an assumption. PLAN.md line 51 still says `--local` is left out. Add the assumption to PROGRESS.md: no image can play one script yet, so a replay runs only under the BR-F8-04 `--local` exception, and isolated replay is left to a later ticket. Have the explainer give the choice and its alternative (T8.04's RunnerContainer) in IMPLEMENTATION.md. |
| [`src/hscaffold/module/qa/replay/exception/replay_errors.py`](../../../src/hscaffold/module/qa/replay/exception/replay_errors.py) | `SEReplayArgumentInvalid` is now also raised for a missing `--local`, but its docstring still says only 'neither or both of a fingerprint and an item'. Widen the docstring, or add a dedicated `SEReplayIsolationRefused` with `EXIT_CODE = ExitCode.USAGE`. |
| [`src/hscaffold/module/qa/replay/replay.py`](../../../src/hscaffold/module/qa/replay/replay.py) [`tests/e2e/qa/replay/replay/test_usage.py`](../../../tests/e2e/qa/replay/replay/test_usage.py) | `QaReplay.replay` prints the `--local` warning before `run.execute()`. So an unknown fingerprint or a missing script still prints 'Warning: the script runs on this machine' even though no script runs. Print the warning once `initialize` has accepted the finding: in `QaReplayRun._host_runner`, or from the run's lines. Add a test that an unknown fingerprint with `--local` prints no warning. |
