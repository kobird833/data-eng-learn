import json
from flask import Blueprint, request, jsonify, current_app
from models.database import db, Project, ProjectProgress, Quiz, QuizQuestion, QuizProgress, UserStats, Lesson, LessonProgress
from services.code_runner import run_sql, run_python
from services.quiz_grader import grade_answer
from services.progress_tracker import award_xp, update_streak
from routes.modules import get_next_item_url
from datetime import datetime, timezone

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.route("/run-code", methods=["POST"])
def run_code():
    data = request.get_json()
    code = data.get("code", "")
    language = data.get("language", "sql")
    project_id = data.get("project_id")
    dataset_file = data.get("dataset_file")

    if not code.strip():
        return '<div class="text-red-400 p-4">No code provided.</div>'

    # Save code progress
    if project_id:
        pp = ProjectProgress.query.filter_by(project_id=project_id).first()
        if not pp:
            pp = ProjectProgress(project_id=project_id, status="in_progress")
            db.session.add(pp)
        pp.saved_code = code
        pp.status = "in_progress" if pp.status == "not_started" else pp.status
        db.session.commit()

    timeout = current_app.config.get("CODE_TIMEOUT", 10)
    datasets_dir = current_app.config.get("DATASETS_DIR", "curriculum/datasets")

    if language == "sql":
        success, output = run_sql(code, datasets_dir, dataset_file, timeout)
    else:
        success, output = run_python(code, timeout)

    css = "text-green-300" if success else "text-red-400"
    return f'<div class="{css} p-4 whitespace-pre-wrap font-mono text-sm">{output}</div>'


@api_bp.route("/check-solution", methods=["POST"])
def check_solution():
    data = request.get_json()
    code = data.get("code", "")
    project_id = data.get("project_id")

    if not project_id:
        return '<div class="text-red-400 p-4">Missing project ID.</div>'

    project = Project.query.get_or_404(project_id)
    pp = ProjectProgress.query.filter_by(project_id=project_id).first()
    if not pp:
        pp = ProjectProgress(project_id=project_id, status="in_progress")
        db.session.add(pp)
    pp.saved_code = code
    pp.attempts = (pp.attempts or 0) + 1
    db.session.commit()

    timeout = current_app.config.get("CODE_TIMEOUT", 10)
    datasets_dir = current_app.config.get("DATASETS_DIR", "curriculum/datasets")

    # Run the student's code
    if project.language == "sql":
        success, output = run_sql(code, datasets_dir, project.dataset_file, timeout)
    else:
        success, output = run_python(code, timeout)

    if not success:
        # Unlock solution after 3 failed attempts
        if pp.attempts >= 3:
            pp.solution_unlocked = True
            db.session.commit()
        return f'''<div class="p-4">
            <div class="text-red-400 font-bold mb-2">&#10060; Error running code (Attempt {pp.attempts})</div>
            <div class="text-red-300 whitespace-pre-wrap font-mono text-sm">{output}</div>
            {"<div class='text-yellow-400 mt-2 text-sm'>Solution unlocked! Check the Solution tab.</div>" if pp.solution_unlocked else ""}
        </div>'''

    # Check against expected output
    passed = False
    if project.test_query:
        # Run test query and compare
        test_success, test_output = run_sql(
            project.test_query, datasets_dir, project.dataset_file, timeout,
            setup_code=code
        )
        if test_success and test_output.strip():
            passed = test_output.strip().lower() in ("true", "pass", "1", "ok")
    elif project.expected_output:
        expected = project.expected_output.strip()
        actual = output.strip()
        # Normalize whitespace for comparison
        expected_lines = [line.strip() for line in expected.splitlines() if line.strip()]
        actual_lines = [line.strip() for line in actual.splitlines() if line.strip()]
        passed = expected_lines == actual_lines
    else:
        # No test defined -- just check it ran
        passed = success

    if passed:
        if pp.status != "completed":
            pp.status = "completed"
            pp.completed_at = datetime.now(timezone.utc)
            award_xp(project.xp)
            update_streak()
        db.session.commit()
        next_url = get_next_item_url(project.module, "project", project.order)
        return f'''<div class="p-4">
            <div class="text-green-400 font-bold mb-2">&#10004; All tests passed! +{project.xp} XP</div>
            <div class="text-green-300 whitespace-pre-wrap font-mono text-sm">{output}</div>
            <a href="{next_url}" class="inline-block mt-3 bg-blue-600 hover:bg-blue-700 text-white px-5 py-2 rounded-lg text-sm transition-colors">Continue to Next &rarr;</a>
        </div>'''
    else:
        if pp.attempts >= 3:
            pp.solution_unlocked = True
        db.session.commit()
        return f'''<div class="p-4">
            <div class="text-yellow-400 font-bold mb-2">&#10060; Tests failed (Attempt {pp.attempts})</div>
            <div class="text-gray-300 whitespace-pre-wrap font-mono text-sm">Your output:\n{output}</div>
            <div class="text-gray-400 mt-2 text-sm">Check your query and try again.</div>
            {"<div class='text-yellow-400 mt-2 text-sm'>Solution unlocked! Check the Solution tab.</div>" if pp.solution_unlocked else ""}
        </div>'''


