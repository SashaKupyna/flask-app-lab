import sqlalchemy as sa
from flask import (
    flash,
    make_response,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from flask_login import current_user, login_required, login_user, logout_user
from app import db
from app.models import User
from . import user_bp
from .forms import LoginForm, RegistrationForm


@user_bp.route("/hi/<string:name>")
def greetings(name):
    name_formatted = name.upper()
    age = request.args.get("age", None, type=int)
    return render_template("hi.html", name=name_formatted, age=age)


@user_bp.route("/admin")
def admin():
    to_url = url_for(".greetings", name="administrator", age=45, _external=True)
    return redirect(to_url)


@user_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for(".account"))

    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data,
        )
        user.hash_password(form.password.data)
        db.session.add(user)
        db.session.commit()

        flash(f"Account created for {form.username.data}!", "success")
        return redirect(url_for(".login"))

    return render_template("register.html", form=form, title="Register")


@user_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for(".account"))

    form = LoginForm()
    if form.validate_on_submit():
        identifier = form.email.data or form.username.data
        user = db.session.scalar(
            sa.select(User).where(
                (User.email == identifier) | (User.username == identifier)
            )
        )
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            session["user"] = user.username
            flash(f"Вітаємо, {user.username}! Вхід успішний.", "success")
            next_page = request.args.get("next")
            return redirect(next_page) if next_page else redirect(url_for(".account"))

        flash("Неправильний логін/email або пароль!", "danger")

    return render_template("login.html", form=form, title="Login")


@user_bp.route("/logout")
def logout():
    logout_user()
    session.pop("user", None)
    flash("Ви успішно вийшли з системи.", "info")
    return redirect(url_for(".login"))


@user_bp.route("/account")
@login_required
def account():
    return render_template("account.html", user=current_user, title="Account")


@user_bp.route("/users")
@user_bp.route("/list")
@login_required
def users_list():
    users = db.session.scalars(sa.select(User).order_by(User.id)).all()
    return render_template(
        "users_list.html", users=users, count=len(users), title="Users List"
    )


# -------------------------------------------------------------------------
# Збереження функціоналу з попередніх робіт (кукі / теми)
# -------------------------------------------------------------------------
@user_bp.route("/profile")
def profile():
    if not current_user.is_authenticated and "user" not in session:
        flash("Сесія недоступна", "danger")
        return redirect(url_for(".login"))

    username = current_user.username if current_user.is_authenticated else session["user"]
    theme = request.cookies.get("theme", "dark")
    cookies = request.cookies
    return render_template(
        "profile.html",
        username=username,
        theme=theme,
        cookies=cookies,
        title="Профіль",
    )


@user_bp.route("/profile/cookie/add", methods=["POST"])
def add_cookie():
    if not current_user.is_authenticated and "user" not in session:
        flash("Дії недоступні без авторизації", "danger")
        return redirect(url_for(".login"))

    key = request.form.get("key", "").strip()
    value = request.form.get("value", "")
    max_age = request.form.get("max_age", type=int)

    if not key:
        flash("Ключ кукі порожній", "warning")
        return redirect(url_for(".profile"))

    response = make_response(redirect(url_for(".profile")))
    if max_age and max_age > 0:
        response.set_cookie(key, value, max_age=max_age)
    else:
        response.set_cookie(key, value)

    flash(f"Кукі '{key}' успішно додано", "success")
    return response


@user_bp.route("/profile/cookie/delete", methods=["POST"])
def delete_cookie():
    if not current_user.is_authenticated and "user" not in session:
        flash("Дія недоступна без авторизації", "danger")
        return redirect(url_for(".login"))

    key = request.form.get("key", "").strip()
    if not key:
        flash("Вкажіть ключ кукі для видалення", "warning")
        return redirect(url_for(".profile"))

    response = make_response(redirect(url_for(".profile")))
    response.delete_cookie(key)
    flash(f"Кукі '{key}' успішно видалено", "info")
    return response


@user_bp.route("/profile/cookie/delete_all", methods=["POST"])
def delete_all_cookies():
    if not current_user.is_authenticated and "user" not in session:
        flash("Дія недоступна без авторизації", "danger")
        return redirect(url_for(".login"))

    response = make_response(redirect(url_for(".profile")))
    for key in request.cookies.keys():
        if key != "session":
            response.delete_cookie(key)

    flash("Всі користувацькі кукі успішно видалено!", "info")
    return response


@user_bp.route("/profile/theme/<string:theme_name>")
def change_theme(theme_name):
    if not current_user.is_authenticated and "user" not in session:
        return redirect(url_for(".login"))

    theme = "light" if theme_name == "light" else "dark"
    response = make_response(redirect(url_for(".profile")))
    response.set_cookie("theme", theme, max_age=60 * 60 * 24 * 30)
    flash(f"Встановлено {'світлу' if theme == 'light' else 'темну'} тему", "info")
    return response
