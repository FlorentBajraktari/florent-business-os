from typing import Optional

from domain.crm.entities import Client, ClientInput
from infrastructure.persistence.transaction import commit_with_rollback
from models import Client as ClientModel
from models import db


class SqlAlchemyClientRepository:
    def exists(self, client_id: int) -> bool:
        return db.session.get(ClientModel, client_id) is not None

    def list_all(self) -> list[Client]:
        clients = ClientModel.query.order_by(
            ClientModel.company_name.asc()).all()
        return [self._to_entity(client) for client in clients]

    def get_by_id(self, client_id: int) -> Optional[Client]:
        client = db.session.get(ClientModel, client_id)
        if not client:
            return None
        return self._to_entity(client)

    def create(self, client_input: ClientInput) -> Client:
        client = ClientModel(
            company_name=client_input.company_name,
            contact_name=client_input.contact_name,
            email=client_input.email,
            phone=client_input.phone,
            address=client_input.address,
            notes=client_input.notes,
        )
        db.session.add(client)
        return commit_with_rollback(lambda: self._to_entity(client))

    def update(self, client_id: int, client_input: ClientInput) -> Optional[Client]:
        client = db.session.get(ClientModel, client_id)
        if not client:
            return None

        client.company_name = client_input.company_name
        client.contact_name = client_input.contact_name
        client.email = client_input.email
        client.phone = client_input.phone
        client.address = client_input.address
        client.notes = client_input.notes
        return commit_with_rollback(lambda: self._to_entity(client))

    def delete(self, client_id: int) -> bool:
        client = db.session.get(ClientModel, client_id)
        if not client:
            return False

        db.session.delete(client)
        return commit_with_rollback(lambda: True)

    @staticmethod
    def _to_entity(client: ClientModel) -> Client:
        return Client(
            id=client.id,
            company_name=client.company_name,
            contact_name=client.contact_name,
            email=client.email,
            phone=client.phone,
            address=client.address,
            notes=client.notes,
        )