@api_bp.route("/reveal-hint", methods=["POST"])
def reveal_hint():
    data = request.get_json()
    project_id = data.get("project_id")
    project = Project.query.get_or_404(project_id)
    pp = ProjectProgress.query.filter_by(project_id=project_id).first()
    if not pp:
        pp = ProjectProgress(project_id=project_id, status="in_progress")
        db.session.add(pp)
    pp.hints_revealed = (pp.hints_revealed or 0) + 1
    db.session.commit()

    hints = json.loads(project.hints) if project.hints else []
    revealed = hints[:pp.hints_revealed]
    html = ""
    for i, hint in enumerate(revealed):
        html += f'<div class="bg-yellow-900/30 border border-yellow-700 rounded p-3 mb-2"><span class="text-yellow-400 font-bold">Hint {i+1}:</span> <span class="text-yellow-200">{hint}</span></div>'
    remaining = len(hints) - pp.hints_revealed
    if remaining > 0:
        html += f'''<button hx-post="/api/reveal-hint" hx-target="#hints-panel" hx-swap="innerHTML"
            hx-vals='{{"project_id": {project_id}}}'
            class="text-yellow-400 hover:text-yellow-300 text-sm mt-1 underline">
            Show next hint ({remaining} remaining)
        </button>'''
    return html


@api_bp.route("/quiz-answer", methods=["POST"])
def quiz_answer():
    data = request.get_json()
    quiz_id = data.get("quiz_id")
    question_id = data.get("question_id")
    answer = data.get("answer")

    question = QuizQuestion.query.get_or_404(question_id)
    is_correct, explanation = grade_answer(question, answer)

    # Save progress
    qp = QuizProgress.query.filter_by(quiz_id=quiz_id).first()
    if not qp:
        qp = QuizProgress(quiz_id=quiz_id, total=len(Quiz.query.get(quiz_id).questions))
        db.session.add(qp)
    answers = json.loads(qp.answers) if qp.answers else {}
    answers[str(question_id)] = answer
    qp.answers = json.dumps(answers)
    if is_correct:
        qp.score = (qp.score or 0) + 1
    db.session.commit()

    if is_correct:
        return f'''<div class="bg-green-900/40 border border-green-600 rounded-lg p-4 mt-3">
            <div class="text-green-400 font-bold">&#10004; Correct!</div>
            <div class="text-green-200 text-sm mt-1">{explanation}</div>
        </div>'''
    else:
        return f'''<div class="bg-red-900/40 border border-red-600 rounded-lg p-4 mt-3">
            <div class="text-red-400 font-bold">&#10060; Incorrect</div>
            <div class="text-red-200 text-sm mt-1">{explanation}</div>
        </div>'''


@api_bp.route("/quiz-complete", methods=["POST"])
def quiz_complete():
    data = request.get_json()
    quiz_id = data.get("quiz_id")
    quiz = Quiz.query.get_or_404(quiz_id)
    qp = QuizProgress.query.filter_by(quiz_id=quiz_id).first()
    if qp and not qp.completed:
        qp.completed = True
        qp.completed_at = datetime.now(timezone.utc)
        award_xp(quiz.xp)
        update_streak()
        db.session.commit()
    score = qp.score if qp else 0
    total = len(quiz.questions)
    pct = int(score / total * 100) if total else 0
    color = "green" if pct >= 70 else "yellow" if pct >= 50 else "red"
    next_url = get_next_item_url(quiz.module, "quiz", quiz.order)
    next_label = "Continue to Next &rarr;" if next_url != f"/module/{quiz.module.module_type}/{quiz.module.number}" else "Back to Module"
    return f'''<div class="text-center p-6">
        <div class="text-4xl mb-2">{"🎉" if pct >= 70 else "📝"}</div>
        <div class="text-2xl font-bold text-{color}-400">{score}/{total} ({pct}%)</div>
        <div class="text-gray-300 mt-2">+{quiz.xp} XP earned</div>
        <a href="{next_url}" class="inline-block mt-4 bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded-lg">{next_label}</a>
    </div>'''


@api_bp.route("/uncomplete", methods=["POST"])
def uncomplete():
    data = request.get_json()
    item_type = data.get("type")
    item_id = data.get("id")

    if item_type == "lesson":
        lp = LessonProgress.query.filter_by(lesson_id=item_id).first()
        if lp and lp.completed:
            lp.completed = False
            lp.completed_at = None
            lesson = Lesson.query.get(item_id)
            stats = UserStats.query.first()
            stats.total_xp = max((stats.total_xp or 0) - lesson.xp, 0)
            db.session.commit()
        return '<span class="text-gray-600 text-lg">&#9711;</span>'

    elif item_type == "project":
        pp = ProjectProgress.query.filter_by(project_id=item_id).first()
        if pp and pp.status == "completed":
            pp.status = "in_progress"
            pp.completed_at = None
            project = Project.query.get(item_id)
            stats = UserStats.query.first()
            stats.total_xp = max((stats.total_xp or 0) - project.xp, 0)
            db.session.commit()
        return '<span class="text-yellow-400 text-lg">&#9998;</span>'

    elif item_type == "quiz":
        qp = QuizProgress.query.filter_by(quiz_id=item_id).first()
        if qp and qp.completed:
            qp.completed = False
            qp.completed_at = None
            quiz = Quiz.query.get(item_id)
            stats = UserStats.query.first()
            stats.total_xp = max((stats.total_xp or 0) - quiz.xp, 0)
            db.session.commit()
        return '<span class="text-gray-600 text-lg">&#9711;</span>'

    return '<span class="text-gray-600 text-lg">&#9711;</span>'
