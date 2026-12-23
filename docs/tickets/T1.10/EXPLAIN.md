# 🎫 T1.10: `upgrade`, `uninstall` and `doctor`

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `hscaffold upgrade` previews every change to the managed files, then rewrites them from the templates merged with the overrides, only after the person confirms (or with `--yes`).
- `hscaffold uninstall` removes the files of one scope's manifest and leaves every other file, backing up any file edited by hand that the person agrees to remove.
- `hscaffold doctor` reports what is installed and healthy, drift included, and exits with a code that says whether anything is wrong.
- Without a terminal, no command asks a question, and a second run changes nothing.

## 🏗️ How it works

1. **Registration:** the root application adds the three commands, each built from its command class, in [`src/hscaffold/commands/hscaffold_command.py:96-98`](../../../src/hscaffold/commands/hscaffold_command.py#L96-L98).
2. **Command classes:** each holds no logic. It builds the scope roots from the working folder and the home folder, calls its module, then exits with the code it returns: [`src/hscaffold/commands/upgrade_command.py:62-81`](../../../src/hscaffold/commands/upgrade_command.py#L62-L81), [`src/hscaffold/commands/uninstall_command.py:49-72`](../../../src/hscaffold/commands/uninstall_command.py#L49-L72) and [`src/hscaffold/commands/doctor_command.py:58`](../../../src/hscaffold/commands/doctor_command.py#L58).
3. **Upgrade, scopes:** `Upgrade.upgrade` loads `harness.yaml`, asks the toolset for the scopes (the chosen one, or the scopes the configured tools use, project first), and upgrades each one, in [`src/hscaffold/modules/lifecycle/upgrades/upgrade.py:293`](../../../src/hscaffold/modules/lifecycle/upgrades/upgrade.py#L293) and [`src/hscaffold/modules/lifecycle/toolsets/toolset.py:69-85`](../../../src/hscaffold/modules/lifecycle/toolsets/toolset.py#L69-L85).
4. **Upgrade, render:** `ScopeRender.render` renders every file of every adapter from its template and `harness.yaml`, then merges the overrides, in [`src/hscaffold/modules/lifecycle/upgrades/upgrade_scope_render.py:59`](../../../src/hscaffold/modules/lifecycle/upgrades/upgrade_scope_render.py#L59).
5. **Upgrade, compare:** `UpgradeDiff.compare` classifies each file as added, changed, unchanged, drifted (edited by hand or not managed) or removed (no longer generated), and lists orphan overrides, in [`src/hscaffold/modules/lifecycle/upgrades/upgrade_diff.py:155`](../../../src/hscaffold/modules/lifecycle/upgrades/upgrade_diff.py#L155) with the per-file rules at [`upgrade_diff.py:106-134`](../../../src/hscaffold/modules/lifecycle/upgrades/upgrade_diff.py#L106-L134).
6. **Upgrade, preview and confirm:** `_upgrade_scope` shows the preview ([`src/hscaffold/modules/lifecycle/previews/preview_screen.py:90`](../../../src/hscaffold/modules/lifecycle/previews/preview_screen.py#L90)) and stops there when the scope is up to date or on `--dry-run`. Otherwise it asks about each drifted file, then once whether to write. Without a terminal it names `--yes`, writes nothing and fails. See [`src/hscaffold/modules/lifecycle/upgrades/upgrade.py:246-291`](../../../src/hscaffold/modules/lifecycle/upgrades/upgrade.py#L246-L291).
7. **Upgrade, write:** `_apply` backs up the drifted files being replaced ([`src/hscaffold/modules/lifecycle/backups/backup_folder.py:40`](../../../src/hscaffold/modules/lifecycle/backups/backup_folder.py#L40)), removes dropped files, updates the manifest, then hands the batch to the existing `Generation`, in [`src/hscaffold/modules/lifecycle/upgrades/upgrade.py:202-244`](../../../src/hscaffold/modules/lifecycle/upgrades/upgrade.py#L202-L244).
8. **Uninstall, checks:** `Uninstall.uninstall` needs a scope, reads the manifest (nothing installed exits 0), and refuses a manifest entry that resolves outside the scope root, in [`src/hscaffold/modules/lifecycle/uninstalls/uninstall.py:356`](../../../src/hscaffold/modules/lifecycle/uninstalls/uninstall.py#L356) and [`uninstall.py:148-167`](../../../src/hscaffold/modules/lifecycle/uninstalls/uninstall.py#L148-L167).
9. **Uninstall, preview and confirm:** a drift check splits the files into removable, edited by hand and already missing ([`uninstall.py:169-195`](../../../src/hscaffold/modules/lifecycle/uninstalls/uninstall.py#L169-L195)). `--dry-run` stops after the preview. Edited files are asked about one by one ([`uninstall.py:197-217`](../../../src/hscaffold/modules/lifecycle/uninstalls/uninstall.py#L197-L217)), then one question decides the removal ([`uninstall.py:219-244`](../../../src/hscaffold/modules/lifecycle/uninstalls/uninstall.py#L219-L244)).
10. **Uninstall, remove:** `_remove` backs up the confirmed edited files, deletes, prunes empty folders, optionally purges the overrides, and deletes or rewrites the manifest, in [`uninstall.py:325-348`](../../../src/hscaffold/modules/lifecycle/uninstalls/uninstall.py#L325-L348). Any kept file makes the exit code `FAILURE`.
11. **Doctor, diagnose:** `Doctor.diagnose` reads each manifest (an unreadable one is a failed check), then adds tool, override, drift and cross-scope checks, and builds a `Diagnostic` without writing anything, in [`src/hscaffold/modules/lifecycle/doctors/doctor.py:234-288`](../../../src/hscaffold/modules/lifecycle/doctors/doctor.py#L234-L288).
12. **Doctor, report and exit code:** `DiagnosticPrinter.write_report` prints the sections in the order of the screen page ([`src/hscaffold/modules/lifecycle/doctors/doctor_diagnostic_printer.py:111`](../../../src/hscaffold/modules/lifecycle/doctors/doctor_diagnostic_printer.py#L111)). The exit code is the usage code for a usage error, `FAILURE` for a failed check, else `SUCCESS` ([`src/hscaffold/models/lifecycle/doctors/diagnostics/doctor_diagnostic.py:177-186`](../../../src/hscaffold/models/lifecycle/doctors/diagnostics/doctor_diagnostic.py#L177-L186)).

```mermaid
flowchart LR
    C[Command class] --> M[Upgrade / Uninstall / Doctor]
    M --> T[Toolset + ScopeRender]
    T --> D[UpgradeDiff]
    D --> P[PreviewScreen]
    P --> Q{Confirm}
    Q -->|yes| W[BackupFolder + Generation]
    Q -->|no or no terminal| X[Nothing written]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/commands/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/commands/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +39 | −19 |
| [`src/hscaffold/commands/.graphify/graph.svg`](../../../src/hscaffold/commands/.graphify/graph.svg) | Modified | 🔄 generated | +1780 | −473 |
| [`src/hscaffold/commands/README.md`](../../../src/hscaffold/commands/README.md) | Modified | [19-23](../../../src/hscaffold/commands/README.md#L19), [44-46](../../../src/hscaffold/commands/README.md#L44), [55](../../../src/hscaffold/commands/README.md#L55), [57-59](../../../src/hscaffold/commands/README.md#L57), [68-71](../../../src/hscaffold/commands/README.md#L68), [95-101](../../../src/hscaffold/commands/README.md#L95), [109-120](../../../src/hscaffold/commands/README.md#L109), [124-126](../../../src/hscaffold/commands/README.md#L124), [129-148](../../../src/hscaffold/commands/README.md#L129), [156-158](../../../src/hscaffold/commands/README.md#L156), [170-173](../../../src/hscaffold/commands/README.md#L170), [185-187](../../../src/hscaffold/commands/README.md#L185), [205](../../../src/hscaffold/commands/README.md#L205), [212](../../../src/hscaffold/commands/README.md#L212), [214-218](../../../src/hscaffold/commands/README.md#L214) | +75 | −25 |
| [`src/hscaffold/commands/doctor_command.py`](../../../src/hscaffold/commands/doctor_command.py) | Added | [1-75](../../../src/hscaffold/commands/doctor_command.py#L1) | +75 | −0 |
| [`src/hscaffold/commands/hscaffold_command.py`](../../../src/hscaffold/commands/hscaffold_command.py) | Modified | [12](../../../src/hscaffold/commands/hscaffold_command.py#L12), [14-15](../../../src/hscaffold/commands/hscaffold_command.py#L14), [82](../../../src/hscaffold/commands/hscaffold_command.py#L82), [96-98](../../../src/hscaffold/commands/hscaffold_command.py#L96) | +7 | −1 |
| [`src/hscaffold/commands/uninstall_command.py`](../../../src/hscaffold/commands/uninstall_command.py) | Added | [1-72](../../../src/hscaffold/commands/uninstall_command.py#L1) | +72 | −0 |
| [`src/hscaffold/commands/upgrade_command.py`](../../../src/hscaffold/commands/upgrade_command.py) | Added | [1-81](../../../src/hscaffold/commands/upgrade_command.py#L1) | +81 | −0 |
| [`src/hscaffold/models/lifecycle/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/models/lifecycle/.graphify/GRAPH_REPORT.md) | Added | 🔄 generated | +91 | −0 |
| [`src/hscaffold/models/lifecycle/.graphify/graph.svg`](../../../src/hscaffold/models/lifecycle/.graphify/graph.svg) | Added | 🔄 generated | +4650 | −0 |
| [`src/hscaffold/models/lifecycle/README.md`](../../../src/hscaffold/models/lifecycle/README.md) | Added | [1-216](../../../src/hscaffold/models/lifecycle/README.md#L1) | +216 | −0 |
| [`src/hscaffold/models/lifecycle/__init__.py`](../../../src/hscaffold/models/lifecycle/__init__.py) | Added | [1](../../../src/hscaffold/models/lifecycle/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/lifecycle/changes/__init__.py`](../../../src/hscaffold/models/lifecycle/changes/__init__.py) | Added | [1](../../../src/hscaffold/models/lifecycle/changes/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/lifecycle/changes/change.py`](../../../src/hscaffold/models/lifecycle/changes/change.py) | Added | [1-103](../../../src/hscaffold/models/lifecycle/changes/change.py#L1) | +103 | −0 |
| [`src/hscaffold/models/lifecycle/changes/enums.py`](../../../src/hscaffold/models/lifecycle/changes/enums.py) | Added | [1-25](../../../src/hscaffold/models/lifecycle/changes/enums.py#L1) | +25 | −0 |
| [`src/hscaffold/models/lifecycle/changes/exceptions/__init__.py`](../../../src/hscaffold/models/lifecycle/changes/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/lifecycle/changes/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/lifecycle/changes/exceptions/file_change_exceptions.py`](../../../src/hscaffold/models/lifecycle/changes/exceptions/file_change_exceptions.py) | Added | [1-19](../../../src/hscaffold/models/lifecycle/changes/exceptions/file_change_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/models/lifecycle/doctors/__init__.py`](../../../src/hscaffold/models/lifecycle/doctors/__init__.py) | Added | [1](../../../src/hscaffold/models/lifecycle/doctors/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/lifecycle/doctors/checks/__init__.py`](../../../src/hscaffold/models/lifecycle/doctors/checks/__init__.py) | Added | [1](../../../src/hscaffold/models/lifecycle/doctors/checks/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/lifecycle/doctors/checks/doctor_check.py`](../../../src/hscaffold/models/lifecycle/doctors/checks/doctor_check.py) | Added | [1-134](../../../src/hscaffold/models/lifecycle/doctors/checks/doctor_check.py#L1) | +134 | −0 |
| [`src/hscaffold/models/lifecycle/doctors/checks/enums.py`](../../../src/hscaffold/models/lifecycle/doctors/checks/enums.py) | Added | [1-38](../../../src/hscaffold/models/lifecycle/doctors/checks/enums.py#L1) | +38 | −0 |
| [`src/hscaffold/models/lifecycle/doctors/checks/exceptions/__init__.py`](../../../src/hscaffold/models/lifecycle/doctors/checks/exceptions/__init__.py) | Added | [1-19](../../../src/hscaffold/models/lifecycle/doctors/checks/exceptions/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/models/lifecycle/doctors/checks/exceptions/doctor_check_exceptions.py`](../../../src/hscaffold/models/lifecycle/doctors/checks/exceptions/doctor_check_exceptions.py) | Added | [1-27](../../../src/hscaffold/models/lifecycle/doctors/checks/exceptions/doctor_check_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/models/lifecycle/doctors/diagnostics/__init__.py`](../../../src/hscaffold/models/lifecycle/doctors/diagnostics/__init__.py) | Added | [1](../../../src/hscaffold/models/lifecycle/doctors/diagnostics/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/lifecycle/doctors/diagnostics/doctor_diagnostic.py`](../../../src/hscaffold/models/lifecycle/doctors/diagnostics/doctor_diagnostic.py) | Added | [1-186](../../../src/hscaffold/models/lifecycle/doctors/diagnostics/doctor_diagnostic.py#L1) | +186 | −0 |
| [`src/hscaffold/models/lifecycle/doctors/diagnostics/exceptions/__init__.py`](../../../src/hscaffold/models/lifecycle/doctors/diagnostics/exceptions/__init__.py) | Added | [1-19](../../../src/hscaffold/models/lifecycle/doctors/diagnostics/exceptions/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/models/lifecycle/doctors/diagnostics/exceptions/diagnostic_exceptions.py`](../../../src/hscaffold/models/lifecycle/doctors/diagnostics/exceptions/diagnostic_exceptions.py) | Added | [1-27](../../../src/hscaffold/models/lifecycle/doctors/diagnostics/exceptions/diagnostic_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/models/lifecycle/previews/__init__.py`](../../../src/hscaffold/models/lifecycle/previews/__init__.py) | Added | [1](../../../src/hscaffold/models/lifecycle/previews/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/lifecycle/previews/exceptions/__init__.py`](../../../src/hscaffold/models/lifecycle/previews/exceptions/__init__.py) | Added | [1-23](../../../src/hscaffold/models/lifecycle/previews/exceptions/__init__.py#L1) | +23 | −0 |
| [`src/hscaffold/models/lifecycle/previews/exceptions/change_preview_exceptions.py`](../../../src/hscaffold/models/lifecycle/previews/exceptions/change_preview_exceptions.py) | Added | [1-35](../../../src/hscaffold/models/lifecycle/previews/exceptions/change_preview_exceptions.py#L1) | +35 | −0 |
| [`src/hscaffold/models/lifecycle/previews/preview.py`](../../../src/hscaffold/models/lifecycle/previews/preview.py) | Added | [1-227](../../../src/hscaffold/models/lifecycle/previews/preview.py#L1) | +227 | −0 |
| [`src/hscaffold/models/lifecycle/roots/__init__.py`](../../../src/hscaffold/models/lifecycle/roots/__init__.py) | Added | [1](../../../src/hscaffold/models/lifecycle/roots/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/lifecycle/roots/exceptions/__init__.py`](../../../src/hscaffold/models/lifecycle/roots/exceptions/__init__.py) | Added | [1-13](../../../src/hscaffold/models/lifecycle/roots/exceptions/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/models/lifecycle/roots/exceptions/scope_roots_exceptions.py`](../../../src/hscaffold/models/lifecycle/roots/exceptions/scope_roots_exceptions.py) | Added | [1-15](../../../src/hscaffold/models/lifecycle/roots/exceptions/scope_roots_exceptions.py#L1) | +15 | −0 |
| [`src/hscaffold/models/lifecycle/roots/roots.py`](../../../src/hscaffold/models/lifecycle/roots/roots.py) | Added | [1-82](../../../src/hscaffold/models/lifecycle/roots/roots.py#L1) | +82 | −0 |
| [`src/hscaffold/modules/lifecycle/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/modules/lifecycle/.graphify/GRAPH_REPORT.md) | Added | 🔄 generated | +75 | −0 |
| [`src/hscaffold/modules/lifecycle/.graphify/graph.svg`](../../../src/hscaffold/modules/lifecycle/.graphify/graph.svg) | Added | 🔄 generated | +6531 | −0 |
| [`src/hscaffold/modules/lifecycle/README.md`](../../../src/hscaffold/modules/lifecycle/README.md) | Modified | [1-3](../../../src/hscaffold/modules/lifecycle/README.md#L1), [5-10](../../../src/hscaffold/modules/lifecycle/README.md#L5), [12-228](../../../src/hscaffold/modules/lifecycle/README.md#L12) | +226 | −3 |
| [`src/hscaffold/modules/lifecycle/backups/__init__.py`](../../../src/hscaffold/modules/lifecycle/backups/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/lifecycle/backups/backup_folder.py`](../../../src/hscaffold/modules/lifecycle/backups/backup_folder.py) | Added | [1-68](../../../src/hscaffold/modules/lifecycle/backups/backup_folder.py#L1) | +68 | −0 |
| [`src/hscaffold/modules/lifecycle/doctors/__init__.py`](../../../src/hscaffold/modules/lifecycle/doctors/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/lifecycle/doctors/doctor.py`](../../../src/hscaffold/modules/lifecycle/doctors/doctor.py) | Added | [1-299](../../../src/hscaffold/modules/lifecycle/doctors/doctor.py#L1) | +299 | −0 |
| [`src/hscaffold/modules/lifecycle/doctors/doctor_diagnostic_printer.py`](../../../src/hscaffold/modules/lifecycle/doctors/doctor_diagnostic_printer.py) | Added | [1-134](../../../src/hscaffold/modules/lifecycle/doctors/doctor_diagnostic_printer.py#L1) | +134 | −0 |
| [`src/hscaffold/modules/lifecycle/exceptions/__init__.py`](../../../src/hscaffold/modules/lifecycle/exceptions/__init__.py) | Added | [1-21](../../../src/hscaffold/modules/lifecycle/exceptions/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/modules/lifecycle/exceptions/lifecycle_errors.py`](../../../src/hscaffold/modules/lifecycle/exceptions/lifecycle_errors.py) | Added | [1-81](../../../src/hscaffold/modules/lifecycle/exceptions/lifecycle_errors.py#L1) | +81 | −0 |
| [`src/hscaffold/modules/lifecycle/previews/__init__.py`](../../../src/hscaffold/modules/lifecycle/previews/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/lifecycle/previews/preview_screen.py`](../../../src/hscaffold/modules/lifecycle/previews/preview_screen.py) | Added | [1-113](../../../src/hscaffold/modules/lifecycle/previews/preview_screen.py#L1) | +113 | −0 |
| [`src/hscaffold/modules/lifecycle/toolsets/__init__.py`](../../../src/hscaffold/modules/lifecycle/toolsets/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/lifecycle/toolsets/toolset.py`](../../../src/hscaffold/modules/lifecycle/toolsets/toolset.py) | Added | [1-113](../../../src/hscaffold/modules/lifecycle/toolsets/toolset.py#L1) | +113 | −0 |
| [`src/hscaffold/modules/lifecycle/uninstalls/__init__.py`](../../../src/hscaffold/modules/lifecycle/uninstalls/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/lifecycle/uninstalls/uninstall.py`](../../../src/hscaffold/modules/lifecycle/uninstalls/uninstall.py) | Added | [1-390](../../../src/hscaffold/modules/lifecycle/uninstalls/uninstall.py#L1) | +390 | −0 |
| [`src/hscaffold/modules/lifecycle/upgrades/__init__.py`](../../../src/hscaffold/modules/lifecycle/upgrades/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/lifecycle/upgrades/upgrade.py`](../../../src/hscaffold/modules/lifecycle/upgrades/upgrade.py) | Added | [1-313](../../../src/hscaffold/modules/lifecycle/upgrades/upgrade.py#L1) | +313 | −0 |
| [`src/hscaffold/modules/lifecycle/upgrades/upgrade_diff.py`](../../../src/hscaffold/modules/lifecycle/upgrades/upgrade_diff.py) | Added | [1-194](../../../src/hscaffold/modules/lifecycle/upgrades/upgrade_diff.py#L1) | +194 | −0 |
| [`src/hscaffold/modules/lifecycle/upgrades/upgrade_scope_render.py`](../../../src/hscaffold/modules/lifecycle/upgrades/upgrade_scope_render.py) | Added | [1-90](../../../src/hscaffold/modules/lifecycle/upgrades/upgrade_scope_render.py#L1) | +90 | −0 |
| [`tests/lifecycle/backups/test_backup_folder.py`](../../../tests/lifecycle/backups/test_backup_folder.py) | Added | [1-48](../../../tests/lifecycle/backups/test_backup_folder.py#L1) | +48 | −0 |
| [`tests/lifecycle/commands/conftest.py`](../../../tests/lifecycle/commands/conftest.py) | Added | [1-42](../../../tests/lifecycle/commands/conftest.py#L1) | +42 | −0 |
| [`tests/lifecycle/commands/helpers.py`](../../../tests/lifecycle/commands/helpers.py) | Added | [1-80](../../../tests/lifecycle/commands/helpers.py#L1) | +80 | −0 |
| [`tests/lifecycle/commands/test_doctor_command.py`](../../../tests/lifecycle/commands/test_doctor_command.py) | Added | [1-38](../../../tests/lifecycle/commands/test_doctor_command.py#L1) | +38 | −0 |
| [`tests/lifecycle/commands/test_uninstall_command.py`](../../../tests/lifecycle/commands/test_uninstall_command.py) | Added | [1-71](../../../tests/lifecycle/commands/test_uninstall_command.py#L1) | +71 | −0 |
| [`tests/lifecycle/commands/test_upgrade_command.py`](../../../tests/lifecycle/commands/test_upgrade_command.py) | Added | [1-110](../../../tests/lifecycle/commands/test_upgrade_command.py#L1) | +110 | −0 |
| [`tests/lifecycle/doctors/doctor/conftest.py`](../../../tests/lifecycle/doctors/doctor/conftest.py) | Added | [1-33](../../../tests/lifecycle/doctors/doctor/conftest.py#L1) | +33 | −0 |
| [`tests/lifecycle/doctors/doctor/helpers.py`](../../../tests/lifecycle/doctors/doctor/helpers.py) | Added | [1-90](../../../tests/lifecycle/doctors/doctor/helpers.py#L1) | +90 | −0 |
| [`tests/lifecycle/doctors/doctor/test_doctor_health.py`](../../../tests/lifecycle/doctors/doctor/test_doctor_health.py) | Added | [1-75](../../../tests/lifecycle/doctors/doctor/test_doctor_health.py#L1) | +75 | −0 |
| [`tests/lifecycle/doctors/doctor/test_doctor_problems.py`](../../../tests/lifecycle/doctors/doctor/test_doctor_problems.py) | Added | [1-102](../../../tests/lifecycle/doctors/doctor/test_doctor_problems.py#L1) | +102 | −0 |
| [`tests/lifecycle/doctors/doctor/test_doctor_scopes.py`](../../../tests/lifecycle/doctors/doctor/test_doctor_scopes.py) | Added | [1-75](../../../tests/lifecycle/doctors/doctor/test_doctor_scopes.py#L1) | +75 | −0 |
| [`tests/lifecycle/doctors/test_doctor_diagnostic_printer.py`](../../../tests/lifecycle/doctors/test_doctor_diagnostic_printer.py) | Added | [1-137](../../../tests/lifecycle/doctors/test_doctor_diagnostic_printer.py#L1) | +137 | −0 |
| [`tests/lifecycle/echo_adapter.py`](../../../tests/lifecycle/echo_adapter.py) | Added | [1-89](../../../tests/lifecycle/echo_adapter.py#L1) | +89 | −0 |
| [`tests/lifecycle/exceptions/test_lifecycle_errors.py`](../../../tests/lifecycle/exceptions/test_lifecycle_errors.py) | Added | [1-68](../../../tests/lifecycle/exceptions/test_lifecycle_errors.py#L1) | +68 | −0 |
| [`tests/lifecycle/fixed_toolset.py`](../../../tests/lifecycle/fixed_toolset.py) | Added | [1-32](../../../tests/lifecycle/fixed_toolset.py#L1) | +32 | −0 |
| [`tests/lifecycle/previews/test_preview_screen.py`](../../../tests/lifecycle/previews/test_preview_screen.py) | Added | [1-149](../../../tests/lifecycle/previews/test_preview_screen.py#L1) | +149 | −0 |
| [`tests/lifecycle/toolsets/test_toolset.py`](../../../tests/lifecycle/toolsets/test_toolset.py) | Added | [1-113](../../../tests/lifecycle/toolsets/test_toolset.py#L1) | +113 | −0 |
| [`tests/lifecycle/tty_probe.py`](../../../tests/lifecycle/tty_probe.py) | Added | [1-27](../../../tests/lifecycle/tty_probe.py#L1) | +27 | −0 |
| [`tests/lifecycle/uninstalls/uninstall/conftest.py`](../../../tests/lifecycle/uninstalls/uninstall/conftest.py) | Added | [1-42](../../../tests/lifecycle/uninstalls/uninstall/conftest.py#L1) | +42 | −0 |
| [`tests/lifecycle/uninstalls/uninstall/helpers.py`](../../../tests/lifecycle/uninstalls/uninstall/helpers.py) | Added | [1-57](../../../tests/lifecycle/uninstalls/uninstall/helpers.py#L1) | +57 | −0 |
| [`tests/lifecycle/uninstalls/uninstall/test_uninstall_confirmation.py`](../../../tests/lifecycle/uninstalls/uninstall/test_uninstall_confirmation.py) | Added | [1-90](../../../tests/lifecycle/uninstalls/uninstall/test_uninstall_confirmation.py#L1) | +90 | −0 |
| [`tests/lifecycle/uninstalls/uninstall/test_uninstall_refusals.py`](../../../tests/lifecycle/uninstalls/uninstall/test_uninstall_refusals.py) | Added | [1-58](../../../tests/lifecycle/uninstalls/uninstall/test_uninstall_refusals.py#L1) | +58 | −0 |
| [`tests/lifecycle/uninstalls/uninstall/test_uninstall_removal.py`](../../../tests/lifecycle/uninstalls/uninstall/test_uninstall_removal.py) | Added | [1-91](../../../tests/lifecycle/uninstalls/uninstall/test_uninstall_removal.py#L1) | +91 | −0 |
| [`tests/lifecycle/upgrades/test_upgrade_diff.py`](../../../tests/lifecycle/upgrades/test_upgrade_diff.py) | Added | [1-140](../../../tests/lifecycle/upgrades/test_upgrade_diff.py#L1) | +140 | −0 |
| [`tests/lifecycle/upgrades/test_upgrade_scope_render.py`](../../../tests/lifecycle/upgrades/test_upgrade_scope_render.py) | Added | [1-89](../../../tests/lifecycle/upgrades/test_upgrade_scope_render.py#L1) | +89 | −0 |
| [`tests/lifecycle/upgrades/upgrade/conftest.py`](../../../tests/lifecycle/upgrades/upgrade/conftest.py) | Added | [1-50](../../../tests/lifecycle/upgrades/upgrade/conftest.py#L1) | +50 | −0 |
| [`tests/lifecycle/upgrades/upgrade/helpers.py`](../../../tests/lifecycle/upgrades/upgrade/helpers.py) | Added | [1-110](../../../tests/lifecycle/upgrades/upgrade/helpers.py#L1) | +110 | −0 |
| [`tests/lifecycle/upgrades/upgrade/test_upgrade_confirmation.py`](../../../tests/lifecycle/upgrades/upgrade/test_upgrade_confirmation.py) | Added | [1-154](../../../tests/lifecycle/upgrades/upgrade/test_upgrade_confirmation.py#L1) | +154 | −0 |
| [`tests/lifecycle/upgrades/upgrade/test_upgrade_preview.py`](../../../tests/lifecycle/upgrades/upgrade/test_upgrade_preview.py) | Added | [1-125](../../../tests/lifecycle/upgrades/upgrade/test_upgrade_preview.py#L1) | +125 | −0 |
| [`tests/lifecycle/upgrades/upgrade/test_upgrade_write.py`](../../../tests/lifecycle/upgrades/upgrade/test_upgrade_write.py) | Added | [1-255](../../../tests/lifecycle/upgrades/upgrade/test_upgrade_write.py#L1) | +255 | −0 |
| [`tests/models/lifecycle/changes/test_change.py`](../../../tests/models/lifecycle/changes/test_change.py) | Added | [1-104](../../../tests/models/lifecycle/changes/test_change.py#L1) | +104 | −0 |
| [`tests/models/lifecycle/changes/test_enums.py`](../../../tests/models/lifecycle/changes/test_enums.py) | Added | [1-31](../../../tests/models/lifecycle/changes/test_enums.py#L1) | +31 | −0 |
| [`tests/models/lifecycle/doctors/checks/test_doctor_check.py`](../../../tests/models/lifecycle/doctors/checks/test_doctor_check.py) | Added | [1-116](../../../tests/models/lifecycle/doctors/checks/test_doctor_check.py#L1) | +116 | −0 |
| [`tests/models/lifecycle/doctors/checks/test_enums.py`](../../../tests/models/lifecycle/doctors/checks/test_enums.py) | Added | [1-45](../../../tests/models/lifecycle/doctors/checks/test_enums.py#L1) | +45 | −0 |
| [`tests/models/lifecycle/doctors/diagnostics/test_doctor_diagnostic.py`](../../../tests/models/lifecycle/doctors/diagnostics/test_doctor_diagnostic.py) | Added | [1-168](../../../tests/models/lifecycle/doctors/diagnostics/test_doctor_diagnostic.py#L1) | +168 | −0 |
| [`tests/models/lifecycle/previews/test_preview.py`](../../../tests/models/lifecycle/previews/test_preview.py) | Added | [1-227](../../../tests/models/lifecycle/previews/test_preview.py#L1) | +227 | −0 |
| [`tests/models/lifecycle/roots/test_roots.py`](../../../tests/models/lifecycle/roots/test_roots.py) | Added | [1-90](../../../tests/models/lifecycle/roots/test_roots.py#L1) | +90 | −0 |
| **91 files** | | | **+20169** | **−521** |
<!-- /changes -->

- [`src/hscaffold/commands/hscaffold_command.py`](../../../src/hscaffold/commands/hscaffold_command.py), lines [`96-98`](../../../src/hscaffold/commands/hscaffold_command.py#L96-L98): registers the three commands. [`src/hscaffold/commands/README.md`](../../../src/hscaffold/commands/README.md) and its graph are updated (TKT-29).
- [`src/hscaffold/commands/upgrade_command.py`](../../../src/hscaffold/commands/upgrade_command.py), [`src/hscaffold/commands/uninstall_command.py`](../../../src/hscaffold/commands/uninstall_command.py) and [`src/hscaffold/commands/doctor_command.py`](../../../src/hscaffold/commands/doctor_command.py): the three command classes, with `--scope`, `--dry-run`, `--yes`, `--purge-overrides` and `--drift-only`.
- [`src/hscaffold/models/lifecycle/`](../../../src/hscaffold/models/lifecycle/README.md): Pydantic models of a file change ([`change.py`](../../../src/hscaffold/models/lifecycle/changes/change.py)), a preview ([`preview.py`](../../../src/hscaffold/models/lifecycle/previews/preview.py)), a doctor check ([`check.py`](../../../src/hscaffold/models/lifecycle/doctors/checks/doctor_check.py)), a diagnostic ([`diagnostic.py`](../../../src/hscaffold/models/lifecycle/doctors/diagnostics/doctor_diagnostic.py)) and the scope roots ([`roots.py`](../../../src/hscaffold/models/lifecycle/roots/roots.py)), with their enums, exceptions, README and graph.
- [`src/hscaffold/modules/lifecycle/upgrades/`](../../../src/hscaffold/modules/lifecycle/upgrades/upgrade.py): the upgrade flow and `UpgradeDiff`.
- [`src/hscaffold/modules/lifecycle/uninstalls/uninstall.py`](../../../src/hscaffold/modules/lifecycle/uninstalls/uninstall.py): the uninstall flow.
- [`src/hscaffold/modules/lifecycle/doctors/doctor.py`](../../../src/hscaffold/modules/lifecycle/doctors/doctor.py) and [`diagnostic_printer.py`](../../../src/hscaffold/modules/lifecycle/doctors/doctor_diagnostic_printer.py): the diagnosis and its report.
- [`toolset.py`](../../../src/hscaffold/modules/lifecycle/toolsets/toolset.py), [`scope_render.py`](../../../src/hscaffold/modules/lifecycle/upgrades/upgrade_scope_render.py), [`backup_folder.py`](../../../src/hscaffold/modules/lifecycle/backups/backup_folder.py), [`preview_screen.py`](../../../src/hscaffold/modules/lifecycle/previews/preview_screen.py) and [`lifecycle_errors.py`](../../../src/hscaffold/modules/lifecycle/exceptions/lifecycle_errors.py): the shared parts (adapters, rendering, backups, the preview screen, the error family). [`src/hscaffold/modules/lifecycle/README.md`](../../../src/hscaffold/modules/lifecycle/README.md) and its graph describe them.
- [`tests/lifecycle/`](../../../tests/lifecycle/echo_adapter.py) and [`tests/models/lifecycle/`](../../../tests/models/lifecycle/changes/test_change.py): tests first, with stand-in adapters ([`echo_adapter.py`](../../../tests/lifecycle/echo_adapter.py), [`fixed_toolset.py`](../../../tests/lifecycle/fixed_toolset.py)) because no adapter is registered yet.

## 🧪 How to test it

```bash
uv run pytest tests/lifecycle tests/models/lifecycle -n 2
uv run pytest tests/conventions -n 2
uv run ruff check src tests
uv run mypy src
```

## 🧾 Evidence

- [Tests](tests-evidences/pytest.txt): 2815 passed, 10 skipped.
- [Lint](tests-evidences/ruff-check.txt), [format](tests-evidences/ruff-format.txt) and [types](tests-evidences/mypy.txt).
- [Checks on the ticket merged onto develop](tests-evidences/onto-develop.txt).
- [Ticket references](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt), [start rule](tests-evidences/structure-with-open-tickets.txt), [planner facts](tests-evidences/planner-facts.md) and [review findings](tests-evidences/review-findings.json).

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

None.
