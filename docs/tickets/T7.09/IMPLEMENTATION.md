# 🎫 T7.09: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The nine acceptance criteria of [TICKET.md](TICKET.md), in particular identical files on a second run, no application or browser process left, and nothing written in the application's folder.
- [BR-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md): test accounts only, and no real personal data in a picture.
- [REQ-T12-07](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md) and [REQ-T12-06](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md): the states reached and stable pictures.
- [REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md): no credential in a log or a file.
- The rules of [AGENT.md](../../../AGENT.md): runnables built by factories, one class per file, no mocks.
- The capture of T3.11 and the screen inventory and application runnable of T7.08 already exist.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the running application is photographed | Subclass P3's `BrowserCapture` | A separate capture | Coupling to the base class |
| [📜 D2](#d2) | Where the application fields live in the manifest | `origin`, `account` and `route` on `ScreenshotEntry`, `origin` defaulting to mock-up | A separate manifest | New keys on mock-up rows |
| [📜 D3](#d3) | How the capture enters `adopt` | A new `CAPTURE` stage after `SCREEN` | A command | No standalone run |
| [📜 D4](#d4) | Which accounts the guard judges | Every account of `gui.adopt.accounts`, each exactly `test`, before anything starts | Judge inventory accounts | Inventory accounts unchecked |
| [📜 D5](#d5) | What the account and state of a picture mean | No sign-in: load the route, label it with the inventory's first account and the state | Real sign-in | Weaker labels |
| [📜 D6](#d6) | How the documentation treats that gap | Reword the READMEs to what the code does | Change the code | Weaker documented mechanism |
| [📜 D7](#d7) | What the README says the guard checks | The accounts of `gui.adopt.accounts` | Change the code | Narrower check documented |
| [📜 D8](#d8) | Whether the README's roadmap rows change too | Mark T7.09 as built in the status note and the table | Leave the rows | Edit beyond the brief |
| [📜 D9](#d9) | What counts as personal data | Reuse T3.11's `PrivacyScan` and its catalogue | Read `gui.privacy` | Tokens not detected |
| [📜 D10](#d10) | What happens after a refused page | Stop at the first one | Skip and go on | Later shots lost |
| [📜 D11](#d11) | Which outcomes fail the run | Refused account exits with the usage code; a refused or failed shot fails; not reached or not captured does not | Fail on any miss | Success with gaps |
| [📜 D12](#d12) | How redirects stay inside the application | The route walks the whole chain before the browser follows it | Check the first URL only | Double requests |
| [📜 D13](#d13) | How PNG files and the manifest are written | Staging file, publish only when bytes differ, manifest written once after the loop | Manifest per shot | Rows written only at the end |
| [📜 D14](#d14) | Where an application picture goes and how a screen is named | `<folder>/application/[<account>/]<screen>-<state>-<device>-<theme>.png`, the screen being its route | Unique stems | Possible collisions |
| [📜 D15](#d15) | Who starts the application | T7.08's `RunningApplicationFactory` | Own process start | Dependency on `screen/` |
| [📜 D16](#d16) | How the run is tested without a browser | An optional capture factory on the run | Always the browser | Extra parameters |

## <a id="d1"></a>📜 D1: How the running application is photographed

**Chosen:** Subclass P3's `BrowserCapture` · **Where:** [`src/hscaffold/module/adoption/capture/browser/browser.py:44-95`](../../../src/hscaffold/module/adoption/capture/browser/browser.py#L44-L95) · **Source:** plan, K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Subclass for the `application` origin | Reuses the launch, context options, style, seed and PNG handling of T3.11, as the ticket asks ("taken through the capture of P3") | Depends on protected methods of the base (`_shoot`, `_discard`, `_context_options`) |
| A separate capture on Playwright | Free of the base class's assumptions | Writes the same stability logic twice, against AGENT.md's rule that similar logic is written once |
| Widen `BrowserCapture` to both origins | One class | Changes the shipped mock-up capture and mixes network rules of two origins |

**Trade-off:** A change to the base's protected methods can break this class.

**Revisit when:** when a third origin or a non-browser engine needs capture.

## <a id="d2"></a>📜 D2: Where the application fields live in the manifest

**Chosen:** `origin`, `account` and `route` on `ScreenshotEntry`, `origin` defaulting to mock-up · **Where:** [`src/hscaffold/model/module/spec/screenshot/manifest/entry/entry.py:312-396`](../../../src/hscaffold/model/module/spec/screenshot/manifest/entry/entry.py#L312-L396) · **Source:** plan, K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Extend the one entry | E-F10-04 asks for `origin` and `account` in each row of `gui-manifest.json`; existing rows still load | A rewritten mock-up manifest gains the new keys, with `null` account and route |
| A separate entry or manifest for the application | Mock-up rows stay as they were | Two readers and writers of one file, against one class per entity |
| Make `origin` required | No silent default | Manifests already written would no longer load |

**Trade-off:** Mock-up manifests change shape once rewritten.

**Revisit when:** if the two origins come to need different required fields.

## <a id="d3"></a>📜 D3: How the capture enters `adopt`

**Chosen:** A new `CAPTURE` stage after `SCREEN` · **Where:** [`src/hscaffold/model/module/adoption/step/enums.py:39`](../../../src/hscaffold/model/module/adoption/step/enums.py#L39) · **Source:** plan, K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Its own stage and step | The registry finds it with no change; `AdoptStage` order is the flow order | A failed capture stops the importer stage that follows |
| Part of T7.08's screen step | One application start for both | Changes another ticket's step and mixes two concerns |
| The `hscaffold spec gui capture` command of UC-F10-07 | Can be run alone | A Proposed name, and the roadmap row names no `command/` folder for this ticket |

**Trade-off:** The application is started once for the screens and again for the pictures, and no command runs the capture alone.

**Revisit when:** when UC-F10-07's command is taken up by a ticket.

## <a id="d4"></a>📜 D4: Which accounts the guard judges

**Chosen:** Every account of `gui.adopt.accounts`, each exactly `test`, before anything starts · **Where:** [`src/hscaffold/module/adoption/capture/account/account.py:33-51`](../../../src/hscaffold/module/adoption/capture/account/account.py#L33-L51) · **Source:** plan, K12

| Option | For | Against |
| --- | --- | --- |
| ✅ All declared accounts | Criterion 3: refuse, name the account, start no application (BR-F10-06) | An unused real account blocks the capture |
| Only the accounts the inventory names | Unused accounts would not block | Would not judge the declared configuration, and an inventory is a generated file |
| Reuse T7.08's `ScreenAccounts.check` | One rule written once | Not done; the reason is not recorded (open point, see the follow-up) |

**Trade-off:** An inventory account that is not declared is not checked (follow-up).

**Revisit when:** when the guards of T7.08 and T7.09 are merged.

## <a id="d5"></a>📜 D5: What the account and state of a picture mean

**Chosen:** No sign-in: load the route, label it with the inventory's first account and the state · **Where:** [`src/hscaffold/module/adoption/capture/source/source.py:190-200`](../../../src/hscaffold/module/adoption/capture/source/source.py#L190-L200) · **Source:** plan, K17, read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Load the route only | Matches what T7.08 records; no acceptance criterion asks for sign-in; no credential is read (REQ-T08-03) | Every state of a screen is the same picture, and `account` is not an account the capture used |
| Sign in with each test account | `account` would be true; REQ-T12-07 drives the application to each state | Not built. The plan expected T7.08's way of signing in; the code only starts the application |
| Leave `account` out of the manifest | Claims nothing untrue | E-F10-04 asks for `account` for the application |

**Trade-off:** A row's labels promise more than the picture shows.

**Revisit when:** in a follow-up ticket, or as a dependency of T7.10.

## <a id="d6"></a>📜 D6: How the documentation treats that gap

**Chosen:** Reword the READMEs to what the code does · **Where:** [`src/hscaffold/model/module/spec/README.md:756-762`](../../../src/hscaffold/model/module/spec/README.md#L756-L762) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Reword the claims | The documents match the shipped behaviour | Describes a weaker mechanism, to be updated again when sign-in exists |
| Change the code to sign in | The stronger claim would be true | Outside a documentation task |
| Drop the account field | Nothing to explain | E-F10-04 asks for it |

**Trade-off:** A later sign-in feature needs the documents updated again.

**Revisit when:** with the sign-in follow-up.

## <a id="d7"></a>📜 D7: What the README says the guard checks

**Chosen:** The accounts of `gui.adopt.accounts` · **Where:** [`src/hscaffold/module/adoption/README.md:275-341`](../../../src/hscaffold/module/adoption/README.md#L275-L341) · **Source:** K19, review round 2

| Option | For | Against |
| --- | --- | --- |
| ✅ Describe the configuration check | It is what `CaptureSource.accounts` reads | Documents a narrower check |
| Keep the inventory wording and change the code | A wider check | Out of scope for a documentation task |

**Trade-off:** The README states the narrower check.

**Revisit when:** if the guard starts judging inventory accounts.

## <a id="d8"></a>📜 D8: Whether the README's roadmap rows change too

**Chosen:** Mark T7.09 as built in the status note and the table · **Where:** [`src/hscaffold/module/adoption/README.md:25-26`](../../../src/hscaffold/module/adoption/README.md#L25-L26) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Update the rows | Keeps the README consistent with its new capture section | A small edit outside the section the brief named |
| Leave the "To come" rows | Stays inside the brief | The page would contradict itself |

**Trade-off:** One older row still says not built (follow-up).

**Revisit when:** with the README follow-up.

## <a id="d9"></a>📜 D9: What counts as personal data

**Chosen:** Reuse T3.11's `PrivacyScan` and its catalogue · **Where:** [`src/hscaffold/module/adoption/capture/browser/browser.py:247-275`](../../../src/hscaffold/module/adoption/capture/browser/browser.py#L247-L275) · **Source:** plan, K15

| Option | For | Against |
| --- | --- | --- |
| ✅ `PrivacyScan` as it is | One scanner for mock-ups and application; deterministic | No token detector, and no project pattern |
| Also read `gui.privacy` | Project patterns, as the ticket's assumption names | Its configuration and `app.yaml` were held by T7.08 and T5.15 when the plan was written |

**Trade-off:** A secret shown on a page can be saved in a picture.

**Revisit when:** in a later ticket, with a token detector that never prints its value.

## <a id="d10"></a>📜 D10: What happens after a refused page

**Chosen:** Stop at the first one · **Where:** [`src/hscaffold/module/adoption/capture/run/run.py:276-303`](../../../src/hscaffold/module/adoption/capture/run/run.py#L276-L303) · **Source:** plan, K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Stop | The conservative reading of REQ-T12-07 criterion 5 against UC-F10-07 5a (TKT-8) | Later screens get no picture in that run |
| Skip the page and go on | More pictures per run | Keeps photographing an environment that holds real-looking data |

**Trade-off:** One bad page costs the rest of the run.

**Revisit when:** when the specifications settle the two readings.

## <a id="d11"></a>📜 D11: Which outcomes fail the run

**Chosen:** Refused account exits with the usage code; a refused or failed shot fails; not reached or not captured does not · **Where:** [`src/hscaffold/module/adoption/capture/run/run.py:138-159`](../../../src/hscaffold/module/adoption/capture/run/run.py#L138-L159) · **Source:** plan, K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Reported but not failed | REQ-T12-07 criterion 6 and UC-F10-07 4d | A run that reaches no screen still succeeds |
| Fail on any shot not taken | A script would notice missing pictures | Contradicts the specifications' "not reached" outcome |

**Trade-off:** Missing pictures show only in the report.

**Revisit when:** if a caller needs to gate on completeness.

## <a id="d12"></a>📜 D12: How redirects stay inside the application

**Chosen:** The route walks the whole chain before the browser follows it · **Where:** [`src/hscaffold/module/adoption/capture/browser/browser.py:136-190`](../../../src/hscaffold/module/adoption/capture/browser/browser.py#L136-L190) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Walk the chain in the route | The browser follows a redirect without asking the route, so this is what keeps requests local (REQ-T12-06) | Each later hop is asked twice, with `GET`, at most 20 hops |
| Check only the first URL of each request | Simpler and no double requests | A redirect could leave the application unnoticed |

**Trade-off:** Extra requests to the application.

**Revisit when:** if Playwright starts routing redirected requests.

## <a id="d13"></a>📜 D13: How PNG files and the manifest are written

**Chosen:** Staging file, publish only when bytes differ, manifest written once after the loop · **Where:** [`src/hscaffold/module/adoption/capture/run/run.py:187-247`](../../../src/hscaffold/module/adoption/capture/run/run.py#L187-L247) · **Source:** plan, K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Staging then publish | Criterion 2 (identical files) and NFR-REL-01; no partial PNG, staging files removed on close | An error that ends the loop, or a manifest that cannot be written, leaves published PNG files without rows |
| Write the PNG in place | Simpler | Rewrites unchanged files and can leave a partial one |
| Write the manifest after each shot | Rows survive an interruption | Rewrites the file once per shot; not chosen for a reason nobody recorded (open point) |

**Trade-off:** Rows are lost if the run does not reach its end.

**Revisit when:** if interrupted runs prove common.

## <a id="d14"></a>📜 D14: Where an application picture goes and how a screen is named

**Chosen:** `<folder>/application/[<account>/]<screen>-<state>-<device>-<theme>.png`, the screen being its route · **Where:** [`src/hscaffold/module/adoption/capture/plan/plan.py:73-107`](../../../src/hscaffold/module/adoption/capture/plan/plan.py#L73-L107) · **Source:** plan, read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ An `application` owner folder, route as name | E-F10-04 gives an `<owner>` level and no owner exists before T7.10; the inventory names a screen by its route | Stems can collide, and the second shot is dropped with a `DEBUG` log only ([`src/hscaffold/module/adoption/capture/plan/plan.py:184-186`](../../../src/hscaffold/module/adoption/capture/plan/plan.py#L184-L186)) |
| Owner per screen specification | Matches mock-ups | Those specifications do not exist yet |
| Add a hash to the name | No collision | Less readable names; whether it was considered is not recorded (open point) |

**Trade-off:** A colliding route gets no picture and no report.

**Revisit when:** with the follow-up on duplicates, and when T7.10 names screens.

## <a id="d15"></a>📜 D15: Who starts the application

**Chosen:** T7.08's `RunningApplicationFactory` · **Where:** [`src/hscaffold/module/adoption/capture/step/step.py:92-113`](../../../src/hscaffold/module/adoption/capture/step/step.py#L92-L113) · **Source:** plan, K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse T7.08's runnable | One way to start and stop the process tree (criterion 6, D36) | The step reads `gui.adopt` itself, beside `CaptureSource` |
| Its own process start | Self-contained | A second process runner to keep correct on three systems |

**Trade-off:** The step depends on the screen module.

**Revisit when:** if a third caller appears, move the factory out of `screen/`.

## <a id="d16"></a>📜 D16: How the run is tested without a browser

**Chosen:** An optional capture factory on the run · **Where:** [`src/hscaffold/module/adoption/capture/run/run.py:100-110`](../../../src/hscaffold/module/adoption/capture/run/run.py#L100-L110) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Inject a `RunnableFactory[Capture]` | Stand-in capture in tests with no `unittest.mock`, as AGENT.md asks | Two constructor parameters that production leaves empty (`factory`, `executable`) |
| Always build the browser capture | A smaller constructor | Every run test would need Chromium |

**Trade-off:** A wider constructor.

**Revisit when:** if no other capture tool ever exists.

## 🧐 Assumptions behind the choices

None. The reviewer accepted no assumption; the choices that rest on the plan's assumptions name the plan as their source.
