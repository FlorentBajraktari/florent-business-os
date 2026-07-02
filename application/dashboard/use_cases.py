from application.dashboard.ports import DashboardRepository
from domain.dashboard.entities import DashboardView


class GetDashboardUseCase:
    def __init__(self, dashboard_repository: DashboardRepository) -> None:
        self._dashboard_repository = dashboard_repository

    def execute(self) -> DashboardView:
        return self._dashboard_repository.get_dashboard_view()
