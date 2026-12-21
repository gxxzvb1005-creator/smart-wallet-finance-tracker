"""Category management web routes."""

from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.logic.category_service import CategoryService
from app.logic.exceptions import DomainValidationError, ResourceNotFoundError
from app.web.guards import current_user_id, login_required

category_bp = Blueprint("categories", __name__, url_prefix="/categories")


@category_bp.route("/")
@login_required
def index():
    cats = CategoryService().list_categories(current_user_id())
    income_cats = [c for c in cats if c.polarity == "Income"]
    expense_cats = [c for c in cats if c.polarity == "Expense"]
    return render_template(
        "categories/index.html",
        income_cats=income_cats,
        expense_cats=expense_cats,
    )


@category_bp.route("/create", methods=["POST"])
@login_required
def create():
    try:
        cat = CategoryService().create_category(
            user_id=current_user_id(),
            raw_name=request.form.get("category_name"),
            raw_polarity=request.form.get("polarity"),
        )
        flash(f"Category '{cat.category_name}' ({cat.polarity}) added.", "success")
    except DomainValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("categories.index"))


@category_bp.route("/<int:category_id>/edit", methods=["POST"])
@login_required
def edit(category_id: int):
    try:
        CategoryService().rename_category(
            user_id=current_user_id(),
            category_id=category_id,
            raw_name=request.form.get("category_name"),
        )
        flash("Category renamed.", "success")
    except (DomainValidationError, ResourceNotFoundError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("categories.index"))


@category_bp.route("/<int:category_id>/delete", methods=["POST"])
@login_required
def delete(category_id: int):
    try:
        CategoryService().delete_category(current_user_id(), category_id)
        flash("Category deleted.", "success")
    except (DomainValidationError, ResourceNotFoundError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("categories.index"))
