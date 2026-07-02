from typing import Optional

from application.crm.ports import ClientRepository
from domain.crm.entities import Client, ClientInput


class ListClientsUseCase:
    def __init__(self, client_repository: ClientRepository) -> None:
        self._client_repository = client_repository

    def execute(self) -> list[Client]:
        return self._client_repository.list_all()


class GetClientUseCase:
    def __init__(self, client_repository: ClientRepository) -> None:
        self._client_repository = client_repository

    def execute(self, client_id: int) -> Optional[Client]:
        return self._client_repository.get_by_id(client_id)


class CreateClientUseCase:
    def __init__(self, client_repository: ClientRepository) -> None:
        self._client_repository = client_repository

    def execute(self, client_input: ClientInput) -> Client:
        return self._client_repository.create(client_input)


class UpdateClientUseCase:
    def __init__(self, client_repository: ClientRepository) -> None:
        self._client_repository = client_repository

    def execute(self, client_id: int, client_input: ClientInput) -> Optional[Client]:
        return self._client_repository.update(client_id, client_input)


class DeleteClientUseCase:
    def __init__(self, client_repository: ClientRepository) -> None:
        self._client_repository = client_repository

    def execute(self, client_id: int) -> bool:
        return self._client_repository.delete(client_id)
