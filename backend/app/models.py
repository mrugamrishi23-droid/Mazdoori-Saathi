
from sqlalchemy import (
    Column, Integer, String, Float, Date, DateTime
)
from datetime import datetime
from .database import Base

class WageRecord(Base):
    __tablename__ = "wage_records"

    id = Column(Integer, primary_key=True, index=True)

    entry_type = Column(String(20), nullable=False)

    work_date = Column(Date, nullable=False)

    hours = Column(Float, default=0)

    daily_rate = Column(Integer, default=0)

    amount = Column(Integer, nullable=False)

    note = Column(String(300), default="")

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )