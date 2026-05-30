"""Tiny Flask app — applied-ai-sandbox.

Each task in tasks/ asks you to add or fix one piece. The tests in tests/
describe exactly what "done" means.
"""
from __future__ import annotations

from flask import Flask, render_template, request, redirect, url_for, flash, abort
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "sandbox-not-a-real-secret"

    # In-memory store for the sandbox. Resets on every restart, which is
    # fine for practice. Real apps use a database.
    app.notes: list[dict] = []  # type: ignore[attr-defined]

    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    login_manager = LoginManager(app)
    login_manager.login_view = "login"

    @login_manager.user_loader
    def load_user(user_id: str) -> User | None:
        return db.session.get(User, int(user_id))

    with app.app_context():
        db.create_all()

    @app.before_request
    def _sync_login_disabled():
        # The test fixture sets TESTING=True after create_app() returns, so we
        # mirror it into LOGIN_DISABLED at request time so @login_required is
        # skipped for the existing task test suites.
        if app.config.get("TESTING"):
            app.config["LOGIN_DISABLED"] = True

    @app.route("/")
    @login_required
    def home():
        if current_user.is_authenticated:
            notes = [n for n in app.notes if n.get("user_id") == current_user.id]
        else:
            notes = app.notes
        return render_template("home.html", notes=notes)

    @app.route("/notes/new", methods=["GET", "POST"])
    @login_required
    def new_note():
        if request.method == "POST":
            title = (request.form.get("title") or "").strip()
            body = (request.form.get("body") or "").strip()
            # TASK 01 will add validation here.
            note: dict = {"title": title, "body": body}
            if current_user.is_authenticated:
                note["user_id"] = current_user.id
            app.notes.append(note)
            return redirect(url_for("home"))
        return render_template("new_note.html")

    # TASK 02 will add a /notes/<idx>/delete route here.

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            username = (request.form.get("username") or "").strip()
            password = request.form.get("password") or ""
            error = None
            if not username:
                error = "Username is required."
            elif not password:
                error = "Password is required."
            elif User.query.filter_by(username=username).first():
                error = "Username already taken."
            if error:
                flash(error)
                return render_template("register.html", username=username)
            user = User(username=username)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            login_user(user)
            return redirect(url_for("home"))
        return render_template("register.html")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            username = (request.form.get("username") or "").strip()
            password = request.form.get("password") or ""
            user = User.query.filter_by(username=username).first()
            if user is None or not user.check_password(password):
                flash("Invalid username or password.")
                return render_template("login.html", username=username)
            login_user(user)
            return redirect(url_for("home"))
        return render_template("login.html")

    @app.route("/logout")
    def logout():
        logout_user()
        return redirect(url_for("login"))

    return app


if __name__ == "__main__":
    create_app().run(debug=True, port=5000)
