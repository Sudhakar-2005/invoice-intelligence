"""Generate realistic synthetic invoice PDFs for PS-1 demos and tests."""

from pathlib import Path

import pymupdf

CASES = [
    ("happy_path.pdf", "Northwind Supplies", "INV-2026-001", "2026-10-14",
     "PO-2026-1001", "USD", "1250.00", "Office chair, black", "10", "125.00"),
    ("within_tolerance.pdf", "Acme Office Goods", "INV-2026-002", "2026-10-15",
     "PO-2026-1002", "EUR", "818.10", "Laser printer, mono", "2", "409.05"),
    ("duplicate_invoice.pdf", "Northwind Supplies", "INV-2026-001", "2026-10-16",
     "PO-2026-1001", "USD", "1250.00", "Office chair, black", "10", "125.00"),
    ("unapproved_vendor.pdf", "Solaris Tech", "INV-2026-004", "2026-10-17",
     "PO-2026-9999", "USD", "500.00", "Consulting hours", "5", "100.00"),
    ("currency_mismatch.pdf", "Northwind Supplies", "INV-2026-005", "2026-10-18",
     "PO-2026-1001", "EUR", "1250.00", "Standing desk, 120cm", "4", "312.50"),
    ("over_tolerance.pdf", "Bluepeak Logistics", "INV-2026-006", "2026-10-19",
     "PO-2026-1003", "GBP", "950.00", "Freight delivery service", "3", "316.67"),
    ("missing_invoice_number.pdf", "Acme Office Goods", None, "2026-10-20",
     "PO-2026-1002", "EUR", "170.00", "Notebook, A4, 80 pages", "20", "8.50"),
]


def _text_for(case) -> str:
    (_, vendor, number, date, po, currency, total, description, qty, unit) = case
    number_line = f"Invoice No: {number}" if number else "Invoice No: (not provided)"
    return (
        "INVOICE\n"
        f"Vendor: {vendor}\n"
        f"{number_line}\n"
        f"Date: {date}\n"
        f"PO Number: {po}\n"
        f"Currency: {currency}\n"
        "\n"
        f"1 {description} {qty} {unit} {total}\n"
        "\n"
        f"Subtotal: {total}\n"
        "Tax: 0.00\n"
        f"Total: {total} {currency}\n"
    )


def generate_samples(out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for case in CASES:
        doc = pymupdf.open()
        page = doc.new_page()
        text = _text_for(case)
        y = 72
        for line in text.splitlines():
            page.insert_text((72, y), line, fontsize=11)
            y += 18
        path = out_dir / case[0]
        doc.save(path)
        doc.close()
        paths.append(path)
    return paths


if __name__ == "__main__":
    target = Path(__file__).resolve().parent.parent / "data" / "invoices"
    for created in generate_samples(target):
        print(created)
