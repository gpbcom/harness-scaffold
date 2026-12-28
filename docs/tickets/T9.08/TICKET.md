# 🎫 T9.08: User manual

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.08](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S25](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25), no fixed dates: documentation published and 1.0 released
- **Epic:** [E9.2 Documentation](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the user manual, the technical documentation and guides, the site published at each release, and the README with the logo

## 🔭 What it delivers

- The user manual in `docs/manual/`, one chapter for each functional capability, each with the commands to type and what they print, as [📌 REQ-T11-03 User manual](../../specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md).
- The install page for every channel, with its command and the way to check the install, as [📌 REQ-T11-03 User manual](../../specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md).
- A test that runs the commands shown in the manual on the sample project and compares their output with the page, as [📌 REQ-T11-03 User manual](../../specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md).
- A check that every command of `hscaffold --help` appears in the manual, as [📌 REQ-T11-03 User manual](../../specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md).

## 📚 Features, use cases and business rules

- [📌 REQ-T11-03 User manual](../../specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md)
- [📌 REQ-T11-02 Documentation site published at each release](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md)
- [📌 REQ-T09-03 Plain output without a TTY or with `NO_COLOR`](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)
- [📌 REQ-T10-06 Checksums and signatures](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)
- [📜 D17 Install channels](../../specs/06-decisions/distribution/d17-install-channels.md)
- [📜 D18 MkDocs Material documentation site](../../specs/06-decisions/distribution/d18-mkdocs-material-site.md)
- [📜 D50 Telemetry, opt-in and off by default](../../specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md)

## 🏗️ Technical pages it builds on

- [⚙️ T11 Documentation](../../specs/03-technical/t11-documentation/README.md): the capability that specifies the user manual, used by the functional capabilities.
- [⚙️ T8 Credentials and safety](../../specs/03-technical/t08-credentials-and-safety/README.md): the keyring and the environment variables a chapter points to when it names a credential.

## 🖥️ Screens touched

- ➖ No screen: the ticket writes Markdown pages and their tests, and changes no front end.

## 📊 Budgets touched

- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md#measure): NFR-MAINT-08, the documentation must stay true.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the test of the manual runs on the three systems, as REQ-T11-03 asks.

## ☑️ Acceptance criteria

1. **Given** the manual, **when** it is read, **then** it has one chapter for each of F1 to F11, each with the commands to type and what they print. ([📌 REQ-T11-03](../../specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md))
2. **Given** the install page, **when** it is read, **then** it covers each channel of D17 (binary, PyPI, Homebrew, winget and Scoop, install scripts) with its command, the way to check the install and the note on signing. ([📌 REQ-T11-03](../../specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md), [📜 D17](../../specs/06-decisions/distribution/d17-install-channels.md), [📌 REQ-T10-06](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md))
3. **Given** a command written in a chapter, **when** the test of the manual runs, **then** it runs on the sample project and its output matches the page, with the volatile parts (times, paths) masked. ([📌 REQ-T11-03](../../specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md))
4. **Given** `hscaffold --help` and the help of each command, **when** the manual is checked, **then** every command and every option of the help appears in the manual. ([📌 REQ-T11-03](../../specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md))
5. **Given** a screen of a chapter, **when** it is shown, **then** it is the text a person sees in plain form, and the rich form is described. ([📌 REQ-T11-03](../../specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md), [📌 REQ-T09-03](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md))
6. **Given** a chapter that names a credential, **when** it is read, **then** it points to the keyring and the environment variables of T8 and shows no token. ([📌 REQ-T11-03](../../specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md))
7. **Given** the manual, **when** it is read, **then** it uses plain British English with no em dash, and each page links the specification page it comes from. ([📌 REQ-T11-03](../../specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md))
8. **Given** a page added to the manual, **when** the site is built, **then** the site navigation lists it. ([📌 REQ-T11-03](../../specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md), [📌 REQ-T11-02](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md))

## 🚫 Out of scope

- The technical documentation and the guides to write a pack or an adapter, see [T9.09](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).
- The publication of the documentation site at each release, see [T9.10](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25).
- The README with the owner's logo, see [T9.11](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25).
- The 1.0 release, see [T9.12](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25).

## 🧐 Assumptions

- The roadmap row names chapters for F1 to F8 only. Chapters for F9, F10 and F11 are Proposed in REQ-T11-03 (criterion 1), and are written, since `docs/manual/` already holds their pages.
- The requirement REQ-T11-03 is itself proposed, waiting for the owner's confirmation, and is followed as written.
- The roadmap row gives the area `docs/manual/` only and names no folder for the tests of the manual; they go under `tests/`, and the plan chooses the folder.
- The note on signing states only what is settled: [Q4](../../specs/07-questions/q4-code-signing-of-the-binaries.md) is open, so no signature is promised.
- The supported Python versions of the PyPI channel wait for [Q1](../../specs/07-questions/q1-minimum-python-version.md), which is open; the install page states only what the built package declares.
- Hooks on Windows wait for [Q10](../../specs/07-questions/q10-hooks-on-windows.md), which is open; the manual promises no behaviour beyond what the code does.
- The telemetry is stated as D50 decides it: opt-in and off by default.
- The exact tap and bucket names are those the packaging of T9.03 and T9.04 holds; the manual invents none.
