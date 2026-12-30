# 🎫 T9.63: Lessons and document checks

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A project can record each gap of its harness with `hscaffold rule lesson add`, change it with `update` and list what is not closed with `list --open`.
- A lesson is closed only with its fix, a test file that exists and a rule that lists that test as a `test` enforcer. Otherwise the update exits 1 and the page stays as it was.
- `hscaffold rule check` now fails on a lessons page in another shape, a missing part, a repeated ID, a closed lesson without its proof, a heading without its icon, and a harness file that cites a lesson the page does not hold.
- Two parity rows of the bootstrap harness (the lessons record and the icons check) are now `carried`.

## 🏗️ How it works

1. **Setting:** `rules.lessons-file` says where the page is, [`docs/tickets/LESSONS.md`](../../../docs/tickets/LESSONS.md) by default (in this repository that path holds the bootstrap harness's page), and refuses unsafe paths, in [`src/hscaffold/model/core/config/rule/config.py:172-193`](../../../src/hscaffold/model/core/config/rule/config.py#L172-L193).
2. **Commands:** `rule` registers the `lesson` group in [`src/hscaffold/command/rule/rule.py:107`](../../../src/hscaffold/command/rule/rule.py#L107). The command class holds no logic and hands each call to the flow, in [`src/hscaffold/command/rule/lesson.py:75-86`](../../../src/hscaffold/command/rule/lesson.py#L75-L86).
3. **Add:** the flow refuses a missing or blank value, gives the lesson the highest number plus one and the day's date, and writes the page, in [`src/hscaffold/module/rule/lesson/lesson.py:95-139`](../../../src/hscaffold/module/rule/lesson/lesson.py#L95-L139).
4. **Update:** it finds the lesson by its number, merges the given values through the model and, when the new status is closed, asks for the proof. Gaps are printed and nothing is written, in [`src/hscaffold/module/rule/lesson/lesson.py:141-197`](../../../src/hscaffold/module/rule/lesson/lesson.py#L141-L197).
5. **List:** one line per lesson, `--open` leaving out only the closed ones, in [`src/hscaffold/module/rule/lesson/lesson.py:199-219`](../../../src/hscaffold/module/rule/lesson/lesson.py#L199-L219).
6. **Model:** each value is validated by a frozen model whose `ident` is `L-<nn>`, in [`src/hscaffold/model/module/rule/lesson/lesson.py:26`](../../../src/hscaffold/model/module/rule/lesson/lesson.py#L26).
7. **Page:** one class reads and writes it. The head comes from the template with its icons filled, then come a summary table and one section per lesson, sorted by number, in [`src/hscaffold/module/rule/lesson/page/page.py:367-391`](../../../src/hscaffold/module/rule/lesson/page/page.py#L367-L391). Reading scans every line and collects each fault of shape, in [`src/hscaffold/module/rule/lesson/page/page.py:285-350`](../../../src/hscaffold/module/rule/lesson/page/page.py#L285-L350); parsing raises on the first, in [`src/hscaffold/module/rule/lesson/page/page.py:416`](../../../src/hscaffold/module/rule/lesson/page/page.py#L416).
8. **Proof:** a closed lesson needs a fix, at least one test and one rule, each test to be a file, and each test to be listed by one of its rules in the registry, in [`src/hscaffold/module/rule/lesson/proof/proof.py:82-124`](../../../src/hscaffold/module/rule/lesson/proof/proof.py#L82-L124).
9. **Check of the page:** shape, then whether writing the parsed lessons again gives the same text, then icons, then proofs, in [`src/hscaffold/module/rule/lesson/check/check.py:80-102`](../../../src/hscaffold/module/rule/lesson/check/check.py#L80-L102).
10. **Citations:** the rule index, the rule pages folder and the Markdown files below a `skills` or `agents` folder are searched for `L-<n>`, and each unknown number is reported once per file, in [`src/hscaffold/module/rule/lesson/check/check.py:172-192`](../../../src/hscaffold/module/rule/lesson/check/check.py#L172-L192).
11. **Verdict:** `rule check` adds the lesson findings only when every rule is checked, in [`src/hscaffold/module/rule/check/check.py:576-578`](../../../src/hscaffold/module/rule/check/check.py#L576-L578), and prints one `Lesson ... FAIL` line for each, in [`src/hscaffold/module/rule/check/check.py:541-545`](../../../src/hscaffold/module/rule/check/check.py#L541-L545).
12. **Icons:** a heading outside a fenced block must start with an icon of the one list, in [`src/hscaffold/module/rule/icon/icon.py:60-94`](../../../src/hscaffold/module/rule/icon/icon.py#L60-L94).

```mermaid
flowchart LR
    cmd[RuleLessonCommand] --> log[LessonLog]
    log --> page[LessonPageFile]
    log --> proof[LessonProof]
    rc[RuleCheck] --> check[LessonCheck]
    check --> page
    check --> proof
    check --> icon[PageIconCheck]
    page --> file[(lessons page)]
    proof --> registry[(enforcement registry)]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`docs/manual/f07-rules-and-enforcement.md`](../../../docs/manual/f07-rules-and-enforcement.md) | Modified | [18-19](../../../docs/manual/f07-rules-and-enforcement.md#L18), [38](../../../docs/manual/f07-rules-and-enforcement.md#L38), [249-307](../../../docs/manual/f07-rules-and-enforcement.md#L249) | +62 | −1 |
| [`docs/technical/parity.md`](../../../docs/technical/parity.md) | Modified | [114](../../../docs/technical/parity.md#L114), [123](../../../docs/technical/parity.md#L123), [removed after 174](../../../docs/technical/parity.md#L174), [removed after 179](../../../docs/technical/parity.md#L179) | +2 | −4 |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [29-31](../../../src/hscaffold/command/README.md#L29), [955](../../../src/hscaffold/command/README.md#L955), [1100-1118](../../../src/hscaffold/command/README.md#L1100) | +23 | −1 |
| [`src/hscaffold/command/rule/lesson.py`](../../../src/hscaffold/command/rule/lesson.py) | Added | [1-145](../../../src/hscaffold/command/rule/lesson.py#L1) | +145 | −0 |
| [`src/hscaffold/command/rule/rule.py`](../../../src/hscaffold/command/rule/rule.py) | Modified | [14](../../../src/hscaffold/command/rule/rule.py#L14), [95](../../../src/hscaffold/command/rule/rule.py#L95), [107](../../../src/hscaffold/command/rule/rule.py#L107) | +3 | −1 |
| [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) | Modified | [120](../../../src/hscaffold/conf/README.md#L120), [310](../../../src/hscaffold/conf/README.md#L310) | +2 | −2 |
| [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) | Modified | [8387-8404](../../../src/hscaffold/conf/app.yaml#L8387) | +18 | −0 |
| [`src/hscaffold/conf/templates/rule/lesson-page.md`](../../../src/hscaffold/conf/templates/rule/lesson-page.md) | Added | [1-20](../../../src/hscaffold/conf/templates/rule/lesson-page.md#L1) | +20 | −0 |
| [`src/hscaffold/model/core/config/README.md`](../../../src/hscaffold/model/core/config/README.md) | Modified | [229](../../../src/hscaffold/model/core/config/README.md#L229), [818](../../../src/hscaffold/model/core/config/README.md#L818) | +2 | −0 |
| [`src/hscaffold/model/core/config/rule/config.py`](../../../src/hscaffold/model/core/config/rule/config.py) | Modified | [27](../../../src/hscaffold/model/core/config/rule/config.py#L27), [54](../../../src/hscaffold/model/core/config/rule/config.py#L54), [75](../../../src/hscaffold/model/core/config/rule/config.py#L75), [171-192](../../../src/hscaffold/model/core/config/rule/config.py#L171) | +25 | −0 |
| [`src/hscaffold/model/core/config/rule/exception/__init__.py`](../../../src/hscaffold/model/core/config/rule/exception/__init__.py) | Modified | [10](../../../src/hscaffold/model/core/config/rule/exception/__init__.py#L10), [25](../../../src/hscaffold/model/core/config/rule/exception/__init__.py#L25) | +2 | −0 |
| [`src/hscaffold/model/core/config/rule/exception/rules_config_exceptions.py`](../../../src/hscaffold/model/core/config/rule/exception/rules_config_exceptions.py) | Modified | [31-34](../../../src/hscaffold/model/core/config/rule/exception/rules_config_exceptions.py#L31) | +4 | −0 |
| [`src/hscaffold/model/module/rule/README.md`](../../../src/hscaffold/model/module/rule/README.md) | Modified | [536-560](../../../src/hscaffold/model/module/rule/README.md#L536), [738-741](../../../src/hscaffold/model/module/rule/README.md#L738) | +29 | −0 |
| [`src/hscaffold/model/module/rule/enums.py`](../../../src/hscaffold/model/module/rule/enums.py) | Modified | [79-85](../../../src/hscaffold/model/module/rule/enums.py#L79), [115-121](../../../src/hscaffold/model/module/rule/enums.py#L115) | +14 | −0 |
| [`src/hscaffold/model/module/rule/lesson/__init__.py`](../../../src/hscaffold/model/module/rule/lesson/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/rule/lesson/enums.py`](../../../src/hscaffold/model/module/rule/lesson/enums.py) | Added | [1-21](../../../src/hscaffold/model/module/rule/lesson/enums.py#L1) | +21 | −0 |
| [`src/hscaffold/model/module/rule/lesson/exception/__init__.py`](../../../src/hscaffold/model/module/rule/lesson/exception/__init__.py) | Added | [1-29](../../../src/hscaffold/model/module/rule/lesson/exception/__init__.py#L1) | +29 | −0 |
| [`src/hscaffold/model/module/rule/lesson/exception/lesson_exceptions.py`](../../../src/hscaffold/model/module/rule/lesson/exception/lesson_exceptions.py) | Added | [1-47](../../../src/hscaffold/model/module/rule/lesson/exception/lesson_exceptions.py#L1) | +47 | −0 |
| [`src/hscaffold/model/module/rule/lesson/lesson.py`](../../../src/hscaffold/model/module/rule/lesson/lesson.py) | Added | [1-269](../../../src/hscaffold/model/module/rule/lesson/lesson.py#L1) | +269 | −0 |
| [`src/hscaffold/module/rule/README.md`](../../../src/hscaffold/module/rule/README.md) | Modified | [37-40](../../../src/hscaffold/module/rule/README.md#L37), [195-203](../../../src/hscaffold/module/rule/README.md#L195), [818-849](../../../src/hscaffold/module/rule/README.md#L818), [905-914](../../../src/hscaffold/module/rule/README.md#L905) | +55 | −1 |
| [`src/hscaffold/module/rule/check/check.py`](../../../src/hscaffold/module/rule/check/check.py) | Modified | [27](../../../src/hscaffold/module/rule/check/check.py#L27), [49-51](../../../src/hscaffold/module/rule/check/check.py#L49), [65](../../../src/hscaffold/module/rule/check/check.py#L65), [72](../../../src/hscaffold/module/rule/check/check.py#L72), [109-118](../../../src/hscaffold/module/rule/check/check.py#L109), [135](../../../src/hscaffold/module/rule/check/check.py#L135), [151](../../../src/hscaffold/module/rule/check/check.py#L151), [163](../../../src/hscaffold/module/rule/check/check.py#L163), [541-545](../../../src/hscaffold/module/rule/check/check.py#L541), [553](../../../src/hscaffold/module/rule/check/check.py#L553), [578](../../../src/hscaffold/module/rule/check/check.py#L578) | +26 | −2 |
| [`src/hscaffold/module/rule/icon/__init__.py`](../../../src/hscaffold/module/rule/icon/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/rule/icon/icon.py`](../../../src/hscaffold/module/rule/icon/icon.py) | Added | [1-117](../../../src/hscaffold/module/rule/icon/icon.py#L1) | +117 | −0 |
| [`src/hscaffold/module/rule/lesson/__init__.py`](../../../src/hscaffold/module/rule/lesson/__init__.py) | Added | [1](../../../src/hscaffold/module/rule/lesson/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/rule/lesson/check/__init__.py`](../../../src/hscaffold/module/rule/lesson/check/__init__.py) | Added | [1](../../../src/hscaffold/module/rule/lesson/check/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/rule/lesson/check/check.py`](../../../src/hscaffold/module/rule/lesson/check/check.py) | Added | [1-222](../../../src/hscaffold/module/rule/lesson/check/check.py#L1) | +222 | −0 |
| [`src/hscaffold/module/rule/lesson/exception/__init__.py`](../../../src/hscaffold/module/rule/lesson/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/module/rule/lesson/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/module/rule/lesson/exception/rule_lesson_errors.py`](../../../src/hscaffold/module/rule/lesson/exception/rule_lesson_errors.py) | Added | [1-48](../../../src/hscaffold/module/rule/lesson/exception/rule_lesson_errors.py#L1) | +48 | −0 |
| [`src/hscaffold/module/rule/lesson/lesson.py`](../../../src/hscaffold/module/rule/lesson/lesson.py) | Added | [1-219](../../../src/hscaffold/module/rule/lesson/lesson.py#L1) | +219 | −0 |
| [`src/hscaffold/module/rule/lesson/page/__init__.py`](../../../src/hscaffold/module/rule/lesson/page/__init__.py) | Added | [1](../../../src/hscaffold/module/rule/lesson/page/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/rule/lesson/page/page.py`](../../../src/hscaffold/module/rule/lesson/page/page.py) | Added | [1-462](../../../src/hscaffold/module/rule/lesson/page/page.py#L1) | +462 | −0 |
| [`src/hscaffold/module/rule/lesson/proof/__init__.py`](../../../src/hscaffold/module/rule/lesson/proof/__init__.py) | Added | [1](../../../src/hscaffold/module/rule/lesson/proof/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/rule/lesson/proof/proof.py`](../../../src/hscaffold/module/rule/lesson/proof/proof.py) | Added | [1-124](../../../src/hscaffold/module/rule/lesson/proof/proof.py#L1) | +124 | −0 |
| [`tests/command/rule/lesson/conftest.py`](../../../tests/command/rule/lesson/conftest.py) | Added | [1-84](../../../tests/command/rule/lesson/conftest.py#L1) | +84 | −0 |
| [`tests/command/rule/lesson/test_add.py`](../../../tests/command/rule/lesson/test_add.py) | Added | [1-29](../../../tests/command/rule/lesson/test_add.py#L1) | +29 | −0 |
| [`tests/command/rule/lesson/test_catalog.py`](../../../tests/command/rule/lesson/test_catalog.py) | Added | [1-40](../../../tests/command/rule/lesson/test_catalog.py#L1) | +40 | −0 |
| [`tests/command/rule/lesson/test_list.py`](../../../tests/command/rule/lesson/test_list.py) | Added | [1-35](../../../tests/command/rule/lesson/test_list.py#L1) | +35 | −0 |
| [`tests/command/rule/lesson/test_update.py`](../../../tests/command/rule/lesson/test_update.py) | Added | [1-39](../../../tests/command/rule/lesson/test_update.py#L1) | +39 | −0 |
| [`tests/core/skill/catalog/test_catalog.py`](../../../tests/core/skill/catalog/test_catalog.py) | Modified | [41-48](../../../tests/core/skill/catalog/test_catalog.py#L41), [66](../../../tests/core/skill/catalog/test_catalog.py#L66) | +9 | −1 |
| [`tests/e2e/parity/doc/test_icon.py`](../../../tests/e2e/parity/doc/test_icon.py) | Modified | [12](../../../tests/e2e/parity/doc/test_icon.py#L12), [14](../../../tests/e2e/parity/doc/test_icon.py#L14), [55-56](../../../tests/e2e/parity/doc/test_icon.py#L55), [58-62](../../../tests/e2e/parity/doc/test_icon.py#L58), [removed after 50](../../../tests/e2e/parity/doc/test_icon.py#L50) | +9 | −3 |
| [`tests/e2e/parity/hook/test_enforcer.py`](../../../tests/e2e/parity/hook/test_enforcer.py) | Modified | [removed after 9](../../../tests/e2e/parity/hook/test_enforcer.py#L9), [removed after 96](../../../tests/e2e/parity/hook/test_enforcer.py#L96) | +0 | −2 |
| [`tests/model/core/config/rule/test_config.py`](../../../tests/model/core/config/rule/test_config.py) | Modified | [14](../../../tests/model/core/config/rule/test_config.py#L14), [36](../../../tests/model/core/config/rule/test_config.py#L36), [61](../../../tests/model/core/config/rule/test_config.py#L61), [74](../../../tests/model/core/config/rule/test_config.py#L74), [123-133](../../../tests/model/core/config/rule/test_config.py#L123), [138-171](../../../tests/model/core/config/rule/test_config.py#L138), [237](../../../tests/model/core/config/rule/test_config.py#L237), [257](../../../tests/model/core/config/rule/test_config.py#L257), [259](../../../tests/model/core/config/rule/test_config.py#L259) | +52 | −2 |
| [`tests/model/module/rule/lesson/test_enums.py`](../../../tests/model/module/rule/lesson/test_enums.py) | Added | [1-29](../../../tests/model/module/rule/lesson/test_enums.py#L1) | +29 | −0 |
| [`tests/model/module/rule/lesson/test_lesson.py`](../../../tests/model/module/rule/lesson/test_lesson.py) | Added | [1-225](../../../tests/model/module/rule/lesson/test_lesson.py#L1) | +225 | −0 |
| [`tests/model/module/rule/test_enums.py`](../../../tests/model/module/rule/test_enums.py) | Modified | [45-51](../../../tests/model/module/rule/test_enums.py#L45) | +7 | −0 |
| [`tests/module/rule/check/test_run.py`](../../../tests/module/rule/check/test_run.py) | Modified | [16](../../../tests/module/rule/check/test_run.py#L16), [203-255](../../../tests/module/rule/check/test_run.py#L203) | +54 | −0 |
| [`tests/module/rule/icon/test_icon.py`](../../../tests/module/rule/icon/test_icon.py) | Added | [1-112](../../../tests/module/rule/icon/test_icon.py#L1) | +112 | −0 |
| [`tests/module/rule/lesson/check/conftest.py`](../../../tests/module/rule/lesson/check/conftest.py) | Added | [1-72](../../../tests/module/rule/lesson/check/conftest.py#L1) | +72 | −0 |
| [`tests/module/rule/lesson/check/test_check.py`](../../../tests/module/rule/lesson/check/test_check.py) | Added | [1-211](../../../tests/module/rule/lesson/check/test_check.py#L1) | +211 | −0 |
| [`tests/module/rule/lesson/conftest.py`](../../../tests/module/rule/lesson/conftest.py) | Added | [1-60](../../../tests/module/rule/lesson/conftest.py#L1) | +60 | −0 |
| [`tests/module/rule/lesson/exception/test_rule_lesson_errors.py`](../../../tests/module/rule/lesson/exception/test_rule_lesson_errors.py) | Added | [1-47](../../../tests/module/rule/lesson/exception/test_rule_lesson_errors.py#L1) | +47 | −0 |
| [`tests/module/rule/lesson/page/helpers.py`](../../../tests/module/rule/lesson/page/helpers.py) | Added | [1-79](../../../tests/module/rule/lesson/page/helpers.py#L1) | +79 | −0 |
| [`tests/module/rule/lesson/page/test_parse.py`](../../../tests/module/rule/lesson/page/test_parse.py) | Added | [1-120](../../../tests/module/rule/lesson/page/test_parse.py#L1) | +120 | −0 |
| [`tests/module/rule/lesson/page/test_render.py`](../../../tests/module/rule/lesson/page/test_render.py) | Added | [1-162](../../../tests/module/rule/lesson/page/test_render.py#L1) | +162 | −0 |
| [`tests/module/rule/lesson/proof/test_proof.py`](../../../tests/module/rule/lesson/proof/test_proof.py) | Added | [1-116](../../../tests/module/rule/lesson/proof/test_proof.py#L1) | +116 | −0 |
| [`tests/module/rule/lesson/test_add.py`](../../../tests/module/rule/lesson/test_add.py) | Added | [1-139](../../../tests/module/rule/lesson/test_add.py#L1) | +139 | −0 |
| [`tests/module/rule/lesson/test_list.py`](../../../tests/module/rule/lesson/test_list.py) | Added | [1-79](../../../tests/module/rule/lesson/test_list.py#L1) | +79 | −0 |
| [`tests/module/rule/lesson/test_update.py`](../../../tests/module/rule/lesson/test_update.py) | Added | [1-135](../../../tests/module/rule/lesson/test_update.py#L1) | +135 | −0 |
| **58 files** | | | **+3953** | **−20** |
<!-- /changes -->

- [`docs/manual/f07-rules-and-enforcement.md`](../../../docs/manual/f07-rules-and-enforcement.md), lines [`18-19`](../../../docs/manual/f07-rules-and-enforcement.md#L18-L19), [`38`](../../../docs/manual/f07-rules-and-enforcement.md#L38), [`249-307`](../../../docs/manual/f07-rules-and-enforcement.md#L249-L307): the new group in the `rule --help` block and a section with the help of the three commands. The count in the first lines is a follow-up.
- [`docs/technical/parity.md`](../../../docs/technical/parity.md), lines [`114`](../../../docs/technical/parity.md#L114), [`123`](../../../docs/technical/parity.md#L123): the two rows move from `failing` to `carried`, and their two entries leave the list of gaps.
- [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md), lines [`29-31`](../../../src/hscaffold/command/README.md#L29-L31), [`946`](../../../src/hscaffold/command/README.md#L946), [`1089-1107`](../../../src/hscaffold/command/README.md#L1089-L1107): describes the sub-group and which class reads, proves and checks the page.
- [`src/hscaffold/command/rule/lesson.py`](../../../src/hscaffold/command/rule/lesson.py), lines [`16-62`](../../../src/hscaffold/command/rule/lesson.py#L16-L62), [`75-145`](../../../src/hscaffold/command/rule/lesson.py#L75-L145): new command class: the group with `add`, `update` and `list`.
- [`src/hscaffold/command/rule/rule.py`](../../../src/hscaffold/command/rule/rule.py), lines [`14`](../../../src/hscaffold/command/rule/rule.py#L14), [`107`](../../../src/hscaffold/command/rule/rule.py#L107): registers the group.
- [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md), lines [`120`](../../../src/hscaffold/conf/README.md#L120), [`296`](../../../src/hscaffold/conf/README.md#L296): the three catalogue entries and the new template.
- [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml), lines [`8387-8404`](../../../src/hscaffold/conf/app.yaml#L8387-L8404): `rule-lesson-add`, `-update` and `-list`, all `terminal` commands, so no skill is rendered for them.
- [`src/hscaffold/conf/templates/rule/lesson-page.md`](../../../src/hscaffold/conf/templates/rule/lesson-page.md), lines [`1-20`](../../../src/hscaffold/conf/templates/rule/lesson-page.md#L1-L20): the head of the page: title, how the page works and the table of the four statuses.
- [`src/hscaffold/model/core/config/README.md`](../../../src/hscaffold/model/core/config/README.md) and [`src/hscaffold/model/core/config/rule/config.py`](../../../src/hscaffold/model/core/config/rule/config.py), lines [`75`](../../../src/hscaffold/model/core/config/rule/config.py#L75), [`172-193`](../../../src/hscaffold/model/core/config/rule/config.py#L172-L193): the setting `lessons-file`, its validator and its exception, exported from the section's exception package.
- [`src/hscaffold/model/module/rule/enums.py`](../../../src/hscaffold/model/module/rule/enums.py), lines [`115-121`](../../../src/hscaffold/model/module/rule/enums.py#L115-L121): seven finding kinds, one for icons and six for lessons.
- [`src/hscaffold/model/module/rule/lesson/lesson.py`](../../../src/hscaffold/model/module/rule/lesson/lesson.py) and [`src/hscaffold/model/module/rule/lesson/enums.py`](../../../src/hscaffold/model/module/rule/lesson/enums.py), with the exceptions in [`src/hscaffold/model/module/rule/lesson/exception/lesson_exceptions.py`](../../../src/hscaffold/model/module/rule/lesson/exception/lesson_exceptions.py): the `Lesson` model, the four statuses and one exception per field. [`src/hscaffold/model/module/rule/README.md`](../../../src/hscaffold/model/module/rule/README.md) describes them.
- [`src/hscaffold/module/rule/check/check.py`](../../../src/hscaffold/module/rule/check/check.py), lines [`109-118`](../../../src/hscaffold/module/rule/check/check.py#L109-L118), [`163`](../../../src/hscaffold/module/rule/check/check.py#L163), [`541-545`](../../../src/hscaffold/module/rule/check/check.py#L541-L545), [`576-578`](../../../src/hscaffold/module/rule/check/check.py#L576-L578): wires `LessonCheck` in. A project with no rules now prints the failed line when lesson findings fail the run (line [`553`](../../../src/hscaffold/module/rule/check/check.py#L553)).
- [`src/hscaffold/module/rule/README.md`](../../../src/hscaffold/module/rule/README.md), lines [`37-40`](../../../src/hscaffold/module/rule/README.md#L37-L40), [`195-203`](../../../src/hscaffold/module/rule/README.md#L195-L203), [`818-849`](../../../src/hscaffold/module/rule/README.md#L818-L849), [`905-914`](../../../src/hscaffold/module/rule/README.md#L905-L914): the lessons page, the proof, the check, the icons check and their diagram.
- [`src/hscaffold/module/rule/icon/icon.py`](../../../src/hscaffold/module/rule/icon/icon.py), lines [`17-117`](../../../src/hscaffold/module/rule/icon/icon.py#L17-L117): new `PageIconCheck`: `findings` for one page, `inspect` for a folder (no command calls `inspect` yet).
- [`src/hscaffold/module/rule/lesson/check/check.py`](../../../src/hscaffold/module/rule/lesson/check/check.py), lines [`21-48`](../../../src/hscaffold/module/rule/lesson/check/check.py#L21-L48), [`80-102`](../../../src/hscaffold/module/rule/lesson/check/check.py#L80-L102), [`104-118`](../../../src/hscaffold/module/rule/lesson/check/check.py#L104-L118), [`144-222`](../../../src/hscaffold/module/rule/lesson/check/check.py#L144-L222): new `LessonCheck`: the page, a pruned walk of the citing folders and the citations.
- [`src/hscaffold/module/rule/lesson/lesson.py`](../../../src/hscaffold/module/rule/lesson/lesson.py), lines [`21-219`](../../../src/hscaffold/module/rule/lesson/lesson.py#L21-L219): new `LessonLog`, the flow behind the three commands.
- [`src/hscaffold/module/rule/lesson/page/page.py`](../../../src/hscaffold/module/rule/lesson/page/page.py), lines [`25-77`](../../../src/hscaffold/module/rule/lesson/page/page.py#L25-L77), [`285-350`](../../../src/hscaffold/module/rule/lesson/page/page.py#L285-L350), [`356-462`](../../../src/hscaffold/module/rule/lesson/page/page.py#L356-L462): new `LessonPageFile`: the only reader and writer of the page.
- [`src/hscaffold/module/rule/lesson/proof/proof.py`](../../../src/hscaffold/module/rule/lesson/proof/proof.py), lines [`49-76`](../../../src/hscaffold/module/rule/lesson/proof/proof.py#L49-L76), [`82-124`](../../../src/hscaffold/module/rule/lesson/proof/proof.py#L82-L124): new `LessonProof`: what a closed lesson lacks. A registry that cannot be read raises.
- [`src/hscaffold/module/rule/lesson/exception/rule_lesson_errors.py`](../../../src/hscaffold/module/rule/lesson/exception/rule_lesson_errors.py), lines [`11-48`](../../../src/hscaffold/module/rule/lesson/exception/rule_lesson_errors.py#L11-L48): four errors, a missing value and an unknown ID exiting with the usage code.
- Tests: new ones for the model, the page, the proof, the check, the flow, the icons check and the commands, under `tests/`; the parity tests [`tests/e2e/parity/doc/test_icon.py:51-62`](../../../tests/e2e/parity/doc/test_icon.py#L51-L62) and [`tests/e2e/parity/hook/test_enforcer.py:97-101`](../../../tests/e2e/parity/hook/test_enforcer.py#L97-L101) lose their `xfail` marks. The narrowed walk is pinned by [`tests/module/rule/lesson/check/test_check.py:164`](../../../tests/module/rule/lesson/check/test_check.py#L164) and [`tests/module/rule/lesson/check/test_check.py:173`](../../../tests/module/rule/lesson/check/test_check.py#L173).

## 🧪 How to test it

Run from the repository root.

```bash
uv run pytest tests/module/rule/lesson tests/module/rule/icon tests/command/rule/lesson -n 2
uv run pytest tests/e2e/parity/doc/test_icon.py tests/e2e/parity/hook/test_enforcer.py -n 2
uv run hscaffold rule lesson --help
uv run hscaffold rule check
```

The first two show the behaviour of the lessons and the carried parity rows, the third the three commands, and the last the check of a project's page and citations.

## 🧾 Evidence

- [Verdict](tests-evidences/verdict.json): passed.
- [pytest](tests-evidences/pytest.txt): 48660 passed, 60 skipped, 68 xfailed.
- [mypy](tests-evidences/mypy.txt): no issues in 7615 source files.
- [ruff check](tests-evidences/ruff-check.txt): all checks passed.
- [ruff format](tests-evidences/ruff-format.txt): passed.
- [Onto develop](tests-evidences/onto-develop.txt): the checks ran on the ticket's changes merged onto `origin/develop` at `d9b0487ce9e9`.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt): no folder goes over the limit with T9.67; the verdict records this check as skipped, no other ticket being open.
- [Ticket references](tests-evidences/ticket-refs.txt): passed.
- [Plan view](tests-evidences/plan-view.txt): passed.
- [Planner facts](tests-evidences/planner-facts.md): the facts given to the planner.

## 🧐 Assumptions accepted

- The citation check reads only the rule index, the rule pages folder and the Markdown files below a `skills` or `agents` folder. It now never enters the folders of tools, dependencies or builds. This is the conservative reading (TKT-8): the specifications do not say where a project keeps its harness, and third-party files are not the project's harness. The narrowing still needs the person's approval as a plan change (follow-up).
- The '(Proposed)' items of REQ-T07-12 (the command name, the default page path and `rules.lessons-file`) are built as written, as [`TICKET.md`](TICKET.md) records.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`docs/manual/f07-rules-and-enforcement.md`](../../../docs/manual/f07-rules-and-enforcement.md) | The `rule` group has five commands (`new`, `enforce`, `check`, `budget`, `add`) and two groups (`pack`, `lesson`), as the `rule --help` block just below shows and as `RuleCommand.register`'s docstring says. Write 'five commands and two groups'. Owning task: K18. |
| [`src/hscaffold/module/rule/lesson/check/check.py`](../../../src/hscaffold/module/rule/lesson/check/check.py) | `_cited` skips a file that is not UTF-8 text, but `TextFile.read` has already logged it at ERROR. A binary file under `skills/` or `agents/` therefore logs a false error on every check. Test for UTF-8 before reading, or read the bytes and decode them in the check. Owning task: K13. |
| [`src/hscaffold/module/rule/icon/icon.py`](../../../src/hscaffold/module/rule/icon/icon.py) | No command calls `PageIconCheck.inspect`: today the icons check runs only on the lessons page. Record in [IMPLEMENTATION.md](IMPLEMENTATION.md) that the check of the other generated documents (specification and ticket pages) is left for a later ticket, or wire it into a check command once the specifications name one. Owning task: K10. |
| [`tests/module/rule/lesson/test_list.py`](../../../tests/module/rule/lesson/test_list.py) | Criterion 7 is shown only indirectly, by a project with no page whose list and read create no file. A test that runs the install flow on a project with no lesson and asserts that no lessons page exists would prove it directly. Owning task: K06. |
| [PLAN.md](PLAN.md), [IMPLEMENTATION.md](IMPLEMENTATION.md) | The fix narrows what K13 pinned. The plan's K13 brief and interface still say 'every *.md file below root with a path segment in CITING_FOLDERS. Nothing below .git is read', and the citation assumption at [`PLAN.md:62`](PLAN.md#L62) (given as line 60 by the review) still says 'anywhere in the project ... walks the files with pathlib'. `LessonCheck._documents` now prunes `SKIPPED_FOLDERS` with `os.walk`. Have the person approve the narrowing at the code review (TKT-18), and record it as a decision in [IMPLEMENTATION.md](IMPLEMENTATION.md). Owning task: K13. |
| [`src/hscaffold/module/rule/lesson/check/check.py`](../../../src/hscaffold/module/rule/lesson/check/check.py), [`tests/module/rule/lesson/check/test_check.py`](../../../tests/module/rule/lesson/check/test_check.py) | `_documents` never prunes the folders directly below a citing folder, so `skills/.git`, `skills/node_modules` or `agents/.venv` would still be walked and read. Consider exempting only real skill or agent names, and still pruning the Git folder, `.venv`, `venv`, `node_modules`, `site-packages` and `__pycache__` there, with a test. Owning task: K13. |
| [`src/hscaffold/module/rule/README.md`](../../../src/hscaffold/module/rule/README.md) | 'at least one of the rules it names to list each of those tests' can be read as one rule listing every test. `LessonProof` accepts each test listed by any one of the lesson's rules. Reword as 'each of those tests to be listed by at least one of the rules it names'. Owning task: K17. |
