# 🎫 T9.40: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Capture is a registry kind chosen by `gui.capture.driver`, with Playwright an optional extra ([REQ-T12-08](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md), [D61](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)).
- Every driver passes the nine contract tests of the capture interface ([I-T12-01](../../specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md)).
- A project that sets none of the new keys behaves as before ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- Layers only import those below, and an adapter never imports another one ([`AGENT.md`](../../../AGENT.md)).
- No screenshot shows real-looking personal data (BR-F10-06, [UC-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md)).
- No Playwright import or driver class name outside the driver's folder (acceptance criteria 3 and 4 of [TICKET.md](TICKET.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How many drivers Playwright is | One driver that handles both origins | Keep three classes | A larger driver class |
| [📜 D2](#d2) | How the mock-up render uses the interface | Optional `inspect`, interface 1.1 | A required operation | No capability check before the call |
| [📜 D3](#d3) | Where errors and settings live | The model layer | Under the capture adapter folder | The capture error base changes |
| [📜 D4](#d4) | How the privacy refusal reaches a driver | A `ContentScreen` protocol in the constructor | The driver imports the scan | A third-party driver must honour it |
| [📜 D5](#d5) | How a driver is built | One constructor with `CaptureSettings` | A factory per kind of capture | A driver cannot ask for more settings |
| [📜 D6](#d6) | How callers reach a driver | `CaptureDriver` and `CaptureFactory` | Each caller asks the registry | The default name is written in two places |
| [📜 D7](#d7) | How Playwright stays in CI and the binary | Extra `gui`, plus `dev` and `freeze` groups | Change the workflows and packaging | The dependency is listed three times |
| [📜 D8](#d8) | What doctor means by "passed" | The registry's contract check | Run the nine contract tests | A weaker guarantee at run time |
| [📜 D9](#d9) | What the wizard says | A warning when the default cannot load | Stop the setup | Shown to projects with no interface |
| [📜 D10](#d10) | Where the CI tool words live | A `CheckTool` enum | Build the word at run time | A new model folder |
| [📜 D11](#d11) | Where the default driver name is written | The `CaptureConfig` field | `conf/app.yaml` | The default is not in a YAML file |
| [📜 D12](#d12) | Shared base of doctor sections | `DoctorSection` | Two unrelated classes | One more file |
| [📜 D13](#d13) | The documentation navigation test | List the new page | Derive the pages by globbing | A line per new page |
| [📜 D14](#d14) | The pinned registry listing test | Add the new kind to the literal line | Build the line from the enum | A test name that reads loosely |
| [📜 D15](#d15) | Review fix of the README | Describe the code as it is | Change the code to match | No version gate in the engine |

## <a id="d1"></a>📜 D1: How many drivers Playwright is

**Chosen:** one driver, `BrowserCapture`, that dispatches on the origin of the request · **Where:** [`src/hscaffold/extension/adapter/capture/playwright/playwright.py:50`](../../../src/hscaffold/extension/adapter/capture/playwright/playwright.py#L50) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ One merged driver | One name in `gui.capture.driver` serves all three callers, as criterion 3 asks; keeps the name I-T12-01 gives | The class is longer and branches on the origin |
| Keep the three former classes | Smaller classes, less code moved | One registry name cannot choose between three classes |

**Trade-off:** size for one choice per project. The routing is kept apart in two helper classes, for applications and for mock-ups.

**Revisit when:** another engine (Electron or Tauri as its own driver) needs a different implementation; the ticket builds none.

## <a id="d2"></a>📜 D2: How the mock-up render uses the interface

**Chosen:** `Capture.inspect`, optional, the base class raising `SECaptureUnsupportedInterfaceError`; minor version 1 while `INTERFACE_VERSION` stays `"1"` · **Where:** [`src/hscaffold/extension/adapter/capture/capture.py:127-144`](../../../src/hscaffold/extension/adapter/capture/capture.py#L127-L144) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Optional operation | A minor change under I-T12-01's versioning; a driver without it still captures screenshots | The render calls it without asking first, so the refusal comes at the call |
| A required (abstract) operation | Every driver can render mock-ups | A major version change for an operation I-T12-01 does not list |

**Trade-off:** a driver can be installed, pass the contract check and still be refused by the mock-up render. The engine makes no capability check before the call ([`src/hscaffold/module/spec/mockup/browser/browser.py:72`](../../../src/hscaffold/module/spec/mockup/browser/browser.py#L72)).

**Revisit when:** I-T12-01 lists `inspect` or a capability for it.

## <a id="d3"></a>📜 D3: Where errors and settings live

**Chosen:** `model/extension/adapter/capture/`, with `SECaptureError` rebased from `SESpecError` to `SEError` and every exit code unchanged · **Where:** [`src/hscaffold/model/extension/adapter/capture/exception/capture_errors.py:11`](../../../src/hscaffold/model/extension/adapter/capture/exception/capture_errors.py#L11) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ The model layer | Where the other adapters' families live; the extension layer may import it | The capture errors are no longer spec errors |
| Stay in the module layer | No move | The extension layer imports no module |
| A folder under the capture adapter | Beside the code that raises | The `pack-adapter-imports` scanner takes every such folder for an adapter |

**Trade-off:** a changed base class, to respect the layers.

**Revisit when:** not expected.

## <a id="d4"></a>📜 D4: How the privacy refusal reaches a driver

**Chosen:** a `ContentScreen` protocol handed to the constructor; `CaptureFactory` passes `PrivacyScan()` · **Where:** [`src/hscaffold/extension/adapter/capture/screen.py:10`](../../../src/hscaffold/extension/adapter/capture/screen.py#L10), [`src/hscaffold/module/spec/capture/factory/factory.py:57`](../../../src/hscaffold/module/spec/capture/factory/factory.py#L57) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Protocol handed in | The scan stays in the module layer and fits the protocol structurally | A driver must call it itself; the contract test is what checks it |
| The driver imports `PrivacyScan` | No new protocol | The extension layer may not import a module |

**Trade-off:** the refusal depends on each driver using the screen. The contract suite runs on every registered driver and holds the refusal test.

**Revisit when:** the engine should screen the page itself, whatever the driver does.

## <a id="d5"></a>📜 D5: How a driver is built

**Chosen:** every driver takes `(requests, settings, screen, logger)`, with `executable`, `base_url` and `limit` in `CaptureSettings`; the time-out and the clock stay on each request · **Where:** [`src/hscaffold/extension/adapter/capture/capture.py:50-71`](../../../src/hscaffold/extension/adapter/capture/capture.py#L50-L71) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ One constructor | One factory builds any third-party driver | A driver with its own settings has no field for them |
| One factory per kind of capture, as before | Each takes exactly its arguments | The factories named Playwright classes, which criterion 3 forbids |

**Trade-off:** a closed set of settings, forbidding extra keys.

**Revisit when:** a third-party driver needs its own settings.

## <a id="d6"></a>📜 D6: How callers reach a driver

**Chosen:** `CaptureDriver` chooses and resolves the name and words its errors; `CaptureFactory` builds it. Screenshots and mock-ups resolve before any work · **Where:** [`src/hscaffold/module/spec/capture/driver/driver.py:25`](../../../src/hscaffold/module/spec/capture/driver/driver.py#L25), [`src/hscaffold/module/spec/screenshot/screenshot.py:466-468`](../../../src/hscaffold/module/spec/screenshot/screenshot.py#L466-L468) · **Source:** plan, read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ One lookup and one factory | The key, the installed drivers and the package to install are worded once (criterion 7) | Two more classes |
| Each caller asks the registry | Fewer classes | Three callers would repeat the same error wording |

**Trade-off:** the name `playwright` is written both in the lookup ([`src/hscaffold/module/spec/capture/driver/driver.py:37`](../../../src/hscaffold/module/spec/capture/driver/driver.py#L37)) and in the configuration model ([`src/hscaffold/model/core/config/interface/capture/config.py:44`](../../../src/hscaffold/model/core/config/interface/capture/config.py#L44)). Why it is not shared is not recorded: open point. The application capture also resolves with its own registry, not the step's (see the follow-ups of [EXPLAIN.md](EXPLAIN.md)).

**Revisit when:** the default changes, or the adoption path needs a stand-in driver in tests.

## <a id="d7"></a>📜 D7: How Playwright stays in CI and the binary

**Chosen:** the extra `gui`, with Playwright also in the `dev` and `freeze` dependency groups · **Where:** [`pyproject.toml:35`](../../../pyproject.toml#L35), [`pyproject.toml:102`](../../../pyproject.toml#L102) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Extra and groups | `uv sync --locked` in CI and in the frozen build keep installing it, with no workflow or packaging change; the binary still holds the driver | The requirement is written in three places |
| Change the workflows and packaging to ask for the extra | One declaration | The roadmap row lists no path of `packaging/` |
| Keep Playwright a core dependency | Nothing to change | Fails criterion 8 |

**Trade-off:** the pip, uv and pipx channels install the engine without the driver, and `doctor` and the wizard say to add the extra. The requirement writes `hscaffold[gui]`; the plan follows the distribution name, `harness-scaffold[gui]`.

**Revisit when:** the owner confirms the proposed items of REQ-T12-08 differently.

## <a id="d8"></a>📜 D8: What doctor means by "passed"

**Chosen:** the registry's contract check and the class being a `Capture`; the section is written only when the project declares a graphical interface · **Where:** [`src/hscaffold/module/lifecycle/doctor/capture/capture.py:68-87`](../../../src/hscaffold/module/lifecycle/doctor/capture/capture.py#L68-L87), [`src/hscaffold/module/lifecycle/doctor/doctor.py:746-747`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L746-L747) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Registry check | Never starts a browser and writes nothing | Does not prove the driver behaves |
| Run the nine contract tests in doctor | A real proof | Those tests live in `tests/contract/capture/` and are not part of the engine |

**Trade-off:** doctor says less than "contract suite passed"; one documentation page still words it that way (follow-up). Projects with no interface keep today's report (D47).

**Revisit when:** the contract suite ships with the engine.

## <a id="d9"></a>📜 D9: What the wizard says

**Chosen:** a `warn capture:` line only when the default driver cannot be loaded, worded as needed only for a project with a graphical interface; the setup goes on · **Where:** [`src/hscaffold/module/setup/wizard/wizard.py:152-157`](../../../src/hscaffold/module/setup/wizard/wizard.py#L152-L157) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A warning | The wizard cannot know before the interview whether there is an interface; the welcome screen is unchanged when the driver loads | A project with no interface sees it on a plain install |
| Stop the setup | The problem cannot be missed | Would block projects that never capture |

**Trade-off:** a line that may not concern the reader, rather than a blocked setup.

**Revisit when:** the interview can check the driver after the interfaces are known.

## <a id="d10"></a>📜 D10: Where the CI tool words live

**Chosen:** a `CheckTool` enum from which `CheckCommand.TOOLS` is built · **Where:** [`src/hscaffold/model/module/adoption/pipeline/check/enums.py:8`](../../../src/hscaffold/model/module/adoption/pipeline/check/enums.py#L8), [`src/hscaffold/module/adoption/pipeline/check/check.py:28`](../../../src/hscaffold/module/adoption/pipeline/check/check.py#L28) · **Source:** plan change K28 and K29, approved during the run

| Option | For | Against |
| --- | --- | --- |
| ✅ An enum of the model | The neutrality guard passes unchanged; follows the data and enums rule | Three new files |
| Build the word at run time | No new model | Forbidden by the task brief: it only hides the literal |
| Read it from the capture driver's default | One source | CI check detection must stay independent of the capture driver |

**Trade-off:** a model folder for a table that was a constant.

**Revisit when:** not expected.

## <a id="d11"></a>📜 D11: Where the default driver name is written

**Chosen:** the field default of `CaptureConfig`, with the name checked against `^[A-Za-z0-9][A-Za-z0-9._-]*$` so that a third-party name with an underscore stays usable · **Where:** [`src/hscaffold/model/core/config/interface/capture/config.py:45-54`](../../../src/hscaffold/model/core/config/interface/capture/config.py#L45-L54) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ The field default | As for the other `gui.capture` keys | The value is in Python |
| `conf/app.yaml` | Data in YAML | No other `gui.capture` default is written there |

**Trade-off:** consistency with the section over a YAML default.

**Revisit when:** the `gui.capture` defaults move to YAML together.

## <a id="d12"></a>📜 D12: Shared base of doctor sections

**Chosen:** `DoctorSection` with `checks()`, which `TeamCheck` now subclasses · **Where:** [`src/hscaffold/module/lifecycle/doctor/section/section.py:11`](../../../src/hscaffold/module/lifecycle/doctor/section/section.py#L11) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A shared base | AGENT.md: classes of one layer sharing a public method name share a base class | A small abstract class |
| Two unrelated classes | No change to `TeamCheck` | Breaks that rule |

**Trade-off:** one more file for the rule.

**Revisit when:** not expected.

## <a id="d13"></a>📜 D13: The documentation navigation test

**Chosen:** add the capture page to `TECHNICAL_PAGES`, after the AI tool page, matching the order of the site navigation · **Where:** [`tests/layout/documentation/test_site.py:45`](../../../tests/layout/documentation/test_site.py#L45) · **Source:** task K17

| Option | For | Against |
| --- | --- | --- |
| ✅ List the page | The list still pins the navigation exactly | Each new interface page needs a line in the test |
| Remove the page from the navigation | No test change | The page would be out of the site's navigation |
| Derive the interface pages by globbing | No line to add | The navigation is no longer pinned exactly |

**Trade-off:** a manual line per page.

**Revisit when:** interface pages are added often.

## <a id="d14"></a>📜 D14: The pinned registry listing test

**Chosen:** add `"capture": []` to the literal line and keep the test name · **Where:** [`tests/packaging/freeze/test_registry_listing_entry.py:54`](../../../tests/packaging/freeze/test_registry_listing_entry.py#L54) · **Source:** task K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Edit the literal | Still pins the exact output format | The name "the same line as before" reads loosely |
| Build the line from `RegistryKind` | Follows new kinds by itself | No longer pins the output literally |
| Leave the capture kind out of the listing | No test change | The listing would not show a kind of the registry |

**Trade-off:** a misleading name, kept as a follow-up to rename.

**Revisit when:** the test is renamed.

## <a id="d15"></a>📜 D15: Review fix of the capture README

**Chosen:** reword the README to describe the current code, leaving the code as it is · **Where:** [`src/hscaffold/extension/adapter/capture/README.md:127-129`](../../../src/hscaffold/extension/adapter/capture/README.md#L127-L129), [`src/hscaffold/extension/adapter/capture/README.md:138`](../../../src/hscaffold/extension/adapter/capture/README.md#L138) · **Source:** the review fix of round 1, confirmed by the reviewer in round 2

| Option | For | Against |
| --- | --- | --- |
| ✅ Reword the README | The README matches the code; no file outside the fix changes | The engine has no version gate before `inspect` |
| Have the render check `VERSION_MINOR` or the capabilities first | An earlier, clearer refusal | A change of behaviour outside this fix's files |
| Check the driver name when `gui.capture` is read | An unknown name is refused at once | The model layer cannot ask the registry |

**Trade-off:** the refusal of a driver without `inspect` comes from the base class at the call.

**Revisit when:** a third-party driver without `inspect` is reported.

## 🧐 Assumptions behind the choices

None.
