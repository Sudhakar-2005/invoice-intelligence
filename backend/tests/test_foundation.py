from decimal import Decimal

import pytest
from sqlalchemy import inspect, select
from sqlalchemy.exc import IntegrityError

from app.models import Decision, Invoice, ProcessingRun, PurchaseOrder, RunEvent
from app.seed import seed_database

EXPECTED_TABLES = {
    "processing_runs",
    "invoices",
    "purchase_orders",
    "purchase_order_lines",
    "decisions",
    "run_events",
}


@pytest.fixture
def sample_run(session):
    run = ProcessingRun(status="completed", current_stage="done")
    session.add(run)
    session.flush()
    invoice = Invoice(
        run_id=run.id,
        original_filename="invoice-001.pdf",
        vendor_name="Northwind Supplies",
        invoice_number="INV-001",
        total_amount=Decimal("1250.00"),
        currency="USD",
        extraction_status="extracted",
    )
    session.add(invoice)
    session.flush()
    session.add(
        Decision(
            run_id=run.id,
            invoice_id=invoice.id,
            decision="approve",
            reason="Within PO tolerance",
        )
    )
    session.add(
        RunEvent(run_id=run.id, stage="extract", status="ok", message="Invoice extracted")
    )
    session.commit()
    return run


def test_database_initialization(engine):
    assert set(inspect(engine).get_table_names()) == EXPECTED_TABLES


def test_seed_creates_vendors_pos_and_lines(session):
    created = seed_database(session)
    assert created == 3
    pos = list(session.scalars(select(PurchaseOrder)).all())
    assert len(pos) == 3
    assert {p.vendor_name for p in pos} == {
        "Northwind Supplies",
        "Acme Office Goods",
        "Bluepeak Logistics",
    }
    assert {p.currency for p in pos} == {"USD", "EUR", "GBP"}
    assert all(p.status == "approved" for p in pos)
    assert all(len(p.lines) == 2 for p in pos)
    assert all(isinstance(p.total_amount, Decimal) for p in pos)
    assert sum(p.total_amount for p in pos) == Decimal("4730.00")


def test_repeatable_seeding_creates_no_duplicates(session):
    assert seed_database(session) == 3
    assert seed_database(session) == 0
    from app.models import PurchaseOrderLine

    assert len(session.scalars(select(PurchaseOrder)).all()) == 3
    assert len(session.scalars(select(PurchaseOrderLine)).all()) == 6


def test_foreign_key_relationships(sample_run):
    assert len(sample_run.invoices) == 1
    assert len(sample_run.decisions) == 1
    assert len(sample_run.events) == 1
    assert sample_run.invoices[0].decisions[0].invoice_id == sample_run.invoices[0].id


def test_foreign_key_enforcement(session):
    session.add(Invoice(run_id=999999, original_filename="bad.pdf"))
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()


def test_run_history_retrieval(client, sample_run):
    assert client.get("/api/health").json() == {"status": "ok", "service": "invoice-intelligence"}
    runs = client.get("/api/runs").json()
    assert len(runs) == 1
    assert runs[0]["status"] == "completed"
    detail = client.get(f"/api/runs/{sample_run.id}").json()
    assert detail["current_stage"] == "done"
    assert len(detail["invoices"]) == 1
    assert len(detail["decisions"]) == 1
    assert len(detail["events"]) == 1


def test_invalid_run_id_returns_404(client):
    assert client.get("/api/runs/999999").status_code == 404
