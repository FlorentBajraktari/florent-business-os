from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional

from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash


db = SQLAlchemy()


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(
        db.DateTime, default=datetime.utcnow, nullable=False)

    def __init__(self, username: str, password_hash: str = "") -> None:
        super().__init__()
        self.username = username
        self.password_hash = password_hash

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)


class Client(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(db.String(150), nullable=False)
    contact_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(50), nullable=True)
    address = db.Column(db.String(255), nullable=True)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(
        db.DateTime, default=datetime.utcnow, nullable=False)

    offers = db.relationship(
        "Offer",
        back_populates="client",
        cascade="all, delete-orphan",
        lazy=True,
    )
    invoices = db.relationship(
        "Invoice",
        back_populates="client",
        cascade="all, delete-orphan",
        lazy=True,
    )

    def __init__(
        self,
        company_name: str,
        contact_name: str,
        email: str,
        phone: Optional[str] = None,
        address: Optional[str] = None,
        notes: Optional[str] = None,
    ) -> None:
        super().__init__()
        self.company_name = company_name
        self.contact_name = contact_name
        self.email = email
        self.phone = phone
        self.address = address
        self.notes = notes


class Offer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey(
        "client.id"), nullable=False)
    service_name = db.Column(db.String(150), nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    vat_rate = db.Column(db.Numeric(5, 2), nullable=False,
                         default=Decimal("7.70"))
    total = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(db.String(30), nullable=False, default="draft")
    created_at = db.Column(
        db.DateTime, default=datetime.utcnow, nullable=False)

    client = db.relationship("Client", back_populates="offers")
    invoice = db.relationship(
        "Invoice",
        back_populates="offer",
        uselist=False,
        cascade="all, delete-orphan",
        single_parent=True,
    )

    def __init__(
        self,
        client_id: int,
        service_name: str,
        price: Decimal,
        vat_rate: Decimal = Decimal("7.70"),
        total: Decimal = Decimal("0.00"),
        status: str = "draft",
    ) -> None:
        super().__init__()
        self.client_id = client_id
        self.service_name = service_name
        self.price = price
        self.vat_rate = vat_rate
        self.total = total
        self.status = status

    def update_total(self) -> None:
        multiplier = Decimal("1.00") + \
            (Decimal(self.vat_rate) / Decimal("100"))
        self.total = (Decimal(self.price) * multiplier).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )


class Invoice(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey(
        "client.id"), nullable=False)
    offer_id = db.Column(db.Integer, db.ForeignKey(
        "offer.id"), nullable=False, unique=True)
    invoice_number = db.Column(db.String(50), unique=True, nullable=False)
    service_name = db.Column(db.String(150), nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    vat_rate = db.Column(db.Numeric(5, 2), nullable=False)
    total = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(db.String(30), nullable=False, default="issued")
    issued_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    client = db.relationship("Client", back_populates="invoices")
    offer = db.relationship("Offer", back_populates="invoice")

    def __init__(
        self,
        client_id: int,
        offer_id: int,
        invoice_number: str,
        service_name: str,
        price: Decimal,
        vat_rate: Decimal,
        total: Decimal,
        status: str = "issued",
    ) -> None:
        super().__init__()
        self.client_id = client_id
        self.offer_id = offer_id
        self.invoice_number = invoice_number
        self.service_name = service_name
        self.price = price
        self.vat_rate = vat_rate
        self.total = total
        self.status = status
