import uuid
from sqlalchemy import (
    create_engine,
    Column,
    String,
    Numeric,
    ForeignKey,
    DateTime,
    CheckConstraint,
)
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.dialects.postgresql import UUID
import datetime

Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    handle = Column(String, unique=True, nullable=False)


class Portfolio(Base):
    __tablename__ = "portfolios"
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), primary_key=True)
    cash = Column(Numeric, default=100000.00, nullable=False)
    user = relationship("User")


class Position(Base):
    __tablename__ = "positions"
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), primary_key=True)
    symbol = Column(String, primary_key=True)
    quantity = Column(Numeric, nullable=False)
    average_cost = Column(Numeric, nullable=False)
    __table_args__ = (
        CheckConstraint("quantity >= 0", name="check_quantity_non_negative"),
    )


class Trade(Base):
    __tablename__ = "trades"
    id = Column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True
    )
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    symbol = Column(String, nullable=False)
    side = Column(String, CheckConstraint("side IN ('BUY', 'SELL')"), nullable=False)
    quantity = Column(Numeric, nullable=False)
    price = Column(Numeric, nullable=False)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
