"""Overview dashboard web routes."""

import calendar
from flask import Blueprint, render_template

from app.logic.analytics_service import AnalyticsService
from app.web.guards import current_user_id, login_required, resolve_period

overview_bp = Blueprint("overview", __name__)


@overview_bp.route("/")
@login_required
def index():
    year, month = resolve_period()
    overview = AnalyticsService().get_overview(current_user_id(), year, month)
    months = [(m, calendar.month_name[m]) for m in range(1, 13)]
    return render_template(
        "overview/index.html",
        overview=overview,
        selected_year=year,
        selected_month=month,
        months=months,
    )
