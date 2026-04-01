def grade_answer(question, answer):
    """Grade a quiz answer. Returns (is_correct, explanation)."""
    correct = question.correct_answer.strip()
    given = (answer or "").strip()
    is_correct = given == correct
    explanation = question.explanation or ("That's right!" if is_correct else f"The correct answer is: {correct}")
    return is_correct, explanation
