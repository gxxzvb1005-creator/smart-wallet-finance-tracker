"""Authentication web routes."""

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from app.logic.auth_service import AuthService
from app.logic.exceptions import DomainValidationError

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("overview.index"))

    form_data = {"display_name": "", "email": ""}
    if request.method == "POST":
        form_data = {
            "display_name": request.form.get("display_name", "").strip(),
            "email": request.form.get("email", "").strip(),
        }
        try:
            AuthService().register(
                display_name=form_data["display_name"],
                email=form_data["email"],
                password=request.form.get("password"),
                confirm_password=request.form.get("confirm_password"),
            )
            flash("Account created. Sign in to manage your wallets and ledger.", "success")
            return redirect(url_for("auth.login"))
        except DomainValidationError as exc:
            flash(str(exc), "error")

    return render_template("auth/register.html", form_data=form_data)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("overview.index"))

    email_value = ""
    if request.method == "POST":
        email_value = request.form.get("email", "").strip()
        try:
            user = AuthService().login(
                email=email_value,
                password=request.form.get("password"),
            )
            session.clear()
            session["user_id"] = user.user_id
            session["display_name"] = user.display_name
            session["user_email"] = user.email
            flash(f"Signed in as {user.display_name}.", "success")
            return redirect(url_for("overview.index"))
        except DomainValidationError as exc:
            flash(str(exc), "error")

    return render_template("auth/login.html", email_value=email_value)


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have signed out.", "info")
    return redirect(url_for("auth.login"))
