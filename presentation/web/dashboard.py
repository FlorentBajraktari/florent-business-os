from flask import render_template

from application.dashboard.use_cases import GetDashboardUseCase
from presentation.web.auth import login_required


def register_dashboard_routes(app, get_dashboard_use_case: GetDashboardUseCase) -> None:
    @app.route("/")
    @login_required
    def dashboard():
        dashboard_view = get_dashboard_use_case.execute()
        return render_template(
            "dashboard.html",
            stats=dashboard_view.stats,
            recent_offers=dashboard_view.recent_offers,
            recent_invoices=dashboard_view.recent_invoices,
        )
