"""Wallet management web routes."""

from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.logic.exceptions import DomainValidationError, ResourceNotFoundError
from app.logic.wallet_service import WalletService
from app.web.guards import current_user_id, login_required

wallet_bp = Blueprint("wallets", __name__, url_prefix="/wallets")


@wallet_bp.route("/")
@login_required
def index():
    wallets = WalletService().list_wallets(current_user_id())
    return render_template("wallets/index.html", wallets=wallets)


@wallet_bp.route("/create", methods=["POST"])
@login_required
def create():
    try:
        wallet = WalletService().create_wallet(
            user_id=current_user_id(),
            raw_name=request.form.get("wallet_name"),
            raw_type=request.form.get("wallet_type"),
            raw_opening=request.form.get("opening_balance"),
        )
        flash(f"Wallet '{wallet.wallet_name}' created.", "success")
    except DomainValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("wallets.index"))


@wallet_bp.route("/<int:wallet_id>/edit", methods=["POST"])
@login_required
def edit(wallet_id: int):
    try:
        WalletService().update_wallet(
            user_id=current_user_id(),
            wallet_id=wallet_id,
            raw_name=request.form.get("wallet_name"),
            raw_type=request.form.get("wallet_type"),
            raw_opening=request.form.get("opening_balance"),
        )
        flash("Wallet updated.", "success")
    except (DomainValidationError, ResourceNotFoundError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("wallets.index"))


@wallet_bp.route("/<int:wallet_id>/delete", methods=["POST"])
@login_required
def delete(wallet_id: int):
    try:
        WalletService().delete_wallet(current_user_id(), wallet_id)
        flash("Wallet deleted.", "success")
    except (DomainValidationError, ResourceNotFoundError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("wallets.index"))
