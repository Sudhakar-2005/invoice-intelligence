import json
import time

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import schemas
from .db import get_db
from .models import ProcessingRun, PurchaseOrder, RunEvent
from .processing import process_invoice

router = APIRouter(prefix="/api")


@router.get("/purchase-orders", response_model=list[schemas.PurchaseOrderOut])
def list_purchase_orders(db: Session = Depends(get_db)):
    return list(db.scalars(select(PurchaseOrder).order_by(PurchaseOrder.id)).all())


@router.get("/runs", response_model=list[schemas.RunOut])
def list_runs(db: Session = Depends(get_db)):
    return list(db.scalars(select(ProcessingRun).order_by(ProcessingRun.id)).all())


@router.get("/runs/{run_id}", response_model=schemas.RunDetailOut)
def get_run(run_id: int, db: Session = Depends(get_db)):
    run = db.get(ProcessingRun, run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Run not found")
    return run


@router.post("/invoices", response_model=schemas.RunDetailOut)
def upload_invoice(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF invoices are accepted")
    run = process_invoice(db, file.filename or "invoice.pdf", file.file.read())
    return run


@router.get("/runs/{run_id}/events/stream")
def stream_events(run_id: int, db: Session = Depends(get_db)):
    def generate():
        last_id = 0
        for _ in range(120):
            events = db.scalars(
                select(RunEvent)
                .where(RunEvent.run_id == run_id, RunEvent.id > last_id)
                .order_by(RunEvent.id)
            ).all()
            for event in events:
                last_id = event.id
                payload = json.dumps({
                    "id": event.id,
                    "stage": event.stage,
                    "status": event.status,
                    "message": event.message,
                    "created_at": event.created_at.isoformat(),
                })
                yield f"event: stage\ndata: {payload}\n\n"
            run = db.get(ProcessingRun, run_id)
            if run is None:
                yield "event: error\ndata: {\"message\": \"Run not found\"}\n\n"
                return
            if run.status in {"completed", "failed"} and not events:
                return
            time.sleep(0.25)

    return StreamingResponse(generate(), media_type="text/event-stream")
