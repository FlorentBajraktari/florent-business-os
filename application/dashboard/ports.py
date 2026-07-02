from typing import Protocol

from domain.dashboard.entities import DashboardView


class DashboardRepository(Protocol):
    def get_dashboard_view(self) -> DashboardView:
        ...
