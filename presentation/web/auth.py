from functools import wraps

from flask import flash, redirect, render_template, request, session, url_for

from application.auth.use_cases import AuthenticateUserUseCase


SESSION_USER_ID = "user_id"
SESSION_USERNAME = "username"


def login_required(view_func):
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if SESSION_USER_ID not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login"))
        return view_func(*args, **kwargs)

    return wrapped_view


def register_auth_routes(app, authenticate_user: AuthenticateUserUseCase, login_attempt_service) -> None:
    @app.context_processor
    def inject_auth_globals():
        return {"is_logged_in": SESSION_USER_ID in session}

    def _login_attempt_key() -> str:
        remote_addr = request.headers.get(
            "X-Forwarded-For", request.remote_addr or "unknown")
        username = request.form.get("username", "").strip().lower()
        return f"{remote_addr}:{username}"

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if SESSION_USER_ID in session:
            return redirect(url_for("dashboard"))

        if request.method == "POST":
            attempt_key = _login_attempt_key()
            if login_attempt_service.is_blocked(attempt_key):
                app.logger.warning(
                    "Blocked login attempt for key=%s", attempt_key)
                flash("Too many login attempts. Please try again later.", "danger")
                return render_template("login.html"), 429

            username = request.form.get("username", "")
            password = request.form.get("password", "")
            user = authenticate_user.execute(
                username=username, password=password)

            if user:
                login_attempt_service.reset(attempt_key)
                session.clear()
                session.permanent = True
                session[SESSION_USER_ID] = user.id
                session[SESSION_USERNAME] = user.username
                app.logger.info(
                    "Successful login for username=%s", user.username)
                flash("Logged in successfully.", "success")
                return redirect(url_for("dashboard"))

            login_attempt_service.record_failure(attempt_key)
            app.logger.warning(
                "Failed login attempt for username=%s from=%s",
                username.strip() or "<empty>",
                request.headers.get("X-Forwarded-For",
                                    request.remote_addr or "unknown"),
            )
            flash("Invalid username or password.", "danger")

        return render_template("login.html")

    @app.route("/logout")
    def logout():
        if SESSION_USERNAME in session:
            app.logger.info("Logout for username=%s",
                            session.get(SESSION_USERNAME))
        session.clear()
        flash("You have been logged out.", "info")
        return redirect(url_for("login"))
