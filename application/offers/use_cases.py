from typing import Optional

from application.offers.ports import ClientExistenceChecker, OfferRepository
from domain.offers.entities import Offer, OfferInput, OfferValidationError


class ListOffersUseCase:
    def __init__(self, offer_repository: OfferRepository) -> None:
        self._offer_repository = offer_repository

    def execute(self) -> list[Offer]:
        return self._offer_repository.list_all()


class GetOfferUseCase:
    def __init__(self, offer_repository: OfferRepository) -> None:
        self._offer_repository = offer_repository

    def execute(self, offer_id: int) -> Optional[Offer]:
        return self._offer_repository.get_by_id(offer_id)


class CreateOfferUseCase:
    def __init__(
        self,
        offer_repository: OfferRepository,
        client_existence_checker: ClientExistenceChecker,
    ) -> None:
        self._offer_repository = offer_repository
        self._client_existence_checker = client_existence_checker

    def execute(self, offer_input: OfferInput) -> Offer:
        normalized = _prepare_offer_input(
            offer_input,
            client_existence_checker=self._client_existence_checker,
        )
        return self._offer_repository.create(normalized)


class UpdateOfferUseCase:
    def __init__(
        self,
        offer_repository: OfferRepository,
        client_existence_checker: ClientExistenceChecker,
    ) -> None:
        self._offer_repository = offer_repository
        self._client_existence_checker = client_existence_checker

    def execute(self, offer_id: int, offer_input: OfferInput) -> Optional[Offer]:
        normalized = _prepare_offer_input(
            offer_input,
            client_existence_checker=self._client_existence_checker,
        )
        return self._offer_repository.update(offer_id, normalized)


class DeleteOfferUseCase:
    def __init__(self, offer_repository: OfferRepository) -> None:
        self._offer_repository = offer_repository

    def execute(self, offer_id: int) -> bool:
        return self._offer_repository.delete(offer_id)


def _prepare_offer_input(
    offer_input: OfferInput,
    client_existence_checker: ClientExistenceChecker,
) -> OfferInput:
    normalized = offer_input.normalized()
    normalized.validate()
    if not client_existence_checker.exists(normalized.client_id):
        raise OfferValidationError("Selected client does not exist.")
    return normalized
