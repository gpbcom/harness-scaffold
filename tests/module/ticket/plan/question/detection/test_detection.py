from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.module.ticket.plan.catalog.catalog import PlanQuestionCatalog
from hscaffold.model.module.ticket.plan.question.enums import PlanQuestionAnswer, PlanQuestionKind
from hscaffold.model.module.ticket.plan.question.question import PlanQuestion
from hscaffold.module.ticket.plan.question.detection.detection import PlanQuestionDetection
from tests.module.ticket.plan.helpers import a_task

REQUIREMENT_OPTIONS = [
    PlanQuestionAnswer.ADD_TASK,
    PlanQuestionAnswer.ADD_COVERS,
    PlanQuestionAnswer.KEEP,
    PlanQuestionAnswer.OTHER,
]
FILE_OPTIONS = [PlanQuestionAnswer.CHANGE_FILE, PlanQuestionAnswer.KEEP, PlanQuestionAnswer.OTHER]
DATA_PAGE = "docs/technical/data/data-model.md"


def a_catalog() -> PlanQuestionCatalog:
    return PlanQuestionCatalog(
        compose=["/compose.yaml", "/docker-compose.yml"],
        data_model=["*/data-model.md", "*/data/e-*.md"],
        image=["*/dockerfile", "*/chart.yaml"],
        requirements=["BR", "NFR", "REQ", "UC"],
        storage=["*/migrations/*", "*/models/*.py"],
    )


def a_ticket(extra: str = "") -> str:
    return "# T1.01 Shop\n\n## Specifications\n\n- BR-F1-01 and UC-F1-01\n\n" + extra


def a_detection(root: Path) -> PlanQuestionDetection:
    return PlanQuestionDetection(root, catalog=a_catalog())


def a_data_page(root: Path) -> None:
    page = root / DATA_PAGE
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text("# Data model\n", encoding="utf-8")


def covering(task: PlanTask, items: List[str]) -> PlanTask:
    return task.model_copy(update={"covers": items})


