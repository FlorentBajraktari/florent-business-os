from flask import abort, flash, redirect, render_template, url_for

from application.invoices.use_cases import (
    ConvertOfferToInvoiceUseCase,
    GetInvoiceUseCase,
    ListInvoicesUseCase,
)
from presentation.web.auth import login_required


def register_invoice_routes(
    app,
    convert_offer_to_invoice_use_case: ConvertOfferToInvoiceUseCase,
    list_invoices_use_case: ListInvoicesUseCase,
    get_invoice_use_case: GetInvoiceUseCase,
) -> None:
    @app.route("/offers/<int:offer_id>/convert", methods=["POST"])
    @login_required
    def convert_offer_to_invoice(offer_id: int):
        result = convert_offer_to_invoice_use_case.execute(offer_id)
        if result.status == "not_found":
            abort(404)
        if result.status == "already_converted":
            flash("This offer has already been converted.", "warning")
            return redirect(url_for("list_invoices"))

        flash("Invoice created from offer.", "success")
        return redirect(url_for("list_invoices"))

    @app.route("/invoices")
    @login_required
    def list_invoices():
        invoices = list_invoices_use_case.execute()
        return render_template("invoices/list.html", invoices=invoices)

    @app.route("/invoices/<int:invoice_id>")
    @login_required
    def view_invoice(invoice_id: int):
        invoice = get_invoice_use_case.execute(invoice_id)
        if not invoice:
            abort(404)
        return render_template("invoices/view.html", invoice=invoice)
