# 🎫 T2.01: Language pack interface

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Gives the engine one abstract interface, `LanguagePack`, with the twelve operations of I-T02-01, so a language is added by a pack and never by changing the engine.
- Gives packs typed, frozen models to answer with, whose paths cannot leave the pack's folders.
- Registers the kind `language-pack` with its contract, so the P0 registry finds and checks packs, third-party ones included.
- Adds a contract suite that any pack must pass, and that names the operation a pack lacks.

## 🏗️ How it works

1. **The interface:** `LanguagePack` is an abstract class holding `INTERFACE_VERSION = "1"`, the twelve operation names, the five command names and the contract, in [`src/hscaffold/packs/language_pack.py:40-60`](../../../src/hscaffold/packs/language_pack.py#L40-L60). Each operation is an abstract method, from [`describe`](../../../src/hscaffold/packs/language_pack.py#L75) to [`scan`](../../../src/hscaffold/packs/language_pack.py#L198).
2. **The contract:** `CONTRACT` is a `RegistryContract` of kind `language-pack` that lists the operations, in [`src/hscaffold/packs/language_pack.py:56`](../../../src/hscaffold/packs/language_pack.py#L56). A caller builds `Registry(contracts=[LanguagePack.CONTRACT])`; the registry code is not changed.
3. **The models a pack returns:** [`PackDescription`](../../../src/hscaffold/models/language_packs/descriptions/description.py#L20), [`PackRecognition`](../../../src/hscaffold/models/language_packs/recognitions/recognition.py#L17), [`ToolchainCommand`](../../../src/hscaffold/models/language_packs/toolchain_commands/toolchain_command.py#L20), [`CiStep`](../../../src/hscaffold/models/language_packs/ci_steps/ci_step.py#L19), [`SkeletonFile`](../../../src/hscaffold/models/language_packs/skeleton_files/skeleton_file.py#L16), [`PackSetting`](../../../src/hscaffold/models/language_packs/settings/setting.py#L19), [`PackRule`](../../../src/hscaffold/models/language_packs/rules/rule.py#L18) and [`CodeItem`](../../../src/hscaffold/models/language_packs/code_items/code_item.py#L20). Each has validators that raise their own `SE` exception.
4. **Path safety:** `RelativePath.is_relative` refuses an empty path, a backslash, a leading `/` or `~`, a drive letter and a `..` part, in [`src/hscaffold/models/language_packs/relative_paths/relative_path.py:13-29`](../../../src/hscaffold/models/language_packs/relative_paths/relative_path.py#L13-L29). The target of a skeleton file ([`skeleton_file.py:36`](../../../src/hscaffold/models/language_packs/skeleton_files/skeleton_file.py#L36)) and the working folder of a command ([`toolchain_command.py:82`](../../../src/hscaffold/models/language_packs/toolchain_commands/toolchain_command.py#L82)) use it, so a target cannot leave the pack's folders.
5. **A command is data:** `ToolchainCommand` holds a list of arguments and a working folder, never a shell string; the pack returns it and the engine runs it ([`toolchain_command.py:58`](../../../src/hscaffold/models/language_packs/toolchain_commands/toolchain_command.py#L58)). The enums `CodeItemKind` and `CostClass` are in [`enums.py:8`](../../../src/hscaffold/models/language_packs/enums.py#L8) and [`enums.py:25`](../../../src/hscaffold/models/language_packs/enums.py#L25).
6. **Errors:** `SELanguagePackError` carries `pack_id`, a cause and an action ([`language_pack_errors.py:11`](../../../src/hscaffold/models/language_packs/exceptions/language_pack_errors.py#L11)); an unknown toolchain exits 2 because it comes from the configuration ([`language_pack_errors.py:45`](../../../src/hscaffold/models/language_packs/exceptions/language_pack_errors.py#L45)).
7. **The contract suite picks its packs:** `pytest_generate_tests` asks the registry for every pack of the kind and adds the fake pack, in [`tests/contracts/language_packs/conftest.py:22-30`](../../../tests/contracts/language_packs/conftest.py#L22-L30).
8. **The suite checks each pack:** [`check_operations`](../../../tests/contracts/language_packs/language_pack_contract.py#L47) refuses a missing, non-callable or abstract operation and names it; the other checks cover version, return models, skeleton, commands, repeatability, agent instructions and recognition.
9. **Registration is proven:** a throw-away package declaring the group `hscaffold.language_packs` is found and loaded with no engine change ([`test_language_pack_registration.py:24`](../../../tests/contracts/language_packs/test_language_pack_registration.py#L24)).
10. **No language name in the engine:** an AST scan of the engine's code outside the pack folders ([`tests/packs/test_language_name.py:102`](../../../tests/packs/test_language_name.py#L102)). It needed the `languages` message of `HarnessConfig` reworded, at [`harness_config.py:57`](../../../src/hscaffold/models/config/harness_config/harness_config.py#L57).

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/models/config/README.md`](../../../src/hscaffold/models/config/README.md) | Modified | [75-79](../../../src/hscaffold/models/config/README.md#L75), [88](../../../src/hscaffold/models/config/README.md#L88) | +6 | −1 |
| [`src/hscaffold/models/config/harness_config/harness_config.py`](../../../src/hscaffold/models/config/harness_config/harness_config.py) | Modified | [57](../../../src/hscaffold/models/config/harness_config/harness_config.py#L57) | +1 | −1 |
| [`src/hscaffold/models/language_packs/__init__.py`](../../../src/hscaffold/models/language_packs/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/language_packs/ci_steps/__init__.py`](../../../src/hscaffold/models/language_packs/ci_steps/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/language_packs/ci_steps/ci_step.py`](../../../src/hscaffold/models/language_packs/ci_steps/ci_step.py) | Added | [1-125](../../../src/hscaffold/models/language_packs/ci_steps/ci_step.py#L1) | +125 | −0 |
| [`src/hscaffold/models/language_packs/ci_steps/exceptions/__init__.py`](../../../src/hscaffold/models/language_packs/ci_steps/exceptions/__init__.py) | Added | [1-17](../../../src/hscaffold/models/language_packs/ci_steps/exceptions/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/models/language_packs/ci_steps/exceptions/ci_step_exceptions.py`](../../../src/hscaffold/models/language_packs/ci_steps/exceptions/ci_step_exceptions.py) | Added | [1-23](../../../src/hscaffold/models/language_packs/ci_steps/exceptions/ci_step_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/models/language_packs/code_items/__init__.py`](../../../src/hscaffold/models/language_packs/code_items/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/language_packs/code_items/code_item.py`](../../../src/hscaffold/models/language_packs/code_items/code_item.py) | Added | [1-124](../../../src/hscaffold/models/language_packs/code_items/code_item.py#L1) | +124 | −0 |
| [`src/hscaffold/models/language_packs/code_items/exceptions/__init__.py`](../../../src/hscaffold/models/language_packs/code_items/exceptions/__init__.py) | Added | [1-17](../../../src/hscaffold/models/language_packs/code_items/exceptions/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/models/language_packs/code_items/exceptions/code_item_exceptions.py`](../../../src/hscaffold/models/language_packs/code_items/exceptions/code_item_exceptions.py) | Added | [1-24](../../../src/hscaffold/models/language_packs/code_items/exceptions/code_item_exceptions.py#L1) | +24 | −0 |
| [`src/hscaffold/models/language_packs/descriptions/__init__.py`](../../../src/hscaffold/models/language_packs/descriptions/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/language_packs/descriptions/description.py`](../../../src/hscaffold/models/language_packs/descriptions/description.py) | Added | [1-170](../../../src/hscaffold/models/language_packs/descriptions/description.py#L1) | +170 | −0 |
| [`src/hscaffold/models/language_packs/descriptions/exceptions/__init__.py`](../../../src/hscaffold/models/language_packs/descriptions/exceptions/__init__.py) | Added | [1-19](../../../src/hscaffold/models/language_packs/descriptions/exceptions/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/models/language_packs/descriptions/exceptions/pack_description_exceptions.py`](../../../src/hscaffold/models/language_packs/descriptions/exceptions/pack_description_exceptions.py) | Added | [1-27](../../../src/hscaffold/models/language_packs/descriptions/exceptions/pack_description_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/models/language_packs/enums.py`](../../../src/hscaffold/models/language_packs/enums.py) | Added | [1-34](../../../src/hscaffold/models/language_packs/enums.py#L1) | +34 | −0 |
| [`src/hscaffold/models/language_packs/exceptions/__init__.py`](../../../src/hscaffold/models/language_packs/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/language_packs/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/language_packs/exceptions/language_pack_errors.py`](../../../src/hscaffold/models/language_packs/exceptions/language_pack_errors.py) | Added | [1-45](../../../src/hscaffold/models/language_packs/exceptions/language_pack_errors.py#L1) | +45 | −0 |
| [`src/hscaffold/models/language_packs/recognitions/__init__.py`](../../../src/hscaffold/models/language_packs/recognitions/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/language_packs/recognitions/exceptions/__init__.py`](../../../src/hscaffold/models/language_packs/recognitions/exceptions/__init__.py) | Added | [1-13](../../../src/hscaffold/models/language_packs/recognitions/exceptions/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/models/language_packs/recognitions/exceptions/pack_recognition_exceptions.py`](../../../src/hscaffold/models/language_packs/recognitions/exceptions/pack_recognition_exceptions.py) | Added | [1-15](../../../src/hscaffold/models/language_packs/recognitions/exceptions/pack_recognition_exceptions.py#L1) | +15 | −0 |
| [`src/hscaffold/models/language_packs/recognitions/recognition.py`](../../../src/hscaffold/models/language_packs/recognitions/recognition.py) | Added | [1-83](../../../src/hscaffold/models/language_packs/recognitions/recognition.py#L1) | +83 | −0 |
| [`src/hscaffold/models/language_packs/relative_paths/__init__.py`](../../../src/hscaffold/models/language_packs/relative_paths/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/language_packs/relative_paths/relative_path.py`](../../../src/hscaffold/models/language_packs/relative_paths/relative_path.py) | Added | [1-29](../../../src/hscaffold/models/language_packs/relative_paths/relative_path.py#L1) | +29 | −0 |
| [`src/hscaffold/models/language_packs/rules/__init__.py`](../../../src/hscaffold/models/language_packs/rules/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/language_packs/rules/exceptions/__init__.py`](../../../src/hscaffold/models/language_packs/rules/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/language_packs/rules/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/language_packs/rules/exceptions/pack_rule_exceptions.py`](../../../src/hscaffold/models/language_packs/rules/exceptions/pack_rule_exceptions.py) | Added | [1-20](../../../src/hscaffold/models/language_packs/rules/exceptions/pack_rule_exceptions.py#L1) | +20 | −0 |
| [`src/hscaffold/models/language_packs/rules/rule.py`](../../../src/hscaffold/models/language_packs/rules/rule.py) | Added | [1-100](../../../src/hscaffold/models/language_packs/rules/rule.py#L1) | +100 | −0 |
| [`src/hscaffold/models/language_packs/settings/__init__.py`](../../../src/hscaffold/models/language_packs/settings/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/language_packs/settings/exceptions/__init__.py`](../../../src/hscaffold/models/language_packs/settings/exceptions/__init__.py) | Added | [1-17](../../../src/hscaffold/models/language_packs/settings/exceptions/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/models/language_packs/settings/exceptions/pack_setting_exceptions.py`](../../../src/hscaffold/models/language_packs/settings/exceptions/pack_setting_exceptions.py) | Added | [1-23](../../../src/hscaffold/models/language_packs/settings/exceptions/pack_setting_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/models/language_packs/settings/setting.py`](../../../src/hscaffold/models/language_packs/settings/setting.py) | Added | [1-109](../../../src/hscaffold/models/language_packs/settings/setting.py#L1) | +109 | −0 |
| [`src/hscaffold/models/language_packs/skeleton_files/__init__.py`](../../../src/hscaffold/models/language_packs/skeleton_files/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/language_packs/skeleton_files/exceptions/__init__.py`](../../../src/hscaffold/models/language_packs/skeleton_files/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/language_packs/skeleton_files/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/language_packs/skeleton_files/exceptions/skeleton_file_exceptions.py`](../../../src/hscaffold/models/language_packs/skeleton_files/exceptions/skeleton_file_exceptions.py) | Added | [1-19](../../../src/hscaffold/models/language_packs/skeleton_files/exceptions/skeleton_file_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/models/language_packs/skeleton_files/skeleton_file.py`](../../../src/hscaffold/models/language_packs/skeleton_files/skeleton_file.py) | Added | [1-93](../../../src/hscaffold/models/language_packs/skeleton_files/skeleton_file.py#L1) | +93 | −0 |
| [`src/hscaffold/models/language_packs/toolchain_commands/__init__.py`](../../../src/hscaffold/models/language_packs/toolchain_commands/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/language_packs/toolchain_commands/exceptions/__init__.py`](../../../src/hscaffold/models/language_packs/toolchain_commands/exceptions/__init__.py) | Added | [1-17](../../../src/hscaffold/models/language_packs/toolchain_commands/exceptions/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/models/language_packs/toolchain_commands/exceptions/toolchain_command_exceptions.py`](../../../src/hscaffold/models/language_packs/toolchain_commands/exceptions/toolchain_command_exceptions.py) | Added | [1-23](../../../src/hscaffold/models/language_packs/toolchain_commands/exceptions/toolchain_command_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/models/language_packs/toolchain_commands/toolchain_command.py`](../../../src/hscaffold/models/language_packs/toolchain_commands/toolchain_command.py) | Added | [1-125](../../../src/hscaffold/models/language_packs/toolchain_commands/toolchain_command.py#L1) | +125 | −0 |
| [`src/hscaffold/packs/language_pack.py`](../../../src/hscaffold/packs/language_pack.py) | Added | [1-207](../../../src/hscaffold/packs/language_pack.py#L1) | +207 | −0 |
| [`tests/contracts/.graphify/GRAPH_REPORT.md`](../../../tests/contracts/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +50 | −41 |
| [`tests/contracts/.graphify/graph.svg`](../../../tests/contracts/.graphify/graph.svg) | Modified | 🔄 generated | +5133 | −2181 |
| [`tests/contracts/README.md`](../../../tests/contracts/README.md) | Modified | [13-17](../../../tests/contracts/README.md#L13), [21-23](../../../tests/contracts/README.md#L21), [38-44](../../../tests/contracts/README.md#L38), [53-57](../../../tests/contracts/README.md#L53), [61-62](../../../tests/contracts/README.md#L61), [68](../../../tests/contracts/README.md#L68), [80-89](../../../tests/contracts/README.md#L80), [105-112](../../../tests/contracts/README.md#L105), [127-139](../../../tests/contracts/README.md#L127), [143-144](../../../tests/contracts/README.md#L143), [151-152](../../../tests/contracts/README.md#L151), [154](../../../tests/contracts/README.md#L154), [156](../../../tests/contracts/README.md#L156), [158-163](../../../tests/contracts/README.md#L158), [184-201](../../../tests/contracts/README.md#L184), [212-214](../../../tests/contracts/README.md#L212), [222-223](../../../tests/contracts/README.md#L222), [233-237](../../../tests/contracts/README.md#L233) | +94 | −36 |
| [`tests/contracts/language_packs/conftest.py`](../../../tests/contracts/language_packs/conftest.py) | Added | [1-68](../../../tests/contracts/language_packs/conftest.py#L1) | +68 | −0 |
| [`tests/contracts/language_packs/fakes/fake_language_pack.py`](../../../tests/contracts/language_packs/fakes/fake_language_pack.py) | Added | [1-79](../../../tests/contracts/language_packs/fakes/fake_language_pack.py#L1) | +79 | −0 |
| [`tests/contracts/language_packs/fakes/incomplete_language_pack.py`](../../../tests/contracts/language_packs/fakes/incomplete_language_pack.py) | Added | [1-16](../../../tests/contracts/language_packs/fakes/incomplete_language_pack.py#L1) | +16 | −0 |
| [`tests/contracts/language_packs/language_pack_contract.py`](../../../tests/contracts/language_packs/language_pack_contract.py) | Added | [1-146](../../../tests/contracts/language_packs/language_pack_contract.py#L1) | +146 | −0 |
| [`tests/contracts/language_packs/test_language_pack_contract.py`](../../../tests/contracts/language_packs/test_language_pack_contract.py) | Added | [1-48](../../../tests/contracts/language_packs/test_language_pack_contract.py#L1) | +48 | −0 |
| [`tests/contracts/language_packs/test_language_pack_contract_failures.py`](../../../tests/contracts/language_packs/test_language_pack_contract_failures.py) | Added | [1-29](../../../tests/contracts/language_packs/test_language_pack_contract_failures.py#L1) | +29 | −0 |
| [`tests/contracts/language_packs/test_language_pack_registration.py`](../../../tests/contracts/language_packs/test_language_pack_registration.py) | Added | [1-49](../../../tests/contracts/language_packs/test_language_pack_registration.py#L1) | +49 | −0 |
| [`tests/exceptions/test_exception_catalog.py`](../../../tests/exceptions/test_exception_catalog.py) | Modified | [45-46](../../../tests/exceptions/test_exception_catalog.py#L45) | +2 | −0 |
| [`tests/models/config/harness_config/test_harness_config.py`](../../../tests/models/config/harness_config/test_harness_config.py) | Modified | [153](../../../tests/models/config/harness_config/test_harness_config.py#L153) | +1 | −1 |
| [`tests/models/language_packs/ci_steps/test_ci_step.py`](../../../tests/models/language_packs/ci_steps/test_ci_step.py) | Added | [1-104](../../../tests/models/language_packs/ci_steps/test_ci_step.py#L1) | +104 | −0 |
| [`tests/models/language_packs/code_items/test_code_item.py`](../../../tests/models/language_packs/code_items/test_code_item.py) | Added | [1-101](../../../tests/models/language_packs/code_items/test_code_item.py#L1) | +101 | −0 |
| [`tests/models/language_packs/descriptions/test_description.py`](../../../tests/models/language_packs/descriptions/test_description.py) | Added | [1-137](../../../tests/models/language_packs/descriptions/test_description.py#L1) | +137 | −0 |
| [`tests/models/language_packs/exceptions/test_language_pack_errors.py`](../../../tests/models/language_packs/exceptions/test_language_pack_errors.py) | Added | [1-73](../../../tests/models/language_packs/exceptions/test_language_pack_errors.py#L1) | +73 | −0 |
| [`tests/models/language_packs/recognitions/test_recognition.py`](../../../tests/models/language_packs/recognitions/test_recognition.py) | Added | [1-94](../../../tests/models/language_packs/recognitions/test_recognition.py#L1) | +94 | −0 |
| [`tests/models/language_packs/relative_paths/test_relative_path.py`](../../../tests/models/language_packs/relative_paths/test_relative_path.py) | Added | [1-27](../../../tests/models/language_packs/relative_paths/test_relative_path.py#L1) | +27 | −0 |
| [`tests/models/language_packs/rules/test_rule.py`](../../../tests/models/language_packs/rules/test_rule.py) | Added | [1-91](../../../tests/models/language_packs/rules/test_rule.py#L1) | +91 | −0 |
| [`tests/models/language_packs/settings/test_setting.py`](../../../tests/models/language_packs/settings/test_setting.py) | Added | [1-125](../../../tests/models/language_packs/settings/test_setting.py#L1) | +125 | −0 |
| [`tests/models/language_packs/skeleton_files/test_skeleton_file.py`](../../../tests/models/language_packs/skeleton_files/test_skeleton_file.py) | Added | [1-126](../../../tests/models/language_packs/skeleton_files/test_skeleton_file.py#L1) | +126 | −0 |
| [`tests/models/language_packs/test_enums.py`](../../../tests/models/language_packs/test_enums.py) | Added | [1-37](../../../tests/models/language_packs/test_enums.py#L1) | +37 | −0 |
| [`tests/models/language_packs/toolchain_commands/test_toolchain_command.py`](../../../tests/models/language_packs/toolchain_commands/test_toolchain_command.py) | Added | [1-108](../../../tests/models/language_packs/toolchain_commands/test_toolchain_command.py#L1) | +108 | −0 |
| [`tests/packs/test_language_name.py`](../../../tests/packs/test_language_name.py) | Added | [1-108](../../../tests/packs/test_language_name.py#L1) | +108 | −0 |
| [`tests/packs/test_language_pack.py`](../../../tests/packs/test_language_pack.py) | Added | [1-92](../../../tests/packs/test_language_pack.py#L1) | +92 | −0 |
| **66 files** | | | **+8508** | **−2261** |
<!-- /changes -->

- [`src/hscaffold/packs/language_pack.py`](../../../src/hscaffold/packs/language_pack.py), lines [`23-207`](../../../src/hscaffold/packs/language_pack.py#L23-L207): the interface, its version, operation names and registry contract.
- [`src/hscaffold/models/language_packs/`](../../../src/hscaffold/models/language_packs/enums.py): the models, enums, `RelativePath` and the `SELanguagePackError` family, one folder per entity with its exceptions beside it.
- [`src/hscaffold/models/config/harness_config/harness_config.py`](../../../src/hscaffold/models/config/harness_config/harness_config.py), line [`57`](../../../src/hscaffold/models/config/harness_config/harness_config.py#L57): the message no longer names `python` or `typescript` (AC4). Its README ([`README.md`](../../../src/hscaffold/models/config/README.md)) follows.
- [`tests/contracts/language_packs/`](../../../tests/contracts/language_packs/language_pack_contract.py): the contract, its fake and incomplete packs, and the three test files. [`tests/contracts/README.md`](../../../tests/contracts/README.md) and its graph are redrawn.
- [`tests/models/language_packs/`](../../../tests/models/language_packs/test_enums.py): tests of every model, the enums, `RelativePath` and the errors; [`test_exception_catalog.py`](../../../tests/exceptions/test_exception_catalog.py) and [`test_harness_config.py`](../../../tests/models/config/harness_config/test_harness_config.py) follow the new exceptions and the new message.
- [`tests/packs/test_language_pack.py`](../../../tests/packs/test_language_pack.py) and [`tests/packs/test_language_name.py`](../../../tests/packs/test_language_name.py): tests of the interface and the language-name scan.

## 🧪 How to test it

```bash
uv run pytest tests/contracts/language_packs tests/packs tests/models/language_packs -n 2
uv run ruff check src tests && uv run mypy src
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 4079 passed, 10 skipped.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [mypy](tests-evidences/mypy.txt): clean.
- [onto develop](tests-evidences/onto-develop.txt) and [reused verdict](tests-evidences/reused-verdict.txt): the checks on the ticket's own changes merged onto `origin/develop`.
- [ticket refs](tests-evidences/ticket-refs.txt): the references of TICKET.md resolve.

## 🧐 Assumptions accepted

- The model names (PackDescription, ToolchainCommand, SkeletonFile, PackSetting, CodeItem) and SELanguagePackError are Proposed in I-T02-01 and are followed; the ticket adds only PackRecognition, PackRule and CiStep, which the operation table needs as outputs.
- The roadmap row names no use case or business rule, so the criteria cite REQ-T02-01, I-T02-01 and I-T01-03 (TKT-8).
- The P0 registry already exists; the ticket only registers the kind `language-pack` with its contract, and `src/hscaffold/registry/` is untouched.
- The first interface version is `1`, the example of I-T01-03 (Proposed).
- The interface has every operation of I-T02-01, not only the five of the roadmap row: twelve, because the page's table lists twelve where the ticket says eleven.
- Running on Windows, macOS and Linux (NFR-PLAT-09) is judged by CI: paths are POSIX and relative, and the CI matrix is not this ticket's work.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/packs/README.md`](../../../src/hscaffold/packs/README.md), [`src/hscaffold/models/README.md`](../../../src/hscaffold/models/README.md) | `packs/README.md` is still the P0 stub and says nothing of `LanguagePack`, its twelve operations, the contract or the suite. `models/README.md` does not list `language_packs/`. Bring both to the root README shape with the Mermaid diagram. |
| [`src/hscaffold/models/language_packs/settings/setting.py`](../../../src/hscaffold/models/language_packs/settings/setting.py) | `PackSetting` puts its validators under a "Publicly Exposed Methods" banner, as `SkeletonFile` does. The sibling models have none. Remove the banner. |
| [`src/hscaffold/models/language_packs/rules/rule.py`](../../../src/hscaffold/models/language_packs/rules/rule.py), [`src/hscaffold/models/language_packs/code_items/code_item.py`](../../../src/hscaffold/models/language_packs/code_items/code_item.py) | `PackRule` and `CodeItem` list `model_config` under Attributes and declare it before their constants. Use one order: constants, `model_config`, fields. |
| [`src/hscaffold/models/language_packs/exceptions/language_pack_errors.py`](../../../src/hscaffold/models/language_packs/exceptions/language_pack_errors.py), [`tests/models/language_packs/exceptions/test_language_pack_errors.py`](../../../tests/models/language_packs/exceptions/test_language_pack_errors.py) | `SELanguagePackSettingsUnreadableError` has only `pack_id`, `cause` and `action`, so file and line live in the cause text. Consider typed `file` and `line` attributes; T2.02 and T2.03 may decide. |
| [`src/hscaffold/packs/language_pack.py`](../../../src/hscaffold/packs/language_pack.py), [`tests/packs/test_language_pack.py`](../../../tests/packs/test_language_pack.py) | `CONTRACT` uses `["1"]` instead of `INTERFACE_VERSION`. `EXPECTED_OPERATIONS` is a module-level constant in the test: move it into a `ClassVar`. |
| [`tests/packs/test_language_name.py`](../../../tests/packs/test_language_name.py) | It mirrors no source file. A scanner with a broken fixture in `tests/conventions/`, or a clearer name, would fit better. |
