import json
from flask import Blueprint, render_template
from models.database import Module, LessonProgress, ProjectProgress, QuizProgress

modules_bp = Blueprint("modules", __name__)


def get_completion_counts(module):
    """Return (done, total) counts for a module."""
    total = len(module.lessons) + len(module.projects) + len(module.quizzes)
    done = 0
    for lesson in module.lessons:
        lp = LessonProgress.query.filter_by(lesson_id=lesson.id).first()
        if lp and lp.completed:
            done += 1
    for project in module.projects:
        pp = ProjectProgress.query.filter_by(project_id=project.id).first()
        if pp and pp.status == "completed":
            done += 1
    for quiz in module.quizzes:
        qp = QuizProgress.query.filter_by(quiz_id=quiz.id).first()
        if qp and qp.completed:
            done += 1
    return done, total


def is_module_complete(module):
    done, total = get_completion_counts(module)
    if total == 0:
        return False
    return done == total


def get_next_item_url(module, current_type, current_order):
    """Given the current item type and order, return URL of next item in sequence.

    Ordering: lessons (by order) -> projects (by order) -> quizzes (by order).
    Returns the module page URL if it's the last item.
    """
    module_url = f"/module/{module.module_type}/{module.number}"

    if current_type == "lesson":
        # Look for the next lesson
        for lesson in module.lessons:
            if lesson.order > current_order:
                return f"/lesson/{lesson.slug}"
        # No more lessons, move to first project
        if module.projects:
            return f"/project/{module.projects[0].slug}"
        # No projects, move to first quiz
        if module.quizzes:
            return f"/quiz/{module.quizzes[0].slug}"
        return module_url

    elif current_type == "project":
        # Look for the next project
        for project in module.projects:
            if project.order > current_order:
                return f"/project/{project.slug}"
        # No more projects, move to first quiz
        if module.quizzes:
            return f"/quiz/{module.quizzes[0].slug}"
        return module_url

    elif current_type == "quiz":
        # Look for the next quiz
        for quiz in module.quizzes:
            if quiz.order > current_order:
                return f"/quiz/{quiz.slug}"
        return module_url

    return module_url


@modules_bp.route("/module/<module_type>/<int:module_number>")
def module_detail(module_type, module_number):
    module = Module.query.filter_by(module_type=module_type, number=module_number).first_or_404()

    lesson_status = {}
    for lesson in module.lessons:
        lp = LessonProgress.query.filter_by(lesson_id=lesson.id).first()
        lesson_status[lesson.id] = lp.completed if lp else False

    project_status = {}
    for project in module.projects:
        pp = ProjectProgress.query.filter_by(project_id=project.id).first()
        project_status[project.id] = pp.status if pp else "not_started"

    quiz_status = {}
    for quiz in module.quizzes:
        qp = QuizProgress.query.filter_by(quiz_id=quiz.id).first()
        quiz_status[quiz.id] = {"completed": qp.completed, "score": qp.score, "total": qp.total} if qp else {"completed": False, "score": 0, "total": 0}

    completion_count, total_count = get_completion_counts(module)
    completed = total_count > 0 and completion_count == total_count
    skills = []
    if completed:
        for project in module.projects:
            project_skills = json.loads(project.skills_summary) if project.skills_summary else []
            if project_skills:
                skills.append({"project": project.title, "skills": project_skills})

    return render_template(
        "module_detail.html",
        module=module,
        lesson_status=lesson_status,
        project_status=project_status,
        quiz_status=quiz_status,
        module_completed=completed,
        module_skills=skills,
        completion_count=completion_count,
        total_count=total_count,
    )
