from typing import Any, Literal

from pydantic import BaseModel, Field


class PublicExample(BaseModel):
    nums: list[int]
    target: int
    expected: list[int]


class QuestionResponse(BaseModel):
    question_id: str
    title: str
    prompt: str
    function_signature: str
    constraints: list[str]
    examples: list[PublicExample]
    rubric: dict[str, int]


class SubmitRequest(BaseModel):
    user_id: str = Field(min_length=1)
    question_id: str
    code: str = Field(min_length=1)


class TestCaseResult(BaseModel):
    input: dict[str, Any]
    expected: list[int]
    actual: list[int] | str | None = None
    passed: bool


class MistakeHighlight(BaseModel):
    line: int = Field(ge=1)
    reason: str


class SubmitResponse(BaseModel):
    status: Literal["passed", "failed", "error"]
    score: int
    category: str
    message: str
    test_results: list[TestCaseResult]
    mistake_highlights: list[MistakeHighlight] = Field(default_factory=list)


class HintRequest(BaseModel):
    user_id: str = Field(min_length=1)
    question_id: str
    last_error_category: str | None = None


class HintResponse(BaseModel):
    level: int
    hint: str
    based_on_category: str


class RunRequest(BaseModel):
    question_id: str
    code: str = Field(min_length=1)
    nums: list[int]
    target: int


class RunResponse(BaseModel):
    status: Literal["ok", "error", "timeout"]
    message: str
    returned: list[int] | str | int | float | bool | None
    stdout: str
    error: str | None = None


class GenerateRequest(BaseModel):
    user_id: str = Field(min_length=1)
    week: int = Field(ge=1, le=16)
    attempted_quiz_topics: list[str] = Field(default_factory=list)


class GenerateResponse(BaseModel):
    source: Literal["hardcoded_mvp"]
    week: int
    selected_topics: list[str]
    question: QuestionResponse


class SyllabusTopic(BaseModel):
    week: int
    title: str
    topics: list[str]


class SyllabusResponse(BaseModel):
    course: str
    weeks: list[SyllabusTopic]


class SolutionRequest(BaseModel):
    question_id: str


class SolutionResponse(BaseModel):
    question_id: str
    title: str
    strategy_summary: str
    pseudocode: list[str]
    key_points: list[str]


# --- AI-generated assignment package schema (Gemini/FYP integration) ---


class AssignmentExample(BaseModel):
    input: dict[str, Any]
    output: Any
    explanation: str | None = None


class AssignmentInputSpec(BaseModel):
    nums: str = "list[int]"
    target: str = "int"


class AssignmentQuestion(BaseModel):
    question_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    prompt: str = Field(min_length=10)
    difficulty: Literal["easy", "medium", "hard"]
    week: int = Field(ge=1, le=16)
    topics: list[str] = Field(default_factory=list)
    function_signature: str = Field(min_length=1)
    input_spec: AssignmentInputSpec
    output_spec: str = Field(min_length=1)
    constraints: list[str] = Field(default_factory=list)
    examples: list[AssignmentExample] = Field(default_factory=list)


class AssignmentHint(BaseModel):
    level: int = Field(ge=1, le=3)
    text: str = Field(min_length=1)


class AssignmentSolutionExplainer(BaseModel):
    title: str = Field(min_length=1)
    strategy_summary: str = Field(min_length=1)
    pseudocode: list[str] = Field(default_factory=list)
    key_points: list[str] = Field(default_factory=list)


class AssignmentTestCase(BaseModel):
    input: dict[str, Any]
    expected: Any


class AssignmentEvaluation(BaseModel):
    pass_rule: str = Field(min_length=1)
    mistake_categories: list[str] = Field(default_factory=list)
    public_tests: list[AssignmentTestCase] = Field(default_factory=list)
    hidden_tests: list[AssignmentTestCase] = Field(default_factory=list)


class AssignmentPackage(BaseModel):
    assignment_id: str = Field(min_length=1)
    question: AssignmentQuestion
    hints: list[AssignmentHint] = Field(default_factory=list)
    solution_explainer: AssignmentSolutionExplainer
    evaluation: AssignmentEvaluation


class GenerateAssignmentAIRequest(BaseModel):
    user_id: str = Field(min_length=1)
    week: int = Field(ge=1, le=16)
    syllabus_context: str = Field(min_length=1)
    attempted_quiz_topics: list[str] = Field(default_factory=list)
    preferred_difficulty: Literal["easy", "medium", "hard"] = "easy"


class GenerateAssignmentAIResponse(BaseModel):
    source: Literal["gemini", "hardcoded_mvp", "manual"]
    package: AssignmentPackage
