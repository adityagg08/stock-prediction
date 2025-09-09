from datetime import date, timedelta
from io import BytesIO
from typing import List

import pandas as pd
from fastapi import APIRouter, Depends, UploadFile, File, Query
from sqlalchemy.orm import Session

from .db import get_db, Base, engine
from .models import Item
from .schemas import SaleIn, EventIn, WeeklyPredictionsOut, PredictionOut, OverrideIn
from .services import (
    upsert_sales,
    add_event,
    generate_daily_predictions,
    set_override,
)


router = APIRouter()


@router.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)


@router.get("/items", response_model=List[str])
def list_items(db: Session = Depends(get_db)):
    items = db.query(Item).order_by(Item.name.asc()).all()
    return [i.name for i in items]


@router.post("/upload")
async def upload_sales(file: UploadFile = File(...), db: Session = Depends(get_db)):
    content = await file.read()
    name = file.filename or "upload"
    df = None
    if name.endswith(".csv"):
        df = pd.read_csv(BytesIO(content))
    elif name.endswith(".xlsx") or name.endswith(".xls"):
        df = pd.read_excel(BytesIO(content))
    else:
        # Try auto-detect CSV
        try:
            df = pd.read_csv(BytesIO(content))
        except Exception:
            return {"status": "error", "message": "Unsupported file format"}

    # Normalize columns
    col_map = {c.lower().strip(): c for c in df.columns}
    required = ["date", "item", "quantity"]
    for req in required:
        if req not in col_map:
            return {"status": "error", "message": f"Missing required column: {req}"}
    date_col = col_map["date"]
    item_col = col_map["item"]
    qty_col = col_map["quantity"]
    price_col = col_map.get("price")

    df[date_col] = pd.to_datetime(df[date_col]).dt.date
    rows = []
    for _, r in df.iterrows():
        rows.append(
            {
                "date": r[date_col],
                "item": str(r[item_col]),
                "quantity": float(r[qty_col]) if pd.notnull(r[qty_col]) else 0.0,
                "price": float(r[price_col]) if price_col and pd.notnull(r[price_col]) else None,
            }
        )
    upsert_sales(db, rows)
    return {"status": "ok", "rows": len(rows)}


@router.post("/events")
def create_event(payload: EventIn, db: Session = Depends(get_db)):
    add_event(db, payload.date, payload.name, payload.impact)
    return {"status": "ok"}


@router.get("/predictions/week", response_model=WeeklyPredictionsOut)
def get_weekly_predictions(
    buffer_percent: float = Query(10.0),
    start: date = Query(None),
    db: Session = Depends(get_db),
):
    today = date.today()
    start_date = start or today
    end_date = start_date + timedelta(days=6)
    preds = generate_daily_predictions(db, start_date, end_date, buffer_percent=buffer_percent)
    return {
        "predictions": [
            PredictionOut(
                date=d,
                item=item,
                predicted_quantity=round(pred, 2),
                recommended_stock=round(stock, 2),
            )
            for (d, item, pred, stock) in preds
        ]
    }


@router.post("/overrides")
def create_override(payload: OverrideIn, db: Session = Depends(get_db)):
    set_override(db, payload.item, payload.date, payload.predicted_quantity)
    return {"status": "ok"}



