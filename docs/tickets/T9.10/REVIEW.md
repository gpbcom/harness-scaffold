# 🎫 T9.10: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T9.10`

I found no blocking issue. I could not run the site build or the link checker myself (my brief allows only diff and log commands), so this approval relies on the test evidence the run recorded and on reading the code.

## 🆕 What changed

- A new reusable workflow, `docs-site.yml`, is the one place the site is built and checked. On a pull request that touches the site, or when `release.yml` calls it, it runs `mkdocs build --strict`, then the new checker `packaging/site/link.py` over the built site, and keeps the site as the `documentation-site` artifact. When asked, it also prepares the GitHub Pages artifact.
- `ReleasePlan` now writes a `site-target` output: `pages` for a run that publishes, `test` for a tag `v<version>-site-test.<n>` outside a dry run, and `none` otherwise. A test tag of another version is refused, as a release tag is.
- `release.yml` gains three jobs. `site` builds the site on every run. `publish-site` deploys it with `deploy-pages` after the GitHub release, and only when the run publishes. `test-site` pushes the built site alone to a test repository through `push.sh`.
- `mkdocs.yml` gains:
  - `site_url`;
  - a copyright line read from `HSCAFFOLD_SITE_COPYRIGHT`, which puts the version in the footer;
  - `font: false`, so no font is fetched from Google;
  - the superfences Mermaid fence.
- `docs/index.md` becomes a real home page. Links from `docs/technical` to pages the site leaves out now point to GitHub, so the strict build passes.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. The strict build succeeds, with no warning, missing page or broken link | `tests/layout/documentation/test_site.py` (built_site, strict), `tests-evidences/pytest.txt` | ✅ Pass |
| 2. The site has the navigation (manual, technical documentation, guides), search and logo | `TestDocumentationSite` nav, plugins and logo tests; `TestSiteRender::test_the_search_index_lists_the_manual_pages` | ✅ Pass |
| 3. A test tag publishes the site to a test Pages target | `test_a_site_test_tag_publishes_the_site_to_the_test_target_only`, `test_a_site_test_tag_writes_its_target_and_publishes_nothing_else`, `test_the_test_site_*` in `test_publish.py` | ✅ Pass in the tests. The public address needs the person's test repository (assumption) |
| 4. A release tag builds the site and publishes it on Pages | `test_a_pushed_release_tag_publishes_the_site_to_pages`, `test_the_site_is_deployed_to_pages_and_then_reported_published`, `test_the_needs_chain_fixes_the_publishing_order` | ✅ Pass in the tests. The public address needs Pages turned on (assumption) |
| 5. A dry run or a branch builds the site and publishes nothing | `test_any_other_run_publishes_the_site_nowhere`, `test_the_dry_run_variable_is_parsed`, the `site` call in `test_build.py` | ✅ Pass |
| 6. The site shows its version, and the latest release replaces the one before | `test_the_footer_shows_the_version_of_the_release`, `test_the_footer_of_a_build_without_a_release_says_development_version`; `deploy-pages` replaces the deployment | ✅ Pass |
| 7. `docs/specs/` is left out, and no page comes from a file with a credential | `TestSiteContent::test_the_site_holds_no_internal_folder`, `test_no_published_page_holds_a_credential` | ✅ Pass |
| 8. Mermaid diagrams are rendered, not shown as text | `TestSiteRender::test_every_page_with_a_mermaid_fence_holds_a_mermaid_diagram`, `test_mermaid_fences_are_rendered_by_superfences` | ✅ Pass |
| 9. A pull request touching the site runs the strict build and a link check | `tests/packaging/site/workflow/test_docs_site.py`, `tests/packaging/site/test_link.py`, `test_gitflow_workflows.py` (`WAITED_FOR`) | ✅ Pass |

## 🔦 Look at first

- **Permissions and secrets in `release.yml`.** Only `publish-site` holds `pages: write` and `id-token: write`. `test-site` reads only `HSCAFFOLD_PAGES_TEST_TOKEN`, through `push.sh`, which keeps it out of any URL or printed line. `docs-site.yml` reads no secret (NFR-SEC-02). Files: `.github/workflows/release.yml` (the jobs `site`, `publish-site`, `test-site`) and `.github/workflows/docs-site.yml`.
- **How the site target is chosen, and the version check of a test tag.** Files: `packaging/release/plan.py` (`version`, `site_target`, `reason`).
- **The link checker's extra rule for links that start with `/`.** It strips the site's public path, read from `sitemap.xml`. This was added for `404.html`, goes beyond the agreed interface, and no test covers it. File: `packaging/site/link.py` (`_public_path`, `resolve`).
- **Before the first release.** GitHub Pages must be turned on, and the `github-pages` environment must allow `v*` tags, or `publish-site` is refused on a tag. Files: `.github/workflows/README.md` and the repository settings.

## 🧐 Assumptions accepted

- **The test tag:** a site test tag publishes the site alone to a test repository and publishes no channel. This settles the gap between REQ-T11-02 and REQ-T10-07 without touching the public site. Accepted.
- **Links into excluded pages:** links from `docs/technical` to excluded pages point to the develop branch on GitHub, as `docs/index.md` and the manual already do. Accepted, since the strict build of criterion 1 needs it.
- **No run on GitHub yet:** the workflows were not run on GitHub, and Pages, the test repository and its token are the person's to set. Accepted, matching the ticket's assumption on criteria 3 and 4.
- **Agreed contracts:** the test writers' readings of the pinned interfaces (exit codes, sentences, exact workflow steps, Mermaid page discovery) are consistent with the plan. Accepted.

## 🔜 Follow-ups

- Add a test that runs `link.py` over the real built site, and a unit test for the sitemap rule.
- Read `sitemap.xml` once per check, not once per link, and also handle the public path written without its trailing slash.
- Write in `.github/workflows/README.md` that the `github-pages` environment must allow the `v*` tags.
- On the test repository, `push.sh` never removes stale pages, and `site_url` points `404.html` and the canonical links at the production address. Either clear the folder before the copy or document both limits.
- The default copyright text differs from the workflow's by one comma. Use one form.
