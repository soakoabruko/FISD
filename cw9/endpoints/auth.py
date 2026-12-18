from functools import wraps
from secrets import compare_digest, token_urlsafe

from flask import (
    Blueprint, abort, flash, g, make_response, redirect, render_template,
    request, session, url_for,
)

from services.accounts import (
    AuthenticateUserService, GetUserService, RegisterUserService
)
from services.errors import ConflictError, ValidationError


auth = Blueprint("auth", __name__)


def get_user():
    if "current_user" not in g:
        user_id = session.get("user_id")
        g.current_user = None
        if user_id is not None:
            g.current_user = GetUserService(user_id).execute()
    return g.current_user


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if get_user() is None:
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapped


def csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = token_urlsafe(32)
    return session["csrf_token"]


def check_csrf():
    if request.method != "POST":
        return
    expected = session.get("csrf_token")
    supplied = request.headers.get("X-CSRF-Token") or request.form.get("csrf_token", "")
    if not expected or not compare_digest(expected.encode(), supplied.encode()):
        abort(400, description="Токен формы отсутствует или устарел. Обновите страницу.")


@auth.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")

    check_csrf()
    username = request.form.get("username", "")
    email = request.form.get("email", "")
    password = request.form.get("password", "")
    confirm_password = request.form.get("confirm_password", "")
    service = RegisterUserService(username, email, password, confirm_password)
    try:
        service.execute()
    except ValidationError as error:
        flash(str(error), "error")
        return render_template("register.html", username=username, email=email), 400
    except ConflictError as error:
        flash(str(error), "error")
        return render_template("register.html", username=username, email=email), 409

    flash("Регистрация завершена — теперь можно войти.", "success")
    return redirect(url_for("auth.login"))


@auth.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        response = make_response(render_template("login.html"))
        response.headers["X-CSRF-Token"] = csrf_token()
        response.headers["Cache-Control"] = "no-store"
        return response

    check_csrf()
    email = request.form.get("email", "")
    password = request.form.get("password", "")
    service = AuthenticateUserService(email, password)
    try:
        user_id = service.execute()
    except ValidationError as error:
        flash(str(error), "error")
        return render_template("login.html", email=email), 400

    session.clear()
    session["user_id"] = user_id
    return redirect(url_for("recipes.index"))


@auth.post("/logout")
@login_required
def logout():
    check_csrf()
    session.clear()
    flash("Выход выполнен.", "success")
    return redirect(url_for("recipes.index"))