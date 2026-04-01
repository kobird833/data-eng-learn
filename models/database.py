from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone

db = SQLAlchemy()


class Module(db.Model):
    __tablename__ = "modules"
    id = db.Column(db.Integer, primary_key=True)
    number = db.Column(db.Integer, nullable=False)
    module_type = db.Column(db.String(10), nullable=False, default="de")  # de or ds
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    icon = db.Column(db.String(50), default="📦")
    lessons = db.relationship("Lesson", backref="module", order_by="Lesson.order")
    projects = db.relationship("Project", backref="module", order_by="Project.order")
    quizzes = db.relationship("Quiz", backref="module", order_by="Quiz.order")
    __table_args__ = (db.UniqueConstraint("module_type", "number"),)


class Lesson(db.Model):
    __tablename__ = "lessons"
    id = db.Column(db.Integer, primary_key=True)
    module_id = db.Column(db.Integer, db.ForeignKey("modules.id"), nullable=False)
    order = db.Column(db.Integer, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(200), unique=True, nullable=False)
    content_path = db.Column(db.String(500))
    content_markdown = db.Column(db.Text)
    xp = db.Column(db.Integer, default=10)


class Project(db.Model):
    __tablename__ = "projects"
    id = db.Column(db.Integer, primary_key=True)
    module_id = db.Column(db.Integer, db.ForeignKey("modules.id"), nullable=False)
    order = db.Column(db.Integer, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(200), unique=True, nullable=False)
    language = db.Column(db.String(20), default="sql")  # sql or python
    instructions = db.Column(db.Text, nullable=False)
    starter_code = db.Column(db.Text, default="")
    solution_code = db.Column(db.Text, default="")
    test_query = db.Column(db.Text)  # SQL to validate result
    test_code = db.Column(db.Text)  # Python test code
    expected_output = db.Column(db.Text)
    dataset_file = db.Column(db.String(200))
    hints = db.Column(db.Text, default="[]")  # JSON array of hint strings
    skills_summary = db.Column(db.Text, default="[]")  # JSON array of skill bullet points
    xp = db.Column(db.Integer, default=25)


class Quiz(db.Model):
    __tablename__ = "quizzes"
    id = db.Column(db.Integer, primary_key=True)
    module_id = db.Column(db.Integer, db.ForeignKey("modules.id"), nullable=False)
    order = db.Column(db.Integer, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(200), unique=True, nullable=False)
    xp = db.Column(db.Integer, default=15)
    questions = db.relationship("QuizQuestion", backref="quiz", order_by="QuizQuestion.order")


class QuizQuestion(db.Model):
    __tablename__ = "quiz_questions"
    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quizzes.id"), nullable=False)
    order = db.Column(db.Integer, nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    question_type = db.Column(db.String(20), default="multiple_choice")  # multiple_choice, true_false
    options = db.Column(db.Text, nullable=False)  # JSON array
    correct_answer = db.Column(db.String(500), nullable=False)
    explanation = db.Column(db.Text, default="")


class LessonProgress(db.Model):
    __tablename__ = "lesson_progress"
    id = db.Column(db.Integer, primary_key=True)
    lesson_id = db.Column(db.Integer, db.ForeignKey("lessons.id"), nullable=False)
    completed = db.Column(db.Boolean, default=False)
    completed_at = db.Column(db.DateTime)
    __table_args__ = (db.UniqueConstraint("lesson_id"),)


class ProjectProgress(db.Model):
    __tablename__ = "project_progress"
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey("projects.id"), nullable=False)
    status = db.Column(db.String(20), default="not_started")  # not_started, in_progress, completed
    saved_code = db.Column(db.Text, default="")
    attempts = db.Column(db.Integer, default=0)
    hints_revealed = db.Column(db.Integer, default=0)
    solution_unlocked = db.Column(db.Boolean, default=False)
    completed_at = db.Column(db.DateTime)
    __table_args__ = (db.UniqueConstraint("project_id"),)


class QuizProgress(db.Model):
    __tablename__ = "quiz_progress"
    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quizzes.id"), nullable=False)
    score = db.Column(db.Integer, default=0)
    total = db.Column(db.Integer, default=0)
    completed = db.Column(db.Boolean, default=False)
    completed_at = db.Column(db.DateTime)
    answers = db.Column(db.Text, default="{}")  # JSON: {question_id: chosen_answer}
    __table_args__ = (db.UniqueConstraint("quiz_id"),)


class UserStats(db.Model):
    __tablename__ = "user_stats"
    id = db.Column(db.Integer, primary_key=True)
    total_xp = db.Column(db.Integer, default=0)
    current_streak = db.Column(db.Integer, default=0)
    longest_streak = db.Column(db.Integer, default=0)
    last_activity_date = db.Column(db.Date)
