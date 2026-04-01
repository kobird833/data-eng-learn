import json
from flask import Blueprint, render_template
from models.database import Quiz, QuizQuestion, QuizProgress

quizzes_bp = Blueprint("quizzes", __name__)


@quizzes_bp.route("/quiz/<slug>")
def quiz_view(slug):
    quiz = Quiz.query.filter_by(slug=slug).first_or_404()
    qp = QuizProgress.query.filter_by(quiz_id=quiz.id).first()
    completed = qp.completed if qp else False
    score = qp.score if qp else 0
    total = qp.total if qp else len(quiz.questions)
    previous_answers = json.loads(qp.answers) if qp and qp.answers else {}
    questions_data = []
    for q in quiz.questions:
        questions_data.append({
            "id": q.id,
            "question_text": q.question_text,
            "question_type": q.question_type,
            "options": json.loads(q.options),
            "order": q.order,
        })
    return render_template(
        "quiz.html",
        quiz=quiz,
        questions=questions_data,
        completed=completed,
        score=score,
        total=total,
        previous_answers=previous_answers,
    )
