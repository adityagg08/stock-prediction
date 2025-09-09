from sqlalchemy import Column, Integer, String, Date, Float, UniqueConstraint, DateTime
from sqlalchemy.orm import relationship
from .db import Base
from datetime import datetime


class Item(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)

    sales = relationship("Sale", back_populates="item", cascade="all, delete-orphan")
    overrides = relationship("Override", back_populates="item", cascade="all, delete-orphan")


class Sale(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, index=True, nullable=False)
    item_id = Column(Integer, index=True, nullable=False)
    quantity = Column(Float, nullable=False)
    price = Column(Float, nullable=True)

    item = relationship("Item", back_populates="sales", primaryjoin="foreign(Sale.item_id)==Item.id")

    __table_args__ = (
        UniqueConstraint("date", "item_id", name="uq_sale_date_item"),
    )


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, index=True, nullable=False)
    name = Column(String, nullable=False)
    impact = Column(Float, nullable=True)  # e.g., +0.2 for 20% increase, -0.1 for 10% decrease


class Override(Base):
    __tablename__ = "overrides"

    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, index=True, nullable=False)
    date = Column(Date, index=True, nullable=False)
    predicted_quantity = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    item = relationship("Item", back_populates="overrides", primaryjoin="foreign(Override.item_id)==Item.id")

    __table_args__ = (
        UniqueConstraint("date", "item_id", name="uq_override_date_item"),
    )



