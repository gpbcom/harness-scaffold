# 🎫 T7.07: Installation on the adopted project, with backups

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `hscaffold adopt` now installs the harness on an existing project after the review: the configuration, the rules the person kept and the managed files.
- It shows every new and replaced file first, asks once, and copies each file it replaces to a backup checked by hash.
- A write that fails is undone. A finished run ends with the doctor and an adoption report, for people and for tools.
- `--yes` confirms without a question (refused for an agent) and `--dry-run` shows the preview and writes nothing.
- A second run on an adopted project changes nothing and says so.

## 🏗️ How it works

1. **Options:** the command takes `--yes` and `--dry-run` and hands them to the flow, in [`src/hscaffold/command/adoption/adopt.py:88-90`](../../../src/hscaffold/command/adoption/adopt.py#L88-L90). The flow keeps them in a frozen `AdoptOptions`, in [`src/hscaffold/module/adoption/flow/flow.py:97`](../../../src/hscaffold/module/adoption/flow/flow.py#L97), and the factory sets them on each step it builds, in [`src/hscaffold/module/adoption/step/factory/factory.py:66-68`](../../../src/hscaffold/module/adoption/step/factory/factory.py#L66-L68).
2. **Already adopted:** on a managed project with no `--from`, the flow prints "Nothing to change. The project is already adopted." and its managed line, and runs no step, in [`src/hscaffold/module/adoption/flow/flow.py:209-213`](../../../src/hscaffold/module/adoption/flow/flow.py#L209-L213).
3. **The step:** `InstallStep` runs at the `INSTALL` stage, between the review and the screen steps ([`src/hscaffold/model/module/adoption/step/enums.py:38-40`](../../../src/hscaffold/model/module/adoption/step/enums.py#L38-L40)). The step registry finds it by its module path. It calls the installation and keeps its exit code, in [`src/hscaffold/module/adoption/install/step/step.py:54-58`](../../../src/hscaffold/module/adoption/install/step/step.py#L54-L58).
4. **Agent refusal:** `--yes` given while `HSCAFFOLD_AGENT` is set raises before anything is read or written, in [`src/hscaffold/module/adoption/install/install.py:149-161`](../../../src/hscaffold/module/adoption/install/install.py#L149-L161).
5. **Configuration:** `harness.yaml` is built from the scan alone: the languages that have a pack, the Git host (a plain remote when no registered one is found), the AI tools at project scope and no project management tool, in [`src/hscaffold/module/adoption/install/config/config.py:104-134`](../../../src/hscaffold/module/adoption/install/config/config.py#L104-L134).
6. **Rendering, writing nothing in the project:** the rule index, one page per confirmed or edited rule and the enforcement registry are rendered as texts, in [`src/hscaffold/module/adoption/install/rule/rule.py:180-208`](../../../src/hscaffold/module/adoption/install/rule/rule.py#L180-L208). `ScopeRender` then renders the managed files on a draft stage that holds those texts, and the stage is discarded, in [`src/hscaffold/module/adoption/install/install.py:344-359`](../../../src/hscaffold/module/adoption/install/install.py#L344-L359).
7. **Preview:** every file, `harness.yaml` included, is compared with the disk byte for byte and marked added, changed (with its backup path) or unchanged, in [`src/hscaffold/module/adoption/install/install.py:163-192`](../../../src/hscaffold/module/adoption/install/install.py#L163-L192). When nothing differs the run stops with "Nothing to change", and `--dry-run` stops after the preview, in [`src/hscaffold/module/adoption/install/install.py:408-415`](../../../src/hscaffold/module/adoption/install/install.py#L408-L415).
8. **Confirmation:** `WriteApproval` asks, or settles the case with no terminal. A run that is not confirmed writes nothing and makes no backup, in [`src/hscaffold/module/adoption/install/install.py:416-420`](../../../src/hscaffold/module/adoption/install/install.py#L416-L420).
9. **Backups:** each changed file is copied to `.hscaffold/adoption/backups/<run id>/`, and the SHA-256 of the copy must equal the original's, or the run fails before any file is replaced, in [`src/hscaffold/module/adoption/install/backup/backup.py:76-108`](../../../src/hscaffold/module/adoption/install/backup/backup.py#L76-L108).
10. **Write and undo:** the managed files and their manifest go through `Generation`, then `harness.yaml` is written. On a failure the replaced files are restored from their backups, the files and folders the write created are removed, the earlier manifest is put back and the error lists what was restored, removed and not restored, in [`src/hscaffold/module/adoption/install/write/write.py:166-195`](../../../src/hscaffold/module/adoption/install/write/write.py#L166-L195).
11. **Doctor:** it runs on the project scope with no Git host checks. A failing doctor keeps the installation, ends it as `partial` and returns the failure code, in [`src/hscaffold/module/adoption/install/install.py:429-433`](../../../src/hscaffold/module/adoption/install/install.py#L429-L433).
12. **Report:** an installed, partial or failed run builds an `AdoptionReport`, in [`src/hscaffold/module/adoption/install/install.py:272-293`](../../../src/hscaffold/module/adoption/install/install.py#L272-L293). `report.md` and `report.json` are written only when no text holds a secret, in [`src/hscaffold/module/adoption/install/report/report.py:198-236`](../../../src/hscaffold/module/adoption/install/report/report.py#L198-L236).
13. **Screen:** the terminal shows the state of the outcome, with the next steps, in [`src/hscaffold/module/adoption/install/view/view.py:321-340`](../../../src/hscaffold/module/adoption/install/view/view.py#L321-L340). For a failed run, the "All N replaced files were restored" line counts the backups of the report, in [`src/hscaffold/module/adoption/install/view/view.py:335-338`](../../../src/hscaffold/module/adoption/install/view/view.py#L335-L338). The files that could not be restored are named in the failure message.

```mermaid
flowchart TD
    A[AdoptFlow] -->|managed project| U[Nothing to change]
    A --> S[InstallStep]
    S --> C[Build harness.yaml and render files]
    C --> P[Preview]
    P -->|unchanged, dry run or not confirmed| E[Nothing written]
    P -->|confirmed| B[Backups checked by hash]
    B --> W[Write, undone on failure]
    W --> D[Doctor]
    D --> R[Adoption report and screen]
    B -->|failure| R
    W -->|failure| R
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [190-201](../../../src/hscaffold/command/README.md#L190), [921](../../../src/hscaffold/command/README.md#L921), [979](../../../src/hscaffold/command/README.md#L979) | +14 | −1 |
| [`src/hscaffold/command/adoption/adopt.py`](../../../src/hscaffold/command/adoption/adopt.py) | Modified | [25-26](../../../src/hscaffold/command/adoption/adopt.py#L25), [30-34](../../../src/hscaffold/command/adoption/adopt.py#L30), [43-44](../../../src/hscaffold/command/adoption/adopt.py#L43), [74-75](../../../src/hscaffold/command/adoption/adopt.py#L74), [83-84](../../../src/hscaffold/command/adoption/adopt.py#L83), [86-90](../../../src/hscaffold/command/adoption/adopt.py#L86) | +18 | −4 |
| [`src/hscaffold/model/module/adoption/README.md`](../../../src/hscaffold/model/module/adoption/README.md) | Modified | [32-35](../../../src/hscaffold/model/module/adoption/README.md#L32), [480-523](../../../src/hscaffold/model/module/adoption/README.md#L480), [580-581](../../../src/hscaffold/model/module/adoption/README.md#L580), [615-621](../../../src/hscaffold/model/module/adoption/README.md#L615), [626-627](../../../src/hscaffold/model/module/adoption/README.md#L626) | +59 | −2 |
| [`src/hscaffold/model/module/adoption/install/__init__.py`](../../../src/hscaffold/model/module/adoption/install/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/adoption/install/rendering/__init__.py`](../../../src/hscaffold/model/module/adoption/install/rendering/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/adoption/install/rendering/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/install/rendering/exception/__init__.py) | Added | [1-11](../../../src/hscaffold/model/module/adoption/install/rendering/exception/__init__.py#L1) | +11 | −0 |
| [`src/hscaffold/model/module/adoption/install/rendering/exception/rendered_rule_files_exceptions.py`](../../../src/hscaffold/model/module/adoption/install/rendering/exception/rendered_rule_files_exceptions.py) | Added | [1-11](../../../src/hscaffold/model/module/adoption/install/rendering/exception/rendered_rule_files_exceptions.py#L1) | +11 | −0 |
| [`src/hscaffold/model/module/adoption/install/rendering/rendering.py`](../../../src/hscaffold/model/module/adoption/install/rendering/rendering.py) | Added | [1-63](../../../src/hscaffold/model/module/adoption/install/rendering/rendering.py#L1) | +63 | −0 |
| [`src/hscaffold/model/module/adoption/report/__init__.py`](../../../src/hscaffold/model/module/adoption/report/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/adoption/report/backup/__init__.py`](../../../src/hscaffold/model/module/adoption/report/backup/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/adoption/report/backup/backup.py`](../../../src/hscaffold/model/module/adoption/report/backup/backup.py) | Added | [1-106](../../../src/hscaffold/model/module/adoption/report/backup/backup.py#L1) | +106 | −0 |
| [`src/hscaffold/model/module/adoption/report/backup/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/report/backup/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/module/adoption/report/backup/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/adoption/report/backup/exception/report_backup_exceptions.py`](../../../src/hscaffold/model/module/adoption/report/backup/exception/report_backup_exceptions.py) | Added | [1-19](../../../src/hscaffold/model/module/adoption/report/backup/exception/report_backup_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/adoption/report/count/__init__.py`](../../../src/hscaffold/model/module/adoption/report/count/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/adoption/report/count/count.py`](../../../src/hscaffold/model/module/adoption/report/count/count.py) | Added | [1-120](../../../src/hscaffold/model/module/adoption/report/count/count.py#L1) | +120 | −0 |
| [`src/hscaffold/model/module/adoption/report/count/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/report/count/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/model/module/adoption/report/count/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/model/module/adoption/report/count/exception/report_count_exceptions.py`](../../../src/hscaffold/model/module/adoption/report/count/exception/report_count_exceptions.py) | Added | [1-15](../../../src/hscaffold/model/module/adoption/report/count/exception/report_count_exceptions.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/adoption/report/doctor/__init__.py`](../../../src/hscaffold/model/module/adoption/report/doctor/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/adoption/report/doctor/doctor.py`](../../../src/hscaffold/model/module/adoption/report/doctor/doctor.py) | Added | [1-146](../../../src/hscaffold/model/module/adoption/report/doctor/doctor.py#L1) | +146 | −0 |
| [`src/hscaffold/model/module/adoption/report/doctor/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/report/doctor/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/module/adoption/report/doctor/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/adoption/report/doctor/exception/report_doctor_exceptions.py`](../../../src/hscaffold/model/module/adoption/report/doctor/exception/report_doctor_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/module/adoption/report/doctor/exception/report_doctor_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/adoption/report/enums.py`](../../../src/hscaffold/model/module/adoption/report/enums.py) | Added | [1-21](../../../src/hscaffold/model/module/adoption/report/enums.py#L1) | +21 | −0 |
| [`src/hscaffold/model/module/adoption/report/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/report/exception/__init__.py) | Added | [1-41](../../../src/hscaffold/model/module/adoption/report/exception/__init__.py#L1) | +41 | −0 |
| [`src/hscaffold/model/module/adoption/report/exception/adoption_report_exceptions.py`](../../../src/hscaffold/model/module/adoption/report/exception/adoption_report_exceptions.py) | Added | [1-71](../../../src/hscaffold/model/module/adoption/report/exception/adoption_report_exceptions.py#L1) | +71 | −0 |
| [`src/hscaffold/model/module/adoption/report/report.py`](../../../src/hscaffold/model/module/adoption/report/report.py) | Added | [1-448](../../../src/hscaffold/model/module/adoption/report/report.py#L1) | +448 | −0 |
| [`src/hscaffold/model/module/adoption/report/scan/__init__.py`](../../../src/hscaffold/model/module/adoption/report/scan/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/adoption/report/scan/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/report/scan/exception/__init__.py) | Added | [1-23](../../../src/hscaffold/model/module/adoption/report/scan/exception/__init__.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/adoption/report/scan/exception/report_scan_exceptions.py`](../../../src/hscaffold/model/module/adoption/report/scan/exception/report_scan_exceptions.py) | Added | [1-35](../../../src/hscaffold/model/module/adoption/report/scan/exception/report_scan_exceptions.py#L1) | +35 | −0 |
| [`src/hscaffold/model/module/adoption/report/scan/scan.py`](../../../src/hscaffold/model/module/adoption/report/scan/scan.py) | Added | [1-203](../../../src/hscaffold/model/module/adoption/report/scan/scan.py#L1) | +203 | −0 |
| [`src/hscaffold/model/module/adoption/step/option/__init__.py`](../../../src/hscaffold/model/module/adoption/step/option/__init__.py) | Added | [1](../../../src/hscaffold/model/module/adoption/step/option/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/adoption/step/option/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/step/option/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/model/module/adoption/step/option/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/model/module/adoption/step/option/exception/adopt_options_exceptions.py`](../../../src/hscaffold/model/module/adoption/step/option/exception/adopt_options_exceptions.py) | Added | [1-15](../../../src/hscaffold/model/module/adoption/step/option/exception/adopt_options_exceptions.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/adoption/step/option/option.py`](../../../src/hscaffold/model/module/adoption/step/option/option.py) | Added | [1-66](../../../src/hscaffold/model/module/adoption/step/option/option.py#L1) | +66 | −0 |
| [`src/hscaffold/module/adoption/README.md`](../../../src/hscaffold/module/adoption/README.md) | Modified | [7](../../../src/hscaffold/module/adoption/README.md#L7), [22-23](../../../src/hscaffold/module/adoption/README.md#L22), [27-28](../../../src/hscaffold/module/adoption/README.md#L27), [30-31](../../../src/hscaffold/module/adoption/README.md#L30), [76](../../../src/hscaffold/module/adoption/README.md#L76), [114-116](../../../src/hscaffold/module/adoption/README.md#L114), [126](../../../src/hscaffold/module/adoption/README.md#L126), [143-144](../../../src/hscaffold/module/adoption/README.md#L143), [162-163](../../../src/hscaffold/module/adoption/README.md#L162), [673-730](../../../src/hscaffold/module/adoption/README.md#L673), [735-736](../../../src/hscaffold/module/adoption/README.md#L735), [803-812](../../../src/hscaffold/module/adoption/README.md#L803), [919-922](../../../src/hscaffold/module/adoption/README.md#L919) | +90 | −15 |
| [`src/hscaffold/module/adoption/flow/flow.py`](../../../src/hscaffold/module/adoption/flow/flow.py) | Modified | [22](../../../src/hscaffold/module/adoption/flow/flow.py#L22), [35](../../../src/hscaffold/module/adoption/flow/flow.py#L35), [45](../../../src/hscaffold/module/adoption/flow/flow.py#L45), [59](../../../src/hscaffold/module/adoption/flow/flow.py#L59), [74-75](../../../src/hscaffold/module/adoption/flow/flow.py#L74), [87-88](../../../src/hscaffold/module/adoption/flow/flow.py#L87), [97](../../../src/hscaffold/module/adoption/flow/flow.py#L97), [148](../../../src/hscaffold/module/adoption/flow/flow.py#L148), [211](../../../src/hscaffold/module/adoption/flow/flow.py#L211) | +11 | −1 |
| [`src/hscaffold/module/adoption/install/__init__.py`](../../../src/hscaffold/module/adoption/install/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/install/backup/__init__.py`](../../../src/hscaffold/module/adoption/install/backup/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/install/backup/backup.py`](../../../src/hscaffold/module/adoption/install/backup/backup.py) | Added | [1-176](../../../src/hscaffold/module/adoption/install/backup/backup.py#L1) | +176 | −0 |
| [`src/hscaffold/module/adoption/install/config/__init__.py`](../../../src/hscaffold/module/adoption/install/config/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/install/config/config.py`](../../../src/hscaffold/module/adoption/install/config/config.py) | Added | [1-145](../../../src/hscaffold/module/adoption/install/config/config.py#L1) | +145 | −0 |
| [`src/hscaffold/module/adoption/install/exception/__init__.py`](../../../src/hscaffold/module/adoption/install/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/module/adoption/install/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/module/adoption/install/exception/install_errors.py`](../../../src/hscaffold/module/adoption/install/exception/install_errors.py) | Added | [1-58](../../../src/hscaffold/module/adoption/install/exception/install_errors.py#L1) | +58 | −0 |
| [`src/hscaffold/module/adoption/install/install.py`](../../../src/hscaffold/module/adoption/install/install.py) | Added | [1-433](../../../src/hscaffold/module/adoption/install/install.py#L1) | +433 | −0 |
| [`src/hscaffold/module/adoption/install/report/__init__.py`](../../../src/hscaffold/module/adoption/install/report/__init__.py) | Added | [1](../../../src/hscaffold/module/adoption/install/report/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/adoption/install/report/report.py`](../../../src/hscaffold/module/adoption/install/report/report.py) | Added | [1-260](../../../src/hscaffold/module/adoption/install/report/report.py#L1) | +260 | −0 |
| [`src/hscaffold/module/adoption/install/rule/__init__.py`](../../../src/hscaffold/module/adoption/install/rule/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/install/rule/rule.py`](../../../src/hscaffold/module/adoption/install/rule/rule.py) | Added | [1-208](../../../src/hscaffold/module/adoption/install/rule/rule.py#L1) | +208 | −0 |
| [`src/hscaffold/module/adoption/install/step/__init__.py`](../../../src/hscaffold/module/adoption/install/step/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/install/step/step.py`](../../../src/hscaffold/module/adoption/install/step/step.py) | Added | [1-58](../../../src/hscaffold/module/adoption/install/step/step.py#L1) | +58 | −0 |
| [`src/hscaffold/module/adoption/install/view/__init__.py`](../../../src/hscaffold/module/adoption/install/view/__init__.py) | Added | [1](../../../src/hscaffold/module/adoption/install/view/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/adoption/install/view/view.py`](../../../src/hscaffold/module/adoption/install/view/view.py) | Added | [1-345](../../../src/hscaffold/module/adoption/install/view/view.py#L1) | +345 | −0 |
| [`src/hscaffold/module/adoption/install/write/__init__.py`](../../../src/hscaffold/module/adoption/install/write/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/install/write/write.py`](../../../src/hscaffold/module/adoption/install/write/write.py) | Added | [1-195](../../../src/hscaffold/module/adoption/install/write/write.py#L1) | +195 | −0 |
| [`src/hscaffold/module/adoption/step/factory/factory.py`](../../../src/hscaffold/module/adoption/step/factory/factory.py) | Modified | [12](../../../src/hscaffold/module/adoption/step/factory/factory.py#L12), [24](../../../src/hscaffold/module/adoption/step/factory/factory.py#L24), [34](../../../src/hscaffold/module/adoption/step/factory/factory.py#L34), [44](../../../src/hscaffold/module/adoption/step/factory/factory.py#L44), [52](../../../src/hscaffold/module/adoption/step/factory/factory.py#L52), [66-68](../../../src/hscaffold/module/adoption/step/factory/factory.py#L66) | +8 | −1 |
| [`src/hscaffold/module/adoption/step/step.py`](../../../src/hscaffold/module/adoption/step/step.py) | Modified | [15](../../../src/hscaffold/module/adoption/step/step.py#L15), [26](../../../src/hscaffold/module/adoption/step/step.py#L26), [56](../../../src/hscaffold/module/adoption/step/step.py#L56) | +3 | −0 |
| [`tests/command/adoption/test_adopt.py`](../../../tests/command/adoption/test_adopt.py) | Modified | [78](../../../tests/command/adoption/test_adopt.py#L78), [80](../../../tests/command/adoption/test_adopt.py#L80) | +2 | −1 |
| [`tests/command/adoption/test_option.py`](../../../tests/command/adoption/test_option.py) | Added | [1-57](../../../tests/command/adoption/test_option.py#L1) | +57 | −0 |
| [`tests/e2e/README.md`](../../../tests/e2e/README.md) | Modified | [26-27](../../../tests/e2e/README.md#L26), [52-55](../../../tests/e2e/README.md#L52), [346-350](../../../tests/e2e/README.md#L346), [385](../../../tests/e2e/README.md#L385), [405-408](../../../tests/e2e/README.md#L405) | +16 | −1 |
| [`tests/e2e/adoption/sample.py`](../../../tests/e2e/adoption/sample.py) | Added | [1-190](../../../tests/e2e/adoption/sample.py#L1) | +190 | −0 |
| [`tests/e2e/adoption/test_python.py`](../../../tests/e2e/adoption/test_python.py) | Added | [1-50](../../../tests/e2e/adoption/test_python.py#L1) | +50 | −0 |
| [`tests/e2e/adoption/test_rerun.py`](../../../tests/e2e/adoption/test_rerun.py) | Added | [1-34](../../../tests/e2e/adoption/test_rerun.py#L1) | +34 | −0 |
| [`tests/e2e/adoption/test_typescript.py`](../../../tests/e2e/adoption/test_typescript.py) | Added | [1-50](../../../tests/e2e/adoption/test_typescript.py#L1) | +50 | −0 |
| [`tests/model/module/adoption/install/rendering/test_rendering.py`](../../../tests/model/module/adoption/install/rendering/test_rendering.py) | Added | [1-71](../../../tests/model/module/adoption/install/rendering/test_rendering.py#L1) | +71 | −0 |
| [`tests/model/module/adoption/report/backup/test_backup.py`](../../../tests/model/module/adoption/report/backup/test_backup.py) | Added | [1-123](../../../tests/model/module/adoption/report/backup/test_backup.py#L1) | +123 | −0 |
| [`tests/model/module/adoption/report/count/test_count.py`](../../../tests/model/module/adoption/report/count/test_count.py) | Added | [1-109](../../../tests/model/module/adoption/report/count/test_count.py#L1) | +109 | −0 |
| [`tests/model/module/adoption/report/doctor/test_doctor.py`](../../../tests/model/module/adoption/report/doctor/test_doctor.py) | Added | [1-113](../../../tests/model/module/adoption/report/doctor/test_doctor.py#L1) | +113 | −0 |
| [`tests/model/module/adoption/report/scan/test_scan.py`](../../../tests/model/module/adoption/report/scan/test_scan.py) | Added | [1-131](../../../tests/model/module/adoption/report/scan/test_scan.py#L1) | +131 | −0 |
| [`tests/model/module/adoption/report/test_enums.py`](../../../tests/model/module/adoption/report/test_enums.py) | Added | [1-14](../../../tests/model/module/adoption/report/test_enums.py#L1) | +14 | −0 |
| [`tests/model/module/adoption/report/test_report.py`](../../../tests/model/module/adoption/report/test_report.py) | Added | [1-278](../../../tests/model/module/adoption/report/test_report.py#L1) | +278 | −0 |
| [`tests/model/module/adoption/step/option/test_option.py`](../../../tests/model/module/adoption/step/option/test_option.py) | Added | [1-56](../../../tests/model/module/adoption/step/option/test_option.py#L1) | +56 | −0 |
| [`tests/module/adoption/flow/test_option.py`](../../../tests/module/adoption/flow/test_option.py) | Added | [1-97](../../../tests/module/adoption/flow/test_option.py#L1) | +97 | −0 |
| [`tests/module/adoption/install/backup/test_backup.py`](../../../tests/module/adoption/install/backup/test_backup.py) | Added | [1-107](../../../tests/module/adoption/install/backup/test_backup.py#L1) | +107 | −0 |
| [`tests/module/adoption/install/config/test_config.py`](../../../tests/module/adoption/install/config/test_config.py) | Added | [1-98](../../../tests/module/adoption/install/config/test_config.py#L1) | +98 | −0 |
| [`tests/module/adoption/install/exception/test_install_errors.py`](../../../tests/module/adoption/install/exception/test_install_errors.py) | Added | [1-50](../../../tests/module/adoption/install/exception/test_install_errors.py#L1) | +50 | −0 |
| [`tests/module/adoption/install/install/conftest.py`](../../../tests/module/adoption/install/install/conftest.py) | Added | [1-27](../../../tests/module/adoption/install/install/conftest.py#L1) | +27 | −0 |
| [`tests/module/adoption/install/install/helpers.py`](../../../tests/module/adoption/install/install/helpers.py) | Added | [1-155](../../../tests/module/adoption/install/install/helpers.py#L1) | +155 | −0 |
| [`tests/module/adoption/install/install/test_confirmation.py`](../../../tests/module/adoption/install/install/test_confirmation.py) | Added | [1-153](../../../tests/module/adoption/install/install/test_confirmation.py#L1) | +153 | −0 |
| [`tests/module/adoption/install/install/test_doctor.py`](../../../tests/module/adoption/install/install/test_doctor.py) | Added | [1-59](../../../tests/module/adoption/install/install/test_doctor.py#L1) | +59 | −0 |
| [`tests/module/adoption/install/install/test_failure.py`](../../../tests/module/adoption/install/install/test_failure.py) | Added | [1-64](../../../tests/module/adoption/install/install/test_failure.py#L1) | +64 | −0 |
| [`tests/module/adoption/install/install/test_preview.py`](../../../tests/module/adoption/install/install/test_preview.py) | Added | [1-96](../../../tests/module/adoption/install/install/test_preview.py#L1) | +96 | −0 |
| [`tests/module/adoption/install/report/test_report.py`](../../../tests/module/adoption/install/report/test_report.py) | Added | [1-201](../../../tests/module/adoption/install/report/test_report.py#L1) | +201 | −0 |
| [`tests/module/adoption/install/rule/test_rule.py`](../../../tests/module/adoption/install/rule/test_rule.py) | Added | [1-150](../../../tests/module/adoption/install/rule/test_rule.py#L1) | +150 | −0 |
| [`tests/module/adoption/install/step/test_step.py`](../../../tests/module/adoption/install/step/test_step.py) | Added | [1-71](../../../tests/module/adoption/install/step/test_step.py#L1) | +71 | −0 |
| [`tests/module/adoption/install/view/test_view.py`](../../../tests/module/adoption/install/view/test_view.py) | Added | [1-251](../../../tests/module/adoption/install/view/test_view.py#L1) | +251 | −0 |
| [`tests/module/adoption/install/write/test_write.py`](../../../tests/module/adoption/install/write/test_write.py) | Added | [1-97](../../../tests/module/adoption/install/write/test_write.py#L1) | +97 | −0 |
| [`tests/module/adoption/step/factory/test_option.py`](../../../tests/module/adoption/step/factory/test_option.py) | Added | [1-28](../../../tests/module/adoption/step/factory/test_option.py#L1) | +28 | −0 |
| **86 files** | | | **+6594** | **−26** |
<!-- /changes -->

- [`src/hscaffold/command/adoption/adopt.py`](../../../src/hscaffold/command/adoption/adopt.py), lines [`43-44`](../../../src/hscaffold/command/adoption/adopt.py#L43-L44) and [`88-90`](../../../src/hscaffold/command/adoption/adopt.py#L88-L90): the two options and their help, passed to the flow.
- [`src/hscaffold/module/adoption/flow/flow.py`](../../../src/hscaffold/module/adoption/flow/flow.py), [`src/hscaffold/module/adoption/step/factory/factory.py`](../../../src/hscaffold/module/adoption/step/factory/factory.py) and [`src/hscaffold/module/adoption/step/step.py`](../../../src/hscaffold/module/adoption/step/step.py): the options reach every step as an attribute, and the flow prints the unchanged line on a managed project.
- [`src/hscaffold/module/adoption/install/install.py`](../../../src/hscaffold/module/adoption/install/install.py), lines [`388-433`](../../../src/hscaffold/module/adoption/install/install.py#L388-L433): `AdoptionInstall`, the order of the whole installation.
- [`src/hscaffold/module/adoption/install/config/config.py`](../../../src/hscaffold/module/adoption/install/config/config.py) and [`src/hscaffold/module/adoption/install/rule/rule.py`](../../../src/hscaffold/module/adoption/install/rule/rule.py): what is rendered, the configuration and the rule files.
- [`src/hscaffold/module/adoption/install/backup/backup.py`](../../../src/hscaffold/module/adoption/install/backup/backup.py) and [`src/hscaffold/module/adoption/install/write/write.py`](../../../src/hscaffold/module/adoption/install/write/write.py): the backups, the write and its undo.
- [`src/hscaffold/module/adoption/install/report/report.py`](../../../src/hscaffold/module/adoption/install/report/report.py) and [`src/hscaffold/module/adoption/install/view/view.py`](../../../src/hscaffold/module/adoption/install/view/view.py): the two report files and the screen.
- [`src/hscaffold/module/adoption/install/step/step.py`](../../../src/hscaffold/module/adoption/install/step/step.py) and [`src/hscaffold/module/adoption/install/exception/install_errors.py`](../../../src/hscaffold/module/adoption/install/exception/install_errors.py): the step of the flow and the errors, each with exit code 1.
- [`src/hscaffold/model/module/adoption/report/report.py`](../../../src/hscaffold/model/module/adoption/report/report.py) and its parts [`src/hscaffold/model/module/adoption/report/backup/backup.py`](../../../src/hscaffold/model/module/adoption/report/backup/backup.py), [`src/hscaffold/model/module/adoption/report/count/count.py`](../../../src/hscaffold/model/module/adoption/report/count/count.py), [`src/hscaffold/model/module/adoption/report/doctor/doctor.py`](../../../src/hscaffold/model/module/adoption/report/doctor/doctor.py), [`src/hscaffold/model/module/adoption/report/scan/scan.py`](../../../src/hscaffold/model/module/adoption/report/scan/scan.py) and [`src/hscaffold/model/module/adoption/report/enums.py`](../../../src/hscaffold/model/module/adoption/report/enums.py): the report model, its keys in kebab-case, with its exceptions in the folders beside them.
- [`src/hscaffold/model/module/adoption/install/rendering/rendering.py`](../../../src/hscaffold/model/module/adoption/install/rendering/rendering.py) and [`src/hscaffold/model/module/adoption/step/option/option.py`](../../../src/hscaffold/model/module/adoption/step/option/option.py): the rendered rule files and the command options.
- [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md), [`src/hscaffold/module/adoption/README.md`](../../../src/hscaffold/module/adoption/README.md) and [`src/hscaffold/model/module/adoption/README.md`](../../../src/hscaffold/model/module/adoption/README.md): the rules of `adopt`, the installation and the report model.
- [`tests/e2e/adoption/sample.py`](../../../tests/e2e/adoption/sample.py), [`tests/e2e/adoption/test_python.py`](../../../tests/e2e/adoption/test_python.py), [`tests/e2e/adoption/test_typescript.py`](../../../tests/e2e/adoption/test_typescript.py), [`tests/e2e/adoption/test_rerun.py`](../../../tests/e2e/adoption/test_rerun.py) and [`tests/e2e/README.md`](../../../tests/e2e/README.md): the console script on a Python and a TypeScript sample, and a second run.
- [`tests/module/adoption/install/install/test_confirmation.py`](../../../tests/module/adoption/install/install/test_confirmation.py), [`tests/module/adoption/install/install/test_failure.py`](../../../tests/module/adoption/install/install/test_failure.py), [`tests/module/adoption/install/install/test_preview.py`](../../../tests/module/adoption/install/install/test_preview.py) and [`tests/module/adoption/install/install/test_doctor.py`](../../../tests/module/adoption/install/install/test_doctor.py): the installation's acceptance criteria. The other new tests mirror each new source file.
- [`tests/command/adoption/test_adopt.py`](../../../tests/command/adoption/test_adopt.py), lines [`78-80`](../../../tests/command/adoption/test_adopt.py#L78-L80): a plain `adopt` with no terminal now exits 1 and writes nothing.

## 🧪 How to test it

The installation and report tests:

```bash
uv run pytest tests/module/adoption/install -n 2
```

The console script on the two samples, with a second run (skipped when the script or git is missing):

```bash
uv run pytest tests/e2e/adoption -n 2
```

The models, the options and the command:

```bash
uv run pytest tests/model/module/adoption tests/command/adoption -n 2
```

## 🧾 Evidence

- [Verdict of all checks](tests-evidences/verdict.json): passed, with no failure.
- [pytest](tests-evidences/pytest.txt): 42520 passed, 59 skipped, 1 warning.
- [mypy](tests-evidences/mypy.txt): passed.
- [ruff check](tests-evidences/ruff-check.txt): passed.
- [ruff format](tests-evidences/ruff-format.txt): passed.
- [Merged onto develop](tests-evidences/onto-develop.txt): passed.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt): passed.
- [Ticket references](tests-evidences/ticket-refs.txt): passed.
- [Plan view](tests-evidences/plan-view.txt): passed.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/adoption/install/install.py`](../../../src/hscaffold/module/adoption/install/install.py), [`tests/module/adoption/flow/test_option.py`](../../../tests/module/adoption/flow/test_option.py) | With `--dry-run`, `install()` returns success, so the flow goes on to the screen, capture and draw steps. They write nothing, because `harness.yaml` is absent, but the screen step prints its "no graphical interface" line after the preview. Let the dry run end the flow after the preview, for example with a step outcome that stops it, and add a flow-level test that runs `adopt --dry-run` through the command. |
| [`src/hscaffold/module/adoption/flow/flow.py`](../../../src/hscaffold/module/adoption/flow/flow.py), [`tests/module/adoption/flow/test_option.py`](../../../tests/module/adoption/flow/test_option.py) | `UNCHANGED_LINE` ("Nothing to change. The project is already adopted.") is printed for every managed project, including one set up by `hscaffold init` (never adopted) and one with a hand-edited managed file. Print it only when the project has an adoption report, or run the installation's comparison, and leave drift to the drift check. |
| [`src/hscaffold/module/adoption/install/write/write.py`](../../../src/hscaffold/module/adoption/install/write/write.py) | The `SEInstallWriteError` message at [`src/hscaffold/module/adoption/install/write/write.py:189-191`](../../../src/hscaffold/module/adoption/install/write/write.py#L189-L191) joins three clauses with semicolons. Write "Restored ...", "Removed ..." and "Not restored ..." as three sentences, one per line, the first ending with `# noqa: E501`. |
| [`src/hscaffold/module/adoption/install/install.py`](../../../src/hscaffold/module/adoption/install/install.py), [`src/hscaffold/module/adoption/install/backup/backup.py`](../../../src/hscaffold/module/adoption/install/backup/backup.py) | When a backup fails, the copies already made stay on disk but the failed report lists no backups, because `copy()` raises before it returns, and the message does not name the backup folder. Keep the copies made so far in the report and name `InstallBackup.folder()` in the action text. |
| [`src/hscaffold/module/adoption/install/install.py`](../../../src/hscaffold/module/adoption/install/install.py) | `report.md` and `report.json` are not listed in the manifest. A report refused for a secret (for example, a rule excerpt that matches a secret pattern) raises after the files are written, so the run ends with no report. Decide whether the report goes into the manifest, and turn a refused report into a failed outcome with a redacted failure line. |
| [`src/hscaffold/module/adoption/install/install.py`](../../../src/hscaffold/module/adoption/install/install.py) | A replaced file the team owned, such as [`CLAUDE.md`](../../../CLAUDE.md) in both e2e samples, is replaced whole, and its text survives only in the backup. Moving it to the overrides folder is not built. Record this as a gap for a later ticket, or build it. |
| [`src/hscaffold/module/adoption/install/install.py`](../../../src/hscaffold/module/adoption/install/install.py) | `_refuse_agent` reads `os.environ`, while `RuleAddition` and the push gate read `console.probe.environment`. Read it through the probe so that tests can inject it the same way. |
| [`src/hscaffold/command/adoption/adopt.py`](../../../src/hscaffold/command/adoption/adopt.py) | The exit-code Notes of `AdoptCommand` do not cover 1 for a doctor failure, a failed write or no confirmation without a terminal, or the code of a refused confirmation. Align them with [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md). |
| [`src/hscaffold/module/adoption/README.md`](../../../src/hscaffold/module/adoption/README.md) | Re-wrap the paragraph so each line stays within 120 characters. The wording can stay as it is. |
