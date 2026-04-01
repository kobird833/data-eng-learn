import json
from flask import Blueprint, render_template
from models.database import Project, ProjectProgress

projects_bp = Blueprint("projects", __name__)


@projects_bp.route("/project/<slug>")
def project_view(slug):
    project = Project.query.filter_by(slug=slug).first_or_404()
    pp = ProjectProgress.query.filter_by(project_id=project.id).first()
    saved_code = pp.saved_code if pp and pp.saved_code else project.starter_code
    attempts = pp.attempts if pp else 0
    hints_revealed = pp.hints_revealed if pp else 0
    solution_unlocked = pp.solution_unlocked if pp else False
    status = pp.status if pp else "not_started"
    hints = json.loads(project.hints) if project.hints else []
    return render_template(
        "project.html",
        project=project,
        saved_code=saved_code,
        attempts=attempts,
        hints_revealed=hints_revealed,
        solution_unlocked=solution_unlocked,
        status=status,
        hints=hints,
    )
