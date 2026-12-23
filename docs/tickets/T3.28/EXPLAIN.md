# 🎫 T3.28: A generic language pack

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A project in any language declares its `install`, `format`, `lint`, `typecheck` and `test` commands in its `languages` entry of `harness.yaml`, and the generic pack runs them as the five commands of I-T02-01.
- A command that is not declared is reported with what replaces it, at setup and in `hscaffold doctor`, and the run goes on.
- The pack proposes commands for `adopt` from package scripts, CI steps and marker files, each with its file and line, and writes nothing.
- The pack has no skeleton file and no convention test. Projects with no new keys behave as before.

## 🏗️ How it works

1. **Registration:** the pack is a `hscaffold.pack` entry point, in [`pyproject.toml:31`](../../../pyproject.toml#L31).
2. **Configuration:** an entry of `languages` may hold `commands`, a mapping from the five names to a command line and a working folder: [`LanguageCommandConfig`](../../../src/hscaffold/model/core/config/language/command/config.py) validates each one (one line, closed quotes, no shell operator), and `validate_commands` in [`config.py:84`](../../../src/hscaffold/model/core/config/language/config.py#L84) checks the names.
3. **Optional operations:** the base class gets the flag `TAKES_COMMANDS` ([`pack.py:63`](../../../src/hscaffold/extension/pack/pack.py#L63)) and three optional operations with defaults: `configured` ([`pack.py:104`](../../../src/hscaffold/extension/pack/pack.py#L104)), which refuses `commands` for a pack that takes none, `lacks` ([`pack.py:131`](../../../src/hscaffold/extension/pack/pack.py#L131)) and `propose_commands` ([`pack.py:142`](../../../src/hscaffold/extension/pack/pack.py#L142)). Python and TypeScript keep the defaults, so they do not change.
4. **Pack set:** `PackSet.packs` builds each pack and calls `configured` ([`set.py:58`](../../../src/hscaffold/module/setup/generation/pack/set.py#L58)); `PackSet.lacks` logs each lack at WARNING and returns them ([`set.py:84`](../../../src/hscaffold/module/setup/generation/pack/set.py#L84)).
5. **The generic pack takes its entry:** `GenericPack.configured` returns a new pack on the `generic` entry ([`generic.py:155`](../../../src/hscaffold/extension/pack/generic/generic.py#L155)).
6. **Commands:** `_commands_of` keeps the declared commands in the order of `COMMAND_NAMES`, heavy for `install`, `typecheck` and `test` ([`generic.py:94`](../../../src/hscaffold/extension/pack/generic/generic.py#L94)); `commands` and `checks` use it ([`generic.py:248`](../../../src/hscaffold/extension/pack/generic/generic.py#L248), [`generic.py:265`](../../../src/hscaffold/extension/pack/generic/generic.py#L265)).
7. **Lacks:** `lacks` builds one `PackLack` per undeclared name, with the replacement of `REPLACEMENTS` ([`generic.py:168`](../../../src/hscaffold/extension/pack/generic/generic.py#L168)).
8. **Where lacks are shown:** `SetupGeneration.finish` adds each lack to the skipped steps of the done screen ([`generation.py:251`](../../../src/hscaffold/module/setup/generation/generation.py#L251)); the doctor adds one warning per lack, or one failure when a pack refuses its entry, in `_pack_checks` ([`doctor.py:316`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L316)), called once from `diagnose` ([`doctor.py:521`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L521)).
9. **Setup order:** the language step lists the packs that take their commands last ([`language.py:137`](../../../src/hscaffold/module/setup/wizard/step/language/language.py#L137)).
10. **Proposals for adopt:** `propose_commands` calls `CommandProposer.propose` ([`generic.py:188`](../../../src/hscaffold/extension/pack/generic/generic.py#L188)), which reads scripts, CI steps then marker files and keeps the first proposal per name ([`proposal.py:44-59`](../../../src/hscaffold/extension/pack/generic/proposal/proposal.py#L44-L59)). `entry` builds the `languages` entry of the confirmed ones ([`generic.py:215`](../../../src/hscaffold/extension/pack/generic/generic.py#L215)).

```mermaid
flowchart LR
    Y[harness.yaml languages] --> S[PackSet.packs]
    S --> C[GenericPack.configured]
    C --> R[commands and checks]
    C --> L[lacks]
    L --> F[done screen]
    L --> D[doctor warnings]
    A[adopt] --> P[CommandProposer]
    P --> E[entry after confirmation]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [30](../../../pyproject.toml#L30) | +1 | −0 |
| [`src/hscaffold/.graphify/graph.svg`](../../../src/hscaffold/.graphify/graph.svg) | Modified | 🔄 generated | +271232 | −264892 |
| [`src/hscaffold/extension/.graphify/graph.svg`](../../../src/hscaffold/extension/.graphify/graph.svg) | Modified | 🔄 generated | +55550 | −51403 |
| [`src/hscaffold/extension/README.md`](../../../src/hscaffold/extension/README.md) | Modified | [43](../../../src/hscaffold/extension/README.md#L43), [51](../../../src/hscaffold/extension/README.md#L51), [119](../../../src/hscaffold/extension/README.md#L119), [172](../../../src/hscaffold/extension/README.md#L172) | +4 | −4 |
| [`src/hscaffold/extension/pack/.graphify/graph.svg`](../../../src/hscaffold/extension/pack/.graphify/graph.svg) | Modified | 🔄 generated | +9972 | −5804 |
| [`src/hscaffold/extension/pack/README.md`](../../../src/hscaffold/extension/pack/README.md) | Modified | [18-19](../../../src/hscaffold/extension/pack/README.md#L18), [39-40](../../../src/hscaffold/extension/pack/README.md#L39), [51](../../../src/hscaffold/extension/pack/README.md#L51), [79](../../../src/hscaffold/extension/pack/README.md#L79), [82](../../../src/hscaffold/extension/pack/README.md#L82), [140-149](../../../src/hscaffold/extension/pack/README.md#L140), [248-253](../../../src/hscaffold/extension/pack/README.md#L248), [269](../../../src/hscaffold/extension/pack/README.md#L269) | +24 | −4 |
| [`src/hscaffold/extension/pack/generic/.graphify/graph.svg`](../../../src/hscaffold/extension/pack/generic/.graphify/graph.svg) | Added | 🔄 generated | +4363 | −0 |
| [`src/hscaffold/extension/pack/generic/README.md`](../../../src/hscaffold/extension/pack/generic/README.md) | Added | [1-192](../../../src/hscaffold/extension/pack/generic/README.md#L1) | +192 | −0 |
| [`src/hscaffold/extension/pack/generic/__init__.py`](../../../src/hscaffold/extension/pack/generic/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/pack/generic/generic.py`](../../../src/hscaffold/extension/pack/generic/generic.py) | Added | [1-354](../../../src/hscaffold/extension/pack/generic/generic.py#L1) | +354 | −0 |
| [`src/hscaffold/extension/pack/generic/proposal/__init__.py`](../../../src/hscaffold/extension/pack/generic/proposal/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/pack/generic/proposal/marker/__init__.py`](../../../src/hscaffold/extension/pack/generic/proposal/marker/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/pack/generic/proposal/marker/marker.py`](../../../src/hscaffold/extension/pack/generic/proposal/marker/marker.py) | Added | [1-141](../../../src/hscaffold/extension/pack/generic/proposal/marker/marker.py#L1) | +141 | −0 |
| [`src/hscaffold/extension/pack/generic/proposal/proposal.py`](../../../src/hscaffold/extension/pack/generic/proposal/proposal.py) | Added | [1-59](../../../src/hscaffold/extension/pack/generic/proposal/proposal.py#L1) | +59 | −0 |
| [`src/hscaffold/extension/pack/generic/proposal/script/__init__.py`](../../../src/hscaffold/extension/pack/generic/proposal/script/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/pack/generic/proposal/script/script.py`](../../../src/hscaffold/extension/pack/generic/proposal/script/script.py) | Added | [1-175](../../../src/hscaffold/extension/pack/generic/proposal/script/script.py#L1) | +175 | −0 |
| [`src/hscaffold/extension/pack/generic/proposal/source.py`](../../../src/hscaffold/extension/pack/generic/proposal/source.py) | Added | [1-122](../../../src/hscaffold/extension/pack/generic/proposal/source.py#L1) | +122 | −0 |
| [`src/hscaffold/extension/pack/generic/proposal/step/__init__.py`](../../../src/hscaffold/extension/pack/generic/proposal/step/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/pack/generic/proposal/step/step.py`](../../../src/hscaffold/extension/pack/generic/proposal/step/step.py) | Added | [1-256](../../../src/hscaffold/extension/pack/generic/proposal/step/step.py#L1) | +256 | −0 |
| [`src/hscaffold/extension/pack/pack.py`](../../../src/hscaffold/extension/pack/pack.py) | Modified | [16-17](../../../src/hscaffold/extension/pack/pack.py#L16), [23](../../../src/hscaffold/extension/pack/pack.py#L23), [35](../../../src/hscaffold/extension/pack/pack.py#L35), [63](../../../src/hscaffold/extension/pack/pack.py#L63), [102-153](../../../src/hscaffold/extension/pack/pack.py#L102) | +57 | −0 |
| [`src/hscaffold/model/.graphify/graph.svg`](../../../src/hscaffold/model/.graphify/graph.svg) | Modified | 🔄 generated | +112457 | −110135 |
| [`src/hscaffold/model/README.md`](../../../src/hscaffold/model/README.md) | Modified | [561](../../../src/hscaffold/model/README.md#L561), [576-604](../../../src/hscaffold/model/README.md#L576) | +30 | −0 |
| [`src/hscaffold/model/core/config/.graphify/graph.svg`](../../../src/hscaffold/model/core/config/.graphify/graph.svg) | Modified | 🔄 generated | +6243 | −5416 |
| [`src/hscaffold/model/core/config/README.md`](../../../src/hscaffold/model/core/config/README.md) | Modified | [54](../../../src/hscaffold/model/core/config/README.md#L54), [101-105](../../../src/hscaffold/model/core/config/README.md#L101), [237](../../../src/hscaffold/model/core/config/README.md#L237), [242-246](../../../src/hscaffold/model/core/config/README.md#L242), [272-273](../../../src/hscaffold/model/core/config/README.md#L272), [311-314](../../../src/hscaffold/model/core/config/README.md#L311), [369-372](../../../src/hscaffold/model/core/config/README.md#L369), [442-446](../../../src/hscaffold/model/core/config/README.md#L442) | +27 | −3 |
| [`src/hscaffold/model/core/config/language/command/__init__.py`](../../../src/hscaffold/model/core/config/language/command/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/core/config/language/command/config.py`](../../../src/hscaffold/model/core/config/language/command/config.py) | Added | [1-126](../../../src/hscaffold/model/core/config/language/command/config.py#L1) | +126 | −0 |
| [`src/hscaffold/model/core/config/language/command/exception/__init__.py`](../../../src/hscaffold/model/core/config/language/command/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/model/core/config/language/command/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/model/core/config/language/command/exception/language_command_config_exceptions.py`](../../../src/hscaffold/model/core/config/language/command/exception/language_command_config_exceptions.py) | Added | [1-16](../../../src/hscaffold/model/core/config/language/command/exception/language_command_config_exceptions.py#L1) | +16 | −0 |
| [`src/hscaffold/model/core/config/language/config.py`](../../../src/hscaffold/model/core/config/language/config.py) | Modified | [11-12](../../../src/hscaffold/model/core/config/language/config.py#L11), [14](../../../src/hscaffold/model/core/config/language/config.py#L14), [28](../../../src/hscaffold/model/core/config/language/config.py#L28), [38-40](../../../src/hscaffold/model/core/config/language/config.py#L38), [84-107](../../../src/hscaffold/model/core/config/language/config.py#L84), [110](../../../src/hscaffold/model/core/config/language/config.py#L110), [116](../../../src/hscaffold/model/core/config/language/config.py#L116), [118](../../../src/hscaffold/model/core/config/language/config.py#L118), [120-129](../../../src/hscaffold/model/core/config/language/config.py#L120) | +44 | −4 |
| [`src/hscaffold/model/core/config/language/enums.py`](../../../src/hscaffold/model/core/config/language/enums.py) | Added | [1-23](../../../src/hscaffold/model/core/config/language/enums.py#L1) | +23 | −0 |
| [`src/hscaffold/model/core/config/language/exception/__init__.py`](../../../src/hscaffold/model/core/config/language/exception/__init__.py) | Modified | [5](../../../src/hscaffold/model/core/config/language/exception/__init__.py#L5), [13](../../../src/hscaffold/model/core/config/language/exception/__init__.py#L13) | +2 | −0 |
| [`src/hscaffold/model/core/config/language/exception/language_config_exceptions.py`](../../../src/hscaffold/model/core/config/language/exception/language_config_exceptions.py) | Modified | [11-14](../../../src/hscaffold/model/core/config/language/exception/language_config_exceptions.py#L11) | +4 | −0 |
| [`src/hscaffold/model/extension/adapter/ai/run/request/request.py`](../../../src/hscaffold/model/extension/adapter/ai/run/request/request.py) | Modified | [33](../../../src/hscaffold/model/extension/adapter/ai/run/request/request.py#L33), [51-53](../../../src/hscaffold/model/extension/adapter/ai/run/request/request.py#L51) | +4 | −2 |
| [`src/hscaffold/model/extension/pack/exception/__init__.py`](../../../src/hscaffold/model/extension/pack/exception/__init__.py) | Modified | [4](../../../src/hscaffold/model/extension/pack/exception/__init__.py#L4), [12](../../../src/hscaffold/model/extension/pack/exception/__init__.py#L12) | +2 | −0 |
| [`src/hscaffold/model/extension/pack/exception/language_pack_errors.py`](../../../src/hscaffold/model/extension/pack/exception/language_pack_errors.py) | Modified | [30-39](../../../src/hscaffold/model/extension/pack/exception/language_pack_errors.py#L30) | +10 | −0 |
| [`src/hscaffold/model/extension/pack/lack/__init__.py`](../../../src/hscaffold/model/extension/pack/lack/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/extension/pack/lack/exception/__init__.py`](../../../src/hscaffold/model/extension/pack/lack/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/extension/pack/lack/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/extension/pack/lack/exception/pack_lack_exceptions.py`](../../../src/hscaffold/model/extension/pack/lack/exception/pack_lack_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/extension/pack/lack/exception/pack_lack_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/extension/pack/lack/lack.py`](../../../src/hscaffold/model/extension/pack/lack/lack.py) | Added | [1-110](../../../src/hscaffold/model/extension/pack/lack/lack.py#L1) | +110 | −0 |
| [`src/hscaffold/model/extension/pack/toolchain/proposal/__init__.py`](../../../src/hscaffold/model/extension/pack/toolchain/proposal/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/extension/pack/toolchain/proposal/exception/__init__.py`](../../../src/hscaffold/model/extension/pack/toolchain/proposal/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/extension/pack/toolchain/proposal/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/extension/pack/toolchain/proposal/exception/command_proposal_exceptions.py`](../../../src/hscaffold/model/extension/pack/toolchain/proposal/exception/command_proposal_exceptions.py) | Added | [1-27](../../../src/hscaffold/model/extension/pack/toolchain/proposal/exception/command_proposal_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/model/extension/pack/toolchain/proposal/proposal.py`](../../../src/hscaffold/model/extension/pack/toolchain/proposal/proposal.py) | Added | [1-145](../../../src/hscaffold/model/extension/pack/toolchain/proposal/proposal.py#L1) | +145 | −0 |
| [`src/hscaffold/module/.graphify/graph.svg`](../../../src/hscaffold/module/.graphify/graph.svg) | Modified | 🔄 generated | +72913 | −72726 |
| [`src/hscaffold/module/lifecycle/.graphify/graph.svg`](../../../src/hscaffold/module/lifecycle/.graphify/graph.svg) | Modified | 🔄 generated | +4440 | −4315 |
| [`src/hscaffold/module/lifecycle/README.md`](../../../src/hscaffold/module/lifecycle/README.md) | Modified | [207-213](../../../src/hscaffold/module/lifecycle/README.md#L207) | +7 | −0 |
| [`src/hscaffold/module/lifecycle/doctor/doctor.py`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py) | Modified | [27](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L27), [33-34](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L33), [53](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L53), [102](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L102), [115](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L115), [124](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L124), [316-346](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L316), [520-521](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L520) | +40 | −0 |
| [`src/hscaffold/module/setup/.graphify/graph.svg`](../../../src/hscaffold/module/setup/.graphify/graph.svg) | Modified | 🔄 generated | +21611 | −21517 |
| [`src/hscaffold/module/setup/README.md`](../../../src/hscaffold/module/setup/README.md) | Modified | [316](../../../src/hscaffold/module/setup/README.md#L316), [533](../../../src/hscaffold/module/setup/README.md#L533), [895](../../../src/hscaffold/module/setup/README.md#L895), [946](../../../src/hscaffold/module/setup/README.md#L946) | +4 | −3 |
| [`src/hscaffold/module/setup/generation/generation.py`](../../../src/hscaffold/module/setup/generation/generation.py) | Modified | [251-252](../../../src/hscaffold/module/setup/generation/generation.py#L251) | +2 | −0 |
| [`src/hscaffold/module/setup/generation/pack/set.py`](../../../src/hscaffold/module/setup/generation/pack/set.py) | Modified | [12](../../../src/hscaffold/module/setup/generation/pack/set.py#L12), [65](../../../src/hscaffold/module/setup/generation/pack/set.py#L65), [69](../../../src/hscaffold/module/setup/generation/pack/set.py#L69), [80](../../../src/hscaffold/module/setup/generation/pack/set.py#L80), [84-100](../../../src/hscaffold/module/setup/generation/pack/set.py#L84) | +21 | −2 |
| [`src/hscaffold/module/setup/wizard/step/language/language.py`](../../../src/hscaffold/module/setup/wizard/step/language/language.py) | Modified | [136-137](../../../src/hscaffold/module/setup/wizard/step/language/language.py#L136) | +2 | −1 |
| [`tests/contract/.graphify/graph.svg`](../../../tests/contract/.graphify/graph.svg) | Modified | 🔄 generated | +42701 | −42497 |
| [`tests/contract/README.md`](../../../tests/contract/README.md) | Modified | [314-317](../../../tests/contract/README.md#L314), [631](../../../tests/contract/README.md#L631), [808-809](../../../tests/contract/README.md#L808) | +7 | −1 |
| [`tests/contract/language/pack/conftest.py`](../../../tests/contract/language/pack/conftest.py) | Modified | [19](../../../tests/contract/language/pack/conftest.py#L19), [31-33](../../../tests/contract/language/pack/conftest.py#L31) | +4 | −1 |
| [`tests/contract/language/pack/fake/stand_in_project_pack.py`](../../../tests/contract/language/pack/fake/stand_in_project_pack.py) | Added | [1-23](../../../tests/contract/language/pack/fake/stand_in_project_pack.py#L1) | +23 | −0 |
| [`tests/extension/pack/generic/proposal/marker/test_marker.py`](../../../tests/extension/pack/generic/proposal/marker/test_marker.py) | Added | [1-128](../../../tests/extension/pack/generic/proposal/marker/test_marker.py#L1) | +128 | −0 |
| [`tests/extension/pack/generic/proposal/script/test_script.py`](../../../tests/extension/pack/generic/proposal/script/test_script.py) | Added | [1-141](../../../tests/extension/pack/generic/proposal/script/test_script.py#L1) | +141 | −0 |
| [`tests/extension/pack/generic/proposal/step/test_step.py`](../../../tests/extension/pack/generic/proposal/step/test_step.py) | Added | [1-175](../../../tests/extension/pack/generic/proposal/step/test_step.py#L1) | +175 | −0 |
| [`tests/extension/pack/generic/proposal/test_proposal.py`](../../../tests/extension/pack/generic/proposal/test_proposal.py) | Added | [1-105](../../../tests/extension/pack/generic/proposal/test_proposal.py#L1) | +105 | −0 |
| [`tests/extension/pack/generic/rule/test_kind.py`](../../../tests/extension/pack/generic/rule/test_kind.py) | Added | [1-169](../../../tests/extension/pack/generic/rule/test_kind.py#L1) | +169 | −0 |
| [`tests/extension/pack/generic/run/test_run.py`](../../../tests/extension/pack/generic/run/test_run.py) | Added | [1-83](../../../tests/extension/pack/generic/run/test_run.py#L1) | +83 | −0 |
| [`tests/extension/pack/generic/test_commands.py`](../../../tests/extension/pack/generic/test_commands.py) | Added | [1-110](../../../tests/extension/pack/generic/test_commands.py#L1) | +110 | −0 |
| [`tests/extension/pack/generic/test_description.py`](../../../tests/extension/pack/generic/test_description.py) | Added | [1-70](../../../tests/extension/pack/generic/test_description.py#L1) | +70 | −0 |
| [`tests/extension/pack/generic/test_operations.py`](../../../tests/extension/pack/generic/test_operations.py) | Added | [1-108](../../../tests/extension/pack/generic/test_operations.py#L1) | +108 | −0 |
| [`tests/extension/pack/generic/test_unchanged.py`](../../../tests/extension/pack/generic/test_unchanged.py) | Added | [1-70](../../../tests/extension/pack/generic/test_unchanged.py#L1) | +70 | −0 |
| [`tests/extension/pack/test_optional_operation.py`](../../../tests/extension/pack/test_optional_operation.py) | Added | [1-105](../../../tests/extension/pack/test_optional_operation.py#L1) | +105 | −0 |
| [`tests/model/core/config/language/command/test_config.py`](../../../tests/model/core/config/language/command/test_config.py) | Added | [1-133](../../../tests/model/core/config/language/command/test_config.py#L1) | +133 | −0 |
| [`tests/model/core/config/language/test_commands.py`](../../../tests/model/core/config/language/test_commands.py) | Added | [1-222](../../../tests/model/core/config/language/test_commands.py#L1) | +222 | −0 |
| [`tests/model/core/config/language/test_enums.py`](../../../tests/model/core/config/language/test_enums.py) | Added | [1-25](../../../tests/model/core/config/language/test_enums.py#L1) | +25 | −0 |
| [`tests/model/extension/pack/exception/test_commands_refused.py`](../../../tests/model/extension/pack/exception/test_commands_refused.py) | Added | [1-22](../../../tests/model/extension/pack/exception/test_commands_refused.py#L1) | +22 | −0 |
| [`tests/model/extension/pack/exception/test_language_pack_errors.py`](../../../tests/model/extension/pack/exception/test_language_pack_errors.py) | Modified | [65](../../../tests/model/extension/pack/exception/test_language_pack_errors.py#L65), [67](../../../tests/model/extension/pack/exception/test_language_pack_errors.py#L67) | +2 | −1 |
| [`tests/model/extension/pack/lack/test_lack.py`](../../../tests/model/extension/pack/lack/test_lack.py) | Added | [1-111](../../../tests/model/extension/pack/lack/test_lack.py#L1) | +111 | −0 |
| [`tests/model/extension/pack/toolchain/proposal/test_proposal.py`](../../../tests/model/extension/pack/toolchain/proposal/test_proposal.py) | Added | [1-130](../../../tests/model/extension/pack/toolchain/proposal/test_proposal.py#L1) | +130 | −0 |
| [`tests/module/lifecycle/doctor/pack/test_lack.py`](../../../tests/module/lifecycle/doctor/pack/test_lack.py) | Added | [1-115](../../../tests/module/lifecycle/doctor/pack/test_lack.py#L1) | +115 | −0 |
| [`tests/module/setup/generation/pack/test_configured.py`](../../../tests/module/setup/generation/pack/test_configured.py) | Added | [1-105](../../../tests/module/setup/generation/pack/test_configured.py#L1) | +105 | −0 |
| [`tests/module/setup/generation/test_lack.py`](../../../tests/module/setup/generation/test_lack.py) | Added | [1-54](../../../tests/module/setup/generation/test_lack.py#L1) | +54 | −0 |
| [`tests/module/setup/wizard/step/language/fake/declared_command_pack.py`](../../../tests/module/setup/wizard/step/language/fake/declared_command_pack.py) | Added | [1-66](../../../tests/module/setup/wizard/step/language/fake/declared_command_pack.py#L1) | +66 | −0 |
| [`tests/module/setup/wizard/step/language/test_order.py`](../../../tests/module/setup/wizard/step/language/test_order.py) | Added | [1-67](../../../tests/module/setup/wizard/step/language/test_order.py#L1) | +67 | −0 |
| **79 files** | | | **+605935** | **−578731** |
<!-- /changes -->

- [`pyproject.toml`](../../../pyproject.toml), line [`31`](../../../pyproject.toml#L31): the entry point of the pack.
- [`src/hscaffold/extension/pack/generic/`](../../../src/hscaffold/extension/pack/generic/generic.py): the pack, its proposer ([`proposal.py`](../../../src/hscaffold/extension/pack/generic/proposal/proposal.py)) and its three sources ([`script.py`](../../../src/hscaffold/extension/pack/generic/proposal/script/script.py), [`step.py`](../../../src/hscaffold/extension/pack/generic/proposal/step/step.py), [`marker.py`](../../../src/hscaffold/extension/pack/generic/proposal/marker/marker.py)), with its README.
- [`src/hscaffold/extension/pack/pack.py`](../../../src/hscaffold/extension/pack/pack.py), lines [`63`](../../../src/hscaffold/extension/pack/pack.py#L63) and [`104-155`](../../../src/hscaffold/extension/pack/pack.py#L104-L155): the flag and the three optional operations, with defaults, so existing packs are unchanged.
- [`src/hscaffold/model/core/config/language/`](../../../src/hscaffold/model/core/config/language/config.py): `commands` on the entry, the `LanguageCommand` enum ([`enums.py`](../../../src/hscaffold/model/core/config/language/enums.py)), `LanguageCommandConfig` and their exceptions.
- [`src/hscaffold/model/extension/pack/`](../../../src/hscaffold/model/extension/pack/lack/lack.py): `PackLack`, [`CommandProposal`](../../../src/hscaffold/model/extension/pack/toolchain/proposal/proposal.py) and the error [`SELanguagePackCommandsRefusedError`](../../../src/hscaffold/model/extension/pack/exception/language_pack_errors.py#L30).
- [`src/hscaffold/model/extension/adapter/ai/run/request/request.py`](../../../src/hscaffold/model/extension/adapter/ai/run/request/request.py): a wording change of the `tools` description (see follow-ups).
- [`set.py`](../../../src/hscaffold/module/setup/generation/pack/set.py), [`generation.py`](../../../src/hscaffold/module/setup/generation/generation.py), [`language.py`](../../../src/hscaffold/module/setup/wizard/step/language/language.py), [`doctor.py`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py): configure packs, report lacks, order the choices, add the doctor check.
- READMEs and graphs of [`extension/`](../../../src/hscaffold/extension/README.md), [`extension/pack/`](../../../src/hscaffold/extension/pack/README.md), [`model/`](../../../src/hscaffold/model/README.md), [`model/core/config/`](../../../src/hscaffold/model/core/config/README.md), [`module/setup/`](../../../src/hscaffold/module/setup/README.md), [`module/lifecycle/`](../../../src/hscaffold/module/lifecycle/README.md) and [`tests/contract/`](../../../tests/contract/README.md): TKT-29.
- Tests: [`tests/extension/pack/generic/`](../../../tests/extension/pack/generic/test_commands.py) (commands, operations, proposals, rule kinds, run, unchanged), [`tests/contract/language/pack/`](../../../tests/contract/language/pack/conftest.py) (the contract suite on the generic pack), [`tests/model/`](../../../tests/model/extension/pack/lack/test_lack.py) and [`tests/module/`](../../../tests/module/setup/generation/test_lack.py) for the models, the lacks, the doctor and the step order.

## 🧪 How to test it

```bash
uv run pytest tests/extension/pack/generic -n 2
uv run pytest tests/contract/language/pack -n 2
uv run pytest tests/module/setup/generation tests/module/lifecycle/doctor tests/module/setup/wizard/step/language -n 2
uv run pytest tests/model/extension/pack tests/model/core/config/language -n 2
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): the suites pass.
- [Harness tests](tests-evidences/pytest-harness.txt): the harness suite.
- [mypy](tests-evidences/mypy.txt), [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt): clean.
- [Onto develop](tests-evidences/onto-develop.txt), [verdict](tests-evidences/verdict.json): all checks passed.
- [Ticket references](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt), [structure with open tickets](tests-evidences/structure-with-open-tickets.txt), [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

- The three READMEs above the ticket's folders (`extension/`, `extension/pack/`, `model/`) go to K16, the doc-writer, as PROGRESS.md records. No plan task owned them; it only widens the documentation task to what TKT-29 requires and changes no code.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/extension/pack/generic/README.md`](../../../src/hscaffold/extension/pack/generic/README.md) | The marker table of "Proposals for adopt" lists `build.gradle` but not `build.gradle.kts`, which `MarkerProposalSource.MARKERS` also reads. Add it. |
| [`docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md`](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) | The ticket adds three optional operations (`configured`, `lacks`, `propose_commands`) and the flag `TAKES_COMMANDS`. I-T02-01 does not list them. Its versioning paragraph allows it, but record them as Proposed items or raise a question for the owner. |
| [`src/hscaffold/module/setup/README.md`](../../../src/hscaffold/module/setup/README.md) | K18 made a minimal edit and says the README stays partly out of date. Schedule a full pass against the code. |
| [`src/hscaffold/extension/pack/generic/generic.py`](../../../src/hscaffold/extension/pack/generic/generic.py) | `checks()` returns every declared check for any changed path, even outside `EXTENSIONS` (a README edit, say). Consider filtering on extensions. Today it errs on the safe side. |
| [`tests/module/lifecycle/doctor/pack/test_lack.py`](../../../tests/module/lifecycle/doctor/pack/test_lack.py) | No source folder `doctor/pack/` exists. Move the test under a path that mirrors `doctor/doctor.py`, or confirm the folder convention allows it. |
| [`tests/extension/pack/generic/proposal/test_proposal.py`](../../../tests/extension/pack/generic/proposal/test_proposal.py) | `test_the_entry_holds_as_many_commands_as_were_confirmed` uses `assert dumped == "generic" if count == 0 else len(...) == count`, which is hard to read. Split it into two asserts or two cases. |
| [`src/hscaffold/model/extension/adapter/ai/run/request/request.py`](../../../src/hscaffold/model/extension/adapter/ai/run/request/request.py) | The wording change of `AgentRequest.tools` is outside the ticket's scope. It is harmless. Record why it was needed, or drop it. |
| [`src/hscaffold/extension/pack/README.md`](../../../src/hscaffold/extension/pack/README.md) | Status note (lines 18-19): `generic` is listed with the packs that "declare their hook sets as data", but it has no `pack.generic.hook-set` section and `HookSetFile.installed` skips it; "both packs" should say three. |
| [`src/hscaffold/extension/pack/generic/README.md`](../../../src/hscaffold/extension/pack/generic/README.md) | (1) "Its work does not include" repeats the paragraph above: keep one. (2) "two optional operations" is followed by four items: say one flag and three optional operations. (3) Step 3 and Usage no longer say the `init` done screen lists each lack as a skipped step, but `Generation` still does: add it back. |
