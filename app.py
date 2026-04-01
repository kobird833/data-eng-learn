from flask import Flask
from config import Config
from models.database import db


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    with app.app_context():
        db.create_all()
        # Ensure a UserStats row exists
        from models.database import UserStats
        if not UserStats.query.first():
            db.session.add(UserStats())
            db.session.commit()

    from routes.dashboard import dashboard_bp
    from routes.modules import modules_bp
    from routes.lessons import lessons_bp
    from routes.projects import projects_bp
    from routes.quizzes import quizzes_bp
    from routes.api import api_bp

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(modules_bp)
    app.register_blueprint(lessons_bp)
    app.register_blueprint(projects_bp)
    app.register_blueprint(quizzes_bp)
    app.register_blueprint(api_bp)

    @app.context_processor
    def inject_sidebar():
        from models.database import Module, UserStats
        return {
            "sidebar_de_modules": Module.query.filter_by(module_type="de").order_by(Module.number).all(),
            "sidebar_ds_modules": Module.query.filter_by(module_type="ds").order_by(Module.number).all(),
            "sidebar_stats": UserStats.query.first(),
            "active_module": None,
            "active_module_type": None,
        }

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)
