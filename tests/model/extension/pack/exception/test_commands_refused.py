from __future__ import annotations

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.pack.exception import SELanguagePackCommandsRefusedError, SELanguagePackError


class TestCommandsRefused:
    def test_the_error_is_a_language_pack_error(self) -> None:
        assert issubclass(SELanguagePackCommandsRefusedError, SELanguagePackError)

    def test_the_pack_id_is_kept(self) -> None:
        error = SELanguagePackCommandsRefusedError("generic", "A cause.", "An action.")

        assert error.pack_id == "generic"
        assert error.message == "A cause.\nAn action."

    def test_the_error_exits_with_usage(self) -> None:
        error = SELanguagePackCommandsRefusedError("generic", "A cause.", "An action.")

        assert SELanguagePackCommandsRefusedError.EXIT_CODE == ExitCode.USAGE
        assert error.exit_code == ExitCode.USAGE
