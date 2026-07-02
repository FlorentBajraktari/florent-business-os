from flask import abort, flash, redirect, render_template, request, url_for

from application.crm.use_cases import (
    CreateClientUseCase,
    DeleteClientUseCase,
    GetClientUseCase,
    ListClientsUseCase,
    UpdateClientUseCase,
)
from domain.crm.entities import ClientInput
from presentation.web.auth import login_required


def register_crm_routes(
    app,
    list_clients_use_case: ListClientsUseCase,
    get_client_use_case: GetClientUseCase,
    create_client_use_case: CreateClientUseCase,
    update_client_use_case: UpdateClientUseCase,
    delete_client_use_case: DeleteClientUseCase,
) -> None:
    @app.route("/clients")
    @login_required
    def list_clients():
        clients = list_clients_use_case.execute()
        return render_template("clients/list.html", clients=clients)

    @app.route("/clients/new", methods=["GET", "POST"])
    @login_required
    def create_client():
        if request.method == "POST":
            create_client_use_case.execute(_build_client_input(request.form))
            flash("Client created.", "success")
            return redirect(url_for("list_clients"))

        return render_template("clients/form.html", client=None)

    @app.route("/clients/<int:client_id>/edit", methods=["GET", "POST"])
    @login_required
    def edit_client(client_id: int):
        client = get_client_use_case.execute(client_id)
        if not client:
            abort(404)

        if request.method == "POST":
            updated_client = update_client_use_case.execute(
                client_id,
                _build_client_input(request.form),
            )
            if not updated_client:
                abort(404)
            flash("Client updated.", "success")
            return redirect(url_for("list_clients"))

        return render_template("clients/form.html", client=client)

    @app.route("/clients/<int:client_id>/delete", methods=["POST"])
    @login_required
    def delete_client(client_id: int):
        deleted = delete_client_use_case.execute(client_id)
        if not deleted:
            abort(404)
        flash("Client deleted.", "info")
        return redirect(url_for("list_clients"))


def _build_client_input(form_data) -> ClientInput:
    return ClientInput(
        company_name=form_data.get("company_name", "").strip(),
        contact_name=form_data.get("contact_name", "").strip(),
        email=form_data.get("email", "").strip(),
        phone=_normalize_optional(form_data.get("phone", "")),
        address=_normalize_optional(form_data.get("address", "")),
        notes=_normalize_optional(form_data.get("notes", "")),
    )


def _normalize_optional(value: str) -> str | None:
    normalized = value.strip()
    return normalized or None
