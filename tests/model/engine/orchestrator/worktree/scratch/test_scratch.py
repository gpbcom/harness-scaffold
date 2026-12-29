from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, Optional, Type, Union

# Third-party imports
import pytest
from pydantic import ValidationError

# First-party imports
from hscaffold.model.engine.orchestrator.worktree.scratch.enums import ScratchKind
from hscaffold.model.engine.orchestrator.worktree.scratch.exception import (
    SEInvalidScratchAreaException,
    SEScratchAreaBaseTreeMismatch,
    SEScratchAreaInvalidBaseTree,
    SEScratchAreaInvalidKind,
    SEScratchAreaInvalidRoot,
    SEScratchAreaInvalidWorkdir,
    SEScratchAreaWorkdirOutsideRoot,
)
from hscaffold.model.engine.orchestrator.worktree.scratch.scratch import ScratchArea

SHA1 = "a" * 40
SHA256 = "0123456789abcdef" * 4
ROOT = Path("/work/areas/review").resolve()


def valid_fields() -> Dict[str, Union[str, Path, bool, int, None]]:
    return {
        "kind": "worktree",
        "root": str(ROOT),
        "workdir": str(ROOT / "package"),
        "base_tree": SHA1,
    }


class TestScratchArea:
    def test_defaults(self) -> None:
        area = ScratchArea(kind=ScratchKind.EMPTY, root=ROOT, workdir=ROOT)

        assert area.kind is ScratchKind.EMPTY
        assert area.root == ROOT
        assert area.workdir == ROOT
        assert area.base_tree is None

    def test_full_valid_construction(self) -> None:
        area = ScratchArea.model_validate(
            {
                "kind": "  worktree  ",
                "root": f"  {ROOT}  ",
                "workdir": ROOT / "package" / "sub",
                "base_tree": f"  {SHA256}  ",
            }
        )

        assert area.kind is ScratchKind.WORKTREE
        assert isinstance(area.root, Path)
        assert area.root == ROOT
        assert area.workdir == ROOT / "package" / "sub"
        assert area.base_tree == SHA256

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("kind", SEScratchAreaInvalidKind),
            ("root", SEScratchAreaInvalidRoot),
            ("workdir", SEScratchAreaInvalidWorkdir),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidScratchAreaException]) -> None:
        in_place = {"kind": "in-place", "root": ROOT, "workdir": ROOT, "base_tree": None}

        assert ScratchArea.model_validate(in_place).base_tree is None

        fields = valid_fields()
        fields[field] = None

        with pytest.raises(exception):
            ScratchArea.model_validate(fields)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("kind", "branch", SEScratchAreaInvalidKind),
            ("kind", "in_place", SEScratchAreaInvalidKind),
            ("kind", "", SEScratchAreaInvalidKind),
            ("kind", 1, SEScratchAreaInvalidKind),
            ("kind", True, SEScratchAreaInvalidKind),
            ("root", "", SEScratchAreaInvalidRoot),
            ("root", "   ", SEScratchAreaInvalidRoot),
            ("root", 5, SEScratchAreaInvalidRoot),
            ("root", True, SEScratchAreaInvalidRoot),
            ("workdir", "", SEScratchAreaInvalidWorkdir),
            ("workdir", "   ", SEScratchAreaInvalidWorkdir),
            ("workdir", 5, SEScratchAreaInvalidWorkdir),
            ("workdir", True, SEScratchAreaInvalidWorkdir),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: Union[str, int, bool], exception: Type[SEInvalidScratchAreaException]
    ) -> None:
        fields = valid_fields()
        fields[field] = value

        with pytest.raises(exception):
            ScratchArea.model_validate(fields)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ScratchArea.model_validate({**valid_fields(), "branch": "main"})

    def test_round_trip(self) -> None:
        area = ScratchArea.model_validate(valid_fields())

        assert ScratchArea.model_validate(area.model_dump(by_alias=True)) == area
        assert ScratchArea.model_validate_json(area.model_dump_json()) == area

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("root", "relative/area", SEScratchAreaInvalidRoot),
            ("root", Path("relative"), SEScratchAreaInvalidRoot),
            ("workdir", "relative/area", SEScratchAreaInvalidWorkdir),
            ("workdir", Path("relative"), SEScratchAreaInvalidWorkdir),
        ],
    )
    def test_a_relative_root_or_workdir_is_refused(
        self, field: str, value: Union[str, Path], exception: Type[SEInvalidScratchAreaException]
    ) -> None:
        fields = valid_fields()
        fields[field] = value

        with pytest.raises(exception):
            ScratchArea.model_validate(fields)

    @pytest.mark.parametrize(
        "workdir",
        [ROOT.parent, ROOT.parent / "other", ROOT.parent / f"{ROOT.name}-more"],
        ids=["parent", "sibling", "sibling-sharing-a-prefix"],
    )
    def test_a_workdir_outside_the_root_is_refused(self, workdir: Path) -> None:
        with pytest.raises(SEScratchAreaWorkdirOutsideRoot):
            ScratchArea.model_validate({**valid_fields(), "workdir": workdir})

    @pytest.mark.parametrize("workdir", [ROOT, ROOT / "package" / "deeper"], ids=["root", "below"])
    def test_a_workdir_that_is_the_root_or_below_it_is_accepted(self, workdir: Path) -> None:
        area = ScratchArea.model_validate({**valid_fields(), "workdir": workdir})

        assert area.workdir == workdir

    @pytest.mark.parametrize(
        ("kind", "base_tree"),
        [
            ("worktree", None),
            ("empty", SHA1),
            ("in-place", SHA1),
        ],
    )
    def test_a_base_tree_that_does_not_match_the_kind_is_refused(self, kind: str, base_tree: Optional[str]) -> None:
        with pytest.raises(SEScratchAreaBaseTreeMismatch):
            ScratchArea.model_validate({**valid_fields(), "kind": kind, "base_tree": base_tree})

    def test_a_worktree_area_without_a_base_tree_key_is_refused(self) -> None:
        with pytest.raises(SEScratchAreaBaseTreeMismatch):
            ScratchArea(kind=ScratchKind.WORKTREE, root=ROOT, workdir=ROOT)

    @pytest.mark.parametrize("kind", [ScratchKind.EMPTY, ScratchKind.IN_PLACE])
    def test_an_area_that_is_no_worktree_has_no_base_tree(self, kind: ScratchKind) -> None:
        area = ScratchArea(kind=kind, root=ROOT, workdir=ROOT)

        assert area.kind is kind
        assert area.base_tree is None

    @pytest.mark.parametrize(
        "base_tree",
        ["", "   ", "a" * 39, "a" * 41, "b" * 63, "b" * 65, "g" * 40, "z" * 64, 12, True],
    )
    def test_a_bad_object_id_is_refused(self, base_tree: Union[str, int, bool]) -> None:
        with pytest.raises(SEScratchAreaInvalidBaseTree):
            ScratchArea.model_validate({**valid_fields(), "base_tree": base_tree})

    @pytest.mark.parametrize("object_id", ["ABCDEF0123" * 4, "0123456789ABCDEF" * 4], ids=["sha1", "sha256"])
    def test_an_upper_case_object_id_is_lower_cased(self, object_id: str) -> None:
        area = ScratchArea.model_validate({**valid_fields(), "base_tree": object_id})

        assert area.base_tree == object_id.lower()

    def test_the_keys_are_kebab_case_when_read(self) -> None:
        area = ScratchArea.model_validate(
            {"kind": "worktree", "root": str(ROOT), "workdir": str(ROOT), "base-tree": SHA1}
        )

        assert area.base_tree == SHA1

    def test_the_keys_are_kebab_case_when_written(self) -> None:
        area = ScratchArea.model_validate(valid_fields())

        dumped = area.model_dump(by_alias=True)
        written = json.loads(area.model_dump_json())

        assert set(dumped) == {"kind", "root", "workdir", "base-tree"}
        assert set(written) == {"kind", "root", "workdir", "base-tree"}
        assert written["kind"] == "worktree"
        assert written["base-tree"] == SHA1

    def test_a_path_with_spaces_and_non_ascii_letters_is_kept(self) -> None:
        root = ROOT / "dossier été" / "Zürich area"

        area = ScratchArea(kind=ScratchKind.EMPTY, root=root, workdir=root / "sous dossier ñ")

        assert area.root == root
        assert area.workdir == root / "sous dossier ñ"
        assert ScratchArea.model_validate_json(area.model_dump_json()) == area

    def test_an_area_is_frozen(self) -> None:
        area = ScratchArea.model_validate(valid_fields())

        with pytest.raises(ValidationError):
            area.kind = ScratchKind.EMPTY
