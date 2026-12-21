"""Shared route guards and period parsing helpers."""

from datetime import date
from functools import wraps
from flask import flash, redirect, request, session, url_for

from app.logic.exceptions import DomainValidationError
from app.logic.validators import parse_period


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please sign in to continue.", "warning")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapped


def current_user_id() -> int:
    return int(session["user_id"])


def resolve_period() -> tuple[int, int]:
    today = date.today()
    y_raw = request.args.get("year")
    m_raw = request.args.get("month")
    if y_raw is None and m_raw is None:
        return today.year, today.month
    try:
        return parse_period(y_raw or today.year, m_raw or today.month)
    except DomainValidationError as exc:
        flash(str(exc), "error")
        return today.year, today.month
