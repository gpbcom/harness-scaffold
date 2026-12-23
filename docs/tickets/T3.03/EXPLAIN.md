# 🎫 T3.03: Hooks that format and check edited files, per language pack

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Adds the command `hscaffold hook <name>` with two hooks, `format-edited` and `check-touched`.
- `format-edited` formats only the edited file, with the formatter of the pack whose pattern matches it. A missing tool, a failure or a timeout is a message and an exit 0.
- `check-touched` runs the light checks of the layers a worker changed, sends failures back to the worker, and lets it go after the allowed fix rounds.
- Each language pack (Python, TypeScript) declares its formatters and checks as data.

## 🏗️ How it works

1. **Command:** `hscaffold hook` is registered in [`src/hscaffold/command/hscaffold.py:110`](../../../src/hscaffold/command/hscaffold.py#L110). [`src/hscaffold/command/hook/hook.py:57`](../../../src/hscaffold/command/hook/hook.py#L57) takes the name as a `HookName` enum and calls `HookFlow.answer` with no logic of its own.
2. **Flow:** [`src/hscaffold/module/rule/hook/flow.py:113`](../../../src/hscaffold/module/rule/hook/flow.py#L113) lists hooks, refuses an unknown name, reads the event, loads the `rules.hooks` settings, runs the hook with `asyncio.run` at [line 149](../../../src/hscaffold/module/rule/hook/flow.py#L149), prints the messages to stderr and maps the verdict to an exit code (allow 0, otherwise 2).
3. **Event:** [`src/hscaffold/module/rule/hook/event/reader.py:83`](../../../src/hscaffold/module/rule/hook/event/reader.py#L83) turns the tool's JSON into a `HookEvent` ([`src/hscaffold/model/rule/hook/event/event.py:21`](../../../src/hscaffold/model/rule/hook/event/event.py#L21)). An unreadable event makes the hook do nothing.
4. **Hook sets:** [`src/hscaffold/module/rule/hook/set/file.py:127`](../../../src/hscaffold/module/rule/hook/set/file.py#L127) reads the `hook-set.yaml` of every installed pack ([Python](../../../src/hscaffold/pack/python/hook/hook-set.yaml), [TypeScript](../../../src/hscaffold/pack/typescript/hook/hook-set.yaml)), skipping a pack it cannot read.
5. **Format:** [`src/hscaffold/module/rule/hook/format/edited.py:147`](../../../src/hscaffold/module/rule/hook/format/edited.py#L147) returns at once when formatting is off, reads the sets once, then calls [`_format_one`](../../../src/hscaffold/module/rule/hook/format/edited.py#L103) for each path: match the pattern, check the needs, run the formatter with a timeout, and restore the file on a failure or timeout.
6. **Worktree:** [`src/hscaffold/module/rule/hook/check/change.py:38`](../../../src/hscaffold/module/rule/hook/check/change.py#L38) asks Git once whether the folder is a linked worktree; [line 63](../../../src/hscaffold/module/rule/hook/check/change.py#L63) lists the changed files from `status --porcelain -z`.
7. **Check:** [`src/hscaffold/module/rule/hook/check/touched.py:184`](../../../src/hscaffold/module/rule/hook/check/touched.py#L184) matches each check's pattern against the changed files, skips a check whose need is missing ([line 102](../../../src/hscaffold/module/rule/hook/check/touched.py#L102)) and runs the rest ([line 148](../../../src/hscaffold/module/rule/hook/check/touched.py#L148)).
8. **Fix rounds:** [`src/hscaffold/module/rule/hook/check/touched.py:121`](../../../src/hscaffold/module/rule/hook/check/touched.py#L121) builds the verdict with the counter of [`src/hscaffold/module/rule/hook/check/round.py:53`](../../../src/hscaffold/module/rule/hook/check/round.py#L53): a report while rounds are left, then an allow with a note.

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [30-32](../../../src/hscaffold/command/README.md#L30), [78](../../../src/hscaffold/command/README.md#L78), [107-110](../../../src/hscaffold/command/README.md#L107), [139-142](../../../src/hscaffold/command/README.md#L139), [346-348](../../../src/hscaffold/command/README.md#L346), [377-379](../../../src/hscaffold/command/README.md#L377), [382-392](../../../src/hscaffold/command/README.md#L382) | +29 | −2 |
| [`src/hscaffold/command/hook/__init__.py`](../../../src/hscaffold/command/hook/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/command/hook/hook.py`](../../../src/hscaffold/command/hook/hook.py) | Added | [1-75](../../../src/hscaffold/command/hook/hook.py#L1) | +75 | −0 |
| [`src/hscaffold/command/hscaffold.py`](../../../src/hscaffold/command/hscaffold.py) | Modified | [14](../../../src/hscaffold/command/hscaffold.py#L14), [89](../../../src/hscaffold/command/hscaffold.py#L89), [110](../../../src/hscaffold/command/hscaffold.py#L110) | +3 | −1 |
| [`src/hscaffold/model/config/README.md`](../../../src/hscaffold/model/config/README.md) | Modified | [21-23](../../../src/hscaffold/model/config/README.md#L21), [54](../../../src/hscaffold/model/config/README.md#L54), [100-104](../../../src/hscaffold/model/config/README.md#L100), [149-151](../../../src/hscaffold/model/config/README.md#L149), [203-207](../../../src/hscaffold/model/config/README.md#L203), [224-225](../../../src/hscaffold/model/config/README.md#L224), [262-266](../../../src/hscaffold/model/config/README.md#L262), [324-326](../../../src/hscaffold/model/config/README.md#L324) | +27 | −2 |
| [`src/hscaffold/model/config/rule/config.py`](../../../src/hscaffold/model/config/rule/config.py) | Modified | [5](../../../src/hscaffold/model/config/rule/config.py#L5), [13](../../../src/hscaffold/model/config/rule/config.py#L13), [20](../../../src/hscaffold/model/config/rule/config.py#L20), [38](../../../src/hscaffold/model/config/rule/config.py#L38), [52](../../../src/hscaffold/model/config/rule/config.py#L52), [167-188](../../../src/hscaffold/model/config/rule/config.py#L167) | +27 | −1 |
| [`src/hscaffold/model/config/rule/exception/__init__.py`](../../../src/hscaffold/model/config/rule/exception/__init__.py) | Modified | [5](../../../src/hscaffold/model/config/rule/exception/__init__.py#L5), [15](../../../src/hscaffold/model/config/rule/exception/__init__.py#L15) | +2 | −0 |
| [`src/hscaffold/model/config/rule/exception/rules_config_exceptions.py`](../../../src/hscaffold/model/config/rule/exception/rules_config_exceptions.py) | Modified | [11-14](../../../src/hscaffold/model/config/rule/exception/rules_config_exceptions.py#L11) | +4 | −0 |
| [`src/hscaffold/model/config/rule/hook/__init__.py`](../../../src/hscaffold/model/config/rule/hook/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/config/rule/hook/config.py`](../../../src/hscaffold/model/config/rule/hook/config.py) | Added | [1-99](../../../src/hscaffold/model/config/rule/hook/config.py#L1) | +99 | −0 |
| [`src/hscaffold/model/config/rule/hook/exception/__init__.py`](../../../src/hscaffold/model/config/rule/hook/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/config/rule/hook/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/config/rule/hook/exception/rule_hooks_config_exceptions.py`](../../../src/hscaffold/model/config/rule/hook/exception/rule_hooks_config_exceptions.py) | Added | [1-20](../../../src/hscaffold/model/config/rule/hook/exception/rule_hooks_config_exceptions.py#L1) | +20 | −0 |
| [`src/hscaffold/model/language/pack/hook/__init__.py`](../../../src/hscaffold/model/language/pack/hook/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/language/pack/hook/check/__init__.py`](../../../src/hscaffold/model/language/pack/hook/check/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/language/pack/hook/check/check.py`](../../../src/hscaffold/model/language/pack/hook/check/check.py) | Added | [1-157](../../../src/hscaffold/model/language/pack/hook/check/check.py#L1) | +157 | −0 |
| [`src/hscaffold/model/language/pack/hook/check/exception/__init__.py`](../../../src/hscaffold/model/language/pack/hook/check/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/language/pack/hook/check/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/language/pack/hook/check/exception/hook_check_exceptions.py`](../../../src/hscaffold/model/language/pack/hook/check/exception/hook_check_exceptions.py) | Added | [1-27](../../../src/hscaffold/model/language/pack/hook/check/exception/hook_check_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/model/language/pack/hook/formatter/__init__.py`](../../../src/hscaffold/model/language/pack/hook/formatter/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/language/pack/hook/formatter/exception/__init__.py`](../../../src/hscaffold/model/language/pack/hook/formatter/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/language/pack/hook/formatter/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/language/pack/hook/formatter/exception/hook_formatter_exceptions.py`](../../../src/hscaffold/model/language/pack/hook/formatter/exception/hook_formatter_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/language/pack/hook/formatter/exception/hook_formatter_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/language/pack/hook/formatter/formatter.py`](../../../src/hscaffold/model/language/pack/hook/formatter/formatter.py) | Added | [1-138](../../../src/hscaffold/model/language/pack/hook/formatter/formatter.py#L1) | +138 | −0 |
| [`src/hscaffold/model/language/pack/hook/set/__init__.py`](../../../src/hscaffold/model/language/pack/hook/set/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/language/pack/hook/set/exception/__init__.py`](../../../src/hscaffold/model/language/pack/hook/set/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/language/pack/hook/set/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/language/pack/hook/set/exception/hook_set_exceptions.py`](../../../src/hscaffold/model/language/pack/hook/set/exception/hook_set_exceptions.py) | Added | [1-19](../../../src/hscaffold/model/language/pack/hook/set/exception/hook_set_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/model/language/pack/hook/set/set.py`](../../../src/hscaffold/model/language/pack/hook/set/set.py) | Added | [1-99](../../../src/hscaffold/model/language/pack/hook/set/set.py#L1) | +99 | −0 |
| [`src/hscaffold/model/rule/README.md`](../../../src/hscaffold/model/rule/README.md) | Modified | [22-23](../../../src/hscaffold/model/rule/README.md#L22), [55](../../../src/hscaffold/model/rule/README.md#L55), [59-60](../../../src/hscaffold/model/rule/README.md#L59), [72-73](../../../src/hscaffold/model/rule/README.md#L72), [114-119](../../../src/hscaffold/model/rule/README.md#L114), [202-223](../../../src/hscaffold/model/rule/README.md#L202), [232-233](../../../src/hscaffold/model/rule/README.md#L232), [274-279](../../../src/hscaffold/model/rule/README.md#L274), [323-328](../../../src/hscaffold/model/rule/README.md#L323) | +49 | −3 |
| [`src/hscaffold/model/rule/hook/__init__.py`](../../../src/hscaffold/model/rule/hook/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/rule/hook/decision/__init__.py`](../../../src/hscaffold/model/rule/hook/decision/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/rule/hook/decision/decision.py`](../../../src/hscaffold/model/rule/hook/decision/decision.py) | Added | [1-80](../../../src/hscaffold/model/rule/hook/decision/decision.py#L1) | +80 | −0 |
| [`src/hscaffold/model/rule/hook/decision/exception/__init__.py`](../../../src/hscaffold/model/rule/hook/decision/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/model/rule/hook/decision/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/model/rule/hook/decision/exception/hook_decision_exceptions.py`](../../../src/hscaffold/model/rule/hook/decision/exception/hook_decision_exceptions.py) | Added | [1-15](../../../src/hscaffold/model/rule/hook/decision/exception/hook_decision_exceptions.py#L1) | +15 | −0 |
| [`src/hscaffold/model/rule/hook/enums.py`](../../../src/hscaffold/model/rule/hook/enums.py) | Added | [1-32](../../../src/hscaffold/model/rule/hook/enums.py#L1) | +32 | −0 |
| [`src/hscaffold/model/rule/hook/event/__init__.py`](../../../src/hscaffold/model/rule/hook/event/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/rule/hook/event/event.py`](../../../src/hscaffold/model/rule/hook/event/event.py) | Added | [1-141](../../../src/hscaffold/model/rule/hook/event/event.py#L1) | +141 | −0 |
| [`src/hscaffold/model/rule/hook/event/exception/__init__.py`](../../../src/hscaffold/model/rule/hook/event/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/rule/hook/event/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/rule/hook/event/exception/hook_event_exceptions.py`](../../../src/hscaffold/model/rule/hook/event/exception/hook_event_exceptions.py) | Added | [1-27](../../../src/hscaffold/model/rule/hook/event/exception/hook_event_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/module/rule/README.md`](../../../src/hscaffold/module/rule/README.md) | Modified | [22-25](../../../src/hscaffold/module/rule/README.md#L22), [61-64](../../../src/hscaffold/module/rule/README.md#L61), [87-95](../../../src/hscaffold/module/rule/README.md#L87), [175-239](../../../src/hscaffold/module/rule/README.md#L175), [246-249](../../../src/hscaffold/module/rule/README.md#L246), [265-266](../../../src/hscaffold/module/rule/README.md#L265), [287-299](../../../src/hscaffold/module/rule/README.md#L287), [322-331](../../../src/hscaffold/module/rule/README.md#L322) | +111 | −6 |
| [`src/hscaffold/module/rule/exception/__init__.py`](../../../src/hscaffold/module/rule/exception/__init__.py) | Modified | [3-8](../../../src/hscaffold/module/rule/exception/__init__.py#L3), [27-30](../../../src/hscaffold/module/rule/exception/__init__.py#L27) | +10 | −0 |
| [`src/hscaffold/module/rule/exception/hook_errors.py`](../../../src/hscaffold/module/rule/exception/hook_errors.py) | Added | [1-48](../../../src/hscaffold/module/rule/exception/hook_errors.py#L1) | +48 | −0 |
| [`src/hscaffold/module/rule/hook/__init__.py`](../../../src/hscaffold/module/rule/hook/__init__.py) | Added | [1](../../../src/hscaffold/module/rule/hook/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/rule/hook/check/__init__.py`](../../../src/hscaffold/module/rule/hook/check/__init__.py) | Added | [1](../../../src/hscaffold/module/rule/hook/check/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/rule/hook/check/change.py`](../../../src/hscaffold/module/rule/hook/check/change.py) | Added | [1-92](../../../src/hscaffold/module/rule/hook/check/change.py#L1) | +92 | −0 |
| [`src/hscaffold/module/rule/hook/check/round.py`](../../../src/hscaffold/module/rule/hook/check/round.py) | Added | [1-74](../../../src/hscaffold/module/rule/hook/check/round.py#L1) | +74 | −0 |
| [`src/hscaffold/module/rule/hook/check/touched.py`](../../../src/hscaffold/module/rule/hook/check/touched.py) | Added | [1-223](../../../src/hscaffold/module/rule/hook/check/touched.py#L1) | +223 | −0 |
| [`src/hscaffold/module/rule/hook/event/__init__.py`](../../../src/hscaffold/module/rule/hook/event/__init__.py) | Added | [1](../../../src/hscaffold/module/rule/hook/event/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/rule/hook/event/reader.py`](../../../src/hscaffold/module/rule/hook/event/reader.py) | Added | [1-117](../../../src/hscaffold/module/rule/hook/event/reader.py#L1) | +117 | −0 |
| [`src/hscaffold/module/rule/hook/flow.py`](../../../src/hscaffold/module/rule/hook/flow.py) | Added | [1-155](../../../src/hscaffold/module/rule/hook/flow.py#L1) | +155 | −0 |
| [`src/hscaffold/module/rule/hook/format/__init__.py`](../../../src/hscaffold/module/rule/hook/format/__init__.py) | Added | [1](../../../src/hscaffold/module/rule/hook/format/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/rule/hook/format/edited.py`](../../../src/hscaffold/module/rule/hook/format/edited.py) | Added | [1-168](../../../src/hscaffold/module/rule/hook/format/edited.py#L1) | +168 | −0 |
| [`src/hscaffold/module/rule/hook/hook.py`](../../../src/hscaffold/module/rule/hook/hook.py) | Added | [1-51](../../../src/hscaffold/module/rule/hook/hook.py#L1) | +51 | −0 |
| [`src/hscaffold/module/rule/hook/set/__init__.py`](../../../src/hscaffold/module/rule/hook/set/__init__.py) | Added | [1](../../../src/hscaffold/module/rule/hook/set/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/rule/hook/set/file.py`](../../../src/hscaffold/module/rule/hook/set/file.py) | Added | [1-144](../../../src/hscaffold/module/rule/hook/set/file.py#L1) | +144 | −0 |
| [`src/hscaffold/orchestrator/journal/recorder.py`](../../../src/hscaffold/orchestrator/journal/recorder.py) | Modified | [43-44](../../../src/hscaffold/orchestrator/journal/recorder.py#L43) | +2 | −1 |
| [`src/hscaffold/pack/README.md`](../../../src/hscaffold/pack/README.md) | Modified | [1-3](../../../src/hscaffold/pack/README.md#L1), [5-9](../../../src/hscaffold/pack/README.md#L5), [11-164](../../../src/hscaffold/pack/README.md#L11) | +162 | −3 |
| [`src/hscaffold/pack/python/README.md`](../../../src/hscaffold/pack/python/README.md) | Modified | [33](../../../src/hscaffold/pack/python/README.md#L33), [56-59](../../../src/hscaffold/pack/python/README.md#L56), [76-82](../../../src/hscaffold/pack/python/README.md#L76), [96](../../../src/hscaffold/pack/python/README.md#L96), [220-252](../../../src/hscaffold/pack/python/README.md#L220), [275-276](../../../src/hscaffold/pack/python/README.md#L275) | +48 | −0 |
| [`src/hscaffold/pack/python/hook/hook-set.yaml`](../../../src/hscaffold/pack/python/hook/hook-set.yaml) | Added | [1-27](../../../src/hscaffold/pack/python/hook/hook-set.yaml#L1) | +27 | −0 |
| [`src/hscaffold/pack/typescript/README.md`](../../../src/hscaffold/pack/typescript/README.md) | Modified | [36](../../../src/hscaffold/pack/typescript/README.md#L36), [69-72](../../../src/hscaffold/pack/typescript/README.md#L69), [157](../../../src/hscaffold/pack/typescript/README.md#L157), [204-233](../../../src/hscaffold/pack/typescript/README.md#L204), [255-256](../../../src/hscaffold/pack/typescript/README.md#L255) | +38 | −0 |
| [`src/hscaffold/pack/typescript/hook/hook-set.yaml`](../../../src/hscaffold/pack/typescript/hook/hook-set.yaml) | Added | [1-22](../../../src/hscaffold/pack/typescript/hook/hook-set.yaml#L1) | +22 | −0 |
| [`tests/command/hook/test_hook.py`](../../../tests/command/hook/test_hook.py) | Added | [1-86](../../../tests/command/hook/test_hook.py#L1) | +86 | −0 |
| [`tests/command/test_hscaffold.py`](../../../tests/command/test_hscaffold.py) | Modified | [66-70](../../../tests/command/test_hscaffold.py#L66) | +5 | −0 |
| [`tests/model/config/rule/hook/test_config.py`](../../../tests/model/config/rule/hook/test_config.py) | Added | [1-99](../../../tests/model/config/rule/hook/test_config.py#L1) | +99 | −0 |
| [`tests/model/config/rule/test_config.py`](../../../tests/model/config/rule/test_config.py) | Modified | [17](../../../tests/model/config/rule/test_config.py#L17), [24](../../../tests/model/config/rule/test_config.py#L24), [34-37](../../../tests/model/config/rule/test_config.py#L34), [54](../../../tests/model/config/rule/test_config.py#L54), [65-81](../../../tests/model/config/rule/test_config.py#L65), [92-94](../../../tests/model/config/rule/test_config.py#L92), [175-176](../../../tests/model/config/rule/test_config.py#L175) | +29 | −2 |
| [`tests/model/language/pack/hook/check/test_check.py`](../../../tests/model/language/pack/hook/check/test_check.py) | Added | [1-119](../../../tests/model/language/pack/hook/check/test_check.py#L1) | +119 | −0 |
| [`tests/model/language/pack/hook/formatter/test_formatter.py`](../../../tests/model/language/pack/hook/formatter/test_formatter.py) | Added | [1-113](../../../tests/model/language/pack/hook/formatter/test_formatter.py#L1) | +113 | −0 |
| [`tests/model/language/pack/hook/set/test_set.py`](../../../tests/model/language/pack/hook/set/test_set.py) | Added | [1-84](../../../tests/model/language/pack/hook/set/test_set.py#L1) | +84 | −0 |
| [`tests/model/rule/hook/decision/test_decision.py`](../../../tests/model/rule/hook/decision/test_decision.py) | Added | [1-70](../../../tests/model/rule/hook/decision/test_decision.py#L1) | +70 | −0 |
| [`tests/model/rule/hook/event/test_event.py`](../../../tests/model/rule/hook/event/test_event.py) | Added | [1-110](../../../tests/model/rule/hook/event/test_event.py#L1) | +110 | −0 |
| [`tests/model/rule/hook/test_enums.py`](../../../tests/model/rule/hook/test_enums.py) | Added | [1-30](../../../tests/model/rule/hook/test_enums.py#L1) | +30 | −0 |
| [`tests/module/rule/exception/test_hook_errors.py`](../../../tests/module/rule/exception/test_hook_errors.py) | Added | [1-40](../../../tests/module/rule/exception/test_hook_errors.py#L1) | +40 | −0 |
| [`tests/module/rule/hook/check/helpers.py`](../../../tests/module/rule/hook/check/helpers.py) | Added | [1-73](../../../tests/module/rule/hook/check/helpers.py#L1) | +73 | −0 |
| [`tests/module/rule/hook/check/test_change.py`](../../../tests/module/rule/hook/check/test_change.py) | Added | [1-51](../../../tests/module/rule/hook/check/test_change.py#L1) | +51 | −0 |
| [`tests/module/rule/hook/check/test_round.py`](../../../tests/module/rule/hook/check/test_round.py) | Added | [1-44](../../../tests/module/rule/hook/check/test_round.py#L1) | +44 | −0 |
| [`tests/module/rule/hook/check/test_touched.py`](../../../tests/module/rule/hook/check/test_touched.py) | Added | [1-165](../../../tests/module/rule/hook/check/test_touched.py#L1) | +165 | −0 |
| [`tests/module/rule/hook/event/test_reader.py`](../../../tests/module/rule/hook/event/test_reader.py) | Added | [1-104](../../../tests/module/rule/hook/event/test_reader.py#L1) | +104 | −0 |
| [`tests/module/rule/hook/format/helpers.py`](../../../tests/module/rule/hook/format/helpers.py) | Added | [1-45](../../../tests/module/rule/hook/format/helpers.py#L1) | +45 | −0 |
| [`tests/module/rule/hook/format/test_edited.py`](../../../tests/module/rule/hook/format/test_edited.py) | Added | [1-174](../../../tests/module/rule/hook/format/test_edited.py#L1) | +174 | −0 |
| [`tests/module/rule/hook/set/test_file.py`](../../../tests/module/rule/hook/set/test_file.py) | Added | [1-109](../../../tests/module/rule/hook/set/test_file.py#L1) | +109 | −0 |
| [`tests/module/rule/hook/stand_in_hook.py`](../../../tests/module/rule/hook/stand_in_hook.py) | Added | [1-50](../../../tests/module/rule/hook/stand_in_hook.py#L1) | +50 | −0 |
| [`tests/module/rule/hook/test_flow.py`](../../../tests/module/rule/hook/test_flow.py) | Added | [1-124](../../../tests/module/rule/hook/test_flow.py#L1) | +124 | −0 |
| [`tests/pack/python/hook/test_set.py`](../../../tests/pack/python/hook/test_set.py) | Added | [1-99](../../../tests/pack/python/hook/test_set.py#L1) | +99 | −0 |
| [`tests/pack/typescript/hook/test_set.py`](../../../tests/pack/typescript/hook/test_set.py) | Added | [1-90](../../../tests/pack/typescript/hook/test_set.py#L1) | +90 | −0 |
| **81 files** | | | **+4601** | **−21** |
<!-- /changes -->

- Command: [`src/hscaffold/command/hook/hook.py`](../../../src/hscaffold/command/hook/hook.py) (new) and [`src/hscaffold/command/hscaffold.py:110`](../../../src/hscaffold/command/hscaffold.py#L110) register the command; [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) documents it.
- Models: [`src/hscaffold/model/rule/hook/`](../../../src/hscaffold/model/rule/hook/enums.py) holds the contract (`HookName`, `HookVerdict`, `HookEvent`, `HookDecision`); [`src/hscaffold/model/language/pack/hook/set/set.py`](../../../src/hscaffold/model/language/pack/hook/set/set.py), [`check/check.py`](../../../src/hscaffold/model/language/pack/hook/check/check.py) and [`formatter/formatter.py`](../../../src/hscaffold/model/language/pack/hook/formatter/formatter.py) hold the pack data; [`src/hscaffold/model/config/rule/hook/config.py`](../../../src/hscaffold/model/config/rule/hook/config.py) holds `rules.hooks`, wired in [`src/hscaffold/model/config/rule/config.py:52`](../../../src/hscaffold/model/config/rule/config.py#L52).
- Module: the files of [`src/hscaffold/module/rule/hook/`](../../../src/hscaffold/module/rule/hook/hook.py) described above, and the exceptions in [`src/hscaffold/module/rule/exception/hook_errors.py`](../../../src/hscaffold/module/rule/exception/hook_errors.py).
- Pack data: [`src/hscaffold/pack/python/hook/hook-set.yaml`](../../../src/hscaffold/pack/python/hook/hook-set.yaml) and [`src/hscaffold/pack/typescript/hook/hook-set.yaml`](../../../src/hscaffold/pack/typescript/hook/hook-set.yaml).
- READMEs: [`src/hscaffold/pack/README.md`](../../../src/hscaffold/pack/README.md), the pack READMEs ([Python](../../../src/hscaffold/pack/python/README.md), [TypeScript](../../../src/hscaffold/pack/typescript/README.md)), [`src/hscaffold/module/rule/README.md`](../../../src/hscaffold/module/rule/README.md), [`src/hscaffold/model/rule/README.md`](../../../src/hscaffold/model/rule/README.md) and [`src/hscaffold/model/config/README.md`](../../../src/hscaffold/model/config/README.md).
- [`src/hscaffold/orchestrator/journal/recorder.py`](../../../src/hscaffold/orchestrator/journal/recorder.py): only a docstring line is re-wrapped (see the follow-ups).
- Tests: [`tests/module/rule/hook/`](../../../tests/module/rule/hook/test_flow.py), [`tests/pack/python/hook/test_set.py`](../../../tests/pack/python/hook/test_set.py), [`tests/pack/typescript/hook/test_set.py`](../../../tests/pack/typescript/hook/test_set.py), [`tests/command/hook/test_hook.py`](../../../tests/command/hook/test_hook.py) and the model tests under [`tests/model/`](../../../tests/model/rule/hook/test_enums.py).

## 🧪 How to test it

```bash
uv run pytest tests/module/rule/hook tests/pack tests/command/hook tests/model/rule/hook -n 2
uv run ruff check src tests
uv run mypy src
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 11633 passed, 16 skipped.
- [mypy](tests-evidences/mypy.txt), [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt): pass.
- [Ticket merged onto develop](tests-evidences/onto-develop.txt) and [verdict](tests-evidences/verdict.json): passed.
- [Ticket references](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt), [structure with open tickets](tests-evidences/structure-with-open-tickets.txt), [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/pack/README.md`](../../../src/hscaffold/pack/README.md) | The Status callout (lines 18-21) says the operations that read the hook sets are filled from P2, but [`HookSetFile`](../../../src/hscaffold/module/rule/hook/set/file.py) reads them now. Step 4 of How it works says files are grouped by layer, but the code matches patterns. Reword both. |
| [`src/hscaffold/orchestrator/journal/recorder.py`](../../../src/hscaffold/orchestrator/journal/recorder.py) | Only a docstring line (Notes, line 43) is re-wrapped. Revert the file so T3.03's commit does not touch the orchestrator. |
| [`tests/pack/typescript/hook/test_set.py`](../../../tests/pack/typescript/hook/test_set.py) | `test_only_the_edited_file_is_formatted` skips whenever `node_modules/.bin/prettier` is missing in the temporary project, so it always skips. Create prettier there (link the repository's), or remove the test. |
| [`src/hscaffold/model/rule/hook/enums.py`](../../../src/hscaffold/model/rule/hook/enums.py), [`tests/model/rule/hook/test_enums.py`](../../../tests/model/rule/hook/test_enums.py) | `HookVerdict.REPORT` is documented as "shown and the tool goes on", but `HookFlow.answer` turns it into exit 2, as I-T13-01 defines. Fix the docstring. |
| [`src/hscaffold/pack/python/hook/hook-set.yaml`](../../../src/hscaffold/pack/python/hook/hook-set.yaml), [`src/hscaffold/module/rule/hook/check/touched.py`](../../../src/hscaffold/module/rule/hook/check/touched.py) | Under `uv run`, a ruff or mypy missing from the project environment is a non-zero exit, not `SEFixedCommandUnstartable`, so it goes back to the worker for up to two rounds. Tell uv's spawn failure apart from a finding, or document the limit. |
| [`src/hscaffold/orchestrator/fixed/command/command.py`](../../../src/hscaffold/orchestrator/fixed/command/command.py) | On a timeout, `FixedCommand.close` kills only the direct child (uv or pnpm), not its process group. Not this ticket's code: record it for the orchestrator. |
| [`src/hscaffold/pack/typescript/README.md`](../../../src/hscaffold/pack/typescript/README.md) | Step 4 of Hooks is headed "Heavy work waits" but the code never waits for a slot. Rename it, for example "No check here is heavy". |
| [`src/hscaffold/module/rule/README.md`](../../../src/hscaffold/module/rule/README.md) | Line 296 is longer than 120 characters. Re-wrap it. |
