from flask import Flask, render_template
from flask_login import LoginManager, current_user
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv
import os

from extensions import db
from extensions import login_manager

load_dotenv()

def create_app():
    app = Flask(__name__)


    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///cs2analyst.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    login_manager.init_app(app)
    login_manager.login_view = "index"

    from models import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    from auth.routes import auth_bp
    app.register_blueprint(auth_bp)

    @app.route("/")
    def index():
        return render_template(
            "index.html",
            user=current_user if current_user.is_authenticated else None
        )

    @app.route("/dashboard")
    def dashboard():
        if not current_user.is_authenticated:
            return render_template("index.html")

        return render_template(
            "dashboard.html",
            user=current_user
        )

    with app.app_context():
        db.create_all()

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
