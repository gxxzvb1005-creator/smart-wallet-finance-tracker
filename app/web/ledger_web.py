"""Ledger entries web routes."""

from datetime import date
from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.logic.category_service import CategoryService
from app.logic.exceptions import DomainValidationError, ResourceNotFoundError
from app.logic.ledger_service import LedgerService
from app.logic.wallet_service import WalletService
from app.web.guards import current_user_id, login_required

ledger_bp = Blueprint("ledger", __name__, url_prefix="/ledger")


@ledger_bp.route("/")
@login_required
def index():
    uid = current_user_id()
    filters = {
        "polarity": request.args.get("polarity", "").strip(),
        "wallet_id": request.args.get("wallet_id", "").strip(),
        "category_id": request.args.get("category_id", "").strip(),
        "start_date": request.args.get("start_date", "").strip(),
        "end_date": request.args.get("end_date", "").strip(),
    }
    wallets = WalletService().list_wallets(uid)
    categories = CategoryService().list_categories(uid)
    entries = []
    try:
        entries = LedgerService().list_entries(
            user_id=uid,
            polarity_raw=filters["polarity"] or None,
            wallet_raw=filters["wallet_id"] or None,
            category_raw=filters["category_id"] or None,
            start_raw=filters["start_date"] or None,
            end_raw=filters["end_date"] or None,
        )
    except DomainValidationError as exc:
        flash(str(exc), "error")

    return render_template(
        "ledger/index.html",
        entries=entries,
        wallets=wallets,
        categories=categories,
        filters=filters,
    )


@ledger_bp.route("/new", methods=["GET", "POST"])
@login_required
def create():
    uid = current_user_id()
    wallets = WalletService().list_wallets(uid)
    categories = CategoryService().list_categories(uid)
    form_data = {
        "polarity": request.form.get("polarity", "Expense") if request.method == "POST" else request.args.get("polarity", "Expense"),
        "wallet_id": request.form.get("wallet_id", ""),
        "category_id": request.form.get("category_id", ""),
        "amount": request.form.get("amount", ""),
        "entry_date": request.form.get("entry_date", date.today().isoformat()),
        "note": request.form.get("note", ""),
    }

    if request.method == "POST":
        try:
            LedgerService().create_entry(
                user_id=uid,
                wallet_raw=form_data["wallet_id"],
                category_raw=form_data["category_id"],
                polarity_raw=form_data["polarity"],
                amount_raw=form_data["amount"],
                date_raw=form_data["entry_date"],
                note_raw=form_data["note"],
            )
            flash("Ledger entry recorded.", "success")
            return redirect(url_for("ledger.index"))
        except DomainValidationError as exc:
            flash(str(exc), "error")

    return render_template(
        "ledger/form.html",
        mode="create",
        entry_id=None,
        form_data=form_data,
        wallets=wallets,
        categories=categories,
    )


@ledger_bp.route("/<int:entry_id>/edit", methods=["GET", "POST"])
@login_required
def edit(entry_id: int):
    uid = current_user_id()
    svc = LedgerService()
    wallets = WalletService().list_wallets(uid)
    categories = CategoryService().list_categories(uid)

    try:
        entry = svc.get_entry(uid, entry_id)
    except ResourceNotFoundError as exc:
        flash(str(exc), "error")
        return redirect(url_for("ledger.index"))

    if request.method == "POST":
        form_data = {
            "polarity": request.form.get("polarity", entry.polarity),
            "wallet_id": request.form.get("wallet_id", str(entry.wallet_id)),
            "category_id": request.form.get("category_id", str(entry.category_id)),
            "amount": request.form.get("amount", str(entry.amount)),
            "entry_date": request.form.get("entry_date", entry.entry_date.isoformat()),
            "note": request.form.get("note", ""),
        }
        try:
            svc.update_entry(
                user_id=uid,
                entry_id=entry_id,
                wallet_raw=form_data["wallet_id"],
                category_raw=form_data["category_id"],
                polarity_raw=form_data["polarity"],
                amount_raw=form_data["amount"],
                date_raw=form_data["entry_date"],
                note_raw=form_data["note"],
            )
            flash("Ledger entry updated.", "success")
            return redirect(url_for("ledger.index"))
        except (DomainValidationError, ResourceNotFoundError) as exc:
            flash(str(exc), "error")
    else:
        form_data = {
            "polarity": entry.polarity,
            "wallet_id": str(entry.wallet_id),
            "category_id": str(entry.category_id),
            "amount": f"{entry.amount:.2f}",
            "entry_date": entry.entry_date.isoformat(),
            "note": entry.note or "",
        }

    return render_template(
        "ledger/form.html",
        mode="edit",
        entry_id=entry_id,
        form_data=form_data,
        wallets=wallets,
        categories=categories,
    )


@ledger_bp.route("/<int:entry_id>/delete", methods=["POST"])
@login_required
def delete(entry_id: int):
    try:
        LedgerService().delete_entry(current_user_id(), entry_id)
        flash("Ledger entry deleted.", "success")
    except ResourceNotFoundError as exc:
        flash(str(exc), "error")
    return redirect(url_for("ledger.index"))
