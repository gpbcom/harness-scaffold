# 🎫 T0.09: Terminal kit: theme, prompts, progress bars, plain and non-interactive output

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Gives the engine one terminal kit: a header, lines with an icon and a word, a summary table, prompts and a progress tracker.
- Decides once, from the environment, whether the output is rich or plain, and whether anyone can answer a prompt.
- Plain output has no colour code and no cursor movement, with an ASCII marker for each icon.
- A prompt with nobody to answer raises an error that names the option or key that gives the answer.
- Text wraps down to 40 columns without breaking a word, or an icon from its word.

## 🏗️ How it works

1. **Probe the terminal:** `ModeProbe` answers whether input is interactive ([`mode_probe.py:119`](../../../src/hscaffold/terminal/modes/mode_probe.py#L119)), whether output is plain (`CI`, `NO_COLOR`, `TERM=dumb`, a non-TTY or a non-UTF-8 encoding, [`mode_probe.py:140`](../../../src/hscaffold/terminal/modes/mode_probe.py#L140)) and the width, never cached, `None` below the minimum ([`mode_probe.py:166`](../../../src/hscaffold/terminal/modes/mode_probe.py#L166)).
2. **Look up the theme:** `ThemeIcons` holds the icon, the word and the ASCII marker of each kind of line ([`theme_icons.py:103-147`](../../../src/hscaffold/terminal/themes/theme_icons.py#L103-L147)); `ThemePalette` holds the colour of each role and builds the rich theme ([`theme_palette.py:76`](../../../src/hscaffold/terminal/themes/theme_palette.py#L76)).
3. **Wrap:** `LineWrapper.wrap` splits on line breaks and wraps each line greedily ([`line_wrapper.py:93`](../../../src/hscaffold/terminal/lines/line_wrapper.py#L93)). `_wrap_line` swaps the spaces of the `keep` text for a glue character, splits, then swaps them back, so a badge never breaks ([`line_wrapper.py:35`](../../../src/hscaffold/terminal/lines/line_wrapper.py#L35)). `cell_width` counts columns, handling U+FE0F ([`line_wrapper.py:69`](../../../src/hscaffold/terminal/lines/line_wrapper.py#L69)).
4. **Print:** `TerminalConsole` builds a rich console, with no colour when plain ([`console.py:137`](../../../src/hscaffold/terminal/consoles/console.py#L137)), and prints a header ([`console.py:169`](../../../src/hscaffold/terminal/consoles/console.py#L169)), a badged line ([`console.py:182`](../../../src/hscaffold/terminal/consoles/console.py#L182)), a table ([`console.py:208`](../../../src/hscaffold/terminal/consoles/console.py#L208)) and reads an answer ([`console.py:231`](../../../src/hscaffold/terminal/consoles/console.py#L231)).
5. **Ask:** `Prompt.ask` first checks the probe. With nobody to answer it returns the unattended answer or raises through `_no_answer`, which names the option or key ([`prompt.py:114`](../../../src/hscaffold/terminal/prompts/prompt.py#L114), [`prompt.py:90`](../../../src/hscaffold/terminal/prompts/prompt.py#L90)). Otherwise it reads, shows the help line on `?`, parses and asks again until the answer is valid. Subclasses only build the question and parse: [`ConfirmPrompt`](../../../src/hscaffold/terminal/prompts/prompt_confirm.py), [`TextPrompt`](../../../src/hscaffold/terminal/prompts/prompt_text.py), [`ChoicePrompt`](../../../src/hscaffold/terminal/prompts/choices/prompt_choice.py) and [`MultipleChoicePrompt`](../../../src/hscaffold/terminal/prompts/choices/prompt_multiple_choice.py).
6. **Summarise:** `SummaryTable` collects answers and file groups, then shows them ([`summary_table.py:68-88`](../../../src/hscaffold/terminal/summaries/summary_table.py#L68-L88)).
7. **Track progress:** `begin_step` refuses a second running step ([`progress_tracker.py:187`](../../../src/hscaffold/terminal/progress/progress_tracker.py#L187)). In plain mode it writes one start line with the badge kept whole; in rich mode it starts a transient `Live`. `advance` counts units and redraws at a limited rate ([`progress_tracker.py:231`](../../../src/hscaffold/terminal/progress/progress_tracker.py#L231)). `end_step` stops the `Live` and writes the end line as done, failed or skipped ([`progress_tracker.py:251`](../../../src/hscaffold/terminal/progress/progress_tracker.py#L251), [`progress_tracker.py:151`](../../../src/hscaffold/terminal/progress/progress_tracker.py#L151)).
8. **Fail:** errors are in [`terminal_errors.py`](../../../src/hscaffold/terminal/exceptions/terminal_errors.py), each with a cause and an action.

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [9](../../../pyproject.toml#L9), [46](../../../pyproject.toml#L46) | +2 | −2 |
| [`src/hscaffold/README.md`](../../../src/hscaffold/README.md) | Modified | [24-27](../../../src/hscaffold/README.md#L24), [122](../../../src/hscaffold/README.md#L122) | +5 | −3 |
| [`src/hscaffold/terminal/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/terminal/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +60 | −29 |
| [`src/hscaffold/terminal/.graphify/graph.svg`](../../../src/hscaffold/terminal/.graphify/graph.svg) | Modified | 🔄 generated | +6970 | −970 |
| [`src/hscaffold/terminal/README.md`](../../../src/hscaffold/terminal/README.md) | Modified | [13-14](../../../src/hscaffold/terminal/README.md#L13), [20-22](../../../src/hscaffold/terminal/README.md#L20), [48-53](../../../src/hscaffold/terminal/README.md#L48), [71-85](../../../src/hscaffold/terminal/README.md#L71), [100-108](../../../src/hscaffold/terminal/README.md#L100), [111-143](../../../src/hscaffold/terminal/README.md#L111), [155-158](../../../src/hscaffold/terminal/README.md#L155), [173-183](../../../src/hscaffold/terminal/README.md#L173), [196-220](../../../src/hscaffold/terminal/README.md#L196), [227-230](../../../src/hscaffold/terminal/README.md#L227), [234-238](../../../src/hscaffold/terminal/README.md#L234), [240-242](../../../src/hscaffold/terminal/README.md#L240) | +120 | −24 |
| [`src/hscaffold/terminal/consoles/__init__.py`](../../../src/hscaffold/terminal/consoles/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/terminal/consoles/console.py`](../../../src/hscaffold/terminal/consoles/console.py) | Added | [1-252](../../../src/hscaffold/terminal/consoles/console.py#L1) | +252 | −0 |
| [`src/hscaffold/terminal/exceptions/__init__.py`](../../../src/hscaffold/terminal/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/terminal/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/terminal/exceptions/terminal_errors.py`](../../../src/hscaffold/terminal/exceptions/terminal_errors.py) | Added | [1-30](../../../src/hscaffold/terminal/exceptions/terminal_errors.py#L1) | +30 | −0 |
| [`src/hscaffold/terminal/lines/__init__.py`](../../../src/hscaffold/terminal/lines/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/terminal/lines/line_wrapper.py`](../../../src/hscaffold/terminal/lines/line_wrapper.py) | Added | [1-117](../../../src/hscaffold/terminal/lines/line_wrapper.py#L1) | +117 | −0 |
| [`src/hscaffold/terminal/modes/__init__.py`](../../../src/hscaffold/terminal/modes/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/terminal/modes/mode_probe.py`](../../../src/hscaffold/terminal/modes/mode_probe.py) | Added | [1-188](../../../src/hscaffold/terminal/modes/mode_probe.py#L1) | +188 | −0 |
| [`src/hscaffold/terminal/progress/__init__.py`](../../../src/hscaffold/terminal/progress/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/terminal/progress/enums.py`](../../../src/hscaffold/terminal/progress/enums.py) | Added | [1-23](../../../src/hscaffold/terminal/progress/enums.py#L1) | +23 | −0 |
| [`src/hscaffold/terminal/progress/progress_tracker.py`](../../../src/hscaffold/terminal/progress/progress_tracker.py) | Added | [1-278](../../../src/hscaffold/terminal/progress/progress_tracker.py#L1) | +278 | −0 |
| [`src/hscaffold/terminal/prompts/__init__.py`](../../../src/hscaffold/terminal/prompts/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/terminal/prompts/choices/__init__.py`](../../../src/hscaffold/terminal/prompts/choices/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/terminal/prompts/choices/prompt_choice.py`](../../../src/hscaffold/terminal/prompts/choices/prompt_choice.py) | Added | [1-76](../../../src/hscaffold/terminal/prompts/choices/prompt_choice.py#L1) | +76 | −0 |
| [`src/hscaffold/terminal/prompts/choices/prompt_multiple_choice.py`](../../../src/hscaffold/terminal/prompts/choices/prompt_multiple_choice.py) | Added | [1-90](../../../src/hscaffold/terminal/prompts/choices/prompt_multiple_choice.py#L1) | +90 | −0 |
| [`src/hscaffold/terminal/prompts/enums.py`](../../../src/hscaffold/terminal/prompts/enums.py) | Added | [1-19](../../../src/hscaffold/terminal/prompts/enums.py#L1) | +19 | −0 |
| [`src/hscaffold/terminal/prompts/prompt.py`](../../../src/hscaffold/terminal/prompts/prompt.py) | Added | [1-139](../../../src/hscaffold/terminal/prompts/prompt.py#L1) | +139 | −0 |
| [`src/hscaffold/terminal/prompts/prompt_confirm.py`](../../../src/hscaffold/terminal/prompts/prompt_confirm.py) | Added | [1-85](../../../src/hscaffold/terminal/prompts/prompt_confirm.py#L1) | +85 | −0 |
| [`src/hscaffold/terminal/prompts/prompt_text.py`](../../../src/hscaffold/terminal/prompts/prompt_text.py) | Added | [1-71](../../../src/hscaffold/terminal/prompts/prompt_text.py#L1) | +71 | −0 |
| [`src/hscaffold/terminal/summaries/__init__.py`](../../../src/hscaffold/terminal/summaries/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/terminal/summaries/summary_table.py`](../../../src/hscaffold/terminal/summaries/summary_table.py) | Added | [1-100](../../../src/hscaffold/terminal/summaries/summary_table.py#L1) | +100 | −0 |
| [`src/hscaffold/terminal/themes/__init__.py`](../../../src/hscaffold/terminal/themes/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/terminal/themes/enums.py`](../../../src/hscaffold/terminal/themes/enums.py) | Added | [1-54](../../../src/hscaffold/terminal/themes/enums.py#L1) | +54 | −0 |
| [`src/hscaffold/terminal/themes/theme_icons.py`](../../../src/hscaffold/terminal/themes/theme_icons.py) | Added | [1-188](../../../src/hscaffold/terminal/themes/theme_icons.py#L1) | +188 | −0 |
| [`src/hscaffold/terminal/themes/theme_palette.py`](../../../src/hscaffold/terminal/themes/theme_palette.py) | Added | [1-84](../../../src/hscaffold/terminal/themes/theme_palette.py#L1) | +84 | −0 |
| [`tests/terminal/consoles/conftest.py`](../../../tests/terminal/consoles/conftest.py) | Added | [1-56](../../../tests/terminal/consoles/conftest.py#L1) | +56 | −0 |
| [`tests/terminal/consoles/test_console.py`](../../../tests/terminal/consoles/test_console.py) | Added | [1-195](../../../tests/terminal/consoles/test_console.py#L1) | +195 | −0 |
| [`tests/terminal/consoles/test_console_output.py`](../../../tests/terminal/consoles/test_console_output.py) | Added | [1-61](../../../tests/terminal/consoles/test_console_output.py#L1) | +61 | −0 |
| [`tests/terminal/exceptions/test_terminal_errors.py`](../../../tests/terminal/exceptions/test_terminal_errors.py) | Added | [1-72](../../../tests/terminal/exceptions/test_terminal_errors.py#L1) | +72 | −0 |
| [`tests/terminal/lines/test_line_wrapper.py`](../../../tests/terminal/lines/test_line_wrapper.py) | Added | [1-90](../../../tests/terminal/lines/test_line_wrapper.py#L1) | +90 | −0 |
| [`tests/terminal/modes/test_mode_probe.py`](../../../tests/terminal/modes/test_mode_probe.py) | Added | [1-151](../../../tests/terminal/modes/test_mode_probe.py#L1) | +151 | −0 |
| [`tests/terminal/progress/conftest.py`](../../../tests/terminal/progress/conftest.py) | Added | [1-52](../../../tests/terminal/progress/conftest.py#L1) | +52 | −0 |
| [`tests/terminal/progress/test_enums.py`](../../../tests/terminal/progress/test_enums.py) | Added | [1-20](../../../tests/terminal/progress/test_enums.py#L1) | +20 | −0 |
| [`tests/terminal/progress/test_progress_tracker.py`](../../../tests/terminal/progress/test_progress_tracker.py) | Added | [1-190](../../../tests/terminal/progress/test_progress_tracker.py#L1) | +190 | −0 |
| [`tests/terminal/prompts/choices/conftest.py`](../../../tests/terminal/prompts/choices/conftest.py) | Added | [1-35](../../../tests/terminal/prompts/choices/conftest.py#L1) | +35 | −0 |
| [`tests/terminal/prompts/choices/test_prompt_choice.py`](../../../tests/terminal/prompts/choices/test_prompt_choice.py) | Added | [1-60](../../../tests/terminal/prompts/choices/test_prompt_choice.py#L1) | +60 | −0 |
| [`tests/terminal/prompts/choices/test_prompt_multiple_choice.py`](../../../tests/terminal/prompts/choices/test_prompt_multiple_choice.py) | Added | [1-61](../../../tests/terminal/prompts/choices/test_prompt_multiple_choice.py#L1) | +61 | −0 |
| [`tests/terminal/prompts/conftest.py`](../../../tests/terminal/prompts/conftest.py) | Added | [1-35](../../../tests/terminal/prompts/conftest.py#L1) | +35 | −0 |
| [`tests/terminal/prompts/test_enums.py`](../../../tests/terminal/prompts/test_enums.py) | Added | [1-20](../../../tests/terminal/prompts/test_enums.py#L1) | +20 | −0 |
| [`tests/terminal/prompts/test_prompt.py`](../../../tests/terminal/prompts/test_prompt.py) | Added | [1-66](../../../tests/terminal/prompts/test_prompt.py#L1) | +66 | −0 |
| [`tests/terminal/prompts/test_prompt_confirm.py`](../../../tests/terminal/prompts/test_prompt_confirm.py) | Added | [1-77](../../../tests/terminal/prompts/test_prompt_confirm.py#L1) | +77 | −0 |
| [`tests/terminal/prompts/test_prompt_text.py`](../../../tests/terminal/prompts/test_prompt_text.py) | Added | [1-41](../../../tests/terminal/prompts/test_prompt_text.py#L1) | +41 | −0 |
| [`tests/terminal/screens/conftest.py`](../../../tests/terminal/screens/conftest.py) | Added | [1-20](../../../tests/terminal/screens/conftest.py#L1) | +20 | −0 |
| [`tests/terminal/screens/snapshots/lines-plain-120.txt`](../../../tests/terminal/screens/snapshots/lines-plain-120.txt) | Added | [1-11](../../../tests/terminal/screens/snapshots/lines-plain-120.txt#L1) | +11 | −0 |
| [`tests/terminal/screens/snapshots/lines-plain-40.txt`](../../../tests/terminal/screens/snapshots/lines-plain-40.txt) | Added | [1-29](../../../tests/terminal/screens/snapshots/lines-plain-40.txt#L1) | +29 | −0 |
| [`tests/terminal/screens/snapshots/lines-plain-79.txt`](../../../tests/terminal/screens/snapshots/lines-plain-79.txt) | Added | [1-16](../../../tests/terminal/screens/snapshots/lines-plain-79.txt#L1) | +16 | −0 |
| [`tests/terminal/screens/snapshots/lines-rich-120.txt`](../../../tests/terminal/screens/snapshots/lines-rich-120.txt) | Added | [1-11](../../../tests/terminal/screens/snapshots/lines-rich-120.txt#L1) | +11 | −0 |
| [`tests/terminal/screens/snapshots/lines-rich-40.txt`](../../../tests/terminal/screens/snapshots/lines-rich-40.txt) | Added | [1-30](../../../tests/terminal/screens/snapshots/lines-rich-40.txt#L1) | +30 | −0 |
| [`tests/terminal/screens/snapshots/lines-rich-79.txt`](../../../tests/terminal/screens/snapshots/lines-rich-79.txt) | Added | [1-13](../../../tests/terminal/screens/snapshots/lines-rich-79.txt#L1) | +13 | −0 |
| [`tests/terminal/screens/snapshots/progress-plain-120.txt`](../../../tests/terminal/screens/snapshots/progress-plain-120.txt) | Added | [1-6](../../../tests/terminal/screens/snapshots/progress-plain-120.txt#L1) | +6 | −0 |
| [`tests/terminal/screens/snapshots/progress-plain-40.txt`](../../../tests/terminal/screens/snapshots/progress-plain-40.txt) | Added | [1-10](../../../tests/terminal/screens/snapshots/progress-plain-40.txt#L1) | +10 | −0 |
| [`tests/terminal/screens/snapshots/progress-plain-79.txt`](../../../tests/terminal/screens/snapshots/progress-plain-79.txt) | Added | [1-6](../../../tests/terminal/screens/snapshots/progress-plain-79.txt#L1) | +6 | −0 |
| [`tests/terminal/screens/snapshots/progress-rich-120.txt`](../../../tests/terminal/screens/snapshots/progress-rich-120.txt) | Added | [1-6](../../../tests/terminal/screens/snapshots/progress-rich-120.txt#L1) | +6 | −0 |
| [`tests/terminal/screens/snapshots/progress-rich-40.txt`](../../../tests/terminal/screens/snapshots/progress-rich-40.txt) | Added | [1-70](../../../tests/terminal/screens/snapshots/progress-rich-40.txt#L1) | +70 | −0 |
| [`tests/terminal/screens/snapshots/progress-rich-79.txt`](../../../tests/terminal/screens/snapshots/progress-rich-79.txt) | Added | [1-6](../../../tests/terminal/screens/snapshots/progress-rich-79.txt#L1) | +6 | −0 |
| [`tests/terminal/screens/snapshots/prompt-choice-plain-120.txt`](../../../tests/terminal/screens/snapshots/prompt-choice-plain-120.txt) | Added | [1-5](../../../tests/terminal/screens/snapshots/prompt-choice-plain-120.txt#L1) | +5 | −0 |
| [`tests/terminal/screens/snapshots/prompt-choice-plain-40.txt`](../../../tests/terminal/screens/snapshots/prompt-choice-plain-40.txt) | Added | [1-9](../../../tests/terminal/screens/snapshots/prompt-choice-plain-40.txt#L1) | +9 | −0 |
| [`tests/terminal/screens/snapshots/prompt-choice-plain-79.txt`](../../../tests/terminal/screens/snapshots/prompt-choice-plain-79.txt) | Added | [1-5](../../../tests/terminal/screens/snapshots/prompt-choice-plain-79.txt#L1) | +5 | −0 |
| [`tests/terminal/screens/snapshots/prompt-choice-rich-120.txt`](../../../tests/terminal/screens/snapshots/prompt-choice-rich-120.txt) | Added | [1-5](../../../tests/terminal/screens/snapshots/prompt-choice-rich-120.txt#L1) | +5 | −0 |
| [`tests/terminal/screens/snapshots/prompt-choice-rich-40.txt`](../../../tests/terminal/screens/snapshots/prompt-choice-rich-40.txt) | Added | [1-9](../../../tests/terminal/screens/snapshots/prompt-choice-rich-40.txt#L1) | +9 | −0 |
| [`tests/terminal/screens/snapshots/prompt-choice-rich-79.txt`](../../../tests/terminal/screens/snapshots/prompt-choice-rich-79.txt) | Added | [1-5](../../../tests/terminal/screens/snapshots/prompt-choice-rich-79.txt#L1) | +5 | −0 |
| [`tests/terminal/screens/snapshots/prompt-confirm-plain-120.txt`](../../../tests/terminal/screens/snapshots/prompt-confirm-plain-120.txt) | Added | [1-5](../../../tests/terminal/screens/snapshots/prompt-confirm-plain-120.txt#L1) | +5 | −0 |
| [`tests/terminal/screens/snapshots/prompt-confirm-plain-40.txt`](../../../tests/terminal/screens/snapshots/prompt-confirm-plain-40.txt) | Added | [1-5](../../../tests/terminal/screens/snapshots/prompt-confirm-plain-40.txt#L1) | +5 | −0 |
| [`tests/terminal/screens/snapshots/prompt-confirm-plain-79.txt`](../../../tests/terminal/screens/snapshots/prompt-confirm-plain-79.txt) | Added | [1-5](../../../tests/terminal/screens/snapshots/prompt-confirm-plain-79.txt#L1) | +5 | −0 |
| [`tests/terminal/screens/snapshots/prompt-confirm-rich-120.txt`](../../../tests/terminal/screens/snapshots/prompt-confirm-rich-120.txt) | Added | [1-5](../../../tests/terminal/screens/snapshots/prompt-confirm-rich-120.txt#L1) | +5 | −0 |
| [`tests/terminal/screens/snapshots/prompt-confirm-rich-40.txt`](../../../tests/terminal/screens/snapshots/prompt-confirm-rich-40.txt) | Added | [1-5](../../../tests/terminal/screens/snapshots/prompt-confirm-rich-40.txt#L1) | +5 | −0 |
| [`tests/terminal/screens/snapshots/prompt-confirm-rich-79.txt`](../../../tests/terminal/screens/snapshots/prompt-confirm-rich-79.txt) | Added | [1-5](../../../tests/terminal/screens/snapshots/prompt-confirm-rich-79.txt#L1) | +5 | −0 |
| [`tests/terminal/screens/snapshots/prompt-multiple-choice-plain-120.txt`](../../../tests/terminal/screens/snapshots/prompt-multiple-choice-plain-120.txt) | Added | [1-13](../../../tests/terminal/screens/snapshots/prompt-multiple-choice-plain-120.txt#L1) | +13 | −0 |
| [`tests/terminal/screens/snapshots/prompt-multiple-choice-plain-40.txt`](../../../tests/terminal/screens/snapshots/prompt-multiple-choice-plain-40.txt) | Added | [1-16](../../../tests/terminal/screens/snapshots/prompt-multiple-choice-plain-40.txt#L1) | +16 | −0 |
| [`tests/terminal/screens/snapshots/prompt-multiple-choice-plain-79.txt`](../../../tests/terminal/screens/snapshots/prompt-multiple-choice-plain-79.txt) | Added | [1-13](../../../tests/terminal/screens/snapshots/prompt-multiple-choice-plain-79.txt#L1) | +13 | −0 |
| [`tests/terminal/screens/snapshots/prompt-multiple-choice-rich-120.txt`](../../../tests/terminal/screens/snapshots/prompt-multiple-choice-rich-120.txt) | Added | [1-13](../../../tests/terminal/screens/snapshots/prompt-multiple-choice-rich-120.txt#L1) | +13 | −0 |
| [`tests/terminal/screens/snapshots/prompt-multiple-choice-rich-40.txt`](../../../tests/terminal/screens/snapshots/prompt-multiple-choice-rich-40.txt) | Added | [1-16](../../../tests/terminal/screens/snapshots/prompt-multiple-choice-rich-40.txt#L1) | +16 | −0 |
| [`tests/terminal/screens/snapshots/prompt-multiple-choice-rich-79.txt`](../../../tests/terminal/screens/snapshots/prompt-multiple-choice-rich-79.txt) | Added | [1-13](../../../tests/terminal/screens/snapshots/prompt-multiple-choice-rich-79.txt#L1) | +13 | −0 |
| [`tests/terminal/screens/snapshots/prompt-text-plain-120.txt`](../../../tests/terminal/screens/snapshots/prompt-text-plain-120.txt) | Added | [1-5](../../../tests/terminal/screens/snapshots/prompt-text-plain-120.txt#L1) | +5 | −0 |
| [`tests/terminal/screens/snapshots/prompt-text-plain-40.txt`](../../../tests/terminal/screens/snapshots/prompt-text-plain-40.txt) | Added | [1-8](../../../tests/terminal/screens/snapshots/prompt-text-plain-40.txt#L1) | +8 | −0 |
| [`tests/terminal/screens/snapshots/prompt-text-plain-79.txt`](../../../tests/terminal/screens/snapshots/prompt-text-plain-79.txt) | Added | [1-5](../../../tests/terminal/screens/snapshots/prompt-text-plain-79.txt#L1) | +5 | −0 |
| [`tests/terminal/screens/snapshots/prompt-text-rich-120.txt`](../../../tests/terminal/screens/snapshots/prompt-text-rich-120.txt) | Added | [1-5](../../../tests/terminal/screens/snapshots/prompt-text-rich-120.txt#L1) | +5 | −0 |
| [`tests/terminal/screens/snapshots/prompt-text-rich-40.txt`](../../../tests/terminal/screens/snapshots/prompt-text-rich-40.txt) | Added | [1-8](../../../tests/terminal/screens/snapshots/prompt-text-rich-40.txt#L1) | +8 | −0 |
| [`tests/terminal/screens/snapshots/prompt-text-rich-79.txt`](../../../tests/terminal/screens/snapshots/prompt-text-rich-79.txt) | Added | [1-5](../../../tests/terminal/screens/snapshots/prompt-text-rich-79.txt#L1) | +5 | −0 |
| [`tests/terminal/screens/snapshots/summary-plain-120.txt`](../../../tests/terminal/screens/snapshots/summary-plain-120.txt) | Added | [1-10](../../../tests/terminal/screens/snapshots/summary-plain-120.txt#L1) | +10 | −0 |
| [`tests/terminal/screens/snapshots/summary-plain-40.txt`](../../../tests/terminal/screens/snapshots/summary-plain-40.txt) | Added | [1-10](../../../tests/terminal/screens/snapshots/summary-plain-40.txt#L1) | +10 | −0 |
| [`tests/terminal/screens/snapshots/summary-plain-79.txt`](../../../tests/terminal/screens/snapshots/summary-plain-79.txt) | Added | [1-10](../../../tests/terminal/screens/snapshots/summary-plain-79.txt#L1) | +10 | −0 |
| [`tests/terminal/screens/snapshots/summary-rich-120.txt`](../../../tests/terminal/screens/snapshots/summary-rich-120.txt) | Added | [1-18](../../../tests/terminal/screens/snapshots/summary-rich-120.txt#L1) | +18 | −0 |
| [`tests/terminal/screens/snapshots/summary-rich-40.txt`](../../../tests/terminal/screens/snapshots/summary-rich-40.txt) | Added | [1-10](../../../tests/terminal/screens/snapshots/summary-rich-40.txt#L1) | +10 | −0 |
| [`tests/terminal/screens/snapshots/summary-rich-79.txt`](../../../tests/terminal/screens/snapshots/summary-rich-79.txt) | Added | [1-10](../../../tests/terminal/screens/snapshots/summary-rich-79.txt#L1) | +10 | −0 |
| [`tests/terminal/screens/test_screen_snapshots.py`](../../../tests/terminal/screens/test_screen_snapshots.py) | Added | [1-228](../../../tests/terminal/screens/test_screen_snapshots.py#L1) | +228 | −0 |
| [`tests/terminal/summaries/conftest.py`](../../../tests/terminal/summaries/conftest.py) | Added | [1-31](../../../tests/terminal/summaries/conftest.py#L1) | +31 | −0 |
| [`tests/terminal/summaries/test_summary_table.py`](../../../tests/terminal/summaries/test_summary_table.py) | Added | [1-104](../../../tests/terminal/summaries/test_summary_table.py#L1) | +104 | −0 |
| [`tests/terminal/themes/test_enums.py`](../../../tests/terminal/themes/test_enums.py) | Added | [1-57](../../../tests/terminal/themes/test_enums.py#L1) | +57 | −0 |
| [`tests/terminal/themes/test_theme_icons.py`](../../../tests/terminal/themes/test_theme_icons.py) | Added | [1-97](../../../tests/terminal/themes/test_theme_icons.py#L1) | +97 | −0 |
| [`tests/terminal/themes/test_theme_ownership.py`](../../../tests/terminal/themes/test_theme_ownership.py) | Added | [1-55](../../../tests/terminal/themes/test_theme_ownership.py#L1) | +55 | −0 |
| [`tests/terminal/themes/test_theme_palette.py`](../../../tests/terminal/themes/test_theme_palette.py) | Added | [1-56](../../../tests/terminal/themes/test_theme_palette.py#L1) | +56 | −0 |
| [`uv.lock`](../../../uv.lock) | Modified | 🔄 generated | +2 | −0 |
| **98 files** | | | **+11368** | **−1028** |
<!-- /changes -->

- [`pyproject.toml`](../../../pyproject.toml), [`uv.lock`](../../../uv.lock): `rich` becomes a dependency, and `ℹ` an allowed confusable for the icon set.
- [`src/hscaffold/terminal/modes/`](../../../src/hscaffold/terminal/modes/mode_probe.py): the probe of the terminal.
- [`src/hscaffold/terminal/themes/`](../../../src/hscaffold/terminal/themes/theme_icons.py): icons, ASCII markers, colours, in the kit only.
- [`src/hscaffold/terminal/lines/line_wrapper.py`](../../../src/hscaffold/terminal/lines/line_wrapper.py), lines [`35-66`](../../../src/hscaffold/terminal/lines/line_wrapper.py#L35-L66) and [`93-117`](../../../src/hscaffold/terminal/lines/line_wrapper.py#L93-L117): wrapping with the `keep` argument added after review.
- [`src/hscaffold/terminal/consoles/console.py`](../../../src/hscaffold/terminal/consoles/console.py): the console that prints in rich or plain.
- [`src/hscaffold/terminal/prompts/`](../../../src/hscaffold/terminal/prompts/prompt.py): the prompt base class and its four kinds, with their enums.
- [`src/hscaffold/terminal/summaries/summary_table.py`](../../../src/hscaffold/terminal/summaries/summary_table.py): the summary.
- [`src/hscaffold/terminal/progress/`](../../../src/hscaffold/terminal/progress/progress_tracker.py): the tracker and its step states.
- [`src/hscaffold/terminal/exceptions/terminal_errors.py`](../../../src/hscaffold/terminal/exceptions/terminal_errors.py): the terminal errors.
- [`src/hscaffold/terminal/README.md`](../../../src/hscaffold/terminal/README.md), [`src/hscaffold/README.md`](../../../src/hscaffold/README.md) and the graph files under [`.graphify/`](../../../src/hscaffold/terminal/.graphify/GRAPH_REPORT.md): documentation of the kit.
- [`tests/terminal/`](../../../tests/terminal/screens/test_screen_snapshots.py): one test folder per module, and snapshots of each screen at 40, 79 and 120 columns, rich and plain, such as [`progress-plain-40.txt`](../../../tests/terminal/screens/snapshots/progress-plain-40.txt). The marker check there is strict, with one space between a marker and its word ([`test_screen_snapshots.py:222`](../../../tests/terminal/screens/test_screen_snapshots.py#L222)), and [`test_progress_tracker.py`](../../../tests/terminal/progress/test_progress_tracker.py) checks a badge and its word at 40 columns.

## 🧪 How to test it

```bash
uv run pytest tests/terminal -n 2
uv run ruff check src tests
uv run mypy src
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 1323 passed.
- [pytest of the harness](tests-evidences/pytest-harness.txt): 2504 passed.
- [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt) and [mypy](tests-evidences/mypy.txt): pass.
- [ticket references](tests-evidences/ticket-refs.txt), [merge onto develop](tests-evidences/onto-develop.txt), [plan view](tests-evidences/plan-view.txt) and [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`progress_tracker.py`](../../../src/hscaffold/terminal/progress/progress_tracker.py), [`test_progress_tracker.py`](../../../tests/terminal/progress/test_progress_tracker.py) | If a command raises between `begin_step` and `end_step` in rich mode, the `Live` is never stopped, so the cursor stays hidden and stdout stays redirected. Add a way to close the tracker on failure (a `close()` in a `finally`, or a context manager) and test it. |
| [`progress_tracker.py`](../../../src/hscaffold/terminal/progress/progress_tracker.py) | The class docstring leaves out the instance attributes set in `__init__`: begun, running, name, unit, total, done, advanced, begin_time, last_refresh and live. |
| [`pyproject.toml`](../../../pyproject.toml), [`uv.lock`](../../../uv.lock) | `rich` has no lower bound, but the rich snapshots match its output byte for byte. Pin `rich>=15.0`. |
| [`mode_probe.py`](../../../src/hscaffold/terminal/modes/mode_probe.py), [`console.py`](../../../src/hscaffold/terminal/consoles/console.py) | Below 40 columns the width is unknown, so the rich renderer draws at 80 columns while the output stays rich. The spec's Proposed behaviour is plain lines at 80 columns. Decide once the owner confirms the Proposed item. |
| [`test_theme_ownership.py`](../../../tests/terminal/themes/test_theme_ownership.py) | The scan flags any string constant outside the kit that contains a marker such as `[i]`, `[x]` or `[!]`, docstrings included. Restrict it to non-docstring constants, or match a marker only when followed by its word. |
| [`prompt.py`](../../../src/hscaffold/terminal/prompts/prompt.py) | The cause `No terminal to answer the question: {question}` ends with the question's own `?`. Consider `No terminal to answer "{question}".`. |
| [`README.md`](../../../src/hscaffold/terminal/README.md) | Step 4 (lines 120-121) describes `LineWrapper` as wrapping on spaces only. Add that a kept text, such as a badge, is never broken and moves whole to the next line. |
| [`console.py`](../../../src/hscaffold/terminal/consoles/console.py), [`test_console_output.py`](../../../tests/terminal/consoles/test_console_output.py) | `Console.line` (line 192) wraps `f"{badge} {text}"` without `keep=badge`. Safe today, since the badge opens the line. Pass `keep=badge` so the guarantee holds by construction. |
| [`line_wrapper.py`](../../../src/hscaffold/terminal/lines/line_wrapper.py) | `_wrap_line` glues every occurrence of the kept text and counts the glue character (U+E000) as one column. Add a `Notes:` bullet saying it must never appear in the input. |
