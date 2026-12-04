# 📖 `manual/`

The user manual, the chapters of the documentation site. Specified in [t11-documentation](../specs/03-technical/t11-documentation/README.md) and filled from P9 of the [roadmap](../specs/00-vision/roadmap/README.md) on.

The pages, listed in the order of the site's navigation:

- [index.md](index.md): the manual's home page
- [install.md](install.md): the install channels
- [f01-project-setup.md](f01-project-setup.md) to [f11-requirements-interview.md](f11-requirements-interview.md): one chapter for each functional capability, F1 to F11

The site is built by `uv run mkdocs build --strict` from `mkdocs.yml` at the root of the repository.
