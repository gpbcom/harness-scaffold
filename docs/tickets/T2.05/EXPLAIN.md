# 🎫 T2.05: Wizard steps and their prompts

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `hscaffold init` shows the welcome screen and a machine check, refuses a folder that holds a project, then asks the six steps: project, languages with their toolchain, Git host, project-management tool, AI coding tools with their scope, and modules.
- A question whose answer `harness.yaml` already holds from the requirements interview is shown "from the interview" and can be kept or asked again.
- Packs and adapters offered are those the registry holds, third-party ones included, and the engine names none of them.
- Nothing is written to the folder. Ctrl+C ends the run with the new exit code 130.

## 🏗️ How it works

1. **Registration:** the Typer application registers `InitCommand` after the doctor command, in [`src/hscaffold/commands/hscaffold.py:101`](../../../src/hscaffold/commands/hscaffold.py#L101).
2. **The command:** `init` logs, builds `SetupWizard` with the folder and the version, runs it and leaves with its exit code, with no logic of its own, in [`src/hscaffold/commands/init/init.py:55`](../../../src/hscaffold/commands/init/init.py#L55).
3. **Terminal check:** `SetupWizard.init` refuses a run with no interactive terminal, in [`src/hscaffold/modules/setup/wizards/wizard.py:116`](../../../src/hscaffold/modules/setup/wizards/wizard.py#L116). A `KeyboardInterrupt` there returns `ExitCode.CANCELLED` ([`src/hscaffold/exceptions/enums.py:18`](../../../src/hscaffold/exceptions/enums.py#L18)).
4. **Welcome:** `_welcome` runs the machine check, shows it, requires the failures that matter, checks the folder and waits, in [`src/hscaffold/modules/setup/wizards/wizard.py:82`](../../../src/hscaffold/modules/setup/wizards/wizard.py#L82).
   - `MachineCheck.check` returns system, terminal, Git and write access ([`src/hscaffold/modules/setup/machines/machine_check.py:131`](../../../src/hscaffold/modules/setup/machines/machine_check.py#L131)); `require` raises on a missing Git or an unwritable folder ([`src/hscaffold/modules/setup/machines/machine_check.py:140`](../../../src/hscaffold/modules/setup/machines/machine_check.py#L140)).
   - `WelcomeScreen` prints each result as a word then its name, never colour alone ([`src/hscaffold/modules/setup/welcomes/welcome_screen.py:41`](../../../src/hscaffold/modules/setup/welcomes/welcome_screen.py#L41), [`:61`](../../../src/hscaffold/modules/setup/welcomes/welcome_screen.py#L61)).
   - `FolderCheck.check` refuses a folder with a project or a finished setup, BR-F1-04 ([`src/hscaffold/modules/setup/folders/folder_check.py:39`](../../../src/hscaffold/modules/setup/folders/folder_check.py#L39)).
5. **Interview answers:** `_steps` first reads the answers of `harness.yaml` through `InterviewAnswers.read` ([`src/hscaffold/modules/setup/interviews/interview_answers.py:143`](../../../src/hscaffold/modules/setup/interviews/interview_answers.py#L143)), which uses the new `read_data` of the config file, parsing without validating ([`src/hscaffold/config/harness_config_file.py:161`](../../../src/hscaffold/config/harness_config_file.py#L161)). Each key becomes a validated model, held in `WizardAnswers` ([`src/hscaffold/models/setup/wizard_answers/wizard_answers.py:23`](../../../src/hscaffold/models/setup/wizard_answers/wizard_answers.py#L23)).
6. **The six steps:** `_steps` runs them in order, each returning new answers ([`src/hscaffold/modules/setup/wizards/wizard.py:100`](../../../src/hscaffold/modules/setup/wizards/wizard.py#L100)).
7. **The shared step flow:** `WizardStep.answer` prints the header, then either shows a key answered in the interview and asks "Keep it?" (BR-F11-07) or asks the question, then prints the done line, in [`src/hscaffold/modules/setup/steps/step.py:100`](../../../src/hscaffold/modules/setup/steps/step.py#L100). A No removes the key and asks again.
8. **Each step's `_ask`:**
   - project name and description: [`src/hscaffold/modules/setup/projects/project_step.py:86`](../../../src/hscaffold/modules/setup/projects/project_step.py#L86);
   - languages from the registry's packs ([`src/hscaffold/modules/setup/languages/language_step.py:114`](../../../src/hscaffold/modules/setup/languages/language_step.py#L114)), then the toolchain of a multi-toolchain pack with `default` preselected ([`src/hscaffold/modules/setup/toolchains/toolchain_question.py:81`](../../../src/hscaffold/modules/setup/toolchains/toolchain_question.py#L81));
   - Git host and branches ([`src/hscaffold/modules/setup/git_hosts/git_host_step.py:117`](../../../src/hscaffold/modules/setup/git_hosts/git_host_step.py#L117)), refusing a token-like value through [`src/hscaffold/modules/setup/tokens/token_check.py:46`](../../../src/hscaffold/modules/setup/tokens/token_check.py#L46);
   - project-management tool ([`src/hscaffold/modules/setup/management_tools/management_tool_step.py:166`](../../../src/hscaffold/modules/setup/management_tools/management_tool_step.py#L166));
   - AI tools and their scope ([`src/hscaffold/modules/setup/ai_tools/ai_tool_step.py:146`](../../../src/hscaffold/modules/setup/ai_tools/ai_tool_step.py#L146));
   - modules, with their requirements applied as a fixpoint ([`src/hscaffold/modules/setup/modules/module_step.py:70`](../../../src/hscaffold/modules/setup/modules/module_step.py#L70), [`:98`](../../../src/hscaffold/modules/setup/modules/module_step.py#L98)).

```mermaid
flowchart LR
    C[InitCommand] --> W[SetupWizard.init]
    W --> T{terminal?}
    T -->|no| X[refused]
    T -->|yes| M[MachineCheck + FolderCheck]
    M --> I[InterviewAnswers]
    I --> S[six WizardStep]
    S --> A[WizardAnswers, nothing written]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/commands/README.md`](../../../src/hscaffold/commands/README.md) | Modified | [22-24](../../../src/hscaffold/commands/README.md#L22), [62-63](../../../src/hscaffold/commands/README.md#L62), [84-87](../../../src/hscaffold/commands/README.md#L84), [108-109](../../../src/hscaffold/commands/README.md#L108), [132](../../../src/hscaffold/commands/README.md#L132), [164-176](../../../src/hscaffold/commands/README.md#L164), [183](../../../src/hscaffold/commands/README.md#L183), [194](../../../src/hscaffold/commands/README.md#L194), [212-214](../../../src/hscaffold/commands/README.md#L212), [231](../../../src/hscaffold/commands/README.md#L231), [250-252](../../../src/hscaffold/commands/README.md#L250) | +34 | −6 |
| [`src/hscaffold/commands/hscaffold.py`](../../../src/hscaffold/commands/hscaffold.py) | Modified | [13](../../../src/hscaffold/commands/hscaffold.py#L13), [84](../../../src/hscaffold/commands/hscaffold.py#L84), [101](../../../src/hscaffold/commands/hscaffold.py#L101) | +3 | −1 |
| [`src/hscaffold/commands/init/__init__.py`](../../../src/hscaffold/commands/init/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/commands/init/init.py`](../../../src/hscaffold/commands/init/init.py) | Added | [1-68](../../../src/hscaffold/commands/init/init.py#L1) | +68 | −0 |
| [`src/hscaffold/config/README.md`](../../../src/hscaffold/config/README.md) | Modified | [18-20](../../../src/hscaffold/config/README.md#L18), [57-60](../../../src/hscaffold/config/README.md#L57), [69-70](../../../src/hscaffold/config/README.md#L69), [87-90](../../../src/hscaffold/config/README.md#L87), [94](../../../src/hscaffold/config/README.md#L94), [96](../../../src/hscaffold/config/README.md#L96), [98](../../../src/hscaffold/config/README.md#L98), [100](../../../src/hscaffold/config/README.md#L100) | +17 | −8 |
| [`src/hscaffold/config/harness_config_file.py`](../../../src/hscaffold/config/harness_config_file.py) | Modified | [161-180](../../../src/hscaffold/config/harness_config_file.py#L161) | +20 | −0 |
| [`src/hscaffold/exceptions/README.md`](../../../src/hscaffold/exceptions/README.md) | Modified | [17-18](../../../src/hscaffold/exceptions/README.md#L17), [55-57](../../../src/hscaffold/exceptions/README.md#L55), [84](../../../src/hscaffold/exceptions/README.md#L84), [98-99](../../../src/hscaffold/exceptions/README.md#L98), [140](../../../src/hscaffold/exceptions/README.md#L140) | +9 | −3 |
| [`src/hscaffold/exceptions/enums.py`](../../../src/hscaffold/exceptions/enums.py) | Modified | [12](../../../src/hscaffold/exceptions/enums.py#L12), [18](../../../src/hscaffold/exceptions/enums.py#L18) | +2 | −0 |
| [`src/hscaffold/models/setup/__init__.py`](../../../src/hscaffold/models/setup/__init__.py) | Added | [1](../../../src/hscaffold/models/setup/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/setup/check_results/__init__.py`](../../../src/hscaffold/models/setup/check_results/__init__.py) | Added | [1](../../../src/hscaffold/models/setup/check_results/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/setup/check_results/check_result.py`](../../../src/hscaffold/models/setup/check_results/check_result.py) | Added | [1-109](../../../src/hscaffold/models/setup/check_results/check_result.py#L1) | +109 | −0 |
| [`src/hscaffold/models/setup/check_results/enums.py`](../../../src/hscaffold/models/setup/check_results/enums.py) | Added | [1-19](../../../src/hscaffold/models/setup/check_results/enums.py#L1) | +19 | −0 |
| [`src/hscaffold/models/setup/check_results/exceptions/__init__.py`](../../../src/hscaffold/models/setup/check_results/exceptions/__init__.py) | Added | [1-17](../../../src/hscaffold/models/setup/check_results/exceptions/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/models/setup/check_results/exceptions/check_result_exceptions.py`](../../../src/hscaffold/models/setup/check_results/exceptions/check_result_exceptions.py) | Added | [1-24](../../../src/hscaffold/models/setup/check_results/exceptions/check_result_exceptions.py#L1) | +24 | −0 |
| [`src/hscaffold/models/setup/language_choices/__init__.py`](../../../src/hscaffold/models/setup/language_choices/__init__.py) | Added | [1](../../../src/hscaffold/models/setup/language_choices/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/setup/language_choices/exceptions/__init__.py`](../../../src/hscaffold/models/setup/language_choices/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/setup/language_choices/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/setup/language_choices/exceptions/language_choice_exceptions.py`](../../../src/hscaffold/models/setup/language_choices/exceptions/language_choice_exceptions.py) | Added | [1-20](../../../src/hscaffold/models/setup/language_choices/exceptions/language_choice_exceptions.py#L1) | +20 | −0 |
| [`src/hscaffold/models/setup/language_choices/language_choice.py`](../../../src/hscaffold/models/setup/language_choices/language_choice.py) | Added | [1-104](../../../src/hscaffold/models/setup/language_choices/language_choice.py#L1) | +104 | −0 |
| [`src/hscaffold/models/setup/wizard_answers/__init__.py`](../../../src/hscaffold/models/setup/wizard_answers/__init__.py) | Added | [1](../../../src/hscaffold/models/setup/wizard_answers/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/setup/wizard_answers/exceptions/__init__.py`](../../../src/hscaffold/models/setup/wizard_answers/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/setup/wizard_answers/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/setup/wizard_answers/exceptions/wizard_answers_exceptions.py`](../../../src/hscaffold/models/setup/wizard_answers/exceptions/wizard_answers_exceptions.py) | Added | [1-20](../../../src/hscaffold/models/setup/wizard_answers/exceptions/wizard_answers_exceptions.py#L1) | +20 | −0 |
| [`src/hscaffold/models/setup/wizard_answers/wizard_answers.py`](../../../src/hscaffold/models/setup/wizard_answers/wizard_answers.py) | Added | [1-131](../../../src/hscaffold/models/setup/wizard_answers/wizard_answers.py#L1) | +131 | −0 |
| [`src/hscaffold/modules/setup/README.md`](../../../src/hscaffold/modules/setup/README.md) | Modified | [13-16](../../../src/hscaffold/modules/setup/README.md#L13), [20-24](../../../src/hscaffold/modules/setup/README.md#L20), [39-42](../../../src/hscaffold/modules/setup/README.md#L39), [44-49](../../../src/hscaffold/modules/setup/README.md#L44), [53-62](../../../src/hscaffold/modules/setup/README.md#L53), [66-77](../../../src/hscaffold/modules/setup/README.md#L66), [82-84](../../../src/hscaffold/modules/setup/README.md#L82), [89-91](../../../src/hscaffold/modules/setup/README.md#L89), [94-110](../../../src/hscaffold/modules/setup/README.md#L94), [113-137](../../../src/hscaffold/modules/setup/README.md#L113), [139](../../../src/hscaffold/modules/setup/README.md#L139), [141-163](../../../src/hscaffold/modules/setup/README.md#L141), [165-169](../../../src/hscaffold/modules/setup/README.md#L165), [171-173](../../../src/hscaffold/modules/setup/README.md#L171), [175-180](../../../src/hscaffold/modules/setup/README.md#L175), [182-183](../../../src/hscaffold/modules/setup/README.md#L182), [202](../../../src/hscaffold/modules/setup/README.md#L202), [204-223](../../../src/hscaffold/modules/setup/README.md#L204), [229-230](../../../src/hscaffold/modules/setup/README.md#L229), [234-236](../../../src/hscaffold/modules/setup/README.md#L234) … and 5 more | +162 | −172 |
| [`src/hscaffold/modules/setup/ai_tools/__init__.py`](../../../src/hscaffold/modules/setup/ai_tools/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/ai_tools/ai_tool_step.py`](../../../src/hscaffold/modules/setup/ai_tools/ai_tool_step.py) | Added | [1-215](../../../src/hscaffold/modules/setup/ai_tools/ai_tool_step.py#L1) | +215 | −0 |
| [`src/hscaffold/modules/setup/exceptions/__init__.py`](../../../src/hscaffold/modules/setup/exceptions/__init__.py) | Modified | [12-23](../../../src/hscaffold/modules/setup/exceptions/__init__.py#L12), [33-42](../../../src/hscaffold/modules/setup/exceptions/__init__.py#L33) | +22 | −0 |
| [`src/hscaffold/modules/setup/exceptions/setup_errors.py`](../../../src/hscaffold/modules/setup/exceptions/setup_errors.py) | Added | [1-108](../../../src/hscaffold/modules/setup/exceptions/setup_errors.py#L1) | +108 | −0 |
| [`src/hscaffold/modules/setup/folders/__init__.py`](../../../src/hscaffold/modules/setup/folders/__init__.py) | Added | [1](../../../src/hscaffold/modules/setup/folders/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/modules/setup/folders/folder_check.py`](../../../src/hscaffold/modules/setup/folders/folder_check.py) | Added | [1-71](../../../src/hscaffold/modules/setup/folders/folder_check.py#L1) | +71 | −0 |
| [`src/hscaffold/modules/setup/git_hosts/__init__.py`](../../../src/hscaffold/modules/setup/git_hosts/__init__.py) | Added | [1](../../../src/hscaffold/modules/setup/git_hosts/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/modules/setup/git_hosts/git_host_step.py`](../../../src/hscaffold/modules/setup/git_hosts/git_host_step.py) | Added | [1-144](../../../src/hscaffold/modules/setup/git_hosts/git_host_step.py#L1) | +144 | −0 |
| [`src/hscaffold/modules/setup/interviews/interview_answers.py`](../../../src/hscaffold/modules/setup/interviews/interview_answers.py) | Added | [1-168](../../../src/hscaffold/modules/setup/interviews/interview_answers.py#L1) | +168 | −0 |
| [`src/hscaffold/modules/setup/languages/__init__.py`](../../../src/hscaffold/modules/setup/languages/__init__.py) | Added | [1](../../../src/hscaffold/modules/setup/languages/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/modules/setup/languages/language_step.py`](../../../src/hscaffold/modules/setup/languages/language_step.py) | Added | [1-232](../../../src/hscaffold/modules/setup/languages/language_step.py#L1) | +232 | −0 |
| [`src/hscaffold/modules/setup/machines/__init__.py`](../../../src/hscaffold/modules/setup/machines/__init__.py) | Added | [1](../../../src/hscaffold/modules/setup/machines/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/modules/setup/machines/machine_check.py`](../../../src/hscaffold/modules/setup/machines/machine_check.py) | Added | [1-164](../../../src/hscaffold/modules/setup/machines/machine_check.py#L1) | +164 | −0 |
| [`src/hscaffold/modules/setup/management_tools/__init__.py`](../../../src/hscaffold/modules/setup/management_tools/__init__.py) | Added | [1](../../../src/hscaffold/modules/setup/management_tools/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/modules/setup/management_tools/management_tool_step.py`](../../../src/hscaffold/modules/setup/management_tools/management_tool_step.py) | Added | [1-202](../../../src/hscaffold/modules/setup/management_tools/management_tool_step.py#L1) | +202 | −0 |
| [`src/hscaffold/modules/setup/modules/__init__.py`](../../../src/hscaffold/modules/setup/modules/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/modules/module_step.py`](../../../src/hscaffold/modules/setup/modules/module_step.py) | Added | [1-143](../../../src/hscaffold/modules/setup/modules/module_step.py#L1) | +143 | −0 |
| [`src/hscaffold/modules/setup/projects/__init__.py`](../../../src/hscaffold/modules/setup/projects/__init__.py) | Added | [1](../../../src/hscaffold/modules/setup/projects/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/modules/setup/projects/project_step.py`](../../../src/hscaffold/modules/setup/projects/project_step.py) | Added | [1-112](../../../src/hscaffold/modules/setup/projects/project_step.py#L1) | +112 | −0 |
| [`src/hscaffold/modules/setup/steps/__init__.py`](../../../src/hscaffold/modules/setup/steps/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/steps/step.py`](../../../src/hscaffold/modules/setup/steps/step.py) | Added | [1-126](../../../src/hscaffold/modules/setup/steps/step.py#L1) | +126 | −0 |
| [`src/hscaffold/modules/setup/tokens/__init__.py`](../../../src/hscaffold/modules/setup/tokens/__init__.py) | Added | [1](../../../src/hscaffold/modules/setup/tokens/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/modules/setup/tokens/token_check.py`](../../../src/hscaffold/modules/setup/tokens/token_check.py) | Added | [1-68](../../../src/hscaffold/modules/setup/tokens/token_check.py#L1) | +68 | −0 |
| [`src/hscaffold/modules/setup/toolchains/__init__.py`](../../../src/hscaffold/modules/setup/toolchains/__init__.py) | Added | [1](../../../src/hscaffold/modules/setup/toolchains/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/modules/setup/toolchains/toolchain_question.py`](../../../src/hscaffold/modules/setup/toolchains/toolchain_question.py) | Added | [1-104](../../../src/hscaffold/modules/setup/toolchains/toolchain_question.py#L1) | +104 | −0 |
| [`src/hscaffold/modules/setup/welcomes/__init__.py`](../../../src/hscaffold/modules/setup/welcomes/__init__.py) | Added | [1](../../../src/hscaffold/modules/setup/welcomes/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/modules/setup/welcomes/welcome_screen.py`](../../../src/hscaffold/modules/setup/welcomes/welcome_screen.py) | Added | [1-90](../../../src/hscaffold/modules/setup/welcomes/welcome_screen.py#L1) | +90 | −0 |
| [`src/hscaffold/modules/setup/wizards/__init__.py`](../../../src/hscaffold/modules/setup/wizards/__init__.py) | Added | [1](../../../src/hscaffold/modules/setup/wizards/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/modules/setup/wizards/wizard.py`](../../../src/hscaffold/modules/setup/wizards/wizard.py) | Added | [1-138](../../../src/hscaffold/modules/setup/wizards/wizard.py#L1) | +138 | −0 |
| [`tests/commands/test_hscaffold.py`](../../../tests/commands/test_hscaffold.py) | Modified | [54-58](../../../tests/commands/test_hscaffold.py#L54) | +5 | −0 |
| [`tests/config/test_harness_config_file.py`](../../../tests/config/test_harness_config_file.py) | Modified | [272-304](../../../tests/config/test_harness_config_file.py#L272) | +33 | −0 |
| [`tests/exceptions/test_enums.py`](../../../tests/exceptions/test_enums.py) | Modified | [11-17](../../../tests/exceptions/test_enums.py#L11), [28-30](../../../tests/exceptions/test_enums.py#L28) | +10 | −2 |
| [`tests/models/setup/check_results/test_check_result.py`](../../../tests/models/setup/check_results/test_check_result.py) | Added | [1-97](../../../tests/models/setup/check_results/test_check_result.py#L1) | +97 | −0 |
| [`tests/models/setup/check_results/test_enums.py`](../../../tests/models/setup/check_results/test_enums.py) | Added | [1-26](../../../tests/models/setup/check_results/test_enums.py#L1) | +26 | −0 |
| [`tests/models/setup/language_choices/test_language_choice.py`](../../../tests/models/setup/language_choices/test_language_choice.py) | Added | [1-88](../../../tests/models/setup/language_choices/test_language_choice.py#L1) | +88 | −0 |
| [`tests/models/setup/wizard_answers/test_wizard_answers.py`](../../../tests/models/setup/wizard_answers/test_wizard_answers.py) | Added | [1-123](../../../tests/models/setup/wizard_answers/test_wizard_answers.py#L1) | +123 | −0 |
| [`tests/setup/ai_tools/test_ai_tool_step.py`](../../../tests/setup/ai_tools/test_ai_tool_step.py) | Added | [1-178](../../../tests/setup/ai_tools/test_ai_tool_step.py#L1) | +178 | −0 |
| [`tests/setup/commands/test_init.py`](../../../tests/setup/commands/test_init.py) | Added | [1-98](../../../tests/setup/commands/test_init.py#L1) | +98 | −0 |
| [`tests/setup/exceptions/test_setup_errors.py`](../../../tests/setup/exceptions/test_setup_errors.py) | Added | [1-73](../../../tests/setup/exceptions/test_setup_errors.py#L1) | +73 | −0 |
| [`tests/setup/folders/test_folder_check.py`](../../../tests/setup/folders/test_folder_check.py) | Added | [1-80](../../../tests/setup/folders/test_folder_check.py#L1) | +80 | −0 |
| [`tests/setup/git_hosts/test_git_host_step.py`](../../../tests/setup/git_hosts/test_git_host_step.py) | Added | [1-90](../../../tests/setup/git_hosts/test_git_host_step.py#L1) | +90 | −0 |
| [`tests/setup/interviews/test_interview_answers.py`](../../../tests/setup/interviews/test_interview_answers.py) | Added | [1-62](../../../tests/setup/interviews/test_interview_answers.py#L1) | +62 | −0 |
| [`tests/setup/languages/conftest.py`](../../../tests/setup/languages/conftest.py) | Added | [1-67](../../../tests/setup/languages/conftest.py#L1) | +67 | −0 |
| [`tests/setup/languages/fakes/multi_toolchain_pack.py`](../../../tests/setup/languages/fakes/multi_toolchain_pack.py) | Added | [1-76](../../../tests/setup/languages/fakes/multi_toolchain_pack.py#L1) | +76 | −0 |
| [`tests/setup/languages/fakes/single_toolchain_pack.py`](../../../tests/setup/languages/fakes/single_toolchain_pack.py) | Added | [1-62](../../../tests/setup/languages/fakes/single_toolchain_pack.py#L1) | +62 | −0 |
| [`tests/setup/languages/test_language_registration.py`](../../../tests/setup/languages/test_language_registration.py) | Added | [1-78](../../../tests/setup/languages/test_language_registration.py#L1) | +78 | −0 |
| [`tests/setup/languages/test_language_step.py`](../../../tests/setup/languages/test_language_step.py) | Added | [1-182](../../../tests/setup/languages/test_language_step.py#L1) | +182 | −0 |
| [`tests/setup/machines/test_machine_check.py`](../../../tests/setup/machines/test_machine_check.py) | Added | [1-117](../../../tests/setup/machines/test_machine_check.py#L1) | +117 | −0 |
| [`tests/setup/management_tools/test_management_tool_step.py`](../../../tests/setup/management_tools/test_management_tool_step.py) | Added | [1-125](../../../tests/setup/management_tools/test_management_tool_step.py#L1) | +125 | −0 |
| [`tests/setup/modules/test_module_step.py`](../../../tests/setup/modules/test_module_step.py) | Added | [1-129](../../../tests/setup/modules/test_module_step.py#L1) | +129 | −0 |
| [`tests/setup/projects/test_project_step.py`](../../../tests/setup/projects/test_project_step.py) | Added | [1-77](../../../tests/setup/projects/test_project_step.py#L1) | +77 | −0 |
| [`tests/setup/steps/fixed_step.py`](../../../tests/setup/steps/fixed_step.py) | Added | [1-34](../../../tests/setup/steps/fixed_step.py#L1) | +34 | −0 |
| [`tests/setup/steps/test_step.py`](../../../tests/setup/steps/test_step.py) | Added | [1-92](../../../tests/setup/steps/test_step.py#L1) | +92 | −0 |
| [`tests/setup/tokens/test_token_check.py`](../../../tests/setup/tokens/test_token_check.py) | Added | [1-50](../../../tests/setup/tokens/test_token_check.py#L1) | +50 | −0 |
| [`tests/setup/toolchains/test_toolchain_question.py`](../../../tests/setup/toolchains/test_toolchain_question.py) | Added | [1-94](../../../tests/setup/toolchains/test_toolchain_question.py#L1) | +94 | −0 |
| [`tests/setup/welcomes/test_welcome_screen.py`](../../../tests/setup/welcomes/test_welcome_screen.py) | Added | [1-91](../../../tests/setup/welcomes/test_welcome_screen.py#L1) | +91 | −0 |
| [`tests/setup/wizards/wizard/conftest.py`](../../../tests/setup/wizards/wizard/conftest.py) | Added | [1-60](../../../tests/setup/wizards/wizard/conftest.py#L1) | +60 | −0 |
| [`tests/setup/wizards/wizard/test_wizard_flow.py`](../../../tests/setup/wizards/wizard/test_wizard_flow.py) | Added | [1-45](../../../tests/setup/wizards/wizard/test_wizard_flow.py#L1) | +45 | −0 |
| [`tests/setup/wizards/wizard/test_wizard_interview.py`](../../../tests/setup/wizards/wizard/test_wizard_interview.py) | Added | [1-26](../../../tests/setup/wizards/wizard/test_wizard_interview.py#L1) | +26 | −0 |
| [`tests/setup/wizards/wizard/test_wizard_refusals.py`](../../../tests/setup/wizards/wizard/test_wizard_refusals.py) | Added | [1-57](../../../tests/setup/wizards/wizard/test_wizard_refusals.py#L1) | +57 | −0 |
| **83 files** | | | **+5335** | **−192** |
<!-- /changes -->

- [`src/hscaffold/commands/init/init.py`](../../../src/hscaffold/commands/init/init.py), lines [`17-68`](../../../src/hscaffold/commands/init/init.py#L17-L68), and [`src/hscaffold/commands/hscaffold.py`](../../../src/hscaffold/commands/hscaffold.py): the `init` command and its registration, with the command README updated.
- [`src/hscaffold/config/harness_config_file.py`](../../../src/hscaffold/config/harness_config_file.py), from line [`161`](../../../src/hscaffold/config/harness_config_file.py#L161): `read_data`, reading `harness.yaml` without validating it, so the interview's partial file can be read. `load` is untouched.
- [`src/hscaffold/exceptions/enums.py`](../../../src/hscaffold/exceptions/enums.py), line [`18`](../../../src/hscaffold/exceptions/enums.py#L18): `ExitCode.CANCELLED = 130`.
- [`src/hscaffold/models/setup/`](../../../src/hscaffold/models/setup/__init__.py): the models `CheckResult` and `CheckStatus` ([`check_result.py`](../../../src/hscaffold/models/setup/check_results/check_result.py)), `LanguageChoice` ([`language_choice.py`](../../../src/hscaffold/models/setup/language_choices/language_choice.py)) and `WizardAnswers`, each with its exceptions.
- [`src/hscaffold/modules/setup/`](../../../src/hscaffold/modules/setup/README.md): one folder per entity: machine check, folder check, welcome screen, token check, interview answers, the step base class, the six steps, the toolchain question and the wizard; the grouped errors are in [`setup_errors.py`](../../../src/hscaffold/modules/setup/exceptions/setup_errors.py).
- READMEs of `commands/`, `config/`, `exceptions/` and `modules/setup/`: describe the new flow.
- `tests/`: a test file per source file, under [`tests/setup/`](../../../tests/setup/wizards/wizard/test_wizard_flow.py) and [`tests/models/setup/`](../../../tests/models/setup/check_results/test_check_result.py), plus additions to [`tests/commands/test_hscaffold.py`](../../../tests/commands/test_hscaffold.py), [`tests/config/test_harness_config_file.py`](../../../tests/config/test_harness_config_file.py) and [`tests/exceptions/test_enums.py`](../../../tests/exceptions/test_enums.py). The pseudo-terminal test of `init` is [`tests/setup/commands/test_init.py`](../../../tests/setup/commands/test_init.py).

## 🧪 How to test it

```bash
uv run pytest tests/setup tests/models/setup tests/commands tests/config tests/exceptions -n 2
uv run pytest tests/conventions -n 2
uv run mypy src tests --exclude '^tests/(harness|ci)/'
uv run ruff check src tests
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 5827 passed, 13 skipped.
- [mypy](tests-evidences/mypy.txt): clean.
- [ruff check](tests-evidences/ruff-check.txt): clean.
- [ruff format](tests-evidences/ruff-format.txt): clean.
- [Rebased onto develop](tests-evidences/onto-develop.txt) and [ticket references](tests-evidences/ticket-refs.txt).

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`tests/setup/languages/test_language_step.py`](../../../tests/setup/languages/test_language_step.py) | Add a test over `Registry()` that checks the languages step lists Python and TypeScript with the tools of their first toolchain, and a test that picks both and checks the toolchain question of each multi-toolchain pack preselects `default`. |
| [`src/hscaffold/modules/setup/toolchains/toolchain_question.py`](../../../src/hscaffold/modules/setup/toolchains/toolchain_question.py), [`src/hscaffold/modules/setup/steps/step.py`](../../../src/hscaffold/modules/setup/steps/step.py) | Write the subtitle header before each toolchain question, or drop the unused subtitle parameter. |
| [`src/hscaffold/commands/README.md`](../../../src/hscaffold/commands/README.md) | Split the bullet: a folder that holds a project exits 1, and no terminal exits 2. |
| [`src/hscaffold/models/README.md`](../../../src/hscaffold/models/README.md) | Add `models/setup/README.md` in the root README's shape, and list `setup/` in `models/README.md`. |
| [`tests/setup/commands/test_init.py`](../../../tests/setup/commands/test_init.py) | Poll the master with select and a deadline, then kill the child on timeout. |
| [`src/hscaffold/modules/setup/tokens/token_check.py`](../../../src/hscaffold/modules/setup/tokens/token_check.py), [`src/hscaffold/modules/setup/modules/module_step.py`](../../../src/hscaffold/modules/setup/modules/module_step.py), [`src/hscaffold/modules/setup/management_tools/management_tool_step.py`](../../../src/hscaffold/modules/setup/management_tools/management_tool_step.py) | Move them to a YAML catalogue loaded by a `YamlCatalog` model in a later ticket. |
| [`src/hscaffold/modules/setup/folders/folder_check.py`](../../../src/hscaffold/modules/setup/folders/folder_check.py) | Make sure T2.09 adds the setup-state file to the ignored names, with a test. |
| [`src/hscaffold/modules/setup/README.md`](../../../src/hscaffold/modules/setup/README.md) | Mermaid nodes s1 and s2 still read '1 Project' and '2 Languages and toolchain'. Use 'Step 1 of 5: Project' and 'Step 2 of 5: Languages and toolchain' like the others. |
