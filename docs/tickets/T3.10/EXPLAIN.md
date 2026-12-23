# 🎫 T3.10: HTML mock-ups of every screen state from the screen, entity and persona specifications

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `hscaffold spec gui mockups` draws one HTML mock-up for each state of each screen, per device and persona, in the project's design tokens.
- A mock-up is written only when a headless browser opens it with no console error and its visible text holds no real-looking e-mail address, phone number or card number.
- Each file carries the fingerprint of its sources and the generating command in `<meta>` tags, and is written whole or not at all, so a second run changes no file.
- A project with no declared graphical interface gets a message that the capability is off, exit 0 and no file.

## 🏗️ How it works

1. **The command:** `SpecMockupsCommand` registers the `gui` group with its options and calls the module, with no logic, in [`src/hscaffold/command/spec/mockups.py:80`](../../../src/hscaffold/command/spec/mockups.py#L80). [`src/hscaffold/command/spec/spec.py:93`](../../../src/hscaffold/command/spec/spec.py#L93) registers it under `spec`.
2. **The flow:** `SpecMockups.mockups` is the entry point, in [`src/hscaffold/module/spec/mockup/mockup.py:596`](../../../src/hscaffold/module/spec/mockup/mockup.py#L596). It writes the off message and returns 0 when no interface is declared, then checks that a browser can be launched.
3. **The states:** `ScreenStateReader` reads the `## States` table of each screen page, one `ScreenState` per row; a refused row drops its whole page and becomes a problem in the report, in [`src/hscaffold/module/spec/mockup/state/state.py:154`](../../../src/hscaffold/module/spec/mockup/state/state.py#L154). The model is [`src/hscaffold/model/module/spec/mockup/state/state.py:25`](../../../src/hscaffold/model/module/spec/mockup/state/state.py#L25).
4. **The targets:** `targets` expands each state into one `Mockup` per device and persona ([`mockup.py:544`](../../../src/hscaffold/module/spec/mockup/mockup.py#L544), model in [`src/hscaffold/model/module/spec/mockup/mockup.py:23`](../../../src/hscaffold/model/module/spec/mockup/mockup.py#L23)).
5. **The fingerprint:** `MockupSources.fingerprint` hashes the sources, the screen page, the linked pages and the tokens file, in [`src/hscaffold/module/spec/mockup/source/source.py:91`](../../../src/hscaffold/module/spec/mockup/source/source.py#L91). A file whose stamp equals it is kept ([`mockup.py:243`](../../../src/hscaffold/module/spec/mockup/mockup.py#L243)).
6. **The drawing:** with an AI tool, `MockupGeneration` builds a brief from the template and runs the agent, in [`src/hscaffold/module/spec/mockup/generation/generation.py:131`](../../../src/hscaffold/module/spec/mockup/generation/generation.py#L131) and [`:163`](../../../src/hscaffold/module/spec/mockup/generation/generation.py#L163). The agents run in parallel under a limit ([`mockup.py:490`](../../../src/hscaffold/module/spec/mockup/mockup.py#L490)). With no tool, `MockupSkeleton` fills a placeholder page with the entity's fields ([`src/hscaffold/module/spec/mockup/skeleton/skeleton.py:72`](../../../src/hscaffold/module/spec/mockup/skeleton/skeleton.py#L72)).
7. **The stamp and the staging:** `MockupFile.stamp` adds the `<meta>` tags ([`src/hscaffold/module/spec/mockup/file/file.py:106`](../../../src/hscaffold/module/spec/mockup/file/file.py#L106)) and the page is staged beside its target.
8. **The checks:** `PrivacyScan.scan` looks at the visible text only ([`src/hscaffold/module/spec/mockup/privacy/privacy.py:230`](../../../src/hscaffold/module/spec/mockup/privacy/privacy.py#L230)), with the catalogue of [`src/hscaffold/conf/app.yaml:7472`](../../../src/hscaffold/conf/app.yaml#L7472). `MockupBrowser` opens every staged file in Chromium, blocks remote requests and records console errors ([`src/hscaffold/module/spec/mockup/browser/browser.py:138`](../../../src/hscaffold/module/spec/mockup/browser/browser.py#L138)).
9. **The write:** `_settle` writes the clean files with `MockupFile.write` (temporary file then replace, [`file.py:145`](../../../src/hscaffold/module/spec/mockup/file/file.py#L145)) and removes the staging files, in [`mockup.py:363`](../../../src/hscaffold/module/spec/mockup/mockup.py#L363). An unclean page is drawn once more, then fails.
10. **The report:** `MockupReport.write_results` prints the text or JSON report ([`src/hscaffold/module/spec/mockup/report/report.py:102`](../../../src/hscaffold/module/spec/mockup/report/report.py#L102)); the exit code is 1 if any mock-up failed. Errors are in [`src/hscaffold/module/spec/mockup/exception/spec_mockup_errors.py:11`](../../../src/hscaffold/module/spec/mockup/exception/spec_mockup_errors.py#L11).

```mermaid
flowchart LR
    C[SpecMockupsCommand] --> M[SpecMockups.mockups]
    M --> S[ScreenStateReader]
    M --> F{fresh?}
    F -- no --> G[MockupGeneration or MockupSkeleton]
    G --> P[PrivacyScan]
    P --> B[MockupBrowser]
    B --> W[MockupFile.write]
    M --> R[MockupReport]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`.github/workflows/ci.yml`](../../../.github/workflows/ci.yml) | Modified | [131-132](../../../.github/workflows/ci.yml#L131) | +2 | −0 |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [9](../../../pyproject.toml#L9) | +1 | −1 |
| [`src/hscaffold/command/.graphify/graph.svg`](../../../src/hscaffold/command/.graphify/graph.svg) | Modified | 🔄 generated | +7521 | −6903 |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [38-40](../../../src/hscaffold/command/README.md#L38), [238-241](../../../src/hscaffold/command/README.md#L238), [535-551](../../../src/hscaffold/command/README.md#L535), [666](../../../src/hscaffold/command/README.md#L666), [680-682](../../../src/hscaffold/command/README.md#L680), [728](../../../src/hscaffold/command/README.md#L728), [788-789](../../../src/hscaffold/command/README.md#L788), [937-944](../../../src/hscaffold/command/README.md#L937) | +39 | −3 |
| [`src/hscaffold/command/spec/mockups.py`](../../../src/hscaffold/command/spec/mockups.py) | Added | [1-116](../../../src/hscaffold/command/spec/mockups.py#L1) | +116 | −0 |
| [`src/hscaffold/command/spec/spec.py`](../../../src/hscaffold/command/spec/spec.py) | Modified | [14](../../../src/hscaffold/command/spec/spec.py#L14), [93](../../../src/hscaffold/command/spec/spec.py#L93) | +2 | −0 |
| [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) | Modified | [64-65](../../../src/hscaffold/conf/README.md#L64), [102](../../../src/hscaffold/conf/README.md#L102), [129](../../../src/hscaffold/conf/README.md#L129), [209](../../../src/hscaffold/conf/README.md#L209) | +5 | −2 |
| [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) | Modified | [7471-7476](../../../src/hscaffold/conf/app.yaml#L7471) | +6 | −0 |
| [`src/hscaffold/conf/templates/spec/mockup/brief.md`](../../../src/hscaffold/conf/templates/spec/mockup/brief.md) | Added | [1-34](../../../src/hscaffold/conf/templates/spec/mockup/brief.md#L1) | +34 | −0 |
| [`src/hscaffold/conf/templates/spec/mockup/skeleton.html`](../../../src/hscaffold/conf/templates/spec/mockup/skeleton.html) | Added | [1-23](../../../src/hscaffold/conf/templates/spec/mockup/skeleton.html#L1) | +23 | −0 |
| [`src/hscaffold/model/module/spec/.graphify/graph.svg`](../../../src/hscaffold/model/module/spec/.graphify/graph.svg) | Modified | 🔄 generated | +17120 | −11367 |
| [`src/hscaffold/model/module/spec/README.md`](../../../src/hscaffold/model/module/spec/README.md) | Modified | [28](../../../src/hscaffold/model/module/spec/README.md#L28), [60](../../../src/hscaffold/model/module/spec/README.md#L60), [574-612](../../../src/hscaffold/model/module/spec/README.md#L574), [619-622](../../../src/hscaffold/model/module/spec/README.md#L619), [713-738](../../../src/hscaffold/model/module/spec/README.md#L713), [781-785](../../../src/hscaffold/model/module/spec/README.md#L781) | +76 | −6 |
| [`src/hscaffold/model/module/spec/mockup/__init__.py`](../../../src/hscaffold/model/module/spec/mockup/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/mockup/enums.py`](../../../src/hscaffold/model/module/spec/mockup/enums.py) | Added | [1-34](../../../src/hscaffold/model/module/spec/mockup/enums.py#L1) | +34 | −0 |
| [`src/hscaffold/model/module/spec/mockup/exception/__init__.py`](../../../src/hscaffold/model/module/spec/mockup/exception/__init__.py) | Added | [1-25](../../../src/hscaffold/model/module/spec/mockup/exception/__init__.py#L1) | +25 | −0 |
| [`src/hscaffold/model/module/spec/mockup/exception/mockup_exceptions.py`](../../../src/hscaffold/model/module/spec/mockup/exception/mockup_exceptions.py) | Added | [1-39](../../../src/hscaffold/model/module/spec/mockup/exception/mockup_exceptions.py#L1) | +39 | −0 |
| [`src/hscaffold/model/module/spec/mockup/mockup.py`](../../../src/hscaffold/model/module/spec/mockup/mockup.py) | Added | [1-232](../../../src/hscaffold/model/module/spec/mockup/mockup.py#L1) | +232 | −0 |
| [`src/hscaffold/model/module/spec/mockup/privacy/__init__.py`](../../../src/hscaffold/model/module/spec/mockup/privacy/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/mockup/privacy/enums.py`](../../../src/hscaffold/model/module/spec/mockup/privacy/enums.py) | Added | [1-19](../../../src/hscaffold/model/module/spec/mockup/privacy/enums.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/spec/mockup/privacy/exception/__init__.py`](../../../src/hscaffold/model/module/spec/mockup/privacy/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/module/spec/mockup/privacy/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/spec/mockup/privacy/exception/mockup_privacy_exceptions.py`](../../../src/hscaffold/model/module/spec/mockup/privacy/exception/mockup_privacy_exceptions.py) | Added | [1-19](../../../src/hscaffold/model/module/spec/mockup/privacy/exception/mockup_privacy_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/spec/mockup/privacy/finding/__init__.py`](../../../src/hscaffold/model/module/spec/mockup/privacy/finding/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/mockup/privacy/finding/exception/__init__.py`](../../../src/hscaffold/model/module/spec/mockup/privacy/finding/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/model/module/spec/mockup/privacy/finding/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/model/module/spec/mockup/privacy/finding/exception/privacy_finding_exceptions.py`](../../../src/hscaffold/model/module/spec/mockup/privacy/finding/exception/privacy_finding_exceptions.py) | Added | [1-15](../../../src/hscaffold/model/module/spec/mockup/privacy/finding/exception/privacy_finding_exceptions.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/spec/mockup/privacy/finding/finding.py`](../../../src/hscaffold/model/module/spec/mockup/privacy/finding/finding.py) | Added | [1-64](../../../src/hscaffold/model/module/spec/mockup/privacy/finding/finding.py#L1) | +64 | −0 |
| [`src/hscaffold/model/module/spec/mockup/privacy/privacy.py`](../../../src/hscaffold/model/module/spec/mockup/privacy/privacy.py) | Added | [1-121](../../../src/hscaffold/model/module/spec/mockup/privacy/privacy.py#L1) | +121 | −0 |
| [`src/hscaffold/model/module/spec/mockup/render/__init__.py`](../../../src/hscaffold/model/module/spec/mockup/render/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/mockup/render/exception/__init__.py`](../../../src/hscaffold/model/module/spec/mockup/render/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/module/spec/mockup/render/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/spec/mockup/render/exception/mockup_render_exceptions.py`](../../../src/hscaffold/model/module/spec/mockup/render/exception/mockup_render_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/module/spec/mockup/render/exception/mockup_render_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/spec/mockup/render/render.py`](../../../src/hscaffold/model/module/spec/mockup/render/render.py) | Added | [1-142](../../../src/hscaffold/model/module/spec/mockup/render/render.py#L1) | +142 | −0 |
| [`src/hscaffold/model/module/spec/mockup/result/__init__.py`](../../../src/hscaffold/model/module/spec/mockup/result/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/mockup/result/exception/__init__.py`](../../../src/hscaffold/model/module/spec/mockup/result/exception/__init__.py) | Added | [1-23](../../../src/hscaffold/model/module/spec/mockup/result/exception/__init__.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/spec/mockup/result/exception/mockup_result_exceptions.py`](../../../src/hscaffold/model/module/spec/mockup/result/exception/mockup_result_exceptions.py) | Added | [1-35](../../../src/hscaffold/model/module/spec/mockup/result/exception/mockup_result_exceptions.py#L1) | +35 | −0 |
| [`src/hscaffold/model/module/spec/mockup/result/result.py`](../../../src/hscaffold/model/module/spec/mockup/result/result.py) | Added | [1-178](../../../src/hscaffold/model/module/spec/mockup/result/result.py#L1) | +178 | −0 |
| [`src/hscaffold/model/module/spec/mockup/state/__init__.py`](../../../src/hscaffold/model/module/spec/mockup/state/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/mockup/state/exception/__init__.py`](../../../src/hscaffold/model/module/spec/mockup/state/exception/__init__.py) | Added | [1-29](../../../src/hscaffold/model/module/spec/mockup/state/exception/__init__.py#L1) | +29 | −0 |
| [`src/hscaffold/model/module/spec/mockup/state/exception/screen_state_exceptions.py`](../../../src/hscaffold/model/module/spec/mockup/state/exception/screen_state_exceptions.py) | Added | [1-47](../../../src/hscaffold/model/module/spec/mockup/state/exception/screen_state_exceptions.py#L1) | +47 | −0 |
| [`src/hscaffold/model/module/spec/mockup/state/state.py`](../../../src/hscaffold/model/module/spec/mockup/state/state.py) | Added | [1-355](../../../src/hscaffold/model/module/spec/mockup/state/state.py#L1) | +355 | −0 |
| [`src/hscaffold/module/spec/.graphify/graph.svg`](../../../src/hscaffold/module/spec/.graphify/graph.svg) | Modified | 🔄 generated | +28562 | −21332 |
| [`src/hscaffold/module/spec/README.md`](../../../src/hscaffold/module/spec/README.md) | Modified | [32](../../../src/hscaffold/module/spec/README.md#L32), [75-76](../../../src/hscaffold/module/spec/README.md#L75), [97-100](../../../src/hscaffold/module/spec/README.md#L97), [206-219](../../../src/hscaffold/module/spec/README.md#L206), [909-997](../../../src/hscaffold/module/spec/README.md#L909), [1004](../../../src/hscaffold/module/spec/README.md#L1004), [1127-1159](../../../src/hscaffold/module/spec/README.md#L1127), [1299-1304](../../../src/hscaffold/module/spec/README.md#L1299) | +150 | −2 |
| [`src/hscaffold/module/spec/mockup/__init__.py`](../../../src/hscaffold/module/spec/mockup/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/mockup/browser/__init__.py`](../../../src/hscaffold/module/spec/mockup/browser/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/mockup/browser/browser.py`](../../../src/hscaffold/module/spec/mockup/browser/browser.py) | Added | [1-218](../../../src/hscaffold/module/spec/mockup/browser/browser.py#L1) | +218 | −0 |
| [`src/hscaffold/module/spec/mockup/browser/factory/__init__.py`](../../../src/hscaffold/module/spec/mockup/browser/factory/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/mockup/browser/factory/factory.py`](../../../src/hscaffold/module/spec/mockup/browser/factory/factory.py) | Added | [1-48](../../../src/hscaffold/module/spec/mockup/browser/factory/factory.py#L1) | +48 | −0 |
| [`src/hscaffold/module/spec/mockup/exception/__init__.py`](../../../src/hscaffold/module/spec/mockup/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/module/spec/mockup/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/module/spec/mockup/exception/spec_mockup_errors.py`](../../../src/hscaffold/module/spec/mockup/exception/spec_mockup_errors.py) | Added | [1-68](../../../src/hscaffold/module/spec/mockup/exception/spec_mockup_errors.py#L1) | +68 | −0 |
| [`src/hscaffold/module/spec/mockup/file/__init__.py`](../../../src/hscaffold/module/spec/mockup/file/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/mockup/file/file.py`](../../../src/hscaffold/module/spec/mockup/file/file.py) | Added | [1-187](../../../src/hscaffold/module/spec/mockup/file/file.py#L1) | +187 | −0 |
| [`src/hscaffold/module/spec/mockup/generation/__init__.py`](../../../src/hscaffold/module/spec/mockup/generation/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/mockup/generation/generation.py`](../../../src/hscaffold/module/spec/mockup/generation/generation.py) | Added | [1-208](../../../src/hscaffold/module/spec/mockup/generation/generation.py#L1) | +208 | −0 |
| [`src/hscaffold/module/spec/mockup/mockup.py`](../../../src/hscaffold/module/spec/mockup/mockup.py) | Added | [1-644](../../../src/hscaffold/module/spec/mockup/mockup.py#L1) | +644 | −0 |
| [`src/hscaffold/module/spec/mockup/privacy/__init__.py`](../../../src/hscaffold/module/spec/mockup/privacy/__init__.py) | Added | [1](../../../src/hscaffold/module/spec/mockup/privacy/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/spec/mockup/privacy/privacy.py`](../../../src/hscaffold/module/spec/mockup/privacy/privacy.py) | Added | [1-248](../../../src/hscaffold/module/spec/mockup/privacy/privacy.py#L1) | +248 | −0 |
| [`src/hscaffold/module/spec/mockup/report/__init__.py`](../../../src/hscaffold/module/spec/mockup/report/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/mockup/report/report.py`](../../../src/hscaffold/module/spec/mockup/report/report.py) | Added | [1-128](../../../src/hscaffold/module/spec/mockup/report/report.py#L1) | +128 | −0 |
| [`src/hscaffold/module/spec/mockup/skeleton/__init__.py`](../../../src/hscaffold/module/spec/mockup/skeleton/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/mockup/skeleton/skeleton.py`](../../../src/hscaffold/module/spec/mockup/skeleton/skeleton.py) | Added | [1-100](../../../src/hscaffold/module/spec/mockup/skeleton/skeleton.py#L1) | +100 | −0 |
| [`src/hscaffold/module/spec/mockup/source/__init__.py`](../../../src/hscaffold/module/spec/mockup/source/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/mockup/source/source.py`](../../../src/hscaffold/module/spec/mockup/source/source.py) | Added | [1-110](../../../src/hscaffold/module/spec/mockup/source/source.py#L1) | +110 | −0 |
| [`src/hscaffold/module/spec/mockup/state/__init__.py`](../../../src/hscaffold/module/spec/mockup/state/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/mockup/state/state.py`](../../../src/hscaffold/module/spec/mockup/state/state.py) | Added | [1-231](../../../src/hscaffold/module/spec/mockup/state/state.py#L1) | +231 | −0 |
| [`tests/command/spec/mockup/test_command.py`](../../../tests/command/spec/mockup/test_command.py) | Added | [1-88](../../../tests/command/spec/mockup/test_command.py#L1) | +88 | −0 |
| [`tests/command/spec/test_spec.py`](../../../tests/command/spec/test_spec.py) | Modified | [82](../../../tests/command/spec/test_spec.py#L82), [86-87](../../../tests/command/spec/test_spec.py#L86) | +3 | −3 |
| [`tests/model/module/spec/mockup/privacy/finding/test_finding.py`](../../../tests/model/module/spec/mockup/privacy/finding/test_finding.py) | Added | [1-87](../../../tests/model/module/spec/mockup/privacy/finding/test_finding.py#L1) | +87 | −0 |
| [`tests/model/module/spec/mockup/privacy/test_enums.py`](../../../tests/model/module/spec/mockup/privacy/test_enums.py) | Added | [1-23](../../../tests/model/module/spec/mockup/privacy/test_enums.py#L1) | +23 | −0 |
| [`tests/model/module/spec/mockup/privacy/test_privacy.py`](../../../tests/model/module/spec/mockup/privacy/test_privacy.py) | Added | [1-133](../../../tests/model/module/spec/mockup/privacy/test_privacy.py#L1) | +133 | −0 |
| [`tests/model/module/spec/mockup/render/test_render.py`](../../../tests/model/module/spec/mockup/render/test_render.py) | Added | [1-134](../../../tests/model/module/spec/mockup/render/test_render.py#L1) | +134 | −0 |
| [`tests/model/module/spec/mockup/result/test_result.py`](../../../tests/model/module/spec/mockup/result/test_result.py) | Added | [1-136](../../../tests/model/module/spec/mockup/result/test_result.py#L1) | +136 | −0 |
| [`tests/model/module/spec/mockup/state/test_state.py`](../../../tests/model/module/spec/mockup/state/test_state.py) | Added | [1-189](../../../tests/model/module/spec/mockup/state/test_state.py#L1) | +189 | −0 |
| [`tests/model/module/spec/mockup/test_enums.py`](../../../tests/model/module/spec/mockup/test_enums.py) | Added | [1-37](../../../tests/model/module/spec/mockup/test_enums.py#L1) | +37 | −0 |
| [`tests/model/module/spec/mockup/test_mockup.py`](../../../tests/model/module/spec/mockup/test_mockup.py) | Added | [1-145](../../../tests/model/module/spec/mockup/test_mockup.py#L1) | +145 | −0 |
| [`tests/module/spec/mockup/browser/conftest.py`](../../../tests/module/spec/mockup/browser/conftest.py) | Added | [1-16](../../../tests/module/spec/mockup/browser/conftest.py#L1) | +16 | −0 |
| [`tests/module/spec/mockup/browser/factory/test_factory.py`](../../../tests/module/spec/mockup/browser/factory/test_factory.py) | Added | [1-24](../../../tests/module/spec/mockup/browser/factory/test_factory.py#L1) | +24 | −0 |
| [`tests/module/spec/mockup/browser/test_browser.py`](../../../tests/module/spec/mockup/browser/test_browser.py) | Added | [1-82](../../../tests/module/spec/mockup/browser/test_browser.py#L1) | +82 | −0 |
| [`tests/module/spec/mockup/conftest.py`](../../../tests/module/spec/mockup/conftest.py) | Added | [1-20](../../../tests/module/spec/mockup/conftest.py#L1) | +20 | −0 |
| [`tests/module/spec/mockup/exception/test_mockup_errors.py`](../../../tests/module/spec/mockup/exception/test_mockup_errors.py) | Added | [1-60](../../../tests/module/spec/mockup/exception/test_mockup_errors.py#L1) | +60 | −0 |
| [`tests/module/spec/mockup/file/test_file.py`](../../../tests/module/spec/mockup/file/test_file.py) | Added | [1-145](../../../tests/module/spec/mockup/file/test_file.py#L1) | +145 | −0 |
| [`tests/module/spec/mockup/generation/stand_in_agent.py`](../../../tests/module/spec/mockup/generation/stand_in_agent.py) | Added | [1-33](../../../tests/module/spec/mockup/generation/stand_in_agent.py#L1) | +33 | −0 |
| [`tests/module/spec/mockup/generation/stand_in_tool.py`](../../../tests/module/spec/mockup/generation/stand_in_tool.py) | Added | [1-52](../../../tests/module/spec/mockup/generation/stand_in_tool.py#L1) | +52 | −0 |
| [`tests/module/spec/mockup/generation/test_generation.py`](../../../tests/module/spec/mockup/generation/test_generation.py) | Added | [1-114](../../../tests/module/spec/mockup/generation/test_generation.py#L1) | +114 | −0 |
| [`tests/module/spec/mockup/helpers.py`](../../../tests/module/spec/mockup/helpers.py) | Added | [1-168](../../../tests/module/spec/mockup/helpers.py#L1) | +168 | −0 |
| [`tests/module/spec/mockup/privacy/test_privacy.py`](../../../tests/module/spec/mockup/privacy/test_privacy.py) | Added | [1-146](../../../tests/module/spec/mockup/privacy/test_privacy.py#L1) | +146 | −0 |
| [`tests/module/spec/mockup/report/test_report.py`](../../../tests/module/spec/mockup/report/test_report.py) | Added | [1-130](../../../tests/module/spec/mockup/report/test_report.py#L1) | +130 | −0 |
| [`tests/module/spec/mockup/skeleton/test_skeleton.py`](../../../tests/module/spec/mockup/skeleton/test_skeleton.py) | Added | [1-108](../../../tests/module/spec/mockup/skeleton/test_skeleton.py#L1) | +108 | −0 |
| [`tests/module/spec/mockup/source/test_source.py`](../../../tests/module/spec/mockup/source/test_source.py) | Added | [1-120](../../../tests/module/spec/mockup/source/test_source.py#L1) | +120 | −0 |
| [`tests/module/spec/mockup/state/test_state.py`](../../../tests/module/spec/mockup/state/test_state.py) | Added | [1-128](../../../tests/module/spec/mockup/state/test_state.py#L1) | +128 | −0 |
| [`tests/module/spec/mockup/test_mockup.py`](../../../tests/module/spec/mockup/test_mockup.py) | Added | [1-199](../../../tests/module/spec/mockup/test_mockup.py#L1) | +199 | −0 |
| [`uv.lock`](../../../uv.lock) | Modified | 🔄 generated | +98 | −0 |
| **89 files** | | | **+59930** | **−39619** |
<!-- /changes -->

- [`src/hscaffold/command/spec/mockups.py`](../../../src/hscaffold/command/spec/mockups.py) and [`src/hscaffold/command/spec/spec.py`](../../../src/hscaffold/command/spec/spec.py), lines [`93`](../../../src/hscaffold/command/spec/spec.py#L93): the command class and its registration; it holds no logic.
- [`src/hscaffold/module/spec/mockup/`](../../../src/hscaffold/module/spec/mockup/__init__.py): the flow, one class per folder: [`mockup.py`](../../../src/hscaffold/module/spec/mockup/mockup.py), [`state`](../../../src/hscaffold/module/spec/mockup/state/state.py), [`source`](../../../src/hscaffold/module/spec/mockup/source/source.py), [`generation`](../../../src/hscaffold/module/spec/mockup/generation/generation.py), [`skeleton`](../../../src/hscaffold/module/spec/mockup/skeleton/skeleton.py), [`file`](../../../src/hscaffold/module/spec/mockup/file/file.py), [`privacy`](../../../src/hscaffold/module/spec/mockup/privacy/privacy.py), [`browser`](../../../src/hscaffold/module/spec/mockup/browser/browser.py) with its [factory](../../../src/hscaffold/module/spec/mockup/browser/factory/factory.py), [`report`](../../../src/hscaffold/module/spec/mockup/report/report.py) and the [errors](../../../src/hscaffold/module/spec/mockup/exception/spec_mockup_errors.py).
- [`src/hscaffold/model/module/spec/mockup/`](../../../src/hscaffold/model/module/spec/mockup/mockup.py): the Pydantic models `Mockup`, `ScreenState`, `MockupResult`, `MockupRender`, `MockupPrivacy` and `PrivacyFinding`, each with its own exceptions, and the enums [`enums.py`](../../../src/hscaffold/model/module/spec/mockup/enums.py) and [`privacy/enums.py`](../../../src/hscaffold/model/module/spec/mockup/privacy/enums.py).
- [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml), line [`7472`](../../../src/hscaffold/conf/app.yaml#L7472): the `spec-mockup` privacy catalogue. [`brief.md`](../../../src/hscaffold/conf/templates/spec/mockup/brief.md) and [`skeleton.html`](../../../src/hscaffold/conf/templates/spec/mockup/skeleton.html) are the two templates.
- [`.github/workflows/ci.yml`](../../../.github/workflows/ci.yml), line [`132`](../../../.github/workflows/ci.yml#L132), [`pyproject.toml`](../../../pyproject.toml) and [`uv.lock`](../../../uv.lock): the Playwright dependency and the Chromium install step of the main job.
- READMEs and graphs ([`module/spec`](../../../src/hscaffold/module/spec/README.md), [`model/module/spec`](../../../src/hscaffold/model/module/spec/README.md), [`command`](../../../src/hscaffold/command/README.md), [`conf`](../../../src/hscaffold/conf/README.md)): the mock-up flow, its errors and the catalogue, with the code graphs redrawn (TKT-29).
- [`tests/`](../../../tests/module/spec/mockup/test_mockup.py): tests that mirror each source, the end-to-end flow in [`tests/module/spec/mockup/test_mockup.py`](../../../tests/module/spec/mockup/test_mockup.py) with the helper [`helpers.py`](../../../tests/module/spec/mockup/helpers.py), the models in [`tests/model/module/spec/mockup/`](../../../tests/model/module/spec/mockup/test_mockup.py), and the command in [`tests/command/spec/mockup/test_command.py`](../../../tests/command/spec/mockup/test_command.py).

## 🧪 How to test it

```bash
uv run pytest tests/module/spec/mockup tests/model/module/spec/mockup tests/command/spec -n 2
uv run pytest tests/convention -n 2
```

The first needs Chromium (`uv run playwright install chromium`); the browser tests skip without it. The second shows the new folders obey the layout rules.

## 🧾 Evidence

- [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt), [mypy](tests-evidences/mypy.txt): passed.
- [pytest](tests-evidences/pytest.txt): 24160 passed, 30 skipped. [Harness and CI pytest](tests-evidences/pytest-harness.txt): 3624 passed.
- [Ticket references](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt), [onto develop](tests-evidences/onto-develop.txt), [structure with open tickets](tests-evidences/structure-with-open-tickets.txt): passed. [Verdict](tests-evidences/verdict.json): every check passed.
- [Planner facts](tests-evidences/planner-facts.md): what the planner read.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`brief.md`](../../../src/hscaffold/conf/templates/spec/mockup/brief.md), [`generation.py`](../../../src/hscaffold/module/spec/mockup/generation/generation.py), [`test_generation.py`](../../../tests/module/spec/mockup/generation/test_generation.py) | Rename the placeholder written with an underscore (`answer_key`) to the kebab-case `answer-key` so `TemplateRenderer.fill` fills it, then remove `ANSWER_PLACEHOLDER` and the post-fill `replace`. The brief also hard-codes the reserved domains and `+1 555 01xx`, which duplicates the `spec-mockup.privacy` catalogue: fill them from `MockupPrivacy`. |
| [`mockup.py`](../../../src/hscaffold/module/spec/mockup/mockup.py), [`test_mockup.py`](../../../tests/module/spec/mockup/test_mockup.py) | `_draw_one` catches only `SESpecMockupAgentFailed`, so any other adapter exception breaks `asyncio.gather` and stops the run. In `_settle`, an `OSError` while writing a staging file escapes `mockups()` raw. Turn both into a FAILED result for that one mock-up, with a test each. |
| [`privacy.py`](../../../src/hscaffold/module/spec/mockup/privacy/privacy.py), [`src/hscaffold/model/core/config/interface/gui`](../../../src/hscaffold/model/core/config/interface/gui/config.py) | The project's own `gui.privacy` (extra patterns, its own reserved domains) is not read, only the engine's catalogue. Record it as a known gap, or merge `gui.privacy` into the scan once `harness.yaml`'s model holds it. |
| [`test_privacy.py`](../../../tests/module/spec/mockup/privacy/test_privacy.py) | Add a test for `SESpecMockupPrivacyUnreadable` (an invalid catalogue section), through a temporary `app.yaml` or a seam `AppConfigFile` offers. |
| [`spec_mockup_errors.py`](../../../src/hscaffold/module/spec/mockup/exception/spec_mockup_errors.py), [`README.md`](../../../src/hscaffold/module/spec/README.md), [`test_mockup_errors.py`](../../../tests/module/spec/mockup/exception/test_mockup_errors.py) | `SESpecMockupRenderFailed` belongs to T3.11's screenshots and nothing raises it. Remove it here and let T3.11 add it. |
| [`browser.py`](../../../src/hscaffold/module/spec/mockup/browser/browser.py) | `playwright.async_api` is imported on every `hscaffold` start, through `spec.py`, `mockups.py`, `mockup.py` and `browser.py`: measure `hscaffold --version` against NFR-PERF-01. Also `file:` is allowed for any path, so a generated page can load files outside the mock-ups folder: consider restricting it to the project root. |
| [`test_command.py`](../../../tests/command/spec/mockup/test_command.py) | The source is `command/spec/mockups.py`, so its test should mirror as `tests/command/spec/test_mockups.py`. |
