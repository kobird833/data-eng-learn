from datetime import date
from models.database import db, UserStats


def award_xp(amount):
    stats = UserStats.query.first()
    stats.total_xp = (stats.total_xp or 0) + amount
    db.session.commit()


def update_streak():
    stats = UserStats.query.first()
    today = date.today()
    if stats.last_activity_date != today:
        if stats.last_activity_date and (today - stats.last_activity_date).days == 1:
            stats.current_streak = (stats.current_streak or 0) + 1
        elif not stats.last_activity_date or (today - stats.last_activity_date).days > 1:
            stats.current_streak = 1
        stats.last_activity_date = today
    stats.longest_streak = max(stats.longest_streak or 0, stats.current_streak or 0)
    db.session.commit()
