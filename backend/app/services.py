from datetime import date, timedelta
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
from sqlalchemy.orm import Session

from .models import Item, Sale, Event, Override


def ensure_item(db: Session, name: str) -> Item:
    item = db.query(Item).filter(Item.name == name).first()
    if item is None:
        item = Item(name=name)
        db.add(item)
        db.commit()
        db.refresh(item)
    return item


def upsert_sales(db: Session, rows: List[Dict]):
    for row in rows:
        item = ensure_item(db, row["item"])
        existing = (
            db.query(Sale)
            .filter(Sale.date == row["date"], Sale.item_id == item.id)
            .first()
        )
        if existing:
            existing.quantity = float(row["quantity"]) if row.get("quantity") is not None else 0.0
            existing.price = row.get("price")
        else:
            db.add(
                Sale(
                    date=row["date"],
                    item_id=item.id,
                    quantity=float(row["quantity"]) if row.get("quantity") is not None else 0.0,
                    price=row.get("price"),
                )
            )
    db.commit()


def add_event(db: Session, event_date: date, name: str, impact: float):
    db.add(Event(date=event_date, name=name, impact=impact))
    db.commit()


def moving_average_forecast(series: pd.Series, window: int = 7) -> float:
    if series.empty:
        return 0.0
    window = min(window, len(series))
    return float(series.tail(window).mean())


def compute_day_of_week_factors(df: pd.DataFrame) -> Dict[int, float]:
    # returns mapping weekday (0=Mon) -> multiplier
    if df.empty:
        return {}
    df = df.copy()
    df["dow"] = df["date"].dt.weekday
    overall = df["quantity"].mean() or 0.0
    factors = {}
    for dow in range(7):
        subset = df[df["dow"] == dow]
        mean = subset["quantity"].mean() if not subset.empty else overall
        factors[dow] = float(mean / overall) if overall > 0 else 1.0
    return factors


def holidays_weekends_factor(target_date: date) -> float:
    # Simple: weekends get a multiplier; holidays handled via events table
    if target_date.weekday() >= 5:
        return 0.9  # assume lower demand on weekends; adjust as needed
    return 1.0


def event_factor(db: Session, target_date: date) -> float:
    evt = db.query(Event).filter(Event.date == target_date).first()
    if evt and evt.impact is not None:
        return 1.0 + float(evt.impact)
    return 1.0


def get_buffer_multiplier(buffer_percent: float) -> float:
    return 1.0 + max(0.0, buffer_percent) / 100.0


def generate_daily_predictions(
    db: Session,
    start_date: date,
    end_date: date,
    buffer_percent: float = 10.0,
    ma_window: int = 7,
) -> List[Tuple[date, str, float, float]]:
    predictions: List[Tuple[date, str, float, float]] = []
    items = db.query(Item).all()
    buffer_mult = get_buffer_multiplier(buffer_percent)

    for item in items:
        sales = (
            db.query(Sale)
            .filter(Sale.item_id == item.id)
            .order_by(Sale.date.asc())
            .all()
        )
        if not sales:
            # No history; default to 0
            cur = start_date
            while cur <= end_date:
                base_pred = 0.0
                # apply events/weekends
                pred = base_pred * holidays_weekends_factor(cur) * event_factor(db, cur)
                overridden = apply_override(db, item.id, cur, pred)
                predictions.append((cur, item.name, overridden, overridden * buffer_mult))
                cur += timedelta(days=1)
            continue

        df = pd.DataFrame(
            {"date": [s.date for s in sales], "quantity": [s.quantity for s in sales]}
        )
        df["date"] = pd.to_datetime(df["date"])
        dow_factors = compute_day_of_week_factors(df)

        cur = start_date
        while cur <= end_date:
            hist_until = df[df["date"] <= pd.Timestamp(cur)]["quantity"]
            base = moving_average_forecast(hist_until, window=ma_window)
            dow_mult = dow_factors.get(cur.weekday(), 1.0)
            mult = dow_mult * holidays_weekends_factor(cur) * event_factor(db, cur)
            pred = max(0.0, base * mult)
            overridden = apply_override(db, item.id, cur, pred)
            predictions.append((cur, item.name, overridden, overridden * buffer_mult))
            cur += timedelta(days=1)

    return predictions


def apply_override(db: Session, item_id: int, target_date: date, predicted: float) -> float:
    ov = (
        db.query(Override)
        .filter(Override.item_id == item_id, Override.date == target_date)
        .first()
    )
    if ov:
        return float(ov.predicted_quantity)
    return float(predicted)


def set_override(db: Session, item_name: str, target_date: date, predicted: float):
    item = ensure_item(db, item_name)
    existing = (
        db.query(Override)
        .filter(Override.item_id == item.id, Override.date == target_date)
        .first()
    )
    if existing:
        existing.predicted_quantity = predicted
    else:
        db.add(Override(item_id=item.id, date=target_date, predicted_quantity=predicted))
    db.commit()



