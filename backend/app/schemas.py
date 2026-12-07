from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class PurchaseOrderLineOut(ORMModel):
    id: int
    description: str
    quantity: Decimal
    unit_price: Decimal
    line_total: Decimal


class PurchaseOrderOut(ORMModel):
    id: int
    po_number: str
    vendor_name: str
    status: str
    currency: str
    total_amount: Decimal
    lines: list[PurchaseOrderLineOut]


class InvoiceOut(ORMModel):
    id: int
    original_filename: str
    vendor_name: str | None
    invoice_number: str | None
    invoice_date: date | None
    total_amount: Decimal | None
    currency: str | None
    extraction_status: str


class DecisionOut(ORMModel):
    id: int
    invoice_id: int
    decision: str
    reason: str
    matched_po_id: int | None
    created_at: datetime


class RunEventOut(ORMModel):
    id: int
    stage: str
    status: str
    message: str
    created_at: datetime


class RunOut(ORMModel):
    id: int
    status: str
    started_at: datetime
    completed_at: datetime | None
    current_stage: str | None
    error_message: str | None


class RunDetailOut(RunOut):
    invoices: list[InvoiceOut]
    decisions: list[DecisionOut]
    events: list[RunEventOut]
