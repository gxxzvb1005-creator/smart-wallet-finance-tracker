"""Financial analytics and reports web routes."""

import calendar
from flask import Blueprint, render_template

from app.logic.analytics_service import AnalyticsService
from app.web.guards import current_user_id, login_required, resolve_period

report_bp = Blueprint("reports", __name__, url_prefix="/reports")


@report_bp.route("/")
@login_required
def index():
    year, month = resolve_period()
    report_data = AnalyticsService().get_reports(current_user_id(), year, month)
    months = [(m, calendar.month_name[m]) for m in range(1, 13)]
    return render_template(
        "reports/index.html",
        report=report_data,
        selected_year=year,
        selected_month=month,
        months=months,
    )
