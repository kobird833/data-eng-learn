import json
from flask import Blueprint, render_template
from models.database import db, Module, UserStats, LessonProgress, ProjectProgress, QuizProgress

dashboard_bp = Blueprint("dashboard", __name__)


def get_module_progress(module):
    total = len(module.lessons) + len(module.projects) + len(module.quizzes)
    if total == 0:
        return 0, False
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
    pct = int(done / total * 100)
    return pct, done == total


def get_completion_skills(module):
    """Get skills summary for a completed module."""
    skills = []
    for project in module.projects:
        project_skills = json.loads(project.skills_summary) if project.skills_summary else []
        if project_skills:
            skills.append({"project": project.title, "skills": project_skills})
    return skills


@dashboard_bp.route("/")
def index():
    de_modules = Module.query.filter_by(module_type="de").order_by(Module.number).all()
    ds_modules = Module.query.filter_by(module_type="ds").order_by(Module.number).all()
    stats = UserStats.query.first()
    module_progress = {}
    module_completed = {}
    module_skills = {}
    for m in de_modules + ds_modules:
        pct, completed = get_module_progress(m)
        module_progress[m.id] = pct
        module_completed[m.id] = completed
        if completed:
            module_skills[m.id] = get_completion_skills(m)
    return render_template(
        "dashboard.html",
        de_modules=de_modules,
        ds_modules=ds_modules,
        stats=stats,
        module_progress=module_progress,
        module_completed=module_completed,
        module_skills=module_skills,
    )
