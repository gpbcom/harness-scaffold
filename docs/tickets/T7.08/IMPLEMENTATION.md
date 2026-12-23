# 🎫 T7.08: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A project without a graphical interface writes nothing and exits 0 ([BR-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), AC2 of [TICKET.md](TICKET.md)).
- Screens are proposed and nothing is invented ([BR-F10-05](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md)).
- Only test accounts, and no secret in output, logs or files ([BR-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md), [REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), [Security](../../specs/05-non-functional/security.md#measure)).
- The same behaviour and no process left behind on Windows, macOS and Linux ([Platforms](../../specs/05-non-functional/platforms.md#measure), [REQ-T12-07](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md)).
- Two runs give the same inventory (AC9 of [TICKET.md](TICKET.md)).
- A runnable per run built by its factory, one class per file, at most five files per folder, a pack imports no other pack ([`AGENT.md`](../../../AGENT.md)).
- The capture of P3 and [I-T12-01](../../specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) are taken as they are ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the running application is driven | The capture interface of I-T12-01, unchanged | Teach the browser capture the application origin in this ticket | Real states are listed "not captured" today |
| [📜 D2](#d2) | What "signed in" means | An account counts when its secret resolves | Add an account to the capture request | The inventory names accounts that never signed in |
| [📜 D3](#d3) | Where the step sits in the flow | A new stage `screen` of `adopt`, after `install` | The command `hscaffold spec gui discover` | No way to run the discovery alone, and a missing `gui.adopt` stops `adopt` |
| [📜 D4](#d4) | How routes reach the engine | Through `LanguagePack.scan`, the route scanners wired into each code-item scanner | Change the packs themselves to call a separate route scanner | Each Python file is parsed twice and the coverage scan now gets screen items |
| [📜 D5](#d5) | Which Python routes are pages | A static read: a `GET` route with an HTML response class or a page call | Every `GET` route is a screen | Pages built another way are missed |
| [📜 D6](#d6) | Which TypeScript files are routes | The path alone, below any `pages/` folder, or a `page` file below `app/` | Anchor the rule to the framework root folder | A `pages` folder of components is taken for routes |
| [📜 D7](#d7) | How the application is started and stopped | The system shell in its own process group, stopped by group signal or `taskkill` | Walk the process tree with `psutil` | Two code paths, one per family of system |
| [📜 D8](#d8) | How links are followed | Own `http.client` requests, one level from `/` and the route screens, same origin | Crawl the found links again | Pages two links away are not found |
| [📜 D9](#d9) | What happens when the start or the capture fails | Print the cause and write no inventory | Write the route screens with a miss each | Screens already found are lost |
| [📜 D10](#d10) | Where the results are written | `screen-inventory.json` and coverage rows under `specs.retro.folder`, rows for route screens only | Rows for link screens too | Link screens have no coverage row |
| [📜 D11](#d11) | Where an account that is not a test account is refused | The model accepts an absent `kind`; the step refuses it by name | Refuse it when `harness.yaml` is loaded | Other commands load such a file without complaint |
| [📜 D12](#d12) | Where the secret of an account comes from | An environment variable, then the keyring entry, both named by `credential-key` | The keyring only | A variable of the same name silently wins |

## <a id="d1"></a>📜 D1: How the running application is driven

**Chosen:** The capture interface of I-T12-01, unchanged · **Where:** [`src/hscaffold/module/adoption/screen/drive/drive.py:142-170`](../../../src/hscaffold/module/adoption/screen/drive/drive.py#L142-L170) · **Source:** plan, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ The interface as it is | [I-T12-01](../../specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) already names the driving of states; this ticket takes the capture from P3 and does not build it | [`src/hscaffold/module/spec/capture/browser/browser.py:313`](../../../src/hscaffold/module/spec/capture/browser/browser.py#L313) declares only the mock-up origin, so no state of a real application is captured |
| Add the application origin to the browser capture | Screens of a real application would show their states at once | It changes the capture built in P3, which the plan leaves to its owner; the roadmap gives screenshots of the running application to T7.09 |

**Trade-off:** the step finds screens but not their states with the real capture; the tests prove the path with an HTTP stand-in.

**Revisit when:** a capture declares the application origin, at T7.09.

## <a id="d2"></a>📜 D2: What "signed in" means

**Chosen:** An account counts when its secret resolves · **Where:** [`src/hscaffold/module/adoption/screen/step/step.py:337-351`](../../../src/hscaffold/module/adoption/screen/step/step.py#L337-L351) · **Source:** plan, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Secret resolves | No change to [I-T12-01](../../specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md); a missing secret is still named and its screens listed "not reached" | [`src/hscaffold/model/module/adoption/screen/found/found.py:285-299`](../../../src/hscaffold/model/module/adoption/screen/found/found.py#L285-L299) records the name as having reached the screen; a wrong secret is not detected |
| Carry an account in `CaptureRequest` | A real sign-in, and "accounts reached" would be true | It changes version 1.0 of [I-T12-01](../../specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md), outside this ticket |
| Record no account on a screen | Claims nothing untrue | The inventory would not say which accounts were tried; the reviewer keeps it as a follow-up wording |

**Trade-off:** an imprecise record until the interface carries an account.

**Revisit when:** [I-T12-01](../../specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) carries an account.

## <a id="d3"></a>📜 D3: Where the step sits in the flow

**Chosen:** A new stage `screen` of `adopt`, after `install` · **Where:** [`src/hscaffold/model/module/adoption/step/enums.py:37`](../../../src/hscaffold/model/module/adoption/step/enums.py#L37) · **Source:** plan, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Stage after install | [`src/hscaffold/module/adoption/step/registry/registry.py:52-64`](../../../src/hscaffold/module/adoption/step/registry/registry.py#L52-L64) finds it with no other wiring; files are written only after the adoption is confirmed | Every `adopt` of a graphical project runs it; without `gui.adopt` it ends in a usage error before the importer stage ([`src/hscaffold/module/adoption/flow/flow.py:167-171`](../../../src/hscaffold/module/adoption/flow/flow.py#L167-L171)) |
| A separate `spec gui discover` command | Named (Proposed) in [UC-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md); could be run again at will | The roadmap row names the adoption step and no command file |
| A stage before review | The person could review screens with the rules | It would write files before the adoption is confirmed |

**Trade-off:** a standalone run is given up for the scope of the roadmap row.

**Revisit when:** a ticket adds `spec gui discover`.

## <a id="d4"></a>📜 D4: How routes reach the engine

**Chosen:** Through `LanguagePack.scan`, the route scanners wired into each code-item scanner · **Where:** [`src/hscaffold/extension/pack/python/code/item/scanner.py:289-311`](../../../src/hscaffold/extension/pack/python/code/item/scanner.py#L289-L311) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Inside the code-item scanners | [I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) stays the one door to a pack; no change to the pack classes, which another ticket held | The reviewer notes a second parse per Python file and a changed result for every caller of `scan`, so [`tests/module/spec/inventory/test_inventory.py:346`](../../../tests/module/spec/inventory/test_inventory.py#L346) changed (task K18) |
| Wire into the pack classes | Could keep the code scan unchanged for other callers | Those files were locked by T5.29 ([PLAN.md](PLAN.md)) |

**Trade-off:** a cost in time and a wider effect, for no new engine interface.

**Revisit when:** the coverage scan must not see page items, or the double parse shows in a measure.

## <a id="d5"></a>📜 D5: Which Python routes are pages

**Chosen:** A static read: a `GET` route with an HTML response class or a page call · **Where:** [`src/hscaffold/extension/pack/python/route/route.py:141-147`](../../../src/hscaffold/extension/pack/python/route/route.py#L141-L147) · **Source:** plan, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Page calls and `HTMLResponse` | JSON endpoints are not proposed as screens; nothing of the scanned code is run | Only the names in [`src/hscaffold/extension/pack/python/route/route.py:32`](../../../src/hscaffold/extension/pack/python/route/route.py#L32) count |
| Every `GET` route | Misses no page | Data endpoints would become screens, against the rule that nothing is invented |

**Trade-off:** some pages may be missed, though a link from a page can still find them.

**Revisit when:** [UC-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md) fixes the frameworks.

## <a id="d6"></a>📜 D6: Which TypeScript files are routes

**Chosen:** The path alone, below any `pages/` folder, or a `page` file below `app/` · **Where:** [`src/hscaffold/extension/pack/typescript/route/route.py:82-106`](../../../src/hscaffold/extension/pack/typescript/route/route.py#L82-L106) · **Source:** plan, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Any `pages/` folder | Works in a repository holding several packages, with no configuration | Over-matches, as the review follow-up says |
| Only `pages/` or `src/pages/` at the root of a project or package | No false route from component folders | The scanner sees one path at a time and would need to know where each package starts |

**Trade-off:** false screens, which stay proposed, against missed ones.

**Revisit when:** a real project shows false screens.

## <a id="d7"></a>📜 D7: How the application is started and stopped

**Chosen:** The system shell in its own process group, stopped by group signal or `taskkill` · **Where:** [`src/hscaffold/module/adoption/screen/application/application.py:214-266`](../../../src/hscaffold/module/adoption/screen/application/application.py#L214-L266) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Process group and `taskkill` | Reaches children even after the shell has ended; standard library only; meets [REQ-T12-07](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md) on three systems | A child that starts its own session would escape the group; the Windows path differs |
| `psutil` tree walk | Already a dependency in [`pyproject.toml:18`](../../../pyproject.toml#L18); one path for all systems | A child whose parent has exited is no longer in the tree |
| Stop only the shell | Shortest code | Children keep running, against [REQ-T12-07](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md) |

**Trade-off:** platform branches for a reliable stop.

**Revisit when:** a start command is found that leaves a process behind.

## <a id="d8"></a>📜 D8: How links are followed

**Chosen:** Own `http.client` requests, one level from `/` and the route screens, same origin · **Where:** [`src/hscaffold/module/adoption/screen/step/step.py:263-272`](../../../src/hscaffold/module/adoption/screen/step/step.py#L263-L272) · **Source:** plan and read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ One level | Bounded work; [`src/hscaffold/module/adoption/screen/link/link.py:29-31`](../../../src/hscaffold/module/adoption/screen/link/link.py#L29-L31) sends no cookie or credential and leaves no origin | Misses deeper pages; no sign-in, so protected pages are not read |
| Recursive crawl up to `max-screens` | Finds more screens | More requests, and more `GET` links that may change test data |
| An agent suggests the next link | [UC-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md) proposes it | The roadmap row names no agent |

**Trade-off:** coverage for safety. The plan does not say why one level was chosen over a recursive crawl: open point.

**Revisit when:** real applications show screens missing from the inventory.

## <a id="d9"></a>📜 D9: What happens when the start or the capture fails

**Chosen:** Print the cause and write no inventory · **Where:** [`src/hscaffold/module/adoption/screen/step/step.py:376-381`](../../../src/hscaffold/module/adoption/screen/step/step.py#L376-L381) · **Source:** read from the diff; review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ Write nothing | A failed run leaves the project unchanged | [UC-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md) says the screens found so far are kept in the inventory |
| Keep the route screens | Follows the use case; route screens are found, not invented | More failure paths to test |

**Trade-off:** simplicity against the failure postcondition. No reason for departing from it is recorded: open point.

**Revisit when:** the follow-up is taken up.

## <a id="d10"></a>📜 D10: Where the results are written

**Chosen:** `screen-inventory.json` and coverage rows under `specs.retro.folder`, rows for route screens only · **Where:** [`src/hscaffold/module/adoption/screen/coverage/coverage.py:66-96`](../../../src/hscaffold/module/adoption/screen/coverage/coverage.py#L66-L96) · **Source:** plan, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Route rows only | A row has a file and a line, which a link screen lacks; [UC-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md) names both files | Link screens show only in the inventory |
| Rows for link screens | Coverage would count every screen | A file and a line would have to be invented |

**Trade-off:** partial coverage for true rows.

**Revisit when:** the coverage row accepts a screen without a source.

## <a id="d11"></a>📜 D11: Where an account that is not a test account is refused

**Chosen:** The model accepts an absent `kind`; the step refuses it by name · **Where:** [`src/hscaffold/module/adoption/screen/account/account.py:48-62`](../../../src/hscaffold/module/adoption/screen/account/account.py#L48-L62) · **Source:** plan, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ In the step | Names the account (AC3); an adoption setting does not break the whole configuration ([BR-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)) | The file is only judged when `adopt` runs |
| In the model | Caught as early as possible | Every command reading the file would fail over an adoption setting |

**Trade-off:** late detection for a narrow effect.

**Revisit when:** another command uses these accounts.

## <a id="d12"></a>📜 D12: Where the secret of an account comes from

**Chosen:** An environment variable, then the keyring entry, both named by `credential-key` · **Where:** [`src/hscaffold/module/adoption/screen/account/account.py:64-88`](../../../src/hscaffold/module/adoption/screen/account/account.py#L64-L88) · **Source:** plan; order from the specifications

| Option | For | Against |
| --- | --- | --- |
| ✅ Variable first | [REQ-T08-02](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md) says variables override the keyring; [REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md) keeps secrets out of the file | An unrelated variable with that name would be used |
| Keyring only | One source | A CI run could not give the secret |

**Trade-off:** a name clash risk for CI use.

**Revisit when:** never while the requirement stands.

## 🧐 Assumptions behind the choices

- The application is driven through [I-T12-01](../../specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) without changing it, so real states are "not captured" with the browser capture: supports [D1](#d1).
- No sign-in through the capture; an account without a secret is named: supports [D2](#d2).
- `AdoptStage.SCREEN` comes after `INSTALL`: supports [D3](#d3).
- `spec gui discover`, `--base-url`, the link agent and the 3a fallback are not built: supports [D3](#d3) and [D8](#d8).
- The page-route detection rules of both packs: supports [D5](#d5) and [D6](#d6).
- `max-screens` defaults to 50 and limits only link screens: supports [D8](#d8).
- Inventory and coverage rows go under `specs.retro.folder`: supports [D10](#d10).
- An account with no kind passes the model and is refused by the step: supports [D11](#d11).
- The `gui.adopt` keys are Proposed and added to `GuiConfig`: supports [D11](#d11) and [D12](#d12).
