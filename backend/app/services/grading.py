"""Calcul de note : fonctions pures, testables sans base de données."""


def compute_grade(
    questions: list[dict],
    answers_by_question: dict[str, str],
    passing_score: float,
) -> dict:
    """
    questions : documents avec _id (ou id), correct_answer et points.
    answers_by_question : id de question -> texte de l'option choisie.
    Une question sans réponse compte comme fausse.
    """
    score = 0.0
    max_score = 0.0
    graded: list[dict] = []

    for question in questions:
        question_id = str(question.get("_id", question.get("id")))
        points = float(question.get("points", 1))
        selected = answers_by_question.get(question_id)
        correct = selected is not None and selected == question["correct_answer"]

        max_score += points
        if correct:
            score += points
        graded.append(
            {"question_id": question_id, "selected_answer": selected, "is_correct": correct}
        )

    percentage = round(100 * score / max_score, 2) if max_score else 0.0
    return {
        "score": score,
        "max_score": max_score,
        "percentage": percentage,
        "passed": max_score > 0 and percentage >= passing_score,
        "answers": graded,
    }


def course_is_complete(progress: int, quiz_passed: list[bool]) -> bool:
    """Un cours est terminé quand toutes les leçons le sont ET tous les quiz sont réussis."""
    return progress >= 100 and all(quiz_passed)
