from __future__ import annotations

# Standard library imports
import inspect
import json
import re
import shlex
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, Dict, List, Optional, Pattern, Tuple

# Third-party imports
import yaml

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.pipeline.file.file import PipelineFile
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.module.setup.generation.raw.file.file import RawFile
from hscaffold.module.board.release.document.document import ReleaseDocuments
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.setup.generation.pipeline.automerge.automerge import AutomergeJobRender
from hscaffold.module.setup.generation.pipeline.project.project import ProjectJobRender
from hscaffold.module.setup.generation.pipeline.release.release import ReleaseJobRender
from hscaffold.module.setup.generation.pipeline.shard.shard import ShardJobRender


class PipelineRender:
    """Render the CI pipeline of the configured Git host from the CI steps of the language packs.

    Attributes:
        TOOL_FOLDER (str): The folder of the parts that set a tool up, below the pipeline template's folder.
        IMAGE_FOLDER (str): The folder of the parts that name a job's image, below the same folder.
        RELEASE_PART (str): The part that holds the release job, in the same folder.
        NOTES_FOLDER (str): The folder of the release notes.
        RELEASE_IMAGE_PART (str): The part, in the image folder, that names the release job's image.
        REBASE_PART (str): The part that holds the rebase job, in the same folder.
        REBASE_OPERATION (str): The operation a degradation names when the host cannot rebase.
        NODE_DEFAULT_VERSION (str): The Node.js release the release job installs when no step names one.
        JOB_ID_PATTERN (Pattern[str]): The first line of a keyed job, its id followed by a colon.
        lookup (AdapterLookup): The adapters of the configuration.
        packs (PackSet): The language packs of the configuration.
        logger (Logger): Logger instance.

    Notes:
        - A host differs only by its templates: the code has no branch on a host's name.
        - **Nothing is written, and no content of a file is logged**, only paths and counts.
        - ``TemplateRenderer.fill`` raises for a placeholder with no value.
    """

    TOOL_FOLDER: ClassVar[str] = "tool"
    IMAGE_FOLDER: ClassVar[str] = "image"
    RELEASE_PART: ClassVar[str] = "release.yml"
    NOTES_FOLDER: ClassVar[str] = "docs/releases"
    RELEASE_IMAGE_PART: ClassVar[str] = "release.txt"
    REBASE_PART: ClassVar[str] = "rebase.yml"
    REBASE_OPERATION: ClassVar[str] = "rebase-after-merge"
    NODE_DEFAULT_VERSION: ClassVar[str] = "lts"
    JOB_ID_PATTERN: ClassVar[Pattern[str]] = re.compile(r"^\s*([A-Za-z0-9_-]+):\s*$")

    def __init__(
        self,
        lookup: Optional[AdapterLookup] = None,
        packs: Optional[PackSet] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the renderer.

        Args:
            lookup (Optional[AdapterLookup]): The adapters, a new lookup when ``None``.
            packs (Optional[PackSet]): The language packs, a new set when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.lookup = lookup if lookup else AdapterLookup()
        self.packs = packs if packs else PackSet()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _files(self, config: HarnessConfig) -> Tuple[List[PipelineFile], Path, str]:
        """Give the pipeline files of the host and the templates folder of its adapter.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            Tuple[List[PipelineFile], Path, str]: The files, empty on a degradation, the adapter's templates folder
            and its id.
        """
        adapter = self.lookup.git_host(config)
        folder = AppConfigFile().templates_of(Path(inspect.getfile(type(adapter))))
        files = adapter.pipeline_files(config)
        if not isinstance(files, list):
            self.logger.debug("The host %s gives no pipeline.", adapter.ID)
            return [], folder, adapter.ID
        return files, folder, adapter.ID

    def _host_name(self, config: HarnessConfig) -> str:
        """Give the name a degradation gives the Git host.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            str: The display name of the host, its id when it has none.
        """
        adapter = self.lookup.git_host(config)
        self.logger.debug("Naming the host %s.", adapter.ID)
        return adapter.DISPLAY_NAME or adapter.ID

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

    def _folder_of(self, folder: str, step: CiStep) -> str:
        """Join the folder of a pack and the working folder of a step.

        Args:
            folder (str): The folder of the pack.
            step (CiStep): The step.

        Returns:
            str: The POSIX path, ``.`` at the root.
        """
        return PurePosixPath(folder, step.working_folder).as_posix()

    def _script(self, folder: str, step: CiStep) -> str:
        """Build the shell script of a step.

        Args:
            folder (str): The folder the step runs in.
            step (CiStep): The step.

        Returns:
            str: The command, run in a subshell of the folder when it is not ``.``.
        """
        command = shlex.join(step.arguments)
        if folder == ".":
            self.logger.debug("A step runs at the root.")
            return command
        return f"(cd {shlex.quote(folder)} && {command})"

    def _tools(self, steps: List[CiStep]) -> Dict[str, str]:
        """List the tools of the steps once each, in order of appearance.

        Args:
            steps (List[CiStep]): The steps of a job.

        Returns:
            Dict[str, str]: The version of each tool, the first one given.
        """
        tools: Dict[str, str] = {}
        for step in steps:
            for entry in step.tool_versions:
                tools.setdefault(entry.key, entry.value)
        self.logger.debug("Found %d tools.", len(tools))
        return tools

    def _image(self, parts: Path, tools: Dict[str, str]) -> Tuple[str, Optional[str]]:
        """Choose the image of a job.

        Args:
            parts (Path): The folder of the pipeline template's parts.
            tools (Dict[str, str]): The version of each tool of the job.

        Returns:
            Tuple[str, Optional[str]]: The image text, and the tool that chose it, ``None`` for the default or none.
        """
        for tool, version in tools.items():
            part = parts / self.IMAGE_FOLDER / f"{tool}.txt"
            if part.is_file():
                self.logger.debug("The tool %s gives the image.", tool)
                return self._fill(part, {"version": version}), tool
        default = parts / self.IMAGE_FOLDER / "default.txt"
        if default.is_file():
            return self._fill(default, {}), None
        return "", None

    def _setups(self, parts: Path, tools: Dict[str, str], chosen: Optional[str], warn: bool = True) -> List[str]:
        """Fill the parts that set the tools up.

        Args:
            parts (Path): The folder of the pipeline template's parts.
            tools (Dict[str, str]): The version of each tool of the job.
            chosen (Optional[str]): The tool whose image the job uses.
            warn (bool): Whether a tool with no template is logged, ``False`` for a job that repeats the check jobs.

        Returns:
            List[str]: The filled parts, in order of the tools.
        """
        filled: List[str] = []
        for tool, version in tools.items():
            part = parts / self.TOOL_FOLDER / f"{tool}.yml"
            if part.is_file():
                filled.append(self._fill(part, {"version": version}))
            elif tool != chosen and warn:
                self.logger.warning("The tool %s has no template for this host.", tool)
        return filled

    def _lines(
        self, parts: Path, folder: str, tool_steps: List[CiStep], run_steps: List[CiStep]
    ) -> Tuple[str, List[str]]:
        """Fill the lines of a job: the set-ups of its tools, then its steps.

        Args:
            parts (Path): The folder of the pipeline template's parts.
            folder (str): The folder of the pack.
            tool_steps (List[CiStep]): The steps whose tools the job sets up.
            run_steps (List[CiStep]): The steps the job runs.

        Returns:
            Tuple[str, List[str]]: The image of the job and its filled lines.
        """
        tools = self._tools(tool_steps)
        image, chosen = self._image(parts, tools)
        lines = self._setups(parts, tools, chosen)
        for step in run_steps:
            where = self._folder_of(folder, step)
            command = shlex.join(step.arguments)
            values = {
                "name": self._quoted(step.name),
                "folder": self._quoted(where),
                "command": self._quoted(command),
                "script": self._quoted(self._script(where, step)),
            }
            lines.append(self._fill(parts / "step.yml", values))
        self.logger.debug("Filled the lines of %d steps.", len(run_steps))
        return image, lines

    def _job(self, parts: Path, job_id: str, pack: LanguagePack, folder: str, steps: List[CiStep]) -> str:
        """Fill one job.

        Args:
            parts (Path): The folder of the pipeline template's parts.
            job_id (str): The id of the job.
            pack (LanguagePack): The pack the job belongs to.
            folder (str): The folder of the pack.
            steps (List[CiStep]): The steps of the pack.

        Returns:
            str: The filled job.
        """
        image, lines = self._lines(parts, folder, steps, steps)
        values = {
            "id": job_id,
            "name": self._quoted(pack.describe().name),
            "image": self._quoted(image),
            "steps": "\n".join(lines),
        }
        self.logger.debug("Filled the job %s of %d steps.", job_id, len(steps))
        return self._fill(parts / "job.yml", values)

    def _split_jobs(
        self,
        config: HarnessConfig,
        parts: Path,
        job_id: str,
        pack: LanguagePack,
        folder: str,
        steps: List[CiStep],
        test: CiStep,
        runner: str,
    ) -> List[str]:
        """Fill the job of a pack without its test step, its shard jobs and their check.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            parts (Path): The folder of the pipeline template's parts.
            job_id (str): The id of the pack's job.
            pack (LanguagePack): The pack the jobs belong to.
            folder (str): The folder of the pack.
            steps (List[CiStep]): The steps of the pack.
            test (CiStep): The test step.
            runner (str): The runner of the test step.

        Returns:
            List[str]: The pack's job, then the shard jobs, then the check.
        """
        shard = ShardJobRender()
        own = self._job(parts, job_id, pack, folder, shard.once(steps))
        image, lines = self._lines(parts, folder, steps, shard.repeated(steps))
        name = pack.describe().name
        where = self._folder_of(folder, test)
        shards = shard.jobs(config, parts, job_id, name, image, lines, where, test, runner)
        check = shard.check(config, parts, job_id, name, image, lines, where, test, runner)
        self.logger.debug("Split the tests of the job %s.", job_id)
        return [own, *shards, check]

    def _jobs(self, config: HarnessConfig, parts: Path) -> Tuple[List[str], List[str]]:
        """Fill the jobs of every pack that gives CI steps.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            parts (Path): The folder of the pipeline template's parts.

        Returns:
            Tuple[List[str], List[str]]: The filled jobs, in pack order, and the ids of the shard checks.
        """
        jobs: List[str] = []
        checks: List[str] = []
        shard = ShardJobRender()
        split = shard.enabled(config)
        for pack in self.packs.packs(config):
            steps = pack.ci_steps(config)
            if not steps:
                continue
            pack_id = pack.describe().id
            test = shard.test_step(steps) if split else None
            runner = shard.runner(parts, steps) if test else None
            if test and runner is None:
                self.logger.warning("The pack %s cannot split its tests, so they run in one job.", pack_id)
            for position, folder in enumerate(self.packs.folders(config, pack), start=1):
                job_id = pack_id if position == 1 else f"{pack_id}-{position}"
                if test and runner:
                    jobs.extend(self._split_jobs(config, parts, job_id, pack, folder, steps, test, runner))
                    checks.append(shard.check_id(job_id))
                else:
                    jobs.append(self._job(parts, job_id, pack, folder, steps))
        self.logger.info("Rendered %d jobs.", len(jobs))
        return jobs, checks

    def _project_jobs(self, config: HarnessConfig, parts: Path) -> List[str]:
        """Fill the jobs of the project safeguards, with the CI tools of every pack.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            parts (Path): The folder of the pipeline template's parts.

        Returns:
            List[str]: The filled jobs, empty with no ``git.pipeline`` section or an empty one.
        """
        pipeline = config.git.pipeline
        if pipeline is None or pipeline.is_empty():
            return []
        steps: List[CiStep] = []
        for pack in self.packs.packs(config):
            steps.extend(pack.ci_steps(config))
        tools = self._tools(steps)
        image, chosen = self._image(parts, tools)
        setups = self._setups(parts, tools, chosen)
        self.logger.debug("The project jobs use %d tools.", len(tools))
        return ProjectJobRender().jobs(pipeline, parts, image, setups)

    def _job_ids(self, jobs: List[str]) -> List[str]:
        """Read the ids of the filled jobs.

        Args:
            jobs (List[str]): The filled jobs.

        Returns:
            List[str]: The id of each job whose first line is a key, in order.
        """
        ids: List[str] = []
        for job in jobs:
            found = self.JOB_ID_PATTERN.match(job.splitlines()[0]) if job else None
            if found:
                ids.append(found.group(1))
        self.logger.debug("Found %d job ids.", len(ids))
        return ids

    def _awaited_ids(self, jobs: List[str]) -> List[str]:
        """Read the id of every job the automerge job can wait for.

        Args:
            jobs (List[str]): The filled jobs.

        Returns:
            List[str]: The key of each job, in order, but those under ``rules``.

        Notes:
            - A part may hold several jobs, or open with a comment, so each is read as YAML. A part that is a list
              of steps holds no key.
            - A job under ``rules`` may be absent from a pipeline, and a job cannot need an absent one.
        """
        ids: List[str] = []
        for job in jobs:
            document = yaml.safe_load(job)
            if isinstance(document, dict):
                ids.extend(str(key) for key, body in document.items() if "rules" not in body)
        self.logger.debug("The automerge job can wait for %d jobs.", len(ids))
        return ids

    def _pull_jobs(self, config: HarnessConfig, parts: Path, jobs: List[str], checks: List[str]) -> List[str]:
        """Fill the pull request check of the host and its automerge job, which waits for the check too.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            parts (Path): The folder of the pipeline template's parts.
            jobs (List[str]): The filled jobs that run before them.
            checks (List[str]): The ids of the shard checks.

        Returns:
            List[str]: The filled jobs, empty when the host has neither part.
        """
        automerge = AutomergeJobRender()
        needs = self._awaited_ids(jobs)
        if (parts / automerge.PULL_PART).is_file():
            needs.append(automerge.PULL_JOB)
        filled = automerge.jobs(config, parts, needs, checks=checks)
        self.logger.debug("Filled %d pull request jobs.", len(filled))
        return filled

    def _release(self, config: HarnessConfig, parts: Path, job_ids: List[str]) -> str:
        """Fill the release job of the host.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            parts (Path): The folder of the pipeline template's parts.
            job_ids (List[str]): The ids of the jobs the release waits for, in order.

        Returns:
            str: The filled release job, empty when the host has no release part. With an artefact declared, it is the
            job with the artefacts' steps when the host has that part.
        """
        part = parts / self.RELEASE_PART
        if not part.is_file():
            self.logger.debug("The host has no release part.")
            return ""
        steps: List[CiStep] = []
        for pack in self.packs.packs(config):
            steps.extend(pack.ci_steps(config))
        tools = self._tools(steps)
        image, chosen = self._image(parts, tools)
        fallback = parts / self.IMAGE_FOLDER / self.RELEASE_IMAGE_PART
        if fallback.is_file():
            release = self._fill(fallback, {})
            if image.split(":")[0] != release.split(":")[0]:
                image = release
                chosen = None
        if fallback.is_file() and ("pnpm" in tools or "node" in tools):
            tools = {"node": tools.get("node", self.NODE_DEFAULT_VERSION), **tools}
        values = {
            "needs": json.dumps(job_ids),
            "image": self._quoted(image),
            "setups": "\n".join(self._setups(parts, tools, chosen, warn=False)),
            "notes-file": ReleaseDocuments.NOTES_FILE,
            "main-branch": config.git.main_branch,
            "development-branch": config.git.development_branch,
            "notes-dir": self.NOTES_FOLDER,
        }
        artefacts = ReleaseJobRender(self.packs)
        if artefacts.has_artefacts(config):
            job = artefacts.job(config, parts, values)
            if job:
                return job
        self.logger.debug("Filled the release job after %d jobs.", len(job_ids))
        return self._fill(part, values)

    def _rebase(self, config: HarnessConfig, parts: Path) -> str:
        """Fill the job of the host that rebases the open pull requests after a merge.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            parts (Path): The folder of the pipeline template's parts.

        Returns:
            str: The filled rebase job, empty when the key is off or the host has no rebase part.
        """
        if not config.git.rebase_after_merge:
            self.logger.debug("The rebase after a merge is off.")
            return ""
        part = parts / self.REBASE_PART
        if not part.is_file():
            self.logger.warning("The host has no %s part, so its pipeline holds no rebase job.", self.REBASE_PART)
            return ""
        values = {
            "development-branch": config.git.development_branch,
            "main-branch": config.git.main_branch,
        }
        self.logger.debug("Filled the rebase job.")
        return self._fill(part, values)

    ############################
    # Publicly Exposed Methods #
    ############################

    def paths(self, config: HarnessConfig) -> List[str]:
        """List the paths of the pipeline files.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            List[str]: The sorted paths, empty on a degradation or when no pack gives a CI step.
        """
        paths = sorted(file.path for file in self.render(config))
        self.logger.debug("Found %d pipeline paths.", len(paths))
        return paths

    def render(self, config: HarnessConfig) -> List[RawFile]:
        """Render the pipeline files, before any override.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            List[RawFile]: One per pipeline file in the adapter's order, its tool the Git host id. Empty on a
            degradation or when no pack gives a CI step.
        """
        rendered: List[RawFile] = []
        files, folder, host = self._files(config)
        for file in files:
            parts = (folder / file.template).parent
            jobs, checks = self._jobs(config, parts)
            if not jobs:
                self.logger.debug("No pack gives a CI step, so there is no pipeline.")
                return []
            jobs.extend(self._project_jobs(config, parts))
            release = self._release(config, parts, self._job_ids(jobs))
            jobs.extend(self._pull_jobs(config, parts, jobs, checks))
            rebase = self._rebase(config, parts)
            if rebase:
                jobs.append(rebase)
            values = {
                "main-branch": config.git.main_branch,
                "development-branch": config.git.development_branch,
                "jobs": "\n".join(jobs),
                "release": release,
            }
            text = self._fill(folder / file.template, values) + "\n"
            rendered.append(
                RawFile(
                    path=file.path,
                    text=TextFile().normalise(text),
                    tool=host,
                    template=file.template,
                    kind=file.kind,
                )
            )
            self.logger.debug("Rendered %s.", file.path)
        return rendered

    def rebase_lack(self, config: HarnessConfig) -> Optional[Degradation]:
        """Say what the host lacks to rebase the open pull requests after a merge (REQ-T03-06).

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            Optional[Degradation]: The lack, ``None`` when the key is off or the pipeline of the host holds the job.
        """
        if not config.git.rebase_after_merge:
            self.logger.debug("The rebase after a merge is off, so nothing is lacking.")
            return None
        files, folder, _ = self._files(config)
        if files and all(((folder / file.template).parent / self.REBASE_PART).is_file() for file in files):
            self.logger.debug("The pipeline of the host holds the rebase job.")
            return None
        name = self._host_name(config)
        self.logger.warning("The host %s cannot rebase the open pull requests after a merge.", name)
        return Degradation(
            operation=self.REBASE_OPERATION,
            reason=f"The Git host {name} cannot rebase the open pull requests after a merge.",
            instead=f"A person rebases the open pull requests onto {config.git.development_branch} after each merge.",
        )

    def shard_lacks(self, config: HarnessConfig) -> List[Degradation]:
        """Say which language packs cannot split their tests on the host (REQ-T03-10).

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            List[Degradation]: One per pack whose test step has no runner on the host, in pack order. Empty when the
            tests are not split or the host gives no pipeline.
        """
        shard = ShardJobRender()
        if not shard.enabled(config):
            self.logger.debug("The tests are not split, so nothing is lacking.")
            return []
        files, folder, _ = self._files(config)
        if not files:
            self.logger.debug("The host gives no pipeline, so nothing is lacking.")
            return []
        name = self._host_name(config)
        lacks: List[Degradation] = []
        for pack in self.packs.packs(config):
            steps = pack.ci_steps(config)
            if shard.test_step(steps) and any(
                shard.runner((folder / file.template).parent, steps) is None for file in files
            ):
                lacks.append(shard.lack(name, pack.describe().name))
        self.logger.debug("Found %d packs that cannot split their tests.", len(lacks))
        return lacks
