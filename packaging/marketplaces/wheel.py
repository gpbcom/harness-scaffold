from __future__ import annotations

# Standard library imports
import hashlib
import io
import json
import logging
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from http.client import HTTPException
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple


class WheelInstall:
    """Install of the engine's wheel, only once its SHA-256 matches the one the plugin carries.

    Attributes:
        SETTINGS_NAME (str): File name of the settings, beside this file.
        KEYS (Tuple[str, ...]): Keys the settings must hold, each a string that is not blank.
        SCHEMES (Tuple[str, ...]): Starts of the addresses the wheel may be downloaded from.
        CHUNK_SIZE_B (int): Size of each part of the wheel read at once.
        TIMEOUT_S (int): Longest wait for the download server, and longest time the install command may take.
        CHANNELS (str): The other ways to install the engine.
        settings_file (Path): File of the settings.
        logger (Logger): Logger of the install.

    Notes:
        - This file runs on a machine without the engine (``python3 wheel.py``), so it uses the standard library
          alone, and is never imported as a package.
        - The bundle builder copies it, unchanged, beside its settings in the install skill.
    """

    SETTINGS_NAME: ClassVar[str] = "wheel.json"
    KEYS: ClassVar[Tuple[str, ...]] = ("distribution", "sha256", "url", "version", "wheel")
    SCHEMES: ClassVar[Tuple[str, ...]] = ("https://", "http://")
    CHUNK_SIZE_B: ClassVar[int] = 65536
    TIMEOUT_S: ClassVar[int] = 600
    CHANNELS: ClassVar[str] = (
        "Install it by another channel: the binaries of each GitHub release, the Homebrew tap, winget, Scoop, "
        "or the install scripts for shells and PowerShell, at https://github.com/gpbcom/harness-scaffold/releases."
    )

    def __init__(self, settings: Path, logger: Optional[Logger] = None) -> None:
        """Create the install of the wheel the settings name.

        Args:
            settings (Path): File of the settings.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.settings_file = settings
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _settings(self) -> Dict[str, str]:
        """Read the settings.

        Returns:
            Dict[str, str]: The value of each key of ``KEYS``.

        Raises:
            FileNotFoundError: When the settings file is missing.
            OSError: When the settings file cannot be read.
            ValueError: When the settings are not a JSON object holding every key as a string that is not blank,
                or when the address of the wheel starts with none of ``SCHEMES``.
        """
        try:
            content = json.loads(self.settings_file.read_text(encoding="utf-8"))
        except (OSError, ValueError, RecursionError) as error:
            self.logger.error("Cannot read the settings %s: %s.", self.settings_file, type(error).__name__)
            if isinstance(error, RecursionError):
                raise ValueError(f"The settings {self.settings_file} are nested too deeply.") from error
            raise
        if not isinstance(content, dict):
            self.logger.error("The settings %s are not a JSON object.", self.settings_file)
            raise ValueError(f"The settings {self.settings_file} are not a JSON object.")
        settings: Dict[str, str] = {}
        for key in self.KEYS:
            value = content.get(key)
            if not isinstance(value, str) or not value.strip():
                self.logger.error("The setting %s of %s is missing or blank.", key, self.settings_file)
                raise ValueError(f"The setting {key!r} is missing or blank.")
            settings[key] = value
        if not settings["url"].startswith(self.SCHEMES):
            self.logger.error("The address of the wheel in %s is not a web address.", self.settings_file)
            raise ValueError("The address of the wheel is not a web address.")
        self.logger.debug("Read the settings %s.", self.settings_file)
        return settings

    def _run_installer(self, command: List[str]) -> int:
        """Run the install command and write its output as it is.

        Args:
            command (List[str]): The program and its arguments.

        Returns:
            int: The exit code of the command, -1 when it cannot start or does not finish in time.
        """
        try:
            done = subprocess.run(
                command,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
                timeout=self.TIMEOUT_S,
            )
        except (OSError, subprocess.TimeoutExpired) as error:
            self.logger.warning("The install command did not finish: %s.", type(error).__name__)
            return -1
        sys.stdout.write(done.stdout)
        sys.stdout.write(done.stderr)
        self.logger.debug("The install command ended with exit code %d.", done.returncode)
        return done.returncode

    ############################
    # Publicly Exposed Methods #
    ############################

    def installer(self) -> Optional[List[str]]:
        """Find the command that installs a wheel, with ``uv`` first and then ``pipx``.

        Returns:
            Optional[List[str]]: The command without the wheel, ``None`` when neither tool is on the path.
        """
        uv = shutil.which("uv")
        if uv is not None:
            self.logger.debug("Found uv at %s.", uv)
            return [uv, "tool", "install"]
        pipx = shutil.which("pipx")
        if pipx is not None:
            self.logger.debug("Found pipx at %s.", pipx)
            return [pipx, "install"]
        self.logger.warning("Neither uv nor pipx is on the path.")
        return None

    def digest(self, path: Path) -> str:
        """Compute the SHA-256 of one file.

        Args:
            path (Path): File to read.

        Returns:
            str: The digest, in lowercase hexadecimal.

        Raises:
            OSError: When the file cannot be read.
        """
        total = hashlib.sha256()
        try:
            with path.open("rb") as file:
                while chunk := file.read(self.CHUNK_SIZE_B):
                    total.update(chunk)
        except OSError as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise
        self.logger.debug("Computed the SHA-256 of %s.", path)
        return total.hexdigest()

    def download(self, folder: Path) -> Path:
        """Download the wheel the settings name.

        Args:
            folder (Path): Folder that receives the wheel.

        Returns:
            Path: The downloaded file.

        Raises:
            FileNotFoundError: When the settings file is missing.
            ValueError: When the settings are invalid.
            OSError: When the download fails.
        """
        settings = self._settings()
        path = folder / settings["wheel"]
        try:
            with urllib.request.urlopen(settings["url"], timeout=self.TIMEOUT_S) as response, path.open("wb") as file:
                shutil.copyfileobj(response, file, self.CHUNK_SIZE_B)
        except (OSError, HTTPException) as error:
            self.logger.error("Cannot download %s: %s.", settings["url"], type(error).__name__)
            if isinstance(error, HTTPException):
                raise OSError(f"The download of {settings['url']} failed.") from error
            raise
        self.logger.info("Downloaded %s to %s.", settings["url"], path)
        return path

    def install(self) -> int:
        """Download the wheel, compare its SHA-256 and only then install it.

        Returns:
            int: 0 when the wheel is installed, 1 when the settings, the download or the install command fail,
                2 when the SHA-256 differs, 3 when neither ``uv`` nor ``pipx`` is on the path.

        Notes:
            - **Nothing is installed from a wheel whose SHA-256 differs from the one of the settings.**
            - The wheel is downloaded into a temporary folder, removed whatever happens.
        """
        try:
            settings = self._settings()
        except (OSError, ValueError) as error:
            self.logger.warning("The install settings were refused: %s.", type(error).__name__)
            sys.stdout.write(f"The install settings {self.settings_file} are missing or invalid.\n")
            return 1
        command = self.installer()
        if command is None:
            sys.stdout.write("Neither uv nor pipx is on the path, so nothing was installed.\n")
            sys.stdout.write(f"{self.CHANNELS}\n")
            return 3
        with tempfile.TemporaryDirectory() as folder:
            try:
                wheel = self.download(Path(folder))
                actual = self.digest(wheel)
            except OSError as error:
                self.logger.warning("The wheel was not downloaded: %s.", type(error).__name__)
                sys.stdout.write(f"The wheel {settings['url']} could not be downloaded.\n")
                return 1
            expected = settings["sha256"].lower()
            if actual != expected:
                self.logger.warning("The SHA-256 of %s differs from the expected one.", wheel)
                sys.stdout.write(
                    f"The SHA-256 of the downloaded wheel is {actual}, but the plugin carries {expected}. "
                    "Nothing was installed.\n"
                )
                return 2
            code = self._run_installer([*command, str(wheel)])
        if code != 0:
            self.logger.warning("The install command failed with exit code %d.", code)
            sys.stdout.write(f"The install command failed with exit code {code}.\n")
            return 1
        sys.stdout.write(f"Installed {settings['distribution']} {settings['version']} with {Path(command[0]).stem}.\n")
        self.logger.info("Installed %s %s.", settings["distribution"], settings["version"])
        return 0

    @staticmethod
    def main() -> int:
        """Install the wheel the settings beside this file name.

        Returns:
            int: The result of ``install``.

        Notes:
            - The logs go to the standard error, so the standard output holds the answer alone.
            - A character the console cannot show is replaced, so the output of the install command never stops
              this script.
        """
        logging.basicConfig(stream=sys.stderr, level=logging.WARNING)
        if isinstance(sys.stdout, io.TextIOWrapper):
            sys.stdout.reconfigure(errors="replace")
        return WheelInstall(Path(__file__).resolve().parent / WheelInstall.SETTINGS_NAME).install()


if __name__ == "__main__":
    sys.exit(WheelInstall.main())
