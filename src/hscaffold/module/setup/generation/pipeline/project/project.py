from __future__ import annotations

# Standard library imports
import json
import shlex
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.model.core.config.git.pipeline.config import PipelineConfig


class ProjectJobRender:
    """Render the jobs of the four safeguards of a project with images, an API or front ends.

    Attributes:
        FOLDER (str): The folder of the project parts, below the pipeline template's folder.
        IMAGE_JOB (str): The id of the job that builds, pushes and signs the images.
        SCAN_JOB (str): The id of the job that scans the images built without cache.
        DOCUMENT_JOB (str): The id of the job that exports each API document under two hash seeds.
        PLAYWRIGHT_JOB (str): The id of the job that runs Playwright when its paths change.
        SIGN_ATTEMPTS (int): The number of attempts to sign an image.
        HASH_SEEDS (Tuple[str, str]): The two hash seeds of an export.
        logger (Logger): Logger instance.

    Notes:
        - A host differs only by its templates: the code has no branch on a host's name.
        - **No content of a file is logged**, only counts.
        - ``TemplateRenderer.fill`` raises for a placeholder with no value.
    """

    FOLDER: ClassVar[str] = "project"
    IMAGE_JOB: ClassVar[str] = "images"
    SCAN_JOB: ClassVar[str] = "image-scan"
    DOCUMENT_JOB: ClassVar[str] = "api-documents"
    PLAYWRIGHT_JOB: ClassVar[str] = "playwright"
    SIGN_ATTEMPTS: ClassVar[int] = 3
    HASH_SEEDS: ClassVar[Tuple[str, str]] = ("1", "2")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the renderer.

        Args:
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _quoted(self, value: str) -> str:
        """Write a value as a YAML double-quoted scalar.

        Args:
            value (str): The value.

        Returns:
            str: The value in double quotes, escaped as JSON.
        """
        return json.dumps(value, ensure_ascii=False)

    def _fill(self, path: Path, values: Dict[str, str]) -> str:
        """Fill one part and remove its trailing line feeds.

        Args:
            path (Path): The part.
            values (Dict[str, str]): The value of each placeholder.

        Returns:
            str: The filled part, with no trailing line feed.
        """
        return TemplateRenderer().fill(path, values).rstrip("\n")

    def _step(self, parts: Path, name: str, lines: List[str]) -> str:
        """Fill one step of the root folder from the lines of its script.

        Args:
            parts (Path): The folder of the pipeline template's parts.
            name (str): The name of the step.
            lines (List[str]): The lines of the script.

        Returns:
            str: The filled step.
        """
        script = "\n".join(lines)
        values = {
            "name": self._quoted(name),
            "folder": self._quoted("."),
            "command": self._quoted(script),
            "script": self._quoted(script),
        }
        self.logger.debug("Filled a step of %d lines.", len(lines))
        return self._fill(parts / "step.yml", values)

    def _job(self, name: str, template: Path, values: Dict[str, str]) -> str:
        """Fill the job of one safeguard.

        Args:
            name (str): The name of the job, in the logs.
            template (Path): The part of the job.
            values (Dict[str, str]): The value of each placeholder.

        Returns:
            str: The filled job.
        """
        self.logger.debug("Filled the job %s.", name)
        return self._fill(template, values)

    def _sign_lines(self, image: str, command: str) -> List[str]:
        """Build the lines that sign an image, retried.

        Args:
            image (str): The reference of the image.
            command (str): The sign command.

        Returns:
            List[str]: The export of ``IMAGE`` and the retry loop.
        """
        attempts = self.SIGN_ATTEMPTS
        self.logger.debug("Signing is tried %d times.", attempts)
        return [
            f"export IMAGE={image}",
            f"for attempt in $(seq 1 {attempts}); do",
            f"  if {command}; then break; fi",
            f'  if [ "$attempt" -eq {attempts} ]; then exit 1; fi',
            "done",
        ]

    def _image_steps(self, parts: Path, pipeline: PipelineConfig) -> List[str]:
        """Build the steps that build, push and sign each image.

        Args:
            parts (Path): The folder of the pipeline template's parts.
            pipeline (PipelineConfig): The pipeline section.

        Returns:
            List[str]: The filled steps, one per image.
        """
        steps: List[str] = []
        for item in pipeline.images:
            reference = f"{shlex.quote(item.name)}:$TAG"
            lines = [
                f"docker build --file {shlex.quote(item.file)} --tag {reference} {shlex.quote(item.context)}",
                f"docker push {reference}",
            ]
            if pipeline.sign_command:
                lines.extend(self._sign_lines(reference, pipeline.sign_command))
            steps.append(self._step(parts, f"Build and push {item.name}", lines))
        self.logger.debug("Built %d image steps.", len(steps))
        return steps

    def _scan_steps(self, parts: Path, pipeline: PipelineConfig) -> List[str]:
        """Build the steps that scan each image built without cache.

        Args:
            parts (Path): The folder of the pipeline template's parts.
            pipeline (PipelineConfig): The pipeline section.

        Returns:
            List[str]: The filled steps, one per image.
        """
        steps: List[str] = []
        for item in pipeline.images:
            reference = f"{shlex.quote(item.name)}:scan"
            lines = [
                f"docker build --pull --no-cache --file {shlex.quote(item.file)} --tag {reference} "
                f"{shlex.quote(item.context)}",
                f"IMAGE={reference} {pipeline.scan_command}",
            ]
            steps.append(self._step(parts, f"Scan {item.name}", lines))
        self.logger.debug("Built %d scan steps.", len(steps))
        return steps

    def _document_steps(self, parts: Path, pipeline: PipelineConfig) -> List[str]:
        """Build the steps that export each API document under two hash seeds.

        Args:
            parts (Path): The folder of the pipeline template's parts.
            pipeline (PipelineConfig): The pipeline section.

        Returns:
            List[str]: The filled steps, one per document.
        """
        first, second = self.HASH_SEEDS
        steps: List[str] = []
        for document in pipeline.api_documents:
            path = shlex.quote(document.path)
            copy = shlex.quote(f"{document.path}.seed-1")
            message = shlex.quote(f"{document.path} differs between two hash seeds.")
            lines = [
                f"{document.seed_variable}={first} {document.export_command}",
                f"cp {path} {copy}",
                f"{document.seed_variable}={second} {document.export_command}",
                f"cmp -s {copy} {path} || {{ echo {message} >&2; exit 1; }}",
                f"rm {copy}",
            ]
            steps.append(self._step(parts, f"Export {document.path}", lines))
        self.logger.debug("Built %d document steps.", len(steps))
        return steps

    def _word(self, value: str) -> str:
        """Quote a value as one shell word, in double quotes when they keep it literal.

        Args:
            value (str): The value.

        Returns:
            str: The value, quoted only when the shell would split or expand it.
        """
        quoted = shlex.quote(value)
        if quoted == value or any(char in value for char in "\"$`\\!'"):
            return quoted
        self.logger.debug("A word is kept literal in double quotes.")
        return f'"{value}"'

    def _watched(self, pipeline: PipelineConfig) -> List[str]:
        """List the paths whose change runs Playwright.

        Args:
            pipeline (PipelineConfig): The pipeline section.

        Returns:
            List[str]: The front-end globs, the API documents and the stack files.
        """
        watched = [f"{folder.rstrip('/')}/**" for folder in pipeline.front_ends]
        watched.extend(document.path for document in pipeline.api_documents)
        watched.extend(pipeline.stack_files)
        self.logger.debug("Watching %d paths.", len(watched))
        return watched

    def _jobs_of(
        self, pipeline: PipelineConfig, parts: Path, image: str, setups: List[str]
    ) -> List[Tuple[str, Path, Dict[str, str]]]:
        """List the jobs to fill, in order.

        Args:
            pipeline (PipelineConfig): The pipeline section.
            parts (Path): The folder of the pipeline template's parts.
            image (str): The image text of the packs' CI tools.
            setups (List[str]): The filled set-ups of the packs' CI tools.

        Returns:
            List[Tuple[str, Path, Dict[str, str]]]: The id, part and placeholders of each job.
        """
        folder = parts / self.FOLDER
        jobs: List[Tuple[str, Path, Dict[str, str]]] = []
        if pipeline.images:
            steps = "\n".join(self._image_steps(parts, pipeline))
            jobs.append((self.IMAGE_JOB, folder / "image.yml", self._values(self.IMAGE_JOB, "Images", steps)))
            if pipeline.scan_command:
                steps = "\n".join(self._scan_steps(parts, pipeline))
                jobs.append((self.SCAN_JOB, folder / "scan.yml", self._values(self.SCAN_JOB, "Image scan", steps)))
        if pipeline.api_documents:
            steps = "\n".join(setups + self._document_steps(parts, pipeline))
            values = self._values(self.DOCUMENT_JOB, "API documents", steps)
            values["image"] = self._quoted(image)
            jobs.append((self.DOCUMENT_JOB, folder / "document.yml", values))
        if pipeline.front_ends:
            command = pipeline.playwright_command if pipeline.playwright_command else ""
            steps = "\n".join([*setups, self._step(parts, "Playwright", [command])])
            values = self._values(self.PLAYWRIGHT_JOB, "Playwright", steps)
            watched = self._watched(pipeline)
            values["image"] = self._quoted(image)
            values["paths"] = json.dumps(watched, ensure_ascii=False)
            values["patterns"] = " ".join(self._word(path) for path in watched)
            jobs.append((self.PLAYWRIGHT_JOB, folder / "playwright.yml", values))
        self.logger.debug("Listed %d project jobs.", len(jobs))
        return jobs

    def _values(self, job_id: str, name: str, steps: str) -> Dict[str, str]:
        """Give the placeholders every job has.

        Args:
            job_id (str): The id of the job.
            name (str): The name of the job.
            steps (str): The filled steps.

        Returns:
            Dict[str, str]: The id, the quoted name and the steps.
        """
        return {"id": job_id, "name": self._quoted(name), "steps": steps}

    ############################
    # Publicly Exposed Methods #
    ############################

    def jobs(self, pipeline: Optional[PipelineConfig], parts: Path, image: str, setups: List[str]) -> List[str]:
        """Fill the jobs of the safeguards the pipeline section turns on.

        Args:
            pipeline (Optional[PipelineConfig]): The ``git.pipeline`` section, or ``None``.
            parts (Path): The folder of the pipeline template's parts.
            image (str): The image text of the packs' CI tools.
            setups (List[str]): The filled set-ups of the packs' CI tools.

        Returns:
            List[str]: The filled jobs: images, scan, API documents, then Playwright. Empty with no section or an
            empty one.
        """
        if pipeline is None or pipeline.is_empty():
            self.logger.debug("The project has no safeguard job.")
            return []
        filled = [
            self._job(job_id, template, values)
            for job_id, template, values in self._jobs_of(pipeline, parts, image, setups)
        ]
        self.logger.info("Rendered %d project jobs.", len(filled))
        return filled
