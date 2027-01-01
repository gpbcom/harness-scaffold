from __future__ import annotations

from typing import ClassVar

from tests.module.ticket.done.check.stand_in_pack import StandInPack


class SuitePack(StandInPack):
    """The stand-in pack whose quiet commands run the folders they are given as a convention suite.

    A file holding ``broken convention`` fails it. The code ends with no line break, since a CI reader strips the
    command of a job.
    """

    QUIET_CODE: ClassVar[str] = """import pathlib, sys
broken = [
    path.as_posix()
    for folder in sys.argv[1:]
    for path in sorted(pathlib.Path(folder).rglob('*.py'))
    if 'broken convention' in path.read_text(encoding='utf-8')
]
print(chr(10).join(broken))
raise SystemExit(1 if broken else 0)"""
