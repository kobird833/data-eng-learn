from flask import Blueprint, render_template, make_response
from models.database import db, Lesson, LessonProgress, UserStats
from routes.modules import get_next_item_url
from datetime import datetime, timezone, date
import markdown

lessons_bp = Blueprint("lessons", __name__)


@lessons_bp.route("/lesson/<slug>")
def lesson_view(slug):
    lesson = Lesson.query.filter_by(slug=slug).first_or_404()
    content_html = ""
    if lesson.content_markdown:
        content_html = markdown.markdown(
            lesson.content_markdown,
            extensions=["fenced_code", "tables", "codehilite"],
            extension_configs={"codehilite": {"css_class": "highlight", "guess_lang": False}},
        )
    lp = LessonProgress.query.filter_by(lesson_id=lesson.id).first()
    completed = lp.completed if lp else False
    return render_template("lesson.html", lesson=lesson, content_html=content_html, completed=completed)


@lessons_bp.route("/lesson/<slug>/complete", methods=["POST"])
def lesson_complete(slug):
    lesson = Lesson.query.filter_by(slug=slug).first_or_404()
    lp = LessonProgress.query.filter_by(lesson_id=lesson.id).first()
    if not lp:
        lp = LessonProgress(lesson_id=lesson.id)
        db.session.add(lp)
    if not lp.completed:
        lp.completed = True
        lp.completed_at = datetime.now(timezone.utc)
        stats = UserStats.query.first()
        stats.total_xp = (stats.total_xp or 0) + lesson.xp
        today = date.today()
        if stats.last_activity_date != today:
            if stats.last_activity_date and (today - stats.last_activity_date).days == 1:
                stats.current_streak = (stats.current_streak or 0) + 1
            elif stats.last_activity_date and (today - stats.last_activity_date).days > 1:
                stats.current_streak = 1
            else:
                stats.current_streak = max(stats.current_streak or 0, 1)
            stats.last_activity_date = today
        stats.longest_streak = max(stats.longest_streak or 0, stats.current_streak or 0)
        db.session.commit()
    next_url = get_next_item_url(lesson.module, "lesson", lesson.order)
    response = make_response(
        '<button class="bg-green-600 text-white px-6 py-2 rounded-lg cursor-default" disabled>Completed &#10003;</button>'
    )
    response.headers["HX-Redirect"] = next_url
    return response
