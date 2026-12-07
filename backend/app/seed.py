from decimal import Decimal
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import PurchaseOrder, PurchaseOrderLine

# Synthetic data only — no real company or vendor data.
SEED_POS: list[dict[str, Any]] = [
    {
        "po_number": "PO-2026-1001",
        "vendor_name": "Northwind Supplies",
        "status": "approved",
        "currency": "USD",
        "total_amount": Decimal("3050.00"),
        "lines": [
            {"description": "Office chair, black", "quantity": Decimal("10"), "unit_price": Decimal("125.00"), "line_total": Decimal("1250.00")},
            {"description": "Standing desk, 120cm", "quantity": Decimal("4"), "unit_price": Decimal("450.00"), "line_total": Decimal("1800.00")},
        ],
    },
    {
        "po_number": "PO-2026-1002",
        "vendor_name": "Acme Office Goods",
        "status": "approved",
        "currency": "EUR",
        "total_amount": Decimal("810.00"),
        "lines": [
            {"description": "Notebook, A4, 80 pages", "quantity": Decimal("20"), "unit_price": Decimal("8.50"), "line_total": Decimal("170.00")},
            {"description": "Laser printer, mono", "quantity": Decimal("2"), "unit_price": Decimal("320.00"), "line_total": Decimal("640.00")},
        ],
    },
    {
        "po_number": "PO-2026-1003",
        "vendor_name": "Bluepeak Logistics",
        "status": "approved",
        "currency": "GBP",
        "total_amount": Decimal("870.00"),
        "lines": [
            {"description": "Freight delivery service", "quantity": Decimal("3"), "unit_price": Decimal("240.00"), "line_total": Decimal("720.00")},
            {"description": "Pallet storage, monthly", "quantity": Decimal("1"), "unit_price": Decimal("150.00"), "line_total": Decimal("150.00")},
        ],
    },
]


def seed_database(session: Session) -> int:
    """Insert the synthetic PO dataset once. Safe to call repeatedly."""
    created = 0
    for item in SEED_POS:
        exists = session.scalar(
            select(PurchaseOrder).where(PurchaseOrder.po_number == item["po_number"])
        )
        if exists is not None:
            continue
        po = PurchaseOrder(
            po_number=item["po_number"],
            vendor_name=item["vendor_name"],
            status=item["status"],
            currency=item["currency"],
            total_amount=item["total_amount"],
        )
        session.add(po)
        session.flush()
        for line in item["lines"]:
            session.add(
                PurchaseOrderLine(
                    purchase_order_id=po.id,
                    description=line["description"],
                    quantity=line["quantity"],
                    unit_price=line["unit_price"],
                    line_total=line["line_total"],
                )
            )
        created += 1
    session.commit()
    return created
