import re
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

import pymupdf


class ExtractionError(Exception):
    pass


@dataclass
class ExtractedInvoice:
    vendor_name: str | None = None
    invoice_number: str | None = None
    invoice_date: date | None = None
    total_amount: Decimal | None = None
    currency: str | None = None
    po_number: str | None = None
    line_items: list[dict] = field(default_factory=list)
    raw_text: str = ""
    method: str = "text"


def _find(pattern: str, text: str, flags: int = re.IGNORECASE | re.MULTILINE) -> str | None:
    match = re.search(pattern, text, flags)
    return match.group(1).strip() if match else None


def _to_decimal(value: str | None) -> Decimal | None:
    if value is None:
        return None
    try:
        return Decimal(value.replace(",", ""))
    except InvalidOperation:
        return None


def _to_date(value: str | None) -> date | None:
    if value is None:
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d.%m.%Y"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    return None


def _ocr_text(pdf_bytes: bytes) -> str:
    try:
        import pytesseract  # type: ignore
    except ImportError as exc:  # pragma: no cover - depends on optional install
        raise ExtractionError("Scanned PDF needs pytesseract and Pillow") from exc
    try:
        doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
        parts = [pytesseract.image_to_string(page.get_pixmap().pil_image()) for page in doc]
        return "\n".join(parts)
    except Exception as exc:  # pragma: no cover - depends on tesseract binary
        raise ExtractionError(f"OCR failed: {exc}") from exc


def extract_invoice(pdf_bytes: bytes) -> ExtractedInvoice:
    """Extract invoice fields from a PDF. PyMuPDF text first, OCR only when needed."""
    try:
        doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
        text = "\n".join(page.get_text() for page in doc)
    except Exception as exc:
        raise ExtractionError(f"Unreadable PDF: {exc}") from exc

    method = "text"
    if len(text.strip()) < 40:
        text = _ocr_text(pdf_bytes)
        method = "ocr"

    currency = _find(r"\bcurrency\s*[:\-]?\s*([A-Z]{3})\b", text)
    if currency is None:
        currency = _find(r"\b(USD|EUR|GBP|INR|JPY)\b", text)

    total = _find(r"\b(?:grand\s+)?total\s*[:\-]?\s*(?:[A-Z]{3}\s*)?([0-9][0-9,]*\.\d{2})", text)
    if total is None:
        total = _find(r"amount\s+due\s*[:\-]?\s*(?:[A-Z]{3}\s*)?([0-9][0-9,]*\.\d{2})", text)

    lines: list[dict] = []
    for match in re.finditer(
        r"^(\d+)\s+(.+?)\s+(\d+)\s+([0-9]+\.\d{2})\s+([0-9]+\.\d{2})\s*$",
        text,
        re.MULTILINE,
    ):
        lines.append({
            "description": match.group(2).strip(),
            "quantity": Decimal(match.group(3)),
            "unit_price": Decimal(match.group(4)),
            "line_total": Decimal(match.group(5)),
        })

    return ExtractedInvoice(
        vendor_name=_find(r"vendor\s*[:\-]?\s*(.+)", text),
        invoice_number=_find(r"(?:invoice\s*(?:no|number|#)\s*[:\-]?\s*)([A-Z0-9\-]+)", text),
        invoice_date=_to_date(_find(r"date\s*[:\-]?\s*([0-9]{4}-[0-9]{2}-[0-9]{2}|[0-9]{2}/[0-9]{2}/[0-9]{4}|[0-9]{2}\.[0-9]{2}\.[0-9]{4})", text)),
        total_amount=_to_decimal(total),
        currency=currency,
        po_number=_find(r"(?:po\s*(?:number|no|#)?\s*[:\-]?\s*)(PO-[0-9]{4}-[0-9]+)", text),
        line_items=lines,
        raw_text=text,
        method=method,
    )
