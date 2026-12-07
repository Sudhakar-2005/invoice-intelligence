import json
from datetime import datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from .extraction import ExtractionError, extract_invoice
from .models import Decision, Invoice, ProcessingRun, PurchaseOrder, RunEvent

TOLERANCE = Decimal("0.02")


def _event(db: Session, run: ProcessingRun, stage: str, status: str, message: str) -> None:
    db.add(RunEvent(run_id=run.id, stage=stage, status=status, message=message))
    db.flush()


def _decide(db: Session, run: ProcessingRun, invoice: Invoice, decision: str, reason: str,
            matched_po_id: int | None) -> ProcessingRun:
    db.add(Decision(
        run_id=run.id,
        invoice_id=invoice.id,
        decision=decision,
        reason=reason,
        matched_po_id=matched_po_id,
    ))
    _event(db, run, "decision", decision.lower(), reason)
    run.status = "completed"
    run.current_stage = "decision"
    run.completed_at = datetime.utcnow()
    db.commit()
    return run


def process_invoice(db: Session, filename: str, pdf_bytes: bytes) -> ProcessingRun:
    """Process one invoice PDF and persist the full run history and decision."""
    run = ProcessingRun(status="processing", current_stage="upload")
    db.add(run)
    db.flush()
    _event(db, run, "upload", "ok", f"Accepted {filename}")

    try:
        extracted = extract_invoice(pdf_bytes)
    except ExtractionError as exc:
        _event(db, run, "extract", "failed", str(exc))
        run.status = "failed"
        run.current_stage = "extract"
        run.error_message = str(exc)
        run.completed_at = datetime.utcnow()
        db.commit()
        return run

    invoice = Invoice(
        run_id=run.id,
        original_filename=filename,
        vendor_name=extracted.vendor_name,
        invoice_number=extracted.invoice_number,
        invoice_date=extracted.invoice_date,
        total_amount=extracted.total_amount,
        currency=extracted.currency,
        extraction_status="extracted",
        extracted_data_json=json.dumps({
            "vendor_name": extracted.vendor_name,
            "invoice_number": extracted.invoice_number,
            "invoice_date": str(extracted.invoice_date),
            "total_amount": str(extracted.total_amount),
            "currency": extracted.currency,
            "po_number": extracted.po_number,
            "line_items": [
                {k: str(v) for k, v in line.items()} for line in extracted.line_items
            ],
            "method": extracted.method,
        }),
    )
    db.add(invoice)
    db.flush()
    _event(db, run, "extract", "ok", f"{extracted.method} extraction; fields read from PDF")

    missing = [
        name for name, value in (
            ("vendor name", extracted.vendor_name),
            ("invoice number", extracted.invoice_number),
            ("total amount", extracted.total_amount),
            ("currency", extracted.currency),
        ) if value is None
    ]
    if missing:
        reason = "Cannot decide: missing " + ", ".join(missing) + "."
        _event(db, run, "validation", "failed", reason)
        return _decide(db, run, invoice, "REVIEW", reason, None)
    _event(db, run, "validation", "ok", "Required fields present")

    duplicate = db.scalar(
        select(Invoice).where(
            Invoice.invoice_number == extracted.invoice_number,
            Invoice.vendor_name == extracted.vendor_name,
            Invoice.id != invoice.id,
        )
    )
    if duplicate is not None:
        reason = (
            f"Duplicate: invoice {extracted.invoice_number} from {extracted.vendor_name} "
            f"was already processed in run {duplicate.run_id}."
        )
        _event(db, run, "duplicate_check", "failed", reason)
        return _decide(db, run, invoice, "REJECT", reason, None)
    _event(db, run, "duplicate_check", "ok", "No prior invoice with this number and vendor")

    pos = list(db.scalars(
        select(PurchaseOrder).where(PurchaseOrder.vendor_name == extracted.vendor_name,
                                    PurchaseOrder.status == "approved")
    ).all())
    if not pos:
        reason = f"Vendor {extracted.vendor_name} has no approved purchase order in the system."
        _event(db, run, "vendor_check", "failed", reason)
        return _decide(db, run, invoice, "REVIEW", reason, None)

    po = next((p for p in pos if p.po_number == extracted.po_number), None)
    if po is None and len(pos) == 1:
        po = pos[0]
    if po is None:
        reason = f"Could not match an approved PO for vendor {extracted.vendor_name}."
        _event(db, run, "po_match", "failed", reason)
        return _decide(db, run, invoice, "REVIEW", reason, None)
    _event(db, run, "po_match", "ok", f"Matched {po.po_number} for {po.vendor_name}")

    if extracted.currency != po.currency:
        reason = (
            f"Currency mismatch: invoice {extracted.currency} vs PO {po.currency} "
            f"on {po.po_number}; a person must confirm the conversion."
        )
        _event(db, run, "tolerance_check", "failed", reason)
        return _decide(db, run, invoice, "REVIEW", reason, po.id)

    # A PO may be split across invoices, so compare against the full PO and each PO line.
    targets = [(po.total_amount, f"PO {po.po_number} total {po.total_amount}")]
    targets += [
        (line.line_total, f"line '{line.description}' ({line.line_total})")
        for line in po.lines
    ]
    best_amount, best_label = min(
        targets, key=lambda target: abs(extracted.total_amount - target[0])
    )
    variance = abs(extracted.total_amount - best_amount) / best_amount
    if variance > TOLERANCE:
        direction = "above" if extracted.total_amount > best_amount else "below"
        reason = (
            f"Invoice total {extracted.total_amount} {extracted.currency} is {variance:.2%} "
            f"{direction} {best_label}; outside the 2% tolerance. Route to AP review."
        )
        _event(db, run, "tolerance_check", "failed", reason)
        return _decide(db, run, invoice, "REVIEW", reason, po.id)

    reason = (
        f"Invoice {extracted.invoice_number} from approved vendor {extracted.vendor_name} "
        f"matches {best_label} on PO {po.po_number}: total {extracted.total_amount} "
        f"{extracted.currency}, variance {variance:.2%} within the 2% tolerance; "
        "no duplicate found."
    )
    _event(db, run, "tolerance_check", "ok", reason)
    return _decide(db, run, invoice, "APPROVE", reason, po.id)
