from app.content.hardcoded_question import QUESTION
from app.models.schemas import SolutionResponse


class SolutionService:
    def get_solution(self) -> SolutionResponse:
        return SolutionResponse(
            question_id=QUESTION["question_id"],
            title=f'{QUESTION["title"]} - Pseudocode Guide',
            strategy_summary=(
                "Use a hashmap to remember seen values and their indices while scanning once."
            ),
            pseudocode=[
                "Create empty map seen_value_to_index",
                "For each index i and value x in nums:",
                "  needed = target - x",
                "  If needed exists in seen_value_to_index:",
                "    Return [seen_value_to_index[needed], i]",
                "  Store seen_value_to_index[x] = i",
                "Return [-1, -1] if no pair is found",
            ],
            key_points=[
                "This runs in O(n) time because each element is processed once.",
                "Map lookups are O(1) average-case.",
                "Store current value only after checking its complement.",
            ],
        )
