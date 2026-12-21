"""Flask application factory for PocketVault."""

from datetime import date
from decimal import Decimal
import secrets
from flask import Flask, abort, render_template, request, session

from app.config import AppConfig
from app.database import init_app as init_db_app
from app.web.auth_web import auth_bp
from app.web.cap_web import cap_bp
from app.web.category_web import category_bp
from app.web.ledger_web import ledger_bp
from app.web.overview_web import overview_bp
from app.web.report_web import report_bp
from app.web.wallet_web import wallet_bp


def _csrf_token() -> str:
    token = session.get("_csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return token


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(AppConfig)
    if test_config:
        app.config.update(test_config)

    if not app.config.get("SECRET_KEY"):
        if app.config.get("TESTING"):
            app.config["SECRET_KEY"] = "test-secret-key"
        else:
            raise RuntimeError("SECRET_KEY is not set in .env.")

    app.config["DB_CONNECTION_STRING"] = AppConfig.odbc_connection_string()
    app.config["MASTER_CONNECTION_STRING"] = AppConfig.odbc_connection_string(database="master")

    init_db_app(app)

    @app.before_request
    def check_csrf():
        if app.config.get("TESTING") and not app.config.get("WTF_CSRF_ENABLED", False):
            return
        if request.method == "POST":
            expected = session.get("_csrf_token")
            submitted = request.form.get("csrf_token")
            if not expected or not submitted or not secrets.compare_digest(expected, submitted):
                abort(400, description="Invalid or missing CSRF token.")

    @app.context_processor
    def template_globals():
        return {
            "csrf_token": _csrf_token,
            "currency_code": app.config.get("CURRENCY_CODE", "EGP"),
            "current_year": date.today().year,
            "current_month": date.today().month,
        }

    @app.template_filter("money")
    def format_money(value) -> str:
        if value is None:
            value = Decimal("0.00")
        return f"{Decimal(str(value)):,.2f}"

    app.register_blueprint(auth_bp)
    app.register_blueprint(overview_bp)
    app.register_blueprint(wallet_bp)
    app.register_blueprint(category_bp)
    app.register_blueprint(ledger_bp)
    app.register_blueprint(cap_bp)
    app.register_blueprint(report_bp)

    @app.errorhandler(400)
    def handle_400(err):
        return render_template("errors/error.html", code=400, title="Bad Request", message=str(err.description)), 400

    @app.errorhandler(404)
    def handle_404(_err):
        return render_template("errors/error.html", code=404, title="Not Found", message="The requested page could not be found."), 404

    @app.errorhandler(500)
    def handle_500(err):
        app.logger.exception("Unhandled error: %s", err)
        return render_template("errors/error.html", code=500, title="Server Error", message="An unexpected error occurred."), 500

    return app
