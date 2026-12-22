from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Dict

PRD_TEXT = (
    "# Product Requirements\n"
    "\n"
    "## Requirements\n"
    "\n"
    "- FR1: Users can log in.\n"
    "FR2: Users can log out.\n"
    "- NFR1: Pages load in under two seconds.\n"
    "\n"
    "## Epic 1 Authentication\n"
    "\n"
    "## Epic 2 Billing\n"
)

AUTH_SPEC_TEXT = (
    "# Auth Specification\n"
    "\n"
    "## Requirements\n"
    "\n"
    "### Requirement: Login\n"
    "The system SHALL let a user log in.\n"
    "It MUST reject a wrong password.\n"
    "\n"
    "### Requirement: Logout\n"
)

CHANGE_SPEC_TEXT = (
    "## ADDED Requirements\n"
    "\n"
    "### Requirement: Two-factor code\n"
    "The system SHALL ask for a code.\n"
    "\n"
    "## MODIFIED Requirements\n"
    "\n"
    "### Requirement: Login\n"
    "The system SHALL ask for the code after the password.\n"
    "\n"
    "## REMOVED Requirements\n"
    "\n"
    "### Requirement: Remember me\n"
)

ARCHIVED_SPEC_TEXT = "## ADDED Requirements\n\n### Requirement: Old thing\nOld text.\n"


def write_file(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def write_bmad_project(root: Path) -> Path:
    write_file(root / "docs" / "prd.md", PRD_TEXT)
    write_file(root / "docs" / "project-brief.md", "# Project brief\n\nA small shop.\n")
    write_file(root / "docs" / "architecture.md", "# Architecture\n\nA monolith.\n")
    write_file(root / "docs" / "stories" / "1.1.login.md", "# Story 1.1: Login\n\nAs a user, I log in.\n")
    return root


def write_openspec_project(root: Path) -> Path:
    write_file(root / "openspec" / "specs" / "auth" / "spec.md", AUTH_SPEC_TEXT)
    write_file(root / "openspec" / "changes" / "add-2fa" / "proposal.md", "# Add two-factor login\n")
    write_file(root / "openspec" / "changes" / "add-2fa" / "specs" / "auth" / "spec.md", CHANGE_SPEC_TEXT)
    write_file(root / "openspec" / "changes" / "tidy-docs" / "proposal.md", "# Tidy the docs\n")
    write_file(root / "openspec" / "changes" / "archive" / "old-change" / "proposal.md", "# Old change\n")
    write_file(
        root / "openspec" / "changes" / "archive" / "old-change" / "specs" / "auth" / "spec.md", ARCHIVED_SPEC_TEXT
    )
    return root


def hash_tree(root: Path) -> Dict[str, str]:
    return {
        path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }
