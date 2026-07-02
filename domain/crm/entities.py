from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class ClientInput:
    company_name: str
    contact_name: str
    email: str
    phone: Optional[str] = None
    address: Optional[str] = None
    notes: Optional[str] = None


@dataclass(frozen=True)
class Client:
    id: int
    company_name: str
    contact_name: str
    email: str
    phone: Optional[str]
    address: Optional[str]
    notes: Optional[str]
