from app.content.hardcoded_question import QUESTION
from app.models.schemas import QuestionResponse


class QuestionProvider:
    def get_question(self) -> QuestionResponse:
        return QuestionResponse(
            question_id=QUESTION["question_id"],
            title=QUESTION["title"],
            prompt=QUESTION["prompt"],
            function_signature=QUESTION["function_signature"],
            constraints=QUESTION["constraints"],
            examples=QUESTION["examples"],
            rubric=QUESTION["rubric"],
        )
