import logging

from flask import Flask, render_template
from flask.logging import default_handler
from flask_wtf.csrf import CSRFError


def configure_logging(app: Flask) -> None:
    log_level_name = str(app.config.get("APP_LOG_LEVEL", "INFO")).upper()
    log_level = getattr(logging, log_level_name, logging.INFO)
    formatter = logging.Formatter(
        "%(asctime)s %(levelname)s [%(name)s] %(message)s"
    )

    if default_handler not in app.logger.handlers:
        app.logger.addHandler(default_handler)

    default_handler.setFormatter(formatter)
    default_handler.setLevel(log_level)
    app.logger.setLevel(log_level)
    app.logger.propagate = False


def register_error_handlers(app: Flask) -> None:
    def render_error(status_code: int, title: str, message: str):
        return (
            render_template(
                "errors/simple.html",
                status_code=status_code,
                title=title,
                message=message,
            ),
            status_code,
        )

    @app.errorhandler(CSRFError)
    def handle_csrf_error(error: CSRFError):
        app.logger.warning("CSRF validation failed: %s", error.description)
        return render_error(
            400,
            "Invalid Request",
            "Your request could not be verified. Please try again.",
        )

    @app.errorhandler(400)
    def handle_bad_request(error):
        return render_error(
            400,
            "Invalid Request",
            "The request could not be processed.",
        )

    @app.errorhandler(403)
    def handle_forbidden(error):
        return render_error(
            403,
            "Access Denied",
            "You do not have permission to access this page.",
        )

    @app.errorhandler(404)
    def handle_not_found(error):
        return render_error(
            404,
            "Page Not Found",
            "The page you requested could not be found.",
        )

    @app.errorhandler(405)
    def handle_method_not_allowed(error):
        return render_error(
            405,
            "Method Not Allowed",
            "This action is not available for the requested page.",
        )

    @app.errorhandler(429)
    def handle_too_many_requests(error):
        return render_error(
            429,
            "Too Many Requests",
            "Too many requests were made. Please try again later.",
        )

    @app.errorhandler(Exception)
    def handle_unexpected_exception(error: Exception):
        app.logger.exception(
            "Unhandled exception during request", exc_info=error)
        return render_error(
            500,
            "Something Went Wrong",
            "An unexpected error occurred. Please try again later.",
        )
