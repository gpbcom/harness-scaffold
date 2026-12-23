# 🎫 T3.12: Mock-up and screenshot checks

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A new command, `hscaffold spec gui check`, says whether every declared screen state has a fresh mock-up and, for each device and theme, a fresh screenshot.
- Each gap is one finding naming the screen, the state, the kind of check, the problem and, where one exists, the command that clears it, in text or JSON.
- Failures give exit code 1, notes (orphaned files, native desktop screens) never change it, and a run that cannot check gives exit code 2.
- It only reads: it writes no file, starts no browser and makes no network call. Git is used only for `--changed`.
- A project with no declared graphical interface is told there is nothing to check.

## 🏗️ How it works

1. **Command:** `check` collects `--screen`, `--changed`, `--base`, `--format` and `--folder`, builds the flow and leaves with its exit code, with no logic of its own, in [`src/hscaffold/command/spec/gui/check.py:72-103`](../../../src/hscaffold/command/spec/gui/check.py#L72-L103). It joins the `gui` group in [`src/hscaffold/command/spec/mockups.py:80`](../../../src/hscaffold/command/spec/mockups.py#L80).
2. **Options first:** the flow builds a scope and refuses `--changed` without `--base`, or `--base` without `--changed`, before it reads anything, in [`src/hscaffold/module/spec/freshness/freshness.py:174-175`](../../../src/hscaffold/module/spec/freshness/freshness.py#L174-L175) and [`src/hscaffold/module/spec/freshness/scope/scope.py:130-142`](../../../src/hscaffold/module/spec/freshness/scope/scope.py#L130-L142).
3. **Switch:** `harness.yaml` is read. With no declared interface the report says so and the run succeeds; a missing specifications folder is refused, in [`src/hscaffold/module/spec/freshness/freshness.py:176-188`](../../../src/hscaffold/module/spec/freshness/freshness.py#L176-L188).
4. **States and targets:** every screen state is read, then `SpecMockups.targets` and `SpecScreenshots.screenshot_targets` give the expected mock-ups and screenshots with their paths and digests, in [`src/hscaffold/module/spec/freshness/freshness.py:189-194`](../../../src/hscaffold/module/spec/freshness/freshness.py#L189-L194).
5. **Changed files:** with `--changed`, the files changed since the base are listed through `SpecGateBase`, in [`src/hscaffold/module/spec/freshness/freshness.py:195-195`](../../../src/hscaffold/module/spec/freshness/freshness.py#L195-L195) and [`src/hscaffold/module/spec/freshness/scope/scope.py:190-206`](../../../src/hscaffold/module/spec/freshness/scope/scope.py#L190-L206).
6. **Narrowing:** the scope picks the screen pages to keep (those of `--screen`, those a change touches, or both at once), and the states, mock-ups, screenshots and page problems are filtered to them, in [`src/hscaffold/module/spec/freshness/freshness.py:196-202`](../../../src/hscaffold/module/spec/freshness/freshness.py#L196-L202) and [`src/hscaffold/module/spec/freshness/scope/scope.py:152-188`](../../../src/hscaffold/module/spec/freshness/scope/scope.py#L152-L188). A change touches a page through the page itself, a screenshot of its screen, its mock-up or a source of that mock-up, in [`src/hscaffold/module/spec/freshness/scope/scope.py:90-128`](../../../src/hscaffold/module/spec/freshness/scope/scope.py#L90-L128).
7. **Page problems and mock-ups:** each page problem becomes a `page` finding ([`src/hscaffold/module/spec/freshness/freshness.py:99-116`](../../../src/hscaffold/module/spec/freshness/freshness.py#L99-L116)); each mock-up is `missing` when its file is absent and `stale` when the digest stamped in it differs from the digest of its sources now, in [`src/hscaffold/module/spec/freshness/mockup/mockup.py:88-117`](../../../src/hscaffold/module/spec/freshness/mockup/mockup.py#L88-L117).
8. **Screenshots of missing mock-ups:** each missing mock-up adds one missing screenshot per theme, in [`src/hscaffold/module/spec/freshness/freshness.py:145-148`](../../../src/hscaffold/module/spec/freshness/freshness.py#L145-L148) and [`src/hscaffold/module/spec/freshness/screenshot/screenshot.py:210-241`](../../../src/hscaffold/module/spec/freshness/screenshot/screenshot.py#L210-L241).
9. **Screenshots:** the manifest is read once ([`src/hscaffold/module/spec/freshness/screenshot/screenshot.py:55-86`](../../../src/hscaffold/module/spec/freshness/screenshot/screenshot.py#L55-L86)), then each screenshot gets the first rule it breaks: native and not captured, missing file, stale mock-up, unusable manifest, changed sources, not a PNG, wrong size, in [`src/hscaffold/module/spec/freshness/screenshot/screenshot.py:120-163`](../../../src/hscaffold/module/spec/freshness/screenshot/screenshot.py#L120-L163). The size comes from the PNG header ([`src/hscaffold/module/spec/freshness/screenshot/screenshot.py:188-208`](../../../src/hscaffold/module/spec/freshness/screenshot/screenshot.py#L188-L208)).
10. **Orphans:** only when the whole tree is checked, mock-up and screenshot files that nothing calls for are listed as notes, in [`src/hscaffold/module/spec/freshness/freshness.py:204-208`](../../../src/hscaffold/module/spec/freshness/freshness.py#L204-L208) and [`src/hscaffold/module/spec/freshness/orphan/orphan.py:83-110`](../../../src/hscaffold/module/spec/freshness/orphan/orphan.py#L83-L110).
11. **Report and exit code:** findings are sorted, failures first ([`src/hscaffold/module/spec/freshness/report/report.py:137-146`](../../../src/hscaffold/module/spec/freshness/report/report.py#L137-L146)), written as lines or JSON ([`src/hscaffold/module/spec/freshness/report/report.py:187-213`](../../../src/hscaffold/module/spec/freshness/report/report.py#L187-L213)), and any `FAIL` gives exit code 1, in [`src/hscaffold/module/spec/freshness/freshness.py:209-218`](../../../src/hscaffold/module/spec/freshness/freshness.py#L209-L218).

```mermaid
flowchart TD
    cmd[SpecGuiCheckCommand] --> flow[SpecFreshness.check]
    flow --> scope[FreshnessScope]
    flow --> targets[SpecMockups and SpecScreenshots targets]
    flow --> mock[MockupFreshness]
    flow --> shot[ScreenshotFreshness]
    flow --> orphan[OrphanFinder, whole tree only]
    mock --> report[FreshnessReport]
    shot --> report
    orphan --> report
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [636-648](../../../src/hscaffold/command/README.md#L636), [812](../../../src/hscaffold/command/README.md#L812), [896](../../../src/hscaffold/command/README.md#L896), [1158-1168](../../../src/hscaffold/command/README.md#L1158) | +26 | −0 |
| [`src/hscaffold/command/spec/gui/check.py`](../../../src/hscaffold/command/spec/gui/check.py) | Added | [1-103](../../../src/hscaffold/command/spec/gui/check.py#L1) | +103 | −0 |
| [`src/hscaffold/command/spec/mockups.py`](../../../src/hscaffold/command/spec/mockups.py) | Modified | [12](../../../src/hscaffold/command/spec/mockups.py#L12), [72](../../../src/hscaffold/command/spec/mockups.py#L72), [80](../../../src/hscaffold/command/spec/mockups.py#L80) | +3 | −1 |
| [`src/hscaffold/model/module/spec/README.md`](../../../src/hscaffold/model/module/spec/README.md) | Modified | [808-834](../../../src/hscaffold/model/module/spec/README.md#L808), [1032-1038](../../../src/hscaffold/model/module/spec/README.md#L1032) | +34 | −0 |
| [`src/hscaffold/model/module/spec/freshness/__init__.py`](../../../src/hscaffold/model/module/spec/freshness/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/freshness/enums.py`](../../../src/hscaffold/model/module/spec/freshness/enums.py) | Added | [1-70](../../../src/hscaffold/model/module/spec/freshness/enums.py#L1) | +70 | −0 |
| [`src/hscaffold/model/module/spec/freshness/finding/__init__.py`](../../../src/hscaffold/model/module/spec/freshness/finding/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/freshness/finding/exception/__init__.py`](../../../src/hscaffold/model/module/spec/freshness/finding/exception/__init__.py) | Added | [1-31](../../../src/hscaffold/model/module/spec/freshness/finding/exception/__init__.py#L1) | +31 | −0 |
| [`src/hscaffold/model/module/spec/freshness/finding/exception/freshness_finding_exceptions.py`](../../../src/hscaffold/model/module/spec/freshness/finding/exception/freshness_finding_exceptions.py) | Added | [1-51](../../../src/hscaffold/model/module/spec/freshness/finding/exception/freshness_finding_exceptions.py#L1) | +51 | −0 |
| [`src/hscaffold/model/module/spec/freshness/finding/finding.py`](../../../src/hscaffold/model/module/spec/freshness/finding/finding.py) | Added | [1-322](../../../src/hscaffold/model/module/spec/freshness/finding/finding.py#L1) | +322 | −0 |
| [`src/hscaffold/module/spec/README.md`](../../../src/hscaffold/module/spec/README.md) | Modified | [1312-1374](../../../src/hscaffold/module/spec/README.md#L1312), [1569-1582](../../../src/hscaffold/module/spec/README.md#L1569) | +77 | −0 |
| [`src/hscaffold/module/spec/freshness/__init__.py`](../../../src/hscaffold/module/spec/freshness/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/freshness/exception/__init__.py`](../../../src/hscaffold/module/spec/freshness/exception/__init__.py) | Added | [1-11](../../../src/hscaffold/module/spec/freshness/exception/__init__.py#L1) | +11 | −0 |
| [`src/hscaffold/module/spec/freshness/exception/spec_freshness_errors.py`](../../../src/hscaffold/module/spec/freshness/exception/spec_freshness_errors.py) | Added | [1-28](../../../src/hscaffold/module/spec/freshness/exception/spec_freshness_errors.py#L1) | +28 | −0 |
| [`src/hscaffold/module/spec/freshness/freshness.py`](../../../src/hscaffold/module/spec/freshness/freshness.py) | Added | [1-218](../../../src/hscaffold/module/spec/freshness/freshness.py#L1) | +218 | −0 |
| [`src/hscaffold/module/spec/freshness/mockup/__init__.py`](../../../src/hscaffold/module/spec/freshness/mockup/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/freshness/mockup/mockup.py`](../../../src/hscaffold/module/spec/freshness/mockup/mockup.py) | Added | [1-117](../../../src/hscaffold/module/spec/freshness/mockup/mockup.py#L1) | +117 | −0 |
| [`src/hscaffold/module/spec/freshness/orphan/__init__.py`](../../../src/hscaffold/module/spec/freshness/orphan/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/freshness/orphan/orphan.py`](../../../src/hscaffold/module/spec/freshness/orphan/orphan.py) | Added | [1-110](../../../src/hscaffold/module/spec/freshness/orphan/orphan.py#L1) | +110 | −0 |
| [`src/hscaffold/module/spec/freshness/report/__init__.py`](../../../src/hscaffold/module/spec/freshness/report/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/freshness/report/report.py`](../../../src/hscaffold/module/spec/freshness/report/report.py) | Added | [1-213](../../../src/hscaffold/module/spec/freshness/report/report.py#L1) | +213 | −0 |
| [`src/hscaffold/module/spec/freshness/scope/__init__.py`](../../../src/hscaffold/module/spec/freshness/scope/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/freshness/scope/scope.py`](../../../src/hscaffold/module/spec/freshness/scope/scope.py) | Added | [1-206](../../../src/hscaffold/module/spec/freshness/scope/scope.py#L1) | +206 | −0 |
| [`src/hscaffold/module/spec/freshness/screenshot/__init__.py`](../../../src/hscaffold/module/spec/freshness/screenshot/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/freshness/screenshot/screenshot.py`](../../../src/hscaffold/module/spec/freshness/screenshot/screenshot.py) | Added | [1-270](../../../src/hscaffold/module/spec/freshness/screenshot/screenshot.py#L1) | +270 | −0 |
| [`tests/command/spec/gui/test_check.py`](../../../tests/command/spec/gui/test_check.py) | Added | [1-123](../../../tests/command/spec/gui/test_check.py#L1) | +123 | −0 |
| [`tests/model/module/spec/freshness/finding/test_finding.py`](../../../tests/model/module/spec/freshness/finding/test_finding.py) | Added | [1-170](../../../tests/model/module/spec/freshness/finding/test_finding.py#L1) | +170 | −0 |
| [`tests/model/module/spec/freshness/test_enums.py`](../../../tests/model/module/spec/freshness/test_enums.py) | Added | [1-52](../../../tests/model/module/spec/freshness/test_enums.py#L1) | +52 | −0 |
| [`tests/module/spec/freshness/exception/test_spec_freshness_errors.py`](../../../tests/module/spec/freshness/exception/test_spec_freshness_errors.py) | Added | [1-41](../../../tests/module/spec/freshness/exception/test_spec_freshness_errors.py#L1) | +41 | −0 |
| [`tests/module/spec/freshness/freshness/conftest.py`](../../../tests/module/spec/freshness/freshness/conftest.py) | Added | [1-12](../../../tests/module/spec/freshness/freshness/conftest.py#L1) | +12 | −0 |
| [`tests/module/spec/freshness/freshness/helpers.py`](../../../tests/module/spec/freshness/freshness/helpers.py) | Added | [1-188](../../../tests/module/spec/freshness/freshness/helpers.py#L1) | +188 | −0 |
| [`tests/module/spec/freshness/freshness/test_clean.py`](../../../tests/module/spec/freshness/freshness/test_clean.py) | Added | [1-91](../../../tests/module/spec/freshness/freshness/test_clean.py#L1) | +91 | −0 |
| [`tests/module/spec/freshness/freshness/test_missing.py`](../../../tests/module/spec/freshness/freshness/test_missing.py) | Added | [1-110](../../../tests/module/spec/freshness/freshness/test_missing.py#L1) | +110 | −0 |
| [`tests/module/spec/freshness/freshness/test_partial.py`](../../../tests/module/spec/freshness/freshness/test_partial.py) | Added | [1-70](../../../tests/module/spec/freshness/freshness/test_partial.py#L1) | +70 | −0 |
| [`tests/module/spec/freshness/freshness/test_stale.py`](../../../tests/module/spec/freshness/freshness/test_stale.py) | Added | [1-55](../../../tests/module/spec/freshness/freshness/test_stale.py#L1) | +55 | −0 |
| [`tests/module/spec/freshness/mockup/test_mockup.py`](../../../tests/module/spec/freshness/mockup/test_mockup.py) | Added | [1-214](../../../tests/module/spec/freshness/mockup/test_mockup.py#L1) | +214 | −0 |
| [`tests/module/spec/freshness/orphan/test_orphan.py`](../../../tests/module/spec/freshness/orphan/test_orphan.py) | Added | [1-151](../../../tests/module/spec/freshness/orphan/test_orphan.py#L1) | +151 | −0 |
| [`tests/module/spec/freshness/report/test_report.py`](../../../tests/module/spec/freshness/report/test_report.py) | Added | [1-223](../../../tests/module/spec/freshness/report/test_report.py#L1) | +223 | −0 |
| [`tests/module/spec/freshness/scope/test_scope.py`](../../../tests/module/spec/freshness/scope/test_scope.py) | Added | [1-211](../../../tests/module/spec/freshness/scope/test_scope.py#L1) | +211 | −0 |
| [`tests/module/spec/freshness/screenshot/test_screenshot.py`](../../../tests/module/spec/freshness/screenshot/test_screenshot.py) | Added | [1-391](../../../tests/module/spec/freshness/screenshot/test_screenshot.py#L1) | +391 | −0 |
| **40 files** | | | **+3992** | **−1** |
<!-- /changes -->

- [`src/hscaffold/module/spec/freshness/freshness.py`](../../../src/hscaffold/module/spec/freshness/freshness.py): the new flow `SpecFreshness`; [`159-218`](../../../src/hscaffold/module/spec/freshness/freshness.py#L159-L218) is the run itself and [`118-153`](../../../src/hscaffold/module/spec/freshness/freshness.py#L118-L153) gathers the findings.
- [`src/hscaffold/module/spec/freshness/scope/scope.py`](../../../src/hscaffold/module/spec/freshness/scope/scope.py): validates the options ([`130-142`](../../../src/hscaffold/module/spec/freshness/scope/scope.py#L130-L142)), selects the pages ([`65-128`](../../../src/hscaffold/module/spec/freshness/scope/scope.py#L65-L128), [`152-188`](../../../src/hscaffold/module/spec/freshness/scope/scope.py#L152-L188)) and lists the changed files ([`190-206`](../../../src/hscaffold/module/spec/freshness/scope/scope.py#L190-L206)).
- [`src/hscaffold/module/spec/freshness/mockup/mockup.py`](../../../src/hscaffold/module/spec/freshness/mockup/mockup.py) and [`src/hscaffold/module/spec/freshness/screenshot/screenshot.py`](../../../src/hscaffold/module/spec/freshness/screenshot/screenshot.py): the two judges, one for mock-ups ([`88-117`](../../../src/hscaffold/module/spec/freshness/mockup/mockup.py#L88-L117)) and one for screenshots ([`120-163`](../../../src/hscaffold/module/spec/freshness/screenshot/screenshot.py#L120-L163), [`243-270`](../../../src/hscaffold/module/spec/freshness/screenshot/screenshot.py#L243-L270)).
- [`src/hscaffold/module/spec/freshness/orphan/orphan.py`](../../../src/hscaffold/module/spec/freshness/orphan/orphan.py): orphaned files as notes ([`83-110`](../../../src/hscaffold/module/spec/freshness/orphan/orphan.py#L83-L110)).
- [`src/hscaffold/module/spec/freshness/report/report.py`](../../../src/hscaffold/module/spec/freshness/report/report.py): the text and JSON report, the sort order and the message for a switched-off capability ([`96-135`](../../../src/hscaffold/module/spec/freshness/report/report.py#L96-L135), [`174-185`](../../../src/hscaffold/module/spec/freshness/report/report.py#L174-L185)).
- [`src/hscaffold/module/spec/freshness/exception/spec_freshness_errors.py`](../../../src/hscaffold/module/spec/freshness/exception/spec_freshness_errors.py): the error family; wrong options exit with the usage code ([`21-28`](../../../src/hscaffold/module/spec/freshness/exception/spec_freshness_errors.py#L21-L28)).
- [`src/hscaffold/module/spec/freshness/__init__.py`](../../../src/hscaffold/module/spec/freshness/__init__.py), [`src/hscaffold/module/spec/freshness/exception/__init__.py`](../../../src/hscaffold/module/spec/freshness/exception/__init__.py), [`src/hscaffold/module/spec/freshness/mockup/__init__.py`](../../../src/hscaffold/module/spec/freshness/mockup/__init__.py), [`src/hscaffold/module/spec/freshness/orphan/__init__.py`](../../../src/hscaffold/module/spec/freshness/orphan/__init__.py), [`src/hscaffold/module/spec/freshness/report/__init__.py`](../../../src/hscaffold/module/spec/freshness/report/__init__.py), [`src/hscaffold/module/spec/freshness/scope/__init__.py`](../../../src/hscaffold/module/spec/freshness/scope/__init__.py), [`src/hscaffold/module/spec/freshness/screenshot/__init__.py`](../../../src/hscaffold/module/spec/freshness/screenshot/__init__.py): the new packages and the re-export of the errors.
- [`src/hscaffold/model/module/spec/freshness/finding/finding.py`](../../../src/hscaffold/model/module/spec/freshness/finding/finding.py): the model of one finding, validated field by field; [`281-303`](../../../src/hscaffold/model/module/spec/freshness/finding/finding.py#L281-L303) refuses paths that are absolute or not written with slashes.
- [`src/hscaffold/model/module/spec/freshness/enums.py`](../../../src/hscaffold/model/module/spec/freshness/enums.py): the check, problem, report format and status enums ([`8-70`](../../../src/hscaffold/model/module/spec/freshness/enums.py#L8-L70)).
- [`src/hscaffold/model/module/spec/freshness/finding/exception/freshness_finding_exceptions.py`](../../../src/hscaffold/model/module/spec/freshness/finding/exception/freshness_finding_exceptions.py), [`src/hscaffold/model/module/spec/freshness/finding/exception/__init__.py`](../../../src/hscaffold/model/module/spec/freshness/finding/exception/__init__.py), [`src/hscaffold/model/module/spec/freshness/finding/__init__.py`](../../../src/hscaffold/model/module/spec/freshness/finding/__init__.py), [`src/hscaffold/model/module/spec/freshness/__init__.py`](../../../src/hscaffold/model/module/spec/freshness/__init__.py): the exceptions of the model and its packages.
- [`src/hscaffold/command/spec/gui/check.py`](../../../src/hscaffold/command/spec/gui/check.py): the new command class ([`72-103`](../../../src/hscaffold/command/spec/gui/check.py#L72-L103)).
- [`src/hscaffold/command/spec/mockups.py`](../../../src/hscaffold/command/spec/mockups.py): registers `check` in the `gui` group ([`71-82`](../../../src/hscaffold/command/spec/mockups.py#L71-L82)).
- [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md), [`src/hscaffold/module/spec/README.md`](../../../src/hscaffold/module/spec/README.md), [`src/hscaffold/model/module/spec/README.md`](../../../src/hscaffold/model/module/spec/README.md): document the command, the flow and the models.
- Tests: [`tests/command/spec/gui/test_check.py`](../../../tests/command/spec/gui/test_check.py) for the command; [`tests/model/module/spec/freshness/finding/test_finding.py`](../../../tests/model/module/spec/freshness/finding/test_finding.py) and [`tests/model/module/spec/freshness/test_enums.py`](../../../tests/model/module/spec/freshness/test_enums.py) for the models; [`tests/module/spec/freshness/mockup/test_mockup.py`](../../../tests/module/spec/freshness/mockup/test_mockup.py), [`tests/module/spec/freshness/screenshot/test_screenshot.py`](../../../tests/module/spec/freshness/screenshot/test_screenshot.py), [`tests/module/spec/freshness/orphan/test_orphan.py`](../../../tests/module/spec/freshness/orphan/test_orphan.py), [`tests/module/spec/freshness/report/test_report.py`](../../../tests/module/spec/freshness/report/test_report.py), [`tests/module/spec/freshness/scope/test_scope.py`](../../../tests/module/spec/freshness/scope/test_scope.py) and [`tests/module/spec/freshness/exception/test_spec_freshness_errors.py`](../../../tests/module/spec/freshness/exception/test_spec_freshness_errors.py) for the parts.
- The flow tests, with their shared [`tests/module/spec/freshness/freshness/conftest.py`](../../../tests/module/spec/freshness/freshness/conftest.py) and [`tests/module/spec/freshness/freshness/helpers.py`](../../../tests/module/spec/freshness/freshness/helpers.py): [`tests/module/spec/freshness/freshness/test_clean.py`](../../../tests/module/spec/freshness/freshness/test_clean.py), [`tests/module/spec/freshness/freshness/test_missing.py`](../../../tests/module/spec/freshness/freshness/test_missing.py), [`tests/module/spec/freshness/freshness/test_partial.py`](../../../tests/module/spec/freshness/freshness/test_partial.py) and [`tests/module/spec/freshness/freshness/test_stale.py`](../../../tests/module/spec/freshness/freshness/test_stale.py).

## 🧪 How to test it

The tests of the ticket, then the command on a project that declares a graphical interface.

```bash
uv run pytest tests/module/spec/freshness tests/command/spec/gui tests/model/module/spec/freshness -n 2
uv run hscaffold spec gui check
uv run hscaffold spec gui check --format json
uv run hscaffold spec gui check --changed --base develop
```

## 🧾 Evidence

- [Verdict of every check](tests-evidences/verdict.json): the checks passed, on the ticket's changes merged onto `origin/develop` ([onto develop](tests-evidences/onto-develop.txt)).
- [pytest](tests-evidences/pytest.txt): 33921 passed, 58 skipped.
- [ruff check](tests-evidences/ruff-check.txt): all checks passed.
- [ruff format](tests-evidences/ruff-format.txt): 37 files already formatted.
- [mypy](tests-evidences/mypy.txt): no issues in 5192 source files.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt): no folder goes over the limit.
- [Ticket references](tests-evidences/ticket-refs.txt) and [plan check](tests-evidences/plan-view.txt): nothing reported.
- [Planner facts](tests-evidences/planner-facts.md): the interfaces of the existing code the plan was built on.

## 🧐 Assumptions accepted

- The command name `hscaffold spec gui check` and its options are Proposed in UC-F10-05 and are taken as written: accepted, since TKT-8 says a Proposed name is used as written and recorded.
- Freshness is judged by fingerprints, not file times: accepted. UC-F10-05 and BR-F10-04 say so, and `test_a_copy_with_other_file_times_gives_the_same_result` proves it.
- `--fix` is not built: accepted. The roadmap row asks for a check only, and the code only reads.
- The 'waiting for confirmation' (WAIT) lines are left to P7: accepted, since the phase page puts BR-F10-05 there.
- Screenshot paths and `gui-manifest.json` are taken from E-F10-04, to be checked against T3.11: accepted and now settled. The check reuses `SpecScreenshots.screenshot_targets`, `screenshots_folder` and `ScreenshotManifestFile` from T3.11 instead of rebuilding them.
- Q13 is open, so a native desktop screenshot is a NOTE marked 'not captured', never a failure: accepted. This is the most cautious reading of S-F10-01, and `test_a_native_desktop_screen_is_only_a_note` covers it.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/spec/freshness/report/report.py`](../../../src/hscaffold/module/spec/freshness/report/report.py), [`tests/module/spec/freshness/report/test_report.py`](../../../tests/module/spec/freshness/report/test_report.py) | On a terminal, a narrowed check should print the header S-F10-01 gives for the Partial state ('Checking N screens the change touches'). Today it prints 'Checking N screens, M states' every time. A stale mock-up should also name the source that changed, not list all of its sources. Add a test for each. |
| [`src/hscaffold/module/spec/freshness/report/report.py`](../../../src/hscaffold/module/spec/freshness/report/report.py), [`tests/module/spec/freshness/report/test_report.py`](../../../tests/module/spec/freshness/report/test_report.py) | The terminal report prints one flat line per finding. The S-F10-01 mock-up groups the findings under a 'FAIL <screen> <title>' line per screen and ends with a 'Checks' count line. Plain mode is right as it is. The grouping is a Proposed item of the screen page, so this is polish only. |
| [`src/hscaffold/model/module/spec/freshness/finding/finding.py`](../../../src/hscaffold/model/module/spec/freshness/finding/finding.py) | The validators call instance helpers on the class (`cls._text(cls, value)  # type: ignore[call-arg,arg-type]`). Make `_text` and `_matching` `@staticmethod`s, or inline them, so the `type: ignore` comments can go. |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | In the layout tree, `screenshots.py` and `check.py` both use the last-entry branch `└──`: `screenshots.py` should use `├──`. The comment on `gui/` still says 'The screenshots sub-command of the gui group' and should now name both commands. The exit-code list leaves out the existing `modules.specs` false case, which exits 1, as the docstring of `SpecGuiCheckCommand.check` says. |
| [`src/hscaffold/module/spec/README.md`](../../../src/hscaffold/module/spec/README.md) | Step 1 says the graphical-interface switch is read first, but `SpecFreshness.check()` validates `--changed`/`--base` before it reads `harness.yaml`. Say so. Also put the `freshness/` tree entry in alphabetical order with its siblings. |
| [`docs/tickets/T3.12/TICKET.md`](TICKET.md) | TICKET.md puts the command in `command/spec/mockup_check.py`. It was built as [`src/hscaffold/command/spec/gui/check.py`](../../../src/hscaffold/command/spec/gui/check.py), next to [`src/hscaffold/command/spec/gui/screenshots.py`](../../../src/hscaffold/command/spec/gui/screenshots.py), which is the more consistent place. The choice is recorded in [IMPLEMENTATION.md](IMPLEMENTATION.md#d9). |
