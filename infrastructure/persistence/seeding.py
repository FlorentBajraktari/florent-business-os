from decimal import Decimal

from models import Client, Invoice, Offer, User, db


def seed_sample_data() -> None:
    if not User.query.filter_by(username="admin").first():
        admin = User(username="admin")
        admin.set_password("admin123")
        db.session.add(admin)
        db.session.commit()

    if Client.query.count() == 0:
        clients = [
            Client(
                company_name="Alpine Craft Studio",
                contact_name="Sophie Martin",
                email="sophie@alpinecraft.ch",
                phone="+41 21 555 10 10",
                address="Rue du Lac 12, Lausanne",
                notes="Interested in monthly marketing support.",
            ),
            Client(
                company_name="Geneva Tech Services",
                contact_name="Marc Dubois",
                email="marc@genevatech.ch",
                phone="+41 22 555 20 20",
                address="Avenue de France 8, Geneve",
                notes="Needs website maintenance and reporting.",
            ),
            Client(
                company_name="Zurich Wellness Group",
                contact_name="Nina Keller",
                email="nina@zwellness.ch",
                phone="+41 44 555 30 30",
                address="Bahnhofstrasse 22, Zurich",
                notes="Potential CRM onboarding customer.",
            ),
        ]
        db.session.add_all(clients)
        db.session.commit()

    if Offer.query.count() == 0:
        clients = Client.query.order_by(Client.id.asc()).all()
        offers = [
            Offer(
                client_id=clients[0].id,
                service_name="Monthly social media management",
                price=Decimal("1200.00"),
                vat_rate=Decimal("8.10"),
                status="sent",
            ),
            Offer(
                client_id=clients[1].id,
                service_name="Website support retainer",
                price=Decimal("850.00"),
                vat_rate=Decimal("8.10"),
                status="draft",
            ),
        ]
        for offer in offers:
            offer.update_total()
        db.session.add_all(offers)
        db.session.commit()

    if Invoice.query.count() == 0:
        offer = Offer.query.order_by(Offer.id.asc()).first()
        if offer:
            invoice = Invoice(
                client_id=offer.client_id,
                offer_id=offer.id,
                invoice_number=f"INV-{offer.id:04d}",
                service_name=offer.service_name,
                price=offer.price,
                vat_rate=offer.vat_rate,
                total=offer.total,
                status="issued",
            )
            offer.status = "invoiced"
            db.session.add(invoice)
            db.session.commit()
