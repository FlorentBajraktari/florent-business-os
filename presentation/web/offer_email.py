from flask import abort, render_template

from application.email.use_cases import GetOfferEmailContextUseCase
from presentation.web.auth import login_required


def register_offer_email_routes(app, get_offer_email_context_use_case: GetOfferEmailContextUseCase) -> None:
    @app.route("/offers/<int:offer_id>/email")
    @login_required
    def email_template(offer_id: int):
        offer = get_offer_email_context_use_case.execute(offer_id)
        if not offer:
            abort(404)

        email_text = render_template("partials/offer_email.txt", offer=offer)
        return render_template("email_template.html", offer=offer, email_text=email_text)
