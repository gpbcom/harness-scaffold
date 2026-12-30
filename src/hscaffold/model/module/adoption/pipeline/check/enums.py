from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class CheckTool(StrEnum):
    """A CI check tool that adoption recognises in a shell command.

    Attributes:
        BLACK: The Black formatter.
        ESLINT: The ESLint linter.
        FLAKE8: The Flake8 linter.
        ISORT: The isort import sorter.
        JEST: The Jest test runner.
        MYPY: The mypy type checker.
        PLAYWRIGHT: The Playwright test runner.
        PRETTIER: The Prettier formatter.
        PYLINT: The Pylint linter.
        PYTEST: The pytest test runner.
        REUSE: The REUSE licence checker.
        RUFF: The Ruff linter and formatter.
        TSC: The TypeScript compiler.
        VITEST: The Vitest test runner.
    """

    BLACK = "black"
    ESLINT = "eslint"
    FLAKE8 = "flake8"
    ISORT = "isort"
    JEST = "jest"
    MYPY = "mypy"
    PLAYWRIGHT = "playwright"
    PRETTIER = "prettier"
    PYLINT = "pylint"
    PYTEST = "pytest"
    REUSE = "reuse"
    RUFF = "ruff"
    TSC = "tsc"
    VITEST = "vitest"
