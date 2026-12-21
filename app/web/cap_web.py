"""Overall monthly spending cap web routes."""

import calendar
from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.logic.cap_service import CapService
from app.logic.exceptions import DomainValidationError, ResourceNotFoundError
from app.web.guards import current_user_id, login_required, resolve_period

cap_bp = Blueprint("caps", __name__, url_prefix="/caps")


@cap_bp.route("/")
@login_required
def index():
    uid = current_user_id()
    year, month = resolve_period()
    cap_svc = CapService()
    active_cap = cap_svc.get_cap_progress(uid, year, month)
    all_caps = cap_svc.list_caps_with_progress(uid)
    months = [(m, calendar.month_name[m]) for m in range(1, 13)]

    return render_template(
        "caps/index.html",
        active_cap=active_cap,
        all_caps=all_caps,
        selected_year=year,
        selected_month=month,
        selected_month_name=calendar.month_name[month],
        months=months,
    )


@cap_bp.route("/save", methods=["POST"])
@login_required
def save():
    year_raw = request.form.get("year")
    month_raw = request.form.get("month")
    try:
        CapService().set_monthly_cap(
            user_id=current_user_id(),
            year_raw=year_raw,
            month_raw=month_raw,
            amount_raw=request.form.get("cap_amount"),
        )
        flash("Monthly spending cap saved.", "success")
    except DomainValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("caps.index", year=year_raw, month=month_raw))


@cap_bp.route("/<int:cap_id>/delete", methods=["POST"])
@login_required
def delete(cap_id: int):
    try:
        CapService().delete_cap(current_user_id(), cap_id)
        flash("Monthly spending cap removed.", "success")
    except ResourceNotFoundError as exc:
        flash(str(exc), "error")
    return redirect(url_for("caps.index"))
