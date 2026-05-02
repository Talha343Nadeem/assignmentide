from fastapi import APIRouter, HTTPException, Query

from app.content.hardcoded_question import QUESTION
from app.models.schemas import (
    GenerateRequest,
    GenerateResponse,
    HintRequest,
    HintResponse,
    QuestionResponse,
    RunRequest,
    RunResponse,
    SolutionRequest,
    SolutionResponse,
    SyllabusResponse,
    SyllabusTopic,
    SubmitRequest,
    SubmitResponse,
)
from app.services.code_runner import CodeRunner
from app.services.evaluator import Evaluator
from app.services.hint_service import HintService
from app.services.mistake_tracker import MistakeTracker
from app.services.question_provider import QuestionProvider
from app.services.solution_service import SolutionService

router = APIRouter()
question_provider = QuestionProvider()
evaluator = Evaluator()
runner = CodeRunner()
tracker = MistakeTracker()
hint_service = HintService()
solution_service = SolutionService()

MVP_SYLLABUS = [
    SyllabusTopic(week=1, title="Python Basics", topics=["variables", "types", "operators"]),
    SyllabusTopic(
        week=2, title="Control Flow", topics=["if_else", "loops", "boolean_logic"]
    ),
    SyllabusTopic(week=3, title="Functions", topics=["def", "parameters", "return_values"]),
    SyllabusTopic(
        week=4, title="Data Structures", topics=["lists", "dictionaries", "sets", "tuples"]
    ),
    SyllabusTopic(
        week=5, title="Problem Solving", topics=["searching", "indexing", "two_sum_pattern"]
    ),
]


@router.get("/question", response_model=QuestionResponse)
def get_question() -> QuestionResponse:
    return question_provider.get_question()


@router.post("/generate", response_model=GenerateResponse)
def generate_assignment(payload: GenerateRequest) -> GenerateResponse:
    selected_topics = payload.attempted_quiz_topics[:3]
    if not selected_topics:
        week_topics = next((w.topics for w in MVP_SYLLABUS if w.week == payload.week), [])
        selected_topics = week_topics[:3] if week_topics else ["two_sum_pattern"]

    return GenerateResponse(
        source="hardcoded_mvp",
        week=payload.week,
        selected_topics=selected_topics,
        question=question_provider.get_question(),
    )


@router.get("/syllabus", response_model=SyllabusResponse)
def get_syllabus() -> SyllabusResponse:
    return SyllabusResponse(course="Intro to Python Programming", weeks=MVP_SYLLABUS)


@router.post("/submit", response_model=SubmitResponse)
def submit_code(payload: SubmitRequest) -> SubmitResponse:
    if payload.question_id != QUESTION["question_id"]:
        raise HTTPException(status_code=404, detail="Unknown question_id")

    result = evaluator.evaluate(payload.code)
    tracker.record(payload.user_id, payload.question_id, result.category)
    return result


@router.post("/run", response_model=RunResponse)
def run_code(payload: RunRequest) -> RunResponse:
    if payload.question_id != QUESTION["question_id"]:
        raise HTTPException(status_code=404, detail="Unknown question_id")
    return runner.run(payload.code, payload.nums, payload.target)


@router.post("/hint", response_model=HintResponse)
def get_hint(payload: HintRequest, level: int = Query(default=1, ge=1, le=3)) -> HintResponse:
    if payload.question_id != QUESTION["question_id"]:
        raise HTTPException(status_code=404, detail="Unknown question_id")

    category = payload.last_error_category or tracker.dominant_category(
        payload.user_id, payload.question_id
    )
    return HintResponse(
        level=level,
        hint=hint_service.get_hint(category, level),
        based_on_category=category or "default",
    )


@router.post("/solution", response_model=SolutionResponse)
def get_solution(payload: SolutionRequest) -> SolutionResponse:
    if payload.question_id != QUESTION["question_id"]:
        raise HTTPException(status_code=404, detail="Unknown question_id")
    return solution_service.get_solution()