class TestPlanQuestionDetection:
    def test_a_plan_missing_three_things_gives_three_questions_in_order(self, tmp_path: Path) -> None:
        a_data_page(tmp_path)
        tasks = [
            covering(a_task("K01", agent="implementer", files=["migrations/0001.sql", "Dockerfile"]), ["BR-F1-01"]),
        ]
        questions = a_detection(tmp_path).questions(a_ticket(), tasks)
        assert [question.kind for question in questions] == [
            PlanQuestionKind.REQUIREMENT,
            PlanQuestionKind.DATA_MODEL,
            PlanQuestionKind.COMPOSE_FILE,
        ]
        requirement, data_model, compose = questions
        assert requirement.subject == "UC-F1-01"
        assert requirement.finding == "No task covers UC-F1-01."
        assert requirement.options == REQUIREMENT_OPTIONS
        assert requirement.recommended == PlanQuestionAnswer.ADD_TASK
        assert requirement.task_ids == []
        assert requirement.target is None
        assert data_model.subject == "migrations/0001.sql"
        assert (
            data_model.finding == "K01 changes storage (migrations/0001.sql) and no task changes the data model page."
        )
        assert data_model.options == FILE_OPTIONS
        assert data_model.recommended == PlanQuestionAnswer.CHANGE_FILE
        assert data_model.task_ids == ["K01"]
        assert data_model.target == DATA_PAGE
        assert compose.subject == "Dockerfile"
        assert compose.finding == "K01 changes an image or a chart (Dockerfile) and no task changes the Compose file."
        assert compose.options == FILE_OPTIONS
        assert compose.task_ids == ["K01"]
        assert compose.target is None

    def test_a_covered_plan_with_neither_change_gives_no_question(self, tmp_path: Path) -> None:
        tasks = [covering(a_task("K01", agent="implementer"), ["BR-F1-01", "UC-F1-01"])]
        assert a_detection(tmp_path).questions(a_ticket(), tasks) == []

    def test_each_uncovered_requirement_gets_its_own_question(self, tmp_path: Path) -> None:
        questions = a_detection(tmp_path).questions(a_ticket(), [a_task("K01", agent="implementer")])
        assert [question.subject for question in questions] == ["BR-F1-01", "UC-F1-01"]
        assert all(question.kind == PlanQuestionKind.REQUIREMENT for question in questions)

    @pytest.mark.parametrize("section", ["## Out of scope", "## Assumptions"])
    def test_an_id_cited_only_in_a_left_out_section_is_no_requirement(self, tmp_path: Path, section: str) -> None:
        text = a_ticket(f"{section}\n\n- BR-F9-09 is not built.\n\n## Acceptance\n\n- NFR-PERF-1 holds.\n")
        assert a_detection(tmp_path).requirements(text) == ["BR-F1-01", "UC-F1-01", "NFR-PERF-1"]

    def test_an_id_whose_prefix_is_not_in_the_catalogue_is_no_requirement(self, tmp_path: Path) -> None:
        text = a_ticket("Entity E-F1-01, decision D47 and flow FL-F1-01.\n")
        assert a_detection(tmp_path).requirements(text) == ["BR-F1-01", "UC-F1-01"]

    def test_requirements_come_in_order_of_first_citation_once_each(self, tmp_path: Path) -> None:
        text = "UC-F1-02 then BR-F1-01 then UC-F1-02 again.\n"
        assert a_detection(tmp_path).requirements(text) == ["UC-F1-02", "BR-F1-01"]

    def test_the_data_model_page_in_another_task_ends_its_question(self, tmp_path: Path) -> None:
        a_data_page(tmp_path)
        tasks = [
            covering(a_task("K01", agent="implementer", files=["migrations/0001.sql"]), ["BR-F1-01", "UC-F1-01"]),
            a_task("K02", agent="doc-writer", files=[DATA_PAGE]),
        ]
        assert a_detection(tmp_path).questions(a_ticket(), tasks) == []

    def test_the_compose_file_in_another_task_ends_its_question(self, tmp_path: Path) -> None:
        tasks = [
            covering(a_task("K01", agent="implementer", files=["Dockerfile"]), ["BR-F1-01", "UC-F1-01"]),
            a_task("K02", agent="implementer", files=["compose.yaml"]),
        ]
        assert a_detection(tmp_path).questions(a_ticket(), tasks) == []

    def test_a_project_with_no_data_model_page_is_not_asked_about_storage(self, tmp_path: Path) -> None:
        tasks = [covering(a_task("K01", agent="implementer", files=["migrations/0001.sql"]), ["BR-F1-01", "UC-F1-01"])]
        assert a_detection(tmp_path).questions(a_ticket(), tasks) == []

    @pytest.mark.parametrize("agent", ["test-writer", "doc-writer"])
    def test_a_storage_path_owned_by_a_non_code_task_raises_nothing(self, tmp_path: Path, agent: str) -> None:
        a_data_page(tmp_path)
        tasks = [
            covering(a_task("K01", agent=agent, files=["migrations/0001.sql", "Dockerfile"]), ["BR-F1-01", "UC-F1-01"])
        ]
        assert a_detection(tmp_path).questions(a_ticket(), tasks) == []

    def test_the_tasks_and_paths_of_a_question_are_in_plan_order_and_sorted(self, tmp_path: Path) -> None:
        a_data_page(tmp_path)
        tasks = [
            covering(a_task("K01", agent="implementer", files=["src/shop/models/b.py"]), ["BR-F1-01", "UC-F1-01"]),
            a_task("K02", agent="implementer", files=["migrations/0002.sql", "src/shop/models/a.py"]),
        ]
        question = a_detection(tmp_path).questions(a_ticket(), tasks)[0]
        assert question.task_ids == ["K01", "K02"]
        assert question.subject == "migrations/0002.sql, src/shop/models/a.py, src/shop/models/b.py"

    @pytest.mark.parametrize(
        "path",
        ["Dockerfile", "dockerfile", "src\\shop\\Dockerfile", "charts/shop/Chart.yaml", "CHARTS\\Shop\\chart.yaml"],
    )
    def test_an_image_or_a_chart_path_raises_the_compose_question(self, tmp_path: Path, path: str) -> None:
        tasks = [covering(a_task("K01", agent="implementer", files=[path]), ["BR-F1-01", "UC-F1-01"])]
        questions = a_detection(tmp_path).questions(a_ticket(), tasks)
        assert [question.kind for question in questions] == [PlanQuestionKind.COMPOSE_FILE]

    @pytest.mark.parametrize(
        ("path", "patterns", "expected"),
        [
            ("Dockerfile", ["*/dockerfile"], True),
            ("src\\Shop\\Dockerfile", ["*/dockerfile"], True),
            ("a/b/c.sql", ["*/migrations/*"], False),
            ("db/migrations/sub/0001.sql", ["*/migrations/*"], True),
            ("compose.yaml", ["/compose.yaml"], True),
            ("sub/compose.yaml", ["/compose.yaml"], False),
            ("compose.yaml", [], False),
        ],
    )
    def test_matches_ignores_case_and_backslashes_and_lets_a_star_cross_folders(
        self, tmp_path: Path, path: str, patterns: List[str], expected: bool
    ) -> None:
        assert a_detection(tmp_path).matches(path, patterns) is expected

    def test_the_target_of_a_data_model_question_is_the_only_existing_page(self, tmp_path: Path) -> None:
        a_data_page(tmp_path)
        tasks = [covering(a_task("K01", agent="implementer", files=["migrations/0001.sql"]), ["BR-F1-01", "UC-F1-01"])]
        assert a_detection(tmp_path).questions(a_ticket(), tasks)[0].target == DATA_PAGE

    def test_the_target_is_none_when_several_data_model_pages_exist(self, tmp_path: Path) -> None:
        a_data_page(tmp_path)
        other = tmp_path / "docs/specs/f01/data/e-f1-01-order.md"
        other.parent.mkdir(parents=True)
        other.write_text("# Order\n", encoding="utf-8")
        tasks = [covering(a_task("K01", agent="implementer", files=["migrations/0001.sql"]), ["BR-F1-01", "UC-F1-01"])]
        question = a_detection(tmp_path).questions(a_ticket(), tasks)[0]
        assert question.kind == PlanQuestionKind.DATA_MODEL
        assert question.target is None

    @pytest.mark.parametrize(
        ("names", "target"),
        [([], None), (["compose.yaml"], "compose.yaml"), (["compose.yaml", "docker-compose.yml"], None)],
    )
    def test_the_target_of_a_compose_question_is_the_only_file_in_the_root(
        self, tmp_path: Path, names: List[str], target: Optional[str]
    ) -> None:
        for name in names:
            (tmp_path / name).write_text("services: {}\n", encoding="utf-8")
        (tmp_path / "sub").mkdir()
        (tmp_path / "sub" / "compose.yaml").write_text("services: {}\n", encoding="utf-8")
        tasks = [covering(a_task("K01", agent="implementer", files=["Dockerfile"]), ["BR-F1-01", "UC-F1-01"])]
        question = a_detection(tmp_path).questions(a_ticket(), tasks)[0]
        assert isinstance(question, PlanQuestion)
        assert question.kind == PlanQuestionKind.COMPOSE_FILE
        assert question.target == target

    def test_the_pinned_constants_are_the_ones_of_the_specification(self) -> None:
        assert PlanQuestionDetection.SECTION == "plan-questions"
        assert PlanQuestionDetection.DOCS_FOLDER == "docs"
        assert PlanQuestionDetection.LEFT_OUT == ("## Out of scope", "## Assumptions")
        assert PlanQuestionDetection.OPTIONS[PlanQuestionKind.REQUIREMENT] == REQUIREMENT_OPTIONS
        assert PlanQuestionDetection.OPTIONS[PlanQuestionKind.DATA_MODEL] == FILE_OPTIONS
        assert PlanQuestionDetection.OPTIONS[PlanQuestionKind.COMPOSE_FILE] == FILE_OPTIONS
