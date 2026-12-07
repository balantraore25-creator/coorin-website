from app.services.grading import compute_grade, course_is_complete

QUESTIONS = [
    {"_id": "q1", "correct_answer": "4", "points": 1},
    {"_id": "q2", "correct_answer": "Paris", "points": 3},
]


def test_all_correct():
    grade = compute_grade(QUESTIONS, {"q1": "4", "q2": "Paris"}, passing_score=70)
    assert grade["score"] == 4
    assert grade["max_score"] == 4
    assert grade["percentage"] == 100.0
    assert grade["passed"] is True


def test_points_are_weighted():
    grade = compute_grade(QUESTIONS, {"q1": "4", "q2": "Lyon"}, passing_score=70)
    assert grade["percentage"] == 25.0
    assert grade["passed"] is False


def test_missing_answer_counts_as_wrong():
    grade = compute_grade(QUESTIONS, {"q1": "4"}, passing_score=20)
    assert grade["percentage"] == 25.0
    assert grade["passed"] is True
    assert grade["answers"][1]["selected_answer"] is None


def test_unknown_question_ids_are_ignored():
    grade = compute_grade(QUESTIONS, {"q1": "4", "zzz": "4"}, passing_score=0)
    assert grade["score"] == 1


def test_passing_threshold_is_inclusive():
    grade = compute_grade(QUESTIONS, {"q1": "4", "q2": "Paris"}, passing_score=100)
    assert grade["passed"] is True


def test_no_questions_never_passes():
    assert compute_grade([], {}, passing_score=0)["passed"] is False


def test_course_completion_needs_lessons_and_quizzes():
    assert course_is_complete(100, [True, True]) is True
    assert course_is_complete(100, []) is True  # cours sans quiz
    assert course_is_complete(100, [True, False]) is False
    assert course_is_complete(80, [True]) is False
