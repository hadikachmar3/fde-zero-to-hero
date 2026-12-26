"""Ask the chatbot five fixed questions and check the answers. Run it after every prompt change.
Run from backend/:  python -m checks.check_chat"""

from uuid import uuid4

from app.chatbot import answer_chat
from app.services import investigate_order_line

# * Each check: the order line, the question, can the chatbot answer it, and a word the answer must contain.
CHECKS = [
    ("1058", 1, "How many units are short?", True, "5"),
    ("1058", 1, "Can I promise delivery tomorrow?", True, "warehouse"),
    ("1059", 1, "Is this line covered?", True, "covered"),
    ("1058", 1, "What is the monthly price of Northstar premium?", False, "don't know"),
    ("1058", 1, "What is AI?", False, "don't know"),
]

def main() -> None:
    passed = 0
    for order_id, line_no, question, can_answer, must_say in CHECKS:
        finding = investigate_order_line(order_id, line_no)
        # * Call the chatbot directly, with no history: nothing is saved in the database.
        answer = answer_chat(finding, question, [], uuid4()).answer

        ok = answer.can_answer == can_answer and must_say in answer.summary.lower()
        passed += ok
        print("OK  " if ok else "FAIL", question)
        print("     ", answer.summary)

    print(f"\n{passed} of {len(CHECKS)} passed")


if __name__ == "__main__":
    main()
