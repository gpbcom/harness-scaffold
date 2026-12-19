# <a id="tkt-21"></a>TKT-21: Front-end tickets list their screens and test them with Playwright

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-21).

**Rule:**

- A ticket that changes a front end (its area in `docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json`, or its
  Where, names `frontend/`) lists under **Screens touched** of `TICKET.md` every screen it builds, as links to the
  screen pages `docs/specs/02-functional/fNN-<slug>/screens/<flow>/s-f<n>-MM-<slug>.md` (`s-f2-02-…` or
  `s-f02-02-…`, the capability with or without its leading zero), the link text showing the screen's ID (`S-F6-01`). When it really builds none, it says why, on its own line: `- ➖ No screen: <why>`.
- Every screen already has its HTML mock-ups, one per state, in `docs/specs/04-ux/mockups/src/fNN-<slug>/states/`:
  they are the picture the front end builds. Nothing is captured, and no mock-up is deleted.
- Its plan holds a **Playwright test task** (agent `test-writer`) that tests those screens in `frontend/<app>/e2e/`,
  in the first wave like every test task (TKT-4), and the front-end tasks depend on it. The tests run against the
  real images started by `compose.e2e.yaml` (`AGENT.md`).
- Every `playwright.config.ts` under `frontend/` takes its `baseURL` from `process.env.HS_E2E_BASE_URL`, the one
  variable `checks.py` and CI give every run, and reads no other `HS_E2E_*BASE_URL` name. Every folder with a
  `Dockerfile` has its own image name (`ChangeDiscovery.image_name`), and the images of `compose.e2e.yaml` carry those
  names, so the stack the tests reach is the one CI builds and pushes.
- The reviewer checks that the list is complete, that each screen matches the states of its screen page and mock-ups,
  and that the Playwright tests cover them; a weak `➖ No screen` reason is a blocking finding.

**Why:** a screen described only in the specification drifts from the app as soon as the code changes. Naming the
screens in the ticket that builds them, and testing them in the browser against the real images, keeps the
specification and the product the same as the tickets merge, not in a catch-up at the end of the phase.

**Check:** `check_ticket.py` refuses a front-end ticket that lists no screen and gives no reason, or a screen link that
does not resolve; `check_plan.py` refuses its plan without a Playwright test task for those screens; the tests of
`tests/harness/check_ticket/test_check_ticket_front_end.py` and `tests/harness/check_plan/test_check_plan_screens.py`
pass, and so do `tests/ci/playwright/test_playwright_base_url.py` (a config reading another base-URL variable, such
as `HS_E2E_DEVOPS_BASE_URL`, fails) and `tests/ci/detect_changes/image_names/test_image_names.py` (two image folders
with one name, or a compose image that is not CI's name for its folder, fail).
