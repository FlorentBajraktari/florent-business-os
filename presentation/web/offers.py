from decimal import Decimal, InvalidOperation

from flask import abort, flash, redirect, render_template, request, url_for

from application.crm.use_cases import ListClientsUseCase
from application.offers.use_cases import (
    CreateOfferUseCase,
    DeleteOfferUseCase,
    GetOfferUseCase,
    ListOffersUseCase,
    UpdateOfferUseCase,
)
from domain.offers.entities import OfferInput, OfferValidationError
from presentation.web.auth import login_required


DEFAULT_VAT_RATE = Decimal("8.10")


def register_offer_routes(
    app,
    list_offers_use_case: ListOffersUseCase,
    get_offer_use_case: GetOfferUseCase,
    create_offer_use_case: CreateOfferUseCase,
    update_offer_use_case: UpdateOfferUseCase,
    delete_offer_use_case: DeleteOfferUseCase,
    list_clients_use_case: ListClientsUseCase,
) -> None:
    @app.route("/offers")
    @login_required
    def list_offers():
        offers = list_offers_use_case.execute()
        return render_template("offers/list.html", offers=offers)

    @app.route("/offers/new", methods=["GET", "POST"])
    @login_required
    def create_offer():
        clients = list_clients_use_case.execute()

        if request.method == "POST":
            offer_input = _build_offer_input(request.form)
            try:
                create_offer_use_case.execute(offer_input)
            except OfferValidationError as exc:
                flash(str(exc), "danger")
                return render_template(
                    "offers/form.html",
                    offer=offer_input,
                    clients=clients,
                    default_vat=DEFAULT_VAT_RATE,
                ), 400
            flash("Offer created.", "success")
            return redirect(url_for("list_offers"))

        return render_template(
            "offers/form.html",
            offer=None,
            clients=clients,
            default_vat=DEFAULT_VAT_RATE,
        )

    @app.route("/offers/<int:offer_id>/edit", methods=["GET", "POST"])
    @login_required
    def edit_offer(offer_id: int):
        offer = get_offer_use_case.execute(offer_id)
        if not offer:
            abort(404)

        clients = list_clients_use_case.execute()

        if request.method == "POST":
            offer_input = _build_offer_input(request.form)
            try:
                updated_offer = update_offer_use_case.execute(
                    offer_id,
                    offer_input,
                )
            except OfferValidationError as exc:
                flash(str(exc), "danger")
                return render_template(
                    "offers/form.html",
                    offer=offer_input,
                    clients=clients,
                    default_vat=DEFAULT_VAT_RATE,
                ), 400
            if not updated_offer:
                abort(404)
            flash("Offer updated.", "success")
            return redirect(url_for("list_offers"))

        return render_template(
            "offers/form.html",
            offer=offer,
            clients=clients,
            default_vat=DEFAULT_VAT_RATE,
        )

    @app.route("/offers/<int:offer_id>/delete", methods=["POST"])
    @login_required
    def delete_offer(offer_id: int):
        deleted = delete_offer_use_case.execute(offer_id)
        if not deleted:
            abort(404)
        flash("Offer deleted.", "info")
        return redirect(url_for("list_offers"))


def _build_offer_input(form_data) -> OfferInput:
    return OfferInput(
        client_id=int(form_data.get("client_id", "0")),
        service_name=form_data.get("service_name", ""),
        price=_parse_decimal(form_data.get("price", "0")),
        vat_rate=_parse_decimal(form_data.get(
            "vat_rate", str(DEFAULT_VAT_RATE))),
        status=form_data.get("status", "draft"),
    )


def _parse_decimal(value: str, fallback: Decimal = Decimal("0.00")) -> Decimal:
    try:
        return Decimal(value).quantize(Decimal("0.01"))
    except (InvalidOperation, TypeError):
        return fallback
