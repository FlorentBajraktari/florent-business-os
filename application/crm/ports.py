from typing import Optional, Protocol

from domain.crm.entities import Client, ClientInput


class ClientRepository(Protocol):
    def list_all(self) -> list[Client]:
        ...

    def get_by_id(self, client_id: int) -> Optional[Client]:
        ...

    def create(self, client_input: ClientInput) -> Client:
        ...

    def update(self, client_id: int, client_input: ClientInput) -> Optional[Client]:
        ...

    def delete(self, client_id: int) -> bool:
        ...
