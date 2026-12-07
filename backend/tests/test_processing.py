from pathlib import Path

import pytest
from decimal import Decimal

from app.extraction import extract_invoice
from app.models import Decision, ProcessingRun
from app.processing import process_invoice
from app.seed import seed_database

INVOICES = Path(__file__).resolve().parent.parent / "data" / "invoices"


@pytest.fixture
def seeded(session):
    seed_database(session)
    return session


@pytest.fixture
def pdf():
    def load(name: str) -> bytes:
        return (INVOICES / name).read_bytes()
    return load


@pytest.fixture
def latest_decision(session):
    def get(run_id: int) -> Decision:
        return session.query(Decision).filter(Decision.run_id == run_id).one()
    return get


def test_extraction_reads_synthetic_pdf(pdf):
    result = extract_invoice(pdf("happy_path.pdf"))
    assert result.vendor_name == "Northwind Supplies"
    assert result.invoice_number == "INV-2026-001"
    assert result.total_amount == Decimal("1250.00")
    assert result.currency == "USD"
    assert result.po_number == "PO-2026-1001"
    assert result.line_items[0]["line_total"] == Decimal("1250.00")


@pytest.mark.parametrize(
    "filename,expected_decision",
    [
        ("happy_path.pdf", "APPROVE"),
        ("within_tolerance.pdf", "APPROVE"),
        ("unapproved_vendor.pdf", "REVIEW"),
        ("currency_mismatch.pdf", "REVIEW"),
        ("over_tolerance.pdf", "REVIEW"),
        ("missing_invoice_number.pdf", "REVIEW"),
    ],
)
def test_decisions(seeded, pdf, latest_decision, filename, expected_decision):
    run = process_invoice(seeded, filename, pdf(filename))
    assert run.status == "completed"
    decision = latest_decision(run.id)
    assert decision.decision == expected_decision
    assert decision.reason
    assert {e.stage for e in run.events} >= {"upload", "extract", "validation", "decision"}


def test_duplicate_is_rejected(seeded, pdf, latest_decision):
    first = process_invoice(seeded, "happy_path.pdf", pdf("happy_path.pdf"))
    assert latest_decision(first.id).decision == "APPROVE"
    second = process_invoice(seeded, "duplicate_invoice.pdf", pdf("duplicate_invoice.pdf"))
    decision = latest_decision(second.id)
    assert decision.decision == "REJECT"
    assert "Duplicate" in decision.reason


def test_api_upload_and_history(client, seeded, pdf):
    response = client.post(
        "/api/invoices",
        files={"file": ("happy_path.pdf", pdf("happy_path.pdf"), "application/pdf")},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "completed"
    assert len(body["decisions"]) == 1
    assert body["decisions"][0]["decision"] == "APPROVE"
    assert len(client.get("/api/runs").json()) == 1
    assert client.get(f"/api/runs/{body['id']}").status_code == 200


def test_sse_stream_emits_stage_events(client, seeded, pdf):
    run = client.post(
        "/api/invoices",
        files={"file": ("happy_path.pdf", pdf("happy_path.pdf"), "application/pdf")},
    ).json()
    stream = client.get(f"/api/runs/{run['id']}/events/stream")
    assert stream.status_code == 200
    assert 'event: stage' in stream.text
    assert '"stage": "decision"' in stream.text


def test_non_pdf_upload_rejected(client, seeded):
    response = client.post(
        "/api/invoices",
        files={"file": ("notes.txt", b"not a pdf", "text/plain")},
    )
    assert response.status_code == 400
