from __future__ import annotations

from typing import List, Optional

import pytest

from hscaffold.module.rule.hook.guard.shell.shell import ShellCommandReader


class TestShellCommandReader:
    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("git status", [["git", "status"]]),
            ("a; b", [["a"], ["b"]]),
            ("a && b || c", [["a"], ["b"], ["c"]]),
            ("a | b", [["a"], ["b"]]),
            ("a & b", [["a"], ["b"]]),
            ("a\nb\n\nc", [["a"], ["b"], ["c"]]),
            ("a; b && c || d | e & f\ng", [["a"], ["b"], ["c"], ["d"], ["e"], ["f"], ["g"]]),
            ("git \\\n  status", [["git", "status"]]),
            ("# a comment\nls", [["ls"]]),
            ("ls  # a trailing comment", [["ls"]]),
            ("echo \"a; b\" 'c && d'", [["echo", "a; b", "c && d"]]),
            ("FOO=1 BAR=2 make test", [["FOO=1", "BAR=2", "make", "test"]]),
            ("bash -c 'git push; ls'", [["git", "push"], ["ls"]]),
            ("bash -lc 'git push && ls'", [["git", "push"], ["ls"]]),
            ('sh -c "git push"', [["git", "push"]]),
            ("zsh -c 'git push'", [["git", "push"]]),
            ("env FOO=1 git status", [["FOO=1", "git", "status"]]),
            ("command git status", [["git", "status"]]),
            ("exec git status", [["git", "status"]]),
            ("nohup git status", [["git", "status"]]),
            ("time git status", [["git", "status"]]),
            ("sudo git status", [["git", "status"]]),
            ("/usr/bin/env git push origin main", [["git", "push", "origin", "main"]]),
            ('cat "C:\\Users\\me\\file.txt"', [["cat", "C:\\Users\\me\\file.txt"]]),
            ("", []),
            ("  \n \n", []),
        ],
    )
    def test_commands_are_read_as_their_words(self, text: str, expected: List[List[str]]) -> None:
        assert ShellCommandReader().commands(text) == expected

    def test_a_here_document_body_is_not_read_as_commands(self) -> None:
        commands = ShellCommandReader().commands("cat <<EOF\ngit push --force\nEOF\nls")

        assert commands is not None
        assert ["git", "push", "--force"] not in commands
        assert commands[-1] == ["ls"]

    def test_a_quoted_here_document_body_is_not_read_as_commands(self) -> None:
        commands = ShellCommandReader().commands("cat <<'EOF'\nrm -rf /\nEOF\n")

        assert commands is not None
        assert ["rm", "-rf", "/"] not in commands

    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("echo $(git rev-parse HEAD)", ["git", "rev-parse", "HEAD"]),
            ("echo `git rev-parse HEAD`", ["git", "rev-parse", "HEAD"]),
            ("(cd a && git push)", ["git", "push"]),
            ('echo "$(git push)"', ["git", "push"]),
        ],
    )
    def test_commands_inside_substitutions_and_sub_shells_are_read_too(self, text: str, expected: List[str]) -> None:
        commands = ShellCommandReader().commands(text)

        assert commands is not None
        assert expected in commands

    @pytest.mark.parametrize(
        "text", ["echo 'abc", 'echo "abc', "echo $(ls", "echo `ls", "cat <<EOF\nbody", "bash -c 'echo 'a"]
    )
    def test_a_text_that_cannot_be_read_gives_none(self, text: str) -> None:
        result: Optional[List[List[str]]] = ShellCommandReader().commands(text)

        assert result is None
